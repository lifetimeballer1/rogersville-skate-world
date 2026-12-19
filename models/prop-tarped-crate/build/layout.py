"""# fixpass3-prop-tarped-crate-clean-atlas
Shared layout for prop-tarped-crate (spec models/specs/prop-tarped-crate.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z, flap side
to -Z). Blender coords = (x, -z, y). Used by paint_atlas.py (system Python)
and build_prop_tarped_crate.py (inside Blender).

1.00 x 0.80 x 0.86 m: wooden crate body 0.92 x 0.64 x 0.72 m on the ground
with 4 corner battens; opaque olive tarp (top panel, ridge fold, 4 drapes to
y 0.28, front flap and hem band) draped over it; 2 tie ropes on top of the
tarp at x ±0.18 outside the 0.24 m wide ridge fold (y 0.740..0.776).
Fix pass 3: ropes on Tarp_Top (y 0.740..0.776), flap/hem y overlap removed,
hem centred at z -0.3825 (z -0.400..-0.365), rectangular face-band tiles.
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
    # 4 corner battens: oct 3 rings fan caps = 16*3 = 48 tris each; 5 mm proud of the crate
    # faces (x ±0.465, z ±0.365), y 0.01..0.63, so they show along the full crate height.
    ("Crate_Batten_FL", "Paint", (0.07, 0.62, 0.07), (-0.43, 0.32, -0.33), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.01, 0.012), (0.32, 0.0), (0.63, 0.012)])),
    ("Crate_Batten_FR", "Paint", (0.07, 0.62, 0.07), (0.43, 0.32, -0.33), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.01, 0.012), (0.32, 0.0), (0.63, 0.012)])),
    ("Crate_Batten_RL", "Paint", (0.07, 0.62, 0.07), (-0.43, 0.32, 0.33), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.01, 0.012), (0.32, 0.0), (0.63, 0.012)])),
    ("Crate_Batten_RR", "Paint", (0.07, 0.62, 0.07), (0.43, 0.32, 0.33), "#6B4630", 48, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="fan", style="box",
          rings=[(0.01, 0.012), (0.32, 0.0), (0.63, 0.012)])),
    # Tarp_Top: sagging panel resting on the crate top (y 0.64..0.74); ends buried inside
    # the side drapes (x ±0.482), front/back inside the front/back drapes (z ±0.385).
    # rect 12 rings fan = 8*12 = 96 tris; edges thinner, middle full.
    ("Tarp_Top", "Paint", (0.964, 0.10, 0.77), (0.0, 0.69, 0.0), "#6E7048", 96, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.482, 0.010), (-0.472, 0.0), (-0.44, 0.0), (-0.34, 0.0), (-0.22, 0.0), (-0.10, 0.0),
                 (0.10, 0.0), (0.22, 0.0), (0.34, 0.0), (0.44, 0.0), (0.472, 0.0), (0.482, 0.010)],
          scale=[(0.60, 0.96), (0.70, 1.0), (0.84, 1.0), (0.94, 1.0), (1.0, 1.0), (1.0, 1.0),
                 (1.0, 1.0), (1.0, 1.0), (0.94, 1.0), (0.84, 1.0), (0.70, 1.0), (0.60, 0.96)])),
    # Tarp_Ridge: ridge fold along z resting on the top panel (y 0.74..0.86), z ±0.385;
    # rect 9 rings fan = 8*9 = 72 tris; pinched ends.
    ("Tarp_Ridge", "Paint", (0.24, 0.12, 0.77), (0.0, 0.80, 0.0), "#5A5E3C", 72, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.385, 0.006), (-0.375, 0.0), (-0.32, 0.0), (-0.22, 0.0), (0.0, 0.0),
                 (0.22, 0.0), (0.32, 0.0), (0.375, 0.0), (0.385, 0.006)],
          scale=[(0.58, 0.55), (0.74, 0.72), (0.90, 0.90), (1.0, 1.0), (1.0, 1.0),
                 (1.0, 1.0), (0.90, 0.90), (0.74, 0.72), (0.58, 0.55)])),
    # Tarp_Front/Back: drapes y 0.28..0.68 resting on the batten faces (inner z ±0.365,
    # outer ±0.395), tops meet the top panel underside at y 0.68; rect 10 rings fan = 80 tris each.
    ("Tarp_Front", "Paint", (1.00, 0.40, 0.030), (0.0, 0.48, -0.380), "#6E7048", 80, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.50, 0.0), (-0.48, 0.0), (-0.38, 0.0), (-0.25, 0.0), (-0.10, 0.0),
                 (0.10, 0.0), (0.25, 0.0), (0.38, 0.0), (0.48, 0.0), (0.50, 0.0)],
          scale=[(0.84, 0.82), (0.93, 0.90), (1.0, 1.0), (0.94, 0.68), (1.0, 1.0),
                 (0.93, 0.66), (1.0, 1.0), (0.94, 0.86), (0.90, 0.86), (0.82, 0.80)])),
    ("Tarp_Back", "Paint", (1.00, 0.40, 0.030), (0.0, 0.48, 0.380), "#6E7048", 80, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.50, 0.0), (-0.48, 0.0), (-0.38, 0.0), (-0.25, 0.0), (-0.10, 0.0),
                 (0.10, 0.0), (0.25, 0.0), (0.38, 0.0), (0.48, 0.0), (0.50, 0.0)],
          scale=[(0.84, 0.82), (0.93, 0.90), (1.0, 1.0), (0.94, 0.68), (1.0, 1.0),
                 (0.93, 0.66), (1.0, 1.0), (0.94, 0.86), (0.90, 0.86), (0.82, 0.80)])),
    # Tarp_Side_L/R: drapes along z, y 0.28..0.68, on the batten faces (inner x ±0.465,
    # outer ±0.50), tops meet the top panel underside at y 0.68; rect 10 rings fan = 80 tris each.
    ("Tarp_Side_L", "Paint", (0.035, 0.40, 0.80), (-0.4825, 0.48, 0.0), "#5A5E3C", 80, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.40, 0.0), (-0.39, 0.0), (-0.30, 0.0), (-0.18, 0.0), (-0.05, 0.0),
                 (0.05, 0.0), (0.18, 0.0), (0.30, 0.0), (0.39, 0.0), (0.40, 0.0)],
          scale=[(0.82, 0.84), (0.90, 0.93), (1.0, 1.0), (0.68, 0.94), (1.0, 1.0),
                 (1.0, 1.0), (0.68, 0.93), (1.0, 1.0), (0.90, 0.92), (0.82, 0.84)])),
    ("Tarp_Side_R", "Paint", (0.035, 0.40, 0.80), (0.4825, 0.48, 0.0), "#5A5E3C", 80, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.40, 0.0), (-0.39, 0.0), (-0.30, 0.0), (-0.18, 0.0), (-0.05, 0.0),
                 (0.05, 0.0), (0.18, 0.0), (0.30, 0.0), (0.39, 0.0), (0.40, 0.0)],
          scale=[(0.82, 0.84), (0.90, 0.93), (1.0, 1.0), (0.68, 0.94), (1.0, 1.0),
                 (1.0, 1.0), (0.68, 0.93), (1.0, 1.0), (0.90, 0.92), (0.82, 0.84)])),
    # Tarp_Flap_F: centred hanging flap x ±0.25, y 0.07..0.27, 5 mm proud of the front
    # drape (z -0.398..-0.368), hangs below the hem band and touches it at y 0.27 (no y overlap); rect 7 rings fan = 56 tris.
    ("Tarp_Flap_F", "Paint", (0.50, 0.20, 0.030), (0.0, 0.17, -0.383), "#6E7048", 56, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.25, 0.0), (-0.245, 0.0), (-0.18, 0.0), (0.0, 0.0), (0.14, 0.0), (0.235, 0.0), (0.25, 0.0)],
          scale=[(0.80, 0.82), (0.94, 0.92), (1.0, 1.0), (0.94, 0.74), (1.0, 1.0), (0.94, 0.92), (0.80, 0.82)])),
    # Tarp_Hem_F: full-width hem band x ±0.50, y 0.27..0.33, centred at z -0.3825
    # (z -0.400..-0.365, 5 mm proud of the front drape, flush at the drape back); rect 7 rings fan = 56 tris.
    ("Tarp_Hem_F", "Paint", (1.00, 0.06, 0.035), (0.0, 0.30, -0.3825), "#5A5E3C", 56, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.50, 0.0), (-0.49, 0.0), (-0.36, 0.0), (0.0, 0.0), (0.36, 0.0), (0.49, 0.0), (0.50, 0.0)],
          scale=[(0.75, 0.80), (0.90, 0.92), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0), (0.90, 0.92), (0.75, 0.80)])),
    # Tie ropes: 8-sided 4 rings flat caps = 16*4 - 4 = 60 tris each; sit on the tarp top
    # at x ±0.18, y 0.740..0.776, z ±0.375 (ends inside the top panel, not flush).
    ("Rope_Cross_A", "Paint", (0.036, 0.036, 0.75), (-0.18, 0.758, 0.0), "#B59E78", 60, "prism",
     dict(axis="z", prof="oct", c=0.008, cap="flat", style="box",
          rings=[(-0.375, 0.006), (-0.355, 0.0), (0.355, 0.0), (0.375, 0.006)])),
    ("Rope_Cross_B", "Paint", (0.036, 0.036, 0.75), (0.18, 0.758, 0.0), "#B59E78", 60, "prism",
     dict(axis="z", prof="oct", c=0.008, cap="flat", style="box",
          rings=[(-0.375, 0.006), (-0.355, 0.0), (0.355, 0.0), (0.375, 0.006)])),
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


def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}
TILE_H = {n: max(2, int(round(TILE_PX[n] * UV_BAND[n]))) for n in TILE_PX}


def tile_rects():
    """Rectangular face-band tiles: width TILE_PX, height round(width * UV_BAND), 2 px pad. Returns name -> (x0,y0,x1,y1) px."""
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
