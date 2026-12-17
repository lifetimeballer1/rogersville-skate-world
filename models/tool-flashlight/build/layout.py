"""Shared layout for the tool-flashlight rebuild (spec models/specs/tool-flashlight.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_tool_flashlight.py (inside Blender).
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
# kinds: prism (axis z, prof dodec/oct/rect; style cyl = u along z, v around the section),
#        bipyramid (dodec ring at mid plane + two apex points: 2n tris, closed solid)
PARTS = [
    # ---------------- ToolFlashlight_Paint (7 parts, 308 tris; Lens is detail) ----------------
    # Spec per-part tris: 60/24/40/64/48/44/28 = 308 (ink 308 - 24 lens = 284).
    # Closed 12-sided prisms can only give 24k (fan caps) or 24k-4 (flat caps), so
    # Head = dodec 3 rings flat (68, spec 60) and Bezel = rect 4 rings fan (32, spec 40);
    # the other 5 parts hit their table counts. Paint total 308.
    ("Head", "Paint", (0.05, 0.05, 0.04), (0.0, 0.025, -0.055), "#4A4E32", 68, "prism",
     dict(axis="z", prof="dodec", c=0.0, rings=mk_rings(-0.055, 0.02, 0.004, 3), cap="flat", style="cyl")),
    ("Lens", "Paint", (0.044, 0.044, 0.008), (0.0, 0.025, -0.071), "#D6C3A3", 24, "bipyramid",
     dict(axis="z", prof="dodec", c=0.0)),
    ("Bezel", "Paint", (0.05, 0.012, 0.05), (0.0, 0.025, -0.043), "#2E2E2C", 32, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.043, 0.025, 0.003, 4), cap="fan", style="cyl")),
    ("Body", "Paint", (0.038, 0.038, 0.11), (0.0, 0.025, 0.01), "#5A5E3C", 64, "prism",
     dict(axis="z", prof="oct", c=0.008, rings=mk_rings(0.01, 0.055, 0.003, 4), cap="fan", style="cyl")),
    ("Grip_Ring", "Paint", (0.042, 0.042, 0.03), (0.0, 0.025, 0.02), "#2E2E2C", 48, "prism",
     dict(axis="z", prof="oct", c=0.008, rings=mk_rings(0.02, 0.015, 0.004, 3), cap="fan", style="cyl")),
    ("Tail_Cap", "Paint", (0.036, 0.036, 0.02), (0.0, 0.025, 0.065), "#2E2E2C", 44, "prism",
     dict(axis="z", prof="oct", c=0.007, rings=mk_rings(0.065, 0.01, 0.003, 3), cap="flat", style="cyl")),
    ("Tail_Switch", "Paint", (0.014, 0.014, 0.02), (0.0, 0.043, 0.065), "#6B6F6A", 28, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.065, 0.01, 0.002, 4), cap="flat", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = ["Lens"]
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 6 hull, 1 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "ToolFlashlight_Paint"}

TILE_PX = {
    "Body": 256, "Head": 256,
    "Bezel": 128, "Grip_Ring": 128, "Lens": 128, "Tail_Cap": 128,
    "Tail_Switch": 64,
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
