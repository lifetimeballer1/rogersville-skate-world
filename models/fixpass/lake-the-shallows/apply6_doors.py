"""DOORS AND WINDOWS region pass for lake-the-shallows (branch model/lake-the-shallows).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/lake-the-shallows/apply6_doors.py

DOORS AND WINDOWS only:
- Tent_Green: door casing on the front gable face (z 0.64..0.76, 60 mm proud
  of the tent front z 0.70): jambs, lintel and sill around the 1.0 m door
  opening x -5.30..-4.30, y 0.38..1.90; AABB z grows 0.70 -> 0.64 (size z
  3.06, pos z 2.17); +4 boxes = +48 tris (456 -> 504).
- Tent_Rust: door casing on the front gable face (z 1.24..1.36): jambs,
  lintel and sill around the opening x -1.65..-0.75, y 0.38..1.75; AABB z
  grows 1.30 -> 1.24 (size z 2.66, pos z 2.57); +48 tris (396 -> 444).
- Supply_Crate: base prism trimmed 60 mm per side in x/z, raised lid rim
  (4 boxes y 0.94..1.00) reaching the AABB edge plus a front latch box
  y 0.78..0.92; +5 boxes = +60 tris (108 -> 168).
- Clean tiles for the crate and the dock lantern: 3 flat value bands, crisp
  dark seam lines, small fastener/rivet marks; no hatch strokes, blobs or
  wear smears.
- Tri counts updated everywhere to 4930 paint / 4930 ink / 9860 total.
Idempotent. New file, never edits apply5_roof.py.
"""
import math
import os
import subprocess
import sys

BASE = os.path.join("models", "lake-the-shallows")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_lake_the_shallows.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
PNG = os.path.join(BASE, "lake-the-shallows-paint.png")
SPEC = os.path.join("models", "specs", "lake-the-shallows.md")
README = os.path.join("models", "README.md")
COORD = "COORDINATION.md"
MARKER = "# DOORS-PASS-6-lake-the-shallows"
OLD_TOTAL = 4774
NEW_TOTAL = 4930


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
    pairs = [
        ('    ("Tent_Green", "Paint", (3.2, 2.2, 3.0), (-4.8, 1.4, 2.2), "#6E7048", 456, "prism",\n',
         '    ("Tent_Green", "Paint", (3.2, 2.2, 3.06), (-4.8, 1.4, 2.17), "#6E7048", 504, "prism",\n'),
        ('    ("Tent_Rust", "Paint", (2.8, 1.9, 2.6), (-1.2, 1.25, 2.6), "#A6512A", 396, "prism",\n',
         '    ("Tent_Rust", "Paint", (2.8, 1.9, 2.66), (-1.2, 1.25, 2.57), "#A6512A", 444, "prism",\n'),
        ('    ("Supply_Crate", "Paint", (0.9, 0.7, 0.8), (-2.9, 0.65, 4.9), "#8C7A64", 108, "prism",\n',
         '    ("Supply_Crate", "Paint", (0.9, 0.7, 0.8), (-2.9, 0.65, 4.9), "#8C7A64", 168, "prism",\n'),
        ("Region polish ROOF pass: +36 ridge/hem boxes on each tent + 36 lip/batten boxes\n"
         "on Tarp_Canopy -> paint 4774 tris; ink 4774; total 9548.\n",
         "Region polish ROOF pass: +36 ridge/hem boxes on each tent + 36 lip/batten boxes\n"
         "on Tarp_Canopy -> paint 4774 tris; ink 4774; total 9548.\n"
         "Region polish DOORS pass: 4 casing boxes on each tent + 5 rim/latch boxes on\n"
         "Supply_Crate -> paint 4930 tris; ink 4930; total 9860.\n"),
        ("    # ---------------- Shallows_Paint (42 parts, 4774 tris; all hull) ----------------\n",
         "    # ---------------- Shallows_Paint (42 parts, 4930 tris; all hull) ----------------\n"),
        ("    assert len(PARTS) == 42 and tot == 4774 and len(HULL_PARTS) == 42 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 42 and tot == 4930 and len(HULL_PARTS) == 42 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 4774\n",
         "    assert HULL_TRIS == 4930\n"),
        ('SHRINK = {"Tarp_Canopy": (0.0, 0.04, 0.04)}\n',
         'SHRINK = {"Tarp_Canopy": (0.0, 0.04, 0.04), "Supply_Crate": (0.06, 0.0, 0.06)}\n'),
        ("        (-3.36, -3.20, 0.30, 0.44, 0.70, 3.70),   # right hem lip\n    ],\n",
         "        (-3.36, -3.20, 0.30, 0.44, 0.70, 3.70),   # right hem lip\n"
         "        (-5.42, -5.30, 0.30, 1.98, 0.64, 0.76),   # door jamb left\n"
         "        (-4.30, -4.18, 0.30, 1.98, 0.64, 0.76),   # door jamb right\n"
         "        (-5.42, -4.18, 1.90, 1.98, 0.64, 0.76),   # door lintel\n"
         "        (-5.30, -4.30, 0.30, 0.38, 0.64, 0.76),   # door sill\n"
         "    ],\n"),
        ("        (0.04, 0.20, 0.30, 0.44, 1.30, 3.90),     # right hem lip\n    ],\n",
         "        (0.04, 0.20, 0.30, 0.44, 1.30, 3.90),     # right hem lip\n"
         "        (-1.77, -1.65, 0.30, 1.83, 1.24, 1.36),   # door jamb left\n"
         "        (-0.75, -0.63, 0.30, 1.83, 1.24, 1.36),   # door jamb right\n"
         "        (-1.77, -0.63, 1.75, 1.83, 1.24, 1.36),   # door lintel\n"
         "        (-1.65, -0.75, 0.30, 0.38, 1.24, 1.36),   # door sill\n"
         "    ],\n"),
        ("        (2.70, 5.70, 2.04, 2.10, 3.50, 3.70),     # ridge batten\n    ],\n}\n",
         "        (2.70, 5.70, 2.04, 2.10, 3.50, 3.70),     # ridge batten\n    ],\n"
         '    "Supply_Crate": [\n'
         "        (-3.35, -2.45, 0.94, 1.00, 4.50, 4.56),   # lid rim front\n"
         "        (-3.35, -2.45, 0.94, 1.00, 5.24, 5.30),   # lid rim back\n"
         "        (-3.35, -3.29, 0.94, 1.00, 4.56, 5.24),   # lid rim left\n"
         "        (-2.51, -2.45, 0.94, 1.00, 4.56, 5.24),   # lid rim right\n"
         "        (-3.02, -2.78, 0.78, 0.92, 4.50, 4.56),   # front latch\n"
         "    ],\n"
         "}\n"),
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
    t = replace_once(t, "# 42 parts (42 hull, 0 detail), 4774 paint + 4774 ink tris, 2 draws,\n",
                     "# 42 parts (42 hull, 0 detail), 4930 paint + 4930 ink tris, 2 draws,\n")
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- paint_atlas.py
t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    NEW_LANTERN = '''def paint_dock_lantern(t, col, rng):
    # DOORS-PASS-6: clean tile: 3 flat value bands, crisp seams, rivets.
    iron = IRON
    iron_l = mix(IRON, (206, 216, 224), 0.42)
    iron_d = mix(IRON, (18, 22, 26), 0.50)
    iron_deep = mix(IRON_D, (8, 8, 8), 0.40)
    lens_l = mix(LENS, (255, 232, 170), 0.52)
    lens_d = mix(LENS, (150, 84, 22), 0.52)
    # 3 flat value bands on the lens: light top, amber mid, deep amber bottom
    t.rect(0.0, 0.27, 1.0, 0.43, lens_l)
    t.rect(0.0, 0.43, 1.0, 0.60, LENS)
    t.rect(0.0, 0.60, 1.0, 0.74, lens_d)
    # cap and lid
    t.rect(0.0, 0.0, 1.0, 0.11, mix(iron, iron_l, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.03, iron_l)
    t.rect(0.0, 0.11, 1.0, 0.27, iron)
    t.rect(0.0, 0.11, 1.0, 0.145, iron_l)
    t.rect(0.0, 0.235, 1.0, 0.27, iron_d)
    t.line([(0.0, 0.11), (1.0, 0.11)], iron_deep, 1.8)
    t.line([(0.0, 0.27), (1.0, 0.27)], iron_deep, 1.8)
    # cage bars around the 7 sides, crisp edges
    for u in (0.0, 0.24, 0.50, 0.76):
        t.rect(u, 0.27, min(1.0, u + 0.055), 0.74, iron)
        t.rect(u, 0.27, min(1.0, u + 0.020), 0.74, iron_l)
        t.line([(min(1.0, u + 0.055), 0.27), (min(1.0, u + 0.055), 0.74)], iron_deep, 1.5)
    t.line([(0.0, 0.74), (1.0, 0.74)], iron_deep, 1.7)
    # base
    t.rect(0.0, 0.74, 1.0, 0.93, iron)
    t.rect(0.0, 0.74, 1.0, 0.78, iron_l)
    t.rect(0.0, 0.88, 1.0, 1.0, iron_d)
    t.rect(0.0, 0.965, 1.0, 1.0, iron_deep)
    # bail handle ring
    t.ring(0.5, 0.055, 0.16, 0.045, iron_deep, 2.2)
    t.ring(0.5, 0.055, 0.16, 0.045, iron, 1.2)
    # flat flame polygon inside the lens
    t.poly([(0.30, 0.66), (0.36, 0.50), (0.42, 0.58), (0.46, 0.40), (0.54, 0.62), (0.48, 0.38),
            (0.38, 0.36), (0.32, 0.52)], mix(lens_l, (255, 250, 226), 0.50))
    # rivets on the lid and base
    for (ru, rv) in ((0.10, 0.19), (0.35, 0.19), (0.62, 0.19), (0.88, 0.19), (0.12, 0.83), (0.40, 0.83),
                     (0.68, 0.83), (0.92, 0.83)):
        t.ell(ru, rv, 0.032, 0.022, iron_deep)
        t.ell(ru - 0.009, rv - 0.007, 0.014, 0.010, iron_l)


'''
    NEW_CRATE = '''def paint_crate(t, col, rng):
    # DOORS-PASS-6: clean tile: 3 flat value bands, crisp plank seams, nails, flat tarp corner.
    light = mix(col, (238, 228, 206), 0.42)
    dark = mix(col, (26, 20, 14), 0.50)
    deep = mix(dark, (8, 6, 4), 0.42)
    light_l = mix(col, (252, 244, 226), 0.46)
    olive = TARP_OL
    olive_l = mix(TARP_OL, (176, 180, 116), 0.42)
    olive_d = mix(TARP_OL, (44, 48, 28), 0.50)
    # 3 flat value bands across the face
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.30))
    t.rect(0.0, 0.30, 1.0, 0.64, col)
    t.rect(0.0, 0.64, 1.0, 1.0, mix(col, dark, 0.42))
    # 4 horizontal planks with crisp dark gaps and light top edges
    for k in range(4):
        v0 = 0.10 + 0.20 * k
        v1 = v0 + 0.20
        rt = mix(col, light if k % 2 == 0 else dark, 0.14)
        t.rect(0.10, v0 + 0.006, 0.90, v1 - 0.006, rt)
        t.rect(0.10, v0 + 0.006, 0.90, v0 + 0.030, mix(rt, light, 0.38))
        t.rect(0.10, v1 - 0.038, 0.90, v1 - 0.006, mix(rt, dark, 0.36))
        t.line([(0.10, v1), (0.90, v1)], deep, 1.8)
        t.line([(0.10, v0 + 0.006), (0.90, v0 + 0.006)], mix(rt, light_l, 0.30), 0.9)
        for u in (0.16, 0.84):
            nail(t, u, (v0 + v1) * 0.5 - 0.02, deep, mix(SLATE, (232, 238, 244), 0.42), 0.011, 0.015)
    # frame: corner posts + top/bottom rails, crisp seams
    for (u0, u1) in ((0.0, 0.10), (0.90, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, col)
        t.rect(u0, 0.0, u0 + 0.035, 1.0, mix(col, light, 0.36))
        t.rect(u1 - 0.02, 0.0, u1, 1.0, mix(col, dark, 0.30))
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.8)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.24))
    t.rect(0.0, 0.0, 1.0, 0.035, light_l)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(col, dark, 0.26))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.8)
    # diagonal brace with crisp edges
    t.poly([(0.12, 0.80), (0.20, 0.86), (0.86, 0.22), (0.78, 0.16)], mix(col, light, 0.26))
    t.line([(0.12, 0.80), (0.86, 0.22)], deep, 1.6)
    t.line([(0.20, 0.86), (0.78, 0.16)], deep, 1.6)
    t.line([(0.155, 0.80), (0.82, 0.225)], mix(col, light_l, 0.34), 1.0)
    # blank faded stencil rectangle (crisp, paint only, no lettering)
    t.poly([(0.28, 0.36), (0.62, 0.34), (0.64, 0.60), (0.27, 0.62)], mix(col, light_l, 0.36))
    t.poly([(0.30, 0.385), (0.60, 0.365), (0.615, 0.575), (0.29, 0.595)], mix(col, light_l, 0.20))
    t.line([(0.28, 0.36), (0.62, 0.34), (0.64, 0.60), (0.27, 0.62), (0.28, 0.36)], deep, 1.3)
    # olive tarp corner over the top-right: 3 flat facets and crisp seams
    t.poly([(0.60, 0.0), (1.0, 0.0), (1.0, 0.36), (0.84, 0.30), (0.70, 0.16)], olive)
    t.poly([(0.60, 0.0), (1.0, 0.0), (1.0, 0.06), (0.66, 0.07)], olive_l)
    t.poly([(0.76, 0.16), (1.0, 0.24), (1.0, 0.36), (0.84, 0.30)], olive_d)
    t.line([(0.60, 0.0), (0.70, 0.16), (0.84, 0.30), (1.0, 0.36)], deep, 1.8)
    t.line([(0.70, 0.16), (0.74, 0.02)], mix(olive, deep, 0.55), 1.5)
    t.line([(0.84, 0.30), (0.90, 0.10)], mix(olive, deep, 0.55), 1.5)


'''
    s = t.index("def paint_dock_lantern(")
    e = t.index("def paint_rowboat_hull(", s)
    t = t[:s] + NEW_LANTERN + t[e:]
    s = t.index("def paint_crate(")
    e = t.index("def paint_fence_rail(", s)
    t = t[:s] + NEW_CRATE + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "DOORS-PASS-6-lake-the-shallows" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Tent_Green | olive canvas ridge tent, ridge cap, hem lips | 3.2 × 2.2 × 3 | -4.8, 1.4, 2.2 | #6E7048 + #4E5434 + #8C8F63 | 456 | hull |",
         "| Tent_Green | olive canvas ridge tent, ridge cap, hem lips, front door casing | 3.2 × 2.2 × 3.06 | -4.8, 1.4, 2.17 | #6E7048 + #4E5434 + #8C8F63 | 504 | hull |"),
        ("| Tent_Rust | rust canvas ridge tent, ridge cap, hem lips | 2.8 × 1.9 × 2.6 | -1.2, 1.25, 2.6 | #A6512A + #6E3320 + #C97A3F | 396 | hull |",
         "| Tent_Rust | rust canvas ridge tent, ridge cap, hem lips, front door casing | 2.8 × 1.9 × 2.66 | -1.2, 1.25, 2.57 | #A6512A + #6E3320 + #C97A3F | 444 | hull |"),
        ("| Supply_Crate | timber supply crate | 0.9 × 0.7 × 0.8 | -2.9, 0.65, 4.9 | #8C7A64 + #43332A + #6E7048 tarp corner | 110 | hull |",
         "| Supply_Crate | timber supply crate, raised lid rim, front latch | 0.9 × 0.7 × 0.8 | -2.9, 0.65, 4.9 | #8C7A64 + #43332A + #6E7048 tarp corner | 168 | hull |"),
        ("- [ ] Budget: paint tris 4774 / cap 6000; ink tris 4774; total 9548 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 4930 / cap 6000; ink tris 4930; total 9860 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-6-lake-the-shallows -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "DOORS-PASS-6-lake-the-shallows" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 4,774 tris (spec table 4,651; cap 6,000), ink 4,774 tris, total 9,548 (cap 20,000)"
    new_n = "paint 4,930 tris (spec table 4,651; cap 6,000), ink 4,930 tris, total 9,860 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish DOORS and windows (DOORS-PASS-6-lake-the-shallows):** Tent_Green front door casing 4 boxes (504 tris, AABB z 0.64..3.70), Tent_Rust front door casing 4 boxes (444 tris, AABB z 1.24..3.90), Supply_Crate trimmed 60 mm per side with raised lid rim + front latch 5 boxes (168 tris); crate and dock lantern tiles repainted clean (3 flat value bands, crisp seams, nails/rivets; no hatch/blob/wear); tri counts updated to 4,930 paint / 4,930 ink / 9,860 total.\n\n")
    marker_line = "<!-- fixpass1-lake-the-shallows-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "doors-pass-6-lake-the-shallows-coord" not in t:
    line = ("- lake-the-shallows region polish DOORS: Tent_Green/Tent_Rust front door casings (504 / 444 tris), "
            "Supply_Crate lid rim + latch (168 tris), clean crate/lantern tiles, tri asserts/spec/README updated to "
            "4930 paint / 4930 ink / 9860 total (branch model/lake-the-shallows, writer-C). "
            "<!-- doors-pass-6-lake-the-shallows-coord -->\n")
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
