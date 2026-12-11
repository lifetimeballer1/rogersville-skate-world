"""Tileable red-brick texture for Town Hall walls (assets/textures/brick_red_tile.png).

512x512, brick 64x29 px with 3 px mortar — dimensions divide the canvas,
so it tiles seamlessly at any world-scale UV repeat.
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "textures" / "brick_red_tile.png"

img = Image.new("RGB", (512, 512), (192, 184, 172))
d = ImageDraw.Draw(img)
brick = (152, 68, 54)
bw, bh, m = 64, 32, 3
for row in range(512 // bh):
    y0 = row * bh
    off = (bw // 2) if row % 2 else 0
    for x0 in range(-bw, 512 + bw, bw):
        d.rectangle([x0 + off + m, y0 + m, x0 + off + bw - m, y0 + bh - m], fill=brick)
OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT, optimize=True)
print("wrote", OUT, OUT.stat().st_size)
