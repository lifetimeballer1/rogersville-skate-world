"""Shared layout for hollow-swarm (spec models/specs/hollow-swarm.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.

Used by paint_atlas.py (system Python) and build_hollow_swarm.py (inside Blender).
"""
ATLAS = 1024
INK_T = 0.012
FPS = 30

# (name, group, size (sx,sy,sz), pos (x,y,z), bones, hull, tile_px, preset, mirror_of)
PARTS = [
    # ---------------- HollowSwarm_Body (21 rows, 3092 tris) ----------------
    ("Head", "Body", (0.19, 0.24, 0.21), (0.0, 1.74, -0.08), {"head": 1.0}, True, 208, "default", None),
    ("Hair", "Body", (0.20, 0.12, 0.21), (0.0, 1.89, -0.05), {"head": 1.0}, True, 160, "default", None),
    ("Neck", "Body", (0.11, 0.10, 0.11), (0.0, 1.61, -0.03), {"neck": 0.5, "head": 0.5}, True, 64, "default", None),
    ("Shirt_Torso", "Body", (0.42, 0.50, 0.25), (0.0, 1.35, -0.02), {"spine": 0.4, "chest": 0.6}, True, 224, "default", None),
    ("Shirt_Tatter_Hem", "Body", (0.44, 0.06, 0.26), (0.0, 1.10, -0.02), {"spine": 1.0}, True, 64, "default", None),
    ("Vest_Body", "Body", (0.46, 0.46, 0.29), (0.0, 1.36, -0.015), {"spine": 0.4, "chest": 0.6}, True, 256, "default", None),
    ("Vest_Lapel_L", "Body", (0.09, 0.30, 0.032), (-0.11, 1.42, -0.176), {"chest": 1.0}, True, 64, "default", None),
    ("Vest_Lapel_R", "Body", (0.09, 0.30, 0.032), (0.11, 1.42, -0.176), {"chest": 1.0}, True, 64, "default", "Vest_Lapel_L"),
    ("UpperArm_L", "Body", (0.10, 0.32, 0.11), (-0.30, 1.44, -0.02), {"upper_arm.L": 1.0}, True, 128, "default", None),
    ("UpperArm_R", "Body", (0.10, 0.32, 0.11), (0.30, 1.44, -0.02), {"upper_arm.R": 1.0}, True, 128, "default", "UpperArm_L"),
    ("ForeArm_L", "Body", (0.085, 0.30, 0.09), (-0.30, 1.12, -0.06), {"lower_arm.L": 1.0}, True, 128, "default", None),
    ("ForeArm_R", "Body", (0.085, 0.30, 0.09), (0.30, 1.12, -0.06), {"lower_arm.R": 1.0}, True, 128, "default", "ForeArm_L"),
    ("Hand_L", "Body", (0.085, 0.17, 0.05), (-0.30, 0.94, -0.09), {"hand.L": 1.0}, True, 112, "default", None),
    ("Hand_R", "Body", (0.085, 0.17, 0.05), (0.30, 0.94, -0.09), {"hand.R": 1.0}, True, 112, "default", "Hand_L"),
    ("Trousers_Waist", "Body", (0.38, 0.18, 0.24), (0.0, 1.02, 0.0), {"hips": 1.0}, True, 160, "default", None),
    ("Thigh_L", "Body", (0.15, 0.44, 0.16), (-0.105, 0.76, 0.0), {"upper_leg.L": 1.0}, True, 160, "default", None),
    ("Thigh_R", "Body", (0.15, 0.44, 0.16), (0.105, 0.76, 0.0), {"upper_leg.R": 1.0}, True, 160, "default", "Thigh_L"),
    ("Shin_L", "Body", (0.12, 0.40, 0.13), (-0.105, 0.34, 0.0), {"lower_leg.L": 1.0}, True, 128, "default", None),
    ("Shin_R", "Body", (0.12, 0.40, 0.13), (0.105, 0.34, 0.0), {"lower_leg.R": 1.0}, True, 128, "default", "Shin_L"),
    ("Boot_L", "Body", (0.12, 0.16, 0.28), (-0.105, 0.08, -0.06), {"foot.L": 1.0}, True, 176, "default", None),
    ("Boot_R", "Body", (0.12, 0.16, 0.28), (0.105, 0.08, -0.06), {"foot.R": 1.0}, True, 176, "default", "Boot_L"),
    # ---------------- HollowSwarm_Gear_Belt (3 rows, 100 tris) ----------------
    ("Belt", "Gear_Belt", (0.40, 0.06, 0.26), (0.0, 1.02, 0.0), {"hips": 1.0}, True, 160, "default", None),
    ("Buckle", "Gear_Belt", (0.07, 0.08, 0.03), (0.0, 1.02, -0.14), {"hips": 1.0}, True, 64, "default", None),
    ("Key_Ring", "Gear_Belt", (0.03, 0.06, 0.03), (0.14, 0.965, -0.125), {"hips": 1.0}, True, 64, "default", None),
    # ---------------- HollowSwarm_Gear_Lanyard (3 rows, 104 tris) ----------------
    ("Lanyard_Cord_L", "Gear_Lanyard", (0.03, 0.34, 0.03), (-0.07, 1.42, -0.195), {"chest": 1.0}, True, 96, "default", None),
    ("Lanyard_Cord_R", "Gear_Lanyard", (0.03, 0.34, 0.03), (0.07, 1.42, -0.195), {"chest": 1.0}, True, 96, "default", "Lanyard_Cord_L"),
    ("ID_Card", "Gear_Lanyard", (0.07, 0.10, 0.03), (0.0, 1.22, -0.20), {"chest": 1.0}, True, 96, "default", None),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
HULL_PARTS = [p[0] for p in PARTS if p[5]]
DETAIL_PARTS = [p[0] for p in PARTS if not p[5]]
MESH_GROUPS = {}
for _p in PARTS:
    MESH_GROUPS.setdefault(_p[1], []).append(_p[0])

TRIS = {
    "Head": 320, "Hair": 140, "Neck": 56, "Shirt_Torso": 420, "Shirt_Tatter_Hem": 32,
    "Vest_Body": 260, "Vest_Lapel_L": 32, "Vest_Lapel_R": 32,
    "UpperArm_L": 110, "UpperArm_R": 110, "ForeArm_L": 110, "ForeArm_R": 110,
    "Hand_L": 120, "Hand_R": 120, "Trousers_Waist": 180,
    "Thigh_L": 150, "Thigh_R": 150, "Shin_L": 150, "Shin_R": 150,
    "Boot_L": 170, "Boot_R": 170,
    "Belt": 48, "Buckle": 24, "Key_Ring": 28,
    "Lanyard_Cord_L": 36, "Lanyard_Cord_R": 36, "ID_Card": 32,
}
GROUP_TRIS = {"Body": 3092, "Gear_Belt": 100, "Gear_Lanyard": 104}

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
EXPORT_GROUPS = ["Body", "Gear_Belt", "Gear_Lanyard"]
