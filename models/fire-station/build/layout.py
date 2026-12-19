"""Shared layout for fire-station (spec models/specs/fire-station.md).

Part table in SPEC coordinates (x right on the sheet = model -X? no: spec +X is
the sheet's LEFT side; front = -Z; y up). Blender coords = (x, -z, y). Used by
paint_atlas.py (system Python) and build_fire_station.py (inside Blender).

Old town fire station rebuilt from Drive sheet 001 ROGER - FIRE STATION
(roger-fire-station-ref-sheet.webp, id 1D54sNciS1NDKbHiwgL3c37lF2VNlxebd).
Sheet sizes: 18.4 m front, 16.1 m side, 7.2 m to parapet, 11.6 m to tower
top. Footprint rule (10% of old model 17.19 x 11.14 m and README 16 x 12 m)
wins over the raw sheet plan: model is 17.2 x 11.2 x 11.6 m.

Front facade spans the full 17.2 m footprint width (x -8.6..8.6) using the
sheet fractions: bay 1 zone 0-33 %, middle pier 33-41 %, bay 2 zone 41-74 %,
right section 74-100 %, all measured from the left corner (+8.6). Bay 1 has
a 0.5 m corner pier; bay sills sit at the apron (y 0) and bay tops at 4.25 m.
Stepped parapet: main 7.05, SW pier 2.4 m at 7.20, centre block 4.6 m at
7.90, right step 0.9 m at 7.60, SE pier 1.0 m at 7.40, stone copings on all.
Tower: brick shaft to 8.60, stone band, open gallery with a 1.0 m pipe
railing (posts, top, mid rail), hooped octagonal drum 1.7 x 1.6 m, pyramidal
slate roof on 4 posts, finial rod + ball at 11.60 m.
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

# front layout helpers (sheet distance from the left corner +8.6)
BAY1_X0, BAY1_X1 = 2.924, 8.100      # zone 0-33 %, 0.5 m corner pier 8.10..8.60
PIERM_X0, PIERM_X1 = 1.548, 2.924     # 33-41 %
BAY2_X0, BAY2_X1 = -4.128, 1.548     # 41-74 %
BAY_TOP = 4.25
BAY_CH = (5.512, 2.125, -4.86)       # bay 1 centre x,z
BAY2_CH = (-1.290, 3.575, -4.86)

TX, TZ = 7.03, 4.10                  # hose tower centre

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
    P("Pier_SW_Brick", (2.4, 0.30, 0.24), (7.40, 6.95, -5.00), BRICK, "parapet", "x", rx(6.2, 8.6, 3, 0.015),
      desc="stepped parapet SW pier brick, 2.4 m wide, brick top 7.10"),
    P("Pier_SW_Coping", (2.4, 0.10, 0.30), (7.40, 7.15, -5.00), STONE, "cornice", "x", rx(6.2, 8.6, 3, 0.015),
      desc="stone coping on SW pier, top 7.20 m"),
    P("Centre_Parapet_Brick", (4.6, 1.00, 0.24), (2.30, 7.30, -5.00), BRICK, "parapet", "x", rx(0.0, 4.6, 5, 0.015),
      desc="raised centre parapet block, 4.6 m wide, brick top 7.80"),
    P("Centre_Parapet_Coping", (4.6, 0.10, 0.30), (2.30, 7.85, -5.00), STONE, "cornice", "x", rx(0.0, 4.6, 5, 0.015),
      desc="stone coping on centre parapet block, top 7.90 m"),
    P("Right_Step_Brick", (0.9, 0.70, 0.24), (-5.25, 7.15, -5.00), BRICK, "parapet", "x", rx(-5.7, -4.8, 3, 0.015),
      desc="stepped parapet right step brick, 0.9 m wide, brick top 7.50"),
    P("Right_Step_Coping", (0.9, 0.10, 0.30), (-5.25, 7.55, -5.00), STONE, "cornice", "x", rx(-5.7, -4.8, 3, 0.015),
      desc="stone coping on right step, top 7.60 m"),
    P("Pier_SE_Brick", (1.0, 0.50, 0.24), (-8.10, 7.05, -5.00), BRICK, "parapet", "x", rx(-8.6, -7.6, 3, 0.015),
      desc="stepped parapet SE pier brick, 1.0 m wide, brick top 7.30"),
    P("Pier_SE_Coping", (1.0, 0.10, 0.30), (-8.10, 7.35, -5.00), STONE, "cornice", "x", rx(-8.6, -7.6, 3, 0.015),
      desc="stone coping on SE pier, top 7.40 m"),
    # ---- hose tower: brick shaft, open gallery railing, hooped drum, pyramid roof on posts, finial
    P("Tower_Shaft", (2.86, 8.60, 3.0), (TX, 4.30, TZ), BRICK, "tower", "y", ry(0.0, 8.60, 17, 0.02),
      desc="rear-west hose tower brick shaft, stained brick corners, painted louver panels"),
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
    P("Tower_Vent", (0.14, 0.80, 0.80), (8.53, 6.90, TZ), "#6E5E50", "louver", "y",
      [(6.50, 0.0), (7.30, 0.0)], cap=FLAT, desc="louvred vent on tower west face, high"),
    P("Tower_Hatch", (0.14, 1.30, 0.80), (8.53, 2.55, TZ), DOOR, "hatch", "y",
      [(1.90, 0.0), (3.20, 0.0)], cap=FLAT, desc="access hatch on tower west face"),
    P("Tower_Vent_F", (0.80, 0.80, 0.14), (TX, 6.90, 2.53), "#6E5E50", "louver", "y",
      [(6.50, 0.0), (7.30, 0.0)], cap=FLAT, desc="louvred vent on tower front face, high"),

    # ================= DOORS, SIGN, WINDOWS, FIXTURES (stage 2) =================
    P("Bay1_Door", (5.176, 4.25, 0.14), (5.512, 2.125, -4.86), CREAM, "baydoor", "y", ry(0.0, 4.25, 9, 0.02),
      desc="closed cream sectional bay door 1, 5x5 panels, broken glazing row 3, painted 1s, sill at apron"),
    P("Bay2_RollDoor", (5.676, 1.35, 0.14), (-1.290, 3.575, -4.86), CREAM, "rolldoor", "y", ry(2.90, 4.25, 5, 0.018),
      desc="raised cream roll-up bay door 2 slats, lower edge 2.90 m, painted 2"),
    P("Bay2_Wall_A", (0.35, 4.25, 6.70), (1.723, 2.125, -1.55), INTERIOR, "interior", "y", ry(0.0, 4.25, 5, 0.02),
      desc="bay 2 interior side wall, west"),
    P("Bay2_Wall_B", (0.35, 4.25, 6.70), (-4.303, 2.125, -1.55), INTERIOR, "interior", "y", ry(0.0, 4.25, 5, 0.02),
      desc="bay 2 interior side wall, east"),
    P("Bay2_Back", (5.726, 4.25, 0.40), (-1.290, 2.125, 2.00), INTERIOR, "interior", "y", ry(0.0, 4.25, 5, 0.02),
      desc="bay 2 interior back wall, dark dusty brick"),
    P("Bay2_Ceiling", (5.676, 0.30, 7.10), (-1.290, 4.10, -1.35), "#66584C", "interior", "z",
      rz(-4.90, 2.20, 3, 0.02), desc="bay 2 interior ceiling under header"),
    P("Truck_Body", (2.20, 1.80, 2.60), (-1.290, 1.00, -2.10), TRUCK, "truck", "y", ry(0.10, 1.90, 5, 0.03),
      desc="dusty faded-red fire truck silhouette inside bay 2"),
    P("Ped_Door_A", (0.90, 2.20, 0.14), (-6.925, 1.65, -4.86), DOOR, "doorleaf", "y", ry(0.55, 2.75, 5, 0.02),
      desc="pedestrian double door left leaf, 0.9 m, half window, brass handle"),
    P("Ped_Door_B", (0.90, 2.20, 0.14), (-5.975, 1.65, -4.86), DOOR, "doorleaf", "y", ry(0.55, 2.75, 5, 0.02),
      desc="pedestrian double door right leaf, 0.9 m, half window, brass handle"),
    P("Step_Ped_1", (1.95, 0.28, 0.35), (-6.45, 0.14, -5.425), CONC, "concrete", "y",
      [(0.0, 0.0), (0.28, 0.0)], cap=FLAT, desc="lower concrete step at pedestrian door"),
    P("Step_Ped_2", (1.95, 0.27, 0.35), (-6.45, 0.415, -5.075), CONC, "concrete", "y",
      [(0.28, 0.0), (0.55, 0.0)], cap=FLAT, desc="upper concrete step at pedestrian door, top 0.55 m"),
    P("Win_Front_Up", (1.20, 0.95, 0.14), (-6.225, 5.075, -4.91), GLASS, "window", "y", ry(4.60, 5.55, 3, 0.02),
      desc="upper front window above pedestrian door, 1.2 x 0.95 m at 4.60-5.55"),
    P("Lamp_Front", (0.34, 0.22, 0.24), (-6.225, 3.36, -4.97), BRASS, "lamp", "y",
      [(3.25, 0.0), (3.47, 0.0)], cap=FLAT, desc="brass wall lamp over pedestrian door (unlit)"),
    P("Lamp_Front_Arm", (0.09, 0.30, 0.10), (-6.225, 3.60, -4.95), STEEL, "steel", "y",
      [(3.45, 0.0), (3.75, 0.0)], cap=FLAT, desc="wall lamp gooseneck arm"),
    P("Alarm_Box", (0.90, 0.70, 0.14), (-4.85, 1.25, -4.86), RED, "redbox", "y",
      [(0.90, 0.0), (1.60, 0.0)], cap=FLAT, desc="faded red fire alarm call box left of door, 0.9 x 0.7 m at 0.9-1.6"),
    P("Mailbox_Black", (0.34, 0.50, 0.14), (-7.32, 1.26, -4.86), "#3A3C3E", "mailbox", "y",
      [(1.01, 0.0), (1.51, 0.0)], cap=FLAT, desc="black wall mailbox right of pedestrian door"),
    P("Junction_Box", (0.26, 0.22, 0.12), (-4.85, 3.60, -4.94), STEEL, "elecbox", "y",
      [(3.49, 0.0), (3.71, 0.0)], cap=FLAT, desc="small junction box above alarm box, left of door"),
    P("Conduit_F", (0.08, 2.35, 0.08), (-4.85, 2.775, -4.94), STEEL, "steel", "y",
      [(1.60, 0.0), (3.95, 0.0)], cap=FLAT, desc="conduit pipe from alarm box up to junction box"),
    P("Front_Lamp_1", (0.24, 0.20, 0.12), (5.512, 4.65, -4.95), STEEL, "steel", "y",
      [(4.55, 0.0), (4.75, 0.0)], cap=FLAT, desc="bay 1 header wall fixture"),
    P("Front_Lamp_2", (0.24, 0.20, 0.12), (-1.290, 4.65, -4.95), STEEL, "steel", "y",
      [(4.55, 0.0), (4.75, 0.0)], cap=FLAT, desc="bay 2 header wall fixture"),
    P("Sign_Board", (10.10, 0.65, 0.14), (2.30, 5.35, -4.97), CREAM, "sign", "y",
      [(5.025, 0.0), (5.675, 0.0)], cap=FLAT,
      desc="cream sign board 10.1 x 0.65 m centred 6.3 m from left corner, y 5.03-5.68, original art FIRE STATION No. 2"),
    P("Emblem_Board", (3.30, 1.10, 0.16), (2.30, 6.30, -5.06), CREAM, "emblem", "y",
      [(5.75, 0.0), (6.85, 0.0)], cap=FLAT,
      desc="cream emblem plaque 3.3 x 1.1 m above sign, red Maltese cross with round brass medallion"),
    P("Side_Door_E1", (0.14, 2.20, 1.10), (-7.57, 1.30, -3.75), DOOR, "doorside", "y", ry(0.20, 2.40, 5, 0.02),
      desc="east side service door near front, grey-green with window"),
    P("Side_Door_E2", (0.14, 2.20, 1.00), (-7.57, 1.30, 3.75), DOOR, "doorside", "y", ry(0.20, 2.40, 5, 0.02),
      desc="east side door to bunk gear hall near rear"),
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
    P("Win_W3", (0.14, 0.70, 0.70), (7.50, 5.05, 1.85), GLASS, "window", "y", ry(4.70, 5.40, 3, 0.02),
      desc="west side small high window near the tower"),
    P("Rear_Door_W", (0.14, 2.10, 1.00), (7.57, 1.25, 1.95), DOOR, "doorside", "y", ry(0.20, 2.30, 5, 0.02),
      desc="FS-43 rear door on west wall next to tower, 1.0 x 2.1 m"),
    P("Downspout_E1", (0.12, 5.90, 0.12), (-7.56, 3.50, -4.42), STEEL, "steel", "y",
      [(0.55, 0.0), (6.45, 0.0)], cap=FLAT, desc="east downspout near front corner"),
    P("Downspout_E2", (0.12, 5.90, 0.12), (-7.56, 3.50, 4.80), STEEL, "steel", "y",
      [(0.55, 0.0), (6.45, 0.0)], cap=FLAT, desc="east downspout near rear corner"),
    P("Hopper_E1", (0.30, 0.30, 0.30), (-7.65, 6.10, -4.42), STEEL, "steel", "y",
      [(5.95, 0.0), (6.25, 0.0)], cap=FLAT, desc="downspout hopper head, east front downspout"),
    P("Hopper_E2", (0.30, 0.30, 0.30), (-7.65, 6.10, 4.80), STEEL, "steel", "y",
      [(5.95, 0.0), (6.25, 0.0)], cap=FLAT, desc="downspout hopper head, east rear downspout"),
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
    P("Front_Pier_E1", (1.172, 6.55, 0.35), (-4.714, 3.275, -4.725), BRICK, "brick", "y", ry(0.0, 6.55, 13, 0.02),
      desc="front brick pier between bay 2 and pedestrian door"),
    P("Front_Pier_E_Lower", (1.85, 0.55, 0.35), (-6.225, 0.275, -4.725), BRICK, "brick", "y", ry(0.0, 0.55, 3, 0.02),
      desc="front brick threshold wall below pedestrian door, y 0..0.55"),
    P("Front_Pier_E_Upper", (1.85, 3.80, 0.35), (-6.225, 4.65, -4.725), BRICK, "brick", "y", ry(2.75, 6.55, 5, 0.02),
      desc="front brick spandrel above pedestrian door, y 2.75..6.55"),
    P("Front_Pier_E2", (1.45, 6.55, 0.35), (-7.875, 3.275, -4.725), BRICK, "brick", "y", ry(0.0, 6.55, 9, 0.02),
      desc="front wall right corner pier 1.45 m, stained brick"),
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
    P("Step_E1", (0.46, 0.30, 1.30), (-7.87, 0.15, -3.75), CONC, "concrete", "y",
      [(0.0, 0.0), (0.30, 0.0)], cap=FLAT, desc="concrete step at east service door 1"),
    P("Step_E2", (0.46, 0.30, 1.20), (-7.87, 0.15, 3.75), CONC, "concrete", "y",
      [(0.0, 0.0), (0.30, 0.0)], cap=FLAT, desc="concrete step at east side door 2"),
    P("Pad_Gen", (1.10, 0.14, 1.90), (-8.05, 0.07, -1.90), CONC, "concrete", "y",
      [(0.0, 0.0), (0.14, 0.0)], cap=FLAT, desc="concrete pad under generator"),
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

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)
GROUPS = ["Paint"]
NODE_NAME = {"Paint": PREFIX + "_Paint"}
INK_NAME = PREFIX + "_ink"
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]

TILE_PX = {
    "Sign_Board": (512, 64), "Emblem_Board": (144, 48),
    "Roof_Flat": 160, "Foundation": 128, "Tower_Shaft": 160,
    "Wall_E": 160, "Wall_W": 160, "Wall_Back": 160, "Bay1_Door": 160,
    "Bay2_RollDoor": (160, 48), "Tower_Drum": 96, "Generator": 72, "Tank": 72,
    "Truck_Body": 64, "Front_Bay1_Header": 96, "Front_Bay2_Header": 96,
    "Front_Pier_M": (40, 96), "Front_Pier_E1": (40, 96),
    "Front_Pier_E_Upper": (48, 72), "Front_Pier_E2": (48, 96), "Front_Corner_Pier": (40, 96),
    "Front_Pier_E_Lower": (64, 32),
    "Ped_Door_A": (64, 96), "Ped_Door_B": (64, 96), "Side_Door_E1": (64, 96), "Side_Door_E2": (64, 96),
    "Back_Door": (64, 96), "Rear_Door_W": (64, 96), "Tower_Hatch": (48, 64),
    "Win_Front_Up": (72, 56), "Win_E1": 64, "Win_E2": 64, "Win_W1": 64, "Win_W2": 64,
    "Win_W3": 48, "Back_Win_1": 48, "Back_Win_2": 48,
    "Tower_Roof": 96, "Roof_Wing_A": 48, "Roof_Wing_B": 48,
    "Centre_Parapet_Brick": 96, "Pier_SW_Brick": 64, "Right_Step_Brick": 32, "Pier_SE_Brick": 32,
    "Louver_E": (40, 48), "Tower_Vent": (40, 40), "Tower_Vent_F": (40, 40),
}

for _p in PARTS:
    TILE_PX.setdefault(_p[0], 48)
assert set(TILE_PX) == set(PART_BY_NAME), (set(TILE_PX) ^ set(PART_BY_NAME))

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
        "Tower_Vent", "Tower_Hatch", "Tower_Vent_F"],
    2: ["Bay1_Door", "Bay2_RollDoor", "Bay2_Wall_A", "Bay2_Wall_B", "Bay2_Back", "Bay2_Ceiling",
        "Truck_Body", "Ped_Door_A", "Ped_Door_B", "Step_Ped_1", "Step_Ped_2",
        "Win_Front_Up", "Lamp_Front", "Lamp_Front_Arm", "Alarm_Box", "Mailbox_Black",
        "Junction_Box", "Conduit_F", "Front_Lamp_1", "Front_Lamp_2", "Sign_Board", "Emblem_Board",
        "Side_Door_E1", "Side_Door_E2", "Lamp_E", "Lamp_E_Arm", "Lamp_E2", "Lamp_E2_Arm",
        "Win_E1", "Win_E2", "Louver_E", "Electric_Box", "Win_W1", "Win_W2", "Win_W3",
        "Rear_Door_W", "Downspout_E1", "Downspout_E2", "Hopper_E1", "Hopper_E2",
        "Back_Door", "Back_Win_1", "Back_Win_2"],
    3: ["Front_Corner_Pier", "Front_Bay1_Header", "Front_Pier_M", "Front_Bay2_Header",
        "Front_Pier_E1", "Front_Pier_E_Lower", "Front_Pier_E_Upper", "Front_Pier_E2",
        "Lintel_Bay1", "Lintel_Bay2", "Wall_E", "Wall_W", "Wall_Back"],
    4: ["Foundation", "Step_E1", "Step_E2", "Pad_Gen", "Generator",
        "Saddle_1", "Saddle_2", "Tank", "Tank_Cap"],
}
assert sorted(n for g in STAGES.values() for n in g) == sorted(PART_BY_NAME), "stage lists must cover all parts"


def _wh(name):
    s = TILE_PX[name]
    return s if isinstance(s, tuple) else (s, s)


def tile_rects():
    """Shelf-pack the atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-_wh(p[0])[1], -_wh(p[0])[0], p[0]))
    rects = {}
    x = 2
    y = 2
    row_h = 0
    for p in order:
        w, h = _wh(p[0])
        if x + w > ATLAS - 2:
            x = 2
            y += row_h + 4
            row_h = 0
        rects[p[0]] = (x, y, x + w, y + h)
        x += w + 4
        row_h = max(row_h, h)
    if y + row_h > ATLAS:
        raise RuntimeError("atlas overflow: %d" % (y + row_h))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    r = tile_rects()
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "detail", len(DETAIL_PARTS))
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
    for g, names in STAGES.items():
        print("stage", g, len(names), "tris", sum(PART_BY_NAME[n][5] for n in names))
