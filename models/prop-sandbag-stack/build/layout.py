"""Shared layout for prop-sandbag-stack (spec models/specs/prop-sandbag-stack.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_prop_sandbag_stack.py (inside Blender).

Three courses x 2 bags wide x 2 bags deep: 12 bags 0.58 x 0.16 x 0.28 m at
x ±0.30, y 0.08 / 0.24 / 0.40, z ±0.145; 2 tie knots 0.04 x 0.05 x 0.05 m at
(-0.58, 0.40, 0.28) and (0.58, 0.40, -0.28).
Each bag is a 9-ring pillow prism along X (rect section, fan caps: 8*9 = 72
tris). Four soft-chamfer shapes A-D cycle over the 12 bags; every shape keeps
full-size rings (scale 1.0, inset 0) so the exact spec AABB holds. Tie knots
are hex 3-ring prisms along Y (12*3 = 36 tris), tapered by scale.
14 parts, all hull, 0 detail: 936 paint + 936 ink tris, 2 draws, prop class
ink 0.008 m. Bounds x -0.60..0.60, y 0.00..0.48, z -0.305..0.305.
Bags stay inside x ±0.59 and z ±0.285; tie knots reach x ±0.60 / z ±0.30.
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"

# local bag shapes: 9 x-rings (metres, centred) + per-ring (fy, fz) scales
SHAPES = {
    "A": ([-0.29, -0.278, -0.24, -0.15, 0.0, 0.15, 0.24, 0.278, 0.29],
          [(0.52, 0.58), (0.80, 0.84), (0.96, 0.97), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0),
           (0.96, 0.97), (0.80, 0.84), (0.52, 0.58)]),
    "B": ([-0.29, -0.280, -0.25, -0.18, 0.02, 0.18, 0.25, 0.280, 0.29],
          [(0.72, 0.76), (0.90, 0.92), (0.98, 0.99), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0),
           (0.98, 0.99), (0.90, 0.92), (0.72, 0.76)]),
    "C": ([-0.29, -0.276, -0.245, -0.16, -0.01, 0.16, 0.245, 0.278, 0.29],
          [(0.58, 0.62), (0.86, 0.88), (0.97, 0.98), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0),
           (0.94, 0.96), (0.78, 0.84), (0.50, 0.58)]),
    "D": ([-0.29, -0.277, -0.25, -0.17, 0.01, 0.14, 0.255, 0.280, 0.29],
          [(0.50, 0.56), (0.78, 0.82), (0.94, 0.96), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0),
           (0.97, 0.98), (0.86, 0.88), (0.60, 0.64)]),
}

# (name, pos (x, y, z), colour hex, local shape) in spec table order
BAGS = [
    ("Bag_1_1", (-0.30, 0.08, -0.145), "#B59E78", "A"),
    ("Bag_1_2", (0.30, 0.08, -0.145), "#A58E68", "B"),
    ("Bag_1_3", (-0.30, 0.08, 0.145), "#A58E68", "C"),
    ("Bag_1_4", (0.30, 0.08, 0.145), "#B59E78", "D"),
    ("Bag_2_1", (-0.30, 0.24, -0.145), "#A58E68", "D"),
    ("Bag_2_2", (0.30, 0.24, -0.145), "#B59E78", "C"),
    ("Bag_2_3", (-0.30, 0.24, 0.145), "#B59E78", "B"),
    ("Bag_2_4", (0.30, 0.24, 0.145), "#A58E68", "A"),
    ("Bag_3_1", (-0.30, 0.40, -0.145), "#B59E78", "C"),
    ("Bag_3_2", (0.30, 0.40, -0.145), "#A58E68", "A"),
    ("Bag_3_3", (-0.30, 0.40, 0.145), "#A58E68", "D"),
    ("Bag_3_4", (0.30, 0.40, 0.145), "#B59E78", "B"),
]

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = []
for _nm, _pos, _col, _sh in BAGS:
    _xs, _sc = SHAPES[_sh]
    _rings = [(round(_pos[0] + x, 4), 0.0) for x in _xs]
    PARTS.append((_nm, "Paint", (0.58, 0.16, 0.28), _pos, _col, 72, "prism",
                  dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
                       rings=_rings, scale=list(_sc))))

# Tie knots: hex 3 rings fan caps = 12*3 = 36 tris each; mid ring full size (AABB exact).
for _nm, _pos in (("Bag_Tie_L", (-0.58, 0.40, 0.28)), ("Bag_Tie_R", (0.58, 0.40, -0.28))):
    PARTS.append((_nm, "Paint", (0.04, 0.05, 0.05), _pos, "#8C7A64", 36, "prism",
                  dict(axis="y", prof="hex", c=0.0, cap="fan", style="box",
                       rings=[(0.375, 0.0), (0.400, 0.0), (0.425, 0.0)],
                       scale=[(0.72, 0.72), (1.0, 1.0), (0.78, 0.78)])))

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 14 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "PropSandbagStack_Paint"}

TILE_PX = {}
for _p in PARTS:
    TILE_PX[_p[0]] = 128 if _p[0].startswith("Bag_Tie") else 224


def tile_rects():
    """Shelf-pack the 14 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
    print("hull tris", sum(p[5] for p in PARTS if p[0] in HULL_PARTS))
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
