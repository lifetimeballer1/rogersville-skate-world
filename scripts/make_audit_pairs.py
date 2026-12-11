"""Crop matched satellite vs Blender-ortho pairs around TL hero lots."""
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world")
SAT = Image.open(ROOT / "audit_renders" / "sat_tl_z18.png")
BL = Image.open(ROOT / "audit_renders" / "top_tl_ortho.png")
LAT0, LON0 = 34.848307, -87.319506
Z = 18
IX0, IY0 = 67486, 103968  # first tile of the mosaic (fetch_satellite_audit.py)
# Blender ortho bounds (project meters) and image size
BX0, BX1, BY1, BY0 = -220.0, 820.0, 160.0, -1010.0

SITES = {
    "1295": (10.0, -660.0),
    "1205": (150.0, -700.0),
    "688": (688.0, -805.0),
    "525": (588.0, -780.0),
}
HALF = 175.0  # meters half-size of crop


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


# meters per pixel: satellite z18 at lat 34.85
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
    d.text((8, 8), f"{name} SATELLITE (winter)", fill=(255, 255, 255))
    d.text((718, 8), f"{name} BLENDER ORTHO", fill=(255, 255, 255))
    out = ROOT / "audit_renders" / f"pair_{name}.png"
    pair.save(out)
    print("wrote", out.name)
