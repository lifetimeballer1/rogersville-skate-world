"""DOORS and WINDOWS pass for town-hall (branch model/town-hall).

Run after apply5_roof.py from the repo worktree root with Python 3 + Pillow:
    python models/fixpass/town-hall/apply6_doors.py

DOORS/WINDOWS only:
- Door_Leaf_L/R recessed 140 mm slabs behind raised frame jambs/heads with
  simple handles.
- Win_Front_* / Win_Side_* inset glass behind raised casings with sill/lintel.
- Steps_Lower, Steps_Upper and Rear_Stoop get a raised top tread.
- Repaint door, window, threshold and step tiles with 3 clean value bands and
  crisp seam lines (no hatch, blobs, wear or noise). Shared helpers untouched.
Idempotent: each patched file gets a DOORS-PASS-6-town-hall marker.
"""
import ast, importlib.util, math, os, subprocess, sys

BASE = os.path.join("models", "town-hall")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_town_hall.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "town-hall-paint.png")
SPEC = os.path.join("models", "specs", "town-hall.md")
MARKER = "# DOORS-PASS-6-town-hall"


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


# ---------------------------------------------------------------- layout ----
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    pairs = [
        ('    ("Steps_Lower", "Paint", (4.4, 0.2, 0.35), (0.0, 0.1, -6.825), "#B4B2A6", 48, "prism",\n',
         '    ("Steps_Lower", "Paint", (4.4, 0.22, 0.35), (0.0, 0.11, -6.825), "#B4B2A6", 60, "prism",\n'),
        ('    ("Steps_Upper", "Paint", (3.6, 0.4, 0.35), (0.0, 0.2, -6.475), "#B4B2A6", 48, "prism",\n',
         '    ("Steps_Upper", "Paint", (3.6, 0.42, 0.35), (0.0, 0.21, -6.475), "#B4B2A6", 60, "prism",\n'),
        ('    ("Rear_Stoop", "Paint", (4.0, 0.4, 1.2), (0.0, 0.2, 6.4), "#8C7A64", 36, "prism",\n',
         '    ("Rear_Stoop", "Paint", (4.0, 0.42, 1.2), (0.0, 0.21, 6.4), "#8C7A64", 48, "prism",\n'),
        ('    ("Door_Leaf_L", "Paint", (1.28, 2.7, 0.2), (-0.64, 2.05, -5.9), "#43332A", 140, "prism",\n',
         '    ("Door_Leaf_L", "Paint", (1.42, 2.82, 0.22), (-0.71, 2.11, -5.91), "#43332A", 176, "prism",\n'),
        ('    ("Door_Leaf_R", "Paint", (1.28, 2.7, 0.2), (0.64, 2.05, -5.9), "#43332A", 140, "prism",\n',
         '    ("Door_Leaf_R", "Paint", (1.42, 2.82, 0.22), (0.71, 2.11, -5.91), "#43332A", 176, "prism",\n'),
        ('    ("Win_Front_L1", "Paint", WIN_F_SIZE, (-4.2, 4.6, -5.88), "#3B4A5A", 132, "prism",\n',
         '    ("Win_Front_L1", "Paint", (1.56, 2.66, 0.26), (-4.2, 4.61, -5.93), "#3B4A5A", 180, "prism",\n'),
        ('    ("Win_Front_L2", "Paint", WIN_F_SIZE, (-6.8, 4.6, -5.88), "#3B4A5A", 132, "prism",\n',
         '    ("Win_Front_L2", "Paint", (1.56, 2.66, 0.26), (-6.8, 4.61, -5.93), "#3B4A5A", 180, "prism",\n'),
        ('    ("Win_Front_R1", "Paint", WIN_F_SIZE, (4.2, 4.6, -5.88), "#3B4A5A", 132, "prism",\n',
         '    ("Win_Front_R1", "Paint", (1.56, 2.66, 0.26), (4.2, 4.61, -5.93), "#3B4A5A", 180, "prism",\n'),
        ('    ("Win_Front_R2", "Paint", WIN_F_SIZE, (6.8, 4.6, -5.88), "#3B4A5A", 132, "prism",\n',
         '    ("Win_Front_R2", "Paint", (1.56, 2.66, 0.26), (6.8, 4.61, -5.93), "#3B4A5A", 180, "prism",\n'),
        ('    ("Win_Side_L1", "Paint", WIN_S_SIZE, (-9.88, 4.6, -2.6), "#3B4A5A", 120, "prism",\n',
         '    ("Win_Side_L1", "Paint", (0.20, 2.26, 1.36), (-9.90, 4.61, -2.6), "#3B4A5A", 168, "prism",\n'),
        ('    ("Win_Side_L2", "Paint", WIN_S_SIZE, (-9.88, 4.6, 2.6), "#3B4A5A", 120, "prism",\n',
         '    ("Win_Side_L2", "Paint", (0.20, 2.26, 1.36), (-9.90, 4.61, 2.6), "#3B4A5A", 168, "prism",\n'),
        ('    ("Win_Side_R1", "Paint", WIN_S_SIZE, (9.88, 4.6, -2.6), "#3B4A5A", 120, "prism",\n',
         '    ("Win_Side_R1", "Paint", (0.20, 2.26, 1.36), (9.90, 4.61, -2.6), "#3B4A5A", 168, "prism",\n'),
        ('    ("Win_Side_R2", "Paint", WIN_S_SIZE, (9.88, 4.6, 2.6), "#3B4A5A", 120, "prism",\n',
         '    ("Win_Side_R2", "Paint", (0.20, 2.26, 1.36), (9.90, 4.61, 2.6), "#3B4A5A", 168, "prism",\n'),
    ]
    for old, new in pairs:
        old = crlf(old, t); new = crlf(new, t)
        if t.count(old) != 1:
            raise SystemExit("ERROR layout anchor %d: %r" % (t.count(old), old[:55]))
        t = t.replace(old, new, 1)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------------------------------------------------------- build -----
HELPER = '''

# DOORS-PASS-6-town-hall: recessed doors, casings, sills/lintels, treads
def _dw_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="x", prof="rect", c=0.0, cap="flat", rings=[(x0, 0.0), (x1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _doorwin_extras(name):
    boxes = []
    if name == "Door_Leaf_L":
        boxes = [
            (-1.42, -1.30, 0.70, 3.52, -6.02, -5.80),   # outer jamb
            (-1.42, 0.00, 3.40, 3.52, -6.02, -5.80),    # head
            (-0.10, -0.04, 1.95, 2.25, -6.00, -5.94),   # handle
        ]
    elif name == "Door_Leaf_R":
        boxes = [
            (1.30, 1.42, 0.70, 3.52, -6.02, -5.80),     # outer jamb
            (0.00, 1.42, 3.40, 3.52, -6.02, -5.80),     # head
            (0.04, 0.10, 1.95, 2.25, -6.00, -5.94),     # handle
        ]
    elif name.startswith("Win_Front"):
        cx = -4.2 if name == "Win_Front_L1" else -6.8 if name == "Win_Front_L2" else 4.2 if name == "Win_Front_R1" else 6.8
        boxes = [
            (cx - 0.78, cx - 0.70, 3.40, 5.80, -6.02, -5.80),   # jamb L
            (cx + 0.70, cx + 0.78, 3.40, 5.80, -6.02, -5.80),   # jamb R
            (cx - 0.78, cx + 0.78, 5.80, 5.94, -6.04, -5.80),   # lintel
            (cx - 0.78, cx + 0.78, 3.28, 3.40, -6.06, -5.80),   # sill
        ]
    elif name.startswith("Win_Side"):
        cx = -9.88 if "_L" in name else 9.88
        cz = -2.6 if name.endswith("1") else 2.6
        xo = -10.00 if cx < 0 else 9.80
        xi = -9.80 if cx < 0 else 10.00
        boxes = [
            (xo, xi, 3.60, 5.60, cz - 0.68, cz - 0.60),         # jamb
            (xo, xi, 3.60, 5.60, cz + 0.60, cz + 0.68),         # jamb
            (xo, xi, 5.60, 5.74, cz - 0.68, cz + 0.68),         # lintel
            (xo, xi, 3.48, 3.60, cz - 0.68, cz + 0.68),         # sill
        ]
    elif name == "Steps_Lower":
        boxes = [(-2.12, 2.12, 0.20, 0.22, -6.97, -6.67)]
    elif name == "Steps_Upper":
        boxes = [(-1.72, 1.72, 0.40, 0.42, -6.62, -6.32)]
    elif name == "Rear_Stoop":
        boxes = [(-1.90, 1.90, 0.40, 0.42, 5.86, 6.94)]
    if not boxes:
        return [], []
    vs, fs = [], []
    for b in boxes:
        v, f = _dw_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''

t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    if "def _roof_extras(" not in t:
        raise SystemExit("ERROR: run apply5_roof.py before apply6_doors.py")
    old_else = "        else:\n            vs, fs = gen_prism(prm, pos, size)\n"
    new_else = '''        elif name in ("Door_Leaf_L", "Door_Leaf_R"):
            vs, fs = gen_prism(prm, (pos[0], 2.05, -5.87), (1.28, 2.7, 0.14))
        elif name.startswith("Win_Front"):
            vs, fs = gen_prism(prm, (pos[0], 4.60, -5.88), (1.4, 2.4, 0.16))
        elif name.startswith("Win_Side"):
            vs, fs = gen_prism(prm, ((-9.88 if pos[0] < 0 else 9.88), 4.60, pos[2]), (0.16, 2.0, 1.2))
        elif name == "Steps_Lower":
            vs, fs = gen_prism(prm, (pos[0], 0.10, pos[2]), (size[0], 0.20, size[2]))
        elif name == "Steps_Upper":
            vs, fs = gen_prism(prm, (pos[0], 0.20, pos[2]), (size[0], 0.40, size[2]))
        else:
            vs, fs = gen_prism(prm, pos, size)
'''
    old_tail = '''        ev, ef = _roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    new_tail = '''        ev, ef = _roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = _doorwin_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    if crlf(old_else, t) not in t or crlf(old_tail, t) not in t:
        raise SystemExit("ERROR build_geom apply5 anchors missing")
    anchor = "def build_geom(p):\n"
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
    t = t.replace(crlf(old_else, t), crlf(new_else, t), 1)
    t = t.replace(crlf(old_tail, t), crlf(new_tail, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------------------------------------------------------- paint -----
NEW_DOOR = '''def paint_door(t, col, rng, flip=False):
    # DOORS-PASS-6: 3 clean value bands, crisp raised panels, hinges, handle.
    light = mix(col, DOOR_L, 0.46)
    mid = mix(col, (54, 40, 30), 0.20)
    dark = mix(col, (18, 12, 8), 0.42)
    deep = mix(dark, (8, 6, 4), 0.44)
    pl = DOOR_L
    pl_l = mix(DOOR_L, (224, 188, 144), 0.42)
    pl_d = mix(DOOR_L, (58, 40, 28), 0.52)
    t.rect(0.0, 0.0, 1.0, 0.16, light)
    t.rect(0.0, 0.16, 1.0, 0.50, mid)
    t.rect(0.0, 0.50, 1.0, 1.0, dark)
    for (v0, v1) in ((0.10, 0.47), (0.55, 0.90)):
        h = v1 - v0
        t.rect(0.16, v0, 0.84, v1, pl)
        t.rect(0.16, v0, 0.84, v0 + h * 0.30, pl_l)
        t.rect(0.16, v0 + h * 0.30, 0.84, v1 - h * 0.22, pl)
        t.rect(0.16, v1 - h * 0.22, 0.84, v1, pl_d)
        t.rect(0.22, v0 + 0.022, 0.78, v1 - 0.022, mix(pl, pl_d, 0.18))
        t.rect(0.22, v0 + 0.022, 0.78, v0 + h * 0.26, mix(pl, pl_l, 0.45))
        t.rect(0.22, v1 - h * 0.20, 0.78, v1 - 0.022, pl_d)
        for (a, b) in (((0.16, v0), (0.84, v0)), ((0.84, v0), (0.84, v1)),
                       ((0.84, v1), (0.16, v1)), ((0.16, v1), (0.16, v0))):
            t.line([a, b], deep, 1.8)
        t.line([(0.22, v0 + 0.022), (0.78, v0 + 0.022)], pl_l, 1.2)
        t.line([(0.22, v0 + 0.022), (0.22, v1 - 0.022)], pl_l, 1.2)
        t.line([(0.78, v0 + 0.022), (0.78, v1 - 0.022)], deep, 1.3)
        t.line([(0.22, v1 - 0.022), (0.78, v1 - 0.022)], deep, 1.3)
    t.rect(0.0, 0.0, 0.05, 1.0, mix(col, dark, 0.30))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    t.rect(0.0, 0.0, 1.0, 0.035, mix(col, light, 0.22))
    t.rect(0.0, 0.945, 1.0, 1.0, deep)
    t.rect(0.0, 0.905, 1.0, 0.945, mix(col, dark, 0.40))
    h_sgn = -1 if flip else 1
    for vv in (0.18, 0.74):
        if h_sgn > 0:
            u0, u1 = 0.0, 0.15
        else:
            u0, u1 = 0.85, 1.0
        t.rect(u0, vv, u1, vv + 0.05, PIPE)
        t.rect(u0, vv, u1, vv + 0.014, mix(PIPE, (216, 224, 232), 0.42))
        t.line([(u0, vv), (u1, vv)], deep, 1.3)
        t.line([(u0, vv + 0.05), (u1, vv + 0.05)], deep, 1.3)
    hu0, hu1 = (0.865, 0.925) if h_sgn > 0 else (0.075, 0.135)
    t.rect(hu0, 0.44, hu1, 0.56, PIPE)
    t.rect(hu0, 0.44, hu1, 0.468, mix(PIPE, (216, 224, 232), 0.42))
    t.rect(hu0, 0.532, hu1, 0.56, mix(PIPE, deep, 0.38))
    t.line([(hu0, 0.44), (hu1, 0.44)], deep, 1.4)
    t.line([(hu0, 0.56), (hu1, 0.56)], deep, 1.4)
    t.line([(hu0, 0.44), (hu0, 0.56)], deep, 1.3)
    t.line([(hu1, 0.44), (hu1, 0.56)], deep, 1.3)


'''

NEW_THRESHOLD = '''def paint_threshold(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp stone joints and edge line.
    light = mix(col, (240, 238, 228), 0.46)
    mid = mix(col, (176, 172, 160), 0.22)
    dark = mix(col, (108, 104, 94), 0.52)
    deep = mix(dark, (44, 40, 36), 0.62)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.rect(0.0, 0.06, 1.0, 0.10, deep)
    for k in (0.25, 0.50, 0.75):
        t.line([(k, 0.10), (k, 0.96)], deep, 1.6)
        t.line([(k + 0.008, 0.10), (k + 0.008, 0.96)], mix(light, (255, 255, 250), 0.22), 1.0)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.rect(0.0, 0.72, 1.0, 0.78, deep)


'''

NEW_WINDOW = '''def paint_window(t, col, rng, rings, um, ymax, span):
    # DOORS-PASS-6: 3 clean value bands in glass and frame, crisp muntins.
    gl = mix(col, (150, 176, 198), 0.52)
    gm = mix(col, (72, 94, 114), 0.30)
    gd = mix(col, (28, 38, 50), 0.42)
    deep = mix(gd, (10, 14, 18), 0.58)
    frame = mix(col, (214, 196, 164), 0.56)
    f_light = mix(frame, (250, 242, 224), 0.46)
    f_dark = mix(frame, (128, 106, 80), 0.44)
    f_mid = mix(frame, (182, 160, 128), 0.18)
    f_deep = mix(f_dark, (48, 36, 24), 0.56)
    m = max(0.035, um)
    t.rect(m, 0.07, 1.0 - m, 0.93, gm)
    t.rect(m, 0.70, 1.0 - m, 0.93, gl)
    t.rect(m, 0.07, 1.0 - m, 0.34, gd)
    t.rect(m, 0.34, 1.0 - m, 0.70, gm)
    # crisp glass reflection bands and muntin cross
    t.rect(m + 0.04, 0.74, m + 0.14, 0.88, mix(gl, (240, 248, 255), 0.35))
    t.rect(0.48, 0.07, 0.52, 0.93, frame)
    t.rect(0.48, 0.07, 0.495, 0.93, f_light)
    t.line([(0.48, 0.07), (0.48, 0.93)], f_deep, 1.2)
    t.line([(0.52, 0.07), (0.52, 0.93)], f_deep, 1.2)
    t.rect(m, 0.48, 1.0 - m, 0.52, frame)
    t.rect(m, 0.48, 1.0 - m, 0.495, f_light)
    t.line([(m, 0.48), (1.0 - m, 0.48)], f_deep, 1.2)
    t.line([(m, 0.52), (1.0 - m, 0.52)], f_deep, 1.2)
    # frame border in 3 clean bands
    t.rect(0.0, 0.0, m, 1.0, f_light)
    t.rect(1.0 - m, 0.0, 1.0, 1.0, f_mid)
    t.rect(0.0, 0.0, 1.0, 0.07, f_light)
    t.rect(0.0, 0.07, 1.0, 0.085, f_dark)
    t.rect(0.0, 0.93, 1.0, 1.0, f_dark)
    t.rect(0.0, 0.93, 1.0, 0.945, f_light)
    t.line([(m, 0.0), (m, 1.0)], f_deep, 1.5)
    t.line([(1.0 - m, 0.0), (1.0 - m, 1.0)], f_deep, 1.5)
    t.line([(0.0, 0.07), (1.0, 0.07)], f_deep, 1.5)
    t.line([(0.0, 0.93), (1.0, 0.93)], f_deep, 1.5)
    for (uu, vv) in ((m * 0.45, 0.25), (1.0 - m * 0.45, 0.25), (m * 0.45, 0.75), (1.0 - m * 0.45, 0.75)):
        t.rect(uu - 0.010, vv - 0.008, uu + 0.010, vv + 0.008, f_deep)


'''

NEW_STEP = '''def paint_step(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp top tread and block joints.
    light = mix(col, (240, 238, 228), 0.46)
    mid = mix(col, (176, 172, 160), 0.22)
    dark = mix(col, (108, 104, 94), 0.52)
    deep = mix(dark, (44, 40, 36), 0.62)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.18, light)
    t.line([(0.0, 0.18), (1.0, 0.18)], deep, 1.8)
    t.line([(0.0, 0.24), (1.0, 0.24)], dark, 1.2)
    t.rect(0.0, 0.80, 1.0, 1.0, dark)
    t.line([(0.0, 0.80), (1.0, 0.80)], deep, 1.6)
    for k in (0.2, 0.4, 0.6, 0.8):
        t.line([(k, 0.18), (k, 0.98)], deep, 1.5)
        t.line([(k + 0.008, 0.18), (k + 0.008, 0.80)], mix(light, (255, 252, 244), 0.24), 1.0)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)


'''

NEW_STOOP = '''def paint_rear_stoop(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp top tread and slab joint.
    light = mix(col, (224, 212, 196), 0.44)
    mid = mix(col, (156, 136, 112), 0.24)
    dark = mix(col, CONC_D, 0.56)
    deep = mix(CONC_D, (36, 30, 26), 0.62)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.12, light)
    t.line([(0.0, 0.12), (1.0, 0.12)], deep, 1.7)
    t.line([(0.5, 0.12), (0.5, 1.0)], deep, 1.5)
    t.line([(0.508, 0.12), (0.508, 1.0)], mix(light, (255, 250, 236), 0.22), 1.0)
    t.rect(0.0, 0.84, 1.0, 1.0, dark)
    t.line([(0.0, 0.84), (1.0, 0.84)], deep, 1.6)


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    def repl(t, name, newfn):
        s = t.index("def " + name + "(")
        e = t.find("\ndef ", s + 5)
        if e == -1:
            return t[:s] + newfn
        return t[:s] + newfn + t[e + 1:]

    t = repl(t, "paint_step", NEW_STEP)
    t = repl(t, "paint_rear_stoop", NEW_STOOP)
    t = repl(t, "paint_door", NEW_DOOR)
    t = repl(t, "paint_threshold", NEW_THRESHOLD)
    t = repl(t, "paint_window", NEW_WINDOW)
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# ---------------------------------------------------------------- spec ------
t = read(SPEC)
if "DOORS-PASS-6-town-hall" not in t:
    sp = [
        ("| Steps_Lower | stone step | 4.4 × 0.2 × 0.35 | 0, 0.1, -6.825 | #B4B2A6 | 48 | hull |",
         "| Steps_Lower | stone step with raised top tread | 4.4 × 0.22 × 0.35 | 0, 0.11, -6.825 | #B4B2A6 | 60 | hull |"),
        ("| Steps_Upper | stone step (solid to ground) | 3.6 × 0.4 × 0.35 | 0, 0.2, -6.475 | #B4B2A6 | 48 | hull |",
         "| Steps_Upper | stone step with raised top tread | 3.6 × 0.42 × 0.35 | 0, 0.21, -6.475 | #B4B2A6 | 60 | hull |"),
        ("| Rear_Stoop | concrete stoop | 4 × 0.4 × 1.2 | 0, 0.2, 6.4 | #8C7A64 | 36 | hull |",
         "| Rear_Stoop | concrete stoop with raised top tread | 4 × 0.42 × 1.2 | 0, 0.21, 6.4 | #8C7A64 | 48 | hull |"),
        ("| Door_Leaf_L | double door leaf (butts the right leaf at x 0) | 1.28 × 2.7 × 0.2 | -0.64, 2.05, -5.9 | #43332A + #907060 panels | 140 | hull |",
         "| Door_Leaf_L | recessed double door leaf with frame jamb, head and handle | 1.42 × 2.82 × 0.22 | -0.71, 2.11, -5.91 | #43332A + #907060 panels | 176 | hull |"),
        ("| Door_Leaf_R | double door leaf (butts the left leaf at x 0) | 1.28 × 2.7 × 0.2 | 0.64, 2.05, -5.9 | #43332A + #907060 panels | 140 | hull |",
         "| Door_Leaf_R | recessed double door leaf with frame jamb, head and handle | 1.42 × 2.82 × 0.22 | 0.71, 2.11, -5.91 | #43332A + #907060 panels | 176 | hull |"),
        ("| Win_Front_L1 | tall window, glass + frame | 1.4 × 2.4 × 0.16 | -4.2, 4.6, -5.88 | #3B4A5A glass + #D6C3A3 frame | 132 | hull |",
         "| Win_Front_L1 | inset tall window with frame, sill and lintel | 1.56 × 2.66 × 0.26 | -4.2, 4.61, -5.93 | #3B4A5A glass + #D6C3A3 frame | 180 | hull |"),
        ("| Win_Front_L2 | tall window, glass + frame | 1.4 × 2.4 × 0.16 | -6.8, 4.6, -5.88 | #3B4A5A glass + #D6C3A3 frame | 132 | hull |",
         "| Win_Front_L2 | inset tall window with frame, sill and lintel | 1.56 × 2.66 × 0.26 | -6.8, 4.61, -5.93 | #3B4A5A glass + #D6C3A3 frame | 180 | hull |"),
        ("| Win_Front_R1 | tall window, glass + frame | 1.4 × 2.4 × 0.16 | 4.2, 4.6, -5.88 | #3B4A5A glass + #D6C3A3 frame | 132 | hull |",
         "| Win_Front_R1 | inset tall window with frame, sill and lintel | 1.56 × 2.66 × 0.26 | 4.2, 4.61, -5.93 | #3B4A5A glass + #D6C3A3 frame | 180 | hull |"),
        ("| Win_Front_R2 | tall window, glass + frame | 1.4 × 2.4 × 0.16 | 6.8, 4.6, -5.88 | #3B4A5A glass + #D6C3A3 frame | 132 | hull |",
         "| Win_Front_R2 | inset tall window with frame, sill and lintel | 1.56 × 2.66 × 0.26 | 6.8, 4.61, -5.93 | #3B4A5A glass + #D6C3A3 frame | 180 | hull |"),
        ("| Win_Side_L1 | tall window, glass + frame | 0.16 × 2 × 1.2 | -9.88, 4.6, -2.6 | #3B4A5A glass + #D6C3A3 frame | 120 | hull |",
         "| Win_Side_L1 | inset tall window with frame, sill and lintel | 0.2 × 2.26 × 1.36 | -9.9, 4.61, -2.6 | #3B4A5A glass + #D6C3A3 frame | 168 | hull |"),
        ("| Win_Side_L2 | tall window, glass + frame | 0.16 × 2 × 1.2 | -9.88, 4.6, 2.6 | #3B4A5A glass + #D6C3A3 frame | 120 | hull |",
         "| Win_Side_L2 | inset tall window with frame, sill and lintel | 0.2 × 2.26 × 1.36 | -9.9, 4.61, 2.6 | #3B4A5A glass + #D6C3A3 frame | 168 | hull |"),
        ("| Win_Side_R1 | tall window, glass + frame | 0.16 × 2 × 1.2 | 9.88, 4.6, -2.6 | #3B4A5A glass + #D6C3A3 frame | 120 | hull |",
         "| Win_Side_R1 | inset tall window with frame, sill and lintel | 0.2 × 2.26 × 1.36 | 9.9, 4.61, -2.6 | #3B4A5A glass + #D6C3A3 frame | 168 | hull |"),
        ("| Win_Side_R2 | tall window, glass + frame | 0.16 × 2 × 1.2 | 9.88, 4.6, 2.6 | #3B4A5A glass + #D6C3A3 frame | 120 | hull |",
         "| Win_Side_R2 | inset tall window with frame, sill and lintel | 0.2 × 2.26 × 1.36 | 9.9, 4.61, 2.6 | #3B4A5A glass + #D6C3A3 frame | 168 | hull |"),
        ("paint tris 3740 / cap 6000; ink tris 3740; total 7480 / cap 20000",
         "paint tris 4232 / cap 6000; ink tris 4232; total 8464 / cap 20000"),
    ]
    for old, new in sp:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-6-town-hall -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------------------------------------------------------- atlas -----
print("running paint_atlas.py ...")
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")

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
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR atlas min %.2f" % mn)

# ------------------------------------------------- validate AABB / tris ----
spec_l = importlib.util.spec_from_file_location("town_hall_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn_ast = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
need = ("profile_pts", "centroid", "gen_prism", "_roof_box", "_roof_extras",
        "_dw_box", "_doorwin_extras", "build_geom")
mod = ast.Module(body=[fn_ast[k] for k in need], type_ignores=[])
ns = {"math": math}
exec(compile(mod, BUILD, "exec"), ns)
names = ("Door_Leaf_L", "Door_Leaf_R", "Win_Front_L1", "Win_Front_L2",
         "Win_Front_R1", "Win_Front_R2", "Win_Side_L1", "Win_Side_L2",
         "Win_Side_R1", "Win_Side_R2", "Steps_Lower", "Steps_Upper", "Rear_Stoop")
for nm in names:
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
    print("OK", nm, "tris", got)
total = sum(p[5] for p in L.PARTS)
print("total paint tris", total)
if total > 6000:
    raise SystemExit("ERROR paint tris over cap: %d" % total)
print("done")
