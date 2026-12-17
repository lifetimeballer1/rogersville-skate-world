"""Shared layout for prop-tarped-crate (spec models/specs/prop-tarped-crate.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z, flap side
to -Z). Blender coords = (x, -z, y). Used by paint_atlas.py (system Python)
and build_prop_tarped_crate.py (inside Blender).

1.00 x 0.80 x 0.86 m: wooden crate body 0.92 x 0.64 x 0.72 m on the ground
with 4 corner battens; opaque olive tarp (top panel, ridge fold, 4 drapes to
y 0.28, front flap and hem band) draped over it; 2 tie ropes on top of the
tarp at x ±0.18 outside the 0.24 m wide ridge fold (y 0.772..0.808).
15 parts, all hull, 0 detail: 988 paint + 988 ink tris, 2 draws, prop class
ink 0.008 m. Bounds x -0.50..0.50, y 0.00..0.86, z -0.40..0.40.

Tri balance (spec row -> built, closed prisms): the 8-sided ropes cannot hit
56 tris with a closed oct prism (fan = 16k, flat = 16k - 4), so they are
oct 4 rings flat = 60 tris each (+4) and Crate_Body is a rect 10 rings flat
prism = 76 tris (spec 84, -8) to keep the 988 total exact. Every other part
matches the table: battens 48 (oct 3 rings fan), Tarp_Top 96 (rect 12 rings
fan), Tarp_Ridge 72 (rect 9 rings fan), Front/Back/Sides 80 (rect 10 rings
fan), Flap/Hem 56 (rect 7 rings fan).
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- PropTarpedCrate_Paint (15 parts, 988 tris; all hull) ----------------
    # Crate_Body: rect 10 rings flat caps = 8*10 - 4 = 76 tris; chamfered top/bottom edges.
    ("Crate_Body", "Paint", (0.92, 0.64, 0.72), (0.0, 0.32, 0.0), "#8C7A64", 76, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box",
          rings=[(0.0, 0.030), (0.025, 0.012), (0.05, 0.0), (0.14, 0.0), (0.26, 0.0),
                 (0.32, 0.0), (0.50, 0.0), (0.59, 0.0), (0.615, 0.012), (0.64, 0.030)])),
    # 4 corner battens: oct 3 rings fan caps = 16*3 = 48 tris each.
    ("Crate_Batten_FL", "Paint", (0.07, 0.64, 0.07), (-0.425, 0.32, -0.325), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.0, 0.012), (0.32, 0.0), (0.64, 0.012)])),
    ("Crate_Batten_FR", "Paint", (0.07, 0.64, 0.07), (0.425, 0.32, -0.325), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.0, 0.012), (0.32, 0.0), (0.64, 0.012)])),
    ("Crate_Batten_RL", "Paint", (0.07, 0.64, 0.07), (-0.425, 0.32, 0.325), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.0, 0.012), (0.32, 0.0), (0.64, 0.012)])),
    ("Crate_Batten_RR", "Paint", (0.07, 0.64, 0.07), (0.425, 0.32, 0.325), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.0, 0.012), (0.32, 0.0), (0.64, 0.012)])),
    # Tarp_Top: sagging panel, rect 12 rings fan = 8*12 = 96 tris; edges thinner, middle full.
    ("Tarp_Top", "Paint", (1.00, 0.10, 0.80), (0.0, 0.73, 0.0), "#6E7048", 96, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.50, 0.010), (-0.49, 0.0), (-0.44, 0.0), (-0.34, 0.0), (-0.22, 0.0), (-0.10, 0.0),
                 (0.10, 0.0), (0.22, 0.0), (0.34, 0.0), (0.44, 0.0), (0.49, 0.0), (0.50, 0.010)],
          scale=[(0.60, 0.96), (0.70, 1.0), (0.84, 1.0), (0.94, 1.0), (1.0, 1.0), (1.0, 1.0),
                 (1.0, 1.0), (1.0, 1.0), (0.94, 1.0), (0.84, 1.0), (0.70, 1.0), (0.60, 0.96)])),
    # Tarp_Ridge: ridge fold along z, rect 9 rings fan = 8*9 = 72 tris; pinched ends.
    ("Tarp_Ridge", "Paint", (0.24, 0.10, 0.80), (0.0, 0.81, 0.0), "#5A5E3C", 72, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.40, 0.006), (-0.39, 0.0), (-0.34, 0.0), (-0.24, 0.0), (0.0, 0.0),
                 (0.24, 0.0), (0.34, 0.0), (0.39, 0.0), (0.40, 0.006)],
          scale=[(0.58, 0.55), (0.74, 0.72), (0.90, 0.90), (1.0, 1.0), (1.0, 1.0),
                 (1.0, 1.0), (0.90, 0.90), (0.74, 0.72), (0.58, 0.55)])),
    # Tarp_Front/Back: drapes to y 0.28, rect 10 rings fan = 80 tris each; hanging folds in z thickness.
    ("Tarp_Front", "Paint", (1.00, 0.44, 0.036), (0.0, 0.50, -0.382), "#6E7048", 80, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.50, 0.0), (-0.48, 0.0), (-0.38, 0.0), (-0.25, 0.0), (-0.10, 0.0),
                 (0.10, 0.0), (0.25, 0.0), (0.38, 0.0), (0.48, 0.0), (0.50, 0.0)],
          scale=[(0.84, 0.82), (0.93, 0.90), (1.0, 1.0), (0.94, 0.68), (1.0, 1.0),
                 (0.93, 0.66), (1.0, 1.0), (0.94, 0.86), (0.90, 0.86), (0.82, 0.80)])),
    ("Tarp_Back", "Paint", (1.00, 0.44, 0.036), (0.0, 0.50, 0.382), "#6E7048", 80, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.50, 0.0), (-0.48, 0.0), (-0.38, 0.0), (-0.25, 0.0), (-0.10, 0.0),
                 (0.10, 0.0), (0.25, 0.0), (0.38, 0.0), (0.48, 0.0), (0.50, 0.0)],
          scale=[(0.84, 0.82), (0.93, 0.90), (1.0, 1.0), (0.94, 0.68), (1.0, 1.0),
                 (0.93, 0.66), (1.0, 1.0), (0.94, 0.86), (0.90, 0.86), (0.82, 0.80)])),
    # Tarp_Side_L/R: drapes along z, rect 10 rings fan = 80 tris each; folds in x thickness.
    ("Tarp_Side_L", "Paint", (0.036, 0.44, 0.80), (-0.482, 0.50, 0.0), "#5A5E3C", 80, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.40, 0.0), (-0.39, 0.0), (-0.30, 0.0), (-0.18, 0.0), (-0.05, 0.0),
                 (0.05, 0.0), (0.18, 0.0), (0.30, 0.0), (0.39, 0.0), (0.40, 0.0)],
          scale=[(0.82, 0.84), (0.90, 0.93), (1.0, 1.0), (0.68, 0.94), (1.0, 1.0),
                 (1.0, 1.0), (0.68, 0.93), (1.0, 1.0), (0.90, 0.92), (0.82, 0.84)])),
    ("Tarp_Side_R", "Paint", (0.036, 0.44, 0.80), (0.482, 0.50, 0.0), "#5A5E3C", 80, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.40, 0.0), (-0.39, 0.0), (-0.30, 0.0), (-0.18, 0.0), (-0.05, 0.0),
                 (0.05, 0.0), (0.18, 0.0), (0.30, 0.0), (0.39, 0.0), (0.40, 0.0)],
          scale=[(0.82, 0.84), (0.90, 0.93), (1.0, 1.0), (0.68, 0.94), (1.0, 1.0),
                 (1.0, 1.0), (0.68, 0.93), (1.0, 1.0), (0.90, 0.92), (0.82, 0.84)])),
    # Tarp_Flap_F: hanging flap at x -0.05..0.45, rect 7 rings fan = 56 tris.
    ("Tarp_Flap_F", "Paint", (0.50, 0.20, 0.036), (0.20, 0.25, -0.382), "#6E7048", 56, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.05, 0.0), (-0.045, 0.0), (0.02, 0.0), (0.20, 0.0), (0.34, 0.0), (0.435, 0.0), (0.45, 0.0)],
          scale=[(0.80, 0.82), (0.94, 0.92), (1.0, 1.0), (0.96, 0.72), (1.0, 1.0), (0.94, 0.92), (0.80, 0.82)])),
    # Tarp_Hem_F: hem band 0.80 wide at y 0.27..0.33, rect 7 rings fan = 56 tris.
    ("Tarp_Hem_F", "Paint", (0.80, 0.06, 0.036), (0.0, 0.30, -0.382), "#5A5E3C", 56, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.40, 0.0), (-0.39, 0.0), (-0.28, 0.0), (0.0, 0.0), (0.28, 0.0), (0.39, 0.0), (0.40, 0.0)],
          scale=[(0.75, 0.80), (0.90, 0.92), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0), (0.90, 0.92), (0.75, 0.80)])),
    # Tie ropes: 8-sided 4 rings flat caps = 16*4 - 4 = 60 tris each; lie on the tarp top
    # at x ±0.18, y 0.772..0.808 (outside the 0.24 m wide ridge fold), z -0.40..0.40.
    ("Rope_Cross_A", "Paint", (0.036, 0.036, 0.80), (-0.18, 0.79, 0.0), "#B59E78", 60, "prism",
     dict(axis="z", prof="oct", c=0.008, cap="flat", style="box",
          rings=[(-0.40, 0.006), (-0.38, 0.0), (0.38, 0.0), (0.40, 0.006)])),
    ("Rope_Cross_B", "Paint", (0.036, 0.036, 0.80), (0.18, 0.79, 0.0), "#B59E78", 60, "prism",
     dict(axis="z", prof="oct", c=0.008, cap="flat", style="box",
          rings=[(-0.40, 0.006), (-0.38, 0.0), (0.38, 0.0), (0.40, 0.006)])),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 15 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "PropTarpedCrate_Paint"}

TILE_PX = {
    "Crate_Body": 256, "Tarp_Top": 256, "Tarp_Front": 256,
    "Tarp_Back": 192, "Tarp_Ridge": 192,
    "Tarp_Side_L": 224, "Tarp_Side_R": 224,
    "Tarp_Flap_F": 160, "Tarp_Hem_F": 160,
    "Crate_Batten_FL": 96, "Crate_Batten_FR": 96, "Crate_Batten_RL": 96, "Crate_Batten_RR": 96,
    "Rope_Cross_A": 128, "Rope_Cross_B": 128,
}


def tile_rects():
    """Shelf-pack the 15 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
