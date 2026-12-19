"""Shared layout for raider-night-c (spec models/specs/raider-night-c.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.

33 parts (32 hull + 1 detail R_Scope_Lens), per the raider-night 33-part
contract used by raider-night-b. Four painted groups:
Body 18, Gear_Hood 5, Gear_Pack 5, Gear_Rifle 5 (4 hull + lens detail).
The rifle is slung vertically on the right side of the pack as in Drive Ref
roger-night-raid-ref-sheet.webp section 06 Raider C - Rifle.
"""
ATLAS = 1024
INK_T = 0.012
FPS = 30

# (name, group, size (sx,sy,sz), pos (x,y,z), bones, hull, tile_px, preset, mirror_of)
PARTS = [
    # ---------------- RaiderNightC_Body (18 rows, 2680 tris) ----------------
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
    ("Mits_L", "Body", (0.09, 0.15, 0.06), (-0.30, 0.87, 0.02), {"hand.L": 1.0}, True, 112, "default", None),
    ("Mits_R", "Body", (0.09, 0.15, 0.06), (0.30, 0.87, 0.02), {"hand.R": 1.0}, True, 112, "default", "Mits_L"),
    ("Jacket_Body", "Body", (0.47, 0.54, 0.26), (0.0, 1.22, 0.06), {"spine": 0.5, "chest": 0.5}, True, 256, "default", None),
    ("Jacket_Hem", "Body", (0.46, 0.12, 0.26), (0.0, 0.90, 0.06), {"hips": 0.6, "spine": 0.4}, True, 96, "default", None),
    ("Jacket_Sleeve_Upper_L", "Body", (0.16, 0.32, 0.13), (-0.29, 1.30, 0.02), {"upper_arm.L": 1.0}, True, 128, "default", None),
    ("Jacket_Sleeve_Upper_R", "Body", (0.16, 0.32, 0.13), (0.29, 1.30, 0.02), {"upper_arm.R": 1.0}, True, 128, "default", "Jacket_Sleeve_Upper_L"),
    ("Jacket_Sleeve_Fore_L", "Body", (0.12, 0.28, 0.11), (-0.28, 1.00, 0.02), {"lower_arm.L": 1.0}, True, 128, "default", None),
    ("Jacket_Sleeve_Fore_R", "Body", (0.12, 0.28, 0.11), (0.28, 1.00, 0.02), {"lower_arm.R": 1.0}, True, 128, "default", "Jacket_Sleeve_Fore_L"),
    # ---------------- RaiderNightC_Gear_Hood (5 rows, 264 tris) ----------------
    # Hood_Crown is the cap crown + flat front brim as one part (custom mesh).
    ("Hood_Crown", "Gear_Hood", (0.25, 0.16, 0.30), (0.0, 1.78, -0.01), {"head": 1.0}, True, 192, "default", None),
    ("Hood_Collar", "Gear_Hood", (0.30, 0.16, 0.26), (0.0, 1.60, 0.05), {"chest": 0.5, "neck": 0.5}, True, 96, "default", None),
    ("Mask_Face", "Gear_Hood", (0.17, 0.16, 0.04), (0.0, 1.565, -0.11), {"head": 1.0}, True, 96, "default", None),
    ("Mask_Strap_L", "Gear_Hood", (0.03, 0.04, 0.22), (-0.075, 1.60, 0.0), {"head": 1.0}, True, 64, "default", None),
    ("Mask_Strap_R", "Gear_Hood", (0.03, 0.04, 0.22), (0.075, 1.60, 0.0), {"head": 1.0}, True, 64, "default", "Mask_Strap_L"),
    # ---------------- RaiderNightC_Gear_Pack (5 rows, 352 tris) ----------------
    ("Pack_Body", "Gear_Pack", (0.34, 0.44, 0.22), (0.0, 1.22, 0.29), {"chest": 0.8, "spine": 0.2}, True, 192, "default", None),
    ("Pack_Straps_L", "Gear_Pack", (0.05, 0.42, 0.065), (-0.13, 1.25, -0.1425), {"chest": 1.0}, True, 96, "default", None),
    ("Pack_Straps_R", "Gear_Pack", (0.05, 0.42, 0.065), (0.13, 1.25, -0.1425), {"chest": 1.0}, True, 96, "default", "Pack_Straps_L"),
    ("Strap_Buckle_1", "Gear_Pack", (0.04, 0.05, 0.03), (-0.13, 1.34, -0.175), {"chest": 1.0}, True, 64, "default", None),
    ("Strap_Buckle_2", "Gear_Pack", (0.04, 0.05, 0.03), (0.13, 1.34, -0.175), {"chest": 1.0}, True, 64, "default", "Strap_Buckle_1"),
    # ---------------- RaiderNightC_Gear_Rifle (5 rows, 240 tris; 216 hull + 24 detail) ----------------
    ("R_Butt_Stock", "Gear_Rifle", (0.055, 0.30, 0.09), (0.205, 1.11, 0.375), {"chest": 0.7, "spine": 0.3}, True, 96, "default", None),
    ("R_Receiver", "Gear_Rifle", (0.05, 0.28, 0.07), (0.205, 1.40, 0.38), {"chest": 0.7, "spine": 0.3}, True, 96, "default", None),
    ("R_Scope", "Gear_Rifle", (0.046, 0.23, 0.046), (0.247, 1.44, 0.38), {"chest": 0.7, "spine": 0.3}, True, 96, "default", None),
    ("R_Barrel", "Gear_Rifle", (0.032, 0.32, 0.032), (0.208, 1.70, 0.385), {"chest": 0.7, "spine": 0.3}, True, 64, "default", None),
    ("R_Scope_Lens", "Gear_Rifle", (0.032, 0.012, 0.032), (0.247, 1.561, 0.38), {"chest": 0.7, "spine": 0.3}, False, 64, "default", None),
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
    "Jacket_Body": 320, "Jacket_Hem": 48,
    "Jacket_Sleeve_Upper_L": 120, "Jacket_Sleeve_Upper_R": 120,
    "Jacket_Sleeve_Fore_L": 110, "Jacket_Sleeve_Fore_R": 110,
    "Hood_Crown": 132, "Hood_Collar": 48, "Mask_Face": 36,
    "Mask_Strap_L": 24, "Mask_Strap_R": 24,
    "Pack_Body": 240, "Pack_Straps_L": 32, "Pack_Straps_R": 32,
    "Strap_Buckle_1": 24, "Strap_Buckle_2": 24,
    "R_Butt_Stock": 48, "R_Receiver": 56, "R_Scope": 48,
    "R_Barrel": 64, "R_Scope_Lens": 24,
}
GROUP_TRIS = {"Body": 2680, "Gear_Hood": 264, "Gear_Pack": 352, "Gear_Rifle": 240}

# ------------------------------------------------------------ uv rects ----
# Fractional rects (x0, y0, x1, y1) in PIL/top-left tile coordinates.
# Per-tile 2x2 quadrants for side faces plus top + bottom strips at v 0.93-0.99.
PRESETS = {
    "default": {
        "front": (0.02, 0.02, 0.46, 0.44), "back": (0.54, 0.02, 0.98, 0.44),
        "left": (0.02, 0.48, 0.46, 0.90), "right": (0.54, 0.48, 0.98, 0.90),
        "top": (0.02, 0.93, 0.48, 0.99), "bottom": (0.52, 0.93, 0.98, 0.99),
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
UV_SWAP_BY_NAME = {p[0]: {} for p in PARTS}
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


# group per mesh node for the GLB export (4 painted meshes + ink = 5 draws)
EXPORT_GROUPS = ["Body", "Gear_Hood", "Gear_Pack", "Gear_Rifle"]
