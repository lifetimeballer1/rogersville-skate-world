"""WALLS / TRIM pass for sports-complex-the-diamond (branch model/sports-complex-the-diamond).

Run from the repo worktree root:
    python models/fixpass/sports-complex-the-diamond/apply7_walls.py

WALLS/TRIM only: clean 3-band wall/trim tiles (no hatch, blobs or wear) for
backstop, top rail, steel post, wood post, dugout wall, dugout bench and
outfield fence. Raised trim geometry: backstop plinth band, dugout wall plinth
bands, outfield fence top rail, scoreboard post base collars and light pole
base collars. Ring counts trimmed on those parts to keep total 5950 <= 6000 cap.
Idempotent marker WALLS-PASS-7-sports-complex-the-diamond.
"""
import os, subprocess, sys

BASE = os.path.join("models", "sports-complex-the-diamond")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_sports_complex_the_diamond.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "sports-complex-the-diamond.md")
README = os.path.join("models", "README.md")
MARKER = "# WALLS-PASS-7-sports-complex-the-diamond"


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
        ("R_BACKSTOP = alt(-5.0, 5.0, 33, 0.02)", "R_BACKSTOP = alt(-5.0, 5.0, 31, 0.02)"),
        ("R_DWALL = alt(-1.3, 3.3, 20, 0.02)", "R_DWALL = alt(-1.3, 3.3, 18, 0.02)"),
        ("R_OFENCE = alt(-19.0, 19.0, 53, 0.02)", "R_OFENCE = alt(-19.0, 19.0, 51, 0.02)"),
        ("R_SPOST = alt(0.2, 4.7, 8, 0.025)", "R_SPOST = alt(0.2, 4.7, 6, 0.025)"),
        ("R_LSHAFT = alt(0.2, 8.6, 7, 0.02)", "R_LSHAFT = alt(0.2, 8.6, 6, 0.02)"),
        ('("BACKSTOP", R_BACKSTOP, 33)', '("BACKSTOP", R_BACKSTOP, 31)'),
        ('("DWALL", R_DWALL, 20)', '("DWALL", R_DWALL, 18)'),
        ('("OFENCE", R_OFENCE, 53)', '("OFENCE", R_OFENCE, 51)'),
        ('("SPOST", R_SPOST, 8)', '("SPOST", R_SPOST, 6)'),
        ('("LSHAFT", R_LSHAFT, 7)', '("LSHAFT", R_LSHAFT, 6)'),
        ('("Backstop_Fence", "Paint", (10.0, 2.8, 0.1), (0.0, 1.6, -11.5), "#8B939C", 260, "prism",',
         '("Backstop_Fence", "Paint", (10.0, 2.8, 0.16), (0.0, 1.6, -11.5), "#8B939C", 256, "prism",'),
        ('("Dugout_L_Wall", "Paint", (0.2, 2.2, 4.6), (-17.0, 1.3, 1.0), "#6E7048", 160, "prism",',
         '("Dugout_L_Wall", "Paint", (0.28, 2.2, 4.6), (-17.0, 1.3, 1.0), "#6E7048", 156, "prism",'),
        ('("Dugout_R_Wall", "Paint", (0.2, 2.2, 4.6), (17.0, 1.3, 1.0), "#6E7048", 160, "prism",',
         '("Dugout_R_Wall", "Paint", (0.28, 2.2, 4.6), (17.0, 1.3, 1.0), "#6E7048", 156, "prism",'),
        ('("Outfield_Fence_Main", "Paint", (38.0, 2.6, 0.12), (0.0, 1.5, 19.5), "#8B939C", 420, "prism",',
         '("Outfield_Fence_Main", "Paint", (38.0, 2.72, 0.16), (0.0, 1.56, 19.5), "#8B939C", 416, "prism",'),
        ('("Scoreboard_Post_L", "Paint", (0.2, 4.5, 0.2), (-2.4, 2.45, 18.7), "#56606A", 60, "prism",',
         '("Scoreboard_Post_L", "Paint", (0.28, 4.5, 0.28), (-2.4, 2.45, 18.7), "#56606A", 56, "prism",'),
        ('("Scoreboard_Post_R", "Paint", (0.2, 4.5, 0.2), (2.4, 2.45, 18.7), "#56606A", 60, "prism",',
         '("Scoreboard_Post_R", "Paint", (0.28, 4.5, 0.28), (2.4, 2.45, 18.7), "#56606A", 56, "prism",'),
    ]
    for i, (x, z) in enumerate(((-16.0, 12.0), (16.0, 12.0), (-16.0, -12.0), (16.0, -12.0)), 1):
        old = '("Light_Pole_%d_Shaft", "Paint", (0.2, 8.4, 0.2), (%.1f, 4.4, %.1f), "#56606A", 110, "prism",' % (i, x, z)
        new = '("Light_Pole_%d_Shaft", "Paint", (0.28, 8.4, 0.28), (%.1f, 4.4, %.1f), "#56606A", 106, "prism",' % (i, x, z)
        reps.append((old, new))
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout anchor missing: " + old[:60])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    HELPER = '''

# WALLS-PASS-7-sports-complex-the-diamond: plinth bands, top rail, base collars.
def wall_extras(name):
    boxes = []
    if name == "Backstop_Fence":
        boxes = [(-5.0, 5.0, 0.20, 0.36, -11.58, -11.42)]
    elif name == "Dugout_L_Wall":
        boxes = [(-17.14, -16.86, 0.20, 0.36, -1.3, 3.3)]
    elif name == "Dugout_R_Wall":
        boxes = [(16.86, 17.14, 0.20, 0.36, -1.3, 3.3)]
    elif name == "Outfield_Fence_Main":
        boxes = [(-19.0, 19.0, 2.80, 2.92, 19.42, 19.58)]
    elif name == "Scoreboard_Post_L":
        boxes = [(-2.54, -2.26, 0.20, 0.34, 18.56, 18.84)]
    elif name == "Scoreboard_Post_R":
        boxes = [(2.26, 2.54, 0.20, 0.34, 18.56, 18.84)]
    elif name == "Light_Pole_1_Shaft":
        boxes = [(-16.14, -15.86, 0.20, 0.36, 11.86, 12.14)]
    elif name == "Light_Pole_2_Shaft":
        boxes = [(15.86, 16.14, 0.20, 0.36, 11.86, 12.14)]
    elif name == "Light_Pole_3_Shaft":
        boxes = [(-16.14, -15.86, 0.20, 0.36, -12.14, -11.86)]
    elif name == "Light_Pole_4_Shaft":
        boxes = [(15.86, 16.14, 0.20, 0.36, -12.14, -11.86)]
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
    t = t.replace("tot == 5990", "tot == 5950")
    t = t.replace("paint 5990, ink 5990, total 11980", "paint 5950, ink 5950, total 11900")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old = '''        ev, ef = L.gate_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs'''
    new = '''        ev, ef = L.gate_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = L.wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs'''
    if crlf(old, t) not in t:
        raise SystemExit("ERROR build_geom tail anchor missing")
    t = t.replace(crlf(old, t), crlf(new, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

NEW = {
"paint_backstop": '''def paint_backstop(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp diamond mesh, rails, fasteners.
    light = mix(STEEL, (220, 224, 228), 0.35)
    dark = mix(IRON, (24, 28, 32), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    mesh_diamond(t, mix(IRON, dark, 0.25), 0.125, 1.6)
    mesh_diamond(t, mix(STEEL, light, 0.40), 0.125, 0.9, offset=0.012)
    t.rect(0.0, 0.0, 1.0, 0.055, mix(IRON, dark, 0.20))
    t.rect(0.0, 0.0, 1.0, 0.018, mix(STEEL, light, 0.30))
    t.rect(0.0, 0.945, 1.0, 1.0, mix(IRON, dark, 0.25))
    t.rect(0.0, 0.0, 0.018, 1.0, mix(IRON, dark, 0.15))
    t.rect(0.982, 0.0, 1.0, 1.0, mix(IRON, dark, 0.15))
    for (fu, fv) in ((0.04, 0.04), (0.96, 0.04), (0.04, 0.96), (0.96, 0.96)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, dark)


''',
"paint_toprail": '''def paint_toprail(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp rail seams, fasteners.
    light = mix(STEEL, (224, 228, 232), 0.35)
    dark = mix(IRON, (22, 26, 30), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, light, 0.45))
    t.rect(0.0, 0.94, 1.0, 1.0, mix(col, dark, 0.45))
    t.line([(0.0, 0.36), (1.0, 0.36)], mix(col, dark, 0.30), 1.3)
    t.line([(0.0, 0.64), (1.0, 0.64)], mix(col, dark, 0.30), 1.3)
    for (fu, fv) in ((0.06, 0.50), (0.50, 0.50), (0.94, 0.50)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, dark)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, light)


''',
"paint_steel_post": '''def paint_steel_post(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp shaft shading, bolts.
    light = mix(STEEL, (224, 228, 232), 0.35)
    dark = mix(IRON, (22, 26, 30), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 0.34, 1.0, mix(col, light, 0.42))
    t.rect(0.68, 0.0, 1.0, 1.0, mix(col, dark, 0.42))
    t.line([(0.34, 0.0), (0.34, 1.0)], mix(col, dark, 0.35), 1.4)
    t.line([(0.68, 0.0), (0.68, 1.0)], mix(col, dark, 0.35), 1.4)
    for (fu, fv) in ((0.50, 0.06), (0.50, 0.94)):
        t.rect(fu - 0.05, fv - 0.012, fu + 0.05, fv + 0.012, dark)
        t.rect(fu - 0.03, fv - 0.006, fu + 0.03, fv + 0.006, light)


''',
"paint_wood_post": '''def paint_wood_post(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp grain lines, bolts.
    light = mix(WOOD_L, (210, 180, 150), 0.30)
    dark = mix(WOOD_D, (20, 14, 10), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 0.32, 1.0, mix(col, light, 0.40))
    t.rect(0.70, 0.0, 1.0, 1.0, mix(col, dark, 0.45))
    for k in range(4):
        u = 0.38 + k * 0.09
        t.line([(u, 0.04), (u + 0.01, 0.96)], mix(col, dark, 0.30), 1.0)
    for (fu, fv) in ((0.50, 0.06), (0.50, 0.94)):
        t.rect(fu - 0.05, fv - 0.012, fu + 0.05, fv + 0.012, dark)
        t.rect(fu - 0.03, fv - 0.006, fu + 0.03, fv + 0.006, light)


''',
"paint_dugout_wall": '''def paint_dugout_wall(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp boards, mesh, fasteners.
    light = mix(GREEN, (170, 176, 120), 0.40)
    dark = mix(GREEN, (26, 32, 18), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(8):
        u0 = k / 8.0; u1 = (k + 1) / 8.0
        c = mix(GREEN, light, 0.30 if k % 2 == 0 else 0.10)
        t.rect(u0, 0.0, u1, 1.0, c)
        t.line([(u0, 0.0), (u0, 1.0)], dark, 1.6)
        t.line([(u0 + 0.008, 0.0), (u0 + 0.008, 1.0)], mix(GREEN, light, 0.45), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(CREAM, (255, 250, 235), 0.25))
    t.rect(0.0, 0.10, 1.0, 0.13, mix(CREAM, WOOD_D, 0.35))
    mesh_diamond(t, mix(WOOD_D, dark, 0.30), 0.16, 1.5)
    mesh_diamond(t, mix(CREAM, light, 0.35), 0.16, 0.8, offset=0.014)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, WOOD_D, 0.35))
    for (fu, fv) in ((0.04, 0.06), (0.96, 0.06), (0.04, 0.94), (0.96, 0.94)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, dark)


''',
"paint_dugout_bench": '''def paint_dugout_bench(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp planks, nails.
    light = mix(WOOD_L, (214, 186, 156), 0.30)
    dark = mix(WOOD_D, (20, 14, 10), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(4):
        v0 = k * 0.25; v1 = v0 + 0.25
        c = mix(WOOD, WOOD_L, 0.35 if k % 2 == 0 else 0.12)
        t.rect(0.0, v0, 1.0, v1, c)
        t.line([(0.0, v0), (1.0, v0)], dark, 1.6)
        t.line([(0.0, v0 + 0.014), (1.0, v0 + 0.014)], mix(WOOD, light, 0.45), 0.9)
    for u in (0.06, 0.94):
        nail(t, u, 0.12, dark, light)
        nail(t, u, 0.62, dark, light)


''',
"paint_outfield_fence": '''def paint_outfield_fence(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp diamond mesh, top rail, pad.
    light = mix(STEEL, (222, 226, 230), 0.35)
    dark = mix(IRON, (22, 26, 30), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    mesh_diamond(t, mix(IRON, dark, 0.25), 0.0625, 1.5)
    mesh_diamond(t, mix(STEEL, light, 0.40), 0.0625, 0.8, offset=0.008)
    t.rect(0.0, 0.0, 1.0, 0.045, mix(IRON, dark, 0.20))
    t.rect(0.0, 0.0, 1.0, 0.014, mix(STEEL, light, 0.30))
    t.rect(0.0, 0.72, 1.0, 1.0, mix(GREEN, (26, 32, 18), 0.30))
    t.rect(0.0, 0.72, 1.0, 0.75, mix(GREEN, (170, 176, 120), 0.35))
    for k in range(1, 12):
        u = k / 12.0
        t.line([(u, 0.75), (u, 1.0)], mix(GREEN, (26, 32, 18), 0.50), 1.2)
    t.rect(0.0, 0.985, 1.0, 1.0, mix(GREEN, (26, 32, 18), 0.55))
    ads = [(0.06, 0.30, 0.16, 0.56, mix(CREAM, IRON, 0.25)), (0.24, 0.30, 0.34, 0.56, mix(RIB, GREEN, 0.35)),
           (0.42, 0.30, 0.52, 0.56, mix(GREEN, CREAM, 0.35)), (0.60, 0.30, 0.70, 0.56, mix(STEEL, CREAM, 0.30)),
           (0.78, 0.30, 0.88, 0.56, mix(RIB, IRON, 0.30))]
    for (u0, v0, u1, v1, c) in ads:
        t.rect(u0, v0, u1, v1, c)
        t.rect(u0, v0, u1, v0 + 0.018, mix(c, (255, 250, 235), 0.30))
        t.rect(u0, v1 - 0.018, u1, v1, mix(c, (26, 22, 18), 0.35))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], mix(c, (26, 22, 18), 0.45), 1.4)
    for (fu, fv) in ((0.04, 0.04), (0.96, 0.04), (0.04, 0.96), (0.96, 0.96)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, dark)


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
if "WALLS-PASS-7-sports-complex-the-diamond" not in t:
    reps = [
        ("| Backstop_Fence | chain-link backstop panel, painted mesh | 10 × 2.8 × 0.1 | 0, 1.6, -11.5 | #8B939C + #56606A diamond paint + #A6512A rust | 260 | hull |",
         "| Backstop_Fence | chain-link backstop panel with raised plinth band | 10 × 2.8 × 0.16 | 0, 1.6, -11.5 | #8B939C + #56606A diamond paint + #A6512A rust | 256 | hull |"),
        ("| Dugout_L_Wall | dugout back wall, timber and mesh paint | 0.2 × 2.2 × 4.6 | -17, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 160 | hull |",
         "| Dugout_L_Wall | dugout back wall with raised plinth band | 0.28 × 2.2 × 4.6 | -17, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 156 | hull |"),
        ("| Dugout_R_Wall | dugout back wall, timber and mesh paint | 0.2 × 2.2 × 4.6 | 17, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 160 | hull |",
         "| Dugout_R_Wall | dugout back wall with raised plinth band | 0.28 × 2.2 × 4.6 | 17, 1.3, 1 | #6E7048 + #D6C3A3 + #43332A | 156 | hull |"),
        ("| Outfield_Fence_Main | outfield chain-link fence panel, painted mesh | 38 × 2.6 × 0.12 | 0, 1.5, 19.5 | #8B939C + #56606A diamond paint + #6E7048 wall pad paint + #A6512A rust | 420 | hull |",
         "| Outfield_Fence_Main | outfield chain-link fence panel with raised top rail | 38 × 2.72 × 0.16 | 0, 1.56, 19.5 | #8B939C + #56606A diamond paint + #6E7048 wall pad paint + #A6512A rust | 416 | hull |"),
        ("| Scoreboard_Post_L | scoreboard steel post | 0.2 × 4.5 × 0.2 | -2.4, 2.45, 18.7 | #56606A | 60 | hull |",
         "| Scoreboard_Post_L | scoreboard steel post with raised base collar | 0.28 × 4.5 × 0.28 | -2.4, 2.45, 18.7 | #56606A | 56 | hull |"),
        ("| Scoreboard_Post_R | scoreboard steel post | 0.2 × 4.5 × 0.2 | 2.4, 2.45, 18.7 | #56606A | 60 | hull |",
         "| Scoreboard_Post_R | scoreboard steel post with raised base collar | 0.28 × 4.5 × 0.28 | 2.4, 2.45, 18.7 | #56606A | 56 | hull |"),
        ("paint tris 5990 / cap 6000; ink tris 5990; total 11980 / cap 20000",
         "paint tris 5950 / cap 6000; ink tris 5950; total 11900 / cap 20000"),
    ]
    for i, (x, z) in enumerate(((-16, 12), (16, 12), (-16, -12), (16, -12)), 1):
        reps.append(("| Light_Pole_%d_Shaft | steel light pole, 8-sided | 0.2 × 8.4 × 0.2 | %d, 4.4, %d | #56606A + #8B939C + #A6512A rust | 110 | hull |" % (i, x, z),
                     "| Light_Pole_%d_Shaft | steel light pole, 8-sided, raised base collar | 0.28 × 8.4 × 0.28 | %d, 4.4, %d | #56606A + #8B939C + #A6512A rust | 106 | hull |" % (i, x, z)))
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-7-sports-complex-the-diamond -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

t = read(README)
if "WALLS-PASS-7-sports-complex-the-diamond" not in t:
    reps = [
        ("paint 5,990 tris (spec budget 5,990, every row exact; cap 6,000), ink 5,990 tris, total 11,980",
         "paint 5,950 tris (spec budget 5,950, every row exact; cap 6,000), ink 5,950 tris, total 11,900"),
        ("src 3,149 verts / 5,990 tris", "src 3,149 verts / 5,950 tris"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-7-sports-complex-the-diamond -->\n"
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
