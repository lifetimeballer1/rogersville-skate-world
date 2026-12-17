"""Shared layout for the weapon-kitchen-knife rebuild (spec models/specs/weapon-kitchen-knife.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_weapon_kitchen_knife.py (inside Blender).
"""
ATLAS = 1024
INK_T = 0.004
CLASS = "item"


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
    if k == 8:
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.6, 0.0), (c - half * 0.2, 0.0),
                (c + half * 0.2, 0.0), (c + half * 0.6, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    raise ValueError(k)


# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
# kinds: prism (axis z/y, prof oct/rect/knife; style cyl = u along z, v around the section;
#               style blade = box projection: u across the blade (0 = edge, 1 = spine), v along;
#               style rivet = box projection over the tile)
PARTS = [
    # ---------------- WeaponKitchenKnife_Paint (8 parts, 300 tris) ----------------
    ("Blade", "Paint", (0.045, 0.012, 0.145), (0.0, 0.008, -0.058), "#B4B2A6", 60, "prism",
     dict(axis="z", prof="knife", c=0.0015, rings=mk_rings(-0.058, 0.0725, 0.003, 8), cap="flat", style="blade")),
    ("Blade_Heel", "Paint", (0.03, 0.014, 0.03), (0.0, 0.008, 0.005), "#B4B2A6", 32, "prism",
     dict(axis="z", prof="oct", c=0.003, rings=mk_rings(0.005, 0.015, 0.0, 2), cap="fan", style="cyl")),
    ("Bolster", "Paint", (0.032, 0.02, 0.02), (0.0, 0.01, 0.017), "#6B6F6A", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.017, 0.01, 0.003, 5), cap="flat", style="cyl")),
    ("Handle", "Paint", (0.032, 0.022, 0.115), (0.0, 0.014, 0.072), "#2E2E2C", 64, "prism",
     dict(axis="z", prof="oct", c=0.008, rings=mk_rings(0.072, 0.0575, 0.004, 4), cap="fan", style="cyl")),
    ("Rivet_1", "Paint", (0.012, 0.028, 0.012), (0.0, 0.014, 0.04), "#B4B2A6", 24, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(0.014, 0.014, 0.002, 3), cap="fan", style="rivet")),
    ("Rivet_2", "Paint", (0.012, 0.028, 0.012), (0.0, 0.014, 0.075), "#B4B2A6", 24, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(0.014, 0.014, 0.002, 3), cap="fan", style="rivet")),
    ("Rivet_3", "Paint", (0.012, 0.028, 0.012), (0.0, 0.014, 0.11), "#B4B2A6", 24, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(0.014, 0.014, 0.002, 3), cap="fan", style="rivet")),
    ("Handle_Cap", "Paint", (0.034, 0.024, 0.012), (0.0, 0.014, 0.124), "#2E2E2C", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.124, 0.006, 0.002, 5), cap="flat", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 8 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "WeaponKitchenKnife_Paint"}

TILE_PX = {
    "Blade": 512,
    "Handle": 256,
    "Blade_Heel": 128, "Bolster": 128, "Handle_Cap": 128,
    "Rivet_1": 64, "Rivet_2": 64, "Rivet_3": 64,
}


def tile_rects():
    """Shelf-pack the 8 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
