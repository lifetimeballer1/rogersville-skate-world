"""Shared layout for the tool-multi-tool rebuild (spec models/specs/tool-multi-tool.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_tool_multi_tool.py (inside Blender).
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
# kinds: prism (axis x/y/z, prof rect/oct/dodec; style cyl = u along z, v around the section;
#        style box = box projection on every face)
PARTS = [
    # ---------------- ToolMultiTool_Paint (8 parts, 320 tris; Tool_Stack is detail) ----------------
    # Spec per-part tris: 56/56/36/40/40/40/20/32 = 320 (ink 320 - 36 stack = 284).
    # Closed 8-sided prisms can only give 16k (fan caps) or 16k-4 (flat caps) tris, so the
    # handles use oct 4 rings flat (60 each, spec 56) and Plier_Pivot uses oct along Y, 2 rings,
    # fan caps (32, spec 40); the other 6 parts hit their table counts. Paint total 320.
    ("Handle_L", "Paint", (0.018, 0.022, 0.07), (-0.011, 0.011, 0.02), "#2E2E2C", 60, "prism",
     dict(axis="z", prof="oct", c=0.004, rings=mk_rings(0.02, 0.035, 0.003, 4),
          scale=[(0.88, 0.86), (1.0, 1.0), (1.0, 1.0), (0.88, 0.86)], cap="flat", style="cyl")),
    ("Handle_R", "Paint", (0.018, 0.022, 0.07), (0.011, 0.011, 0.02), "#2E2E2C", 60, "prism",
     dict(axis="z", prof="oct", c=0.004, rings=mk_rings(0.02, 0.035, 0.003, 4),
          scale=[(0.88, 0.86), (1.0, 1.0), (1.0, 1.0), (0.88, 0.86)], cap="flat", style="cyl")),
    ("Tool_Stack", "Paint", (0.008, 0.016, 0.06), (0.0, 0.011, 0.02), "#6B6F6A", 36, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.02, 0.03, 0.0015, 5), cap="flat", style="box")),
    ("Plier_Pivot", "Paint", (0.016, 0.024, 0.016), (0.0, 0.012, -0.015), "#56606A", 32, "prism",
     dict(axis="y", prof="oct", c=0.004, rings=mk_rings(0.012, 0.012, 0.0, 2), cap="fan", style="box")),
    ("Plier_Upper", "Paint", (0.022, 0.014, 0.04), (-0.008, 0.015, -0.035), "#8C949C", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.035, 0.02, 0.003, 5),
          scale=[(0.62, 0.66), (0.78, 0.80), (0.94, 0.96), (1.0, 1.0), (0.88, 0.90)], cap="fan", style="cyl")),
    ("Plier_Lower", "Paint", (0.022, 0.014, 0.04), (0.008, 0.009, -0.035), "#8C949C", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.035, 0.02, 0.003, 5),
          scale=[(0.62, 0.66), (0.78, 0.80), (0.94, 0.96), (1.0, 1.0), (0.88, 0.90)], cap="fan", style="cyl")),
    ("Plier_Jaw_Tip", "Paint", (0.03, 0.012, 0.012), (0.0, 0.015, -0.049), "#8C949C", 20, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.049, 0.006, 0.0, 3),
          scale=[(0.92, 0.86), (1.0, 1.0), (0.84, 0.80)], cap="flat", style="cyl")),
    ("Lanyard_Loop", "Paint", (0.016, 0.022, 0.012), (0.0, 0.012, 0.049), "#8C949C", 32, "prism",
     dict(axis="z", prof="oct", c=0.004, rings=mk_rings(0.049, 0.006, 0.0, 2), cap="fan", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = ["Tool_Stack"]
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 7 hull, 1 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "ToolMultiTool_Paint"}

TILE_PX = {
    "Handle_L": 256, "Handle_R": 256,
    "Tool_Stack": 128, "Plier_Pivot": 128, "Plier_Upper": 128, "Plier_Lower": 128,
    "Plier_Jaw_Tip": 128, "Lanyard_Loop": 128,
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
