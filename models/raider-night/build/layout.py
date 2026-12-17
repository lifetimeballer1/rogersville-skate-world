"""Shared layout for raider-night (spec models/specs/raider-night.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.

Used by paint_atlas.py (system Python) and build_raider_night.py (inside Blender).
"""
ATLAS = 1024
INK_T = 0.012
FPS = 30

# (name, group, size (sx,sy,sz), pos (x,y,z), bones, hull, tile_px, preset, mirror_of)
PARTS = [
    # ---------------- RaiderNight_Body (12 rows, 1852 tris) ----------------
    ("Head", "Body", (0.18, 0.22, 0.20), (0.0, 1.66, -0.02), {"head": 1.0}, True, 192, "default", None),
    ("Neck", "Body", (0.11, 0.10, 0.11), (0.0, 1.51, 0.0), {"neck": 1.0}, True, 64, "default", None),
    ("Torso", "Body", (0.42, 0.48, 0.25), (0.0, 1.22, 0.0), {"spine": 0.4, "chest": 0.6}, True, 224, "default", None),
    ("Trousers_Waist", "Body", (0.36, 0.16, 0.23), (0.0, 0.94, 0.0), {"hips": 1.0}, True, 160, "default", None),
    ("Thigh_L", "Body", (0.15, 0.44, 0.17), (-0.1, 0.68, 0.0), {"upper_leg.L": 1.0}, True, 160, "default", None),
    ("Thigh_R", "Body", (0.15, 0.44, 0.17), (0.1, 0.68, 0.0), {"upper_leg.R": 1.0}, True, 160, "default", "Thigh_L"),
    ("Shin_L", "Body", (0.12, 0.40, 0.14), (-0.1, 0.26, 0.0), {"lower_leg.L": 1.0}, True, 128, "default", None),
    ("Shin_R", "Body", (0.12, 0.40, 0.14), (0.1, 0.26, 0.0), {"lower_leg.R": 1.0}, True, 128, "default", "Shin_L"),
    ("Boot_L", "Body", (0.12, 0.18, 0.28), (-0.1, 0.09, -0.04), {"foot.L": 1.0}, True, 176, "default", None),
    ("Boot_R", "Body", (0.12, 0.18, 0.28), (0.1, 0.09, -0.04), {"foot.R": 1.0}, True, 176, "default", "Boot_L"),
    ("Mits_L", "Body", (0.09, 0.15, 0.06), (-0.3, 0.87, 0.02), {"hand.L": 1.0}, True, 112, "default", None),
    ("Mits_R", "Body", (0.09, 0.15, 0.06), (0.3, 0.87, 0.02), {"hand.R": 1.0}, True, 112, "default", "Mits_L"),
    # ---------------- RaiderNight_Gear_Coat (7 rows, 916 tris) ----------------
    ("Coat_Body", "Gear_Coat", (0.48, 0.86, 0.26), (0.0, 0.9, 0.05), {"chest": 0.4, "spine": 0.4, "hips": 0.2}, True, 256, "default", None),
    ("Coat_Skirt_L", "Gear_Coat", (0.18, 0.42, 0.26), (-0.16, 0.44, 0.04), {"upper_leg.L": 0.6, "hips": 0.4}, True, 128, "default", None),
    ("Coat_Skirt_R", "Gear_Coat", (0.18, 0.42, 0.26), (0.16, 0.44, 0.04), {"upper_leg.R": 0.6, "hips": 0.4}, True, 128, "default", "Coat_Skirt_L"),
    ("Coat_Sleeve_Upper_L", "Gear_Coat", (0.12, 0.32, 0.13), (-0.3, 1.3, 0.01), {"upper_arm.L": 1.0}, True, 128, "default", None),
    ("Coat_Sleeve_Upper_R", "Gear_Coat", (0.12, 0.32, 0.13), (0.3, 1.3, 0.01), {"upper_arm.R": 1.0}, True, 128, "default", "Coat_Sleeve_Upper_L"),
    ("Coat_Sleeve_Fore_L", "Gear_Coat", (0.10, 0.28, 0.11), (-0.3, 0.98, 0.02), {"lower_arm.L": 1.0}, True, 128, "default", None),
    ("Coat_Sleeve_Fore_R", "Gear_Coat", (0.10, 0.28, 0.11), (0.3, 0.98, 0.02), {"lower_arm.R": 1.0}, True, 128, "default", "Coat_Sleeve_Fore_L"),
    # ---------------- RaiderNight_Gear_Head (5 rows, 272 tris) ----------------
    ("Hood_Crown", "Gear_Head", (0.24, 0.20, 0.26), (0.0, 1.76, 0.02), {"head": 1.0}, True, 192, "default", None),
    ("Hood_Collar", "Gear_Head", (0.30, 0.14, 0.26), (0.0, 1.58, 0.05), {"chest": 0.5, "neck": 0.5}, True, 96, "default", None),
    ("Mask_Face", "Gear_Head", (0.17, 0.16, 0.04), (0.0, 1.64, -0.11), {"head": 1.0}, True, 96, "default", None),
    ("Mask_Strap_L", "Gear_Head", (0.03, 0.04, 0.22), (-0.095, 1.64, 0.0), {"head": 1.0}, True, 64, "default", None),
    ("Mask_Strap_R", "Gear_Head", (0.03, 0.04, 0.22), (0.095, 1.64, 0.0), {"head": 1.0}, True, 64, "default", "Mask_Strap_L"),
    # ---------------- RaiderNight_Gear_Bat (4 rows, 184 tris) ----------------
    ("Bat_Handle", "Gear_Bat", (0.034, 0.42, 0.034), (0.3, 0.98, -0.04), {"hand.R": 1.0}, True, 96, "default", None),
    ("Bat_Knob", "Gear_Bat", (0.04, 0.03, 0.04), (0.3, 0.755, -0.04), {"hand.R": 1.0}, True, 64, "default", None),
    ("Bat_Taper", "Gear_Bat", (0.044, 0.16, 0.044), (0.3, 1.27, -0.04), {"hand.R": 1.0}, True, 64, "default", None),
    ("Bat_Barrel", "Gear_Bat", (0.07, 0.42, 0.07), (0.3, 1.49, -0.04), {"hand.R": 1.0}, True, 160, "default", None),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
HULL_PARTS = [p[0] for p in PARTS if p[5]]
DETAIL_PARTS = [p[0] for p in PARTS if not p[5]]
MESH_GROUPS = {}
for _p in PARTS:
    MESH_GROUPS.setdefault(_p[1], []).append(_p[0])

TRIS = {
    "Head": 300, "Neck": 52, "Torso": 220, "Trousers_Waist": 160,
    "Thigh_L": 140, "Thigh_R": 140, "Shin_L": 130, "Shin_R": 130,
    "Boot_L": 170, "Boot_R": 170, "Mits_L": 120, "Mits_R": 120,
    "Coat_Body": 360, "Coat_Skirt_L": 48, "Coat_Skirt_R": 48,
    "Coat_Sleeve_Upper_L": 120, "Coat_Sleeve_Upper_R": 120,
    "Coat_Sleeve_Fore_L": 110, "Coat_Sleeve_Fore_R": 110,
    "Hood_Crown": 140, "Hood_Collar": 48, "Mask_Face": 36,
    "Mask_Strap_L": 24, "Mask_Strap_R": 24,
    "Bat_Handle": 44, "Bat_Knob": 28, "Bat_Taper": 40, "Bat_Barrel": 72,
}
GROUP_TRIS = {"Body": 1852, "Gear_Coat": 916, "Gear_Head": 272, "Gear_Bat": 184}

# ------------------------------------------------------------ uv rects ----
# Fractional rects (x0, y0, x1, y1) in PIL/top-left tile coordinates.
PRESETS = {
    "default": {
        "front": (0.02, 0.02, 0.50, 0.98), "back": (0.51, 0.12, 0.86, 0.98),
        "left": (0.87, 0.52, 0.99, 0.98), "right": (0.87, 0.02, 0.99, 0.48),
        "top": (0.51, 0.02, 0.68, 0.10), "bottom": (0.69, 0.02, 0.86, 0.10),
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
assert ATLAS_USED_H <= ATLAS, ATLAS_USED_H

PRESET_BY_NAME = {p[0]: p[7] for p in PARTS}
UV_SWAP_BY_NAME = {p[0]: (p[9] if len(p) > 9 and p[9] else {}) for p in PARTS}
MIRROR_OF = {p[0]: p[8] for p in PARTS}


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


# group per mesh node for the GLB export
EXPORT_GROUPS = ["Body", "Gear_Coat", "Gear_Head", "Gear_Bat"]
