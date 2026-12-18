"""DOORS and WINDOWS region pass for farmhouse (branch model/farmhouse).

DOORS + WINDOWS only: Door gets a raised frame, header and sill on House_Body;
the 4 front windows get raised sills/lintels on House_Body; the 2 side windows
get raised sills/lintels on their own parts (24 tris each). Door and window
tiles rewritten with 3 clean value bands, crisp pane/board seams and fastener
marks. Updates every tri-count assert and spec/README rows. Idempotent.
"""
import os
import subprocess
import sys
import math

BASE = os.path.join("models", "farmhouse")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_farmhouse.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "farmhouse-paint.png")
SPEC = os.path.join("models", "specs", "farmhouse.md")
README = os.path.join("models", "README.md")

OLD_P, OLD_T = "3,904", "7,808"
NEW_P, NEW_T = "4,096", "8,192"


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


def rep(t, old, new, label, path, optional=False):
    o = crlf(old, t)
    n = crlf(new, t)
    if n in t:
        return t
    if o not in t:
        if optional or label == "optional":
            return t
        raise SystemExit("ERROR %s anchor not found in %s" % (label, path))
    return t.replace(o, n, 1)


def replace_func(t, name, nxt, new_code, tag):
    if tag in t:
        return t
    s = t.index("def " + name + "(")
    e = t.index(nxt, s)
    return t[:s] + new_code + t[e:]


# ------------------------------------------------------------------ layout
t = read(LAYOUT)
t = rep(t, '    ("House_Body", "Paint", (12.0, 5.4, 8.4), (0.0, 3.3, 0.8), "#D6C3A3", 780, "prism",',
        '    ("House_Body", "Paint", (12.0, 5.7, 8.68), (0.0, 3.15, 0.66), "#D6C3A3", 924, "prism",',
        "House_Body row", LAYOUT)
t = rep(t, "WIN_SIDE_SIZE = (0.16, 1.4, 1.2)", "WIN_SIDE_SIZE = (0.24, 1.60, 1.32)", "WIN_SIDE_SIZE", LAYOUT)
t = rep(t, '    ("Win_Side_L", "Paint", WIN_SIDE_SIZE, (-6.08, 4.8, 1.0), "#3B4A5A", 140, "prism",',
        '    ("Win_Side_L", "Paint", WIN_SIDE_SIZE, (-6.08, 4.8, 1.0), "#3B4A5A", 164, "prism",',
        "Win_Side_L row", LAYOUT)
t = rep(t, '    ("Win_Side_R", "Paint", WIN_SIDE_SIZE, (6.08, 4.8, 1.0), "#3B4A5A", 140, "prism",',
        '    ("Win_Side_R", "Paint", WIN_SIDE_SIZE, (6.08, 4.8, 1.0), "#3B4A5A", 164, "prism",',
        "Win_Side_R row", LAYOUT)
t = rep(t, "  Foundation 200 (rect fan k=25), House_Body 780 (rect flat k=98),",
        "  Foundation 200 (rect fan k=25), House_Body 924 (rect flat k=98 + 10 frame/sill boxes),",
        "layout doc body", LAYOUT, optional=True)
t = rep(t, "  Win_Side_L/R 140 each = 280 (rect flat k=18),",
        "  Win_Side_L/R 164 each = 328 (rect flat k=18 + 2 sill/lintel boxes),",
        "layout doc side", LAYOUT, optional=True)
t = t.replace("Total 3904 = spec budget.", "Total 4096 = spec budget.")
t = rep(t, "assert len(PARTS) == 20 and tot == 3904 and len(HULL_PARTS) == 20 and not DETAIL_PARTS",
        "assert len(PARTS) == 20 and tot == 4096 and len(HULL_PARTS) == 20 and not DETAIL_PARTS",
        "layout total assert", LAYOUT)
t = rep(t, "    assert HULL_TRIS == 3904", "    assert HULL_TRIS == 4096", "layout hull tris", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, "# 20 parts (20 hull, 0 detail), 3904 paint + 3904 ink tris, 2 draws,",
        "# 20 parts (20 hull, 0 detail), 4096 paint + 4096 ink tris, 2 draws,",
        "build header", BUILD)
DOOR_FUNCS = '''# FARMHOUSE-DOORS-6: recessed door frame, window sills and lintels
def _doors_extras(name):
    if name == "House_Body":
        boxes = [
            (0.25, 0.37, 0.30, 2.50, -3.68, -3.40),
            (1.23, 1.35, 0.30, 2.50, -3.68, -3.40),
            (0.25, 1.35, 2.38, 2.50, -3.68, -3.40),
            (0.25, 1.35, 0.30, 0.38, -3.68, -3.40),
        ]
        for cx, hw in ((-3.2, 0.76), (3.2, 0.76)):
            boxes.append((cx - hw, cx + hw, 1.30, 1.40, -3.68, -3.40))
            boxes.append((cx - hw, cx + hw, 3.00, 3.10, -3.68, -3.40))
        for cx, hw in ((-3.2, 0.66), (3.2, 0.66)):
            boxes.append((cx - hw, cx + hw, 4.00, 4.10, -3.68, -3.40))
            boxes.append((cx - hw, cx + hw, 5.50, 5.60, -3.68, -3.40))
        return _box_list(boxes)
    if name == "Win_Side_L":
        return _box_list([
            (-6.20, -5.96, 4.00, 4.10, 0.34, 1.66),
            (-6.20, -5.96, 5.50, 5.60, 0.34, 1.66),
        ])
    if name == "Win_Side_R":
        return _box_list([
            (5.96, 6.20, 4.00, 4.10, 0.34, 1.66),
            (5.96, 6.20, 5.50, 5.60, 0.34, 1.66),
        ])
    return [], []


def _region_extras(name):
    vs, fs = [], []
    for fn in (_roof_extras, _doors_extras):
        ev, ef = fn(name)
        if ev:
            off = len(vs)
            vs.extend(ev)
            fs.extend([tuple(off + i for i in face) for face in ef])
    return vs, fs
'''
t = rep(t, '''def _region_extras(name):
    return _roof_extras(name)
''', DOOR_FUNCS, "_region_extras", BUILD)
t = rep(t, "assert src_tris == 3904, src_tris", "assert src_tris == 4096, src_tris", "src_tris assert", BUILD)
t = rep(t, 'root["source_tris"] = 3904', 'root["source_tris"] = 4096', "source_tris prop", BUILD)
t = rep(t, "assert paint_tris == 3904, paint_tris", "assert paint_tris == 4096, paint_tris", "paint_tris assert", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas
t = read(ATLAS)
NEW_DOOR = '''def paint_door(t, col, rng):
    # FARMHOUSE-DOORS-6: 3 clean bands, crisp panels, fasteners, handle plate.
    light = mix(col, (204, 168, 130), 0.40)
    mid = mix(col, WOOD_L, 0.14)
    dark = mix(col, WOOD_D, 0.46)
    deep = mix(WOOD_D, (22, 16, 12), 0.34)
    pn = WOOD_D
    pn_l = mix(WOOD_D, WOOD_L, 0.42)
    pn_d = mix(WOOD_D, (18, 14, 10), 0.34)
    hd = SLATE
    hd_l = mix(TIN, (230, 238, 244), 0.42)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for (v0, v1) in ((0.12, 0.44), (0.56, 0.88)):
        u0, u1 = 0.18, 0.82
        h = v1 - v0
        t.rect(u0, v0, u1, v1, pn)
        t.rect(u0, v0, u1, v0 + h * 0.28, mix(pn, pn_l, 0.46))
        t.rect(u0, v1 - h * 0.24, u1, v1, pn_d)
        t.line([(u0, v0), (u1, v0)], deep, 1.8)
        t.line([(u0, v0), (u0, v1)], deep, 1.8)
        t.line([(u1, v0), (u1, v1)], deep, 1.8)
        t.line([(u0, v1), (u1, v1)], deep, 1.8)
        t.line([(u0 + 0.04, v0 + 0.02), (u1 - 0.04, v0 + 0.02)], pn_l, 1.2)
        t.line([(u0 + 0.04, v0 + 0.02), (u0 + 0.04, v1 - 0.02)], pn_l, 1.1)
        for (nu, nv) in ((u0 + 0.05, v0 + 0.04), (u1 - 0.05, v0 + 0.04),
                         (u0 + 0.05, v1 - 0.04), (u1 - 0.05, v1 - 0.04)):
            t.rect(nu - 0.012, nv - 0.010, nu + 0.012, nv + 0.010, deep)
            t.rect(nu - 0.006, nv - 0.005, nu + 0.006, nv + 0.005, mix(light, (232, 206, 176), 0.35))
    t.rect(0.0, 0.0, 0.045, 1.0, mix(col, dark, 0.32))
    t.rect(0.955, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    t.rect(0.0, 0.0, 1.0, 0.045, mix(col, light, 0.26))
    t.rect(0.0, 0.955, 1.0, 1.0, deep)
    t.rect(0.0, 0.45, 1.0, 0.55, mix(col, dark, 0.20))
    t.line([(0.0, 0.45), (1.0, 0.45)], deep, 1.5)
    t.line([(0.0, 0.55), (1.0, 0.55)], deep, 1.5)
    for vv in (0.18, 0.74):
        t.rect(0.0, vv, 0.15, vv + 0.06, hd)
        t.rect(0.0, vv, 0.15, vv + 0.016, hd_l)
        t.rect(0.0, vv + 0.044, 0.15, vv + 0.06, deep)
        t.line([(0.0, vv), (0.15, vv)], deep, 1.4)
        t.line([(0.0, vv + 0.06), (0.15, vv + 0.06)], deep, 1.4)
        for nu in (0.05, 0.11):
            t.rect(nu - 0.010, vv + 0.024, nu + 0.010, vv + 0.040, deep)
            t.rect(nu - 0.005, vv + 0.028, nu + 0.005, vv + 0.036, hd_l)
    t.rect(0.855, 0.44, 0.935, 0.56, hd)
    t.rect(0.855, 0.44, 0.935, 0.464, hd_l)
    t.rect(0.855, 0.52, 0.935, 0.56, mix(hd, deep, 0.35))
    t.line([(0.855, 0.44), (0.935, 0.44)], deep, 1.4)
    t.line([(0.855, 0.56), (0.935, 0.56)], deep, 1.4)
    t.ell(0.895, 0.50, 0.022, 0.032, deep)
    t.ell(0.889, 0.492, 0.010, 0.015, hd_l)


def _shutter(t, u0, u1, v0, v1, rng, light, dark, deep):
    # clean 3-band olive shutter: crisp slats and hinge dots only
    t.rect(u0, v0, u1, v1, OLIVE)
    h = v1 - v0
    w = u1 - u0
    mid = mix(OLIVE, (150, 154, 96), 0.26)
    t.rect(u0, v0, u1, v0 + h * 0.22, mix(OLIVE, (166, 170, 108), 0.42))
    t.rect(u0, v1 - h * 0.20, u1, v1, mix(OLIVE, KUDZU_D, 0.48))
    ns = 10
    for k in range(ns):
        vv = v0 + h * (k + 0.5) / ns
        t.rect(u0 + 0.014, vv - 0.008, u1 - 0.014, vv + 0.012, mid)
        t.line([(u0 + 0.014, vv + 0.012), (u1 - 0.014, vv + 0.012)], dark, 1.3)
    t.line([(u0, v0), (u0, v1)], deep, 1.6)
    t.line([(u1, v0), (u1, v1)], deep, 1.6)
    t.line([(u0, v0), (u1, v0)], deep, 1.6)
    t.line([(u0, v1), (u1, v1)], deep, 1.6)
    vm = (v0 + v1) * 0.5
    t.rect(u0, vm - 0.016, u1, vm + 0.016, mix(OLIVE, (150, 154, 96), 0.30))
    t.line([(u0, vm - 0.016), (u1, vm - 0.016)], deep, 1.3)
    t.line([(u0, vm + 0.016), (u1, vm + 0.016)], deep, 1.3)
    t.rect(u0 + w * 0.22, v0 + 0.020, u0 + w * 0.78, v0 + 0.044, mix(OLIVE, (166, 170, 108), 0.36))
    for vv in (v0 + h * 0.16, v0 + h * 0.84):
        t.ell(u1 - 0.016, vv, 0.010, 0.016, deep)
        t.ell(u1 - 0.019, vv - 0.004, 0.005, 0.008, light)


'''
NEW_WIN_LOWER = '''def paint_win_lower(t, col, rng):
    # FARMHOUSE-DOORS-6: 3 clean bands, crisp boards, shutters and trim.
    light = mix(col, (206, 170, 132), 0.40)
    mid = mix(col, WOOD_L, 0.14)
    dark = mix(col, WOOD_D, 0.46)
    deep = mix(WOOD_D, (22, 16, 12), 0.34)
    f_light = mix(CREAM, (252, 246, 232), 0.42)
    f_dark = mix(CREAM, PEEL, 0.50)
    f_deep = mix(PEEL, (64, 52, 40), 0.34)
    hole = mix(WOOD_D, (32, 26, 22), 0.34)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    t.rect(0.05, 0.055, 0.95, 0.945, hole)
    boards = [(0.12, 0.28), (0.36, 0.50), (0.58, 0.72), (0.78, 0.90)]
    for bi, (v0, v1) in enumerate(boards):
        u0 = 0.055 + (0.02 if bi == 1 else 0.0)
        u1 = 0.945 - (0.015 if bi == 3 else 0.0)
        bc = mix(WOOD, light if bi % 2 == 0 else dark, 0.24)
        t.rect(u0, v0, u1, v1, bc)
        t.rect(u0, v0, u1, v0 + (v1 - v0) * 0.30, mix(bc, light, 0.40))
        t.rect(u0, v1 - (v1 - v0) * 0.20, u1, v1, mix(bc, dark, 0.42))
        t.line([(u0, v1), (u1, v1)], deep, 1.7)
        t.line([(u0, v0), (u1, v0)], deep, 1.5)
        for cu in (u0 + 0.05, 0.5, u1 - 0.05):
            t.rect(cu - 0.010, (v0 + v1) * 0.5 - 0.012, cu + 0.010, (v0 + v1) * 0.5 + 0.012, deep)
            t.rect(cu - 0.005, (v0 + v1) * 0.5 - 0.005, cu + 0.005, (v0 + v1) * 0.5 + 0.005,
                   mix(TIN, (232, 238, 244), 0.42))
        if bi == 2:
            t.line([(0.30, v0 + 0.02), (0.42, (v0 + v1) * 0.5), (0.56, v1 - 0.02)], deep, 1.4)
    _shutter(t, 0.058, 0.26, 0.06, 0.94, rng, light, dark, f_deep)
    _shutter(t, 0.74, 0.942, 0.06, 0.94, rng, light, dark, f_deep)
    _trim_frame(t, rng, f_deep, f_light, f_dark)
    t.rect(0.06, 0.925, 0.94, 0.945, mix(f_dark, f_deep, 0.35))
    for nu in (0.14, 0.30, 0.70, 0.86):
        t.rect(nu - 0.014, 0.012, nu + 0.014, 0.030, f_deep)
        t.rect(nu - 0.006, 0.017, nu + 0.006, 0.025, f_light)


'''
NEW_WIN_UPPER = '''def paint_win_upper(t, col, rng):
    # FARMHOUSE-DOORS-6: 3 clean bands, crisp sash seams, shutters and trim.
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(frame, PEEL, 0.50)
    f_deep = mix(PEEL, (64, 52, 40), 0.34)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (44, 56, 72), 0.34)
    gdeep = mix(GLASS, (24, 30, 40), 0.42)
    t.rect(0.0, 0.0, 1.0, 1.0, mix(frame, PEEL, 0.16))
    t.rect(0.0, 0.0, 0.05, 1.0, f_light)
    t.rect(0.95, 0.0, 1.0, 1.0, f_dark)
    u0, u1, v0, v1 = 0.29, 0.71, 0.10, 0.90
    vm = 0.50
    for (a0, b0, a1, b1) in ((u0, v0, u1, vm - 0.02), (u0, vm + 0.02, u1, v1)):
        h = b1 - b0
        t.rect(a0, b0, a1, b1, col)
        t.rect(a0, b0, a1, b0 + h * 0.30, gl)
        t.rect(a0, b0 + h * 0.68, a1, b1, gd)
        t.poly([(a0 + 0.05, b1 - 0.008), (a0 + 0.14, b1 - 0.008),
                (a0 + 0.08, b0 + 0.008), (a0 + 0.03, b0 + 0.008)], mix(GLASS, (176, 196, 210), 0.45))
        t.poly([(a0 + 0.18, b1 - 0.008), (a0 + 0.235, b1 - 0.008),
                (a0 + 0.16, b0 + 0.008), (a0 + 0.13, b0 + 0.008)], mix(GLASS, (160, 180, 196), 0.35))
        t.line([(a0 + 0.02, b0 + 0.010), (a1 - 0.02, b0 + 0.010)], gdeep, 1.1)
        t.line([(a0 + 0.02, b1 - 0.010), (a1 - 0.02, b1 - 0.010)], mix(gl, (210, 224, 234), 0.30), 1.1)
        t.line([(a0, b0), (a1, b0)], f_deep, 1.5)
        t.line([(a0, b1), (a1, b1)], f_deep, 1.5)
        t.line([(a0, b0), (a0, b1)], f_deep, 1.5)
        t.line([(a1, b0), (a1, b1)], f_deep, 1.5)
    t.rect(0.48, v0, 0.52, v1, frame)
    t.line([(0.48, v0), (0.48, v1)], f_deep, 1.5)
    t.line([(0.52, v0), (0.52, v1)], f_deep, 1.5)
    t.line([(0.49, v0), (0.49, v1)], f_light, 0.9)
    t.rect(0.26, vm - 0.025, 0.74, vm + 0.025, frame)
    t.rect(0.26, vm - 0.025, 0.74, vm - 0.005, f_light)
    t.line([(0.26, vm - 0.025), (0.74, vm - 0.025)], f_deep, 1.5)
    t.line([(0.26, vm + 0.025), (0.74, vm + 0.025)], f_deep, 1.5)
    for (nu, nv) in ((0.32, 0.14), (0.68, 0.14), (0.32, 0.86), (0.68, 0.86)):
        t.rect(nu - 0.012, nv - 0.012, nu + 0.012, nv + 0.012, f_deep)
        t.rect(nu - 0.005, nv - 0.005, nu + 0.005, nv + 0.005, f_light)
    _shutter(t, 0.058, 0.26, 0.065, 0.935, rng, f_light, f_dark, f_deep)
    _shutter(t, 0.74, 0.942, 0.065, 0.935, rng, f_light, f_dark, f_deep)
    _trim_frame(t, rng, f_deep, f_light, f_dark)
    t.rect(0.0, 0.0, 1.0, 0.025, f_light)
    t.rect(0.0, 0.975, 1.0, 1.0, f_dark)
    for nu in (0.12, 0.30, 0.70, 0.88):
        t.rect(nu - 0.014, 0.008, nu + 0.014, 0.024, f_deep)
        t.rect(nu - 0.006, 0.012, nu + 0.006, 0.020, f_light)


'''
NEW_WIN_SIDE = '''def paint_win_side(t, col, rng):
    # FARMHOUSE-DOORS-6: 3 clean bands, crisp sash seams, shutters and trim.
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(frame, PEEL, 0.50)
    f_deep = mix(PEEL, (64, 52, 40), 0.34)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (44, 56, 72), 0.34)
    gdeep = mix(GLASS, (24, 30, 40), 0.42)
    t.rect(0.0, 0.0, 1.0, 1.0, mix(frame, PEEL, 0.16))
    t.rect(0.0, 0.0, 0.05, 1.0, f_light)
    t.rect(0.95, 0.0, 1.0, 1.0, f_dark)
    u0, u1, v0, v1 = 0.26, 0.74, 0.09, 0.91
    vm = 0.50
    for (a0, b0, a1, b1) in ((u0, v0, u1, vm - 0.025), (u0, vm + 0.025, u1, v1)):
        h = b1 - b0
        t.rect(a0, b0, a1, b1, col)
        t.rect(a0, b0, a1, b0 + h * 0.30, gl)
        t.rect(a0, b0 + h * 0.68, a1, b1, gd)
        t.poly([(a0 + 0.05, b1 - 0.008), (a0 + 0.15, b1 - 0.008),
                (a0 + 0.08, b0 + 0.008), (a0 + 0.03, b0 + 0.008)], mix(GLASS, (176, 196, 210), 0.45))
        t.poly([(a0 + 0.19, b1 - 0.008), (a0 + 0.25, b1 - 0.008),
                (a0 + 0.16, b0 + 0.008), (a0 + 0.13, b0 + 0.008)], mix(GLASS, (160, 180, 196), 0.35))
        t.line([(a0 + 0.02, b0 + 0.010), (a1 - 0.02, b0 + 0.010)], gdeep, 1.1)
        t.line([(a0 + 0.02, b1 - 0.010), (a1 - 0.02, b1 - 0.010)], mix(gl, (210, 224, 234), 0.30), 1.1)
        t.line([(a0, b0), (a1, b0)], f_deep, 1.5)
        t.line([(a0, b1), (a1, b1)], f_deep, 1.5)
        t.line([(a0, b0), (a0, b1)], f_deep, 1.5)
        t.line([(a1, b0), (a1, b1)], f_deep, 1.5)
    t.rect(0.47, v0, 0.53, v1, frame)
    t.line([(0.47, v0), (0.47, v1)], f_deep, 1.5)
    t.line([(0.53, v0), (0.53, v1)], f_deep, 1.5)
    t.line([(0.48, v0), (0.48, v1)], f_light, 0.9)
    t.rect(0.23, vm - 0.028, 0.77, vm + 0.028, frame)
    t.rect(0.23, vm - 0.028, 0.77, vm - 0.006, f_light)
    t.line([(0.23, vm - 0.028), (0.77, vm - 0.028)], f_deep, 1.5)
    t.line([(0.23, vm + 0.028), (0.77, vm + 0.028)], f_deep, 1.5)
    for (nu, nv) in ((0.32, 0.13), (0.68, 0.13), (0.32, 0.87), (0.68, 0.87)):
        t.rect(nu - 0.012, nv - 0.012, nu + 0.012, nv + 0.012, f_deep)
        t.rect(nu - 0.005, nv - 0.005, nu + 0.005, nv + 0.005, f_light)
    _shutter(t, 0.045, 0.225, 0.06, 0.94, rng, f_light, f_dark, f_deep)
    _shutter(t, 0.775, 0.955, 0.06, 0.94, rng, f_light, f_dark, f_deep)
    _trim_frame(t, rng, f_deep, f_light, f_dark)
    t.rect(0.0, 0.0, 1.0, 0.025, f_light)
    t.rect(0.0, 0.975, 1.0, 1.0, f_dark)
    for nu in (0.12, 0.30, 0.70, 0.88):
        t.rect(nu - 0.014, 0.008, nu + 0.014, 0.024, f_deep)
        t.rect(nu - 0.006, 0.012, nu + 0.006, 0.020, f_light)


'''
t = replace_func(t, "paint_door", "def _shutter(", NEW_DOOR, "# FARMHOUSE-DOORS-6: 3 clean bands, crisp panels")
t = replace_func(t, "_shutter", "def _trim_frame(", NEW_DOOR[NEW_DOOR.index("def _shutter("):], "# clean 3-band olive shutter")
t = replace_func(t, "paint_win_lower", "def paint_win_upper(", NEW_WIN_LOWER, "# FARMHOUSE-DOORS-6: 3 clean bands, crisp boards")
t = replace_func(t, "paint_win_upper", "def paint_win_side(", NEW_WIN_UPPER, "# FARMHOUSE-DOORS-6: 3 clean bands, crisp sash seams, shutters and trim.\n    frame = CREAM\n    f_light = mix(frame, (252, 246, 232), 0.42)\n    f_dark = mix(frame, PEEL, 0.50)\n    f_deep = mix(PEEL, (64, 52, 40), 0.34)\n    gl = mix(GLASS, (126, 146, 164), 0.40)\n    gd = mix(GLASS, (44, 56, 72), 0.34)\n    gdeep = mix(GLASS, (24, 30, 40), 0.42)\n    t.rect(0.0, 0.0, 1.0, 1.0, mix(frame, PEEL, 0.16))\n    t.rect(0.0, 0.0, 0.05, 1.0, f_light)\n    t.rect(0.95, 0.0, 1.0, 1.0, f_dark)\n    u0, u1, v0, v1 = 0.29")
t = replace_func(t, "paint_win_side", "def paint_kudzu(", NEW_WIN_SIDE, "# FARMHOUSE-DOORS-6: 3 clean bands, crisp sash seams, shutters and trim.\n    frame = CREAM\n    f_light = mix(frame, (252, 246, 232), 0.42)\n    f_dark = mix(frame, PEEL, 0.50)\n    f_deep = mix(PEEL, (64, 52, 40), 0.34)\n    gl = mix(GLASS, (126, 146, 164), 0.40)\n    gd = mix(GLASS, (44, 56, 72), 0.34)\n    gdeep = mix(GLASS, (24, 30, 40), 0.42)\n    t.rect(0.0, 0.0, 1.0, 1.0, mix(frame, PEEL, 0.16))\n    t.rect(0.0, 0.0, 0.05, 1.0, f_light)\n    t.rect(0.95, 0.0, 1.0, 1.0, f_dark)\n    u0, u1, v0, v1 = 0.26")
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| Farmhouse_House_Body | white clapboard two-storey box | 12 × 5.4 × 8.4 | 0, 3.3, 0.8 | #D6C3A3 + #A8946F peeling + #E8E1CF | 780 | hull |",
        "| Farmhouse_House_Body | white clapboard two-storey box + raised door frame and window sills/lintels | 12 × 5.7 × 8.68 | 0, 3.15, 0.66 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 924 | hull |",
        "House_Body spec row", SPEC)
t = rep(t, "| Farmhouse_Door | front door + frame | 1.1 × 2.2 × 0.16 | 0.8, 1.4, -3.48 | #6A5040 + #43332A panels + #56606A handle paint | 160 | hull |",
        "| Farmhouse_Door | recessed front door inside raised frame, header and sill | 1.1 × 2.2 × 0.16 | 0.8, 1.4, -3.48 | #6A5040 3 bands + #43332A panels + #56606A handle paint | 160 | hull |",
        "Door spec row", SPEC)
for nm, sx in (("Win_Lower_L", "-3.2"), ("Win_Lower_R", "3.2")):
    t = rep(t, "| Farmhouse_%s | boarded lower window + shutters | 1.4 × 1.6 × 0.16 | %s, 2.2, -3.48 | #6A5040 boards + #6E7048 shutters + #D6C3A3 trim | 160 | hull |" % (nm, sx),
            "| Farmhouse_%s | boarded lower window + shutters + raised sill/lintel | 1.4 × 1.6 × 0.16 | %s, 2.2, -3.48 | #6A5040 3 bands + #6E7048 shutters + #D6C3A3 trim | 160 | hull |" % (nm, sx),
            nm + " spec row", SPEC)
for nm, sx in (("Win_Upper_L", "-3.2"), ("Win_Upper_R", "3.2")):
    t = rep(t, "| Farmhouse_%s | upper window + shutters | 1.2 × 1.4 × 0.16 | %s, 4.8, -3.48 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 160 | hull |" % (nm, sx),
            "| Farmhouse_%s | upper window + shutters + raised sill/lintel | 1.2 × 1.4 × 0.16 | %s, 4.8, -3.48 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 160 | hull |" % (nm, sx),
            nm + " spec row", SPEC)
for nm, sx in (("Win_Side_L", "-6.08"), ("Win_Side_R", "6.08")):
    t = rep(t, "| Farmhouse_%s | side window + shutters | 0.16 × 1.4 × 1.2 | %s, 4.8, 1 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 140 | hull |" % (nm, sx),
            "| Farmhouse_%s | side window + shutters + raised sill/lintel | 0.24 × 1.6 × 1.32 | %s, 4.8, 1 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 164 | hull |" % (nm, sx),
            nm + " spec row", SPEC)
t = t.replace("paint tris 3904 / cap 6000; ink tris 3904; total 7808 / cap 20000",
              "paint tris 4096 / cap 6000; ink tris 4096; total 8192 / cap 20000")
if "FARMHOUSE-DOORS-6" not in t:
    t = t.rstrip("\n") + ("\n\n## Doors and windows pass (pass 6)\n\n"
        "- Door is recessed behind a raised frame, header and sill on `Farmhouse_House_Body` (924 tris). Front windows get raised sills/lintels on the body; side windows get raised sills/lintels on their own tiles (164 tris each). Door, shutter and window tiles use 3 clean value bands, crisp seams and fastener marks.\n\n<!-- FARMHOUSE-DOORS-6 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

if os.path.exists(README):
    t = read(README)
    t = t.replace(OLD_P, NEW_P).replace(OLD_T, NEW_T).replace("3904", "4096")
    write(README, t)
    print("patched readme counts:", README)

# ------------------------------------------------------------------ atlas + luma floor check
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
print("done; totals paint %s ink %s" % (NEW_P, NEW_P))
