"""WALLS AND TRIM region pass for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply7_walls_trim.py

WALLS and TRIM only:
- Perimeter scrap walls trimmed 20 mm per side in depth (z for back/front,
  x for side walls); raised corner boards, full-depth top cap rail and base
  trim rail, plus two vertical trim strips on the outer face per wall:
  Wall_Back 140 -> 212 tris; Wall_L / Wall_R 160 -> 232 each;
  Wall_Front_L / Wall_Front_R 90 -> 150 each (+336 tris total).
- Clean tiles for walls, gate posts, crossbar and tower posts: 3 flat value
  bands, crisp panel/board seam lines, trim lines, small fastener marks;
  no hatch strokes, blobs, wear smears, rust blobs, grain smears or cracks.
- Tri counts updated everywhere to 3676 paint / 3676 ink / 7352 total.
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
MARKER = "# WALLS-PASS-7-survivor-camp"
OLD_TOTAL = 3340
NEW_TOTAL = 3676

OLD_SHRINK = 'SHRINK = {"Gate_Leaf": (0.0, 0.0, 0.03), "Tower_Cabin": (0.06, 0.0, 0.06)}\n'
NEW_SHRINK = ('SHRINK = {"Gate_Leaf": (0.0, 0.0, 0.03), "Tower_Cabin": (0.06, 0.0, 0.06),\n'
              '          "Wall_Back": (0.0, 0.0, 0.04), "Wall_L": (0.04, 0.0, 0.0),\n'
              '          "Wall_R": (0.04, 0.0, 0.0), "Wall_Front_L": (0.0, 0.0, 0.04),\n'
              '          "Wall_Front_R": (0.0, 0.0, 0.04)}\n')

WALL_EXTRAS = (
    '    "Wall_Back": [\n'
    "        (-7.00, -6.90, 0.10, 1.90, 5.625, 5.975),  # corner board\n"
    "        (6.90, 7.00, 0.10, 1.90, 5.625, 5.975),    # corner board\n"
    "        (-6.90, 6.90, 1.82, 1.90, 5.625, 5.975),   # top cap rail\n"
    "        (-6.90, 6.90, 0.10, 0.20, 5.625, 5.975),   # base trim rail\n"
    "        (-2.35, -2.25, 0.20, 1.82, 5.90, 5.975),   # trim strip\n"
    "        (2.25, 2.35, 0.20, 1.82, 5.90, 5.975),     # trim strip\n"
    "    ],\n"
    '    "Wall_L": [\n'
    "        (-6.975, -6.625, 0.10, 1.90, -5.80, -5.70),  # corner board\n"
    "        (-6.975, -6.625, 0.10, 1.90, 5.70, 5.80),    # corner board\n"
    "        (-6.975, -6.625, 1.82, 1.90, -5.70, 5.70),   # top cap rail\n"
    "        (-6.975, -6.625, 0.10, 0.20, -5.70, 5.70),   # base trim rail\n"
    "        (-6.975, -6.90, 0.20, 1.82, -2.00, -1.90),   # trim strip\n"
    "        (-6.975, -6.90, 0.20, 1.82, 1.90, 2.00),     # trim strip\n"
    "    ],\n"
    '    "Wall_R": [\n'
    "        (6.625, 6.975, 0.10, 1.90, -5.80, -5.70),    # corner board\n"
    "        (6.625, 6.975, 0.10, 1.90, 5.70, 5.80),      # corner board\n"
    "        (6.625, 6.975, 1.82, 1.90, -5.70, 5.70),     # top cap rail\n"
    "        (6.625, 6.975, 0.10, 0.20, -5.70, 5.70),     # base trim rail\n"
    "        (6.90, 6.975, 0.20, 1.82, -2.00, -1.90),     # trim strip\n"
    "        (6.90, 6.975, 0.20, 1.82, 1.90, 2.00),       # trim strip\n"
    "    ],\n"
    '    "Wall_Front_L": [\n'
    "        (-6.90, -6.80, 0.10, 1.90, -5.975, -5.625),  # corner board\n"
    "        (-1.60, -1.50, 0.10, 1.90, -5.975, -5.625),  # corner board\n"
    "        (-6.80, -1.60, 1.82, 1.90, -5.975, -5.625),  # top cap rail\n"
    "        (-6.80, -1.60, 0.10, 0.20, -5.975, -5.625),  # base trim rail\n"
    "        (-4.25, -4.15, 0.20, 1.82, -5.975, -5.90),   # trim strip\n"
    "    ],\n"
    '    "Wall_Front_R": [\n'
    "        (1.50, 1.60, 0.10, 1.90, -5.975, -5.625),    # corner board\n"
    "        (6.80, 6.90, 0.10, 1.90, -5.975, -5.625),    # corner board\n"
    "        (1.60, 6.80, 1.82, 1.90, -5.975, -5.625),    # top cap rail\n"
    "        (1.60, 6.80, 0.10, 0.20, -5.975, -5.625),    # base trim rail\n"
    "        (4.15, 4.25, 0.20, 1.82, -5.975, -5.90),     # trim strip\n"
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
    t = replace_once(t, '    "Gate_Leaf": [\n', WALL_EXTRAS + '    "Gate_Leaf": [\n')
    pairs = [
        ('    ("Wall_Back", "Paint", WALL_BACK_SIZE, (0.0, 1.0, 5.8), "#7E8890", 140, "prism",\n',
         '    ("Wall_Back", "Paint", WALL_BACK_SIZE, (0.0, 1.0, 5.8), "#7E8890", 212, "prism",\n'),
        ('    ("Wall_L", "Paint", WALL_SIDE_SIZE, (-6.8, 1.0, 0.0), "#7E8890", 160, "prism",\n',
         '    ("Wall_L", "Paint", WALL_SIDE_SIZE, (-6.8, 1.0, 0.0), "#7E8890", 232, "prism",\n'),
        ('    ("Wall_R", "Paint", WALL_SIDE_SIZE, (6.8, 1.0, 0.0), "#7E8890", 160, "prism",\n',
         '    ("Wall_R", "Paint", WALL_SIDE_SIZE, (6.8, 1.0, 0.0), "#7E8890", 232, "prism",\n'),
        ('    ("Wall_Front_L", "Paint", WALL_FRONT_SIZE, (-4.2, 1.0, -5.8), "#7E8890", 90, "prism",\n',
         '    ("Wall_Front_L", "Paint", WALL_FRONT_SIZE, (-4.2, 1.0, -5.8), "#7E8890", 150, "prism",\n'),
        ('    ("Wall_Front_R", "Paint", WALL_FRONT_SIZE, (4.2, 1.0, -5.8), "#7E8890", 90, "prism",\n',
         '    ("Wall_Front_R", "Paint", WALL_FRONT_SIZE, (4.2, 1.0, -5.8), "#7E8890", 150, "prism",\n'),
        ("All 26 parts hull, 0 detail; building class ink 0.030 m; 3340 paint tris.\n",
         "All 26 parts hull, 0 detail; building class ink 0.030 m; 3676 paint tris.\n"),
        ("  Stash_Crate 90 (pent fan k=9). Total 3340 (3064 + 72 roof boxes\n"
         "  + 60 Gate_Leaf frame boxes + 144 Tower_Cabin corner/casing boxes).\n",
         "  Stash_Crate 90 (pent fan k=9). Total 3676 (3064 + 72 roof boxes\n"
         "  + 60 Gate_Leaf frame boxes + 144 Tower_Cabin corner/casing boxes\n"
         "  + 336 perimeter wall corner board / cap rail / base rail / trim strip boxes).\n"),
        ("    # --------------- SurvivorCamp_Paint (26 parts, 3340 tris; all hull) ---------------\n",
         "    # --------------- SurvivorCamp_Paint (26 parts, 3676 tris; all hull) ---------------\n"),
        ("    assert len(PARTS) == 26 and tot == 3340 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 26 and tot == 3676 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 3340\n",
         "    assert HULL_TRIS == 3676\n"),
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
        ("# 26 parts (26 hull, 0 detail), 3340 paint + 3340 ink tris, 2 draws,\n",
         "# 26 parts (26 hull, 0 detail), 3676 paint + 3676 ink tris, 2 draws,\n"),
        ("        assert src_tris == 3340, src_tris\n",
         "        assert src_tris == 3676, src_tris\n"),
        ('        root["source_tris"] = 3340\n',
         '        root["source_tris"] = 3676\n'),
        ("        assert paint_tris == 3340, paint_tris\n",
         "        assert paint_tris == 3676, paint_tris\n"),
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
    NEW_WALL = '''def paint_scrap_wall(t, col, rng, variant=0):
    # WALLS-PASS-7: 3 flat value bands, crisp panel/board seams, trim lines, fasteners.
    light = mix(col, (206, 216, 224), 0.42)
    mid = mix(col, (150, 162, 172), 0.20)
    dark = mix(col, (74, 86, 98), 0.52)
    deep = mix(col, (40, 48, 56), 0.66)
    wl = mix(WOOD, (176, 140, 108), 0.36)
    wd = mix(WOOD, (44, 32, 24), 0.42)
    wdeep = mix(WOOD, (24, 18, 14), 0.60)
    wmid = mix(WOOD, wd, 0.35)
    rib_bot = 0.64 if variant == 0 else (0.54 if variant == 1 else 0.60)
    t.rect(0.0, 0.0, 1.0, rib_bot * 0.36, light)
    t.rect(0.0, rib_bot * 0.36, 1.0, rib_bot * 0.70, mid)
    t.rect(0.0, rib_bot * 0.70, 1.0, rib_bot, dark)
    nrib = 16
    for k in range(nrib + 1):
        u = k / float(nrib)
        t.line([(u, 0.06), (u, rib_bot)], deep, 1.8)
        if k < nrib:
            t.line([(u + 0.012, 0.06), (u + 0.012, rib_bot)], mix(col, light, 0.42), 1.0)
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)
    t.rect(0.0, rib_bot - 0.035, 1.0, rib_bot - 0.01, mix(deep, dark, 0.35))
    t.line([(0.0, rib_bot - 0.035), (1.0, rib_bot - 0.035)], deep, 1.8)
    t.line([(0.0, rib_bot - 0.01), (1.0, rib_bot - 0.01)], deep, 1.8)
    t.rect(0.0, rib_bot, 1.0, rib_bot + 0.14, mix(wl, WOOD, 0.35))
    t.rect(0.0, rib_bot + 0.14, 1.0, 0.84, wmid)
    t.rect(0.0, 0.84, 1.0, 1.0, wd)
    nb = 14
    for k in range(nb + 1):
        u = k / float(nb)
        t.line([(u, rib_bot), (u, 0.995)], wdeep, 1.7)
        if k < nb:
            t.line([(u + 0.009, rib_bot), (u + 0.009, 0.995)], mix(wl, WOOD, 0.30), 1.0)
    t.rect(0.0, 0.985, 1.0, 1.0, wd)
    if variant == 0:
        pu0, pv0, pu1, pv1 = 0.10, 0.12, 0.42, 0.46
    elif variant == 1:
        pu0, pv0, pu1, pv1 = 0.56, 0.10, 0.88, 0.42
    else:
        pu0, pv0, pu1, pv1 = 0.60, 0.14, 0.90, 0.48
    t.rect(pu0, pv0, pu1, pv1, wl)
    h = pv1 - pv0
    t.rect(pu0, pv0, pu1, pv0 + h * 0.30, mix(wl, WOOD, 0.20))
    t.rect(pu0, pv1 - h * 0.28, pu1, pv1, wmid)
    t.line([(pu0, pv0), (pu1, pv0)], wdeep, 1.8)
    t.line([(pu0, pv1), (pu1, pv1)], wdeep, 1.8)
    t.line([(pu0, pv0), (pu0, pv1)], wdeep, 1.8)
    t.line([(pu1, pv0), (pu1, pv1)], wdeep, 1.8)
    for k in range(1, 4):
        uu = pu0 + (pu1 - pu0) * k / 4.0
        t.line([(uu, pv0), (uu, pv1)], wmid, 1.2)
    for k in range(1, 16):
        u = k / 16.0
        for vv in (0.10, rib_bot - 0.075):
            t.rect(u - 0.010, vv - 0.014, u + 0.010, vv + 0.014, deep)
            t.rect(u - 0.005, vv - 0.007, u + 0.005, vv + 0.007, light)
    for (cu, cv) in ((pu0 + 0.03, pv0 + 0.035), (pu1 - 0.03, pv0 + 0.035),
                     (pu0 + 0.03, pv1 - 0.035), (pu1 - 0.03, pv1 - 0.035)):
        t.rect(cu - 0.010, cv - 0.014, cu + 0.010, cv + 0.014, wdeep)
        t.rect(cu - 0.005, cv - 0.007, cu + 0.005, cv + 0.007, mix(wl, (240, 240, 236), 0.4))
    for k in range(nb):
        u = (k + 0.5) / float(nb)
        for vv in (rib_bot + 0.06, 0.94):
            t.rect(u - 0.008, vv - 0.011, u + 0.008, vv + 0.011, wdeep)
            t.rect(u - 0.004, vv - 0.005, u + 0.004, vv + 0.005, mix(wl, (240, 240, 236), 0.3))


'''
    NEW_GATEPOST = '''def paint_gate_post(t, col, rng):
    # WALLS-PASS-7: 3 flat value bands, crisp hazard bands, fasteners.
    light = mix(col, (208, 174, 136), 0.42)
    mid = mix(col, (120, 92, 72), 0.18)
    dark = mix(col, (44, 32, 24), 0.40)
    deep = mix(col, (24, 18, 14), 0.58)
    hz = DANGER
    hz_l = mix(DANGER, (255, 232, 160), 0.42)
    hz_d = mix(DANGER, (140, 92, 28), 0.50)
    hz_dark = mix(WOOD_D, SLATE, 0.35)
    t.rect(0.0, 0.24, 1.0, 0.52, mid)
    t.rect(0.0, 0.52, 1.0, 0.74, dark)
    for (v0, v1) in ((0.02, 0.24), (0.74, 0.96)):
        t.rect(0.0, v0, 1.0, v1, hz)
        h = v1 - v0
        t.rect(0.0, v0, 1.0, v0 + h * 0.30, hz_l)
        t.rect(0.0, v1 - h * 0.26, 1.0, v1, hz_d)
        step = 0.16
        for k in range(-2, 9):
            a = k * step
            t.poly([(a, v0), (a + step * 0.45, v0), (a + step * 0.45 + h * 0.9, v1),
                    (a + h * 0.9, v1)], hz_dark)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
    t.rect(0.0, 0.0, 1.0, 0.02, light)
    t.rect(0.0, 0.24, 1.0, 0.26, deep)
    t.rect(0.0, 0.72, 1.0, 0.74, deep)
    for vv in (0.34, 0.52, 0.66):
        t.rect(0.44, vv - 0.020, 0.56, vv + 0.020, deep)
        t.rect(0.47, vv - 0.011, 0.53, vv + 0.011, mix(STEEL, (226, 232, 238), 0.42))
    t.line([(0.0, 0.34), (1.0, 0.34)], mix(mid, dark, 0.4), 1.2)
    t.line([(0.0, 0.66), (1.0, 0.66)], deep, 1.4)


'''
    NEW_CROSSBAR = '''def paint_crossbar(t, col, rng):
    # WALLS-PASS-7: 3 flat value bands, crisp iron straps, fasteners.
    light = mix(col, (208, 172, 134), 0.42)
    mid = mix(col, (120, 92, 72), 0.18)
    dark = mix(col, (44, 32, 24), 0.40)
    deep = mix(col, (24, 18, 14), 0.58)
    st = mix(SLATE, STEEL, 0.35)
    st_l = mix(STEEL, (226, 234, 240), 0.42)
    st_d = mix(SLATE, (30, 36, 42), 0.55)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    for (u0, u1) in ((0.05, 0.15), (0.85, 0.95)):
        t.rect(u0, 0.0, u1, 1.0, st)
        t.rect(u0, 0.0, u0 + (u1 - u0) * 0.32, 1.0, mix(st, (206, 218, 226), 0.40))
        t.rect(u1 - (u1 - u0) * 0.22, 0.0, u1, 1.0, st_d)
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.7)
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.7)
        for vv in (0.25, 0.75):
            uc = (u0 + u1) * 0.5
            t.rect(uc - 0.010, vv - 0.022, uc + 0.010, vv + 0.022, deep)
            t.rect(uc - 0.005, vv - 0.011, uc + 0.005, vv + 0.011, st_l)
    t.rect(0.0, 0.0, 1.0, 0.10, light)
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.6)
    t.rect(0.0, 0.90, 1.0, 1.0, dark)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)
    t.rect(0.0, 0.0, 0.03, 1.0, deep)
    t.rect(0.97, 0.0, 1.0, 1.0, deep)
    t.rect(0.20, 0.50, 0.80, 0.56, deep)
    t.rect(0.20, 0.56, 0.80, 0.60, mix(col, light, 0.25))


'''
    NEW_TOWERPOST = '''def paint_tower_post(t, col, rng):
    # WALLS-PASS-7: 3 flat value bands, crisp iron bands, fasteners.
    light = mix(col, (208, 172, 134), 0.42)
    mid = mix(col, (120, 92, 72), 0.18)
    dark = mix(col, (44, 32, 24), 0.40)
    deep = mix(col, (24, 18, 14), 0.58)
    st = mix(SLATE, STEEL, 0.35)
    st_l = mix(STEEL, (226, 234, 240), 0.42)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    for vv in (0.10, 0.90):
        t.rect(0.0, vv - 0.05, 1.0, vv + 0.05, st)
        t.rect(0.0, vv - 0.05, 1.0, vv - 0.025, mix(st, (206, 218, 226), 0.40))
        t.line([(0.0, vv - 0.05), (1.0, vv - 0.05)], deep, 1.5)
        t.line([(0.0, vv + 0.05), (1.0, vv + 0.05)], deep, 1.5)
        for uu in (0.30, 0.70):
            t.rect(uu - 0.016, vv - 0.022, uu + 0.016, vv + 0.022, deep)
            t.rect(uu - 0.008, vv - 0.011, uu + 0.008, vv + 0.011, st_l)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, dark)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)
    t.rect(0.0, 0.0, 0.06, 1.0, mix(col, dark, 0.30))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    for vv in (0.30, 0.50, 0.70):
        t.rect(0.46, vv - 0.018, 0.54, vv + 0.018, deep)
        t.rect(0.48, vv - 0.009, 0.52, vv + 0.009, st_l)


'''
    s = t.index("def paint_scrap_wall(")
    e = t.index("def paint_wall_back(", s)
    t = t[:s] + NEW_WALL + t[e:]
    s = t.index("def paint_gate_post(")
    e = t.index("def paint_gate_leaf(", s)
    t = t[:s] + NEW_GATEPOST + t[e:]
    s = t.index("def paint_crossbar(")
    e = t.index("def paint_tower_post(", s)
    t = t[:s] + NEW_CROSSBAR + t[e:]
    s = t.index("def paint_tower_post(")
    e = t.index("def paint_tower_platform(", s)
    t = t[:s] + NEW_TOWERPOST + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "WALLS-PASS-7-survivor-camp" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Wall_Back | scrap wall, corrugated + planks | 14 × 1.8 × 0.35 | 0, 1.0, 5.8 | #7E8890 + #A6512A rust + #6A5040 | 140 | hull |",
         "| Wall_Back | scrap panel wall, corner boards, cap/base rails, trim strips | 14 × 1.8 × 0.35 | 0, 1.0, 5.8 | #7E8890 + #6A5040 | 212 | hull |"),
        ("| Wall_L | scrap wall, corrugated + planks | 0.35 × 1.8 × 11.6 | -6.8, 1.0, 0 | #7E8890 + #A6512A rust + #6A5040 | 160 | hull |",
         "| Wall_L | scrap panel wall, corner boards, cap/base rails, trim strips | 0.35 × 1.8 × 11.6 | -6.8, 1.0, 0 | #7E8890 + #6A5040 | 232 | hull |"),
        ("| Wall_R | scrap wall, corrugated + planks | 0.35 × 1.8 × 11.6 | 6.8, 1.0, 0 | #7E8890 + #A6512A rust + #6A5040 | 160 | hull |",
         "| Wall_R | scrap panel wall, corner boards, cap/base rails, trim strips | 0.35 × 1.8 × 11.6 | 6.8, 1.0, 0 | #7E8890 + #6A5040 | 232 | hull |"),
        ("| Wall_Front_L | scrap wall, corrugated + planks | 5.4 × 1.8 × 0.35 | -4.2, 1.0, -5.8 | #7E8890 + #A6512A rust + #6A5040 | 90 | hull |",
         "| Wall_Front_L | scrap panel wall, corner boards, cap/base rails, trim strip | 5.4 × 1.8 × 0.35 | -4.2, 1.0, -5.8 | #7E8890 + #6A5040 | 150 | hull |"),
        ("| Wall_Front_R | scrap wall, corrugated + planks | 5.4 × 1.8 × 0.35 | 4.2, 1.0, -5.8 | #7E8890 + #A6512A rust + #6A5040 | 90 | hull |",
         "| Wall_Front_R | scrap panel wall, corner boards, cap/base rails, trim strip | 5.4 × 1.8 × 0.35 | 4.2, 1.0, -5.8 | #7E8890 + #6A5040 | 150 | hull |"),
        ("- [ ] Budget: paint tris 3340 / cap 6000; ink tris 3340; total 6680 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 3676 / cap 6000; ink tris 3676; total 7352 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-7-survivor-camp -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "WALLS-PASS-7-survivor-camp" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 3,340 tris (cap 6,000), ink 3,340 tris, total 6,680 (cap 20,000)"
    new_n = "paint 3,676 tris (cap 6,000), ink 3,676 tris, total 7,352 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish WALLS and trim (WALLS-PASS-7-survivor-camp):** perimeter walls trimmed 20 mm per side with raised corner boards, full-depth top cap rails, base trim rails and outer-face trim strips (Wall_Back 212, Wall_L/R 232, Wall_Front_L/R 150 tris); wall, gate post, crossbar and tower post tiles repainted clean (3 flat value bands, crisp panel/board seams, fastener marks; no hatch/blob/wear/grain/cracks); tri counts 3,676 paint / 3,676 ink / 7,352 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "walls-pass-7-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish WALLS and trim: perimeter walls corner boards, cap/base rails, trim strips "
            "(Wall_Back 212, Wall_L/R 232, Wall_Front_L/R 150 tris), clean 3-band wall/post/crossbar tiles, "
            "tri asserts/spec/README updated to 3676 paint / 3676 ink / 7352 total (branch model/survivor-camp). "
            "<!-- walls-pass-7-survivor-camp-coord -->\n")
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
