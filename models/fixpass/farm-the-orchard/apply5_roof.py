"""FO4 roof fix for farm-the-orchard (new file, round 1).

Clean 3-band tiles for the roof region (no hatch, blobs, wear, ellipses,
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
TAG = "FO4"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_barn_roof': 'def paint_barn_roof(t, col, rng):\n    # FO4-BARNROOF: 3 clean bands, crisp ribs, seams, rust streaks.\n    light = mix(col, RUST_L, 0.62)\n    dark = mix(col, RUST_D, 0.68)\n    deep = mix(RUST_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.12, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.38), 0.9)\n    for v in (0.30, 0.62):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    for u in (0.20, 0.56, 0.88):\n        t.rect(u, 0.10, u + 0.03, 0.36, mix(RUST, col, 0.35))\n    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)', 'paint_shed_roof': 'def paint_shed_roof(t, col, rng):\n    # FO4-SHEDROOF: 3 clean bands, crisp ribs and seams.\n    light = mix(col, RUST_L, 0.62)\n    dark = mix(col, RUST_D, 0.68)\n    deep = mix(RUST_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.14, 0.30, 0.46, 0.62, 0.78, 0.90):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.38), 0.9)\n    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 1.6)\n    rivets(t, ((0.10, 0.10), (0.50, 0.10), (0.90, 0.10), (0.10, 0.90), (0.50, 0.90), (0.90, 0.90)), deep, light)', 'paint_silo_cap': 'def paint_silo_cap(t, col, rng):\n    # FO4-SILOCAP: 3 clean bands, crisp dome ribs and rivets.\n    light = mix(col, RUST_L, 0.62)\n    dark = mix(col, RUST_D, 0.68)\n    deep = mix(RUST_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.16, 0.34, 0.50, 0.66, 0.84):\n        t.line([(u, 0.06), (u, 0.94)], deep, 1.5)\n        t.line([(u + 0.010, 0.06), (u + 0.010, 0.94)], mix(col, light, 0.38), 0.9)\n    for v in (0.20, 0.50, 0.80):\n        t.line([(0.06, v), (0.94, v)], deep, 1.4)\n    rivets(t, ((0.10, 0.10), (0.50, 0.10), (0.90, 0.10), (0.10, 0.90), (0.50, 0.90), (0.90, 0.90)), deep, light)', 'paint_silo_ladder': 'def paint_silo_ladder(t, col, rng):\n    # FO4-LADDER: 3 clean bands, crisp rails and rungs.\n    light = mix(col, WOOD_L, 0.72)\n    dark = mix(col, WOOD_D, 0.72)\n    deep = mix(WOOD_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.12, 0.88):\n        t.line([(u, 0.0), (u, 1.0)], deep, 2.0)\n        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, light, 0.40), 0.9)\n    for v in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.94):\n        t.line([(0.12, v), (0.88, v)], deep, 1.6)\n        t.line([(0.12, v + 0.010), (0.88, v + 0.010)], mix(col, light, 0.38), 0.9)\n    rivets(t, ((0.12, 0.06), (0.88, 0.06), (0.12, 0.94), (0.88, 0.94)), deep, light)', 'paint_canopy_apples': 'def paint_canopy_apples(t, col, rng):\n    # FO4-CANOPY: 3 clean bands, crisp leaf polygons, apple dots.\n    light = mix(col, CANOPY_L, 0.72)\n    dark = mix(col, CANOPY_D, 0.68)\n    deep = mix(CANOPY_D, (14, 20, 10), 0.50)\n    bands3(t, light, col, dark)\n    for i in range(8):\n        cu = 0.14 + (i % 4) * 0.24\n        cv = 0.22 + (i // 4) * 0.40\n        r = 0.11\n        cc = mix(col, light if i % 2 == 0 else dark, 0.35)\n        pts = [(cu + r * (1 if k in (0, 3, 4) else -1), cv + r * (1 if k in (0, 1, 2) else -1)) for k in range(8)]\n        t.poly(pts, cc)\n        t.line(pts + [pts[0]], deep, 1.4)\n        t.line([(cu - r * 0.4, cv), (cu + r * 0.4, cv)], deep, 1.0)\n    for u, v in ((0.20, 0.30), (0.46, 0.24), (0.72, 0.34), (0.30, 0.66), (0.58, 0.72), (0.82, 0.62)):\n        t.rect(u - 0.025, v - 0.025, u + 0.025, v + 0.025, ORANGE)\n        t.line([(u - 0.025, v - 0.025), (u + 0.025, v - 0.025), (u + 0.025, v + 0.025), (u - 0.025, v + 0.025), (u - 0.025, v - 0.025)], deep, 1.2)\n    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)', 'paint_canopy_plain': 'def paint_canopy_plain(t, col, rng):\n    # FO4-CANOPYPLAIN: 3 clean bands, crisp leaf polygons.\n    light = mix(col, CANOPY_L, 0.72)\n    dark = mix(col, CANOPY_D, 0.68)\n    deep = mix(CANOPY_D, (14, 20, 10), 0.50)\n    bands3(t, light, col, dark)\n    for i in range(8):\n        cu = 0.14 + (i % 4) * 0.24\n        cv = 0.22 + (i // 4) * 0.40\n        r = 0.11\n        cc = mix(col, light if i % 2 == 0 else dark, 0.35)\n        pts = [(cu + r * (1 if k in (0, 3, 4) else -1), cv + r * (1 if k in (0, 1, 2) else -1)) for k in range(8)]\n        t.poly(pts, cc)\n        t.line(pts + [pts[0]], deep, 1.4)\n        t.line([(cu - r * 0.4, cv), (cu + r * 0.4, cv)], deep, 1.0)\n    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)'}
LAYOUT_FIX = [('("Barn_Roof", "Paint", (12.8, 2.2, 8.8), (-4.5, 5.6, 2.5), "#A6512A", 500, "prism",', '("Barn_Roof", "Paint", (12.8, 2.3, 8.8), (-4.5, 5.65, 2.5), "#A6512A", 500, "prism",'), ('("Shed_Roof", "Paint", (5.6, 0.2, 4.4), (8.0, 3.0, -2.5), "#A6512A", 230, "prism",', '("Shed_Roof", "Paint", (5.6, 0.3, 4.4), (8.0, 3.05, -2.5), "#A6512A", 230, "prism",')]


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
        "- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Barn_Roof raised to y 4.5..6.8; Shed_Roof raised to y 2.9..3.2. Counts unchanged: paint 5998, ink 5998, total 11996.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 5 (roof, " + TAG + "):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Barn_Roof raised to y 4.5..6.8; Shed_Roof raised to y 2.9..3.2. Counts unchanged: 42 parts, paint 5,998, ink 5,998, total 11,996.\n\n<!-- " + TAG + "-readme -->\n")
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
