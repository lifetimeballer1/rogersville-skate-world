"""# fixpass3-prop-sandbag-stack-clean-atlas
Shared layout for prop-sandbag-stack (spec models/specs/prop-sandbag-stack.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_prop_sandbag_stack.py (inside Blender).

Three courses x 2 bags wide x 2 bags deep, running bond: 12 bags at y 0.08 /
0.24 / 0.40, z -0.135 / +0.135 (front/back rows overlap 5-10 mm); 2 tie knots
0.04 x 0.05 x 0.05 m at (-0.58, 0.40, 0.28) and (0.58, 0.40, -0.28).
Each bag is a 7-ring oct pillow prism along X (8-vert section, fan caps:
8*6*2 + 16 = 112 tris): 0.58 m bags in courses 1 and 3, 0.70 + 0.46 m bags in
course 2 (staggered seams); ends full height, middle ring top sags ~5 mm,
bottoms flat. Tie knots are hex 3-ring prisms along Y (12*3 = 36 tris).
Fix pass 1: UV v2 fit mapping, luma floor 40.
Fix pass 3: clean 3-band atlas, 14 rectangular face-band tiles (no filler),
luma floor 44+, course 3 back row z +0.135 (all rows symmetric at z ±0.135).
14 parts, all hull, 0 detail: 1416 paint + 1416 ink tris, 2 draws, prop class
ink 0.008 m. Bounds x -0.60..0.60, y 0.00..0.48, z -0.305..0.305.
Bags stay inside x ±0.58 and z ±0.275; tie knots reach x ±0.60 / z ±0.305.
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"

# 7-ring oct pillow bag geometry (local x rings about the bag centre, metres).
# fy 1.0 at the ends -> full-height bag ends (no wedge gaps between courses);
# the middle ring's top sags 0.08*(1-fy_mid) with the bottom kept flat (dy), so
# every bag bottom is a flat plane resting flush on the course below.
# fz pinches the ends in plan (pinched bag ends), the middle keeps full depth.
SHAPES = {
    "A": dict(fy_mid=0.94, fz_end=0.88),
    "B": dict(fy_mid=0.95, fz_end=0.86),
    "C": dict(fy_mid=0.93, fz_end=0.90),
    "D": dict(fy_mid=0.96, fz_end=0.88),
}


def _bag_geo(half, fy_mid, fz_end):
    xs = [-half, -half + 0.014, -0.20, 0.0, 0.20, half - 0.014, half]
    fy = [1.0, 1.0, 1.0, fy_mid, 1.0, 1.0, 1.0]
    fz = [fz_end, 0.97, 1.0, 1.0, 1.0, 0.97, fz_end]
    dy = [0.0, 0.0, 0.0, -0.08 * (1.0 - fy_mid), 0.0, 0.0, 0.0]
    return xs, list(zip(fy, fz)), [(d, 0.0) for d in dy]


# (name, pos (x, y, z), colour hex, shape, length) in spec table order.
# Running bond: courses 1 and 2 overlap 10 mm at the centre seams (course 1
# at x 0, course 2 at x +0.12 front / -0.12 back); course 3 uses 0.58 m bags
# at x +-0.29 that butt edge to edge at x 0 (no overlap; fix pass 2 removed the
# exposed coplanar top seam). All rows sit at z +-0.135, overlapping 10 mm in z;
# every bag stays inside x +-0.58 and z +-0.275.
BAGS = [
    ("Bag_1_1", (-0.285, 0.08, -0.135), "#B59E78", "A", 0.58),
    ("Bag_1_2", (0.285, 0.08, -0.135), "#A58E68", "B", 0.58),
    ("Bag_1_3", (-0.285, 0.08, 0.135), "#A58E68", "C", 0.58),
    ("Bag_1_4", (0.285, 0.08, 0.135), "#B59E78", "D", 0.58),
    ("Bag_2_1", (-0.225, 0.24, -0.135), "#A58E68", "D", 0.70),
    ("Bag_2_2", (0.345, 0.24, -0.135), "#B59E78", "C", 0.46),
    ("Bag_2_3", (-0.345, 0.24, 0.135), "#B59E78", "B", 0.46),
    ("Bag_2_4", (0.225, 0.24, 0.135), "#A58E68", "A", 0.70),
    ("Bag_3_1", (-0.29, 0.40, -0.135), "#B59E78", "C", 0.58),
    ("Bag_3_2", (0.29, 0.40, -0.135), "#A58E68", "A", 0.58),
    ("Bag_3_3", (-0.29, 0.40, 0.135), "#A58E68", "D", 0.58),
    ("Bag_3_4", (0.29, 0.40, 0.135), "#B59E78", "B", 0.58),
]

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = []
for _nm, _pos, _col, _sh, _len in BAGS:
    _xs, _sc, _shf = _bag_geo(_len * 0.5, SHAPES[_sh]["fy_mid"], SHAPES[_sh]["fz_end"])
    _rings = [(round(_pos[0] + x, 4), 0.0) for x in _xs]
    PARTS.append((_nm, "Paint", (_len, 0.16, 0.28), _pos, _col, 112, "prism",
                  dict(axis="x", prof="oct", c=0.030, cap="fan", style="box",
                       rings=_rings, scale=_sc, shift=_shf)))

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


def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}
TILE_H = {n: max(2, int(round(TILE_PX[n] * UV_BAND[n]))) for n in TILE_PX}


def tile_rects():
    """Rectangular tiles: width TILE_PX, height = round(width * UV_BAND) (the used face band), 2 px pad. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-TILE_H[p[0]], -TILE_PX[p[0]], p[0]))
    rects = {}
    x = 2
    y = 2
    row_h = 0
    for p in order:
        n = p[0]
        w = TILE_PX[n]
        h = TILE_H[n]
        if x + w > ATLAS - 2:
            x = 2
            y += row_h + 2
            row_h = 0
        rects[n] = (x, y, x + w, y + h)
        x += w + 2
        row_h = max(row_h, h)
    if y + row_h > ATLAS - 2:
        raise RuntimeError("atlas overflow: %d" % (y + row_h))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "detail", len(DETAIL_PARTS))
    print("hull tris", sum(p[5] for p in PARTS if p[0] in HULL_PARTS))
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()),
          "tile area", sum((v[2] - v[0]) * (v[3] - v[1]) for v in r.values()))
