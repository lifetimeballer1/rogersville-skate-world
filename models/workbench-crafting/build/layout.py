"""Shared layout for workbench-crafting (spec models/specs/workbench-crafting.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_workbench_crafting.py (inside Blender).

1.80 x 0.85 x 2.00 m crafting workbench prop: heavy timber bench top 1.8 x
0.85 m at y 0.88..0.96 on 4 legs (y 0..0.88), front apron, lower shelf
(y 0.31..0.39), perforated pegboard (y 0.995..1.645) on 2 posts with
hanging tools flush on the board face (hammer, wrenches, saw, pliers,
screwdriver, tape measure plus chisel, file and small wrench), cast-iron
vise on the left top, sage work lamp moved to the left (base x -0.70,
shade x -0.62, y 1.78..2.00), mug, rolled plans, rope coil, toolbox and
handle plus wooden parts bin on the shelf, a hanging apron/bag on the
back-right (+X back face, y 0.46..0.88), and a taller skateboard deck
standing on the ground at the +X side against Leg_BR (y 0..0.88, touching
the bench top underside). Holes, rust, saw teeth, warm lens and labels are
paint only, no readable text. 35 parts, all hull, 0 detail: 1680 paint +
1680 ink tris, 2 draws, prop class ink 0.008 m. Bounds x -0.90..0.90,
y 0.00..2.00, z -0.425..0.425 (unchanged).

Tri counts with the prism generator (n = profile sides, k = rings):
rect fan = 8k, rect flat = 8k - 4, oct fan = 16k, oct flat = 16k - 4.
  Bench_Top 108 (rect flat k=14), Leg_* 44 (oct flat k=3),
  Apron_Front 44 (rect flat k=6), Hanging_Apron 28 (rect flat k=4),
  Lower_Shelf 56 (rect fan k=7), Pegboard 92 (rect flat k=12),
  Peg_Post_L/R 36 (rect flat k=5), Hammer_Head 36 (rect flat k=5),
  Hammer_Handle 28 (rect flat k=4), Wrench_1 36 (rect flat k=5),
  Wrench_2 32 (rect fan k=4), Saw 48 (rect fan k=6), Pliers 32 (rect fan
  k=4), Screwdriver 28 (rect flat k=4), Tape_Measure 24 (rect fan k=3),
  Peg_Chisel 36 (rect flat k=5), Peg_File 36 (rect flat k=5),
  Peg_Small_Wrench 36 (rect flat k=5), Vise_Body 60 (oct flat k=4),
  Vise_Jaw 36 (rect flat k=5), Lamp_Base 32 (oct fan k=2), Lamp_Arm 24
  (rect fan k=3), Lamp_Joint 32 (oct fan k=2), Lamp_Shade 80 (oct fan k=5),
  Mug 32 (oct fan k=2), Plans_Paper 28 (rect flat k=4), Rope_Coil 60
  (oct flat k=4), Toolbox 92 (rect flat k=12), Toolbox_Handle 28 (rect
  flat k=4), Parts_Bin 68 (rect flat k=9), Skateboard 160 (oct fan k=10,
  axis y). Total 1680.
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"

R_TOP = [(-0.90, 0.010), (-0.89, 0.003), (-0.72, 0.0), (-0.54, 0.0), (-0.36, 0.0), (-0.18, 0.0), (-0.06, 0.0),
         (0.06, 0.0), (0.18, 0.0), (0.36, 0.0), (0.54, 0.0), (0.72, 0.0), (0.89, 0.003), (0.90, 0.010)]
R_LEG = [(0.0, 0.012), (0.44, 0.0), (0.88, 0.012)]
R_APRON = [(-0.85, 0.010), (-0.84, 0.003), (-0.40, 0.0), (0.40, 0.0), (0.84, 0.003), (0.85, 0.010)]
# Hanging apron/bag on the back-right (+X) face: y 0.46..0.88, z 0.385..0.425.
R_APRON_BAG = [(0.46, 0.006), (0.48, 0.0), (0.84, 0.0), (0.88, 0.006)]
R_SHELF = [(-0.80, 0.010), (-0.79, 0.003), (-0.45, 0.0), (-0.05, 0.0), (0.35, 0.0), (0.79, 0.003), (0.80, 0.010)]
R_PEGBOARD = [(-0.85, 0.008), (-0.84, 0.002), (-0.70, 0.0), (-0.50, 0.0), (-0.28, 0.0), (-0.09, 0.0),
              (0.09, 0.0), (0.28, 0.0), (0.50, 0.0), (0.70, 0.0), (0.84, 0.002), (0.85, 0.008)]
R_PEGPOST = [(0.90, 0.010), (0.92, 0.004), (1.27, 0.0), (1.62, 0.004), (1.64, 0.010)]
R_HHEAD = [(-0.63, 0.008), (-0.62, 0.003), (-0.55, 0.0), (-0.48, 0.003), (-0.47, 0.008)]
R_HHANDLE = [(1.08, 0.006), (1.10, 0.0), (1.40, 0.0), (1.42, 0.006)]
S_HHANDLE = [(0.84, 0.84), (1.0, 1.0), (1.0, 1.0), (0.88, 0.88)]
R_WRENCH1 = [(1.15, 0.006), (1.17, 0.0), (1.32, 0.0), (1.47, 0.0), (1.49, 0.006)]
S_WRENCH1 = [(0.90, 1.0), (1.0, 1.0), (0.62, 1.0), (1.0, 1.0), (0.90, 1.0)]
R_WRENCH2 = [(1.16, 0.005), (1.18, 0.0), (1.42, 0.0), (1.44, 0.005)]
S_WRENCH2 = [(1.0, 1.0), (1.0, 1.0), (0.60, 1.0), (1.0, 1.0)]
R_SAW = [(1.13, 0.0), (1.20, 0.0), (1.27, 0.0), (1.33, 0.0), (1.40, 0.0), (1.55, 0.0)]
S_SAW = [(0.35, 0.80), (0.55, 0.85), (0.75, 0.90), (0.95, 1.0), (1.0, 1.0), (1.0, 1.0)]
R_PLIERS = [(1.19, 0.004), (1.21, 0.0), (1.36, 0.0), (1.41, 0.004)]
S_PLIERS = [(0.55, 0.90), (0.80, 1.0), (1.0, 1.0), (1.0, 1.0)]
R_SCREW = [(1.17, 0.004), (1.19, 0.0), (1.31, 0.0), (1.43, 0.004)]
S_SCREW = [(0.64, 0.80), (0.64, 0.80), (1.0, 1.0), (1.0, 1.0)]
R_TAPE = [(0.635, 0.008), (0.685, 0.0), (0.735, 0.008)]
# Extra pegboard tools: chisel, file and small wrench (flush on the pegboard).
R_CHISEL = [(1.17, 0.006), (1.19, 0.0), (1.30, 0.0), (1.45, 0.0), (1.47, 0.006)]
R_FILE = [(1.17, 0.006), (1.19, 0.0), (1.30, 0.0), (1.43, 0.0), (1.45, 0.006)]
R_SMWRENCH = [(1.18, 0.006), (1.20, 0.0), (1.31, 0.0), (1.42, 0.0), (1.44, 0.006)]
R_VISE = [(0.96, 0.010), (1.00, 0.0), (1.12, 0.0), (1.16, 0.010)]
R_VJAW = [(1.16, 0.008), (1.18, 0.002), (1.21, 0.0), (1.24, 0.002), (1.26, 0.008)]
R_LBASE = [(0.96, 0.0), (1.02, 0.0)]
S_LBASE = [(1.0, 1.0), (0.84, 0.84)]
R_LARM = [(1.02, 0.008), (1.40, 0.0), (1.78, 0.008)]
R_LSHADE = [(1.78, 0.0), (1.82, 0.0), (1.88, 0.0), (1.94, 0.0), (2.00, 0.0)]
S_LSHADE = [(1.0, 1.0), (0.95, 0.95), (0.89, 0.89), (0.81, 0.81), (0.68, 0.68)]
R_MUG = [(0.96, 0.0), (1.08, 0.0)]
S_MUG = [(0.88, 0.88), (1.0, 1.0)]
R_PLANS = [(-0.20, 0.006), (-0.18, 0.0), (0.28, 0.0), (0.30, 0.006)]
R_ROPE = [(0.96, 0.010), (0.985, 0.0), (1.035, 0.0), (1.06, 0.010)]
R_TOOLBOX = [(-0.675, 0.010), (-0.67, 0.003), (-0.60, 0.0), (-0.51, 0.0), (-0.42, 0.0), (-0.37, 0.0),
             (-0.33, 0.0), (-0.28, 0.0), (-0.19, 0.0), (-0.10, 0.0), (-0.03, 0.003), (-0.025, 0.010)]
R_TBH = [(-0.50, 0.006), (-0.48, 0.0), (-0.22, 0.0), (-0.20, 0.006)]
S_TBH = [(0.85, 0.85), (1.0, 1.0), (1.0, 1.0), (0.85, 0.85)]
R_BIN = [(0.075, 0.010), (0.08, 0.003), (0.17, 0.0), (0.27, 0.0), (0.35, 0.0), (0.43, 0.0), (0.53, 0.0),
         (0.62, 0.003), (0.625, 0.010)]
# Taller skateboard: y 0..0.88 (touches bench top underside at y 0.88).
R_SKATE = [(0.0, 0.006), (0.015, 0.002), (0.07, 0.0), (0.18, 0.0), (0.34, 0.0), (0.50, 0.0),
           (0.66, 0.0), (0.79, 0.0), (0.855, 0.002), (0.88, 0.006)]
S_SKATE = [(0.70, 0.55), (0.88, 0.82), (1.0, 0.96), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0),
           (1.0, 1.0), (1.0, 0.96), (0.88, 0.82), (0.70, 0.55)]

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- WorkbenchCrafting_Paint (35 parts, 1680 tris; all hull) ----------------
    ("Bench_Top", "Paint", (1.80, 0.08, 0.85), (0.0, 0.92, 0.0), "#8B6B4A", 108, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_TOP)),
    ("Leg_FL", "Paint", (0.12, 0.88, 0.12), (-0.82, 0.44, -0.36), "#6A5040", 44, "prism",
     dict(axis="y", prof="oct", c=0.022, cap="flat", style="box", rings=R_LEG)),
    ("Leg_FR", "Paint", (0.12, 0.88, 0.12), (0.82, 0.44, -0.36), "#6A5040", 44, "prism",
     dict(axis="y", prof="oct", c=0.022, cap="flat", style="box", rings=R_LEG)),
    ("Leg_BL", "Paint", (0.12, 0.88, 0.12), (-0.82, 0.44, 0.36), "#6A5040", 44, "prism",
     dict(axis="y", prof="oct", c=0.022, cap="flat", style="box", rings=R_LEG)),
    ("Leg_BR", "Paint", (0.12, 0.88, 0.12), (0.82, 0.44, 0.36), "#6A5040", 44, "prism",
     dict(axis="y", prof="oct", c=0.022, cap="flat", style="box", rings=R_LEG)),
    ("Apron_Front", "Paint", (1.70, 0.12, 0.08), (0.0, 0.82, -0.375), "#6A5040", 44, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_APRON)),
    ("Hanging_Apron", "Paint", (0.24, 0.42, 0.04), (0.64, 0.67, 0.405), "#7A8468", 28, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_APRON_BAG)),
    ("Lower_Shelf", "Paint", (1.60, 0.08, 0.60), (0.0, 0.35, 0.0), "#6A5040", 56, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_SHELF)),
    ("Pegboard", "Paint", (1.70, 0.65, 0.04), (0.0, 1.32, 0.395), "#B98854", 92, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_PEGBOARD)),
    ("Peg_Post_L", "Paint", (0.08, 0.74, 0.06), (-0.80, 1.27, 0.39), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PEGPOST)),
    ("Peg_Post_R", "Paint", (0.08, 0.74, 0.06), (0.80, 1.27, 0.39), "#6A5040", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_PEGPOST)),
    ("Hammer_Head", "Paint", (0.16, 0.07, 0.05), (-0.55, 1.45, 0.350), "#56606A", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_HHEAD)),
    ("Hammer_Handle", "Paint", (0.05, 0.34, 0.04), (-0.55, 1.25, 0.355), "#907060", 28, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_HHANDLE, scale=S_HHANDLE)),
    ("Wrench_1", "Paint", (0.06, 0.34, 0.04), (-0.25, 1.32, 0.355), "#8B939C", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WRENCH1, scale=S_WRENCH1)),
    ("Wrench_2", "Paint", (0.07, 0.28, 0.04), (-0.08, 1.30, 0.355), "#8B939C", 32, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WRENCH2, scale=S_WRENCH2)),
    ("Saw", "Paint", (0.14, 0.42, 0.04), (0.18, 1.34, 0.355), "#8B939C", 48, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_SAW, scale=S_SAW)),
    ("Pliers", "Paint", (0.08, 0.22, 0.04), (0.42, 1.30, 0.355), "#56606A", 32, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_PLIERS, scale=S_PLIERS)),
    ("Screwdriver", "Paint", (0.05, 0.26, 0.04), (0.60, 1.30, 0.355), "#C9AA56", 28, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_SCREW, scale=S_SCREW)),
    ("Tape_Measure", "Paint", (0.10, 0.08, 0.05), (0.685, 1.52, 0.350), "#C9AA56", 24, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_TAPE)),
    ("Peg_Chisel", "Paint", (0.04, 0.30, 0.04), (-0.74, 1.32, 0.355), "#8B939C", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_CHISEL)),
    ("Peg_File", "Paint", (0.04, 0.28, 0.04), (-0.38, 1.31, 0.355), "#8B939C", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_FILE)),
    ("Peg_Small_Wrench", "Paint", (0.06, 0.26, 0.04), (0.03, 1.31, 0.355), "#8B939C", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_SMWRENCH)),
    ("Vise_Body", "Paint", (0.28, 0.20, 0.22), (-0.70, 1.06, -0.28), "#6B4630", 60, "prism",
     dict(axis="y", prof="oct", c=0.030, cap="flat", style="box", rings=R_VISE)),
    ("Vise_Jaw", "Paint", (0.20, 0.10, 0.18), (-0.70, 1.21, -0.28), "#56606A", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_VJAW)),
    ("Lamp_Base", "Paint", (0.18, 0.06, 0.18), (-0.70, 0.99, 0.22), "#6E7048", 32, "prism",
     dict(axis="y", prof="oct", c=0.027, cap="fan", style="box", rings=R_LBASE, scale=S_LBASE)),
    ("Lamp_Arm", "Paint", (0.06, 0.76, 0.06), (-0.70, 1.40, 0.22), "#6E7048", 24, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_LARM)),
    ("Lamp_Joint", "Paint", (0.12, 0.08, 0.12), (-0.70, 1.40, 0.22), "#56606A", 32, "prism",
     dict(axis="y", prof="oct", c=0.020, cap="fan", style="box", rings=[(1.36, 0.0), (1.44, 0.0)])),
    ("Lamp_Shade", "Paint", (0.32, 0.22, 0.28), (-0.62, 1.89, 0.22), "#6E7048", 80, "prism",
     dict(axis="y", prof="oct", c=0.042, cap="fan", style="box", rings=R_LSHADE, scale=S_LSHADE)),
    ("Mug", "Paint", (0.10, 0.12, 0.10), (-0.32, 1.02, -0.20), "#D6C3A3", 32, "prism",
     dict(axis="y", prof="oct", c=0.015, cap="fan", style="box", rings=R_MUG, scale=S_MUG)),
    ("Plans_Paper", "Paint", (0.50, 0.04, 0.35), (0.05, 0.98, -0.14), "#D6C3A3", 28, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_PLANS)),
    ("Rope_Coil", "Paint", (0.30, 0.10, 0.30), (0.44, 1.01, 0.20), "#B59E78", 60, "prism",
     dict(axis="y", prof="oct", c=0.045, cap="flat", style="box", rings=R_ROPE)),
    ("Toolbox", "Paint", (0.65, 0.32, 0.40), (-0.35, 0.55, 0.04), "#6E7048", 92, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_TOOLBOX)),
    ("Toolbox_Handle", "Paint", (0.30, 0.06, 0.06), (-0.35, 0.74, 0.04), "#56606A", 28, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_TBH, scale=S_TBH)),
    ("Parts_Bin", "Paint", (0.55, 0.28, 0.40), (0.35, 0.53, 0.04), "#8C7A64", 68, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_BIN)),
    ("Skateboard", "Paint", (0.04, 0.88, 0.22), (0.87, 0.44, 0.19), "#8C7A64", 160, "prism",
     dict(axis="y", prof="oct", c=0.020, cap="fan", style="box", rings=R_SKATE, scale=S_SKATE)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 35 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "WorkbenchCrafting_Paint"}

TILE_PX = {
    "Bench_Top": 256, "Pegboard": 256, "Skateboard": 256,
    "Lamp_Shade": 192, "Lower_Shelf": 192, "Parts_Bin": 192, "Toolbox": 192,
    "Apron_Front": 160, "Vise_Body": 160,
    "Plans_Paper": 128, "Rope_Coil": 128, "Saw": 128, "Hanging_Apron": 128,
    "Hammer_Head": 96, "Lamp_Base": 96, "Leg_BL": 96, "Leg_BR": 96, "Leg_FL": 96, "Leg_FR": 96,
    "Mug": 96, "Toolbox_Handle": 96, "Vise_Jaw": 96,
    "Hammer_Handle": 64, "Lamp_Arm": 64, "Peg_Post_L": 64, "Peg_Post_R": 64, "Pliers": 64,
    "Screwdriver": 64, "Tape_Measure": 64, "Wrench_1": 64, "Wrench_2": 64,
    "Lamp_Joint": 64, "Peg_Chisel": 64, "Peg_File": 64, "Peg_Small_Wrench": 64,
}

MIN_TILE_H = 24


def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}
TILE_H = {p[0]: max(MIN_TILE_H, int(round(TILE_PX[p[0]] * UV_BAND[p[0]]))) for p in PARTS}


def tile_rects():
    """Shelf-pack the 35 rectangular face-band tiles into the 1024 atlas.
    Width = TILE_PX, height = max(24, round(width * UV_BAND)), 2 px pad on
    every side (4 px gap). Returns name -> (x0,y0,x1,y1) px."""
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
