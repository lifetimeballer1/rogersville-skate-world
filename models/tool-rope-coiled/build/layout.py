"""Shared layout for the tool-rope-coiled rebuild (spec models/specs/tool-rope-coiled.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_tool_rope_coiled.py (inside Blender).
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
# kinds: torus (flat ring in the XZ plane: n major x m minor segments; u around the ring,
#        v around the tube), prism (axis x/y/z, prof rect/oct/dodec/c24; style cyl = unwrap,
#        style box = box projection)
PARTS = [
    # ---------------- ToolRopeCoiled_Paint (7 parts, 388 tris; all 7 hull) ----------------
    # Spec per-part tris: 72/72/72/56/44/40/32 = 388 (ink 388).
    # Torus grids (2nm tris) and closed prism counts (16k / 16k-4, 8k / 8k-4) cannot give the
    # 72/56 torus rows, so the spec shapes are kept and counts chosen to match the spec budget:
    # the 3 loops and Wrap_Mid are torus 8 major x 4 minor (64 each), Tie_Band rect 6 rings flat
    # 44, Loose_End oct 3 rings flat 44, Fray_Tip oct 3 rings flat 44 -> paint 388, ink 388.
    ("Loop_Big_A", "Paint", (0.194, 0.024, 0.194), (-0.007, 0.016, 0.0), "#B59E78", 64, "torus",
     dict(n=8, m=4)),
    ("Loop_Big_B", "Paint", (0.194, 0.024, 0.194), (-0.007, 0.042, 0.0), "#A58E68", 64, "torus",
     dict(n=8, m=4)),
    ("Loop_Big_C", "Paint", (0.194, 0.024, 0.194), (-0.007, 0.056, 0.0), "#B59E78", 64, "torus",
     dict(n=8, m=4)),
    ("Wrap_Mid", "Paint", (0.074, 0.024, 0.074), (-0.007, 0.034, 0.0), "#8B7452", 64, "torus",
     dict(n=8, m=4)),
    ("Tie_Band", "Paint", (0.036, 0.062, 0.05), (0.038, 0.031, 0.0), "#6B4630", 44, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.038, 0.018, 0.004, 6),
          scale=[(0.86, 0.86), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0), (1.0, 1.0), (0.86, 0.86)],
          cap="flat", style="box")),
    ("Loose_End", "Paint", (0.09, 0.022, 0.022), (0.058, 0.016, 0.0), "#B59E78", 44, "prism",
     dict(axis="x", prof="oct", c=0.004, rings=mk_rings(0.058, 0.045, 0.002, 3), cap="flat", style="cyl")),
    ("Fray_Tip", "Paint", (0.03, 0.03, 0.03), (0.088, 0.016, 0.0), "#D6C3A3", 44, "prism",
     dict(axis="x", prof="oct", c=0.004, rings=mk_rings(0.088, 0.015, 0.0, 3),
          scale=[(0.62, 0.62), (1.0, 1.0), (0.78, 0.78)], cap="flat", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 7 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "ToolRopeCoiled_Paint"}

TILE_PX = {
    "Loop_Big_A": 256, "Loop_Big_B": 256, "Loop_Big_C": 256,
    "Wrap_Mid": 128, "Tie_Band": 128, "Loose_End": 128, "Fray_Tip": 128,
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
