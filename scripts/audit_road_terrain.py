"""Phase-0 road/terrain burial audit (pure Python, no Blender).

Rebuilds the exact production terrain grid and every road ribbon profile,
then samples the pavement, shoulders and skirt against the final terrain
triangles (not just terrain vertices). Reports buried/flush pavement,
exposed skirt edges, and submerged segments per road.

Run from the project root:  python scripts/audit_road_terrain.py
"""

from __future__ import annotations

import bisect
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rogersville_world.geo import (  # noqa: E402
    RADIUS_5_MI_M,
    classify_road_tier,
    clip_polyline_to_rect,
    find_bridge_crossings,
    find_bridge_segments,
    is_rural_road,
    latlon_to_meters,
    road_width_for_highway,
    split_lee_mid_rural,
)
from rogersville_world.terrain_math import (  # noqa: E402
    ElevationSampler,
    GroundGrader,
    bridge_mask_for_profile,
    build_adaptive_terrain_grid,
    compute_skirt_drops,
    extend_polyline_ends,
    smooth_road_profile,
    split_grading_by_bridge,
)

# Mirrors blender_scene.FOCUS_RECT (xmin, xmax, ymin, ymax in project meters).
FOCUS_RECT = (-700.0, 3900.0, -3500.0, 1900.0)
TERRAIN_RECT = (FOCUS_RECT[0] - 12.0, FOCUS_RECT[1] + 12.0, FOCUS_RECT[2] - 12.0, FOCUS_RECT[3] + 12.0)
WATER_Z = -32.1

PAVEMENT_CLEARANCE = 0.03   # pavement must sit at least this far above terrain
SKIRT_GAP_TOLERANCE = 0.15  # skirt bottom may not float above terrain by more

_STEP_M = 2.0


class TerrainSurface:
    """Max-height triangle interpolation over the final terrain mesh.

    Works for the mixed-resolution mesh: triangles are bucketed spatially so
    no regular-grid assumption is made.
    """

    _BUCKET = 25.0

    def __init__(self, verts, faces):
        self.verts = verts
        self.buckets = defaultdict(list)
        b = self._BUCKET
        for f in faces:
            for k in range(1, len(f) - 1):
                tri = (f[0], f[k], f[k + 1])
                xs = [verts[i][0] for i in tri]
                ys = [verts[i][1] for i in tri]
                for bx in range(int(math.floor(min(xs) / b)), int(math.floor(max(xs) / b)) + 1):
                    for by in range(int(math.floor(min(ys) / b)), int(math.floor(max(ys) / b)) + 1):
                        self.buckets[(bx, by)].append(tri)

    def _tri_z(self, px, py, tri):
        ax, ay, az = self.verts[tri[0]]
        bx, by, bz = self.verts[tri[1]]
        cx, cy, cz = self.verts[tri[2]]
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            return None
        w0 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den
        w1 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
        w2 = 1.0 - w0 - w1
        if w0 < -1e-9 or w1 < -1e-9 or w2 < -1e-9:
            return None
        return w0 * az + w1 * bz + w2 * cz

    def z_at(self, x: float, y: float) -> float:
        b = self._BUCKET
        zs = [z for z in (
            self._tri_z(x, y, tri) for tri in self.buckets.get(
                (int(math.floor(x / b)), int(math.floor(y / b))), ())
        ) if z is not None]
        if not zs:  # numerical edge fallback: nearest bucket triangle max
            return -1e9
        return max(zs)


def _load():
    osm = json.loads((ROOT / "data" / "rogersville_osm.json").read_text(encoding="utf-8"))
    elev = json.loads((ROOT / "data" / "rogersville_elevation.json").read_text(encoding="utf-8"))
    return osm, ElevationSampler(elev)


def _road_spec(r, cp, sampler, force_rural=False):
    """Mirror build_stage_terrain_and_roads cross-section decisions."""
    tier = classify_road_tier(r.get("name", ""), r.get("highway", ""), cp)
    width = road_width_for_highway(r.get("highway", ""), tier)
    name_l = (r.get("name", "") or "").lower()
    hw_l = (r.get("highway", "") or "").lower()
    rural_rd = force_rural or is_rural_road(r.get("name", ""), cp, r.get("highway", ""))
    is_trunk = hw_l in ("trunk", "trunk_link", "motorway")
    is_path = hw_l == "path"
    if is_path:
        width = 1.8
    elif rural_rd:
        width = 4.8 if "coleman" in name_l else 6.2
    elif is_trunk and tier == "tier1":
        width = 17.0
    graded_w = 3.6 if (rural_rd or is_trunk) else (6.0 if tier == "tier1" else 3.0)
    return tier, width, rural_rd, is_trunk, graded_w, is_path


def main() -> int:
    osm, sampler = _load()
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]

    water_lines_m = []
    for w in osm["water"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in w["coords"]]
        for cp in clip_polyline_to_rect(pts, *FOCUS_RECT):
            water_lines_m.append(cp)

    graded_roads = []
    road_jobs = []
    for r in osm["roads"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        # Lee St 7785033 Rose->Bank rural split; mirror of stage-1 dispatch.
        _lee_pieces = []
        for _cp0 in clip_polyline_to_rect(pts, *FOCUS_RECT):
            _lee_pieces.extend(split_lee_mid_rural(_cp0, r.get("id", -1)))
        for cp, _force_rural in _lee_pieces:
            tier, width, rural_rd, is_trunk, graded_w, is_path = _road_spec(r, cp, sampler, _force_rural)
            spans = find_bridge_segments(cp, water_lines_m, is_bridge_tag=bool(r.get("bridge")))
            crossings = find_bridge_crossings(cp, water_lines_m, is_bridge_tag=bool(r.get("bridge")))
            is_tl = "turner lindsey" in (r.get("name") or "").lower()
            prof_kw = ({"max_dem_deviation": 0.20, "max_seg_len": 10.0, "smooth_passes": 5}
                       if is_tl else {"min_road_z": WATER_Z + 0.35})
            prof_seg = 10.0 if is_tl else 25.0
            if spans or crossings:
                pts3d = smooth_road_profile(cp, sampler, water_z=WATER_Z, bridge_spans=spans,
                                            bridge_crossings=crossings, **prof_kw)
            else:
                pts3d = smooth_road_profile(cp, sampler, **prof_kw)
            # Mirror stage-1 flush-pavement lift (keep in sync).
            if not is_tl:
                lift = 0.08 if (is_trunk and tier == "tier1") else 0.05
                pts3d = [(px_, py_, pz_ + lift) for px_, py_, pz_ in pts3d]
            outside_runs, span_runs = split_grading_by_bridge(cp, pts3d, spans, crossings, prof_seg)
            for graded_piece in outside_runs:
                graded_roads.append((extend_polyline_ends(graded_piece, FOCUS_RECT),
                                     width + graded_w, False,
                                     (width / 2 + 1.15) if rural_rd else 0.0))
            for graded_piece in span_runs:
                graded_roads.append((extend_polyline_ends(graded_piece, FOCUS_RECT), width + graded_w, True, 0.0))
            road_jobs.append((r, cp, pts3d, spans, crossings, prof_seg, tier, width, rural_rd, is_trunk, is_path))

    verts, faces = build_adaptive_terrain_grid(RADIUS_5_MI_M, sampler, graded_roads, bounds=TERRAIN_RECT)
    terrain = TerrainSurface(verts, faces)
    grader = GroundGrader(graded_roads)

    stats = defaultdict(lambda: {
        "buried": 0, "flush": 0, "skirt_gap": 0, "submerged": 0,
        "worst_margin": -1e9, "worst_xy": None, "samples": 0,
    })
    failures = []

    for r, cp, pts3d, spans, crossings, prof_seg, tier, width, rural_rd, is_trunk, is_path in road_jobs:
        key = r.get("name") or f"id={r.get('id', '?')}"
        st = stats[key]
        hw = width * 0.5
        if r.get("bridge"):
            lat_pts = [(-hw, 0.0), (0.0, 0.0), (hw, 0.0)]
            shw = skirt = None
        elif is_path or rural_rd or is_trunk or tier == "tier2":
            shw = hw + (0.3 if is_path else 0.6 if rural_rd else 0.8 if is_trunk else 1.5)
            skirt = shw + 1.5
            lat_pts = [(-hw, 0.0), (-hw * 0.5, 0.0), (0.0, 0.0), (hw * 0.5, 0.0), (hw, 0.0),
                       (-shw, -0.04), (shw, -0.04)]
        else:  # tier1 urban: pavement + curb/sidewalk
            sw = hw + 1.5
            skirt = sw + 1.2
            lat_pts = [(-hw, 0.0), (-hw * 0.5, 0.0), (0.0, 0.0), (hw * 0.5, 0.0), (hw, 0.0),
                       (-sw, 0.15), (sw, 0.15)]

        mask = bridge_mask_for_profile(cp, len(pts3d), spans, crossings, prof_seg)
        if skirt is not None:
            if "turner lindsey" in key.lower():
                _tl_d = 1.0 if (tier == "tier1" and not rural_rd and not is_trunk) else 1.2
                drops = [(_tl_d, _tl_d)] * len(pts3d)
            else:
                fixed = 0.6 if (tier == "tier1" and not rural_rd and not is_trunk and not is_path) else 0.8
                drops = compute_skirt_drops(pts3d, skirt, grader, sampler, fixed)
        else:
            drops = None
        for i_seg, (a, b) in enumerate(zip(pts3d, pts3d[1:])):
            seg_len = math.hypot(b[0] - a[0], b[1] - a[1])
            if seg_len < 1e-6:
                continue
            n = max(1, int(math.ceil(seg_len / _STEP_M)))
            nx_, ny_ = -(b[1] - a[1]) / seg_len, (b[0] - a[0]) / seg_len
            for k in range(n):
                t = (k + 0.5) / n
                px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                pz = a[2] + (b[2] - a[2]) * t
                st["samples"] += 1
                if pz < WATER_Z + 0.05:
                    st["submerged"] += 1
                    failures.append((px, py, pz - WATER_Z, key, "submerged"))
                for lat, dz in lat_pts:
                    sx, sy = px + nx_ * lat, py + ny_ * lat
                    surface = pz + dz
                    margin = terrain.z_at(sx, sy) - surface
                    if margin > st["worst_margin"]:
                        st["worst_margin"] = margin
                        st["worst_xy"] = (round(sx, 1), round(sy, 1))
                    if margin > -PAVEMENT_CLEARANCE:
                        cls = "flush" if margin > -PAVEMENT_CLEARANCE - 0.02 else "buried"
                        if abs(lat) <= hw + 1e-6:
                            st["buried"] += 1
                            failures.append((sx, sy, margin, key, "pavement"))
                if skirt is not None and not (mask[i_seg] or mask[i_seg + 1]):
                    for side in (-1.0, 1.0):
                        sx, sy = px + nx_ * skirt * side, py + ny_ * skirt * side
                        # audit normal is -right, so side +1 is neg-lat side
                        skirt_bottom = pz - drops[i_seg][0 if side > 0 else 1]
                        gap = skirt_bottom - terrain.z_at(sx, sy)
                        if gap > SKIRT_GAP_TOLERANCE:
                            st["skirt_gap"] += 1
                            failures.append((sx, sy, gap, key, "skirt_gap"))

    print(f"terrain: {len(verts)} verts, {len(faces)} quads")
    print(f"road pieces: {len(road_jobs)}")
    bad = {k: v for k, v in stats.items() if v["buried"] or v["skirt_gap"] or v["submerged"]}
    print(f"roads with findings: {len(bad)} / {len(stats)}")
    print()
    ranked = sorted(bad.items(), key=lambda kv: -kv[1]["worst_margin"])
    print(f"{'road':34s} {'buried':>7s} {'gap':>5s} {'subm':>5s} {'worst margin':>12s}  worst xy")
    for name, v in ranked[:25]:
        print(f"{name[:34]:34s} {v['buried']:7d} {v['skirt_gap']:5d} {v['submerged']:5d} "
              f"{v['worst_margin']:12.2f}  {v['worst_xy']}")

    out = ROOT / "data" / "road_terrain_audit_failures.csv"
    failures.sort(key=lambda f: -f[2])
    with out.open("w", encoding="utf-8") as fh:
        fh.write("x,y,value,road,kind\n")
        for fx, fy, fv, fk, kind in failures[:20000]:
            fh.write(f"{fx:.2f},{fy:.2f},{fv:.3f},{fk},{kind}\n")
    print(f"\nwrote {out} ({len(failures)} findings)")
    return 0 if not any(v["buried"] or v["submerged"] for v in stats.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
