"""Crop matched satellite vs Blender-ortho pairs around US-72 hero sites."""
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world")
SAT = Image.open(ROOT / "audit_renders" / "sat_us72_z18.png")
BL = Image.open(ROOT / "audit_renders" / "top_us72_ortho.png")
meta = json.loads((ROOT / "audit_renders" / "sat_us72_bounds.json").read_text(encoding="utf-8"))
LAT0, LON0 = 34.848307, -87.319506
Z = meta["z"]
IX0, IY0 = meta["tile_origin"]
# Blender ortho: center (1875,-2500), scale 4350 wide, 2175x800 px
BX0, BX1, BY1, BY0 = -300.0, 4050.0, -1700.0, -3300.0

SITES = {
    "us72_downtown": (2350.0, -2680.0),
    "us72_shell": (2255.0, -2680.0),
    "us72_motel": (1900.0, -2560.0),
    "us72_west": (420.0, -2080.0),
    "us72_east": (3600.0, -3050.0),
}
HALF = 175.0


def sat_px(x: float, y: float) -> tuple[float, float]:
    lat = LAT0 + y / 110574.0
    lon = LON0 + x / (111320.0 * math.cos(math.radians(LAT0)))
    n = 2 ** Z
    tx = (lon + 180.0) / 360.0 * n
    lat_r = math.radians(lat)
    ty = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n
    return (tx - IX0) * 256.0, (ty - IY0) * 256.0


def bl_px(x: float, y: float) -> tuple[float, float]:
    w, h = BL.size
    return (x - BX0) / (BX1 - BX0) * w, (BY1 - y) / (BY1 - BY0) * h


def crop(img: Image.Image, cx: float, cy: float, half_m_px: float) -> Image.Image:
    box = (int(cx - half_m_px), int(cy - half_m_px), int(cx + half_m_px), int(cy + half_m_px))
    return img.crop(box)


sat_mpp = 156543.03392 * math.cos(math.radians(LAT0)) / 2 ** Z
bl_mpp = (BX1 - BX0) / BL.size[0]

for name, (cx_m, cy_m) in SITES.items():
    scx, scy = sat_px(cx_m, cy_m)
    sat_c = crop(SAT, scx, scy, HALF / sat_mpp).resize((700, 700))
    bcx, bcy = bl_px(cx_m, cy_m)
    bl_c = crop(BL, bcx, bcy, HALF / bl_mpp).resize((700, 700))
    pair = Image.new("RGB", (1410, 730), (20, 20, 20))
    pair.paste(sat_c, (0, 30))
    pair.paste(bl_c, (710, 30))
    d = ImageDraw.Draw(pair)
    d.text((8, 8), f"{name} SATELLITE", fill=(255, 255, 255))
    d.text((718, 8), f"{name} BLENDER ORTHO", fill=(255, 255, 255))
    out = ROOT / "audit_renders" / f"pair_{name}.png"
    pair.save(out)
    print("wrote", out.name)
