"""Shared layout for the weapon-crowbar rebuild (spec models/specs/weapon-crowbar.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_weapon_crowbar.py (inside Blender).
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
# kinds: prism (axis z, prof oct/rect, style cyl = u along z, v around the section)
PARTS = [
    # ---------------- WeaponCrowbar_Paint (7 parts, 312 tris) ----------------
    ("Shaft", "Paint", (0.032, 0.032, 0.44), (0.0, 0.016, 0.04), "#A6512A", 64, "prism",
     dict(axis="z", prof="oct", c=0.006, rings=mk_rings(0.04, 0.22, 0.003, 4), cap="fan", style="cyl")),
    ("Grip_Section", "Paint", (0.036, 0.036, 0.16), (0.0, 0.018, 0.18), "#2E2E2C", 48, "prism",
     dict(axis="z", prof="oct", c=0.007, rings=mk_rings(0.18, 0.08, 0.004, 3), cap="fan", style="cyl")),
    ("Tip_Pivot", "Paint", (0.05, 0.036, 0.05), (0.0, 0.018, -0.195), "#56606A", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.195, 0.025, 0.004, 5), cap="flat", style="cyl")),
    ("Tip_Chisel", "Paint", (0.1, 0.02, 0.1), (0.0, 0.018, -0.24), "#56606A", 48, "prism",
     dict(axis="z", prof="oct", c=0.006, rings=mk_rings(-0.24, 0.05, 0.004, 3), cap="fan", style="cyl")),
    ("Tip_Fork_A", "Paint", (0.026, 0.02, 0.09), (-0.03, 0.018, -0.255), "#56606A", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.255, 0.045, 0.003, 5), cap="flat", style="cyl")),
    ("Tip_Fork_B", "Paint", (0.026, 0.02, 0.09), (0.03, 0.018, -0.255), "#56606A", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.255, 0.045, 0.003, 5), cap="flat", style="cyl")),
    ("Pry_Flat", "Paint", (0.06, 0.028, 0.1), (0.0, 0.026, 0.25), "#6E3320", 44, "prism",
     dict(axis="z", prof="oct", c=0.008, rings=mk_rings(0.25, 0.05, 0.004, 3), cap="flat", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 7 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "WeaponCrowbar_Paint"}

TILE_PX = {
    "Shaft": 512,
    "Grip_Section": 256, "Tip_Chisel": 256, "Pry_Flat": 256,
    "Tip_Pivot": 128,
    "Tip_Fork_A": 64, "Tip_Fork_B": 64,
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
