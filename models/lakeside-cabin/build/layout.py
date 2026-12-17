"""Shared layout for lakeside-cabin (spec models/specs/lakeside-cabin.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_lakeside_cabin.py (inside Blender).

10.0 x 8.0 x 4.5 m lakeside fishing cabin: cinder-block foundation skirting
(6 x 0.5 x 4 at y 0..0.5, z 0.8), weathered wood cabin body (6 x 2.4 x 4 at
y 0.5..2.9), rusted tin gable roof (7 x 1.4 x 5 at y 2.9..4.3, 10 standing
seams), 8-sided stovepipe (0.16 x 0.7 x 0.16 at y 3.8..4.5), covered porch
(deck 6 x 0.24 x 2.4 at y 0..0.24, z -3.6..-1.2; posts 0.16 x 2 x 0.16 at
x +-2.8; beam 6 x 0.18 x 0.18 at y 2.24..2.42; ribbed tin roof 6.2 x 0.16 x 3
at y 2.42..2.58, z -3.8..-0.8; step 1.8 x 0.16 x 0.5 at z -4.0..-3.5),
screen door (slab 1 x 2 x 0.14, threshold 1.2 x 0.1 x 0.22, 0.06 knob detail),
3 windows (front 0.9 and 1.4 wide, side right 1.2 x 1.2), canoe paddle by the
door, firewood stack on the -X side (2 x 1.6 x 2), 10-sided rain barrel,
hanging fishing net, reed clump at x +4.5, moss clump at the rear (+Z) base.
All 21 hull parts + 1 detail (Door_Knob, not hulled); building class ink
0.030 m; 4446 hull tris + 24 detail = 4470 paint tris.

Tri counts with the prism generator (n = profile sides, k = rings):
rect fan = 8k, rect flat = 8k - 4, oct fan = 16k, oct flat = 16k - 4,
pent fan (n=5) = 10k, gable fan (n=10) = 20k, "10" fan (n=10) = 20k.
  Foundation 180 (rect flat k=23), Cabin_Body 780 (rect flat k=98),
  Main_Roof 640 (gable fan k=32), Chimney 60 (oct flat k=4),
  Porch_Deck 160 (rect fan k=20), Porch_Post_L/R 48 each (rect fan k=6),
  Porch_Beam 48 (rect fan k=6), Porch_Roof 320 (rect fan k=40),
  Porch_Step 28 (rect flat k=4), Door_Slab 180 (rect flat k=23),
  Door_Threshold 24 (rect fan k=3), Door_Knob 24 detail (rect fan k=3),
  Win_Front_L 160 (rect fan k=20), Win_Front_R 200 (rect fan k=25),
  Win_Side_R 160 (rect fan k=20), Paddle 90 (pent fan k=9),
  Firewood 420 (rect flat k=53), RainBarrel 180 ("10" fan k=9),
  FishingNet 240 (oct fan k=15), Reeds 260 ("10" fan k=13),
  Moss 220 (pent fan k=22). Hull total 4446, paint total 4470.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "LakesideCabin"
ROOT_NAME = "lakeside-cabin"

# 23 rings along y 0..0.5; alternate inset 0 / 0.035 (cinder-block courses)
R_FOUNDATION = [(round(0.5 * i / 22.0, 5), 0.0 if i % 2 == 0 else 0.035) for i in range(23)]
# 98 rings along y 0.5..2.9; alternate inset 0 / 0.03 (48 siding board grooves)
R_BODY = [(round(0.5 + 2.4 * i / 97.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(98)]
# 32 rings along z -1.7..3.3: gable roof with 10 standing seams
R_ROOF = [(-1.70, 0.0)]
for _k in range(10):
    _s = round(-1.48 + 0.50 * _k, 5)
    R_ROOF += [(round(_s - 0.04, 5), 0.0), (_s, 0.05), (round(_s + 0.04, 5), 0.0)]
R_ROOF += [(3.30, 0.0)]
assert len(R_ROOF) == 32
assert all(R_ROOF[j][0] < R_ROOF[j + 1][0] for j in range(31))
# 4 rings along y 3.8..4.5: 8-sided stovepipe with a cap band
R_CHIMNEY = [(3.80, 0.0), (3.86, 0.0), (4.42, 0.012), (4.50, 0.0)]
# 20 rings along z -3.6..-1.2; alternate inset 0 / 0.035 (10 deck boards)
R_DECK = [(round(-3.6 + 2.4 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.035) for i in range(20)]
# 6 rings along y 0.24..2.24: porch post base, shaft, top
R_POST = [(0.24, 0.0), (0.32, 0.0), (0.40, 0.012), (2.08, 0.012), (2.16, 0.0), (2.24, 0.0)]
# 6 rings along x -3..3: porch beam
R_BEAM = [(-3.0, 0.0), (-2.90, 0.0), (-2.82, 0.015), (2.82, 0.015), (2.90, 0.0), (3.0, 0.0)]
# 40 rings along x -3.1..3.1; alternate inset 0 / 0.025 (20 corrugated tin ribs)
R_PORCH_ROOF = [(round(-3.1 + 6.2 * i / 39.0, 5), 0.0 if i % 2 == 0 else 0.025) for i in range(40)]
# 4 rings along x -0.5..1.3: timber step with recessed tread
R_STEP = [(-0.50, 0.0), (-0.42, 0.0), (1.22, 0.014), (1.30, 0.0)]
# 23 rings along z -1.27..-1.13: screen door slab, beveled edges
_DOOR_HALF = [
    (-1.270, 0.000), (-1.266, 0.000), (-1.262, 0.006), (-1.258, 0.014),
    (-1.252, 0.022), (-1.244, 0.030), (-1.234, 0.038), (-1.224, 0.044),
    (-1.216, 0.048), (-1.210, 0.050), (-1.206, 0.051),
]
R_DOOR = _DOOR_HALF + [(-1.200, 0.052)] + [(-2.4 - z, ins) for (z, ins) in reversed(_DOOR_HALF)]
assert len(R_DOOR) == 23
assert all(R_DOOR[j][0] < R_DOOR[j + 1][0] for j in range(22))
# threshold: 3 rings along x -2.0..-0.8
R_THRESHOLD = [(-2.0, 0.0), (-1.4, 0.0), (-0.8, 0.0)]
# door knob (detail): 3 rings along y 1.12..1.18, chamfered cube 0.06
R_KNOB = [(1.12, 0.008), (1.15, 0.0), (1.18, 0.008)]
# 20 rings along y 1.10..2.30: rails, 4 recessed panes (inset 0.042), 3 muntins
R_WIN_SMALL = [
    (1.10, 0.0), (1.12, 0.0), (1.14, 0.0), (1.15, 0.042),
    (1.36, 0.042), (1.38, 0.0), (1.44, 0.0), (1.46, 0.042),
    (1.67, 0.042), (1.69, 0.0), (1.75, 0.0), (1.77, 0.042),
    (1.98, 0.042), (2.00, 0.0), (2.06, 0.0), (2.08, 0.042),
    (2.26, 0.042), (2.28, 0.0), (2.29, 0.0), (2.30, 0.0),
]
assert len(R_WIN_SMALL) == 20
assert all(R_WIN_SMALL[j][0] < R_WIN_SMALL[j + 1][0] for j in range(19))
# 25 rings along y 1.10..2.30: rails, 5 recessed panes (inset 0.042), 4 muntins
R_WIN_BIG = [
    (1.100, 0.0), (1.125, 0.0), (1.148, 0.0), (1.150, 0.042),
    (1.314, 0.042), (1.317, 0.0), (1.363, 0.0), (1.366, 0.042),
    (1.530, 0.042), (1.533, 0.0), (1.579, 0.0), (1.582, 0.042),
    (1.746, 0.042), (1.749, 0.0), (1.795, 0.0), (1.798, 0.042),
    (1.962, 0.042), (1.965, 0.0), (2.011, 0.0), (2.014, 0.042),
    (2.178, 0.042), (2.181, 0.0), (2.200, 0.0), (2.240, 0.0), (2.300, 0.0),
]
assert len(R_WIN_BIG) == 25
assert all(R_WIN_BIG[j][0] < R_WIN_BIG[j + 1][0] for j in range(24))
# paddle: 9 rings along y 0.24..1.84 (full blade low, slender shaft high)
R_PADDLE = [(0.24, 0.0), (0.32, 0.0), (0.90, 0.0), (1.00, 0.0), (1.06, 0.030),
            (1.14, 0.055), (1.22, 0.062), (1.60, 0.062), (1.84, 0.045)]
assert len(R_PADDLE) == 9
# firewood: 53 rings along x -5..-3, lumpy stack of logs (0 / 0.022 / 0.045)
R_FIREWOOD = [(round(-5.0 + 2.0 * i / 52.0, 5),
               0.0 if i % 4 == 0 else (0.045 if i % 2 == 0 else 0.022)) for i in range(53)]
assert len(R_FIREWOOD) == 53
# rain barrel: 9 rings along y 0..1 with a bulging 10-sided profile
R_RAINBARREL = [(0.00, 0.0), (0.06, 0.0), (0.20, 0.0), (0.38, 0.0), (0.50, 0.0),
                (0.62, 0.0), (0.80, 0.0), (0.94, 0.0), (1.00, 0.0)]
S_RAINBARREL = [(0.82, 0.82), (0.92, 0.92), (0.98, 0.98), (1.00, 1.00), (1.00, 1.00),
                (1.00, 1.00), (0.98, 0.98), (0.92, 0.92), (0.82, 0.82)]
assert len(R_RAINBARREL) == 9 and len(S_RAINBARREL) == 9
# fishing net: 15 rings along y 0.9..2.3; alternate inset 0 / 0.025 (draped mass)
R_NET = [(round(0.9 + 1.4 * i / 14.0, 5), 0.0 if i % 2 == 0 else 0.025) for i in range(15)]
assert len(R_NET) == 15
# reeds: 13 rings along y 0..1 with lumpy 10-sided clump scales (ring 3 exact AABB)
R_REEDS = [(round(1.0 * i / 12.0, 5), 0.0) for i in range(13)]
S_REEDS = [(0.62, 0.62), (0.84, 0.80), (0.96, 0.92), (1.00, 1.00), (0.92, 0.96),
           (0.98, 0.88), (0.86, 0.98), (0.96, 0.92), (1.00, 0.90), (0.88, 0.98),
           (0.80, 0.86), (0.66, 0.72), (0.42, 0.48)]
assert len(R_REEDS) == 13 and len(S_REEDS) == 13
# moss: 22 rings along y 0..0.5; alternate inset 0 / 0.055 (low lumpy clump)
R_MOSS = [(round(0.5 * i / 21.0, 5), 0.0 if i % 2 == 0 else 0.055) for i in range(22)]
assert len(R_MOSS) == 22

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ------------ LakesideCabin_Paint (22 parts, 4470 tris; 21 hull + 1 detail) ------------
    ("Foundation", "Paint", (6.0, 0.5, 4.0), (0.0, 0.25, 0.8), "#8C7A64", 180, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_FOUNDATION)),
    ("Cabin_Body", "Paint", (6.0, 2.4, 4.0), (0.0, 1.7, 0.8), "#6A5040", 780, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_BODY)),
    ("Main_Roof", "Paint", (7.0, 1.4, 5.0), (0.0, 3.6, 0.8), "#8B939C", 640, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", style="box", rings=R_ROOF)),
    ("Chimney", "Paint", (0.16, 0.7, 0.16), (1.6, 4.15, 1.2), "#56606A", 60, "prism",
     dict(axis="y", prof="oct", c=0.03, cap="flat", style="box", rings=R_CHIMNEY)),
    ("Porch_Deck", "Paint", (6.0, 0.24, 2.4), (0.0, 0.12, -2.4), "#907060", 160, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_DECK)),
    ("Porch_Post_L", "Paint", (0.16, 2.0, 0.16), (-2.8, 1.24, -3.5), "#6A5040", 48, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_POST)),
    ("Porch_Post_R", "Paint", (0.16, 2.0, 0.16), (2.8, 1.24, -3.5), "#6A5040", 48, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_POST)),
    ("Porch_Beam", "Paint", (6.0, 0.18, 0.18), (0.0, 2.33, -3.5), "#6A5040", 48, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_BEAM)),
    ("Porch_Roof", "Paint", (6.2, 0.16, 3.0), (0.0, 2.5, -2.3), "#8B939C", 320, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_PORCH_ROOF)),
    ("Porch_Step", "Paint", (1.8, 0.16, 0.5), (0.4, 0.08, -3.75), "#907060", 28, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_STEP)),
    ("Door_Slab", "Paint", (1.0, 2.0, 0.14), (-1.4, 1.24, -1.2), "#6A5040", 180, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_DOOR)),
    ("Door_Threshold", "Paint", (1.2, 0.1, 0.22), (-1.4, 0.19, -1.2), "#907060", 24, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_THRESHOLD)),
    ("Door_Knob", "Paint", (0.06, 0.06, 0.06), (-1.0, 1.15, -1.3), "#56606A", 24, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_KNOB)),
    ("Win_Front_L", "Paint", (0.9, 1.2, 0.14), (-2.4, 1.7, -1.2), "#3B4A5A", 160, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_SMALL)),
    ("Win_Front_R", "Paint", (1.4, 1.2, 0.14), (0.9, 1.7, -1.2), "#3B4A5A", 200, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_BIG)),
    ("Win_Side_R", "Paint", (0.14, 1.2, 1.2), (3.0, 1.7, 0.0), "#3B4A5A", 160, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_SMALL)),
    ("Paddle", "Paint", (0.18, 1.6, 0.14), (2.2, 1.04, -1.27), "#907060", 90, "prism",
     dict(axis="y", prof="pent", c=0.0, cap="fan", style="box", rings=R_PADDLE)),
    ("Firewood", "Paint", (2.0, 1.6, 2.0), (-4.0, 0.8, 1.0), "#6A5040", 420, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_FIREWOOD)),
    ("RainBarrel", "Paint", (0.8, 1.0, 0.8), (3.4, 0.5, 2.2), "#56606A", 180, "prism",
     dict(axis="y", prof="10", c=0.0, cap="fan", style="box", rings=R_RAINBARREL, scale=S_RAINBARREL)),
    ("FishingNet", "Paint", (0.2, 1.4, 1.4), (3.9, 1.6, 2.2), "#B59E78", 240, "prism",
     dict(axis="y", prof="oct", c=0.14, cap="fan", style="box", rings=R_NET)),
    ("Reeds", "Paint", (1.0, 1.0, 1.2), (4.5, 0.5, 2.0), "#6E7048", 260, "prism",
     dict(axis="y", prof="10", c=0.0, cap="fan", style="box", rings=R_REEDS, scale=S_REEDS)),
    ("Moss", "Paint", (1.6, 0.5, 1.2), (-1.5, 0.25, 3.4), "#5A7830", 220, "prism",
     dict(axis="y", prof="pent", c=0.0, cap="fan", style="box", rings=R_MOSS)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = ["Door_Knob"]
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "LakesideCabin_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS if p[0] not in DETAIL_PARTS)

TILE_PX = {
    "Foundation": 256, "Cabin_Body": 256, "Main_Roof": 256, "Porch_Roof": 256, "Firewood": 256,
    "Door_Slab": 192, "Win_Front_L": 192, "Win_Front_R": 192, "Win_Side_R": 192,
    "FishingNet": 192, "Moss": 192,
    "Porch_Deck": 160, "Porch_Step": 160, "Paddle": 160, "RainBarrel": 160, "Reeds": 160,
    "Chimney": 128, "Porch_Post_L": 128, "Porch_Post_R": 128, "Porch_Beam": 128,
    "Door_Threshold": 96, "Door_Knob": 96,
}


def tile_rects():
    """Shelf-pack the 22 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 22 and tot == 4470 and len(HULL_PARTS) == 21 and len(DETAIL_PARTS) == 1
    assert HULL_TRIS == 4446
    assert len(TILE_PX) == 22 and set(TILE_PX) == set(PART_BY_NAME)
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
