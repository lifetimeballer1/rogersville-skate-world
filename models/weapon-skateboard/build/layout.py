"""Shared layout for the weapon-skateboard rebuild (spec models/specs/weapon-skateboard.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_weapon_skateboard.py (inside Blender).
"""
ATLAS = 1024
INK_T = 0.004
CLASS = "item"

# No animated nodes: plain static item, no empties (spec: grip point is a number).
ORIGINS = {}


def mk_rings(c, half, ins, k):
    """k rings along an axis: chamfered end rings (inset) + full rings."""
    if k == 2:
        return [(c - half, 0.0), (c + half, 0.0)]
    if k == 3:
        return [(c - half, ins), (c, 0.0), (c + half, ins)]
    if k == 4:
        return [(c - half, ins), (c - half + ins, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    raise ValueError(k)


# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
# kinds: prism, deck
PARTS = [
    # ---------------- WeaponSkateboard_Paint (12 parts, 528 tris) ----------------
    ("Deck", "Paint", (0.21, 0.014, 0.8), (0.0, 0.103, 0.0), "#8A9A84", 60, "deck",
     dict(m=4, ins=0.003, style="deck")),
    ("Grip_Patch", "Paint", (0.14, 0.01, 0.2), (0.02, 0.115, 0.22), "#1E1E1C", 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.22, 0.10, 0.0, 2), cap="flat", style="grip_patch")),
    ("Truck_F_Base", "Paint", (0.07, 0.05, 0.08), (0.0, 0.071, -0.26), "#8C949C", 28, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.26, 0.04, 0.008, 4), cap="flat", style="truck_base")),
    ("Truck_F_Hanger", "Paint", (0.1, 0.026, 0.05), (0.0, 0.06, -0.26), "#56606A", 28, "prism",
     dict(axis="x", prof="oct", c=0.006, rings=mk_rings(0.0, 0.05, 0.0, 2), cap="flat", style="truck_hanger")),
    ("Truck_F_Axle", "Paint", (0.18, 0.022, 0.022), (0.0, 0.035, -0.26), "#56606A", 28, "prism",
     dict(axis="x", prof="oct", c=0.004, rings=mk_rings(0.0, 0.09, 0.0, 2), cap="flat", style="truck_axle")),
    ("Truck_R_Base", "Paint", (0.07, 0.05, 0.08), (0.0, 0.071, 0.26), "#8C949C", 28, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.26, 0.04, 0.008, 4), cap="flat", style="truck_base")),
    ("Truck_R_Hanger", "Paint", (0.1, 0.026, 0.05), (0.0, 0.06, 0.26), "#56606A", 28, "prism",
     dict(axis="x", prof="oct", c=0.006, rings=mk_rings(0.0, 0.05, 0.0, 2), cap="flat", style="truck_hanger")),
    ("Truck_R_Axle", "Paint", (0.18, 0.022, 0.022), (0.0, 0.035, 0.26), "#56606A", 28, "prism",
     dict(axis="x", prof="oct", c=0.004, rings=mk_rings(0.0, 0.09, 0.0, 2), cap="flat", style="truck_axle")),
    ("Wheel_FL", "Paint", (0.036, 0.072, 0.072), (-0.085, 0.036, -0.26), "#C8B48A", 72, "prism",
     dict(axis="x", prof="dodec", c=0.0, rings=mk_rings(-0.085, 0.018, 0.004, 3), cap="fan", style="wheel")),
    ("Wheel_FR", "Paint", (0.036, 0.072, 0.072), (0.085, 0.036, -0.26), "#C8B48A", 72, "prism",
     dict(axis="x", prof="dodec", c=0.0, rings=mk_rings(0.085, 0.018, 0.004, 3), cap="fan", style="wheel")),
    ("Wheel_RL", "Paint", (0.036, 0.072, 0.072), (-0.085, 0.036, 0.26), "#C8B48A", 72, "prism",
     dict(axis="x", prof="dodec", c=0.0, rings=mk_rings(-0.085, 0.018, 0.004, 3), cap="fan", style="wheel")),
    ("Wheel_RR", "Paint", (0.036, 0.072, 0.072), (0.085, 0.036, 0.26), "#C8B48A", 72, "prism",
     dict(axis="x", prof="dodec", c=0.0, rings=mk_rings(0.085, 0.018, 0.004, 3), cap="fan", style="wheel")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = ["Grip_Patch"]
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 11 hull, 1 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "WeaponSkateboard_Paint"}

TILE_PX = {
    "Deck": 256,
    "Grip_Patch": 128, "Wheel_FL": 128, "Wheel_FR": 128, "Wheel_RL": 128, "Wheel_RR": 128,
    "Truck_F_Base": 96, "Truck_F_Hanger": 96, "Truck_F_Axle": 96,
    "Truck_R_Base": 96, "Truck_R_Hanger": 96, "Truck_R_Axle": 96,
}


def tile_rects():
    """Shelf-pack the 12 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "detail", len(DETAIL_PARTS))
    print("hull tris", sum(p[5] for p in PARTS if p[0] in HULL_PARTS))
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
