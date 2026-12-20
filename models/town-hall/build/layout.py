"""Shared layout for town-hall (spec models/specs/town-hall.md).

Spec coordinates: +X is the sheet's LEFT side, y up, front = -Z.
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_town_hall.py (inside Blender).

Rebuild of the merged town hall from Drive sheet `roger-town-hall-the-ledger-ref-sheet.webp`
(id 1rP4iM8l1A7ior2ZhSPuK-GMnj0bqM_Mi, sheet RV_TH_01): brick civic hall with rust
metal gable roof, clock-gable portico on 4 cream columns, sage double front door,
boarded windows, notice kiosk, 2 chimneys, 2 gable louvers, 2 rear downspouts.
Gate footprint rule wins over the raw sheet plan: model is 19.8 x 13.9 x 8.6 m
(old model 20 x 14 x 9, README [20, 14]). Sheet 14.2 x 10.4 scaled by fraction.
Heights are the sheet's own lines: eave 3.1, ridge 7.9, clock gable peak 8.6 m.

Front wall spans x -9.6..9.6 (z -4.35), body back wall z +6.55; portico depth
2.6 m from z -6.95 to the front wall. Main roof ridge along x at z +1.20, y 7.90;
eaves y 2.95 at z -4.90 (front) and z +6.95 (back). Portico: 11.5 m wide
(x +-5.75), pediment base 3.90, apex 8.36 under the roof, clock centre y 6.90;
entablature 3.30-3.90; 4 columns at x +-4.80 (outer, on brick pedestals) and
x +-2.00 (inner) at z -6.35; 3 stone steps at 0.18 m rise.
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
PREFIX = "TownHall"
ROOT_NAME = "town-hall"
MAT_NAME = "mat_town-hall"
ATLAS_IMG = "TX_TownHall_paint"
SIZE = (19.8, 13.9, 8.6)
BOUNDS = (-9.9, 9.9, 0.0, 8.6, -6.95, 6.95)

# palette from sheet swatches 01-07 (weathered brick, cream trim, rust metal roof,
# sage door, weathered boarding wood, stone steps, glass/ink) + brass/iron/paper
BRICK = "#A85A44"
CREAM = "#E8DCC3"
ROOF = "#C05B41"
SAGE = "#7A8A6E"
WOOD = "#B87D5B"
STONE = "#CFC7B8"
GLASS = "#3F5560"
BRASS = "#C29A46"
IRON = "#8A8D89"
PAPER = "#D9CBA8"
LOUVER = "#8A8172"

# main dimensions
WALL_HW = 9.60
ROOF_HW = 9.90
WALL_TOP = 3.20
Z_FRONT = -4.35
Z_BACK = 6.55
Z_PORCH = -6.95
Z_RIDGE = 1.20
Y_RIDGE = 7.90
Y_EAVE = 2.95
ROOF_T = 0.26
PW = 5.75            # portico half width
COL_Z = -6.35
COL_X_IN, COL_X_OUT = 2.00, 4.80


def ry(y0, y1, k, ins):
    assert k % 2 == 1 and k >= 2, k
    return [(round(y0 + (y1 - y0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def rx(x0, x1, k, ins):
    assert k % 2 == 1 and k >= 2, k
    return [(round(x0 + (x1 - x0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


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


def ls(name, size, pos, y0, y1, desc):
    """Proud stone lintel / sill box (axis y, flat caps)."""
    return P(name, size, pos, STONE, "cornice", "y", [(y0, 0.0), (y1, 0.0)], cap="flat", desc=desc)


# roof slope helper lines (z -> y) on the outer roof surface
def _fr(z):
    return Y_RIDGE - (Z_RIDGE - z) * ((Y_RIDGE - Y_EAVE) / (Z_RIDGE + 4.90))


def _bk(z):
    return Y_RIDGE - (z - Z_RIDGE) * ((Y_RIDGE - Y_EAVE) / (6.95 - Z_RIDGE))


PARTS = [
    # ================= ROOF, GABLES, CHIMNEYS, PORTICO ROOF (stage 1) =================
    E("Roof_Front", [(Z_RIDGE, Y_RIDGE), (-4.32, _fr(-4.32)), (-4.32, _fr(-4.32) - ROOF_T), (Z_RIDGE, Y_RIDGE - ROOF_T)],
      "x", -ROOF_HW, ROOF_HW, ROOF, "roof", seg=18,
      desc="rust metal front roof slope, ridge 7.90 down to z -4.32 (lower 0.58 m is Roof_Front_Eave), x -9.9..9.9"),
    E("Roof_Front_Eave", [(-4.32, _fr(-4.32)), (-4.90, Y_EAVE), (-4.90, Y_EAVE - ROOF_T), (-4.32, _fr(-4.32) - ROOF_T)],
      "x", -ROOF_HW, ROOF_HW, ROOF, "roof", seg=18,
      desc="rust metal front roof eave strip z -4.90..-4.32, eave y 2.95"),
    E("Roof_Back", [(Z_RIDGE, Y_RIDGE), (3.15, _bk(3.15)), (3.15, _bk(3.15) - ROOF_T), (Z_RIDGE, Y_RIDGE - ROOF_T)],
      "x", -ROOF_HW, ROOF_HW, ROOF, "roof", seg=18,
      desc="rust metal rear roof ridge strip z 1.20..3.15 (light band), x -9.9..9.9"),
    E("Roof_Back_Mid", [(3.15, _bk(3.15)), (5.00, _bk(5.00)), (5.00, _bk(5.00) - ROOF_T), (3.15, _bk(3.15) - ROOF_T)],
      "x", -ROOF_HW, ROOF_HW, ROOF, "roof", seg=18,
      desc="rust metal rear roof middle strip z 3.15..5.00 (mid band)"),
    E("Roof_Back_Dark", [(5.00, _bk(5.00)), (6.50, _bk(6.50)), (6.50, _bk(6.50) - ROOF_T), (5.00, _bk(5.00) - ROOF_T)],
      "x", -ROOF_HW, ROOF_HW, ROOF, "roof", seg=18,
      desc="rust metal rear roof dark strip z 5.00..6.50 (dark band, ordered hatch)"),
    E("Roof_Back_Eave", [(6.50, _bk(6.50)), (6.95, Y_EAVE), (6.95, Y_EAVE - ROOF_T), (6.50, _bk(6.50) - ROOF_T)],
      "x", -ROOF_HW, ROOF_HW, ROOF, "roof", seg=18,
      desc="rust metal rear roof eave strip z 6.50..6.95, eave y 2.95"),
    P("Ridge_Cap", (19.80, 0.14, 0.44), (0.0, 7.93, Z_RIDGE), ROOF, "roof", "x", rx(-ROOF_HW, ROOF_HW, 5, 0.01),
      desc="rust metal ridge cap along x at y 7.86-8.00, z 0.98-1.42"),
    E("Gable_W", [(Z_FRONT, WALL_TOP), (Z_BACK, WALL_TOP), (Z_RIDGE, 7.84)], "x", 9.30, 9.60, BRICK, "brick", seg=10,
      desc="west gable brick triangle, base y 3.20 at z -4.35..6.55, apex z 1.20 at 7.84"),
    E("Gable_E", [(Z_FRONT, WALL_TOP), (Z_BACK, WALL_TOP), (Z_RIDGE, 7.84)], "x", -9.60, -9.30, BRICK, "brick", seg=10,
      desc="east gable brick triangle, base y 3.20, apex z 1.20 at 7.84"),
    E("Gable_Trim_WF", [(Z_RIDGE, Y_RIDGE + 0.06), (-4.55, _fr(-4.55)), (-4.55, _fr(-4.55) - 0.30), (Z_RIDGE, Y_RIDGE - 0.24)],
      "x", 9.50, 9.74, CREAM, "cornice", seg=8, desc="cream raking bargeboard, west gable front slope"),
    E("Gable_Trim_WB", [(Z_RIDGE, Y_RIDGE + 0.06), (Z_BACK + 0.15, _bk(Z_BACK + 0.15)), (Z_BACK + 0.15, _bk(Z_BACK + 0.15) - 0.30),
                        (Z_RIDGE, Y_RIDGE - 0.24)], "x", 9.50, 9.74, CREAM, "cornice", seg=8,
      desc="cream raking bargeboard, west gable back slope"),
    E("Gable_Trim_EF", [(Z_RIDGE, Y_RIDGE + 0.06), (-4.55, _fr(-4.55)), (-4.55, _fr(-4.55) - 0.30), (Z_RIDGE, Y_RIDGE - 0.24)],
      "x", -9.74, -9.50, CREAM, "cornice", seg=8, desc="cream raking bargeboard, east gable front slope"),
    E("Gable_Trim_EB", [(Z_RIDGE, Y_RIDGE + 0.06), (Z_BACK + 0.15, _bk(Z_BACK + 0.15)), (Z_BACK + 0.15, _bk(Z_BACK + 0.15) - 0.30),
                        (Z_RIDGE, Y_RIDGE - 0.24)], "x", -9.74, -9.50, CREAM, "cornice", seg=8,
      desc="cream raking bargeboard, east gable back slope"),
    P("Chimney_W", (0.80, 1.92, 0.80), (6.80, 7.46, 2.40), BRICK, "brick", "y", ry(6.50, 8.42, 11, 0.02),
      desc="west brick chimney on rear roof slope at x 6.80, z 2.40, y 6.50-8.42"),
    P("Chimney_E", (0.80, 1.92, 0.80), (-6.80, 7.46, 2.40), BRICK, "brick", "y", ry(6.50, 8.42, 11, 0.02),
      desc="east brick chimney on rear roof slope at x -6.80, z 2.40, y 6.50-8.42"),
    P("Chimney_Cap_W", (0.96, 0.14, 0.96), (6.80, 8.49, 2.40), STONE, "cornice", "y",
      [(8.42, 0.0), (8.56, 0.0)], cap="flat", desc="stone chimney cap west, top 8.56 m"),
    P("Chimney_Cap_E", (0.96, 0.14, 0.96), (-6.80, 8.49, 2.40), STONE, "cornice", "y",
      [(8.42, 0.0), (8.56, 0.0)], cap="flat", desc="stone chimney cap east, top 8.56 m"),
    P("RoofVent_Louver", (0.66, 0.72, 0.66), (0.70, 6.36, 3.30), LOUVER, "louver", "y", ry(6.00, 6.72, 3, 0.02),
      desc="square louvered roof vent box on rear slope at x 0.70, z 3.30, y 6.00-6.72"),
    P("RoofVent_Capped", (0.66, 0.72, 0.66), (-1.50, 6.42, 3.30), IRON, "ventcap", "y", ry(6.06, 6.78, 3, 0.02),
      desc="square capped roof vent box on rear slope at x -1.50, z 3.30, y 6.06-6.78"),
    P("Louver_W", (0.14, 1.05, 0.85), (9.63, 4.60, Z_RIDGE), LOUVER, "louver", "y", ry(4.075, 5.125, 3, 0.02),
      cap="flat", desc="west gable louver vent 0.85 x 1.05 m at y 4.075-5.125, z 1.20"),
    P("Louver_E", (0.14, 1.05, 0.85), (-9.63, 4.60, Z_RIDGE), LOUVER, "louver", "y", ry(4.075, 5.125, 3, 0.02),
      cap="flat", desc="east gable louver vent 0.85 x 1.05 m at y 4.075-5.125, z 1.20"),
    # portico roof, pediment, entablature
    E("Pediment", [(-PW, 3.90), (PW, 3.90), (0.0, 8.36)], "z", Z_PORCH, Z_PORCH + 0.20, CREAM, "pediment", seg=1,
      desc="cream pediment tympanum 11.5 m wide, base y 3.90, apex 8.36; clock dia 1.1 m centre (0, 6.90) stopped at 10:10"),
    E("Portico_Roof_W", [(0.0, 8.60), (6.00, 4.06), (6.00, 3.80), (0.0, 8.34)], "z", Z_PORCH, -3.20, ROOF, "roof", seg=3,
      desc="rust metal west portico roof slope, ridge (0, 8.60) down to x 6.00 at 4.06"),
    E("Portico_Roof_E", [(0.0, 8.60), (-6.00, 4.06), (-6.00, 3.80), (0.0, 8.34)], "z", Z_PORCH, -3.20, ROOF, "roof", seg=3,
      desc="rust metal east portico roof slope, ridge (0, 8.60) down to x -6.00 at 4.06"),
    P("Entablature", (11.50, 0.60, 2.60), (0.0, 3.60, -5.65), CREAM, "entablature", "y", ry(3.30, 3.90, 7, 0.02),
      desc="cream portico entablature / porch ceiling 11.5 x 0.60 x 2.6 m, y 3.30-3.90, dentil band front"),
    P("Gutter_F", (19.20, 0.16, 0.20), (0.0, 2.90, -4.82), IRON, "steel", "x", rx(-9.6, 9.6, 5, 0.01),
      desc="front eave gutter under the roof edge, z -4.92..-4.72"),
    P("Gutter_B", (19.20, 0.16, 0.20), (0.0, 2.90, 6.85), IRON, "steel", "x", rx(-9.6, 9.6, 5, 0.01),
      desc="back eave gutter under the roof edge, z 6.75..6.95"),
    P("Cornice_F", (19.20, 0.30, 0.22), (0.0, 3.05, -4.39), CREAM, "cornice", "x", rx(-9.6, 9.6, 9, 0.015),
      desc="cream eave cornice band front, y 2.90-3.20"),
    P("Cornice_B", (19.20, 0.30, 0.22), (0.0, 3.05, 6.59), CREAM, "cornice", "x", rx(-9.6, 9.6, 9, 0.015),
      desc="cream eave cornice band back, y 2.90-3.20"),
    P("Downspout_W", (0.12, 2.60, 0.12), (9.20, 1.60, 6.61), IRON, "steel", "y", ry(0.30, 2.90, 5, 0.0), cap="flat",
      desc="west rear downspout pipe 0.12 m near the back-west corner, y 0.30-2.90"),
    P("Downspout_E", (0.12, 2.60, 0.12), (-9.20, 1.60, 6.61), IRON, "steel", "y", ry(0.30, 2.90, 5, 0.0), cap="flat",
      desc="east rear downspout pipe near the back-east corner, y 0.30-2.90"),
    P("Hopper_W", (0.28, 0.28, 0.28), (9.20, 2.76, 6.67), IRON, "steel", "y", [(2.62, 0.0), (2.90, 0.0)], cap="flat",
      desc="downspout hopper head, west rear"),
    P("Hopper_E", (0.28, 0.28, 0.28), (-9.20, 2.76, 6.67), IRON, "steel", "y", [(2.62, 0.0), (2.90, 0.0)], cap="flat",
      desc="downspout hopper head, east rear"),

    # ================= DOORS, WINDOWS, PORCH, FIXTURES (stage 2) =================
    P("Porch_Slab", (11.50, 0.54, 2.00), (0.0, 0.27, -5.35), STONE, "stone", "y", ry(0.0, 0.54, 9, 0.02),
      desc="stone portico floor slab, top 0.54 m, x -5.75..5.75, z -6.35..-4.35"),
    P("Step_Mid", (4.60, 0.36, 0.30), (0.0, 0.18, -6.50), STONE, "step", "y", ry(0.0, 0.36, 5, 0.01),
      desc="middle stone step 4.60 w x 0.30 d, top 0.36 m, z -6.65..-6.35"),
    P("Step_Low", (4.60, 0.18, 0.30), (0.0, 0.09, -6.80), STONE, "step", "y", ry(0.0, 0.18, 5, 0.01),
      desc="lower stone step 4.60 w x 0.30 d, top 0.18 m, z -6.95..-6.65"),
    P("Pedestal_W", (0.90, 0.86, 0.90), (4.80, 0.43, COL_Z), BRICK, "brick", "y", ry(0.0, 0.86, 9, 0.02),
      desc="brick column pedestal under outer west column at x 4.80, z -6.35, y 0-0.86"),
    P("Pedestal_E", (0.90, 0.86, 0.90), (-4.80, 0.43, COL_Z), BRICK, "brick", "y", ry(0.0, 0.86, 9, 0.02),
      desc="brick column pedestal under outer east column at x -4.80, z -6.35, y 0-0.86"),
    P("Pedestal_Cap_W", (1.00, 0.10, 1.00), (4.80, 0.91, COL_Z), STONE, "cornice", "y",
      [(0.86, 0.0), (0.96, 0.0)], cap="flat", desc="stone cap on west column pedestal, top 0.96 m"),
    P("Pedestal_Cap_E", (1.00, 0.10, 1.00), (-4.80, 0.91, COL_Z), STONE, "cornice", "y",
      [(0.86, 0.0), (0.96, 0.0)], cap="flat", desc="stone cap on east column pedestal, top 0.96 m"),
    P("Col_L1", (0.50, 2.34, 0.50), (4.80, 2.13, COL_Z), CREAM, "column", "y",
      [(0.96, 0.0), (1.14, 0.0), (1.20, 0.0), (3.04, 0.0), (3.08, 0.0), (3.30, 0.0)],
      scale=[(1.0, 1.0), (1.0, 1.0), (0.72, 0.72), (0.72, 0.72), (1.0, 1.0), (1.0, 1.0)],
      desc="cream portico column L1 (outer left), 0.36 shaft on 0.50 base/capital, y 0.96-3.30, z -6.35"),
    P("Col_L2", (0.50, 2.76, 0.50), (2.00, 1.92, COL_Z), CREAM, "column", "y",
      [(0.54, 0.0), (0.72, 0.0), (0.78, 0.0), (3.04, 0.0), (3.08, 0.0), (3.30, 0.0)],
      scale=[(1.0, 1.0), (1.0, 1.0), (0.72, 0.72), (0.72, 0.72), (1.0, 1.0), (1.0, 1.0)],
      desc="cream portico column L2 (inner left), 0.36 shaft on 0.50 base/capital, y 0.54-3.30, z -6.35"),
    P("Col_R1", (0.50, 2.76, 0.50), (-2.00, 1.92, COL_Z), CREAM, "column", "y",
      [(0.54, 0.0), (0.72, 0.0), (0.78, 0.0), (3.04, 0.0), (3.08, 0.0), (3.30, 0.0)],
      scale=[(1.0, 1.0), (1.0, 1.0), (0.72, 0.72), (0.72, 0.72), (1.0, 1.0), (1.0, 1.0)],
      desc="cream portico column R1 (inner right), 0.36 shaft on 0.50 base/capital, y 0.54-3.30, z -6.35"),
    P("Col_R2", (0.50, 2.34, 0.50), (-4.80, 2.13, COL_Z), CREAM, "column", "y",
      [(0.96, 0.0), (1.14, 0.0), (1.20, 0.0), (3.04, 0.0), (3.08, 0.0), (3.30, 0.0)],
      scale=[(1.0, 1.0), (1.0, 1.0), (0.72, 0.72), (0.72, 0.72), (1.0, 1.0), (1.0, 1.0)],
      desc="cream portico column R2 (outer right), 0.36 shaft on 0.50 base/capital, y 0.96-3.30, z -6.35"),
    # front double door: sage green, glazed upper half, brass handles, 2.40 m tall (y 0.54-2.94)
    P("Door_Leaf_R", (0.98, 2.40, 0.14), (0.49, 1.74, -4.38), SAGE, "doorfront", "y", ry(0.54, 2.94, 9, 0.02),
      desc="front double door right leaf (building _R = sheet left side) 0.98 x 2.40 m, sage green, glazed upper half, brass handle at centre"),
    P("Door_Leaf_L", (0.98, 2.40, 0.14), (-0.49, 1.74, -4.38), SAGE, "doorfront", "y", ry(0.54, 2.94, 9, 0.02),
      desc="front double door left leaf (building _L, sheet right side) 0.98 x 2.40 m, sage green, glazed upper half, brass handle at centre"),
    P("Door_Frame_R", (0.12, 2.40, 0.20), (1.04, 1.74, -4.38), CREAM, "cornice", "y", ry(0.54, 2.94, 3, 0.01),
      desc="cream jamb strip left of the front double door, x 0.98-1.10"),
    P("Door_Frame_L", (0.12, 2.40, 0.20), (-1.04, 1.74, -4.38), CREAM, "cornice", "y", ry(0.54, 2.94, 3, 0.01),
      desc="cream jamb strip right of the front double door, x -1.10..-0.98"),
    P("Door_Threshold", (2.20, 0.08, 0.38), (0.0, 0.58, -4.44), STONE, "cornice", "y",
      [(0.54, 0.0), (0.62, 0.0)], cap="flat", desc="stone door threshold under the front double door, top 0.62 m"),
    P("Door_Lintel_F", (2.30, 0.36, 0.26), (0.0, 3.12, -4.40), CREAM, "cornice", "y", ry(2.94, 3.30, 3, 0.015),
      desc="cream door head over the front double door, y 2.94-3.30"),
    P("Back_Door", (1.00, 2.10, 0.14), (0.0, 1.35, 6.62), SAGE, "doorback", "y", ry(0.30, 2.40, 9, 0.02),
      desc="green back door 1.0 x 2.1 m, y 0.30-2.40, on the back wall x 0"),
    ls("Lintel_Back_Door", (1.30, 0.16, 0.24), (0.0, 2.48, 6.61), 2.40, 2.56, "proud stone lintel on back door"),
    P("Rear_Stoop", (1.40, 0.30, 0.40), (0.0, 0.15, 6.75), STONE, "step", "y", [(0.0, 0.0), (0.30, 0.0)], cap="flat",
      desc="stone step at the back door, top 0.30 m, z 6.55..6.95"),
    P("Lamp_Front", (0.24, 0.34, 0.18), (1.75, 2.05, -4.44), BRASS, "lamp", "y", [(1.88, 0.0), (2.22, 0.0)], cap="flat",
      desc="brass wall lantern left of the front door at x 1.75, y 1.88-2.22 (unlit)"),
    P("Lamp_Front_Arm", (0.10, 0.26, 0.16), (1.75, 2.35, -4.42), IRON, "steel", "y", [(2.22, 0.0), (2.48, 0.0)], cap="flat",
      desc="front lantern bracket arm"),
    P("Lamp_Back", (0.24, 0.34, 0.18), (-1.40, 2.05, 6.64), BRASS, "lamp", "y", [(1.88, 0.0), (2.22, 0.0)], cap="flat",
      desc="brass wall lantern right of the back door at x -1.40, y 1.88-2.22 (unlit)"),
    P("Lamp_Back_Arm", (0.10, 0.26, 0.16), (-1.40, 2.35, 6.62), IRON, "steel", "y", [(2.22, 0.0), (2.48, 0.0)], cap="flat",
      desc="back lantern bracket arm"),
]

# ---- windows: glass/door box 1.05 x 1.85 m at y 0.95-2.80 + proud stone lintel and sill ----
WINDOWS = [
    # name, wall, u centre (x on front/back, z on east/west), style
    ("Win_Front_L1", "front", 8.35, "winboard"),
    ("Win_Front_L2", "front", 6.65, "winboard"),
    ("Win_Front_R1", "front", -7.50, "winboardx"),
    ("Win_E1", "east", -1.60, "window"),
    ("Win_E2", "east", 1.30, "winboard"),
    ("Win_E3", "east", 4.20, "window"),
    ("Win_W1", "west", -2.20, "window"),
    ("Win_W2", "west", 0.20, "window"),
    ("Win_B1", "back", 5.00, "winboard"),
    ("Win_B2", "back", -5.00, "winboard"),
]
WIN_STYLE = {}
for _n, _wall, _u, _st in WINDOWS:
    WIN_STYLE[_n] = _st
    if _wall == "front":
        _p = (0.0, 1.875, -4.40); _sz = (1.05, 1.85, 0.14)
        _lp = (0.0, 2.88, -4.41); _lsz = (1.35, 0.16, 0.24)
        _sp = (0.0, 0.89, -4.42); _ssz = (1.35, 0.12, 0.28)
        _ax = "x"
    elif _wall == "back":
        _p = (0.0, 1.875, 6.60); _sz = (1.05, 1.85, 0.14)
        _lp = (0.0, 2.88, 6.61); _lsz = (1.35, 0.16, 0.24)
        _sp = (0.0, 0.89, 6.62); _ssz = (1.35, 0.12, 0.28)
        _ax = "x"
    elif _wall == "east":
        _p = (-9.65, 1.875, 0.0); _sz = (0.14, 1.85, 1.05)
        _lp = (-9.66, 2.88, 0.0); _lsz = (0.24, 0.16, 1.35)
        _sp = (-9.67, 0.89, 0.0); _ssz = (0.28, 0.12, 1.35)
        _ax = "z"
    else:
        _p = (9.65, 1.875, 0.0); _sz = (0.14, 1.85, 1.05)
        _lp = (9.66, 2.88, 0.0); _lsz = (0.24, 0.16, 1.35)
        _sp = (9.67, 0.89, 0.0); _ssz = (0.28, 0.12, 1.35)
        _ax = "z"
    if _ax == "x":
        PARTS.append(P(_n, _sz, (_u, _p[1], _p[2]), GLASS, _st, "y", ry(0.95, 2.80, 5, 0.02),
                       desc="%s window glass 1.05 x 1.85 m at y 0.95-2.80, x %.2f on the %s wall" % (_st, _u, _wall)))
        PARTS.append(ls("Lintel_" + _n, _lsz, (_u, _lp[1], _lp[2]), 2.80, 2.96,
                        "proud stone lintel over %s, y 2.80-2.96" % _n))
        PARTS.append(ls("Sill_" + _n, _ssz, (_u, _sp[1], _sp[2]), 0.83, 0.95,
                        "proud stone sill under %s, y 0.83-0.95" % _n))
    else:
        PARTS.append(P(_n, _sz, (_p[0], _p[1], _u), GLASS, _st, "y", ry(0.95, 2.80, 5, 0.02),
                       desc="%s window glass 1.05 x 1.85 m at y 0.95-2.80, z %.2f on the %s wall" % (_st, _u, _wall)))
        PARTS.append(ls("Lintel_" + _n, _lsz, (_lp[0], _lp[1], _u), 2.80, 2.96,
                        "proud stone lintel over %s, y 2.80-2.96" % _n))
        PARTS.append(ls("Sill_" + _n, _ssz, (_sp[0], _sp[1], _u), 0.83, 0.95,
                        "proud stone sill under %s, y 0.83-0.95" % _n))

PARTS.extend([
    # ================= WALLS (stage 3) =================
    P("Wall_Front", (19.20, 3.20, 0.30), (0.0, 1.60, -4.20), BRICK, "brick", "y", ry(0.0, 3.20, 17, 0.02),
      desc="front brick wall 19.2 x 3.2 m, z -4.35..-4.05, stained brick base"),
    P("Wall_Back", (19.20, 3.20, 0.30), (0.0, 1.60, 6.40), BRICK, "brick", "y", ry(0.0, 3.20, 17, 0.02),
      desc="back brick wall 19.2 x 3.2 m, z 6.25..6.55, door and two boarded windows"),
    P("Wall_E", (0.30, 3.20, 10.90), (-9.45, 1.60, 1.10), BRICK, "brick", "y", ry(0.0, 3.20, 17, 0.02),
      desc="east brick wall 10.9 m deep, x -9.6..-9.3, z -4.35..6.55, three windows"),
    P("Wall_W", (0.30, 3.20, 10.90), (9.45, 1.60, 1.10), BRICK, "brick", "y", ry(0.0, 3.20, 17, 0.02),
      desc="west brick wall 10.9 m deep, x 9.3..9.6, z -4.35..6.55, two windows"),

    # ================= GROUND: PLINTH, SHOES, NOTICE KIOSK (stage 4) =================
    P("Foundation", (19.44, 0.55, 0.20), (0.0, 0.275, -4.40), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip front 0.55 m high, 0.15 m proud, z -4.50..-4.30"),
    P("Foundation_B", (19.44, 0.55, 0.20), (0.0, 0.275, 6.60), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip back 0.55 m high, 0.15 m proud, z 6.50..6.70"),
    P("Foundation_E", (0.20, 0.55, 10.90), (-9.69, 0.275, 1.10), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip east 0.55 m high, 0.14 m proud, x -9.79..-9.59"),
    P("Foundation_W", (0.20, 0.55, 10.90), (9.69, 0.275, 1.10), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip west 0.55 m high, 0.14 m proud, x 9.59..9.79"),
    P("Shoe_W", (0.14, 0.30, 0.34), (9.20, 0.15, 6.76), IRON, "steel", "y", [(0.0, 0.0), (0.30, 0.0)], cap="flat",
      desc="downspout shoe at the foot of the west rear downspout, z 6.59..6.93"),
    P("Shoe_E", (0.14, 0.30, 0.34), (-9.20, 0.15, 6.76), IRON, "steel", "y", [(0.0, 0.0), (0.30, 0.0)], cap="flat",
      desc="downspout shoe at the foot of the east rear downspout, z 6.59..6.93"),
    P("Notice_Post_A", (0.14, 2.20, 0.14), (7.50, 1.10, -5.30), WOOD, "wood", "y", ry(0.0, 2.20, 5, 0.02),
      desc="notice kiosk post left at x 7.55, z -5.30, y 0-2.20"),
    P("Notice_Post_B", (0.14, 2.20, 0.14), (5.80, 1.10, -5.30), WOOD, "wood", "y", ry(0.0, 2.20, 5, 0.02),
      desc="notice kiosk post right at x 5.85, z -5.30, y 0-2.20"),
    P("Notice_Board", (1.86, 1.25, 0.12), (6.65, 1.445, -5.44), WOOD, "noticeboard", "y", ry(0.82, 2.07, 3, 0.02),
      cap="flat", desc="notice kiosk board 1.86 x 1.25 m at y 0.82-2.07, z -5.50..-5.38, six pale paper sheets, no lettering"),
    E("Notice_Roof_W", [(6.65, 2.62), (7.95, 2.30), (7.95, 2.18), (6.65, 2.48)], "z", -5.62, -5.18, ROOF, "roof", seg=1,
      desc="notice kiosk rust roof west slope, ridge x 6.70 at 2.62 down to x 8.00 at 2.30"),
    E("Notice_Roof_E", [(6.65, 2.62), (5.35, 2.30), (5.35, 2.18), (6.65, 2.48)], "z", -5.62, -5.18, ROOF, "roof", seg=1,
      desc="notice kiosk rust roof east slope, ridge x 6.70 at 2.62 down to x 5.40 at 2.30"),
])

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
    "Roof_Front": (320, 115), "Roof_Front_Eave": (320, 12), "Roof_Back": (320, 42), "Roof_Back_Mid": (320, 40),
    "Roof_Back_Dark": (320, 32), "Roof_Back_Eave": (320, 10), "Ridge_Cap": (320, 12),
    "Portico_Roof_W": (80, 160), "Portico_Roof_E": (80, 160), "Pediment": (384, 149),
    "Entablature": (384, 20), "Gutter_F": (384, 12), "Gutter_B": (384, 12),
    "Cornice_F": (384, 16), "Cornice_B": (384, 16),
    "Gable_W": (224, 96), "Gable_E": (224, 96),
    "Gable_Trim_WF": (128, 16), "Gable_Trim_WB": (128, 16), "Gable_Trim_EF": (128, 16), "Gable_Trim_EB": (128, 16),
    "Chimney_W": (48, 48), "Chimney_E": (48, 48), "Chimney_Cap_W": (48, 12), "Chimney_Cap_E": (48, 12),
    "RoofVent_Louver": (32, 32), "RoofVent_Capped": (32, 32),
    "Louver_W": (48, 56), "Louver_E": (48, 56),
    "Downspout_W": (12, 120), "Downspout_E": (12, 120), "Hopper_W": (24, 24), "Hopper_E": (24, 24),
    "Shoe_W": (20, 24), "Shoe_E": (20, 24),
    "Porch_Slab": (256, 48), "Step_Mid": (128, 16), "Step_Low": (128, 16),
    "Pedestal_W": (48, 48), "Pedestal_E": (48, 48), "Pedestal_Cap_W": (48, 12), "Pedestal_Cap_E": (48, 12),
    "Col_L1": (24, 128), "Col_L2": (24, 128), "Col_R1": (24, 128), "Col_R2": (24, 128),
    "Door_Leaf_R": (48, 112), "Door_Leaf_L": (48, 112), "Door_Frame_R": (12, 112), "Door_Frame_L": (12, 112),
    "Door_Threshold": (112, 16), "Door_Lintel_F": (128, 16),
    "Back_Door": (48, 104), "Lintel_Back_Door": (64, 16), "Rear_Stoop": (72, 16),
    "Lamp_Front": (24, 28), "Lamp_Front_Arm": (16, 20), "Lamp_Back": (24, 28), "Lamp_Back_Arm": (16, 20),
    "Wall_Front": (384, 64), "Wall_Back": (384, 64), "Wall_E": (224, 66), "Wall_W": (224, 66),
    "Foundation": (384, 16), "Foundation_B": (384, 16), "Foundation_E": (224, 16), "Foundation_W": (224, 16),
    "Notice_Post_A": (16, 96), "Notice_Post_B": (16, 96), "Notice_Board": (96, 64),
    "Notice_Roof_W": (64, 20), "Notice_Roof_E": (64, 20),
}
for _n, _wall, _u, _st in WINDOWS:
    TILE_PX[_n] = (56, 100)
    TILE_PX["Lintel_" + _n] = (72, 16)
    TILE_PX["Sill_" + _n] = (72, 16)
for _p in PARTS:
    TILE_PX.setdefault(_p[0], (48, 48))
assert set(TILE_PX) == set(PART_BY_NAME), (sorted(set(TILE_PX) ^ set(PART_BY_NAME)))
assert all(min(TILE_PX[n]) >= 8 for n in TILE_PX)

WIN_NAMES = [w[0] for w in WINDOWS]
LINTEL_SILL = [p[0] for p in PARTS if p[0].startswith(("Lintel_", "Sill_"))]

STAGES = {
    1: ["Roof_Front", "Roof_Front_Eave", "Roof_Back", "Roof_Back_Mid", "Roof_Back_Dark", "Roof_Back_Eave",
        "Ridge_Cap", "Gable_W", "Gable_E",
        "Gable_Trim_WF", "Gable_Trim_WB", "Gable_Trim_EF", "Gable_Trim_EB",
        "Chimney_W", "Chimney_E", "Chimney_Cap_W", "Chimney_Cap_E",
        "RoofVent_Louver", "RoofVent_Capped", "Louver_W", "Louver_E",
        "Pediment", "Portico_Roof_W", "Portico_Roof_E", "Entablature",
        "Gutter_F", "Gutter_B", "Cornice_F", "Cornice_B",
        "Downspout_W", "Downspout_E", "Hopper_W", "Hopper_E"],
    2: ["Porch_Slab", "Step_Mid", "Step_Low", "Pedestal_W", "Pedestal_E", "Pedestal_Cap_W", "Pedestal_Cap_E",
        "Col_L1", "Col_L2", "Col_R1", "Col_R2",
        "Door_Leaf_R", "Door_Leaf_L", "Door_Frame_R", "Door_Frame_L", "Door_Threshold", "Door_Lintel_F",
        "Back_Door", "Rear_Stoop", "Lamp_Front", "Lamp_Front_Arm", "Lamp_Back", "Lamp_Back_Arm"]
       + WIN_NAMES + LINTEL_SILL,
    3: ["Wall_Front", "Wall_Back", "Wall_E", "Wall_W"],
    4: ["Foundation", "Foundation_B", "Foundation_E", "Foundation_W", "Shoe_W", "Shoe_E",
        "Notice_Post_A", "Notice_Post_B", "Notice_Board", "Notice_Roof_W", "Notice_Roof_E"],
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
