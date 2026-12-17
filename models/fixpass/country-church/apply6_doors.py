"""DOORS and WINDOWS region pass for country-church (branch model/country-church).

DOORS + WINDOWS only: doors recessed 60 mm behind a raised frame, header and
lintel cap (real boxes on Nave_Body); every window gets a raised stone sill
box, and the 4 front/rear windows also a raised lintel box. Door, threshold
and window tiles rewritten with 3 clean value bands, crisp seam lines and
small fastener marks. Updates every tri-count assert and spec/README rows.
Idempotent.
"""
import os
import re
import subprocess
import sys
import math

BASE = os.path.join("models", "country-church")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_country_church.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "country-church-paint.png")
SPEC = os.path.join("models", "specs", "country-church.md")
README = os.path.join("models", "README.md")

OLD_P, OLD_T = "5,656", "11,312"
NEW_P, NEW_T = "5,872", "11,744"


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
t = rep(t, '''R_DOOR = [(-7.700, 0.085), (-7.688, 0.085), (-7.676, 0.072), (-7.664, 0.058),
          (-7.658, 0.0), (-7.640, 0.0), (-7.640, 0.012), (-7.600, 0.012),
          (-7.560, 0.012), (-7.560, 0.0), (-7.542, 0.0), (-7.536, 0.058),
          (-7.524, 0.072), (-7.512, 0.085), (-7.500, 0.085)]''',
        '''R_DOOR = [(-7.640, 0.085), (-7.628, 0.085), (-7.616, 0.072), (-7.604, 0.058),
          (-7.598, 0.0), (-7.580, 0.0), (-7.580, 0.012), (-7.540, 0.012),
          (-7.500, 0.012), (-7.500, 0.0), (-7.482, 0.0), (-7.476, 0.058),
          (-7.464, 0.072), (-7.452, 0.085), (-7.440, 0.085)]''',
        "R_DOOR recess", LAYOUT)
t = rep(t, "WIN_R = (1.4, 2.8, 0.18)", "WIN_R = (1.56, 3.06, 0.30)", "WIN_R", LAYOUT)
t = rep(t, "WIN_S = (0.18, 2.8, 1.4)", "WIN_S = (0.30, 2.90, 1.52)", "WIN_S", LAYOUT)
t = rep(t, '    ("Nave_Body", "Paint", (10.0, 5.0, 16.0), (0.0, 3.1, 0.5), "#D6C3A3", 800, "prism",',
        '    ("Nave_Body", "Paint", (10.0, 5.0, 16.24), (0.0, 3.1, 0.38), "#D6C3A3", 848, "prism",',
        "Nave_Body row", LAYOUT)
t = rep(t, '    ("Door_Leaf_L", "Paint", (1.1, 2.6, 0.2), (-0.55, 1.98, -7.6), "#6A5040", 150, "prism",',
        '    ("Door_Leaf_L", "Paint", (1.1, 2.6, 0.2), (-0.55, 1.98, -7.54), "#6A5040", 150, "prism",',
        "Door_Leaf_L", LAYOUT)
t = rep(t, '    ("Door_Leaf_R", "Paint", (1.1, 2.6, 0.2), (0.55, 1.98, -7.6), "#6A5040", 150, "prism",',
        '    ("Door_Leaf_R", "Paint", (1.1, 2.6, 0.2), (0.55, 1.98, -7.54), "#6A5040", 150, "prism",',
        "Door_Leaf_R", LAYOUT)
for nm, cx, col in (("Window_Front_L", -3.2, "#3B4A5A"), ("Window_Front_R", 3.2, "#3B4A5A")):
    t = rep(t, '    ("%s", "Paint", WIN_R, (%s, 3.3, -7.59), "%s", 200, "prism",' % (nm, cx, col),
            '    ("%s", "Paint", WIN_R, (%s, 3.33, -7.65), "%s", 224, "prism",' % (nm, cx, col),
            nm, LAYOUT)
for nm, cx, col in (("Window_Rear_1", -2.4, "#6A5040"), ("Window_Rear_2", 1.0, "#3B4A5A")):
    t = rep(t, '    ("%s", "Paint", WIN_R, (%s, 3.3, 8.59), "%s", 200, "prism",' % (nm, cx, col),
            '    ("%s", "Paint", WIN_R, (%s, 3.33, 8.65), "%s", 224, "prism",' % (nm, cx, col),
            nm, LAYOUT)
for nm, old_x, new_x, cz, col in (("Window_NegX_1", "-5.09", "-5.15", "-4.0", "#3B4A5A"),
                                  ("Window_NegX_2", "-5.09", "-5.15", "0.5", "#3B4A5A"),
                                  ("Window_NegX_3", "-5.09", "-5.15", "5.0", "#3B4A5A"),
                                  ("Window_PosX_1", "5.09", "5.15", "-4.0", "#3B4A5A"),
                                  ("Window_PosX_2", "5.09", "5.15", "0.5", "#6A5040"),
                                  ("Window_PosX_3", "5.09", "5.15", "5.0", "#3B4A5A")):
    t = rep(t, '    ("%s", "Paint", WIN_S, (%s, 3.3, %s), "%s", 200, "prism",' % (nm, old_x, cz, col),
            '    ("%s", "Paint", WIN_S, (%s, 3.25, %s), "%s", 212, "prism",' % (nm, new_x, cz, col),
            nm, LAYOUT)
t = rep(t, "  Base_Piers 180 (rect flat k=23), Nave_Body 800 (rect fan k=100),\n  Roof 700 (gable fan k=35),",
        "  Base_Piers 180 (rect flat k=23), Nave_Body 848 (rect fan k=100 + 4 door-frame boxes),\n  Roof 736 (gable fan k=35 + 3 cap/gutter boxes),", "layout doc counts", LAYOUT, optional=True)
t = rep(t, "  10 windows 200 each = 2000 (rect fan k=25), Sign_Board 60 (rect flat k=8),",
        "  4 front/rear windows 224 each + 6 side windows 212 each = 2168 (rect fan k=25 + sill/lintel boxes), Sign_Board 60 (rect flat k=8),",
        "layout doc windows", LAYOUT, optional=True)
t = t.replace("Total 5656 = spec budget exactly.", "Total 5872 = spec budget exactly.")
t = rep(t, "assert len(PARTS) == 28 and tot == 5656 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "assert len(PARTS) == 28 and tot == 5872 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "layout total assert", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, "# 28 parts (28 hull, 0 detail), 5656 paint + 5656 ink tris, 2 draws, 2 mats,",
        "# 28 parts (28 hull, 0 detail), 5872 paint + 5872 ink tris, 2 draws, 2 mats,",
        "build header", BUILD)
DOOR_FUNCS = '''def _box_list(boxes):
    vs, fs = [], []
    for b in boxes:
        v, f = _region_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs


# DOORS-PASS-6-country-church: recessed doors + raised frames and window sills/lintels
def _doors_extras(name):
    if name == "Nave_Body":
        return _box_list([
            (-1.28, -1.10, 0.68, 3.30, -7.70, -7.50),
            (1.10, 1.28, 0.68, 3.30, -7.70, -7.50),
            (-1.28, 1.28, 3.30, 3.50, -7.70, -7.50),
            (-1.38, 1.38, 3.50, 3.58, -7.74, -7.50),
        ])
    if name.startswith("Window_"):
        p = L.PART_BY_NAME[name]
        cx, cy, cz = p[3]
        sx, sy, sz = p[2]
        if sx > sz:
            if cz < 0:
                z0, z1 = -7.80, -7.50
            else:
                z0, z1 = 8.50, 8.80
            return _box_list([
                (cx - 0.76, cx + 0.76, 1.80, 1.92, z0, z1),
                (cx - 0.78, cx + 0.78, 4.70, 4.86, z0, z1),
            ])
        if cx > 0:
            x0, x1 = 5.00, 5.30
        else:
            x0, x1 = -5.30, -5.00
        return _box_list([
            (x0, x1, 1.80, 1.92, cz - 0.76, cz + 0.76),
        ])
    return [], []


def _region_extras(name):
    if name == "Roof":
        return _roof_extras(name)
    ev, ef = _doors_extras(name)
    if ev:
        return ev, ef
    return [], []
'''
t = rep(t, '''def _region_extras(name):
    if name == "Roof":
        return _roof_extras(name)
    return [], []
''', DOOR_FUNCS, "_region_extras", BUILD)
t = rep(t, "assert src_tris == 5656, src_tris", "assert src_tris == 5872, src_tris", "src_tris assert", BUILD)
t = rep(t, 'root["source_tris"] = 5656', 'root["source_tris"] = 5872', "source_tris prop", BUILD)
t = rep(t, "assert paint_tris == 5656, paint_tris", "assert paint_tris == 5872, paint_tris", "paint_tris assert", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas
t = read(ATLAS)
NEW_DOOR = '''def paint_door(t, col, rng):
    # DP6-DOOR: 3 clean value bands, crisp panel seams, small fastener marks.
    light = mix(col, WOOD_L, 0.50)
    mid = mix(col, WOOD_L, 0.16)
    dark = mix(col, WOOD_D, 0.52)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    panel = mix(WOOD_D, (52, 40, 30), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    for (u0, u1, c) in ((0.0, 0.11, light), (0.89, 1.0, dark)):
        t.rect(u0, 0.0, u1, 1.0, c)
        t.line([(u1 if u0 == 0.0 else u0, 0.0), (u1 if u0 == 0.0 else u0, 1.0)], deep, 2.0)
    for (v0, v1, c) in ((0.0, 0.055, light), (0.44, 0.52, mid), (0.94, 1.0, dark)):
        t.rect(0.0, v0, 1.0, v1, c)
        t.line([(0.0, v1), (1.0, v1)], deep, 2.0)
    for (v0, v1) in ((0.09, 0.42), (0.55, 0.90)):
        h = v1 - v0
        t.rect(0.15, v0, 0.85, v1, panel)
        t.rect(0.15, v0, 0.85, v0 + h * 0.26, mix(panel, (96, 76, 56), 0.45))
        t.rect(0.15, v1 - h * 0.22, 0.85, v1, mix(panel, (30, 24, 20), 0.35))
        t.line([(0.15, v0), (0.85, v0)], deep, 2.0)
        t.line([(0.15, v0), (0.15, v1)], deep, 2.0)
        t.line([(0.15, v1), (0.85, v1)], mix(light, WOOD_L, 0.45), 1.4)
        t.line([(0.85, v0), (0.85, v1)], mix(light, WOOD_L, 0.45), 1.4)
        for (nu, nv) in ((0.20, v0 + 0.024), (0.80, v0 + 0.024), (0.20, v1 - 0.026), (0.80, v1 - 0.026)):
            t.rect(nu - 0.014, nv - 0.012, nu + 0.014, nv + 0.012, deep)
            t.rect(nu - 0.007, nv - 0.006, nu + 0.007, nv + 0.006, mix(light, (226, 196, 160), 0.35))
    t.line([(0.0, 0.10), (0.50, 0.02), (1.0, 0.10)], deep, 1.6)
    for vv in (0.16, 0.80):
        t.rect(0.0, vv, 0.20, vv + 0.045, H("#56606A"))
        t.rect(0.0, vv, 0.20, vv + 0.014, mix(H("#56606A"), (214, 220, 224), 0.45))
        t.rect(0.0, vv + 0.032, 0.20, vv + 0.045, deep)
        for nu in (0.035, 0.10, 0.165):
            t.rect(nu - 0.010, vv + 0.018, nu + 0.010, vv + 0.028, deep)
    t.ell(0.075, 0.62, 0.042, 0.032, H("#56606A"))
    t.ell(0.075, 0.62, 0.024, 0.017, deep)
    t.ell(0.067, 0.612, 0.010, 0.007, mix(H("#56606A"), (214, 220, 224), 0.45))
    for uu in (0.30, 0.50, 0.70):
        t.rect(uu - 0.014, 0.468, uu + 0.014, 0.492, deep)
        t.rect(uu - 0.006, 0.474, uu + 0.006, 0.486, mix(light, (226, 196, 160), 0.35))


'''
NEW_THRESHOLD = '''def paint_threshold(t, col, rng):
    # DP6-THRESH: 3 clean bands, crisp edges, small fastener marks.
    light = mix(col, (226, 196, 160), 0.40)
    mid = mix(col, WOOD_L, 0.16)
    dark = mix(col, WOOD_D, 0.52)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 1.0, 0.10, light)
    t.rect(0.0, 0.86, 1.0, 1.0, dark)
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.8)
    t.rect(0.10, 0.36, 0.90, 0.56, mix(col, (180, 150, 112), 0.30))
    t.rect(0.10, 0.46, 0.90, 0.56, mix(col, light, 0.35))
    for nu in (0.06, 0.16, 0.84, 0.94):
        t.rect(nu - 0.014, 0.60, nu + 0.014, 0.76, deep)
        t.rect(nu - 0.006, 0.66, nu + 0.006, 0.70, mix(light, (226, 196, 160), 0.35))


'''
NEW_WINDOW = '''def paint_window(t, col, rng, boarded=False):
    # DP6-WINDOW: clean 3-band trim, crisp pane seams, small fastener marks.
    trim = CREAM
    t_light = mix(trim, (252, 246, 232), 0.42)
    t_mid = mix(trim, PEEL, 0.16)
    t_dark = mix(PEEL, trim, 0.35)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, t_mid)
    t.rect(0.0, 0.0, 0.06, 1.0, t_light)
    t.rect(0.94, 0.0, 1.0, 1.0, t_dark)
    t.line([(0.06, 0.0), (0.06, 1.0)], deep, 1.8)
    t.line([(0.94, 0.0), (0.94, 1.0)], deep, 1.8)
    u0, u1 = 0.07, 0.93
    for (v0, v1) in PANES:
        h = v1 - v0
        if boarded:
            board = col
            bl = mix(board, WOOD_L, 0.50)
            bm = mix(board, WOOD_L, 0.16)
            bd = mix(board, WOOD_D, 0.52)
            ddeep = mix(WOOD_D, (22, 18, 14), 0.30)
            t.rect(u0, v0, u1, v1, bm)
            t.rect(u0, v0, u1, v0 + h * 0.30, bl)
            t.rect(u0, v0 + h * 0.68, u1, v1, bd)
            for k in (1, 2):
                vv = v0 + h * k / 3.0
                t.line([(u0, vv), (u1, vv)], ddeep, 1.8)
                t.line([(u0, vv + 0.005), (u1, vv + 0.005)], mix(bm, bl, 0.55), 1.0)
            for nv in (v0 + 0.012, v1 - 0.014):
                for nu in (u0 + 0.035, (u0 + u1) * 0.5, u1 - 0.035):
                    t.rect(nu - 0.012, nv - 0.010, nu + 0.012, nv + 0.010, ddeep)
                    t.rect(nu - 0.006, nv - 0.005, nu + 0.006, nv + 0.005, mix(bl, (226, 196, 160), 0.40))
        else:
            glass = col
            gl = mix(glass, (126, 146, 164), 0.40)
            gd = mix(glass, (44, 56, 70), 0.30)
            gdeep = mix(glass, (24, 30, 40), 0.42)
            t.rect(u0, v0, u1, v1, glass)
            t.rect(u0, v0, u1, v0 + h * 0.30, gl)
            t.rect(u0, v0 + h * 0.68, u1, v1, gd)
            t.poly([(u0 + 0.09, v1 - 0.008), (u0 + 0.25, v1 - 0.008),
                    (u0 + 0.13, v0 + 0.008), (u0 + 0.05, v0 + 0.008)],
                   mix(glass, (176, 196, 210), 0.45))
            t.poly([(u0 + 0.34, v1 - 0.008), (u0 + 0.43, v1 - 0.008),
                    (u0 + 0.31, v0 + 0.008), (u0 + 0.25, v0 + 0.008)],
                   mix(glass, (156, 176, 194), 0.32))
            t.line([(u0 + 0.04, v0 + 0.012), (u1 - 0.04, v0 + 0.012)], gdeep, 1.1)
            t.line([(u0 + 0.04, v1 - 0.012), (u1 - 0.04, v1 - 0.012)], mix(gl, (206, 220, 230), 0.30), 1.1)
        t.line([(u0, v0), (u1, v0)], deep, 1.8)
        t.line([(u0, v1), (u1, v1)], deep, 1.8)
        t.line([(u0, v0), (u0, v1)], deep, 1.8)
        t.line([(u1, v0), (u1, v1)], deep, 1.8)
        t.rect(u0 + 0.015, v0 + 0.006, u0 + 0.033, v0 + 0.018, deep)
        t.rect(u1 - 0.033, v0 + 0.006, u1 - 0.015, v0 + 0.018, deep)
    t.rect(0.0, 0.0, 1.0, 0.035, t_light)
    t.rect(0.0, 0.965, 1.0, 1.0, t_dark)
    t.line([(0.0, 0.035), (1.0, 0.035)], deep, 1.8)
    t.line([(0.0, 0.965), (1.0, 0.965)], deep, 1.8)
    for nu in (0.12, 0.30, 0.70, 0.88):
        t.rect(nu - 0.012, 0.010, nu + 0.012, 0.026, deep)
        t.rect(nu - 0.005, 0.014, nu + 0.005, 0.022, t_light)


'''
t = replace_func(t, "paint_door", "def paint_threshold(", NEW_DOOR, "# DP6-DOOR:")
t = replace_func(t, "paint_threshold", "# glass pane v-ranges", NEW_THRESHOLD, "# DP6-THRESH:")
t = replace_func(t, "paint_window", "def paint_sign_board(", NEW_WINDOW, "# DP6-WINDOW:")
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| CountryChurch_Nave_Body | white clapboard box | 10 × 5 × 16 | 0, 3.1, 0.5 | #D6C3A3 + #A8946F peeling paint | 800 | hull |",
        "| CountryChurch_Nave_Body | white clapboard box + raised door frame, header and lintel cap | 10 × 5 × 16.24 | 0, 3.1, 0.38 | #D6C3A3 3 bands + #A8946F trim | 848 | hull |",
        "Nave_Body spec row", SPEC)
t = rep(t, "| CountryChurch_Door_Leaf_L | double door leaf, half of one shared pointed arch | 1.1 × 2.6 × 0.2 | -0.55, 1.98, -7.6 | #6A5040 + #43332A panels | 150 | hull |",
        "| CountryChurch_Door_Leaf_L | recessed double door leaf, half of one shared pointed arch | 1.1 × 2.6 × 0.2 | -0.55, 1.98, -7.54 | #6A5040 3 bands + #43332A panels | 150 | hull |",
        "Door_Leaf_L spec row", SPEC)
t = rep(t, "| CountryChurch_Door_Leaf_R | double door leaf, mirrored half of one shared pointed arch | 1.1 × 2.6 × 0.2 | 0.55, 1.98, -7.6 | #6A5040 + #43332A panels | 150 | hull |",
        "| CountryChurch_Door_Leaf_R | recessed double door leaf, mirrored half of one shared pointed arch | 1.1 × 2.6 × 0.2 | 0.55, 1.98, -7.54 | #6A5040 3 bands + #43332A panels | 150 | hull |",
        "Door_Leaf_R spec row", SPEC)
for nm, sx, col in (("Window_Front_L", "-3.2", "#3B4A5A"), ("Window_Front_R", "3.2", "#3B4A5A")):
    t = rep(t, "| CountryChurch_%s | tall narrow window, glass + trim | 1.4 × 2.8 × 0.18 | %s, 3.3, -7.59 | %s glass + #D6C3A3 trim | 200 | hull |" % (nm, sx, col),
            "| CountryChurch_%s | tall narrow window, glass + trim, raised sill and lintel | 1.56 × 3.06 × 0.3 | %s, 3.33, -7.65 | %s glass + #D6C3A3 trim | 224 | hull |" % (nm, sx, col),
            nm + " spec row", SPEC)
t = rep(t, "| CountryChurch_Window_Rear_1 | tall narrow window, boarded | 1.4 × 2.8 × 0.18 | -2.4, 3.3, 8.59 | #6A5040 boards + #D6C3A3 trim | 200 | hull |",
        "| CountryChurch_Window_Rear_1 | tall narrow window, boarded, raised sill and lintel | 1.56 × 3.06 × 0.3 | -2.4, 3.33, 8.65 | #6A5040 boards + #D6C3A3 trim | 224 | hull |",
        "Rear_1 spec row", SPEC)
t = rep(t, "| CountryChurch_Window_Rear_2 | tall narrow window, glass + trim | 1.4 × 2.8 × 0.18 | 2.4, 3.3, 8.59 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |",
        "| CountryChurch_Window_Rear_2 | tall narrow window, glass + trim, raised sill and lintel | 1.56 × 3.06 × 0.3 | 1.0, 3.33, 8.65 | #3B4A5A glass + #D6C3A3 trim | 224 | hull |",
        "Rear_2 spec row", SPEC)
for nm, old_x, new_x, cz in (("NegX_1", "-5.09", "-5.15", "-4"), ("NegX_2", "-5.09", "-5.15", "0.5"),
                             ("NegX_3", "-5.09", "-5.15", "5"), ("PosX_1", "5.09", "5.15", "-4")):
    t = rep(t, "| CountryChurch_Window_%s | tall narrow window, glass + trim | 0.18 × 2.8 × 1.4 | %s, 3.3, %s | #3B4A5A glass + #D6C3A3 trim | 200 | hull |" % (nm, old_x, cz),
            "| CountryChurch_Window_%s | tall narrow window, glass + trim, raised sill | 0.3 × 2.9 × 1.52 | %s, 3.25, %s | #3B4A5A glass + #D6C3A3 trim | 212 | hull |" % (nm, new_x, cz),
            nm + " spec row", SPEC)
t = rep(t, "| CountryChurch_Window_PosX_2 | tall narrow window, boarded | 0.18 × 2.8 × 1.4 | 5.09, 3.3, 0.5 | #6A5040 boards + #D6C3A3 trim | 200 | hull |",
        "| CountryChurch_Window_PosX_2 | tall narrow window, boarded, raised sill | 0.3 × 2.9 × 1.52 | 5.15, 3.25, 0.5 | #6A5040 boards + #D6C3A3 trim | 212 | hull |",
        "PosX_2 spec row", SPEC)
t = rep(t, "| CountryChurch_Window_PosX_3 | tall narrow window, glass + trim | 0.18 × 2.8 × 1.4 | 5.15, 3.3, 5 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |",
        "| CountryChurch_Window_PosX_3 | tall narrow window, glass + trim, raised sill | 0.3 × 2.9 × 1.52 | 5.15, 3.25, 5 | #3B4A5A glass + #D6C3A3 trim | 212 | hull |",
        "optional", SPEC)
# PosX_3 original x is 5.09
t = rep(t, "| CountryChurch_Window_PosX_3 | tall narrow window, glass + trim | 0.18 × 2.8 × 1.4 | 5.09, 3.3, 5 | #3B4A5A glass + #D6C3A3 trim | 200 | hull |",
        "| CountryChurch_Window_PosX_3 | tall narrow window, glass + trim, raised sill | 0.3 × 2.9 × 1.52 | 5.15, 3.25, 5 | #3B4A5A glass + #D6C3A3 trim | 212 | hull |",
        "PosX_3 spec row", SPEC)
t = t.replace("paint tris 5656 / cap 6000; ink tris 5656; total 11312 / cap 20000",
              "paint tris 5872 / cap 6000; ink tris 5872; total 11744 / cap 20000")
if "DOORS-PASS-6-country-church" not in t:
    t = t.rstrip("\n") + ("\n\n## Doors and windows pass (pass 6)\n\n"
        "- Doors sit 60 mm recessed behind a raised frame, header and lintel cap on `CountryChurch_Nave_Body` (848 tris). All 10 windows get a raised stone sill; the 4 front/rear windows also a raised lintel. Door, threshold and window tiles use 3 clean value bands, crisp pane/panel seams and fastener marks.\n\n<!-- DOORS-PASS-6-country-church -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

# ------------------------------------------------------------------ README
if os.path.exists(README):
    t = read(README)
    t = re.sub(r"(\| `country-church` \| )%s \| %s \| %s \|" % (OLD_P, OLD_P, OLD_T),
               lambda m: m.group(1) + "%s | %s | %s |" % (NEW_P, NEW_P, NEW_T), t)
    t = t.replace("| %s | %s | %s | 28/28 | 0 | 0 | 2 | 1024 |" % (OLD_P, OLD_P, OLD_T),
                  "| %s | %s | %s | 28/28 | 0 | 0 | 2 | 1024 |" % (NEW_P, NEW_P, NEW_T))
    t = t.replace("%s paint tris" % OLD_P, "%s paint tris" % NEW_P)
    t = t.replace("%s ink tris" % OLD_P, "%s ink tris" % NEW_P)
    t = t.replace("Total %s = spec budget exactly" % OLD_P, "Total %s = spec budget exactly" % NEW_P)
    write(README, t)
    print("patched readme totals:", README)

# ------------------------------------------------------------------ atlas run + luma floor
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
