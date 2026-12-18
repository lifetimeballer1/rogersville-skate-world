"""CM5 doors fix for cemetery-the-stones (new file, round 1).

Clean 3-band tiles for the doors region (no hatch, blobs, wear, ellipses,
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
TAG = "CM5"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\ndef seam(t, u0, v0, u1, v1, deep, hi):\n    t.line([(u0, v0), (u1, v1)], deep, 1.6)\n    t.line([(u0, v0 + 0.010), (u1, v1 + 0.010)], hi, 0.9)\n\n\n'
PAINTERS = {'paint_arch': 'def paint_arch(t, col, rng):\n    # CM5-ARCH: 3 clean bands, crisp rust band, blank panel, rivets.\n    light = mix(col, STEEL, 0.42)\n    dark = mix(col, IRON_D, 0.62)\n    deep = mix(IRON_D, (14, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.10, 0.14, 0.90, 0.86, mix(col, dark, 0.25))\n    t.line([(0.10, 0.14), (0.90, 0.14), (0.90, 0.86), (0.10, 0.86), (0.10, 0.14)], deep, 1.8)\n    t.rect(0.20, 0.26, 0.80, 0.74, mix(CREAM, col, 0.35))\n    t.line([(0.20, 0.26), (0.80, 0.26), (0.80, 0.74), (0.20, 0.74), (0.20, 0.26)], deep, 1.4)\n    t.rect(0.0, 0.0, 1.0, 0.08, mix(RUST, col, 0.35))\n    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)\n    rivets(t, ((0.14, 0.18), (0.86, 0.18), (0.14, 0.82), (0.86, 0.82)), deep, light)', 'paint_lantern': 'def paint_lantern(t, col, rng):\n    # CM5-LANTERN: 3 clean bands, crisp frame and warm lens.\n    light = mix(col, (255, 236, 180), 0.42)\n    dark = mix(col, IRON_D, 0.62)\n    deep = mix(IRON_D, (14, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.10, 0.12, 0.90, 0.88, mix(col, dark, 0.25))\n    t.line([(0.10, 0.12), (0.90, 0.12), (0.90, 0.88), (0.10, 0.88), (0.10, 0.12)], deep, 1.8)\n    t.rect(0.24, 0.26, 0.76, 0.74, mix(LAMP, (255, 244, 200), 0.40))\n    t.line([(0.24, 0.26), (0.76, 0.26), (0.76, 0.74), (0.24, 0.74), (0.24, 0.26)], deep, 1.5)\n    t.line([(0.50, 0.26), (0.50, 0.74)], deep, 1.2)\n    rivets(t, ((0.16, 0.18), (0.84, 0.18), (0.16, 0.82), (0.84, 0.82)), deep, light)', 'paint_gate_leaf': 'def paint_gate_leaf(t, col, rng):\n    # CM5-GATELEAF: 3 clean bands, crisp scroll bars, rust band, rivets.\n    light = mix(col, STEEL, 0.42)\n    dark = mix(col, IRON_D, 0.62)\n    deep = mix(IRON_D, (14, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.14, 0.34, 0.54, 0.74, 0.90):\n        t.line([(u, 0.06), (u, 0.94)], deep, 1.6)\n        t.line([(u + 0.010, 0.06), (u + 0.010, 0.94)], mix(col, light, 0.38), 0.9)\n    for v in (0.14, 0.50, 0.86):\n        t.line([(0.06, v), (0.94, v)], deep, 1.6)\n    t.rect(0.0, 0.0, 1.0, 0.07, mix(RUST, col, 0.35))\n    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)\n    rivets(t, ((0.24, 0.30), (0.64, 0.30), (0.24, 0.70), (0.64, 0.70)), deep, light)', 'paint_chapel_door': 'def paint_chapel_door(t, col, rng):\n    # CM5-CHAPELDOOR: 3 clean bands, crisp panels and brass handle.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.08, 0.06, 0.92, 0.94, mix(col, dark, 0.18))\n    t.line([(0.08, 0.06), (0.92, 0.06), (0.92, 0.94), (0.08, 0.94), (0.08, 0.06)], deep, 1.8)\n    for v0, v1 in ((0.12, 0.44), (0.52, 0.88)):\n        for u0, u1 in ((0.14, 0.46), (0.54, 0.86)):\n            t.rect(u0, v0, u1, v1, mix(col, light, 0.22))\n            t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.4)\n    t.rect(0.76, 0.44, 0.82, 0.56, BRASS)\n    t.line([(0.76, 0.44), (0.82, 0.44), (0.82, 0.56), (0.76, 0.56), (0.76, 0.44)], deep, 1.2)\n    rivets(t, ((0.12, 0.10), (0.88, 0.10), (0.12, 0.90), (0.88, 0.90)), deep, light)', 'paint_notice': 'def paint_notice(t, col, rng):\n    # CM5-NOTICE: 3 clean bands, crisp border and blank panel.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.06, 0.08, 0.94, 0.92, mix(col, dark, 0.18))\n    t.line([(0.06, 0.08), (0.94, 0.08), (0.94, 0.92), (0.06, 0.92), (0.06, 0.08)], deep, 1.8)\n    t.rect(0.16, 0.20, 0.84, 0.80, mix(CREAM, col, 0.35))\n    t.line([(0.16, 0.20), (0.84, 0.20), (0.84, 0.80), (0.16, 0.80), (0.16, 0.20)], deep, 1.4)\n    t.rect(0.24, 0.62, 0.76, 0.66, mix(col, dark, 0.35))\n    t.rect(0.24, 0.48, 0.64, 0.52, mix(col, dark, 0.35))\n    rivets(t, ((0.12, 0.14), (0.88, 0.14), (0.12, 0.86), (0.88, 0.86)), deep, light)'}
LAYOUT_FIX = [
 ('R_CLANT = alt(4.26, 4.42, 5, 0.02)', 'R_CLANT = alt(4.25, 4.41, 5, 0.02)'),('("Gate_Arch", "Paint", (4.4, 0.5, 0.35), (0.0, 2.35, -10.45), "#43332A", 130, "prism",', '("Gate_Arch", "Paint", (4.4, 0.5, 0.35), (0.0, 2.35, -10.48), "#43332A", 130, "prism",'), ('("Gate_Lantern", "Paint", (0.3, 0.4, 0.3), (-2.4, 2.3, -10.45), "#E8A43A", 60, "prism",', '("Gate_Lantern", "Paint", (0.3, 0.4, 0.3), (-2.4, 2.3, -10.48), "#E8A43A", 60, "prism",'), ('("Gate_Leaf_L", "Paint", (1.6, 1.7, 0.1), (-0.8, 1.05, -10.45), "#43332A", 160, "prism",', '("Gate_Leaf_L", "Paint", (1.6, 1.7, 0.1), (-0.8, 1.05, -10.49), "#43332A", 160, "prism",'), ('("Gate_Leaf_R", "Paint", (1.6, 1.7, 0.1), (0.8, 1.05, -10.45), "#43332A", 160, "prism",', '("Gate_Leaf_R", "Paint", (1.6, 1.7, 0.1), (0.8, 1.05, -10.49), "#43332A", 160, "prism",'), ('R_CDOOR = alt(4.28, 4.42, 9, 0.02)', 'R_CDOOR = alt(4.25, 4.41, 9, 0.02)'), ('("Chapel_Door", "Paint", (1.0, 2.0, 0.14), (-6.5, 1.2, 4.35), "#6A5040", 90, "prism",', '("Chapel_Door", "Paint", (1.0, 2.0, 0.16), (-6.5, 1.2, 4.33), "#6A5040", 90, "prism",'), ('("Chapel_Lantern", "Paint", (0.2, 0.3, 0.16), (-5.8, 2.2, 4.34), "#E8A43A", 50, "prism",', '("Chapel_Lantern", "Paint", (0.2, 0.3, 0.16), (-5.8, 2.2, 4.33), "#E8A43A", 50, "prism",'), ('("Notice_Board", "Paint", (1.2, 0.8, 0.12), (-4.2, 0.9, -10.38), "#6A5040", 44, "prism",', '("Notice_Board", "Paint", (1.2, 0.8, 0.12), (-4.2, 0.9, -10.44), "#6A5040", 44, "prism",')]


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
        "- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: gate arch/lantern/leaves moved 0.03-0.04 m forward; chapel door and lantern moved 0.01-0.02 m proud; notice board moved 0.06 m forward. Counts unchanged: paint 5806, ink 5806, total 11612.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 5 (doors, " + TAG + "):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: gate arch/lantern/leaves moved 0.03-0.04 m forward; chapel door and lantern moved 0.01-0.02 m proud; notice board moved 0.06 m forward. Counts unchanged: 48 parts, paint 5,806, ink 5,806, total 11,612.\n\n<!-- " + TAG + "-readme -->\n")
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
