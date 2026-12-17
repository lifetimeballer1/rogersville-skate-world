"""Export the browser-ready town data and the photo-spot table.

Reads data/rogersville_osm.json (roads, water, buildings in lat/lon) and writes:

* ``town.json`` - the same local metric frame the Blender world uses, clipped to
  the town corridor (Census place polygon + buffered roads in scope, from
  data/world/town.json). Falls back to the legacy FOCUS_RECT only when the
  Census file is absent, and says so in the file.
* ``web/photo_spots.js`` - data/photo_spots.json as a JS module, so Compare
  mode parks the camera at a numbered photo station with no network fetch.

Run from the repo root:  python scripts/export_web_town.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rogersville_world import geo  # noqa: E402
from rogersville_world import world_data as wd  # noqa: E402

# Legacy extent, used only if the Census place polygon cannot be read.
FOCUS_RECT = (-700.0, 3900.0, -3500.0, 1900.0)

OUT = ROOT / "town.json"
PHOTO_JS = ROOT / "web" / "photo_spots.js"


def _round_pts(pts):
    return [[round(x, 1), round(y, 1)] for x, y in pts]


def _corridor(osm: dict):
    """The town corridor, or None when the Census snapshot is missing."""
    try:
        return wd.TownCorridor.load(ROOT, osm.get("roads", []))
    except wd.WorldDataError as exc:
        print(f"corridor unavailable ({exc}); falling back to FOCUS_RECT")
        return None


def _clip_scene_line(pts, corridor):
    """Clip a scene-frame polyline to the corridor, returning scene-frame pieces."""
    if corridor is None:
        return geo.clip_polyline_to_rect(pts, *FOCUS_RECT)
    utm = [geo.scene_to_utm(x, y) for x, y in pts]
    pieces = []
    for run in corridor.clip(utm):
        piece = [geo.utm_to_scene(x, y) for x, y in run]
        if len(piece) >= 2:
            pieces.append(piece)
    return pieces


def _inside(x: float, y: float, corridor) -> bool:
    if corridor is None:
        return FOCUS_RECT[0] <= x <= FOCUS_RECT[1] and FOCUS_RECT[2] <= y <= FOCUS_RECT[3]
    return corridor.contains(*geo.scene_to_utm(x, y))


def _world_records(root: Path, name: str):
    path = root / "data" / "world" / f"{name}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8")).get("records", [])


def _scene_geom(geom):
    """data/world geometry (UTM) -> the scene frame the browser build uses."""
    return [geo.utm_to_scene(x, y) for x, y in geom]


def main() -> int:
    osm = json.loads((ROOT / "data" / "rogersville_osm.json").read_text(encoding="utf-8"))
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    corridor = _corridor(osm)

    # One generator, two readers: when scripts/build_world_data.py has written
    # the records, the browser build reads the same data the Blender world does.
    world_roads = _world_records(ROOT, "roads")
    world_buildings = _world_records(ROOT, "buildings")
    world_water = _world_records(ROOT, "water")
    from_world = world_roads is not None and world_buildings is not None

    roads = []
    water = []
    buildings = []
    if from_world:
        for record in world_roads:
            geom = record.get("geom") or []
            if len(geom) >= 2:
                roads.append({"name": record.get("name") or "",
                              "highway": record.get("highway") or "",
                              "pts": _round_pts(_scene_geom(geom))})
        for record in world_water or []:
            geom = record.get("geom") or []
            if len(geom) >= 2:
                # Keep the record identity: the water lane (web/water_geometry.js)
                # needs kind/water/name to give First Creek a river channel and
                # Weaver Branch a stream channel instead of one flat ribbon.
                water.append({
                    "id": record.get("id"),
                    "kind": record.get("kind") or "water_line",
                    "water": record.get("water") or "stream",
                    "name": record.get("name") or "",
                    "pts": _round_pts(_scene_geom(geom)),
                })
        for record in world_buildings:
            geom = record.get("geom") or []
            if len(geom) < 3:
                continue
            buildings.append({
                "id": record.get("id"),
                "name": record.get("name") or "",
                "kind": record.get("kind") or "yes",
                "levels": int(record.get("levels") or 1),
                "pts": _round_pts(_scene_geom(geom)),
            })
    else:
        for r in osm["roads"]:
            pts = [geo.latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
            for piece in _clip_scene_line(pts, corridor):
                roads.append({"name": r.get("name") or "", "highway": r.get("highway") or "",
                              "pts": _round_pts(piece)})

        for w in osm.get("water", []):
            pts = [geo.latlon_to_meters(c[0], c[1], lat0, lon0) for c in w["coords"]]
            for piece in _clip_scene_line(pts, corridor):
                water.append({
                    "id": w.get("id") or "",
                    "kind": "water_area" if w.get("is_polygon") else "water_line",
                    "water": w.get("water") or "stream",
                    "name": w.get("name") or "",
                    "pts": _round_pts(piece),
                })

        for b in osm.get("buildings", []):
            pts = [geo.latlon_to_meters(c[0], c[1], lat0, lon0) for c in b.get("coords", [])]
            if len(pts) >= 2 and pts[0] == pts[-1]:
                pts = pts[:-1]
            if len(pts) < 3:
                continue
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            if not _inside(cx, cy, corridor):
                continue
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
               "focus_rect": list(FOCUS_RECT),
               "source": "data/world" if from_world else "osm",
               "clip": "town_corridor" if corridor else "focus_rect"}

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
    print(f"roads={len(roads)} water={len(water)} buildings={len(buildings)} "
          f"clip={payload['clip']} -> {OUT}")

    # Compare mode reads this module; no fetch, works from file:// and Pages.
    spots = json.loads((ROOT / "data" / "photo_spots.json").read_text(encoding="utf-8"))
    PHOTO_JS.parent.mkdir(parents=True, exist_ok=True)
    PHOTO_JS.write_text(
        "// Generated by scripts/export_web_town.py from data/photo_spots.json.\n"
        "// Do not edit by hand.\n"
        "export const PHOTO_SPOTS = " + json.dumps(spots["stations"], indent=2) + ";\n"
        "export const EYE_HEIGHT_M = " + json.dumps(spots.get("eye_height_m", 1.65)) + ";\n",
        encoding="utf-8",
    )
    print(f"photo spots={len(spots['stations'])} -> {PHOTO_JS}")

    # Business boards: the browser draws each board from these strings (original
    # game name + kind), so no brand image is ever loaded. Unknown records are
    # left out: a board is drawn only for a place the data actually names.
    biz_path = ROOT / "data" / "world" / "businesses.json"
    biz_js = ROOT / "web" / "businesses.js"
    if biz_path.exists():
        records = json.loads(biz_path.read_text(encoding="utf-8")).get("records", [])
        boards = [
            {"kind": r.get("kind"), "real": r.get("name_real"), "game": r.get("game_name")}
            for r in records
            if r.get("name_real") and r.get("game_name") and r.get("conf") != "unknown"
        ]
        biz_js.write_text(
            "// Generated by scripts/export_web_town.py from data/world/businesses.json.\n"
            "// Do not edit by hand.\n"
            "export const BUSINESSES = " + json.dumps(boards, indent=2, ensure_ascii=False) + ";\n",
            encoding="utf-8",
        )
        print(f"business boards={len(boards)} -> {biz_js}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
