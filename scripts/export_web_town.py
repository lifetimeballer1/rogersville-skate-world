"""Export a compact, browser-ready slice of the Rogersville map for the web test build.

Reads data/rogersville_osm.json (roads, water, buildings in lat/lon) and writes
web/town.json: the same local metric frame the Blender world uses (latlon_to_meters
about the OSM origin), clipped to the FOCUS_RECT that the world build covers.
Run from the repo root:  python scripts/export_web_town.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rogersville_world.geo import clip_polyline_to_rect, latlon_to_meters  # noqa: E402

# Same extent as blender_scene.FOCUS_RECT (xmin, xmax, ymin, ymax). Not imported
# from there because blender_scene needs bpy, which only exists inside Blender.
FOCUS_RECT = (-700.0, 3900.0, -3500.0, 1900.0)

OUT = ROOT / "town.json"


def _round_pts(pts):
    return [[round(x, 1), round(y, 1)] for x, y in pts]


def main() -> int:
    osm = json.loads((ROOT / "data" / "rogersville_osm.json").read_text(encoding="utf-8"))
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]

    roads = []
    for r in osm["roads"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        for piece in clip_polyline_to_rect(pts, *FOCUS_RECT):
            if len(piece) >= 2:
                roads.append({"name": r.get("name") or "", "highway": r.get("highway") or "",
                              "pts": _round_pts(piece)})

    water = []
    for w in osm.get("water", []):
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in w["coords"]]
        for piece in clip_polyline_to_rect(pts, *FOCUS_RECT):
            if len(piece) >= 2:
                water.append(_round_pts(piece))

    buildings = []
    for b in osm.get("buildings", []):
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b.get("coords", [])]
        if len(pts) >= 2 and pts[0] == pts[-1]:
            pts = pts[:-1]
        if len(pts) < 3:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if max(xs) < FOCUS_RECT[0] or min(xs) > FOCUS_RECT[1]:
            continue
        if max(ys) < FOCUS_RECT[2] or min(ys) > FOCUS_RECT[3]:
            continue
        # Keep the per-building facts the world build uses: OSM levels (real storey
        # count), the building kind and its name, so the browser can build each one
        # as the kind it is instead of one generic archetype.
        buildings.append(
            {
                "id": b.get("id"),
                "name": b.get("name") or "",
                "kind": b.get("kind") or "yes",
                "levels": int(b.get("levels") or 1),
                "pts": _round_pts(pts),
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {"roads": roads, "water": water, "buildings": buildings,
               "focus_rect": list(FOCUS_RECT)}

    # Terrain: the DEM grid the Blender world grades against, every second cell
    # (terrain_math.ElevationSampler reads the same keys, so both builds agree).
    elev_path = ROOT / "data" / "rogersville_elevation.json"
    if elev_path.exists():
        src = json.loads(elev_path.read_text(encoding="utf-8"))
        stride = 2
        rows = int(src["rows"])
        cols = int(src["cols"])
        heights = src["heights_m"]
        kept = [[round(float(heights[r][c]), 2) for c in range(0, cols, stride)]
                for r in range(0, rows, stride)]
        payload["elevation"] = {
            "grid_min_m": float(src["grid_min_m"]),
            "step_m": float(src["step_m"]) * stride,
            "rows": len(kept),
            "cols": len(kept[0]),
            "heights_m": kept,
        }

    OUT.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"roads={len(roads)} water={len(water)} buildings={len(buildings)} -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
