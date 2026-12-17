"""Shared layout for prop-wood-crate (spec models/specs/prop-wood-crate.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z, stencil
face to -Z). Blender coords = (x, -z, y). Used by paint_atlas.py (system
Python) and build_prop_wood_crate.py (inside Blender).

0.80 x 0.80 x 0.80 m slatted shipping crate, no solid core box:
- 4 chamfered corner battens 0.07 x 0.8 x 0.07 (oct 3 rings fan = 48 tris each)
- 16 bevelled slats 0.66 x 0.14 x 0.036, 4 per side, real 0.04 m gaps
  (rect 5 rings flat = 36 tris each; front/back along X, sides along Z)
- 4 top rails (rect 5 rings fan = 40 tris each)
- 4 bottom rails (rect 4 rings fan = 32 tris each)
- 3 lid boards 0.24 x 0.036 x 0.66 (rect 5 rings fan = 40 tris each)
31 parts, all hull, 0 detail: 1176 paint + 1176 ink tris, 2 draws, prop
class ink 0.008 m. Bounds x -0.40..0.40, y 0.00..0.80, z -0.40..0.40.
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"

# ring sets: (t_abs, inset). Inset chamfers the ends; inset-0 rings hold the exact AABB.
R_SLAT_X = [(-0.33, 0.006), (-0.318, 0.0), (0.0, 0.0), (0.318, 0.0), (0.33, 0.006)]
R_SLAT_Z = [(-0.33, 0.006), (-0.318, 0.0), (0.0, 0.0), (0.318, 0.0), (0.33, 0.006)]
R_TOPR_X = [(-0.40, 0.006), (-0.388, 0.0), (0.0, 0.0), (0.388, 0.0), (0.40, 0.006)]
R_TOPR_Z = [(-0.33, 0.006), (-0.318, 0.0), (0.0, 0.0), (0.318, 0.0), (0.33, 0.006)]
R_BOTR_X = [(-0.40, 0.006), (-0.385, 0.0), (0.385, 0.0), (0.40, 0.006)]
R_BOTR_Z = [(-0.32, 0.006), (-0.305, 0.0), (0.305, 0.0), (0.32, 0.006)]
R_LID = [(-0.33, 0.006), (-0.318, 0.0), (0.0, 0.0), (0.318, 0.0), (0.33, 0.006)]

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- PropWoodCrate_Paint (31 parts, 1176 tris; all hull) ----------------
    # 4 chamfered corner battens: oct 3 rings fan = 48 tris each.
    ("Batten_FL", "Paint", (0.07, 0.80, 0.07), (-0.365, 0.40, -0.365), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.0, 0.012), (0.40, 0.0), (0.80, 0.012)])),
    ("Batten_FR", "Paint", (0.07, 0.80, 0.07), (0.365, 0.40, -0.365), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.0, 0.012), (0.40, 0.0), (0.80, 0.012)])),
    ("Batten_BL", "Paint", (0.07, 0.80, 0.07), (-0.365, 0.40, 0.365), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.0, 0.012), (0.40, 0.0), (0.80, 0.012)])),
    ("Batten_BR", "Paint", (0.07, 0.80, 0.07), (0.365, 0.40, 0.365), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.0, 0.012), (0.40, 0.0), (0.80, 0.012)])),
    # 16 bevelled slats: rect 5 rings flat caps = 8*5 - 4 = 36 tris each.
    ("Slat_F1", "Paint", (0.66, 0.14, 0.036), (0.0, 0.11, -0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_F2", "Paint", (0.66, 0.14, 0.036), (0.0, 0.29, -0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_F3", "Paint", (0.66, 0.14, 0.036), (0.0, 0.47, -0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_F4", "Paint", (0.66, 0.14, 0.036), (0.0, 0.65, -0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_B1", "Paint", (0.66, 0.14, 0.036), (0.0, 0.11, 0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_B2", "Paint", (0.66, 0.14, 0.036), (0.0, 0.29, 0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_B3", "Paint", (0.66, 0.14, 0.036), (0.0, 0.47, 0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_B4", "Paint", (0.66, 0.14, 0.036), (0.0, 0.65, 0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_L1", "Paint", (0.036, 0.14, 0.66), (-0.382, 0.11, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_L2", "Paint", (0.036, 0.14, 0.66), (-0.382, 0.29, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_L3", "Paint", (0.036, 0.14, 0.66), (-0.382, 0.47, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_L4", "Paint", (0.036, 0.14, 0.66), (-0.382, 0.65, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_R1", "Paint", (0.036, 0.14, 0.66), (0.382, 0.11, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_R2", "Paint", (0.036, 0.14, 0.66), (0.382, 0.29, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_R3", "Paint", (0.036, 0.14, 0.66), (0.382, 0.47, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_R4", "Paint", (0.036, 0.14, 0.66), (0.382, 0.65, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    # 4 top rails: rect 5 rings fan = 40 tris each.
    ("Rail_TF", "Paint", (0.80, 0.07, 0.07), (0.0, 0.765, -0.365), "#6B4630", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_TOPR_X)),
    ("Rail_TB", "Paint", (0.80, 0.07, 0.07), (0.0, 0.765, 0.365), "#6B4630", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_TOPR_X)),
    ("Rail_TL", "Paint", (0.07, 0.07, 0.66), (-0.365, 0.765, 0.0), "#6B4630", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_TOPR_Z)),
    ("Rail_TR", "Paint", (0.07, 0.07, 0.66), (0.365, 0.765, 0.0), "#6B4630", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_TOPR_Z)),
    # 4 bottom rails: rect 4 rings fan = 32 tris each.
    ("Rail_BF", "Paint", (0.80, 0.06, 0.06), (0.0, 0.03, -0.37), "#43332A", 32, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_BOTR_X)),
    ("Rail_BB", "Paint", (0.80, 0.06, 0.06), (0.0, 0.03, 0.37), "#43332A", 32, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_BOTR_X)),
    ("Rail_BL", "Paint", (0.06, 0.06, 0.64), (-0.37, 0.03, 0.0), "#43332A", 32, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_BOTR_Z)),
    ("Rail_BR", "Paint", (0.06, 0.06, 0.64), (0.37, 0.03, 0.0), "#43332A", 32, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_BOTR_Z)),
    # 3 lid boards: rect 5 rings fan = 40 tris each; gaps 0.02 m between boards.
    ("Lid_A", "Paint", (0.24, 0.036, 0.66), (-0.26, 0.75, 0.0), "#8C7A64", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),
    ("Lid_B", "Paint", (0.24, 0.036, 0.66), (0.0, 0.75, 0.0), "#8C7A64", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),
    ("Lid_C", "Paint", (0.24, 0.036, 0.66), (0.26, 0.75, 0.0), "#8C7A64", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 31 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "PropWoodCrate_Paint"}

TILE_PX = {}
for _p in PARTS:
    _n = _p[0]
    if _n.startswith("Lid"):
        TILE_PX[_n] = 160
    elif _n.startswith("Rail_T"):
        TILE_PX[_n] = 96
    elif _n.startswith("Rail_B"):
        TILE_PX[_n] = 96
    else:
        TILE_PX[_n] = 128


def tile_rects():
    """Shelf-pack the 31 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
