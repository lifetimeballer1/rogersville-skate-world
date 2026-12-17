"""Shared layout for the sedan rebuild (spec models/specs/sedan.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_sedan.py (inside Blender).
"""
ATLAS = 1024
INK_T = 0.014
CLASS = "vehicle"

# Node origins in spec coords (animated wheel nodes).
ORIGINS = {
    "wheel_FL": (-0.80, 0.33, -1.35),
    "wheel_FR": (0.80, 0.33, -1.35),
    "wheel_RL": (-0.80, 0.33, 1.35),
    "wheel_RR": (0.80, 0.33, 1.35),
}

# Palette (spec hexes).
PAL = {
    "sage": "#8A9A84", "sage_d": "#6F7F6B", "metal": "#6B6F6A", "dark": "#3B3F3D",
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
    # ---------------- Sedan_Paint (39 parts, 1880 tris) ----------------
    ("Floor_Pan", "Paint", (1.4, 0.1, 4.4), (0.0, 0.38, 0.0), "#8A9A84", 60, "prism",
     dict(axis="z", prof="oct", c=0.018, rings=mk_rings(0.0, 2.2, 0.02, 4), cap="flat", style="floor")),
    ("Lower_Body", "Paint", (1.4, 0.34, 4.56), (0.0, 0.56, 0.0), "#8A9A84", 96, "prism",
     dict(axis="z", prof="oct", c=0.05, rings=mk_rings(0.0, 2.28, 0.04, 6), cap="fan", style="body")),
    ("Sill_L", "Paint", (0.12, 0.14, 2.2), (-0.74, 0.42, 0.0), "#6F7F6B", 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(0.0, 1.1, 0.02, 3), cap="fan", style="sill")),
    ("Sill_R", "Paint", (0.12, 0.14, 2.2), (0.74, 0.42, 0.0), "#6F7F6B", 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(0.0, 1.1, 0.02, 3), cap="fan", style="sill")),
    ("Hood", "Paint", (1.36, 0.08, 1.0), (0.0, 0.78, -1.72), "#8A9A84", 60, "prism",
     dict(axis="z", prof="oct", c=0.015, rings=mk_rings(-1.72, 0.5, 0.02, 4), cap="flat", style="hood")),
    ("Trunk", "Paint", (1.36, 0.08, 0.86), (0.0, 0.78, 1.78), "#8A9A84", 48, "prism",
     dict(axis="z", prof="oct", c=0.015, rings=mk_rings(1.78, 0.43, 0.02, 3), cap="fan", style="trunk")),
    ("Beltline", "Paint", (1.4, 0.24, 2.1), (0.0, 0.85, 0.2), "#6F7F6B", 72, "prism",
     dict(axis="z", prof="rrect12", c=0.04, rings=mk_rings(0.2, 1.05, 0.03, 3), cap="fan", style="belt")),
    ("Roof", "Paint", (1.3, 0.08, 1.5), (0.0, 1.4, 0.2), "#6F7F6B", 72, "prism",
     dict(axis="z", prof="rrect12", c=0.02, rings=mk_rings(0.2, 0.75, 0.02, 3), cap="fan", style="roof")),
    ("Pillar_A_L", "Paint", (0.07, 0.44, 0.1), (-0.66, 1.18, -0.62), "#6F7F6B", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(1.18, 0.22, 0.012, 5), cap="fan", style="pillar")),
    ("Pillar_A_R", "Paint", (0.07, 0.44, 0.1), (0.66, 1.18, -0.62), "#6F7F6B", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(1.18, 0.22, 0.012, 5), cap="fan", style="pillar")),
    ("Pillar_B_L", "Paint", (0.07, 0.44, 0.1), (-0.66, 1.18, 0.2), "#6F7F6B", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(1.18, 0.22, 0.012, 5), cap="fan", style="pillar")),
    ("Pillar_B_R", "Paint", (0.07, 0.44, 0.1), (0.66, 1.18, 0.2), "#6F7F6B", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(1.18, 0.22, 0.012, 5), cap="fan", style="pillar")),
    ("Pillar_C_L", "Paint", (0.07, 0.44, 0.1), (-0.66, 1.18, 0.92), "#6F7F6B", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(1.18, 0.22, 0.012, 5), cap="fan", style="pillar")),
    ("Pillar_C_R", "Paint", (0.07, 0.44, 0.1), (0.66, 1.18, 0.92), "#6F7F6B", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(1.18, 0.22, 0.012, 5), cap="fan", style="pillar")),
    ("Fender_FL", "Paint", (0.26, 0.1, 0.76), (-0.79, 0.75, -1.35), "#8A9A84", 56, "arch",
     dict(y0=0.70, z0=-1.35, a_o=0.38, b_o=0.10, a_i=0.35, b_i=0.07, n_arc=7, x0=-0.92, x1=-0.66, style="fender")),
    ("Fender_FR", "Paint", (0.26, 0.1, 0.76), (0.79, 0.75, -1.35), "#8A9A84", 56, "arch",
     dict(y0=0.70, z0=-1.35, a_o=0.38, b_o=0.10, a_i=0.35, b_i=0.07, n_arc=7, x0=0.66, x1=0.92, style="fender")),
    ("Fender_RL", "Paint", (0.26, 0.1, 0.76), (-0.79, 0.75, 1.35), "#8A9A84", 56, "arch",
     dict(y0=0.70, z0=1.35, a_o=0.38, b_o=0.10, a_i=0.35, b_i=0.07, n_arc=7, x0=-0.92, x1=-0.66, style="fender")),
    ("Fender_RR", "Paint", (0.26, 0.1, 0.76), (0.79, 0.75, 1.35), "#8A9A84", 56, "arch",
     dict(y0=0.70, z0=1.35, a_o=0.38, b_o=0.10, a_i=0.35, b_i=0.07, n_arc=7, x0=0.66, x1=0.92, style="fender")),
    ("Arch_Lip_FL", "Paint", (0.1, 0.04, 0.74), (-0.87, 0.68, -1.35), "#6F7F6B", 40, "arch",
     dict(y0=0.66, z0=-1.35, a_o=0.37, b_o=0.04, a_i=0.34, b_i=0.01, n_arc=5, x0=-0.92, x1=-0.82, style="arch_lip")),
    ("Arch_Lip_FR", "Paint", (0.1, 0.04, 0.74), (0.87, 0.68, -1.35), "#6F7F6B", 40, "arch",
     dict(y0=0.66, z0=-1.35, a_o=0.37, b_o=0.04, a_i=0.34, b_i=0.01, n_arc=5, x0=0.82, x1=0.92, style="arch_lip")),
    ("Arch_Lip_RL", "Paint", (0.1, 0.04, 0.74), (-0.87, 0.68, 1.35), "#6F7F6B", 40, "arch",
     dict(y0=0.66, z0=1.35, a_o=0.37, b_o=0.04, a_i=0.34, b_i=0.01, n_arc=5, x0=-0.92, x1=-0.82, style="arch_lip")),
    ("Arch_Lip_RR", "Paint", (0.1, 0.04, 0.74), (0.87, 0.68, 1.35), "#6F7F6B", 40, "arch",
     dict(y0=0.66, z0=1.35, a_o=0.37, b_o=0.04, a_i=0.34, b_i=0.01, n_arc=5, x0=0.82, x1=0.92, style="arch_lip")),
    ("Axle_Mount_FL", "Paint", (0.1, 0.12, 0.12), (-0.75, 0.33, -1.35), "#3B3F3D", 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.75, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_FR", "Paint", (0.1, 0.12, 0.12), (0.75, 0.33, -1.35), "#3B3F3D", 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.75, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RL", "Paint", (0.1, 0.12, 0.12), (-0.75, 0.33, 1.35), "#3B3F3D", 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.75, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RR", "Paint", (0.1, 0.12, 0.12), (0.75, 0.33, 1.35), "#3B3F3D", 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.75, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Front_Fascia", "Paint", (1.5, 0.34, 0.1), (0.0, 0.6, -2.31), "#8A9A84", 56, "prism",
     dict(axis="z", prof="hex_top", c=0.05, rings=mk_rings(-2.31, 0.05, 0.02, 5), cap="flat", style="fascia")),
    ("Rear_Fascia", "Paint", (1.5, 0.3, 0.1), (0.0, 0.6, 2.31), "#8A9A84", 52, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.31, 0.05, 0.02, 7), cap="flat", style="fascia_r")),
    ("Bumper_F", "Paint", (1.85, 0.16, 0.14), (0.0, 0.36, -2.38), "#6B6F6A", 64, "prism",
     dict(axis="x", prof="oct", c=0.025, rings=mk_rings(0.0, 0.925, 0.03, 4), cap="fan", style="bumper")),
    ("Bumper_R", "Paint", (1.85, 0.16, 0.14), (0.0, 0.36, 2.38), "#6B6F6A", 64, "prism",
     dict(axis="x", prof="oct", c=0.025, rings=mk_rings(0.0, 0.925, 0.03, 4), cap="fan", style="bumper")),
    ("Grille", "Paint", (0.86, 0.16, 0.04), (0.0, 0.64, -2.37), "#3B3F3D", 44, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(-2.37, 0.02, 0.012, 3), cap="flat", style="grille")),
    ("Headlight_L", "Paint", (0.28, 0.14, 0.04), (-0.6, 0.68, -2.37), "#D6C3A3", 32, "prism",
     dict(axis="z", prof="oct", c=0.025, rings=mk_rings(-2.37, 0.02, 0.0, 2), cap="fan", style="headlight")),
    ("Headlight_R", "Paint", (0.28, 0.14, 0.04), (0.6, 0.68, -2.37), "#D6C3A3", 32, "prism",
     dict(axis="z", prof="oct", c=0.025, rings=mk_rings(-2.37, 0.02, 0.0, 2), cap="fan", style="headlight")),
    ("Mirror_L", "Paint", (0.08, 0.08, 0.06), (-0.885, 1.0, -0.62), "#2E2E2C", 36, "prism",
     dict(axis="z", prof="hex", c=0.0, rings=mk_rings(-0.62, 0.03, 0.012, 3), cap="fan", style="mirror")),
    ("Mirror_R", "Paint", (0.08, 0.08, 0.06), (0.885, 1.0, -0.62), "#2E2E2C", 36, "prism",
     dict(axis="z", prof="hex", c=0.0, rings=mk_rings(-0.62, 0.03, 0.012, 3), cap="fan", style="mirror")),
    ("Mirror_Arm_L", "Paint", (0.2, 0.04, 0.04), (-0.78, 1.0, -0.62), "#2E2E2C", 32, "prism",
     dict(axis="x", prof="oct", c=0.008, rings=mk_rings(-0.78, 0.1, 0.0, 2), cap="fan", style="mirror")),
    ("Mirror_Arm_R", "Paint", (0.2, 0.04, 0.04), (0.78, 1.0, -0.62), "#2E2E2C", 32, "prism",
     dict(axis="x", prof="oct", c=0.008, rings=mk_rings(0.78, 0.1, 0.0, 2), cap="fan", style="mirror")),
    ("Door_L", "Paint", (0.036, 0.24, 1.9), (-0.72, 0.85, 0.2), "#8A9A84", 48, "prism",
     dict(axis="z", prof="oct", c=0.008, rings=mk_rings(0.2, 0.95, 0.01, 3), cap="fan", style="door")),
    ("Door_R", "Paint", (0.036, 0.24, 1.9), (0.72, 0.85, 0.2), "#8A9A84", 48, "prism",
     dict(axis="z", prof="oct", c=0.008, rings=mk_rings(0.2, 0.95, 0.01, 3), cap="fan", style="door")),
    # ---------------- Sedan_glass (4 parts, 236 tris) ----------------
    ("Glass_Windshield", "glass", (1.24, 0.4, 0.036), (0.0, 1.18, -0.6), "#B9C2B8", 60, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(-0.6, 0.018, 0.012, 4), cap="flat", style="glass")),
    ("Glass_Rear", "glass", (1.2, 0.36, 0.036), (0.0, 1.17, 1.0), "#B9C2B8", 56, "prism",
     dict(axis="z", prof="hex_top", c=0.05, rings=mk_rings(1.0, 0.018, 0.008, 5), cap="flat", style="glass")),
    ("Glass_Side_L", "glass", (0.036, 0.36, 1.4), (-0.66, 1.18, 0.2), "#B9C2B8", 60, "prism",
     dict(axis="z", prof="oct", c=0.008, rings=mk_rings(0.2, 0.7, 0.012, 4), cap="flat", style="glass")),
    ("Glass_Side_R", "glass", (0.036, 0.36, 1.4), (0.66, 1.18, 0.2), "#B9C2B8", 60, "prism",
     dict(axis="z", prof="oct", c=0.008, rings=mk_rings(0.2, 0.7, 0.012, 4), cap="flat", style="glass")),
    # ---------------- Sedan_taillight (2 parts, 64 tris) ----------------
    ("Taillight_L", "taillight", (0.28, 0.14, 0.04), (-0.6, 0.68, 2.37), "#8A3A32", 32, "prism",
     dict(axis="z", prof="oct", c=0.025, rings=mk_rings(2.37, 0.02, 0.0, 2), cap="fan", style="taillight")),
    ("Taillight_R", "taillight", (0.28, 0.14, 0.04), (0.6, 0.68, 2.37), "#8A3A32", 32, "prism",
     dict(axis="z", prof="oct", c=0.025, rings=mk_rings(2.37, 0.02, 0.0, 2), cap="fan", style="taillight")),
    # ---------------- wheel_FL (2 parts, 240 tris) ----------------
    ("Tyre_FL", "wheel_FL", (0.16, 0.66, 0.66), (-0.815, 0.33, -1.35), "#2E2E2E", 168, "tyre",
     dict(seg=24, r_out=0.33, r_in=0.20, side=-1, style="tyre")),
    ("Hubcap_FL", "wheel_FL", (0.07, 0.34, 0.34), (-0.89, 0.33, -1.35), "#B9C2B8", 72, "hubcap",
     dict(n=12, rings=[(-0.925, 0.14), (-0.895, 0.17), (-0.855, 0.17)], style="hubcap")),
    # ---------------- wheel_FR (2 parts, 240 tris) ----------------
    ("Tyre_FR", "wheel_FR", (0.16, 0.66, 0.66), (0.815, 0.33, -1.35), "#2E2E2E", 168, "tyre",
     dict(seg=24, r_out=0.33, r_in=0.20, side=1, style="tyre")),
    ("Hubcap_FR", "wheel_FR", (0.07, 0.34, 0.34), (0.89, 0.33, -1.35), "#B9C2B8", 72, "hubcap",
     dict(n=12, rings=[(0.855, 0.17), (0.895, 0.17), (0.925, 0.14)], style="hubcap")),
    # ---------------- wheel_RL (2 parts, 240 tris) ----------------
    ("Tyre_RL", "wheel_RL", (0.16, 0.66, 0.66), (-0.815, 0.33, 1.35), "#2E2E2E", 168, "tyre",
     dict(seg=24, r_out=0.33, r_in=0.20, side=-1, style="tyre")),
    ("Hubcap_RL", "wheel_RL", (0.07, 0.34, 0.34), (-0.89, 0.33, 1.35), "#B9C2B8", 72, "hubcap",
     dict(n=12, rings=[(-0.925, 0.14), (-0.895, 0.17), (-0.855, 0.17)], style="hubcap")),
    # ---------------- wheel_RR (2 parts, 240 tris) ----------------
    ("Tyre_RR", "wheel_RR", (0.16, 0.66, 0.66), (0.815, 0.33, 1.35), "#2E2E2E", 168, "tyre",
     dict(seg=24, r_out=0.33, r_in=0.20, side=1, style="tyre")),
    ("Hubcap_RR", "wheel_RR", (0.07, 0.34, 0.34), (0.89, 0.33, 1.35), "#B9C2B8", 72, "hubcap",
     dict(n=12, rings=[(0.855, 0.17), (0.895, 0.17), (0.925, 0.14)], style="hubcap")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
HULL_PARTS = [p[0] for p in PARTS]          # 53 hull, 0 detail
GROUPS = ["Paint", "glass", "taillight", "wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"]
NODE_NAME = {"Paint": "Sedan_Paint", "glass": "Sedan_glass", "taillight": "Sedan_taillight",
             "wheel_FL": "wheel_FL", "wheel_FR": "wheel_FR", "wheel_RL": "wheel_RL", "wheel_RR": "wheel_RR"}
ATLAS_GROUPS = ("Paint", "wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR")   # meshes that use mat_sedan

TILE_PX = {
    "Tyre_FL": 192, "Tyre_FR": 192, "Tyre_RL": 192, "Tyre_RR": 192,
    "Hubcap_FL": 160, "Hubcap_FR": 160, "Hubcap_RL": 160, "Hubcap_RR": 160,
    "Lower_Body": 160, "Beltline": 160, "Roof": 160, "Hood": 160, "Trunk": 160,
    "Floor_Pan": 128, "Front_Fascia": 128, "Rear_Fascia": 128, "Bumper_F": 128, "Bumper_R": 128,
    "Door_L": 128, "Door_R": 128,
    "Fender_FL": 128, "Fender_FR": 128, "Fender_RL": 128, "Fender_RR": 128,
    "Arch_Lip_FL": 128, "Arch_Lip_FR": 128, "Arch_Lip_RL": 128, "Arch_Lip_RR": 128,
    "Sill_L": 128, "Sill_R": 128,
    "Pillar_A_L": 96, "Pillar_A_R": 96, "Pillar_B_L": 96, "Pillar_B_R": 96,
    "Pillar_C_L": 96, "Pillar_C_R": 96,
    "Axle_Mount_FL": 96, "Axle_Mount_FR": 96, "Axle_Mount_RL": 96, "Axle_Mount_RR": 96,
    "Grille": 96, "Headlight_L": 96, "Headlight_R": 96,
    "Mirror_L": 96, "Mirror_R": 96, "Mirror_Arm_L": 96, "Mirror_Arm_R": 96,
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
