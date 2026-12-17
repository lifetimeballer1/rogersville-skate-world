"""Shared layout for prop-planter-box (spec models/specs/prop-planter-box.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_prop_planter_box.py (inside Blender).

0.90 x 0.60 x 0.62 m low weathered timber/stone planter box: 4 planter
boards 0.70 m between the corners, 4 bevelled stone corner blocks (y 0..0.44),
2 top rim boards 0.70 m between the corner caps (y 0.40..0.44), soil mound
(axis-y dome, base y 0.38, top y 0.44), 5 eight-sided shrub cones rooted at
y 0.42 (tips stop at y 0.60..0.62) and 3 six-sided dry stems (y 0.40..0.62). Moss, cracks, leaves
and soil colour are paint only, no readable text. 19 parts, all hull, 0
detail: 992 paint + 992 ink tris, 2 draws, prop class ink 0.008 m. Bounds
x -0.45..0.45, y 0.00..0.62, z -0.30..0.30.

Tri counts with the prism generator (n = profile sides, k = rings):
rect fan = 8k, rect flat = 8k - 4, oct fan = 16k, hex flat = 12k - 4.
  Bearers n/a. Box_Front/Back/L/R 60 (rect flat k=8), Corner_* 56 (rect
  fan k=7), Lid_F/B 40 (rect fan k=5), Soil 64 (rect y-axis dome k=8), Shrub_1 80
  (oct fan k=5), Shrub_2 64, Shrub_3 64 (oct fan k=4), Shrub_4 48 (oct fan
  k=3), Shrub_Top 32 (oct fan k=2), Dry_Stem_1..3 32 (hex flat k=3).
Spec rows for Shrub_2 (72) and Shrub_3 (56) cannot be made on an 8-sided
prism, so the cones use ring counts 5, 4, 4, 3, 2 and give 80, 64, 64, 48,
32 = 288 tris: the same shrub total and the same 992 total as the spec.
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"

R_BOXFB = [(-0.35, 0.010), (-0.34, 0.003), (-0.25, 0.0), (-0.10, 0.0),
           (0.10, 0.0), (0.25, 0.0), (0.34, 0.003), (0.35, 0.010)]
R_BOXLR = [(-0.26, 0.010), (-0.25, 0.003), (-0.15, 0.0), (-0.05, 0.0),
           (0.05, 0.0), (0.15, 0.0), (0.25, 0.003), (0.26, 0.010)]
R_CORNER = [(0.0, 0.014), (0.02, 0.006), (0.08, 0.0), (0.22, 0.0),
            (0.36, 0.0), (0.42, 0.006), (0.44, 0.014)]
R_LID = [(-0.35, 0.008), (-0.34, 0.002), (0.0, 0.0), (0.34, 0.002), (0.35, 0.008)]
R_SOIL = [(0.38, 0.0), (0.39, 0.0), (0.40, 0.0), (0.405, 0.0),
          (0.415, 0.0), (0.425, 0.0), (0.435, 0.0), (0.44, 0.0)]
SOIL_SCALE = [(1.0, 1.0), (1.0, 1.0), (1.0, 1.0), (0.99, 0.98),
              (0.96, 0.93), (0.90, 0.84), (0.80, 0.72), (0.62, 0.54)]

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- PropPlanterBox_Paint (19 parts, 992 tris; all hull) ----------------
    # 4 planter boards: front/back 0.70 m long between the corner blocks (ends touch the
    # corner inner faces at x ±0.35); rect 8 rings flat caps = 8*8 - 4 = 60 tris each.
    ("Box_Front", "Paint", (0.70, 0.40, 0.08), (0.0, 0.20, -0.26), "#8C7A64", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_BOXFB)),
    ("Box_Back", "Paint", (0.70, 0.40, 0.08), (0.0, 0.20, 0.26), "#8C7A64", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_BOXFB)),
    ("Box_L", "Paint", (0.08, 0.40, 0.52), (-0.41, 0.20, 0.0), "#6B4630", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_BOXLR)),
    ("Box_R", "Paint", (0.08, 0.40, 0.52), (0.41, 0.20, 0.0), "#6B4630", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_BOXLR)),
    # 4 bevelled stone corner blocks: rect 7 rings fan caps = 8*7 = 56 tris each; y 0..0.44.
    ("Corner_FL", "Paint", (0.10, 0.44, 0.10), (-0.40, 0.22, -0.25), "#56606A", 56, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_CORNER)),
    ("Corner_FR", "Paint", (0.10, 0.44, 0.10), (0.40, 0.22, -0.25), "#56606A", 56, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_CORNER)),
    ("Corner_BL", "Paint", (0.10, 0.44, 0.10), (-0.40, 0.22, 0.25), "#56606A", 56, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_CORNER)),
    ("Corner_BR", "Paint", (0.10, 0.44, 0.10), (0.40, 0.22, 0.25), "#56606A", 56, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_CORNER)),
    # 2 top rim boards, 0.70 m long between the corner caps: rect 5 rings fan caps = 40 tris each; y 0.40..0.44.
    ("Lid_F", "Paint", (0.70, 0.04, 0.06), (0.0, 0.42, -0.27), "#6B4630", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),
    ("Lid_B", "Paint", (0.70, 0.04, 0.06), (0.0, 0.42, 0.27), "#6B4630", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),
    # Soil fill: mounded dome along y, rect 8 rings fan caps = 8*8 = 64 tris; base y 0.38
    # (hidden), full 0.74 x 0.44 section at y 0.40 touching the box inner faces (x ±0.37,
    # z ±0.22), then tapering to a top ring at y 0.44 (level with the rim tops, no overlap).
    ("Soil", "Paint", (0.74, 0.06, 0.44), (0.0, 0.41, 0.0), "#5C4A3A", 64, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box",
          rings=R_SOIL, scale=SOIL_SCALE)),
    # 5 shrub cones, 8-sided: oct fan = 16k tris. Bases rooted in the mound at y 0.42
    # (inside the soil footprint at their x/z), tips stop at y 0.60..0.62.
    ("Shrub_1", "Paint", (0.36, 0.18, 0.36), (-0.14, 0.51, 0.0), "#5A7830", 80, "prism",
     dict(axis="y", prof="oct", c=0.054, cap="fan", style="box",
          rings=[(0.42, 0.0), (0.44, 0.0), (0.50, 0.0), (0.56, 0.0), (0.60, 0.0)],
          scale=[(1.0, 1.0), (0.94, 0.94), (0.62, 0.62), (0.30, 0.30), (0.06, 0.06)])),
    ("Shrub_2", "Paint", (0.30, 0.18, 0.30), (0.16, 0.51, 0.04), "#6E7048", 64, "prism",
     dict(axis="y", prof="oct", c=0.045, cap="fan", style="box",
          rings=[(0.42, 0.0), (0.455, 0.0), (0.53, 0.0), (0.60, 0.0)],
          scale=[(1.0, 1.0), (0.88, 0.88), (0.52, 0.52), (0.06, 0.06)])),
    ("Shrub_3", "Paint", (0.24, 0.18, 0.24), (0.06, 0.51, -0.06), "#4F5F4A", 64, "prism",
     dict(axis="y", prof="oct", c=0.036, cap="fan", style="box",
          rings=[(0.42, 0.0), (0.46, 0.0), (0.54, 0.0), (0.60, 0.0)],
          scale=[(1.0, 1.0), (0.86, 0.86), (0.48, 0.48), (0.06, 0.06)])),
    ("Shrub_4", "Paint", (0.20, 0.14, 0.20), (-0.24, 0.49, -0.08), "#5A7830", 48, "prism",
     dict(axis="y", prof="oct", c=0.030, cap="fan", style="box",
          rings=[(0.42, 0.0), (0.50, 0.0), (0.56, 0.0)],
          scale=[(1.0, 1.0), (0.56, 0.56), (0.06, 0.06)])),
    ("Shrub_Top", "Paint", (0.14, 0.10, 0.14), (-0.10, 0.57, 0.0), "#6E7048", 32, "prism",
     dict(axis="y", prof="oct", c=0.021, cap="fan", style="box",
          rings=[(0.52, 0.0), (0.62, 0.0)],
          scale=[(1.0, 1.0), (0.06, 0.06)])),
    # 3 dry stems, 6-sided: hex 3 rings flat caps = 12*3 - 4 = 32 tris each; rooted in the
    # soil at y 0.40 (hidden base), through the mound surface, tops at y 0.62.
    ("Dry_Stem_1", "Paint", (0.024, 0.22, 0.024), (-0.28, 0.51, 0.06), "#8C7A64", 32, "prism",
     dict(axis="y", prof="hex", c=0.0, cap="flat", style="box",
          rings=[(0.40, 0.0), (0.51, 0.0), (0.62, 0.0)],
          scale=[(1.0, 1.0), (0.92, 0.92), (0.72, 0.72)])),
    ("Dry_Stem_2", "Paint", (0.024, 0.22, 0.024), (0.28, 0.51, -0.06), "#8C7A64", 32, "prism",
     dict(axis="y", prof="hex", c=0.0, cap="flat", style="box",
          rings=[(0.40, 0.0), (0.51, 0.0), (0.62, 0.0)],
          scale=[(1.0, 1.0), (0.92, 0.92), (0.72, 0.72)])),
    ("Dry_Stem_3", "Paint", (0.024, 0.22, 0.024), (0.30, 0.51, 0.12), "#8C7A64", 32, "prism",
     dict(axis="y", prof="hex", c=0.0, cap="flat", style="box",
          rings=[(0.40, 0.0), (0.51, 0.0), (0.62, 0.0)],
          scale=[(1.0, 1.0), (0.92, 0.92), (0.72, 0.72)])),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 19 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "PropPlanterBox_Paint"}

TILE_PX = {
    "Soil": 256,
    "Box_Front": 192, "Box_Back": 192, "Box_L": 192, "Box_R": 192, "Shrub_1": 192,
    "Shrub_2": 160, "Shrub_3": 160,
    "Corner_FL": 128, "Corner_FR": 128, "Corner_BL": 128, "Corner_BR": 128,
    "Lid_F": 128, "Lid_B": 128, "Shrub_4": 128,
    "Shrub_Top": 96,
    "Dry_Stem_1": 64, "Dry_Stem_2": 64, "Dry_Stem_3": 64,
}


def tile_rects():
    """Shelf-pack the 19 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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


def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "detail", len(DETAIL_PARTS))
    print("hull tris", sum(p[5] for p in PARTS if p[0] in HULL_PARTS))
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
