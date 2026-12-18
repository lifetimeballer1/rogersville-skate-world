"""ROOF region pass for lake-the-shallows (branch model/lake-the-shallows).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/lake-the-shallows/apply5_roof.py

ROOF only:
- Tent_Green / Tent_Rust: ridge cap box along the ridge, raised hem lip boxes
  along both eave edges (inside the part AABB): +36 tris each
  (Tent_Green 420 -> 456, Tent_Rust 360 -> 396).
- Tarp_Canopy: base prism trimmed 20 mm per side in y/z, raised front and
  back fascia lip boxes plus a centre ridge batten reaching the AABB:
  +36 tris (200 -> 236).
- Clean roof tiles for the tents and the tarp: 3 flat value bands, crisp
  canvas seam lines, ridge line, grommets/pegs, crisp patches; no hatch
  strokes, blobs, wear smears, soft folds, grain or cracks.
- Adds SHRINK / EXTRAS in layout.py, build_geom + precheck_layout support;
  updates every tri assert, spec rows and README counts (4774 paint/ink).
Idempotent.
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
MARKER = "# ROOF-PASS-5-lake-the-shallows"
OLD_TOTAL = 4666
NEW_TOTAL = 4774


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
        ('    ("Tent_Green", "Paint", (3.2, 2.2, 3.0), (-4.8, 1.4, 2.2), "#6E7048", 420, "prism",\n',
         '    ("Tent_Green", "Paint", (3.2, 2.2, 3.0), (-4.8, 1.4, 2.2), "#6E7048", 456, "prism",\n'),
        ('    ("Tent_Rust", "Paint", (2.8, 1.9, 2.6), (-1.2, 1.25, 2.6), "#A6512A", 360, "prism",\n',
         '    ("Tent_Rust", "Paint", (2.8, 1.9, 2.6), (-1.2, 1.25, 2.6), "#A6512A", 396, "prism",\n'),
        ('    ("Tarp_Canopy", "Paint", (3.0, 0.12, 2.2), (4.2, 2.04, 3.6), "#B59E78", 200, "prism",\n',
         '    ("Tarp_Canopy", "Paint", (3.0, 0.12, 2.2), (4.2, 2.04, 3.6), "#B59E78", 236, "prism",\n'),
        ("Net +15 -> paint 4666 tris (spec 4651, cap 6000); ink 4666; total 9332 (cap 20000).\n",
         "Net +15 -> paint 4666 tris (spec 4651, cap 6000); ink 4666; total 9332 (cap 20000).\n"
         "Region polish ROOF pass: +36 ridge/hem boxes on each tent + 36 lip/batten boxes\n"
         "on Tarp_Canopy -> paint 4774 tris; ink 4774; total 9548.\n"),
        ("    # ---------------- Shallows_Paint (42 parts, 4666 tris; all hull) ----------------\n",
         "    # ---------------- Shallows_Paint (42 parts, 4774 tris; all hull) ----------------\n"),
        ("    assert len(PARTS) == 42 and tot == 4666 and len(HULL_PARTS) == 42 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 42 and tot == 4774 and len(HULL_PARTS) == 42 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 4666\n",
         "    assert HULL_TRIS == 4774\n"),
        ("TILE_PX = {\n",
         "# region-polish extras (ROOF-PASS-5-lake-the-shallows): raised boxes inside each part AABB.\n"
         "# SHRINK trims the base prism symmetrically so raised trim can reach the AABB edge.\n"
         "SHRINK = {\"Tarp_Canopy\": (0.0, 0.04, 0.04)}\n"
         "EXTRAS = {\n"
         '    "Tent_Green": [\n'
         "        (-5.04, -4.56, 2.44, 2.50, 0.70, 3.70),   # ridge cap\n"
         "        (-6.40, -6.24, 0.30, 0.44, 0.70, 3.70),   # left hem lip\n"
         "        (-3.36, -3.20, 0.30, 0.44, 0.70, 3.70),   # right hem lip\n"
         "    ],\n"
         '    "Tent_Rust": [\n'
         "        (-1.40, -1.00, 2.14, 2.20, 1.30, 3.90),   # ridge cap\n"
         "        (-2.60, -2.44, 0.30, 0.44, 1.30, 3.90),   # left hem lip\n"
         "        (0.04, 0.20, 0.30, 0.44, 1.30, 3.90),     # right hem lip\n"
         "    ],\n"
         '    "Tarp_Canopy": [\n'
         "        (2.70, 5.70, 1.98, 2.04, 2.50, 2.62),     # front fascia lip\n"
         "        (2.70, 5.70, 1.98, 2.04, 4.58, 4.70),     # back fascia lip\n"
         "        (2.70, 5.70, 2.04, 2.10, 3.50, 3.70),     # ridge batten\n"
         "    ],\n"
         "}\n"
         "\n"
         "TILE_PX = {\n"),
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
    old_geom = '''def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        return L.gen_prism(prm, pos, size)
    raise RuntimeError("unknown kind " + kind)
'''
    new_geom = '''def _extra_box(b):
    # ROOF-PASS-5-lake-the-shallows: axis-z box in spec coords (x0,x1,y0,y1,z0,z1)
    x0, x1, y0, y1, z0, z1 = b
    bp = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(z0, 0.0), (z1, 0.0)])
    return L.gen_prism(bp, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                       (x1 - x0, y1 - y0, z1 - z0))


def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        sh = L.SHRINK.get(name)
        if sh:
            size = (size[0] - sh[0], size[1] - sh[1], size[2] - sh[2])
        vs, fs = L.gen_prism(prm, pos, size)
        for b in L.EXTRAS.get(name, ()):
            bv, bf = _extra_box(b)
            off = len(vs)
            vs = list(vs) + list(bv)
            fs = list(fs) + [tuple(off + i for i in face) for face in bf]
        return vs, fs
    raise RuntimeError("unknown kind " + kind)
'''
    t = replace_once(t, old_geom, new_geom)
    t = replace_once(t, "# 42 parts (42 hull, 0 detail), 4666 paint + 4666 ink tris, 2 draws,\n",
                     "# 42 parts (42 hull, 0 detail), 4774 paint + 4774 ink tris, 2 draws,\n")
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- precheck_layout.py
t = read(PRECHECK)
if MARKER in t:
    print("skip (already fixed):", PRECHECK)
else:
    old_head = '''bad = 0
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = L.gen_prism(prm, pos, size)
'''
    new_head = '''def build_geom(name, size, pos, prm):
    sh = getattr(L, "SHRINK", {}).get(name)
    if sh:
        size = (size[0] - sh[0], size[1] - sh[1], size[2] - sh[2])
    vs, fs = L.gen_prism(prm, pos, size)
    vs = list(vs); fs = list(fs)
    for b in getattr(L, "EXTRAS", {}).get(name, ()):
        bp = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(b[4], 0.0), (b[5], 0.0)])
        bpos = ((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, (b[4] + b[5]) * 0.5)
        bsz = (b[1] - b[0], b[3] - b[2], b[5] - b[4])
        bv, bf = L.gen_prism(bp, bpos, bsz)
        off = len(vs); vs.extend(bv)
        fs.extend([tuple(off + i for i in face) for face in bf])
    return vs, fs


bad = 0
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = build_geom(name, size, pos, prm)
'''
    t = replace_once(t, old_head, new_head)
    old_b = ('allx = [x[0] for p in L.PARTS for x in L.gen_prism(p[7], p[3], p[2])[0]]\n'
             'ally = [x[1] for p in L.PARTS for x in L.gen_prism(p[7], p[3], p[2])[0]]\n'
             'allz = [x[2] for p in L.PARTS for x in L.gen_prism(p[7], p[3], p[2])[0]]\n')
    new_b = ('allx = [x[0] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]\n'
             'ally = [x[1] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]\n'
             'allz = [x[2] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]\n')
    t = replace_once(t, old_b, new_b)
    t = MARKER + "\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# --------------------------------------------------------------- paint_atlas.py
t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    NEW_TENT = '''def _tent(t, col, rng, darkc, lightc, mid_light):
    # ROOF-PASS-5: 3 flat value bands, crisp canvas seams, ridge line, tie pegs.
    light = mix(col, lightc, 0.72)
    mid = mix(col, (150, 140, 110), 0.16)
    dark = mix(col, darkc, 0.68)
    deep = mix(darkc, (26, 22, 16), 0.55)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.075, mix(col, light, 0.46))
    t.rect(0.0, 0.0, 1.0, 0.022, mix(light, (250, 244, 226), 0.34))
    t.line([(0.0, 0.075), (1.0, 0.075)], deep, 1.8)
    for k in range(1, 12):
        u = k / 12.0
        t.rect(u - 0.010, 0.024, u + 0.010, 0.056, deep)
        t.rect(u - 0.005, 0.030, u + 0.005, 0.050, mix(light, (255, 250, 236), 0.30))
    for u in (0.2, 0.4, 0.6, 0.8):
        t.line([(u, 0.075), (u, 0.965)], deep, 1.6)
        t.line([(u + 0.010, 0.075), (u + 0.010, 0.965)], mix(col, light, 0.34), 1.0)
    t.poly([(0.40, 0.30), (0.60, 0.30), (0.615, 0.95), (0.385, 0.95)], mix(dark, deep, 0.55))
    t.poly([(0.40, 0.30), (0.455, 0.32), (0.43, 0.95), (0.385, 0.95)], mix(col, light, 0.36))
    t.poly([(0.60, 0.30), (0.545, 0.32), (0.57, 0.95), (0.615, 0.95)], mix(col, dark, 0.24))
    t.line([(0.40, 0.30), (0.60, 0.30)], deep, 1.9)
    t.line([(0.40, 0.30), (0.385, 0.95)], deep, 1.7)
    t.line([(0.60, 0.30), (0.615, 0.95)], deep, 1.7)
    t.line([(0.50, 0.32), (0.50, 0.94)], deep, 1.3)
    for vv in (0.42, 0.60, 0.78):
        t.rect(0.486, vv - 0.014, 0.514, vv + 0.014, deep)
        t.rect(0.493, vv - 0.007, 0.507, vv + 0.007, mix(WOOD_L, (240, 220, 186), 0.4))
    for (a, b) in (((0.40, 0.34), (0.20, 0.52)), ((0.60, 0.34), (0.80, 0.52)),
                   ((0.12, 0.40), (0.02, 0.93)), ((0.88, 0.40), (0.98, 0.93))):
        t.line([a, b], mix(TARP, col, 0.40), 2.0)
        t.line([a, b], mix(TARP, (238, 228, 204), 0.34), 0.9)
        t.rect(b[0] - 0.018, b[1] - 0.018, b[0] + 0.018, b[1] + 0.018, deep)
    for (cu, cv, s) in ((0.17, 0.30, 0.050), (0.76, 0.24, 0.046), (0.28, 0.70, 0.054), (0.80, 0.72, 0.048)):
        pc = mix(col, lightc if (int(cu * 100) + int(cv * 100)) % 2 == 0 else mid_light, 0.40)
        t.rect(cu - s, cv - s * 0.7, cu + s, cv + s * 0.7, pc)
        t.rect(cu - s, cv - s * 0.7, cu + s, cv - s * 0.7 + s * 0.5, mix(pc, light, 0.40))
        t.rect(cu - s, cv + s * 0.2, cu + s, cv + s * 0.7, mix(pc, dark, 0.35))
        t.line([(cu - s, cv - s * 0.7), (cu + s, cv - s * 0.7)], deep, 1.5)
        t.line([(cu - s, cv + s * 0.7), (cu + s, cv + s * 0.7)], deep, 1.5)
        t.line([(cu - s, cv - s * 0.7), (cu - s, cv + s * 0.7)], deep, 1.5)
        t.line([(cu + s, cv - s * 0.7), (cu + s, cv + s * 0.7)], deep, 1.5)
        for q in (-0.5, 0.0, 0.5):
            t.rect(cu + q * s - 0.008, cv - s * 0.7 - 0.006, cu + q * s + 0.008, cv - s * 0.7 + 0.006, deep)
            t.rect(cu + q * s - 0.008, cv + s * 0.7 - 0.006, cu + q * s + 0.008, cv + s * 0.7 + 0.006, deep)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(dark, deep, 0.40))
    t.line([(0.0, 0.93), (1.0, 0.93)], deep, 1.8)


'''
    NEW_TARP = '''def paint_tarp(t, col, rng):
    # ROOF-PASS-5: 3 flat value bands, crisp panel seams, grommets, olive patch.
    light = mix(col, (244, 230, 202), 0.46)
    mid = mix(col, TARP_D, 0.18)
    dark = mix(col, TARP_D, 0.66)
    deep = mix(TARP_D, (40, 32, 22), 0.58)
    olive = TARP_OL
    olive_l = mix(TARP_OL, (176, 180, 116), 0.42)
    olive_d = mix(TARP_OL, (44, 48, 28), 0.50)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.36), 1.0)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.46))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    t.rect(0.0, 0.94, 1.0, 1.0, dark)
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.6)
    for (gu, gv) in ((0.06, 0.08), (0.50, 0.06), (0.94, 0.08), (0.06, 0.92), (0.50, 0.94), (0.94, 0.92)):
        t.rect(gu - 0.026, gv - 0.024, gu + 0.026, gv + 0.024, deep)
        t.rect(gu - 0.015, gv - 0.014, gu + 0.015, gv + 0.014, mix(SLATE, (210, 214, 218), 0.40))
        t.rect(gu - 0.006, gv - 0.006, gu + 0.006, gv + 0.006, deep)
    t.poly([(0.62, 0.64), (0.90, 0.60), (0.94, 0.70), (0.94, 0.94), (0.70, 0.94), (0.60, 0.82)], olive)
    t.poly([(0.62, 0.64), (0.90, 0.60), (0.92, 0.66), (0.64, 0.70)], olive_l)
    t.poly([(0.66, 0.78), (0.94, 0.74), (0.94, 0.94), (0.72, 0.94)], olive_d)
    t.line([(0.62, 0.64), (0.90, 0.60), (0.94, 0.70), (0.94, 0.94), (0.70, 0.94), (0.60, 0.82),
            (0.62, 0.64)], deep, 1.9)
    for q in range(5):
        t.rect(0.64 + q * 0.065, 0.64 - q * 0.006, 0.66 + q * 0.065, 0.70 - q * 0.006, deep)
    t.rect(0.14, 0.20, 0.32, 0.34, mix(col, light, 0.42))
    t.rect(0.14, 0.20, 0.32, 0.24, mix(col, light, 0.58))
    t.line([(0.14, 0.20), (0.32, 0.20), (0.32, 0.34), (0.14, 0.34), (0.14, 0.20)], deep, 1.5)


'''
    s = t.index("def _tent(")
    e = t.index("def paint_tent_green(", s)
    t = t[:s] + NEW_TENT + t[e:]
    s = t.index("def paint_tarp(")
    e = t.index("def paint_fire_ring(", s)
    t = t[:s] + NEW_TARP + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "ROOF-PASS-5-lake-the-shallows" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Tent_Green | olive canvas ridge tent | 3.2 × 2.2 × 3 | -4.8, 1.4, 2.2 | #6E7048 + #4E5434 + #8C8F63 | 420 | hull |",
         "| Tent_Green | olive canvas ridge tent, ridge cap, hem lips | 3.2 × 2.2 × 3 | -4.8, 1.4, 2.2 | #6E7048 + #4E5434 + #8C8F63 | 456 | hull |"),
        ("| Tent_Rust | rust canvas ridge tent | 2.8 × 1.9 × 2.6 | -1.2, 1.25, 2.6 | #A6512A + #6E3320 + #C97A3F | 360 | hull |",
         "| Tent_Rust | rust canvas ridge tent, ridge cap, hem lips | 2.8 × 1.9 × 2.6 | -1.2, 1.25, 2.6 | #A6512A + #6E3320 + #C97A3F | 396 | hull |"),
        ("| Tarp_Canopy | canvas tarp lean-to roof | 3 × 0.12 × 2.2 | 4.2, 2.04, 3.6 | #B59E78 + #7C6A4E + #6E7048 | 200 | hull |",
         "| Tarp_Canopy | canvas tarp lean-to roof, fascia lips, ridge batten | 3 × 0.12 × 2.2 | 4.2, 2.04, 3.6 | #B59E78 + #7C6A4E + #6E7048 | 236 | hull |"),
        ("- [ ] Budget: paint tris 4651 / cap 6000; ink tris 4651; total 9302 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 4774 / cap 6000; ink tris 4774; total 9548 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-5-lake-the-shallows -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "ROOF-PASS-5-lake-the-shallows" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 4,666 tris (spec table 4,651; cap 6,000), ink 4,666 tris, total 9,332 (cap 20,000)"
    new_n = "paint 4,774 tris (spec table 4,651; cap 6,000), ink 4,774 tris, total 9,548 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish ROOF (ROOF-PASS-5-lake-the-shallows):** Tent_Green/Tent_Rust ridge cap + eave hem lips (456 / 396 tris), Tarp_Canopy trimmed 20 mm with front/back fascia lips + ridge batten (236 tris); tent and tarp tiles repainted clean (3 flat value bands, crisp seams, ridge line, grommets/pegs, crisp patches; no hatch/blob/wear); tri counts updated to 4,774 paint / 4,774 ink / 9,548 total.\n\n")
    marker_line = "<!-- fixpass1-lake-the-shallows-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "roof-pass-5-lake-the-shallows-coord" not in t:
    line = ("- lake-the-shallows region polish ROOF: tent ridge caps + hem lips (456 / 396 tris), "
            "Tarp_Canopy fascia lips + ridge batten (236 tris), clean 3-band tent/tarp tiles, "
            "tri asserts/spec/README updated to 4774 paint / 4774 ink / 9548 total "
            "(branch model/lake-the-shallows, writer-C). <!-- roof-pass-5-lake-the-shallows-coord -->\n")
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
