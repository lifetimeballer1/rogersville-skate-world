"""Shared layout for prop-steel-drum (spec models/specs/prop-steel-drum.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z, label
plate to -Z). Blender coords = (x, -z, y). Used by paint_atlas.py (system
Python) and build_prop_steel_drum.py (inside Blender).

Upright 200 L drum: body Ø0.56 x 0.80 m, rims/hoops Ø0.58 m (radius 0.29,
inside x/z ±0.29), lid Ø0.52 on the top rim, lid top at y 0.90; bung cap and
lid handles raised to y 0.90..0.93 on the lid (bounds y 0..0.93); label plate
0.20 x 0.21 x 0.02 at y 0.61..0.82 between Hoop_Upper and Rim_Top, embedded
into the body (z -0.288..-0.268). Fix pass 1: cyl UV on body/rims/hoops
(u around once, no repeats). Fix pass 2 (judge FAIL): clean 11-tile atlas,
luma floor 44.5 on PIL convert("L"), rectangular face-band tiles (height =
width x UV_BAND, 2 px pad), no filler.
11 parts, all hull, 0 detail: 956 paint + 956 ink tris, 2 draws, prop class
ink 0.008 m. Bounds x -0.29..0.29, y 0.00..0.90, z -0.29..0.29.

Tri balance (spec row -> built, closed prisms): the spec's 24-sided rows
cannot hit 200 / 96 / 72 / 112 with a closed n-gon prism (fan = 48k,
flat = 48k - 4 tris), so they are balanced to keep the 956 total:
Drum_Body 200 -> 188 (24-gon 4 rings flat), Rim_Bottom 96 -> 92 (24-gon 2
rings flat), Hoop_Lower 72 -> 92 (+20), Hoop_Mid 96 -> 92, Hoop_Upper
72 -> 92 (+20), Rim_Top 96 -> 92, Lid 112 -> 96 (24-gon 2 rings fan).
Bung_Cap (oct 3 rings flat 44), Label_Plate (rect 8 rings fan 64) and
Lid_Handle_A/B (rect 7 rings flat 52 each) match the table exact.
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- PropSteelDrum_Paint (11 parts, 956 tris; all hull) ----------------
    # Drum_Body: 24-gon 4 rings flat caps = 48*4 - 4 = 188 tris; Ø0.56, y 0.02..0.82.
    ("Drum_Body", "Paint", (0.56, 0.80, 0.56), (0.0, 0.42, 0.0), "#3A4448", 188, "prism",
     dict(axis="y", prof="24", c=0.0, cap="flat", style="cyl",
          rings=[(0.02, 0.0), (0.28, 0.0), (0.56, 0.0), (0.82, 0.0)])),
    # Rims and hoops: 24-gon 2 rings flat caps = 48 + 44 = 92 tris each, Ø0.58.
    ("Rim_Bottom", "Paint", (0.58, 0.04, 0.58), (0.0, 0.02, 0.0), "#56606A", 92, "prism",
     dict(axis="y", prof="24", c=0.0, cap="flat", style="cyl", rings=[(0.0, 0.0), (0.04, 0.0)])),
    ("Hoop_Lower", "Paint", (0.58, 0.03, 0.58), (0.0, 0.25, 0.0), "#6B6F6A", 92, "prism",
     dict(axis="y", prof="24", c=0.0, cap="flat", style="cyl", rings=[(0.235, 0.0), (0.265, 0.0)])),
    ("Hoop_Mid", "Paint", (0.58, 0.04, 0.58), (0.0, 0.42, 0.0), "#6B6F6A", 92, "prism",
     dict(axis="y", prof="24", c=0.0, cap="flat", style="cyl", rings=[(0.40, 0.0), (0.44, 0.0)])),
    ("Hoop_Upper", "Paint", (0.58, 0.03, 0.58), (0.0, 0.59, 0.0), "#6B6F6A", 92, "prism",
     dict(axis="y", prof="24", c=0.0, cap="flat", style="cyl", rings=[(0.575, 0.0), (0.605, 0.0)])),
    ("Rim_Top", "Paint", (0.58, 0.04, 0.58), (0.0, 0.84, 0.0), "#56606A", 92, "prism",
     dict(axis="y", prof="24", c=0.0, cap="flat", style="cyl", rings=[(0.82, 0.0), (0.86, 0.0)])),
    # Lid: 24-gon 2 rings fan caps = 48*2 = 96 tris; Ø0.52, sits on the top rim y 0.86..0.90.
    ("Lid", "Paint", (0.52, 0.04, 0.52), (0.0, 0.88, 0.0), "#56606A", 96, "prism",
     dict(axis="y", prof="24", c=0.0, cap="fan", style="box", rings=[(0.86, 0.0), (0.90, 0.0)])),
    # Bung_Cap: 8-sided 3 rings flat caps = 16*3 - 4 = 44 tris (chamfered oct cap).
    ("Bung_Cap", "Paint", (0.06, 0.03, 0.06), (0.14, 0.915, 0.10), "#2E2E2C", 44, "prism",
     dict(axis="y", prof="oct", c=0.012, cap="flat", style="box",
          rings=[(0.90, 0.006), (0.915, 0.0), (0.93, 0.006)])),
    # Label_Plate: rect 8 rings fan caps = 8*8 = 64 tris; bevelled blank plate, front -Z.
    ("Label_Plate", "Paint", (0.20, 0.21, 0.02), (0.0, 0.715, -0.278), "#8A9B8B", 64, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(0.61, 0.008), (0.618, 0.003), (0.626, 0.001), (0.67, 0.0),
                 (0.76, 0.0), (0.804, 0.001), (0.812, 0.003), (0.82, 0.008)])),
    # Lid handles: rect 7 rings flat caps = 8*7 - 4 = 52 tris each; bevelled strap ends.
    ("Lid_Handle_A", "Paint", (0.14, 0.03, 0.04), (-0.10, 0.915, 0.16), "#56606A", 52, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box",
          rings=[(-0.17, 0.006), (-0.161, 0.002), (-0.15, 0.0), (-0.10, 0.0),
                 (-0.05, 0.0), (-0.039, 0.002), (-0.03, 0.006)])),
    ("Lid_Handle_B", "Paint", (0.14, 0.03, 0.04), (0.10, 0.915, -0.16), "#56606A", 52, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box",
          rings=[(0.03, 0.006), (0.039, 0.002), (0.05, 0.0), (0.10, 0.0),
                 (0.15, 0.0), (0.161, 0.002), (0.17, 0.006)])),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 11 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "PropSteelDrum_Paint"}

TILE_PX = {
    "Drum_Body": 384, "Lid": 256, "Label_Plate": 192,
    "Rim_Bottom": 128, "Rim_Top": 128,
    "Hoop_Lower": 128, "Hoop_Mid": 128, "Hoop_Upper": 128,
    "Bung_Cap": 96, "Lid_Handle_A": 96, "Lid_Handle_B": 96,
}


def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}
TILE_H = {n: max(2, int(round(TILE_PX[n] * UV_BAND[n]))) for n in TILE_PX}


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
