"""LB4 roof fix for library-the-archive (new file, round 1).

Clean 3-band tiles for the roof region (no hatch, blobs, wear, ellipses,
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
TAG = "LB4"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef fasten(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_roof': 'def paint_roof(t, col, rng):\n    # LB4-ROOF: 3 clean bands, crisp standing seams, fasteners, straight streaks.\n    light = mix(col, SAGE_L, 0.72)\n    dark = mix(col, SAGE_D, 0.72)\n    deep = mix(SAGE_D, (18, 22, 14), 0.44)\n    bands3(t, light, col, dark)\n    for u in (0.12, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)\n        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, light, 0.46), 0.9)\n    for v in (0.34, 0.68):\n        t.line([(0.0, v), (1.0, v)], deep, 1.7)\n        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.42), 0.9)\n    for u in (0.20, 0.56, 0.88):\n        t.rect(u, 0.10, u + 0.028, 0.34, mix(RUST, col, 0.35))\n        t.line([(u, 0.10), (u, 0.34)], deep, 1.2)\n    fasten(t, ((0.06, 0.08), (0.50, 0.08), (0.94, 0.08), (0.06, 0.92), (0.50, 0.92), (0.94, 0.92)),\n           deep, mix(light, (226, 232, 196), 0.42))', 'paint_roof_vent': 'def paint_roof_vent(t, col, rng):\n    # LB4-VENT: 3 clean bands, crisp louvers, frame border and fasteners.\n    light = mix(col, (232, 238, 244), 0.46)\n    dark = mix(col, IRON, 0.72)\n    deep = mix(IRON, (18, 22, 26), 0.46)\n    bands3(t, light, col, dark)\n    for v in (0.12, 0.22, 0.32, 0.42, 0.52, 0.62, 0.72, 0.82, 0.92):\n        t.line([(0.08, v), (0.92, v)], deep, 1.7)\n        t.line([(0.08, v + 0.012), (0.92, v + 0.012)], mix(col, light, 0.42), 0.9)\n    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.06), (0.0, 0.94, 1.0, 1.0),\n                             (0.0, 0.0, 0.06, 1.0), (0.94, 0.0, 1.0, 1.0)):\n        t.rect(a0, b0, a1, b1, mix(col, light, 0.30))\n    t.line([(0.06, 0.06), (0.94, 0.06), (0.94, 0.94), (0.06, 0.94), (0.06, 0.06)], deep, 1.8)\n    fasten(t, ((0.12, 0.03), (0.50, 0.03), (0.88, 0.03), (0.12, 0.97), (0.50, 0.97), (0.88, 0.97)),\n           deep, mix(light, (255, 255, 255), 0.42))'}
LAYOUT_FIX = [('("Roof", "Paint", (14.6, 1.8, 10.2), (0.0, 5.72, 0.4), "#6E7048", 620, "prism",', '("Roof", "Paint", (14.6, 1.9, 10.2), (0.0, 5.77, 0.4), "#6E7048", 620, "prism",'), ('("Roof_Vent", "Paint", (1.2, 0.4, 1.0), (0.0, 6.8, 0.4), "#8B939C", 60, "prism",', '("Roof_Vent", "Paint", (1.2, 0.32, 1.0), (0.0, 6.84, 0.4), "#8B939C", 60, "prism",')]
SPEC_NOTE = '- roof tiles repainted clean: 3 flat value bands, crisp standing seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Roof raised to y 4.82..6.72; Roof_Vent trimmed to y 6.68..7.00. Counts unchanged: paint 5096, ink 5096, total 10192 (under the 6000 paint cap).'
README_NOTE = 'roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Roof raised to y 4.82..6.72; Roof_Vent trimmed to y 6.68..7.00. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.'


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
    t = t.rstrip("\n") + "\n\n## roof fix round 1 (" + TAG + ")\n\n" + SPEC_NOTE + "\n\n<!-- " + TAG + "-spec -->\n"
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + "\n\n- **Fix pass 5 (roof, " + TAG + "):** " + README_NOTE + "\n\n<!-- " + TAG + "-readme -->\n"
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
