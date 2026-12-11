"""Download a satellite tile mosaic over the Turner Lindsey hero corridor.

For drive/road alignment audits against the Blender world: project-meter
bounds -> lat/lon (same equirectangular scale as geo.py) -> WebMercator
tiles (z18, lyrs=s). Output: audit_renders/sat_tl_z18.png (not committed).
"""

import io
import math
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world")
LAT0, LON0 = 34.848307, -87.319506
MPD_LAT = 110574.0  # geo._METERS_PER_DEG_LAT
MPD_LON_EQ = 111320.0
OUT = ROOT / "audit_renders" / "sat_tl_z18.png"
# project-meter bounds to cover
X0, X1, Y0, Y1 = -220.0, 820.0, -1010.0, 160.0
Z = 18


def to_latlon(x: float, y: float) -> tuple[float, float]:
    lat = LAT0 + y / MPD_LAT
    lon = LON0 + x / (MPD_LON_EQ * math.cos(math.radians(LAT0)))
    return lat, lon


def tile_xy(lat: float, lon: float, z: int) -> tuple[float, float]:
    n = 2 ** z
    xt = (lon + 180.0) / 360.0 * n
    lat_r = math.radians(lat)
    yt = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n
    return xt, yt


def main() -> None:
    lat_hi, lon_lo = to_latlon(X0, Y1)
    lat_lo, lon_hi = to_latlon(X1, Y0)
    tx0, ty0 = tile_xy(lat_hi, lon_lo, Z)
    tx1, ty1 = tile_xy(lat_lo, lon_hi, Z)
    ix0, iy0 = int(math.floor(tx0)), int(math.floor(ty0))
    ix1, iy1 = int(math.floor(tx1)), int(math.floor(ty1))
    w_tiles, h_tiles = ix1 - ix0 + 1, iy1 - iy0 + 1
    print(f"tiles x {ix0}..{ix1} ({w_tiles}), y {iy0}..{iy1} ({h_tiles})")
    canvas = Image.new("RGB", (w_tiles * 256, h_tiles * 256), (30, 30, 30))
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    ok = 0
    for ix in range(ix0, ix1 + 1):
        for iy in range(iy0, iy1 + 1):
            url = f"https://mt1.google.com/vt/lyrs=s&x={ix}&y={iy}&z={Z}"
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = resp.read()
                tile = Image.open(io.BytesIO(data)).convert("RGB")
                canvas.paste(tile, ((ix - ix0) * 256, (iy - iy0) * 256))
                ok += 1
            except Exception as e:  # keep going; blank tile shows in audit
                print("tile fail", ix, iy, e)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT)
    print(f"wrote {OUT} tiles_ok={ok}/{w_tiles * h_tiles} size={canvas.size}")


if __name__ == "__main__":
    main()
