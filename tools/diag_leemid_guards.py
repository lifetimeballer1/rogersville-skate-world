"""Offline replay of build_stage_leemid_terrain guard decisions.

Reads the literal placement tables straight out of blender_scene.py (ast), rebuilds the same
guard inputs (clipped OSM centrelines, building edges, DEM sampler) and runs the passes in
runtime order. Prints accepted counts + reject reasons, so they can be compared with the
counts the live Blender build reports.
"""
from __future__ import annotations

import ast
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rogersville_world.geo import clip_polyline_to_rect, latlon_to_meters  # noqa: E402
from rogersville_world.terrain_math import ElevationSampler  # noqa: E402

src = (ROOT / "src" / "rogersville_world" / "blender_scene.py").read_text(encoding="utf-8")
tree = ast.parse(src)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
          and n.name == "build_stage_leemid_terrain")

# Literal tuple tables assigned in the function body.
TABLES: dict[str, tuple] = {}
for node in fn.body:
    if (isinstance(node, ast.Assign) and isinstance(node.value, ast.Tuple)
            and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)):
        try:
            TABLES[node.targets[0].id] = ast.literal_eval(node.value)
        except ValueError:
            pass

#
GEO_FOCUS_RECT = (-700.0, 3900.0, -3500.0, 1900.0)  # blender_scene.py:94

osm = json.loads((ROOT / "data" / "rogersville_osm.json").read_text())
elev = json.loads((ROOT / "data" / "rogersville_elevation.json").read_text())
sampler = ElevationSampler(elev)
lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]

road_segs = []
for r in osm["roads"]:
    pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
    for cp in clip_polyline_to_rect(pts, *GEO_FOCUS_RECT):
        road_segs.extend(zip(cp, cp[1:]))

bldg_segs = []
for b in osm.get("buildings", []):
    bp = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b.get("coords", [])]
    if len(bp) >= 2 and bp[0] == bp[-1]:
        bp = bp[:-1]
    if len(bp) < 3:
        continue
    if not (min(p[0] for p in bp) <= 2170.0 and max(p[0] for p in bp) >= 1130.0
            and min(p[1] for p in bp) <= -1780.0 and max(p[1] for p in bp) >= -2420.0):
        continue
    bldg_segs.extend(zip(bp, bp[1:] + bp[:1]))


def seg_dist(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / l2))
    return math.hypot(px - (a[0] + dx * t), py - (a[1] + dy * t))


def road_dist(x, y):
    return min((seg_dist(x, y, a, b) for a, b in road_segs), default=1e9)


def bldg_dist(x, y):
    return min((seg_dist(x, y, a, b) for a, b in bldg_segs), default=1e9)


accepted: list[tuple[float, float]] = []
bush_accepted: list[tuple[float, float]] = []
stats: dict[str, dict] = {}


def run(name, table, min_pair=9.0, bldg_min=11.0, pair_list=None):
    pair_list = accepted if pair_list is None else pair_list
    ok = rej = 0
    reasons = {"samp": 0, "road": 0, "bldg": 0, "pair": 0}
    for sp, tx, ty, rot, sc in table:
        if sampler.sample(tx, ty) < -22.0:
            reasons["samp"] += 1
            continue
        if road_dist(tx, ty) <= 8.0:
            reasons["road"] += 1
            continue
        if bldg_dist(tx, ty) <= bldg_min:
            reasons["bldg"] += 1
            continue
        if any(math.hypot(tx - ax, ty - ay) < min_pair for ax, ay in pair_list):
            reasons["pair"] += 1
            continue
        pair_list.append((tx, ty))
        ok += 1
    stats[name] = {"tries": len(table), "ok": ok, "reasons": reasons}


# Runtime order per blender_scene.py:14708-14715.
run("pines", TABLES["_PINES"])
run("north", TABLES["_NORTH"])
run("infill", TABLES["_NORTH_INFILL"], min_pair=5.0)
run("verge", TABLES["_VERGE"], min_pair=5.0, bldg_min=10.0)
run("verge_gap", TABLES["_VERGE_GAP"], min_pair=5.0, bldg_min=10.0)
run("north2", TABLES["_NORTH2"])
run("bushrow", TABLES["_BUSHROW"], min_pair=9.0, pair_list=bush_accepted)
run("south", TABLES["_SOUTH"])

total = 0
for name, s in stats.items():
    print(f"{name:10s} {s['ok']:4d}/{s['tries']:<4d}  rejects {s['reasons']}")
    total += s["ok"]
print(f"{'TOTAL':10s} {total}")
