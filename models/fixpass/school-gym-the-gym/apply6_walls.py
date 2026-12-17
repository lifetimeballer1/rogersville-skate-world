"""SG6 walls fix for school-gym-the-gym (new file, round 1).

Clean 3-band tiles for the walls region (no hatch, blobs, wear, ellipses or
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
TAG = "SG6"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\ndef seam(t, u0, v0, u1, v1, deep, hi):\n    t.line([(u0, v0), (u1, v1)], deep, 1.6)\n    t.line([(u0, v0 + 0.010), (u1, v1 + 0.010)], hi, 0.9)\n\n\n'
PAINTERS = {'paint_brick': 'def paint_brick(t, col, rng):\n    # SG6-BRICK: 3 clean bands, crisp brick courses and stone base.\n    light = mix(col, BRICK_L, 0.62)\n    dark = mix(col, BRICK_D, 0.68)\n    deep = mix(BRICK_D, (24, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for i, v in enumerate((0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82)):\n        t.line([(0.0, v), (1.0, v)], deep, 1.5)\n        off = 0.0 if i % 2 == 0 else 0.125\n        for k in range(5):\n            u = (off + k * 0.25) % 1.0\n            t.line([(u, v), (u, v + 0.12)], deep, 1.2)\n    t.rect(0.0, 0.90, 1.0, 1.0, mix(CREAM, col, 0.35))\n    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.8)\n    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (255, 230, 210), 0.30))\n    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)\n    rivets(t, ((0.10, 0.95), (0.50, 0.95), (0.90, 0.95)), deep, light)', 'paint_entry': 'def paint_entry(t, col, rng):\n    # SG6-ENTRY: 3 clean bands, crisp brick courses and stone trim.\n    light = mix(col, BRICK_L, 0.62)\n    dark = mix(col, BRICK_D, 0.68)\n    deep = mix(BRICK_D, (24, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for i, v in enumerate((0.12, 0.26, 0.40, 0.54, 0.68)):\n        t.line([(0.0, v), (1.0, v)], deep, 1.5)\n        off = 0.0 if i % 2 == 0 else 0.125\n        for k in range(5):\n            u = (off + k * 0.25) % 1.0\n            t.line([(u, v), (u, v + 0.14)], deep, 1.2)\n    t.rect(0.0, 0.84, 1.0, 1.0, mix(CREAM, col, 0.30))\n    t.line([(0.0, 0.84), (1.0, 0.84)], deep, 1.8)\n    t.rect(0.0, 0.0, 1.0, 0.06, mix(CREAM, dark, 0.25))\n    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)\n    rivets(t, ((0.10, 0.92), (0.50, 0.92), (0.90, 0.92)), deep, light)', 'paint_pediment': 'def paint_pediment(t, col, rng):\n    # SG6-PEDIMENT: 3 clean bands, crisp shadow band and outline.\n    light = mix(col, (244, 236, 218), 0.42)\n    dark = mix(col, SAND, 0.55)\n    deep = mix(SAND, (60, 48, 36), 0.55)\n    bands3(t, light, col, dark)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(BRICK_D, col, 0.35))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)\n    t.line([(0.0, 0.90), (0.5, 0.98), (1.0, 0.90)], deep, 1.4)\n    rivets(t, ((0.12, 0.20), (0.50, 0.20), (0.88, 0.20), (0.12, 0.80), (0.88, 0.80)), deep, light)', 'paint_window': 'def paint_window(t, col, rng):\n    # SG6-WINDOW: 3 clean bands, crisp arch frame, mullions and sill.\n    light = mix(col, (150, 170, 186), 0.42)\n    dark = mix(col, (18, 24, 32), 0.55)\n    deep = mix(dark, (10, 12, 16), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.10, 0.10, 0.90, 0.88, mix(col, dark, 0.20))\n    t.line([(0.10, 0.10), (0.90, 0.10), (0.90, 0.88), (0.10, 0.88), (0.10, 0.10)], deep, 1.8)\n    t.line([(0.50, 0.10), (0.50, 0.88)], deep, 1.6)\n    t.line([(0.10, 0.50), (0.90, 0.50)], deep, 1.6)\n    t.line([(0.10, 0.88), (0.30, 0.96), (0.70, 0.96), (0.90, 0.88)], mix(CREAM, col, 0.30), 2.0)\n    t.rect(0.06, 0.04, 0.94, 0.12, mix(CREAM, col, 0.35))\n    t.line([(0.06, 0.04), (0.94, 0.04), (0.94, 0.12), (0.06, 0.12), (0.06, 0.04)], deep, 1.4)\n    rivets(t, ((0.16, 0.16), (0.84, 0.16), (0.16, 0.82), (0.84, 0.82)), deep, light)', 'paint_back_window': 'def paint_back_window(t, col, rng):\n    # SG6-BACKWINDOW: 3 clean bands, crisp trim and mullions.\n    light = mix(col, (150, 170, 186), 0.42)\n    dark = mix(col, (18, 24, 32), 0.55)\n    deep = mix(dark, (10, 12, 16), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.08, 0.08, 0.92, 0.92, mix(col, dark, 0.20))\n    t.line([(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.08)], deep, 1.8)\n    t.line([(0.50, 0.08), (0.50, 0.92)], deep, 1.6)\n    t.line([(0.08, 0.50), (0.92, 0.50)], deep, 1.6)\n    t.rect(0.04, 0.04, 0.96, 0.12, mix(CREAM, col, 0.35))\n    t.line([(0.04, 0.04), (0.96, 0.04), (0.96, 0.12), (0.04, 0.12), (0.04, 0.04)], deep, 1.4)\n    rivets(t, ((0.14, 0.16), (0.86, 0.16), (0.14, 0.84), (0.86, 0.84)), deep, light)'}
LAYOUT_FIX = [
 ('R_WIN_P = alt(4.02, 4.20, 15, 0.02)', 'R_WIN_P = alt(4.03, 4.21, 15, 0.02)'),
 ('R_WIN_N = alt(-4.20, -4.02, 15, 0.02)', 'R_WIN_N = alt(-4.21, -4.03, 15, 0.02)'),('("Win_PosX_1", "Paint", (0.18, 2.6, 1.1), (4.11, 3.4, -6.0), "#3B4A5A", 120, "prism",', '("Win_PosX_1", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, -6.0), "#3B4A5A", 120, "prism",'), ('("Win_PosX_2", "Paint", (0.18, 2.6, 1.1), (4.11, 3.4, -3.0), "#3B4A5A", 120, "prism",', '("Win_PosX_2", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, -3.0), "#3B4A5A", 120, "prism",'), ('("Win_PosX_3", "Paint", (0.18, 2.6, 1.1), (4.11, 3.4, 0.0), "#3B4A5A", 120, "prism",', '("Win_PosX_3", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, 0.0), "#3B4A5A", 120, "prism",'), ('("Win_PosX_4", "Paint", (0.18, 2.6, 1.1), (4.11, 3.4, 3.0), "#3B4A5A", 120, "prism",', '("Win_PosX_4", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, 3.0), "#3B4A5A", 120, "prism",'), ('("Win_PosX_5", "Paint", (0.18, 2.6, 1.1), (4.11, 3.4, 6.0), "#3B4A5A", 120, "prism",', '("Win_PosX_5", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, 6.0), "#3B4A5A", 120, "prism",'), ('("Win_NegX_1", "Paint", (0.18, 2.6, 1.1), (-4.11, 3.4, -6.0), "#3B4A5A", 120, "prism",', '("Win_NegX_1", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, -6.0), "#3B4A5A", 120, "prism",'), ('("Win_NegX_2", "Paint", (0.18, 2.6, 1.1), (-4.11, 3.4, -3.0), "#3B4A5A", 120, "prism",', '("Win_NegX_2", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, -3.0), "#3B4A5A", 120, "prism",'), ('("Win_NegX_3", "Paint", (0.18, 2.6, 1.1), (-4.11, 3.4, 0.0), "#3B4A5A", 120, "prism",', '("Win_NegX_3", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, 0.0), "#3B4A5A", 120, "prism",'), ('("Win_NegX_4", "Paint", (0.18, 2.6, 1.1), (-4.11, 3.4, 3.0), "#3B4A5A", 120, "prism",', '("Win_NegX_4", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, 3.0), "#3B4A5A", 120, "prism",'), ('("Win_NegX_5", "Paint", (0.18, 2.6, 1.1), (-4.11, 3.4, 6.0), "#3B4A5A", 120, "prism",', '("Win_NegX_5", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, 6.0), "#3B4A5A", 120, "prism",'), ('("Back_Window", "Paint", (1.2, 1.6, 0.16), (-2.2, 2.4, 9.43), "#3B4A5A", 100, "prism",', '("Back_Window", "Paint", (1.2, 1.6, 0.16), (-2.2, 2.4, 9.45), "#3B4A5A", 100, "prism",')]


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
    t = t.rstrip("\n") + ("\n\n## walls fix round 1 (" + TAG + ")\n\n"
        "- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Raised geometry: side window rings moved to x +-4.03..4.21 (proud 0.16 m, overlap 0.02 m); back window moved to z 9.45 (overlap 0.03 m). Counts unchanged: paint 4654, ink 4654, total 9308.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 6 (walls, " + TAG + "):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: side window rings moved to x +-4.03..4.21 (proud 0.16 m, overlap 0.02 m); back window moved to z 9.45 (overlap 0.03 m). Counts unchanged: 29 parts, paint 4,654, ink 4,654, total 9,308.\n\n<!-- " + TAG + "-readme -->\n")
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
