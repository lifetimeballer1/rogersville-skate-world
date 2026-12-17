"""Shared layout for the weapon-hatchet rebuild (spec models/specs/weapon-hatchet.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_weapon_hatchet.py (inside Blender).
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
    if k == 6:
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.33, 0.0),
                (c + half * 0.33, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    if k == 7:
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.5, 0.0), (c, 0.0),
                (c + half * 0.5, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    raise ValueError(k)


# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
# kinds: prism (axis z, prof oct/rect/wedge; style cyl = u along z, v around the section;
#               style blade = box projection: u across the blade, v along the edge)
PARTS = [
    # ---------------- WeaponHatchet_Paint (7 parts, 336 tris) ----------------
    ("Handle", "Paint", (0.036, 0.032, 0.42), (0.0, 0.018, 0.015), "#B98854", 60, "prism",
     dict(axis="z", prof="oct", c=0.006, rings=mk_rings(0.015, 0.21, 0.003, 4), cap="flat", style="cyl")),
    ("Grip_Wrap", "Paint", (0.042, 0.038, 0.18), (0.0, 0.019, 0.11), "#6B4630", 48, "prism",
     dict(axis="z", prof="oct", c=0.007, rings=mk_rings(0.11, 0.09, 0.004, 3), cap="fan", style="cyl")),
    ("Handle_Swell", "Paint", (0.042, 0.036, 0.04), (0.0, 0.018, 0.205), "#B98854", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.205, 0.02, 0.003, 5), cap="flat", style="cyl")),
    ("Head_Eye", "Paint", (0.06, 0.04, 0.07), (-0.01, 0.02, -0.19), "#6B6F6A", 52, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.19, 0.035, 0.004, 7), cap="flat", style="cyl")),
    ("Head_Cheek", "Paint", (0.06, 0.032, 0.06), (0.01, 0.02, -0.19), "#56606A", 44, "prism",
     dict(axis="z", prof="oct", c=0.007, rings=mk_rings(-0.19, 0.03, 0.004, 3), cap="flat", style="cyl")),
    ("Blade", "Paint", (0.03, 0.038, 0.07), (0.055, 0.02, -0.19), "#8B939C", 52, "prism",
     dict(axis="z", prof="wedge", c=0.003, rings=mk_rings(-0.19, 0.035, 0.003, 7), cap="flat", style="blade")),
    ("Poll", "Paint", (0.03, 0.034, 0.05), (-0.055, 0.02, -0.19), "#6E3320", 44, "prism",
     dict(axis="z", prof="oct", c=0.006, rings=mk_rings(-0.19, 0.025, 0.003, 3), cap="flat", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 7 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "WeaponHatchet_Paint"}

TILE_PX = {
    "Handle": 512,
    "Blade": 256, "Grip_Wrap": 256,
    "Handle_Swell": 128, "Head_Cheek": 128, "Head_Eye": 128, "Poll": 128,
}


def tile_rects():
    """Shelf-pack the 7 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
