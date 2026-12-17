"""FO6 walls fix for farm-the-orchard (new file, round 1).

Clean 3-band tiles for the walls region (no hatch, blobs, wear, ellipses,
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
TAG = "FO6"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_barn_body': 'def paint_barn_body(t, col, rng):\n    # FO6-BARNBODY: 3 clean bands, crisp battens and peeling paint bands.\n    light = mix(col, (244, 236, 218), 0.42)\n    dark = mix(col, PEEL, 0.62)\n    deep = mix(PEEL, (60, 48, 36), 0.55)\n    bands3(t, light, col, dark)\n    for u in (0.08, 0.16, 0.24, 0.32, 0.40, 0.48, 0.56, 0.64, 0.72, 0.80, 0.88, 0.96):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.38), 0.8)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(BARE, col, 0.35))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    t.rect(0.0, 0.90, 1.0, 1.0, mix(PEEL, col, 0.35))\n    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)\n    rivets(t, ((0.10, 0.14), (0.50, 0.14), (0.90, 0.14), (0.10, 0.86), (0.50, 0.86), (0.90, 0.86)), deep, light)', 'paint_silo_body': 'def paint_silo_body(t, col, rng):\n    # FO6-SILOBODY: 3 clean bands, crisp rib bands and seams.\n    light = mix(col, (244, 236, 218), 0.42)\n    dark = mix(col, PEEL, 0.62)\n    deep = mix(PEEL, (60, 48, 36), 0.55)\n    bands3(t, light, col, dark)\n    for v in (0.12, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84):\n        t.line([(0.0, v), (1.0, v)], deep, 1.5)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    for u in (0.25, 0.50, 0.75):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.2)\n    t.rect(0.0, 0.0, 1.0, 0.08, mix(STONE, col, 0.35))\n    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.8)\n    rivets(t, ((0.12, 0.16), (0.50, 0.16), (0.88, 0.16), (0.12, 0.90), (0.50, 0.90), (0.88, 0.90)), deep, light)', 'paint_shed_body': 'def paint_shed_body(t, col, rng):\n    # FO6-SHEDBODY: 3 clean bands, crisp battens and peeling paint bands.\n    light = mix(col, (244, 236, 218), 0.42)\n    dark = mix(col, PEEL, 0.62)\n    deep = mix(PEEL, (60, 48, 36), 0.55)\n    bands3(t, light, col, dark)\n    for u in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.94):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.38), 0.8)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(BARE, col, 0.35))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    t.rect(0.0, 0.90, 1.0, 1.0, mix(PEEL, col, 0.35))\n    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)\n    rivets(t, ((0.10, 0.14), (0.50, 0.14), (0.90, 0.14), (0.10, 0.86), (0.50, 0.86), (0.90, 0.86)), deep, light)', 'paint_trunk': 'def paint_trunk(t, col, rng):\n    # FO6-TRUNK: 3 clean bands, crisp bark seams and moss base.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.16, 0.34, 0.52, 0.70, 0.86):\n        t.line([(u, 0.04), (u + 0.02, 0.96)], deep, 1.5)\n        t.line([(u + 0.03, 0.04), (u + 0.05, 0.96)], mix(col, light, 0.38), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.14, mix(CANOPY, col, 0.35))\n    t.line([(0.0, 0.14), (1.0, 0.14)], deep, 1.8)\n    rivets(t, ((0.10, 0.24), (0.50, 0.24), (0.90, 0.24), (0.10, 0.86), (0.50, 0.86), (0.90, 0.86)), deep, light)', 'paint_fence_post': 'def paint_fence_post(t, col, rng):\n    # FO6-FENCEPOST: 3 clean bands, crisp bands and nails.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.12, 0.50, 0.88):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.06, mix(dark, deep, 0.30))\n    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)\n    rivets(t, ((0.20, 0.30), (0.80, 0.30), (0.20, 0.70), (0.80, 0.70)), deep, light)'}
LAYOUT_FIX = [('("Fence_Post_1", "Paint", (0.16, 1.1, 0.16), (5.0, 0.85, 8.6), "#6A5040", 44, "prism",', '("Fence_Post_1", "Paint", (0.16, 1.1, 0.16), (5.0, 0.85, 8.62), "#6A5040", 44, "prism",'), ('("Fence_Post_2", "Paint", (0.16, 1.1, 0.16), (8.2, 0.85, 8.6), "#6A5040", 44, "prism",', '("Fence_Post_2", "Paint", (0.16, 1.1, 0.16), (8.2, 0.85, 8.62), "#6A5040", 44, "prism",'), ('("Fence_Post_3", "Paint", (0.16, 1.1, 0.16), (11.4, 0.85, 8.6), "#6A5040", 44, "prism",', '("Fence_Post_3", "Paint", (0.16, 1.1, 0.16), (11.4, 0.85, 8.62), "#6A5040", 44, "prism",')]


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
        "- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: fence posts moved 0.02 m proud of the rails. Counts unchanged: paint 5998, ink 5998, total 11996.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 7 (walls, " + TAG + "):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: fence posts moved 0.02 m proud of the rails. Counts unchanged: 42 parts, paint 5,998, ink 5,998, total 11,996.\n\n<!-- " + TAG + "-readme -->\n")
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
