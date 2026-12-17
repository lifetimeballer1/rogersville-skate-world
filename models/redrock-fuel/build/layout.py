# ROOF-PASS-8-redrock-fuel
# GROUND-PASS-7-redrock-fuel
# WALLS-PASS-6-redrock-fuel
# DOORS-PASS-5-redrock-fuel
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
R_CANOPY = [(round(4.75 + 0.10 * i / 27.0, 5), 0.0) for i in range(28)]


def _fascia_rings():
    """38 rings along y 4.85..5.55: raised trim bands + recessed ribbed field."""
    r = [(round(4.85 + 0.085 * i / 7.0, 5), 0.0) for i in range(8)]
    r += [(4.945, 0.035), (4.960, 0.050)]
    for i in range(18):
        y = round(4.99 + 0.41 * i / 17.0, 5)
        r.append((y, 0.050 if i % 3 == 1 else 0.035))
    r += [(5.415, 0.050), (5.430, 0.035)]
    r += [(round(5.44 + 0.06 * i / 7.0, 5), 0.0) for i in range(8)]
    assert len(r) == 38, len(r)
    assert all(r[j][0] < r[j + 1][0] for j in range(len(r) - 1))
    return r


R_FASCIA = _fascia_rings()
# 10 rings along y 5.5..5.6; alternate inset 0 / 0.04 (cap edge)
R_CAP = [(round(5.5 + 0.1 * i / 9.0, 5), 0.0 if i % 2 == 0 else 0.04) for i in range(10)]
# 3 rings along y 0.20..4.75: base ring, collar, tapered top inset 0.055
R_COLUMN = [(0.20, 0.0), (4.62, 0.0), (4.75, 0.055)]
# 15 rings along z -1.5..1.5: ends full, hazard field insets 0.03 / 0.045
R_ISLAND = [(-1.50, 0.0), (-1.44, 0.0), (-1.40, 0.0), (-1.10, 0.0), (-1.00, 0.0),
            (-0.60, 0.0), (-0.50, 0.0), (0.00, 0.0), (0.50, 0.0), (0.60, 0.0),
            (1.00, 0.0), (1.10, 0.0), (1.40, 0.0), (1.44, 0.0), (1.50, 0.0)]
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
R_KIOSK = [(round(0.2 + 2.8 * i / 64.0, 5), 0.0) for i in range(65)]
# 13 rings along z -2.3..2.3: gable roof with 3 standing seams at z -1.2 / 0 / 1.2
R_ROOF = [(-2.30, 0.0), (-2.20, 0.0)]
for _s in (-1.2, 0.0, 1.2):
    R_ROOF += [(_s - 0.04, 0.0), (_s, 0.045), (_s + 0.04, 0.0)]
R_ROOF += [(2.20, 0.0), (2.30, 0.0)]
assert len(R_ROOF) == 13
# 18 rings along z -2.07..-1.93: beveled door leaf, raised panel front and back
_DOOR_FRONT = [
    (-2.140, 0.000), (-2.134, 0.000), (-2.130, 0.014), (-2.122, 0.030),
    (-2.114, 0.030), (-2.110, 0.045), (-2.102, 0.045), (-2.098, 0.060),
    (-2.084, 0.060), (-2.064, 0.014),
]
_MIRROR = [(-4.14 - z, ins) for (z, ins) in _DOOR_FRONT[:8]]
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
R_SIDEWIN = [(round(6.36 + 0.14 * i / 14.0, 5), 0.0 if i in (0, 1, 13, 14) else 0.02)
             for i in range(15)]
# pylon pole: 6 rings along y 0.20..4.80
R_PYLON_POLE = [(0.20, 0.0), (0.50, 0.0), (2.60, 0.0), (2.70, 0.015), (3.12, 0.015), (3.20, 0.0)]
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
    ("Apron", "Paint", (24.0, 0.24, 16.0), (0.0, 0.12, 0.0), "#B4B2A6", 220, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_APRON)),
    ("Canopy", "Paint", (18.0, 0.1, 11.0), (0.0, 4.8, 0.0), "#7E8890", 220, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_CANOPY)),
    ("Canopy_Fascia", "Paint", (18.4, 0.65, 11.64), (0.0, 5.175, 0.0), "#984436", 324, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_FASCIA)),
    ("Canopy_Cap", "Paint", (18.2, 0.1, 11.44), (0.0, 5.55, 0.0), "#6A6E72", 104, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_CAP)),
    ("Column_00", "Paint", (0.38, 4.55, 0.38), (-7.5, 2.475, -4.5), "#8B939C", 114, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_01", "Paint", (0.38, 4.55, 0.38), (-7.5, 2.475, 4.5), "#8B939C", 114, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_10", "Paint", (0.38, 4.55, 0.38), (0.0, 2.475, -4.5), "#8B939C", 114, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_11", "Paint", (0.38, 4.55, 0.38), (0.0, 2.475, 4.5), "#8B939C", 114, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_20", "Paint", (0.38, 4.55, 0.38), (7.5, 2.475, -4.5), "#8B939C", 114, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Column_21", "Paint", (0.38, 4.55, 0.38), (7.5, 2.475, 4.5), "#8B939C", 114, "prism",
     dict(axis="y", prof="15", c=0.0, cap="fan", style="box", rings=R_COLUMN)),
    ("Island_0", "Paint", (0.8, 0.30, 3.0), (-4.2, 0.35, 0.0), "#B4B2A6", 144, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_ISLAND)),
    ("Island_1", "Paint", (0.8, 0.30, 3.0), (4.2, 0.35, 0.0), "#B4B2A6", 144, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_ISLAND)),
    ("Pump_00", "Paint", (0.74, 1.98, 0.54), (-4.2, 1.43, -0.8), "#56606A", 272, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PUMP)),
    ("Pump_01", "Paint", (0.74, 1.98, 0.54), (-4.2, 1.43, 0.8), "#56606A", 272, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PUMP)),
    ("Pump_10", "Paint", (0.74, 1.98, 0.54), (4.2, 1.43, -0.8), "#56606A", 272, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PUMP)),
    ("Pump_11", "Paint", (0.74, 1.98, 0.54), (4.2, 1.43, 0.8), "#56606A", 272, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PUMP)),
    ("Kiosk_Body", "Paint", (5.12, 2.8, 4.12), (9.0, 1.6, 0.0), "#8C7A64", 568, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_KIOSK)),
    ("Kiosk_Roof", "Paint", (5.6, 0.62, 4.84), (9.0, 3.31, 0.0), "#8B939C", 296, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", style="box", rings=R_ROOF)),
    ("Kiosk_DoorLeaf", "Paint", (0.9, 2.0, 0.17), (10.0, 1.3, -2.085), "#6A5040", 176, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_DOORLEAF)),
    ("Kiosk_DoorThreshold", "Paint", (1.1, 0.13, 0.24), (10.0, 0.265, -2.12), "#907060", 48, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_THRESHOLD)),
    ("Kiosk_DoorHead", "Paint", (1.2, 0.14, 0.23), (10.0, 2.37, -2.115), "#6A5040", 54, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", style="box", rings=R_DOORHEAD)),
    ("Kiosk_WinGlass", "Paint", (1.7, 1.3, 0.17), (8.0, 1.8, -2.085), "#3B4A5A", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINGLASS)),
    ("Kiosk_SideWin", "Paint", (0.17, 1.3, 1.3), (6.415, 1.8, -0.6), "#3B4A5A", 174, "prism",
     dict(axis="x", prof="arch", c=0.0, cap="fan", style="box", rings=R_SIDEWIN)),
    ("Pylon_Pole", "Paint", (0.38, 3.0, 0.38), (-11.0, 1.7, -7.0), "#6A5040", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_PYLON_POLE)),
    ("Pylon_Sign", "Paint", (1.64, 1.6, 0.24), (-11.0, 4.0, -7.0), "#984436", 188, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_PYLON_SIGN)),
    ("Sandbags_A", "Paint", (3.0, 0.54, 0.6), (-8.0, 0.47, -6.5), "#B59E78", 184, "prism",
     dict(axis="x", prof="oct", c=0.14, cap="fan", style="box", rings=R_SANDBAGS_A, scale=S_SANDBAGS_A)),
    ("Sandbags_B", "Paint", (2.4, 0.54, 0.6), (2.0, 0.47, -7.4), "#B59E78", 184, "prism",
     dict(axis="x", prof="oct", c=0.14, cap="fan", style="box", rings=R_SANDBAGS_B, scale=S_SANDBAGS_B)),
    ("FillCaps", "Paint", (2.8, 0.18, 1.0), (0.0, 0.29, 6.8), "#56606A", 124, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_FILLCAPS)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}


# DOORS-PASS-5-redrock-fuel: handle, hinges, nosings, brackets, sills/lintels.
def door_extras(name):
    boxes = []
    if name == "Kiosk_DoorLeaf":
        boxes = [
            (10.28, 10.36, 1.15, 1.25, -2.17, -2.14),   # handle
            (9.58, 9.66, 1.55, 1.65, -2.16, -2.14),     # upper hinge
            (9.58, 9.66, 0.95, 1.05, -2.16, -2.14),     # lower hinge
        ]
    elif name == "Kiosk_DoorThreshold":
        boxes = [
            (9.45, 9.55, 0.30, 0.33, -2.24, -2.00),
            (10.45, 10.55, 0.30, 0.33, -2.24, -2.00),
        ]
    elif name == "Kiosk_DoorHead":
        boxes = [
            (9.40, 9.48, 2.30, 2.44, -2.23, -2.20),
            (10.52, 10.60, 2.30, 2.44, -2.23, -2.20),
        ]
    elif name == "Kiosk_WinGlass":
        boxes = [
            (7.15, 8.85, 1.15, 1.20, -2.17, -2.00),
            (7.15, 8.85, 2.40, 2.45, -2.17, -2.00),
        ]
    elif name == "Kiosk_SideWin":
        boxes = [
            (6.33, 6.36, 1.15, 1.20, -1.25, 0.05),
            (6.33, 6.36, 2.40, 2.45, -1.25, 0.05),
        ]
    if not boxes:
        return [], []
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs



# WALLS-PASS-6-redrock-fuel: corner boards, collars, pump caps, sign caps.
def wall_extras(name):
    boxes = []
    if name == "Kiosk_Body":
        for sx in (-1, 1):
            for sz in (-1, 1):
                x0 = 6.44 if sx < 0 else 11.44
                x1 = 6.56 if sx < 0 else 11.56
                z0 = -2.06 if sz < 0 else 1.94
                z1 = -1.94 if sz < 0 else 2.06
                boxes.append((x0, x1, 0.20, 3.00, z0, z1))
    elif name.startswith("Column_"):
        cx = (-7.5, 0.0, 7.5)[int(name[-2])]
        cz = (-4.5, 4.5)[int(name[-1])]
        boxes = [
            (cx - 0.19, cx + 0.19, 0.20, 0.32, cz - 0.19, cz + 0.19),
            (cx - 0.19, cx + 0.19, 4.63, 4.75, cz - 0.19, cz + 0.19),
        ]
    elif name.startswith("Pump_"):
        cx = (-4.2, 4.2)[int(name[-2])]
        cz = (-0.8, 0.8)[int(name[-1])]
        boxes = [(cx - 0.37, cx + 0.37, 2.34, 2.42, cz - 0.27, cz + 0.27)]
    elif name == "Pylon_Pole":
        boxes = [(-11.19, -10.81, 0.20, 0.32, -7.19, -6.81)]
    elif name == "Pylon_Sign":
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0 = -11.82 if sx < 0 else -10.30
                x1 = -11.70 if sx < 0 else -10.18
                y0 = 3.20 if sy < 0 else 4.68
                y1 = 3.32 if sy < 0 else 4.80
                boxes.append((x0, x1, y0, y1, -7.12, -6.88))
    if not boxes:
        return [], []
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs




# GROUND-PASS-7-redrock-fuel: apron joints, island kerbs, sandbag straps, fillcap lips.
def ground_extras(name):
    boxes = []
    if name == "Apron":
        for x in (-6.0, 0.0, 6.0):
            boxes.append((x - 0.06, x + 0.06, 0.20, 0.24, -7.6, 7.6))
        for z in (-2.67, 2.67):
            boxes.append((-11.6, 11.6, 0.20, 0.24, z - 0.06, z + 0.06))
    elif name in ("Island_0", "Island_1"):
        cx = -4.2 if name.endswith("0") else 4.2
        boxes = [
            (cx - 0.36, cx + 0.36, 0.44, 0.50, -1.50, -1.38),
            (cx - 0.36, cx + 0.36, 0.44, 0.50, 1.38, 1.50),
        ]
    elif name == "Sandbags_A":
        boxes = [
            (-8.90, -8.70, 0.70, 0.74, -6.78, -6.22),
            (-7.30, -7.10, 0.70, 0.74, -6.78, -6.22),
        ]
    elif name == "Sandbags_B":
        boxes = [
            (1.10, 1.30, 0.70, 0.74, -7.68, -7.12),
            (2.70, 2.90, 0.70, 0.74, -7.68, -7.12),
        ]
    elif name == "FillCaps":
        boxes = [
            (-1.40, -1.32, 0.32, 0.38, 6.30, 7.30),
            (1.32, 1.40, 0.32, 0.38, 6.30, 7.30),
        ]
    if not boxes:
        return [], []
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs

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
    assert len(PARTS) == 28 and tot == 5168 and len(HULL_PARTS) == 28 and not DETAIL_PARTS
    assert len(TILE_PX) == 28 and set(TILE_PX) == set(PART_BY_NAME)
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
