"""Shared layout for redrock-fuel (spec models/specs/redrock-fuel.md).

Spec coordinates: x, y up, front = -Z. +X is sheet-left = the viewer's LEFT
when facing the front from the street (west); east = -X. Blender coords =
(x, -z, y). Used by
paint_atlas.py (system Python) and build_redrock_fuel.py (inside Blender).

Rebuild of the Redrock Fuel roadside gas station from Drive master sheet
`roger-fuel-station-redrock-ref-sheet.webp` (id 1EwgqRch0mRpKuC1lzgG75i2TrfsGqJsJ,
1408 x 1760, 808,128 B). Sheet dimensions: site 24.0 x 18.0 m; canopy
18.0 x 9.0 m, top 5.2 m (fascia 0.4 m, LED underlight, ribbed steel deck,
red rock mountain emblem on the front roof edge); store 12.0 x 7.0 m, back
wall 3.1 m, front 4.6 m (mono-pitch charcoal metal roof), cream stucco on a
red rock stone plinth 0.90 m, glazed double door + 2 shop windows + blank
sign band + wall lantern on the front, 1 sash window + lantern + vent on the
east side, matching window + vent on the west side, plain back; 6 steel
canopy columns (4 front, 2 rear); 2 pump islands (0.90 x 0.22 x 3.20 m) with
4 pumps (0.64 x 2.00 x 0.52 m body+head, blank dial, no digits); 4 faded red
bollards; blank price sign 1.80 m wide x 7.80 m tall (3 blank panels, red
rock emblem, no lettering); green dumpster on the east side; concrete apron
slab 24.0 x 0.20 x 16.0 m with expansion joints.

Model bounds: x -12..12, y 0..7.80, z -8..8 (24.0 x 16.0 x 7.80 m): the sheet
site depth 18.0 m includes the 2 m highway shoulder outside the pad; G11
footprint window wins (placement [24, 16], old model 24 x 16).

Canopy z -8.0..+1.0 (9.0 deep), store z +1.0..+8.0 (7.0 deep).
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
PREFIX = "RedrockFuel"
ROOT_NAME = "redrock-fuel"
MAT_NAME = "mat_redrock-fuel"
ATLAS_IMG = "TX_RedrockFuel_paint"

# palette from Drive sheet swatches (09/10): cream stucco #E8DCC3, red rock
# stone #A65A3E, charcoal metal roof #4A4E4A, canopy paint #F0E6D0 / rust
# trim #B85C38, pump concrete #C9C2B4, weathered metal #8A6A52, rust #B85C38,
# sage #7A8B6F, charcoal #3E4240, faded red #A6533A
CREAM = "#E8DCC3"
STONE = "#A65A3E"
ROOF = "#4A4E4A"
RUST = "#B85C38"
RED = "#A6533A"
CONC = "#C9C2B4"
STEEL = "#8C9399"
SAGE = "#7A8B6F"
CHAR = "#3E4240"
GLASS = "#3E4A50"

# ---- vertical frame (metres above ground y 0) ----
APRON_T = 0.20
G0 = APRON_T                 # top of the apron = ground line for everything
CAN_TOP = 5.20               # sheet 5.2 m canopy top
FASCIA_Y0 = 4.80             # fascia band 0.40 m tall (sheet detail 06)
SOFFIT_Y1 = FASCIA_Y0
STORE_FRONT_TOP = 4.62       # sheet 4.6 m store front roof top
STORE_BACK_TOP = 3.12        # sheet 3.1 m store back roof top
PLINTH_H = 0.90              # red rock stone plinth y 0.20..1.10
PLINTH_TOP = G0 + PLINTH_H
EMBLEM_TOP = 5.70            # red rock emblem on the canopy front roof edge
SIGN_TOP = 7.80              # sheet price sign 7.8 m tall

# ---- plan (metres; front = -Z) ----
CAN_X = 9.00                 # canopy x -9..+9 (18.0 wide, sheet plan)
CAN_Z0, CAN_Z1 = -8.00, 1.00  # canopy z -8..+1 (9.0 deep, sheet plan)
STORE_X = 6.00               # store x -6..+6 (12.0 wide, sheet plan)
STORE_Z0, STORE_Z1 = 1.00, 8.00  # store z +1..+8 (7.0 deep, sheet plan)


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
    # ================= STAGE 1: ROOF =================
    # canopy roof deck: charcoal ribbed steel, top = model canopy top 5.20
    P("Canopy_Roof", (17.80, 0.08, 8.80), (0.0, 5.16, -3.50), ROOF, "roof", "x",
      rx(-8.90, 8.90, 21, 0.030), cap="flat",
      desc="charcoal ribbed steel canopy roof deck 17.80 x 0.08 x 8.80, top y 5.20, x -8.9..8.9, z -7.9..+0.9 (inside the 18 x 9 canopy, 0.1 m inset); 10 transverse pressed ribs"),
    P("Canopy_Fascia", (18.00, 0.36, 9.00), (0.0, 4.98, -3.50), CREAM, "fascia", "y",
      ry(4.80, 5.16, 31, 0.030), cap="flat",
      desc="canopy perimeter fascia 18.0 x 0.36 x 9.0, y 4.80..5.16 (0.4 m band with the roof), z -8.0..+1.0; cream field with rust-red top and bottom trim stripes painted, no lettering"),
    P("Canopy", (17.60, 0.08, 8.60), (0.0, 4.76, -3.50), STEEL, "steel", "y",
      ry(4.72, 4.80, 9, 0.020), cap="flat",
      desc="canopy soffit deck (steel) 17.60 x 0.08 x 8.60, y 4.72..4.80, z -7.8..+0.8; underside at 4.72 m"),
    P("Canopy_Light_0", (0.50, 0.08, 0.30), (-5.50, 4.68, -5.50), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], cap="flat",
      desc="soffit LED underlight (warm), 0.50 x 0.08 x 0.30, y 4.64..4.72, at x -5.5 z -5.5"),
    P("Canopy_Light_1", (0.50, 0.08, 0.30), (0.00, 4.68, -5.50), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], cap="flat",
      desc="soffit LED underlight (warm) at x 0 z -5.5"),
    P("Canopy_Light_2", (0.50, 0.08, 0.30), (5.50, 4.68, -5.50), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], cap="flat",
      desc="soffit LED underlight (warm) at x +5.5 z -5.5"),
    P("Canopy_Light_3", (0.50, 0.08, 0.30), (-5.50, 4.68, -1.50), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], cap="flat",
      desc="soffit LED underlight (warm) at x -5.5 z -1.5"),
    P("Canopy_Light_4", (0.50, 0.08, 0.30), (0.00, 4.68, -1.50), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], cap="flat",
      desc="soffit LED underlight (warm) at x 0 z -1.5"),
    P("Canopy_Light_5", (0.50, 0.08, 0.30), (5.50, 4.68, -1.50), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], cap="flat",
      desc="soffit LED underlight (warm) at x +5.5 z -1.5"),
    E("Canopy_Emblem",
      [(-1.60, 5.20), (1.60, 5.20), (0.90, 5.55), (0.00, 5.70), (-0.90, 5.55)],
      "z", -7.90, -7.60, RUST, "emblem", seg=6,
      desc="red rock mountain emblem (3 peaks) on the canopy front roof edge, x -1.60..+1.60, y 5.20..5.70 (top 5.70), z -7.90..-7.60; rust red, no lettering"),
    E("Store_Roof",
      [(1.00, 4.4184), (1.00, 4.5584), (8.00, 3.12), (8.00, 2.98)],
      "x", -6.40, 6.40, ROOF, "roof", seg=28,
      desc="charcoal metal mono-pitch store roof main slab 12.80 x 1.64 x 7.00, top from y 4.5584 at z 1.00 down to y 3.12 at z 8.00 (back bound), underside 4.4184 -> 2.98, x -6.4..6.4 (0.40 m side overhang)"),
    E("Store_Roof_Eave",
      [(0.70, 4.48), (0.70, 4.62), (1.00, 4.5584), (1.00, 4.4184)],
      "x", -6.40, 6.40, ROOF, "roof", seg=4,
      desc="charcoal metal roof front eave strip 12.80 x 0.14 x 0.30, z 0.70..1.00 (0.30 m overhang past the front wall face), top y 4.62 at z 0.70 (store front roof line) down to 4.5584 at z 1.00"),
    P("Store_Roof_Vent", (0.22, 0.45, 0.22), (3.30, 4.475, 2.30), STEEL, "steel", "y",
      ry(4.25, 4.70, 5, 0.015),
      desc="store roof vent pipe 0.22 x 0.45 x 0.22 at x 3.30, z 2.30, y 4.25..4.70 (through the mono-pitch roof, top 4.70)"),

    # ================= STAGE 2: DOORS, WINDOWS, STOREFRONT =================
    P("Store_Door_Threshold", (2.00, 0.20, 0.45), (0.0, 0.30, 0.66), CONC, "step", "y",
      ry(0.20, 0.40, 5, 0.015), cap="flat",
      desc="concrete door threshold step 2.00 x 0.20 x 0.45 at the storefront, x -1.00..+1.00, y 0.20..0.40, z 0.435..0.885, ties to the plinth face z 0.88"),
    P("Store_Door", (1.80, 2.20, 0.14), (0.0, 2.20, 0.95), CHAR, "doorfront", "y",
      ry(1.10, 3.30, 13, 0.020),
      desc="glazed double store door 1.80 x 2.20 x 0.14, x -0.90..+0.90, y 1.10..3.30, z 0.88..1.02; dark steel frame, 2 leaves x 2 glass panes, lower kick panel, push bars, dim warm interior"),
    P("Store_Door_Head", (2.10, 0.16, 0.16), (0.0, 3.38, 0.94), RUST, "trim", "x",
      rx(-1.05, 1.05, 7, 0.015), cap="flat",
      desc="door head / transom bar 2.10 x 0.16 x 0.16, x -1.05..+1.05, y 3.30..3.46, z 0.86..1.02; rust-red trim"),
    P("Store_Window_L", (2.40, 1.90, 0.12), (-2.70, 2.25, 0.94), GLASS, "shopwin", "y",
      ry(1.30, 3.20, 11, 0.020),
      desc="left shop display window 2.40 x 1.90 x 0.12, x -3.90..-1.50, y 1.30..3.20, z 0.88..1.00; dark frame, 3 mullions, dim warm interior shelf rows (bottles/snacks, no lettering)"),
    P("Store_Window_R", (2.40, 1.90, 0.12), (2.70, 2.25, 0.94), GLASS, "shopwin", "y",
      ry(1.30, 3.20, 11, 0.020),
      desc="right shop display window 2.40 x 1.90 x 0.12, x +1.50..+3.90, y 1.30..3.20, z 0.88..1.00; dark frame, 3 mullions, dim warm interior shelf rows"),
    P("Store_Sill_L", (2.56, 0.12, 0.20), (-2.70, 1.24, 0.96), CONC, "conc", "x",
      rx(-3.98, -1.42, 9, 0.015), cap="flat",
      desc="concrete sill under the left shop window 2.56 x 0.12 x 0.20, y 1.18..1.30, z 0.86..1.06"),
    P("Store_Sill_R", (2.56, 0.12, 0.20), (2.70, 1.24, 0.96), CONC, "conc", "x",
      rx(1.42, 3.98, 9, 0.015), cap="flat",
      desc="concrete sill under the right shop window 2.56 x 0.12 x 0.20, y 1.18..1.30, z 0.86..1.06"),
    P("Store_Sign_Band", (4.80, 0.42, 0.10), (0.0, 3.67, 0.95), CHAR, "signblank", "x",
      rx(-2.40, 2.40, 13, 0.020), cap="flat",
      desc="blank storefront sign board 4.80 x 0.42 x 0.10, x -2.40..+2.40, y 3.46..3.88, z 0.90..1.00; charcoal board with cream border and rust stripes, NO lettering (G10)"),
    P("Store_Lamp_F", (0.24, 0.34, 0.20), (1.28, 3.24, 0.80), CREAM, "lampglass", "y",
      ry(3.07, 3.41, 5, 0.020),
      desc="front wall lantern beside the door 0.24 x 0.34 x 0.20, x 1.16..1.40, y 3.07..3.41, z 0.70..0.90; dark cage, warm amber glass"),
    P("Store_Lamp_F_Arm", (0.08, 0.08, 0.24), (1.28, 3.42, 0.90), CHAR, "dark", "z",
      [(0.78, 0.0), (1.02, 0.0)], cap="flat",
      desc="front lantern bracket arm 0.08 x 0.08 x 0.24, x 1.24..1.32, y 3.38..3.46, z 0.78..1.02, ties to the body face z 1.00"),
    P("Store_Window_E", (0.12, 1.40, 1.20), (-6.06, 2.40, 3.00), GLASS, "sashwin", "y",
      ry(1.70, 3.10, 9, 0.020),
      desc="east side sash window 0.12 x 1.40 x 1.20, x -6.12..-6.00, y 1.70..3.10, z 2.40..3.60; dark frame, 2x2 panes (side elevation sheet panel 02, east = -X)"),
    P("Store_Sill_E", (0.20, 0.12, 1.36), (-6.04, 1.64, 3.00), CONC, "conc", "z",
      rz(2.32, 3.68, 9, 0.015), cap="flat",
      desc="concrete sill under the east sash window 0.20 x 0.12 x 1.36, x -6.14..-5.94, y 1.58..1.70, z 2.32..3.68"),
    P("Store_Window_W", (0.12, 1.40, 1.20), (6.06, 2.40, 3.00), GLASS, "sashwin", "y",
      ry(1.70, 3.10, 9, 0.020),
      desc="west side sash window 0.12 x 1.40 x 1.20, x 6.00..6.12, y 1.70..3.10, z 2.40..3.60 (mirrors the east sash window, +X = west)"),
    P("Store_Sill_W", (0.20, 0.12, 1.36), (6.04, 1.64, 3.00), CONC, "conc", "z",
      rz(2.32, 3.68, 9, 0.015), cap="flat",
      desc="concrete sill under the west sash window 0.20 x 0.12 x 1.36, x 5.94..6.14, y 1.58..1.70, z 2.32..3.68"),
    P("Store_Lamp_E", (0.20, 0.34, 0.24), (-6.32, 2.80, 2.80), CREAM, "lampglass", "y",
      ry(2.63, 2.97, 5, 0.020),
      desc="east wall lantern 0.20 x 0.34 x 0.24, x -6.42..-6.22, y 2.63..2.97, z 2.68..2.92 (side elevation sheet panel 02, beside the sash window)"),
    P("Store_Lamp_E_Arm", (0.24, 0.08, 0.08), (-6.12, 2.90, 2.80), CHAR, "dark", "x",
      rx(-6.24, -6.00, 3, 0.0), cap="flat",
      desc="east lantern bracket arm 0.24 x 0.08 x 0.08, x -6.24..-6.00, y 2.86..2.94, z 2.76..2.84, ties to the east wall face x -6.00"),
    P("Store_Lamp_W", (0.20, 0.34, 0.24), (6.32, 2.80, 2.80), CREAM, "lampglass", "y",
      ry(2.63, 2.97, 5, 0.020),
      desc="west wall lantern 0.20 x 0.34 x 0.24, x 6.22..6.42, y 2.63..2.97, z 2.68..2.92 (mirrors the east lantern)"),
    P("Store_Lamp_W_Arm", (0.24, 0.08, 0.08), (6.12, 2.90, 2.80), CHAR, "dark", "x",
      rx(6.00, 6.24, 3, 0.0), cap="flat",
      desc="west lantern bracket arm 0.24 x 0.08 x 0.08, x 6.00..6.24, y 2.86..2.94, z 2.76..2.84, ties to the west wall face x 6.00"),
    P("Store_Vent_E", (0.14, 0.42, 0.56), (-6.07, 2.30, 5.20), STEEL, "vent", "y",
      ry(2.09, 2.51, 7, 0.020),
      desc="east wall vent / AC box 0.14 x 0.42 x 0.56, x -6.14..-6.00, y 2.09..2.51, z 4.92..5.48"),
    P("Store_Vent_W", (0.14, 0.42, 0.56), (6.07, 2.30, 5.20), STEEL, "vent", "y",
      ry(2.09, 2.51, 7, 0.020),
      desc="west wall vent / AC box 0.14 x 0.42 x 0.56, x 6.00..6.14, y 2.09..2.51, z 4.92..5.48"),

    # ================= STAGE 3: WALLS, STORE, COLUMNS, PUMPS, PYLON, DUMPSTER =================
    E("Store_Body", [(1.00, 1.10), (1.00, 4.48), (8.00, 2.98), (8.00, 1.10)],
      "x", -6.00, 6.00, CREAM, "stucco", seg=28,
      desc="cream stucco store body 12.00 x 3.38 x 7.00 on the plinth: x -6..+6, z +1.0..+8.0, base y 1.10, front wall top 4.48 sloping to the back wall top 2.98 (under the roof slab)"),
    P("Store_Plinth", (12.24, 0.90, 7.12), (0.0, 0.65, 4.44), STONE, "stone", "x",
      rx(-6.12, 6.12, 29, 0.020), cap="flat",
      desc="red rock stone plinth 12.24 x 0.90 x 7.12 around the store base, x -6.12..+6.12, y 0.20..1.10, z 0.88..8.00 (0.12 m proud on front and sides, flush at the back)"),
    P("Column_00", (0.30, 4.60, 0.30), (-8.20, 2.50, -7.40), STEEL, "steel", "y",
      ry(G0, 4.80, 3, 0.0), prof="oct", c=0.09,
      desc="canopy steel column 0.30 dia x 4.60, x -8.20, z -7.40 (front-left), y 0.20..4.80, with faded red base band painted"),
    P("Column_01", (0.30, 4.60, 0.30), (-8.20, 2.50, 0.50), STEEL, "steel", "y",
      ry(G0, 4.80, 3, 0.0), prof="oct", c=0.09,
      desc="canopy steel column 0.30 dia x 4.60, x -8.20, z +0.50 (rear-left, 0.5 m in front of the store wall, outside the store width)"),
    P("Column_10", (0.30, 4.60, 0.30), (-2.70, 2.50, -7.40), STEEL, "steel", "y",
      ry(G0, 4.80, 3, 0.0), prof="oct", c=0.09,
      desc="canopy steel column 0.30 dia x 4.60, x -2.70, z -7.40 (front row)"),
    P("Column_11", (0.30, 4.60, 0.30), (2.70, 2.50, -7.40), STEEL, "steel", "y",
      ry(G0, 4.80, 3, 0.0), prof="oct", c=0.09,
      desc="canopy steel column 0.30 dia x 4.60, x +2.70, z -7.40 (front row)"),
    P("Column_20", (0.30, 4.60, 0.30), (8.20, 2.50, -7.40), STEEL, "steel", "y",
      ry(G0, 4.80, 3, 0.0), prof="oct", c=0.09,
      desc="canopy steel column 0.30 dia x 4.60, x +8.20, z -7.40 (front-right)"),
    P("Column_21", (0.30, 4.60, 0.30), (8.20, 2.50, 0.50), STEEL, "steel", "y",
      ry(G0, 4.80, 3, 0.0), prof="oct", c=0.09,
      desc="canopy steel column 0.30 dia x 4.60, x +8.20, z +0.50 (rear-right, outside the store width)"),
    P("Island_0", (0.90, 0.22, 3.20), (-4.20, 0.31, -1.00), CONC, "island", "z",
      rz(-2.60, 0.60, 5, 0.020), cap="flat",
      desc="concrete pump island 0.90 x 0.22 x 3.20 at x -4.20, y 0.20..0.42, z -2.60..+0.60, faded hazard end bands painted"),
    P("Island_1", (0.90, 0.22, 3.20), (4.20, 0.31, -1.00), CONC, "island", "z",
      rz(-2.60, 0.60, 5, 0.020), cap="flat",
      desc="concrete pump island 0.90 x 0.22 x 3.20 at x +4.20, y 0.20..0.42, z -2.60..+0.60"),
    P("Pump_00", (0.64, 2.00, 0.52), (-4.20, 1.42, -1.85), CREAM, "pump", "y",
      [(0.42, 0.0), (0.46, 0.0), (0.58, 0.02), (0.66, 0.0),
       (1.40, 0.0), (1.44, 0.02), (2.02, 0.0), (2.42, 0.0)],
      desc="fuel pump 0.64 x 2.00 x 0.52 at x -4.20, z -1.85 (island 0 front), y 0.42..2.42: cream body, charcoal base, rust band, blank dark dial (no digits), charcoal head with red rock emblem"),
    P("Pump_01", (0.64, 2.00, 0.52), (-4.20, 1.42, -0.15), CREAM, "pump", "y",
      [(0.42, 0.0), (0.46, 0.0), (0.58, 0.02), (0.66, 0.0),
       (1.40, 0.0), (1.44, 0.02), (2.02, 0.0), (2.42, 0.0)],
      desc="fuel pump 0.64 x 2.00 x 0.52 at x -4.20, z -0.15 (island 0 rear), y 0.42..2.42"),
    P("Pump_10", (0.64, 2.00, 0.52), (4.20, 1.42, -1.85), CREAM, "pump", "y",
      [(0.42, 0.0), (0.46, 0.0), (0.58, 0.02), (0.66, 0.0),
       (1.40, 0.0), (1.44, 0.02), (2.02, 0.0), (2.42, 0.0)],
      desc="fuel pump 0.64 x 2.00 x 0.52 at x +4.20, z -1.85 (island 1 front), y 0.42..2.42"),
    P("Pump_11", (0.64, 2.00, 0.52), (4.20, 1.42, -0.15), CREAM, "pump", "y",
      [(0.42, 0.0), (0.46, 0.0), (0.58, 0.02), (0.66, 0.0),
       (1.40, 0.0), (1.44, 0.02), (2.02, 0.0), (2.42, 0.0)],
      desc="fuel pump 0.64 x 2.00 x 0.52 at x +4.20, z -0.15 (island 1 rear), y 0.42..2.42"),
    P("Bollard_0", (0.16, 0.90, 0.16), (-4.20, 0.65, -2.95), RED, "bollard", "y",
      ry(G0, 1.10, 3, 0.0), prof="oct", c=0.05,
      desc="faded red steel bollard 0.16 dia x 0.90 at x -4.20, z -2.95, y 0.20..1.10 (front of island 0)"),
    P("Bollard_1", (0.16, 0.90, 0.16), (4.20, 0.65, -2.95), RED, "bollard", "y",
      ry(G0, 1.10, 3, 0.0), prof="oct", c=0.05,
      desc="faded red steel bollard 0.16 dia x 0.90 at x +4.20, z -2.95, y 0.20..1.10 (front of island 1)"),
    P("Bollard_2", (0.16, 0.90, 0.16), (-4.20, 0.65, 0.78), RED, "bollard", "y",
      ry(G0, 1.10, 3, 0.0), prof="oct", c=0.05,
      desc="faded red steel bollard 0.16 dia x 0.90 at x -4.20, z +0.78, y 0.20..1.10 (rear of island 0)"),
    P("Bollard_3", (0.16, 0.90, 0.16), (4.20, 0.65, 0.78), RED, "bollard", "y",
      ry(G0, 1.10, 3, 0.0), prof="oct", c=0.05,
      desc="faded red steel bollard 0.16 dia x 0.90 at x +4.20, z +0.78, y 0.20..1.10 (rear of island 1)"),
    P("Pylon_Pole", (0.16, 7.60, 0.16), (11.82, 4.00, -6.60), STEEL, "steel", "y",
      ry(G0, 7.80, 9, 0.015),
      desc="price sign pole 0.16 x 0.16 x 7.60 at x +11.82, z -6.60, y 0.20..7.80 (west end of the sign panels, front-left of the lot as seen from the street, sheet panel 01/05)"),
    P("Pylon_Sign", (1.80, 2.20, 0.22), (10.84, 6.70, -6.59), CREAM, "signpanel", "y",
      ry(5.60, 7.80, 9, 0.020), cap="flat",
      desc="price sign top panel 1.80 x 2.20 x 0.22, x 9.94..11.74, y 5.60..7.80 (top = model top 7.80), z -6.70..-6.48; cream panel with red rock mountain emblem and rust border, NO lettering (G10)"),
    P("Pylon_Sign_Mid", (1.80, 1.50, 0.18), (10.84, 4.65, -6.60), CHAR, "signpricemid", "x",
      rx(9.94, 11.74, 9, 0.015), cap="flat",
      desc="price sign middle board 1.80 x 1.50 x 0.18, x 9.94..11.74, y 3.90..5.40, z -6.69..-6.51; charcoal board with two blank cream price rows (no digits)"),
    P("Pylon_Sign_Low", (1.80, 1.30, 0.16), (10.84, 3.05, -6.60), CREAM, "signpanel", "x",
      rx(9.94, 11.74, 9, 0.015), cap="flat",
      desc="price sign lower plate 1.80 x 1.30 x 0.16, x 9.94..11.74, y 2.40..3.70, z -6.68..-6.52; blank cream plate with rust border (no lettering)"),
    P("Dumpster", (1.25, 1.12, 2.20), (-7.525, 0.76, 6.50), SAGE, "dumpster", "z",
      [(5.40, 0.0), (5.48, 0.0), (5.54, 0.02), (7.46, 0.02), (7.52, 0.0), (7.60, 0.0)], cap="flat",
      desc="green steel dumpster 1.25 x 1.12 x 2.20 on the apron beside the east wall, x -8.15..-6.90, y 0.20..1.32, z 5.40..7.60; ribbed sides, sloped lid, no lettering"),

    # ================= STAGE 4: GROUND =================
    P("Apron", (24.00, 0.20, 16.00), (0.0, 0.10, 0.0), CONC, "apron", "y",
      ry(0.00, 0.20, 9, 0.030), cap="flat",
      desc="concrete apron slab 24.00 x 0.20 x 16.00, y 0..0.20, x -12..+12, z -8..+8 (exact footprint rect); expansion joints painted in straight lines, no cracks/weeds/oil blobs"),
]

# Old mesh names (redrock-fuel old model, 28 parts) kept as empties: parts that
# exist keep their name; the old-only names are mapped here to their new part
# bbox centre or to the old location (documented in the spec mapping table).
EXTRA_EMPTIES = [
    ("Canopy_Cap", (0.0, 5.16, -3.50)),
    ("FillCaps", (0.0, 0.29, 6.80)),
    ("Kiosk_Body", (0.0, 2.79, 4.50)),
    ("Kiosk_DoorHead", (0.0, 3.38, 0.94)),
    ("Kiosk_DoorLeaf", (0.0, 2.20, 0.95)),
    ("Kiosk_DoorThreshold", (0.0, 0.30, 0.66)),
    ("Kiosk_Roof", (0.0, 3.80, 4.35)),
    ("Kiosk_SideWin", (-6.06, 2.40, 3.00)),
    ("Kiosk_WinGlass", (-2.70, 2.25, 0.94)),
    ("Sandbags_A", (-8.00, 0.47, -6.50)),
    ("Sandbags_B", (2.00, 0.47, -7.40)),
]
OLD_NAMES = [
    "Apron", "Canopy", "Canopy_Cap", "Canopy_Fascia", "Column_00", "Column_01",
    "Column_10", "Column_11", "Column_20", "Column_21", "FillCaps", "Island_0",
    "Island_1", "Kiosk_Body", "Kiosk_DoorHead", "Kiosk_DoorLeaf",
    "Kiosk_DoorThreshold", "Kiosk_Roof", "Kiosk_SideWin", "Kiosk_WinGlass",
    "Pump_00", "Pump_01", "Pump_10", "Pump_11", "Pylon_Pole", "Pylon_Sign",
    "Sandbags_A", "Sandbags_B",
]

# origin is already the bbox centre (symmetric x +-12, z +-8, ground y 0)
_BB_X = (min(p[3][0] - p[2][0] / 2.0 for p in PARTS), max(p[3][0] + p[2][0] / 2.0 for p in PARTS))
_BB_Z = (min(p[3][2] - p[2][2] / 2.0 for p in PARTS), max(p[3][2] + p[2][2] / 2.0 for p in PARTS))
_BB_Y = (min(p[3][1] - p[2][1] / 2.0 for p in PARTS), max(p[3][1] + p[2][1] / 2.0 for p in PARTS))
assert abs(_BB_X[0] + 12.0) < 1e-6 and abs(_BB_X[1] - 12.0) < 1e-6, _BB_X
assert abs(_BB_Z[0] + 8.0) < 1e-6 and abs(_BB_Z[1] - 8.0) < 1e-6, _BB_Z
assert abs(_BB_Y[0]) < 1e-6 and abs(_BB_Y[1] - SIGN_TOP) < 1e-6, _BB_Y
BOUNDS = (round(_BB_X[0], 3), round(_BB_X[1], 3), 0.0, round(_BB_Y[1], 3), round(_BB_Z[0], 3), round(_BB_Z[1], 3))
SIZE = (round(BOUNDS[1] - BOUNDS[0], 2), round(BOUNDS[5] - BOUNDS[4], 2), round(BOUNDS[3] - BOUNDS[2], 2))

PART_BY_NAME = {p[0]: p for p in PARTS}
assert len(PART_BY_NAME) == len(PARTS), "duplicate part name"
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)
GROUPS = ["Paint"]
NODE_NAME = {"Paint": PREFIX + "_Paint"}
INK_NAME = PREFIX + "_ink"
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS] + [PREFIX + "_" + e[0] for e in EXTRA_EMPTIES]
assert len(PRESERVED) == len(set(PRESERVED))
for _old in OLD_NAMES:
    assert _old in PART_BY_NAME or _old in [e[0] for e in EXTRA_EMPTIES], _old

def _auto_tiles():
    """Tile pixel size = aspect of each part's largest UV side group (same basis
    as assign_uv in build_redrock_fuel.py), so every face maps with one uniform
    texel scale and the main face fills 100% of its tile (precheck UV fit)."""
    def sub(a, b):
        return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

    def dot(a, b):
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

    out = {}
    for p in PARTS:
        name, grp, size, pos, col, tris, kind, prm = p
        vs, fs = gen_prism(prm, pos, size) if kind == "prism" else gen_extrude(prm["pts"], prm["axis"], prm["t0"], prm["t1"], prm.get("seg", 1))
        nsum = {}
        faces = []
        for f in fs:
            vv = [vs[k] for k in f]
            nn = cross(sub(vv[1], vv[0]), sub(vv[2], vv[0]))
            ln = (nn[0] ** 2 + nn[1] ** 2 + nn[2] ** 2) ** 0.5
            if ln < 1e-12:
                continue
            nn = (nn[0] / ln, nn[1] / ln, nn[2] / ln)
            area = 0.0
            for k in range(1, len(f) - 1):
                cr = cross(sub(vs[f[k]], vs[f[0]]), sub(vs[f[k + 1]], vs[f[0]]))
                area += 0.5 * (dot(cr, cr) ** 0.5)
            ax, ay, az = abs(nn[0]), abs(nn[1]), abs(nn[2])
            if ax >= ay and ax >= az:
                key = ("x", -1 if nn[0] < 0 else 1)
            elif ay >= az:
                key = ("y", -1 if nn[1] < 0 else 1)
            else:
                key = ("z", -1 if nn[2] < 0 else 1)
            s0 = nsum.get(key, (0.0, 0.0, 0.0))
            nsum[key] = (s0[0] + nn[0] * area, s0[1] + nn[1] * area, s0[2] + nn[2] * area)
            faces.append((f, key, area))
        sides = {}
        for f, key, area in faces:
            sv = nsum[key]
            sl = (dot(sv, sv)) ** 0.5
            n = (sv[0] / sl, sv[1] / sl, sv[2] / sl)
            if abs(n[1]) > 0.999:
                r, dn = (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)
            else:
                dx, dy, dz = -n[0], -n[1], -n[2]
                rx, rz = -dz, dx
                rl = (rx * rx + rz * rz) ** 0.5
                r = (rx / rl, 0.0, rz / rl)
                dn = (dy * r[2] - dz * r[1], dz * r[0] - dx * r[2], dx * r[1] - dy * r[0])
            pts = [(dot(vs[k], r), dot(vs[k], dn)) for k in f]
            sides.setdefault(key, []).append((area, pts))
        best = None
        for key, fl in sides.items():
            av = [q[0] for _a, pts in fl for q in pts]
            bv = [q[1] for _a, pts in fl for q in pts]
            aw, ah = max(av) - min(av), max(bv) - min(bv)
            ar = sum(a for a, _p in fl)
            if best is None or ar > best[0]:
                best = (ar, aw, ah)
        _ar, aw, ah = best
        ratio = aw / max(ah, 1e-9)
        s_ar = max(ratio, 1.0 / ratio)
        short = max(16, int(round(160.0 / s_ar)))
        long_ = min(256, int(round(short * s_ar)))
        if ratio >= 1.0:
            w, h = long_, short
        else:
            w, h = short, long_
        out[name] = (w, h)
    return out


TILE_PX = _auto_tiles()
for _p in PARTS:
    TILE_PX.setdefault(_p[0], (48, 48))
assert set(TILE_PX) == set(PART_BY_NAME), (sorted(set(TILE_PX) ^ set(PART_BY_NAME)))
assert all(min(TILE_PX[n]) >= 8 for n in TILE_PX)

STAGES = {
    1: ["Canopy_Roof", "Canopy_Fascia", "Canopy", "Canopy_Light_0", "Canopy_Light_1",
        "Canopy_Light_2", "Canopy_Light_3", "Canopy_Light_4", "Canopy_Light_5",
        "Canopy_Emblem", "Store_Roof", "Store_Roof_Eave", "Store_Roof_Vent"],
    2: ["Store_Door_Threshold", "Store_Door", "Store_Door_Head", "Store_Window_L",
        "Store_Window_R", "Store_Sill_L", "Store_Sill_R", "Store_Sign_Band",
        "Store_Lamp_F", "Store_Lamp_F_Arm", "Store_Window_E", "Store_Sill_E",
        "Store_Window_W", "Store_Sill_W", "Store_Lamp_E", "Store_Lamp_E_Arm",
        "Store_Lamp_W", "Store_Lamp_W_Arm", "Store_Vent_E", "Store_Vent_W"],
    3: ["Store_Body", "Store_Plinth",
        "Column_00", "Column_01", "Column_10", "Column_11", "Column_20", "Column_21",
        "Island_0", "Island_1", "Pump_00", "Pump_01", "Pump_10", "Pump_11",
        "Bollard_0", "Bollard_1", "Bollard_2", "Bollard_3",
        "Pylon_Pole", "Pylon_Sign", "Pylon_Sign_Mid", "Pylon_Sign_Low", "Dumpster"],
    4: ["Apron"],
}
assert sorted(n for g in STAGES.values() for n in g) == sorted(PART_BY_NAME), \
    (sorted(set(n for g in STAGES.values() for n in g) ^ set(PART_BY_NAME)))


def _wh(name):
    s = TILE_PX[name]
    return s if isinstance(s, tuple) else (s, s)


def tile_rects():
    """Skyline-pack the atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-max(_wh(p[0])), -_wh(p[0])[0] * _wh(p[0])[1], p[0]))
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
    print("bounds", BOUNDS, "size", SIZE)
