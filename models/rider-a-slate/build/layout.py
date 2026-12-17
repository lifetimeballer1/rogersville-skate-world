"""Shared layout for rider-a-slate (spec models/specs/rider-a-slate.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.

Used by paint_atlas.py (system Python) and build_rider_slate.py (inside Blender).
"""
ATLAS = 1024

# ---------------------------------------------------------------- parts ----
# (name, group, size (sx,sy,sz), pos (x,y,z), bones, hull, tile_px, preset, mirror_of, uv_swap)
PARTS = [
    # ---------------- RiderASlate_Body (17 rows, 3284 tris) ----------------
    ("Head", "Body", (0.17, 0.20, 0.19), (0.0, 1.65, -0.02), {"head": 1.0}, True, 208, "default", None),
    ("Hair", "Body", (0.19, 0.10, 0.20), (0.0, 1.70, -0.03), {"head": 1.0}, True, 160, "default", None),
    ("Neck", "Body", (0.10, 0.09, 0.10), (0.0, 1.505, 0.0), {"neck": 1.0}, True, 64, "default", None),
    ("Torso_Shirt", "Body", (0.34, 0.42, 0.16), (0.0, 1.27, -0.04), {"spine": 0.4, "chest": 0.6}, True, 224, "default", None),
    ("Jacket_Body", "Body", (0.42, 0.46, 0.20), (0.0, 1.27, 0.04), {"spine": 0.4, "chest": 0.6}, True, 256, "default", None),
    ("Jacket_Collar", "Body", (0.24, 0.07, 0.12), (0.0, 1.51, 0.02), {"chest": 1.0}, True, 96, "default", None),
    ("Jacket_Rust_Panel_L", "Body", (0.08, 0.16, 0.028), (-0.13, 1.18, -0.126), {"spine": 1.0}, True, 72, "default", None),
    ("Jacket_Rust_Panel_R", "Body", (0.08, 0.16, 0.028), (0.13, 1.18, -0.126), {"spine": 1.0}, True, 72, "default", "Jacket_Rust_Panel_L"),
    ("Sleeve_Upper_L", "Body", (0.31, 0.11, 0.12), (-0.365, 1.38, 0.0), {"upper_arm.L": 1.0}, True, 144, "limbX", None),
    ("Sleeve_Upper_R", "Body", (0.31, 0.11, 0.12), (0.365, 1.38, 0.0), {"upper_arm.R": 1.0}, True, 144, "limbX", "Sleeve_Upper_L"),
    ("Sleeve_Fore_L", "Body", (0.24, 0.10, 0.11), (-0.64, 1.38, 0.0), {"lower_arm.L": 1.0}, True, 144, "limbX", None),
    ("Sleeve_Fore_R", "Body", (0.24, 0.10, 0.11), (0.64, 1.38, 0.0), {"lower_arm.R": 1.0}, True, 144, "limbX", "Sleeve_Fore_L"),
    ("Glove_L", "Body", (0.115, 0.085, 0.06), (-0.818, 1.38, 0.0), {"hand.L": 1.0}, True, 112, "limbX", None),
    ("Glove_R", "Body", (0.115, 0.085, 0.06), (0.818, 1.38, 0.0), {"hand.R": 1.0}, True, 112, "limbX", "Glove_L"),
    ("Jeans_Waist", "Body", (0.34, 0.16, 0.21), (0.0, 0.99, 0.0), {"hips": 1.0}, True, 160, "default", None),
    ("Jeans_Thigh_L", "Body", (0.15, 0.44, 0.17), (-0.095, 0.72, 0.0), {"upper_leg.L": 1.0}, True, 160, "default", None),
    ("Jeans_Thigh_R", "Body", (0.15, 0.44, 0.17), (0.095, 0.72, 0.0), {"upper_leg.R": 1.0}, True, 160, "default", "Jeans_Thigh_L"),
    ("Jeans_Shin_L", "Body", (0.12, 0.40, 0.14), (-0.095, 0.30, 0.0), {"lower_leg.L": 1.0}, True, 128, "default", None),
    ("Jeans_Shin_R", "Body", (0.12, 0.40, 0.14), (0.095, 0.30, 0.0), {"lower_leg.R": 1.0}, True, 128, "default", "Jeans_Shin_L"),
    ("Sneaker_L", "Body", (0.11, 0.12, 0.27), (-0.095, 0.06, -0.03), {"foot.L": 1.0}, True, 176, "shoe", None),
    ("Sneaker_R", "Body", (0.11, 0.12, 0.27), (0.095, 0.06, -0.03), {"foot.R": 1.0}, True, 176, "shoe", "Sneaker_L"),
    # ---------------- RiderASlate_Gear_Cap (2 rows, 152 tris) ----------------
    ("Cap_Crown", "Gear_Cap", (0.19, 0.09, 0.20), (0.0, 1.755, -0.03), {"head": 1.0}, True, 144, "default", None),
    ("Cap_Brim", "Gear_Cap", (0.17, 0.028, 0.10), (0.0, 1.72, -0.17), {"head": 1.0}, True, 96, "flat", None,
     {"Z+": "front", "Z-": "back", "X+": "front", "X-": "front", "Y+": "front", "Y-": "front"}),
    # ---------------- RiderASlate_Gear_Backpack (6 rows, 504 tris) ----------------
    ("Pack_Body", "Gear_Backpack", (0.32, 0.40, 0.18), (0.0, 1.28, 0.22), {"chest": 0.7, "spine": 0.3}, True, 224, "default", None),
    ("Pack_Pocket", "Gear_Backpack", (0.24, 0.18, 0.06), (0.0, 1.20, 0.32), {"chest": 1.0}, True, 112, "default", None),
    ("Pack_Webbing", "Gear_Backpack", (0.05, 0.30, 0.032), (0.0, 1.28, 0.356), {"chest": 1.0}, True, 48, "default", None),
    ("Pack_Straps_L", "Gear_Backpack", (0.05, 0.04, 0.34), (-0.12, 1.40, 0.06), {"chest": 1.0}, True, 64, "default", None),
    ("Pack_Straps_R", "Gear_Backpack", (0.05, 0.04, 0.34), (0.12, 1.40, 0.06), {"chest": 1.0}, True, 64, "default", "Pack_Straps_L"),
    ("Blanket_Roll", "Gear_Backpack", (0.36, 0.11, 0.11), (0.0, 1.05, 0.22), {"chest": 1.0}, True, 160, "roll", None),
    # ---------------- RiderASlate_Gear_Radio (4 rows, 76 tris) ----------------
    # Radio sits on the character's LEFT chest strap (-X) per the v1.2 sheet and brief.
    ("Radio_Body", "Gear_Radio", (0.07, 0.13, 0.04), (-0.13, 1.34, -0.125), {"chest": 1.0}, True, 96, "default", None),
    ("Radio_Antenna", "Gear_Radio", (0.028, 0.14, 0.028), (-0.155, 1.465, -0.125), {"chest": 1.0}, True, 32, "default", None),
    ("Radio_Speaker", "Gear_Radio", (0.04, 0.05, 0.012), (-0.13, 1.37, -0.147), {"chest": 1.0}, False, 48, "default", None),
    ("Radio_Clip", "Gear_Radio", (0.06, 0.02, 0.03), (-0.13, 1.43, -0.12), {"chest": 1.0}, False, 48, "default", None),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
HULL_PARTS = [p[0] for p in PARTS if p[5]]
DETAIL_PARTS = [p[0] for p in PARTS if not p[5]]
MESH_GROUPS = {}
for _p in PARTS:
    MESH_GROUPS.setdefault(_p[1], []).append(_p[0])

TRIS = {
    "Head": 320, "Hair": 120, "Neck": 48, "Torso_Shirt": 260, "Jacket_Body": 400,
    "Jacket_Collar": 32, "Jacket_Rust_Panel_L": 32, "Jacket_Rust_Panel_R": 32,
    "Sleeve_Upper_L": 120, "Sleeve_Upper_R": 120, "Sleeve_Fore_L": 120, "Sleeve_Fore_R": 120,
    "Glove_L": 200, "Glove_R": 200, "Jeans_Waist": 160, "Jeans_Thigh_L": 150,
    "Jeans_Thigh_R": 150, "Jeans_Shin_L": 150, "Jeans_Shin_R": 150, "Sneaker_L": 200,
    "Sneaker_R": 200, "Cap_Crown": 120, "Cap_Brim": 32, "Pack_Body": 260, "Pack_Pocket": 60,
    "Pack_Webbing": 48, "Pack_Straps_L": 32, "Pack_Straps_R": 32, "Blanket_Roll": 72,
    "Radio_Body": 32, "Radio_Antenna": 16, "Radio_Speaker": 12, "Radio_Clip": 16,
}

# ------------------------------------------------------------ uv rects ----
# Fractional rects (x0, y0, x1, y1) in PIL/top-left tile coordinates.
PRESETS = {
    "default": {
        "front": (0.02, 0.02, 0.50, 0.98), "back": (0.51, 0.12, 0.86, 0.98),
        "left": (0.87, 0.52, 0.99, 0.98), "right": (0.87, 0.02, 0.99, 0.48),
        "top": (0.51, 0.02, 0.68, 0.10), "bottom": (0.69, 0.02, 0.86, 0.10),
    },
    "limbX": {
        "front": (0.02, 0.02, 0.50, 0.98), "back": (0.51, 0.12, 0.86, 0.98),
        "top": (0.87, 0.52, 0.99, 0.98), "bottom": (0.87, 0.02, 0.99, 0.48),
        "left": (0.51, 0.02, 0.68, 0.10), "right": (0.69, 0.02, 0.86, 0.10),
    },
    "roll": {
        "left": (0.02, 0.02, 0.48, 0.48), "right": (0.02, 0.52, 0.48, 0.98),
        "front": (0.51, 0.02, 0.98, 0.98), "back": "front", "top": "front", "bottom": "front",
    },
    "shoe": {
        "left": (0.02, 0.02, 0.48, 0.46), "right": (0.02, 0.54, 0.48, 0.98),
        "top": (0.52, 0.02, 0.98, 0.46), "bottom": (0.52, 0.54, 0.98, 0.76),
        "front": (0.52, 0.79, 0.73, 0.98), "back": (0.76, 0.79, 0.98, 0.98),
    },
    "flat": {
        "front": (0.02, 0.02, 0.98, 0.64), "back": (0.02, 0.66, 0.98, 0.84),
        "left": "front", "right": "front", "top": "front", "bottom": "front",
    },
}

AXIS_RECT = {"Y+": "front", "Y-": "back", "X+": "right", "X-": "left", "Z+": "top", "Z-": "bottom"}

# Shelf-pack tiles into the 1024 atlas.
TILES = {}
_x = 0
_y = 0
_rowh = 0
for _p in sorted(PARTS, key=lambda q: (-q[6], q[0])):
    _s = _p[6]
    if _x + _s > ATLAS:
        _x = 0
        _y += _rowh
        _rowh = 0
    TILES[_p[0]] = (_x, _y, _s)
    _x += _s
    _rowh = max(_rowh, _s)
ATLAS_USED_H = _y + _rowh


def resolve_rects(preset_name):
    out = {}
    raw = PRESETS[preset_name]
    for k, v in raw.items():
        out[k] = (v if isinstance(v, str) else k)
    return out


def face_rects(name):
    """Absolute pixel rects per face key ('front'..'bottom'); aliases resolved."""
    tx, ty, s = TILES[name]
    preset = PRESET_BY_NAME[name]
    rects = {}
    for key, v in PRESETS[preset].items():
        if isinstance(v, str):
            v = PRESETS[preset][v]
        u0, v0, u1, v1 = v
        rects[key] = (tx + u0 * s, ty + v0 * s, tx + u1 * s, ty + v1 * s)
    return rects


PRESET_BY_NAME = {p[0]: p[7] for p in PARTS}
UV_SWAP_BY_NAME = {p[0]: (p[9] if len(p) > 9 and p[9] else {}) for p in PARTS}
MIRROR_OF = {p[0]: p[8] for p in PARTS}

# group per mesh node for the GLB export
EXPORT_GROUPS = ["Body", "Gear_Cap", "Gear_Backpack", "Gear_Radio"]
