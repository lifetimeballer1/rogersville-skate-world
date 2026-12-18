"""GROUND pass for redrock-fuel (branch model/redrock-fuel).

Run from the repo worktree root after apply5_doors.py and apply6_walls.py:
    python models/fixpass/redrock-fuel/apply7_ground.py

GROUND only: Apron gets 5 raised expansion joint strips, Island_0/1 get 2 raised
end kerbs each, Sandbags_A/B get 2 raised tie straps each, FillCaps gets 2 raised
end lips. Clean paint for apron, island, sandbags and fillcaps tiles (3 value
bands, crisp seams, fasteners; no hatch, blobs or wear).
Sync all tri counts 4988 -> 5168, spec rows and README counts.
Idempotent marker GROUND-PASS-7-redrock-fuel.
"""
import ast, importlib.util, math, os, subprocess, sys

BASE = os.path.join("models", "redrock-fuel")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_redrock_fuel.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "redrock-fuel.md")
README = os.path.join("models", "README.md")
PNG = os.path.join(BASE, "redrock-fuel-paint.png")
MARKER = "# GROUND-PASS-7-redrock-fuel"
OLD_T = 4988
NEW_T = 5168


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


# ---------------- layout: rows + ground_extras helper + totals --------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    reps = [
        ('    ("Apron", "Paint", (24.0, 0.2, 16.0), (0.0, 0.1, 0.0), "#B4B2A6", 160, "prism",',
         '    ("Apron", "Paint", (24.0, 0.24, 16.0), (0.0, 0.12, 0.0), "#B4B2A6", 220, "prism",'),
        ('    ("Island_0", "Paint", (0.8, 0.24, 3.0), (-4.2, 0.32, 0.0), "#B4B2A6", 120, "prism",',
         '    ("Island_0", "Paint", (0.8, 0.30, 3.0), (-4.2, 0.35, 0.0), "#B4B2A6", 144, "prism",'),
        ('    ("Island_1", "Paint", (0.8, 0.24, 3.0), (4.2, 0.32, 0.0), "#B4B2A6", 120, "prism",',
         '    ("Island_1", "Paint", (0.8, 0.30, 3.0), (4.2, 0.35, 0.0), "#B4B2A6", 144, "prism",'),
        ('    ("Sandbags_A", "Paint", SAND_SIZE, (-8.0, 0.45, -6.5), "#B59E78", 160, "prism",',
         '    ("Sandbags_A", "Paint", (3.0, 0.54, 0.6), (-8.0, 0.47, -6.5), "#B59E78", 184, "prism",'),
        ('    ("Sandbags_B", "Paint", SAND_B_SIZE, (2.0, 0.45, -7.4), "#B59E78", 160, "prism",',
         '    ("Sandbags_B", "Paint", (2.4, 0.54, 0.6), (2.0, 0.47, -7.4), "#B59E78", 184, "prism",'),
        ('    ("FillCaps", "Paint", (2.8, 0.12, 1.0), (0.0, 0.26, 6.8), "#56606A", 100, "prism",',
         '    ("FillCaps", "Paint", (2.8, 0.18, 1.0), (0.0, 0.29, 6.8), "#56606A", 124, "prism",'),
    ]
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout row anchor missing: " + old[:50])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    HELPER = '''


# GROUND-PASS-7-redrock-fuel: apron joints, island kerbs, sandbag straps, fillcap lips.
def ground_extras(name):
    boxes = []
    if name == "Apron":
        for x in (-6.0, 0.0, 6.0):
            boxes.append((x - 0.06, x + 0.06, 0.20, 0.24, -7.6, 7.6))
        for z in (-2.67, 2.67):
            boxes.append((-11.6, 11.6, 0.20, 0.24, z - 0.06, z + 0.06))
    elif name in ("Island_0", "Island_1"):
        cx = -4.2 if name.endswith("0") else 4.2
        boxes = [
            (cx - 0.36, cx + 0.36, 0.44, 0.50, -1.50, -1.38),
            (cx - 0.36, cx + 0.36, 0.44, 0.50, 1.38, 1.50),
        ]
    elif name == "Sandbags_A":
        boxes = [
            (-8.90, -8.70, 0.70, 0.74, -6.78, -6.22),
            (-7.30, -7.10, 0.70, 0.74, -6.78, -6.22),
        ]
    elif name == "Sandbags_B":
        boxes = [
            (1.10, 1.30, 0.70, 0.74, -7.68, -7.12),
            (2.70, 2.90, 0.70, 0.74, -7.68, -7.12),
        ]
    elif name == "FillCaps":
        boxes = [
            (-1.40, -1.32, 0.32, 0.38, 6.30, 7.30),
            (1.32, 1.40, 0.32, 0.38, 6.30, 7.30),
        ]
    if not boxes:
        return [], []
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''
    anchor = "DETAIL_PARTS = []\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR layout DETAIL_PARTS anchor missing")
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
    t = t.replace(str(OLD_T), str(NEW_T))
    t = t.replace("9976", "10336")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: base special-cases + ground extras ----------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old_base = '''        elif name == "Pylon_Sign":
            vs, fs = gen_prism(prm, pos, (1.6, 1.6, 0.2))
        else:
'''
    new_base = '''        elif name == "Pylon_Sign":
            vs, fs = gen_prism(prm, pos, (1.6, 1.6, 0.2))
        elif name == "Apron":
            vs, fs = gen_prism(prm, (0.0, 0.1, 0.0), (24.0, 0.2, 16.0))
        elif name in ("Island_0", "Island_1"):
            vs, fs = gen_prism(prm, (pos[0], 0.32, pos[2]), (0.8, 0.24, 3.0))
        elif name == "Sandbags_A":
            vs, fs = gen_prism(prm, (pos[0], 0.45, pos[2]), (3.0, 0.5, 0.6))
        elif name == "Sandbags_B":
            vs, fs = gen_prism(prm, (pos[0], 0.45, pos[2]), (2.4, 0.5, 0.6))
        elif name == "FillCaps":
            vs, fs = gen_prism(prm, (0.0, 0.26, 6.8), (2.8, 0.12, 1.0))
        else:
'''
    if crlf(old_base, t) not in t:
        raise SystemExit("ERROR build base anchor missing")
    t = t.replace(crlf(old_base, t), crlf(new_base, t), 1)
    old_tail = '''        ev, ef = L.wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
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
        return vs, fs
'''
    if crlf(old_tail, t) not in t:
        raise SystemExit("ERROR build extras tail anchor missing")
    t = t.replace(crlf(old_tail, t), crlf(new_tail, t), 1)
    for old_c in ("4556", "4688", "4988"):
        t = t.replace(old_c, "5168")
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------- paint: clean apron, island, sandbags, fillcaps -----------
NEW_APRON = '''def paint_apron(t, col, rng):
    # GROUND-PASS-7: 3 clean value bands, crisp joints, cracks, oil, weeds.
    light = mix(col, (238, 234, 222), 0.45)
    dark = mix(col, CRACK, 0.50)
    deep = mix(CRACK, (74, 68, 60), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for (u0, v0, u1, v1) in ((0.04, 0.06, 0.22, 0.20), (0.30, 0.10, 0.46, 0.24),
                             (0.56, 0.42, 0.72, 0.56), (0.78, 0.74, 0.94, 0.90)):
        t.rect(u0, v0, u1, v1, mix(col, light if (u0 * 10) % 2 < 1 else dark, 0.20))
    for u in (0.25, 0.50, 0.75):
        t.line([(u, 0.0), (u, 1.0)], deep, 2.0)
        t.line([(u + 0.006, 0.0), (u + 0.006, 1.0)], mix(col, light, 0.45), 1.0)
    for v in (0.33, 0.66):
        t.line([(0.0, v), (1.0, v)], deep, 2.0)
        t.line([(0.0, v + 0.008), (1.0, v + 0.008)], mix(col, light, 0.45), 1.0)
    for (u, v, du, dv) in ((0.12, 0.18, 0.08, 0.06), (0.38, 0.44, 0.07, 0.05),
                           (0.62, 0.24, 0.09, 0.04), (0.84, 0.58, 0.06, 0.07),
                           (0.18, 0.78, 0.08, 0.05)):
        t.line([(u, v), (u + du, v + dv)], mix(deep, CRACK, 0.25), 1.4)
    for cu, cv in ((0.325, 0.50), (0.675, 0.50), (0.325, 0.58), (0.675, 0.42)):
        t.ell(cu, cv, 0.040, 0.030, mix(OIL, col, 0.25))
        t.ell(cu, cv, 0.020, 0.015, OIL)
    for (u, v) in ((0.115, 0.085), (0.205, 0.108), (0.30, 0.30), (0.046, 0.12),
                   (0.60, 0.02), (0.52, 0.70), (0.86, 0.30)):
        t.ell(u, v, 0.016, 0.010, mix(WEED_D, deep, 0.35))
        t.line([(u, v), (u - 0.008, v - 0.030)], WEED, 1.2)
        t.line([(u, v), (u + 0.010, v - 0.026)], WEED_L, 1.1)
    for cu in (0.38, 0.56):
        pts = [(cu - 0.07 + 0.14 * i / 8.0, 0.16 + 0.03 * math.sin(math.pi * i / 8.0)) for i in range(9)]
        t.line(pts, mix(OIL, col, 0.60), 1.6)
    for (fu, fv) in ((0.04, 0.04), (0.96, 0.04), (0.04, 0.96), (0.96, 0.96)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, deep)


'''

NEW_ISLAND = '''def paint_island(t, col, rng):
    # GROUND-PASS-7: 3 clean value bands, crisp hazard stripes, cracks, oil.
    light = mix(col, (238, 234, 222), 0.45)
    dark = mix(col, CRACK, 0.48)
    deep = mix(CRACK, (66, 60, 54), 0.45)
    hz_l = mix(HAZ, (255, 236, 170), 0.35)
    hz_d = mix(HAZ, OIL, 0.62)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for (u0, u1) in ((0.0, 0.13), (0.87, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, HAZ)
        t.rect(u0, 0.0, u1, 0.30, hz_l)
        t.rect(u0, 0.68, u1, 1.0, mix(HAZ, (196, 132, 40), 0.45))
        step = 0.20
        for k in range(-1, 6):
            v0 = k * step
            pts = [(u0, v0), (u0, v0 + step * 0.5), (u1, v0 + step * 0.5 + (u1 - u0)),
                   (u1, v0 + (u1 - u0))]
            t.poly([(min(u1, max(u0, a)), min(1.0, max(0.0, b))) for a, b in pts], hz_d)
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.5)
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.5)
        for (fu, fv) in ((u0 + 0.04, 0.10), (u1 - 0.04, 0.90)):
            t.ell(fu, fv, 0.010, 0.014, mix(col, light, 0.35))
    for (u, v, du, dv) in ((0.22, 0.20, 0.08, 0.06), (0.58, 0.34, 0.07, 0.05),
                           (0.34, 0.72, 0.09, 0.04)):
        t.line([(u, v), (u + du, v + dv)], mix(deep, CRACK, 0.30), 1.2)
    t.ell(0.50, 0.52, 0.12, 0.09, mix(OIL, col, 0.30))
    t.ell(0.50, 0.52, 0.07, 0.05, OIL)
    for (fu, fv) in ((0.18, 0.06), (0.82, 0.06), (0.18, 0.94), (0.82, 0.94)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, deep)


'''

NEW_SANDBAGS = '''def paint_sandbags(t, col, rng):
    # GROUND-PASS-7: 3 clean value bands, crisp woven rows, seams, stitches.
    light = mix(col, (240, 222, 188), 0.42)
    dark = mix(col, SAND_D, 0.55)
    deep = mix(SAND_D, (48, 38, 26), 0.50)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(1, 12):
        v = k / 12.0
        t.line([(0.0, v), (1.0, v)], mix(col, dark, 0.25), 0.8)
    rows = 4
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.6)
        t.line([(0.0, v0 + 0.012), (1.0, v0 + 0.012)], mix(light, (255, 250, 235), 0.25), 0.9)
        off = 0.5 if r % 2 else 0.0
        for k in range(-1, 3):
            u0 = k * 0.5 + off
            u1 = u0 + 0.5
            a, b = max(0.0, u0), min(1.0, u1)
            if b - a < 0.05:
                continue
            bc = mix(col, light if (r + k) % 2 == 0 else dark, 0.20)
            t.rect(a + 0.010, v0 + 0.022, b - 0.010, v1 - 0.022, bc)
            t.rect(a + 0.010, v0 + 0.022, b - 0.010, v0 + 0.022 + (v1 - v0) * 0.24,
                   mix(bc, light, 0.45))
            t.rect(a + 0.010, v1 - 0.022 - (v1 - v0) * 0.20, b - 0.010, v1 - 0.022,
                   mix(bc, dark, 0.40))
            if u0 > 0.0:
                t.line([(u0, v0 + 0.02), (u0, v1 - 0.02)], deep, 1.4)
            if u1 < 1.0:
                t.line([(u1, v0 + 0.02), (u1, v1 - 0.02)], deep, 1.4)
            for su in ((a + 0.06 + 0.07 * j) for j in range(int((b - a - 0.10) / 0.07) + 1)):
                t.line([(su, v0 + 0.030), (su + 0.028, v0 + 0.030)], deep, 1.2)
    t.ell(0.72, 0.16, 0.05, 0.035, mix(SAND_D, deep, 0.30))
    t.ell(0.72, 0.16, 0.03, 0.020, mix(col, light, 0.35))
    for (fu, fv) in ((0.04, 0.04), (0.96, 0.04), (0.04, 0.96), (0.96, 0.96)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, deep)


'''

NEW_FILLCAPS = '''def paint_fillcaps(t, col, rng):
    # GROUND-PASS-7: 3 clean value bands, crisp pad seams, 4 caps, bolts.
    light = mix(col, (156, 168, 180), 0.42)
    dark = mix(col, (22, 28, 34), 0.42)
    deep = mix(col, (14, 18, 22), 0.55)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for v in (0.25, 0.75):
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.35), 1.2)
    for u in (0.33, 0.67):
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.30), 1.0)
    for cu in (0.2, 0.4, 0.6, 0.8):
        cv = 0.5
        t.ell(cu + 0.004, cv + 0.010, 0.058, 0.175, mix(deep, col, 0.25))
        t.ell(cu, cv, 0.054, 0.165, RUST)
        t.ell(cu, cv, 0.046, 0.145, mix(col, (110, 122, 136), 0.35))
        t.ell(cu - 0.006, cv - 0.030, 0.036, 0.100, mix(col, light, 0.42))
        t.ring(cu, cv, 0.040, 0.128, deep, 1.6, 24)
        t.ell(cu, cv, 0.014, 0.045, mix(col, RUST, 0.45))
        t.ell(cu, cv, 0.007, 0.022, deep)
        t.line([(cu - 0.030, cv + 0.030), (cu + 0.030, cv + 0.030)], deep, 1.4)
    for (fu, fv) in ((0.04, 0.06), (0.96, 0.06), (0.04, 0.94), (0.96, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(H("#56606A"), (200, 208, 214), 0.35))


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_apron", NEW_APRON), ("paint_island", NEW_ISLAND),
                         ("paint_sandbags", NEW_SANDBAGS), ("paint_fillcaps", NEW_FILLCAPS)):
        s = t.index("def " + fname + "(")
        e = t.find("\ndef ", s + 5)
        if e == -1:
            raise SystemExit("ERROR next def missing after " + fname)
        t = t[:s] + newfn + t[e + 1:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# ---------------- spec rows + budget ----------------------------------------
t = read(SPEC)
if "GROUND-PASS-7-redrock-fuel" not in t:
    reps = [
        ("| RedrockFuel_Apron | concrete apron slab with cracks | 24 × 0.2 × 16 | 0, 0.1, 0 | #B4B2A6 + #7A756C cracks + #56606A oil | 160 | hull |",
         "| RedrockFuel_Apron | concrete apron slab with 5 raised expansion joint strips | 24 × 0.24 × 16 | 0, 0.12, 0 | #B4B2A6 + #7A756C cracks + #56606A oil | 220 | hull |"),
        ("| RedrockFuel_Island_0 | flat concrete pump island (hazard painted on sides) | 0.8 × 0.24 × 3 | -4.2, 0.32, 0 | #B4B2A6 + #E8A43A hazard paint | 120 | hull |",
         "| RedrockFuel_Island_0 | concrete pump island with 2 raised end kerbs | 0.8 × 0.30 × 3 | -4.2, 0.35, 0 | #B4B2A6 + #E8A43A hazard paint | 144 | hull |"),
        ("| RedrockFuel_Island_1 | flat concrete pump island (hazard painted on sides) | 0.8 × 0.24 × 3 | 4.2, 0.32, 0 | #B4B2A6 + #E8A43A hazard paint | 120 | hull |",
         "| RedrockFuel_Island_1 | concrete pump island with 2 raised end kerbs | 0.8 × 0.30 × 3 | 4.2, 0.35, 0 | #B4B2A6 + #E8A43A hazard paint | 144 | hull |"),
        ("| RedrockFuel_Sandbags_A | stacked sandbags | 3 × 0.5 × 0.6 | -8, 0.45, -6.5 | #B59E78 + #7C6A4E | 160 | hull |",
         "| RedrockFuel_Sandbags_A | stacked sandbags with 2 raised tie straps | 3 × 0.54 × 0.6 | -8, 0.47, -6.5 | #B59E78 + #7C6A4E | 184 | hull |"),
        ("| RedrockFuel_Sandbags_B | stacked sandbags | 2.4 × 0.5 × 0.6 | 2, 0.45, -7.4 | #B59E78 + #7C6A4E | 160 | hull |",
         "| RedrockFuel_Sandbags_B | stacked sandbags with 2 raised tie straps | 2.4 × 0.54 × 0.6 | 2, 0.47, -7.4 | #B59E78 + #7C6A4E | 184 | hull |"),
        ("| RedrockFuel_FillCaps | steel fill-cap pad (4 round tank caps painted on top) | 2.8 × 0.12 × 1 | 0, 0.26, 6.8 | #56606A + #A6512A rust | 100 | hull |",
         "| RedrockFuel_FillCaps | steel fill-cap pad with 2 raised end lips (4 round tank caps painted on top) | 2.8 × 0.18 × 1 | 0, 0.29, 6.8 | #56606A + #A6512A rust | 124 | hull |"),
        ("paint tris 4988 / cap 6000; ink tris 4988; total 9976 / cap 20000",
         "paint tris 5168 / cap 6000; ink tris 5168; total 10336 / cap 20000"),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-7-redrock-fuel -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README counts ---------------------------------------------
t = read(README)
if "GROUND-PASS-7-redrock-fuel" not in t:
    reps = [
        ("28-part, 4,988-tri budget", "28-part, 5,168-tri budget"),
        ("| 4,988 | 4,988 | 9,976 | 28/28 | 0 | 0 | 2 | 1024 |",
         "| 5,168 | 5,168 | 10,336 | 28/28 | 0 | 0 | 2 | 1024 |"),
        ("`Apron` 160\n  (concrete slab 24 x 0.2 x 16 m with edge grooves)",
         "`Apron` 220\n  (concrete slab 24 x 0.24 x 16 m with 5 raised expansion joint strips)"),
        ("`Island_0/1`\n  120 each = 240 (flat 0.8 x 0.24 x 3 m blocks, bottom y 0.20, top y 0.44,\n  hazard painted on the sides)",
         "`Island_0/1`\n  144 each = 288 (0.8 x 0.30 x 3 m blocks with 2 raised end kerbs, bottom y 0.20,\n  top y 0.50, hazard painted on the sides)"),
        ("`Sandbags_A` 160 (3 x 0.5 x 0.6 m), `Sandbags_B` 160 (2.4 x 0.5 x 0.6 m),\n  `FillCaps` 100 (2.8 x 0.12 x 1 m steel pad, 4 round caps painted on top).",
         "`Sandbags_A` 184 (3 x 0.54 x 0.6 m with 2 raised tie straps), `Sandbags_B` 184\n  (2.4 x 0.54 x 0.6 m with 2 raised tie straps), `FillCaps` 124 (2.8 x 0.18 x 1 m\n  steel pad with 2 raised end lips, 4 round caps painted on top)."),
        ("Total 4,988 = spec budget exactly", "Total 5,168 = spec budget exactly"),
        ("2,636\n  source verts, 4,988 ink tris", "2,756\n  source verts, 5,168 ink tris"),
        ("4,988-tri budget (all 28 parts hull)", "5,168-tri budget (all 28 parts hull)"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-7-redrock-fuel -->\n"
    write(README, t)
    print("patched:", README)

# ---------------- atlas rebuild + luma lift ---------------------------------
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy]
        l601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l601 < 42.0 or l709 < 42.0:
            k = int(math.ceil(max(42.0 - l601, 42.0 - l709)))
            px[xx, yy] = (min(255, r0 + k), min(255, g0 + k), min(255, b0 + k))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR atlas luma %.2f" % mn)

# ---------------- validate geometry / AABB / tris ---------------------------
spec_l = importlib.util.spec_from_file_location("redrock_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
mod = ast.Module(body=[fn["profile_pts"], fn["centroid"], fn["gen_prism"], fn["_region_box"], fn["_box_list"], fn["_roof_extras"], fn["build_geom"]], type_ignores=[])
ns = {"L": L, "math": math}
exec(compile(mod, BUILD, "exec"), ns)
for nm in ("Apron", "Island_0", "Island_1", "Sandbags_A", "Sandbags_B", "FillCaps"):
    p = L.PART_BY_NAME[nm]
    size, pos = p[2], p[3]
    allv, allf = ns["build_geom"](p)
    got = sum(len(f) - 2 for f in allf)
    if got != p[5]:
        raise SystemExit("ERROR %s tris %d != %d" % (nm, got, p[5]))
    for k in range(3):
        lo = min(v[k] for v in allv); hi = max(v[k] for v in allv)
        wlo = pos[k] - size[k] * 0.5; whi = pos[k] + size[k] * 0.5
        if abs(lo - wlo) > 1e-6 or abs(hi - whi) > 1e-6:
            raise SystemExit("ERROR %s axis %d AABB %.5f..%.5f != %.5f..%.5f"
                             % (nm, k, lo, hi, wlo, whi))
verts = 0; total = 0
for pp in L.PARTS:
    vs, fs = ns["build_geom"](pp)
    verts += len(vs); total += sum(len(f) - 2 for f in fs)
print("OK total paint tris", total, "src verts", verts)
if total != NEW_T:
    raise SystemExit("ERROR total paint tris %d != %d" % (total, NEW_T))
print("done")
