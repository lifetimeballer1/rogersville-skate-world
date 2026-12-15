#!/usr/bin/env python3
"""Build data/game/road_paint.json from the raw OSM roads.

The roads in the shipped Blender map are built from data/rogersville_osm.json
clipped to TERRAIN_RECT with the same width/cross-section rules as
src/rogersville_world/blender_scene.py. town.json only keeps the corridor-clipped
pieces, so the painted road network must come from the same source as the
Blender ribbons. Output rows are [width, style, sidewalk, shoulder, points]
(style: 0 plain, 1 dashed yellow centre, 2 double yellow centre; points are
[x, y] map-metres).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from rogersville_world import geo  # noqa: E402

TERRAIN_RECT = (-712.0, 6100.0, -3512.0, 4500.0)
DIVIDED_US72_W = {1540106924, 1540106921, 1543251863, 1540106923,
                  1540106919, 1540106927, 52254506, 562517730, 954403432, 954403433}


def main():
    osm = json.loads((ROOT / "data/rogersville_osm.json").read_text())
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    roads = []
    for r in osm["roads"]:
        name = r.get("name") or ""
        highway = (r.get("highway") or "").lower()
        wid = int(r.get("id", -1))
        pts = [geo.latlon_to_meters(lat, lon, lat0, lon0) for lat, lon in r["coords"]]
        pieces = []
        for cp0 in geo.clip_polyline_to_rect(pts, *TERRAIN_RECT):
            pieces.extend(geo.split_lee_mid_rural(cp0, wid))
        for cp, force_rural in pieces:
            if len(cp) < 2:
                continue
            tier = geo.classify_road_tier(name, highway, cp)
            width = geo.road_width_for_highway(highway, tier)
            name_l = name.lower()
            hw_l = highway
            rural = bool(force_rural or geo.is_rural_road(name, cp, highway) or wid == 7779309)
            trunk = hw_l in ("trunk", "trunk_link", "motorway")
            is_path = hw_l == "path"
            sidewalk = 0.0
            shoulder = 0.55
            style = 0
            if is_path:
                width, shoulder, style = 1.8, 0.3, 0
            elif rural:
                width = 4.8 if "coleman" in name_l else 6.2
                shoulder = 0.6
                style = 2 if "turner" in name_l else 0
            elif trunk:
                if tier == "tier1":
                    width = 17.0
                shoulder = 0.8
                style = 0 if wid in DIVIDED_US72_W else 2
            elif tier == "tier1":
                sidewalk = 1.5
                if wid in DIVIDED_US72_W or wid == 7783603:
                    style = 0
                elif "wheeler" in name_l or width >= 11.0:
                    style = 2
                elif width >= 8.5:
                    style = 1
            else:
                # Tier 2 default ribbon: 1.5 m concrete shoulders, dashed yellow
                # centre below 10 m, double yellow at 10 m+.
                shoulder = 1.5
                style = 0 if wid in DIVIDED_US72_W else (2 if width >= 10.0 else 1)
            roads.append([
                round(width, 2), style, sidewalk, shoulder,
                [[round(x, 2), round(y, 2)] for x, y in cp],
            ])
    out = {"source": "data/rogersville_osm.json", "rect": list(TERRAIN_RECT), "roads": roads}
    dst = ROOT / "data/game/road_paint.json"
    dst.write_text(json.dumps(out, separators=(",", ":")))
    pts_n = sum(len(r[4]) for r in roads)
    print(f"roads={len(roads)} points={pts_n} bytes={dst.stat().st_size}")


if __name__ == "__main__":
    main()
