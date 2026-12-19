"""Shared layout for fire-station (spec models/specs/fire-station.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_fire_station.py (inside Blender).

Old town fire station rebuilt from Drive sheet 001 ROGER - FIRE STATION
(roger-fire-station-ref-sheet.webp, id 1D54sNciS1NDKbHiwgL3c37lF2VNlxebd).
Sheet sizes: 18.4 m front, 16.1 m side, 7.2 m to parapet, 11.6 m to tower
top. Footprint rule (10% of old model 17.19 x 11.14 m and README 16 x 12 m)
wins over the raw sheet plan: model is 17.2 x 11.2 x 11.6 m, massing from
the sheet (flat roof with stepped parapet, 2.5-bay front, rear-west hose
tower with louvred belfry, gallery railing and slate pyramid roof).
76 parts, all hull; building class ink 0.030 m.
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
    # Front faces -Z; seen from the front the viewer's left is spec +X (Blender
    # handedness: to_bl flips z), so the sheet's left-to-right front layout is
    # laid out with +X on the left the way the sheet 01 elevation reads.
    pos = (-pos[0], pos[1], pos[2])
    prm = dict(axis=axis, prof=prof, c=c, cap=cap, rings=rings, style=style)
    if scale is not None:
        prm["scale"] = scale
    vs, fs = gen_prism(prm, pos, size)
    tris = tri_count(vs, fs)
    return (name, "Paint", size, pos, col, tris, "prism", dict(prm, desc=desc))


FLAT = "flat"
PARTS = [
    # ---------------- ROOF + TOWER (stage 1) ----------------
    P("Roof_Flat", (14.8, 0.20, 9.2), (0.0, 6.65, 0.0), SLATE, "roof", "x",
      [(-7.4, 0.0), (7.4, 0.0)], cap="fan", desc="flat roof deck, painted standing seams, dusty slate grey"),
    P("Cornice_F", (15.4, 0.25, 0.20), (0.0, 6.675, -5.00), STONE, "cornice", "x", rx(-7.7, 7.7, 5, 0.02),
      desc="cream stone cornice band, front"),
    P("Cornice_B", (15.4, 0.25, 0.20), (0.0, 6.675, 5.00), STONE, "cornice", "x", rx(-7.7, 7.7, 5, 0.02),
      desc="cream stone cornice band, back"),
    P("Cornice_W", (0.20, 0.25, 9.80), (-7.60, 6.675, 0.0), STONE, "cornice", "z", rz(-4.9, 4.9, 7, 0.02),
      desc="cream stone cornice band, west"),
    P("Cornice_E", (0.20, 0.25, 9.80), (7.60, 6.675, 0.0), STONE, "cornice", "z", rz(-4.9, 4.9,7, 0.02),
      desc="cream stone cornice band, east"),
    P("Parapet_F", (15.4, 0.25, 0.16), (0.0, 6.925, -5.02), BRICK, "parapet", "x", rx(-7.7, 7.7, 3, 0.015),
      desc="low brick parapet rim, front"),
    P("Parapet_B", (15.4, 0.25, 0.16), (0.0, 6.925, 5.02), BRICK, "parapet", "x", rx(-7.7, 7.7, 3, 0.015),
      desc="low brick parapet rim, back"),
    P("Parapet_W", (0.16, 0.25, 10.04), (-7.62, 6.925, 0.0), BRICK, "parapet", "z", rz(-5.02, 5.02, 5, 0.015),
      desc="low brick parapet rim, west"),
    P("Parapet_E", (0.16, 0.25, 10.04), (7.62, 6.925, 0.0), BRICK, "parapet", "z", rz(-5.02, 5.02, 5, 0.015),
      desc="low brick parapet rim, east"),
    P("Raised_Parapet", (6.8, 0.40, 0.20), (0.0, 7.00, -5.00), BRICK, "parapet", "x", rx(-3.4, 3.4, 3, 0.015),
      desc="raised stepped front parapet over sign and emblem"),
    P("Parapet_Cap_C", (7.0, 0.10, 0.28), (0.0, 7.15, -5.00), STONE, "cornice", "x", rx(-3.5, 3.5, 3, 0.015),
      desc="cream stone cap on raised parapet, top at 7.20 m"),
    P("Tower_Shaft", (3.0, 8.60, 3.0), (-7.10, 4.30, 4.10), BRICK, "tower", "y", ry(0.0, 8.60, 17, 0.02),
      desc="rear-west hose tower brick shaft with painted corner quoins and louvred vents"),
    P("Tower_Band", (3.0, 0.30, 3.0), (-7.10, 8.75, 4.10), STONE, "cornice", "y", ry(8.60, 8.90, 3, 0.02),
      desc="cream stone tower string course"),
    P("Tower_Belfry", (2.60, 1.30, 2.60), (-7.10, 9.55, 4.10), "#6E5E50", "louver", "y", ry(8.90, 10.20, 7, 0.02),
      desc="louvred belfry vent stage"),
    P("Tower_Deck", (3.0, 0.18, 3.0), (-7.10, 10.29, 4.10), STEEL, "steel", "y",
      [(10.20, 0.0), (10.38, 0.0)], cap=FLAT, desc="gallery deck plate"),
    P("Tower_Rail_F", (2.80, 0.30, 0.10), (-7.10, 10.53, 2.70), STEEL, "rail", "y",
      [(10.38, 0.0), (10.68, 0.0)], cap=FLAT, desc="gallery rail front"),
    P("Tower_Rail_B", (2.80, 0.30, 0.10), (-7.10, 10.53, 5.50), STEEL, "rail", "y",
      [(10.38, 0.0), (10.68, 0.0)], cap=FLAT, desc="gallery rail back"),
    P("Tower_Rail_W", (0.10, 0.30, 2.80), (-8.50, 10.53, 4.10), STEEL, "rail", "y",
      [(10.38, 0.0), (10.68, 0.0)], cap=FLAT, desc="gallery rail west"),
    P("Tower_Rail_E", (0.10, 0.30, 2.80), (-5.70, 10.53, 4.10), STEEL, "rail", "y",
      [(10.38, 0.0), (10.68, 0.0)], cap=FLAT, desc="gallery rail east"),
    P("Tower_Post_1", (0.14, 0.37, 0.14), (-8.30, 10.565, 2.90), STEEL, "rail", "y",
      [(10.38, 0.0), (10.75, 0.0)], cap=FLAT, desc="roof post on gallery, front-west"),
    P("Tower_Post_2", (0.14, 0.37, 0.14), (-5.90, 10.565, 2.90), STEEL, "rail", "y",
      [(10.38, 0.0), (10.75, 0.0)], cap=FLAT, desc="roof post on gallery, front-east"),
    P("Tower_Post_3", (0.14, 0.37, 0.14), (-8.30, 10.565, 5.30), STEEL, "rail", "y",
      [(10.38, 0.0), (10.75, 0.0)], cap=FLAT, desc="roof post on gallery, back-west"),
    P("Tower_Post_4", (0.14, 0.37, 0.14), (-5.90, 10.565, 5.30), STEEL, "rail", "y",
      [(10.38, 0.0), (10.75, 0.0)], cap=FLAT, desc="roof post on gallery, back-east"),
    P("Tower_Roof", (2.50, 0.85, 2.50), (-7.10, 11.175, 4.10), "#5F666C", "slate", "y",
      [(10.75, 0.0), (11.60, 0.0)], scale=[(1.0, 1.0), (0.08, 0.08)],
      desc="slate pyramid tower roof, apex 11.60 m"),

    # ---------------- DOORS, SIGN, WINDOWS, FIXTURES (stage 2) ----------------
    P("Bay1_Door", (5.50, 4.30, 0.14), (-3.55, 2.70, -4.83), CREAM, "baydoor", "y", ry(0.55, 4.85, 9, 0.022),
      desc="closed cream sectional bay door 1, 4x4 panels, broken glazing row, painted 1s"),
    P("Bay2_RollDoor", (5.50, 1.55, 0.14), (2.95, 4.075, -4.83), CREAM, "rolldoor", "y", ry(3.30, 4.85, 5, 0.018),
      desc="raised cream roll-up bay door 2 slats, painted 2"),
    P("Bay2_Wall_A", (0.35, 4.35, 6.70), (0.375, 2.725, -1.55), INTERIOR, "interior", "y", ry(0.55, 4.90, 5, 0.02),
      desc="bay 2 interior side wall, west"),
    P("Bay2_Wall_B", (0.35, 4.35, 6.70), (5.525, 2.725, -1.55), INTERIOR, "interior", "y", ry(0.55, 4.90, 5, 0.02),
      desc="bay 2 interior side wall, east"),
    P("Bay2_Back", (5.50, 4.35, 0.40), (2.95, 2.725, 2.00), INTERIOR, "interior", "y", ry(0.55, 4.90, 5, 0.02),
      desc="bay 2 interior back wall, dark dusty brick"),
    P("Bay2_Ceiling", (5.50, 0.35, 7.10), (2.95, 5.075, -1.35), "#66584C", "interior", "z",
      rz(-4.90, 2.20, 3, 0.02), desc="bay 2 interior ceiling"),
    P("Truck_Body", (2.20, 1.80, 2.60), (2.05, 1.45, -2.10), TRUCK, "truck", "y", ry(0.55, 2.35, 5, 0.03),
      desc="dusty faded-red fire truck silhouette inside bay 2"),
    P("Pedestrian_Door", (1.10, 2.20, 0.14), (6.60, 1.65, -4.89), DOOR, "doordark", "y", ry(0.55, 2.75, 5, 0.02),
      desc="pale grey-green pedestrian door, half window, brass handle"),
    P("Win_Front_Up", (0.90, 1.20, 0.14), (6.65, 5.65, -4.91), GLASS, "window", "y", ry(5.05, 6.25, 3, 0.02),
      desc="upper front window above pedestrian door, dusty glass, stone sill"),
    P("Lamp_Front", (0.34, 0.22, 0.24), (6.60, 3.53, -4.97), BRASS, "lamp", "y",
      [(3.42, 0.0), (3.64, 0.0)], cap=FLAT, desc="brass wall lamp over pedestrian door (unlit)"),
    P("Lamp_Front_Arm", (0.09, 0.30, 0.10), (6.60, 3.77, -4.95), STEEL, "steel", "y",
      [(3.62, 0.0), (3.92, 0.0)], cap=FLAT, desc="wall lamp gooseneck arm"),
    P("Alarm_Box", (0.34, 0.58, 0.14), (5.87, 2.62, -4.95), RED, "redbox", "y",
      [(2.33, 0.0), (2.91, 0.0)], cap=FLAT, desc="faded red fire alarm call box beside pedestrian door"),
    P("Electric_Box", (0.32, 0.55, 0.12), (7.33, 2.55, -4.95), STEEL, "elecbox", "y",
      [(2.275, 0.0), (2.825, 0.0)], cap=FLAT, desc="grey electrical box right of pedestrian door"),
    P("Front_Lamp_1", (0.24, 0.20, 0.12), (-3.55, 5.05, -4.95), STEEL, "steel", "y",
      [(4.95, 0.0), (5.15, 0.0)], cap=FLAT, desc="bay 1 header wall fixture"),
    P("Front_Lamp_2", (0.24, 0.20, 0.12), (2.95, 5.05, -4.95), STEEL, "steel", "y",
      [(4.95, 0.0), (5.15, 0.0)], cap=FLAT, desc="bay 2 header wall fixture"),
    P("Sign_Board", (8.80, 0.92, 0.14), (-0.30, 5.44, -4.97), CREAM, "sign", "y",
      [(4.98, 0.0), (5.90, 0.0)], cap=FLAT, desc="cream sign board, original art FIRE STATION No. 2"),
    P("Emblem_Board", (3.50, 1.18, 0.16), (-0.30, 6.51, -4.98), CREAM, "emblem", "y",
      [(5.92, 0.0), (7.10, 0.0)], cap=FLAT, desc="cream emblem plaque with round red and brass fire seal"),
    P("Side_Door_E1", (0.14, 2.20, 1.10), (7.57, 1.65, -3.75), DOOR, "doorside", "y", ry(0.55, 2.75, 5, 0.02),
      desc="east side service door near front, grey-green with window"),
    P("Side_Door_E2", (0.14, 2.20, 1.00), (7.57, 1.65, 3.75), DOOR, "doorside", "y", ry(0.55, 2.75, 5, 0.02),
      desc="east side door to bunk gear hall near rear"),
    P("Lamp_E", (0.16, 0.22, 0.34), (7.69, 3.53, -3.75), BRASS, "lamp", "y",
      [(3.42, 0.0), (3.64, 0.0)], cap=FLAT, desc="brass wall lamp over east service door"),
    P("Lamp_E_Arm", (0.30, 0.20, 0.09), (7.66, 3.72, -3.75), STEEL, "steel", "y",
      [(3.62, 0.0), (3.82, 0.0)], cap=FLAT, desc="east wall lamp arm"),
    P("Win_E1", (0.14, 1.60, 0.90), (7.50, 3.05, 0.45), GLASS, "window", "y", ry(2.25, 3.85, 3, 0.02),
      desc="east side tall dusty window above tank, first"),
    P("Win_E2", (0.14, 1.60, 0.90), (7.50, 3.05, 2.05), GLASS, "window", "y", ry(2.25, 3.85, 3, 0.02),
      desc="east side tall dusty window above tank, second"),
    P("Win_W1", (0.14, 1.70, 0.90), (-7.50, 2.65, -1.45), GLASS, "window", "y", ry(1.80, 3.50, 3, 0.02),
      desc="west side tall window, first"),
    P("Win_W2", (0.14, 1.70, 0.90), (-7.50, 2.65, 0.35), GLASS, "window", "y", ry(1.80, 3.50, 3, 0.02),
      desc="west side tall window, second"),
    P("Win_W3", (0.14, 0.70, 0.70), (-7.50, 5.05, -2.90), GLASS, "window", "y", ry(4.70, 5.40, 3, 0.02),
      desc="west side small high window near front"),
    P("Downspout_E1", (0.12, 5.90, 0.12), (7.56, 3.50, -4.80), STEEL, "steel", "y",
      [(0.55, 0.0), (6.45, 0.0)], cap=FLAT, desc="east downspout near front corner"),
    P("Downspout_E2", (0.12, 5.90, 0.12), (7.56, 3.50, 4.80), STEEL, "steel", "y",
      [(0.55, 0.0), (6.45, 0.0)], cap=FLAT, desc="east downspout near rear corner"),
    P("Downspout_W1", (0.12, 5.90, 0.12), (-7.56, 3.50, -4.80), STEEL, "steel", "y",
      [(0.55, 0.0), (6.45, 0.0)], cap=FLAT, desc="west downspout near front corner"),

    # ---------------- WALLS AND QUOINS (stage 3) ----------------
    P("Front_Pier_W", (1.20, 6.00, 0.35), (-6.90, 3.55, -4.725), BRICK, "brick", "y", ry(0.55, 6.55, 13, 0.02),
      desc="front wall west corner pier, weathered red brick"),
    P("Front_Bay1_Header", (5.50, 1.70, 0.35), (-3.55, 5.70, -4.725), BRICK, "brick", "y", ry(4.85, 6.55, 5, 0.02),
      desc="front brick spandrel over bay 1"),
    P("Front_Pier_M", (1.00, 6.00, 0.35), (-0.30, 3.55, -4.725), BRICK, "brick", "y", ry(0.55, 6.55, 13, 0.02),
      desc="front brick pier between bays 1 and 2"),
    P("Front_Bay2_Header", (5.50, 1.70, 0.35), (2.95, 5.70, -4.725), BRICK, "brick", "y", ry(4.85, 6.55, 5, 0.02),
      desc="front brick spandrel over bay 2"),
    P("Front_Pier_E1", (0.35, 6.00, 0.35), (5.875, 3.55, -4.725), BRICK, "brick", "y", ry(0.55, 6.55, 13, 0.02),
      desc="front brick pier left of pedestrian door"),
    P("Front_Pier_E_Upper", (1.10, 3.80, 0.35), (6.60, 4.65, -4.725), BRICK, "brick", "y", ry(2.75, 6.55, 5, 0.02),
      desc="front brick spandrel above pedestrian door"),
    P("Front_Pier_E2", (0.35, 6.00, 0.35), (7.325, 3.55, -4.725), BRICK, "brick", "y", ry(0.55, 6.55, 13, 0.02),
      desc="front brick pier right of pedestrian door"),
    P("Wall_E", (0.35, 6.00, 9.80), (7.325, 3.55, 0.0), BRICK, "brick", "y", ry(0.55, 6.55, 15, 0.02),
      desc="east side brick wall, 9.8 m deep, weathered base and weeds painted"),
    P("Wall_W", (0.35, 6.00, 9.80), (-7.325, 3.55, 0.0), BRICK, "brick", "y", ry(0.55, 6.55, 15, 0.02),
      desc="west side brick wall, 9.8 m deep, weathered base and weeds painted"),
    P("Wall_Back", (14.30, 6.00, 0.35), (0.0, 3.55, 4.725), BRICK, "brick", "y", ry(0.55, 6.55, 13, 0.02),
      desc="rear brick wall, plain weathered brick (no rear elevation on sheet)"),
    P("Quoin_FW", (0.44, 6.00, 0.16), (-7.28, 3.55, -4.98), "#D9C9A6", "quoin", "y", ry(0.55, 6.55, 5, 0.02),
      desc="cream stone corner quoin strip, front-west"),
    P("Quoin_FE", (0.44, 6.00, 0.16), (7.28, 3.55, -4.98), "#D9C9A6", "quoin", "y", ry(0.55, 6.55, 5, 0.02),
      desc="cream stone corner quoin strip, front-east"),
    P("Quoin_WF", (0.16, 6.00, 0.44), (-7.58, 3.55, -4.68), "#D9C9A6", "quoin", "y", ry(0.55, 6.55, 5, 0.02),
      desc="cream stone corner quoin strip wrapping west side"),
    P("Quoin_EF", (0.16, 6.00, 0.44), (7.58, 3.55, -4.68), "#D9C9A6", "quoin", "y", ry(0.55, 6.55, 5, 0.02),
      desc="cream stone corner quoin strip wrapping east side"),

    # ---------------- GROUND, PLINTH, STEPS, TANK, GENERATOR (stage 4) ----------------
    P("Foundation", (15.50, 0.55, 10.75), (0.0, 0.275, -0.225), CONC, "concrete", "y", ry(0.0, 0.55, 15, 0.03),
      desc="concrete plinth and front threshold slab, stained with weeds in cracks"),
    P("Step_E1", (0.46, 0.30, 1.30), (7.87, 0.15, -3.75), CONC, "concrete", "y",
      [(0.0, 0.0), (0.30, 0.0)], cap=FLAT, desc="concrete step at east service door 1"),
    P("Step_E2", (0.46, 0.30, 1.20), (7.87, 0.15, 3.75), CONC, "concrete", "y",
      [(0.0, 0.0), (0.30, 0.0)], cap=FLAT, desc="concrete step at east side door 2"),
    P("Pad_Gen", (1.10, 0.14, 1.90), (8.05, 0.07, -1.90), CONC, "concrete", "y",
      [(0.0, 0.0), (0.14, 0.0)], cap=FLAT, desc="concrete pad under generator"),
    P("Generator", (1.05, 1.36, 1.70), (8.075, 0.82, -1.90), STEEL, "generator", "y", ry(0.14, 1.50, 5, 0.03),
      desc="grey diesel generator box on pad, vents, gauge and panel lines painted"),
    P("Saddle_1", (0.85, 0.60, 0.30), (8.00, 0.30, -0.30), STEEL, "steel", "y",
      [(0.0, 0.0), (0.60, 0.0)], cap=FLAT, desc="fuel tank saddle, front"),
    P("Saddle_2", (0.85, 0.60, 0.30), (8.00, 0.30, 1.60), STEEL, "steel", "y",
      [(0.0, 0.0), (0.60, 0.0)], cap=FLAT, desc="fuel tank saddle, rear"),
    P("Tank", (1.10, 1.05, 2.60), (8.05, 1.125, 0.65), "#8E8B82", "tank", "z",
      [(-0.65, 0.0), (1.95, 0.0)], prof="oct", c=0.30, desc="horizontal diesel fuel tank on saddles, capped, surface rust"),
    P("Tank_Cap", (0.32, 0.18, 0.32), (8.05, 1.72, 0.25), STEEL, "steel", "y",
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
    "Sign_Board": (512, 96), "Emblem_Board": 96,
    "Roof_Flat": 160, "Foundation": 160, "Tower_Shaft": 160,
    "Wall_E": 192, "Wall_W": 192, "Wall_Back": 192, "Bay1_Door": 192,
    "Bay2_RollDoor": (160, 56), "Tower_Belfry": 96, "Generator": 96, "Tank": 96,
    "Truck_Body": 96, "Front_Bay1_Header": 96, "Front_Bay2_Header": 96,
    "Quoin_FW": (48, 112), "Quoin_FE": (48, 112), "Quoin_WF": (48, 112), "Quoin_EF": (48, 112),
    "Front_Pier_W": (48, 112), "Front_Pier_M": (48, 112), "Front_Pier_E1": (48, 112),
    "Front_Pier_E_Upper": (48, 88), "Front_Pier_E2": (48, 112),
    "Pedestrian_Door": (80, 112), "Side_Door_E1": (80, 112), "Side_Door_E2": (80, 112),
    "Win_Front_Up": 80, "Win_E1": 80, "Win_E2": 80, "Win_W1": 80, "Win_W2": 80, "Win_W3": 80,
}

for _p in PARTS:
    TILE_PX.setdefault(_p[0], 64)
assert set(TILE_PX) == set(PART_BY_NAME), (set(TILE_PX) ^ set(PART_BY_NAME))

STAGES = {
    1: ["Roof_Flat", "Cornice_F", "Cornice_B", "Cornice_W", "Cornice_E",
        "Parapet_F", "Parapet_B", "Parapet_W", "Parapet_E", "Raised_Parapet", "Parapet_Cap_C",
        "Tower_Shaft", "Tower_Band", "Tower_Belfry", "Tower_Deck",
        "Tower_Rail_F", "Tower_Rail_B", "Tower_Rail_W", "Tower_Rail_E",
        "Tower_Post_1", "Tower_Post_2", "Tower_Post_3", "Tower_Post_4", "Tower_Roof"],
    2: ["Bay1_Door", "Bay2_RollDoor", "Bay2_Wall_A", "Bay2_Wall_B", "Bay2_Back", "Bay2_Ceiling",
        "Truck_Body", "Pedestrian_Door", "Win_Front_Up", "Lamp_Front", "Lamp_Front_Arm",
        "Alarm_Box", "Electric_Box", "Front_Lamp_1", "Front_Lamp_2", "Sign_Board", "Emblem_Board",
        "Side_Door_E1", "Side_Door_E2", "Lamp_E", "Lamp_E_Arm", "Win_E1", "Win_E2",
        "Win_W1", "Win_W2", "Win_W3", "Downspout_E1", "Downspout_E2", "Downspout_W1"],
    3: ["Front_Pier_W", "Front_Bay1_Header", "Front_Pier_M", "Front_Bay2_Header",
        "Front_Pier_E1", "Front_Pier_E_Upper", "Front_Pier_E2",
        "Wall_E", "Wall_W", "Wall_Back", "Quoin_FW", "Quoin_FE", "Quoin_WF", "Quoin_EF"],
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
