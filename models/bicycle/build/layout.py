"""Shared layout for the bicycle rebuild (spec models/specs/bicycle.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_bicycle.py (inside Blender).
"""
ATLAS = 1024
INK_T = 0.014
CLASS = "bike"

# Node origins in spec coords (animated nodes).
ORIGINS = {
    "wheel_F": (0.0, 0.34, -0.52),
    "wheel_R": (0.0, 0.34, 0.52),
    "crank_L": (0.0, 0.27, 0.05),
    "crank_R": (0.0, 0.27, 0.05),
}

# Palette (spec hexes + a few derived tones).
PAL = {
    "frame": "#7E9078", "frame_d": "#5C6B58", "metal": "#6B6F6A", "metal_d": "#56606A",
    "metal_l": "#B9C2B8", "dark": "#2E2E2C", "brown": "#8B6E4E", "tyre": "#C9B89A",
    "tread": "#2E2E2E", "reflector": "#A65A3A", "axle": "#8B939C", "bottle": "#B9C2B8",
    "saddle": "#8B6E4E", "grip": "#8B6E4E", "badge": "#B9C2B8",
}

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
# kinds: tube, plate, ring, dome, saddle, fender, chainring, bottle
PARTS = [
    # ---------------- Bicycle_Paint (41 parts, 2064 tris) ----------------
    ("HeadTube", "Paint", (0.07, 0.20, 0.07), (0.0, 0.90, -0.42), "#7E9078", 48, "tube",
     dict(axis="y", n=8, k=3, scales=[0.82, 1.0, 0.82], style="frame")),
    ("Head_Badge", "Paint", (0.09, 0.09, 0.04), (0.0, 0.90, -0.465), "#B9C2B8", 28, "plate",
     dict(axis="z", style="badge")),
    ("DownTube", "Paint", (0.05, 0.05, 0.80), (0.0, 0.62, -0.12), "#7E9078", 60, "tube",
     dict(axis="z", n=10, k=3, scales=[0.85, 1.0, 0.85], style="frame")),
    ("TopTube", "Paint", (0.045, 0.045, 0.62), (0.0, 0.88, -0.10), "#7E9078", 56, "tube",
     dict(axis="z", n=14, k=2, scales=[1.0, 1.0], style="frame")),
    ("SeatTube", "Paint", (0.05, 0.66, 0.05), (0.0, 0.62, 0.24), "#5C6B58", 60, "tube",
     dict(axis="y", n=10, k=3, scales=[0.85, 1.0, 0.85], style="frame_d")),
    ("ChainStay", "Paint", (0.05, 0.05, 0.50), (0.0, 0.34, 0.30), "#5C6B58", 52, "tube",
     dict(axis="z", n=13, k=2, scales=[1.0, 1.0], style="frame_d")),
    ("SeatStay", "Paint", (0.045, 0.56, 0.045), (0.0, 0.62, 0.50), "#5C6B58", 48, "tube",
     dict(axis="y", n=8, k=3, scales=[0.80, 1.0, 0.80], style="frame_d")),
    ("Fork_L", "Paint", (0.04, 0.60, 0.04), (-0.055, 0.62, -0.50), "#5C6B58", 64, "tube",
     dict(axis="y", n=8, k=4, scales=[0.68, 0.84, 1.0, 1.0], style="frame_d")),
    ("Fork_R", "Paint", (0.04, 0.60, 0.04), (0.055, 0.62, -0.50), "#5C6B58", 64, "tube",
     dict(axis="y", n=8, k=4, scales=[0.68, 0.84, 1.0, 1.0], style="frame_d")),
    ("Stem", "Paint", (0.04, 0.14, 0.04), (0.0, 1.06, -0.42), "#6B6F6A", 36, "tube",
     dict(axis="y", n=9, k=2, scales=[1.0, 1.0], style="metal")),
    ("Handlebar", "Paint", (0.64, 0.04, 0.04), (0.0, 1.14, -0.42), "#6B6F6A", 64, "tube",
     dict(axis="x", n=8, k=4, scales=[1.0, 1.0, 1.0, 1.0], style="metal")),
    ("Grip_L", "Paint", (0.05, 0.05, 0.05), (-0.325, 1.14, -0.42), "#8B6E4E", 32, "tube",
     dict(axis="x", n=8, k=2, scales=[1.0, 1.0], style="grip")),
    ("Grip_R", "Paint", (0.05, 0.05, 0.05), (0.325, 1.14, -0.42), "#8B6E4E", 32, "tube",
     dict(axis="x", n=8, k=2, scales=[1.0, 1.0], style="grip")),
    ("Bell", "Paint", (0.06, 0.06, 0.06), (0.12, 1.11, -0.42), "#B9C2B8", 36, "dome",
     dict(n=9, style="bell")),
    ("SeatPost", "Paint", (0.04, 0.16, 0.04), (0.0, 0.88, 0.28), "#6B6F6A", 32, "tube",
     dict(axis="y", n=8, k=2, scales=[1.0, 1.0], style="metal")),
    ("Seat_Clamp", "Paint", (0.07, 0.05, 0.07), (0.0, 0.955, 0.28), "#56606A", 28, "tube",
     dict(axis="y", n=7, k=2, scales=[1.0, 1.0], style="metal_d")),
    ("Saddle", "Paint", (0.24, 0.08, 0.28), (0.0, 0.93, 0.30), "#8B6E4E", 96, "saddle",
     dict(n=8, k=6, style="saddle")),
    ("RearRack", "Paint", (0.30, 0.04, 0.44), (0.0, 0.80, 0.56), "#6B6F6A", 52, "tube",
     dict(axis="z", n=13, k=2, scales=[1.0, 1.0], style="metal")),
    ("Rack_Strut_L", "Paint", (0.04, 0.44, 0.04), (-0.13, 0.60, 0.74), "#6B6F6A", 32, "tube",
     dict(axis="y", n=8, k=2, scales=[1.0, 1.0], style="metal")),
    ("Rack_Strut_R", "Paint", (0.04, 0.44, 0.04), (0.13, 0.60, 0.74), "#6B6F6A", 32, "tube",
     dict(axis="y", n=8, k=2, scales=[1.0, 1.0], style="metal")),
    ("ChainGuard", "Paint", (0.04, 0.12, 0.48), (0.06, 0.31, 0.24), "#5C6B58", 48, "tube",
     dict(axis="z", n=8, k=3, scales=[0.86, 1.0, 0.86], style="frame_d")),
    ("Chain", "Paint", (0.034, 0.06, 0.44), (0.045, 0.33, 0.26), "#2E2E2C", 44, "tube",
     dict(axis="z", n=11, k=2, scales=[1.0, 1.0], style="chain")),
    ("Chainring", "Paint", (0.036, 0.22, 0.22), (0.07, 0.27, 0.05), "#6B6F6A", 96, "chainring",
     dict(n=12, style="chainring")),
    ("Fender_F_A", "Paint", (0.10, 0.04, 0.30), (0.0, 0.70, -0.70), "#7E9078", 64, "fender",
     dict(n=8, k=4, style="fender")),
    ("Fender_F_B", "Paint", (0.10, 0.04, 0.30), (0.0, 0.70, -0.40), "#7E9078", 64, "fender",
     dict(n=8, k=4, style="fender")),
    ("Fender_R_A", "Paint", (0.10, 0.04, 0.30), (0.0, 0.70, 0.70), "#7E9078", 64, "fender",
     dict(n=8, k=4, style="fender")),
    ("Fender_R_B", "Paint", (0.10, 0.04, 0.30), (0.0, 0.70, 0.40), "#7E9078", 64, "fender",
     dict(n=8, k=4, style="fender")),
    ("Basket_Bottom", "Paint", (0.36, 0.036, 0.28), (0.0, 0.80, -0.68), "#6B6F6A", 64, "tube",
     dict(axis="z", n=8, k=4, scales=[1.0, 1.0, 1.0, 1.0], style="basket")),
    ("Basket_Front", "Paint", (0.36, 0.22, 0.036), (0.0, 0.91, -0.80), "#6B6F6A", 64, "tube",
     dict(axis="x", n=8, k=4, scales=[1.0, 1.0, 1.0, 1.0], style="basket")),
    ("Basket_Back", "Paint", (0.36, 0.22, 0.036), (0.0, 0.91, -0.56), "#6B6F6A", 64, "tube",
     dict(axis="x", n=8, k=4, scales=[1.0, 1.0, 1.0, 1.0], style="basket")),
    ("Basket_L", "Paint", (0.036, 0.22, 0.28), (-0.162, 0.91, -0.68), "#6B6F6A", 64, "tube",
     dict(axis="z", n=8, k=4, scales=[1.0, 1.0, 1.0, 1.0], style="basket")),
    ("Basket_R", "Paint", (0.036, 0.22, 0.28), (0.162, 0.91, -0.68), "#6B6F6A", 64, "tube",
     dict(axis="z", n=8, k=4, scales=[1.0, 1.0, 1.0, 1.0], style="basket")),
    ("Basket_Rib_FL", "Paint", (0.034, 0.22, 0.044), (-0.09, 0.91, -0.80), "#6B6F6A", 40, "tube",
     dict(axis="y", n=10, k=2, scales=[1.0, 1.0], style="basket_rib")),
    ("Basket_Rib_FR", "Paint", (0.034, 0.22, 0.044), (0.09, 0.91, -0.80), "#6B6F6A", 40, "tube",
     dict(axis="y", n=10, k=2, scales=[1.0, 1.0], style="basket_rib")),
    ("Basket_Rib_BL", "Paint", (0.034, 0.22, 0.044), (-0.09, 0.91, -0.56), "#6B6F6A", 40, "tube",
     dict(axis="y", n=10, k=2, scales=[1.0, 1.0], style="basket_rib")),
    ("Basket_Rib_BR", "Paint", (0.034, 0.22, 0.044), (0.09, 0.91, -0.56), "#6B6F6A", 40, "tube",
     dict(axis="y", n=10, k=2, scales=[1.0, 1.0], style="basket_rib")),
    ("Basket_Strut_L", "Paint", (0.04, 0.30, 0.04), (-0.10, 0.72, -0.52), "#6B6F6A", 32, "tube",
     dict(axis="y", n=8, k=2, scales=[1.0, 1.0], style="metal")),
    ("Basket_Strut_R", "Paint", (0.04, 0.30, 0.04), (0.10, 0.72, -0.52), "#6B6F6A", 32, "tube",
     dict(axis="y", n=8, k=2, scales=[1.0, 1.0], style="metal")),
    ("Cargo_Bottle", "Paint", (0.08, 0.20, 0.08), (-0.06, 0.92, -0.68), "#B9C2B8", 64, "bottle",
     dict(n=8, style="bottle")),
    ("Kickstand", "Paint", (0.04, 0.34, 0.04), (0.055, 0.19, 0.14), "#6B6F6A", 32, "tube",
     dict(axis="y", n=8, k=2, scales=[1.0, 1.0], style="metal")),
    ("Reflector", "Paint", (0.05, 0.08, 0.04), (0.0, 0.70, 0.84), "#A65A3A", 28, "plate",
     dict(axis="z", style="reflector")),
    # ---------------- wheel_F (3 parts, 272 tris) ----------------
    ("Tyre_F", "wheel_F", (0.06, 0.68, 0.68), (0.0, 0.34, -0.52), "#C9B89A", 180, "ring",
     dict(seg=30, style="tyre")),
    ("Hub_F", "wheel_F", (0.10, 0.12, 0.12), (0.0, 0.34, -0.52), "#6B6F6A", 60, "tube",
     dict(axis="x", n=10, k=3, scales=[0.82, 1.0, 0.82], style="hub")),
    ("Axle_F", "wheel_F", (0.18, 0.04, 0.04), (0.0, 0.34, -0.52), "#8B939C", 32, "tube",
     dict(axis="x", n=8, k=2, scales=[1.0, 1.0], style="axle")),
    # ---------------- wheel_R (3 parts, 272 tris) ----------------
    ("Tyre_R", "wheel_R", (0.06, 0.68, 0.68), (0.0, 0.34, 0.52), "#C9B89A", 180, "ring",
     dict(seg=30, style="tyre")),
    ("Hub_R", "wheel_R", (0.10, 0.12, 0.12), (0.0, 0.34, 0.52), "#6B6F6A", 60, "tube",
     dict(axis="x", n=10, k=3, scales=[0.82, 1.0, 0.82], style="hub")),
    ("Axle_R", "wheel_R", (0.18, 0.04, 0.04), (0.0, 0.34, 0.52), "#8B939C", 32, "tube",
     dict(axis="x", n=8, k=2, scales=[1.0, 1.0], style="axle")),
    # ---------------- crank_L (2 parts, 92 tris) ----------------
    ("Arm_L", "crank_L", (0.034, 0.20, 0.034), (-0.06, 0.27, 0.05), "#6B6F6A", 52, "tube",
     dict(axis="y", n=13, k=2, scales=[1.0, 1.0], style="metal")),
    ("Pedal_L", "crank_L", (0.10, 0.036, 0.08), (-0.10, 0.15, 0.05), "#2E2E2C", 40, "tube",
     dict(axis="x", n=10, k=2, scales=[1.0, 1.0], style="pedal")),
    # ---------------- crank_R (2 parts, 92 tris) ----------------
    ("Arm_R", "crank_R", (0.034, 0.20, 0.034), (0.06, 0.27, 0.05), "#6B6F6A", 52, "tube",
     dict(axis="y", n=13, k=2, scales=[1.0, 1.0], style="metal")),
    ("Pedal_R", "crank_R", (0.10, 0.036, 0.08), (0.10, 0.39, 0.05), "#2E2E2C", 40, "tube",
     dict(axis="x", n=10, k=2, scales=[1.0, 1.0], style="pedal")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
HULL_PARTS = [p[0] for p in PARTS]          # 51 hull, 0 detail
GROUPS = ["Paint", "wheel_F", "wheel_R", "crank_L", "crank_R"]
NODE_NAME = {"Paint": "Bicycle_Paint", "wheel_F": "wheel_F", "wheel_R": "wheel_R",
             "crank_L": "crank_L", "crank_R": "crank_R"}

TILE_PX = {
    "Tyre_F": 192, "Tyre_R": 192, "Saddle": 160,
    "DownTube": 128, "TopTube": 128, "SeatTube": 128, "ChainStay": 128, "ChainGuard": 128,
    "Handlebar": 128, "RearRack": 128, "Chainring": 128,
    "Fender_F_A": 128, "Fender_F_B": 128, "Fender_R_A": 128, "Fender_R_B": 128,
    "Basket_Bottom": 128, "Basket_Front": 128, "Basket_Back": 128, "Basket_L": 128, "Basket_R": 128,
    "HeadTube": 96, "SeatStay": 96, "Fork_L": 96, "Fork_R": 96, "Stem": 96, "SeatPost": 96,
    "Chain": 96, "Cargo_Bottle": 96, "Hub_F": 96, "Hub_R": 96, "Arm_L": 96, "Arm_R": 96,
    "Head_Badge": 96, "Bell": 96,
    "Grip_L": 64, "Grip_R": 64, "Seat_Clamp": 64, "Rack_Strut_L": 64, "Rack_Strut_R": 64,
    "Basket_Rib_FL": 64, "Basket_Rib_FR": 64, "Basket_Rib_BL": 64, "Basket_Rib_BR": 64,
    "Basket_Strut_L": 64, "Basket_Strut_R": 64, "Kickstand": 64, "Reflector": 64,
    "Axle_F": 64, "Axle_R": 64, "Pedal_L": 64, "Pedal_R": 64,
}


def tile_rects():
    """Shelf-pack the 51 tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
    print("parts", len(PARTS), "tris", tot)
    for g in GROUPS:
        print(g, sum(p[5] for p in PARTS if p[1] == g))
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
