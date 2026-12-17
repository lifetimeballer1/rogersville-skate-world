"""WALLS / TRIM pass for redrock-fuel (branch model/redrock-fuel).

Run from the repo worktree root:
    python models/fixpass/redrock-fuel/apply6_walls.py

WALLS/TRIM only: Kiosk_Body gets 4 raised corner boards, Columns get base and
top collars, Pumps get raised top caps, Pylon_Pole gets a base collar,
Pylon_Sign gets 4 raised corner caps. Clean paint for kiosk, pump, pylon sign,
column and pole tiles (3 value bands, crisp seams, fasteners; no hatch, blobs
or wear).
Sync all tri counts 4688 -> 4988, spec rows and README counts.
Idempotent marker WALLS-PASS-6-redrock-fuel.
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
MARKER = "# WALLS-PASS-6-redrock-fuel"
OLD_T = 4688
NEW_T = 4988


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


# ---------------- layout: rows + wall_extras helper + totals ----------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    reps = [
        ('    ("Kiosk_Body", "Paint", (5.0, 2.8, 4.0), (9.0, 1.6, 0.0), "#8C7A64", 520, "prism",',
         '    ("Kiosk_Body", "Paint", (5.12, 2.8, 4.12), (9.0, 1.6, 0.0), "#8C7A64", 568, "prism",'),
        ('    ("Pylon_Pole", "Paint", (0.3, 3.0, 0.3), (-11.0, 1.7, -7.0), "#6A5040", 48, "prism",',
         '    ("Pylon_Pole", "Paint", (0.38, 3.0, 0.38), (-11.0, 1.7, -7.0), "#6A5040", 60, "prism",'),
        ('    ("Pylon_Sign", "Paint", (1.6, 1.6, 0.2), (-11.0, 4.0, -7.0), "#984436", 140, "prism",',
         '    ("Pylon_Sign", "Paint", (1.64, 1.6, 0.24), (-11.0, 4.0, -7.0), "#984436", 188, "prism",'),
    ]
    for i in range(6):
        x = (-7.5, 0.0, 7.5)[i // 2]
        z = (-4.5, 4.5)[i % 2]
        nm = "Column_%d%d" % (i // 2, i % 2)
        reps.append((f'    ("{nm}", "Paint", SIZE_COL, ({x}, 2.475, {z}), "#8B939C", 90, "prism",',
                     f'    ("{nm}", "Paint", (0.38, 4.55, 0.38), ({x}, 2.475, {z}), "#8B939C", 114, "prism",'))
    for i in range(4):
        x = (-4.2, 4.2)[i // 2]
        z = (-0.8, 0.8)[i % 2]
        nm = "Pump_%d%d" % (i // 2, i % 2)
        reps.append((f'    ("{nm}", "Paint", PUMP_SIZE, ({x}, 1.39, {z}), "#56606A", 260, "prism",',
                     f'    ("{nm}", "Paint", (0.74, 1.98, 0.54), ({x}, 1.43, {z}), "#56606A", 272, "prism",'))
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout row anchor missing: " + old[:50])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    HELPER = '''

# WALLS-PASS-6-redrock-fuel: corner boards, collars, pump caps, sign caps.
def wall_extras(name):
    boxes = []
    if name == "Kiosk_Body":
        for sx in (-1, 1):
            for sz in (-1, 1):
                x0 = 6.44 if sx < 0 else 11.44
                x1 = 6.56 if sx < 0 else 11.56
                z0 = -2.06 if sz < 0 else 1.94
                z1 = -1.94 if sz < 0 else 2.06
                boxes.append((x0, x1, 0.20, 3.00, z0, z1))
    elif name.startswith("Column_"):
        cx = (-7.5, 0.0, 7.5)[int(name[-2])]
        cz = (-4.5, 4.5)[int(name[-1])]
        boxes = [
            (cx - 0.19, cx + 0.19, 0.20, 0.32, cz - 0.19, cz + 0.19),
            (cx - 0.19, cx + 0.19, 4.63, 4.75, cz - 0.19, cz + 0.19),
        ]
    elif name.startswith("Pump_"):
        cx = (-4.2, 4.2)[int(name[-2])]
        cz = (-0.8, 0.8)[int(name[-1])]
        boxes = [(cx - 0.37, cx + 0.37, 2.34, 2.42, cz - 0.27, cz + 0.27)]
    elif name == "Pylon_Pole":
        boxes = [(-11.19, -10.81, 0.20, 0.32, -7.19, -6.81)]
    elif name == "Pylon_Sign":
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0 = -11.82 if sx < 0 else -10.30
                x1 = -11.70 if sx < 0 else -10.18
                y0 = 3.20 if sy < 0 else 4.68
                y1 = 3.32 if sy < 0 else 4.80
                boxes.append((x0, x1, y0, y1, -7.12, -6.88))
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
    t = t.replace("9376", "9976")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: base special-cases + wall extras ----------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old_base = '''        elif name == "Kiosk_SideWin":
            vs, fs = gen_prism(prm, (6.43, pos[1], pos[2]), (0.14, 1.2, 1.2))
        else:
'''
    new_base = '''        elif name == "Kiosk_SideWin":
            vs, fs = gen_prism(prm, (6.43, pos[1], pos[2]), (0.14, 1.2, 1.2))
        elif name == "Kiosk_Body":
            vs, fs = gen_prism(prm, pos, (5.0, 2.8, 4.0))
        elif name.startswith("Column_"):
            vs, fs = gen_prism(prm, pos, (0.32, 4.55, 0.32))
        elif name.startswith("Pump_"):
            vs, fs = gen_prism(prm, (pos[0], 1.39, pos[2]), (0.7, 1.9, 0.5))
        elif name == "Pylon_Pole":
            vs, fs = gen_prism(prm, pos, (0.3, 3.0, 0.3))
        elif name == "Pylon_Sign":
            vs, fs = gen_prism(prm, pos, (1.6, 1.6, 0.2))
        else:
'''
    if crlf(old_base, t) not in t:
        raise SystemExit("ERROR build base anchor missing")
    t = t.replace(crlf(old_base, t), crlf(new_base, t), 1)
    old_tail = '''        ev, ef = L.door_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    new_tail = '''        ev, ef = L.door_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = L.wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    if crlf(old_tail, t) not in t:
        raise SystemExit("ERROR build extras tail anchor missing")
    t = t.replace(crlf(old_tail, t), crlf(new_tail, t), 1)
    for old_c in ("4556", "4688"):
        t = t.replace(old_c, "4988")
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------- paint: clean kiosk, pump, pylon sign, column, pole --------
NEW_KIOSK = '''def paint_kiosk(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp siding, red band, scorch.
    light = mix(col, (230, 214, 188), 0.42)
    dark = mix(col, SCORCH, 0.42)
    deep = mix(SCORCH, (12, 12, 12), 0.45)
    red = H("#984436")
    red_d = mix(red, SCORCH, 0.40)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for i in range(1, 32):
        v = i / 32.0
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.35), 0.9)
        t.line([(0.0, v - 0.007), (1.0, v - 0.007)], mix(col, light, 0.35), 0.7)
    t.rect(0.0, 0.085, 1.0, 0.235, red)
    t.rect(0.0, 0.085, 1.0, 0.110, mix(red, light, 0.28))
    t.rect(0.0, 0.210, 1.0, 0.235, red_d)
    t.line([(0.0, 0.085), (1.0, 0.085)], deep, 1.5)
    t.line([(0.0, 0.235), (1.0, 0.235)], deep, 1.5)
    t.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.075), (0.62, 0.055), (0.30, 0.090), (0.0, 0.060)], SCORCH)
    t.poly([(0.80, 0.0), (1.0, 0.0), (1.0, 0.46), (0.92, 0.38), (0.86, 0.24), (0.82, 0.10)], SCORCH)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(H("#56606A"), (200, 208, 214), 0.35))


'''

NEW_PUMP = '''def paint_pump(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp seams, blank dial, fasteners.
    light = mix(col, (156, 170, 184), 0.42)
    dark = mix(col, (24, 30, 36), 0.42)
    deep = mix(col, (14, 18, 22), 0.55)
    st_l = mix(H("#56606A"), (200, 208, 214), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 0.06, 1.0, mix(dark, deep, 0.30))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(dark, deep, 0.40))
    for v in (0.42, 0.45, 0.88, 0.92):
        t.line([(0.03, v), (0.97, v)], mix(dark, deep, 0.30), 1.2)
    t.rect(0.07, 0.165, 0.93, 0.415, mix(DIAL, col, 0.35))
    t.rect(0.10, 0.185, 0.90, 0.396, DIAL)
    t.rect(0.10, 0.185, 0.90, 0.245, mix(DIAL, (252, 246, 232), 0.45))
    t.rect(0.10, 0.335, 0.90, 0.396, mix(DIAL, SAND_D, 0.36))
    t.line([(0.10, 0.185), (0.90, 0.185)], deep, 1.8)
    t.line([(0.10, 0.396), (0.90, 0.396)], deep, 1.8)
    t.line([(0.10, 0.185), (0.10, 0.396)], deep, 1.8)
    t.line([(0.90, 0.185), (0.90, 0.396)], deep, 1.8)
    t.line([(0.07, 0.165), (0.93, 0.165)], mix(RUST, col, 0.30), 1.2)
    t.line([(0.07, 0.415), (0.93, 0.415)], mix(RUST, col, 0.30), 1.2)
    for (fu, fv) in ((0.08, 0.06), (0.92, 0.06), (0.08, 0.94), (0.92, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, st_l)


'''

NEW_SIGN = '''def paint_pylon_sign(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp frame, blank panel, fasteners.
    light = mix(col, BRICK_L, 0.62)
    dark = mix(col, BRICK_D, 0.62)
    deep = mix(BRICK_D, (34, 14, 10), 0.50)
    panel = CREAM
    p_light = mix(CREAM, (252, 246, 232), 0.42)
    p_dark = mix(SAND_D, CREAM, 0.38)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 1.0, col)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, BRICK_D, 0.30))
    t.rect(0.0, 0.92, 1.0, 1.0, mix(col, BRICK_D, 0.40))
    t.rect(0.0, 0.0, 0.08, 1.0, mix(col, light, 0.20))
    t.rect(0.92, 0.0, 1.0, 1.0, mix(col, BRICK_D, 0.32))
    t.rect(0.14, 0.14, 0.86, 0.86, panel)
    t.rect(0.14, 0.14, 0.86, 0.30, p_light)
    t.rect(0.14, 0.70, 0.86, 0.86, p_dark)
    t.poly([(0.14, 0.14), (0.30, 0.14), (0.14, 0.30)], p_light)
    t.line([(0.14, 0.14), (0.86, 0.14)], deep, 1.8)
    t.line([(0.14, 0.86), (0.86, 0.86)], deep, 1.8)
    t.line([(0.14, 0.14), (0.14, 0.86)], deep, 1.8)
    t.line([(0.86, 0.14), (0.86, 0.86)], deep, 1.8)
    t.line([(0.125, 0.125), (0.875, 0.125)], mix(light, (255, 240, 220), 0.30), 1.2)
    t.line([(0.125, 0.125), (0.125, 0.875)], mix(light, (255, 240, 220), 0.25), 1.1)
    for (fu, fv) in ((0.04, 0.04), (0.96, 0.04), (0.04, 0.96), (0.96, 0.96)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(light, (255, 240, 220), 0.30))


'''

NEW_COLUMN = '''def paint_column(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp shaft shading, bolts.
    light = mix(col, (226, 232, 238), 0.42)
    dark = mix(col, (46, 54, 64), 0.40)
    deep = mix(col, (28, 34, 42), 0.52)
    st_l = mix(col, light, 0.55)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 0.10, 1.0, mix(dark, deep, 0.30))
    t.rect(0.10, 0.0, 0.26, 1.0, mix(col, light, 0.25))
    t.rect(0.88, 0.0, 1.0, 1.0, mix(dark, deep, 0.42))
    t.rect(0.0, 0.0, 1.0, 0.06, mix(dark, deep, 0.35))
    t.rect(0.0, 0.06, 1.0, 0.085, mix(col, light, 0.30))
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, OIL, 0.35))
    for uu in (0.30, 0.50, 0.70):
        t.ell(uu, 0.50, 0.035, 0.018, deep)
        t.ell(uu - 0.006, 0.494, 0.014, 0.008, st_l)


'''

NEW_POLE = '''def paint_pole(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp grain lines, bracket notches.
    light = mix(col, THRESH, 0.58)
    dark = mix(col, SCORCH, 0.48)
    deep = mix(SCORCH, (12, 10, 8), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(4):
        u = 0.18 + k * 0.21
        t.line([(u, 0.04), (u + 0.02, 0.96)], mix(col, deep, 0.30), 1.2)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, THRESH, 0.30))
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.40))
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    for v in (0.12, 0.16):
        t.line([(0.05, v), (0.95, v)], deep, 1.4)
    for (fu, fv) in ((0.50, 0.06), (0.50, 0.94)):
        t.rect(fu - 0.05, fv - 0.012, fu + 0.05, fv + 0.012, deep)
        t.rect(fu - 0.03, fv - 0.006, fu + 0.03, fv + 0.006, mix(H("#56606A"), (200, 208, 214), 0.35))


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_kiosk", NEW_KIOSK), ("paint_pump", NEW_PUMP),
                         ("paint_pylon_sign", NEW_SIGN), ("paint_column", NEW_COLUMN),
                         ("paint_pole", NEW_POLE)):
        s = t.index("def " + fname + "(")
        if fname == "paint_pylon_sign":
            e = t.find("\n\nPANE_V = [", s + 5)
            if e == -1:
                raise SystemExit("ERROR PANE_V anchor missing after " + fname)
            t = t[:s] + newfn + t[e + 2:]
        else:
            e = t.find("\ndef ", s + 5)
            if e == -1:
                raise SystemExit("ERROR next def missing after " + fname)
            t = t[:s] + newfn + t[e + 1:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# ---------------- spec rows + budget ----------------------------------------
t = read(SPEC)
if "WALLS-PASS-6-redrock-fuel" not in t:
    reps = [
        ("| RedrockFuel_Kiosk_Body | fire-damaged kiosk box, flat walls | 5 × 2.8 × 4 | 9, 1.6, 0 | #8C7A64 + #2E2E2C scorch + #984436 | 520 | hull |",
         "| RedrockFuel_Kiosk_Body | fire-damaged kiosk box with 4 raised corner boards | 5.12 × 2.8 × 4.12 | 9, 1.6, 0 | #8C7A64 + #2E2E2C scorch + #984436 | 568 | hull |"),
        ("| RedrockFuel_Pylon_Pole | pylon pole (stops under the sign at y 3.2) | 0.3 × 3 × 0.3 | -11, 1.7, -7 | #6A5040 | 48 | hull |",
         "| RedrockFuel_Pylon_Pole | pylon pole with raised base collar | 0.38 × 3 × 0.38 | -11, 1.7, -7 | #6A5040 | 60 | hull |"),
        ("| RedrockFuel_Pylon_Sign | blank price pylon sign | 1.6 × 1.6 × 0.2 | -11, 4, -7 | #984436 + #D6C3A3 faded panel | 140 | hull |",
         "| RedrockFuel_Pylon_Sign | blank price pylon sign with 4 raised corner caps | 1.64 × 1.6 × 0.24 | -11, 4, -7 | #984436 + #D6C3A3 faded panel | 188 | hull |"),
        ("paint tris 4688 / cap 6000; ink tris 4688; total 9376 / cap 20000",
         "paint tris 4988 / cap 6000; ink tris 4988; total 9976 / cap 20000"),
    ]
    for i in range(6):
        x = (-7.5, 0.0, 7.5)[i // 2]
        z = (-4.5, 4.5)[i % 2]
        nm = "Column_%d%d" % (i // 2, i % 2)
        reps.append((f"| RedrockFuel_{nm} | pump column | 0.32 × 4.55 × 0.32 | {x:g}, 2.475, {z:g} | #8B939C + rust paint | 90 | hull |",
                     f"| RedrockFuel_{nm} | pump column with base and top collars | 0.38 × 4.55 × 0.38 | {x:g}, 2.475, {z:g} | #8B939C + rust paint | 114 | hull |"))
    for i in range(4):
        x = (-4.2, 4.2)[i // 2]
        z = (-0.8, 0.8)[i % 2]
        nm = "Pump_%d%d" % (i // 2, i % 2)
        reps.append((f"| RedrockFuel_{nm} | old fuel pump, blank dial | 0.7 × 1.9 × 0.5 | {x:g}, 1.39, {z:g} | #56606A + #B8664F rust + #D6C3A3 blank dial | 260 | hull |",
                     f"| RedrockFuel_{nm} | old fuel pump with raised top cap, blank dial | 0.74 × 1.98 × 0.54 | {x:g}, 1.43, {z:g} | #56606A + #B8664F rust + #D6C3A3 blank dial | 272 | hull |"))
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-6-redrock-fuel -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README counts ---------------------------------------------
t = read(README)
if "WALLS-PASS-6-redrock-fuel" not in t:
    reps = [
        ("28-part, 4,688-tri budget", "28-part, 4,988-tri budget"),
        ("| 4,688 | 4,688 | 9,376 | 28/28 | 0 | 0 | 2 | 1024 |",
         "| 4,988 | 4,988 | 9,976 | 28/28 | 0 | 0 | 2 | 1024 |"),
        ("6 `Column_00..21` 90 each = 540 (0.32 x 4.55 x 0.32 m 15-gon\n  steel columns with top collar on the apron and canopy underside)",
         "6 `Column_00..21` 114 each = 684 (0.38 x 4.55 x 0.38 m 15-gon\n  steel columns with raised base and top collars on the apron and canopy underside)"),
        ("4 `Pump_00/01/10/11` 260 each = 1,040 (0.7 x\n  1.9 x 0.5 m old pumps on the island tops with recessed blank dial band)",
         "4 `Pump_00/01/10/11` 272 each = 1,088 (0.74 x\n  1.98 x 0.54 m old pumps on the island tops with recessed blank dial band and raised top cap)"),
        ("`Kiosk_Body` 520 (flat-walled 5 x 2.8 x 4 m fire-damaged box)",
         "`Kiosk_Body` 568 (5.12 x 2.8 x 4.12 m fire-damaged box with 4 raised corner boards)"),
        ("`Pylon_Pole` 48 (0.3 x 3.0 x 0.3 m, stops at y 3.2 under the sign)",
         "`Pylon_Pole` 60 (0.38 x 3.0 x 0.38 m, stops at y 3.2 under the sign, raised base collar)"),
        ("`Pylon_Sign`\n  140 (1.6 x 1.6 x 0.2 m framed recessed blank panel, y 3.2..4.8)",
         "`Pylon_Sign`\n  188 (1.64 x 1.6 x 0.24 m framed recessed blank panel, y 3.2..4.8, 4 raised corner caps)"),
        ("Total 4,688 = spec budget exactly", "Total 4,988 = spec budget exactly"),
        ("2,436\n  source verts, 4,688 ink tris", "2,636\n  source verts, 4,988 ink tris"),
        ("4,688-tri budget (all 28 parts hull)", "4,988-tri budget (all 28 parts hull)"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-6-redrock-fuel -->\n"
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
for nm in ["Kiosk_Body", "Pylon_Pole", "Pylon_Sign"] + \
          ["Column_%d%d" % (i // 2, i % 2) for i in range(6)] + \
          ["Pump_%d%d" % (i // 2, i % 2) for i in range(4)]:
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
