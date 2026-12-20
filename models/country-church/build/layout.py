"""Shared layout for country-church (spec models/specs/country-church.md).

Spec coordinates: +X is the sheet's LEFT side, y up, front = -Z.
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_country_church.py (inside Blender).

Rebuild of the white clapboard country church from Drive master sheet
`roger-church-variants-ref-sheet.webp` (id 13Q4UxzGfYb4XaaIVlwf9QgYNfpXwDknW,
left variant). White clapboard nave, grey standing-seam metal gable roof,
square louvered belfry steeple with octagonal spire and cross on the ridge
near the front gable, pointed-arch stained-glass windows (11: front 2,
+X sheet side 4 with the front one boarded, -X side 3, rear 2 with one
boarded), blue-grey double door in white trim on a 3-riser stone stair,
stone plinth, roofed wooden notice board with one blank sheet, 2 kudzu masses.

Model bounds: x -7.5..7.5, y 0..17.26, z -10.5..10.5 (15 x 21 x 17.26 m).
Nave x -5..5, z -7.5..8.5; roof x -5.6..5.6, z -8..9, ridge y 10.75
(sheet gable rise 0.92 x wall 5.60 = 5.15), eaves y 5.6; steeple at z -5.8,
belfry 1.95 tall, sheet-ratio spire 3.49 tall (1.79 x belfry, base 0.80 x
belfry width), cross top 17.26; stair to z -9.30; notice board on the front
wall at the -X end (x -5.00, clear of every window); kudzu front +X front
corner, kudzu rear -X rear.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from geometry import gen_prism, gen_extrude, tri_count, bbox_of  # noqa: E402

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "CountryChurch"
ROOT_NAME = "country-church"
MAT_NAME = "mat_country-church"
ATLAS_IMG = "TX_CountryChurch_paint"
SIZE = (15.0, 21.0, 17.26)
BOUNDS = (-7.5, 7.5, 0.0, 17.26, -10.5, 10.5)

# palette from Drive sheet swatches (weathered white clapboard, cream trim,
# grey-blue metal roof with rust, blue-grey door, boarding wood, stone,
# sage kudzu, stained glass)
CLAP = "#E4DAC3"
TRIM = "#D6CBAF"
ROOF = "#8C9396"
RUST = "#9A5A40"
BLUE = "#7C97A8"
WOOD = "#A47E58"
STONE = "#CFC7B8"
KUDZU = "#7E8E64"
GLASS = "#5E7A82"
IRON = "#8A8D89"

# main dimensions
WALL_X = 5.0
WALL_T = 0.30
WALL_TOP = 5.60
Z_FRONT = -7.5
Z_BACK = 8.5
ROOF_HW = 5.6
Y_RIDGE = 10.75          # wall 5.60 + sheet gable rise 0.92 x 5.60 = 5.15
Y_EAVE = 5.60
ROOF_T = 0.26
Z_ROOF_F = -8.0
Z_ROOF_B = 9.0
STEEPLE_Z = -5.8
WIN_Y0 = 1.55
WIN_SPRING = 3.55
WIN_Y1 = 4.45
WIN_W = 1.10
DOOR_BOT = 0.45
DOOR_H = 2.40
SIGN_X = -5.00
SIGN_Z = -9.03


def ry(y0, y1, k, ins):
    assert k % 2 == 1 and k >= 2, k
    return [(round(y0 + (y1 - y0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def rx(x0, x1, k, ins):
    assert k % 2 == 1 and k >= 2, k
    return [(round(x0 + (x1 - x0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def rz(z0, z1, k, ins):
    assert k % 2 == 1 and k >= 2, k
    return [(round(z0 + (z1 - z0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def P(name, size, pos, col, style, axis, rings, prof="rect", cap="fan", c=0.0, scale=None, desc=""):
    prm = dict(axis=axis, prof=prof, c=c, cap=cap, rings=rings, style=style)
    if scale is not None:
        prm["scale"] = scale
    vs, fs = gen_prism(prm, pos, size)
    tris = tri_count(vs, fs)
    return (name, "Paint", size, pos, col, tris, "prism", dict(prm, desc=desc))


def E(name, pts, axis, t0, t1, col, style, seg=1, desc=""):
    vs, fs = gen_extrude(pts, axis, t0, t1, seg)
    pos, size = bbox_of(vs)
    tris = tri_count(vs, fs)
    prm = dict(kind="extrude", pts=pts, axis=axis, t0=t0, t1=t1, seg=seg, style=style, desc=desc)
    return (name, "Paint", size, pos, col, tris, "extrude", prm)


PARTS = [
    # ================= ROOF, GABLES, STEEPLE (stage 1) =================
    E("Roof_L", [(-ROOF_HW, Y_EAVE - ROOF_T), (-ROOF_HW, Y_EAVE), (0.0, Y_RIDGE), (0.0, Y_RIDGE - ROOF_T)],
      "z", Z_ROOF_F, Z_ROOF_B, ROOF, "roof", seg=16,
      desc="grey standing-seam metal roof slope -X, ridge y 10.75 at x 0 down to eave y 5.60 at x -5.6 (sheet pitch 0.92), z -8..9; 3 bands + ordered hatch on the dark band"),
    E("Roof_R", [(0.0, Y_RIDGE - ROOF_T), (0.0, Y_RIDGE), (ROOF_HW, Y_EAVE), (ROOF_HW, Y_EAVE - ROOF_T)],
      "z", Z_ROOF_F, Z_ROOF_B, ROOF, "roof", seg=16,
      desc="grey standing-seam metal roof slope +X, ridge y 10.75 at x 0 down to eave y 5.60 at x 5.6 (sheet pitch 0.92), z -8..9; 3 bands + ordered hatch on the dark band"),
    P("Ridge_Cap", (0.34, 0.14, 17.0), (0.0, Y_RIDGE + 0.07, 0.5), ROOF, "roof", "z", rz(Z_ROOF_F, Z_ROOF_B, 9, 0.01),
      desc="metal ridge cap along z at y 10.75-10.89, x -0.17..0.17, z -8..9"),
    E("Gable_F", [(-WALL_X, WALL_TOP), (WALL_X, WALL_TOP), (0.0, 10.47)], "z", -7.5, -7.2, CLAP, "gable", seg=1,
      desc="front white clapboard gable triangle, base y 5.60 at x -5..5, apex y 10.47 at x 0, z -7.5..-7.2"),
    E("Gable_B", [(-WALL_X, WALL_TOP), (WALL_X, WALL_TOP), (0.0, 10.47)], "z", 8.2, 8.5, CLAP, "gable", seg=1,
      desc="back white clapboard gable triangle, base y 5.60, apex y 10.47, z 8.2..8.5"),
    P("Eave_Fascia_L", (0.16, 0.24, 17.0), (-5.6, 5.50, 0.5), TRIM, "trim", "z", rz(Z_ROOF_F, Z_ROOF_B, 9, 0.01),
      desc="white eave fascia board on the -X eave, x -5.68..-5.52, y 5.38..5.62, z -8..9"),
    P("Eave_Fascia_R", (0.16, 0.24, 17.0), (5.6, 5.50, 0.5), TRIM, "trim", "z", rz(Z_ROOF_F, Z_ROOF_B, 9, 0.01),
      desc="white eave fascia board on the +X eave, x 5.52..5.68, y 5.38..5.62, z -8..9"),
    E("Gable_Trim_FL", [(0.0, 10.85), (-5.70, 5.63), (-5.70, 5.37), (0.0, 10.59)], "z", -8.14, -7.94, TRIM, "trim", seg=8,
      desc="white raking bargeboard front -X roof edge, z -8.14..-7.94, ridge 10.85 to eave 5.63"),
    E("Gable_Trim_FR", [(0.0, 10.85), (5.70, 5.63), (5.70, 5.37), (0.0, 10.59)], "z", -8.14, -7.94, TRIM, "trim", seg=8,
      desc="white raking bargeboard front +X roof edge, z -8.14..-7.94, ridge 10.85 to eave 5.63"),
    E("Gable_Trim_BL", [(0.0, 10.85), (-5.70, 5.63), (-5.70, 5.37), (0.0, 10.59)], "z", 8.94, 9.14, TRIM, "trim", seg=8,
      desc="white raking bargeboard back -X roof edge, z 8.94..9.14, ridge 10.85 to eave 5.63"),
    E("Gable_Trim_BR", [(0.0, 10.85), (5.70, 5.63), (5.70, 5.37), (0.0, 10.59)], "z", 8.94, 9.14, TRIM, "trim", seg=8,
      desc="white raking bargeboard back +X roof edge, z 8.94..9.14, ridge 10.85 to eave 5.63"),
    P("Steeple_Base", (1.90, 1.70, 1.90), (0.0, 10.15, STEEPLE_Z), CLAP, "clapboard", "y", ry(9.30, 11.00, 9, 0.02),
      desc="white clapboard steeple base 1.90 x 1.70 x 1.90 on the ridge at z -5.8, y 9.30-11.00"),
    P("Steeple_Belfry", (1.60, 1.95, 1.60), (0.0, 11.975, STEEPLE_Z), CLAP, "belfry", "y", ry(11.00, 12.95, 5, 0.015),
      desc="belfry 1.60 x 1.95 x 1.60, y 11.00-12.95 (sheet 34 px = 1.94 m), one pointed-arch louvered opening per face"),
    P("Steeple_Skirt", (2.15, 0.22, 2.15), (0.0, 13.06, STEEPLE_Z), TRIM, "trim", "y",
      [(12.95, 0.0), (13.17, 0.0)], cap="flat",
      desc="white flared steeple cornice / skirt 2.15 x 0.22 x 2.15, y 12.95-13.17"),
    P("Steeple_Spire", (1.28, 3.49, 1.28), (0.0, 14.915, STEEPLE_Z), ROOF, "roof", "y",
      [(13.17, 0.0), (16.66, 0.0)], prof="oct", c=0.26, scale=[(1.0, 1.0), (0.05, 0.05)],
      desc="sheet-ratio octagonal grey metal spire: base 1.28 m (0.80 x belfry 1.60), 3.49 tall (1.79 x belfry 1.95; sheet 61 px vs 34 px), y 13.17-16.66, tapered to the cross"),
    P("Steeple_Cross_V", (0.12, 0.60, 0.12), (0.0, 16.96, STEEPLE_Z), IRON, "steel", "y",
      [(16.66, 0.0), (17.26, 0.0)], cap="flat",
      desc="cross vertical post 0.12 x 0.60 x 0.12 at z -5.8, y 16.66-17.26 (top = model top 17.26)"),
    P("Steeple_Cross_H", (0.50, 0.12, 0.12), (0.0, 17.05, STEEPLE_Z), IRON, "steel", "x",
      [(-0.25, 0.0), (0.25, 0.0)], cap="flat",
      desc="cross horizontal bar 0.50 x 0.12 x 0.12 at z -5.8, y 16.99-17.11"),
    P("Gable_Louver_F", (0.62, 0.75, 0.14), (0.0, 9.25, -7.57), TRIM, "smalllouver", "y",
      [(8.875, 0.0), (9.625, 0.0)], cap="flat",
      desc="front gable attic louver 0.62 x 0.75 at x 0, y 8.875-9.625 (0.85 m below apex 10.47), z -7.64..-7.50"),

    # ================= DOORS, WINDOWS, STEPS, LOUVER (stage 2) =================
    P("Step_Landing", (3.0, 0.45, 0.70), (0.0, 0.225, -7.85), STONE, "step", "y", ry(0.0, 0.45, 7, 0.015),
      desc="stone front landing 3.0 w x 0.45 h x 0.70 d, top 0.45, z -8.20..-7.50"),
    P("Step_Upper", (3.0, 0.30, 0.55), (0.0, 0.15, -8.475), STONE, "step", "y", ry(0.0, 0.30, 5, 0.015),
      desc="stone upper front step 3.0 w, top 0.30, z -8.75..-8.20"),
    P("Step_Lower", (3.0, 0.15, 0.55), (0.0, 0.075, -9.025), STONE, "step", "y", ry(0.0, 0.15, 5, 0.015),
      desc="stone lower front step 3.0 w, top 0.15, z -9.30..-8.75"),
    P("Door_Threshold", (2.40, 0.10, 0.40), (0.0, 0.50, -7.62), STONE, "stone", "y",
      [(0.45, 0.0), (0.55, 0.0)], cap="flat",
      desc="stone door threshold 2.40 x 0.10 x 0.40, top 0.55, z -7.82..-7.42"),
    P("Door_Leaf_R", (0.98, DOOR_H, 0.14), (0.49, 1.65, -7.57), BLUE, "doorfront", "y",
      ry(DOOR_BOT, DOOR_BOT + DOOR_H, 9, 0.02),
      desc="blue-grey front double door right leaf 0.98 x 2.40 m at x 0..0.98, y 0.45-2.85, 2x3 glazed panes + lower panel, brass handle"),
    P("Door_Leaf_L", (0.98, DOOR_H, 0.14), (-0.49, 1.65, -7.57), BLUE, "doorfront", "y",
      ry(DOOR_BOT, DOOR_BOT + DOOR_H, 9, 0.02),
      desc="blue-grey front double door left leaf 0.98 x 2.40 m at x -0.98..0, y 0.45-2.85, 2x3 glazed panes + lower panel, brass handle"),
    P("Door_Surround_L", (0.22, 2.55, 0.20), (-1.11, 1.725, -7.58), TRIM, "trim", "y", ry(0.45, 3.00, 5, 0.012),
      desc="white door surround pilaster left 0.22 x 2.55, x -1.22..-1.00, y 0.45-3.00"),
    P("Door_Surround_R", (0.22, 2.55, 0.20), (1.11, 1.725, -7.58), TRIM, "trim", "y", ry(0.45, 3.00, 5, 0.012),
      desc="white door surround pilaster right 0.22 x 2.55, x 1.00-1.22, y 0.45-3.00"),
    P("Door_Surround_Head", (2.44, 0.25, 0.24), (0.0, 3.125, -7.59), TRIM, "trim", "y", ry(3.00, 3.25, 3, 0.012),
      desc="white door surround head trim 2.44 x 0.25, y 3.00-3.25; surround overall 2.44 x 2.80"),
]

# ---- pointed-arch windows: 1.10 w x 2.90 h at y 1.55-4.45 + sill 1.36 x 0.14 ----
# name, wall, u centre (x on front/back, z on sides), style
WINDOWS = [
    ("Window_Front_L", "front", -3.20, "glass"),
    ("Window_Front_R", "front", 3.20, "glass"),
    ("Window_PosX_1", "posx", -5.0, "winboard"),      # sheet visible side, front-most: boarded planks
    ("Window_PosX_2", "posx", -1.2, "glass"),
    ("Window_PosX_3", "posx", 2.6, "glass"),
    ("Window_PosX_4", "posx", 6.4, "glass"),
    ("Window_NegX_1", "negx", -4.0, "glass"),
    ("Window_NegX_2", "negx", 0.5, "glass"),
    ("Window_NegX_3", "negx", 5.0, "glass"),
    ("Window_Rear_1", "rear", -2.40, "winboard2d"),   # 3 diagonal planks
    ("Window_Rear_2", "rear", 1.00, "glass"),
]
WIN_STYLE = {}
SILL_Y0, SILL_Y1 = 1.41, 1.55
for _n, _wall, _u, _st in WINDOWS:
    WIN_STYLE[_n] = _st
    if _wall == "front":
        _pts = [(_u - WIN_W / 2, WIN_Y0), (_u + WIN_W / 2, WIN_Y0),
                (_u + WIN_W / 2, WIN_SPRING), (_u, WIN_Y1), (_u - WIN_W / 2, WIN_SPRING)]
        PARTS.append(E(_n, _pts, "z", -7.64, -7.49, GLASS, _st, seg=4,
                       desc="%s pointed-arch window 1.10 x 2.90 m at x %.2f, y 1.55-4.45, front wall" % (_st, _u)))
        PARTS.append(P("Sill_" + _n, (1.36, SILL_Y1 - SILL_Y0, 0.22), (_u, (SILL_Y0 + SILL_Y1) / 2, -7.58),
                       STONE, "trim", "y", [(SILL_Y0, 0.0), (SILL_Y1, 0.0)], cap="flat",
                       desc="proud white stone sill 1.36 x 0.14 under %s" % _n))
    elif _wall == "rear":
        _pts = [(_u - WIN_W / 2, WIN_Y0), (_u + WIN_W / 2, WIN_Y0),
                (_u + WIN_W / 2, WIN_SPRING), (_u, WIN_Y1), (_u - WIN_W / 2, WIN_SPRING)]
        PARTS.append(E(_n, _pts, "z", 8.49, 8.64, GLASS, _st, seg=4,
                       desc="%s pointed-arch window 1.10 x 2.90 m at x %.2f, y 1.55-4.45, rear wall" % (_st, _u)))
        PARTS.append(P("Sill_" + _n, (1.36, SILL_Y1 - SILL_Y0, 0.22), (_u, (SILL_Y0 + SILL_Y1) / 2, 8.58),
                       STONE, "trim", "y", [(SILL_Y0, 0.0), (SILL_Y1, 0.0)], cap="flat",
                       desc="proud white stone sill 1.36 x 0.14 under %s" % _n))
    elif _wall == "posx":
        _pts = [(_u - WIN_W / 2, WIN_Y0), (_u + WIN_W / 2, WIN_Y0),
                (_u + WIN_W / 2, WIN_SPRING), (_u, WIN_Y1), (_u - WIN_W / 2, WIN_SPRING)]
        PARTS.append(E(_n, _pts, "x", 4.86, 5.14, GLASS, _st, seg=4,
                       desc="%s pointed-arch window 1.10 x 2.90 m at z %.2f, y 1.55-4.45, +X sheet wall" % (_st, _u)))
        PARTS.append(P("Sill_" + _n, (0.22, SILL_Y1 - SILL_Y0, 1.36), (5.08, (SILL_Y0 + SILL_Y1) / 2, _u),
                       STONE, "trim", "y", [(SILL_Y0, 0.0), (SILL_Y1, 0.0)], cap="flat",
                       desc="proud white stone sill 1.36 x 0.14 under %s" % _n))
    else:
        _pts = [(_u - WIN_W / 2, WIN_Y0), (_u + WIN_W / 2, WIN_Y0),
                (_u + WIN_W / 2, WIN_SPRING), (_u, WIN_Y1), (_u - WIN_W / 2, WIN_SPRING)]
        PARTS.append(E(_n, _pts, "x", -5.14, -4.86, GLASS, _st, seg=4,
                       desc="%s pointed-arch window 1.10 x 2.90 m at z %.2f, y 1.55-4.45, -X wall" % (_st, _u)))
        PARTS.append(P("Sill_" + _n, (0.22, SILL_Y1 - SILL_Y0, 1.36), (-5.08, (SILL_Y0 + SILL_Y1) / 2, _u),
                       STONE, "trim", "y", [(SILL_Y0, 0.0), (SILL_Y1, 0.0)], cap="flat",
                       desc="proud white stone sill 1.36 x 0.14 under %s" % _n))

PARTS.extend([
    # ================= WALLS (stage 3) =================
    P("Wall_Front", (10.0, 5.60, 0.30), (0.0, 2.80, -7.35), CLAP, "clapboard", "y", ry(0.0, 5.60, 57, 0.02),
      desc="front white clapboard wall 10.0 x 5.60 m, 28 laps, z -7.5..-7.2, wall top 5.60"),
    P("Wall_Back", (10.0, 5.60, 0.30), (0.0, 2.80, 8.35), CLAP, "clapboard", "y", ry(0.0, 5.60, 57, 0.02),
      desc="back white clapboard wall 10.0 x 5.60 m, z 8.2..8.5"),
    P("Wall_L", (0.30, 5.60, 15.40), (-4.85, 2.80, 0.5), CLAP, "clapboard", "y", ry(0.0, 5.60, 57, 0.02),
      desc="-X white clapboard wall 15.40 m deep, x -5.0..-4.7, z -7.2..8.2, three windows"),
    P("Wall_R", (0.30, 5.60, 15.40), (4.85, 2.80, 0.5), CLAP, "clapboard", "y", ry(0.0, 5.60, 57, 0.02),
      desc="+X (sheet side) white clapboard wall 15.40 m deep, x 4.7..5.0, z -7.2..8.2, four windows (front one boarded)"),

    # ================= GROUND: PLINTH, NOTICE BOARD, KUDZU (stage 4) =================
    P("Foundation_F", (10.28, 0.55, 0.28), (0.0, 0.275, -7.50), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip front 0.55 m high, 0.14 m proud, z -7.64..-7.36"),
    P("Foundation_B", (10.28, 0.55, 0.28), (0.0, 0.275, 8.50), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip back 0.55 m high, 0.14 m proud, z 8.36..8.64"),
    P("Foundation_L", (0.28, 0.55, 16.0), (-5.00, 0.275, 0.5), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip -X 0.55 m high, 0.14 m proud, x -5.14..-4.86, z -7.5..8.5"),
    P("Foundation_R", (0.28, 0.55, 16.0), (5.00, 0.275, 0.5), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip +X 0.55 m high, 0.14 m proud, x 4.86..5.14, z -7.5..8.5"),
    P("Sign_Post_A", (0.14, 1.95, 0.14), (SIGN_X + 0.75, 0.975, SIGN_Z), WOOD, "wood", "y", ry(0.0, 1.95, 5, 0.02),
      desc="notice board post A 0.14 x 1.95 m at x -4.25, z -9.03 (at the -X end of the front wall, clear of window Front_L x -3.75..-2.65)"),
    P("Sign_Post_B", (0.14, 1.95, 0.14), (SIGN_X - 0.75, 0.975, SIGN_Z), WOOD, "wood", "y", ry(0.0, 1.95, 5, 0.02),
      desc="notice board post B 0.14 x 1.95 m at x -5.75, z -9.03"),
    P("Sign_Board", (1.90, 1.15, 0.12), (SIGN_X, 1.42, -8.96), WOOD, "noticeboard", "y", ry(0.845, 1.995, 3, 0.02),
      cap="flat",
      desc="roofed wooden notice board 1.90 x 1.15 m at x -5.95..-4.05, y 0.845-1.995, z -9.02..-8.90, one blank paper sheet; no window behind it (nearest window right edge -3.75)"),
    E("Sign_Roof_F", [(-10.50, 2.02), (-9.06, 2.30), (-9.06, 2.20), (-10.50, 1.92)], "x", -6.20, -3.80,
      ROOF, "roof", seg=2, desc="notice board metal roof front slope, ridge z -9.06 y 2.30 down to z -10.50 y 2.02, x -6.20..-3.80 (sets front bound z -10.50)"),
    E("Sign_Roof_B", [(-9.06, 2.30), (-7.44, 2.02), (-7.44, 1.92), (-9.06, 2.20)], "x", -6.20, -3.80,
      ROOF, "roof", seg=2, desc="notice board metal roof back slope, ridge z -9.06 y 2.30 down to the front wall face z -7.44 (embedded 0.06 m, touches Wall_Front), x -6.20..-3.80; right edge -3.80 stays 0.05 m clear of window Front_L left edge -3.75"),
    P("Kudzu_Front", (2.60, 3.20, 2.80), (6.20, 1.60, -6.90), KUDZU, "kudzu", "y",
      [(0.0, 0.0), (0.30, 0.0), (0.60, 0.0), (0.90, 0.0), (1.20, 0.0), (1.50, 0.0), (1.80, 0.0),
       (2.10, 0.0), (2.40, 0.0), (2.70, 0.0), (2.95, 0.0), (3.20, 0.0)],
      prof="oct", c=0.70,
      scale=[(1.0, 1.0), (1.0, 1.0), (1.0, 1.0), (0.98, 0.98), (0.95, 0.95), (0.92, 0.92),
             (0.88, 0.88), (0.83, 0.83), (0.76, 0.76), (0.68, 0.68), (0.58, 0.58), (0.42, 0.42)],
      desc="kudzu mass at the +X front corner, 2.60 x 3.20 x 2.80, x 4.9..7.5, z -8.3..-5.5, hugging the corner"),
    P("Kudzu_Rear", (2.60, 3.00, 2.30), (-6.20, 1.50, 9.35), KUDZU, "kudzu", "y",
      [(0.0, 0.0), (0.30, 0.0), (0.60, 0.0), (0.90, 0.0), (1.20, 0.0), (1.50, 0.0), (1.80, 0.0),
       (2.10, 0.0), (2.40, 0.0), (2.70, 0.0), (2.85, 0.0), (3.00, 0.0)],
      prof="oct", c=0.60,
      scale=[(1.0, 1.0), (1.0, 1.0), (1.0, 1.0), (0.98, 0.98), (0.95, 0.95), (0.92, 0.92),
             (0.88, 0.88), (0.83, 0.83), (0.76, 0.76), (0.68, 0.68), (0.58, 0.58), (0.42, 0.42)],
      desc="kudzu mass at the -X rear corner, 2.60 x 3.00 x 2.30, x -7.5..-4.9, z 8.2..10.5, hugging the corner"),
])

# origin is already the bbox centre (symmetric x +-7.5, z +-10.5, ground y 0)
_BB_X = (min(p[3][0] - p[2][0] / 2.0 for p in PARTS), max(p[3][0] + p[2][0] / 2.0 for p in PARTS))
_BB_Z = (min(p[3][2] - p[2][2] / 2.0 for p in PARTS), max(p[3][2] + p[2][2] / 2.0 for p in PARTS))
_BB_Y = (min(p[3][1] - p[2][1] / 2.0 for p in PARTS), max(p[3][1] + p[2][1] / 2.0 for p in PARTS))
OFF_X = -round(0.5 * (_BB_X[0] + _BB_X[1]), 3)
OFF_Z = -round(0.5 * (_BB_Z[0] + _BB_Z[1]), 3)
assert abs(OFF_X) < 1e-6 and abs(OFF_Z) < 1e-6, (OFF_X, OFF_Z)
assert abs(_BB_Y[0]) < 1e-6 and abs(_BB_Y[1] - 17.26) < 1e-6, _BB_Y
assert abs(_BB_X[0] + 7.5) < 1e-6 and abs(_BB_X[1] - 7.5) < 1e-6, _BB_X
assert abs(_BB_Z[0] + 10.5) < 1e-6 and abs(_BB_Z[1] - 10.5) < 1e-6, _BB_Z
BOUNDS = (round(_BB_X[0], 3), round(_BB_X[1], 3), 0.0, 17.26, round(_BB_Z[0], 3), round(_BB_Z[1], 3))
SIZE = (round(BOUNDS[1] - BOUNDS[0], 2), round(BOUNDS[5] - BOUNDS[4], 2), round(BOUNDS[3] - BOUNDS[2], 2))

PART_BY_NAME = {p[0]: p for p in PARTS}
assert len(PART_BY_NAME) == len(PARTS), "duplicate part name"
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)
GROUPS = ["Paint"]
NODE_NAME = {"Paint": PREFIX + "_Paint"}
INK_NAME = PREFIX + "_ink"
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]

TILE_PX = {
    "Roof_L": (320, 144), "Roof_R": (320, 144), "Ridge_Cap": (256, 12),
    "Gable_F": (232, 114), "Gable_B": (232, 114),
    "Eave_Fascia_L": (256, 12), "Eave_Fascia_R": (256, 12),
    "Gable_Trim_FL": (128, 18), "Gable_Trim_FR": (128, 18),
    "Gable_Trim_BL": (128, 18), "Gable_Trim_BR": (128, 18),
    "Steeple_Base": (72, 64), "Steeple_Belfry": (60, 74), "Steeple_Skirt": (72, 14),
    "Steeple_Spire": (40, 110), "Steeple_Cross_V": (16, 72), "Steeple_Cross_H": (50, 14),
    "Gable_Louver_F": (36, 42),
    "Step_Landing": (128, 20), "Step_Upper": (128, 16), "Step_Lower": (128, 14),
    "Door_Threshold": (96, 14),
    "Door_Leaf_R": (50, 122), "Door_Leaf_L": (50, 122),
    "Door_Surround_L": (12, 112), "Door_Surround_R": (12, 112), "Door_Surround_Head": (96, 14),
    "Wall_Front": (232, 128), "Wall_Back": (232, 128), "Wall_L": (280, 106), "Wall_R": (280, 106),
    "Foundation_F": (256, 16), "Foundation_B": (256, 16), "Foundation_L": (256, 16), "Foundation_R": (256, 16),
    "Sign_Post_A": (16, 220), "Sign_Post_B": (16, 220), "Sign_Board": (110, 66),
    "Sign_Roof_F": (96, 24), "Sign_Roof_B": (96, 24),
    "Kudzu_Front": (128, 128), "Kudzu_Rear": (128, 128),
}
for _n, _wall, _u, _st in WINDOWS:
    TILE_PX[_n] = (40, 104)
    TILE_PX["Sill_" + _n] = (72, 12)
for _p in PARTS:
    TILE_PX.setdefault(_p[0], (48, 48))
assert set(TILE_PX) == set(PART_BY_NAME), (sorted(set(TILE_PX) ^ set(PART_BY_NAME)))
assert all(min(TILE_PX[n]) >= 8 for n in TILE_PX)

WIN_NAMES = [w[0] for w in WINDOWS]
SILL_NAMES = [p[0] for p in PARTS if p[0].startswith("Sill_")]

STAGES = {
    1: ["Roof_L", "Roof_R", "Ridge_Cap", "Gable_F", "Gable_B",
        "Eave_Fascia_L", "Eave_Fascia_R",
        "Gable_Trim_FL", "Gable_Trim_FR", "Gable_Trim_BL", "Gable_Trim_BR",
        "Steeple_Base", "Steeple_Belfry", "Steeple_Skirt", "Steeple_Spire",
        "Steeple_Cross_V", "Steeple_Cross_H", "Gable_Louver_F"],
    2: ["Step_Landing", "Step_Upper", "Step_Lower", "Door_Threshold",
        "Door_Leaf_R", "Door_Leaf_L", "Door_Surround_L", "Door_Surround_R", "Door_Surround_Head"]
       + WIN_NAMES + SILL_NAMES,
    3: ["Wall_Front", "Wall_Back", "Wall_L", "Wall_R"],
    4: ["Foundation_F", "Foundation_B", "Foundation_L", "Foundation_R",
        "Sign_Post_A", "Sign_Post_B", "Sign_Board", "Sign_Roof_F", "Sign_Roof_B",
        "Kudzu_Front", "Kudzu_Rear"],
}
assert sorted(n for g in STAGES.values() for n in g) == sorted(PART_BY_NAME), \
    (sorted(set(n for g in STAGES.values() for n in g) ^ set(PART_BY_NAME)))


def _wh(name):
    s = TILE_PX[name]
    return s if isinstance(s, tuple) else (s, s)


def tile_rects():
    """Skyline-pack the atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-_wh(p[0])[1], -_wh(p[0])[0], p[0]))
    rects = {}
    heights = [2] * ATLAS
    for p in order:
        w, h = _wh(p[0])
        best_x, best_y = None, None
        for x in range(2, ATLAS - w - 1):
            y = max(heights[x:x + w])
            if best_y is None or y < best_y:
                best_x, best_y = x, y
                if y == 2:
                    break
        if best_x is None or best_y + h > ATLAS:
            raise RuntimeError("atlas overflow: %s %dx%d y %s" % (p[0], w, h, best_y))
        rects[p[0]] = (best_x, best_y, best_x + w, best_y + h)
        for x in range(best_x, best_x + w):
            heights[x] = best_y + h + 2
    if max(heights) > ATLAS:
        raise RuntimeError("atlas overflow: %d" % max(heights))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    r = tile_rects()
    area = sum((v[2] - v[0]) * (v[3] - v[1]) for v in r.values())
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "detail", len(DETAIL_PARTS))
    print("tiles", len(r), "max y", max(v[3] for v in r.values()), "area", area, "fill %.1f%%" % (100.0 * area / (ATLAS * ATLAS)))
    for g, names in STAGES.items():
        print("stage", g, len(names), "tris", sum(PART_BY_NAME[n][5] for n in names))
