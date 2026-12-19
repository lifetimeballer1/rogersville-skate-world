"""Shared layout for garden-plot (spec models/specs/garden-plot.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_garden_plot.py (inside Blender).

2.90 x 1.20 x 0.95 m mature garden plot prop: raised timber bed 2.4 x 1.2 m
(x -0.95..1.45, z ±0.6), bed boards 0.45 m high with 4 chamfered corner
posts (y 0..0.46), tilled soil y 0.30..0.42, 4 stakes y 0..0.95, 2 staked
tomato foliage masses (y 0.40..0.87) in the left planting column, a leafy
greens column in the middle and a low herb column on the right (three
side-by-side columns along x, each running front to back along z; plants
sit on soil top y 0.40, soil 20 mm below the board tops), and a sage
10-sided metal watering can on the ground at the front-left corner (body
x -1.45..-1.15, z -0.50..-0.20; spout reaches the left bed board at
x -0.95 with an octagonal rose head; top handle bar on two posts; side
handle bar on two posts on the front face). Leaves, fruit, furrows, rust
and brackets are paint only, no readable text. 26 parts, all hull, 0
detail: 1580 paint + 1580 ink tris, 2 draws, prop class ink 0.008 m.
Bounds x -1.45..1.45, y 0.00..0.95, z -0.60..0.60 (unchanged).

Tri counts with the prism generator (n = profile sides, k = rings):
rect fan = 8k, rect flat = 8k - 4, oct fan = 16k, oct flat = 16k - 4,
hex fan = 12k, 10-gon fan = 20k, 10-gon flat = 20k - 4.
  Frame_Front/Back/L/R 68 (rect flat k=9), Corner_* 44 (oct flat k=3),
  Soil 120 (rect fan k=15), Stake_* 36 (rect flat k=5),
  Tomato_Plant_1/2 132 (hex fan k=11), Greens_Row 140 (oct flat k=9),
  Herbs_Row 108 (oct flat k=7), Watering_Can_Body 116 (10-gon flat k=6),
  Watering_Can_Spout 44 (rect flat k=6), Watering_Can_Rose 44 (oct flat
  k=3), Watering_Can_Handle 36 (rect flat k=5), Handle_Post_A/B 20 (rect
  flat k=3), Side_Handle 36 (rect flat k=5), Side_Handle_Post_A/B 20
  (rect flat k=3). Total 1580.
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"

# Raised bed shifted +0.50 in x so the watering can sits at the front-left
# corner inside the same 2.90 x 1.20 m footprint (x -1.45..1.45, z ±0.60).
R_FRAME_X = [(-0.95, 0.010), (-0.94, 0.003), (-0.63, 0.0), (-0.19, 0.0), (0.25, 0.0),
             (0.69, 0.0), (1.13, 0.0), (1.44, 0.003), (1.45, 0.010)]
R_FRAME_Z = [(-0.50, 0.010), (-0.49, 0.003), (-0.36, 0.0), (-0.18, 0.0), (0.0, 0.0),
             (0.18, 0.0), (0.36, 0.0), (0.49, 0.003), (0.50, 0.010)]
R_POST = [(0.0, 0.008), (0.23, 0.0), (0.46, 0.008)]
R_SOIL = [(-0.85, 0.012), (-0.84, 0.004), (-0.61, 0.0), (-0.39, 0.0), (-0.17, 0.0), (0.05, 0.0),
          (0.19, 0.0), (0.25, 0.0), (0.31, 0.0), (0.45, 0.0), (0.67, 0.0), (0.89, 0.0),
          (1.11, 0.0), (1.34, 0.004), (1.35, 0.012)]
R_STAKE = [(0.0, 0.010), (0.02, 0.004), (0.475, 0.0), (0.93, 0.004), (0.95, 0.010)]
R_TOMATO = [(0.40, 0.0), (0.45, 0.0), (0.49, 0.0), (0.54, 0.0), (0.60, 0.0), (0.66, 0.0),
            (0.72, 0.0), (0.78, 0.0), (0.83, 0.0), (0.86, 0.0), (0.87, 0.0)]
S_TOMATO = [(0.60, 0.60), (0.82, 0.82), (0.95, 0.95), (1.0, 1.0), (0.86, 0.86), (0.98, 0.98),
            (1.0, 1.0), (0.84, 0.84), (0.66, 0.66), (0.42, 0.42), (0.16, 0.16)]
# Greens column runs front to back along z (z -0.45..0.45).
R_GREENS = [(-0.45, 0.008), (-0.44, 0.002), (-0.335, 0.0), (-0.175, 0.0), (0.0, 0.0),
            (0.175, 0.0), (0.335, 0.0), (0.44, 0.002), (0.45, 0.008)]
# Herbs column runs front to back along z (z -0.45..0.45).
R_HERBS = [(-0.45, 0.008), (-0.44, 0.002), (-0.30, 0.0), (0.0, 0.0),
           (0.30, 0.0), (0.44, 0.002), (0.45, 0.008)]
R_CAN = [(0.0, 0.010), (0.03, 0.004), (0.10, 0.0), (0.24, 0.0), (0.32, 0.004), (0.35, 0.010)]
S_CAN = [(0.90, 0.90), (0.96, 0.96), (1.0, 1.0), (1.0, 1.0), (0.96, 0.96), (0.90, 0.90)]
# Spout x -1.21..-1.01, tip meets the rose at x -1.01; rose x -1.01..-0.95
# touches the left bed board outer face at x -0.95.
R_SPOUT = [(-1.21, 0.010), (-1.195, 0.003), (-1.15, 0.0), (-1.07, 0.0), (-1.025, 0.003), (-1.01, 0.010)]
S_SPOUT = [(0.72, 0.72), (0.86, 0.86), (1.0, 1.0), (1.0, 1.0), (0.86, 0.86), (0.72, 0.72)]
R_ROSE = [(-1.01, 0.010), (-0.98, 0.0), (-0.95, 0.010)]
R_HANDLE = [(-1.42, 0.0), (-1.40, 0.0), (-1.30, 0.0), (-1.20, 0.0), (-1.18, 0.0)]
S_HANDLE = [(0.86, 0.90), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0), (0.86, 0.90)]
R_POSTH = [(0.35, 0.0), (0.3625, 0.0), (0.375, 0.0)]
# Side handle bar on the front face of the can (y 0.10..0.32, z -0.18..-0.14).
R_SIDEH = [(0.10, 0.0), (0.12, 0.0), (0.21, 0.0), (0.30, 0.0), (0.32, 0.0)]
# Side handle posts connect the body front face (z -0.20) to the bar (z -0.18..-0.14).
R_SIDEP = [(-0.22, 0.0), (-0.19, 0.0), (-0.16, 0.0)]

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- GardenPlot_Paint (26 parts, 1580 tris; all hull) ----------------
    # Raised-bed boards: rect 9 rings flat caps = 8*9 - 4 = 68 tris each.
    ("Frame_Front", "Paint", (2.40, 0.42, 0.10), (0.25, 0.21, -0.55), "#6A5040", 68, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_FRAME_X)),
    ("Frame_Back", "Paint", (2.40, 0.42, 0.10), (0.25, 0.21, 0.55), "#6A5040", 68, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_FRAME_X)),
    ("Frame_L", "Paint", (0.10, 0.42, 1.00), (-0.90, 0.21, 0.0), "#6A5040", 68, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_FRAME_Z)),
    ("Frame_R", "Paint", (0.10, 0.42, 1.00), (1.40, 0.21, 0.0), "#6A5040", 68, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_FRAME_Z)),
    # 4 chamfered corner posts: oct 3 rings flat caps = 16*3 - 4 = 44 tris each; y 0..0.46.
    ("Corner_FL", "Paint", (0.12, 0.46, 0.12), (-0.89, 0.23, -0.54), "#43332A", 44, "prism",
     dict(axis="y", prof="oct", c=0.030, cap="flat", style="box", rings=R_POST)),
    ("Corner_FR", "Paint", (0.12, 0.46, 0.12), (1.39, 0.23, -0.54), "#43332A", 44, "prism",
     dict(axis="y", prof="oct", c=0.030, cap="flat", style="box", rings=R_POST)),
    ("Corner_BL", "Paint", (0.12, 0.46, 0.12), (-0.89, 0.23, 0.54), "#43332A", 44, "prism",
     dict(axis="y", prof="oct", c=0.030, cap="flat", style="box", rings=R_POST)),
    ("Corner_BR", "Paint", (0.12, 0.46, 0.12), (1.39, 0.23, 0.54), "#43332A", 44, "prism",
     dict(axis="y", prof="oct", c=0.030, cap="flat", style="box", rings=R_POST)),
    # Tilled soil bed: rect 15 rings fan caps = 8*15 = 120 tris; y 0.30..0.42.
    ("Soil", "Paint", (2.20, 0.10, 1.00), (0.25, 0.35, 0.0), "#5C4A3A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_SOIL)),
    # 4 plant stakes in the tomato column: rect 5 rings flat caps = 36 tris each; y 0..0.95.
    ("Stake_FL", "Paint", (0.06, 0.95, 0.06), (-0.57, 0.475, -0.25), "#B98854", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_STAKE)),
    ("Stake_FR", "Paint", (0.06, 0.95, 0.06), (-0.33, 0.475, -0.25), "#B98854", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_STAKE)),
    ("Stake_BL", "Paint", (0.06, 0.95, 0.06), (-0.57, 0.475, 0.25), "#B98854", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_STAKE)),
    ("Stake_BR", "Paint", (0.06, 0.95, 0.06), (-0.33, 0.475, 0.25), "#B98854", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_STAKE)),
    # 2 staked tomato foliage masses in the left column: hex 11 rings fan caps = 132 tris each.
    ("Tomato_Plant_1", "Paint", (0.50, 0.47, 0.40), (-0.45, 0.635, -0.25), "#5A7830", 132, "prism",
     dict(axis="y", prof="hex", c=0.0, cap="fan", style="box", rings=R_TOMATO, scale=S_TOMATO)),
    ("Tomato_Plant_2", "Paint", (0.50, 0.47, 0.40), (-0.45, 0.635, 0.25), "#5A7830", 132, "prism",
     dict(axis="y", prof="hex", c=0.0, cap="fan", style="box", rings=R_TOMATO, scale=S_TOMATO)),
    # Leafy greens column in the middle: oct 9 rings flat caps = 140 tris; y 0.40..0.60.
    ("Greens_Row", "Paint", (0.65, 0.20, 0.90), (0.375, 0.50, 0.0), "#5A7830", 140, "prism",
     dict(axis="z", prof="oct", c=0.030, cap="flat", style="box", rings=R_GREENS)),
    # Low herb column on the right: oct 7 rings flat caps = 108 tris; y 0.40..0.58.
    ("Herbs_Row", "Paint", (0.45, 0.18, 0.90), (1.025, 0.49, 0.0), "#6E7048", 108, "prism",
     dict(axis="z", prof="oct", c=0.027, cap="flat", style="box", rings=R_HERBS)),
    # Watering can body at front-left, 10-sided: 10-gon 6 rings flat caps = 116 tris; y 0..0.35.
    ("Watering_Can_Body", "Paint", (0.30, 0.35, 0.30), (-1.30, 0.175, -0.35), "#6E7048", 116, "prism",
     dict(axis="y", prof="10", c=0.0, cap="flat", style="box", rings=R_CAN, scale=S_CAN)),
    # Spout: rect 6 rings flat caps = 44 tris; x -1.21..-1.01, y 0.25..0.35.
    ("Watering_Can_Spout", "Paint", (0.20, 0.10, 0.10), (-1.11, 0.30, -0.35), "#6E7048", 44, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SPOUT, scale=S_SPOUT)),
    # Rose (spout head): oct 3 rings flat caps = 44 tris; x -1.01..-0.95, y 0.23..0.37.
    ("Watering_Can_Rose", "Paint", (0.06, 0.14, 0.14), (-0.98, 0.30, -0.35), "#6E7048", 44, "prism",
     dict(axis="x", prof="oct", c=0.020, cap="flat", style="box", rings=R_ROSE)),
    # Top handle: rect 5 rings flat caps = 36 tris; x -1.42..-1.18, y 0.369..0.405.
    ("Watering_Can_Handle", "Paint", (0.24, 0.036, 0.06), (-1.30, 0.387, -0.35), "#6E7048", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_HANDLE, scale=S_HANDLE)),
    ("Watering_Can_Handle_Post_A", "Paint", (0.06, 0.025, 0.06), (-1.38, 0.3625, -0.35), "#6E7048", 20, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_POSTH)),
    ("Watering_Can_Handle_Post_B", "Paint", (0.06, 0.025, 0.06), (-1.22, 0.3625, -0.35), "#6E7048", 20, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_POSTH)),
    # Side handle bar on the front face: rect 5 rings flat caps = 36 tris; y 0.10..0.32.
    ("Watering_Can_Side_Handle", "Paint", (0.06, 0.22, 0.04), (-1.30, 0.21, -0.16), "#6E7048", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_SIDEH)),
    # Side handle posts: rect 3 rings flat caps = 20 tris each; z -0.22..-0.16.
    ("Watering_Can_Side_Handle_Post_A", "Paint", (0.04, 0.04, 0.06), (-1.30, 0.12, -0.19), "#6E7048", 20, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SIDEP)),
    ("Watering_Can_Side_Handle_Post_B", "Paint", (0.04, 0.04, 0.06), (-1.30, 0.30, -0.19), "#6E7048", 20, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SIDEP)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 26 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "GardenPlot_Paint"}

TILE_PX = {
    "Frame_Front": 256, "Frame_Back": 256, "Soil": 256,
    "Frame_L": 192, "Frame_R": 192, "Tomato_Plant_1": 192, "Tomato_Plant_2": 192,
    "Greens_Row": 192, "Watering_Can_Body": 192,
    "Herbs_Row": 160,
    "Corner_FL": 128, "Corner_FR": 128, "Corner_BL": 128, "Corner_BR": 128,
    "Watering_Can_Spout": 96, "Watering_Can_Handle": 96, "Watering_Can_Rose": 96,
    "Watering_Can_Side_Handle": 96,
    "Watering_Can_Handle_Post_A": 64, "Watering_Can_Handle_Post_B": 64,
    "Watering_Can_Side_Handle_Post_A": 64, "Watering_Can_Side_Handle_Post_B": 64,
    "Stake_FL": 64, "Stake_FR": 64, "Stake_BL": 64, "Stake_BR": 64,
}

# Fixed strip height for thin stakes (64 x 24) so the face band is paintable.
STRIP_H = {"Stake_FL": 24, "Stake_FR": 24, "Stake_BL": 24, "Stake_BR": 24}


def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}
TILE_H = {p[0]: STRIP_H.get(p[0], max(1, int(round(TILE_PX[p[0]] * UV_BAND[p[0]])))) for p in PARTS}


def tile_rects():
    """Shelf-pack the 26 rectangular face-band tiles into the 1024 atlas.
    Width = TILE_PX, height = round(width * UV_BAND) (stakes fixed 64 x 24),
    2 px pad on every side (4 px gap between tiles). Returns name -> (x0,y0,x1,y1)."""
    order = sorted(PARTS, key=lambda p: (-TILE_H[p[0]], -TILE_PX[p[0]], p[0]))
    rects = {}
    x = 2
    y = 2
    row_h = 0
    for p in order:
        w = TILE_PX[p[0]]
        h = TILE_H[p[0]]
        if x + w > ATLAS - 2:
            x = 2
            y += row_h + 4
            row_h = 0
        rects[p[0]] = (x, y, x + w, y + h)
        x += w + 4
        row_h = max(row_h, h)
    if y + row_h > ATLAS - 2:
        raise RuntimeError("atlas overflow: %d" % (y + row_h))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "detail", len(DETAIL_PARTS))
    print("hull tris", sum(p[5] for p in PARTS if p[0] in HULL_PARTS))
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
    for n in sorted(r):
        print(" ", n, TILE_PX[n], TILE_H[n], "UV_BAND", UV_BAND[n], r[n])
