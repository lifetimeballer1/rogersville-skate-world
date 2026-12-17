"""Shared layout for the tool-wrench-adjustable rebuild (spec models/specs/tool-wrench-adjustable.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_tool_wrench_adjustable.py (inside Blender).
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
# kinds: prism (axis z/x, prof oct/rect; style cyl = u along the axis, v around the section)
PARTS = [
    # ---------------- ToolWrenchAdjustable_Paint (7 parts, 324 tris) ----------------
    # Every part hits its spec tri count: 64/44/56/36/40/40/44 = 324.
    ("Handle", "Paint", (0.024, 0.014, 0.16), (0.0, 0.007, 0.02), "#8C949C", 64, "prism",
     dict(axis="z", prof="oct", c=0.004, rings=mk_rings(0.02, 0.08, 0.003, 4), cap="fan", style="cyl")),
    ("Handle_End", "Paint", (0.032, 0.016, 0.04), (0.0, 0.008, 0.08), "#6B6F6A", 44, "prism",
     dict(axis="z", prof="oct", c=0.006, rings=mk_rings(0.08, 0.02, 0.003, 3), cap="flat", style="cyl")),
    ("Head_Body", "Paint", (0.05, 0.016, 0.05), (0.0, 0.008, -0.055), "#8C949C", 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.055, 0.025, 0.004, 7), cap="fan", style="cyl")),
    ("Head_Neck", "Paint", (0.036, 0.016, 0.024), (0.0, 0.008, -0.02), "#8C949C", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.02, 0.012, 0.003, 5), cap="flat", style="cyl")),
    ("Jaw_Fixed", "Paint", (0.02, 0.016, 0.045), (-0.025, 0.008, -0.077), "#6B6F6A", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.077, 0.0225, 0.003, 5), cap="fan", style="cyl")),
    ("Jaw_Slide", "Paint", (0.02, 0.016, 0.035), (0.025, 0.008, -0.077), "#6B6F6A", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.077, 0.0175, 0.003, 5), cap="fan", style="cyl")),
    ("Adjust_Wheel", "Paint", (0.024, 0.016, 0.016), (-0.015, 0.008, -0.04), "#56606A", 44, "prism",
     dict(axis="x", prof="oct", c=0.004, rings=mk_rings(-0.015, 0.012, 0.003, 3), cap="flat", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 7 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "ToolWrenchAdjustable_Paint"}

TILE_PX = {
    "Handle": 512,
    "Head_Body": 256,
    "Handle_End": 128, "Head_Neck": 128, "Jaw_Fixed": 128, "Jaw_Slide": 128, "Adjust_Wheel": 128,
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
