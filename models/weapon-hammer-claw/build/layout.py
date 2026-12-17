"""Shared layout for the weapon-hammer-claw rebuild (spec models/specs/weapon-hammer-claw.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_weapon_hammer_claw.py (inside Blender).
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
    raise ValueError(k)


# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
# kinds: prism (axis z or x, prof oct/rect, style cyl = u along the axis, v around the section)
PARTS = [
    # ---------------- WeaponHammerClaw_Paint (6 parts, 308 tris) ----------------
    ("Handle", "Paint", (0.034, 0.034, 0.27), (0.0, 0.025, 0.03), "#8B6E4E", 64, "prism",
     dict(axis="z", prof="oct", c=0.006, rings=mk_rings(0.03, 0.135, 0.003, 4), cap="fan", style="cyl")),
    ("Handle_Tape", "Paint", (0.04, 0.04, 0.12), (0.0, 0.025, 0.09), "#6B4630", 48, "prism",
     dict(axis="z", prof="oct", c=0.007, rings=mk_rings(0.09, 0.06, 0.004, 3), cap="fan", style="cyl")),
    ("Handle_Knob", "Paint", (0.042, 0.042, 0.03), (0.0, 0.025, 0.15), "#8B6E4E", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.15, 0.015, 0.003, 5), cap="fan", style="cyl")),
    ("Head_Body", "Paint", (0.1, 0.05, 0.06), (0.0, 0.025, -0.135), "#56606A", 60, "prism",
     dict(axis="x", prof="oct", c=0.008, rings=mk_rings(0.0, 0.05, 0.004, 4), cap="flat", style="cyl")),
    ("Head_Face", "Paint", (0.04, 0.05, 0.05), (0.055, 0.025, -0.135), "#6B6F6A", 48, "prism",
     dict(axis="x", prof="oct", c=0.008, rings=mk_rings(0.055, 0.02, 0.003, 3), cap="fan", style="cyl")),
    ("Head_Claw", "Paint", (0.05, 0.04, 0.05), (-0.05, 0.025, -0.135), "#56606A", 48, "prism",
     dict(axis="x", prof="oct", c=0.007, rings=mk_rings(-0.05, 0.025, 0.003, 3), cap="fan", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 6 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "WeaponHammerClaw_Paint"}

TILE_PX = {
    "Handle": 512,
    "Handle_Tape": 256, "Head_Body": 256,
    "Handle_Knob": 128, "Head_Claw": 128, "Head_Face": 128,
}


def tile_rects():
    """Shelf-pack the 6 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
