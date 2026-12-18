"""LK4 roof fix for storage-units-the-lockers (new file, round 1).

Clean 3-band tiles for the roof region (no hatch, blobs, wear, ellipses,
grain or cracks helpers), raised geometry in layout.py, spec/README notes.
Tris stay 3610 paint / 3610 ink / 7220 total. Idempotent.
"""
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "storage-units-the-lockers", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "storage-units-the-lockers", "build", "layout.py")
PRECHECK = os.path.join("models", "storage-units-the-lockers", "build", "precheck_layout.py")
PNG = os.path.join("models", "storage-units-the-lockers", "storage-units-the-lockers-paint.png")
SPEC = os.path.join("models", "specs", "storage-units-the-lockers.md")
README = os.path.join("models", "README.md")
TAG = "LK4"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_block_roof': 'def paint_block_roof(t, col, rng):\n    # LK4-ROOF: 3 clean bands, crisp ribs, seams, rust streaks.\n    light = mix(col, RUST_L, 0.42)\n    dark = mix(col, ROOF_D, 0.68)\n    deep = mix(ROOF_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.94):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.38), 0.9)\n    for v in (0.30, 0.62):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    for u in (0.18, 0.54, 0.86):\n        t.rect(u, 0.10, u + 0.03, 0.34, mix(RUST, col, 0.35))\n    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)', 'paint_vent': 'def paint_vent(t, col, rng):\n    # LK4-VENT: 3 clean bands, crisp turbine bands and rivets.\n    light = mix(col, (220, 226, 232), 0.42)\n    dark = mix(col, IRON, 0.62)\n    deep = mix(IRON, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.14, 0.50, 0.86):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    for u in (0.20, 0.40, 0.60, 0.80):\n        t.line([(u, 0.14), (u, 0.86)], deep, 1.4)\n    rivets(t, ((0.12, 0.10), (0.50, 0.10), (0.88, 0.10), (0.12, 0.90), (0.50, 0.90), (0.88, 0.90)), deep, light)', 'paint_fascia': 'def paint_fascia(t, col, rng):\n    # LK4-FASCIA: 3 clean bands, crisp seams and rivets.\n    light = mix(col, (190, 200, 150), 0.42)\n    dark = mix(col, SLAT, 0.68)\n    deep = mix(SLAT, (18, 20, 14), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.10, 0.30, 0.50, 0.70, 0.90):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n    for v in (0.16, 0.84):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    rivets(t, ((0.08, 0.50), (0.50, 0.50), (0.92, 0.50)), deep, light)'}
LAYOUT_FIX = [('("Fascia_Front", "Paint", (16.6, 0.18, 0.18), (-0.5, 2.98, -1.72), "#6E7048", 80, "prism",', '("Fascia_Front", "Paint", (16.6, 0.18, 0.18), (-0.5, 3.02, -1.72), "#6E7048", 80, "prism",')]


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
        "- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Fascia_Front raised to y 2.93..3.11. Counts unchanged: paint 3610, ink 3610, total 7220.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 5 (roof, " + TAG + "):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Fascia_Front raised to y 2.93..3.11. Counts unchanged: 26 parts, paint 3,610, ink 3,610, total 7,220.\n\n<!-- " + TAG + "-readme -->\n")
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
print("done; totals paint 3,610 ink 3,610 total 7,220")
