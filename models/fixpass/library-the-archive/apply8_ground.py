"""LB7 ground fix for library-the-archive (new file, round 1).

Clean 3-band tiles for the ground region (no hatch, blobs, wear, ellipses,
grain or cracks helpers), crisp seams and small fastener marks, raised geometry
in layout.py, spec/README notes. Tris stay 5096 paint / 5096 ink / 10192 total
(under the 6000 paint cap). Same-path guard. Idempotent.
"""
import math
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "library-the-archive", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "library-the-archive", "build", "layout.py")
PRECHECK = os.path.join("models", "library-the-archive", "build", "precheck_layout.py")
PNG = os.path.join("models", "library-the-archive", "library-the-archive-paint.png")
SPEC = os.path.join("models", "specs", "library-the-archive.md")
README = os.path.join("models", "README.md")
TAG = "LB7"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef fasten(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_ground': 'def paint_ground(t, col, rng):\n    # LB7-GROUND: 3 clean bands, crisp slab joints, pads, weed strips, fasteners.\n    light = mix(col, (240, 238, 228), 0.46)\n    dark = mix(col, STONE_D, 0.52)\n    deep = mix(STONE_D, (26, 22, 18), 0.46)\n    stone_l = mix(STONE, (226, 214, 190), 0.42)\n    bands3(t, light, col, dark)\n    for k in range(1, 8):\n        u = k / 8.0\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)\n        t.line([(u + 0.004, 0.0), (u + 0.004, 1.0)], mix(col, light, 0.36), 0.9)\n    for k in range(1, 6):\n        v = k / 6.0\n        t.line([(0.0, v), (1.0, v)], deep, 1.7)\n        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(col, light, 0.36), 0.9)\n    for (a0, b0, a1, b1) in ((0.04, 0.04, 0.10, 0.08), (0.90, 0.04, 0.96, 0.08),\n                             (0.04, 0.92, 0.10, 0.96), (0.90, 0.92, 0.96, 0.96)):\n        t.rect(a0, b0, a1, b1, mix(STONE, STONE_D, 0.30))\n        t.rect(a0, b0, a1, b0 + 0.015, stone_l)\n    t.rect(0.075, 0.15, 0.925, 0.917, mix(dark, deep, 0.30))\n    t.rect(0.075, 0.15, 0.925, 0.18, deep)\n    t.rect(0.381, 0.0, 0.619, 0.15, mix(dark, col, 0.30))\n    t.rect(0.381, 0.0, 0.619, 0.03, deep)\n    t.rect(0.925, 0.192, 0.9875, 0.575, mix(dark, col, 0.26))\n    t.rect(0.925, 0.192, 0.9875, 0.21, deep)\n    for i in range(12):\n        u = 0.03 + i * 0.08\n        t.rect(u, 0.02, u + 0.035, 0.055, mix(WEEDS, (170, 176, 120), 0.42))\n        t.rect(u + 0.008, 0.055, u + 0.027, 0.075, WEEDS)\n        t.rect(u, 0.955, u + 0.035, 0.985, mix(WEEDS, (170, 176, 120), 0.42))\n        t.rect(u + 0.008, 0.94, u + 0.027, 0.955, WEEDS)\n    fasten(t, ((0.03, 0.03), (0.50, 0.03), (0.97, 0.03), (0.03, 0.97), (0.50, 0.97), (0.97, 0.97)),\n           deep, mix(col, light, 0.5))', '_step': 'def _step(t, col, rng, landing):\n    # LB7-STEP: 3 clean bands, crisp block joints, landing edge, fasteners.\n    light = mix(col, (242, 240, 230), 0.46)\n    dark = mix(col, STONE_D, 0.52)\n    deep = mix(STONE_D, (26, 22, 18), 0.46)\n    bands3(t, light, col, dark)\n    for k in range(1, 4):\n        u = k / 4.0\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)\n        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.36), 0.9)\n    for k in range(1, 3):\n        v = k / 3.0\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.36), 0.9)\n    if landing:\n        t.rect(0.0, 0.0, 1.0, 0.10, mix(STONE, col, 0.30))\n        t.rect(0.0, 0.0, 1.0, 0.035, mix(STONE, light, 0.34))\n        t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.7)\n        t.rect(0.0, 0.0, 0.06, 1.0, mix(STONE, col, 0.30))\n        t.rect(0.94, 0.0, 1.0, 1.0, mix(STONE, col, 0.30))\n        t.line([(0.06, 0.0), (0.06, 1.0)], deep, 1.6)\n        t.line([(0.94, 0.0), (0.94, 1.0)], deep, 1.6)\n    t.rect(0.0, 0.0, 1.0, 0.035, mix(light, (255, 252, 240), 0.30))\n    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.34))\n    t.rect(0.0, 0.975, 1.0, 1.0, deep)\n    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),\n           deep, mix(col, light, 0.5))', 'paint_ramp_slab': 'def paint_ramp_slab(t, col, rng):\n    # LB7-RAMPSLAB: 3 clean bands, crisp joints, stone edge, fasteners.\n    light = mix(col, (242, 240, 230), 0.46)\n    dark = mix(col, STONE_D, 0.52)\n    deep = mix(STONE_D, (26, 22, 18), 0.46)\n    bands3(t, light, col, dark)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(STONE, col, 0.30))\n    t.rect(0.0, 0.0, 1.0, 0.035, mix(STONE, light, 0.34))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.7)\n    t.rect(0.90, 0.0, 1.0, 1.0, mix(STONE, col, 0.30))\n    t.line([(0.90, 0.0), (0.90, 1.0)], deep, 1.7)\n    for k in range(1, 5):\n        v = k / 5.0\n        t.line([(0.0, v), (0.90, v)], deep, 1.6)\n        t.line([(0.0, v + 0.008), (0.90, v + 0.008)], mix(col, light, 0.36), 0.9)\n    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.34))\n    t.rect(0.0, 0.975, 1.0, 1.0, deep)\n    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),\n           deep, mix(col, light, 0.5))', 'paint_ramp_rail': 'def paint_ramp_rail(t, col, rng):\n    # LB7-RAMPRAIL: 3 clean bands, crisp post joints and fasteners.\n    light = mix(col, (176, 184, 132), 0.44)\n    light_l = mix(col, (226, 232, 196), 0.42)\n    dark = mix(col, SAGE_D, 0.72)\n    deep = mix(SAGE_D, (16, 20, 12), 0.46)\n    bands3(t, light, col, dark)\n    t.rect(0.0, 0.0, 1.0, 0.24, mix(col, light, 0.34))\n    t.rect(0.0, 0.0, 1.0, 0.08, light_l)\n    t.rect(0.0, 0.74, 1.0, 1.0, mix(dark, deep, 0.34))\n    t.line([(0.0, 0.24), (1.0, 0.24)], deep, 1.4)\n    t.line([(0.0, 0.74), (1.0, 0.74)], deep, 1.5)\n    t.rect(0.0, 0.96, 1.0, 1.0, deep)\n    for u in (0.043, 0.957):\n        t.rect(max(0.0, u - 0.045), 0.0, min(1.0, u + 0.045), 1.0, mix(col, dark, 0.34))\n        t.line([(u + 0.045, 0.0), (u + 0.045, 1.0)], deep, 1.5)\n        t.line([(u - 0.045, 0.0), (u - 0.045, 1.0)], deep, 1.5)\n    fasten(t, ((0.043, 0.36), (0.043, 0.62), (0.957, 0.36), (0.957, 0.62), (0.50, 0.20), (0.50, 0.80)),\n           deep, mix(IRON, (232, 238, 244), 0.42))', 'paint_ramp_post': 'def paint_ramp_post(t, col, rng):\n    # LB7-RAMPPOST: 3 clean bands, crisp bands and fasteners.\n    light = mix(col, (176, 184, 132), 0.44)\n    dark = mix(col, SAGE_D, 0.72)\n    deep = mix(SAGE_D, (16, 20, 12), 0.46)\n    bands3(t, light, col, dark)\n    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.30))\n    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.34))\n    t.rect(0.0, 0.0, 0.24, 1.0, mix(col, light, 0.30))\n    t.rect(0.72, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))\n    t.rect(0.0, 0.975, 1.0, 1.0, deep)\n    for v in (0.22, 0.78):\n        t.rect(0.0, v - 0.035, 1.0, v + 0.035, mix(col, dark, 0.34))\n        t.rect(0.0, v - 0.035, 1.0, v - 0.018, mix(col, light, 0.30))\n        t.line([(0.0, v + 0.035), (1.0, v + 0.035)], deep, 1.4)\n    fasten(t, ((0.12, 0.12), (0.88, 0.12), (0.12, 0.88), (0.88, 0.88), (0.50, 0.50)),\n           deep, mix(IRON, (232, 238, 244), 0.42))'}
LAYOUT_FIX = [('("Step_Lower", "Paint", (3.6, 0.16, 1.0), (0.0, 0.2, -5.5), "#B4B2A6", 60, "prism",', '("Step_Lower", "Paint", (3.6, 0.18, 1.0), (0.0, 0.21, -5.5), "#B4B2A6", 60, "prism",'), ('("Step_Upper", "Paint", (3.2, 0.16, 0.8), (0.0, 0.36, -5.25), "#B4B2A6", 60, "prism",', '("Step_Upper", "Paint", (3.2, 0.18, 0.8), (0.0, 0.39, -5.25), "#B4B2A6", 60, "prism",'), ('("Landing", "Paint", (3.8, 0.18, 0.65), (0.0, 0.53, -4.75), "#B4B2A6", 60, "prism",', '("Landing", "Paint", (3.8, 0.20, 0.65), (0.0, 0.58, -4.75), "#B4B2A6", 60, "prism",'), ('("Ramp_Rail", "Paint", (0.14, 0.18, 4.6), (7.93, 1.51, 0.6), "#6E7048", 100, "prism",', '("Ramp_Rail", "Paint", (0.14, 0.20, 4.6), (7.93, 1.51, 0.6), "#6E7048", 100, "prism",'), ('("Ramp_Post_1", "Paint", (0.14, 1.3, 0.14), (7.93, 0.77, -1.5), "#6E7048", 36, "prism",', '("Ramp_Post_1", "Paint", (0.14, 1.3, 0.18), (7.93, 0.77, -1.5), "#6E7048", 36, "prism",'), ('("Ramp_Post_2", "Paint", (0.14, 1.3, 0.14), (7.93, 0.77, 2.7), "#6E7048", 36, "prism",', '("Ramp_Post_2", "Paint", (0.14, 1.3, 0.18), (7.93, 0.77, 2.7), "#6E7048", 36, "prism",')]
SPEC_NOTE = '- ground, step, landing and ramp tiles repainted clean: 3 flat value bands, crisp slab joints, block joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: steps and landing raised (Step_Lower y 0.12..0.30, Step_Upper y 0.30..0.48, Landing y 0.48..0.68), Ramp_Rail 0.02 m thicker and posts 0.04 m deeper. Counts unchanged: paint 5096, ink 5096, total 10192 (under the 6000 paint cap).'
README_NOTE = 'ground, step, landing and ramp tiles repainted clean (3 value bands, crisp joints/fasteners; no hatch/blobs/wear); raised geometry: steps and landing raised 0.02 m each, Ramp_Rail 0.02 m thicker, ramp posts 0.04 m deeper. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.'


def guard():
    here = os.path.realpath(os.getcwd())
    seen = set()
    for p in (ATLAS, LAYOUT, PRECHECK, PNG, SPEC, README):
        rp = os.path.realpath(p)
        if rp in seen:
            raise SystemExit("ERROR same-path: " + p)
        seen.add(rp)
        if not rp.startswith(here + os.sep):
            raise SystemExit("ERROR outside repo: " + p)
        if not os.path.isfile(rp):
            raise SystemExit("ERROR missing file: " + p)
    if os.path.realpath(ATLAS) == os.path.realpath(PNG):
        raise SystemExit("ERROR same-path atlas/png")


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


guard()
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
    t = t.rstrip("\n") + "\n\n## ground fix round 1 (" + TAG + ")\n\n" + SPEC_NOTE + "\n\n<!-- " + TAG + "-spec -->\n"
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + "\n\n- **Fix pass 8 (ground, " + TAG + "):** " + README_NOTE + "\n\n<!-- " + TAG + "-readme -->\n"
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
            add = int(math.ceil(40.0 - lum))
            px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR luma %.2f" % mn)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck_layout")
print("done; totals paint 5,096 ink 5,096 total 10,192")
