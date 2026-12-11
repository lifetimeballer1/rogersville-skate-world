"""Regenerate the elevation grid from AWS terrarium tiles (fine DEM).

The original project DEM was sampled at 100 m spacing, far too coarse for
roads to follow terrain (and for driveway tie-ins). This script samples
terrarium tiles at zoom 14 (~8 m native pixels at this latitude) onto a
20 m grid over the same +/-8.26 km extent, heights relative to the project
origin elevation. Projection constants match geo.latlon_to_meters exactly
so grid nodes land on the project-meter axes the sampler expects.

Run from the project root:  python scripts/fetch_dem_tiles.py
"""

from __future__ import annotations

import io
import json
import math
import sys
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

ZOOM = 14
GRID_MIN_M = -8260.0
GRID_MAX_M = 8260.0
STEP_M = 20.0
M_PER_DEG_LAT = 110574.0
M_PER_DEG_LON_EQ = 111320.0
TILE_URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"


def _world_pixel(lat: float, lon: float, zoom: int) -> tuple[float, float]:
    n = 2**zoom
    xf = (lon + 180.0) / 360.0 * n
    lat_r = math.radians(lat)
    yf = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n
    return xf * 256.0, yf * 256.0


class TerrariumSampler:
    def __init__(self, zoom: int = ZOOM) -> None:
        self.zoom = zoom
        self.tiles: dict[tuple[int, int], Image.Image] = {}

    def _tile(self, tx: int, ty: int) -> Image.Image | None:
        key = (tx, ty)
        if key in self.tiles:
            return self.tiles[key]
        url = TILE_URL.format(z=self.zoom, x=tx, y=ty)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "rogersville-skate-world/0.1"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                img = Image.open(io.BytesIO(resp.read())).convert("RGB")
        except Exception as exc:  # noqa: BLE001
            print(f"WARN tile fetch failed {url}: {exc}", file=sys.stderr)
            img = None
        self.tiles[key] = img
        return img

    def elevation(self, lat: float, lon: float) -> float:
        px, py = _world_pixel(lat, lon, self.zoom)
        # Bilinear over pixel centers: sample at integer+0.5 offsets.
        gx, gy = px - 0.5, py - 0.5
        x0, y0 = math.floor(gx), math.floor(gy)
        fx, fy = gx - x0, gy - y0
        total = 0.0
        for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)),
                          (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            if w <= 0:
                continue
            ix, iy = x0 + dx, y0 + dy
            img = self._tile(ix // 256, iy // 256)
            if img is None:
                continue
            r, g, b = img.getpixel((ix % 256, iy % 256))
            total += w * (r * 256.0 + g + b / 256.0 - 32768.0)
        return total


def main() -> int:
    osm_path = ROOT / "data" / "rogersville_osm.json"
    osm = json.loads(osm_path.read_text(encoding="utf-8"))
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    m_per_deg_lon = M_PER_DEG_LON_EQ * math.cos(math.radians(lat0))

    sampler = TerrariumSampler()
    origin_z = sampler.elevation(lat0, lon0)
    print(f"origin absolute elevation: {origin_z:.2f} m")

    steps = int(round((GRID_MAX_M - GRID_MIN_M) / STEP_M)) + 1
    heights: list[list[float]] = []
    for r in range(steps):
        y = GRID_MIN_M + r * STEP_M
        lat = lat0 + y / M_PER_DEG_LAT
        row = []
        for c in range(steps):
            x = GRID_MIN_M + c * STEP_M
            lon = lon0 + x / m_per_deg_lon
            row.append(round(sampler.elevation(lat, lon) - origin_z, 2))
        heights.append(row)
        if r % 100 == 0:
            print(f"row {r}/{steps}")

    elev = {
        "origin": {"lat": lat0, "lon": lon0, "abs_elevation_m": round(origin_z, 2)},
        "grid_min_m": GRID_MIN_M,
        "grid_max_m": GRID_MAX_M,
        "step_m": STEP_M,
        "rows": steps,
        "cols": steps,
        "heights_m": heights,
        "source": f"terrarium z{ZOOM} tiles via scripts/fetch_dem_tiles.py",
    }
    out = ROOT / "data" / "rogersville_elevation.json"
    out.write_text(json.dumps(elev), encoding="utf-8")
    print(f"wrote {out}: {steps}x{steps} @ {STEP_M:g} m, {out.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
