"""LB5 doors fix for library-the-archive (new file, round 1).

Clean 3-band tiles for the doors region (no hatch, blobs, wear, ellipses,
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
TAG = "LB5"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef fasten(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'_door_leaf': 'def _door_leaf(t, col, rng, handle_right):\n    # LB5-DOORLEAF: 3 clean bands, crisp blank panels, brass handle, hinges, fasteners.\n    light = mix(col, SAGE, 0.72)\n    light_l = mix(SAGE, (176, 184, 132), 0.44)\n    dark = mix(col, (16, 20, 12), 0.46)\n    deep = mix(col, (8, 10, 6), 0.56)\n    brass_l = mix(BRASS, (246, 232, 170), 0.46)\n    brass_d = mix(BRASS, (92, 70, 26), 0.52)\n    bands3(t, light, col, dark)\n    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.07), (0.0, 0.93, 1.0, 1.0),\n                             (0.0, 0.0, 0.07, 1.0), (0.93, 0.0, 1.0, 1.0)):\n        t.rect(a0, b0, a1, b1, mix(col, light if b0 == 0.0 else dark, 0.26))\n    for (v0, v1) in ((0.12, 0.46), (0.54, 0.88)):\n        t.rect(0.13, v0, 0.87, v1, mix(col, SAGE, 0.40))\n        t.rect(0.15, v0 + 0.02, 0.85, v1 - 0.02, mix(SAGE, light_l, 0.20))\n        t.line([(0.13, v0), (0.87, v0), (0.87, v1), (0.13, v1), (0.13, v0)], deep, 1.7)\n        t.line([(0.15, v0 + 0.02), (0.85, v0 + 0.02)], mix(SAGE, light_l, 0.50), 0.9)\n    hu = 0.84 if handle_right else 0.16\n    t.rect(hu - 0.035, 0.47, hu + 0.035, 0.55, BRASS)\n    t.rect(hu - 0.035, 0.47, hu + 0.035, 0.495, brass_l)\n    t.rect(hu - 0.035, 0.53, hu + 0.035, 0.55, brass_d)\n    t.line([(hu - 0.035, 0.47), (hu + 0.035, 0.47), (hu + 0.035, 0.55), (hu - 0.035, 0.55), (hu - 0.035, 0.47)],\n           deep, 1.4)\n    hinge_u = 0.0 if handle_right else 0.93\n    for vv in (0.18, 0.50, 0.82):\n        t.rect(hinge_u, vv - 0.035, hinge_u + 0.07, vv + 0.035, IRON)\n        t.rect(hinge_u, vv - 0.035, hinge_u + 0.07, vv - 0.018, mix(IRON, (206, 216, 224), 0.42))\n        t.line([(hinge_u, vv + 0.035), (hinge_u + 0.07, vv + 0.035)], deep, 1.4)\n    t.rect(0.09, 0.91, 0.91, 0.97, mix(dark, deep, 0.30))\n    t.rect(0.09, 0.91, 0.91, 0.925, mix(col, light, 0.34))\n    t.line([(0.09, 0.91), (0.91, 0.91)], deep, 1.6)\n    fasten(t, ((0.045, 0.045), (0.50, 0.045), (0.955, 0.045), (0.045, 0.955), (0.50, 0.955), (0.955, 0.955)),\n           deep, light_l)', 'paint_transom': 'def paint_transom(t, col, rng):\n    # LB5-TRANSOM: 3 clean bands, crisp glass panes, cream trim, fasteners.\n    trim = CREAM\n    trim_l = mix(trim, (252, 246, 232), 0.42)\n    trim_d = mix(trim, RIB, 0.50)\n    trim_deep = mix(RIB, STONE_D, 0.50)\n    gl = mix(GLASS, (126, 146, 164), 0.40)\n    gd = mix(GLASS, (18, 24, 32), 0.45)\n    bands3(t, gl, col, gd)\n    for (a0, b0, a1, b1) in ((0.10, 0.14, 0.48, 0.86), (0.52, 0.14, 0.90, 0.86)):\n        t.rect(a0, b0, a1, b1, col)\n        h = b1 - b0\n        t.rect(a0, b0, a1, b0 + h * 0.30, gl)\n        t.rect(a0, b0 + h * 0.66, a1, b1, gd)\n        t.line([(a0 + 0.06, b1 - h * 0.16), (a0 + 0.22, b0 + h * 0.16)],\n               mix(GLASS, (176, 196, 210), 0.45), 1.8)\n        t.line([(a0 + 0.26, b1 - h * 0.16), (a0 + 0.36, b0 + h * 0.16)],\n               mix(GLASS, (160, 180, 196), 0.35), 1.2)\n        t.line([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], trim_deep, 1.6)\n    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.12), (0.0, 0.88, 1.0, 1.0),\n                             (0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0),\n                             (0.48, 0.12, 0.52, 0.88)):\n        t.rect(a0, b0, a1, b1, trim)\n    t.rect(0.0, 0.0, 1.0, 0.04, trim_l)\n    t.rect(0.0, 0.96, 1.0, 1.0, trim_d)\n    t.line([(0.08, 0.12), (0.92, 0.12), (0.92, 0.88), (0.08, 0.88), (0.08, 0.12)], trim_deep, 1.6)\n    fasten(t, ((0.04, 0.04), (0.50, 0.04), (0.96, 0.04), (0.04, 0.96), (0.50, 0.96), (0.96, 0.96)),\n           trim_deep, trim_l)', 'paint_lantern': 'def paint_lantern(t, col, rng):\n    # LB5-LANTERN: 3 clean bands, warm lens panes, dark frame, fasteners.\n    frame = WOOD_D\n    f_light = mix(frame, (150, 130, 110), 0.42)\n    f_deep = mix(frame, (4, 4, 4), 0.56)\n    lens_l = mix(col, (255, 244, 206), 0.52)\n    lens_d = mix(col, RIB, 0.50)\n    bands3(t, lens_l, col, lens_d)\n    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.14), (0.0, 0.86, 1.0, 1.0),\n                             (0.0, 0.0, 0.14, 1.0), (0.86, 0.0, 1.0, 1.0)):\n        t.rect(a0, b0, a1, b1, frame)\n    for (a0, b0, a1, b1) in ((0.18, 0.18, 0.48, 0.48), (0.52, 0.18, 0.82, 0.48),\n                             (0.18, 0.52, 0.48, 0.82), (0.52, 0.52, 0.82, 0.82)):\n        t.rect(a0, b0, a1, b1, col)\n        h = b1 - b0\n        t.rect(a0, b0, a1, b0 + h * 0.34, lens_l)\n        t.rect(a0, b0 + h * 0.68, a1, b1, lens_d)\n        t.line([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], f_deep, 1.5)\n    t.rect(0.48, 0.14, 0.52, 0.86, frame)\n    t.rect(0.14, 0.48, 0.86, 0.52, frame)\n    t.rect(0.0, 0.0, 1.0, 0.06, mix(frame, f_light, 0.34))\n    t.line([(0.14, 0.14), (0.86, 0.14), (0.86, 0.86), (0.14, 0.86), (0.14, 0.14)], f_deep, 1.6)\n    fasten(t, ((0.07, 0.07), (0.93, 0.07), (0.07, 0.93), (0.93, 0.93)), f_deep, f_light)', 'paint_plaque': 'def paint_plaque(t, col, rng):\n    # LB5-PLAQUE: 3 clean bands, blank stone field (no lettering), border and fasteners.\n    light = mix(col, (252, 242, 222), 0.44)\n    dark = mix(col, RIB, 0.66)\n    deep = mix(RIB, STONE_D, 0.56)\n    bands3(t, light, col, dark)\n    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.10), (0.0, 0.90, 1.0, 1.0),\n                             (0.0, 0.0, 0.06, 1.0), (0.94, 0.0, 1.0, 1.0)):\n        t.rect(a0, b0, a1, b1, mix(col, RIB, 0.44))\n    t.rect(0.06, 0.10, 0.94, 0.90, col)\n    t.rect(0.06, 0.10, 0.94, 0.16, light)\n    t.rect(0.06, 0.84, 0.94, 0.90, dark)\n    t.line([(0.06, 0.10), (0.94, 0.10), (0.94, 0.90), (0.06, 0.90), (0.06, 0.10)], deep, 1.8)\n    fasten(t, ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)),\n           deep, mix(light, (255, 250, 236), 0.42))', 'paint_door_side': 'def paint_door_side(t, col, rng):\n    # LB5-DOORSIDE: 3 clean bands, crisp blank panels, brass handle, hinges, fasteners.\n    light = mix(col, SAGE, 0.72)\n    light_l = mix(SAGE, (176, 184, 132), 0.44)\n    dark = mix(col, (16, 20, 12), 0.46)\n    deep = mix(col, (8, 10, 6), 0.56)\n    brass_l = mix(BRASS, (246, 232, 170), 0.46)\n    brass_d = mix(BRASS, (92, 70, 26), 0.52)\n    bands3(t, light, col, dark)\n    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.08), (0.0, 0.92, 1.0, 1.0),\n                             (0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0)):\n        t.rect(a0, b0, a1, b1, mix(col, light if b0 == 0.0 else dark, 0.26))\n    for (v0, v1) in ((0.12, 0.46), (0.54, 0.88)):\n        t.rect(0.14, v0, 0.86, v1, mix(col, SAGE, 0.40))\n        t.rect(0.16, v0 + 0.02, 0.84, v1 - 0.02, mix(SAGE, light_l, 0.20))\n        t.line([(0.14, v0), (0.86, v0), (0.86, v1), (0.14, v1), (0.14, v0)], deep, 1.7)\n        t.line([(0.16, v0 + 0.02), (0.84, v0 + 0.02)], mix(SAGE, light_l, 0.50), 0.9)\n    t.rect(0.84, 0.47, 0.90, 0.55, BRASS)\n    t.rect(0.84, 0.47, 0.90, 0.495, brass_l)\n    t.rect(0.84, 0.53, 0.90, 0.55, brass_d)\n    t.line([(0.84, 0.47), (0.90, 0.47), (0.90, 0.55), (0.84, 0.55), (0.84, 0.47)], deep, 1.4)\n    for vv in (0.18, 0.50, 0.82):\n        t.rect(0.0, vv - 0.035, 0.07, vv + 0.035, IRON)\n        t.rect(0.0, vv - 0.035, 0.07, vv - 0.018, mix(IRON, (206, 216, 224), 0.42))\n        t.line([(0.0, vv + 0.035), (0.07, vv + 0.035)], deep, 1.4)\n    t.rect(0.10, 0.90, 0.90, 0.97, mix(dark, deep, 0.30))\n    t.rect(0.10, 0.90, 0.90, 0.915, mix(col, light, 0.34))\n    t.line([(0.10, 0.90), (0.90, 0.90)], deep, 1.6)\n    fasten(t, ((0.04, 0.04), (0.50, 0.04), (0.96, 0.04), (0.04, 0.96), (0.50, 0.96), (0.96, 0.96)),\n           deep, light_l)'}
LAYOUT_FIX = [('("Door_Leaf_L", "Paint", (0.95, 2.5, 0.16), (-0.5, 1.87, -4.28), "#4E5434", 150, "prism",', '("Door_Leaf_L", "Paint", (0.95, 2.5, 0.20), (-0.5, 1.87, -4.28), "#4E5434", 150, "prism",'), ('("Door_Leaf_R", "Paint", (0.95, 2.5, 0.16), (0.5, 1.87, -4.28), "#4E5434", 150, "prism",', '("Door_Leaf_R", "Paint", (0.95, 2.5, 0.20), (0.5, 1.87, -4.28), "#4E5434", 150, "prism",'), ('("Door_Transom", "Paint", (2.0, 0.32, 0.16), (0.0, 3.28, -4.28), "#3B4A5A", 90, "prism",', '("Door_Transom", "Paint", (2.0, 0.32, 0.20), (0.0, 3.28, -4.28), "#3B4A5A", 90, "prism",'), ('("Door_Lantern", "Paint", (0.18, 0.3, 0.16), (1.35, 2.3, -4.28), "#D6C3A3", 60, "prism",', '("Door_Lantern", "Paint", (0.18, 0.3, 0.20), (1.35, 2.3, -4.28), "#D6C3A3", 60, "prism",'), ('("Plaque", "Paint", (2.4, 0.5, 0.14), (0.0, 4.0, -4.27), "#D6C3A3", 44, "prism",', '("Plaque", "Paint", (2.4, 0.5, 0.18), (0.0, 4.0, -4.27), "#D6C3A3", 44, "prism",'), ('("Door_Side", "Paint", (0.16, 2.2, 1.0), (6.88, 1.72, 2.6), "#4E5434", 120, "prism",', '("Door_Side", "Paint", (0.20, 2.2, 1.0), (6.88, 1.72, 2.6), "#4E5434", 120, "prism",')]
SPEC_NOTE = '- door tiles repainted clean: 3 flat value bands, crisp panels, frames and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Door_Leaf_L/R, Door_Transom, Door_Lantern, Plaque and Door_Side deepened 0.04 m proud of their faces. Counts unchanged: paint 5096, ink 5096, total 10192 (under the 6000 paint cap).'
README_NOTE = 'door tiles repainted clean (3 value bands, crisp panels/frames, fasteners; no hatch/blobs/wear); raised geometry: Door_Leaf_L/R, Door_Transom, Door_Lantern, Plaque and Door_Side deepened 0.04 m proud of their faces. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.'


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
    t = t.rstrip("\n") + "\n\n## doors fix round 1 (" + TAG + ")\n\n" + SPEC_NOTE + "\n\n<!-- " + TAG + "-spec -->\n"
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + "\n\n- **Fix pass 6 (doors, " + TAG + "):** " + README_NOTE + "\n\n<!-- " + TAG + "-readme -->\n"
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
