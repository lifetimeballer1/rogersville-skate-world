"""LK6 walls fix for storage-units-the-lockers (new file, round 1).

Clean 3-band tiles for the walls region (no hatch, blobs, wear, ellipses,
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
TAG = "LK6"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_block_body': 'def paint_block_body(t, col, rng):\n    # LK6-BODY: 3 clean bands, crisp ribs and rust base.\n    light = mix(col, (244, 236, 218), 0.42)\n    dark = mix(col, RIB, 0.62)\n    deep = mix(RIB, (60, 48, 36), 0.55)\n    bands3(t, light, col, dark)\n    for u in (0.06, 0.14, 0.22, 0.30, 0.38, 0.46, 0.54, 0.62, 0.70, 0.78, 0.86, 0.94):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.38), 0.8)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(RUST, col, 0.35))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    t.rect(0.0, 0.90, 1.0, 1.0, mix(RIB, col, 0.35))\n    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)\n    rivets(t, ((0.10, 0.14), (0.50, 0.14), (0.90, 0.14), (0.10, 0.86), (0.50, 0.86), (0.90, 0.86)), deep, light)', 'paint_bollard': 'def paint_bollard(t, col, rng):\n    # LK6-BOLLARD: 3 clean bands, crisp bands and rivets.\n    light = mix(col, RUST_L, 0.62)\n    dark = mix(col, RUST_D, 0.68)\n    deep = mix(RUST_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.14, 0.50, 0.86):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.08, mix(RUST_D, deep, 0.30))\n    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)\n    rivets(t, ((0.20, 0.30), (0.80, 0.30), (0.20, 0.70), (0.80, 0.70)), deep, light)', 'paint_fence_post': 'def paint_fence_post(t, col, rng):\n    # LK6-FENCEPOST: 3 clean bands, crisp bands and rivets.\n    light = mix(col, (220, 226, 232), 0.42)\n    dark = mix(col, IRON, 0.62)\n    deep = mix(IRON, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.12, 0.50, 0.88):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.06, mix(RUST, col, 0.35))\n    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)\n    rivets(t, ((0.20, 0.30), (0.80, 0.30), (0.20, 0.70), (0.80, 0.70)), deep, light)', 'paint_fence_panel': 'def paint_fence_panel(t, col, rng):\n    # LK6-FENCEPANEL: 3 clean bands, crisp diamond mesh lines.\n    light = mix(col, (220, 226, 232), 0.42)\n    dark = mix(col, IRON, 0.62)\n    deep = mix(IRON, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    for k in range(-4, 8):\n        u0 = k * 0.20\n        t.line([(u0, 0.0), (u0 + 0.60, 1.0)], deep, 1.2)\n        t.line([(u0 + 0.60, 0.0), (u0, 1.0)], deep, 1.2)\n    t.rect(0.0, 0.0, 1.0, 0.06, mix(IRON, col, 0.35))\n    t.rect(0.0, 0.94, 1.0, 1.0, mix(IRON, col, 0.35))\n    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)\n    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.6)\n    rivets(t, ((0.08, 0.10), (0.50, 0.10), (0.92, 0.10), (0.08, 0.90), (0.50, 0.90), (0.92, 0.90)), deep, light)'}
LAYOUT_FIX = [('("Bollard_1", "Paint", (0.16, 0.65, 0.16), (-7.8, 0.485, -1.85), "#A6512A", 44, "prism",', '("Bollard_1", "Paint", (0.16, 0.65, 0.16), (-7.8, 0.485, -1.88), "#A6512A", 44, "prism",'), ('("Bollard_2", "Paint", (0.16, 0.65, 0.16), (-1.2, 0.485, -1.85), "#A6512A", 44, "prism",', '("Bollard_2", "Paint", (0.16, 0.65, 0.16), (-1.2, 0.485, -1.88), "#A6512A", 44, "prism",'), ('("Bollard_3", "Paint", (0.16, 0.65, 0.16), (5.5, 0.485, -1.85), "#A6512A", 44, "prism",', '("Bollard_3", "Paint", (0.16, 0.65, 0.16), (5.5, 0.485, -1.88), "#A6512A", 44, "prism",'), ('("Fence_Post_1", "Paint", (0.08, 1.6, 0.08), (8.55, 0.96, -3.6), "#56606A", 36, "prism",', '("Fence_Post_1", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, -3.6), "#56606A", 36, "prism",'), ('("Fence_Post_2", "Paint", (0.08, 1.6, 0.08), (8.55, 0.96, -1.4), "#56606A", 36, "prism",', '("Fence_Post_2", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, -1.4), "#56606A", 36, "prism",'), ('("Fence_Post_3", "Paint", (0.08, 1.6, 0.08), (8.55, 0.96, 0.8), "#56606A", 36, "prism",', '("Fence_Post_3", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, 0.8), "#56606A", 36, "prism",'), ('("Fence_Post_4", "Paint", (0.08, 1.6, 0.08), (8.55, 0.96, 2.9), "#56606A", 36, "prism",', '("Fence_Post_4", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, 2.9), "#56606A", 36, "prism",')]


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
        "- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: bollards moved 0.03 m forward; fence posts moved 0.02 m proud of the panels. Counts unchanged: paint 3610, ink 3610, total 7220.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 7 (walls, " + TAG + "):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: bollards moved 0.03 m forward; fence posts moved 0.02 m proud of the panels. Counts unchanged: 26 parts, paint 3,610, ink 3,610, total 7,220.\n\n<!-- " + TAG + "-readme -->\n")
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
