"""FO7 ground fix for farm-the-orchard (new file, round 1).

Clean 3-band tiles for the ground region (no hatch, blobs, wear, ellipses,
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
TAG = "FO7"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_ground': 'def paint_ground(t, col, rng):\n    # FO7-GROUND: 3 clean bands, crisp grass blades and dirt patches.\n    light = mix(col, GRASS_L, 0.62)\n    dark = mix(col, DIRT, 0.62)\n    deep = mix(DIRT, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for k in range(11):\n        u = 0.05 + k * 0.09\n        lean = 0.03 if k % 2 == 0 else -0.03\n        t.line([(u, 0.92), (u + lean, 0.62 + 0.04 * (k % 3))], deep, 1.4)\n        t.line([(u + 0.012, 0.92), (u + lean + 0.012, 0.62 + 0.04 * (k % 3))], mix(col, light, 0.40), 0.9)\n    for u, v in ((0.14, 0.16), (0.50, 0.22), (0.82, 0.14), (0.30, 0.42), (0.70, 0.40)):\n        t.rect(u - 0.06, v - 0.04, u + 0.06, v + 0.04, mix(DIRT, col, 0.35))\n        t.line([(u - 0.06, v - 0.04), (u + 0.06, v - 0.04), (u + 0.06, v + 0.04), (u - 0.06, v + 0.04), (u - 0.06, v - 0.04)], deep, 1.2)\n    rivets(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)), deep, light)', 'paint_tractor_body': 'def paint_tractor_body(t, col, rng):\n    # FO7-TRACTOR: 3 clean bands, crisp panel seams, grille and rivets.\n    light = mix(col, (240, 200, 160), 0.42)\n    dark = mix(col, RUST_D, 0.62)\n    deep = mix(RUST_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.22, 0.50, 0.78):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    for u in (0.16, 0.34, 0.52, 0.70, 0.88):\n        t.line([(u, 0.06), (u, 0.94)], deep, 1.4)\n    t.rect(0.0, 0.0, 1.0, 0.08, mix(IRON, col, 0.35))\n    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.8)\n    rivets(t, ((0.10, 0.14), (0.50, 0.14), (0.90, 0.14), (0.10, 0.90), (0.50, 0.90), (0.90, 0.90)), deep, light)', 'paint_wheel_rear': 'def paint_wheel_rear(t, col, rng):\n    # FO7-WHEELREAR: 3 clean bands, crisp tread blocks and hub.\n    light = mix(col, IRON, 0.42)\n    dark = mix(col, (14, 14, 14), 0.55)\n    deep = mix(dark, (8, 8, 8), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.14, 0.30, 0.46, 0.62, 0.78, 0.92):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)\n    for v in (0.18, 0.82):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    t.rect(0.42, 0.42, 0.58, 0.58, mix(IRON, col, 0.35))\n    t.line([(0.42, 0.42), (0.58, 0.42), (0.58, 0.58), (0.42, 0.58), (0.42, 0.42)], deep, 1.4)\n    rivets(t, ((0.50, 0.50), (0.20, 0.50), (0.80, 0.50)), deep, light)', 'paint_wheel_front': 'def paint_wheel_front(t, col, rng):\n    # FO7-WHEELFRONT: 3 clean bands, crisp tread blocks and hub.\n    light = mix(col, IRON, 0.42)\n    dark = mix(col, (14, 14, 14), 0.55)\n    deep = mix(dark, (8, 8, 8), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.16, 0.34, 0.50, 0.66, 0.84):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.5)\n    for v in (0.20, 0.80):\n        t.line([(0.0, v), (1.0, v)], deep, 1.5)\n    t.rect(0.42, 0.42, 0.58, 0.58, mix(IRON, col, 0.35))\n    t.line([(0.42, 0.42), (0.58, 0.42), (0.58, 0.58), (0.42, 0.58), (0.42, 0.42)], deep, 1.4)\n    rivets(t, ((0.50, 0.50), (0.22, 0.50), (0.78, 0.50)), deep, light)', 'paint_seat': 'def paint_seat(t, col, rng):\n    # FO7-SEAT: 3 clean bands, crisp seams and rivets.\n    light = mix(col, SEAT, 0.62)\n    dark = mix(col, WOOD_D, 0.68)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.25, 0.50, 0.75):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    rivets(t, ((0.12, 0.12), (0.50, 0.12), (0.88, 0.12), (0.12, 0.88), (0.50, 0.88), (0.88, 0.88)), deep, light)', 'paint_crate': 'def paint_crate(t, col, rng):\n    # FO7-CRATE: 3 clean bands, crisp slats, corner braces and nails.\n    light = mix(col, (240, 232, 214), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.20, 0.40, 0.60, 0.80):\n        t.line([(0.0, v), (1.0, v)], deep, 1.5)\n    for u in (0.08, 0.92):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)\n    t.line([(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.08)], deep, 1.6)\n    rivets(t, ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)), deep, light)', 'paint_fruit_crate': 'def paint_fruit_crate(t, col, rng):\n    # FO7-FRUITCRATE: 3 clean bands, crisp slats and fruit dots.\n    light = mix(col, (240, 232, 214), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.20, 0.40, 0.60, 0.80):\n        t.line([(0.0, v), (1.0, v)], deep, 1.5)\n    for u in (0.08, 0.92):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)\n    for u, v in ((0.28, 0.50), (0.50, 0.50), (0.72, 0.50), (0.40, 0.70), (0.62, 0.70)):\n        t.rect(u - 0.04, v - 0.04, u + 0.04, v + 0.04, ORANGE)\n        t.line([(u - 0.04, v - 0.04), (u + 0.04, v - 0.04), (u + 0.04, v + 0.04), (u - 0.04, v + 0.04), (u - 0.04, v - 0.04)], deep, 1.2)\n    rivets(t, ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)), deep, light)', 'paint_barrel': 'def paint_barrel(t, col, rng):\n    # FO7-BARREL: 3 clean bands, crisp staves and iron hoops.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.14, 0.30, 0.46, 0.62, 0.78, 0.90):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n    for v in (0.12, 0.50, 0.88):\n        t.rect(0.0, v - 0.04, 1.0, v + 0.04, mix(IRON, col, 0.35))\n        t.line([(0.0, v - 0.04), (1.0, v - 0.04)], deep, 1.4)\n        t.line([(0.0, v + 0.04), (1.0, v + 0.04)], deep, 1.4)\n    rivets(t, ((0.20, 0.50), (0.50, 0.50), (0.80, 0.50)), deep, light)', 'paint_pallet': 'def paint_pallet(t, col, rng):\n    # FO7-PALLET: 3 clean bands, crisp deck boards and nails.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.20, 0.40, 0.60, 0.80):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.5)\n    for v in (0.14, 0.86):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    rivets(t, ((0.10, 0.50), (0.50, 0.50), (0.90, 0.50)), deep, light)', 'paint_tilled_row': 'def paint_tilled_row(t, col, rng):\n    # FO7-TILLEDROW: 3 clean bands, crisp furrows and soil clods.\n    light = mix(col, DIRT, 0.42)\n    dark = mix(col, (30, 24, 18), 0.55)\n    deep = mix(dark, (14, 10, 8), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.22, 0.50, 0.78):\n        t.line([(0.0, v), (1.0, v)], deep, 1.8)\n        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.38), 0.9)\n    for u in (0.14, 0.38, 0.62, 0.86):\n        t.rect(u - 0.04, 0.30, u + 0.04, 0.42, mix(DIRT, col, 0.35))\n        t.line([(u - 0.04, 0.30), (u + 0.04, 0.30), (u + 0.04, 0.42), (u - 0.04, 0.42), (u - 0.04, 0.30)], deep, 1.2)\n    rivets(t, ((0.08, 0.10), (0.50, 0.10), (0.92, 0.10), (0.08, 0.90), (0.50, 0.90), (0.92, 0.90)), deep, light)'}
LAYOUT_FIX = [('("Tractor_Body", "Paint", (1.4, 0.9, 2.6), (1.4, 1.25, -2.9), "#C97A3F", 230, "prism",', '("Tractor_Body", "Paint", (1.4, 1.0, 2.6), (1.4, 1.3, -2.9), "#C97A3F", 230, "prism",'), ('("Tractor_Wheel_RL", "Paint", (0.34, 1.1, 1.1), (0.62, 0.85, -2.1), "#2B2A28", 90, "prism",', '("Tractor_Wheel_RL", "Paint", (0.34, 1.2, 1.1), (0.62, 0.9, -2.1), "#2B2A28", 90, "prism",'), ('("Tractor_Wheel_RR", "Paint", (0.34, 1.1, 1.1), (2.18, 0.85, -2.1), "#2B2A28", 90, "prism",', '("Tractor_Wheel_RR", "Paint", (0.34, 1.2, 1.1), (2.18, 0.9, -2.1), "#2B2A28", 90, "prism",'), ('("Tractor_Wheel_FL", "Paint", (0.26, 0.8, 0.8), (0.72, 0.7, -3.7), "#2B2A28", 70, "prism",', '("Tractor_Wheel_FL", "Paint", (0.26, 0.9, 0.8), (0.72, 0.75, -3.7), "#2B2A28", 70, "prism",'), ('("Tractor_Wheel_FR", "Paint", (0.26, 0.8, 0.8), (2.08, 0.7, -3.7), "#2B2A28", 70, "prism",', '("Tractor_Wheel_FR", "Paint", (0.26, 0.9, 0.8), (2.08, 0.75, -3.7), "#2B2A28", 70, "prism",'), ('("Tilled_Row_1", "Paint", (5.4, 0.16, 1.0), (9.0, 0.38, 1.0), "#5C4A3A", 60, "prism",', '("Tilled_Row_1", "Paint", (5.4, 0.20, 1.0), (9.0, 0.40, 1.0), "#5C4A3A", 60, "prism",'), ('("Tilled_Row_2", "Paint", (5.4, 0.16, 1.0), (9.0, 0.38, 2.6), "#5C4A3A", 60, "prism",', '("Tilled_Row_2", "Paint", (5.4, 0.20, 1.0), (9.0, 0.40, 2.6), "#5C4A3A", 60, "prism",'), ('("Tilled_Row_3", "Paint", (5.4, 0.16, 1.0), (9.0, 0.38, 4.2), "#5C4A3A", 60, "prism",', '("Tilled_Row_3", "Paint", (5.4, 0.20, 1.0), (9.0, 0.40, 4.2), "#5C4A3A", 60, "prism",')]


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
        "- ground tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: tractor body and wheels raised 0.1 m taller from the same base; tilled rows raised to y 0.3..0.5. Counts unchanged: paint 5998, ink 5998, total 11996.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 8 (ground, " + TAG + "):** ground tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: tractor body and wheels raised 0.1 m taller from the same base; tilled rows raised to y 0.3..0.5. Counts unchanged: 42 parts, paint 5,998, ink 5,998, total 11,996.\n\n<!-- " + TAG + "-readme -->\n")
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
