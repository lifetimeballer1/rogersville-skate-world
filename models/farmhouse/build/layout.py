"""# fixpass2-farmhouse-clear-kudzu-deck
# fixpass1-farmhouse-layout
Shared layout for farmhouse (spec models/specs/farmhouse.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_farmhouse.py (inside Blender).

13.0 x 11.0 x 8.5 m two-storey white clapboard farmhouse: stone and concrete
base (13 x 0.6 x 11 at y 0..0.6), white clapboard two-storey box (12 x 5.4 x
8.4 at y 0.6..6.0, z -3.4..5.0), steep tin gable roof prism (13 x 2.5 x 9.4
at y 6.0..8.5, z -3.9..5.5, ridge at x 0, y 8.5), stone chimney (0.9 x 8.5 x
0.9 at (5.85, 4.25, 1.5), y 0..8.5, overlapping the +X wall), timber porch
deck (13 x 0.3 x 1.5 at y 0..0.3, z -4.9..-3.4), sagging tin porch roof
(13 x 0.2 x 2.2 at y 3.4..3.6, z -5.4..-3.2), 4 porch posts (0.18 x 3.1 x
0.18 at x -6.2/-2.2/2.2/6.2, y 0.3..3.4, z -4.95), broken porch rail
(12.4 x 0.18 x 0.18 at y 1.01..1.19, z -4.95), timber step (2.4 x 0.15 x 0.6
at (0.8, 0.075, -5.2)), front door (1.1 x 2.2 x 0.16 at (0.8, 1.4, -3.4)),
2 boarded lower windows (1.4 x 1.6 x 0.16 at x +-3.2, y 2.2, z -3.4), 2 upper
windows (1.2 x 1.4 x 0.16 at x +-3.2, y 4.8, z -3.4), 2 side windows
(0.16 x 1.4 x 1.2 at x +-6.0, y 4.8, z 1.0), kudzu mass on the rear +X
corner (2 x 3 x 1.6 at (5.4, 1.5, 4.6)).

All 20 parts hull, 0 detail; building class ink 0.030 m; 3832 paint tris.
Tri counts with the prism generator (n = profile sides, k = rings):
rect fan = 8k, rect flat = 8k - 4, gable fan (n=10) = 20k, "10" fan = 20k.
  Foundation 212 (rect fan k=25 + band box), House_Body 852 (rect flat k=98 + 6 corner/frieze boxes),
  Roof 676 (gable fan k=32 + 3 cap/fascia boxes), Chimney 192 (rect flat k=23 + cap box),
  Porch_Deck 172 (rect fan k=20 + edge box), Porch_Roof 284 (rect flat k=33 + 2 lip boxes),
  Porch_Post_1..4 36 each = 144 (rect flat k=5), Porch_Rail 60 (rect flat
  k=8), Porch_Steps 52 (rect flat k=4 + 2 apron boxes), Door 160 (rect fan k=20),
  Win_Lower_L/R 160 each = 320 (rect fan k=20), Win_Upper_L/R 160 each = 320
  (rect fan k=20), Win_Side_L/R 140 each = 280 (rect flat k=18),
  Kudzu 300 ("10" fan k=15). Total 4216 = spec budget.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Farmhouse"
ROOT_NAME = "farmhouse"

# stone base: 25 rings along y 0..0.6; alternate inset 0 / 0.04 (stone courses)
R_FOUNDATION = [(round(0.6 * i / 24.0, 5), 0.0 if i % 2 == 0 else 0.04) for i in range(25)]
# clapboard box: 98 rings along y 0.6..6.0; alternate inset 0 / 0.035 (clapboard laps)
R_BODY = [(round(0.6 + 5.4 * i / 97.0, 5), 0.0 if i % 2 == 0 else 0.035) for i in range(98)]
# gable roof: 32 rings along z -3.9..5.5; alternate inset 0 / 0.04 (tin seams)
R_ROOF = [(round(-3.9 + 9.4 * i / 31.0, 5), 0.0 if i % 2 == 0 else 0.04) for i in range(32)]
# chimney: 23 rings along y 0..8.5; alternate inset 0 / 0.035 (stone courses)
R_CHIMNEY = [(round(8.5 * i / 22.0, 5), 0.0 if i % 2 == 0 else 0.035) for i in range(23)]
# porch deck: 20 rings along x -6.5..6.5; alternate inset 0 / 0.03 (deck board ridges)
R_DECK = [(round(-6.5 + 13.0 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(20)]
# porch roof: 33 rings along z -5.4..-3.2; alternate inset 0 / 0.03 (ribs across the slope)
R_PORCH_ROOF = [(round(-5.4 + 2.2 * i / 32.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(33)]
# porch posts: 5 rings along y 0.3..3.4 (rect flat), chamfered ends
R_POST = [(0.30, 0.0), (0.42, 0.015), (1.85, 0.015), (3.28, 0.015), (3.40, 0.0)]
# porch rail: 8 rings along x -6.2..6.2; uneven break notches (sag painted)
R_RAIL = [(-6.2, 0.0), (-6.1, 0.0), (-3.6, 0.03), (-0.6, 0.05), (1.8, 0.035), (4.2, 0.05), (6.1, 0.0),
          (6.2, 0.0)]
# porch step: 4 rings along x -0.4..2.0 (rect flat), nosing groove
R_STEPS = [(-0.4, 0.0), (-0.3, 0.0), (1.9, 0.03), (2.0, 0.0)]
# front door: 20 rings along y 0.3..2.5 (rect fan); alternate inset 0 / 0.025 (rails and panels)
R_DOOR = [(round(0.3 + 2.2 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.025) for i in range(20)]
# boarded lower windows: 20 rings along y 1.4..3.0 (rect fan); board relief inset 0.03
R_WIN_LOWER = [(round(1.4 + 1.6 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(20)]
# upper windows: 20 rings along y 4.1..5.5 (rect fan); sash relief inset 0.03
R_WIN_UPPER = [(round(4.1 + 1.4 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(20)]
# side windows: 18 rings along y 4.1..5.5 (rect flat); sash relief inset 0.03
R_WIN_SIDE = [(round(4.1 + 1.4 * i / 17.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(18)]
# kudzu mass: 15 rings along y 0..3.0, lumpy 10-sided prism, scales exact AABB at rings 3, 7, 10
R_KUDZU = [(round(3.0 * i / 14.0, 5), 0.0) for i in range(15)]
S_KUDZU = [(s, s) for s in (0.72, 0.86, 0.95, 1.00, 0.90, 0.84, 0.97, 1.00, 0.88, 0.83, 1.00, 0.94, 0.86, 0.74, 0.56)]

for _nm, _r, _k in (("FOUNDATION", R_FOUNDATION, 25), ("BODY", R_BODY, 98), ("ROOF", R_ROOF, 32),
                    ("CHIMNEY", R_CHIMNEY, 23), ("DECK", R_DECK, 20), ("PORCH_ROOF", R_PORCH_ROOF, 33),
                    ("POST", R_POST, 5), ("RAIL", R_RAIL, 8), ("STEPS", R_STEPS, 4), ("DOOR", R_DOOR, 20),
                    ("WIN_LOWER", R_WIN_LOWER, 20), ("WIN_UPPER", R_WIN_UPPER, 20),
                    ("WIN_SIDE", R_WIN_SIDE, 18), ("KUDZU", R_KUDZU, 15)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm
assert len(S_KUDZU) == 15 and S_KUDZU.count((1.0, 1.0)) == 3

POST_SIZE = (0.18, 3.1, 0.18)
WIN_LOWER_SIZE = (1.52, 1.80, 0.28)
WIN_UPPER_SIZE = (1.32, 1.60, 0.28)
WIN_SIDE_SIZE = (0.24, 1.60, 1.32)

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # --------------- Farmhouse_Paint (20 parts, 3832 tris; all hull) ---------------
    ("Foundation", "Paint", (13.0, 0.62, 9.14), (0.0, 0.31, 0.93), "#8C7A64", 212, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_FOUNDATION, psize=(13.0, 0.6, 9.02), pcenter=(0.0, 0.3, 0.99))),
    ("House_Body", "Paint", (12.16, 5.4, 8.6), (0.0, 3.3, 0.78), "#D6C3A3", 852, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_BODY, psize=(11.84, 5.4, 8.4), pcenter=(0.0, 3.3, 0.8))),
    ("Roof", "Paint", (13.0, 2.5, 9.4), (0.0, 7.25, 0.8), "#8B939C", 676, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", style="box", rings=R_ROOF)),
    ("Chimney", "Paint", (0.9, 8.5, 0.9), (5.85, 4.25, 1.5), "#7A756C", 192, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_CHIMNEY)),
    ("Porch_Deck", "Paint", (13.0, 0.32, 1.64), (0.0, 0.16, -4.22), "#907060", 172, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_DECK, psize=(13.0, 0.3, 1.56), pcenter=(0.0, 0.15, -4.18))),
    ("Porch_Roof", "Paint", (13.0, 0.2, 2.2), (0.0, 3.5, -4.3), "#8B939C", 284, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_PORCH_ROOF)),
    ("Porch_Post_1", "Paint", POST_SIZE, (-6.2, 1.85, -4.95), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_POST)),
    ("Porch_Post_2", "Paint", POST_SIZE, (-2.2, 1.85, -4.95), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_POST)),
    ("Porch_Post_3", "Paint", POST_SIZE, (2.2, 1.85, -4.95), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_POST)),
    ("Porch_Post_4", "Paint", POST_SIZE, (6.2, 1.85, -4.95), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_POST)),
    ("Porch_Rail", "Paint", (12.4, 0.18, 0.18), (0.0, 1.1, -4.95), "#907060", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_RAIL)),
    ("Porch_Steps", "Paint", (2.4, 0.17, 0.6), (0.8, 0.085, -5.2), "#907060", 52, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_STEPS, psize=(2.4, 0.15, 0.6), pcenter=(0.8, 0.075, -5.2))),
    ("Door", "Paint", (1.1, 2.2, 0.28), (0.8, 1.4, -3.54), "#6A5040", 208, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_DOOR, psize=(0.86, 2.0, 0.16), pcenter=(0.8, 1.38, -3.48))),
    ("Win_Lower_L", "Paint", WIN_LOWER_SIZE, (-3.2, 2.2, -3.54), "#6A5040", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_LOWER, psize=(1.4, 1.6, 0.16), pcenter=(-3.2, 2.2, -3.48))),
    ("Win_Lower_R", "Paint", WIN_LOWER_SIZE, (3.2, 2.2, -3.54), "#6A5040", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_LOWER, psize=(1.4, 1.6, 0.16), pcenter=(3.2, 2.2, -3.48))),
    ("Win_Upper_L", "Paint", WIN_UPPER_SIZE, (-3.2, 4.8, -3.54), "#3B4A5A", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_UPPER, psize=(1.2, 1.4, 0.16), pcenter=(-3.2, 4.8, -3.48))),
    ("Win_Upper_R", "Paint", WIN_UPPER_SIZE, (3.2, 4.8, -3.54), "#3B4A5A", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_UPPER, psize=(1.2, 1.4, 0.16), pcenter=(3.2, 4.8, -3.48))),
    ("Win_Side_L", "Paint", WIN_SIDE_SIZE, (-6.08, 4.8, 1.0), "#3B4A5A", 164, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WIN_SIDE, psize=(0.20, 1.40, 1.28), pcenter=(-6.08, 4.80, 1.0))),
    ("Win_Side_R", "Paint", WIN_SIDE_SIZE, (6.08, 4.8, 1.0), "#3B4A5A", 164, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WIN_SIDE, psize=(0.20, 1.40, 1.28), pcenter=(6.08, 4.80, 1.0))),
    ("Kudzu", "Paint", (0.5, 3.0, 1.6), (6.25, 1.5, 4.6), "#5A7830", 300, "prism",
     dict(axis="y", prof="10", c=0.0, cap="fan", style="box", rings=R_KUDZU, scale=S_KUDZU)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Farmhouse_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "House_Body": 256, "Roof": 256,
    "Door": 192, "Win_Lower_L": 192, "Win_Lower_R": 192, "Win_Upper_L": 192, "Win_Upper_R": 192,
    "Porch_Roof": 192,
    "Foundation": 160, "Chimney": 160, "Porch_Deck": 160, "Kudzu": 160,
    "Win_Side_L": 128, "Win_Side_R": 128, "Porch_Rail": 128, "Porch_Steps": 128,
    "Porch_Post_1": 64, "Porch_Post_2": 64, "Porch_Post_3": 64, "Porch_Post_4": 64,
}


def tile_rects():
    """Shelf-pack the 20 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 20 and tot == 4216 and len(HULL_PARTS) == 20 and not DETAIL_PARTS
    assert HULL_TRIS == 4216
    assert len(TILE_PX) == 20 and set(TILE_PX) == set(PART_BY_NAME)
    assert "Farmhouse_Door" in PRESERVED and "Farmhouse_Win_Lower_L" in PRESERVED
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
