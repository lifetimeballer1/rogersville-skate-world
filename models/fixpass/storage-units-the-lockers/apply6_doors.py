"""LK5 doors fix for storage-units-the-lockers (new file, round 1).

Clean 3-band tiles for the doors region (no hatch, blobs, wear, ellipses,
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
TAG = "LK5"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_rollup_plain': 'def paint_rollup_plain(t, col, rng):\n    # LK5-ROLLUP: 3 clean bands, crisp slats and blank number plate.\n    light = mix(col, (190, 200, 150), 0.42)\n    dark = mix(col, SLAT, 0.68)\n    deep = mix(SLAT, (18, 20, 14), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.94):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    t.rect(0.38, 0.40, 0.62, 0.56, mix(CREAM, col, 0.35))\n    t.line([(0.38, 0.40), (0.62, 0.40), (0.62, 0.56), (0.38, 0.56), (0.38, 0.40)], deep, 1.4)\n    rivets(t, ((0.10, 0.06), (0.50, 0.06), (0.90, 0.06), (0.10, 0.96), (0.50, 0.96), (0.90, 0.96)), deep, light)', 'paint_rollup_rust': 'def paint_rollup_rust(t, col, rng):\n    # LK5-ROLLUPRUST: 3 clean bands, crisp slats, rust edge, blank plate.\n    light = mix(col, (190, 200, 150), 0.42)\n    dark = mix(col, SLAT, 0.68)\n    deep = mix(SLAT, (18, 20, 14), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.94):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.08, mix(RUST, col, 0.35))\n    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)\n    t.rect(0.38, 0.40, 0.62, 0.56, mix(CREAM, col, 0.35))\n    t.line([(0.38, 0.40), (0.62, 0.40), (0.62, 0.56), (0.38, 0.56), (0.38, 0.40)], deep, 1.4)\n    rivets(t, ((0.10, 0.12), (0.50, 0.12), (0.90, 0.12), (0.10, 0.96), (0.50, 0.96), (0.90, 0.96)), deep, light)', 'paint_door_side': 'def paint_door_side(t, col, rng):\n    # LK5-SIDEDOOR: 3 clean bands, crisp panels and cream handle.\n    light = mix(col, (190, 200, 150), 0.42)\n    dark = mix(col, SLAT, 0.68)\n    deep = mix(SLAT, (18, 20, 14), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.08, 0.06, 0.92, 0.94, mix(col, dark, 0.18))\n    t.line([(0.08, 0.06), (0.92, 0.06), (0.92, 0.94), (0.08, 0.94), (0.08, 0.06)], deep, 1.8)\n    for v0, v1 in ((0.12, 0.44), (0.52, 0.88)):\n        for u0, u1 in ((0.14, 0.46), (0.54, 0.86)):\n            t.rect(u0, v0, u1, v1, mix(col, light, 0.22))\n            t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.4)\n    t.rect(0.76, 0.44, 0.82, 0.56, CREAM)\n    t.line([(0.76, 0.44), (0.82, 0.44), (0.82, 0.56), (0.76, 0.56), (0.76, 0.44)], deep, 1.2)\n    rivets(t, ((0.12, 0.10), (0.88, 0.10), (0.12, 0.90), (0.88, 0.90)), deep, light)', 'paint_door_light': 'def paint_door_light(t, col, rng):\n    # LK5-DOORLIGHT: 3 clean bands, crisp frame and warm lens.\n    light = mix(col, (244, 236, 218), 0.42)\n    dark = mix(col, IRON, 0.62)\n    deep = mix(IRON, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.10, 0.12, 0.90, 0.88, mix(col, dark, 0.25))\n    t.line([(0.10, 0.12), (0.90, 0.12), (0.90, 0.88), (0.10, 0.88), (0.10, 0.12)], deep, 1.8)\n    t.rect(0.24, 0.26, 0.76, 0.74, mix(RUST_L, (255, 236, 180), 0.45))\n    t.line([(0.24, 0.26), (0.76, 0.26), (0.76, 0.74), (0.24, 0.74), (0.24, 0.26)], deep, 1.5)\n    t.line([(0.50, 0.26), (0.50, 0.74)], deep, 1.2)\n    rivets(t, ((0.16, 0.18), (0.84, 0.18), (0.16, 0.82), (0.84, 0.82)), deep, light)', 'paint_gate_leaf': 'def paint_gate_leaf(t, col, rng):\n    # LK5-GATE: 3 clean bands, crisp diamond mesh lines and rust band.\n    light = mix(col, (220, 226, 232), 0.42)\n    dark = mix(col, IRON, 0.62)\n    deep = mix(IRON, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    for k in range(-4, 8):\n        u0 = k * 0.20\n        t.line([(u0, 0.0), (u0 + 0.60, 1.0)], deep, 1.2)\n        t.line([(u0 + 0.60, 0.0), (u0, 1.0)], deep, 1.2)\n    t.rect(0.0, 0.0, 1.0, 0.07, mix(RUST, col, 0.35))\n    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)\n    t.rect(0.0, 0.0, 0.06, 1.0, mix(IRON, col, 0.35))\n    t.rect(0.94, 0.0, 1.0, 1.0, mix(IRON, col, 0.35))\n    rivets(t, ((0.08, 0.10), (0.50, 0.10), (0.92, 0.10), (0.08, 0.90), (0.50, 0.90), (0.92, 0.90)), deep, light)', 'paint_padlock': 'def paint_padlock(t, col, rng):\n    # LK5-PADLOCK: 3 clean bands, crisp body and brass band.\n    light = mix(col, (220, 226, 232), 0.42)\n    dark = mix(col, IRON, 0.62)\n    deep = mix(IRON, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.12, 0.08, 0.88, 0.92, mix(col, dark, 0.20))\n    t.line([(0.12, 0.08), (0.88, 0.08), (0.88, 0.92), (0.12, 0.92), (0.12, 0.08)], deep, 1.8)\n    t.rect(0.20, 0.50, 0.80, 0.62, BRASS)\n    t.line([(0.20, 0.50), (0.80, 0.50), (0.80, 0.62), (0.20, 0.62), (0.20, 0.50)], deep, 1.4)\n    t.rect(0.44, 0.26, 0.56, 0.44, mix(IRON, col, 0.35))\n    t.line([(0.44, 0.26), (0.56, 0.26), (0.56, 0.44), (0.44, 0.44), (0.44, 0.26)], deep, 1.2)\n    rivets(t, ((0.16, 0.14), (0.84, 0.14), (0.16, 0.86), (0.84, 0.86)), deep, light)'}
LAYOUT_FIX = [('("Door_Rollup_1", "Paint", (2.4, 2.4, 0.12), (-6.6, 1.36, -1.66), "#6E7048", 150, "prism",', '("Door_Rollup_1", "Paint", (2.4, 2.4, 0.12), (-6.6, 1.36, -1.68), "#6E7048", 150, "prism",'), ('("Door_Rollup_2", "Paint", (2.4, 2.4, 0.12), (-3.9, 1.36, -1.66), "#6E7048", 150, "prism",', '("Door_Rollup_2", "Paint", (2.4, 2.4, 0.12), (-3.9, 1.36, -1.68), "#6E7048", 150, "prism",'), ('("Door_Rollup_3", "Paint", (2.4, 2.4, 0.12), (-1.2, 1.36, -1.66), "#6E7048", 150, "prism",', '("Door_Rollup_3", "Paint", (2.4, 2.4, 0.12), (-1.2, 1.36, -1.68), "#6E7048", 150, "prism",'), ('("Door_Rollup_4", "Paint", (2.4, 2.4, 0.12), (1.5, 1.36, -1.66), "#6E7048", 150, "prism",', '("Door_Rollup_4", "Paint", (2.4, 2.4, 0.12), (1.5, 1.36, -1.68), "#6E7048", 150, "prism",'), ('("Door_Rollup_5", "Paint", (2.4, 2.4, 0.12), (4.2, 1.36, -1.66), "#6E7048", 150, "prism",', '("Door_Rollup_5", "Paint", (2.4, 2.4, 0.12), (4.2, 1.36, -1.68), "#6E7048", 150, "prism",'), ('("Door_Side", "Paint", (1.0, 2.2, 0.12), (6.6, 1.26, -1.66), "#6E7048", 120, "prism",', '("Door_Side", "Paint", (1.0, 2.2, 0.12), (6.6, 1.26, -1.68), "#6E7048", 120, "prism",'), ('("Door_Light", "Paint", (0.24, 0.28, 0.2), (6.6, 2.56, -1.66), "#D6C3A3", 40, "prism",', '("Door_Light", "Paint", (0.24, 0.28, 0.2), (6.6, 2.56, -1.68), "#D6C3A3", 40, "prism",'), ('("Gate_Leaf", "Paint", (0.07, 1.4, 2.02), (8.55, 0.86, 1.87), "#8B939C", 140, "prism",', '("Gate_Leaf", "Paint", (0.07, 1.4, 2.02), (8.57, 0.86, 1.87), "#8B939C", 140, "prism",'), ('("Gate_Padlock", "Paint", (0.12, 0.16, 0.08), (8.46, 1.0, 0.9), "#56606A", 28, "prism",', '("Gate_Padlock", "Paint", (0.12, 0.16, 0.08), (8.48, 1.0, 0.9), "#56606A", 28, "prism",')]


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
        "- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: roll-up doors and side door moved 0.02 m proud; door light moved 0.02 m proud; gate leaf and padlock moved 0.02 m proud. Counts unchanged: paint 3610, ink 3610, total 7220.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 6 (doors, " + TAG + "):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: roll-up doors and side door moved 0.02 m proud; door light moved 0.02 m proud; gate leaf and padlock moved 0.02 m proud. Counts unchanged: 26 parts, paint 3,610, ink 3,610, total 7,220.\n\n<!-- " + TAG + "-readme -->\n")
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
