"""Shared layout for the pickup rebuild (spec models/specs/pickup.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_pickup.py (inside Blender).
"""
ATLAS = 1024
INK_T = 0.014
CLASS = "vehicle"

# Node origins in spec coords (animated wheel nodes).
ORIGINS = {
    "wheel_FL": (-0.83, 0.40, -1.78),
    "wheel_FR": (0.83, 0.40, -1.78),
    "wheel_RL": (-0.83, 0.40, 1.82),
    "wheel_RR": (0.83, 0.40, 1.82),
}

# Palette (spec hexes).
PAL = {
    "cream": "#E8DCC4", "wood": "#8C7A64", "metal": "#6B6F6A", "dark": "#3B3F3D",
    "dark2": "#2E2E2C", "light": "#D6C3A3", "glass": "#B9C2B8", "tail": "#8A3A32",
    "tyre": "#2E2E2E", "hub": "#B9C2B8",
}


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
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.35, 0.0),
                (c + half * 0.35, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    if k == 7:
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.5, 0.0), (c, 0.0),
                (c + half * 0.5, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    raise ValueError(k)


# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
# kinds: prism, arch, tyre, hubcap
PARTS = [
    # ---------------- Pickup_Paint (39 parts, 1940 tris) ----------------
    ("Lower_Body", "Paint", (1.5, 0.44, 5.4), (0.0, 0.66, 0.0), "#E8DCC4", 96, "prism",
     dict(axis="z", prof="oct", c=0.05, rings=mk_rings(0.0, 2.7, 0.05, 6), cap="fan", style="body")),
    ("Bed_Floor", "Paint", (1.44, 0.1, 2.84), (0.0, 0.88, 1.28), "#8C7A64", 60, "prism",
     dict(axis="z", prof="oct", c=0.018, rings=mk_rings(1.28, 1.42, 0.02, 4), cap="flat", style="bed_floor")),
    ("Bed_Side_L", "Paint", (0.08, 0.46, 2.84), (-0.68, 1.14, 1.28), "#E8DCC4", 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.28, 1.42, 0.02, 7), cap="fan", style="bed_side")),
    ("Bed_Side_R", "Paint", (0.08, 0.46, 2.84), (0.68, 1.14, 1.28), "#E8DCC4", 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.28, 1.42, 0.02, 7), cap="fan", style="bed_side")),
    ("Bed_Rail_L", "Paint", (0.12, 0.1, 2.84), (-0.68, 1.42, 1.28), "#8C7A64", 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(1.28, 1.42, 0.02, 3), cap="fan", style="bed_rail")),
    ("Bed_Rail_R", "Paint", (0.12, 0.1, 2.84), (0.68, 1.42, 1.28), "#8C7A64", 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(1.28, 1.42, 0.02, 3), cap="fan", style="bed_rail")),
    ("Tailgate", "Paint", (1.36, 0.44, 0.08), (0.0, 1.14, 2.7), "#E8DCC4", 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.7, 0.04, 0.02, 7), cap="fan", style="tailgate")),
    ("Tailgate_Latch", "Paint", (0.16, 0.06, 0.06), (0.0, 1.28, 2.75), "#6B6F6A", 24, "prism",
     dict(axis="z", prof="hex", c=0.0, rings=mk_rings(2.75, 0.03, 0.0, 2), cap="fan", style="latch")),
    ("Front_Clip", "Paint", (1.5, 0.36, 1.1), (0.0, 0.7, -2.15), "#E8DCC4", 72, "prism",
     dict(axis="z", prof="rrect12", c=0.04, rings=mk_rings(-2.15, 0.55, 0.04, 3), cap="fan", style="front_clip")),
    ("Hood", "Paint", (1.44, 0.08, 1.1), (0.0, 0.92, -2.15), "#E8DCC4", 60, "prism",
     dict(axis="z", prof="oct", c=0.015, rings=mk_rings(-2.15, 0.55, 0.02, 4), cap="flat", style="hood")),
    ("Front_Fascia", "Paint", (1.62, 0.44, 0.12), (0.0, 0.7, -2.72), "#E8DCC4", 56, "prism",
     dict(axis="z", prof="hex_top", c=0.05, rings=mk_rings(-2.72, 0.06, 0.02, 5), cap="flat", style="fascia")),
    ("Grille", "Paint", (0.94, 0.24, 0.04), (0.0, 0.74, -2.78), "#3B3F3D", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.78, 0.02, 0.012, 5), cap="fan", style="grille")),
    ("Bumper_F", "Paint", (1.94, 0.18, 0.16), (0.0, 0.46, -2.87), "#6B6F6A", 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.97, 0.03, 4), cap="fan", style="bumper")),
    ("Bumper_R", "Paint", (1.94, 0.18, 0.16), (0.0, 0.5, 2.87), "#6B6F6A", 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.97, 0.03, 4), cap="fan", style="bumper")),
    ("Rear_Valance", "Paint", (1.44, 0.24, 0.14), (0.0, 0.62, 2.78), "#8C7A64", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.78, 0.07, 0.02, 5), cap="fan", style="valance")),
    ("Headlight_L", "Paint", (0.3, 0.18, 0.04), (-0.6, 0.86, -2.78), "#D6C3A3", 32, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(-2.78, 0.02, 0.0, 2), cap="fan", style="headlight")),
    ("Headlight_R", "Paint", (0.3, 0.18, 0.04), (0.6, 0.86, -2.78), "#D6C3A3", 32, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(-2.78, 0.02, 0.0, 2), cap="fan", style="headlight")),
    ("Cab_Roof", "Paint", (1.66, 0.1, 1.44), (0.0, 1.85, -1.08), "#E8DCC4", 72, "prism",
     dict(axis="z", prof="rrect12", c=0.03, rings=mk_rings(-1.08, 0.72, 0.03, 3), cap="fan", style="roof")),
    ("Cab_Back", "Paint", (1.66, 0.92, 0.08), (0.0, 1.34, -0.4), "#E8DCC4", 60, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(-0.4, 0.04, 0.02, 4), cap="flat", style="cab_back")),
    ("Cab_Side_L", "Paint", (0.08, 0.92, 1.44), (-0.79, 1.34, -1.08), "#E8DCC4", 64, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(-1.08, 0.72, 0.02, 4), cap="fan", style="cab_side")),
    ("Cab_Side_R", "Paint", (0.08, 0.92, 1.44), (0.79, 1.34, -1.08), "#E8DCC4", 64, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(-1.08, 0.72, 0.02, 4), cap="fan", style="cab_side")),
    ("Pillar_A_L", "Paint", (0.08, 0.92, 0.1), (-0.79, 1.34, -1.74), "#E8DCC4", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(1.34, 0.46, 0.012, 5), cap="fan", style="pillar")),
    ("Pillar_A_R", "Paint", (0.08, 0.92, 0.1), (0.79, 1.34, -1.74), "#E8DCC4", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(1.34, 0.46, 0.012, 5), cap="fan", style="pillar")),
    ("Mirror_L", "Paint", (0.1, 0.1, 0.06), (-0.96, 1.48, -1.62), "#2E2E2C", 36, "prism",
     dict(axis="z", prof="hex", c=0.0, rings=mk_rings(-1.62, 0.03, 0.012, 3), cap="fan", style="mirror")),
    ("Mirror_R", "Paint", (0.1, 0.1, 0.06), (0.96, 1.48, -1.62), "#2E2E2C", 36, "prism",
     dict(axis="z", prof="hex", c=0.0, rings=mk_rings(-1.62, 0.03, 0.012, 3), cap="fan", style="mirror")),
    ("Mirror_Arm_L", "Paint", (0.16, 0.04, 0.04), (-0.86, 1.48, -1.62), "#2E2E2C", 32, "prism",
     dict(axis="x", prof="oct", c=0.008, rings=mk_rings(-0.86, 0.08, 0.0, 2), cap="fan", style="mirror")),
    ("Mirror_Arm_R", "Paint", (0.16, 0.04, 0.04), (0.86, 1.48, -1.62), "#2E2E2C", 32, "prism",
     dict(axis="x", prof="oct", c=0.008, rings=mk_rings(0.86, 0.08, 0.0, 2), cap="fan", style="mirror")),
    ("Fender_FL", "Paint", (0.32, 0.12, 0.86), (-0.85, 0.86, -1.78), "#E8DCC4", 56, "arch",
     dict(y0=0.80, z0=-1.78, a_o=0.43, b_o=0.12, a_i=0.40, b_i=0.09, n_arc=7, x0=-1.01, x1=-0.69, style="fender")),
    ("Fender_FR", "Paint", (0.32, 0.12, 0.86), (0.85, 0.86, -1.78), "#E8DCC4", 56, "arch",
     dict(y0=0.80, z0=-1.78, a_o=0.43, b_o=0.12, a_i=0.40, b_i=0.09, n_arc=7, x0=0.69, x1=1.01, style="fender")),
    ("Fender_RL", "Paint", (0.32, 0.12, 0.86), (-0.85, 0.86, 1.82), "#E8DCC4", 56, "arch",
     dict(y0=0.80, z0=1.82, a_o=0.43, b_o=0.12, a_i=0.40, b_i=0.09, n_arc=7, x0=-1.01, x1=-0.69, style="fender")),
    ("Fender_RR", "Paint", (0.32, 0.12, 0.86), (0.85, 0.86, 1.82), "#E8DCC4", 56, "arch",
     dict(y0=0.80, z0=1.82, a_o=0.43, b_o=0.12, a_i=0.40, b_i=0.09, n_arc=7, x0=0.69, x1=1.01, style="fender")),
    ("Arch_Lip_FL", "Paint", (0.1, 0.04, 0.84), (-0.96, 0.8, -1.78), "#8C7A64", 40, "arch",
     dict(y0=0.78, z0=-1.78, a_o=0.42, b_o=0.04, a_i=0.40, b_i=0.02, n_arc=5, x0=-1.01, x1=-0.91, style="arch_lip")),
    ("Arch_Lip_FR", "Paint", (0.1, 0.04, 0.84), (0.96, 0.8, -1.78), "#8C7A64", 40, "arch",
     dict(y0=0.78, z0=-1.78, a_o=0.42, b_o=0.04, a_i=0.40, b_i=0.02, n_arc=5, x0=0.91, x1=1.01, style="arch_lip")),
    ("Arch_Lip_RL", "Paint", (0.1, 0.04, 0.84), (-0.96, 0.8, 1.82), "#8C7A64", 40, "arch",
     dict(y0=0.78, z0=1.82, a_o=0.42, b_o=0.04, a_i=0.40, b_i=0.02, n_arc=5, x0=-1.01, x1=-0.91, style="arch_lip")),
    ("Arch_Lip_RR", "Paint", (0.1, 0.04, 0.84), (0.96, 0.8, 1.82), "#8C7A64", 40, "arch",
     dict(y0=0.78, z0=1.82, a_o=0.42, b_o=0.04, a_i=0.40, b_i=0.02, n_arc=5, x0=0.91, x1=1.01, style="arch_lip")),
    ("Axle_Mount_FL", "Paint", (0.1, 0.14, 0.14), (-0.7, 0.4, -1.78), "#3B3F3D", 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.7, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_FR", "Paint", (0.1, 0.14, 0.14), (0.7, 0.4, -1.78), "#3B3F3D", 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.7, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RL", "Paint", (0.1, 0.14, 0.14), (-0.7, 0.4, 1.82), "#3B3F3D", 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.7, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RR", "Paint", (0.1, 0.14, 0.14), (0.7, 0.4, 1.82), "#3B3F3D", 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.7, 0.05, 0.015, 3), cap="flat", style="axle")),
    # ---------------- Pickup_glass (4 parts, 228 tris) ----------------
    ("Glass_Windshield", "glass", (1.5, 0.56, 0.04), (0.0, 1.48, -1.7), "#B9C2B8", 60, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(-1.7, 0.02, 0.012, 4), cap="flat", style="glass")),
    ("Glass_Rear", "glass", (1.4, 0.4, 0.04), (0.0, 1.52, -0.42), "#B9C2B8", 56, "prism",
     dict(axis="z", prof="hex_top", c=0.05, rings=mk_rings(-0.42, 0.02, 0.008, 5), cap="flat", style="glass")),
    ("Glass_Side_L", "glass", (0.04, 0.4, 0.9), (-0.835, 1.48, -1.08), "#B9C2B8", 56, "prism",
     dict(axis="z", prof="hex_top", c=0.04, rings=mk_rings(-1.08, 0.45, 0.008, 5), cap="flat", style="glass")),
    ("Glass_Side_R", "glass", (0.04, 0.4, 0.9), (0.835, 1.48, -1.08), "#B9C2B8", 56, "prism",
     dict(axis="z", prof="hex_top", c=0.04, rings=mk_rings(-1.08, 0.45, 0.008, 5), cap="flat", style="glass")),
    # ---------------- Pickup_taillight (2 parts, 64 tris) ----------------
    ("Taillight_L", "taillight", (0.24, 0.3, 0.04), (-0.62, 1.08, 2.76), "#8A3A32", 32, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(2.76, 0.02, 0.0, 2), cap="fan", style="taillight")),
    ("Taillight_R", "taillight", (0.24, 0.3, 0.04), (0.62, 1.08, 2.76), "#8A3A32", 32, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(2.76, 0.02, 0.0, 2), cap="fan", style="taillight")),
    # ---------------- wheel_FL (2 parts, 240 tris) ----------------
    ("Tyre_FL", "wheel_FL", (0.24, 0.8, 0.8), (-0.85, 0.4, -1.78), "#2E2E2E", 168, "tyre",
     dict(seg=24, r_out=0.40, r_in=0.24, side=-1, style="tyre")),
    ("Hubcap_FL", "wheel_FL", (0.08, 0.42, 0.42), (-0.96, 0.4, -1.78), "#B9C2B8", 72, "hubcap",
     dict(n=12, rings=[(-1.00, 0.17), (-0.96, 0.21), (-0.92, 0.21)], style="hubcap")),
    # ---------------- wheel_FR (2 parts, 240 tris) ----------------
    ("Tyre_FR", "wheel_FR", (0.24, 0.8, 0.8), (0.85, 0.4, -1.78), "#2E2E2E", 168, "tyre",
     dict(seg=24, r_out=0.40, r_in=0.24, side=1, style="tyre")),
    ("Hubcap_FR", "wheel_FR", (0.08, 0.42, 0.42), (0.96, 0.4, -1.78), "#B9C2B8", 72, "hubcap",
     dict(n=12, rings=[(0.92, 0.21), (0.96, 0.21), (1.00, 0.17)], style="hubcap")),
    # ---------------- wheel_RL (2 parts, 240 tris) ----------------
    ("Tyre_RL", "wheel_RL", (0.24, 0.8, 0.8), (-0.85, 0.4, 1.82), "#2E2E2E", 168, "tyre",
     dict(seg=24, r_out=0.40, r_in=0.24, side=-1, style="tyre")),
    ("Hubcap_RL", "wheel_RL", (0.08, 0.42, 0.42), (-0.96, 0.4, 1.82), "#B9C2B8", 72, "hubcap",
     dict(n=12, rings=[(-1.00, 0.17), (-0.96, 0.21), (-0.92, 0.21)], style="hubcap")),
    # ---------------- wheel_RR (2 parts, 240 tris) ----------------
    ("Tyre_RR", "wheel_RR", (0.24, 0.8, 0.8), (0.85, 0.4, 1.82), "#2E2E2E", 168, "tyre",
     dict(seg=24, r_out=0.40, r_in=0.24, side=1, style="tyre")),
    ("Hubcap_RR", "wheel_RR", (0.08, 0.42, 0.42), (0.96, 0.4, 1.82), "#B9C2B8", 72, "hubcap",
     dict(n=12, rings=[(0.92, 0.21), (0.96, 0.21), (1.00, 0.17)], style="hubcap")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
HULL_PARTS = [p[0] for p in PARTS]          # 53 hull, 0 detail
GROUPS = ["Paint", "glass", "taillight", "wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"]
NODE_NAME = {"Paint": "Pickup_Paint", "glass": "Pickup_glass", "taillight": "Pickup_taillight",
             "wheel_FL": "wheel_FL", "wheel_FR": "wheel_FR", "wheel_RL": "wheel_RL", "wheel_RR": "wheel_RR"}
ATLAS_GROUPS = ("Paint", "wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR")   # meshes that use mat_pickup_paint

TILE_PX = {
    "Tyre_FL": 192, "Tyre_FR": 192, "Tyre_RL": 192, "Tyre_RR": 192,
    "Hubcap_FL": 160, "Hubcap_FR": 160, "Hubcap_RL": 160, "Hubcap_RR": 160,
    "Lower_Body": 160, "Cab_Roof": 160, "Cab_Side_L": 160, "Cab_Side_R": 160, "Hood": 160,
    "Bed_Floor": 128, "Bed_Side_L": 128, "Bed_Side_R": 128, "Bed_Rail_L": 128, "Bed_Rail_R": 128,
    "Tailgate": 128, "Front_Clip": 128, "Front_Fascia": 128, "Bumper_F": 128, "Bumper_R": 128,
    "Cab_Back": 128, "Fender_FL": 128, "Fender_FR": 128, "Fender_RL": 128, "Fender_RR": 128,
    "Tailgate_Latch": 96, "Grille": 96, "Headlight_L": 96, "Headlight_R": 96,
    "Pillar_A_L": 96, "Pillar_A_R": 96, "Mirror_L": 96, "Mirror_R": 96,
    "Mirror_Arm_L": 96, "Mirror_Arm_R": 96,
    "Axle_Mount_FL": 96, "Axle_Mount_FR": 96, "Axle_Mount_RL": 96, "Axle_Mount_RR": 96,
    "Rear_Valance": 96, "Arch_Lip_FL": 96, "Arch_Lip_FR": 96, "Arch_Lip_RL": 96, "Arch_Lip_RR": 96,
}


def tile_rects():
    """Shelf-pack the 47 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted([p for p in PARTS if p[1] in ATLAS_GROUPS], key=lambda p: (-TILE_PX[p[0]], p[0]))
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
    print("parts", len(PARTS), "tris", tot)
    for g in GROUPS:
        print(g, sum(p[5] for p in PARTS if p[1] == g))
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
