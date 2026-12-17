"""GROUND AND PAD region pass for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply8_ground.py

GROUND and pad only:
- Camp_Tarp_Ground: base pad prism trimmed 100 mm per side in x/z and 20 mm
  down (y 0..0.08), with 4 raised perimeter edge curbs, a raised dirt tarp
  pad field and a raised gate apron reaching the pad top y 0.10 where the
  other parts sit: 6 boxes = +72 tris (Camp_Tarp_Ground 120 -> 192 tris).
- Clean pad tile: 3 flat value bands, crisp apron path, crisp tarp field
  with border seams + fastener marks, crisp fire ring, flat 2-tone puddles;
  no hatch strokes, blobs, wear smears or cracks.
- Tri counts updated everywhere to 3748 paint / 3748 ink / 7496 total.
Idempotent.
"""
import math
import os
import subprocess
import sys

BASE = os.path.join("models", "survivor-camp")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_survivor_camp.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
PNG = os.path.join(BASE, "survivor-camp-paint.png")
SPEC = os.path.join("models", "specs", "survivor-camp.md")
README = os.path.join("models", "README.md")
COORD = "COORDINATION.md"
MARKER = "# GROUND-PASS-8-survivor-camp"
OLD_TOTAL = 3676
NEW_TOTAL = 3748

OLD_SHRINK = ('SHRINK = {"Gate_Leaf": (0.0, 0.0, 0.03), "Tower_Cabin": (0.06, 0.0, 0.06),\n'
              '          "Wall_Back": (0.0, 0.0, 0.04), "Wall_L": (0.04, 0.0, 0.0),\n'
              '          "Wall_R": (0.04, 0.0, 0.0), "Wall_Front_L": (0.0, 0.0, 0.04),\n'
              '          "Wall_Front_R": (0.0, 0.0, 0.04)}\n')
NEW_SHRINK = ('SHRINK = {"Gate_Leaf": (0.0, 0.0, 0.03), "Tower_Cabin": (0.06, 0.0, 0.06),\n'
              '          "Wall_Back": (0.0, 0.0, 0.04), "Wall_L": (0.04, 0.0, 0.0),\n'
              '          "Wall_R": (0.04, 0.0, 0.0), "Wall_Front_L": (0.0, 0.0, 0.04),\n'
              '          "Wall_Front_R": (0.0, 0.0, 0.04), "Camp_Tarp_Ground": (0.20, 0.0, 0.20)}\n')

GROUND_EXTRAS = (
    '    "Camp_Tarp_Ground": [\n'
    "        (-7.00, 7.00, 0.00, 0.10, -6.00, -5.90),   # front edge curb\n"
    "        (-7.00, 7.00, 0.00, 0.10, 5.90, 6.00),     # back edge curb\n"
    "        (-7.00, -6.90, 0.00, 0.10, -5.90, 5.90),   # left edge curb\n"
    "        (6.90, 7.00, 0.00, 0.10, -5.90, 5.90),     # right edge curb\n"
    "        (-5.80, 5.80, 0.04, 0.10, -5.00, 5.00),    # dirt tarp pad field\n"
    "        (-1.50, 1.50, 0.04, 0.10, -5.90, -5.00),   # gate apron\n"
    "    ],\n"
)


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def crlf(t, s):
    if "\r\n" in s and "\r\n" not in t:
        return t.replace("\n", "\r\n")
    if "\r\n" not in s and "\r\n" in t:
        return t.replace("\r\n", "\n")
    return t


def replace_once(t, old, new):
    old = crlf(old, t)
    new = crlf(new, t)
    if t.count(old) != 1:
        raise SystemExit("ERROR anchor count %d: %r" % (t.count(old), old[:70]))
    return t.replace(old, new, 1)


# --------------------------------------------------------------- layout.py
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    t = replace_once(t, OLD_SHRINK, NEW_SHRINK)
    t = replace_once(t, '    "Wall_Back": [\n', GROUND_EXTRAS + '    "Wall_Back": [\n')
    pairs = [
        ("R_PAD = [(round(0.1 * i / 14.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(15)]\n",
         "R_PAD = [(round(0.08 * i / 14.0, 5), 0.0 if i % 2 == 0 else 0.02) for i in range(15)]\n"),
        ('    ("Camp_Tarp_Ground", "Paint", (14.0, 0.1, 12.0), (0.0, 0.05, 0.0), "#8C7A64", 120, "prism",\n',
         '    ("Camp_Tarp_Ground", "Paint", (14.0, 0.1, 12.0), (0.0, 0.05, 0.0), "#8C7A64", 192, "prism",\n'),
        ("All 26 parts hull, 0 detail; building class ink 0.030 m; 3676 paint tris.\n",
         "All 26 parts hull, 0 detail; building class ink 0.030 m; 3748 paint tris.\n"),
        ("  Stash_Crate 90 (pent fan k=9). Total 3676 (3064 + 72 roof boxes\n"
         "  + 60 Gate_Leaf frame boxes + 144 Tower_Cabin corner/casing boxes\n"
         "  + 336 perimeter wall corner board / cap rail / base rail / trim strip boxes).\n",
         "  Stash_Crate 90 (pent fan k=9). Total 3748 (3064 + 72 roof boxes\n"
         "  + 60 Gate_Leaf frame boxes + 144 Tower_Cabin corner/casing boxes\n"
         "  + 336 perimeter wall boxes + 72 pad edge curb / tarp field / gate apron boxes).\n"),
        ("    # --------------- SurvivorCamp_Paint (26 parts, 3676 tris; all hull) ---------------\n",
         "    # --------------- SurvivorCamp_Paint (26 parts, 3748 tris; all hull) ---------------\n"),
        ("    assert len(PARTS) == 26 and tot == 3676 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 26 and tot == 3748 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 3676\n",
         "    assert HULL_TRIS == 3748\n"),
    ]
    for old, new in pairs:
        t = replace_once(t, old, new)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# --------------------------------------------------------------- build script
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    pairs = [
        ("# 26 parts (26 hull, 0 detail), 3676 paint + 3676 ink tris, 2 draws,\n",
         "# 26 parts (26 hull, 0 detail), 3748 paint + 3748 ink tris, 2 draws,\n"),
        ("        assert src_tris == 3676, src_tris\n",
         "        assert src_tris == 3748, src_tris\n"),
        ('        root["source_tris"] = 3676\n',
         '        root["source_tris"] = 3748\n'),
        ("        assert paint_tris == 3676, paint_tris\n",
         "        assert paint_tris == 3748, paint_tris\n"),
    ]
    for old, new in pairs:
        t = replace_once(t, old, new)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- paint_atlas.py
t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    NEW_PAD = '''def paint_pad(t, col, rng):
    # GROUND-PASS-8: 3 flat value bands, crisp apron/tarp rectangles, seams + fasteners.
    light = mix(col, (226, 212, 190), 0.42)
    mid = mix(col, col, 0.0)
    dark = mix(col, CONC_D, 0.62)
    deep = mix(CONC_D, (44, 36, 28), 0.55)
    tarp = mix(CONC_D, SLATE, 0.38)
    tarp_l = mix(CONC_D, SAND_D, 0.40)
    tarp_d = mix(tarp, CONC_D, 0.45)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    # crisp gate apron path (v 0 is front)
    t.poly([(0.40, 0.0), (0.60, 0.0), (0.62, 0.36), (0.60, 0.58), (0.40, 0.58), (0.38, 0.34)],
           mix(col, light, 0.28))
    t.line([(0.40, 0.0), (0.38, 0.34), (0.40, 0.58)], deep, 1.6)
    t.line([(0.60, 0.0), (0.62, 0.36), (0.60, 0.58)], deep, 1.6)
    for vv in (0.14, 0.28, 0.42, 0.56):
        t.line([(0.40, vv), (0.60, vv)], mix(col, dark, 0.45), 1.2)
    # tarp pad field: crisp rectangle, 3 flat value bands, seam lines
    tu0, tv0, tu1, tv1 = 0.29, 0.18, 0.72, 0.70
    t.rect(tu0, tv0, tu1, tv1, tarp)
    th = tv1 - tv0
    t.rect(tu0, tv0, tu1, tv0 + th * 0.26, tarp_l)
    t.rect(tu0, tv1 - th * 0.24, tu1, tv1, tarp_d)
    t.line([(tu0, tv0), (tu1, tv0)], deep, 1.8)
    t.line([(tu0, tv1), (tu1, tv1)], deep, 1.8)
    t.line([(tu0, tv0), (tu0, tv1)], deep, 1.8)
    t.line([(tu1, tv0), (tu1, tv1)], deep, 1.8)
    for k in (0.40, 0.60):
        t.line([(tu0 + (tu1 - tu0) * k, tv0), (tu0 + (tu1 - tu0) * k, tv1)],
               mix(tarp, CONC_D, 0.55), 1.4)
    t.line([(tu0, tv0 + th * 0.5), (tu1, tv0 + th * 0.5)], mix(tarp, CONC_D, 0.55), 1.4)
    for k in range(1, 8):
        u = tu0 + (tu1 - tu0) * k / 8.0
        for vv in (tv0 + 0.03, tv1 - 0.03):
            t.rect(u - 0.008, vv - 0.010, u + 0.008, vv + 0.010, deep)
            t.rect(u - 0.004, vv - 0.005, u + 0.004, vv + 0.005, mix(CREAM, tarp, 0.35))
    for k in range(1, 5):
        vv = tv0 + th * k / 5.0
        for u in (tu0 + 0.03, tu1 - 0.03):
            t.rect(u - 0.008, vv - 0.010, u + 0.008, vv + 0.010, deep)
            t.rect(u - 0.004, vv - 0.005, u + 0.004, vv + 0.005, mix(CREAM, tarp, 0.35))
    # campfire pad ring at (-0.8, -2.0): crisp concentric rings
    t.ell(0.443, 0.333, 0.13, 0.11, mix(dark, deep, 0.35))
    t.ring(0.443, 0.333, 0.13, 0.11, deep, 1.8, 24)
    t.ell(0.443, 0.333, 0.075, 0.062, mix(deep, CHAR, 0.35))
    t.ring(0.443, 0.333, 0.075, 0.062, deep, 1.4, 24)
    # flat 2-tone puddles with crisp rim line
    for (cu, cv, ru, rv) in ((0.12, 0.12, 0.065, 0.038), (0.86, 0.86, 0.070, 0.042),
                             (0.16, 0.84, 0.050, 0.030)):
        t.ell(cu, cv, ru, rv, mix(col, SLATE, 0.45))
        t.ring(cu, cv, ru, rv, deep, 1.3, 20)
        t.ell(cu, cv - rv * 0.28, ru * 0.62, rv * 0.42, mix(col, light, 0.50))
    # low-contrast cart track marks along the gate path (crisp rectangles)
    for k in range(5):
        v = 0.06 + k * 0.10
        for u in (0.43, 0.53):
            t.rect(u, v, u + 0.035, v + 0.022, mix(col, dark, 0.42))


'''
    s = t.index("def paint_pad(")
    e = t.index("def paint_scrap_wall(", s)
    t = t[:s] + NEW_PAD + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "GROUND-PASS-8-survivor-camp" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Camp_Tarp_Ground | packed dirt and tarp pad | 14 × 0.1 × 12 | 0, 0.05, 0 | #8C7A64 + #6A5A4A | 120 | hull |",
         "| Camp_Tarp_Ground | packed dirt pad, edge curbs, tarp field, gate apron | 14 × 0.1 × 12 | 0, 0.05, 0 | #8C7A64 + #6A5A4A | 192 | hull |"),
        ("- [ ] Budget: paint tris 3676 / cap 6000; ink tris 3676; total 7352 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 3748 / cap 6000; ink tris 3748; total 7496 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-8-survivor-camp -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "GROUND-PASS-8-survivor-camp" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 3,676 tris (cap 6,000), ink 3,676 tris, total 7,352 (cap 20,000)"
    new_n = "paint 3,748 tris (cap 6,000), ink 3,748 tris, total 7,496 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish GROUND and pad (GROUND-PASS-8-survivor-camp):** Camp_Tarp_Ground pad trimmed 100 mm per side and 20 mm down, with 4 raised perimeter edge curbs, raised dirt tarp pad field and raised gate apron at pad top y 0.10 (192 tris); pad tile repainted clean (3 flat value bands, crisp apron/tarp rectangles, border seams, fastener marks, concentric fire ring; no hatch/blob/wear/cracks); tri counts 3,748 paint / 3,748 ink / 7,496 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "ground-pass-8-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish GROUND and pad: Camp_Tarp_Ground edge curbs, tarp field, gate apron "
            "(192 tris), clean 3-band pad tile, tri asserts/spec/README updated to 3748 paint / 3748 ink / 7496 total "
            "(branch model/survivor-camp). <!-- ground-pass-8-survivor-camp-coord -->\n")
    t = t.rstrip("\r\n") + crlf("\n" + line, t)
    write(COORD, t)
    print("patched:", COORD)

# --------------------------------------------------------------- regenerate atlas + verify
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas failed %d" % r.returncode)
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy][:3]
        l601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l601 < 42.0 or l709 < 42.0:
            k = int(math.ceil(max(42.0 - l601, 42.0 - l709)))
            px[xx, yy] = (min(255, r0 + k), min(255, g0 + k), min(255, b0 + k))
im.save(PNG, optimize=True)
im = Image.open(PNG).convert("RGB")
lums = [0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata()]
mn = min(lums)
print("atlas luma min %.2f, pixels < 30: %d" % (mn, sum(1 for v in lums if v < 30.0)))
if mn < 40.0:
    raise SystemExit("ERROR atlas min %.2f" % mn)

for f in (LAYOUT, BUILD, ATLAS, PRECHECK):
    r = subprocess.run([sys.executable, "-m", "py_compile", f], cwd=os.getcwd())
    if r.returncode != 0:
        raise SystemExit("ERROR py_compile %s" % f)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck failed")
print("done")
