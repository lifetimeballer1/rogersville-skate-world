"""# fixpass10-raider-night-forms
Shared layout for raider-night (spec models/specs/raider-night.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.

Used by paint_atlas.py (system Python) and build_raider_night.py (inside Blender).
"""
ATLAS = 1024
INK_T = 0.012
FPS = 30

# (name, group, size (sx,sy,sz), pos (x,y,z), bones, hull, tile_px, preset, mirror_of)
PARTS = [
    # ---------------- RaiderNight_Body (16 rows) ----------------
    ("Head", "Body", (0.19, 0.23, 0.21), (0.0, 1.65, -0.02), {"head": 1.0}, True, 256, "default", None),
    ("Neck", "Body", (0.11, 0.10, 0.11), (0.0, 1.51, 0.0), {"neck": 1.0}, True, 64, "default", None),
    ("Torso", "Body", (0.40, 0.46, 0.24), (0.0, 1.22, 0.0), {"spine": 0.4, "chest": 0.6}, True, 224, "default", None),
    ("Trousers_Waist", "Body", (0.36, 0.16, 0.23), (0.0, 0.94, 0.0), {"hips": 1.0}, True, 160, "default", None),
    ("Thigh_L", "Body", (0.14, 0.44, 0.16), (-0.1, 0.68, 0.0), {"upper_leg.L": 1.0}, True, 160, "default", None),
    ("Thigh_R", "Body", (0.14, 0.44, 0.16), (0.1, 0.68, 0.0), {"upper_leg.R": 1.0}, True, 160, "default", "Thigh_L"),
    ("Shin_L", "Body", (0.12, 0.40, 0.14), (-0.1, 0.26, 0.0), {"lower_leg.L": 1.0}, True, 128, "default", None),
    ("Shin_R", "Body", (0.12, 0.40, 0.14), (0.1, 0.26, 0.0), {"lower_leg.R": 1.0}, True, 128, "default", "Shin_L"),
    ("Boot_L", "Body", (0.15, 0.22, 0.28), (-0.1, 0.11, -0.04), {"foot.L": 1.0}, True, 176, "default", None),
    ("Boot_R", "Body", (0.15, 0.22, 0.28), (0.1, 0.11, -0.04), {"foot.R": 1.0}, True, 176, "default", "Boot_L"),
    ("Mits_L", "Body", (0.11, 0.18, 0.09), (-0.335, 0.87, 0.02), {"hand.L": 1.0}, True, 112, "default", None),
    ("Mits_R", "Body", (0.11, 0.18, 0.09), (0.335, 0.87, 0.02), {"hand.R": 1.0}, True, 112, "default", "Mits_L"),
    ("Knee_Pad_L", "Body", (0.13, 0.16, 0.10), (-0.1, 0.46, -0.09), {"lower_leg.L": 1.0}, True, 64, "default", None),
    ("Knee_Pad_R", "Body", (0.13, 0.16, 0.10), (0.1, 0.46, -0.09), {"lower_leg.R": 1.0}, True, 64, "default", "Knee_Pad_L"),
    ("Leg_Wrap_L", "Body", (0.14, 0.18, 0.16), (-0.1, 0.19, 0.0), {"lower_leg.L": 1.0}, True, 96, "default", None),
    ("Leg_Wrap_R", "Body", (0.14, 0.18, 0.16), (0.1, 0.19, 0.0), {"lower_leg.R": 1.0}, True, 96, "default", "Leg_Wrap_L"),
    # ---------------- RaiderNight_Gear_Coat (19 rows) ----------------
    ("Coat_Body", "Gear_Coat", (0.44, 0.84, 0.25), (0.0, 0.92, 0.04), {"chest": 0.4, "spine": 0.4, "hips": 0.2}, True, 256, "default", None),
    ("Coat_Skirt_L", "Gear_Coat", (0.13, 0.40, 0.22), (-0.175, 0.42, 0.07), {"upper_leg.L": 0.6, "hips": 0.4}, True, 128, "default", None),
    ("Coat_Skirt_R", "Gear_Coat", (0.13, 0.40, 0.22), (0.175, 0.42, 0.07), {"upper_leg.R": 0.6, "hips": 0.4}, True, 128, "default", "Coat_Skirt_L"),
    ("Coat_Sleeve_Upper_L", "Gear_Coat", (0.16, 0.32, 0.13), (-0.315, 1.30, 0.01), {"upper_arm.L": 1.0}, True, 128, "default", None),
    ("Coat_Sleeve_Upper_R", "Gear_Coat", (0.16, 0.32, 0.13), (0.315, 1.30, 0.01), {"upper_arm.R": 1.0}, True, 128, "default", "Coat_Sleeve_Upper_L"),
    ("Coat_Sleeve_Fore_L", "Gear_Coat", (0.12, 0.28, 0.11), (-0.335, 1.00, 0.02), {"lower_arm.L": 1.0}, True, 128, "default", None),
    ("Coat_Sleeve_Fore_R", "Gear_Coat", (0.12, 0.28, 0.11), (0.335, 1.00, 0.02), {"lower_arm.R": 1.0}, True, 128, "default", "Coat_Sleeve_Fore_L"),
    ("Coat_Shoulder_L", "Gear_Coat", (0.12, 0.10, 0.20), (-0.18, 1.41, 0.02), {"chest": 1.0}, True, 96, "default", None),
    ("Coat_Shoulder_R", "Gear_Coat", (0.12, 0.10, 0.20), (0.18, 1.41, 0.02), {"chest": 1.0}, True, 96, "default", "Coat_Shoulder_L"),
    ("Coat_Lapel_L", "Gear_Coat", (0.05, 0.46, 0.035), (-0.08, 1.10, -0.115), {"chest": 1.0}, True, 96, "default", None),
    ("Coat_Lapel_R", "Gear_Coat", (0.05, 0.46, 0.035), (0.08, 1.10, -0.115), {"chest": 1.0}, True, 96, "default", "Coat_Lapel_L"),
    ("Scarf_Wrap", "Gear_Coat", (0.26, 0.10, 0.25), (0.0, 1.47, 0.0), {"neck": 0.5, "chest": 0.5}, True, 128, "default", None),
    ("Scarf_Tail", "Gear_Coat", (0.08, 0.24, 0.04), (-0.115, 1.30, -0.11), {"chest": 0.6, "spine": 0.4}, True, 96, "default", None),
    ("Pack_Body", "Gear_Coat", (0.30, 0.34, 0.16), (0.0, 1.24, 0.24), {"chest": 0.8, "spine": 0.2}, True, 160, "default", None),
    ("Pack_Roll", "Gear_Coat", (0.36, 0.13, 0.13), (0.0, 1.47, 0.20), {"chest": 1.0}, True, 128, "default", None),
    ("Pack_Strap_L", "Gear_Coat", (0.05, 0.36, 0.30), (-0.12, 1.36, 0.0), {"chest": 1.0}, True, 96, "default", None),
    ("Pack_Strap_R", "Gear_Coat", (0.05, 0.36, 0.30), (0.12, 1.36, 0.0), {"chest": 1.0}, True, 96, "default", "Pack_Strap_L"),
    ("Belt", "Gear_Coat", (0.46, 0.07, 0.26), (0.0, 0.90, 0.0), {"hips": 1.0}, True, 96, "default", None),
    ("Hip_Pouch", "Gear_Coat", (0.10, 0.13, 0.08), (-0.20, 0.84, -0.06), {"hips": 1.0}, True, 64, "default", None),
    # ---------------- RaiderNight_Gear_Head (7 rows) ----------------
    ("Hood_Crown", "Gear_Head", (0.25, 0.19, 0.24), (0.0, 1.765, 0.05), {"head": 1.0}, True, 256, "default", None),
    ("Hood_Brim", "Gear_Head", (0.2, 0.04, 0.08), (0.0, 1.72, -0.07), {"head": 1.0}, True, 64, "default", None),
    ("Hood_Collar", "Gear_Head", (0.3, 0.14, 0.26), (0.0, 1.57, 0.04), {"chest": 0.5, "neck": 0.5}, True, 96, "default", None),
    ("Mask_Face", "Gear_Head", (0.18, 0.12, 0.05), (0.0, 1.57, -0.125), {"head": 1.0}, True, 128, "default", None),
    ("Mask_Nose", "Gear_Head", (0.05, 0.06, 0.05), (0.0, 1.545, -0.15), {"head": 1.0}, True, 64, "default", None),
    ("Mask_Strap_L", "Gear_Head", (0.03, 0.04, 0.22), (-0.1, 1.59, 0.0), {"head": 1.0}, True, 64, "default", None),
    ("Mask_Strap_R", "Gear_Head", (0.03, 0.04, 0.22), (0.1, 1.59, 0.0), {"head": 1.0}, True, 64, "default", "Mask_Strap_L"),
    # ---------------- RaiderNight_Gear_Bat (4 rows) ----------------
    ("Bat_Handle", "Gear_Bat", (0.034, 0.55, 0.034), (0.335, 1.045, 0.0), {"hand.R": 1.0}, True, 96, "default", None),
    ("Bat_Knob", "Gear_Bat", (0.04, 0.03, 0.04), (0.335, 0.755, 0.0), {"hand.R": 1.0}, True, 64, "default", None),
    ("Bat_Taper", "Gear_Bat", (0.044, 0.24, 0.044), (0.335, 1.38, 0.0), {"hand.R": 1.0}, True, 64, "default", None),
    ("Bat_Barrel", "Gear_Bat", (0.07, 0.42, 0.07), (0.335, 1.49, 0.0), {"hand.R": 1.0}, True, 160, "default", None),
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
    "Knee_Pad_L": 64, "Knee_Pad_R": 64, "Leg_Wrap_L": 80, "Leg_Wrap_R": 80,
    "Coat_Body": 360, "Coat_Skirt_L": 48, "Coat_Skirt_R": 48,
    "Coat_Sleeve_Upper_L": 120, "Coat_Sleeve_Upper_R": 120,
    "Coat_Sleeve_Fore_L": 110, "Coat_Sleeve_Fore_R": 110,
    "Coat_Shoulder_L": 48, "Coat_Shoulder_R": 48,
    "Coat_Lapel_L": 48, "Coat_Lapel_R": 48,
    "Scarf_Wrap": 72, "Scarf_Tail": 60,
    "Pack_Body": 120, "Pack_Roll": 48, "Pack_Strap_L": 40, "Pack_Strap_R": 40,
    "Belt": 60, "Hip_Pouch": 24,
    "Hood_Crown": 140, "Hood_Brim": 40, "Hood_Collar": 48,
    "Mask_Face": 36, "Mask_Nose": 24,
    "Mask_Strap_L": 24, "Mask_Strap_R": 24,
    "Bat_Handle": 44, "Bat_Knob": 28, "Bat_Taper": 40, "Bat_Barrel": 72,
}
GROUP_TRIS = {g: sum(TRIS[n] for n in names) for g, names in MESH_GROUPS.items()}

# ------------------------------------------------------------ uv rects ----
# Fractional rects (x0, y0, x1, y1) in PIL/top-left tile coordinates.
# Four equal quarters for the four side views (they used to be 12% slivers,
# which crushed the side/back paint), plus a strip for the cap faces.
PRESETS = {
    "default": {
        "front": (0.02, 0.02, 0.46, 0.44),
        "back": (0.54, 0.02, 0.98, 0.44),
        "left": (0.02, 0.48, 0.46, 0.90),
        "right": (0.54, 0.48, 0.98, 0.90),
        "top": (0.02, 0.93, 0.48, 0.99),
        "bottom": (0.52, 0.93, 0.98, 0.99),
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
