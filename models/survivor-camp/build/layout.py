# GROUND-PASS-12-survivor-camp
# WALLS-PASS-11-survivor-camp
# DOORS-PASS-10-survivor-camp
# ROOF-PASS-9-survivor-camp
# GROUND-PASS-8-survivor-camp
# WALLS-PASS-7-survivor-camp
# DOORS-PASS-6-survivor-camp
# ROOF-PASS-5-survivor-camp
"""# fixpass1-survivor-camp-layout
Shared layout for survivor-camp (spec models/specs/survivor-camp.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_survivor_camp.py (inside Blender).

14.0 x 12.0 x 6.5 m fortified survivor camp compound: packed dirt and tarp
pad (14 x 0.1 x 12 at y 0..0.1), scrap perimeter walls (back 14 x 1.8 x 0.35
at z 5.8; sides 0.35 x 1.8 x 11.6 at x +-6.8; front halves 5.4 x 1.8 x 0.35 at
x -4.2 / 4.2, z -5.8), gate posts (0.4 x 2.2 x 0.4 at x +-1.6), crossbar
(3.2 x 0.2 x 0.3 at y 2.1), gate leaf (2.8 x 1.7 x 0.14 at y 0.1..1.8), rear
right watchtower (4 legs 0.2 x 4 x 0.2 at y 0.1..4.1; platform 2.8 x 0.25 x
2.8 at y 4.10..4.35; cabin 2.2 x 1.4 x 2.2 at y 4.35..5.75; gable roof
2.8 x 0.75 x 2.8 at y 5.75..6.5), two A-frame tents on the -X side (Tent_A
2.6 x 1.8 x 3.2 at (-4, 0.9, 2); Tent_B 2.4 x 1.6 x 2.8 at (-3.8, 0.8, -2.4)),
trader stall (counter 2.6 x 0.9 x 1 at (0, 0.45, 1); canopy 3 x 0.15 x 1.4 at
y 1.975..2.125; posts 0.12 x 1.975 x 0.12 at (+-1.3, 0.988, 0.4)), campfire
(ring 1.2 x 0.4 x 1.2 at (-0.8, 0.2, -2); charred logs 0.8 x 0.3 x 0.8 at
(-0.8, 0.45, -2); no flame) and stash crate (1 x 0.8 x 0.8 at (2.4, 0.4,
-4.4)).

All 26 parts hull, 0 detail; building class ink 0.030 m; 3988 paint tris.
Tri counts with the prism generator (n = profile sides, k = rings):
rect fan = 8k, rect flat = 8k - 4, pent fan = 10k, gable fan (n=10) = 20k,
"10" fan (n=10) = 20k.
  Camp_Tarp_Ground 120 (rect fan k=15), Wall_Back 140 (rect flat k=18),
  Wall_L / Wall_R 160 each (rect fan k=20), Wall_Front_L/R 90 each
  (pent fan k=9), Gate_Post_L/R 48 each (rect fan k=6), Gate_Crossbar 36
  (rect flat k=5), Gate_Leaf 180 (rect flat k=23), Tower_Post_1..4 36 each =
  144 (rect flat k=5), Tower_Platform 140 (rect flat k=18), Tower_Cabin 260
  (rect flat k=33), Tower_Roof 240 (gable fan k=12), Tent_A 300 (gable fan
  k=15), Tent_B 260 (gable fan k=13), Trader_Counter 160 (rect fan k=20),
  Trader_Canopy 140 (rect flat k=18), Trader_Post_L/R 24 each (rect fan k=3),
  Campfire_Ring 120 ("10" fan k=6), Campfire_Logs 90 (pent fan k=9),
  Stash_Crate 90 (pent fan k=9). Total 3748 (3064 + 72 roof boxes
  + 60 Gate_Leaf frame boxes + 144 Tower_Cabin corner/casing boxes
  + 336 perimeter wall boxes + 72 pad edge curb / tarp field / gate apron boxes
  + 216 tent ridge cap / seam strip boxes + 24 window pane / door leaf boxes).
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "SurvivorCamp"
ROOT_NAME = "survivor-camp"

# dirt pad: 15 rings along y 0..0.1; alternate inset 0 / 0.03
R_PAD = [(round(0.08 * i / 14.0, 5), 0.0 if i % 2 == 0 else 0.02) for i in range(15)]
# back wall: 18 rings along x -7..7; alternate inset 0 / 0.03 (corrugated/plank ribs)
R_WALL_BACK = [(round(-6.96 + 13.92 * i / 17.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(18)]
# side walls: 20 rings along z -5.8..5.8; alternate inset 0 / 0.03
R_WALL_SIDE = [(round(-5.76 + 11.52 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(20)]
# front wall halves: 9 rings along x (pent fan); left -6.9..-1.5, right 1.5..6.9
R_WALL_FRONT_L = [(round(-6.88 + 5.36 * i / 8.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(9)]
R_WALL_FRONT_R = [(round(1.52 + 5.36 * i / 8.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(9)]
# gate posts: 6 rings along y 0..2.2 (chamfered base and cap)
R_GATE_POST = [(0.0, 0.0), (0.08, 0.025), (0.14, 0.025), (2.06, 0.025), (2.12, 0.025), (2.2, 0.0)]
# crossbar: 5 rings along x -1.6..1.6 (rect flat)
R_CROSSBAR = [(-1.6, 0.0), (-1.52, 0.0), (-0.4, 0.03), (1.52, 0.0), (1.6, 0.0)]
# gate leaf: 23 rings along x -1.4..1.4; vertical plank ridges (inset 0.03)
R_GATE_LEAF = [(round(-1.4 + 2.8 * i / 22.0, 5), 0.0 if i % 2 == 0 else 0.015) for i in range(23)]
# tower legs: 5 rings along y 0.1..4.1 (rect flat), chamfered ends
R_TOWER_POST = [(0.10, 0.0), (0.22, 0.02), (2.10, 0.02), (3.98, 0.02), (4.10, 0.0)]
# platform: 18 rings along x 3.4..6.2; deck plank ridges (inset 0.035)
R_TOWER_PLATFORM = [(round(3.4 + 2.8 * i / 17.0, 5), 0.0 if i % 2 == 0 else 0.035) for i in range(18)]
# lookout cabin: 33 rings along y 4.35..5.75; slatted rail bands (inset 0.06)
R_TOWER_CABIN = [(round(4.35 + 1.4 * i / 32.0, 5), 0.0 if i % 2 == 0 else 0.025) for i in range(33)]
# tower roof: 12 rings along z 2.6..5.4; gable prism with standing seams (inset 0.04)
R_TOWER_ROOF = [(round(2.6 + 2.8 * i / 11.0, 5), 0.0 if i % 2 == 0 else 0.012) for i in range(12)]
# tents: gable prisms along z, canvas folds (inset 0.05 / 0.04)
R_TENT_A = [(round(0.4 + 3.2 * i / 14.0, 5), 0.0 if i % 2 == 0 else 0.05) for i in range(15)]
R_TENT_B = [(round(-3.8 + 2.8 * i / 12.0, 5), 0.0 if i % 2 == 0 else 0.04) for i in range(13)]
# trader counter: 20 rings along x -1.3..1.3; board ridges (inset 0.03)
R_COUNTER = [(round(-1.3 + 2.6 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(20)]
# trader canopy: 18 rings along z 0.3..1.7 (rect flat); tarp folds (inset 0.035)
R_CANOPY = [(round(0.3 + 1.4 * i / 17.0, 5), 0.0 if i % 2 == 0 else 0.012) for i in range(18)]
# trader posts: 3 rings along y 0.0005..1.9755 (rect fan k=3)
R_TRADER_POST = [(0.0005, 0.0), (0.988, 0.01), (1.9755, 0.0)]
# campfire stone ring: 6 rings along y 0..0.4 ("10" fan k=6), alternate inset 0 / 0.05
R_FIRE_RING = [(round(0.4 * i / 5.0, 4), 0.0 if i % 2 == 0 else 0.05) for i in range(6)]
# charred logs mound: 9 rings along y 0.3..0.6 (pent fan k=9), alternate inset 0 / 0.05
R_FIRE_LOGS = [(round(0.3 + 0.3 * i / 8.0, 4), 0.0 if i % 2 == 0 else 0.05) for i in range(9)]
# stash crate: 9 rings along z -4.8..-4.0 (pent fan k=9, peaked lid), slat ridges 0.035
R_STASH = [(round(-4.8 + 0.8 * i / 8.0, 5), 0.0 if i % 2 == 0 else 0.035) for i in range(9)]

for _nm, _r, _k in (("PAD", R_PAD, 15), ("WALL_BACK", R_WALL_BACK, 18), ("WALL_SIDE", R_WALL_SIDE, 20),
                    ("WALL_FRONT_L", R_WALL_FRONT_L, 9), ("WALL_FRONT_R", R_WALL_FRONT_R, 9),
                    ("GATE_POST", R_GATE_POST, 6), ("CROSSBAR", R_CROSSBAR, 5), ("GATE_LEAF", R_GATE_LEAF, 23),
                    ("TOWER_POST", R_TOWER_POST, 5), ("TOWER_PLATFORM", R_TOWER_PLATFORM, 18),
                    ("TOWER_CABIN", R_TOWER_CABIN, 33), ("TOWER_ROOF", R_TOWER_ROOF, 12),
                    ("TENT_A", R_TENT_A, 15), ("TENT_B", R_TENT_B, 13), ("COUNTER", R_COUNTER, 20),
                    ("CANOPY", R_CANOPY, 18), ("TRADER_POST", R_TRADER_POST, 3),
                    ("FIRE_RING", R_FIRE_RING, 6), ("FIRE_LOGS", R_FIRE_LOGS, 9), ("STASH", R_STASH, 9)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

WALL_BACK_SIZE = (14.0, 1.8, 0.35)
WALL_SIDE_SIZE = (0.35, 1.8, 11.6)
WALL_FRONT_SIZE = (5.4, 1.8, 0.35)
GATE_POST_SIZE = (0.4, 2.2, 0.4)
TOWER_POST_SIZE = (0.2, 4.0, 0.2)
TRADER_POST_SIZE = (0.12, 1.975, 0.12)

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # --------------- SurvivorCamp_Paint (26 parts, 3988 tris; all hull) ---------------
    ("Camp_Tarp_Ground", "Paint", (14.0, 0.12, 12.0), (0.0, 0.06, 0.0), "#8C7A64", 192, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_PAD)),
    ("Wall_Back", "Paint", WALL_BACK_SIZE, (0.0, 1.0, 5.8), "#7E8890", 212, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_WALL_BACK)),
    ("Wall_L", "Paint", WALL_SIDE_SIZE, (-6.8, 1.0, 0.0), "#7E8890", 232, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_WALL_SIDE)),
    ("Wall_R", "Paint", WALL_SIDE_SIZE, (6.8, 1.0, 0.0), "#7E8890", 232, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_WALL_SIDE)),
    ("Wall_Front_L", "Paint", WALL_FRONT_SIZE, (-4.2, 1.0, -5.8), "#7E8890", 150, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", style="box", rings=R_WALL_FRONT_L)),
    ("Wall_Front_R", "Paint", WALL_FRONT_SIZE, (4.2, 1.0, -5.8), "#7E8890", 150, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", style="box", rings=R_WALL_FRONT_R)),
    ("Gate_Post_L", "Paint", GATE_POST_SIZE, (-1.6, 1.2, -5.8), "#6A5040", 48, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_GATE_POST)),
    ("Gate_Post_R", "Paint", GATE_POST_SIZE, (1.6, 1.2, -5.8), "#6A5040", 48, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_GATE_POST)),
    ("Gate_Crossbar", "Paint", (3.2, 0.2, 0.3), (0.0, 2.2, -5.8), "#6A5040", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_CROSSBAR)),
    ("Gate_Leaf", "Paint", (2.8, 1.7, 0.14), (0.0, 0.95, -5.8), "#6A5040", 240, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_GATE_LEAF)),
    ("Tower_Post_1", "Paint", TOWER_POST_SIZE, (4.0, 2.1, 3.2), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_TOWER_POST)),
    ("Tower_Post_2", "Paint", TOWER_POST_SIZE, (5.6, 2.1, 3.2), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_TOWER_POST)),
    ("Tower_Post_3", "Paint", TOWER_POST_SIZE, (4.0, 2.1, 4.8), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_TOWER_POST)),
    ("Tower_Post_4", "Paint", TOWER_POST_SIZE, (5.6, 2.1, 4.8), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_TOWER_POST)),
    ("Tower_Platform", "Paint", (2.8, 0.25, 2.8), (4.8, 4.225, 4.0), "#907060", 140, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_TOWER_PLATFORM)),
    ("Tower_Cabin", "Paint", (2.2, 1.4, 2.2), (4.8, 5.05, 4.0), "#6A5040", 428, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_TOWER_CABIN)),
    ("Tower_Roof", "Paint", (2.92, 0.78, 2.8), (4.8, 6.11, 4.0), "#8B939C", 276, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", style="box", rings=R_TOWER_ROOF)),
    ("Tent_A", "Paint", (2.6, 1.8, 3.2), (-4.0, 1.0, 2.0), "#6E7048", 408, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", style="box", rings=R_TENT_A)),
    ("Tent_B", "Paint", (2.4, 1.6, 2.8), (-3.8, 0.9, -2.4), "#B59E78", 368, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", style="box", rings=R_TENT_B)),
    ("Trader_Counter", "Paint", (2.6, 0.9, 1.0), (0.0, 0.55, 1.0), "#907060", 160, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_COUNTER)),
    ("Trader_Canopy", "Paint", (3.0, 0.15, 1.4), (0.0, 2.15, 1.0), "#B59E78", 176, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_CANOPY)),
    ("Trader_Post_L", "Paint", TRADER_POST_SIZE, (-1.3, 1.088, 0.4), "#6A5040", 24, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_TRADER_POST)),
    ("Trader_Post_R", "Paint", TRADER_POST_SIZE, (1.3, 1.088, 0.4), "#6A5040", 24, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_TRADER_POST)),
    ("Campfire_Ring", "Paint", (1.2, 0.4, 1.2), (-0.8, 0.3, -2.0), "#7A756C", 120, "prism",
     dict(axis="y", prof="10", c=0.0, cap="fan", style="box", rings=R_FIRE_RING)),
    ("Campfire_Logs", "Paint", (0.8, 0.3, 0.8), (-0.8, 0.55, -2.0), "#43332A", 90, "prism",
     dict(axis="y", prof="pent", c=0.0, cap="fan", style="box", rings=R_FIRE_LOGS)),
    ("Stash_Crate", "Paint", (1.0, 0.8, 0.8), (2.4, 0.5, -4.4), "#6A5040", 90, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", style="box", rings=R_STASH)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "SurvivorCamp_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

# region-polish extras (ROOF-PASS-5-survivor-camp): raised boxes inside each part AABB.
# SHRINK trims the base prism symmetrically so raised trim can reach the AABB edge.
SHRINK = {"Gate_Leaf": (0.0, 0.0, 0.03), "Tower_Cabin": (0.06, 0.0, 0.06),
          "Wall_Back": (0.0, 0.04, 0.04), "Wall_L": (0.04, 0.04, 0.0),
          "Wall_R": (0.04, 0.04, 0.0), "Wall_Front_L": (0.0, 0.04, 0.04),
          "Wall_Front_R": (0.0, 0.04, 0.04), "Camp_Tarp_Ground": (0.20, 0.0, 0.20)}
EXTRAS = {
    "Camp_Tarp_Ground": [
        (-7.00, 7.00, 0.00, 0.12, -6.00, -5.90),   # front edge curb
        (-7.00, 7.00, 0.00, 0.12, 5.90, 6.00),     # back edge curb
        (-7.00, -6.90, 0.00, 0.12, -5.90, 5.90),   # left edge curb
        (6.90, 7.00, 0.00, 0.12, -5.90, 5.90),     # right edge curb
        (-5.80, 5.80, 0.10, 0.12, -5.00, 5.00),    # dirt tarp pad field (top y 0.12)
        (-1.50, 1.50, 0.10, 0.12, -5.90, -5.00),   # gate apron (top y 0.12)
    ],
    "Wall_Back": [
        (-7.00, -6.90, 0.10, 1.90, 5.625, 5.975),  # corner board
        (6.90, 7.00, 0.10, 1.90, 5.625, 5.975),    # corner board
        (-6.90, 6.90, 1.82, 1.90, 5.625, 5.975),   # top cap rail
        (-6.90, 6.90, 0.10, 0.20, 5.625, 5.975),   # base trim rail
        (-2.35, -2.25, 0.20, 1.82, 5.90, 5.975),   # trim strip
        (2.25, 2.35, 0.20, 1.82, 5.90, 5.975),     # trim strip
    ],
    "Wall_L": [
        (-6.975, -6.625, 0.10, 1.90, -5.80, -5.70),  # corner board
        (-6.975, -6.625, 0.10, 1.90, 5.70, 5.80),    # corner board
        (-6.975, -6.625, 1.82, 1.90, -5.70, 5.70),   # top cap rail
        (-6.975, -6.625, 0.10, 0.20, -5.70, 5.70),   # base trim rail
        (-6.975, -6.90, 0.20, 1.82, -2.00, -1.90),   # trim strip
        (-6.975, -6.90, 0.20, 1.82, 1.90, 2.00),     # trim strip
    ],
    "Wall_R": [
        (6.625, 6.975, 0.10, 1.90, -5.80, -5.70),    # corner board
        (6.625, 6.975, 0.10, 1.90, 5.70, 5.80),      # corner board
        (6.625, 6.975, 1.82, 1.90, -5.70, 5.70),     # top cap rail
        (6.625, 6.975, 0.10, 0.20, -5.70, 5.70),     # base trim rail
        (6.90, 6.975, 0.20, 1.82, -2.00, -1.90),     # trim strip
        (6.90, 6.975, 0.20, 1.82, 1.90, 2.00),       # trim strip
    ],
    "Wall_Front_L": [
        (-6.90, -6.80, 0.10, 1.90, -5.975, -5.625),  # corner board
        (-1.60, -1.50, 0.10, 1.90, -5.975, -5.625),  # corner board
        (-6.80, -1.60, 1.82, 1.90, -5.975, -5.625),  # top cap rail
        (-6.80, -1.60, 0.10, 0.20, -5.975, -5.625),  # base trim rail
        (-4.25, -4.15, 0.20, 1.82, -5.975, -5.90),   # trim strip
    ],
    "Wall_Front_R": [
        (1.50, 1.60, 0.10, 1.90, -5.975, -5.625),    # corner board
        (6.80, 6.90, 0.10, 1.90, -5.975, -5.625),    # corner board
        (1.60, 6.80, 1.82, 1.90, -5.975, -5.625),    # top cap rail
        (1.60, 6.80, 0.10, 0.20, -5.975, -5.625),    # base trim rail
        (4.15, 4.25, 0.20, 1.82, -5.975, -5.90),     # trim strip
    ],
    "Tent_A": [
        (-4.0400, -3.9600, 1.8700, 1.9000, 0.4000, 3.6000),
        (-4.6864, -4.5741, 1.5808, 1.6834, 0.4000, 3.6000),
        (-3.7816, -3.7067, 1.7766, 1.8792, 0.4000, 3.6000),
        (-4.4805, -4.3682, 1.6442, 1.7467, 0.4000, 3.6000),
        (-3.6443, -3.5694, 1.7133, 1.8158, 0.4000, 3.6000),
        (-4.2746, -4.1622, 1.7075, 1.8101, 0.4000, 3.6000),
        (-3.5070, -3.4322, 1.6499, 1.7525, 0.4000, 3.6000),
        (-4.0686, -3.9563, 1.7709, 1.8734, 0.4000, 3.6000),
        (-3.3698, -3.2949, 1.5866, 1.6891, 0.4000, 3.6000),
    ],
    "Tent_B": [
        (-3.8400, -3.7600, 1.6700, 1.7000, -3.8000, -1.0000),
        (-4.4336, -4.3299, 1.4096, 1.5083, -3.8000, -1.0000),
        (-3.5984, -3.5293, 1.5837, 1.6824, -3.8000, -1.0000),
        (-4.2435, -4.1398, 1.4659, 1.5646, -3.8000, -1.0000),
        (-3.4717, -3.4026, 1.5274, 1.6261, -3.8000, -1.0000),
        (-4.0534, -3.9498, 1.5222, 1.6210, -3.8000, -1.0000),
        (-3.3450, -3.2758, 1.4710, 1.5698, -3.8000, -1.0000),
        (-3.8634, -3.7597, 1.5786, 1.6773, -3.8000, -1.0000),
        (-3.2182, -3.1491, 1.4147, 1.5134, -3.8000, -1.0000),
    ],
    "Gate_Leaf": [
        (-1.40, -1.30, 0.10, 1.80, -5.87, -5.73),  # left frame stile
        (1.30, 1.40, 0.10, 1.80, -5.87, -5.73),    # right frame stile
        (-1.30, 1.30, 1.70, 1.80, -5.87, -5.84),   # lintel / top rail
        (-1.30, 1.30, 0.10, 0.20, -5.87, -5.84),   # sill / bottom rail
        (0.55, 0.75, 0.86, 1.04, -5.87, -5.84),    # latch plate
    ],
    "Tower_Cabin": [
        (3.70, 3.79, 4.35, 5.75, 2.90, 2.99),   # corner board
        (5.81, 5.90, 4.35, 5.75, 2.90, 2.99),   # corner board
        (3.70, 3.79, 4.35, 5.75, 5.01, 5.10),   # corner board
        (5.81, 5.90, 4.35, 5.75, 5.01, 5.10),   # corner board
        (4.10, 5.50, 4.55, 4.62, 2.90, 2.97),   # window sill
        (4.10, 5.50, 5.18, 5.25, 2.90, 2.97),   # window lintel
        (4.15, 4.25, 4.62, 5.18, 2.90, 2.95),   # window jamb L
        (5.35, 5.45, 4.62, 5.18, 2.90, 2.95),   # window jamb R
        (3.70, 3.75, 4.35, 5.10, 3.75, 3.83),   # door jamb L
        (3.70, 3.75, 4.35, 5.10, 4.27, 4.35),   # door jamb R
        (3.70, 3.75, 5.04, 5.10, 3.75, 4.35),   # door lintel
        (3.70, 3.78, 4.35, 4.41, 3.75, 4.35),   # door threshold / sill
        (4.25, 5.35, 4.62, 5.18, 2.92, 2.97),   # recessed window pane
        (3.72, 3.76, 4.41, 5.04, 3.83, 4.27),   # recessed door leaf
    ],
    "Tower_Roof": [
        (4.70, 4.90, 6.44, 6.50, 2.6, 5.4),   # ridge cap
        (3.34, 3.46, 5.72, 5.80, 2.6, 5.4),   # left eave gutter lip / fascia
        (6.14, 6.26, 5.72, 5.80, 2.6, 5.4),   # right eave gutter lip / fascia
    ],
    "Trader_Canopy": [
        (-1.50, 1.50, 2.075, 2.125, 0.30, 0.36),  # front fascia / gutter lip
        (-1.50, 1.50, 2.075, 2.125, 1.64, 1.70),  # back fascia lip
        (-1.50, 1.50, 2.200, 2.225, 0.94, 1.06),  # ridge batten
    ],
}

TILE_PX = {
    "Tent_A": 256, "Tent_B": 256, "Wall_Back": 256,
    "Gate_Leaf": 192, "Tower_Cabin": 192, "Tower_Roof": 192, "Wall_L": 192, "Wall_R": 192,
    "Camp_Tarp_Ground": 160, "Tower_Platform": 160, "Trader_Counter": 160, "Trader_Canopy": 160,
    "Wall_Front_L": 160, "Wall_Front_R": 160, "Campfire_Ring": 160, "Stash_Crate": 160,
    "Gate_Post_L": 128, "Gate_Post_R": 128, "Tower_Post_1": 128, "Tower_Post_2": 128,
    "Tower_Post_3": 128, "Tower_Post_4": 128, "Campfire_Logs": 128,
    "Gate_Crossbar": 96, "Trader_Post_L": 96, "Trader_Post_R": 96,
}


def tile_rects():
    """Shelf-pack the 26 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 26 and tot == 3988 and len(HULL_PARTS) == 26 and not DETAIL_PARTS
    assert HULL_TRIS == 3988
    assert len(TILE_PX) == 26 and set(TILE_PX) == set(PART_BY_NAME)
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
