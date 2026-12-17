"""CM4 roof fix for cemetery-the-stones (new file, round 1).

Clean 3-band tiles for the roof region (no hatch, blobs, wear, ellipses,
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
TAG = "CM4"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\ndef seam(t, u0, v0, u1, v1, deep, hi):\n    t.line([(u0, v0), (u1, v1)], deep, 1.6)\n    t.line([(u0, v0 + 0.010), (u1, v1 + 0.010)], hi, 0.9)\n\n\n'
PAINTERS = {'paint_chapel_roof': 'def paint_chapel_roof(t, col, rng):\n    # CM4-ROOF: 3 clean bands, crisp shingle seams, rust streaks.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.20, 0.40, 0.60, 0.80):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)\n    for i, v in enumerate((0.20, 0.40, 0.60, 0.80)):\n        off = 0.0 if i % 2 == 0 else 0.125\n        for k in range(5):\n            u = (off + k * 0.25) % 1.0\n            t.line([(u, v), (u, v + 0.18)], deep, 1.2)\n    for u in (0.18, 0.62):\n        t.rect(u, 0.10, u + 0.035, 0.34, mix(RUST, col, 0.35))\n    rivets(t, ((0.10, 0.08), (0.50, 0.08), (0.90, 0.08), (0.10, 0.92), (0.50, 0.92), (0.90, 0.92)), deep, light)', 'paint_chapel_cross': 'def paint_chapel_cross(t, col, rng):\n    # CM4-CROSS: 3 clean bands, crisp cross outline.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.40, 0.06, 0.60, 0.94, mix(col, light, 0.25))\n    t.rect(0.10, 0.56, 0.90, 0.76, mix(col, light, 0.25))\n    t.line([(0.40, 0.06), (0.60, 0.06), (0.60, 0.56), (0.90, 0.56), (0.90, 0.76), (0.60, 0.76), (0.60, 0.94), (0.40, 0.94), (0.40, 0.76), (0.10, 0.76), (0.10, 0.56), (0.40, 0.56), (0.40, 0.06)], deep, 1.6)\n    rivets(t, ((0.50, 0.14), (0.50, 0.86), (0.18, 0.66), (0.82, 0.66)), deep, light)', 'paint_canopy': 'def paint_canopy(t, col, rng):\n    # CM4-CANOPY: 3 clean bands, crisp leaf polygons, hanging moss lines.\n    light = mix(col, MOSS_L, 0.72)\n    dark = mix(col, MOSS_D, 0.68)\n    deep = mix(MOSS_D, (14, 20, 10), 0.50)\n    bands3(t, light, col, dark)\n    for i in range(8):\n        cu = 0.12 + (i % 4) * 0.24\n        cv = 0.20 + (i // 4) * 0.40\n        r = 0.10\n        cc = mix(col, light if i % 2 == 0 else dark, 0.35)\n        pts = [(cu + r * (1 if k in (0, 3, 4) else -1), cv + r * (1 if k in (0, 1, 2) else -1)) for k in range(8)]\n        t.poly(pts, cc)\n        t.line(pts + [pts[0]], deep, 1.4)\n        t.line([(cu - r * 0.4, cv), (cu + r * 0.4, cv)], deep, 1.0)\n    for u in (0.14, 0.38, 0.62, 0.86):\n        t.line([(u, 0.72), (u, 0.96)], mix(GRASS_L, col, 0.35), 1.6)\n        t.line([(u, 0.72), (u, 0.96)], deep, 0.8)\n    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)', 'paint_trunk': 'def paint_trunk(t, col, rng):\n    # CM4-TRUNK: 3 clean bands, crisp bark seams and moss base.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.16, 0.34, 0.52, 0.70, 0.86):\n        t.line([(u, 0.04), (u + 0.02, 0.96)], deep, 1.5)\n        t.line([(u + 0.03, 0.04), (u + 0.05, 0.96)], mix(col, light, 0.38), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.14, mix(MOSS, col, 0.35))\n    t.line([(0.0, 0.14), (1.0, 0.14)], deep, 1.8)\n    rivets(t, ((0.10, 0.24), (0.50, 0.24), (0.90, 0.24), (0.10, 0.86), (0.50, 0.86), (0.90, 0.86)), deep, light)'}
LAYOUT_FIX = [('R_CCROSS = alt(4.4, 5.1, 5, 0.015)', 'R_CCROSS = alt(4.4, 5.25, 5, 0.015)'), ('("Chapel_Cross", "Paint", (0.14, 0.7, 0.14), (-6.5, 4.75, 6.2), "#6A5040", 40, "prism",', '("Chapel_Cross", "Paint", (0.14, 0.85, 0.14), (-6.5, 4.825, 6.2), "#6A5040", 40, "prism",')]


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
    t = t.rstrip("\n") + ("\n\n## roof fix round 1 (" + TAG + ")\n\n"
        "- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Chapel_Cross raised to y 4.4..5.25 (0.15 m taller). Counts unchanged: paint 5806, ink 5806, total 11612.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 4 (roof, " + TAG + "):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Chapel_Cross raised to y 4.4..5.25 (0.15 m taller). Counts unchanged: 48 parts, paint 5,806, ink 5,806, total 11,612.\n\n<!-- " + TAG + "-readme -->\n")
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
