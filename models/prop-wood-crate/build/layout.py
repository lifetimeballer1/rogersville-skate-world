"""Shared layout for prop-wood-crate (spec models/specs/prop-wood-crate.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z, stencil
face to -Z). Blender coords = (x, -z, y). Used by paint_atlas.py (system
Python) and build_prop_wood_crate.py (inside Blender).

0.80 x 0.80 x 0.80 m slatted shipping crate, no solid core box:
- 4 corner battens 0.068 x 0.78 x 0.068 at (+-0.364): full oct section from
  y 0.01 to 0.79 (ends sit inside the rails; 2 mm behind the outer face),
  inner faces exactly at +-0.33 for every slat row (oct 3 rings fan = 48 tris)
- 16 bevelled slats 0.66 x 0.14 x 0.036, 4 per side at y 0.13 / 0.31 / 0.49 /
  0.66 (rows rest on the bottom rails, top slats meet the top rails; gaps
  0.04 / 0.04 / 0.03 m; rect 5 rings flat = 36 tris each)
- 4 top rails: front/back 0.80 x 0.07 x 0.07 at z +-0.365, sides 0.07 x 0.07
  x 0.66 between them (rect 5 rings fan = 40 tris each)
- 4 bottom rails: front/back 0.80 x 0.06 x 0.06 at z +-0.37, sides 0.06 x 0.06
  x 0.66 between them (rect 4 rings fan = 32 tris each)
- 3 lid boards 0.24 x 0.036 x 0.66 (Lid_A / Lid_C 0.644 with ends inside the
  side rails) (rect 5 rings fan = 40 tris each)
- 3 floor boards 0.21 x 0.036 x 0.69 along Z resting on the bottom rails at
  y 0.06..0.096 (rect 5 rings flat = 36 tris each)
Fix pass 1: UV v2 fit/cyl mapping, luma floor 40, contact fixes (no same-facing
coplanar faces, slats on battens/rails, floor boards added).
Fix pass 2: luma floor 41.
Fix pass 3: clean 3-band tiles (no hatch/wear/blobs/cracks), rectangular
face-band atlas tiles (no filler waste), luma floor 44, lifted batten
(#8A664A) and bottom rail (#6A5848) palettes, Lid_A/Lid_C 0.66, Floor_A/B/C
0.22 x 0.036 x 0.68 (contacts fixed, no overlap/gap).
34 parts, all hull, 0 detail: 1284 paint + 1284 ink tris, 2 draws, prop
class ink 0.008 m nominal (0.0121 m max). Bounds x -0.40..0.40, y 0.00..0.80, z -0.40..0.40.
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
R_BOTR_Z = [(-0.33, 0.006), (-0.318, 0.0), (0.318, 0.0), (0.33, 0.006)]
R_LID = [(-0.33, 0.006), (-0.318, 0.0), (0.0, 0.0), (0.318, 0.0), (0.33, 0.006)]
# fixpass3: Lid_A/Lid_C use R_LID (0.66) so z ends meet the top rail inner faces.
R_FLOOR = [(-0.34, 0.006), (-0.328, 0.0), (0.0, 0.0), (0.328, 0.0), (0.34, 0.006)]

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- PropWoodCrate_Paint (31 parts, 1176 tris; all hull) ----------------
    # 4 chamfered corner battens: oct 3 rings fan = 48 tris each.
    ("Batten_FL", "Paint", (0.068, 0.78, 0.068), (-0.364, 0.40, -0.364), "#8A664A", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.01, 0.0), (0.40, 0.0), (0.79, 0.0)])),
    ("Batten_FR", "Paint", (0.068, 0.78, 0.068), (0.364, 0.40, -0.364), "#8A664A", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.01, 0.0), (0.40, 0.0), (0.79, 0.0)])),
    ("Batten_BL", "Paint", (0.068, 0.78, 0.068), (-0.364, 0.40, 0.364), "#8A664A", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.01, 0.0), (0.40, 0.0), (0.79, 0.0)])),
    ("Batten_BR", "Paint", (0.068, 0.78, 0.068), (0.364, 0.40, 0.364), "#8A664A", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.01, 0.0), (0.40, 0.0), (0.79, 0.0)])),
    # 16 bevelled slats: rect 5 rings flat caps = 8*5 - 4 = 36 tris each.
    ("Slat_F1", "Paint", (0.66, 0.14, 0.036), (0.0, 0.13, -0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_F2", "Paint", (0.66, 0.14, 0.036), (0.0, 0.31, -0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_F3", "Paint", (0.66, 0.14, 0.036), (0.0, 0.49, -0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_F4", "Paint", (0.66, 0.14, 0.036), (0.0, 0.66, -0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_B1", "Paint", (0.66, 0.14, 0.036), (0.0, 0.13, 0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_B2", "Paint", (0.66, 0.14, 0.036), (0.0, 0.31, 0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_B3", "Paint", (0.66, 0.14, 0.036), (0.0, 0.49, 0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_B4", "Paint", (0.66, 0.14, 0.036), (0.0, 0.66, 0.382), "#8C7A64", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_X)),
    ("Slat_L1", "Paint", (0.036, 0.14, 0.66), (-0.382, 0.13, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_L2", "Paint", (0.036, 0.14, 0.66), (-0.382, 0.31, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_L3", "Paint", (0.036, 0.14, 0.66), (-0.382, 0.49, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_L4", "Paint", (0.036, 0.14, 0.66), (-0.382, 0.66, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_R1", "Paint", (0.036, 0.14, 0.66), (0.382, 0.13, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_R2", "Paint", (0.036, 0.14, 0.66), (0.382, 0.31, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_R3", "Paint", (0.036, 0.14, 0.66), (0.382, 0.49, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_SLAT_Z)),
    ("Slat_R4", "Paint", (0.036, 0.14, 0.66), (0.382, 0.66, 0.0), "#8C7A64", 36, "prism",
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
    ("Rail_BF", "Paint", (0.80, 0.06, 0.06), (0.0, 0.03, -0.37), "#6A5848", 32, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_BOTR_X)),
    ("Rail_BB", "Paint", (0.80, 0.06, 0.06), (0.0, 0.03, 0.37), "#6A5848", 32, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_BOTR_X)),
    ("Rail_BL", "Paint", (0.06, 0.06, 0.66), (-0.37, 0.03, 0.0), "#6A5848", 32, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_BOTR_Z)),
    ("Rail_BR", "Paint", (0.06, 0.06, 0.66), (0.37, 0.03, 0.0), "#6A5848", 32, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_BOTR_Z)),
    # 3 lid boards: rect 5 rings fan = 40 tris each; gaps 0.02 m between boards.
    ("Lid_A", "Paint", (0.24, 0.036, 0.66), (-0.26, 0.75, 0.0), "#8C7A64", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),
    ("Lid_B", "Paint", (0.24, 0.036, 0.66), (0.0, 0.75, 0.0), "#8C7A64", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),
    ("Lid_C", "Paint", (0.24, 0.036, 0.66), (0.26, 0.75, 0.0), "#8C7A64", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),
    # 3 floor boards along Z: rect 5 rings flat = 36 tris each; rest on the bottom rails.
    ("Floor_A", "Paint", (0.22, 0.036, 0.68), (-0.23, 0.078, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_FLOOR)),
    ("Floor_B", "Paint", (0.22, 0.036, 0.68), (0.0, 0.078, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_FLOOR)),
    ("Floor_C", "Paint", (0.22, 0.036, 0.68), (0.23, 0.078, 0.0), "#8C7A64", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", style="box", rings=R_FLOOR)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 34 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "PropWoodCrate_Paint"}

TILE_W = {"Batten": 238, "Slat": 357, "Rail_T": 208, "Rail_B": 208, "Lid": 357, "Floor": 298}
TILE_PX = {}
for _p in PARTS:
    _n = _p[0]
    if _n.startswith("Batten"):
        TILE_PX[_n] = TILE_W["Batten"]
    elif _n.startswith("Slat"):
        TILE_PX[_n] = TILE_W["Slat"]
    elif _n.startswith("Rail_T"):
        TILE_PX[_n] = TILE_W["Rail_T"]
    elif _n.startswith("Rail_B"):
        TILE_PX[_n] = TILE_W["Rail_B"]
    elif _n.startswith("Lid"):
        TILE_PX[_n] = TILE_W["Lid"]
    elif _n.startswith("Floor"):
        TILE_PX[_n] = TILE_W["Floor"]
    else:
        TILE_PX[_n] = 128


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
