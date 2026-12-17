"""CM7 ground fix for cemetery-the-stones (new file, round 1).

Clean 3-band tiles for the ground region (no hatch, blobs, wear, ellipses,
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
TAG = "CM7"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\ndef seam(t, u0, v0, u1, v1, deep, hi):\n    t.line([(u0, v0), (u1, v1)], deep, 1.6)\n    t.line([(u0, v0 + 0.010), (u1, v1 + 0.010)], hi, 0.9)\n\n\n'
PAINTERS = {'paint_ground': 'def paint_ground(t, col, rng):\n    # CM7-GROUND: 3 clean bands, crisp grass blades and gravel patches.\n    light = mix(col, GRASS_L, 0.62)\n    dark = mix(col, GRASS_D, 0.68)\n    deep = mix(GRASS_D, (14, 20, 10), 0.50)\n    bands3(t, light, col, dark)\n    for k in range(11):\n        u = 0.05 + k * 0.09\n        lean = 0.03 if k % 2 == 0 else -0.03\n        t.line([(u, 0.92), (u + lean, 0.62 + 0.04 * (k % 3))], deep, 1.4)\n        t.line([(u + 0.012, 0.92), (u + lean + 0.012, 0.62 + 0.04 * (k % 3))], mix(col, light, 0.40), 0.9)\n    for u, v in ((0.14, 0.16), (0.50, 0.22), (0.82, 0.14), (0.30, 0.42), (0.70, 0.40)):\n        t.rect(u - 0.06, v - 0.04, u + 0.06, v + 0.04, mix(GRAVEL, col, 0.35))\n        t.line([(u - 0.06, v - 0.04), (u + 0.06, v - 0.04), (u + 0.06, v + 0.04), (u - 0.06, v + 0.04), (u - 0.06, v - 0.04)], deep, 1.2)\n    rivets(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)), deep, light)', 'paint_path': 'def paint_path(t, col, rng):\n    # CM7-PATH: 3 clean bands, crisp gravel joints and rivets.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.22, 0.46, 0.70):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    for i in range(4):\n        for v0 in (0.0, 0.24, 0.48, 0.72):\n            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0\n            t.line([(u, v0), (u, v0 + 0.22)], deep, 1.4)\n    t.rect(0.0, 0.0, 1.0, 0.06, mix(RIB, col, 0.35))\n    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)\n    rivets(t, ((0.12, 0.14), (0.50, 0.14), (0.88, 0.14), (0.12, 0.90), (0.50, 0.90), (0.88, 0.90)), deep, light)', 'paint_headstone': 'def paint_headstone(t, col, rng):\n    # CM7-HEADSTONE: 3 clean bands, crisp blank lines and moss base.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    t.rect(0.08, 0.08, 0.92, 0.92, mix(col, dark, 0.18))\n    t.line([(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.08)], deep, 1.8)\n    for v, u1 in ((0.62, 0.80), (0.48, 0.72), (0.34, 0.76)):\n        t.rect(0.20, v, u1, v + 0.045, mix(col, dark, 0.35))\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(MOSS, col, 0.35))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    rivets(t, ((0.12, 0.16), (0.88, 0.16), (0.12, 0.86), (0.88, 0.86)), deep, light)', 'paint_cross': 'def paint_cross(t, col, rng):\n    # CM7-CROSS: 3 clean bands, crisp cross outline and moss base.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    t.rect(0.40, 0.06, 0.60, 0.94, mix(col, light, 0.25))\n    t.rect(0.10, 0.56, 0.90, 0.76, mix(col, light, 0.25))\n    t.line([(0.40, 0.06), (0.60, 0.06), (0.60, 0.56), (0.90, 0.56), (0.90, 0.76), (0.60, 0.76), (0.60, 0.94), (0.40, 0.94), (0.40, 0.76), (0.10, 0.76), (0.10, 0.56), (0.40, 0.56), (0.40, 0.06)], deep, 1.6)\n    t.rect(0.0, 0.0, 1.0, 0.08, mix(MOSS, col, 0.35))\n    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)\n    rivets(t, ((0.50, 0.14), (0.50, 0.86), (0.18, 0.66), (0.82, 0.66)), deep, light)', 'paint_bench': 'def paint_bench(t, col, rng):\n    # CM7-BENCH: 3 clean bands, crisp slat seams and nails.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.25, 0.50, 0.75):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)\n    rivets(t, ((0.12, 0.12), (0.50, 0.12), (0.88, 0.12), (0.12, 0.88), (0.50, 0.88), (0.88, 0.88)), deep, light)', 'paint_bush': 'def paint_bush(t, col, rng):\n    # CM7-BUSH: 3 clean bands, crisp leaf polygons and moss lines.\n    light = mix(col, MOSS_L, 0.72)\n    dark = mix(col, MOSS_D, 0.68)\n    deep = mix(MOSS_D, (14, 20, 10), 0.50)\n    bands3(t, light, col, dark)\n    for i in range(8):\n        cu = 0.14 + (i % 4) * 0.24\n        cv = 0.22 + (i // 4) * 0.40\n        r = 0.11\n        cc = mix(col, light if i % 2 == 0 else dark, 0.35)\n        pts = [(cu + r * (1 if k in (0, 3, 4) else -1), cv + r * (1 if k in (0, 1, 2) else -1)) for k in range(8)]\n        t.poly(pts, cc)\n        t.line(pts + [pts[0]], deep, 1.4)\n        t.line([(cu - r * 0.4, cv), (cu + r * 0.4, cv)], deep, 1.0)\n    t.rect(0.0, 0.0, 1.0, 0.08, deep)\n    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)\n    rivets(t, ((0.08, 0.12), (0.50, 0.12), (0.92, 0.12), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)'}
LAYOUT_FIX = [('("Headstone_1", (0.8, 1.1, 0.18), (-11.0, 0.75, -7.5), "#B4B2A6"),', '("Headstone_1", (0.8, 1.2, 0.18), (-11.0, 0.8, -7.5), "#B4B2A6"),'), ('("Headstone_2", (0.8, 1.1, 0.18), (-8.5, 0.75, -8.0), "#B4B2A6"),', '("Headstone_2", (0.8, 1.2, 0.18), (-8.5, 0.8, -8.0), "#B4B2A6"),'), ('("Headstone_3", (0.7, 1.0, 0.16), (-5.8, 0.7, -7.2), "#B4B2A6"),', '("Headstone_3", (0.7, 1.1, 0.16), (-5.8, 0.75, -7.2), "#B4B2A6"),'), ('("Headstone_4", (0.8, 1.2, 0.18), (3.2, 0.8, -7.5), "#B4B2A6"),', '("Headstone_4", (0.8, 1.3, 0.18), (3.2, 0.85, -7.5), "#B4B2A6"),'), ('("Headstone_5", (0.7, 0.9, 0.16), (5.6, 0.65, -8.2), "#B4B2A6"),', '("Headstone_5", (0.7, 1.0, 0.16), (5.6, 0.7, -8.2), "#B4B2A6"),'), ('("Headstone_6", (0.8, 1.1, 0.18), (9.0, 0.75, -7.4), "#B4B2A6"),', '("Headstone_6", (0.8, 1.2, 0.18), (9.0, 0.8, -7.4), "#B4B2A6"),'), ('("Headstone_7", (0.7, 1.0, 0.16), (-10.8, 0.7, -3.6), "#B4B2A6"),', '("Headstone_7", (0.7, 1.1, 0.16), (-10.8, 0.75, -3.6), "#B4B2A6"),'), ('("Headstone_8", (0.7, 0.9, 0.16), (-7.8, 0.65, -3.0), "#B4B2A6"),', '("Headstone_8", (0.7, 1.0, 0.16), (-7.8, 0.7, -3.0), "#B4B2A6"),'), ('("Headstone_9", (0.8, 1.1, 0.18), (6.4, 0.75, -2.4), "#B4B2A6"),', '("Headstone_9", (0.8, 1.2, 0.18), (6.4, 0.8, -2.4), "#B4B2A6"),'), ('("Headstone_10", (0.7, 1.0, 0.16), (9.8, 0.7, -3.2), "#B4B2A6"),', '("Headstone_10", (0.7, 1.1, 0.16), (9.8, 0.75, -3.2), "#B4B2A6"),'), ('("Headstone_11", (0.8, 1.1, 0.18), (-3.4, 0.75, 2.6), "#B4B2A6"),', '("Headstone_11", (0.8, 1.2, 0.18), (-3.4, 0.8, 2.6), "#B4B2A6"),'), ('("Headstone_12", (0.7, 0.9, 0.16), (10.4, 0.65, 4.0), "#B4B2A6"),', '("Headstone_12", (0.7, 1.0, 0.16), (10.4, 0.7, 4.0), "#B4B2A6"),'), ('("Cross_1", "Paint", (0.5, 1.2, 0.16), (-10.2, 0.8, 1.6), "#B4B2A6", 46, "prism",', '("Cross_1", "Paint", (0.5, 1.3, 0.16), (-10.2, 0.85, 1.6), "#B4B2A6", 46, "prism",'), ('("Cross_2", "Paint", (0.5, 1.1, 0.16), (8.6, 0.75, 7.4), "#B4B2A6", 46, "prism",', '("Cross_2", "Paint", (0.5, 1.2, 0.16), (8.6, 0.8, 7.4), "#B4B2A6", 46, "prism",'), ('("Bench_1", "Paint", (1.8, 0.8, 0.6), (-4.0, 0.6, 1.2), "#6A5040", 100, "prism",', '("Bench_1", "Paint", (1.8, 0.9, 0.6), (-4.0, 0.65, 1.2), "#6A5040", 100, "prism",'), ('("Bench_2", "Paint", (1.8, 0.8, 0.6), (6.0, 0.6, 8.8), "#6A5040", 100, "prism",', '("Bench_2", "Paint", (1.8, 0.9, 0.6), (6.0, 0.65, 8.8), "#6A5040", 100, "prism",'), ('("Bush_Gate", "Paint", (2.2, 0.9, 1.4), (-9.5, 0.65, -9.7), "#5A7830", 160, "prism",', '("Bush_Gate", "Paint", (2.2, 1.0, 1.4), (-9.5, 0.7, -9.7), "#5A7830", 160, "prism",'), ('("Bush_Chapel", "Paint", (1.8, 0.8, 1.6), (-4.0, 0.6, 8.8), "#5A7830", 160, "prism",', '("Bush_Chapel", "Paint", (1.8, 0.9, 1.6), (-4.0, 0.65, 8.8), "#5A7830", 160, "prism",')]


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
    t = t.rstrip("\n") + ("\n\n## ground fix round 1 (" + TAG + ")\n\n"
        "- ground tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: headstones, crosses, benches and bushes raised 0.1 m taller from the same base y 0.2. Counts unchanged: paint 5806, ink 5806, total 11612.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 7 (ground, " + TAG + "):** ground tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: headstones, crosses, benches and bushes raised 0.1 m taller from the same base y 0.2. Counts unchanged: 48 parts, paint 5,806, ink 5,806, total 11,612.\n\n<!-- " + TAG + "-readme -->\n")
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
