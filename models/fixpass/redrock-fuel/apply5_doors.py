"""DOORS / WINDOWS pass for redrock-fuel (branch model/redrock-fuel).

Run from the repo worktree root:
    python models/fixpass/redrock-fuel/apply5_doors.py

DOORS/WINDOWS only: Kiosk_DoorLeaf gets a raised handle and 2 hinge plates,
Kiosk_DoorThreshold gets 2 raised side nosings, Kiosk_DoorHead gets 2 raised
end brackets, Kiosk_WinGlass gets raised sill and lintel, Kiosk_SideWin gets
raised sill and lintel. Clean paint for door, door head, threshold, front
window and side window tiles (3 value bands, crisp seams, fasteners; no
hatch, blobs or wear).
Sync all tri counts 4556 -> 4688, spec rows and README counts.
Idempotent marker DOORS-PASS-5-redrock-fuel.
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
MARKER = "# DOORS-PASS-5-redrock-fuel"
OLD_T = 4556
NEW_T = 4688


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


# ---------------- layout: rows + door_extras helper + totals ----------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    reps = [
        ('    ("Kiosk_DoorLeaf", "Paint", (0.9, 2.0, 0.14), (10.0, 1.3, -2.07), "#6A5040", 140, "prism",',
         '    ("Kiosk_DoorLeaf", "Paint", (0.9, 2.0, 0.17), (10.0, 1.3, -2.085), "#6A5040", 176, "prism",'),
        ('    ("Kiosk_DoorThreshold", "Paint", (1.1, 0.1, 0.24), (10.0, 0.25, -2.12), "#907060", 24, "prism",',
         '    ("Kiosk_DoorThreshold", "Paint", (1.1, 0.13, 0.24), (10.0, 0.265, -2.12), "#907060", 48, "prism",'),
        ('    ("Kiosk_DoorHead", "Paint", (1.2, 0.14, 0.2), (10.0, 2.37, -2.1), "#6A5040", 30, "prism",',
         '    ("Kiosk_DoorHead", "Paint", (1.2, 0.14, 0.23), (10.0, 2.37, -2.115), "#6A5040", 54, "prism",'),
        ('    ("Kiosk_WinGlass", "Paint", (1.6, 1.2, 0.14), (8.0, 1.8, -2.07), "#3B4A5A", 160, "prism",',
         '    ("Kiosk_WinGlass", "Paint", (1.7, 1.3, 0.17), (8.0, 1.8, -2.085), "#3B4A5A", 184, "prism",'),
        ('    ("Kiosk_SideWin", "Paint", (0.14, 1.2, 1.2), (6.43, 1.8, -0.6), "#3B4A5A", 150, "prism",',
         '    ("Kiosk_SideWin", "Paint", (0.17, 1.3, 1.3), (6.415, 1.8, -0.6), "#3B4A5A", 174, "prism",'),
    ]
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout row anchor missing: " + old[:50])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    HELPER = '''

# DOORS-PASS-5-redrock-fuel: handle, hinges, nosings, brackets, sills/lintels.
def door_extras(name):
    boxes = []
    if name == "Kiosk_DoorLeaf":
        boxes = [
            (10.28, 10.36, 1.15, 1.25, -2.17, -2.14),   # handle
            (9.58, 9.66, 1.55, 1.65, -2.16, -2.14),     # upper hinge
            (9.58, 9.66, 0.95, 1.05, -2.16, -2.14),     # lower hinge
        ]
    elif name == "Kiosk_DoorThreshold":
        boxes = [
            (9.45, 9.55, 0.30, 0.33, -2.24, -2.00),
            (10.45, 10.55, 0.30, 0.33, -2.24, -2.00),
        ]
    elif name == "Kiosk_DoorHead":
        boxes = [
            (9.40, 9.48, 2.30, 2.44, -2.23, -2.20),
            (10.52, 10.60, 2.30, 2.44, -2.23, -2.20),
        ]
    elif name == "Kiosk_WinGlass":
        boxes = [
            (7.15, 8.85, 1.15, 1.20, -2.17, -2.00),
            (7.15, 8.85, 2.40, 2.45, -2.17, -2.00),
        ]
    elif name == "Kiosk_SideWin":
        boxes = [
            (6.33, 6.36, 1.15, 1.20, -1.25, 0.05),
            (6.33, 6.36, 2.40, 2.45, -1.25, 0.05),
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
    t = t.replace("9112", "9376")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: base special-cases + door extras ----------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old_geom = '''def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)
        ev, ef = _roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
    raise RuntimeError("unknown kind " + kind)
'''
    new_geom = '''def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        if name == "Kiosk_DoorLeaf":
            vs, fs = gen_prism(prm, (pos[0], pos[1], -2.07), (0.9, 2.0, 0.14))
        elif name == "Kiosk_DoorThreshold":
            vs, fs = gen_prism(prm, (pos[0], 0.25, pos[2]), (1.1, 0.1, 0.24))
        elif name == "Kiosk_DoorHead":
            vs, fs = gen_prism(prm, (pos[0], pos[1], -2.1), (1.2, 0.14, 0.2))
        elif name == "Kiosk_WinGlass":
            vs, fs = gen_prism(prm, (pos[0], pos[1], -2.07), (1.6, 1.2, 0.14))
        elif name == "Kiosk_SideWin":
            vs, fs = gen_prism(prm, (6.43, pos[1], pos[2]), (0.14, 1.2, 1.2))
        else:
            vs, fs = gen_prism(prm, pos, size)
        ev, ef = _roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = L.door_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
    raise RuntimeError("unknown kind " + kind)
'''
    if crlf(old_geom, t) not in t:
        raise SystemExit("ERROR build_geom anchor missing")
    t = t.replace(crlf(old_geom, t), crlf(new_geom, t), 1)
    for old_c, new_c in (("assert src_tris == 4556", "assert src_tris == 4688"),
                         ('root["source_tris"] = 4556', 'root["source_tris"] = 4688'),
                         ("assert paint_tris == 4556", "assert paint_tris == 4688"),
                         ("4556 paint + 4556 ink", "4688 paint + 4688 ink")):
        if old_c in t:
            t = t.replace(old_c, new_c)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------- precheck: use build_geom (base + roof/door extras) --------
t = read(PRECHECK)
if MARKER in t:
    print("skip (already fixed):", PRECHECK)
else:
    old_loop = "bad = 0\nfor p in L.PARTS:\n    name, grp, size, pos, col, tris, kind, prm = p\n    vs, fs = gen_prism(prm, pos, size)"
    new_loop = '''import ast as _ast
_build_src = open(os.path.join(HERE, "build_redrock_fuel.py"), encoding="utf-8").read()
_fns = {n.name: n for n in _ast.parse(_build_src).body if isinstance(n, _ast.FunctionDef)}
_ns = {"L": L, "math": math}
for _fn in ("profile_pts", "centroid", "gen_prism", "_region_box", "_box_list", "_roof_extras", "build_geom"):
    exec(compile(_ast.Module(body=[_fns[_fn]], type_ignores=[]), "build_redrock_fuel.py", "exec"), _ns)

def geom(p):
    return _ns["build_geom"](p)

bad = 0
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = geom(p)'''
    if crlf(old_loop, t) not in t:
        raise SystemExit("ERROR precheck loop anchor missing")
    t = t.replace(crlf(old_loop, t), crlf(new_loop, t), 1)
    t = t.replace("gen_prism(p[7], p[3], p[2])[0]", "geom(p)[0]")
    t = MARKER + "\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# ---------------- paint: clean door, head, threshold, windows --------------
NEW_DOOR = '''def paint_door(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp panels, hinges and ring pull.
    light = mix(col, THRESH, 0.58)
    dark = mix(col, SCORCH, 0.48)
    deep = mix(SCORCH, (12, 10, 8), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.035, 0.030, 0.965, 0.970, mix(col, dark, 0.22))
    t.line([(0.035, 0.030), (0.965, 0.030)], deep, 1.8)
    t.line([(0.035, 0.970), (0.965, 0.970)], deep, 1.8)
    t.line([(0.035, 0.030), (0.035, 0.970)], deep, 1.8)
    t.line([(0.965, 0.030), (0.965, 0.970)], deep, 1.8)
    t.rect(0.085, 0.075, 0.915, 0.925, mix(col, light, 0.14))
    t.line([(0.085, 0.075), (0.915, 0.075)], mix(light, THRESH, 0.40), 1.2)
    t.line([(0.085, 0.925), (0.915, 0.925)], deep, 1.4)
    t.line([(0.085, 0.075), (0.085, 0.925)], mix(light, THRESH, 0.30), 1.2)
    t.line([(0.915, 0.075), (0.915, 0.925)], deep, 1.4)
    for u in (0.292, 0.500, 0.708):
        t.line([(u, 0.085), (u, 0.915)], mix(dark, deep, 0.30), 1.1)
        t.line([(u + 0.008, 0.085), (u + 0.008, 0.915)], mix(col, light, 0.30), 0.7)
    for vv in (0.20, 0.78):
        t.rect(0.0, vv, 0.17, vv + 0.050, H("#56606A"))
        t.rect(0.0, vv, 0.17, vv + 0.012, mix(H("#56606A"), (214, 220, 224), 0.40))
        t.line([(0.03, vv + 0.032), (0.15, vv + 0.032)], deep, 1.2)
    t.ring(0.86, 0.52, 0.030, 0.024, H("#56606A"), 2.2, 16)
    t.ell(0.86, 0.52, 0.012, 0.010, deep)
    t.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.075), (0.70, 0.045), (0.34, 0.085), (0.0, 0.060)], SCORCH)
    t.poly([(0.0, 0.0), (0.075, 0.0), (0.06, 0.42), (0.085, 0.80), (0.0, 1.0)], SCORCH)


'''

NEW_HEAD = '''def paint_doorhead(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp seams, scorched end.
    light = mix(col, THRESH, 0.58)
    dark = mix(col, SCORCH, 0.48)
    deep = mix(SCORCH, (12, 10, 8), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(light, THRESH, 0.30))
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.35))
    for u in (0.14, 0.50, 0.86):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.30), 0.8)
    t.poly([(0.80, 0.0), (1.0, 0.0), (1.0, 1.0), (0.86, 1.0), (0.90, 0.55), (0.82, 0.25)], SCORCH)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(H("#56606A"), (200, 208, 214), 0.35))


'''

NEW_THRESH = '''def paint_threshold(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp grain lines, fasteners.
    light = mix(col, (232, 206, 172), 0.42)
    dark = mix(col, WOOD, 0.52)
    deep = mix(WOOD, (18, 14, 10), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.12, light)
    t.rect(0.0, 0.84, 1.0, 1.0, deep)
    t.rect(0.16, 0.34, 0.84, 0.66, mix(col, light, 0.40))
    for v in (0.24, 0.50, 0.76):
        t.line([(0.04, v), (0.96, v)], mix(dark, deep, 0.30), 1.2)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(H("#56606A"), (200, 208, 214), 0.35))


'''

NEW_WIN_FRONT = '''def paint_win_front(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp panes, muntins and frame.
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(SAND_D, frame, 0.36)
    f_deep = mix(SAND_D, (52, 42, 30), 0.48)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    t.fill(frame)
    t.rect(0.0, 0.0, 1.0, 0.14, f_light)
    t.rect(0.0, 0.14, 1.0, 0.70, frame)
    t.rect(0.0, 0.70, 1.0, 1.0, f_dark)
    for (v0, v1) in PANE_V:
        u0, u1 = 0.032, 0.968
        t.rect(u0, v0, u1, v1, col)
        h = v1 - v0
        t.rect(u0, v0, u1, v0 + h * 0.30, gl)
        t.rect(u0, v0 + h * 0.68, u1, v1, gd)
        t.line([(u0 + 0.10, v1 - h * 0.10), (u0 + 0.30, v0 + h * 0.10)],
               mix(GLASS, (176, 196, 210), 0.45), 1.7)
        t.line([(u0 + 0.36, v1 - h * 0.10), (u0 + 0.48, v0 + h * 0.10)],
               mix(GLASS, (160, 180, 196), 0.35), 1.2)
        t.line([(u0, v0), (u1, v0)], f_deep, 1.5)
        t.line([(u0, v1), (u1, v1)], f_deep, 1.5)
        t.line([(u0, v0), (u0, v1)], f_deep, 1.5)
        t.line([(u1, v0), (u1, v1)], f_deep, 1.5)
        t.line([(u0 + 0.006, v1 - 0.006), (u1 - 0.006, v1 - 0.006)], mix(gl, (236, 242, 246), 0.40), 1.0)
    t.line([(0.42, 0.36), (0.50, 0.41), (0.56, 0.33), (0.64, 0.37)], mix(gl, (206, 220, 230), 0.45), 1.2)
    t.rect(0.0, 0.0, 0.032, 1.0, frame)
    t.rect(0.968, 0.0, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 1.0, 0.067, f_light)
    t.rect(0.0, 0.921, 1.0, 1.0, f_dark)
    for (v0, v1) in MUNTIN_V:
        t.rect(0.032, v0, 0.968, v1, frame)
        t.rect(0.032, v0, 0.968, v0 + (v1 - v0) * 0.34, f_light)
        t.line([(0.032, v0), (0.968, v0)], f_deep, 1.5)
        t.line([(0.032, v1), (0.968, v1)], f_deep, 1.5)
    t.line([(0.032, 0.0), (0.032, 1.0)], f_deep, 1.5)
    t.line([(0.968, 0.0), (0.968, 1.0)], f_deep, 1.5)
    t.line([(0.0, 0.067), (1.0, 0.067)], f_deep, 1.5)
    t.line([(0.0, 0.921), (1.0, 0.921)], f_deep, 1.5)


'''

NEW_WIN_SIDE = '''def paint_win_side(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp arch panes and mullions.
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(SAND_D, frame, 0.36)
    f_deep = mix(SAND_D, (52, 42, 30), 0.48)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    t.fill(frame)
    t.rect(0.0, 0.0, 1.0, 0.14, f_light)
    t.rect(0.0, 0.14, 1.0, 0.70, frame)
    t.rect(0.0, 0.70, 1.0, 1.0, f_dark)

    def v_arch(u):
        if u <= 0.5:
            return 0.225 * (1.0 - u / 0.5)
        return 0.225 * ((u - 0.5) / 0.5)

    panes = [(0.0583, 0.2833), (0.3583, 0.5833), (0.6583, 0.8833)]
    for (u0, u1) in panes:
        a0 = v_arch(u0) + 0.030
        a1 = v_arch(u1) + 0.030
        top = [(u0, a0)]
        if u0 < 0.5 < u1:
            top.append((0.5, 0.030))
        top.append((u1, a1))
        pts = top + [(u1, 0.958), (u0, 0.958)]
        t.poly(pts, col)
        mid0 = a0 + (0.958 - a0) * 0.32
        mid1 = a1 + (0.958 - a1) * 0.32
        t.poly(top + [(u1, mid1), (u0, mid0)], gl)
        bot0 = a0 + (0.958 - a0) * 0.66
        bot1 = a1 + (0.958 - a1) * 0.66
        t.poly([(u0, bot0), (u1, bot1), (u1, 0.958), (u0, 0.958)], gd)
        uc = (u0 + u1) * 0.5
        t.line([(uc - 0.045, a0 + 0.26), (uc - 0.005, a0 + 0.06)], mix(GLASS, (176, 196, 210), 0.45), 1.6)
        t.line([(uc + 0.015, a0 + 0.24), (uc + 0.045, a0 + 0.10)], mix(GLASS, (160, 180, 196), 0.35), 1.1)
        t.line(top + [(u1, 0.958), (u0, 0.958), top[0]], f_deep, 1.4)
        t.line([(u0 + 0.006, 0.952), (u1 - 0.006, 0.952)], mix(gl, (236, 242, 246), 0.40), 1.0)
    for (u0, u1) in ((0.2833, 0.3583), (0.5833, 0.6583)):
        a0 = v_arch(u0) + 0.020
        a1 = v_arch(u1) + 0.020
        top = [(u0, a0)]
        if u0 < 0.5 < u1:
            top.append((0.5, 0.020))
        top.append((u1, a1))
        t.poly(top + [(u1, 0.965), (u0, 0.965)], frame)
        t.line([(u0, a0), (u0, 0.965)], f_deep, 1.4)
        t.line([(u1, a1), (u1, 0.965)], f_deep, 1.4)
        um = (u0 + u1) * 0.5 - 0.012
        t.line([(um, v_arch(um) + 0.05), (um, 0.945)], f_light, 1.1)
    t.rect(0.0, 0.965, 1.0, 1.0, f_dark)
    t.line([(0.0, 0.965), (1.0, 0.965)], f_deep, 1.5)
    t.line([(0.0, 0.0), (0.0, 1.0)], f_deep, 1.4)
    t.line([(1.0, 0.0), (1.0, 1.0)], f_deep, 1.4)
    t.line([(0.0, 0.225), (0.5, 0.0)], f_deep, 1.6)
    t.line([(0.5, 0.0), (1.0, 0.225)], f_deep, 1.6)
    t.line([(0.02, 0.232), (0.5, 0.020), (0.98, 0.232)], f_light, 1.2)


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_door", NEW_DOOR), ("paint_doorhead", NEW_HEAD),
                         ("paint_threshold", NEW_THRESH), ("paint_win_front", NEW_WIN_FRONT),
                         ("paint_win_side", NEW_WIN_SIDE)):
        s = t.index("def " + fname + "(")
        if fname == "paint_threshold":
            e = t.find("\n\nD = {", s + 5)
            if e == -1:
                raise SystemExit("ERROR D dict missing after " + fname)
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
if "DOORS-PASS-5-redrock-fuel" not in t:
    reps = [
        ("| RedrockFuel_Kiosk_DoorLeaf | door leaf, scorched, on the wall plane and threshold | 0.9 × 2 × 0.14 | 10, 1.3, -2.07 | #6A5040 + #2E2E2C edge | 140 | hull |",
         "| RedrockFuel_Kiosk_DoorLeaf | door leaf, scorched, with raised handle and 2 hinge plates | 0.9 × 2 × 0.17 | 10, 1.3, -2.085 | #6A5040 + #2E2E2C edge | 176 | hull |"),
        ("| RedrockFuel_Kiosk_DoorThreshold | worn threshold on the apron under the door | 1.1 × 0.1 × 0.24 | 10, 0.25, -2.12 | #907060 | 24 | hull |",
         "| RedrockFuel_Kiosk_DoorThreshold | worn threshold with 2 raised side nosings | 1.1 × 0.13 × 0.24 | 10, 0.265, -2.12 | #907060 | 48 | hull |"),
        ("| RedrockFuel_Kiosk_DoorHead | door head trim above the leaf | 1.2 × 0.14 × 0.2 | 10, 2.37, -2.1 | #6A5040 | 30 | hull |",
         "| RedrockFuel_Kiosk_DoorHead | door head trim with 2 raised end brackets | 1.2 × 0.14 × 0.23 | 10, 2.37, -2.115 | #6A5040 | 54 | hull |"),
        ("| RedrockFuel_Kiosk_WinGlass | window, glass + frame, on the wall plane | 1.6 × 1.2 × 0.14 | 8, 1.8, -2.07 | #3B4A5A glass + #D6C3A3 frame | 160 | hull |",
         "| RedrockFuel_Kiosk_WinGlass | window, glass + frame, with raised sill and lintel | 1.7 × 1.3 × 0.17 | 8, 1.8, -2.085 | #3B4A5A glass + #D6C3A3 frame | 184 | hull |"),
        ("| RedrockFuel_Kiosk_SideWin | side window, glass + frame, on the x 6.5 wall plane | 0.14 × 1.2 × 1.2 | 6.43, 1.8, -0.6 | #3B4A5A glass + #D6C3A3 frame | 150 | hull |",
         "| RedrockFuel_Kiosk_SideWin | side window, glass + frame, with raised sill and lintel | 0.17 × 1.3 × 1.3 | 6.415, 1.8, -0.6 | #3B4A5A glass + #D6C3A3 frame | 174 | hull |"),
        ("paint tris 4556 / cap 6000; ink tris 4556; total 9112 / cap 20000",
         "paint tris 4688 / cap 6000; ink tris 4688; total 9376 / cap 20000"),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-5-redrock-fuel -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README counts ---------------------------------------------
t = read(README)
if "DOORS-PASS-5-redrock-fuel" not in t:
    reps = [
        ("28-part, 4,556-tri budget", "28-part, 4,688-tri budget"),
        ("| 4,556 | 4,556 | 9,112 | 28/28 | 0 | 0 | 2 | 1024 |",
         "| 4,688 | 4,688 | 9,376 | 28/28 | 0 | 0 | 2 | 1024 |"),
        ("`Kiosk_DoorLeaf` 140 (0.9 x 2 x 0.14 m\n  chamfered raised-panel leaf on the wall plane z -2.0 and threshold)",
         "`Kiosk_DoorLeaf` 176 (0.9 x 2 x 0.17 m\n  chamfered raised-panel leaf on the wall plane z -2.0, raised handle + 2 hinge plates)"),
        ("`Kiosk_DoorThreshold` 24 (on the apron)", "`Kiosk_DoorThreshold` 48 (on the apron, 2 raised side nosings)"),
        ("`Kiosk_DoorHead` 30 (pent profile\n  above the leaf)", "`Kiosk_DoorHead` 54 (pent profile\n  above the leaf, 2 raised end brackets)"),
        ("`Kiosk_WinGlass` 160 (1.6 x 1.2 x 0.14 m on the wall plane,\n  4 recessed panes + 3 muntins)",
         "`Kiosk_WinGlass` 184 (1.7 x 1.3 x 0.17 m on the wall plane,\n  4 recessed panes + 3 muntins + raised sill/lintel)"),
        ("`Kiosk_SideWin` 150 (0.14 x 1.2 x 1.2 m\n  pointed-arch side window on the x 6.5 wall plane, mullions painted)",
         "`Kiosk_SideWin` 174 (0.17 x 1.3 x 1.3 m\n  pointed-arch side window on the x 6.5 wall plane, mullions painted, raised sill/lintel)"),
        ("Total 4,556 = spec budget exactly", "Total 4,688 = spec budget exactly"),
        ("2,292\n  source verts, 4,556 ink tris", "2,436\n  source verts, 4,688 ink tris"),
        ("4,556-tri budget (all 28 parts hull)", "4,688-tri budget (all 28 parts hull)"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-5-redrock-fuel -->\n"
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
for nm in ("Kiosk_DoorLeaf", "Kiosk_DoorThreshold", "Kiosk_DoorHead",
           "Kiosk_WinGlass", "Kiosk_SideWin"):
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
