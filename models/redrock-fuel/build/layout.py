"""Shared layout for redrock-fuel (spec models/specs/redrock-fuel.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_redrock_fuel.py (inside Blender).

24.0 x 16.0 x 5.6 m roadside gas station: concrete apron slab (24 x 0.2 x 16
at y 0..0.2), flat canopy deck (18 x 0.5 x 11 at y 4.75..5.25), brick-red
blank fascia (18.4 x 0.7 x 11.4 at y 4.85..5.55), canopy cap (18.2 x 0.1 x
11.2 at y 5.5..5.6), 6 steel pump columns (0.32 x 4.55 x 0.32 at y 0.2..4.75),
2 pump islands (0.8 x 0.24 x 3), 4 old fuel pumps (0.7 x 1.9 x 0.5, blank
dial band), fire-damaged kiosk (body 5 x 2.8 x 4, gable roof 5.6 x 0.5 x 4.6,
door leaf/threshold/head, front window + side window), blank pylon pole and
sign at (-11, *, -7), 2 sandbag walls, and 4 tank fill caps (one low pad with
the 4 round caps painted on its top face, inside the spec AABB).
All 28 parts hull, 0 detail; building class ink 0.030 m; 4472 paint tris.

Tri counts with the prism generator (n = profile sides, k = rings):
rect fan = 8k, rect flat = 8k - 4, oct fan = 16k, gable fan (n=10) = 20k,
pent fan (n=5) = 10k, "15" fan (n=15) = 30k, arch fan (n=5) = 10k.
  Apron 160 (rect fan k=20), Canopy 220 (rect flat k=28),
  Canopy_Fascia 300 (rect flat k=38), Canopy_Cap 80 (rect fan k=10),
  6 columns 90 each = 540 ("15" fan k=3), 2 islands 120 each = 240
  (rect fan k=15), 4 pumps 260 each = 1040 (rect flat k=33),
  Kiosk_Body 520 (rect fan k=65), Kiosk_Roof 260 (gable fan k=13),
  Kiosk_DoorLeaf 140 (rect flat k=18), Kiosk_DoorThreshold 24 (rect fan k=3),
  Kiosk_DoorHead 30 (pent fan k=3), Kiosk_WinGlass 160 (rect fan k=20),
  Kiosk_SideWin 150 (arch fan k=15), Pylon_Pole 48 (rect fan k=6),
  Pylon_Sign 140 (rect flat k=18), Sandbags_A/B 160 each (oct fan k=10),
  FillCaps 100 (rect flat k=13). Total 4472 = spec budget exactly.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "RedrockFuel"
ROOT_NAME = "redrock-fuel"

# 20 rings along y 0..0.2; alternate inset 0 / 0.06 (slab edge grooves)
R_APRON = [(round(0.2 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.06) for i in range(20)]
# 28 rings along y 4.75..5.25; alternate inset 0 / 0.07 (deck ribs)
R_CANOPY = [(round(4.75 + 0.5 * i / 27.0, 5), 0.0 if i % 2 == 0 else 0.07) for i in range(28)]


def _fascia_rings():
    """38 rings along y 4.85..5.55: raised trim bands + recessed ribbed field."""
    r = [(round(4.85 + 0.085 * i / 7.0, 5), 0.0) for i in range(8)]
    r += [(4.945, 0.035), (4.960, 0.050)]
    for i in range(18):
        y = round(4.99 + 0.41 * i / 17.0, 5)
        r.append((y, 0.050 if i % 3 == 1 else 0.035))
    r += [(5.415, 0.050), (5.430, 0.035)]
    r += [(round(5.44 + 0.11 * i / 7.0, 5), 0.0) for i in range(8)]
    assert len(r) == 38, len(r)
    assert all(r[j][0] < r[j + 1][0] for j in range(len(r) - 1))
    return r


R_FASCIA = _fascia_rings()
# 10 rings along y 5.5..5.6; alternate inset 0 / 0.04 (cap edge)
R_CAP = [(round(5.5 + 0.1 * i / 9.0, 5), 0.0 if i % 2 == 0 else 0.04) for i in range(10)]
# 3 rings along y 0.20..4.75: base ring, collar, tapered top inset 0.055
R_COLUMN = [(0.20, 0.0), (4.62, 0.0), (4.75, 0.055)]
# 15 rings along z -1.5..1.5: ends full, hazard field insets 0.03 / 0.045
R_ISLAND = [(-1.50, 0.0), (-1.44, 0.0), (-1.40, 0.03), (-1.10, 0.045), (-1.00, 0.03),
            (-0.60, 0.045), (-0.50, 0.03), (0.00, 0.045), (0.50, 0.03), (0.60, 0.045),
            (1.00, 0.03), (1.10, 0.045), (1.40, 0.03), (1.44, 0.0), (1.50, 0.0)]
assert len(R_ISLAND) == 15
# 33 rings along y 0.44..2.34: base, banded body, recessed blank dial (1.56..2.02
# inset 0.075), top cap. Flat caps at 0.44 and 2.34 inset 0.
R_PUMP = [
    (0.44, 0.0), (0.48, 0.0), (0.52, 0.0),
    (0.54, 0.035), (0.60, 0.035), (0.62, 0.055), (0.68, 0.055), (0.70, 0.035),
    (0.80, 0.035), (0.82, 0.055), (0.88, 0.055), (0.90, 0.035),
    (1.00, 0.035), (1.02, 0.055), (1.08, 0.055), (1.10, 0.035),
    (1.20, 0.035), (1.22, 0.055), (1.28, 0.055), (1.30, 0.035),
    (1.40, 0.035), (1.42, 0.055), (1.48, 0.055), (1.52, 0.035),
    (1.56, 0.075), (2.02, 0.075),
    (2.06, 0.035), (2.10, 0.055), (2.16, 0.055), (2.18, 0.035),
    (2.26, 0.015), (2.30, 0.0), (2.34, 0.0),
]
assert len(R_PUMP) == 33
assert all(R_PUMP[j][0] < R_PUMP[j + 1][0] for j in range(32))
# 65 rings along y 0.2..3.0: alternate inset 0 / 0.03 (siding boards)
R_KIOSK = [(round(0.2 + 2.8 * i / 64.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(65)]
# 13 rings along z -2.3..2.3: gable roof with 3 standing seams at z -1.2 / 0 / 1.2
R_ROOF = [(-2.30, 0.0), (-2.20, 0.0)]
for _s in (-1.2, 0.0, 1.2):
    R_ROOF += [(_s - 0.04, 0.0), (_s, 0.045), (_s + 0.04, 0.0)]
R_ROOF += [(2.20, 0.0), (2.30, 0.0)]
assert len(R_ROOF) == 13
# 18 rings along z -2.07..-1.93: beveled door leaf, raised panel front and back
_DOOR_FRONT = [
    (-2.070, 0.000), (-2.064, 0.000), (-2.060, 0.014), (-2.052, 0.030),
    (-2.044, 0.030), (-2.040, 0.045), (-2.032, 0.045), (-2.028, 0.060),
    (-2.014, 0.060), (-1.994, 0.014),
]
_MIRROR = [(-4.0 - z, ins) for (z, ins) in _DOOR_FRONT[:8]]
R_DOORLEAF = _DOOR_FRONT + list(reversed(_MIRROR))
assert len(R_DOORLEAF) == 18
assert all(R_DOORLEAF[j][0] < R_DOORLEAF[j + 1][0] for j in range(17))
# threshold: 3 rings along x 9.45..10.55
R_THRESHOLD = [(9.45, 0.0), (10.0, 0.0), (10.55, 0.0)]
# door head: 3 rings along x 9.4..10.6 (pent profile)
R_DOORHEAD = [(9.4, 0.0), (10.0, 0.0), (10.6, 0.0)]
# 20 rings along y 1.20..2.40: rails, 4 recessed panes (inset 0.042) + 3 muntins
R_WINGLASS = [
    (1.20, 0.0), (1.23, 0.0), (1.26, 0.0), (1.28, 0.042),
    (1.495, 0.042), (1.515, 0.0), (1.555, 0.0), (1.575, 0.042),
    (1.77, 0.042), (1.79, 0.0), (1.83, 0.0), (1.85, 0.042),
    (2.045, 0.042), (2.065, 0.0), (2.105, 0.0), (2.125, 0.042),
    (2.32, 0.042), (2.34, 0.0), (2.37, 0.0), (2.40, 0.0),
]
assert len(R_WINGLASS) == 20
assert all(R_WINGLASS[j][0] < R_WINGLASS[j + 1][0] for j in range(19))
# side window: 15 rings along x 6.43..6.57 (arch profile in y-z), recessed glass
# field (inset 0.02) with end frames
R_SIDEWIN = [(round(6.43 + 0.14 * i / 14.0, 5), 0.0 if i in (0, 1, 13, 14) else 0.02)
             for i in range(15)]
# pylon pole: 6 rings along y 0.20..4.80
R_PYLON_POLE = [(0.20, 0.0), (0.50, 0.0), (4.20, 0.0), (4.30, 0.015), (4.72, 0.015), (4.80, 0.0)]
assert len(R_PYLON_POLE) == 6
# pylon sign: 18 rings along z -7.10..-6.90, framed recessed blank panel
_SIGN_FRONT = [
    (-7.100, 0.000), (-7.090, 0.000), (-7.080, 0.035), (-7.070, 0.075),
    (-7.056, 0.075), (-7.048, 0.055), (-7.040, 0.075), (-7.022, 0.075),
    (-7.004, 0.000),
]
_SIGN_MIRROR = [(-14.0 - z, ins) for (z, ins) in _SIGN_FRONT]
R_PYLON_SIGN = _SIGN_FRONT + list(reversed(_SIGN_MIRROR))
assert len(R_PYLON_SIGN) == 18
assert all(R_PYLON_SIGN[j][0] < R_PYLON_SIGN[j + 1][0] for j in range(17))
# sandbags: oct lumps along x, 10 rings each, scale 1.0 rings set exact AABB
R_SANDBAGS_A = [(-9.50, 0.0), (-9.25, 0.0), (-9.00, 0.0), (-8.75, 0.0), (-8.50, 0.0),
                (-8.25, 0.0), (-8.00, 0.0), (-7.50, 0.0), (-7.10, 0.0), (-6.50, 0.0)]
S_SANDBAGS_A = [(0.70, 0.70), (0.95, 0.95), (1.00, 1.00), (0.96, 0.96), (0.84, 0.84),
                (0.96, 0.96), (1.00, 1.00), (0.84, 0.84), (1.00, 1.00), (0.70, 0.70)]
R_SANDBAGS_B = [(0.80, 0.0), (1.05, 0.0), (1.35, 0.0), (1.65, 0.0), (2.00, 0.0),
                (2.35, 0.0), (2.65, 0.0), (2.95, 0.0), (3.10, 0.0), (3.20, 0.0)]
S_SANDBAGS_B = [(0.70, 0.70), (0.95, 0.95), (1.00, 1.00), (0.95, 0.95), (0.82, 0.82),
                (0.95, 0.95), (1.00, 1.00), (0.95, 0.95), (0.88, 0.88), (0.70, 0.70)]
assert len(R_SANDBAGS_A) == 10 and len(R_SANDBAGS_B) == 10
# fill caps: 13 rings along y 0.20..0.32; alternate inset 0 / 0.02
R_FILLCAPS = [(round(0.2 + 0.12 * i / 12.0, 5), 0.0 if i % 2 == 0 else 0.02) for i in range(13)]
assert len(R_FILLCAPS) == 13

SIZE_COL = (0.32, 4.55, 0.32)
PUMP_SIZE = (0.7, 1.9, 0.5)
SAND_SIZE = (3.0, 0.5, 0.6)
SAND_B_SIZE = (2.4, 0.5, 0.6)

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ------------- RedrockFuel_Paint (28 parts, 4472 tris; all hull) -------------
    ("Apron", "Paint", (24.0, 0.2, 16.0), (0.0, 0.1, 0.0), "#B4B2A6", 160, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_APRON)),
    ("Canopy", "Paint", (18.0, 0.5, 11.0), (0.0, 5.0, 0.0), "#7E8890", 220, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_CANOPY)),
    ("Canopy_Fascia", "Paint", (18.4, 0.7, 11.4), (0.0, 5.2, 0.0), "#984436", 300, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_FASCIA)),
    ("Canopy_Cap", "Paint", (18.2, 0.1, 11.2), (0.0, 5.55, 0.0), "#6A6E72", 80, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_CAP)),
    ("Column_00", "Paint", SIZE_COL, (-7.5, 2.475, -4.5), "#8B939C", 90, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_01", "Paint", SIZE_COL, (-7.5, 2.475, 4.5), "#8B939C", 90, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_10", "Paint", SIZE_COL, (0.0, 2.475, -4.5), "#8B939C", 90, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_11", "Paint", SIZE_COL, (0.0, 2.475, 4.5), "#8B939C", 90, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_20", "Paint", SIZE_COL, (7.5, 2.475, -4.5), "#8B939C", 90, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_21", "Paint", SIZE_COL, (7.5, 2.475, 4.5), "#8B939C", 90, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Island_0", "Paint", (0.8, 0.24, 3.0), (-4.2, 0.32, 0.0), "#B4B2A6", 120, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_ISLAND)),
    ("Island_1", "Paint", (0.8, 0.24, 3.0), (4.2, 0.32, 0.0), "#B4B2A6", 120, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_ISLAND)),
    ("Pump_00", "Paint", PUMP_SIZE, (-4.2, 1.39, -0.8), "#56606A", 260, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PUMP)),
    ("Pump_01", "Paint", PUMP_SIZE, (-4.2, 1.39, 0.8), "#56606A", 260, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PUMP)),
    ("Pump_10", "Paint", PUMP_SIZE, (4.2, 1.39, -0.8), "#56606A", 260, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PUMP)),
    ("Pump_11", "Paint", PUMP_SIZE, (4.2, 1.39, 0.8), "#56606A", 260, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PUMP)),
    ("Kiosk_Body", "Paint", (5.0, 2.8, 4.0), (9.0, 1.6, 0.0), "#8C7A64", 520, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_KIOSK)),
    ("Kiosk_Roof", "Paint", (5.6, 0.5, 4.6), (9.0, 3.25, 0.0), "#8B939C", 260, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", style="box", rings=R_ROOF)),
    ("Kiosk_DoorLeaf", "Paint", (0.9, 2.0, 0.14), (10.0, 1.2, -2.0), "#6A5040", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_DOORLEAF)),
    ("Kiosk_DoorThreshold", "Paint", (1.1, 0.1, 0.24), (10.0, 0.25, -2.0), "#907060", 24, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_THRESHOLD)),
    ("Kiosk_DoorHead", "Paint", (1.2, 0.14, 0.2), (10.0, 2.27, -2.0), "#6A5040", 30, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", style="box", rings=R_DOORHEAD)),
    ("Kiosk_WinGlass", "Paint", (1.6, 1.2, 0.14), (8.0, 1.8, -2.0), "#3B4A5A", 160, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINGLASS)),
    ("Kiosk_SideWin", "Paint", (0.14, 1.2, 1.2), (6.5, 1.8, -0.6), "#3B4A5A", 150, "prism",
     dict(axis="x", prof="arch", c=0.0, cap="fan", style="box", rings=R_SIDEWIN)),
    ("Pylon_Pole", "Paint", (0.3, 4.6, 0.3), (-11.0, 2.5, -7.0), "#6A5040", 48, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_PYLON_POLE)),
    ("Pylon_Sign", "Paint", (1.6, 1.6, 0.2), (-11.0, 4.0, -7.0), "#984436", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_PYLON_SIGN)),
    ("Sandbags_A", "Paint", SAND_SIZE, (-8.0, 0.45, -6.5), "#B59E78", 160, "prism",
     dict(axis="x", prof="oct", c=0.14, cap="fan", style="box", rings=R_SANDBAGS_A, scale=S_SANDBAGS_A)),
    ("Sandbags_B", "Paint", SAND_B_SIZE, (2.0, 0.45, -7.4), "#B59E78", 160, "prism",
     dict(axis="x", prof="oct", c=0.14, cap="fan", style="box", rings=R_SANDBAGS_B, scale=S_SANDBAGS_B)),
    ("FillCaps", "Paint", (2.8, 0.12, 1.0), (0.0, 0.26, 6.8), "#56606A", 100, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_FILLCAPS)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "RedrockFuel_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]

TILE_PX = {
    "Apron": 256, "Canopy": 256, "Canopy_Fascia": 256, "Kiosk_Body": 256,
    "Canopy_Cap": 192, "Kiosk_Roof": 192,
    "Pump_00": 192, "Pump_01": 192, "Pump_10": 192, "Pump_11": 192,
    "Kiosk_DoorLeaf": 160, "Pylon_Sign": 160, "Kiosk_WinGlass": 160,
    "Sandbags_A": 160, "Sandbags_B": 160,
    "Island_0": 96, "Island_1": 96, "Kiosk_SideWin": 96, "FillCaps": 96,
    "Pylon_Pole": 96, "Kiosk_DoorHead": 96,
    "Column_00": 64, "Column_01": 64, "Column_10": 64,
    "Column_11": 64, "Column_20": 64, "Column_21": 64, "Kiosk_DoorThreshold": 64,
}


def tile_rects():
    """Shelf-pack the 28 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-TILE_PX[p[0]], p[0]))
    rects = {}
    x = 2
    y = 2
    row_h = 0
    for p in order:
        s = TILE_PX[p[0]]
        if x + s > ATLAS - 2:
            x = 2
            y += row_h + 4
            row_h = 0
        rects[p[0]] = (x, y, x + s, y + s)
        x += s + 4
        row_h = max(row_h, s)
    if y + row_h > ATLAS:
        raise RuntimeError("atlas overflow: %d" % (y + row_h))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "detail", len(DETAIL_PARTS))
    assert len(PARTS) == 28 and tot == 4472 and len(HULL_PARTS) == 28 and not DETAIL_PARTS
    assert len(TILE_PX) == 28 and set(TILE_PX) == set(PART_BY_NAME)
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
