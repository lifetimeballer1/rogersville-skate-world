"""# fixpass3-prop-board-stack
Shared layout for prop-board-stack (spec models/specs/prop-board-stack.md).

Fix pass 3 (judge FAIL): clean 15-tile atlas, rectangular face-band tiles
(width TILE_PX, height = round(width * UV_BAND), 2 px pad, NO filler; rims use
a fixed 24 px strip height because their face band would be only 3 px tall).
Atlas background is filled with a mid tone (no empty background).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y). Used by paint_atlas.py (system Python) and
build_prop_board_stack.py (inside Blender).

1.60 x 0.60 x 0.70 m yard stack: 2 timber bearers on the ground, 6 weathered
planks (1.56 m long, staggered in x, y 0.08..0.296) stacked on them, 2 corrugated
sheets standing on Plank_6 with folded rims (tops at y 0.70), 2 shims on top,
and 1 loose board lying on the ground against the front bearer (z -0.30..-0.06).
Corrugation ridges, rust and nail heads are paint only (flat boxes).
15 parts, all hull, 0 detail: 960 paint + 960 ink tris, 2 draws, prop class
ink 0.008 m. Bounds x -0.80..0.80, y 0.00..0.70, z -0.30..0.30.

Every part hits its spec tri count: Bearer_A/B 64 (rect 8 rings fan),
Plank_1..6 60 (rect 8 rings flat), Sheet_A/B 112 (rect 14 rings fan),
Sheet_Rim_A/B 48 (rect 6 rings fan), Loose_Board 72 (rect 9 rings fan),
Shim_A/B 40 (rect 5 rings fan).
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"

R_PLANK = [(-0.78, 0.010), (-0.77, 0.003), (-0.58, 0.0), (-0.20, 0.0),
           (0.20, 0.0), (0.58, 0.0), (0.77, 0.003), (0.78, 0.010)]
def rplank(dx):
    return [(a + dx, b) for a, b in R_PLANK]
R_SHEET_A = [(-0.65, 0.008), (-0.64, 0.002), (-0.57, 0.0), (-0.45, 0.0), (-0.30, 0.0), (-0.15, 0.0), (-0.05, 0.0),
             (0.05, 0.0), (0.15, 0.0), (0.30, 0.0), (0.45, 0.0), (0.57, 0.0), (0.64, 0.002), (0.65, 0.008)]
R_SHEET_B = [(-0.54, 0.008), (-0.53, 0.002), (-0.46, 0.0), (-0.34, 0.0), (-0.20, 0.0), (-0.06, 0.0), (0.02, 0.0),
             (0.10, 0.0), (0.18, 0.0), (0.32, 0.0), (0.46, 0.0), (0.58, 0.0), (0.65, 0.002), (0.66, 0.008)]
R_RIM_A = [(-0.66, 0.008), (-0.65, 0.002), (-0.40, 0.0), (0.40, 0.0), (0.65, 0.002), (0.66, 0.008)]
R_RIM_B = [(-0.55, 0.008), (-0.54, 0.002), (-0.29, 0.0), (0.41, 0.0), (0.66, 0.002), (0.67, 0.008)]
R_LOOSE = [(-0.67, 0.010), (-0.66, 0.003), (-0.52, 0.0), (-0.34, 0.0), (-0.22, 0.0),
           (-0.10, 0.0), (0.08, 0.0), (0.22, 0.003), (0.23, 0.010)]
R_SHIM_A = [(-0.50, 0.008), (-0.49, 0.002), (-0.30, 0.0), (-0.11, 0.002), (-0.10, 0.008)]
R_SHIM_B = [(0.10, 0.008), (0.11, 0.002), (0.30, 0.0), (0.49, 0.002), (0.50, 0.008)]
R_BEARER = [(-0.06, 0.010), (-0.05, 0.004), (-0.02, 0.0), (0.10, 0.0),
            (0.22, 0.0), (0.26, 0.0), (0.29, 0.004), (0.30, 0.010)]

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- PropBoardStack_Paint (15 parts, 960 tris; all hull) ----------------
    # 2 timber bearers: rect 8 rings fan caps = 8*8 = 64 tris each; y 0..0.08, z -0.06..0.30
    # (front face z -0.06 touched by the loose board).
    ("Bearer_A", "Paint", (0.08, 0.08, 0.36), (-0.50, 0.04, 0.12), "#43332A", 64, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_BEARER)),
    ("Bearer_B", "Paint", (0.08, 0.08, 0.36), (0.50, 0.04, 0.12), "#43332A", 64, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_BEARER)),
    # 6 weathered planks, 1.56 m long, staggered in x by 0..±0.02 (ends stay inside x ±0.80),
    # y 0.08..0.296, z -0.14..0.30; rect 8 rings flat caps = 60 tris each.
    ("Plank_1", "Paint", (1.56, 0.036, 0.44), (0.0, 0.098, 0.08), "#8C7A64", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=rplank(0.0))),
    ("Plank_2", "Paint", (1.56, 0.036, 0.44), (0.02, 0.134, 0.08), "#8C7A64", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=rplank(0.02))),
    ("Plank_3", "Paint", (1.56, 0.036, 0.44), (-0.02, 0.170, 0.08), "#6B4630", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=rplank(-0.02))),
    ("Plank_4", "Paint", (1.56, 0.036, 0.44), (0.01, 0.206, 0.08), "#8C7A64", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=rplank(0.01))),
    ("Plank_5", "Paint", (1.56, 0.036, 0.44), (-0.01, 0.242, 0.08), "#8C7A64", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=rplank(-0.01))),
    ("Plank_6", "Paint", (1.56, 0.036, 0.44), (0.0, 0.278, 0.08), "#6B4630", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=rplank(0.0))),
    # Corrugated sheets stand on Plank_6 top (y 0.296); tops end inside the folded rims
    # (Sheet_A top y 0.68 inside Rim_A y 0.66..0.70; Sheet_B top y 0.62 inside Rim_B y 0.60..0.64).
    ("Sheet_A", "Paint", (1.30, 0.384, 0.036), (0.0, 0.488, 0.22), "#7E8890", 112, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_SHEET_A)),
    ("Sheet_Rim_A", "Paint", (1.32, 0.04, 0.04), (0.0, 0.68, 0.22), "#8E969E", 48, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_RIM_A)),
    ("Sheet_B", "Paint", (1.20, 0.324, 0.036), (0.06, 0.458, 0.256), "#8C949C", 112, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_SHEET_B)),
    ("Sheet_Rim_B", "Paint", (1.22, 0.04, 0.04), (0.06, 0.62, 0.256), "#9AA2AA", 48, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_RIM_B)),
    # Loose board: rect 9 rings fan caps = 72 tris; on the ground z -0.30..-0.06, its back
    # face touches the bearer front faces at z -0.06.
    ("Loose_Board", "Paint", (0.90, 0.036, 0.24), (-0.22, 0.018, -0.18), "#8C7A64", 72, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_LOOSE)),
    # 2 stack shims: rect 5 rings fan caps = 8*5 = 40 tris each; on top of Plank_6.
    ("Shim_A", "Paint", (0.40, 0.036, 0.16), (-0.30, 0.314, 0.10), "#6B4630", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_SHIM_A)),
    ("Shim_B", "Paint", (0.40, 0.036, 0.16), (0.30, 0.314, 0.10), "#6B4630", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_SHIM_B)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 15 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "PropBoardStack_Paint"}

TILE_PX = {
    "Sheet_A": 256, "Sheet_B": 256,
    "Plank_1": 192, "Plank_2": 192, "Plank_3": 192, "Plank_4": 192,
    "Plank_5": 192, "Plank_6": 192, "Loose_Board": 192,
    "Bearer_A": 128, "Bearer_B": 128,
    "Sheet_Rim_A": 96, "Sheet_Rim_B": 96, "Shim_A": 96, "Shim_B": 96,
}


def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}
# Rims are long thin strips (UV_BAND ~0.03 -> 3 px at 96 px wide). Give them a
# fixed 24 px strip height so the 3 bands, lip, bottom line and bars read clean.
RIM_STRIP_H = 24
TILE_H = {n: (RIM_STRIP_H if n.startswith("Sheet_Rim") else max(2, int(round(TILE_PX[n] * UV_BAND[n]))))
          for n in TILE_PX}


def tile_rects():
    """Rectangular face-band tiles: width TILE_PX, height TILE_H, 2 px pad, no filler.
    Returns name -> (x0,y0,x1,y1) px."""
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
