"""Shared layout for the weapon-bat rebuild (spec models/specs/weapon-bat.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_weapon_bat.py (inside Blender).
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
# kinds: prism (axis z, prof dodec/oct; style cyl = u along z, v around the section)
PARTS = [
    # ---------------- WeaponBat_Paint (6 parts, 328 tris) ----------------
    # Spec per-part tris: 88/60/60/48/28/44. Closed 12-sided prisms can only give
    # 24k (fan caps) or 24k-4 (flat caps), so Barrel = dodec 4 rings flat (92) and
    # Taper = dodec 3 rings flat (68); Handle = oct 3 rings fan (48) keeps the
    # paint total at the spec 328 (92+68+48+48+28+44).
    ("Barrel", "Paint", (0.07, 0.07, 0.36), (0.0, 0.035, -0.21), "#B98854", 92, "prism",
     dict(axis="z", prof="dodec", c=0.0, rings=mk_rings(-0.21, 0.18, 0.006, 4), cap="flat", style="cyl")),
    ("Taper", "Paint", (0.044, 0.044, 0.14), (0.0, 0.035, 0.01), "#907060", 68, "prism",
     dict(axis="z", prof="dodec", c=0.0, rings=mk_rings(0.01, 0.07, 0.004, 3), cap="flat", style="cyl")),
    ("Handle", "Paint", (0.03, 0.03, 0.3), (0.0, 0.035, 0.22), "#907060", 48, "prism",
     dict(axis="z", prof="oct", c=0.005, rings=mk_rings(0.22, 0.15, 0.003, 3), cap="fan", style="cyl")),
    ("Grip_Tape", "Paint", (0.034, 0.034, 0.12), (0.0, 0.035, 0.23), "#2E2E2C", 48, "prism",
     dict(axis="z", prof="oct", c=0.006, rings=mk_rings(0.23, 0.06, 0.004, 3), cap="fan", style="cyl")),
    ("Tape_Wrap_B", "Paint", (0.036, 0.036, 0.03), (0.0, 0.035, 0.31), "#2E2E2C", 28, "prism",
     dict(axis="z", prof="oct", c=0.006, rings=mk_rings(0.31, 0.015, 0.0, 2), cap="flat", style="cyl")),
    ("Knob", "Paint", (0.044, 0.044, 0.024), (0.0, 0.035, 0.378), "#8B6E4E", 44, "prism",
     dict(axis="z", prof="oct", c=0.008, rings=mk_rings(0.378, 0.012, 0.003, 3), cap="flat", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 6 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "WeaponBat_Paint"}

TILE_PX = {
    "Barrel": 512,
    "Handle": 256, "Taper": 256,
    "Grip_Tape": 128, "Knob": 128, "Tape_Wrap_B": 128,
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
