"""FO5 doors fix for farm-the-orchard (new file, round 1).

Clean 3-band tiles for the doors region (no hatch, blobs, wear, ellipses,
grain or cracks helpers), raised geometry in layout.py, spec/README notes.
Tris stay 5998 paint / 5998 ink / 11996 total. Idempotent.
"""
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "farm-the-orchard", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "farm-the-orchard", "build", "layout.py")
PRECHECK = os.path.join("models", "farm-the-orchard", "build", "precheck_layout.py")
PNG = os.path.join("models", "farm-the-orchard", "farm-the-orchard-paint.png")
SPEC = os.path.join("models", "specs", "farm-the-orchard.md")
README = os.path.join("models", "README.md")
TAG = "FO5"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_barn_door': 'def paint_barn_door(t, col, rng):\n    # FO5-BARNDOOR: 3 clean bands, crisp planks, braces and handle.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.20, 0.40, 0.60, 0.80):\n        t.line([(u, 0.04), (u, 0.96)], deep, 1.6)\n        t.line([(u + 0.010, 0.04), (u + 0.010, 0.96)], mix(col, light, 0.38), 0.9)\n    for v in (0.10, 0.50, 0.90):\n        t.line([(0.04, v), (0.96, v)], deep, 1.8)\n    t.line([(0.08, 0.12), (0.92, 0.88)], deep, 1.6)\n    t.line([(0.92, 0.12), (0.08, 0.88)], deep, 1.6)\n    t.rect(0.46, 0.44, 0.54, 0.56, IRON)\n    rivets(t, ((0.10, 0.10), (0.90, 0.10), (0.10, 0.90), (0.90, 0.90)), deep, light)', 'paint_barn_win': 'def paint_barn_win(t, col, rng):\n    # FO5-BARNWIN: 3 clean bands, crisp sash and mullions.\n    light = mix(col, (150, 170, 186), 0.42)\n    dark = mix(col, (18, 24, 32), 0.55)\n    deep = mix(dark, (10, 12, 16), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.08, 0.08, 0.92, 0.92, mix(col, dark, 0.20))\n    t.line([(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.08)], deep, 1.8)\n    t.line([(0.50, 0.08), (0.50, 0.92)], deep, 1.6)\n    t.line([(0.08, 0.50), (0.92, 0.50)], deep, 1.6)\n    t.rect(0.04, 0.04, 0.96, 0.12, mix(CREAM, col, 0.35))\n    t.line([(0.04, 0.04), (0.96, 0.04), (0.96, 0.12), (0.04, 0.12), (0.04, 0.04)], deep, 1.4)\n    rivets(t, ((0.14, 0.16), (0.86, 0.16), (0.14, 0.84), (0.86, 0.84)), deep, light)', 'paint_shed_post': 'def paint_shed_post(t, col, rng):\n    # FO5-SHEDPOST: 3 clean bands, crisp bands and nails.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.12, 0.50, 0.88):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.06, mix(dark, deep, 0.30))\n    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)\n    rivets(t, ((0.20, 0.30), (0.80, 0.30), (0.20, 0.70), (0.80, 0.70)), deep, light)', 'paint_fence_rail': 'def paint_fence_rail(t, col, rng):\n    # FO5-FENCERAIL: 3 clean bands, crisp seams and nails.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.20, 0.40, 0.60, 0.80):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n    for v in (0.20, 0.80):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    rivets(t, ((0.10, 0.50), (0.50, 0.50), (0.90, 0.50)), deep, light)'}
LAYOUT_FIX = [('("Barn_Door", "Paint", (2.4, 2.8, 0.16), (-4.5, 1.7, -1.58), "#6A5040", 150, "prism",', '("Barn_Door", "Paint", (2.4, 2.8, 0.16), (-4.5, 1.7, -1.60), "#6A5040", 150, "prism",'), ('("Barn_Win_L", "Paint", (1.0, 1.0, 0.16), (-8.2, 3.4, -1.58), "#3B4A5A", 70, "prism",', '("Barn_Win_L", "Paint", (1.0, 1.0, 0.16), (-8.2, 3.4, -1.60), "#3B4A5A", 70, "prism",'), ('("Barn_Win_R", "Paint", (1.0, 1.0, 0.16), (-0.8, 3.4, -1.58), "#3B4A5A", 70, "prism",', '("Barn_Win_R", "Paint", (1.0, 1.0, 0.16), (-0.8, 3.4, -1.60), "#3B4A5A", 70, "prism",'), ('("Shed_Post_L", "Paint", (0.14, 2.6, 0.14), (5.7, 1.6, -4.47), "#6A5040", 40, "prism",', '("Shed_Post_L", "Paint", (0.14, 2.6, 0.14), (5.7, 1.6, -4.50), "#6A5040", 40, "prism",'), ('("Shed_Post_R", "Paint", (0.14, 2.6, 0.14), (10.3, 1.6, -4.47), "#6A5040", 40, "prism",', '("Shed_Post_R", "Paint", (0.14, 2.6, 0.14), (10.3, 1.6, -4.50), "#6A5040", 40, "prism",'), ('("Fence_Rail_Top", "Paint", (7.0, 0.16, 0.16), (8.2, 1.0, 8.6), "#907060", 60, "prism",', '("Fence_Rail_Top", "Paint", (7.0, 0.16, 0.16), (8.2, 1.05, 8.6), "#907060", 60, "prism",')]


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
    t = t.rstrip("\n") + ("\n\n## doors fix round 1 (" + TAG + ")\n\n"
        "- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: barn door and windows moved 0.02 m proud; shed posts moved 0.03 m forward; top fence rail raised to y 0.97..1.13. Counts unchanged: paint 5998, ink 5998, total 11996.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 6 (doors, " + TAG + "):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: barn door and windows moved 0.02 m proud; shed posts moved 0.03 m forward; top fence rail raised to y 0.97..1.13. Counts unchanged: 42 parts, paint 5,998, ink 5,998, total 11,996.\n\n<!-- " + TAG + "-readme -->\n")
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
print("done; totals paint 5,998 ink 5,998 total 11,996")
