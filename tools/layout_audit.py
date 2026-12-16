"""Layout audit: driveways, street-sign candidates, parked-car candidates.

Pure stdlib, deterministic. Reads data/world/{roads,buildings,dressing}.json
(records in project metres, EPSG:26916 offsets) and reports:

1. Driveways -- service roads plus derived dressing driveways. Each endpoint
   is checked for connectivity: road end against the nearest non-service road
   centreline, building end against the nearest building footprint. Short
   stubs and orphan endpoints are listed, not silently fixed.
2. Sign candidates -- street blades only where two or more *named* roads
   meet, using the original road names from the data verbatim (never
   invented). Unnamed roads get no blade. Placement is a corner offset that
   clears both centrelines and any building footprint.
3. Parked-car candidates -- sparse, parallel to residential-class roads,
   clear of every driveway (service + derived) and of building footprints
   (door/walkway proxy; the data has no door records), pairwise spaced.

Outputs are byte-deterministic for identical input: sorted records, fixed
rounding, no timestamps. `--check` runs regression gates against the
2026-12-16 town layout audit baselines and the placement invariants, and
exits non-zero on any failure.

Run from the project root:
    python tools/layout_audit.py                 # summary to stdout
    python tools/layout_audit.py --out-dir out   # + JSON/CSV files
    python tools/layout_audit.py --check         # gates, exit code matters
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "data" / "world"

# --- tunables (metres) -------------------------------------------------------
STUB_M = 15.0            # driveway shorter than this is a stub candidate
SHORT_ROAD_M = 20.0      # audit baseline bucket
ROAD_CONNECT_SLACK_M = 2.0   # beyond summed half-widths, endpoint still joins
BUILDING_CONNECT_M = 15.0    # apron reach: endpoint to footprint
SIGN_SNAP_M = 3.0        # named-road vertex this close to another named road
SIGN_CLUSTER_M = 18.0    # intersections closer than this are one junction
SIGN_CLEAR_M = 1.2       # blade offset beyond the wider half-width
SIGN_BUILDING_CLEAR_M = 1.0
CAR_ROAD_CLASSES = ("residential", "living_street", "unclassified")
CAR_LENGTH_M, CAR_WIDTH_M = 4.5, 1.8
CAR_SAMPLE_M = 30.0      # chainage sampling step before sparse thinning
CAR_KEEP_ONE_IN = 16      # deterministic hash thinning -> quiet-town density
CAR_SPACING_M = 35.0     # pairwise minimum between kept cars
CAR_DRIVEWAY_CLEAR_M = 5.0   # centre to any driveway centreline
CAR_BUILDING_CLEAR_M = 3.0   # centre to footprint (door/walkway proxy)
CAR_JUNCTION_CLEAR_M = 12.0  # centre to a sign/intersection point

# 2026-12-16 audit baselines (roads.json matched exactly; buildings there came
# buildings 2,557 also matches data/world at base e9ae1ac).
BASELINES = {
    "roads": 510,
    "service_roads": 230,
    "unnamed_roads": 243,
    "roads_under_20m": 26,
    "service_under_15m": 7,
    "buildings": 2557,
}

Pt = tuple[float, float]


# --- geometry ----------------------------------------------------------------
def dist(a: Pt, b: Pt) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def polyline_length(geom: list) -> float:
    return sum(dist(geom[i], geom[i + 1]) for i in range(len(geom) - 1))


def point_segment(p: Pt, a: Pt, b: Pt) -> tuple[float, float, Pt]:
    """(distance, t in [0,1], closest point)."""
    vx, vy = b[0] - a[0], b[1] - a[1]
    vv = vx * vx + vy * vy
    t = 0.0 if vv == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / vv))
    c = (a[0] + t * vx, a[1] + t * vy)
    return dist(p, c), t, c


def point_in_polygon(p: Pt, ring: list) -> bool:
    inside = False
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        if (y1 > p[1]) != (y2 > p[1]):
            if p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
                inside = not inside
    return inside


class SegmentIndex:
    """Uniform grid over segments; nearest queries expand ring by ring."""

    def __init__(self, cell: float = 40.0):
        self.cell = cell
        self.grid: dict[tuple[int, int], list] = defaultdict(list)
        self.segments: list[tuple[Pt, Pt, object]] = []

    def add_polyline(self, geom: list, tag: object) -> None:
        for i in range(len(geom) - 1):
            a, b = tuple(geom[i]), tuple(geom[i + 1])
            idx = len(self.segments)
            self.segments.append((a, b, tag))
            steps = max(1, int(dist(a, b) // self.cell) + 1)
            seen = set()
            for s in range(steps + 1):
                x = a[0] + (b[0] - a[0]) * s / steps
                y = a[1] + (b[1] - a[1]) * s / steps
                key = (int(x // self.cell), int(y // self.cell))
                if key not in seen:
                    seen.add(key)
                    self.grid[key].append(idx)

    def nearest(self, p: Pt, exclude_tag=None, max_dist: float = 120.0) -> tuple[float, object, Pt, Pt, Pt]:
        """(distance, tag, closest, seg_a, seg_b); inf distance if empty."""
        cx, cy = int(p[0] // self.cell), int(p[1] // self.cell)
        best = (math.inf, None, p, p, p)
        seen: set[int] = set()
        for ring in range(0, 60):
            for gx in range(cx - ring, cx + ring + 1):
                for gy in range(cy - ring, cy + ring + 1):
                    if max(abs(gx - cx), abs(gy - cy)) != ring:
                        continue
                    for idx in self.grid.get((gx, gy), ()):
                        if idx in seen:
                            continue
                        seen.add(idx)
                        a, b, tag = self.segments[idx]
                        if tag == exclude_tag:
                            continue
                        d, _t, c = point_segment(p, a, b)
                        if d < best[0]:
                            best = (d, tag, c, a, b)
            # Everything not yet seen is at least ring*cell away (segments are
            # registered in every cell they pass through).
            if best[0] <= ring * self.cell or ring * self.cell > max_dist:
                break
        return best

    def within(self, p: Pt, radius: float) -> list:
        cx, cy = int(p[0] // self.cell), int(p[1] // self.cell)
        r = int(radius // self.cell) + 1
        out, seen = [], set()
        for gx in range(cx - r, cx + r + 1):
            for gy in range(cy - r, cy + r + 1):
                for idx in self.grid.get((gx, gy), ()):
                    if idx in seen:
                        continue
                    seen.add(idx)
                    a, b, tag = self.segments[idx]
                    d, _t, c = point_segment(p, a, b)
                    if d <= radius:
                        out.append((d, tag, c, a, b))
        return sorted(out, key=lambda h: (h[0], str(h[1])))


class BuildingIndex:
    def __init__(self, buildings: list, cell: float = 40.0):
        self.cell = cell
        self.buildings = buildings
        self.edges = SegmentIndex(cell)
        self.grid: dict[tuple[int, int], list[int]] = defaultdict(list)
        for i, b in enumerate(buildings):
            geom = b["geom"]
            self.edges.add_polyline(geom + [geom[0]], i)
            xs = [g[0] for g in geom]
            ys = [g[1] for g in geom]
            for gx in range(int(min(xs) // cell), int(max(xs) // cell) + 1):
                for gy in range(int(min(ys) // cell), int(max(ys) // cell) + 1):
                    self.grid[(gx, gy)].append(i)

    def distance(self, p: Pt, max_dist: float = 120.0) -> tuple[float, str | None]:
        """0 inside a footprint, else distance to nearest footprint edge."""
        key = (int(p[0] // self.cell), int(p[1] // self.cell))
        for i in self.grid.get(key, ()):
            if point_in_polygon(p, self.buildings[i]["geom"]):
                return 0.0, self.buildings[i]["id"]
        d, tag, _c, _a, _b = self.edges.nearest(p, max_dist=max_dist)
        return d, (self.buildings[tag]["id"] if tag is not None else None)


# --- loading -----------------------------------------------------------------
def load_world(world: Path = WORLD) -> dict:
    def records(name: str) -> list:
        return json.loads((world / name).read_text())["records"]

    dressing = records("dressing.json") if (world / "dressing.json").exists() else []
    return {
        "roads": records("roads.json"),
        "buildings": records("buildings.json"),
        "driveways_derived": [r for r in dressing if r.get("type") == "driveway"],
    }


# --- 1. driveways ------------------------------------------------------------
def audit_driveways(world: dict) -> tuple[list[dict], dict]:
    roads, buildings = world["roads"], world["buildings"]
    road_by_id = {r["id"]: r for r in roads}
    building_by_id = {b["id"]: b for b in buildings}
    bld = BuildingIndex(buildings)
    through = SegmentIndex()          # non-service roads
    service = SegmentIndex()          # other service roads (chaining)
    for r in roads:
        (service if r["highway"] == "service" else through).add_polyline(r["geom"], r["id"])

    rows: list[dict] = []

    def endpoint(p: Pt, own_width: float, exclude=None) -> dict:
        d_road, road_id, _c, _a, _b = through.nearest(p)
        road = road_by_id.get(road_id) if road_id else None
        reach = (own_width + (road["width_m"] if road else 6.0)) / 2 + ROAD_CONNECT_SLACK_M
        d_svc, svc_id, *_ = service.nearest(p, exclude_tag=exclude)
        d_bld, bld_id = bld.distance(p)
        return {
            "x": round(p[0], 2), "y": round(p[1], 2),
            "road_id": road_id,
            "road_dist_m": round(d_road, 2) if math.isfinite(d_road) else None,
            "road_connected": bool(road and d_road <= reach),
            "service_dist_m": round(d_svc, 2) if math.isfinite(d_svc) else None,
            "service_id": svc_id,
            "building_id": bld_id,
            "building_dist_m": round(d_bld, 2) if math.isfinite(d_bld) else None,
            "building_connected": math.isfinite(d_bld) and d_bld <= BUILDING_CONNECT_M,
        }

    def classify(a: dict, b: dict, length: float) -> str:
        road_ok = a["road_connected"] or b["road_connected"]
        bld_ok = a["building_connected"] or b["building_connected"]
        # A through driveway joins road at both ends; that is connected too.
        if a["road_connected"] and b["road_connected"]:
            base = "road_to_road"
        elif road_ok and bld_ok:
            base = "connected"
        elif road_ok:
            base = "road_only"
        elif bld_ok:
            base = "building_only"
        else:
            base = "orphan"
        return base + ("_stub" if length < STUB_M else "")

    for r in sorted((r for r in roads if r["highway"] == "service"), key=lambda r: r["id"]):
        geom = [tuple(g) for g in r["geom"]]
        length = polyline_length(geom)
        a = endpoint(geom[0], r["width_m"] or 4.5, exclude=r["id"])
        b = endpoint(geom[-1], r["width_m"] or 4.5, exclude=r["id"])
        rows.append({
            "id": r["id"], "source": "service_road", "name": r.get("name"),
            "length_m": round(length, 2), "stub": length < STUB_M,
            "status": classify(a, b, length), "end_a": a, "end_b": b,
        })

    for r in sorted(world["driveways_derived"], key=lambda r: r["id"]):
        geom = [tuple(g) for g in r["geom"]]
        length = polyline_length(geom)
        a = endpoint(geom[0], 3.5)
        b = endpoint(geom[-1], 3.5)
        declared_road = road_by_id.get(r.get("road"))
        declared_bld = building_by_id.get(r.get("building"))
        def to_polyline(pts, line):
            return min(point_segment(q, tuple(line[i]), tuple(line[i + 1]))[0]
                       for q in pts for i in range(len(line) - 1))
        rows.append({
            "id": r["id"], "source": "derived", "name": None,
            "length_m": round(length, 2), "stub": length < STUB_M,
            "status": classify(a, b, length),
            "declared_building": r.get("building"), "declared_road": r.get("road"),
            "declared_road_exists": declared_road is not None,
            "declared_building_exists": declared_bld is not None,
            "declared_road_gap_m": (round(to_polyline(geom, declared_road["geom"]), 2)
                                    if declared_road else None),
            "declared_building_gap_m": (
                round(min(0.0 if point_in_polygon(q, declared_bld["geom"])
                          else to_polyline([q], declared_bld["geom"] + [declared_bld["geom"][0]])
                          for q in geom), 2) if declared_bld else None),
            "end_a": a, "end_b": b,
        })

    counts = Counter(r["status"] for r in rows)
    summary = {
        "total": len(rows),
        "service_roads": sum(1 for r in rows if r["source"] == "service_road"),
        "derived": sum(1 for r in rows if r["source"] == "derived"),
        "stubs_under_15m": sum(1 for r in rows if r["stub"]),
        "by_status": dict(sorted(counts.items())),
        "derived_declared_road_missing": sum(
            1 for r in rows if r["source"] == "derived" and not r["declared_road_exists"]),
        "derived_declared_building_missing": sum(
            1 for r in rows if r["source"] == "derived" and not r["declared_building_exists"]),
        "derived_road_gap_over_8m": sum(
            1 for r in rows if (r.get("declared_road_gap_m") or 0) > 8.0),
    }
    return rows, summary


# --- 2. signs ----------------------------------------------------------------
def sign_candidates(world: dict) -> tuple[list[dict], dict]:
    roads = world["roads"]
    named = [r for r in roads if r.get("name") and r["highway"] != "service"]
    road_by_id = {r["id"]: r for r in roads}
    bld = BuildingIndex(world["buildings"])
    index = SegmentIndex()
    for r in named:
        index.add_polyline(r["geom"], r["id"])

    # Junction seeds: a vertex of one named road lying on another named road
    # with a different original name.
    seeds: list[tuple[Pt, set[str]]] = []
    for r in sorted(named, key=lambda r: r["id"]):
        for g in r["geom"]:
            p = tuple(g)
            names = {r["name"]}
            for d, tag, _c, _a, _b in index.within(p, SIGN_SNAP_M):
                if tag != r["id"]:
                    names.add(road_by_id[tag]["name"])
            if len(names) >= 2:
                seeds.append((p, names))

    # Crossings where neither road has a vertex (grade crossings in the data
    # still deserve one blade): segment pairs sharing a grid cell.
    def seg_cross(a, b, c, d):
        r = (b[0] - a[0], b[1] - a[1]); s_ = (d[0] - c[0], d[1] - c[1])
        den = r[0] * s_[1] - r[1] * s_[0]
        if abs(den) < 1e-9:
            return None
        t = ((c[0] - a[0]) * s_[1] - (c[1] - a[1]) * s_[0]) / den
        u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / den
        if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0:
            return (a[0] + t * r[0], a[1] + t * r[1])
        return None

    seen_pairs = set()
    for cell_idxs in index.grid.values():
        for i in cell_idxs:
            for j in cell_idxs:
                if j <= i or (i, j) in seen_pairs:
                    continue
                seen_pairs.add((i, j))
                a, b, tag_a = index.segments[i]
                c, d, tag_b = index.segments[j]
                if tag_a == tag_b:
                    continue
                names = {road_by_id[tag_a]["name"], road_by_id[tag_b]["name"]}
                if len(names) < 2:
                    continue
                hit = seg_cross(a, b, c, d)
                if hit:
                    seeds.append((hit, names))

    # Cluster seeds into junctions (deterministic order, greedy by position).
    seeds.sort(key=lambda s: (round(s[0][0], 1), round(s[0][1], 1), sorted(s[1])))
    clusters: list[dict] = []
    for p, names in seeds:
        for cl in clusters:
            if dist(p, cl["centre"]) <= SIGN_CLUSTER_M:
                cl["points"].append(p)
                cl["names"] |= names
                n = len(cl["points"])
                cl["centre"] = (sum(q[0] for q in cl["points"]) / n,
                                sum(q[1] for q in cl["points"]) / n)
                break
        else:
            clusters.append({"centre": p, "points": [p], "names": set(names)})

    rows = []
    for cl in sorted(clusters, key=lambda c: (round(c["centre"][0], 1), round(c["centre"][1], 1))):
        centre, names = cl["centre"], sorted(cl["names"])
        if len(names) < 2:
            continue
        near = index.within(centre, 30.0)
        half = max((road_by_id[t]["width_m"] or 6.0) / 2 for _d, t, *_ in near) if near else 3.0
        placed = None
        # Deterministic corner search: 16 compass offsets, first that clears
        # every named centreline by half-width+clear and any footprint.
        for radius in ((half + SIGN_CLEAR_M) * m for m in (1.45, 1.8, 2.2)):
         for k in range(16):
            ang = math.radians(k * 22.5)
            cand = (centre[0] + radius * math.cos(ang), centre[1] + radius * math.sin(ang))
            d_road, _t, _c, _a, _b = index.nearest(cand)
            d_bld, _id = bld.distance(cand, max_dist=60.0)
            if d_road >= half + SIGN_CLEAR_M and d_bld >= SIGN_BUILDING_CLEAR_M:
                placed = (cand, d_road, d_bld)
                break
         if placed:
            break
        if placed is None:
            continue
        cand, d_road, d_bld = placed
        rows.append({
            "id": f"sign:{len(rows):04d}",
            "kind": "street_blade",
            "names": names,  # original names only, verbatim from roads.json
            "junction_x": round(centre[0], 2), "junction_y": round(centre[1], 2),
            "x": round(cand[0], 2), "y": round(cand[1], 2),
            "road_clear_m": round(d_road, 2),
            "building_clear_m": round(d_bld, 2) if math.isfinite(d_bld) else None,
        })

    summary = {
        "named_roads": len(named),
        "unnamed_roads_no_blade": sum(1 for r in roads if not r.get("name")),
        "junctions": len(rows),
        "distinct_names_used": len({n for r in rows for n in r["names"]}),
    }
    return rows, summary


# --- 3. parked cars ----------------------------------------------------------
def car_candidates(world: dict, signs: list[dict]) -> tuple[list[dict], dict]:
    roads = world["roads"]
    bld = BuildingIndex(world["buildings"])
    driveways = SegmentIndex()
    for r in roads:
        if r["highway"] == "service":
            driveways.add_polyline(r["geom"], r["id"])
    for r in world["driveways_derived"]:
        driveways.add_polyline(r["geom"], r["id"])
    junction_pts = [(s["junction_x"], s["junction_y"]) for s in signs]

    kept: list[dict] = []
    kept_pts: list[Pt] = []
    rejected = Counter()

    eligible = sorted((r for r in roads if r["highway"] in CAR_ROAD_CLASSES),
                      key=lambda r: r["id"])
    for r in eligible:
        geom = [tuple(g) for g in r["geom"]]
        total = polyline_length(geom)
        half = (r["width_m"] or 6.0) / 2
        offset = half + CAR_WIDTH_M / 2 + 0.3  # just off the travelled lane
        chainage = CAR_SAMPLE_M / 2
        while chainage < total:
            # Locate point + direction at chainage.
            acc, pos, direction = 0.0, None, None
            for i in range(len(geom) - 1):
                seg = dist(geom[i], geom[i + 1])
                if acc + seg >= chainage and seg > 0:
                    t = (chainage - acc) / seg
                    pos = (geom[i][0] + t * (geom[i + 1][0] - geom[i][0]),
                           geom[i][1] + t * (geom[i + 1][1] - geom[i][1]))
                    direction = ((geom[i + 1][0] - geom[i][0]) / seg,
                                 (geom[i + 1][1] - geom[i][1]) / seg)
                    break
                acc += seg
            chainage += CAR_SAMPLE_M
            if pos is None:
                continue
            # Sparse thinning: stable hash of road + rounded chainage.
            key = f"{r['id']}@{chainage:.0f}"
            if int(hashlib.sha256(key.encode()).hexdigest(), 16) % CAR_KEEP_ONE_IN:
                rejected["thinned_sparse"] += 1
                continue
            side = 1 if int(hashlib.sha256((key + "s").encode()).hexdigest(), 16) % 2 else -1
            normal = (-direction[1] * side, direction[0] * side)
            cand = (pos[0] + normal[0] * offset, pos[1] + normal[1] * offset)
            d_drv, *_ = driveways.nearest(cand)
            if d_drv < CAR_DRIVEWAY_CLEAR_M:
                rejected["blocks_driveway"] += 1
                continue
            d_bld, _id = bld.distance(cand, max_dist=60.0)
            if d_bld < CAR_BUILDING_CLEAR_M:
                rejected["building_door_proxy"] += 1
                continue
            if any(dist(cand, j) < CAR_JUNCTION_CLEAR_M for j in junction_pts):
                rejected["near_junction"] += 1
                continue
            if any(dist(cand, q) < CAR_SPACING_M for q in kept_pts):
                rejected["spacing"] += 1
                continue
            heading = math.degrees(math.atan2(direction[1], direction[0])) % 180.0
            kept.append({
                "id": f"car:{len(kept):04d}", "road_id": r["id"],
                "road_name": r.get("name"), "side": "left" if side > 0 else "right",
                "x": round(cand[0], 2), "y": round(cand[1], 2),
                "heading_deg": round(heading, 2),  # parallel to centreline
                "length_m": CAR_LENGTH_M, "width_m": CAR_WIDTH_M,
                "driveway_clear_m": round(d_drv, 2),
                "building_clear_m": round(d_bld, 2) if math.isfinite(d_bld) else None,
            })
            kept_pts.append(cand)

    summary = {
        "eligible_roads": len(eligible),
        "candidates": len(kept),
        "rejected": dict(sorted(rejected.items())),
        "min_driveway_clear_m": min((c["driveway_clear_m"] for c in kept), default=None),
        "min_building_clear_m": min((c["building_clear_m"] for c in kept
                                     if c["building_clear_m"] is not None), default=None),
    }
    return kept, summary


# --- report + gates ----------------------------------------------------------
def build_report(world: dict) -> dict:
    roads = world["roads"]
    driveways, drv_summary = audit_driveways(world)
    signs, sign_summary = sign_candidates(world)
    cars, car_summary = car_candidates(world, signs)
    return {
        "schema": 1,
        "frame": "data/world project metres (EPSG:26916 offsets)",
        "counts": {
            "roads": len(roads),
            "service_roads": sum(1 for r in roads if r["highway"] == "service"),
            "unnamed_roads": sum(1 for r in roads if not r.get("name")),
            "roads_under_20m": sum(1 for r in roads if polyline_length(r["geom"]) < SHORT_ROAD_M),
            "service_under_15m": sum(
                1 for r in roads
                if r["highway"] == "service" and polyline_length(r["geom"]) < STUB_M),
            "buildings": len(world["buildings"]),
        },
        "driveways": {"summary": drv_summary, "records": driveways},
        "signs": {"summary": sign_summary, "records": signs},
        "cars": {"summary": car_summary, "records": cars},
    }


def check_gates(report: dict, world: dict) -> list[str]:
    failures = []
    for key, expected in BASELINES.items():
        got = report["counts"][key]
        if got != expected:
            failures.append(f"baseline {key}: got {got}, audit baseline {expected}")
    original_names = {r["name"] for r in world["roads"] if r.get("name")}
    for s in report["signs"]["records"]:
        if len(s["names"]) < 2:
            failures.append(f"{s['id']}: fewer than 2 names")
        for n in s["names"]:
            if n not in original_names:
                failures.append(f"{s['id']}: name {n!r} is not an original road name")
    cars = report["cars"]["records"]
    for i, a in enumerate(cars):
        if a["driveway_clear_m"] < CAR_DRIVEWAY_CLEAR_M:
            failures.append(f"{a['id']}: driveway clearance {a['driveway_clear_m']}")
        if a["building_clear_m"] is not None and a["building_clear_m"] < CAR_BUILDING_CLEAR_M:
            failures.append(f"{a['id']}: building clearance {a['building_clear_m']}")
        for b in cars[i + 1:]:
            if dist((a["x"], a["y"]), (b["x"], b["y"])) < CAR_SPACING_M - 0.01:
                failures.append(f"{a['id']}/{b['id']}: spacing under {CAR_SPACING_M} m")
    drv = report["driveways"]["summary"]
    if drv["total"] != drv["service_roads"] + drv["derived"]:
        failures.append("driveway total does not split into service + derived")
    return failures


def _csv(rows: list[dict], fields: list[str]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: (";".join(r[k]) if isinstance(r.get(k), list) else r.get(k))
                    for k in fields})
    return buf.getvalue()


def write_outputs(report: dict, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "layout_audit.json": json.dumps(report, indent=1, sort_keys=True) + "\n",
        "driveways.csv": _csv(
            [{**r, "end_a_status": r["end_a"]["road_connected"],
              "end_b_status": r["end_b"]["road_connected"]}
             for r in report["driveways"]["records"]],
            ["id", "source", "name", "length_m", "stub", "status"]),
        "signs.csv": _csv(report["signs"]["records"],
                          ["id", "kind", "names", "junction_x", "junction_y",
                           "x", "y", "road_clear_m", "building_clear_m"]),
        "cars.csv": _csv(report["cars"]["records"],
                         ["id", "road_id", "road_name", "side", "x", "y",
                          "heading_deg", "length_m", "width_m",
                          "driveway_clear_m", "building_clear_m"]),
    }
    written = []
    for name, text in files.items():
        p = out_dir / name
        p.write_text(text)
        written.append(p)
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--world-dir", type=Path, default=WORLD)
    ap.add_argument("--out-dir", type=Path, default=None,
                    help="write layout_audit.json + driveways/signs/cars CSVs here")
    ap.add_argument("--check", action="store_true",
                    help="run regression gates; exit 1 on failure")
    args = ap.parse_args(argv)

    world = load_world(args.world_dir)
    report = build_report(world)
    print(json.dumps({
        "counts": report["counts"],
        "driveways": report["driveways"]["summary"],
        "signs": report["signs"]["summary"],
        "cars": report["cars"]["summary"],
    }, indent=1, sort_keys=True))
    if args.out_dir:
        for p in write_outputs(report, args.out_dir):
            print(f"wrote {p}")
    if args.check:
        failures = check_gates(report, world)
        if failures:
            print("GATE FAILURES:", file=sys.stderr)
            for f in failures:
                print(f"  {f}", file=sys.stderr)
            return 1
        print("gates: all pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
