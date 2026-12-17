"""Shared layout for the tool-duct-tape rebuild (spec models/specs/tool-duct-tape.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_tool_duct_tape.py (inside Blender).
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
# kinds: prism (axis x/y/z, prof rect/oct/dodec/c24; style cyl = label unwrap, style box = box projection)
PARTS = [
    # ---------------- ToolDuctTape_Paint (6 parts, 472 tris; Roll_Top and Peel_Tab are detail) ----------------
    # Spec per-part tris: 160/72/88/56/56/40 = 472 (ink 472 - 72 top - 40 tab = 360).
    # Closed 24-gon prisms can only give 48k (fan caps) or 48k-4 (flat caps) tris and closed
    # 8-gon prisms 16k or 16k-4, so the per-part counts are not reachable. Sidedness is kept
    # (24-gon roll, 8-gon core, rect tab) and the ring counts give the exact spec budget:
    # Roll_Outer 24-gon 2 rings fan 96, Roll_Top 24-gon 2 rings flat 92, Core oct 5 rings flat 76,
    # Roll_Base_Ring 24-gon 2 rings flat 92, Tape_Edge 24-gon 2 rings fan 96, Peel_Tab rect 3 rings
    # flat 20 -> paint 472, ink 360.
    ("Roll_Outer", "Paint", (0.11, 0.048, 0.11), (0.0, 0.024, 0.009), "#7C8480", 96, "prism",
     dict(axis="y", prof="c24", c=0.0, rings=mk_rings(0.024, 0.024, 0.0, 2), cap="fan", style="cyl")),
    ("Roll_Top", "Paint", (0.11, 0.01, 0.11), (0.0, 0.049, 0.009), "#8A928E", 92, "prism",
     dict(axis="y", prof="c24", c=0.0, rings=mk_rings(0.049, 0.005, 0.0, 2), cap="flat", style="box")),
    ("Core", "Paint", (0.04, 0.052, 0.04), (0.0, 0.026, 0.009), "#B59E78", 76, "prism",
     dict(axis="y", prof="oct", c=0.004, rings=mk_rings(0.026, 0.026, 0.002, 5), cap="flat", style="box")),
    ("Roll_Base_Ring", "Paint", (0.112, 0.012, 0.112), (0.0, 0.006, 0.009), "#6E7672", 92, "prism",
     dict(axis="y", prof="c24", c=0.0, rings=mk_rings(0.006, 0.006, 0.0, 2), cap="flat", style="cyl")),
    ("Tape_Edge", "Paint", (0.112, 0.012, 0.112), (0.0, 0.04, 0.009), "#8A928E", 96, "prism",
     dict(axis="y", prof="c24", c=0.0, rings=mk_rings(0.04, 0.006, 0.0, 2), cap="fan", style="cyl")),
    ("Peel_Tab", "Paint", (0.05, 0.01, 0.03), (0.0, 0.024, -0.049), "#7C8480", 20, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.049, 0.015, 0.0, 3),
          scale=[(0.86, 0.72), (1.0, 1.0), (0.94, 0.92)], cap="flat", style="box")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = ["Roll_Top", "Peel_Tab"]
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 4 hull, 2 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "ToolDuctTape_Paint"}

TILE_PX = {
    "Roll_Outer": 256, "Roll_Top": 256,
    "Core": 128, "Roll_Base_Ring": 128, "Tape_Edge": 128, "Peel_Tab": 128,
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
