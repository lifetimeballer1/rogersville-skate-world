"""# fixpass2-prop-floodlight-yoke-neck
Shared layout for prop-floodlight (spec models/specs/prop-floodlight.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_prop_floodlight.py (inside Blender).

21 parts, all hull (0 detail): 956 paint + 956 ink tris, prop class ink 0.008 m.
Mast_Lower = oct 5 rings fan (80, spec 88) and Mast_Upper = oct 5 rings fan
(80, spec 72) keep the 160-tri pair total; every other part hits its table count.
Fix pass 1: UV v2 fit/cyl mapping, luma floor 40, contact fixes (cases on yoke
bar z -0.025, lenses on case front z -0.165, mast top inside collar y 2.045,
gussets sunk to y 0.05, yoke neck 0.044 inside mast, cable on mast back face
(0, 1.00, 0.052), conduit box z -0.02).
"""
ATLAS = 1024
INK_T = 0.008
CLASS = "prop"


def mk_rings(c, half, ins, k):
    """k rings along an axis: chamfered end rings (inset) + full rings."""
    if k == 2:
        return [(c - half, 0.0), (c + half, 0.0)]
    if k == 3:
        return [(c - half, ins), (c, 0.0), (c + half, ins)]
    if k == 4:
        return [(c - half, ins), (c - half + ins, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    if k == 5:
        return [(c - half, ins), (c - half + ins, 0.0), (c, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    if k == 6:
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.33, 0.0),
                (c + half * 0.33, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    if k == 7:
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.5, 0.0), (c, 0.0),
                (c + half * 0.5, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    raise ValueError(k)


# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
# kinds: prism (axis x/y/z, prof rect/oct/hex/dodec, rings [(t_abs, inset)],
#        optional scale [(fx,fy)] per ring, cap fan/flat, style cyl/box).
PARTS = [
    # ---------------- PropFloodlight_Paint (21 parts, 956 tris; all hull) ----------------
    # Base_Plate: rect 8 rings flat caps = 8*8 - 4 = 60 tris, chamfered top and bottom edges.
    ("Base_Plate", "Paint", (0.60, 0.06, 0.60), (0.0, 0.03, 0.0), "#3A4448", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box",
          rings=[(0.00, 0.018), (0.010, 0.006), (0.018, 0.0), (0.024, 0.0),
                 (0.036, 0.0), (0.042, 0.0), (0.050, 0.006), (0.060, 0.018)])),
    # Base bolts: rect 3 rings flat caps = 8*3 - 4 = 20 tris each (chamfered anchor bolt head).
    ("Base_Bolt_FL", "Paint", (0.04, 0.04, 0.04), (-0.22, 0.08, -0.22), "#56606A", 20, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=mk_rings(0.08, 0.02, 0.010, 3))),
    ("Base_Bolt_FR", "Paint", (0.04, 0.04, 0.04), (0.22, 0.08, -0.22), "#56606A", 20, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=mk_rings(0.08, 0.02, 0.010, 3))),
    ("Base_Bolt_RL", "Paint", (0.04, 0.04, 0.04), (-0.22, 0.08, 0.22), "#56606A", 20, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=mk_rings(0.08, 0.02, 0.010, 3))),
    ("Base_Bolt_RR", "Paint", (0.04, 0.04, 0.04), (0.22, 0.08, 0.22), "#56606A", 20, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=mk_rings(0.08, 0.02, 0.010, 3))),
    # Gussets: rect 6 rings flat caps = 8*6 - 4 = 44 tris each; scale tapers the fin up the mast.
    ("Gusset_L", "Paint", (0.06, 0.24, 0.30), (-0.05, 0.18, 0.0), "#3A4448", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box",
          rings=[(0.06, 0.004), (0.09, 0.0), (0.14, 0.0), (0.20, 0.0), (0.25, 0.0), (0.30, 0.006)],
          scale=[(0.70, 0.42), (1.0, 0.72), (0.96, 0.92), (0.90, 1.0), (0.84, 0.86), (0.70, 0.58)])),
    ("Gusset_R", "Paint", (0.06, 0.24, 0.30), (0.05, 0.18, 0.0), "#3A4448", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box",
          rings=[(0.06, 0.004), (0.09, 0.0), (0.14, 0.0), (0.20, 0.0), (0.25, 0.0), (0.30, 0.006)],
          scale=[(0.70, 0.42), (1.0, 0.72), (0.96, 0.92), (0.90, 1.0), (0.84, 0.86), (0.70, 0.58)])),
    # Masts: oct 5 rings fan caps = 16*5 = 80 tris each (spec 88 / 72, pair total 160 kept).
    ("Mast_Lower", "Paint", (0.08, 1.985, 0.08), (0.0, 1.0525, 0.0), "#56606A", 80, "prism",
     dict(axis="y", prof="oct", c=0.008, cap="fan", style="cyl",
          rings=[(0.06, 0.008), (0.085, 0.0), (1.06, 0.0), (2.035, 0.0), (2.045, 0.008)])),
    ("Mast_Upper", "Paint", (0.06, 1.94, 0.06), (0.0, 2.97, 0.0), "#6B6F6A", 80, "prism",
     dict(axis="y", prof="oct", c=0.006, cap="fan", style="cyl",
          rings=[(2.00, 0.007), (2.025, 0.0), (2.97, 0.0), (3.915, 0.0), (3.94, 0.007)])),
    # Mast_Collar: oct 3 rings fan caps = 48 tris.
    ("Mast_Collar", "Paint", (0.10, 0.12, 0.10), (0.0, 2.00, 0.0), "#3A4448", 48, "prism",
     dict(axis="y", prof="oct", c=0.010, cap="fan", style="cyl", rings=mk_rings(2.0, 0.06, 0.008, 3))),
    # Mast_Cap: rect 6 rings flat caps = 8*6 - 4 = 44 tris, bevelled top below y 4.00.
    ("Mast_Cap", "Paint", (0.10, 0.06, 0.10), (0.0, 3.97, 0.0), "#3A4448", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box",
          rings=[(3.94, 0.008), (3.950, 0.0), (3.965, 0.0), (3.980, 0.0), (3.992, 0.006), (4.00, 0.016)])),
    # Yoke_Bar: horizontal rect 6 rings fan caps along X = 8*6 = 48 tris.
    ("Yoke_Bar", "Paint", (0.50, 0.05, 0.05), (0.0, 3.88, 0.0), "#3A4448", 48, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.25, 0.005), (-0.24, 0.0), (-0.10, 0.0), (0.10, 0.0), (0.24, 0.0), (0.25, 0.005)])),
    # Yoke_Neck: rect 4 rings fan caps = 8*4 = 32 tris.
    ("Yoke_Neck", "Paint", (0.044, 0.10, 0.044), (0.0, 3.82, -0.04), "#3A4448", 32, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(3.77, 0.004), (3.785, 0.0), (3.85, 0.0), (3.87, 0.004)])),
    # Lamp cases: rect 7 rings fan caps along Z = 8*7 = 56 tris each; bevelled can, rust paint.
    ("Lamp_Case_L", "Paint", (0.22, 0.12, 0.14), (-0.14, 3.86, -0.095), "#8C7A64", 56, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.165, 0.010), (-0.153, 0.0), (-0.115, 0.0), (-0.095, 0.0),
                 (-0.075, 0.0), (-0.037, 0.0), (-0.025, 0.010)])),
    ("Lamp_Case_R", "Paint", (0.22, 0.12, 0.14), (0.14, 3.86, -0.095), "#8C7A64", 56, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.165, 0.010), (-0.153, 0.0), (-0.115, 0.0), (-0.095, 0.0),
                 (-0.075, 0.0), (-0.037, 0.0), (-0.025, 0.010)])),
    # Lamp lenses: rect 5 rings fan caps along Z = 8*5 = 40 tris each; painted warm, not emissive.
    ("Lamp_Lens_L", "Paint", (0.19, 0.09, 0.03), (-0.14, 3.86, -0.18), "#F5D9A0", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.195, 0.0), (-0.188, 0.0), (-0.180, 0.0), (-0.172, 0.0), (-0.165, 0.0)],
          scale=[(0.88, 0.82), (0.97, 0.95), (1.0, 1.0), (0.98, 0.97), (0.94, 0.90)])),
    ("Lamp_Lens_R", "Paint", (0.19, 0.09, 0.03), (0.14, 3.86, -0.18), "#F5D9A0", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.195, 0.0), (-0.188, 0.0), (-0.180, 0.0), (-0.172, 0.0), (-0.165, 0.0)],
          scale=[(0.88, 0.82), (0.97, 0.95), (1.0, 1.0), (0.98, 0.97), (0.94, 0.90)])),
    # Lamp visors: rect 6 rings fan caps along Z = 8*6 = 48 tris each; top at y 3.96.
    ("Lamp_Visor_L", "Paint", (0.24, 0.04, 0.12), (-0.14, 3.94, -0.20), "#3A4448", 48, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.26, 0.006), (-0.248, 0.0), (-0.22, 0.0), (-0.18, 0.0), (-0.152, 0.0), (-0.14, 0.006)])),
    ("Lamp_Visor_R", "Paint", (0.24, 0.04, 0.12), (0.14, 3.94, -0.20), "#3A4448", 48, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box",
          rings=[(-0.26, 0.006), (-0.248, 0.0), (-0.22, 0.0), (-0.18, 0.0), (-0.152, 0.0), (-0.14, 0.006)])),
    # Cable: 6-sided hex 4 rings fan caps along Y = 12*4 = 48 tris, vertical y 0.05..1.95.
    ("Cable", "Paint", (0.024, 1.90, 0.024), (0.0, 1.00, 0.052), "#2E2E2C", 48, "prism",
     dict(axis="y", prof="hex", c=0.0, cap="fan", style="cyl",
          rings=[(0.05, 0.002), (0.06, 0.0), (1.94, 0.0), (1.95, 0.002)])),
    # Conduit_Box: rect 8 rings flat caps = 8*8 - 4 = 60 tris.
    ("Conduit_Box", "Paint", (0.14, 0.22, 0.08), (0.10, 0.60, -0.02), "#56606A", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box",
          rings=[(0.49, 0.008), (0.500, 0.002), (0.512, 0.0), (0.55, 0.0),
                 (0.65, 0.0), (0.688, 0.0), (0.700, 0.002), (0.71, 0.008)])),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 21 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "PropFloodlight_Paint"}

TILE_PX = {
    "Base_Plate": 256, "Mast_Lower": 256, "Mast_Upper": 256,
    "Lamp_Case_L": 192, "Lamp_Case_R": 192,
    "Conduit_Box": 128, "Lamp_Lens_L": 128, "Lamp_Lens_R": 128,
    "Lamp_Visor_L": 128, "Lamp_Visor_R": 128, "Yoke_Bar": 128, "Cable": 128,
    "Gusset_L": 96, "Gusset_R": 96, "Mast_Collar": 96, "Mast_Cap": 96,
    "Yoke_Neck": 64, "Base_Bolt_FL": 64, "Base_Bolt_FR": 64,
    "Base_Bolt_RL": 64, "Base_Bolt_RR": 64,
}


def tile_rects():
    """Shelf-pack the 21 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
