# R2-TOWNHALL-INK-FIX
# GROUND-PASS-9-town-hall
# WALLS-PASS-8-town-hall
# ASSERTS-PASS-7-town-hall
# DOORS-PASS-6-town-hall
# ROOF-PASS-5-town-hall
"""Shared layout for town-hall (spec models/specs/town-hall.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_town_hall.py (inside Blender).

20.0 x 14.0 x 9.0 m two-storey red-brick civic hall: concrete block
foundation (19.6 x 0.6 x 11.6 at y 0..0.6), brick body (19.6 x 7 x 11.6 at
y 0.6..7.6), stone belt course (19.8 x 0.24 x 11.8 at y 3.74..3.98), cornice
with dentil band and parapet cap (20 x 0.4 x 12 at y 7.6..8.0), flat roof slab
(19.2 x 0.2 x 11.2 at y 8.0..8.2), flagpole stump (0.16 x 0.8 x 0.16 at
y 8.2..9.0), blank notice board (1.6 x 0.8 x 0.14 at (3.5, 8.6, -3)), front
portico (floor 6.4 x 0.2 x 1.6 at y 0.4..0.6 z -7..-5.4; pediment roof
7 x 0.4 x 2 at y 3.4..3.8 z -7..-5; 4 stone columns 0.28 x 2.8 x 0.28 at
y 0.6..3.4; 2 steps; double door leaves 1.28 x 3 x 0.2, threshold), rear stoop
(4 x 0.4 x 1.25 at z 5.75..7.0), 4 tall front windows (1.4 x 2.4 x 0.16),
4 tall side windows (0.16 x 2 x 1.2), and 2 sandbag walls (2.4 x 0.5 x 0.6).
All 29 parts hull, 0 detail; building class ink 0.018 m; 4640 paint tris.

Tri counts with the prism generator (n = profile sides, k = rings):
rect fan = 8k, rect flat = 8k - 4, oct flat = 16k - 4, gable fan (n=10) = 20k,
"10" fan (n=10) = 20k.
  Foundation 120 (rect fan k=15), Body 480 (rect fan k=60),
  Belt_Course 96 (rect fan k=12), Cornice 240 (rect fan k=30),
  Roof_Flat 120 (rect fan k=15), Flagpole_Stump 40 ("10" fan k=2),
  Notice_Board 60 (rect flat k=8), Portico_Floor 96 (rect fan k=12),
  Portico_Roof 180 (gable fan k=9), Steps_Lower 48 (rect fan k=6),
  Steps_Upper 48 (rect fan k=6), Rear_Stoop 36 (rect flat k=5),
  4 columns 60 each = 240 (oct flat k=4), Door_Leaf_L/R 140 each = 280
  (rect flat k=18), Door_Threshold 24 (rect fan k=3),
  4 front windows 132 each = 528 (rect flat k=17),
  4 side windows 120 each = 480 (rect fan k=15),
  Sandbags_L/R 120 each = 240 ("10" fan k=6). Total 4640 = spec budget.
"""
import math

ATLAS = 1024
INK_T = 0.018
CLASS = "building"
PREFIX = "TownHall"
ROOT_NAME = "town-hall"

# 15 rings along y 0..0.6; alternate inset 0 / 0.04 (block courses)
R_FOUNDATION = [(round(0.6 * i / 14.0, 5), 0.0) for i in range(15)]
# 60 rings along y 0.6..7.6; alternate inset 0 / 0.035 (brick banding)
R_BODY = [(round(0.6 + 7.0 * i / 59.0, 5), 0.0) for i in range(60)]
# 12 rings along y 3.74..3.98: stone belt course with molded edges
R_BELT = [(1.20, 0.0), (1.22, 0.0), (1.24, 0.015), (1.26, 0.015), (1.28, 0.03), (1.30, 0.03),
          (1.34, 0.03), (1.36, 0.03), (1.38, 0.015), (1.40, 0.015), (1.42, 0.0), (1.44, 0.0)]
assert len(R_BELT) == 12


def _cornice_rings():
    """30 rings along y 7.60..8.00: base, ogee, 9-ring dentil band, 12-ring crown."""
    r = [(round(7.60 + 0.04 * i / 3.0, 4), 0.10) for i in range(4)]
    r += [(7.650, 0.075), (7.660, 0.050), (7.670, 0.030)]
    for i in range(9):
        y = round(7.68 + 0.16 * i / 8.0, 4)
        r.append((y, 0.085 if i % 2 == 1 else 0.055))
    r += [(7.850, 0.030), (7.860, 0.015)]
    for i in range(12):
        y = round(7.87 + 0.13 * i / 11.0, 4)
        r.append((y, 0.0))
    assert len(r) == 30, len(r)
    assert all(r[j][0] < r[j + 1][0] for j in range(29))
    return r


R_CORNICE = _cornice_rings()
# 15 rings along y 8.0..8.2; alternate inset 0 / 0.03 (tar roof ribs)
R_ROOF_FLAT = [(round(-9.6 + 19.2 * i / 32.0, 5), 0.0 if i % 2 == 0 else 0.012) for i in range(33)]
# flagpole stump: 2 rings along y 8.2..9.0, tapered 10-sided prism
R_FLAGPOLE = [(8.2, 0.0), (9.0, 0.0)]
S_FLAGPOLE = [(1.0, 1.0), (0.84, 0.84)]
assert len(R_FLAGPOLE) == 2
# 8 rings along z -3.07..-2.93: blank notice board slab with framed faces
R_NOTICE = [(-3.070, 0.0), (-3.050, 0.0), (-3.040, 0.0), (-3.020, 0.0),
            (-3.000, 0.0), (-2.980, 0.0), (-2.960, 0.0), (-2.930, 0.0)]
assert len(R_NOTICE) == 8
# portico floor: 12 rings along z -7.0..-5.4; alternate inset 0 / 0.03
R_FLOOR = [(round(-6.3 + 0.5 * i / 11.0, 5), 0.0) for i in range(12)]
# 9 rings along z -7.0..-5.0: gable pediment prism
R_PORTICO_ROOF = [(-7.0, 0.0), (-6.94, 0.0), (-6.90, 0.0), (-6.70, 0.0), (-6.40, 0.0),
                  (-6.10, 0.0), (-5.90, 0.0), (-5.84, 0.0), (-5.8, 0.0)]
assert len(R_PORTICO_ROOF) == 9
assert all(R_PORTICO_ROOF[j][0] < R_PORTICO_ROOF[j + 1][0] for j in range(8))
# steps: 6 rings along x each
R_STEP_LOWER = [(-2.2, 0.0), (-2.12, 0.0), (-2.08, 0.0), (2.08, 0.0), (2.12, 0.0), (2.2, 0.0)]
R_STEP_UPPER = [(-1.8, 0.0), (-1.72, 0.0), (-1.68, 0.0), (1.68, 0.0), (1.72, 0.0), (1.8, 0.0)]
assert len(R_STEP_LOWER) == 6 and len(R_STEP_UPPER) == 6
# rear stoop: 5 rings along z 5.75..7.0 (rect flat)
R_REAR_STOOP = [(5.80, 0.0), (5.90, 0.0), (6.10, 0.0), (6.80, 0.0), (7.0, 0.0)]
assert len(R_REAR_STOOP) == 5
# columns: 4 rings along y 0.6..3.4 (oct flat): base, taper, cap
R_COLUMN = [(0.60, 0.0), (0.72, 0.015), (3.28, 0.015), (3.40, 0.0)]
assert len(R_COLUMN) == 4
# door leaf: 18 rings along z -6.0..-5.8, beveled double-sided relief
_DOOR_HALF = [(-6.000, 0.000), (-5.995, 0.000), (-5.990, 0.008), (-5.984, 0.020),
              (-5.975, 0.032), (-5.962, 0.045), (-5.946, 0.058), (-5.930, 0.070),
              (-5.912, 0.078)]
R_DOOR = _DOOR_HALF + [(-11.8 - z, ins) for (z, ins) in reversed(_DOOR_HALF)]
assert len(R_DOOR) == 18
assert all(R_DOOR[j][0] < R_DOOR[j + 1][0] for j in range(17))
# threshold: 3 rings along x -1.4..1.4
R_THRESHOLD = [(-1.4, 0.0), (0.0, 0.0), (1.4, 0.0)]
# front window: 17 rings along y 3.40..5.80; rails, 4 panes (inset 0.045), 3 muntins
R_WINF = [
    (3.400, 0.0),
    (3.520, 0.045), (3.990, 0.045),
    (4.010, 0.0), (4.070, 0.0),
    (4.090, 0.045), (4.560, 0.045),
    (4.580, 0.0), (4.640, 0.0),
    (4.660, 0.045), (5.130, 0.045),
    (5.150, 0.0), (5.210, 0.0),
    (5.230, 0.045), (5.700, 0.045),
    (5.720, 0.0), (5.800, 0.0),
]
assert len(R_WINF) == 17
assert all(R_WINF[j][0] < R_WINF[j + 1][0] for j in range(16))
# side window: 15 rings along y 3.60..5.60; rails, 3 panes (inset 0.042), 2 muntins
R_WINS = [
    (3.600, 0.0), (3.720, 0.0),
    (3.740, 0.042), (4.240, 0.042),
    (4.260, 0.0), (4.320, 0.0),
    (4.340, 0.042), (4.840, 0.042),
    (4.860, 0.0), (4.920, 0.0),
    (4.940, 0.042), (5.440, 0.042),
    (5.480, 0.0), (5.540, 0.0), (5.600, 0.0),
]
assert len(R_WINS) == 15
assert all(R_WINS[j][0] < R_WINS[j + 1][0] for j in range(14))
# sandbags: 6 rings along x, 10-sided prism, 2 lumps (scale 1.0 rings exact AABB)
R_SANDBAGS_L = [(-5.6, 0.0), (-5.35, 0.0), (-4.75, 0.0), (-4.05, 0.0), (-3.45, 0.0), (-3.2, 0.0)]
R_SANDBAGS_R = [(3.2, 0.0), (3.45, 0.0), (4.05, 0.0), (4.75, 0.0), (5.35, 0.0), (5.6, 0.0)]
S_SANDBAGS = [(0.70, 0.70), (0.96, 0.96), (1.00, 1.00), (0.82, 0.82), (1.00, 1.00), (0.70, 0.70)]
assert len(R_SANDBAGS_L) == 6 and len(R_SANDBAGS_R) == 6 and len(S_SANDBAGS) == 6

COL_SIZE = (0.36, 2.8, 0.36)
WIN_F_SIZE = (1.4, 2.4, 0.16)
WIN_S_SIZE = (0.16, 2.0, 1.2)
SAND_SIZE = (2.4, 0.5, 0.6)

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # --------------- TownHall_Paint (29 parts, 4640 tris; all hull) ---------------
    ("Foundation", "Paint", (19.72, 0.6, 12.84), (0.0, 0.3, -0.56), "#8C7A64", 288, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_FOUNDATION)),
    ("Body", "Paint", (19.632, 7.0, 11.632), (0.0, 4.1, 0.0), "#984436", 624, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_BODY)),
    ("Belt_Course", "Paint", (19.8, 0.24, 11.8), (0.0, 1.32, 0.0), "#D6C3A3", 96, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_BELT)),
    ("Cornice", "Paint", (20.0, 0.46, 12.0), (0.0, 7.83, 0.0), "#B8664F", 368, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_CORNICE)),
    ("Roof_Flat", "Paint", (19.2, 0.42, 11.2), (0.0, 8.21, 0.0), "#56606A", 344, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_ROOF_FLAT)),
    ("Flagpole_Stump", "Paint", (0.16, 0.8, 0.16), (0.0, 8.6, 0.0), "#8B939C", 40, "prism",
     dict(axis="y", prof="10", c=0.0, cap="fan", style="box", rings=R_FLAGPOLE, scale=S_FLAGPOLE)),
    ("Notice_Board", "Paint", (1.6, 0.8, 0.14), (3.5, 8.6, -3.0), "#6A5040", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_NOTICE)),
    ("Portico_Floor", "Paint", (6.4, 0.6, 0.5), (0.0, 0.3, -6.05), "#B4B2A6", 96, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_FLOOR)),
    ("Portico_Roof", "Paint", (7.0, 0.48, 1.2), (0.0, 3.62, -6.4), "#D6C3A3", 212, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", style="box", rings=R_PORTICO_ROOF)),
    ("Steps_Lower", "Paint", (4.4, 0.22, 0.35), (0.0, 0.11, -6.825), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_STEP_LOWER)),
    ("Steps_Upper", "Paint", (3.6, 0.42, 0.35), (0.0, 0.21, -6.475), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_STEP_UPPER)),
    ("Rear_Stoop", "Paint", (4.0, 0.42, 1.2), (0.0, 0.21, 6.4), "#8C7A64", 48, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_REAR_STOOP)),
    ("Col_L1", "Paint", COL_SIZE, (-2.7, 2.0, -6.05), "#D6C3A3", 84, "prism",
     dict(axis="y", prof="oct", c=0.03, cap="flat", style="box", rings=R_COLUMN)),
    ("Col_L2", "Paint", COL_SIZE, (-1.9, 2.0, -6.05), "#D6C3A3", 84, "prism",
     dict(axis="y", prof="oct", c=0.03, cap="flat", style="box", rings=R_COLUMN)),
    ("Col_R1", "Paint", COL_SIZE, (1.9, 2.0, -6.05), "#D6C3A3", 84, "prism",
     dict(axis="y", prof="oct", c=0.03, cap="flat", style="box", rings=R_COLUMN)),
    ("Col_R2", "Paint", COL_SIZE, (2.7, 2.0, -6.05), "#D6C3A3", 84, "prism",
     dict(axis="y", prof="oct", c=0.03, cap="flat", style="box", rings=R_COLUMN)),
    ("Door_Leaf_L", "Paint", (1.42, 2.82, 0.22), (-0.71, 2.11, -5.91), "#43332A", 176, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_DOOR)),
    ("Door_Leaf_R", "Paint", (1.42, 2.82, 0.22), (0.71, 2.11, -5.91), "#43332A", 176, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_DOOR)),
    ("Door_Threshold", "Paint", (2.8, 0.1, 0.42), (0.0, 0.65, -6.01), "#B4B2A6", 24, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_THRESHOLD)),
    ("Win_Front_L1", "Paint", (1.56, 2.66, 0.26), (-4.2, 4.61, -5.93), "#3B4A5A", 180, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WINF)),
    ("Win_Front_L2", "Paint", (1.56, 2.66, 0.26), (-6.8, 4.61, -5.93), "#3B4A5A", 180, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WINF)),
    ("Win_Front_R1", "Paint", (1.56, 2.66, 0.26), (4.2, 4.61, -5.93), "#3B4A5A", 180, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WINF)),
    ("Win_Front_R2", "Paint", (1.56, 2.66, 0.26), (6.8, 4.61, -5.93), "#3B4A5A", 180, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WINF)),
    ("Win_Side_L1", "Paint", (0.20, 2.26, 1.36), (-9.90, 4.61, -2.6), "#3B4A5A", 168, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINS)),
    ("Win_Side_L2", "Paint", (0.20, 2.26, 1.36), (-9.90, 4.61, 2.6), "#3B4A5A", 168, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINS)),
    ("Win_Side_R1", "Paint", (0.20, 2.26, 1.36), (9.90, 4.61, -2.6), "#3B4A5A", 168, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINS)),
    ("Win_Side_R2", "Paint", (0.20, 2.26, 1.36), (9.90, 4.61, 2.6), "#3B4A5A", 168, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WINS)),
    ("Sandbags_L", "Paint", SAND_SIZE, (-4.4, 0.25, -6.6), "#B59E78", 120, "prism",
     dict(axis="x", prof="10", c=0.0, cap="fan", style="box", rings=R_SANDBAGS_L, scale=S_SANDBAGS)),
    ("Sandbags_R", "Paint", SAND_SIZE, (4.4, 0.25, -6.6), "#B59E78", 120, "prism",
     dict(axis="x", prof="10", c=0.0, cap="fan", style="box", rings=R_SANDBAGS_R, scale=S_SANDBAGS)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "TownHall_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Body": 256, "Cornice": 256, "Portico_Roof": 256,
    "Foundation": 192, "Win_Front_L1": 192, "Win_Front_L2": 192,
    "Win_Front_R1": 192, "Win_Front_R2": 192,
    "Belt_Course": 160, "Door_Leaf_L": 160, "Door_Leaf_R": 160, "Notice_Board": 160,
    "Portico_Floor": 160, "Roof_Flat": 160, "Sandbags_L": 160, "Sandbags_R": 160,
    "Win_Side_L1": 160, "Win_Side_L2": 160, "Win_Side_R1": 160, "Win_Side_R2": 160,
    "Col_L1": 128, "Col_L2": 128, "Col_R1": 128, "Col_R2": 128,
    "Flagpole_Stump": 128, "Steps_Lower": 128, "Steps_Upper": 128,
    "Door_Threshold": 96, "Rear_Stoop": 96,
}


def tile_rects():
    """Shelf-pack the 29 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "hull_tris", HULL_TRIS,
          "detail", len(DETAIL_PARTS))
    assert len(PARTS) == 29 and tot == 4640 and len(HULL_PARTS) == 29 and not DETAIL_PARTS
    assert HULL_TRIS == 4640
    assert len(TILE_PX) == 29 and set(TILE_PX) == set(PART_BY_NAME)
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
