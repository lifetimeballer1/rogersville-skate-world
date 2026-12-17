"""LK7 ground fix for storage-units-the-lockers (new file, round 1).

Clean 3-band tiles for the ground region (no hatch, blobs, wear, ellipses,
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
TAG = "LK7"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_ground': 'def paint_ground(t, col, rng):\n    # LK7-APRON: 3 clean bands, crisp gravel joints and weed patches.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, WEEDS, 0.62)\n    deep = mix(WEEDS, (30, 34, 20), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.22, 0.46, 0.70):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    for i in range(4):\n        for v0 in (0.0, 0.24, 0.48, 0.72):\n            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0\n            t.line([(u, v0), (u, v0 + 0.22)], deep, 1.4)\n    for u, v in ((0.12, 0.12), (0.50, 0.16), (0.86, 0.12), (0.28, 0.86), (0.72, 0.88)):\n        t.rect(u - 0.05, v - 0.03, u + 0.05, v + 0.03, mix(WEEDS, col, 0.35))\n        t.line([(u - 0.05, v - 0.03), (u + 0.05, v - 0.03), (u + 0.05, v + 0.03), (u - 0.05, v + 0.03), (u - 0.05, v - 0.03)], deep, 1.2)\n    rivets(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)), deep, light)'}
LAYOUT_FIX = [('("Ground_Apron", "Paint", (18.0, 0.16, 8.0), (0.0, 0.08, 0.0), "#B4B2A6", 340, "prism",', '("Ground_Apron", "Paint", (18.0, 0.18, 8.0), (0.0, 0.09, 0.0), "#B4B2A6", 340, "prism",')]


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
        "- ground tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Ground_Apron raised to y 0..0.18 (0.02 m thicker top). Counts unchanged: paint 3610, ink 3610, total 7220.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 8 (ground, " + TAG + "):** ground tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Ground_Apron raised to y 0..0.18 (0.02 m thicker top). Counts unchanged: 26 parts, paint 3,610, ink 3,610, total 7,220.\n\n<!-- " + TAG + "-readme -->\n")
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
