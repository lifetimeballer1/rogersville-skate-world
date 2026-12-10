"""Fetch real OpenStreetMap vectors and elevation grid for Rogersville, AL."""

from __future__ import annotations

import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_ORIGIN_LAT = 34.8285
DEFAULT_ORIGIN_LON = -87.2875
OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
OPEN_METEO_ELEV_URL = "https://api.open-meteo.com/v1/elevation"


def _post_form(url: str, data: dict[str, str], timeout: int = 90) -> dict[str, Any]:
    encoded = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=encoded,
        headers={
            "User-Agent": "rogersville-skate-world/0.1 (local blender map builder)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        text = resp.read().decode("utf-8", errors="replace").strip()
        if not text.startswith("{"):
            raise RuntimeError(f"Non-JSON response from {url}: {text[:240]}")
        return json.loads(text)


def _get_json(url: str, timeout: int = 30) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "rogersville-skate-world/0.1 (local blender map builder)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_rogersville_osm(
    lat0: float = DEFAULT_ORIGIN_LAT,
    lon0: float = DEFAULT_ORIGIN_LON,
    radius_m: float = 8200.0,
) -> dict[str, Any]:
    query = f"""
[out:json][timeout:60];
(
  way["highway"](around:{int(radius_m)},{lat0},{lon0});
  way["waterway"](around:{int(radius_m)},{lat0},{lon0});
  way["natural"="water"](around:{int(radius_m)},{lat0},{lon0});
  relation["natural"="water"](around:{int(radius_m)},{lat0},{lon0});
  way["building"](around:{int(radius_m)},{lat0},{lon0});
  way["leisure"="park"](around:{int(radius_m)},{lat0},{lon0});
  way["landuse"="forest"](around:{int(radius_m)},{lat0},{lon0});
  way["natural"="wood"](around:{int(radius_m)},{lat0},{lon0});
);
out geom;
""".strip()

    raw: dict[str, Any] | None = None
    last_err: Exception | None = None
    for url in OVERPASS_URLS:
        try:
            raw = _post_form(url, {"data": query}, timeout=90)
            break
        except Exception as exc:  # noqa: BLE001
            last_err = exc
    if raw is None:
        raise RuntimeError(f"Overpass fetch failed: {last_err}")

    roads: list[dict[str, Any]] = []
    water: list[dict[str, Any]] = []
    buildings: list[dict[str, Any]] = []
    parks: list[dict[str, Any]] = []
    woods: list[dict[str, Any]] = []

    turner_coords: list[tuple[float, float]] = []

    def _geom_to_list(geom: list[dict[str, float]]) -> list[list[float]]:
        return [[float(pt["lat"]), float(pt["lon"])] for pt in geom if "lat" in pt and "lon" in pt]

    for el in raw.get("elements", []):
        tags = el.get("tags") or {}
        if el.get("type") == "way":
            coords = _geom_to_list(el.get("geometry") or [])
            if len(coords) < 2:
                continue
            if "highway" in tags:
                name = tags.get("name", "")
                if "turner lindsey" in name.lower():
                    turner_coords.extend((c[0], c[1]) for c in coords)
                roads.append(
                    {
                        "id": el["id"],
                        "name": name,
                        "highway": tags.get("highway", ""),
                        "bridge": tags.get("bridge", "no") not in ("no", "false", ""),
                        "lanes": tags.get("lanes"),
                        "coords": coords,
                    }
                )
            elif "waterway" in tags or tags.get("natural") == "water":
                is_poly = tags.get("natural") == "water" or coords[0] == coords[-1]
                water.append(
                    {
                        "id": el["id"],
                        "name": tags.get("name", ""),
                        "kind": tags.get("waterway") or tags.get("natural", "water"),
                        "is_polygon": is_poly,
                        "coords": coords,
                    }
                )
            elif "building" in tags:
                levels_raw = tags.get("building:levels")
                try:
                    levels = int(float(levels_raw)) if levels_raw else 1
                except ValueError:
                    levels = 1
                buildings.append(
                    {
                        "id": el["id"],
                        "name": tags.get("name", ""),
                        "kind": tags.get("building", "yes"),
                        "levels": max(1, levels),
                        "coords": coords,
                    }
                )
            elif tags.get("leisure") == "park":
                parks.append(
                    {
                        "id": el["id"],
                        "name": tags.get("name", ""),
                        "coords": coords,
                    }
                )
            elif tags.get("landuse") == "forest" or tags.get("natural") == "wood":
                woods.append(
                    {
                        "id": el["id"],
                        "name": tags.get("name", ""),
                        "coords": coords,
                    }
                )
        elif el.get("type") == "relation" and tags.get("natural") == "water":
            for member in el.get("members", []):
                if member.get("type") == "way" and member.get("role", "outer") == "outer":
                    coords = _geom_to_list(member.get("geometry") or [])
                    if len(coords) >= 3:
                        water.append(
                            {
                                "id": el["id"],
                                "name": tags.get("name", ""),
                                "kind": "water_relation_outer",
                                "is_polygon": True,
                                "coords": coords,
                            }
                        )

    origin_lat = lat0
    origin_lon = lon0
    if turner_coords:
        origin_lat = sum(c[0] for c in turner_coords) / len(turner_coords)
        origin_lon = sum(c[1] for c in turner_coords) / len(turner_coords)

    return {
        "origin": {"lat": round(origin_lat, 6), "lon": round(origin_lon, 6)},
        "roads": roads,
        "water": water,
        "buildings": buildings,
        "parks": parks,
        "woods": woods,
    }


def fetch_elevation_grid(
    lat0: float,
    lon0: float,
    half_extent_m: float = 8250.0,
    step_m: float = 500.0,
) -> dict[str, Any]:
    steps = int(round((2.0 * half_extent_m) / step_m)) + 1
    grid_min_m = -half_extent_m
    grid_max_m = grid_min_m + (steps - 1) * step_m

    m_per_deg_lat = 110574.0
    m_per_deg_lon = 111320.0 * math.cos(math.radians(lat0))

    coords_lat_lon: list[tuple[float, float]] = []
    for r in range(steps):
        y = grid_min_m + r * step_m
        lat = lat0 + y / m_per_deg_lat
        for c in range(steps):
            x = grid_min_m + c * step_m
            lon = lon0 + x / m_per_deg_lon
            coords_lat_lon.append((lat, lon))

    # Include origin at end to subtract origin elevation cleanly
    coords_lat_lon.append((lat0, lon0))

    elevations: list[float] = []
    batch_size = 90
    for i in range(0, len(coords_lat_lon), batch_size):
        batch = coords_lat_lon[i : i + batch_size]
        lats = ",".join(f"{pt[0]:.5f}" for pt in batch)
        lons = ",".join(f"{pt[1]:.5f}" for pt in batch)
        url = f"{OPEN_METEO_ELEV_URL}?latitude={lats}&longitude={lons}"
        resp = _get_json(url, timeout=30)
        elevations.extend(float(v) for v in resp["elevation"])
        if i + batch_size < len(coords_lat_lon):
            time.sleep(0.15)

    origin_z = elevations[-1]
    grid_vals = [round(v - origin_z, 2) for v in elevations[:-1]]
    heights_m = [grid_vals[r * steps : (r + 1) * steps] for r in range(steps)]

    return {
        "origin": {"lat": lat0, "lon": lon0, "abs_elevation_m": round(origin_z, 2)},
        "grid_min_m": grid_min_m,
        "grid_max_m": grid_max_m,
        "step_m": step_m,
        "rows": steps,
        "cols": steps,
        "heights_m": heights_m,
    }


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    data_dir = root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    osm = fetch_rogersville_osm()
    (data_dir / "rogersville_osm.json").write_text(json.dumps(osm), encoding="utf-8")
    print(
        f"Saved OSM: origin={osm['origin']}, roads={len(osm['roads'])}, "
        f"water={len(osm['water'])}, buildings={len(osm['buildings'])}, "
        f"parks={len(osm['parks'])}, woods={len(osm['woods'])}"
    )

    elev = fetch_elevation_grid(osm["origin"]["lat"], osm["origin"]["lon"])
    (data_dir / "rogersville_elevation.json").write_text(json.dumps(elev), encoding="utf-8")
    print(
        f"Saved elevation: {elev['rows']}x{elev['cols']} grid, "
        f"origin abs={elev['origin']['abs_elevation_m']} m"
    )


if __name__ == "__main__":
    main()
