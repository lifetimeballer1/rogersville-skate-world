"""Shared layout for town-hall (spec models/specs/town-hall.md).

Spec coordinates: +X is the sheet's LEFT side, y up, front = -Z.
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_town_hall.py (inside Blender).

Rebuild of the merged town hall from Drive sheet `roger-town-hall-the-ledger-ref-sheet.webp`
(id 1rP4iM8l1A7ior2ZhSPuK-GMnj0bqM_Mi, sheet RV_TH_01): brick civic hall with rust
metal gable roof, clock-gable portico on 4 cream columns, sage double front door
with transom and pilaster surround, boarded windows (6) and plain sash windows (4),
notice kiosk front-left, 1 brick chimney, 1 square roof vent, 2 gable louvers, 1 rear
downspout. Gate footprint window (G11) wins over the raw sheet plan: W 18.0-22.0,
D 12.6-15.4, top 7.74-9.46. Sheet heights are absolute: front eave 5.60, ridge 8.70,
pediment apex 8.80, portico entablature 4.60-5.30, columns 3.60 on base 0.72.

Plan: walls x -9.6..9.6, front wall face z -3.15, back wall face z +6.55 (9.70 deep).
Porch slab z -5.75..-3.15 (top 0.72, depth 2.60), 3 steps 0.40 deep to z -6.95.
Back stoop 3 steps 0.30 deep to z +7.45. Roof eaves z -3.60 / +6.95, side x +-10.05,
ridge along x at z 1.70, y 8.70. Notice kiosk centre x 8.79, roof x 6.84..10.74.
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
SIZE = (20.79, 14.40, 8.80)
BOUNDS = (-10.05, 10.74, 0.0, 8.80, -6.95, 7.45)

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
ROOF_HW = 10.05
WALL_TOP = 5.60
Z_FRONT = -3.15
Z_BACK = 6.55
Z_PORCH = -6.95
Z_RIDGE = 1.70
Y_RIDGE = 8.70
Y_EAVE = 5.60
ROOF_T = 0.26
Y_EAVE_FRONT_Z = -3.60
Y_EAVE_BACK_Z = 6.95
PW = 5.75            # portico half width
COL_Z = -6.35
COL_X_IN, COL_X_OUT = 2.00, 4.80
KIOSK_X = 8.10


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
    return Y_RIDGE - (Z_RIDGE - z) * ((Y_RIDGE - Y_EAVE) / (Z_RIDGE - Y_EAVE_FRONT_Z))


def _bk(z):
    return Y_RIDGE - (z - Z_RIDGE) * ((Y_RIDGE - Y_EAVE) / (Y_EAVE_BACK_Z - Z_RIDGE))


# gable triangle apex under the roof at the ridge
GABLE_APEX = round(_fr(Z_RIDGE) - 0.06, 4)

PARTS = [
    # ================= ROOF, GABLES, CHIMNEY, VENT, PORTICO ROOF (stage 1) =================
    E("Roof_Front", [(Z_RIDGE, Y_RIDGE), (Y_EAVE_FRONT_Z, Y_EAVE), (Y_EAVE_FRONT_Z, Y_EAVE - ROOF_T), (Z_RIDGE, Y_RIDGE - ROOF_T)],
      "x", -ROOF_HW, ROOF_HW, ROOF, "roof", seg=18,
      desc="rust metal front roof slope z -3.60..1.70, ridge y 8.70 down to eave y 5.60, x -10.05..10.05; 3 bands + ordered hatch on the dark band"),
    # roof back slope: 3 standing-seam panels split along x at the two cut lines
    # (x -5.60 through the chimney, x -1.00 through the roof vent) so no single
    # panel AABB swallows the chimney or the vent (check_model_spec hidden-part
    # rule); every panel tile carries the full 3-band ramp + hatch so the bands
    # run continuous across the joints.
    E("Roof_Back_A", [(Z_RIDGE, Y_RIDGE), (Y_EAVE_BACK_Z, Y_EAVE), (Y_EAVE_BACK_Z, Y_EAVE - ROOF_T), (Z_RIDGE, Y_RIDGE - ROOF_T)],
      "x", -ROOF_HW, -5.60, ROOF, "roof", seg=6,
      desc="rust metal rear roof slope panel A, x -10.05..-5.60, z 1.70..6.95, ridge y 8.70 down to eave 5.60; 3 bands + ordered hatch on the dark band"),
    E("Roof_Back_B", [(Z_RIDGE, Y_RIDGE), (Y_EAVE_BACK_Z, Y_EAVE), (Y_EAVE_BACK_Z, Y_EAVE - ROOF_T), (Z_RIDGE, Y_RIDGE - ROOF_T)],
      "x", -5.60, -1.00, ROOF, "roof", seg=6,
      desc="rust metal rear roof slope panel B, x -5.60..-1.00, z 1.70..6.95, ridge y 8.70 down to eave 5.60; 3 bands + ordered hatch on the dark band"),
    E("Roof_Back_C", [(Z_RIDGE, Y_RIDGE), (Y_EAVE_BACK_Z, Y_EAVE), (Y_EAVE_BACK_Z, Y_EAVE - ROOF_T), (Z_RIDGE, Y_RIDGE - ROOF_T)],
      "x", -1.00, ROOF_HW, ROOF, "roof", seg=14,
      desc="rust metal rear roof slope panel C, x -1.00..10.05, z 1.70..6.95, ridge y 8.70 down to eave 5.60; 3 bands + ordered hatch on the dark band"),
    P("Ridge_Cap", (20.10, 0.14, 0.25), (0.0, Y_RIDGE, Z_RIDGE), ROOF, "roof", "x", rx(-ROOF_HW, ROOF_HW, 5, 0.01),
      desc="rust metal ridge cap along x at y 8.63-8.77, z 1.575-1.825, width 0.25"),
    E("Gable_W", [(Z_FRONT, WALL_TOP), (Z_BACK, WALL_TOP), (Z_RIDGE, GABLE_APEX)], "x", 9.30, 9.60, BRICK, "brick", seg=10,
      desc="west gable brick triangle, base y 5.60 at z -3.15..6.55, apex z 1.70 at 8.64"),
    E("Gable_E", [(Z_FRONT, WALL_TOP), (Z_BACK, WALL_TOP), (Z_RIDGE, GABLE_APEX)], "x", -9.60, -9.30, BRICK, "brick", seg=10,
      desc="east gable brick triangle, base y 5.60, apex z 1.70 at 8.64"),
    E("Gable_Trim_WF", [(Z_RIDGE, Y_RIDGE + 0.06), (-3.55, _fr(-3.55)), (-3.55, _fr(-3.55) - 0.30), (Z_RIDGE, Y_RIDGE - 0.24)],
      "x", 9.80, 10.04, CREAM, "cornice", seg=8, desc="cream raking bargeboard at the west roof edge, front slope"),
    E("Gable_Trim_WB", [(Z_RIDGE, Y_RIDGE + 0.06), (6.70, _bk(6.70)), (6.70, _bk(6.70) - 0.30), (Z_RIDGE, Y_RIDGE - 0.24)],
      "x", 9.80, 10.04, CREAM, "cornice", seg=8, desc="cream raking bargeboard at the west roof edge, back slope"),
    E("Gable_Trim_EF", [(Z_RIDGE, Y_RIDGE + 0.06), (-3.55, _fr(-3.55)), (-3.55, _fr(-3.55) - 0.30), (Z_RIDGE, Y_RIDGE - 0.24)],
      "x", -10.04, -9.80, CREAM, "cornice", seg=8, desc="cream raking bargeboard at the east roof edge, front slope"),
    E("Gable_Trim_EB", [(Z_RIDGE, Y_RIDGE + 0.06), (6.70, _bk(6.70)), (6.70, _bk(6.70) - 0.30), (Z_RIDGE, Y_RIDGE - 0.24)],
      "x", -10.04, -9.80, CREAM, "cornice", seg=8, desc="cream raking bargeboard at the east roof edge, back slope"),
    P("Chimney", (0.75, 1.73, 0.75), (-5.86, 7.615, 4.30), BRICK, "brick", "y", ry(6.75, 8.48, 11, 0.02),
      desc="one brick chimney 0.75 x 0.75 on the rear roof slope at x -5.86, z 4.30, y 6.75-8.48"),
    P("Chimney_Cap", (0.95, 0.12, 0.95), (-5.86, 8.54, 4.30), STONE, "cornice", "y",
      [(8.48, 0.0), (8.60, 0.0)], cap="flat", desc="stone chimney cap 0.95 x 0.95 x 0.12, top 8.60 m"),
    P("RoofVent", (0.80, 1.00, 0.80), (-0.84, 7.95, 3.22), LOUVER, "louver", "y", ry(7.45, 8.45, 5, 0.02),
      desc="one square louvered roof vent 0.80 x 0.80 x 1.00 on the rear slope at x -0.84, z 3.22, y 7.45-8.45"),
    P("Louver_W", (0.14, 1.10, 0.90), (9.63, 7.00, Z_RIDGE), LOUVER, "louver", "y", ry(6.45, 7.55, 3, 0.02),
      cap="flat", desc="west gable louver vent 0.90 x 1.10 m (8 slats) at y 6.45-7.55, z 1.70"),
    P("Louver_E", (0.14, 1.10, 0.90), (-9.63, 7.00, Z_RIDGE), LOUVER, "louver", "y", ry(6.45, 7.55, 3, 0.02),
      cap="flat", desc="east gable louver vent 0.90 x 1.10 m (8 slats) at y 6.45-7.55, z 1.70"),
    # portico roof, pediment, entablature
    E("Pediment", [(-PW, 5.20), (PW, 5.20), (0.0, 8.80)], "z", Z_PORCH, Z_PORCH + 0.20, CREAM, "pediment", seg=1,
      desc="cream pediment tympanum 11.5 m wide, base y 5.20, apex y 8.80, height 3.60; clock dia 1.85 m centre (0, 6.55) stopped at 10:10"),
    E("Portico_Roof_W", [(0.0, 8.80), (6.00, 5.30), (6.00, 5.04), (0.0, 8.54)], "z", Z_PORCH, -3.20, ROOF, "roof", seg=3,
      desc="rust metal west portico roof slope, ridge (0, 8.80) down to x 6.00 at y 5.30"),
    E("Portico_Roof_E", [(0.0, 8.80), (-6.00, 5.30), (-6.00, 5.04), (0.0, 8.54)], "z", Z_PORCH, -3.20, ROOF, "roof", seg=3,
      desc="rust metal east portico roof slope, ridge (0, 8.80) down to x -6.00 at y 5.30"),
    P("Entablature", (11.50, 0.70, 2.60), (0.0, 4.95, -5.65), CREAM, "entablature", "y", ry(4.60, 5.30, 7, 0.02),
      desc="cream portico entablature / porch ceiling 11.5 x 0.70 x 2.6 m, y 4.60-5.30, dentil band front"),
    P("Gutter_F", (19.20, 0.16, 0.20), (0.0, 5.55, -3.52), IRON, "steel", "x", rx(-9.6, 9.6, 5, 0.01),
      desc="front eave gutter under the roof edge, z -3.62..-3.42, y 5.55"),
    P("Gutter_B", (19.20, 0.16, 0.20), (0.0, 5.55, 6.85), IRON, "steel", "x", rx(-9.6, 9.6, 5, 0.01),
      desc="back eave gutter under the roof edge, z 6.75..6.95, y 5.55"),
    P("Cornice_F", (19.20, 0.35, 0.45), (0.0, 5.425, -3.375), CREAM, "cornice", "x", rx(-9.6, 9.6, 9, 0.015),
      desc="cream eave cornice with dentils, front, 0.35 h x 0.45 d, y 5.25-5.60, z -3.60..-3.15"),
    P("Cornice_B", (19.20, 0.35, 0.45), (0.0, 5.425, 6.725), CREAM, "cornice", "x", rx(-9.6, 9.6, 9, 0.015),
      desc="cream eave cornice with dentils, back, 0.35 h x 0.45 d, y 5.25-5.60, z 6.50..6.95"),
    P("Cornice_E", (0.45, 0.35, 9.70), (-9.825, 5.425, 1.70), CREAM, "cornice", "z", rx(-3.15, 6.55, 9, 0.015),
      desc="cream eave cornice with dentils, east side, 0.35 h x 0.45 d, x -10.05..-9.60, z -3.15..6.55"),
    P("Cornice_W", (0.45, 0.35, 9.70), (9.825, 5.425, 1.70), CREAM, "cornice", "z", rx(-3.15, 6.55, 9, 0.015),
      desc="cream eave cornice with dentils, west side, 0.35 h x 0.45 d, x 9.60..10.05, z -3.15..6.55"),
    P("Downspout_E", (0.09, 5.50, 0.09), (-9.03, 2.75, 6.61), IRON, "steel", "y", ry(0.0, 5.50, 5, 0.0), cap="flat",
      desc="one back-right downspout run, dia 0.09, 5.50 m high, at x -9.03, z 6.61"),
    P("Hopper_E", (0.24, 0.26, 0.28), (-9.03, 5.42, 6.48), IRON, "steel", "y", [(5.29, 0.0), (5.55, 0.0)], cap="flat",
      desc="downspout hopper head at the top of the back-right run, off the back gutter, in front of the cornice run (z 6.34..6.62)"),

    # ================= DOORS, WINDOWS, PORCH, FIXTURES (stage 2) =================
    P("Porch_Slab", (10.27, 0.72, 2.60), (0.0, 0.36, -4.45), STONE, "stone", "y", ry(0.0, 0.72, 9, 0.02),
      desc="stone portico floor slab, top 0.72 m, x -5.135..5.135, z -5.75..-3.15 (depth 2.60)"),
    P("Step_Low", (9.66, 0.18, 0.40), (0.0, 0.09, -6.75), STONE, "step", "y", ry(0.0, 0.18, 5, 0.01),
      desc="lowest front stone step 9.66 w x 0.40 d, top 0.18 m, z -6.95..-6.55"),
    P("Step_Mid", (9.66, 0.36, 0.40), (0.0, 0.18, -6.35), STONE, "step", "y", ry(0.0, 0.36, 5, 0.01),
      desc="middle front stone step 9.66 w x 0.40 d, top 0.36 m, z -6.55..-6.15"),
    P("Step_High", (9.66, 0.54, 0.40), (0.0, 0.27, -5.95), STONE, "step", "y", ry(0.0, 0.54, 5, 0.01),
      desc="upper front stone step 9.66 w x 0.40 d, top 0.54 m, z -6.15..-5.75; slab top 0.72 is the 4th riser"),
    P("Pedestal_W", (0.90, 0.72, 0.90), (4.80, 0.36, COL_Z), BRICK, "brick", "y", ry(0.0, 0.72, 9, 0.02),
      desc="brick column pedestal under outer west column at x 4.80, z -6.35, y 0-0.72 (flush with porch slab)"),
    P("Pedestal_E", (0.90, 0.72, 0.90), (-4.80, 0.36, COL_Z), BRICK, "brick", "y", ry(0.0, 0.72, 9, 0.02),
      desc="brick column pedestal under outer east column at x -4.80, z -6.35, y 0-0.72"),
    P("Col_L1", (0.50, 3.60, 0.50), (4.80, 2.52, COL_Z), CREAM, "column", "y",
      [(0.72, 0.0), (0.88, 0.0), (0.94, 0.0), (4.06, 0.0), (4.10, 0.0), (4.32, 0.0)],
      scale=[(1.0, 1.0), (1.0, 1.0), (0.72, 0.72), (0.72, 0.72), (1.0, 1.0), (1.0, 1.0)],
      desc="cream portico column L1 (outer left), 3.60 m tall on base 0.72 (0.72-4.32), z -6.35"),
    P("Col_L2", (0.50, 3.60, 0.50), (2.00, 2.52, COL_Z), CREAM, "column", "y",
      [(0.72, 0.0), (0.88, 0.0), (0.94, 0.0), (4.06, 0.0), (4.10, 0.0), (4.32, 0.0)],
      scale=[(1.0, 1.0), (1.0, 1.0), (0.72, 0.72), (0.72, 0.72), (1.0, 1.0), (1.0, 1.0)],
      desc="cream portico column L2 (inner left), 3.60 m tall on base 0.72 (0.72-4.32), z -6.35"),
    P("Col_R1", (0.50, 3.60, 0.50), (-2.00, 2.52, COL_Z), CREAM, "column", "y",
      [(0.72, 0.0), (0.88, 0.0), (0.94, 0.0), (4.06, 0.0), (4.10, 0.0), (4.32, 0.0)],
      scale=[(1.0, 1.0), (1.0, 1.0), (0.72, 0.72), (0.72, 0.72), (1.0, 1.0), (1.0, 1.0)],
      desc="cream portico column R1 (inner right), 3.60 m tall on base 0.72 (0.72-4.32), z -6.35"),
    P("Col_R2", (0.50, 3.60, 0.50), (-4.80, 2.52, COL_Z), CREAM, "column", "y",
      [(0.72, 0.0), (0.88, 0.0), (0.94, 0.0), (4.06, 0.0), (4.10, 0.0), (4.32, 0.0)],
      scale=[(1.0, 1.0), (1.0, 1.0), (0.72, 0.72), (0.72, 0.72), (1.0, 1.0), (1.0, 1.0)],
      desc="cream portico column R2 (outer right), 3.60 m tall on base 0.72 (0.72-4.32), z -6.35"),
    P("ColCap_L1", (0.60, 0.28, 0.60), (4.80, 4.46, COL_Z), CREAM, "cornice", "y", [(4.32, 0.0), (4.60, 0.0)], cap="flat",
      desc="column capital block L1 0.60 x 0.28 x 0.60, y 4.32-4.60 up to the entablature"),
    P("ColCap_L2", (0.60, 0.28, 0.60), (2.00, 4.46, COL_Z), CREAM, "cornice", "y", [(4.32, 0.0), (4.60, 0.0)], cap="flat",
      desc="column capital block L2 0.60 x 0.28 x 0.60, y 4.32-4.60"),
    P("ColCap_R1", (0.60, 0.28, 0.60), (-2.00, 4.46, COL_Z), CREAM, "cornice", "y", [(4.32, 0.0), (4.60, 0.0)], cap="flat",
      desc="column capital block R1 0.60 x 0.28 x 0.60, y 4.32-4.60"),
    P("ColCap_R2", (0.60, 0.28, 0.60), (-4.80, 4.46, COL_Z), CREAM, "cornice", "y", [(4.32, 0.0), (4.60, 0.0)], cap="flat",
      desc="column capital block R2 0.60 x 0.28 x 0.60, y 4.32-4.60"),
    # front double door: 2.4 x 2.4 pair on sill 0.72, 2x3 glazing per leaf, 4-light transom, 2.9 x 3.3 surround
    P("Door_Leaf_R", (1.18, 2.40, 0.14), (0.60, 1.92, -3.21), SAGE, "doorfront", "y", ry(0.72, 3.12, 9, 0.02),
      desc="front double door right leaf 1.18 x 2.40 m, sage green, 2x3 glazed upper half, brass handle, y 0.72-3.12"),
    P("Door_Leaf_L", (1.18, 2.40, 0.14), (-0.60, 1.92, -3.21), SAGE, "doorfront", "y", ry(0.72, 3.12, 9, 0.02),
      desc="front double door left leaf 1.18 x 2.40 m, sage green, 2x3 glazed upper half, brass handle, y 0.72-3.12"),
    P("Door_Transom", (2.20, 0.55, 0.12), (0.0, 3.395, -3.20), SAGE, "transom", "y", ry(3.12, 3.67, 3, 0.01),
      desc="door transom 2.20 x 0.55 m with 4 lights over the door head, y 3.12-3.67"),
    P("Door_Surround_L", (0.25, 3.30, 0.20), (-1.325, 2.37, -3.25), CREAM, "cornice", "y", ry(0.72, 4.02, 5, 0.012),
      desc="front door surround pilaster left 0.25 x 3.30 m, x -1.45..-1.20, y 0.72-4.02"),
    P("Door_Surround_R", (0.25, 3.30, 0.20), (1.325, 2.37, -3.25), CREAM, "cornice", "y", ry(0.72, 4.02, 5, 0.012),
      desc="front door surround pilaster right 0.25 x 3.30 m, x 1.20-1.45, y 0.72-4.02"),
    P("Door_Surround_Head", (2.90, 0.35, 0.22), (0.0, 3.845, -3.26), CREAM, "cornice", "y", ry(3.67, 4.02, 3, 0.012),
      desc="front door surround head trim 2.90 x 0.35 m, y 3.67-4.02; surround overall 2.90 x 3.30 m"),
    P("Door_Threshold", (2.60, 0.10, 0.46), (0.0, 0.67, -3.26), STONE, "cornice", "y",
      [(0.62, 0.0), (0.72, 0.0)], cap="flat", desc="stone door threshold, top 0.72 m, z -3.49..-3.03"),
    P("Back_Door", (1.80, 2.40, 0.14), (0.0, 1.74, 6.62), SAGE, "doorback", "y", ry(0.54, 2.94, 9, 0.02),
      desc="green back door 1.80 x 2.40 m, y 0.54-2.94, on the back wall x 0"),
    P("Back_Surround_L", (0.15, 3.00, 0.20), (-0.975, 2.04, 6.65), CREAM, "cornice", "y", ry(0.54, 3.54, 5, 0.010),
      desc="back door surround pilaster left 0.15 x 3.00 m, x -1.05..-0.90, y 0.54-3.54"),
    P("Back_Surround_R", (0.15, 3.00, 0.20), (0.975, 2.04, 6.65), CREAM, "cornice", "y", ry(0.54, 3.54, 5, 0.010),
      desc="back door surround pilaster right 0.15 x 3.00 m, x 0.90-1.05, y 0.54-3.54"),
    P("Back_Surround_Head", (2.10, 0.30, 0.24), (0.0, 3.09, 6.67), CREAM, "cornice", "y", ry(2.94, 3.24, 3, 0.012),
      desc="back door surround head trim 2.10 x 0.30 m, y 2.94-3.24; surround overall 2.10 x 3.00 m"),
    P("Rear_Stoop", (2.50, 0.54, 0.30), (0.0, 0.27, 6.70), STONE, "step", "y", ry(0.0, 0.54, 9, 0.01),
      desc="back stoop top step / landing 2.50 w x 0.30 d, top 0.54 m, z 6.55-6.85 (sill +0.54)"),
    P("Stoop_Step_Mid", (2.50, 0.36, 0.30), (0.0, 0.18, 7.00), STONE, "step", "y", ry(0.0, 0.36, 5, 0.01),
      desc="back stoop middle step 2.50 w x 0.30 d, top 0.36 m, z 6.85-7.15"),
    P("Stoop_Step_Low", (2.50, 0.18, 0.30), (0.0, 0.09, 7.30), STONE, "step", "y", ry(0.0, 0.18, 5, 0.01),
      desc="back stoop low step 2.50 w x 0.30 d, top 0.18 m, z 7.15-7.45; stoop 0.90 d, 3 risers"),
    P("Lamp_Front", (0.35, 0.55, 0.24), (2.85, 3.49, -3.62), BRASS, "lamp", "y", [(3.215, 0.0), (3.765, 0.0)], cap="flat",
      desc="brass front wall lantern 0.35 x 0.55 m at centre (x 2.85, y 3.49), hanging off the gooseneck (unlit)"),
    P("Lamp_Front_Arm", (0.08, 0.08, 0.50), (2.85, 3.82, -3.40), IRON, "steel", "z", [(-3.65, 0.0), (-3.15, 0.0)], cap="flat",
      desc="front lantern gooseneck arm, 0.50 m out from the wall at y 3.82, z -3.65..-3.15"),
    P("Lamp_Front_Drop", (0.08, 0.10, 0.08), (2.85, 3.79, -3.62), IRON, "steel", "y", [(3.74, 0.0), (3.84, 0.0)], cap="flat",
      desc="front lantern gooseneck drop from arm to lantern top"),
    P("Lamp_Back", (0.35, 0.55, 0.24), (-2.03, 2.675, 7.02), BRASS, "lamp", "y", [(2.40, 0.0), (2.95, 0.0)], cap="flat",
      desc="brass back wall lantern 0.35 x 0.55 m at x -2.03, mounted 2.40 m above ground (unlit)"),
    P("Lamp_Back_Arm", (0.08, 0.08, 0.50), (-2.03, 3.00, 6.80), IRON, "steel", "z", [(6.55, 0.0), (7.05, 0.0)], cap="flat",
      desc="back lantern gooseneck arm, 0.50 m out from the wall at y 3.00, z 6.55..7.05"),
    P("Lamp_Back_Drop", (0.08, 0.10, 0.08), (-2.03, 2.97, 7.02), IRON, "steel", "y", [(2.92, 0.0), (3.02, 0.0)], cap="flat",
      desc="back lantern gooseneck drop from arm to lantern top"),
]

# ---- tall windows: body 1.45 x 2.39 m at y 2.00-4.39 + stone lintel (y 4.39-4.64) and sill (y 1.85-2.00) ----
# overall with trim: 1.70 (front/back) / 1.55 (sides) wide x 2.79 tall at y 1.85-4.64
WINDOWS = [
    # name, wall, u centre (x on front/back, z on east/west), style
    ("Win_Front_L1", "front", 7.44, "winboard"),      # 3 straight planks
    ("Win_Front_L2", "front", 5.00, "winboard2d"),    # 2 diagonal planks
    ("Win_Front_R1", "front", -7.03, "winboardx"),    # 2 boards crossed (X)
    ("Win_E1", "east", -0.45, "window"),              # plain sash
    ("Win_E2", "east", 2.23, "winboardx"),            # middle: crossed boards
    ("Win_E3", "east", 4.91, "window"),               # plain sash
    ("Win_W1", "west", -0.45, "window"),              # plain sash
    ("Win_W2", "west", 4.91, "window"),               # plain sash
    ("Win_B1", "back", 5.68, "winboard3d"),           # 3 diagonal planks
    ("Win_B2", "back", -6.17, "winboardx"),           # 2 boards crossed (X)
]
WIN_STYLE = {}
WIN_Y0, WIN_Y1 = 2.00, 4.39
LINTEL_Y0, LINTEL_Y1 = 4.39, 4.64
SILL_Y0, SILL_Y1 = 1.85, 2.00
for _n, _wall, _u, _st in WINDOWS:
    WIN_STYLE[_n] = _st
    if _wall == "front":
        _z = (-3.20, -3.21, -3.22); _ax = "x"
        _bsz = (1.45, WIN_Y1 - WIN_Y0, 0.14); _lsz = (1.70, 0.25, 0.16); _ssz = (1.65, 0.15, 0.16)
    elif _wall == "back":
        _z = (6.60, 6.61, 6.62); _ax = "x"
        _bsz = (1.45, WIN_Y1 - WIN_Y0, 0.14); _lsz = (1.70, 0.25, 0.16); _ssz = (1.65, 0.15, 0.16)
    elif _wall == "east":
        _z = (-9.65, -9.66, -9.67); _ax = "z"
        _bsz = (0.14, WIN_Y1 - WIN_Y0, 1.40); _lsz = (0.16, 0.25, 1.55); _ssz = (0.16, 0.15, 1.50)
    else:
        _z = (9.65, 9.66, 9.67); _ax = "z"
        _bsz = (0.14, WIN_Y1 - WIN_Y0, 1.40); _lsz = (0.16, 0.25, 1.55); _ssz = (0.16, 0.15, 1.50)
    if _ax == "x":
        PARTS.append(P(_n, _bsz, (_u, (WIN_Y0 + WIN_Y1) * 0.5, _z[0]), GLASS, _st, "y", ry(WIN_Y0, WIN_Y1, 5, 0.02),
                       desc="%s tall window 1.45 x 2.39 m at y 2.00-4.39, x %.2f on the %s wall" % (_st, _u, _wall)))
        PARTS.append(ls("Lintel_" + _n, _lsz, (_u, (LINTEL_Y0 + LINTEL_Y1) * 0.5, _z[1]), LINTEL_Y0, LINTEL_Y1,
                        "proud stone lintel 1.70 x 0.25 over %s, y 4.39-4.64" % _n))
        PARTS.append(ls("Sill_" + _n, _ssz, (_u, (SILL_Y0 + SILL_Y1) * 0.5, _z[2]), SILL_Y0, SILL_Y1,
                        "proud stone sill 1.65 x 0.15 under %s, y 1.85-2.00" % _n))
    else:
        PARTS.append(P(_n, _bsz, (_z[0], (WIN_Y0 + WIN_Y1) * 0.5, _u), GLASS, _st, "y", ry(WIN_Y0, WIN_Y1, 5, 0.02),
                       desc="%s tall window 1.40 x 2.39 m at y 2.00-4.39, z %.2f on the %s wall" % (_st, _u, _wall)))
        PARTS.append(ls("Lintel_" + _n, _lsz, (_z[1], (LINTEL_Y0 + LINTEL_Y1) * 0.5, _u), LINTEL_Y0, LINTEL_Y1,
                        "proud stone lintel 1.55 x 0.25 over %s, y 4.39-4.64" % _n))
        PARTS.append(ls("Sill_" + _n, _ssz, (_z[2], (SILL_Y0 + SILL_Y1) * 0.5, _u), SILL_Y0, SILL_Y1,
                        "proud stone sill 1.50 x 0.15 under %s, y 1.85-2.00" % _n))

PARTS.extend([
    # ================= WALLS (stage 3) =================
    P("Wall_Front", (19.20, 5.60, 0.30), (0.0, 2.80, -3.00), BRICK, "brick", "y", ry(0.0, 5.60, 17, 0.02),
      desc="front brick wall 19.2 x 5.60 m, z -3.15..-2.85, wall top / eave 5.60"),
    P("Wall_Back", (19.20, 5.60, 0.30), (0.0, 2.80, 6.40), BRICK, "brick", "y", ry(0.0, 5.60, 17, 0.02),
      desc="back brick wall 19.2 x 5.60 m, z 6.25..6.55, door and two boarded windows"),
    P("Wall_E", (0.30, 5.60, 9.70), (-9.45, 2.80, 1.70), BRICK, "brick", "y", ry(0.0, 5.60, 17, 0.02),
      desc="east brick wall 9.70 m deep, x -9.60..-9.30, z -3.15..6.55, three windows"),
    P("Wall_W", (0.30, 5.60, 9.70), (9.45, 2.80, 1.70), BRICK, "brick", "y", ry(0.0, 5.60, 17, 0.02),
      desc="west brick wall 9.70 m deep, x 9.30..9.60, z -3.15..6.55, two plain windows"),

    # ================= GROUND: PLINTH, SHOE, NOTICE KIOSK (stage 4) =================
    P("Foundation", (19.44, 0.55, 0.20), (0.0, 0.275, -3.20), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip front 0.55 m high, 0.15 m proud, z -3.30..-3.10"),
    P("Foundation_B", (19.44, 0.55, 0.20), (0.0, 0.275, 6.60), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip back 0.55 m high, 0.15 m proud, z 6.50..6.70"),
    P("Foundation_E", (0.20, 0.55, 9.70), (-9.69, 0.275, 1.70), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip east 0.55 m high, 0.14 m proud, x -9.79..-9.59"),
    P("Foundation_W", (0.20, 0.55, 9.70), (9.69, 0.275, 1.70), STONE, "stone", "y", ry(0.0, 0.55, 7, 0.015),
      desc="stone plinth strip west 0.55 m high, 0.14 m proud, x 9.59..9.79"),
    P("Shoe_E", (0.14, 0.30, 0.34), (-9.03, 0.15, 6.76), IRON, "steel", "y", [(0.0, 0.0), (0.30, 0.0)], cap="flat",
      desc="downspout shoe at the foot of the back-right downspout, x -9.03, z 6.59..6.93"),
    P("Notice_Post_A", (0.14, 2.40, 0.14), (KIOSK_X + 1.60, 1.20, -3.37), WOOD, "wood", "y", ry(0.0, 2.40, 5, 0.02),
      desc="notice kiosk post left at x 9.70, z -3.37, y 0-2.40, standing against the front plinth"),
    P("Notice_Post_B", (0.14, 2.40, 0.14), (KIOSK_X - 1.60, 1.20, -3.37), WOOD, "wood", "y", ry(0.0, 2.40, 5, 0.02),
      desc="notice kiosk post right at x 6.50, z -3.37, y 0-2.40, standing against the front plinth"),
    P("Notice_Board", (2.80, 1.60, 0.12), (KIOSK_X, 1.60, -3.50), WOOD, "noticeboard", "y", ry(0.80, 2.40, 3, 0.02),
      cap="flat", desc="notice kiosk board 2.80 x 1.60 m at y 0.80-2.40, z -3.56..-3.44, centre x 8.10, six blank paper sheets (2 rows x 3)"),
    E("Notice_Roof_W", [(KIOSK_X, 2.75), (KIOSK_X + 1.95, 2.45), (KIOSK_X + 1.95, 2.33), (KIOSK_X, 2.63)], "z", -4.02, -3.12,
      ROOF, "roof", seg=1, desc="notice kiosk rust roof west slope, ridge x 8.10 at 2.75 down to x 10.05 at 2.45, z -4.02..-3.12"),
    E("Notice_Roof_E", [(KIOSK_X, 2.75), (KIOSK_X - 1.95, 2.45), (KIOSK_X - 1.95, 2.33), (KIOSK_X, 2.63)], "z", -4.02, -3.12,
      ROOF, "roof", seg=1, desc="notice kiosk rust roof east slope, ridge x 8.10 at 2.75 down to x 6.15 at 2.45, z -4.02..-3.12"),
])

# --- origin: bbox centre (check_model_spec origin rule, tol 0.002 m) ----------
# The building axis sits at the sheet centre (x 0); the front stair (z -6.95) and the
# back stoop (z +7.45) are asymmetric in z. Shift the whole model in z so the bounding
# box is centred on the origin; BOUNDS below is the shifted box.
_BB_X = (min(p[3][0] - p[2][0] / 2.0 for p in PARTS), max(p[3][0] + p[2][0] / 2.0 for p in PARTS))
_BB_Z = (min(p[3][2] - p[2][2] / 2.0 for p in PARTS), max(p[3][2] + p[2][2] / 2.0 for p in PARTS))
OFF_X = -round(0.5 * (_BB_X[0] + _BB_X[1]), 3)
OFF_Z = -round(0.5 * (_BB_Z[0] + _BB_Z[1]), 3)
# x is already symmetric (kiosk roof 6.15..10.05 = main roof 10.05); the building axis
# stays at x 0 so the _L/_R pairs mirror about x 0 (audit R01). z shifts by -0.25.
assert abs(OFF_X) < 1e-6 and abs(OFF_Z + 0.25) < 1e-6, (OFF_X, OFF_Z)


def _shift(p):
    name, grp, size, pos, col, tris, kind, prm = p
    pos = (round(pos[0] + OFF_X, 5), pos[1], round(pos[2] + OFF_Z, 5))
    if kind == "extrude":
        ax = prm["axis"]
        pts = list(prm["pts"])
        t0, t1 = prm["t0"], prm["t1"]
        if ax == "x":
            pts = [(round(a + OFF_Z, 5), b) for a, b in pts]
            t0 += OFF_X
            t1 += OFF_X
        elif ax == "z":
            pts = [(round(a + OFF_X, 5), b) for a, b in pts]
            t0 += OFF_Z
            t1 += OFF_Z
        elif ax == "y":
            pts = [(round(a + OFF_X, 5), round(b + OFF_Z, 5)) for a, b in pts]
        prm = dict(prm, pts=pts, t0=round(t0, 5), t1=round(t1, 5))
    elif kind == "prism":
        # rings carry absolute t along the part axis: x-axis prisms (t = x) and
        # z-axis prisms (t = z) need the ring t shifted too
        ax = prm["axis"]
        if ax == "x":
            prm = dict(prm, rings=[(round(t + OFF_X, 5), ins) for t, ins in prm["rings"]])
        elif ax == "z":
            prm = dict(prm, rings=[(round(t + OFF_Z, 5), ins) for t, ins in prm["rings"]])
    return (name, grp, size, pos, col, tris, kind, prm)


PARTS[:] = [_shift(p) for p in PARTS]
BOUNDS = (round(_BB_X[0] + OFF_X, 3), round(_BB_X[1] + OFF_X, 3), 0.0, 8.80,
          round(_BB_Z[0] + OFF_Z, 3), round(_BB_Z[1] + OFF_Z, 3))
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
    "Roof_Front": (320, 98), "Roof_Back_A": (72, 97), "Roof_Back_B": (74, 97), "Roof_Back_C": (176, 97), "Ridge_Cap": (320, 12),
    "Portico_Roof_W": (80, 148), "Portico_Roof_E": (80, 148), "Pediment": (384, 117),
    "Entablature": (384, 24), "Gutter_F": (384, 12), "Gutter_B": (384, 12),
    "Cornice_F": (384, 16), "Cornice_B": (384, 16), "Cornice_E": (224, 16), "Cornice_W": (224, 16),
    "Gable_W": (224, 70), "Gable_E": (224, 70),
    "Gable_Trim_WF": (128, 16), "Gable_Trim_WB": (128, 16), "Gable_Trim_EF": (128, 16), "Gable_Trim_EB": (128, 16),
    "Chimney": (48, 110), "Chimney_Cap": (48, 12),
    "RoofVent": (44, 56),
    "Louver_W": (48, 59), "Louver_E": (48, 59),
    "Downspout_E": (12, 120), "Hopper_E": (24, 24),
    "Porch_Slab": (256, 64), "Step_Low": (160, 10), "Step_Mid": (160, 10), "Step_High": (160, 10),
    "Pedestal_W": (48, 48), "Pedestal_E": (48, 48),
    "Col_L1": (24, 128), "Col_L2": (24, 128), "Col_R1": (24, 128), "Col_R2": (24, 128),
    "ColCap_L1": (24, 12), "ColCap_L2": (24, 12), "ColCap_R1": (24, 12), "ColCap_R2": (24, 12),
    "Door_Leaf_R": (60, 122), "Door_Leaf_L": (60, 122), "Door_Transom": (96, 24),
    "Door_Surround_L": (12, 128), "Door_Surround_R": (12, 128), "Door_Surround_Head": (128, 16),
    "Door_Threshold": (112, 16),
    "Back_Door": (84, 112), "Back_Surround_L": (10, 128), "Back_Surround_R": (10, 128), "Back_Surround_Head": (96, 14),
    "Rear_Stoop": (96, 12), "Stoop_Step_Mid": (96, 12), "Stoop_Step_Low": (96, 12),
    "Lamp_Front": (28, 36), "Lamp_Front_Arm": (16, 16), "Lamp_Front_Drop": (12, 12),
    "Lamp_Back": (28, 36), "Lamp_Back_Arm": (16, 16), "Lamp_Back_Drop": (12, 12),
    "Wall_Front": (384, 112), "Wall_Back": (384, 112), "Wall_E": (224, 130), "Wall_W": (224, 130),
    "Foundation": (384, 16), "Foundation_B": (384, 16), "Foundation_E": (224, 16), "Foundation_W": (224, 16),
    "Shoe_E": (20, 24),
    "Notice_Post_A": (16, 96), "Notice_Post_B": (16, 96), "Notice_Board": (128, 73),
    "Notice_Roof_W": (64, 30), "Notice_Roof_E": (64, 30),
}
for _n, _wall, _u, _st in WINDOWS:
    TILE_PX[_n] = (56, 92)
    TILE_PX["Lintel_" + _n] = (72, 14)
    TILE_PX["Sill_" + _n] = (72, 12)
for _p in PARTS:
    TILE_PX.setdefault(_p[0], (48, 48))
assert set(TILE_PX) == set(PART_BY_NAME), (sorted(set(TILE_PX) ^ set(PART_BY_NAME)))
assert all(min(TILE_PX[n]) >= 8 for n in TILE_PX)

WIN_NAMES = [w[0] for w in WINDOWS]
LINTEL_SILL = [p[0] for p in PARTS if p[0].startswith(("Lintel_", "Sill_"))]

STAGES = {
    1: ["Roof_Front", "Roof_Back_A", "Roof_Back_B", "Roof_Back_C",
        "Ridge_Cap", "Gable_W", "Gable_E",
        "Gable_Trim_WF", "Gable_Trim_WB", "Gable_Trim_EF", "Gable_Trim_EB",
        "Chimney", "Chimney_Cap", "RoofVent", "Louver_W", "Louver_E",
        "Pediment", "Portico_Roof_W", "Portico_Roof_E", "Entablature",
        "Gutter_F", "Gutter_B", "Cornice_F", "Cornice_B", "Cornice_E", "Cornice_W",
        "Downspout_E", "Hopper_E"],
    2: ["Porch_Slab", "Step_Low", "Step_Mid", "Step_High", "Pedestal_W", "Pedestal_E",
        "Col_L1", "Col_L2", "Col_R1", "Col_R2", "ColCap_L1", "ColCap_L2", "ColCap_R1", "ColCap_R2",
        "Door_Leaf_R", "Door_Leaf_L", "Door_Transom", "Door_Surround_L", "Door_Surround_R", "Door_Surround_Head",
        "Door_Threshold", "Back_Door", "Back_Surround_L", "Back_Surround_R", "Back_Surround_Head",
        "Rear_Stoop", "Stoop_Step_Mid", "Stoop_Step_Low",
        "Lamp_Front", "Lamp_Front_Arm", "Lamp_Front_Drop", "Lamp_Back", "Lamp_Back_Arm", "Lamp_Back_Drop"]
       + WIN_NAMES + LINTEL_SILL,
    3: ["Wall_Front", "Wall_Back", "Wall_E", "Wall_W"],
    4: ["Foundation", "Foundation_B", "Foundation_E", "Foundation_W", "Shoe_E",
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
