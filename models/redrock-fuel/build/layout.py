"""Shared layout for redrock-fuel (spec models/specs/redrock-fuel.md).

Rebuild 2 (audit fix pass, PR #337) from the closed ledger
docs/audits/redrock-fuel-ledger.md (RF-01..RF-45, C1-C22, Q1-Q16) and the
first audit docs/audits/redrock-fuel-audit.md (M01-M27).

Spec coordinates: x, y up, front = -Z. +X is sheet-left = the viewer's LEFT
when facing the front from the street (west); east = -X. Blender coords =
(x, -z, y).

Ground datum y 0 = apron top reference; grounded parts sit at y 0. The apron
slab is 0.064 m thick (minimum hull thickness, 2 x ink + 4 mm) spanning
y 0..0.064 so paint bounds keep min y 0 (G11) with the apron top at +0.064
(ISSUES note, within the +-0.15 m height tolerance).
Store: x -6..+6, front wall z +1.0 (eave 3.10), back wall z +7.70
(high edge 4.60 at the roof edge z +8.0); depth 6.70 m (-4.3 % vs 7.0
target) so the back window, back lantern, gutter and downspouts fit inside
the 24 x 16 footprint (z <= +8.0). Roof is a mono-pitch standing-seam slab
rising from 3.10 at the front eave to 4.60 at the back edge.
Canopy 18.0 x 9.0 m, z -8..+1, top 5.20, fascia 0.40 (y 4.80..5.20),
soffit y 4.72..4.80, 4 LED fixtures, 2 columns at x +-5.2, z -7.10 on
plinths, crest emblem 2.60 x 0.60 on the canopy top centre.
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

CREAM = "#E8DCC3"
STONE = "#A65A3E"
ROOF = "#5A5E5A"
RUST = "#B85C38"
RED = "#A6533A"
CONC = "#C9C2B4"
STEEL = "#8C9399"
CHAR = "#3E4240"
GLASS = "#3E4A50"
YELLOW = "#E2C050"
BRICK = "#B0603F"

# ---- vertical frame (metres above ground y 0) ----
G0 = 0.0
CAN_TOP = 5.20
FASCIA_Y0 = 4.80
EMBLEM_TOP = 5.80
SIGN_TOP = 7.80

# ---- plan (metres; front = -Z) ----
CAN_X = 9.00
CAN_Z0, CAN_Z1 = -8.00, 1.00
STORE_X = 6.00
STORE_Z0, STORE_Z1 = 1.00, 7.70       # body depth 6.70; roof back edge z 8.00
STORE_ROOF_Z0, STORE_ROOF_Z1 = 0.75, 7.70
STORE_ROOF_TOP0 = 3.10                # roof top at z 1.00
STORE_ROOF_SLOPE = 1.50 / 6.70        # 12.6 deg, eave 3.10 at z 1.00 to 4.60 at z 7.70
STORE_ROOF_T = 0.07                   # roof slab vertical thickness
PLINTH_TOP = 0.30
STEP_TOP = 0.15
STEP_Z0, STEP_Z1 = 0.40, 1.00


def ry(y0, y1, k, ins):
    assert k >= 2 and k >= 2, k
    return [(round(y0 + (y1 - y0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def rx(x0, x1, k, ins):
    return [(round(x0 + (x1 - x0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def rz(z0, z1, k, ins):
    return [(round(z0 + (z1 - z0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else ins) for i in range(k)]


def P(name, size, pos, col, style, axis, rings, prof="rect", cap="fan", c=0.0, desc=""):
    prm = dict(axis=axis, prof=prof, c=c, cap=cap, rings=rings, style=style, desc=desc)
    vs, fs = gen_prism(prm, pos, size)
    tris = tri_count(vs, fs)
    return (name, "Paint", size, pos, col, tris, "prism", dict(prm, desc=desc))


def E(name, pts, axis, t0, t1, col, style, seg=1, desc=""):
    vs, fs = gen_extrude(pts, axis, t0, t1, seg)
    pos, size = bbox_of(vs)
    tris = tri_count(vs, fs)
    prm = dict(kind="extrude", pts=pts, axis=axis, t0=t0, t1=t1, seg=seg, style=style, desc=desc)
    return (name, "Paint", size, pos, col, tris, "extrude", prm)


_roof_y = lambda z: STORE_ROOF_TOP0 + (z - STORE_Z0) * STORE_ROOF_SLOPE

PARTS = [
    # ================= STAGE 1: ROOF =================
    P("Canopy_Roof", (17.80, 0.08, 8.80), (0.0, 5.16, -3.50), ROOF, "roof", "x",
      rx(-8.90, 8.90, 21, 0.030), cap="flat",
      desc="standing-seam grey metal canopy roof deck 17.80 x 0.08 x 8.80 inside the 0.10 m fascia frame, top y 5.20, x -8.9..8.9, z -7.9..+0.9"),
    P("Canopy_Fascia", (18.00, 0.40, 0.10), (0.0, 5.00, -7.95), CREAM, "fascia", "y",
      ry(4.80, 5.20, 9, 0.020), cap="flat",
      desc="canopy front fascia 18.0 x 0.40 x 0.10, y 4.80..5.20, z -8.0..-7.9; cream band with rust top/bottom trim, blank (owner paint lane)"),
    P("Canopy_Fascia_Back", (18.00, 0.40, 0.10), (0.0, 5.00, 0.95), CREAM, "fascia", "y",
      ry(4.80, 5.20, 9, 0.020), cap="flat",
      desc="canopy back fascia 18.0 x 0.40 x 0.10, y 4.80..5.20, z +0.9..+1.0"),
    P("Canopy_Fascia_Left", (0.10, 0.40, 8.80), (8.95, 5.00, -3.50), CREAM, "fascia", "y",
      ry(4.80, 5.20, 9, 0.020), cap="flat",
      desc="canopy west (left) fascia 0.10 x 0.40 x 8.80, x +8.9..+9.0, z -7.9..+0.9"),
    P("Canopy_Fascia_Right", (0.10, 0.40, 8.80), (-8.95, 5.00, -3.50), CREAM, "fascia", "y",
      ry(4.80, 5.20, 9, 0.020), cap="flat",
      desc="canopy east (right) fascia 0.10 x 0.40 x 8.80, x -9.0..-8.9, z -7.9..+0.9"),
    P("Canopy", (17.80, 0.08, 8.80), (0.0, 4.76, -3.50), STEEL, "steel", "y",
      ry(4.72, 4.80, 9, 0.020), cap="flat",
      desc="canopy soffit steel deck 17.80 x 0.08 x 8.80, y 4.72..4.80, x -8.9..8.9, z -7.9..+0.9; flush between the fascia strips"),
    P("Canopy_Light_0", (0.30, 0.08, 0.30), (-4.50, 4.68, -6.20), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], prof="oct", c=0.09,
      desc="unlit recessed LED underlight trim, dia 0.30 x 0.08, y 4.64..4.72, at x -4.5 z -6.2"),
    P("Canopy_Light_1", (0.30, 0.08, 0.30), (4.50, 4.68, -6.20), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], prof="oct", c=0.09,
      desc="unlit LED underlight trim at x +4.5 z -6.2"),
    P("Canopy_Light_2", (0.30, 0.08, 0.30), (-4.50, 4.68, -2.20), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], prof="oct", c=0.09,
      desc="unlit LED underlight trim at x -4.5 z -2.2"),
    P("Canopy_Light_3", (0.30, 0.08, 0.30), (4.50, 4.68, -2.20), CREAM, "lampglass", "y", [(4.64, 0.0), (4.72, 0.0)], prof="oct", c=0.09,
      desc="unlit LED underlight trim at x +4.5 z -2.2"),
    E("Canopy_Emblem",
      [(-1.30, 5.20), (1.30, 5.20), (0.78, 5.58), (0.00, 5.80), (-0.78, 5.58)],
      "z", -7.90, -7.60, RUST, "emblem", seg=6,
      desc="mountain roof-crest emblem 2.60 w x 0.60 h x 0.30 d, x -1.30..+1.30, y 5.20..5.80, z -7.90..-7.60; rust red, ink edge"),
    E("Store_Roof",
      [(STORE_ROOF_Z0, _roof_y(STORE_ROOF_Z0) - STORE_ROOF_T), (STORE_ROOF_Z0, _roof_y(STORE_ROOF_Z0)),
       (STORE_ROOF_Z1, _roof_y(STORE_ROOF_Z1)), (STORE_ROOF_Z1, _roof_y(STORE_ROOF_Z1) - STORE_ROOF_T)],
      "x", -6.25, 6.25, ROOF, "roof", seg=28,
      desc="standing-seam grey metal mono-pitch store roof 12.50 w x 7.25 d, top y 3.10 at z 1.0 rising to 4.60 at z 8.0 (12.1 deg), 0.25 m overhang front/sides, back edge at z 8.00"),
    P("Store_Gutter", (12.00, 0.14, 0.20), (0.0, 4.45, 7.80), STEEL, "steel", "x",
      rx(-6.00, 6.00, 9, 0.015), cap="flat",
      desc="back eave gutter 12.0 x 0.14 x 0.20, y 4.38..4.52, z 7.70..7.90 under the back roof edge z 7.70"),

    # ================= STAGE 2: DOORS, WINDOWS, STOREFRONT =================
    P("Store_Door_Threshold", (1.60, 0.15, 0.60), (0.0, 0.075, 0.70), CONC, "step", "y",
      ry(0.0, 0.15, 5, 0.015), cap="flat",
      desc="entry concrete step 1.60 w x 0.60 d x 0.15 h, x -0.8..+0.8, z +0.40..+1.00, top 0.15, on ground; door threshold sits on it (no gap)"),
    P("Store_Door_L", (0.90, 2.20, 0.08), (-0.45, 1.25, 0.96), CHAR, "doorfront", "y",
      ry(0.15, 2.35, 13, 0.015),
      desc="left glazed door leaf 0.90 x 2.20 x 0.08, x -0.90..0.00, y 0.15..2.35, z 0.92..1.00; dark steel frame, glass flat art (no hatch), kick panel"),
    P("Store_Door_R", (0.90, 2.20, 0.08), (0.45, 1.25, 0.96), CHAR, "doorfront", "y",
      ry(0.15, 2.35, 13, 0.015),
      desc="right glazed door leaf 0.90 x 2.20 x 0.08, x 0.00..+0.90, y 0.15..2.35, z 0.92..1.00"),
    P("Store_Door_Head", (1.86, 0.25, 0.08), (0.0, 2.475, 0.96), CHAR, "doorframe", "y",
      ry(2.35, 2.60, 5, 0.010), cap="flat",
      desc="storefront header / transom band above the door pair 1.86 x 0.25 x 0.08, x -0.93..+0.93, y 2.35..2.60, z 0.92..1.00; glazing top 2.60"),
    P("Store_Door_MidRail_L", (0.84, 0.08, 0.08), (-0.45, 0.95, 0.92), CHAR, "doorframe", "x",
      rx(-0.87, -0.03, 3, 0.0), cap="flat",
      desc="left leaf mid-rail 0.84 x 0.08 x 0.08, y 0.91..0.99 at 0.95, z 0.88..0.96 proud of the leaf"),
    P("Store_Door_MidRail_R", (0.84, 0.08, 0.08), (0.45, 0.95, 0.92), CHAR, "doorframe", "x",
      rx(0.03, 0.87, 3, 0.0), cap="flat",
      desc="right leaf mid-rail 0.84 x 0.08 x 0.08 at y 0.95"),
    P("Store_Door_Handle_L", (0.07, 0.30, 0.10), (-0.12, 1.20, 0.89), STEEL, "steel", "y",
      ry(1.05, 1.35, 3, 0.0), cap="flat",
      desc="left vertical pull handle 0.07 x 0.30 x 0.10, y 1.05..1.35, z 0.84..0.94, at x -0.12"),
    P("Store_Door_Handle_R", (0.07, 0.30, 0.10), (0.12, 1.20, 0.89), STEEL, "steel", "y",
      ry(1.05, 1.35, 3, 0.0), cap="flat",
      desc="right vertical pull handle 0.07 x 0.30 x 0.10, y 1.05..1.35, at x +0.12"),
    P("Store_Window_L", (1.90, 1.80, 0.08), (-2.90, 1.70, 0.96), GLASS, "shopwin", "y",
      ry(0.80, 2.60, 11, 0.015),
      desc="left front display window 1.90 w x 1.80 h x 0.08, x -3.85..-1.95, y 0.80..2.60, z 0.92..1.00; dark steel frame, vertical mullions, flat shelf art (no hatch)"),
    P("Store_Window_R", (1.90, 1.80, 0.08), (2.90, 1.70, 0.96), GLASS, "shopwin", "y",
      ry(0.80, 2.60, 11, 0.015),
      desc="right front display window 1.90 w x 1.80 h x 0.08, x +1.95..+3.85, y 0.80..2.60, z 0.92..1.00"),
    P("Store_Window_E", (0.08, 1.70, 2.20), (-6.04, 1.75, 3.20), GLASS, "bigwin", "y",
      ry(0.90, 2.60, 9, 0.015),
      desc="east side large window 2.20 w x 1.70 h x 0.08, x -6.08..-6.00, y 0.90..2.60, z 2.10..4.30, centre z 3.20; 3 vertical panes, flat glass art (no hatch)"),
    P("Store_Window_W1", (0.08, 0.80, 0.70), (6.04, 2.30, 2.80), GLASS, "sashwin", "y",
      ry(1.90, 2.70, 7, 0.012),
      desc="west small high window 1, 0.70 w x 0.80 h x 0.08, x 6.00..6.08, y 1.90..2.70, z 2.45..3.15, centre z 2.80; cream casing, 2x2 panes"),
    P("Store_Window_W2", (0.08, 0.80, 0.70), (6.04, 2.30, 5.80), GLASS, "sashwin", "y",
      ry(1.90, 2.70, 7, 0.012),
      desc="west small high window 2, 0.70 w x 0.80 h, centre z 5.80 (4.8 m from the front corner)"),
    P("Store_Window_B", (1.20, 1.60, 0.08), (3.20, 2.70, 7.74), GLASS, "backwin", "y",
      ry(1.90, 3.50, 9, 0.015),
      desc="back wall window 1.20 w x 1.60 h incl cream casing, x 2.60..3.80, y 1.90..3.50, z 7.70..7.78, centre x +3.2 (23.6 % of back wall); 2x3 panes"),
    P("Store_Lamp_F1", (0.30, 0.22, 0.30), (5.20, 2.77, 0.70), CREAM, "lampglass", "y",
      ry(2.66, 2.88, 5, 0.020), prof="oct", c=0.09,
      desc="front-left gooseneck lantern shade 0.30 dia x 0.22 (amber glass, dark trim) at x +5.20, z 0.70, y 2.66..2.88"),
    P("Store_Lamp_F1_Drop", (0.08, 0.12, 0.08), (5.20, 2.94, 0.70), CHAR, "dark", "y", [(2.88, 0.0), (3.00, 0.0)], cap="flat",
      desc="front-left lantern gooseneck drop 0.08 x 0.12 x 0.08 at x 5.20, z 0.70"),
    P("Store_Lamp_F1_Arm", (0.08, 0.08, 0.30), (5.20, 3.02, 0.85), CHAR, "dark", "z", [(0.70, 0.0), (1.00, 0.0)], cap="flat",
      desc="front-left gooseneck arm 0.08 x 0.08 x 0.30, z 0.70..1.00 to the wall"),
    P("Store_Lamp_F2", (0.30, 0.22, 0.30), (-1.60, 2.77, 0.70), CREAM, "lampglass", "y",
      ry(2.66, 2.88, 5, 0.020), prof="oct", c=0.09,
      desc="front-right gooseneck lantern shade 0.30 dia x 0.22 at x -1.60 (right of door), z 0.70"),
    P("Store_Lamp_F2_Drop", (0.08, 0.12, 0.08), (-1.60, 2.94, 0.70), CHAR, "dark", "y", [(2.88, 0.0), (3.00, 0.0)], cap="flat",
      desc="front-right lantern drop at x -1.60"),
    P("Store_Lamp_F2_Arm", (0.08, 0.08, 0.30), (-1.60, 3.02, 0.85), CHAR, "dark", "z", [(0.70, 0.0), (1.00, 0.0)], cap="flat",
      desc="front-right lantern arm z 0.70..1.00"),
    P("Store_Lamp_B", (0.30, 0.22, 0.30), (4.20, 3.36, 7.84), CREAM, "lampglass", "y",
      ry(3.25, 3.47, 5, 0.020), prof="oct", c=0.09,
      desc="back wall gooseneck lantern shade 0.30 dia x 0.22 at x +4.20, z 7.84, y 3.25..3.47"),
    P("Store_Lamp_B_Drop", (0.08, 0.12, 0.08), (4.20, 3.54, 7.88), CHAR, "dark", "y", [(3.48, 0.0), (3.60, 0.0)], cap="flat",
      desc="back lantern drop at x 4.20, z 7.88"),
    P("Store_Lamp_B_Arm", (0.08, 0.08, 0.30), (4.20, 3.62, 7.85), CHAR, "dark", "z", [(7.70, 0.0), (8.00, 0.0)], cap="flat",
      desc="back lantern arm z 7.70..8.00 from the back wall"),
    P("Store_Window_B_Sill", (1.36, 0.08, 0.14), (3.20, 1.86, 7.76), CREAM, "conc", "x",
      rx(2.52, 3.88, 5, 0.010), cap="flat",
      desc="cream sill under the back window 1.36 x 0.08 x 0.14, y 1.82..1.90, z 7.69..7.83"),

    # ================= STAGE 3: WALLS, STORE, COLUMNS, PUMPS, PYLON =================
    E("Store_Body", [(STORE_Z0, 0.0), (STORE_Z0, _roof_y(STORE_Z0) - STORE_ROOF_T),
                     (STORE_Z1, _roof_y(STORE_Z1) - STORE_ROOF_T), (STORE_Z1, 0.0)],
      "x", -6.00, 6.00, CREAM, "clapboard", seg=28,
      desc="store body 12.0 w x 6.70 d, x -6..+6, z 1.0..7.7, front wall 3.03 to the eave 3.10, back wall 4.466 to the high edge 4.60; cream clapboard"),
    P("Wainscot_F_L", (5.10, 0.80, 0.08), (-3.45, 0.40, 0.96), BRICK, "brick", "x",
      rx(-6.00, -0.90, 9, 0.010), cap="flat",
      desc="front brick wainscot left of the door 5.10 x 0.80 x 0.08, x -6.0..-0.9, y 0..0.80, z 0.92..1.00"),
    P("Wainscot_F_R", (5.10, 0.80, 0.08), (3.45, 0.40, 0.96), BRICK, "brick", "x",
      rx(0.90, 6.00, 9, 0.010), cap="flat",
      desc="front brick wainscot right of the door 5.10 x 0.80 x 0.08, x +0.9..+6.0"),
    P("Wainscot_E", (0.08, 0.80, 6.70), (-6.04, 0.40, 4.35), BRICK, "brick", "y",
      ry(0.0, 0.80, 5, 0.010), cap="flat",
      desc="east brick wainscot 0.08 x 0.80 x 6.70, x -6.08..-6.00, z 1.0..7.7, y 0..0.80"),
    P("Wainscot_W", (0.08, 0.80, 6.70), (6.04, 0.40, 4.35), BRICK, "brick", "y",
      ry(0.0, 0.80, 5, 0.010), cap="flat",
      desc="west brick wainscot 0.08 x 0.80 x 6.70, x +6.00..+6.08"),
    P("Wainscot_B", (12.16, 0.80, 0.08), (0.0, 0.40, 7.74), BRICK, "brick", "x",
      rx(-6.08, 6.08, 13, 0.010), cap="flat",
      desc="back brick wainscot 12.16 x 0.80 x 0.08, x -6.08..+6.08, z 7.70..7.78"),
    P("Column_00", (0.35, 4.50, 0.35), (-5.20, 2.55, -7.10), CREAM, "column", "y",
      ry(0.30, 4.80, 13, 0.020),
      desc="canopy column 0.35 x 0.35 x 4.50 at x -5.20, z -7.10, y 0.30..4.80; cream shaft, dark band, brick-red lower third, on plinth"),
    P("Column_20", (0.35, 4.50, 0.35), (5.20, 2.55, -7.10), CREAM, "column", "y",
      ry(0.30, 4.80, 13, 0.020),
      desc="canopy column 0.35 x 0.35 x 4.50 at x +5.20, z -7.10, y 0.30..4.80"),
    P("Column_Plinth_0", (0.55, 0.30, 0.55), (-5.20, 0.15, -7.10), RUST, "plinth", "y",
      ry(0.0, 0.30, 5, 0.020),
      desc="column plinth 0.55 x 0.55 x 0.30, top 0.30, on the apron at x -5.20, z -7.10"),
    P("Column_Plinth_1", (0.55, 0.30, 0.55), (5.20, 0.15, -7.10), RUST, "plinth", "y",
      ry(0.0, 0.30, 5, 0.020),
      desc="column plinth 0.55 x 0.55 x 0.30 at x +5.20, z -7.10"),
    P("Island_0", (1.00, 0.15, 2.40), (-7.00, 0.075, -4.20), CONC, "island", "z",
      rz(-5.40, -3.00, 9, 0.020), cap="flat",
      desc="concrete pump island 1.00 w x 2.40 l x 0.15 h at x -7.00, z -4.20 (z -5.4..-3.0), y 0..0.15; hazard stripe band"),
    P("Island_1", (1.00, 0.15, 2.40), (7.00, 0.075, -4.20), CONC, "island", "z",
      rz(-5.40, -3.00, 9, 0.020), cap="flat",
      desc="concrete pump island 1.00 x 2.40 x 0.15 at x +7.00, z -4.20"),
    P("Pump_00", (0.60, 1.40, 1.40), (-7.00, 0.85, -4.20), CREAM, "pump", "y",
      [(0.15, 0.0), (0.22, 0.0), (0.30, 0.02), (0.55, 0.0), (0.75, 0.0), (0.82, 0.02), (1.30, 0.0), (1.55, 0.0)],
      desc="fuel pump 0.60 w x 1.40 d x 1.40 h at x -7.00, z -4.20, base 0.15 on the island, top 1.55; cream body, red/orange header cap, blank dark dial, colour grade blocks, red lower band"),
    P("Pump_10", (0.60, 1.40, 1.40), (7.00, 0.85, -4.20), CREAM, "pump", "y",
      [(0.15, 0.0), (0.22, 0.0), (0.30, 0.02), (0.55, 0.0), (0.75, 0.0), (0.82, 0.02), (1.30, 0.0), (1.55, 0.0)],
      desc="fuel pump 0.60 x 1.40 x 1.40 at x +7.00, z -4.20, base 0.15, top 1.55"),
    P("Pump_Hose_00_A", (0.07, 0.44, 0.07), (-7.335, 1.26, -4.45), CHAR, "dark", "y",
      [(1.04, 0.0), (1.48, 0.0)], prof="oct", c=0.02,
      desc="black hose loop on the west side of Pump_00, 0.07 dia x 0.44, y 1.04..1.48, attached to the pump side"),
    P("Pump_Nozzle_00_A", (0.10, 0.20, 0.14), (-7.35, 0.96, -4.45), CHAR, "dark", "y",
      [(0.86, 0.0), (1.06, 0.0)], cap="flat",
      desc="nozzle handle and holster on the west side of Pump_00, 0.10 x 0.20 x 0.14, y 0.86..1.06"),
    P("Pump_Hose_00_B", (0.07, 0.44, 0.07), (-6.665, 1.26, -4.45), CHAR, "dark", "y",
      [(1.04, 0.0), (1.48, 0.0)], prof="oct", c=0.02,
      desc="black hose loop on the east side of Pump_00"),
    P("Pump_Nozzle_00_B", (0.10, 0.20, 0.14), (-6.65, 0.96, -4.45), CHAR, "dark", "y",
      [(0.86, 0.0), (1.06, 0.0)], cap="flat",
      desc="nozzle handle and holster on the east side of Pump_00"),
    P("Pump_Hose_10_A", (0.07, 0.44, 0.07), (6.665, 1.26, -4.45), CHAR, "dark", "y",
      [(1.04, 0.0), (1.48, 0.0)], prof="oct", c=0.02,
      desc="black hose loop on the east side of Pump_10"),
    P("Pump_Nozzle_10_A", (0.10, 0.20, 0.14), (6.65, 0.96, -4.45), CHAR, "dark", "y",
      [(0.86, 0.0), (1.06, 0.0)], cap="flat",
      desc="nozzle handle and holster on the east side of Pump_10"),
    P("Pump_Hose_10_B", (0.07, 0.44, 0.07), (7.335, 1.26, -4.45), CHAR, "dark", "y",
      [(1.04, 0.0), (1.48, 0.0)], prof="oct", c=0.02,
      desc="black hose loop on the west side of Pump_10"),
    P("Pump_Nozzle_10_B", (0.10, 0.20, 0.14), (7.35, 0.96, -4.45), CHAR, "dark", "y",
      [(0.86, 0.0), (1.06, 0.0)], cap="flat",
      desc="nozzle handle and holster on the west side of Pump_10"),
    P("Bollard_0", (0.15, 0.90, 0.15), (-7.00, 0.45, -5.30), YELLOW, "bollard", "y",
      [(0.0, 0.0), (0.45, 0.0), (0.90, 0.0)], prof="oct", c=0.05,
      desc="safety-yellow bollard dia 0.15 x 0.90 at x -7.00, z -5.30 (front end of Island_0), dark base ring, on ground"),
    P("Bollard_1", (0.15, 0.90, 0.15), (-7.00, 0.45, -3.10), YELLOW, "bollard", "y",
      [(0.0, 0.0), (0.45, 0.0), (0.90, 0.0)], prof="oct", c=0.05,
      desc="safety-yellow bollard at x -7.00, z -3.10 (back end of Island_0)"),
    P("Bollard_2", (0.15, 0.90, 0.15), (7.00, 0.45, -5.30), YELLOW, "bollard", "y",
      [(0.0, 0.0), (0.45, 0.0), (0.90, 0.0)], prof="oct", c=0.05,
      desc="safety-yellow bollard at x +7.00, z -5.30 (front end of Island_1)"),
    P("Bollard_3", (0.15, 0.90, 0.15), (7.00, 0.45, -3.10), YELLOW, "bollard", "y",
      [(0.0, 0.0), (0.45, 0.0), (0.90, 0.0)], prof="oct", c=0.05,
      desc="safety-yellow bollard at x +7.00, z -3.10 (back end of Island_1)"),
    P("Pylon_Base", (0.45, 0.07, 0.45), (10.84, 0.035, -6.60), STEEL, "steel", "y",
      ry(0.0, 0.07, 3, 0.0), cap="flat",
      desc="pylon base plate 0.45 x 0.45 x 0.07, y 0..0.07, on the apron at x 10.84, z -6.60 (front-left corner)"),
    P("Pylon_Pole", (0.16, 7.70, 0.16), (10.84, 3.85, -6.60), STEEL, "steel", "y",
      ry(0.0, 7.70, 9, 0.015),
      desc="pylon pole 0.16 x 0.16 x 7.70, y 0..7.70 behind the board stack, at x 10.84, z -6.60"),
    P("Pylon_Sign", (1.80, 2.60, 0.22), (10.84, 6.50, -6.60), CREAM, "signpanel", "y",
      ry(5.20, 7.80, 9, 0.020), cap="flat",
      desc="pylon brand board 1.80 x 2.60 x 0.22, y 5.20..7.80 (top = model top 7.80), cream field, rust trim, mountain emblem; both faces"),
    P("Pylon_Sign_Mid", (1.80, 2.00, 0.18), (10.84, 4.20, -6.60), CHAR, "signpricemid", "y",
      ry(3.20, 5.20, 9, 0.015), cap="flat",
      desc="pylon price board 1.80 x 2.00 x 0.18, y 3.20..5.20, charcoal field with two blank cream price rows (owner paint lane), both faces"),
    P("Pylon_Sign_Low", (1.80, 1.15, 0.16), (10.84, 2.625, -6.60), CREAM, "signopen", "y",
      ry(2.05, 3.20, 9, 0.015), cap="flat",
      desc="pylon OPEN board 1.80 x 1.15 x 0.16, y 2.05..3.20 (sign bottom 2.05), blank cream field with thin rust border, no emblem, no dark band (Q9/RF-33: word OPEN only, owner paint lane), both faces"),
    P("Downspout_0", (0.09, 4.44, 0.09), (-5.85, 2.22, 7.90), STEEL, "steel", "y",
      ry(0.0, 4.44, 9, 0.015), prof="oct", c=0.03,
      desc="back-left downspout dia 0.09 x 4.44 at x -5.85, z 7.90, from the gutter y 4.44 down to the ground y 0"),
    P("Downspout_1", (0.09, 4.44, 0.09), (5.85, 2.22, 7.90), STEEL, "steel", "y",
      ry(0.0, 4.44, 9, 0.015), prof="oct", c=0.03,
      desc="back-right downspout dia 0.09 x 4.44 at x +5.85, z 7.90"),
    P("Downspout_Shoe_0", (0.16, 0.16, 0.16), (-5.85, 0.08, 7.90), STEEL, "steel", "y",
      ry(0.0, 0.16, 3, 0.0), cap="flat",
      desc="downspout shoe at x -5.85, z 7.90, y 0..0.16"),
    P("Downspout_Shoe_1", (0.16, 0.16, 0.16), (5.85, 0.08, 7.90), STEEL, "steel", "y",
      ry(0.0, 0.16, 3, 0.0), cap="flat",
      desc="downspout shoe at x +5.85, z 7.90, y 0..0.16"),

    # ================= STAGE 4: GROUND =================
    P("Apron", (24.00, 0.064, 16.00), (0.0, 0.032, 0.0), CONC, "apron", "y",
      ry(0.0, 0.064, 9, 0.006), cap="flat",
      desc="concrete apron slab 24.00 x 16.00 x 0.064 (min hull thickness), y 0..0.064, x -12..+12, z -8..+8 (exact footprint); expansion joints and stall lines as clean flat art"),
]

# Old model names (28): every one must exist as a GLB node (G14). Parts that
# carry the old name keep it; the rest are mapped empties at their new part
# centre (or the old location for dropped old-only parts).
EXTRA_EMPTIES = [
    ("Canopy_Cap", (0.0, 5.16, -3.50)),
    ("Column_01", (-5.20, 2.55, -1.30)),
    ("Column_10", (0.0, 2.55, -7.10)),
    ("Column_11", (0.0, 2.55, -7.10)),
    ("Column_21", (5.20, 2.55, -1.30)),
    ("FillCaps", (0.0, 0.29, 6.80)),
    ("Kiosk_Body", (0.0, 1.80, 4.35)),
    ("Kiosk_DoorHead", (0.0, 2.475, 0.96)),
    ("Kiosk_DoorLeaf", (0.0, 1.25, 0.96)),
    ("Kiosk_DoorThreshold", (0.0, 0.075, 0.70)),
    ("Kiosk_Roof", (0.0, 3.80, 4.35)),
    ("Kiosk_SideWin", (-6.04, 1.75, 3.20)),
    ("Kiosk_WinGlass", (-2.90, 1.70, 0.96)),
    ("Pump_01", (-7.00, 0.85, -4.20)),
    ("Pump_11", (7.00, 0.85, -4.20)),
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

# exact 24.0 x 16.0 x 7.80 bounds, origin centre x/z, min y 0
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
    """Tile pixel size = aspect of each part's largest UV side group."""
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
        short = max(16, int(round(112.0 / s_ar)))
        long_ = min(192, int(round(short * s_ar)))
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
    1: ["Canopy_Roof", "Canopy_Fascia", "Canopy_Fascia_Back", "Canopy_Fascia_Left",
        "Canopy_Fascia_Right", "Canopy", "Canopy_Light_0", "Canopy_Light_1",
        "Canopy_Light_2", "Canopy_Light_3", "Canopy_Emblem", "Store_Roof", "Store_Gutter"],
    2: ["Store_Door_Threshold", "Store_Door_L", "Store_Door_R", "Store_Door_Head",
        "Store_Door_MidRail_L", "Store_Door_MidRail_R", "Store_Door_Handle_L",
        "Store_Door_Handle_R", "Store_Window_L", "Store_Window_R", "Store_Window_E",
        "Store_Window_W1", "Store_Window_W2", "Store_Window_B", "Store_Window_B_Sill",
        "Store_Lamp_F1", "Store_Lamp_F1_Drop", "Store_Lamp_F1_Arm",
        "Store_Lamp_F2", "Store_Lamp_F2_Drop", "Store_Lamp_F2_Arm",
        "Store_Lamp_B", "Store_Lamp_B_Drop", "Store_Lamp_B_Arm"],
    3: ["Store_Body", "Wainscot_F_L", "Wainscot_F_R", "Wainscot_E", "Wainscot_W", "Wainscot_B",
        "Column_00", "Column_20", "Column_Plinth_0", "Column_Plinth_1",
        "Island_0", "Island_1", "Pump_00", "Pump_10",
        "Pump_Hose_00_A", "Pump_Nozzle_00_A", "Pump_Hose_00_B", "Pump_Nozzle_00_B",
        "Pump_Hose_10_A", "Pump_Nozzle_10_A", "Pump_Hose_10_B", "Pump_Nozzle_10_B",
        "Bollard_0", "Bollard_1", "Bollard_2", "Bollard_3",
        "Pylon_Base", "Pylon_Pole", "Pylon_Sign", "Pylon_Sign_Mid", "Pylon_Sign_Low",
        "Downspout_0", "Downspout_1", "Downspout_Shoe_0", "Downspout_Shoe_1"],
    4: ["Apron"],
}
assert sorted(n for g in STAGES.values() for n in g) == sorted(PART_BY_NAME), \
    (sorted(set(n for g in STAGES.values() for n in g) ^ set(PART_BY_NAME)))


def _wh(name):
    s = TILE_PX[name]
    return s if isinstance(s, tuple) else (s, s)


def tile_rects():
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
