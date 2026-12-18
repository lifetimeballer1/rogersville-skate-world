"""GROUND / PAD pass for sports-complex-the-diamond (branch model/sports-complex-the-diamond).

Run from the repo worktree root:
    python models/fixpass/sports-complex-the-diamond/apply8_ground.py

GROUND/PAD only: clean 3-band field, infield, plate, base, mound and bleacher
base paint (no hatch, blobs or wear). Raised ground detail: field edge curb
strip, base-path edge band, bullpen mound rim strips, dugout floor slab lips.
Ring counts trimmed on Field_Slab and Infield_Dirt to stay under the 6,000 cap
(5,990 paint / 5,990 ink / 11,980 total). Also adds base special-cases so the
walls-pass trim boxes sit proud of the base parts.
Idempotent marker GROUND-PASS-8-sports-complex-the-diamond.
"""
import os, subprocess, sys

BASE = os.path.join("models", "sports-complex-the-diamond")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_sports_complex_the_diamond.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "sports-complex-the-diamond.md")
README = os.path.join("models", "README.md")
MARKER = "# GROUND-PASS-8-sports-complex-the-diamond"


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


t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    reps = [
        ("R_FIELD = alt(-20.0, 20.0, 40, 0.02)", "R_FIELD = alt(-20.0, 20.0, 38, 0.02)"),
        ("R_INFIELD = alt(-10.0, 10.0, 20, 0.02)", "R_INFIELD = alt(-10.0, 10.0, 18, 0.02)"),
        ('("FIELD", R_FIELD, 40)', '("FIELD", R_FIELD, 38)'),
        ('("INFIELD", R_INFIELD, 20)', '("INFIELD", R_INFIELD, 18)'),
        ('("Field_Slab", "Paint", (40.0, 0.2, 40.0), (0.0, 0.1, 0.0), "#6E7048", 320, "prism",',
         '("Field_Slab", "Paint", (40.0, 0.28, 40.0), (0.0, 0.14, 0.0), "#6E7048", 316, "prism",'),
        ('("Infield_Dirt", "Paint", (20.0, 0.08, 20.0), (0.0, 0.24, 1.0), "#A6512A", 160, "prism",',
         '("Infield_Dirt", "Paint", (20.0, 0.14, 20.0), (0.0, 0.27, 1.0), "#A6512A", 156, "prism",'),
        ('("Pitcher_Mound", "Paint", (2.6, 0.12, 2.6), (0.0, 0.34, -0.4), "#A6512A", 60, "prism",',
         '("Pitcher_Mound", "Paint", (2.6, 0.16, 2.6), (0.0, 0.36, -0.4), "#A6512A", 84, "prism",'),
        ('("Dugout_L_Wall", "Paint", (0.28, 2.2, 4.6), (-17.0, 1.3, 1.0), "#6E7048", 156, "prism",',
         '("Dugout_L_Wall", "Paint", (0.58, 2.2, 4.6), (-16.85, 1.3, 1.0), "#6E7048", 168, "prism",'),
        ('("Dugout_R_Wall", "Paint", (0.28, 2.2, 4.6), (17.0, 1.3, 1.0), "#6E7048", 156, "prism",',
         '("Dugout_R_Wall", "Paint", (0.58, 2.2, 4.6), (16.85, 1.3, 1.0), "#6E7048", 168, "prism",'),
    ]
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout anchor missing: " + old[:60])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    HELPER = '''

# GROUND-PASS-8-sports-complex-the-diamond: curb strip, base-path band, mound rim, dugout lips.
def ground_extras(name):
    boxes = []
    if name == "Field_Slab":
        boxes = [(-19.8, 19.8, 0.20, 0.28, -19.9, -19.6)]
    elif name == "Infield_Dirt":
        boxes = [(-10.0, 10.0, 0.28, 0.34, -9.0, -8.7)]
    elif name == "Pitcher_Mound":
        boxes = [(-1.30, -1.18, 0.28, 0.44, -1.7, 0.9),
                 (1.18, 1.30, 0.28, 0.44, -1.7, 0.9)]
    elif name == "Dugout_L_Wall":
        boxes = [(-16.86, -16.56, 0.20, 0.28, -1.3, 3.3)]
    elif name == "Dugout_R_Wall":
        boxes = [(16.56, 16.86, 0.20, 0.28, -1.3, 3.3)]
    if not boxes:
        return [], []
    vs, fs = [], []
    for b in boxes:
        v, f = _roof_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''
    anchor = "PART_BY_NAME = {p[0]: p for p in PARTS}\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR PART_BY_NAME anchor missing")
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
    t = t.replace("tot == 5950", "tot == 5990")
    t = t.replace("paint 5950, ink 5950, total 11900", "paint 5990, ink 5990, total 11980")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old = '''    if kind == "prism":
        if name == "Bleacher_Canopy":'''
    new = '''    if kind == "prism":
        if name == "Field_Slab":
            vs, fs = L.gen_prism(prm, (0.0, 0.1, 0.0), (40.0, 0.2, 40.0))
        elif name == "Infield_Dirt":
            vs, fs = L.gen_prism(prm, (0.0, 0.24, 1.0), (20.0, 0.08, 20.0))
        elif name == "Pitcher_Mound":
            vs, fs = L.gen_prism(prm, (0.0, 0.34, -0.4), (2.6, 0.12, 2.6))
        elif name == "Dugout_L_Wall":
            vs, fs = L.gen_prism(prm, (-17.0, 1.3, 1.0), (0.2, 2.2, 4.6))
        elif name == "Dugout_R_Wall":
            vs, fs = L.gen_prism(prm, (17.0, 1.3, 1.0), (0.2, 2.2, 4.6))
        elif name == "Backstop_Fence":
            vs, fs = L.gen_prism(prm, (0.0, 1.6, -11.5), (10.0, 2.8, 0.1))
        elif name == "Outfield_Fence_Main":
            vs, fs = L.gen_prism(prm, (0.0, 1.5, 19.5), (38.0, 2.6, 0.12))
        elif name in ("Scoreboard_Post_L", "Scoreboard_Post_R"):
            vs, fs = L.gen_prism(prm, (pos[0], 2.45, 18.7), (0.2, 4.5, 0.2))
        elif name.startswith("Light_Pole_") and name.endswith("_Shaft"):
            vs, fs = L.gen_prism(prm, (pos[0], 4.4, pos[2]), (0.2, 8.4, 0.2))
        elif name == "Bleacher_Canopy":'''
    if crlf(old, t) not in t:
        raise SystemExit("ERROR build_geom base anchor missing")
    t = t.replace(crlf(old, t), crlf(new, t), 1)
    old_tail = '''        ev, ef = L.wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs'''
    new_tail = '''        ev, ef = L.wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = L.ground_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs'''
    if crlf(old_tail, t) not in t:
        raise SystemExit("ERROR build_geom tail anchor missing")
    t = t.replace(crlf(old_tail, t), crlf(new_tail, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

NEW = {
"paint_field": '''def paint_field(t, col, rng):
    # GROUND-PASS-8: 3 clean value bands, crisp mow stripes, speck marks.
    light = mix(GRASS, GRASS_L, 0.45)
    dark = mix(GRASS, GRASS_D, 0.55)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(8):
        u0 = k / 8.0; u1 = (k + 1) / 8.0
        t.rect(u0, 0.0, u1, 1.0, mix(col, light if k % 2 == 0 else dark, 0.16))
        t.line([(u0, 0.0), (u0, 1.0)], mix(GRASS_D, (16, 20, 12), 0.35), 1.2)
    for (fu, fv) in ((0.06, 0.08), (0.94, 0.08), (0.06, 0.92), (0.94, 0.92)):
        t.rect(fu - 0.008, fv - 0.008, fu + 0.008, fv + 0.008, dark)


''',
"paint_infield": '''def paint_infield(t, col, rng):
    # GROUND-PASS-8: 3 clean value bands, crisp rake lines, speck marks.
    light = mix(DIRT, DIRT_L, 0.55)
    dark = mix(DIRT, STONE, 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(1, 10):
        v = k / 10.0
        t.line([(0.0, v), (1.0, v)], mix(DIRT, STONE, 0.35), 1.0)
    for (fu, fv) in ((0.05, 0.06), (0.95, 0.06), (0.05, 0.94), (0.95, 0.94)):
        t.rect(fu - 0.008, fv - 0.008, fu + 0.008, fv + 0.008, dark)


''',
"paint_plate": '''def paint_plate(t, col, rng):
    # GROUND-PASS-8: 3 clean value bands, crisp edge seams, speck marks.
    light = mix(col, (255, 250, 235), 0.45)
    dark = mix(RIB, (60, 50, 40), 0.40)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.line([(0.0, 0.14), (1.0, 0.14)], dark, 1.4)
    t.line([(0.0, 0.70), (1.0, 0.70)], dark, 1.4)
    for (fu, fv) in ((0.08, 0.08), (0.92, 0.08), (0.08, 0.92), (0.92, 0.92)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, dark)


''',
"paint_base": '''def paint_base(t, col, rng):
    # GROUND-PASS-8: 3 clean value bands, crisp edge seams, speck marks.
    light = mix(col, (255, 252, 240), 0.40)
    dark = mix(DIRT, RIB, 0.40)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.line([(0.0, 0.14), (1.0, 0.14)], dark, 1.4)
    t.line([(0.0, 0.70), (1.0, 0.70)], dark, 1.4)
    for (fu, fv) in ((0.10, 0.10), (0.90, 0.10), (0.10, 0.90), (0.90, 0.90)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, dark)


''',
"paint_mound": '''def paint_mound(t, col, rng):
    # GROUND-PASS-8: 3 clean value bands, crisp rim seam, speck marks.
    light = mix(DIRT, DIRT_L, 0.60)
    dark = mix(DIRT, STONE, 0.40)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.line([(0.0, 0.14), (1.0, 0.14)], dark, 1.4)
    t.line([(0.0, 0.70), (1.0, 0.70)], dark, 1.4)
    for (fu, fv) in ((0.08, 0.08), (0.92, 0.08), (0.08, 0.92), (0.92, 0.92)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, dark)


''',
"paint_bleacher_base": '''def paint_bleacher_base(t, col, rng):
    # GROUND-PASS-8: 3 clean value bands, crisp joints, speck marks.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, CONC_D, 0.55)
    deep = mix(CONC_D, (30, 26, 20), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.005, 0.0), (u + 0.005, 1.0)], mix(col, light, 0.35), 0.9)
    for (fu, fv) in ((0.04, 0.06), (0.96, 0.06), (0.04, 0.94), (0.96, 0.94)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, deep)


''',
}

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in NEW.items():
        s = t.index("def " + fname + "(")
        e = t.find("\ndef ", s + 5)
        if e == -1:
            raise SystemExit("ERROR next def missing after " + fname)
        t = t[:s] + newfn + t[e + 1:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

t = read(SPEC)
if "GROUND-PASS-8-sports-complex-the-diamond" not in t:
    reps = [
        ("| Field_Slab | mown grass and dirt field slab | 40 × 0.2 × 40 | 0, 0.1, 0 | #6E7048 + #384820 mowing paint + #8C8F63 | 320 | hull |",
         "| Field_Slab | mown grass and dirt field slab with raised front edge curb strip | 40 × 0.28 × 40 | 0, 0.14, 0 | #6E7048 + #384820 mowing paint + #8C8F63 | 316 | hull |"),
        ("| Infield_Dirt | diamond infield dirt slab, chalk lines paint | 20 × 0.08 × 20 | 0, 0.24, 1 | #A6512A + #C97A3F + #D6C3A3 chalk + #8C7A64 | 160 | hull |",
         "| Infield_Dirt | diamond infield dirt slab with raised base-path edge band, chalk lines paint | 20 × 0.14 × 20 | 0, 0.27, 1 | #A6512A + #C97A3F + #D6C3A3 chalk + #8C7A64 | 156 | hull |"),
        ("| Pitcher_Mound | raised pitcher mound, 8-sided | 2.6 × 0.12 × 2.6 | 0, 0.34, -0.4 | #A6512A + #C97A3F + #D6C3A3 rubber paint | 60 | hull |",
         "| Pitcher_Mound | raised pitcher mound, 8-sided, with raised rim strips | 2.6 × 0.16 × 2.6 | 0, 0.36, -0.4 | #A6512A + #C97A3F + #D6C3A3 rubber paint | 84 | hull |"),
        ("| Dugout_L_Wall | dugout back wall with raised plinth band | 0.28 × 2.2 × 4.6 | -17, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 156 | hull |",
         "| Dugout_L_Wall | dugout back wall with raised plinth band and floor slab lip | 0.58 × 2.2 × 4.6 | -16.85, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 168 | hull |"),
        ("| Dugout_R_Wall | dugout back wall with raised plinth band | 0.28 × 2.2 × 4.6 | 17, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 156 | hull |",
         "| Dugout_R_Wall | dugout back wall with raised plinth band and floor slab lip | 0.58 × 2.2 × 4.6 | 16.85, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 168 | hull |"),
        ("paint tris 5950 / cap 6000; ink tris 5950; total 11900 / cap 20000",
         "paint tris 5990 / cap 6000; ink tris 5990; total 11980 / cap 20000"),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-8-sports-complex-the-diamond -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

t = read(README)
if "GROUND-PASS-8-sports-complex-the-diamond" not in t:
    reps = [
        ("paint 5,950 tris (spec budget 5,950, every row exact; cap 6,000), ink 5,950 tris, total 11,900",
         "paint 5,990 tris (spec budget 5,990, every row exact; cap 6,000), ink 5,990 tris, total 11,980"),
        ("src 3,149 verts / 5,950 tris", "src 3,181 verts / 5,990 tris"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-8-sports-complex-the-diamond -->\n"
    write(README, t)
    print("patched:", README)

r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
for f in (LAYOUT, BUILD, ATLAS, PRECHECK):
    r = subprocess.run([sys.executable, "-m", "py_compile", f], cwd=os.getcwd())
    if r.returncode != 0:
        raise SystemExit("ERROR py_compile %s" % f)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck failed")
print("done")
