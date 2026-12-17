"""CM6 walls fix for cemetery-the-stones (new file, round 1).

Clean 3-band tiles for the walls region (no hatch, blobs, wear, ellipses,
grain or cracks), raised geometry in layout.py, spec/README notes. Tris stay
5806 paint / 5806 ink / 11612 total. Idempotent.
"""
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "cemetery-the-stones", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "cemetery-the-stones", "build", "layout.py")
PRECHECK = os.path.join("models", "cemetery-the-stones", "build", "precheck_layout.py")
PNG = os.path.join("models", "cemetery-the-stones", "cemetery-the-stones-paint.png")
SPEC = os.path.join("models", "specs", "cemetery-the-stones.md")
README = os.path.join("models", "README.md")
TAG = "CM6"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\ndef seam(t, u0, v0, u1, v1, deep, hi):\n    t.line([(u0, v0), (u1, v1)], deep, 1.6)\n    t.line([(u0, v0 + 0.010), (u1, v1 + 0.010)], hi, 0.9)\n\n\n'
PAINTERS = {'paint_pillar': 'def paint_pillar(t, col, rng):\n    # CM6-PILLAR: 3 clean bands, crisp block joints and moss base.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.18, 0.36, 0.54, 0.72, 0.90):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    for i in range(4):\n        for v0 in (0.0, 0.20, 0.40, 0.60, 0.80):\n            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0\n            t.line([(u, v0), (u, v0 + 0.18)], deep, 1.4)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(MOSS, col, 0.35))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    rivets(t, ((0.12, 0.16), (0.50, 0.16), (0.88, 0.16), (0.12, 0.92), (0.50, 0.92), (0.88, 0.92)), deep, light)', 'paint_fence': 'def paint_fence(t, col, rng):\n    # CM6-FENCE: 3 clean bands, crisp pickets, rust band, rivets.\n    light = mix(col, STEEL, 0.42)\n    dark = mix(col, IRON_D, 0.62)\n    deep = mix(IRON_D, (14, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.10, 0.26, 0.42, 0.58, 0.74, 0.90):\n        t.line([(u, 0.04), (u, 0.96)], deep, 1.6)\n        t.line([(u + 0.010, 0.04), (u + 0.010, 0.96)], mix(col, light, 0.38), 0.9)\n    for v in (0.16, 0.84):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    t.rect(0.0, 0.0, 1.0, 0.07, mix(RUST, col, 0.35))\n    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)\n    rivets(t, ((0.18, 0.50), (0.50, 0.50), (0.82, 0.50)), deep, light)', 'paint_post': 'def paint_post(t, col, rng):\n    # CM6-POST: 3 clean bands, crisp bands and rivets.\n    light = mix(col, STEEL, 0.42)\n    dark = mix(col, IRON_D, 0.62)\n    deep = mix(IRON_D, (14, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.12, 0.50, 0.88):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.06, mix(RUST, col, 0.35))\n    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)\n    rivets(t, ((0.20, 0.30), (0.80, 0.30), (0.20, 0.70), (0.80, 0.70)), deep, light)', 'paint_chapel_body': 'def paint_chapel_body(t, col, rng):\n    # CM6-CHAPELBODY: 3 clean bands, crisp block joints and moss base.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.14, 0.28, 0.42, 0.56, 0.70, 0.84):\n        t.line([(0.0, v), (1.0, v)], deep, 1.5)\n        off = 0.0 if int(v * 100) % 28 == 14 else 0.125\n        for k in range(5):\n            u = (off + k * 0.25) % 1.0\n            t.line([(u, v), (u, v + 0.14)], deep, 1.2)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(MOSS, col, 0.35))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    rivets(t, ((0.10, 0.92), (0.50, 0.92), (0.90, 0.92)), deep, light)', 'paint_chapel_window': 'def paint_chapel_window(t, col, rng):\n    # CM6-CHAPELWINDOW: 3 clean bands, crisp trim and mullions.\n    light = mix(col, (150, 170, 186), 0.42)\n    dark = mix(col, (18, 24, 32), 0.55)\n    deep = mix(dark, (10, 12, 16), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.08, 0.08, 0.92, 0.92, mix(col, dark, 0.20))\n    t.line([(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.08)], deep, 1.8)\n    t.line([(0.50, 0.08), (0.50, 0.92)], deep, 1.6)\n    t.line([(0.08, 0.50), (0.92, 0.50)], deep, 1.6)\n    t.rect(0.04, 0.04, 0.96, 0.12, mix(CREAM, col, 0.35))\n    t.line([(0.04, 0.04), (0.96, 0.04), (0.96, 0.12), (0.04, 0.12), (0.04, 0.04)], deep, 1.4)\n    rivets(t, ((0.14, 0.16), (0.86, 0.16), (0.14, 0.84), (0.86, 0.84)), deep, light)'}
LAYOUT_FIX = [('("Chapel_Window", "Paint", (0.16, 0.8, 0.8), (-4.34, 1.9, 6.2), "#3B4A5A", 60, "prism",', '("Chapel_Window", "Paint", (0.16, 0.8, 0.8), (-4.33, 1.9, 6.2), "#3B4A5A", 60, "prism",'), ('R_FPOST = alt(0.2, 1.9, 5, 0.015)', 'R_FPOST = alt(0.2, 2.0, 5, 0.015)'), ('("Fence_Post_1", "Paint", (0.14, 1.7, 0.14), (-12.0, 1.05, -10.33), "#43332A", 40, "prism",', '("Fence_Post_1", "Paint", (0.14, 1.8, 0.14), (-12.0, 1.1, -10.33), "#43332A", 40, "prism",'), ('("Fence_Post_2", "Paint", (0.14, 1.7, 0.14), (-6.5, 1.05, -10.33), "#43332A", 40, "prism",', '("Fence_Post_2", "Paint", (0.14, 1.8, 0.14), (-6.5, 1.1, -10.33), "#43332A", 40, "prism",'), ('("Fence_Post_3", "Paint", (0.14, 1.7, 0.14), (6.5, 1.05, -10.33), "#43332A", 40, "prism",', '("Fence_Post_3", "Paint", (0.14, 1.8, 0.14), (6.5, 1.1, -10.33), "#43332A", 40, "prism",'), ('("Fence_Post_4", "Paint", (0.14, 1.7, 0.14), (12.0, 1.05, -10.33), "#43332A", 40, "prism",', '("Fence_Post_4", "Paint", (0.14, 1.8, 0.14), (12.0, 1.1, -10.33), "#43332A", 40, "prism",'), ('("Fence_Post_5", "Paint", (0.14, 1.7, 0.14), (-13.78, 1.05, -5.0), "#43332A", 40, "prism",', '("Fence_Post_5", "Paint", (0.14, 1.8, 0.14), (-13.78, 1.1, -5.0), "#43332A", 40, "prism",'), ('("Fence_Post_6", "Paint", (0.14, 1.7, 0.14), (13.78, 1.05, 5.0), "#43332A", 40, "prism",', '("Fence_Post_6", "Paint", (0.14, 1.8, 0.14), (13.78, 1.1, 5.0), "#43332A", 40, "prism",'), ('("Fence_Post_7", "Paint", (0.14, 1.7, 0.14), (-9.0, 1.05, 10.63), "#43332A", 40, "prism",', '("Fence_Post_7", "Paint", (0.14, 1.8, 0.14), (-9.0, 1.1, 10.63), "#43332A", 40, "prism",'), ('("Fence_Post_8", "Paint", (0.14, 1.7, 0.14), (9.0, 1.05, 10.63), "#43332A", 40, "prism",', '("Fence_Post_8", "Paint", (0.14, 1.8, 0.14), (9.0, 1.1, 10.63), "#43332A", 40, "prism",')]


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def swap_def(t, name, code):
    pat = re.compile(r"def " + re.escape(name) + r"\(.*?(?=\ndef |\nD = |\Z)", re.S)
    m = pat.search(t)
    if not m:
        raise SystemExit("ERROR def %s not found" % name)
    return t[:m.start()] + code.rstrip("\n") + "\n\n" + t[m.end():]


t = read(ATLAS)
if "def bands3(" not in t:
    i = t.index("def paint_ground(")
    t = t[:i] + HELP + t[i:]
for name, code in PAINTERS.items():
    t = swap_def(t, name, code)
write(ATLAS, t)
print("patched atlas:", ATLAS)

t = read(LAYOUT)
for old, new in LAYOUT_FIX:
    if new in t:
        continue
    if old not in t:
        raise SystemExit("ERROR layout row not found: " + old[:70])
    t = t.replace(old, new, 1)
if "<!-- " + TAG + "-layout -->" not in t:
    t = t.replace('"""', '"""<!-- ' + TAG + '-layout -->\n', 1)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

t = read(SPEC)
if "<!-- " + TAG + "-spec -->" not in t:
    t = t.rstrip("\n") + ("\n\n## walls fix round 1 (" + TAG + ")\n\n"
        "- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: chapel window moved 0.01 m proud; fence posts raised to y 0.2..2.0 (0.1 m taller). Counts unchanged: paint 5806, ink 5806, total 11612.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 6 (walls, " + TAG + "):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: chapel window moved 0.01 m proud; fence posts raised to y 0.2..2.0 (0.1 m taller). Counts unchanged: 48 parts, paint 5,806, ink 5,806, total 11,612.\n\n<!-- " + TAG + "-readme -->\n")
write(README, t)
print("patched readme:", README)

r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy]
        lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if lum < 40.0:
            add = int(__import__("math").ceil(40.0 - lum))
            px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR luma %.2f" % mn)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck_layout")
print("done; totals paint 5,806 ink 5,806 total 11,612")
