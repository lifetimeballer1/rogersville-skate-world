"""GROUND AND PAD region pass for lake-the-shallows (branch model/lake-the-shallows).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/lake-the-shallows/apply8_ground.py

GROUND AND PAD only:
- Ground_Bank: base prism trimmed 20 mm top and bottom (y 0.02..0.28),
  raised boxes inside the AABB: shoreline curb (x -8.96..8.96, y 0.00..0.30,
  z -0.96..-0.86), dock approach pad (x -3.40..-0.60, y 0.28..0.30,
  z -0.96..0.20) and campfire pad (x 0.40..2.00, y 0.28..0.30, z 0.00..1.60);
  +3 boxes = +36 tris (420 -> 456).
- Water_Slab: base prism trimmed 10 mm top and bottom (y 0.01..0.19),
  raised boxes: front lip (y 0.00..0.20, z -6.96..-6.86), shore strip
  (y 0.14..0.20, z -1.24..-1.04) and dock apron (x -3.50..-0.50,
  y 0.14..0.20, z -6.96..-1.04); +36 tris (320 -> 356).
- Dock_Deck: base prism trimmed 20 mm per side in x and 10 mm in y
  (x -3.28..-0.72, y 0.54..0.70), raised left/right rim boards
  (x -3.30..-3.22 and -0.78..-0.70, y 0.53..0.71, z -6.96..-1.04);
  +2 boxes = +24 tris (260 -> 284).
- All boxes stay 40-100 mm inside part end faces so no faces are coplanar
  with the base prism end caps; tops/bottoms are 10-20 mm proud.
- Clean tiles for the bank, water and dock deck: 3 flat value bands, crisp
  seams and edges, small fastener marks; no hatch strokes, blobs or wear.
- Tri counts updated everywhere to 5242 paint / 5242 ink / 10484 total.
Idempotent. New file, never edits apply7_walls.py.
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
MARKER = "# GROUND-PASS-8-lake-the-shallows"
OLD_TOTAL = 5146
NEW_TOTAL = 5242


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
        ('    ("Ground_Bank", "Paint", (18.0, 0.3, 8.0), (0.0, 0.15, 3.0), "#6A5040", 420, "prism",\n',
         '    ("Ground_Bank", "Paint", (18.0, 0.3, 8.0), (0.0, 0.15, 3.0), "#6A5040", 456, "prism",\n'),
        ('    ("Water_Slab", "Paint", (18.0, 0.2, 6.0), (0.0, 0.1, -4.0), "#4F7C82", 320, "prism",\n',
         '    ("Water_Slab", "Paint", (18.0, 0.2, 6.0), (0.0, 0.1, -4.0), "#4F7C82", 356, "prism",\n'),
        ('    ("Dock_Deck", "Paint", (2.6, 0.18, 6.0), (-2.0, 0.62, -4.0), "#907060", 260, "prism",\n',
         '    ("Dock_Deck", "Paint", (2.6, 0.18, 6.0), (-2.0, 0.62, -4.0), "#907060", 284, "prism",\n'),
        ("Region polish WALLS pass: 2 cap/cleat boxes on each of 7 posts + 2 end collar\n"
         "boxes on each fence rail -> paint 5146 tris; ink 5146; total 10292.\n",
         "Region polish WALLS pass: 2 cap/cleat boxes on each of 7 posts + 2 end collar\n"
         "boxes on each fence rail -> paint 5146 tris; ink 5146; total 10292.\n"
         "Region polish GROUND pass: 3 curb/pad boxes on Ground_Bank, 3 lip/apron boxes\n"
         "on Water_Slab, 2 rim boxes on Dock_Deck -> paint 5242 tris; ink 5242; total 10484.\n"),
        ("    # ---------------- Shallows_Paint (42 parts, 5146 tris; all hull) ----------------\n",
         "    # ---------------- Shallows_Paint (42 parts, 5242 tris; all hull) ----------------\n"),
        ("    assert len(PARTS) == 42 and tot == 5146 and len(HULL_PARTS) == 42 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 42 and tot == 5242 and len(HULL_PARTS) == 42 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 5146\n",
         "    assert HULL_TRIS == 5242\n"),
        ('          "Fence_Rail_Top": (0.0, 0.02, 0.02), "Fence_Rail_Low": (0.0, 0.02, 0.02)}\n',
         '          "Fence_Rail_Top": (0.0, 0.02, 0.02), "Fence_Rail_Low": (0.0, 0.02, 0.02),\n'
         '          "Ground_Bank": (0.0, 0.04, 0.0), "Water_Slab": (0.0, 0.02, 0.0),\n'
         '          "Dock_Deck": (0.04, 0.02, 0.0)}\n'),
        ("        (6.3600, 6.5000, 0.7200, 0.8800, 6.5200, 6.6800),\n    ],\n}\n",
         "        (6.3600, 6.5000, 0.7200, 0.8800, 6.5200, 6.6800),\n    ],\n"
         '    "Ground_Bank": [\n'
         "        (-8.96, 8.96, 0.00, 0.30, -0.96, -0.86),   # shoreline curb\n"
         "        (-3.40, -0.60, 0.28, 0.30, -0.96, 0.20),   # dock approach pad\n"
         "        (0.40, 2.00, 0.28, 0.30, 0.00, 1.60),      # campfire pad\n"
         "    ],\n"
         '    "Water_Slab": [\n'
         "        (-8.96, 8.96, 0.00, 0.20, -6.96, -6.86),   # front lip\n"
         "        (-8.96, 8.96, 0.14, 0.20, -1.24, -1.04),   # shore strip\n"
         "        (-3.50, -0.50, 0.14, 0.20, -6.96, -1.04),  # dock apron\n"
         "    ],\n"
         '    "Dock_Deck": [\n'
         "        (-3.30, -3.22, 0.53, 0.71, -6.96, -1.04),  # left rim board\n"
         "        (-0.78, -0.70, 0.53, 0.71, -6.96, -1.04),  # right rim board\n"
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
    t = replace_once(t, "# 42 parts (42 hull, 0 detail), 5146 paint + 5146 ink tris, 2 draws,\n",
                     "# 42 parts (42 hull, 0 detail), 5242 paint + 5242 ink tris, 2 draws,\n")
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- paint_atlas.py
t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    NEW_GROUND = '''def paint_ground(t, col, rng):
    # GROUND-PASS-8: clean tile: 3 flat value bands, crisp patch edges, straight paths.
    dark = mix(EARTH, (26, 18, 12), 0.46)
    deep = mix(GRASS, (22, 26, 14), 0.52)
    grass_l = mix(GRASS, GRASS_L, 0.72)
    earth_l = mix(EARTH, GRASS_L, 0.30)
    # 3 flat value bands: grass top, earth middle, dark lower bank
    t.rect(0.0, 0.0, 1.0, 0.32, mix(GRASS, grass_l, 0.30))
    t.rect(0.0, 0.32, 1.0, 0.68, mix(EARTH, grass_l, 0.18))
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    # crisp shoreline strip and mud band at v=0 (bank edge z=-1)
    t.rect(0.0, 0.0, 1.0, 0.045, mix(EARTH, (20, 16, 10), 0.42))
    t.rect(0.0, 0.045, 1.0, 0.085, mix(EARTH, grass_l, 0.34))
    t.line([(0.0, 0.045), (1.0, 0.045)], mix(dark, (10, 8, 6), 0.40), 1.6)
    t.line([(0.0, 0.085), (1.0, 0.085)], mix(dark, EARTH, 0.30), 1.2)
    # crisp grass patches: flat rectangles, 2 tones, dark straight outlines
    patches = [(0.04, 0.14, 0.30, 0.26), (0.46, 0.12, 0.72, 0.24), (0.78, 0.16, 0.96, 0.28),
               (0.08, 0.42, 0.22, 0.56), (0.54, 0.40, 0.70, 0.54), (0.82, 0.44, 0.96, 0.60),
               (0.16, 0.74, 0.34, 0.88), (0.60, 0.72, 0.80, 0.86), (0.86, 0.70, 0.97, 0.84)]
    for (u0, v0, u1, v1) in patches:
        h = v1 - v0
        t.rect(u0, v0, u1, v1, mix(GRASS, grass_l, 0.36))
        t.rect(u0, v0, u1, v0 + h * 0.34, grass_l)
        t.rect(u0, v1 - h * 0.26, u1, v1, mix(GRASS, deep, 0.34))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.5)
    # campsite clearings: flat earth patches with crisp edges
    for (u0, v0, u1, v1) in ((0.51, 0.19, 0.63, 0.27), (0.19, 0.36, 0.28, 0.44),
                             (0.40, 0.42, 0.46, 0.48), (0.69, 0.54, 0.78, 0.61),
                             (0.32, 0.72, 0.36, 0.76), (0.33, 0.03, 0.45, 0.08)):
        h = v1 - v0
        t.rect(u0, v0, u1, v1, earth_l)
        t.rect(u0, v0, u1, v0 + h * 0.30, mix(earth_l, (236, 222, 190), 0.22))
        t.rect(u0, v1 - h * 0.24, u1, v1, mix(EARTH, dark, 0.34))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], mix(EARTH, (22, 16, 12), 0.50), 1.5)
    # straight worn path from the dock landing (u 0.39, v 0.09) to the fire ring and tents
    def strip(pts, w, c):
        for i in range(len(pts) - 1):
            t.line([pts[i], pts[i + 1]], c, w)
    strip([(0.39, 0.09), (0.50, 0.18), (0.57, 0.22)], 3.4, earth_l)
    strip([(0.39, 0.09), (0.50, 0.18), (0.57, 0.22)], 1.4, mix(earth_l, (240, 226, 196), 0.34))
    strip([(0.55, 0.23), (0.45, 0.36), (0.42, 0.44)], 2.6, earth_l)
    strip([(0.60, 0.24), (0.68, 0.40), (0.73, 0.54)], 2.6, earth_l)
    strip([(0.44, 0.47), (0.39, 0.58), (0.34, 0.72)], 2.6, earth_l)
    # fence line strip along v 0.948 from u 0.52 to 0.85
    t.rect(0.52, 0.938, 0.85, 0.958, earth_l)
    t.line([(0.52, 0.938), (0.85, 0.938)], mix(EARTH, dark, 0.40), 1.2)
    t.line([(0.52, 0.958), (0.85, 0.958)], mix(EARTH, dark, 0.40), 1.2)


'''
    NEW_WATER = '''def paint_water(t, col, rng):
    # GROUND-PASS-8: clean tile: 3 flat value bands, crisp ripple lines, flat shadows.
    light = mix(WATER, (160, 208, 210), 0.44)
    dark = mix(WATER, WATER_D, 0.68)
    deep = mix(WATER_D, (14, 22, 30), 0.48)
    shallow = mix(SHALLOW, WATER, 0.42)
    # 3 flat value bands: shallow near shore (v high), mid, deep far (v low)
    t.rect(0.0, 0.0, 1.0, 0.30, mix(WATER, WATER_D, 0.52))
    t.rect(0.0, 0.30, 1.0, 0.72, WATER)
    t.rect(0.0, 0.72, 1.0, 1.0, mix(WATER, (150, 196, 198), 0.36))
    t.rect(0.0, 0.0, 1.0, 0.12, dark)
    t.rect(0.0, 0.84, 1.0, 1.0, shallow)
    t.line([(0.0, 0.12), (1.0, 0.12)], deep, 1.5)
    t.line([(0.0, 0.72), (1.0, 0.72)], mix(WATER_D, WATER, 0.40), 1.3)
    t.line([(0.0, 0.84), (1.0, 0.84)], mix(SHALLOW, (24, 18, 12), 0.42), 1.5)
    t.rect(0.0, 0.95, 1.0, 1.0, mix(SHALLOW, (28, 20, 14), 0.38))
    # crisp horizontal ripple lines with light under-line
    for (v, u0, u1, c) in ((0.20, 0.06, 0.32, dark), (0.26, 0.42, 0.70, light), (0.36, 0.12, 0.40, light),
                           (0.46, 0.52, 0.82, dark), (0.54, 0.05, 0.30, dark), (0.62, 0.62, 0.94, light),
                           (0.78, 0.10, 0.38, light), (0.90, 0.46, 0.74, shallow)):
        t.line([(u0, v), (u1, v)], c, 2.2)
        t.line([(u0 + 0.03, v + 0.014), (u1 - 0.03, v + 0.014)], mix(c, (226, 244, 244), 0.30), 1.0)
    # dock shadow: flat dark rectangle + crisp shadow bars; boat shadow: flat octagons
    t.rect(0.325, 0.02, 0.455, 0.98, mix(dark, deep, 0.30))
    for k in range(5):
        vv = 0.10 + 0.19 * k
        t.line([(0.332, vv), (0.448, vv)], deep, 1.8)
    t.poly([(0.115, 0.46), (0.140, 0.24), (0.200, 0.24), (0.227, 0.46), (0.200, 0.70), (0.140, 0.70)],
           mix(dark, deep, 0.34))
    t.poly([(0.140, 0.46), (0.156, 0.32), (0.186, 0.32), (0.202, 0.46), (0.186, 0.60), (0.156, 0.60)],
           mix(WATER_D, (10, 16, 24), 0.45))
    # small crisp shore glints at the shallow band
    for u in (0.06, 0.24, 0.36, 0.58, 0.70, 0.86):
        t.rect(u, 0.87, u + 0.07, 0.882, mix(shallow, (236, 244, 240), 0.40))


'''
    NEW_DECK = '''def paint_dock_deck(t, col, rng):
    # GROUND-PASS-8: clean tile: 3 flat value bands, crisp plank seams, nails, flat moss.
    light = mix(col, (242, 212, 170), 0.42)
    dark = mix(col, WOOD, 0.66)
    deep = mix(WOOD_D, (16, 10, 8), 0.48)
    moss = MOSS
    moss_l = mix(MOSS, (176, 196, 110), 0.42)
    moss_d = mix(MOSS, (26, 38, 18), 0.50)
    # 3 flat value bands across the deck
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.30))
    t.rect(0.0, 0.30, 1.0, 0.64, col)
    t.rect(0.0, 0.64, 1.0, 1.0, mix(col, dark, 0.42))
    nb = 16
    for r in range(nb):
        v0 = r / float(nb)
        v1 = (r + 1) / float(nb)
        h = v1 - v0
        rt = mix(col, light if r % 2 == 0 else dark, 0.16)
        t.rect(0.06, v0, 0.94, v1, rt)
        t.rect(0.06, v0, 0.94, v0 + h * 0.30, mix(rt, light, 0.36))
        t.rect(0.06, v1 - h * 0.22, 0.94, v1, mix(rt, dark, 0.40))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
        t.line([(0.06, v0 + 0.006), (0.94, v0 + 0.006)], mix(rt, light, 0.46), 0.9)
        nail(t, 0.07, (v0 + v1) * 0.5, deep, mix(SLATE, (232, 238, 244), 0.42), 0.012, 0.010)
        nail(t, 0.93, (v0 + v1) * 0.5, deep, mix(SLATE, (232, 238, 244), 0.42), 0.012, 0.010)
        if r == 5:
            t.line([(0.28, v0 + h * 0.20), (0.40, v0 + h * 0.55), (0.36, v1 - h * 0.10)], deep, 1.5)
        if r == 11:
            t.rect(0.84, v0 + h * 0.08, 0.94, v1 - h * 0.08, mix(rt, deep, 0.55))
            t.line([(0.84, v0 + h * 0.08), (0.84, v1 - h * 0.08)], deep, 1.5)
    # edge beams along both sides, crisp
    t.rect(0.0, 0.0, 0.06, 1.0, mix(dark, deep, 0.30))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 0.06, 0.35, mix(dark, light, 0.14))
    t.line([(0.06, 0.0), (0.06, 1.0)], deep, 1.8)
    t.line([(0.94, 0.0), (0.94, 1.0)], deep, 1.8)
    # flat moss strips at the lake end (v<0.08) and the bank end (v>0.92)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(moss_d, dark, 0.30))
    t.rect(0.0, 0.92, 1.0, 0.938, moss)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(moss_d, dark, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.018, moss)
    for u in (0.16, 0.42, 0.68, 0.90):
        t.rect(u, 0.94, u + 0.05, 0.958, moss_l)
        t.rect(u + 0.06, 0.02, u + 0.10, 0.036, mix(moss, moss_l, 0.5))


'''
    s = t.index("def paint_ground(")
    e = t.index("def paint_water(", s)
    t = t[:s] + NEW_GROUND + t[e:]
    s = t.index("def paint_water(")
    e = t.index("def _rock(", s)
    t = t[:s] + NEW_WATER + t[e:]
    s = t.index("def paint_dock_deck(")
    e = t.index("def _post(", s)
    t = t[:s] + NEW_DECK + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "GROUND-PASS-8-lake-the-shallows" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Ground_Bank | earth and grass bank slab | 18 × 0.3 × 8 | 0, 0.15, 3 | #6A5040 + #6E7048 + #8C8F63 | 420 | hull |",
         "| Ground_Bank | earth and grass bank slab, shoreline curb, dock approach pad, campfire pad | 18 × 0.3 × 8 | 0, 0.15, 3 | #6A5040 + #6E7048 + #8C8F63 | 456 | hull |"),
        ("| Water_Slab | shallow lake surface slab, matte painted | 18 × 0.2 × 6 | 0, 0.1, -4 | #4F7C82 + #3B4A5A ripples + #6A5040 shallows | 320 | hull |",
         "| Water_Slab | shallow lake surface slab, front lip, shore strip, dock apron | 18 × 0.2 × 6 | 0, 0.1, -4 | #4F7C82 + #3B4A5A ripples + #6A5040 shallows | 356 | hull |"),
        ("| Dock_Deck | timber plank dock deck | 2.6 × 0.18 × 6 | -2, 0.62, -4 | #907060 + #6A5040 + #5A7830 moss | 260 | hull |",
         "| Dock_Deck | timber plank dock deck, raised rim boards | 2.6 × 0.18 × 6 | -2, 0.62, -4 | #907060 + #6A5040 + #5A7830 moss | 284 | hull |"),
        ("- [ ] Budget: paint tris 5146 / cap 6000; ink tris 5146; total 10292 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 5242 / cap 6000; ink tris 5242; total 10484 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-8-lake-the-shallows -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "GROUND-PASS-8-lake-the-shallows" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 5,146 tris (spec table 4,651; cap 6,000), ink 5,146 tris, total 10,292 (cap 20,000)"
    new_n = "paint 5,242 tris (spec table 4,651; cap 6,000), ink 5,242 tris, total 10,484 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish GROUND and pad (GROUND-PASS-8-lake-the-shallows):** Ground_Bank trimmed 20 mm top/bottom with shoreline curb + dock approach pad + campfire pad (456 tris), Water_Slab trimmed 10 mm top/bottom with front lip + shore strip + dock apron (356 tris), Dock_Deck trimmed with raised left/right rim boards (284 tris); bank, water and dock deck tiles repainted clean (3 flat value bands, crisp seams/edges/ripples, nails; no hatch/blob/wear); tri counts updated to 5,242 paint / 5,242 ink / 10,484 total.\n\n")
    marker_line = "<!-- fixpass1-lake-the-shallows-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "ground-pass-8-lake-the-shallows-coord" not in t:
    line = ("- lake-the-shallows region polish GROUND: Ground_Bank curb/pads (456 tris), Water_Slab lip/apron "
            "(356 tris), Dock_Deck rim boards (284 tris), clean bank/water/deck tiles, tri asserts/spec/README "
            "updated to 5242 paint / 5242 ink / 10484 total (branch model/lake-the-shallows, writer-C). "
            "<!-- ground-pass-8-lake-the-shallows-coord -->\n")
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
