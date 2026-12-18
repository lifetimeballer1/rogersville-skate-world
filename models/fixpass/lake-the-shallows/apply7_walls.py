"""WALLS AND TRIM region pass for lake-the-shallows (branch model/lake-the-shallows).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/lake-the-shallows/apply7_walls.py

WALLS AND TRIM only (posts and rails):
- Tarp_Post_1..4: base prism trimmed 20 mm per side in x/z, raised cap block
  (y 1.94..2.02) and base cleat (y 0.30..0.38) reaching the AABB; +2 boxes =
  +24 tris each (40 -> 64).
- Fence_Post_1..3: base prism trimmed 20 mm per side in x/z, raised cap block
  (y 1.30..1.40) and base cleat (y 0.30..0.40); +24 tris each (44 -> 68).
- Fence_Rail_Top/Low: base prism trimmed 20 mm in y/z, two raised end collars
  (x 0.30..0.44 and 6.36..6.50, full y/z); +24 tris each (60 -> 84).
- Clean tiles for the posts and fence rails: 3 flat value bands, crisp seam
  lines, small fastener marks; no hatch strokes, blobs or wear smears.
- Tri counts updated everywhere to 5146 paint / 5146 ink / 10292 total.
Idempotent. New file, never edits apply6_doors.py.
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
MARKER = "# WALLS-PASS-7-lake-the-shallows"
OLD_TOTAL = 4930
NEW_TOTAL = 5146


def post_boxes(cx, cz, ytop, hw, cap_h, cleat_h):
    return [
        (round(cx - hw, 3), round(cx + hw, 3), round(ytop - cap_h, 3), ytop,
         round(cz - hw, 3), round(cz + hw, 3)),
        (round(cx - hw, 3), round(cx + hw, 3), 0.30, round(0.30 + cleat_h, 3),
         round(cz - hw, 3), round(cz + hw, 3)),
    ]


def rail_boxes(y0, y1, z0, z1):
    return [
        (0.30, 0.44, y0, y1, z0, z1),
        (6.36, 6.50, y0, y1, z0, z1),
    ]


def boxes_src(name, boxes):
    out = ['    "%s": [\n' % name]
    for b in boxes:
        out.append("        (%.4f, %.4f, %.4f, %.4f, %.4f, %.4f),\n" % b)
    out.append("    ],\n")
    return "".join(out)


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
        ('    ("Tarp_Post_1", "Paint", (0.14, 1.72, 0.14), (2.85, 1.16, 2.6), "#6A5040", 40, "prism",\n',
         '    ("Tarp_Post_1", "Paint", (0.14, 1.72, 0.14), (2.85, 1.16, 2.6), "#6A5040", 64, "prism",\n'),
        ('    ("Tarp_Post_2", "Paint", (0.14, 1.72, 0.14), (5.55, 1.16, 2.6), "#6A5040", 40, "prism",\n',
         '    ("Tarp_Post_2", "Paint", (0.14, 1.72, 0.14), (5.55, 1.16, 2.6), "#6A5040", 64, "prism",\n'),
        ('    ("Tarp_Post_3", "Paint", (0.14, 1.72, 0.14), (2.85, 1.16, 4.6), "#6A5040", 40, "prism",\n',
         '    ("Tarp_Post_3", "Paint", (0.14, 1.72, 0.14), (2.85, 1.16, 4.6), "#6A5040", 64, "prism",\n'),
        ('    ("Tarp_Post_4", "Paint", (0.14, 1.72, 0.14), (5.55, 1.16, 4.6), "#6A5040", 40, "prism",\n',
         '    ("Tarp_Post_4", "Paint", (0.14, 1.72, 0.14), (5.55, 1.16, 4.6), "#6A5040", 64, "prism",\n'),
        ('    ("Fence_Post_1", "Paint", (0.16, 1.1, 0.16), (0.6, 0.85, 6.6), "#6A5040", 44, "prism",\n',
         '    ("Fence_Post_1", "Paint", (0.16, 1.1, 0.16), (0.6, 0.85, 6.6), "#6A5040", 68, "prism",\n'),
        ('    ("Fence_Post_2", "Paint", (0.16, 1.1, 0.16), (3.4, 0.85, 6.6), "#6A5040", 44, "prism",\n',
         '    ("Fence_Post_2", "Paint", (0.16, 1.1, 0.16), (3.4, 0.85, 6.6), "#6A5040", 68, "prism",\n'),
        ('    ("Fence_Post_3", "Paint", (0.16, 1.1, 0.16), (6.2, 0.85, 6.6), "#6A5040", 44, "prism",\n',
         '    ("Fence_Post_3", "Paint", (0.16, 1.1, 0.16), (6.2, 0.85, 6.6), "#6A5040", 68, "prism",\n'),
        ('    ("Fence_Rail_Top", "Paint", (6.2, 0.16, 0.16), (3.4, 1.05, 6.6), "#907060", 60, "prism",\n',
         '    ("Fence_Rail_Top", "Paint", (6.2, 0.16, 0.16), (3.4, 1.05, 6.6), "#907060", 84, "prism",\n'),
        ('    ("Fence_Rail_Low", "Paint", (6.2, 0.16, 0.16), (3.4, 0.8, 6.6), "#907060", 60, "prism",\n',
         '    ("Fence_Rail_Low", "Paint", (6.2, 0.16, 0.16), (3.4, 0.8, 6.6), "#907060", 84, "prism",\n'),
        ("Region polish DOORS pass: 4 casing boxes on each tent + 5 rim/latch boxes on\n"
         "Supply_Crate -> paint 4930 tris; ink 4930; total 9860.\n",
         "Region polish DOORS pass: 4 casing boxes on each tent + 5 rim/latch boxes on\n"
         "Supply_Crate -> paint 4930 tris; ink 4930; total 9860.\n"
         "Region polish WALLS pass: 2 cap/cleat boxes on each of 7 posts + 2 end collar\n"
         "boxes on each fence rail -> paint 5146 tris; ink 5146; total 10292.\n"),
        ("    # ---------------- Shallows_Paint (42 parts, 4930 tris; all hull) ----------------\n",
         "    # ---------------- Shallows_Paint (42 parts, 5146 tris; all hull) ----------------\n"),
        ("    assert len(PARTS) == 42 and tot == 4930 and len(HULL_PARTS) == 42 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 42 and tot == 5146 and len(HULL_PARTS) == 42 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 4930\n",
         "    assert HULL_TRIS == 5146\n"),
        ('SHRINK = {"Tarp_Canopy": (0.0, 0.04, 0.04), "Supply_Crate": (0.06, 0.0, 0.06)}\n',
         'SHRINK = {"Tarp_Canopy": (0.0, 0.04, 0.04), "Supply_Crate": (0.06, 0.0, 0.06),\n'
         '          "Tarp_Post_1": (0.02, 0.0, 0.02), "Tarp_Post_2": (0.02, 0.0, 0.02),\n'
         '          "Tarp_Post_3": (0.02, 0.0, 0.02), "Tarp_Post_4": (0.02, 0.0, 0.02),\n'
         '          "Fence_Post_1": (0.02, 0.0, 0.02), "Fence_Post_2": (0.02, 0.0, 0.02),\n'
         '          "Fence_Post_3": (0.02, 0.0, 0.02),\n'
         '          "Fence_Rail_Top": (0.0, 0.02, 0.02), "Fence_Rail_Low": (0.0, 0.02, 0.02)}\n'),
    ]
    for old, new in pairs:
        t = replace_once(t, old, new)
    ex = ""
    ex += boxes_src("Tarp_Post_1", post_boxes(2.85, 2.6, 2.02, 0.07, 0.08, 0.08))
    ex += boxes_src("Tarp_Post_2", post_boxes(5.55, 2.6, 2.02, 0.07, 0.08, 0.08))
    ex += boxes_src("Tarp_Post_3", post_boxes(2.85, 4.6, 2.02, 0.07, 0.08, 0.08))
    ex += boxes_src("Tarp_Post_4", post_boxes(5.55, 4.6, 2.02, 0.07, 0.08, 0.08))
    ex += boxes_src("Fence_Post_1", post_boxes(0.6, 6.6, 1.40, 0.08, 0.10, 0.10))
    ex += boxes_src("Fence_Post_2", post_boxes(3.4, 6.6, 1.40, 0.08, 0.10, 0.10))
    ex += boxes_src("Fence_Post_3", post_boxes(6.2, 6.6, 1.40, 0.08, 0.10, 0.10))
    ex += boxes_src("Fence_Rail_Top", rail_boxes(0.97, 1.13, 6.52, 6.68))
    ex += boxes_src("Fence_Rail_Low", rail_boxes(0.72, 0.88, 6.52, 6.68))
    t = replace_once(
        t,
        "        (-3.02, -2.78, 0.78, 0.92, 4.50, 4.56),   # front latch\n    ],\n}\n",
        "        (-3.02, -2.78, 0.78, 0.92, 4.50, 4.56),   # front latch\n    ],\n" + ex + "}\n")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# --------------------------------------------------------------- build script
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    t = replace_once(t, "# 42 parts (42 hull, 0 detail), 4930 paint + 4930 ink tris, 2 draws,\n",
                     "# 42 parts (42 hull, 0 detail), 5146 paint + 5146 ink tris, 2 draws,\n")
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- paint_atlas.py
t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    NEW_POST = '''def _post(t, col, rng, waterline=False, gauge=False):
    # WALLS-PASS-7: clean tile: 3 flat value bands, crisp grain seams, nails.
    light = mix(col, (224, 186, 146), 0.46)
    dark = mix(col, WOOD_D, 0.64)
    deep = mix(WOOD_D, (10, 8, 6), 0.44)
    # 3 flat value bands across the post face
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.42))
    t.rect(0.0, 0.30, 1.0, 0.64, col)
    t.rect(0.0, 0.64, 1.0, 1.0, mix(col, dark, 0.50))
    # crisp vertical grain seams (straight, 3 per side)
    for u in (0.20, 0.44, 0.68):
        t.line([(u, 0.08), (u, 0.97)], mix(col, dark, 0.55), 1.3)
        t.line([(u + 0.016, 0.10), (u + 0.016, 0.95)], mix(col, light, 0.34), 0.9)
    # lit left edge, shaded right edge and top cut
    t.rect(0.0, 0.0, 0.10, 1.0, mix(col, light, 0.34))
    t.rect(0.90, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.10, 0.0), (0.10, 1.0)], deep, 1.3)
    t.line([(0.90, 0.0), (0.90, 1.0)], deep, 1.3)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.36))
    t.rect(0.0, 0.0, 1.0, 0.022, mix(light, (255, 244, 224), 0.30))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.5)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.30))
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.5)
    if gauge:
        for vv in (0.115, 0.155, 0.195):
            t.rect(0.0, vv, 1.0, vv + 0.028, mix(TARP, col, 0.30))
            t.rect(0.0, vv, 1.0, vv + 0.010, mix(TARP, (240, 232, 210), 0.45))
            t.line([(0.0, vv + 0.028), (1.0, vv + 0.028)], deep, 1.3)
    if waterline:
        # dark wet band below y=0.2 (v > 0.80) with a crisp scum line
        t.rect(0.0, 0.80, 1.0, 1.0, mix(dark, deep, 0.30))
        t.rect(0.0, 0.80, 1.0, 0.825, mix(MOSS, dark, 0.42))
        t.rect(0.0, 0.92, 1.0, 1.0, deep)
        t.line([(0.0, 0.80), (1.0, 0.80)], deep, 1.5)
    # fastener marks: two nails near the top, two near the bottom
    for (nu, nv) in ((0.06, 0.16), (0.94, 0.16), (0.06, 0.84), (0.94, 0.84)):
        t.ell(nu, nv, 0.026, 0.020, deep)
        t.ell(nu - 0.008, nv - 0.006, 0.011, 0.008, mix(SLATE, (232, 238, 244), 0.42))


'''
    NEW_RAIL = '''def paint_fence_rail(t, col, rng):
    # WALLS-PASS-7: clean tile: 3 flat value bands, crisp joint seams, nails.
    light = mix(col, (244, 216, 176), 0.46)
    light_l = mix(col, (250, 232, 204), 0.42)
    dark = mix(col, WOOD, 0.66)
    deep = mix(WOOD_D, (16, 10, 8), 0.46)
    # 3 flat value bands across the rail face
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.42))
    t.rect(0.0, 0.30, 1.0, 0.64, col)
    t.rect(0.0, 0.64, 1.0, 1.0, mix(col, dark, 0.52))
    # crisp horizontal grain seams
    for v in (0.24, 0.44, 0.62, 0.80):
        t.line([(0.0, v), (1.0, v)], mix(col, dark, 0.55), 1.2)
        t.line([(0.0, v + 0.016), (1.0, v + 0.016)], mix(col, light, 0.34), 0.9)
    # top lit strip and shadowed underside
    t.rect(0.0, 0.0, 1.0, 0.20, mix(col, light, 0.38))
    t.rect(0.0, 0.0, 1.0, 0.07, light_l)
    t.line([(0.0, 0.20), (1.0, 0.20)], deep, 1.4)
    t.rect(0.0, 0.78, 1.0, 1.0, mix(dark, deep, 0.34))
    t.line([(0.0, 0.78), (1.0, 0.78)], deep, 1.5)
    # post joints at u 0.048, 0.5, 0.952 with nails
    for u in (0.048, 0.50, 0.952):
        t.rect(max(0.0, u - 0.045), 0.0, min(1.0, u + 0.045), 1.0, mix(col, dark, 0.34))
        t.rect(max(0.0, u - 0.045), 0.0, max(0.0, u - 0.020), 1.0, mix(col, dark, 0.48))
        t.line([(u + 0.045, 0.0), (u + 0.045, 1.0)], deep, 1.5)
        t.line([(u - 0.045, 0.0), (u - 0.045, 1.0)], deep, 1.5)
        nail(t, u, 0.34, deep, mix(SLATE, (232, 238, 244), 0.42), 0.008, 0.016)
        nail(t, u, 0.62, deep, mix(SLATE, (232, 238, 244), 0.42), 0.008, 0.016)
    # crisp split line and one knot ring
    t.line([(0.20, 0.42), (0.26, 0.48), (0.25, 0.58), (0.32, 0.64)], deep, 1.6)
    t.line([(0.70, 0.36), (0.74, 0.44), (0.71, 0.52)], deep, 1.5)
    t.ring(0.64, 0.44, 0.020, 0.035, deep, 1.4, 12)
    t.ring(0.64, 0.44, 0.011, 0.020, mix(dark, col, 0.40), 1.0, 10)
    # weathered grey ends
    t.rect(0.0, 0.0, 0.035, 1.0, mix(STONE, col, 0.40))
    t.rect(0.965, 0.0, 1.0, 1.0, mix(STONE, col, 0.40))
    t.line([(0.035, 0.0), (0.035, 1.0)], deep, 1.5)
    t.line([(0.965, 0.0), (0.965, 1.0)], deep, 1.5)


'''
    s = t.index("def _post(")
    e = t.index("def paint_dock_post(", s)
    t = t[:s] + NEW_POST + t[e:]
    s = t.index("def paint_fence_rail(")
    e = t.index("def _lily(", s)
    t = t[:s] + NEW_RAIL + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "WALLS-PASS-7-lake-the-shallows" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Tarp_Post_1 | lean-to timber post | 0.14 × 1.72 × 0.14 | 2.85, 1.16, 2.6 | #6A5040 | 40 | hull |",
         "| Tarp_Post_1 | lean-to timber post, cap block, base cleat | 0.14 × 1.72 × 0.14 | 2.85, 1.16, 2.6 | #6A5040 | 64 | hull |"),
        ("| Tarp_Post_2 | lean-to timber post | 0.14 × 1.72 × 0.14 | 5.55, 1.16, 2.6 | #6A5040 | 40 | hull |",
         "| Tarp_Post_2 | lean-to timber post, cap block, base cleat | 0.14 × 1.72 × 0.14 | 5.55, 1.16, 2.6 | #6A5040 | 64 | hull |"),
        ("| Tarp_Post_3 | lean-to timber post | 0.14 × 1.72 × 0.14 | 2.85, 1.16, 4.6 | #6A5040 | 40 | hull |",
         "| Tarp_Post_3 | lean-to timber post, cap block, base cleat | 0.14 × 1.72 × 0.14 | 2.85, 1.16, 4.6 | #6A5040 | 64 | hull |"),
        ("| Tarp_Post_4 | lean-to timber post | 0.14 × 1.72 × 0.14 | 5.55, 1.16, 4.6 | #6A5040 | 40 | hull |",
         "| Tarp_Post_4 | lean-to timber post, cap block, base cleat | 0.14 × 1.72 × 0.14 | 5.55, 1.16, 4.6 | #6A5040 | 64 | hull |"),
        ("| Fence_Post_1 | split-rail fence post | 0.16 × 1.1 × 0.16 | 0.6, 0.85, 6.6 | #6A5040 | 44 | hull |",
         "| Fence_Post_1 | split-rail fence post, cap block, base cleat | 0.16 × 1.1 × 0.16 | 0.6, 0.85, 6.6 | #6A5040 | 68 | hull |"),
        ("| Fence_Post_2 | split-rail fence post | 0.16 × 1.1 × 0.16 | 3.4, 0.85, 6.6 | #6A5040 | 44 | hull |",
         "| Fence_Post_2 | split-rail fence post, cap block, base cleat | 0.16 × 1.1 × 0.16 | 3.4, 0.85, 6.6 | #6A5040 | 68 | hull |"),
        ("| Fence_Post_3 | split-rail fence post | 0.16 × 1.1 × 0.16 | 6.2, 0.85, 6.6 | #6A5040 | 44 | hull |",
         "| Fence_Post_3 | split-rail fence post, cap block, base cleat | 0.16 × 1.1 × 0.16 | 6.2, 0.85, 6.6 | #6A5040 | 68 | hull |"),
        ("| Fence_Rail_Top | split-rail top rail | 6.2 × 0.16 × 0.16 | 3.4, 1.05, 6.6 | #907060 + #6A5040 | 60 | hull |",
         "| Fence_Rail_Top | split-rail top rail, end collars | 6.2 × 0.16 × 0.16 | 3.4, 1.05, 6.6 | #907060 + #6A5040 | 84 | hull |"),
        ("| Fence_Rail_Low | split-rail low rail | 6.2 × 0.16 × 0.16 | 3.4, 0.8, 6.6 | #907060 + #6A5040 | 60 | hull |",
         "| Fence_Rail_Low | split-rail low rail, end collars | 6.2 × 0.16 × 0.16 | 3.4, 0.8, 6.6 | #907060 + #6A5040 | 84 | hull |"),
        ("- [ ] Budget: paint tris 4930 / cap 6000; ink tris 4930; total 9860 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 5146 / cap 6000; ink tris 5146; total 10292 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-7-lake-the-shallows -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "WALLS-PASS-7-lake-the-shallows" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 4,930 tris (spec table 4,651; cap 6,000), ink 4,930 tris, total 9,860 (cap 20,000)"
    new_n = "paint 5,146 tris (spec table 4,651; cap 6,000), ink 5,146 tris, total 10,292 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish WALLS and trim (WALLS-PASS-7-lake-the-shallows):** Tarp_Post_1..4 and Fence_Post_1..3 trimmed 20 mm per side with raised cap block + base cleat (64 / 68 tris each), Fence_Rail_Top/Low trimmed 20 mm in y/z with raised end collars (84 tris each); post and fence rail tiles repainted clean (3 flat value bands, crisp seams, nails; no hatch/blob/wear); tri counts updated to 5,146 paint / 5,146 ink / 10,292 total.\n\n")
    marker_line = "<!-- fixpass1-lake-the-shallows-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "walls-pass-7-lake-the-shallows-coord" not in t:
    line = ("- lake-the-shallows region polish WALLS: post cap blocks + base cleats (64 / 68 tris), fence rail "
            "end collars (84 tris), clean post/rail tiles, tri asserts/spec/README updated to 5146 paint / "
            "5146 ink / 10292 total (branch model/lake-the-shallows, writer-C). "
            "<!-- walls-pass-7-lake-the-shallows-coord -->\n")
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
