"""Build data/world/ from the allowed sources: OSM, Census, lidar, NAIP.

One generator feeds both the Blender world and the web build, so they cannot
disagree. It reads the raw source snapshots in data/raw/, projects everything
into the project UTM frame (EPSG:26916, metres from the project origin), clips
to the town corridor (Census place polygon + buffered roads in scope, replacing
the old hand-drawn FOCUS_RECT), and writes one JSON file per collection with a
source and a confidence on every record. Buildings are the one exception: the
Blender Tier2 stage places masses for every OSM footprint whose centre lies in
TERRAIN_RECT (slice-16), well outside the corridor, so buildings.json also
admits those footprints (marked ``scope: "terrain"``) or most of their
collision rects read as ghosts against it. Footprints present in the
Blender-lane snapshot (`data/rogersville_osm.json`) but absent from the raw
extract are appended the same way (polygon-intersects-TERRAIN admission),
so snapshot-placed Tier2 masses never read as ghosts for want of a record.
GLB-only authored masses with no OSM/snapshot footprint at all (class B of
docs/GHOST_RESIDUAL_66.md) are appended last from the GLB collision rects
(``scope: "glb"``), hullled per touching-rect mass.

Run from the repo root:

    python scripts/build_world_data.py
    python scripts/build_world_data.py --osm data/raw/osm_rogersville_2026-12-12.osm

It needs no third-party packages. Lidar- and NAIP-derived fields (roof shapes,
heights, driveways, vegetation) are filled by the collector modules listed in
docs/PROVENANCE_GOOGLE.md and are written as ``null`` + ``unknown`` until then:
an empty field is honest, a guessed number is not.
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rogersville_world import geo  # noqa: E402
from rogersville_world import world_data as wd  # noqa: E402

BUILT = "2026-12-12"
GENERATOR = "scripts/build_world_data.py"
# Scene-frame terrain extent; mirrors blender_scene.TERRAIN_RECT (slice-16:
# Tier2 masses are placed for OSM footprints centred inside this rect). The
# builder cannot import blender_scene (it pulls in bpy), so the numbers are
# duplicated here; keep them in sync by hand.
TERRAIN_RECT = (-712.0, 6100.0, -3512.0, 4500.0)
HIGHWAY_SKIP = {"proposed", "construction", "abandoned", "razed", "corridor", "bus_guideway"}


# --- source parsing --------------------------------------------------------

def parse_osm(path: Path) -> tuple[dict[int, tuple[float, float]], list[dict], list[dict], dict[int, str]]:
    """(nodes by id, ways, relations, node names by id) from an OSM XML snapshot."""
    nodes: dict[int, tuple[float, float]] = {}
    node_names: dict[int, str] = {}
    ways: list[dict] = []
    relations: list[dict] = []
    for _, elem in ET.iterparse(path, events=("end",)):
        tag = elem.tag.rsplit("}", 1)[-1]
        if tag == "node":
            nid = int(elem.get("id", "0"))
            try:
                nodes[nid] = (float(elem.get("lat")), float(elem.get("lon")))
            except (TypeError, ValueError):
                pass
            for t in elem.findall("tag"):
                if t.get("k") == "name" and t.get("v"):
                    node_names[nid] = t.get("v")
            elem.clear()
        elif tag == "way":
            ways.append({
                "id": int(elem.get("id", "0")),
                "refs": [int(nd.get("ref")) for nd in elem.findall("nd")],
                "tags": {t.get("k"): t.get("v") for t in elem.findall("tag")},
            })
            elem.clear()
        elif tag == "relation":
            relations.append({
                "id": int(elem.get("id", "0")),
                "tags": {t.get("k"): t.get("v") for t in elem.findall("tag")},
                "members": [{"type": m.get("type"), "ref": int(m.get("ref", "0"))}
                            for m in elem.findall("member")],
            })
            elem.clear()
    # Node names ride along so enrich_businesses can resolve authored
    # businesses that exist in OSM only as tagged nodes (no footprint way).
    return nodes, ways, relations, node_names


def way_latlon(way: dict, nodes: dict[int, tuple[float, float]]) -> list[tuple[float, float]]:
    return [nodes[r] for r in way["refs"] if r in nodes]


def road_width_m(name: str, highway: str, tier: str, rural: bool) -> tuple[float, str]:
    """Carriageway width and its confidence.

    The four numbers audited against imagery are measured (class B); everything
    else falls back to the class rule and is estimated (class C).
    """
    lname = name.lower()
    if "turner lindsey" in lname and rural:
        return 6.2, "measured"
    if "coleman" in lname:
        return 4.8, "measured"
    if "united states highway 72" in lname:
        return (17.0 if tier == "tier1" else 12.0), "measured"
    return geo.road_width_for_highway(highway, tier), "estimated"


# --- collections -----------------------------------------------------------

def build_roads(osm_roads: list[dict], corridor: wd.TownCorridor) -> list[dict]:
    records: list[dict] = []
    for way in osm_roads:
        tags = way["tags"]
        name = tags.get("name") or ""
        highway = tags.get("highway") or ""
        if highway in HIGHWAY_SKIP:
            continue
        scene_pts = [geo.latlon_to_meters(lat, lon, geo.PROJECT_ORIGIN_LAT, geo.PROJECT_ORIGIN_LON)
                     for lat, lon in way["pts"]]
        if len(scene_pts) < 2:
            continue
        tier = geo.classify_road_tier(name, highway, scene_pts)
        rural = geo.is_rural_road(name, scene_pts, highway)
        width, width_conf = road_width_m(name, highway, tier, rural)
        utm_pts = [geo.utm_project(lat, lon) for lat, lon in way["pts"]]
        runs = corridor.clip(utm_pts)
        scope = "corridor"
        if not runs:
            # Outside the town corridor a road is still a backdrop ribbon: no
            # detail, no props, but the road exists (town.json: backdrop rule).
            runs, scope = [utm_pts], "backdrop"
        for k, run in enumerate(runs):
            # A way clipped into several corridor pieces keeps one record per
            # piece (distinct ids), so an override can name the piece it means.
            rid = f"osm/way/{way['id']}" + (f"#{k}" if len(runs) > 1 else "")
            records.append({
                "id": rid,
                "kind": "road",
                "name": name,
                "highway": highway,
                "tier": tier,
                "rural": rural,
                "scope": scope,
                "width_m": round(width, 2),
                "lanes": int(tags["lanes"]) if str(tags.get("lanes", "")).isdigit() else None,
                "surface": tags.get("surface") or None,
                "bridge": tags.get("bridge") or None,
                "geom": [[round(x, 2), round(y, 2)] for x, y in run],
                "src": ["osm"] + (["naip"] if width_conf == "measured" else []),
                "conf": "measured",
                "field_conf": {"width_m": width_conf},
                "unknown": None if width_conf == "measured" else "lanes/shoulders not yet read per street",
            })
    return records


def build_buildings(osm_ways: list[dict], nodes: dict, corridor: wd.TownCorridor) -> list[dict]:
    records: list[dict] = []
    for way in osm_ways:
        tags = way["tags"]
        kind = tags.get("building")
        if not kind:
            continue
        pts = way_latlon(way, nodes)
        if len(pts) < 3:
            continue
        utm_pts = [geo.utm_project(lat, lon) for lat, lon in pts]
        cx = sum(p[0] for p in utm_pts) / len(utm_pts)
        cy = sum(p[1] for p in utm_pts) / len(utm_pts)
        in_corridor = corridor.contains(cx, cy)
        sx, sy = geo.utm_to_scene(cx, cy)
        in_terrain = (TERRAIN_RECT[0] <= sx <= TERRAIN_RECT[1]
                      and TERRAIN_RECT[2] <= sy <= TERRAIN_RECT[3])
        if not (in_corridor or in_terrain):
            continue
        levels = tags.get("building:levels")
        record = {
            "id": f"osm/way/{way['id']}",
            "kind": kind,
            "name": tags.get("name") or None,
            "levels": int(levels) if str(levels or "").isdigit() else 1,
            "levels_src": "osm" if str(levels or "").isdigit() else "default",
            "roof": None,
            "roof_conf": "unknown",
            "wall": None,
            "appearance_conf": "unknown",
            "geom": [[round(x, 2), round(y, 2)] for x, y in utm_pts],
            "src": ["osm"],
            "conf": "measured",
            "unknown": "roof shape and colours need lidar + a photo",
        }
        if in_terrain and not in_corridor:
            # Tier2 scatter footprint (placed in the GLB, outside the corridor);
            # dressing stays corridor-scoped, so it filters on this marker.
            record["scope"] = "terrain"
        records.append(record)
    return records


def _poly_intersects_rect(poly, rect) -> bool:
    """True if a scene-frame ring touches rect (xmin, xmax, ymin, ymax)."""
    x0, x1, y0, y1 = rect
    if any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in poly):
        return True

    def seg_hits(a, b):  # Liang-Barsky clip of segment a-b against rect
        dx, dy = b[0] - a[0], b[1] - a[1]
        t0, t1 = 0.0, 1.0
        for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
            if p == 0:
                if q < 0:
                    return False
            else:
                t = q / p
                if p < 0:
                    if t > t1:
                        return False
                    t0 = max(t0, t)
                else:
                    if t < t0:
                        return False
                    t1 = min(t1, t)
        return True

    n = len(poly)
    return any(seg_hits(poly[i], poly[(i + 1) % n]) for i in range(n))


def build_snapshot_buildings(existing_ids: set[str]) -> list[dict]:
    """Snapshot footprints the raw extract never carried (east-tail ways
    absent from the .osm as way elements at all), admitted when their
    polygon intersects TERRAIN_RECT. Appended after build_buildings
    records so existing order/bytes are untouched; every record is
    scope="terrain" so the dressing shield (terrain/glb excluded
    in main) keeps dressing.json byte-identical."""
    snap_path = ROOT / "data/rogersville_osm.json"
    if not snap_path.exists():
        return []
    records: list[dict] = []
    for rec in json.loads(snap_path.read_text(encoding="utf-8"))["buildings"]:
        rid = f"osm/way/{rec['id']}"
        if rid in existing_ids:
            continue
        utm_pts = [geo.utm_project(float(lat), float(lon)) for lat, lon in rec["coords"]]
        if len(utm_pts) < 3:
            continue
        scene = [geo.utm_to_scene(x, y) for x, y in utm_pts]
        if not _poly_intersects_rect(scene, TERRAIN_RECT):
            continue
        records.append({
            "id": rid,
            "kind": rec.get("kind") or "yes",
            "name": rec.get("name") or None,
            "levels": int(rec.get("levels") or 1),
            "levels_src": "default",
            "roof": None,
            "roof_conf": "unknown",
            "wall": None,
            "appearance_conf": "unknown",
            "geom": [[round(x, 2), round(y, 2)] for x, y in utm_pts],
            "src": ["osm"],
            "conf": "measured",
            "unknown": "roof shape and colours need lidar + a photo",
            "scope": "terrain",
        })
    return records


# GLB-only authored masses (GHOST_RESIDUAL_66 class B): (bbox centre, kind,
# id, GLB component). Kinds are build_buildings' OSM building= vocabulary:
# the UMC at 51 Turner Lindsey Rd is authored in blender_scene at
# (1110,-1088) 18x26m ("church"); the SWWest NE house at (60,-1820) is a
# 1-storey house ("house", SWWestProps_Details roof quads). Unmatched ghost
# masses fall back to kind "yes" (OSM unspecified, the dominant kind here).
# NOTE: this centre is a matcher for the actual GLB mass (within 5 m) and
# must stay at (1110,-1088) or the record loses its id/kind. The gameplay
# church placement was relocated west off Turner Lane in
# tools/build_layout_corridor.py; the old mass is cut at runtime by the
# layout mapClearBoxes entry until the Blender map is rebuilt.
GLB_AUTHORED = (
    ((1110.0, -1088.0), "church", "glb/authored/umc-51-turner-lindsey",
     "Tier1_Skate_Plazas_And_Pads"),
    ((60.0, -1820.0), "house", "glb/authored/swwest-ne-house",
     "SWWestProps_Details"),
)


def _pip(pt, poly) -> bool:
    x, y = pt
    inside = False
    for (xi, yi), (xj, yj) in zip(poly, poly[1:] + poly[:1]):
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
    return inside


def _poly_edges(poly):
    edges = list(zip(poly, poly[1:]))
    if poly and poly[0] != poly[-1]:
        edges.append((poly[-1], poly[0]))
    return edges


def _poly_dist(a, b) -> float:
    """Polygon distance; 0 when touching, crossing, or one contains the other
    (the audit script's seg-seg-only distance misses containment, which is
    how GHOST_RESIDUAL_66 class C reads as ghosts: both rects lie inside
    their exported footprints)."""
    d = min(_seg_seg(p, q, r, s)[0] for p, q in _poly_edges(a)
            for r, s in _poly_edges(b))
    if d == 0.0 or _pip(a[0], b) or _pip(b[0], a):
        return 0.0
    return d


def _hull(pts) -> list:
    """Monotone-chain convex hull (no repeated closing point)."""
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def build_glb_buildings(existing_records: list[dict]) -> list[dict]:
    """Footprints for GLB collision rects >10 m from every exported footprint
    (containment-aware), one hullled record per touching-rect mass, appended
    after the snapshot records with scope="glb"; main() shields glb records
    out of dressing like terrain, so dressing.json stays byte-identical
    (derived driveways to these masses are a follow-up, not this round).
    Levels default to 1: a component rect's height is its roof-quad span
    (2.2-2.6 m), not a storey count. conf="unknown" with src=[] because no
    allowed source carries these footprints (src must name an entry in
    data/sources.json, and OSM has none here)."""
    rects_path = ROOT / "web" / "blender_buildings.json"
    if not rects_path.exists():
        return []
    rects = [[tuple(map(float, p)) for p in r]
             for r in json.loads(rects_path.read_text(encoding="utf-8"))["rects"]
             if len(r) >= 3]
    cell = 50.0

    def bucket_keys(poly, pad):
        x0 = min(p[0] for p in poly) - pad; x1 = max(p[0] for p in poly) + pad
        y0 = min(p[1] for p in poly) - pad; y1 = max(p[1] for p in poly) + pad
        return [(ix, iy) for ix in range(int(x0 // cell), int(x1 // cell) + 1)
                for iy in range(int(y0 // cell), int(y1 // cell) + 1)]

    polys, grid = [], {}
    for rec in existing_records:
        poly = [geo.utm_to_scene(float(x), float(y)) for x, y in rec["geom"]]
        if len(poly) < 3:
            continue
        idx = len(polys)
        polys.append(poly)
        for key in bucket_keys(poly, 10.0):
            grid.setdefault(key, []).append(idx)
    ghosts = []
    for rect in rects:
        cand = set()
        for key in bucket_keys(rect, 10.0):
            cand.update(grid.get(key, ()))
        if all(_poly_dist(rect, polys[i]) > 10.0 for i in cand):
            ghosts.append(rect)
    parent = list(range(len(ghosts)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def bbox(poly):
        return (min(p[0] for p in poly), max(p[0] for p in poly),
                min(p[1] for p in poly), max(p[1] for p in poly))

    boxes = [bbox(r) for r in ghosts]
    for i, a in enumerate(ghosts):
        for j in range(i + 1, len(ghosts)):
            ba, bb = boxes[i], boxes[j]
            # interval gap <= 0.5 on both axes (overlap counts as gap <= 0)
            if (max(ba[0], bb[0]) - min(ba[1], bb[1]) <= 0.5
                    and max(ba[2], bb[2]) - min(ba[3], bb[3]) <= 0.5
                    and _poly_dist(a, ghosts[j]) <= 0.5):
                parent[find(j)] = find(i)
    groups: dict[int, list] = {}
    for i, rect in enumerate(ghosts):
        groups.setdefault(find(i), []).append(rect)
    records = []
    for group in groups.values():
        hull = _hull([p for rect in group for p in rect])
        if len(hull) < 3:
            continue
        cx = (min(p[0] for p in hull) + max(p[0] for p in hull)) / 2
        cy = (min(p[1] for p in hull) + max(p[1] for p in hull)) / 2
        kind, rid, component = "yes", f"glb/rect/{round(cx):.0f}_{round(cy):.0f}", None
        near = min(GLB_AUTHORED, key=lambda a: math.hypot(cx - a[0][0], cy - a[0][1]))
        if math.hypot(cx - near[0][0], cy - near[0][1]) <= 5.0:
            kind, rid, component = near[1], near[2], near[3]
        geom = [[round(x, 2), round(y, 2)]
                for x, y in (geo.scene_to_utm(px, py) for px, py in hull)]
        geom.append(geom[0])  # close the ring like the OSM way geoms
        records.append({
            "id": rid,
            "kind": kind,
            "name": None,
            "levels": 1,
            "levels_src": "default",
            "roof": None,
            "roof_conf": "unknown",
            "wall": None,
            "appearance_conf": "unknown",
            "geom": geom,
            "src": [],
            "conf": "unknown",
            "unknown": "no OSM or snapshot footprint; footprint is the GLB "
                       "collision-rect hull (roof projection incl. overhang); "
                       "roof shape and colours need lidar + a photo",
            "scope": "glb",
            "glb_component": component,
        })
    records.sort(key=lambda r: r["id"])
    return records


# Backdrop extent (scene frame): the shipped road-data bbox. Named-river
# centrelines are clipped inside it so they can never expand town.bounds
# (the player clamp derives from roads+water+buildings) past the roads.
BACKDROP_RECT = (-4937.0, 7501.0, -7613.0, 9823.0)
# The big named water around Rogersville. None of these centrelines enters
# the town corridor or TERRAIN_RECT (measured 2026-12-19 against OSM:
# Tennessee River centreline ~2.0 km south-west of the terrain rect, Elk
# River ~2.3 km south-east, Second Creek ~2.8 km west), so the corridor
# centroid rule in build_water dropped them whole. Their real in-backdrop
# reaches are appended from the Blender-lane OSM snapshot
# (data/rogersville_osm.json, same OSM source, wider 8.2 km extract),
# clipped to BACKDROP_RECT and Douglas-Peucker simplified. Wheeler Lake
# (the Tennessee River impoundment, OSM relation 1744778) is the one big
# water surface that does enter TERRAIN_RECT: its shoreline ring is
# clipped there, matching the Blender map's Water_Wheeler_Lake clip.
RIVER_NAMES = ("Elk River", "Tennessee River", "Second Creek")
WHEELER_RELATION = 1744778


def _clip_line_to_rect(pts, rect):
    """Polyline -> runs inside rect (Liang-Barsky per segment)."""
    x0, x1, y0, y1 = rect
    runs, cur = [], []
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t0, t1, ok = 0.0, 1.0, True
        for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]),
                     (-dy, a[1] - y0), (dy, y1 - a[1])):
            if abs(p) < 1e-12:
                if q < 0:
                    ok = False
            else:
                t = q / p
                if p < 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
        if not ok or t0 > t1:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
            continue
        p0 = (a[0] + dx * t0, a[1] + dy * t0)
        p1 = (a[0] + dx * t1, a[1] + dy * t1)
        if cur and math.hypot(cur[-1][0] - p0[0], cur[-1][1] - p0[1]) > 0.01:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
        if not cur:
            cur = [p0]
        cur.append(p1)
    if len(cur) > 1:
        runs.append(cur)
    return runs


def _clip_ring_to_rect(ring, rect):
    """Polygon ring -> ring clipped to rect (Sutherland-Hodgman)."""
    out = list(ring)
    for axis, bound, keep_ge in ((0, rect[0], True), (0, rect[1], False),
                                 (1, rect[2], True), (1, rect[3], False)):
        clipped = []
        prev = out[-1] if out else None
        prev_in = prev is not None and (
            prev[axis] >= bound if keep_ge else prev[axis] <= bound)
        for cur in out:
            cur_in = cur[axis] >= bound if keep_ge else cur[axis] <= bound
            if cur_in != prev_in:
                t = (bound - prev[axis]) / (cur[axis] - prev[axis])
                clipped.append((prev[0] + (cur[0] - prev[0]) * t,
                                prev[1] + (cur[1] - prev[1]) * t))
            if cur_in:
                clipped.append(cur)
            prev, prev_in = cur, cur_in
        out = clipped
        if not out:
            break
    return out


def _simplify(pts, tol):
    """Douglas-Peucker; endpoints always kept."""
    if len(pts) <= 2:
        return list(pts)
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        d, _ = max((_pt_seg(pts[k], pts[i], pts[j])[0], k)
                   for k in range(i + 1, j))
        k = max(range(i + 1, j),
                key=lambda m: _pt_seg(pts[m], pts[i], pts[j])[0])
        if d > tol:
            keep[k] = True
            stack.append((i, k))
            stack.append((k, j))
    return [p for p, k in zip(pts, keep) if k]


def build_river_water() -> list[dict]:
    """Named-river reaches + Wheeler Lake surface from the OSM snapshot.

    Appended after the corridor records so existing water records keep
    their order and bytes. Geometry is real OSM only, clipped to the
    backdrop/terrain rects above; nothing is invented to fill the map.
    """
    snap_path = ROOT / "data" / "rogersville_osm.json"
    if not snap_path.exists():
        return []
    snap = json.loads(snap_path.read_text(encoding="utf-8"))
    records: list[dict] = []
    for entry in snap.get("water", []):
        name = entry.get("name") or ""
        coords = entry.get("coords") or []
        if len(coords) < 2:
            continue
        scene = [geo.latlon_to_meters(lat, lon, geo.PROJECT_ORIGIN_LAT,
                                      geo.PROJECT_ORIGIN_LON)
                 for lat, lon in coords]
        if name in RIVER_NAMES and not entry.get("is_polygon"):
            runs = _clip_line_to_rect(scene, BACKDROP_RECT)
            for k, run in enumerate(runs):
                run = _simplify(run, 8.0)
                if len(run) < 2:
                    continue
                records.append({
                    "id": f"osm/way/{entry['id']}"
                          + (f"#{k}" if len(runs) > 1 else ""),
                    "kind": "water_line",
                    "name": name,
                    "water": "river",
                    "geom": [[round(x, 2), round(y, 2)] for x, y in
                             (geo.scene_to_utm(px, py) for px, py in run)],
                    "src": ["osm"],
                    "conf": "measured",
                    "scope": "backdrop",
                })
        elif entry.get("id") == WHEELER_RELATION and entry.get("is_polygon"):
            ring = scene[:-1] if scene[0] == scene[-1] else scene
            clipped = _clip_ring_to_rect(ring, TERRAIN_RECT)
            if len(clipped) < 3:
                continue
            area = abs(sum(
                clipped[i][0] * clipped[(i + 1) % len(clipped)][1]
                - clipped[(i + 1) % len(clipped)][0] * clipped[i][1]
                for i in range(len(clipped))) / 2)
            if area < 10000:  # shoreline slivers outside the lake arm
                continue
            ring = _simplify(clipped + [clipped[0]], 4.0)
            records.append({
                "id": f"osm/relation/{WHEELER_RELATION}",
                "kind": "water_area",
                "name": "Wheeler Lake",
                "water": "river",
                "geom": [[round(x, 2), round(y, 2)] for x, y in
                         (geo.scene_to_utm(px, py) for px, py in ring)],
                "src": ["osm"],
                "conf": "measured",
                "scope": "terrain",
            })
    return records


def build_water(osm_ways: list[dict], nodes: dict, corridor: wd.TownCorridor) -> list[dict]:
    records: list[dict] = []
    for way in osm_ways:
        tags = way["tags"]
        is_area = tags.get("natural") == "water" or tags.get("water") is not None
        is_line = tags.get("waterway") is not None
        if not (is_area or is_line):
            continue
        pts = way_latlon(way, nodes)
        if len(pts) < 2:
            continue
        utm_pts = [geo.utm_project(lat, lon) for lat, lon in pts]
        cx = sum(p[0] for p in utm_pts) / len(utm_pts)
        cy = sum(p[1] for p in utm_pts) / len(utm_pts)
        if not corridor.contains(cx, cy):
            continue
        records.append({
            "id": f"osm/way/{way['id']}",
            "kind": "water_area" if is_area else "water_line",
            "name": tags.get("name") or None,
            "water": tags.get("water") or tags.get("waterway") or tags.get("natural") or "water",
            "geom": [[round(x, 2), round(y, 2)] for x, y in utm_pts],
            "src": ["osm"],
            "conf": "measured",
        })
    return records


def build_limits(census_path: Path) -> dict:
    doc = wd.load_json(census_path)
    rings = wd._rings_from_geojson(doc)  # same projection as the corridor test
    return {
        "crs": "EPSG:26916",
        "built": BUILT,
        "generator": GENERATOR,
        "records": [{
            "id": "census/place/0166216" + (f"#{k}" if len(rings) > 1 else ""),
            "kind": "town_limits",
            "name": "Rogersville, AL",
            "geom": [[round(x, 2), round(y, 2)] for x, y in ring],
            "src": ["census_tigerweb"],
            "conf": "measured",
        } for k, ring in enumerate(rings)],
    }


# --- set dressing (scene-frame primitives for the Blender lane) ------------

def _pt_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    q = (ax + dx * t, ay + dy * t)
    return math.hypot(px - q[0], py - q[1]), q


def _seg_seg(p1, p2, p3, p4):
    """(dist, closest point on seg1, closest point on seg2)."""
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    d1, d2 = cross(p3, p4, p1), cross(p3, p4, p2)
    d3, d4 = cross(p1, p2, p3), cross(p1, p2, p4)
    if d1 * d2 < 0 and d3 * d4 < 0:
        # proper intersection: closest points coincide; midpoint is fine here
        # because dressing touches only need the gap measurement.
        return 0.0, p1, p1
    cands = []
    d, q = _pt_seg(p1, p3, p4); cands.append((d, p1, q))
    d, q = _pt_seg(p2, p3, p4); cands.append((d, p2, q))
    d, q = _pt_seg(p3, p1, p2); cands.append((d, q, p3))
    d, q = _pt_seg(p4, p1, p2); cands.append((d, q, p4))
    return min(cands, key=lambda c: c[0])


class _SegGrid:
    """100 m-cell bucket index over segments, for near-neighbour queries."""

    def __init__(self, cell=100.0):
        self.cell = cell
        self.buckets: dict[tuple[int, int], list[int]] = {}
        self.segs: list = []

    def add(self, a, b, payload):
        idx = len(self.segs)
        self.segs.append((a, b, payload))
        x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1]))
        for ix in range(int(x0 // self.cell), int(x1 // self.cell) + 1):
            for iy in range(int(y0 // self.cell), int(y1 // self.cell) + 1):
                self.buckets.setdefault((ix, iy), []).append(idx)

    def candidates(self, x0, y0, x1, y1):
        seen = set()
        for ix in range(int(x0 // self.cell), int(x1 // self.cell) + 1):
            for iy in range(int(y0 // self.cell), int(y1 // self.cell) + 1):
                seen.update(self.buckets.get((ix, iy), ()))
        return [self.segs[i] for i in seen]


def _osm_points_by_tag(path: Path, wanted: dict[tuple[str, str], str]):
    """{type: [(node_id, lat, lon)]} for nodes carrying any wanted k=v tag."""
    out: dict[str, list] = {t: [] for t in wanted.values()}
    for _, elem in ET.iterparse(path, events=("end",)):
        if elem.tag.rsplit("}", 1)[-1] != "node":
            continue
        tags = {t.get("k"): t.get("v") for t in elem.findall("tag")}
        for (k, v), typ in wanted.items():
            if tags.get(k) == v:
                try:
                    out[typ].append((int(elem.get("id", "0")),
                                     float(elem.get("lat")), float(elem.get("lon"))))
                except (TypeError, ValueError):
                    pass
        elem.clear()
    return out


def build_dressing(osm_path: Path, nodes: dict, ways: list[dict],
                   road_records: list[dict], building_records: list[dict],
                   corridor: wd.TownCorridor) -> tuple[dict, dict]:
    """Set-dressing primitives in SCENE metres (the Blender lane's frame).

    Scope: the town corridor, same clip as every other collection.
    Rules (all geometry derived from OSM tags or the rules below, nothing
    scattered):
    * driveway (tagged): OSM highway=service + service=driveway ways,
      emitted only when the polyline touches a corridor road centreline
      (<=1 m). If it stops 1-40 m short of the nearest footprint, its nearer
      end is extended to the footprint edge (conf=estimated for that record);
      farther than 40 m from every footprint it is dropped.
    * driveway (derived): a corridor building (kind != roof) not touched by
      a tagged driveway whose nearest corridor road centreline is 2-40 m
      from its footprint edge gets the shortest edge->centreline connector.
      Flagged derived=true, conf=estimated.
    * fence: OSM barrier=fence ways.
    * mailbox/hydrant/bin: OSM nodes tagged amenity=post_box /
      emergency=fire_hydrant / amenity=waste_basket (absent types emit none).
    Distances are measured in UTM; output points are converted with
    geo.utm_to_scene and rounded to 2 dp like the other collections.
    """
    road_highways = {"residential", "tertiary", "secondary", "primary", "trunk",
                     "trunk_link", "unclassified", "living_street", "service"}
    raw_by_id = {w["id"]: w for w in ways}

    def to_scene(utm_pts):
        return [[round(x, 2), round(y, 2)]
                for x, y in (geo.utm_to_scene(px, py) for px, py in utm_pts)]

    def utm_way_pts(way):
        return [geo.utm_project(lat, lon) for lat, lon in way_latlon(way, nodes)]

    def in_corridor(utm_pts):
        if not utm_pts:
            return False
        cx = sum(p[0] for p in utm_pts) / len(utm_pts)
        cy = sum(p[1] for p in utm_pts) / len(utm_pts)
        return corridor.contains(cx, cy)

    # Road centreline segments (corridor records; driveway/service parking
    # aisles are not valid driveway endpoints).
    road_grid = _SegGrid()
    for rec in road_records:
        if rec.get("scope") != "corridor":
            continue
        wid = int(rec["id"].split("/")[-1].split("#")[0])
        raw = raw_by_id.get(wid)
        if raw is None or raw["tags"].get("highway") not in road_highways:
            continue
        if raw["tags"].get("service") in ("driveway", "drive-through", "parking_aisle"):
            continue
        pts = [tuple(p) for p in rec["geom"]]
        for a, b in zip(pts, pts[1:]):
            road_grid.add(a, b, rec["id"])

    # Building footprint edges + index.
    buildings = []  # (id, kind, ring pts)
    bld_grid = _SegGrid()
    for rec in building_records:
        ring = [tuple(p) for p in rec["geom"]]
        if len(ring) < 3:
            continue
        idx = len(buildings)
        buildings.append((rec["id"], rec.get("kind"), ring))
        edges = list(zip(ring, ring[1:]))
        if ring[0] != ring[-1]:
            edges.append((ring[-1], ring[0]))
        for a, b in edges:
            bld_grid.add(a, b, idx)

    def nearest_to_grid(grid, segs, pad):
        """(dist, q_on_query, q_on_grid_seg, payload) for query segments."""
        best = None
        for a, b in segs:
            x0 = min(a[0], b[0]) - pad; x1 = max(a[0], b[0]) + pad
            y0 = min(a[1], b[1]) - pad; y1 = max(a[1], b[1]) + pad
            for ga, gb, payload in grid.candidates(x0, y0, x1, y1):
                d, q1, q2 = _seg_seg(a, b, ga, gb)
                if best is None or d < best[0]:
                    best = (d, q1, q2, payload)
        return best

    records: list[dict] = []
    stats: collections.Counter = collections.Counter()
    touched_buildings: set[str] = set()

    # (a) Tagged driveways.
    width_by_way = {}
    for rec in road_records:
        base = rec["id"].split("#")[0]
        width_by_way.setdefault(base, rec.get("width_m"))
    for way in ways:
        tags = way["tags"]
        if tags.get("highway") != "service" or tags.get("service") != "driveway":
            continue
        utm_pts = utm_way_pts(way)
        if len(utm_pts) < 2 or not in_corridor(utm_pts):
            stats["driveway_tagged_scope_out"] += 1
            continue
        segs = list(zip(utm_pts, utm_pts[1:]))
        rd = nearest_to_grid(road_grid, segs, 2.0)
        bd = nearest_to_grid(bld_grid, segs, 2.0)
        if rd is None or rd[0] > 1.0:
            stats["driveway_tagged_rejected_no_road"] += 1
            continue
        if bd is None or bd[0] > 40.0:
            stats["driveway_tagged_rejected_no_building_far"] += 1
            continue
        bid = buildings[bd[3]][0]
        touched_buildings.add(bid)
        width = width_by_way.get(f"osm/way/{way['id']}")
        if width is None and str(tags.get("width", "")).replace(".", "", 1).isdigit():
            width = float(tags["width"])
        conf = "measured"
        if bd[0] > 1.0:
            # Tagged way reaches the road but stops short of the footprint
            # (common in OSM): extend its nearer end to the footprint edge.
            bpt = bd[2]
            if math.hypot(utm_pts[0][0] - bpt[0], utm_pts[0][1] - bpt[1]) <= \
                    math.hypot(utm_pts[-1][0] - bpt[0], utm_pts[-1][1] - bpt[1]):
                utm_pts = [bpt] + utm_pts
            else:
                utm_pts = utm_pts + [bpt]
            conf = "estimated"
            stats["driveway_tagged_extended"] += 1
        rec = {
            "id": f"osm/way/{way['id']}",
            "type": "driveway",
            "geom": to_scene(utm_pts),
            "width_m": width,
            "material_hint": tags.get("surface"),
            "building": bid,
            "road": rd[3],
            "src": ["osm"],
            "conf": conf,
        }
        if conf == "estimated":
            rec["extended"] = True
        records.append(rec)
        stats["driveway_tagged"] += 1

    # (b) Derived connectors for untouched lots, 2-40 m from a corridor road.
    drive_segs_by_bldg = _SegGrid()
    for rec in records:
        pts = [tuple(geo.scene_to_utm(x, y)) for x, y in rec["geom"]]
        for a, b in zip(pts, pts[1:]):
            drive_segs_by_bldg.add(a, b, rec["building"])
    for bid, kind, ring in buildings:
        if kind == "roof":
            stats["derived_skipped_roof_kind"] += 1
            continue
        edges = list(zip(ring, ring[1:]))
        if ring[0] != ring[-1]:
            edges.append((ring[-1], ring[0]))
        if bid in touched_buildings:
            continue
        near = nearest_to_grid(drive_segs_by_bldg, edges, 2.0)
        if near is not None and near[0] <= 1.0:
            touched_buildings.add(bid)
            continue
        rd = nearest_to_grid(road_grid, edges, 42.0)
        if rd is None or not (2.0 < rd[0] <= 40.0):
            stats["derived_skipped_no_road_in_range"] += 1
            continue
        # rd[1] is on the building edge seg, rd[2] on the road centreline.
        records.append({
            "id": f"derived:{bid}@{rd[3]}",
            "type": "driveway",
            "geom": to_scene([rd[1], rd[2]]),
            "width_m": None,
            "material_hint": "gravel",
            "building": bid,
            "road": rd[3],
            "derived": True,
            "src": ["osm"],
            "conf": "estimated",
        })
        stats["driveway_derived"] += 1

    # (c) Fences from tagged ways.
    for way in ways:
        if way["tags"].get("barrier") != "fence":
            continue
        utm_pts = utm_way_pts(way)
        if len(utm_pts) < 2 or not in_corridor(utm_pts):
            stats["fence_scope_out"] += 1
            continue
        records.append({
            "id": f"osm/way/{way['id']}",
            "type": "fence",
            "geom": to_scene(utm_pts),
            "width_m": None,
            "material_hint": way["tags"].get("fence_type") or way["tags"].get("material"),
            "src": ["osm"],
            "conf": "measured",
        })
        stats["fence"] += 1

    # (d) Tagged point props (nodes only in source data).
    by_tag = _osm_points_by_tag(osm_path, {
        ("amenity", "post_box"): "mailbox",
        ("emergency", "fire_hydrant"): "hydrant",
        ("amenity", "waste_basket"): "bin",
    })
    for typ, pts_found in by_tag.items():
        for nid, lat, lon in pts_found:
            utm = geo.utm_project(lat, lon)
            if not corridor.contains(utm[0], utm[1]):
                stats[f"{typ}_scope_out"] += 1
                continue
            records.append({
                "id": f"osm/node/{nid}",
                "type": typ,
                "geom": to_scene([utm]),
                "width_m": None,
                "material_hint": None,
                "src": ["osm"],
                "conf": "measured",
            })
            stats[typ] += 1

    records.sort(key=lambda r: (r["type"], r["id"]))
    doc = {
        "schema": 1,
        "crs": "project-scene-metres (legacy scene frame; geo.utm_to_scene of UTM)",
        "scope": "town corridor (Census place polygon + buffered roads), as other collections",
        "generator": GENERATOR,
        "records": records,
    }
    return doc, stats


def enrich_businesses(businesses_path: Path, ways_by_tag_name: dict[str, list[dict]],
                      element_ids: set[tuple[str, int]] | None = None,
                      all_names: set[str] | None = None) -> list[str]:
    """Validate the authored business list; report unresolved identities.

    A record resolves by position (lat/lon), by numeric OSM id present in
    the snapshot, or by name_match naming any OSM element (way, relation or
    tagged node)."""
    issues: list[str] = []
    doc = wd.load_json(businesses_path)
    known_signs = {p.name for p in (ROOT / "assets" / "textures" / "signs").glob("*.png")}
    names = all_names if all_names is not None else set(ways_by_tag_name)
    for record in doc.get("records", []):
        rid = record.get("id", "?")
        has_position = (isinstance(record.get("lat"), (int, float))
                        and isinstance(record.get("lon"), (int, float)))
        id_match = re.fullmatch(r"osm/(node|way|relation)/(\d+)", rid or "")
        resolves_by_id = bool(id_match and element_ids
                              and (id_match.group(1), int(id_match.group(2))) in element_ids)
        if not has_position and not resolves_by_id and not record.get("name_match"):
            issues.append(f"{rid}: no position, name, or OSM id to resolve it by")
        if record.get("sign_png") and record["sign_png"] not in known_signs:
            issues.append(f"{rid}: sign_png {record['sign_png']} is not in assets/textures/signs")
        if (record.get("conf") != "unknown" and record.get("kind") not in
                ("park", "townhall", "library", "school", "church", "cemetery",
                 "state_park")):
            if record.get("game_name") == record.get("name_real") and not record.get("name_policy"):
                issues.append(f"{rid}: a business needs an original game_name, not the real name")
        if (not has_position and not resolves_by_id and record.get("name_match")
                and record["name_match"].lower() not in names):
            issues.append(f"{rid}: no OSM element is named {record['name_match']!r}")
    return issues


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--osm", default=str(ROOT / "data" / "raw" / "osm_rogersville_2026-12-12.osm"))
    ap.add_argument("--census", default=str(ROOT / "data" / "raw" / "census_place_0166216.geojson"))
    ap.add_argument("--out", default=str(ROOT / "data" / "world"))
    args = ap.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    nodes, ways, relations, node_names = parse_osm(Path(args.osm))
    osm_roads = []
    ways_by_tag_name: dict[str, list[dict]] = {}
    for way in ways:
        tags = way["tags"]
        if tags.get("highway"):
            osm_roads.append({"id": way["id"], "way": way, "tags": tags,
                              "pts": way_latlon(way, nodes)})
        name = tags.get("name")
        if name:
            ways_by_tag_name.setdefault(name.lower(), []).append(way)

    corridor = wd.TownCorridor.load(ROOT, [
        {"name": r["tags"].get("name") or "", "coords": r["pts"]} for r in osm_roads
    ])

    building_records = build_buildings(ways, nodes, corridor)
    # Raw-extract gaps (see build_snapshot_buildings): snapshot footprints
    # appended last so existing building records keep order and bytes.
    building_records += build_snapshot_buildings({r["id"] for r in building_records})
    # GLB-only authored masses (no OSM/snapshot footprint): appended last so
    # every existing building record keeps order and bytes.
    building_records += build_glb_buildings(building_records)

    collections = {
        "town_limits": build_limits(Path(args.census)),
        "roads": {
            "crs": geo.PROJECT_CRS,
            "built": BUILT,
            "generator": GENERATOR,
            "origin": {"utm_e": geo.PROJECT_ORIGIN_UTM[0], "utm_n": geo.PROJECT_ORIGIN_UTM[1]},
            "records": build_roads(osm_roads, corridor),
        },
        "buildings": {
            "crs": geo.PROJECT_CRS,
            "built": BUILT,
            "generator": GENERATOR,
            "records": building_records,
        },
        "water": {
            "crs": geo.PROJECT_CRS,
            "built": BUILT,
            "generator": GENERATOR,
            "records": build_water(ways, nodes, corridor) + build_river_water(),
        },
    }

    source_ids = wd.load_sources(ROOT)
    items, override_problems = wd.load_overrides(ROOT, source_ids)
    if override_problems:
        print("override problems:\n  " + "\n  ".join(override_problems))
    applied = 0
    for name, doc in collections.items():
        doc["records"], missing = wd.apply_overrides(doc["records"], items, name)
        applied += sum(1 for r in doc["records"] if r.get("overrides"))
        if missing:
            print(f"{name}: overrides with no record: {', '.join(missing)}")
        wd.validate_collection(doc, name, source_ids)
        (out / f"{name}.json").write_text(
            json.dumps(doc, separators=(",", ":")), encoding="utf-8")

    # Scene-frame dressing primitives (own schema, not a UTM collection, so
    # it bypasses validate_collection like the authored businesses list).
    # Dressing is corridor-scoped: terrain/glb-only buildings must not extend
    # a tagged driveway or spawn a derived one (that would change
    # dressing.json). Driveways to GLB-only masses are a follow-up.
    corridor_buildings = [r for r in collections["buildings"]["records"]
                          if r.get("scope") not in ("terrain", "glb")]
    dressing_doc, dressing_stats = build_dressing(
        Path(args.osm), nodes, ways,
        collections["roads"]["records"], corridor_buildings, corridor)
    (out / "dressing.json").write_text(
        json.dumps(dressing_doc, separators=(",", ":")), encoding="utf-8")
    print("dressing:", dict(sorted(dressing_stats.items())))

    element_ids = ({("node", i) for i in nodes}
                   | {("way", w["id"]) for w in ways}
                   | {("relation", r["id"]) for r in relations})
    all_names = (set(ways_by_tag_name)
                 | {r["tags"]["name"].lower() for r in relations if r["tags"].get("name")}
                 | {n.lower() for n in node_names.values()})
    business_issues = enrich_businesses(ROOT / "data" / "world" / "businesses.json",
                                        ways_by_tag_name, element_ids, all_names)
    report = {
        "built": BUILT,
        "generator": GENERATOR,
        "crs": geo.PROJECT_CRS,
        "origin": {"utm_e": geo.PROJECT_ORIGIN_UTM[0], "utm_n": geo.PROJECT_ORIGIN_UTM[1],
                   "lat": geo.PROJECT_ORIGIN_LAT, "lon": geo.PROJECT_ORIGIN_LON},
        "counts": {**{name: len(doc["records"]) for name, doc in collections.items()},
                   "dressing": len(dressing_doc["records"])},
        "overrides_applied": applied,
        "osm_elements": {"nodes": len(nodes), "ways": len(ways), "relations": len(relations)},
        "business_issues": business_issues,
        "unfilled": ["driveways.json", "trees.json", "props.json", "lots.json"],
        "note": "driveways/trees/props/lots are filled by the NAIP and lidar collectors; "
                "they stay absent (not guessed) until those run.",
    }
    (out / "build_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], indent=2))
    if business_issues:
        print("business issues:\n  " + "\n  ".join(business_issues))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
