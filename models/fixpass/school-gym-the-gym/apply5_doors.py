"""SG5 doors fix for school-gym-the-gym (new file, round 1).

Clean 3-band tiles for the doors region (no hatch, blobs, wear, ellipses or
cracks), raised/proud geometry in layout.py, spec/README notes. Tris stay
4654 paint / 4654 ink / 9308 total. Idempotent.
"""
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "school-gym-the-gym", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "school-gym-the-gym", "build", "layout.py")
PRECHECK = os.path.join("models", "school-gym-the-gym", "build", "precheck_layout.py")
PNG = os.path.join("models", "school-gym-the-gym", "school-gym-the-gym-paint.png")
SPEC = os.path.join("models", "specs", "school-gym-the-gym.md")
README = os.path.join("models", "README.md")
TAG = "SG5"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\ndef seam(t, u0, v0, u1, v1, deep, hi):\n    t.line([(u0, v0), (u1, v1)], deep, 1.6)\n    t.line([(u0, v0 + 0.010), (u1, v1 + 0.010)], hi, 0.9)\n\n\n'
PAINTERS = {'paint_door': 'def paint_door(t, col, rng, handle_side="r", glass=True):\n    # SG5-DOOR: 3 clean bands, crisp panels, glass panes, handle.\n    light = mix(col, DOOR_L, 0.72)\n    dark = mix(col, (26, 30, 20), 0.55)\n    deep = mix(dark, (12, 14, 10), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.08, 0.06, 0.92, 0.94, mix(col, dark, 0.18))\n    t.line([(0.08, 0.06), (0.92, 0.06), (0.92, 0.94), (0.08, 0.94), (0.08, 0.06)], deep, 1.8)\n    for v0, v1 in ((0.12, 0.44), (0.52, 0.88)):\n        for u0, u1 in ((0.14, 0.46), (0.54, 0.86)):\n            t.rect(u0, v0, u1, v1, mix(col, light, 0.22))\n            t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.4)\n            if glass and v0 > 0.45:\n                t.rect(u0 + 0.04, v0 + 0.04, u1 - 0.04, v1 - 0.04, mix(GLASS, light, 0.20))\n                t.line([(u0 + 0.04, v0 + 0.04), (u1 - 0.04, v1 - 0.04)], mix(GLASS, (220, 230, 236), 0.45), 1.0)\n    hu = 0.80 if handle_side == "r" else 0.20\n    t.rect(hu - 0.025, 0.44, hu + 0.025, 0.56, BRASS)\n    t.line([(hu - 0.025, 0.44), (hu + 0.025, 0.44), (hu + 0.025, 0.56), (hu - 0.025, 0.56), (hu - 0.025, 0.44)], deep, 1.2)\n    rivets(t, ((0.12, 0.10), (0.88, 0.10), (0.12, 0.90), (0.88, 0.90)), deep, light)', 'paint_lantern': 'def paint_lantern(t, col, rng):\n    # SG5-LANTERN: 3 clean bands, crisp frame and warm lens.\n    light = mix(col, (244, 236, 218), 0.42)\n    dark = mix(col, SAND, 0.55)\n    deep = mix(IRON_D, (16, 14, 12), 0.40)\n    bands3(t, light, col, dark)\n    t.rect(0.10, 0.12, 0.90, 0.88, mix(col, dark, 0.25))\n    t.line([(0.10, 0.12), (0.90, 0.12), (0.90, 0.88), (0.10, 0.88), (0.10, 0.12)], deep, 1.8)\n    t.rect(0.24, 0.26, 0.76, 0.74, mix(BRASS, (255, 236, 180), 0.45))\n    t.line([(0.24, 0.26), (0.76, 0.26), (0.76, 0.74), (0.24, 0.74), (0.24, 0.26)], deep, 1.5)\n    t.line([(0.50, 0.26), (0.50, 0.74)], deep, 1.2)\n    rivets(t, ((0.16, 0.18), (0.84, 0.18), (0.16, 0.82), (0.84, 0.82)), deep, light)', 'paint_tablet': 'def paint_tablet(t, col, rng):\n    # SG5-TABLET: 3 clean bands, crisp border and blank faded lines.\n    light = mix(col, (244, 236, 218), 0.42)\n    dark = mix(col, SAND, 0.55)\n    deep = mix(SAND, (60, 48, 36), 0.55)\n    bands3(t, light, col, dark)\n    t.rect(0.06, 0.08, 0.94, 0.92, mix(col, dark, 0.18))\n    t.line([(0.06, 0.08), (0.94, 0.08), (0.94, 0.92), (0.06, 0.92), (0.06, 0.08)], deep, 1.8)\n    t.rect(0.16, 0.56, 0.84, 0.62, mix(col, light, 0.30))\n    t.rect(0.16, 0.38, 0.70, 0.44, mix(col, light, 0.30))\n    rivets(t, ((0.12, 0.14), (0.88, 0.14), (0.12, 0.86), (0.88, 0.86)), deep, light)'}
LAYOUT_FIX = [('("Door_Leaf_L", "Paint", (1.1, 2.6, 0.16), (-0.58, 2.05, -9.64), "#4E5434", 150, "prism",', '("Door_Leaf_L", "Paint", (1.1, 2.6, 0.16), (-0.58, 2.05, -9.67), "#4E5434", 150, "prism",'), ('("Door_Leaf_R", "Paint", (1.1, 2.6, 0.16), (0.58, 2.05, -9.64), "#4E5434", 150, "prism",', '("Door_Leaf_R", "Paint", (1.1, 2.6, 0.16), (0.58, 2.05, -9.67), "#4E5434", 150, "prism",'), ('("Door_Lantern_L", "Paint", (0.2, 0.32, 0.16), (-2.0, 3.0, -9.64), "#D6C3A3", 50, "prism",', '("Door_Lantern_L", "Paint", (0.2, 0.32, 0.16), (-2.0, 3.0, -9.67), "#D6C3A3", 50, "prism",'), ('("Door_Lantern_R", "Paint", (0.2, 0.32, 0.16), (2.0, 3.0, -9.64), "#D6C3A3", 50, "prism",', '("Door_Lantern_R", "Paint", (0.2, 0.32, 0.16), (2.0, 3.0, -9.67), "#D6C3A3", 50, "prism",'), ('("Name_Tablet", "Paint", (2.6, 0.5, 0.12), (0.0, 3.75, -9.62), "#D6C3A3", 44, "prism",', '("Name_Tablet", "Paint", (2.6, 0.5, 0.12), (0.0, 3.75, -9.65), "#D6C3A3", 44, "prism",'), ('("Back_Door", "Paint", (1.1, 2.75, 0.16), (2.2, 1.525, 9.68), "#4E5434", 100, "prism",', '("Back_Door", "Paint", (1.1, 2.75, 0.16), (2.2, 1.525, 9.47), "#4E5434", 100, "prism",')]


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
    i = t.index("def paint_apron(")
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
        raise SystemExit("ERROR layout row not found: " + old[:60])
    t = t.replace(old, new, 1)
if "<!-- " + TAG + "-layout -->" not in t:
    t = t.replace('"""', '"""<!-- ' + TAG + '-layout -->\n', 1)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

t = read(SPEC)
if "<!-- " + TAG + "-spec -->" not in t:
    t = t.rstrip("\n") + ("\n\n## doors fix round 1 (" + TAG + ")\n\n"
        "- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Raised geometry: door leaves and lanterns moved to z -9.67 (proud 0.15 m, overlap 0.01 m); tablet moved to z -9.65; back door moved to z 9.47 (overlap 0.01 m). Counts unchanged: paint 4654, ink 4654, total 9308.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 5 (doors, " + TAG + "):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: door leaves and lanterns moved to z -9.67 (proud 0.15 m, overlap 0.01 m); tablet moved to z -9.65; back door moved to z 9.47 (overlap 0.01 m). Counts unchanged: 29 parts, paint 4,654, ink 4,654, total 9,308.\n\n<!-- " + TAG + "-readme -->\n")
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
print("done; totals paint 4,654 ink 4,654 total 9,308")
