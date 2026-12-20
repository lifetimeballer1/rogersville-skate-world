"""Shared layout for fire-station (spec models/specs/fire-station.md).

Spec coordinates: +X is the sheet's LEFT side, y up, front = -Z.
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_fire_station.py (inside Blender).

Old town fire station rebuilt from Drive sheet 001 ROGER - FIRE STATION
(roger-fire-station-ref-sheet.webp, id 1D54sNciS1NDKbHiwgL3c37lF2VNlxebd).
Footprint rule wins over the raw sheet plan: model is 17.2 x 11.2 x 11.6 m.
Sheet distances from the left corner (s) map to spec x = 8.6 - s.

Front facade spans the full 17.2 m footprint width (x -8.6..8.6) using the
sheet fractions: bay 1 zone 0-33 %, middle pier 33-41 %, bay 2 zone 41-74 %,
right section 74-100 %. Stepped parapet: main 7.05, SW pier 2.96 m at 7.20,
centre block 6.2 m at 7.90 (sheet 3.0..9.2 m -> x -0.6..5.6), right step
0.9 m centred -4.44 at 7.60, SE pier 1.41 m at 7.35, stone copings on all.
Tower: brick shaft 2.86 x 8.60 x 2.60 deep, stone band, open gallery with a
1.0 m pipe railing, hooped octagonal drum 1.7 x 1.6 m, pyramidal slate roof
on 4 posts, finial rod + ball at 11.60 m. Two high louvers 0.9 x 0.9 at
y 8.20-9.10 (proud of the stone band), west access hatch 0.6 x 0.8 at y 2.6-3.4, low west vent
0.4 x 0.5 at 4.2 m.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from geometry import gen_prism, tri_count  # noqa: E402

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "FireStation"
ROOT_NAME = "fire-station"
MAT_NAME = "mat_fire-station"
ATLAS_IMG = "TX_FireStation_paint"
SIZE = (17.2, 11.2, 11.6)
BOUNDS = (-8.6, 8.6, 0.0, 11.6, -5.6, 5.6)

# palette from sheet 06 (brick red, bay-door cream, truck red faded, concrete grey, brass)
BRICK = "#9E4A3A"
CREAM = "#E2D6B8"
STONE = "#C9BFA4"
CONC = "#98968E"
SLATE = "#6C7379"
STEEL = "#8A8D89"
BRASS = "#C29A46"
TRUCK = "#A64B3E"
GLASS = "#46545E"
DOOR = "#87927F"
INTERIOR = "#7A6A5C"
RED = "#B1483B"
GREY = "#8A8D89"


def ry(y0, y1, k, ins):
    assert k % 2 == 1 and k >= 2
    return [(round(y0 + (y1 - y0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def rx(x0, x1, k, ins):
    assert k % 2 == 1 and k >= 2
    return [(round(x0 + (x1 - x0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def rz(z0, z1, k, ins):
    assert k % 2 == 1 and k >= 2
    return [(round(z0 + (z1 - z0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def P(name, size, pos, col, style, axis, rings, prof="rect", cap="fan", c=0.0, scale=None, desc=""):
    # Spec coords: x + is the sheet's left side, y up, z front = -Z.
    prm = dict(axis=axis, prof=prof, c=c, cap=cap, rings=rings, style=style)
    if scale is not None:
        prm["scale"] = scale
    vs, fs = gen_prism(prm, pos, size)
    tris = tri_count(vs, fs)
    return (name, "Paint", size, pos, col, tris, "prism", dict(prm, desc=desc))


FLAT = "flat"
FLATCAP = "flat"

# front layout helpers (sheet distance from the left corner +8.6)
BAY1_X0, BAY1_X1 = 2.924, 8.100      # zone 0-33 %, 0.5 m corner pier 8.10..8.60
PIERM_X0, PIERM_X1 = 1.548, 2.924     # 33-41 %
BAY2_X0, BAY2_X1 = -4.128, 1.548     # 41-74 %
BAY_TOP = 4.25
BAY_CH = (5.512, 2.125, -4.86)       # bay 1 centre x,z
BAY2_CH = (-1.290, 3.575, -4.86)

TX, TZ = 7.03, 4.10                  # hose tower centre
TOWER_W, TOWER_D = 2.86, 2.60        # shaft width, depth


def ls(name, size, pos, y0, y1, desc):
    """Proud stone lintel / sill box (axis y, flat caps)."""
    return P(name, size, pos, STONE, "cornice", "y", [(y0, 0.0), (y1, 0.0)], cap=FLAT, desc=desc)


PARTS = [
    # ================= ROOF + PARAPET + TOWER (stage 1) =================
    P("Roof_Flat", (14.8, 0.20, 9.2), (0.0, 6.65, 0.0), SLATE, "roof", "x",
      [(-7.4, 0.0), (7.4, 0.0)], cap="fan", desc="flat roof deck, painted standing seams, dusty slate grey"),
    P("Roof_Wing_A", (1.2, 0.20, 0.65), (8.0, 6.65, -4.575), SLATE, "roof", "x",
      [(7.4, 0.0), (8.6, 0.0)], cap="fan", desc="flat roof filler over front-left corner wing"),
    P("Roof_Wing_B", (1.2, 0.20, 0.65), (-8.0, 6.65, -4.575), SLATE, "roof", "x",
      [(-8.6, 0.0), (-7.4, 0.0)], cap="fan", desc="flat roof filler over front-right corner wing"),
    P("Cornice_F", (17.2, 0.25, 0.20), (0.0, 6.675, -5.00), STONE, "cornice", "x", rx(-8.6, 8.6, 5, 0.02),
      desc="cream stone cornice band, front (full 17.2 m facade)"),
    P("Cornice_B", (15.4, 0.25, 0.20), (0.0, 6.675, 5.00), STONE, "cornice", "x", rx(-7.7, 7.7, 5, 0.02),
      desc="cream stone cornice band, back"),
    P("Cornice_W", (0.20, 0.25, 9.80), (7.60, 6.675, 0.0), STONE, "cornice", "z", rz(-4.9, 4.9, 7, 0.02),
      desc="cream stone cornice band, west"),
    P("Cornice_E", (0.20, 0.25, 9.80), (-7.60, 6.675, 0.0), STONE, "cornice", "z", rz(-4.9, 4.9, 7, 0.02),
      desc="cream stone cornice band, east"),
    P("Parapet_F", (17.2, 0.15, 0.16), (0.0, 6.875, -5.02), BRICK, "parapet", "x", rx(-8.6, 8.6, 3, 0.015),
      desc="low brick parapet rim, front (brick below stone coping)"),
    P("Parapet_B", (15.4, 0.15, 0.16), (0.0, 6.875, 5.02), BRICK, "parapet", "x", rx(-7.7, 7.7, 3, 0.015),
      desc="low brick parapet rim, back"),
    P("Parapet_W", (0.16, 0.15, 10.04), (7.62, 6.875, 0.0), BRICK, "parapet", "z", rz(-5.02, 5.02, 5, 0.015),
      desc="low brick parapet rim, west"),
    P("Parapet_E", (0.16, 0.15, 10.04), (-7.62, 6.875, 0.0), BRICK, "parapet", "z", rz(-5.02, 5.02, 5, 0.015),
      desc="low brick parapet rim, east"),
    P("Coping_F", (17.2, 0.10, 0.26), (0.0, 7.00, -5.03), STONE, "cornice", "x", rx(-8.6, 8.6, 5, 0.015),
      desc="proud stone coping on front parapet rim, top 7.05 m"),
    P("Coping_B", (15.4, 0.10, 0.26), (0.0, 7.00, 5.03), STONE, "cornice", "x", rx(-7.7, 7.7, 5, 0.015),
      desc="proud stone coping on back parapet rim"),
    P("Coping_W", (0.26, 0.10, 10.30), (7.62, 7.00, 0.0), STONE, "cornice", "z", rz(-5.15, 5.15, 5, 0.015),
      desc="proud stone coping on west parapet rim"),
    P("Coping_E", (0.26, 0.10, 10.30), (-7.62, 7.00, 0.0), STONE, "cornice", "z", rz(-5.15, 5.15, 5, 0.015),
      desc="proud stone coping on east parapet rim"),
    P("Pier_SW_Brick", (2.96, 0.30, 0.24), (7.12, 6.95, -5.00), BRICK, "parapet", "x", rx(5.64, 8.6, 3, 0.015),
      desc="stepped parapet SW pier brick, 2.96 m wide (sheet 0-2.96 m), brick top 7.10"),
    P("Pier_SW_Coping", (2.96, 0.10, 0.30), (7.12, 7.15, -5.00), STONE, "cornice", "x", rx(5.64, 8.6, 3, 0.015),
      desc="stone coping on SW pier, top 7.20 m"),
    P("Centre_Parapet_Brick", (6.2, 1.00, 0.24), (2.50, 7.30, -5.00), BRICK, "parapet", "x", rx(-0.6, 5.6, 5, 0.015),
      desc="raised centre parapet block, 6.2 m wide (sheet 3.0-9.2 m -> x -0.6..5.6), brick top 7.80"),
    P("Centre_Parapet_Coping", (6.2, 0.10, 0.30), (2.50, 7.85, -5.00), STONE, "cornice", "x", rx(-0.6, 5.6, 5, 0.015),
      desc="stone coping on centre parapet block, top 7.90 m"),
    P("Right_Step_Brick", (0.9, 0.70, 0.24), (-4.44, 7.15, -5.00), BRICK, "parapet", "x", rx(-4.89, -3.99, 3, 0.015),
      desc="stepped parapet right step brick, 0.9 m wide centred -4.44, brick top 7.50"),
    P("Right_Step_Coping", (0.9, 0.10, 0.30), (-4.44, 7.55, -5.00), STONE, "cornice", "x", rx(-4.89, -3.99, 3, 0.015),
      desc="stone coping on right step, top 7.60 m"),
    P("Pier_SE_Brick", (1.41, 0.45, 0.24), (-7.895, 7.025, -5.00), BRICK, "parapet", "x", rx(-8.6, -7.19, 3, 0.015),
      desc="stepped parapet SE pier brick, 1.41 m wide, brick top 7.25"),
    P("Pier_SE_Coping", (1.41, 0.10, 0.30), (-7.895, 7.30, -5.00), STONE, "cornice", "x", rx(-8.6, -7.19, 3, 0.015),
      desc="stone coping on SE pier, top 7.35 m"),
    # ---- hose tower: brick shaft 2.6 m deep, open gallery railing, hooped drum, pyramid roof, finial
    P("Tower_Shaft", (TOWER_W, 8.60, TOWER_D), (TX, 4.30, TZ), BRICK, "tower", "y", ry(0.0, 8.60, 17, 0.02),
      desc="rear-west hose tower brick shaft 2.86 x 2.60 x 8.60 m, stained brick corners"),
    P("Tower_Band", (3.0, 0.30, 3.0), (TX, 8.75, TZ), STONE, "cornice", "y", ry(8.60, 8.90, 3, 0.02),
      desc="cream stone tower string course under the gallery"),
    P("Tower_Deck", (3.0, 0.16, 3.0), (TX, 8.98, TZ), STEEL, "steel", "y",
      [(8.90, 0.0), (9.06, 0.0)], cap=FLAT, desc="open gallery deck plate, top 9.06 m"),
    P("Tower_Rail_F", (2.80, 0.08, 0.09), (TX, 10.02, 2.70), STEEL, "rail", "y",
      [(9.98, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery pipe railing top rail, front (1.0 m high)"),
    P("Tower_Rail_B", (2.80, 0.08, 0.09), (TX, 10.02, 5.50), STEEL, "rail", "y",
      [(9.98, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery pipe railing top rail, back"),
    P("Tower_Rail_W", (0.09, 0.08, 2.80), (5.63, 10.02, TZ), STEEL, "rail", "y",
      [(9.98, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery pipe railing top rail, west"),
    P("Tower_Rail_E", (0.09, 0.08, 2.80), (8.43, 10.02, TZ), STEEL, "rail", "y",
      [(9.98, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery pipe railing top rail, east"),
    P("Tower_MidRail_F", (2.80, 0.08, 0.08), (TX, 9.51, 2.70), STEEL, "rail", "y",
      [(9.47, 0.0), (9.55, 0.0)], cap=FLAT, desc="gallery pipe railing mid rail, front"),
    P("Tower_MidRail_B", (2.80, 0.08, 0.08), (TX, 9.51, 5.50), STEEL, "rail", "y",
      [(9.47, 0.0), (9.55, 0.0)], cap=FLAT, desc="gallery pipe railing mid rail, back"),
    P("Tower_MidRail_W", (0.08, 0.08, 2.80), (5.63, 9.51, TZ), STEEL, "rail", "y",
      [(9.47, 0.0), (9.55, 0.0)], cap=FLAT, desc="gallery pipe railing mid rail, west"),
    P("Tower_MidRail_E", (0.08, 0.08, 2.80), (8.43, 9.51, TZ), STEEL, "rail", "y",
      [(9.47, 0.0), (9.55, 0.0)], cap=FLAT, desc="gallery pipe railing mid rail, east"),
    P("Tower_Post_1", (0.09, 1.00, 0.09), (5.63, 9.56, 2.70), STEEL, "rail", "y",
      [(9.06, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery railing post, front-west"),
    P("Tower_Post_2", (0.09, 1.00, 0.09), (8.43, 9.56, 2.70), STEEL, "rail", "y",
      [(9.06, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery railing post, front-east"),
    P("Tower_Post_3", (0.09, 1.00, 0.09), (5.63, 9.56, 5.50), STEEL, "rail", "y",
      [(9.06, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery railing post, back-west"),
    P("Tower_Post_4", (0.09, 1.00, 0.09), (8.43, 9.56, 5.50), STEEL, "rail", "y",
      [(9.06, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery railing post, back-east"),
    P("Tower_Post_5", (0.09, 1.00, 0.09), (TX, 9.56, 2.70), STEEL, "rail", "y",
      [(9.06, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery railing mid post, front"),
    P("Tower_Post_6", (0.09, 1.00, 0.09), (TX, 9.56, 5.50), STEEL, "rail", "y",
      [(9.06, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery railing mid post, back"),
    P("Tower_Post_7", (0.09, 1.00, 0.09), (5.63, 9.56, TZ), STEEL, "rail", "y",
      [(9.06, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery railing mid post, west"),
    P("Tower_Post_8", (0.09, 1.00, 0.09), (8.43, 9.56, TZ), STEEL, "rail", "y",
      [(9.06, 0.0), (10.06, 0.0)], cap=FLAT, desc="gallery railing mid post, east"),
    P("Tower_Drum", (1.70, 1.60, 1.70), (TX, 9.86, TZ), "#8E8B82", "drum", "y",
      [(9.06, 0.0), (10.66, 0.0)], prof="oct", c=0.26, cap=FLAT,
      desc="hooped octagonal drum on gallery, 1.7 m dia x 1.6 m tall"),
    P("Tower_Hoop_1", (1.78, 0.10, 1.78), (TX, 9.30, TZ), STEEL, "hoop", "y",
      [(9.25, 0.0), (9.35, 0.0)], prof="oct", c=0.27, cap=FLAT, desc="iron hoop band on drum, low"),
    P("Tower_Hoop_2", (1.78, 0.10, 1.78), (TX, 9.86, TZ), STEEL, "hoop", "y",
      [(9.81, 0.0), (9.91, 0.0)], prof="oct", c=0.27, cap=FLAT, desc="iron hoop band on drum, mid"),
    P("Tower_Hoop_3", (1.78, 0.10, 1.78), (TX, 10.42, TZ), STEEL, "hoop", "y",
      [(10.37, 0.0), (10.47, 0.0)], prof="oct", c=0.27, cap=FLAT, desc="iron hoop band on drum, high"),
    P("Tower_RoofPost_1", (0.12, 1.70, 0.12), (5.83, 9.91, 2.90), STEEL, "rail", "y",
      [(9.06, 0.0), (10.76, 0.0)], cap=FLAT, desc="roof post on gallery, front-west"),
    P("Tower_RoofPost_2", (0.12, 1.70, 0.12), (8.23, 9.91, 2.90), STEEL, "rail", "y",
      [(9.06, 0.0), (10.76, 0.0)], cap=FLAT, desc="roof post on gallery, front-east"),
    P("Tower_RoofPost_3", (0.12, 1.70, 0.12), (5.83, 9.91, 5.30), STEEL, "rail", "y",
      [(9.06, 0.0), (10.76, 0.0)], cap=FLAT, desc="roof post on gallery, back-west"),
    P("Tower_RoofPost_4", (0.12, 1.70, 0.12), (8.23, 9.91, 5.30), STEEL, "rail", "y",
      [(9.06, 0.0), (10.76, 0.0)], cap=FLAT, desc="roof post on gallery, back-east"),
    P("Tower_Roof", (2.60, 0.72, 2.60), (TX, 11.12, TZ), "#5F666C", "slate", "y",
      [(10.76, 0.0), (11.48, 0.0)], scale=[(1.0, 1.0), (0.08, 0.08)],
      desc="slate pyramid tower roof on 4 posts, base 10.76, apex 11.48 m"),
    P("Tower_Finial_Rod", (0.07, 0.10, 0.07), (TX, 11.49, TZ), STEEL, "steel", "y",
      [(11.44, 0.0), (11.54, 0.0)], cap=FLAT, desc="finial rod above tower roof apex"),
    P("Tower_Finial_Ball", (0.16, 0.12, 0.16), (TX, 11.54, TZ), BRASS, "ball", "y",
      [(11.48, 0.0), (11.60, 0.0)], prof="oct", c=0.05, cap=FLAT, desc="finial ball at 11.60 m"),
    P("Tower_Vent", (0.14, 0.90, 0.90), (8.52, 8.65, TZ), "#6E5E50", "louver", "y",
      [(8.20, 0.0), (9.10, 0.0)], cap=FLAT, desc="louvred vent on tower west face, high, 0.9 x 0.9 m 6 slats at y 8.20-9.10, face 0.06 m proud of the stone band"),
    P("Tower_Vent_F", (0.90, 0.90, 0.26), (TX, 8.65, 2.67), "#6E5E50", "louver", "y",
      [(8.20, 0.0), (9.10, 0.0)], cap=FLAT, desc="louvred vent on tower front face, high, 0.9 x 0.9 m 6 slats at y 8.20-9.10, box 0.26 m deep back on shaft face z 2.80, face 0.06 m proud of the band face z 2.60"),
    P("Tower_Hatch", (0.14, 0.80, 0.60), (8.52, 3.00, TZ), DOOR, "hatch", "y",
      [(2.60, 0.0), (3.40, 0.0)], cap=FLAT, desc="access hatch on tower west face, 0.6 x 0.8 m at y 2.6-3.4"),
    P("Low_Vent_W", (0.14, 0.50, 0.40), (8.52, 4.20, TZ), "#6E5E50", "louver", "y",
      [(3.95, 0.0), (4.45, 0.0)], cap=FLAT, desc="low louvred vent on tower west face, 0.4 x 0.5 m at 4.2 m"),

    # ================= DOORS, SIGN, WINDOWS, FIXTURES (stage 2) =================
    P("Bay1_Door", (5.176, 4.25, 0.14), (5.512, 2.125, -4.86), CREAM, "baydoor", "y", ry(0.0, 4.25, 9, 0.02),
      desc="closed cream sectional bay door 1, 5x5 panels, broken glazing row 3, painted 1s, sill at apron"),
    P("Bay2_RollDoor", (5.676, 1.35, 0.14), (-1.290, 3.575, -4.86), CREAM, "rolldoor", "y", ry(2.90, 4.25, 5, 0.018),
      desc="raised cream roll-up bay door 2, 2 rows of 5 cream panels with 2 in the lower row and a curved bottom edge, lower edge 2.90 m"),
    P("Bay2_Wall_A", (0.35, 4.25, 6.70), (1.723, 2.125, -1.55), "#3E3630", "interior", "y", ry(0.0, 4.25, 5, 0.02),
      desc="bay 2 interior side wall, west: dark recess with painted hose rack and red coil"),
    P("Bay2_Wall_B", (0.35, 4.25, 6.70), (-4.303, 2.125, -1.55), "#3E3630", "interior", "y", ry(0.0, 4.25, 5, 0.02),
      desc="bay 2 interior side wall, east, dark recess"),
    P("Bay2_Back", (5.726, 4.25, 0.40), (-1.290, 2.125, 2.00), "#3E3630", "interior", "y", ry(0.0, 4.25, 5, 0.02),
      desc="bay 2 interior back wall, dark dusty brick recess tile L <= 70"),
    P("Bay2_Ceiling", (5.676, 0.30, 7.10), (-1.290, 4.10, -1.35), "#332C27", "interior", "z",
      rz(-4.90, 2.20, 3, 0.02), desc="bay 2 interior ceiling under header, dark recess tile L <= 70"),
    P("Truck_Body", (2.20, 1.80, 2.60), (-1.290, 1.00, -2.10), TRUCK, "truck", "y", ry(0.10, 1.90, 5, 0.03),
      desc="dusty faded-red fire truck silhouette inside bay 2"),
    P("Ped_Door_A", (0.90, 2.20, 0.14), (-7.045, 1.40, -4.86), DOOR, "doorleaf", "y", ry(0.30, 2.50, 5, 0.02),
      desc="pedestrian double door left leaf, 0.9 m, y 0.30-2.50, half window, brass handle"),
    P("Ped_Door_B", (0.90, 2.20, 0.14), (-6.095, 1.40, -4.86), DOOR, "doorleaf", "y", ry(0.30, 2.50, 5, 0.02),
      desc="pedestrian double door right leaf, 0.9 m, y 0.30-2.50, half window, brass handle"),
    P("Step_Ped_1", (1.20, 0.15, 0.30), (-6.57, 0.075, -5.45), CONC, "concrete", "y",
      [(0.0, 0.0), (0.15, 0.0)], cap=FLAT, desc="lower concrete step at pedestrian door, 1.2 w x 0.30 d x 0.15 h, y 0-0.15, z -5.60..-5.30"),
    P("Step_Ped_2", (1.20, 0.15, 0.30), (-6.57, 0.225, -5.15), CONC, "concrete", "y",
      [(0.15, 0.0), (0.30, 0.0)], cap=FLAT, desc="upper concrete step at pedestrian door, 1.2 w x 0.30 d x 0.15 h, y 0.15-0.30, top 0.30 m"),
    P("Win_Front_Up", (1.20, 1.25, 0.14), (-6.12, 5.375, -4.95), GLASS, "window", "y", ry(4.75, 6.00, 3, 0.02),
      desc="upper front window glass 1.2 x 1.25 m at y 4.75-6.00, x -6.72..-5.52 (block centre -6.12, sheet s 14.02-15.42)"),
    P("Win_Front_Up_Board", (1.50, 1.85, 0.12), (-6.12, 5.375, -4.90), CREAM, "winboard", "y", ry(4.45, 6.30, 3, 0.02),
      desc="upper front window frame board 1.5 x 1.85 m at y 4.45-6.30, x -6.87..-5.37 (block centre -6.12, sheet s 14.02-15.42)"),
    P("Win_Front_Up_Lintel", (1.50, 0.10, 0.20), (-6.12, 6.25, -4.96), STONE, "cornice", "y",
      [(6.20, 0.0), (6.30, 0.0)], cap=FLAT, desc="proud stone lintel on upper front window, y 6.20-6.30"),
    P("Win_Front_Up_Sill", (1.50, 0.10, 0.20), (-6.12, 4.50, -4.96), STONE, "cornice", "y",
      [(4.45, 0.0), (4.55, 0.0)], cap=FLAT, desc="proud stone sill on upper front window, y 4.45-4.55"),
    P("Lamp_Front", (0.34, 0.22, 0.24), (-6.225, 3.36, -4.97), BRASS, "lamp", "y",
      [(3.25, 0.0), (3.47, 0.0)], cap=FLAT, desc="brass wall lamp over pedestrian door (unlit)"),
    P("Lamp_Front_Arm", (0.09, 0.30, 0.10), (-6.225, 3.60, -4.95), STEEL, "steel", "y",
      [(3.45, 0.0), (3.75, 0.0)], cap=FLAT, desc="wall lamp gooseneck arm"),
    P("Alarm_Box", (0.90, 0.70, 0.14), (-4.85, 1.25, -4.86), RED, "redbox", "y",
      [(0.90, 0.0), (1.60, 0.0)], cap=FLAT, desc="faded red fire alarm call box left of door, 0.9 x 0.7 m at 0.9-1.6"),
    P("Mailbox_Black", (0.55, 0.45, 0.14), (-7.92, 1.26, -4.86), "#3A3C3E", "mailbox", "y",
      [(1.035, 0.0), (1.485, 0.0)], cap=FLAT, desc="black wall mailbox right of pedestrian door, 0.55 x 0.45 m at x -7.92"),
    P("Junction_Box", (0.26, 0.22, 0.12), (-4.85, 3.60, -4.94), STEEL, "elecbox", "y",
      [(3.49, 0.0), (3.71, 0.0)], cap=FLAT, desc="small junction box above alarm box, left of door"),
    P("Conduit_F", (0.08, 2.35, 0.08), (-4.85, 2.775, -4.94), STEEL, "steel", "y",
      [(1.60, 0.0), (3.95, 0.0)], cap=FLAT, desc="conduit pipe from alarm box up to junction box"),
    P("Front_Lamp_1", (0.24, 0.30, 0.12), (5.512, 4.40, -4.95), STEEL, "steel", "y",
      [(4.25, 0.0), (4.55, 0.0)], cap=FLAT, desc="bay 1 head lamp on the lintel band, y 4.25-4.55"),
    P("Front_Lamp_2", (0.24, 0.30, 0.12), (-1.290, 4.40, -4.95), STEEL, "steel", "y",
      [(4.25, 0.0), (4.55, 0.0)], cap=FLAT, desc="bay 2 head lamp on the lintel band, y 4.25-4.55"),
    P("Sign_Board", (10.10, 0.65, 0.14), (2.30, 5.35, -4.97), CREAM, "sign", "y",
      [(5.025, 0.0), (5.675, 0.0)], cap=FLAT,
      desc="cream sign board 10.1 x 0.65 m centred 6.3 m from left corner, y 5.03-5.68, original art FIRE STATION No. 2"),
    P("Emblem_Board", (4.10, 1.61, 0.16), (2.00, 6.685, -5.06), CREAM, "emblem", "y",
      [(5.88, 0.0), (7.49, 0.0)], cap=FLAT,
      desc="cream emblem plaque 4.1 x 1.61 m at y 5.88-7.49, x -0.05..4.05 (sheet 4.5-8.7) on the centre parapet block, red Maltese cross with round brass medallion"),
    P("Side_Door_E1", (0.14, 2.20, 1.10), (-7.57, 1.30, -3.75), DOOR, "doorside", "y", ry(0.20, 2.40, 5, 0.02),
      desc="east side service door 1 near front, green-grey with window"),
    P("Side_Door_E2", (0.14, 2.20, 1.00), (-7.57, 1.30, 3.75), GREY, "doorgrey", "y", ry(0.20, 2.40, 5, 0.02),
      desc="east side door 2 to bunk gear hall near rear, plain grey leaf (no glazing)"),
    P("Lamp_E", (0.16, 0.22, 0.34), (-7.69, 2.96, -3.75), BRASS, "lamp", "y",
      [(2.85, 0.0), (3.07, 0.0)], cap=FLAT, desc="brass wall lamp over east service door 1"),
    P("Lamp_E_Arm", (0.30, 0.20, 0.09), (-7.66, 3.17, -3.75), STEEL, "steel", "y",
      [(3.07, 0.0), (3.27, 0.0)], cap=FLAT, desc="east wall lamp arm, door 1"),
    P("Lamp_E2", (0.16, 0.22, 0.34), (-7.69, 2.96, 3.75), BRASS, "lamp", "y",
      [(2.85, 0.0), (3.07, 0.0)], cap=FLAT, desc="brass wall lamp over east service door 2"),
    P("Lamp_E2_Arm", (0.30, 0.20, 0.09), (-7.66, 3.17, 3.75), STEEL, "steel", "y",
      [(3.07, 0.0), (3.27, 0.0)], cap=FLAT, desc="east wall lamp arm, door 2"),
    P("Win_E1", (0.14, 1.60, 0.90), (-7.50, 3.05, 0.45), GLASS, "window", "y", ry(2.25, 3.85, 3, 0.02),
      desc="east side tall dusty window above tank, first"),
    P("Win_E2", (0.14, 1.60, 0.90), (-7.50, 3.05, 2.05), GLASS, "window", "y", ry(2.25, 3.85, 3, 0.02),
      desc="east side tall dusty window above tank, second"),
    P("Louver_E", (0.14, 0.60, 0.50), (-7.57, 4.90, -2.60), "#6E5E50", "louver", "y",
      [(4.60, 0.0), (5.20, 0.0)], cap=FLAT, desc="FS-33 high wall louver on east wall, 0.5 x 0.6 m at 4.6-5.2"),
    P("Electric_Box", (0.14, 0.50, 0.36), (-7.57, 2.15, 2.95), STEEL, "elecbox", "y",
      [(1.90, 0.0), (2.40, 0.0)], cap=FLAT, desc="grey electrical box on east wall near rear door, low"),
    P("Win_W1", (0.14, 1.70, 0.90), (7.50, 2.65, -1.45), GLASS, "window", "y", ry(1.80, 3.50, 3, 0.02),
      desc="west side tall window, first"),
    P("Win_W2", (0.14, 1.70, 0.90), (7.50, 2.65, 0.35), GLASS, "window", "y", ry(1.80, 3.50, 3, 0.02),
      desc="west side tall window, second"),
    P("Win_W3", (0.14, 0.65, 0.55), (7.50, 4.525, 1.85), GLASS, "window", "y", ry(4.20, 4.85, 3, 0.02),
      desc="west side small high window near the tower, 0.55 x 0.65 m at y 4.20-4.85"),
    P("Rear_Door_W", (0.14, 2.10, 1.00), (7.57, 1.25, 1.95), DOOR, "doorside", "y", ry(0.20, 2.30, 5, 0.02),
      desc="FS-43 rear door on west wall next to tower, 1.0 x 2.1 m at y 0.20-2.30"),
    P("Downspout_E1", (0.12, 5.90, 0.12), (-7.56, 3.50, -4.43), STEEL, "steel", "y",
      [(0.55, 0.0), (6.45, 0.0)], cap=FLAT, desc="east downspout near the SE corner, pipe edge 0.06 m from the front wing corner (z -4.55)"),
    P("Downspout_E2", (0.12, 5.90, 0.12), (-7.56, 3.50, 4.80), STEEL, "steel", "y",
      [(0.55, 0.0), (6.45, 0.0)], cap=FLAT, desc="east downspout near rear corner"),
    P("Hopper_E1", (0.30, 0.30, 0.30), (-7.65, 6.10, -4.43), STEEL, "steel", "y",
      [(5.95, 0.0), (6.25, 0.0)], cap=FLAT, desc="downspout hopper head, east front downspout"),
    P("Hopper_E2", (0.30, 0.30, 0.30), (-7.65, 6.10, 4.80), STEEL, "steel", "y",
      [(5.95, 0.0), (6.25, 0.0)], cap=FLAT, desc="downspout hopper head, east rear downspout"),
    P("Downspout_E1_Shoe", (0.14, 0.40, 0.30), (-7.56, 0.40, -4.32), STEEL, "steel", "y",
      [(0.20, 0.0), (0.60, 0.0)], cap=FLAT, desc="downspout shoe at the foot of east front downspout"),
    P("Downspout_E2_Shoe", (0.14, 0.40, 0.30), (-7.56, 0.40, 4.93), STEEL, "steel", "y",
      [(0.20, 0.0), (0.60, 0.0)], cap=FLAT, desc="downspout shoe at the foot of east rear downspout"),
    P("Back_Door", (1.00, 2.10, 0.14), (-3.60, 1.25, 4.97), DOOR, "doorside", "y", ry(0.20, 2.30, 5, 0.02),
      desc="FS-44 rear door on back wall 1.0 x 2.1 m at x -4.10..-3.10"),
    P("Back_Win_1", (0.74, 0.84, 0.14), (3.30, 4.32, 4.97), GLASS, "window", "y", ry(3.90, 4.74, 3, 0.02),
      desc="back wall window 0.74 x 0.84 m at x 2.93..3.67"),
    P("Back_Win_2", (0.74, 0.84, 0.14), (-0.60, 4.32, 4.97), GLASS, "window", "y", ry(3.90, 4.74, 3, 0.02),
      desc="back wall window 0.74 x 0.84 m at x -0.97..-0.23"),

    # ================= WALLS, PIERS, LINTELS (stage 3) =================
    P("Front_Corner_Pier", (0.50, 6.55, 0.35), (8.35, 3.275, -4.725), BRICK, "brick", "y", ry(0.0, 6.55, 5, 0.02),
      desc="front wall left corner pier 0.5 m, stained brick"),
    P("Front_Bay1_Header", (5.176, 2.30, 0.35), (5.512, 5.40, -4.725), BRICK, "brick", "y", ry(4.25, 6.55, 5, 0.02),
      desc="front brick spandrel over bay 1, y 4.25..6.55"),
    P("Front_Pier_M", (1.376, 6.55, 0.35), (2.236, 3.275, -4.725), BRICK, "brick", "y", ry(0.0, 6.55, 13, 0.02),
      desc="front brick pier between bays, 1.376 m wide, stained brick corners"),
    P("Front_Bay2_Header", (5.676, 2.30, 0.35), (-1.290, 5.40, -4.725), BRICK, "brick", "y", ry(4.25, 6.55, 5, 0.02),
      desc="front brick spandrel over bay 2, y 4.25..6.55"),
    P("Front_Pier_E1", (1.517, 6.55, 0.35), (-4.8865, 3.275, -4.725), BRICK, "brick", "y", ry(0.0, 6.55, 13, 0.02),
      desc="front brick pier between bay 2 and pedestrian door, 1.517 m wide x -5.645..-4.128"),
    P("Front_Pier_E_Lower", (1.85, 0.30, 0.45), (-6.57, 0.15, -4.775), BRICK, "brick", "y", ry(0.0, 0.30, 3, 0.02),
      desc="front brick threshold plinth below pedestrian door, 1.85 m wide x -7.495..-5.645, y 0..0.30, front z -5.00 (0.10 m proud)"),
    P("Front_Pier_E_Upper", (1.85, 4.05, 0.35), (-6.57, 4.525, -4.725), BRICK, "brick", "y", ry(2.50, 6.55, 5, 0.02),
      desc="front brick spandrel above pedestrian door, 1.85 m wide x -7.495..-5.645, y 2.50..6.55"),
    P("Front_Pier_E2", (1.105, 6.55, 0.35), (-8.0475, 3.275, -4.725), BRICK, "brick", "y", ry(0.0, 6.55, 9, 0.02),
      desc="front wall right corner pier 1.105 m x -8.60..-7.495, stained brick"),
    P("Lintel_Bay1", (5.376, 0.22, 0.14), (5.512, 4.36, -4.96), STONE, "cornice", "x", rx(2.824, 8.2, 3, 0.015),
      desc="proud stone lintel band over bay 1, y 4.25..4.47"),
    P("Lintel_Bay2", (5.876, 0.22, 0.14), (-1.290, 4.36, -4.96), STONE, "cornice", "x", rx(-4.228, 1.648, 3, 0.015),
      desc="proud stone lintel band over bay 2, y 4.25..4.47"),
    P("Wall_E", (0.35, 6.55, 9.80), (-7.325, 3.275, 0.0), BRICK, "brick", "y", ry(0.0, 6.55, 15, 0.02),
      desc="east side brick wall, 9.8 m deep, stained base"),
    P("Wall_W", (0.35, 6.55, 9.80), (7.325, 3.275, 0.0), BRICK, "brick", "y", ry(0.0, 6.55, 15, 0.02),
      desc="west side brick wall, 9.8 m deep, stained base"),
    P("Wall_Back", (14.30, 6.55, 0.35), (0.0, 3.275, 4.725), BRICK, "brick", "y", ry(0.0, 6.55, 13, 0.02),
      desc="rear brick wall with door and two windows"),

    # ================= GROUND, PLINTH, STEPS, TANK, GENERATOR (stage 4) =================
    P("Foundation", (15.50, 0.20, 10.05), (0.0, 0.10, 0.125), CONC, "concrete", "y", ry(0.0, 0.20, 3, 0.02),
      desc="low concrete plinth, top 0.20 m, flush with front wall (no apron)"),
    P("Step_E1", (0.46, 0.15, 1.30), (-7.87, 0.225, -3.75), CONC, "concrete", "y",
      [(0.15, 0.0), (0.30, 0.0)], cap=FLAT, desc="upper concrete step tread at east service door 1, top 0.30 m"),
    P("Step_E1b_Low", (0.30, 0.15, 1.30), (-8.20, 0.075, -3.75), CONC, "concrete", "y",
      [(0.0, 0.0), (0.15, 0.0)], cap=FLAT, desc="lower 0.15 m concrete step tread at east service door 1"),
    P("Step_E2", (0.46, 0.15, 1.20), (-7.87, 0.225, 3.75), CONC, "concrete", "y",
      [(0.15, 0.0), (0.30, 0.0)], cap=FLAT, desc="upper concrete step tread at east side door 2, top 0.30 m"),
    P("Step_E2b_Low", (0.30, 0.15, 1.20), (-8.20, 0.075, 3.75), CONC, "concrete", "y",
      [(0.0, 0.0), (0.15, 0.0)], cap=FLAT, desc="lower 0.15 m concrete step tread at east side door 2"),
    P("Step_Rear_W", (0.40, 0.20, 1.20), (7.65, 0.10, 1.95), CONC, "concrete", "y",
      [(0.0, 0.0), (0.20, 0.0)], cap=FLAT, desc="concrete step at west rear door threshold, top 0.20 m"),
    P("Step_Back", (1.20, 0.20, 0.40), (-3.60, 0.10, 5.05), CONC, "concrete", "y",
      [(0.0, 0.0), (0.20, 0.0)], cap=FLAT, desc="concrete step at back door threshold, top 0.20 m"),
    P("Pad_Gen", (1.10, 0.14, 1.90), (-8.05, 0.07, -1.90), CONC, "concrete", "y",
      [(0.0, 0.0), (0.14, 0.0)], cap=FLAT, desc="concrete pad under generator, mid + dark band"),
    P("Generator", (1.05, 1.36, 1.70), (-8.075, 0.82, -1.90), STEEL, "generator", "y", ry(0.14, 1.50, 5, 0.03),
      desc="grey diesel generator box on pad, vents, gauge and panel lines painted"),
    P("Saddle_1", (0.85, 0.60, 0.30), (-8.00, 0.30, -0.30), STEEL, "steel", "y",
      [(0.0, 0.0), (0.60, 0.0)], cap=FLAT, desc="fuel tank saddle, front"),
    P("Saddle_2", (0.85, 0.60, 0.30), (-8.00, 0.30, 1.60), STEEL, "steel", "y",
      [(0.0, 0.0), (0.60, 0.0)], cap=FLAT, desc="fuel tank saddle, rear"),
    P("Tank", (1.10, 1.05, 2.60), (-8.05, 1.125, 0.65), "#8E8B82", "tank", "z",
      [(-0.65, 0.0), (1.95, 0.0)], prof="oct", c=0.30, desc="horizontal diesel fuel tank on saddles, capped, surface rust"),
    P("Tank_Cap", (0.32, 0.18, 0.32), (-8.05, 1.72, 0.25), STEEL, "steel", "y",
      [(1.63, 0.0), (1.81, 0.0)], cap=FLAT, desc="fuel tank filler cap on top"),
]

# ---- proud stone lintels and sills on the 8 windows and 5 person doors (P2) ----
PARTS.extend([
    # front pedestrian double door (leaves x -7.495..-5.645, top 2.50, threshold 0.30)
    ls("Lintel_Ped", (1.95, 0.10, 0.20), (-6.57, 2.55, -4.96), 2.50, 2.60,
       "proud stone lintel over the pedestrian double door, y 2.50-2.60"),
    ls("Sill_Ped", (1.95, 0.08, 0.24), (-6.57, 0.26, -4.97), 0.22, 0.30,
       "proud stone threshold sill under the pedestrian double door, top 0.30, y 0.22-0.30"),
    # east windows E1 / E2 (wall face x -7.50)
    ls("Lintel_Win_E1", (0.20, 0.10, 1.10), (-7.52, 3.90, 0.45), 3.85, 3.95, "proud stone lintel on east window 1"),
    ls("Sill_Win_E1", (0.20, 0.10, 1.10), (-7.52, 2.20, 0.45), 2.15, 2.25, "proud stone sill on east window 1"),
    ls("Lintel_Win_E2", (0.20, 0.10, 1.10), (-7.52, 3.90, 2.05), 3.85, 3.95, "proud stone lintel on east window 2"),
    ls("Sill_Win_E2", (0.20, 0.10, 1.10), (-7.52, 2.20, 2.05), 2.15, 2.25, "proud stone sill on east window 2"),
    # west windows W1 / W2 / W3 (wall face x +7.50)
    ls("Lintel_Win_W1", (0.20, 0.10, 1.10), (7.52, 3.55, -1.45), 3.50, 3.60, "proud stone lintel on west window 1"),
    ls("Sill_Win_W1", (0.20, 0.10, 1.10), (7.52, 1.75, -1.45), 1.70, 1.80, "proud stone sill on west window 1"),
    ls("Lintel_Win_W2", (0.20, 0.10, 1.10), (7.52, 3.55, 0.35), 3.50, 3.60, "proud stone lintel on west window 2"),
    ls("Sill_Win_W2", (0.20, 0.10, 1.10), (7.52, 1.75, 0.35), 1.70, 1.80, "proud stone sill on west window 2"),
    ls("Lintel_Win_W3", (0.20, 0.10, 0.75), (7.52, 4.90, 1.85), 4.85, 4.95, "proud stone lintel on west small high window W3"),
    ls("Sill_Win_W3", (0.20, 0.10, 0.75), (7.52, 4.15, 1.85), 4.10, 4.20, "proud stone sill on west small high window W3"),
    # back windows (wall face z +4.90)
    ls("Lintel_Back_Win_1", (0.94, 0.10, 0.20), (3.30, 4.79, 4.92), 4.74, 4.84, "proud stone lintel on back window 1"),
    ls("Sill_Back_Win_1", (0.94, 0.10, 0.20), (3.30, 3.85, 4.92), 3.80, 3.90, "proud stone sill on back window 1"),
    ls("Lintel_Back_Win_2", (0.94, 0.10, 0.20), (-0.60, 4.79, 4.92), 4.74, 4.84, "proud stone lintel on back window 2"),
    ls("Sill_Back_Win_2", (0.94, 0.10, 0.20), (-0.60, 3.85, 4.92), 3.80, 3.90, "proud stone sill on back window 2"),
    # east side doors 1 and 2
    ls("Lintel_Side_Door_E1", (0.20, 0.10, 1.30), (-7.52, 2.45, -3.75), 2.40, 2.50, "proud stone lintel on east service door 1"),
    ls("Sill_Side_Door_E1", (0.22, 0.10, 1.30), (-7.53, 0.15, -3.75), 0.10, 0.20, "proud stone sill on east service door 1"),
    ls("Lintel_Side_Door_E2", (0.20, 0.10, 1.20), (-7.52, 2.45, 3.75), 2.40, 2.50, "proud stone lintel on east side door 2"),
    ls("Sill_Side_Door_E2", (0.22, 0.10, 1.20), (-7.53, 0.15, 3.75), 0.10, 0.20, "proud stone sill on east side door 2"),
    # west rear door
    ls("Lintel_Rear_Door_W", (0.20, 0.10, 1.20), (7.52, 2.35, 1.95), 2.30, 2.40, "proud stone lintel on west rear door FS-43"),
    ls("Sill_Rear_Door_W", (0.22, 0.10, 1.20), (7.53, 0.15, 1.95), 0.10, 0.20, "proud stone sill on west rear door FS-43"),
    # back door
    ls("Lintel_Back_Door", (1.20, 0.10, 0.20), (-3.60, 2.35, 4.92), 2.30, 2.40, "proud stone lintel on back door FS-44"),
    ls("Sill_Back_Door", (1.20, 0.10, 0.22), (-3.60, 0.15, 4.92), 0.10, 0.20, "proud stone sill on back door FS-44"),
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

# Tiles sized to the main face aspect (constant texel density on every face).
TILE_PX = {
    # roof and parapet
    "Roof_Flat": (256, 160), "Roof_Wing_A": (64, 36), "Roof_Wing_B": (64, 36),
    "Cornice_F": (512, 16), "Cornice_B": (480, 16), "Cornice_W": (320, 16), "Cornice_E": (320, 16),
    "Parapet_F": (512, 16), "Parapet_B": (480, 16), "Parapet_W": (320, 16), "Parapet_E": (320, 16),
    "Coping_F": (512, 16), "Coping_B": (480, 16), "Coping_W": (320, 16), "Coping_E": (320, 16),
    "Pier_SW_Brick": (160, 16), "Pier_SW_Coping": (160, 16),
    "Centre_Parapet_Brick": (256, 48), "Centre_Parapet_Coping": (256, 16),
    "Right_Step_Brick": (64, 48), "Right_Step_Coping": (64, 16),
    "Pier_SE_Brick": (96, 32), "Pier_SE_Coping": (96, 16),
    # tower
    "Tower_Shaft": (80, 240), "Tower_Band": (256, 16), "Tower_Deck": (96, 96),
    "Tower_Rail_F": (128, 12), "Tower_Rail_B": (128, 12), "Tower_Rail_W": (96, 12), "Tower_Rail_E": (96, 12),
    "Tower_MidRail_F": (128, 12), "Tower_MidRail_B": (128, 12), "Tower_MidRail_W": (96, 12), "Tower_MidRail_E": (96, 12),
    "Tower_Post_1": (16, 64), "Tower_Post_2": (16, 64), "Tower_Post_3": (16, 64), "Tower_Post_4": (16, 64),
    "Tower_Post_5": (16, 64), "Tower_Post_6": (16, 64), "Tower_Post_7": (16, 64), "Tower_Post_8": (16, 64),
    "Tower_Drum": (96, 96), "Tower_Hoop_1": (128, 12), "Tower_Hoop_2": (128, 12), "Tower_Hoop_3": (128, 12),
    "Tower_RoofPost_1": (16, 64), "Tower_RoofPost_2": (16, 64), "Tower_RoofPost_3": (16, 64), "Tower_RoofPost_4": (16, 64),
    "Tower_Roof": (128, 48), "Tower_Finial_Rod": (16, 32), "Tower_Finial_Ball": (32, 32),
    "Tower_Vent": (64, 64), "Tower_Vent_F": (64, 64), "Tower_Hatch": (48, 64), "Low_Vent_W": (40, 48),
    # doors, windows, fixtures
    "Bay1_Door": (192, 160), "Bay2_RollDoor": (224, 48),
    "Bay2_Wall_A": (112, 72), "Bay2_Wall_B": (112, 72), "Bay2_Back": (120, 88), "Bay2_Ceiling": (96, 120),
    "Truck_Body": (88, 72),
    "Ped_Door_A": (48, 112), "Ped_Door_B": (48, 112),
    "Step_Ped_1": (96, 24), "Step_Ped_2": (96, 24),
    "Win_Front_Up": (96, 100), "Win_Front_Up_Board": (120, 148),
    "Win_Front_Up_Lintel": (160, 16), "Win_Front_Up_Sill": (160, 16),
    "Lamp_Front": (32, 24), "Lamp_Front_Arm": (24, 16),
    "Alarm_Box": (72, 56), "Mailbox_Black": (48, 40),
    "Junction_Box": (32, 32), "Conduit_F": (12, 96),
    "Front_Lamp_1": (24, 32), "Front_Lamp_2": (24, 32),
    "Sign_Board": (512, 48), "Emblem_Board": (176, 72),
    "Side_Door_E1": (56, 112), "Side_Door_E2": (48, 112),
    "Lamp_E": (32, 24), "Lamp_E_Arm": (32, 16), "Lamp_E2": (32, 24), "Lamp_E2_Arm": (32, 16),
    "Win_E1": (56, 100), "Win_E2": (56, 100), "Louver_E": (40, 48), "Electric_Box": (40, 32),
    "Win_W1": (56, 104), "Win_W2": (56, 104), "Win_W3": (48, 56),
    "Rear_Door_W": (48, 104),
    "Downspout_E1": (16, 256), "Downspout_E2": (16, 256),
    "Hopper_E1": (32, 32), "Hopper_E2": (32, 32),
    "Downspout_E1_Shoe": (24, 40), "Downspout_E2_Shoe": (24, 40),
    "Back_Door": (48, 104), "Back_Win_1": (56, 64), "Back_Win_2": (56, 64),
    # walls
    "Wall_E": (240, 160), "Wall_W": (240, 160), "Wall_Back": (336, 160),
    "Front_Corner_Pier": (32, 256), "Front_Bay1_Header": (176, 80), "Front_Pier_M": (48, 224),
    "Front_Bay2_Header": (192, 80), "Front_Pier_E1": (52, 224), "Front_Pier_E_Lower": (88, 16),
    "Front_Pier_E_Upper": (72, 148), "Front_Pier_E2": (40, 224),
    "Lintel_Bay1": (320, 16), "Lintel_Bay2": (320, 16),
    # ground
    "Foundation": (128, 128), "Step_E1": (64, 24), "Step_E1b_Low": (64, 24),
    "Step_E2": (64, 24), "Step_E2b_Low": (64, 24), "Step_Rear_W": (64, 24), "Step_Back": (64, 24),
    "Pad_Gen": (72, 44), "Generator": (88, 72), "Saddle_1": (32, 24), "Saddle_2": (32, 24),
    "Tank": (128, 56), "Tank_Cap": (24, 24),
}
for _n in [q[0] for q in PARTS if q[0].startswith(("Lintel_", "Sill_", "Win_Front_Up_L"))]:
    _w = max(PART_BY_NAME[_n][2][0], PART_BY_NAME[_n][2][2])
    TILE_PX[_n] = (max(48, min(192, int(round(_w * 64)))), 16)
for _p in PARTS:
    TILE_PX.setdefault(_p[0], (48, 48))
assert set(TILE_PX) == set(PART_BY_NAME), (sorted(set(TILE_PX) ^ set(PART_BY_NAME)))
assert all(min(TILE_PX[n]) >= 12 for n in TILE_PX)

LINTEL_SILL = [p[0] for p in PARTS if p[0].startswith(("Lintel_", "Sill_")) and p[0] not in ("Lintel_Bay1", "Lintel_Bay2")] + ["Win_Front_Up_Lintel", "Win_Front_Up_Sill"]
STAGES = {
    1: ["Roof_Flat", "Roof_Wing_A", "Roof_Wing_B",
        "Cornice_F", "Cornice_B", "Cornice_W", "Cornice_E",
        "Parapet_F", "Parapet_B", "Parapet_W", "Parapet_E",
        "Coping_F", "Coping_B", "Coping_W", "Coping_E",
        "Pier_SW_Brick", "Pier_SW_Coping", "Centre_Parapet_Brick", "Centre_Parapet_Coping",
        "Right_Step_Brick", "Right_Step_Coping", "Pier_SE_Brick", "Pier_SE_Coping",
        "Tower_Shaft", "Tower_Band", "Tower_Deck",
        "Tower_Rail_F", "Tower_Rail_B", "Tower_Rail_W", "Tower_Rail_E",
        "Tower_MidRail_F", "Tower_MidRail_B", "Tower_MidRail_W", "Tower_MidRail_E",
        "Tower_Post_1", "Tower_Post_2", "Tower_Post_3", "Tower_Post_4",
        "Tower_Post_5", "Tower_Post_6", "Tower_Post_7", "Tower_Post_8",
        "Tower_Drum", "Tower_Hoop_1", "Tower_Hoop_2", "Tower_Hoop_3",
        "Tower_RoofPost_1", "Tower_RoofPost_2", "Tower_RoofPost_3", "Tower_RoofPost_4",
        "Tower_Roof", "Tower_Finial_Rod", "Tower_Finial_Ball",
        "Tower_Vent", "Tower_Hatch", "Tower_Vent_F", "Low_Vent_W"],
    2: ["Bay1_Door", "Bay2_RollDoor", "Bay2_Wall_A", "Bay2_Wall_B", "Bay2_Back", "Bay2_Ceiling",
        "Truck_Body", "Ped_Door_A", "Ped_Door_B", "Step_Ped_1", "Step_Ped_2",
        "Win_Front_Up", "Win_Front_Up_Board",
        "Lamp_Front", "Lamp_Front_Arm", "Alarm_Box", "Mailbox_Black",
        "Junction_Box", "Conduit_F", "Front_Lamp_1", "Front_Lamp_2", "Sign_Board", "Emblem_Board",
        "Side_Door_E1", "Side_Door_E2", "Lamp_E", "Lamp_E_Arm", "Lamp_E2", "Lamp_E2_Arm",
        "Win_E1", "Win_E2", "Louver_E", "Electric_Box", "Win_W1", "Win_W2", "Win_W3",
        "Rear_Door_W", "Downspout_E1", "Downspout_E2", "Hopper_E1", "Hopper_E2",
        "Downspout_E1_Shoe", "Downspout_E2_Shoe",
        "Back_Door", "Back_Win_1", "Back_Win_2"] + LINTEL_SILL,
    3: ["Front_Corner_Pier", "Front_Bay1_Header", "Front_Pier_M", "Front_Bay2_Header",
        "Front_Pier_E1", "Front_Pier_E_Lower", "Front_Pier_E_Upper", "Front_Pier_E2",
        "Lintel_Bay1", "Lintel_Bay2", "Wall_E", "Wall_W", "Wall_Back"],
    4: ["Foundation", "Step_E1", "Step_E1b_Low", "Step_E2", "Step_E2b_Low",
        "Step_Rear_W", "Step_Back", "Pad_Gen", "Generator",
        "Saddle_1", "Saddle_2", "Tank", "Tank_Cap"],
}
assert sorted(n for g in STAGES.values() for n in g) == sorted(PART_BY_NAME), "stage lists must cover all parts"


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
            if x > 2 and heights[x - 1] == heights[x - 2] and heights[x - 1] == 2 and x > 2:
                pass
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
