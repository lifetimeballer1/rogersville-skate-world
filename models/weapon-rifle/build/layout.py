"""Shared layout for the weapon-rifle rebuild (spec models/specs/weapon-rifle.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.
Used by paint_atlas.py (system Python) and build_weapon_rifle.py (inside Blender).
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
# optional params['scale'] = [(fx, fy), ...] per ring (taper about the part centre line)
PARTS = [
    # ---------------- WeaponRifle_Paint (16 parts, 716 tris) ----------------
    # Spec per-part tris: 60/40/48/60/32/56/40/44/32/72/32/64/44/32/32/28 = 716.
    # Closed 8-sided prisms can only give 16k (fan caps) or 16k-4 (flat caps), so
    # Barrel is oct 5 rings flat (76, spec 72) and Scope_Tube is oct 4 rings flat
    # (60, spec 64); the other 14 parts hit their table counts. Paint total 716.
    ("Butt_Stock", "Paint", (0.045, 0.13, 0.28), (0.0, 0.065, 0.34), "#6B4630", 60, "prism",
     dict(axis="z", prof="oct", c=0.010, rings=mk_rings(0.34, 0.14, 0.003, 4), cap="flat",
          scale=[(1.0, 0.70), (1.0, 0.74), (1.0, 1.0), (1.0, 1.0)], style="cyl")),
    ("Buttplate", "Paint", (0.05, 0.13, 0.02), (0.0, 0.065, 0.47), "#2E2E2C", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.47, 0.01, 0.002, 5), cap="fan", style="cyl")),
    ("Stock_Wrist", "Paint", (0.04, 0.07, 0.16), (0.0, 0.06, 0.12), "#6B4630", 48, "prism",
     dict(axis="z", prof="oct", c=0.010, rings=mk_rings(0.12, 0.08, 0.004, 3), cap="fan", style="cyl")),
    ("Fore_End", "Paint", (0.045, 0.055, 0.36), (0.0, 0.06, -0.18), "#6B4630", 60, "prism",
     dict(axis="z", prof="oct", c=0.010, rings=mk_rings(-0.18, 0.18, 0.004, 4), cap="flat", style="cyl")),
    ("Fore_End_Cap", "Paint", (0.05, 0.06, 0.02), (0.0, 0.06, -0.37), "#6B4630", 32, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.37, 0.01, 0.003, 4), cap="fan", style="cyl")),
    ("Receiver", "Paint", (0.045, 0.07, 0.22), (0.0, 0.07, 0.0), "#3B3F3D", 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.0, 0.11, 0.004, 7), cap="fan", style="cyl")),
    ("Trigger_Guard", "Paint", (0.025, 0.045, 0.09), (0.0, 0.035, 0.02), "#3B3F3D", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.02, 0.045, 0.003, 5), cap="fan", style="cyl")),
    ("Magazine", "Paint", (0.035, 0.06, 0.08), (0.0, 0.035, -0.02), "#2E2E2C", 44, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.02, 0.04, 0.004, 6), cap="flat", style="cyl")),
    ("Bolt_Handle", "Paint", (0.025, 0.025, 0.025), (0.013, 0.085, 0.06), "#56606A", 32, "prism",
     dict(axis="x", prof="oct", c=0.004, rings=mk_rings(0.013, 0.0125, 0.0, 2), cap="fan", style="cyl")),
    ("Barrel", "Paint", (0.024, 0.024, 0.52), (0.0, 0.07, -0.22), "#56606A", 76, "prism",
     dict(axis="z", prof="oct", c=0.003, rings=mk_rings(-0.22, 0.26, 0.003, 5), cap="flat", style="cyl")),
    ("Muzzle", "Paint", (0.03, 0.03, 0.03), (0.0, 0.07, -0.465), "#2E2E2C", 32, "prism",
     dict(axis="z", prof="oct", c=0.004, rings=mk_rings(-0.465, 0.015, 0.0, 2), cap="fan", style="cyl")),
    ("Scope_Tube", "Paint", (0.035, 0.035, 0.28), (0.0, 0.145, 0.0), "#2E2E2C", 60, "prism",
     dict(axis="z", prof="oct", c=0.004, rings=mk_rings(0.0, 0.14, 0.004, 4), cap="flat", style="cyl")),
    ("Scope_Bell", "Paint", (0.048, 0.048, 0.05), (0.0, 0.146, -0.12), "#2E2E2C", 44, "prism",
     dict(axis="z", prof="oct", c=0.006, rings=mk_rings(-0.12, 0.025, 0.003, 3), cap="flat", style="cyl")),
    ("Scope_Mount_A", "Paint", (0.02, 0.04, 0.03), (0.0, 0.115, -0.06), "#56606A", 32, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.06, 0.015, 0.003, 4), cap="fan", style="cyl")),
    ("Scope_Mount_B", "Paint", (0.02, 0.04, 0.03), (0.0, 0.115, 0.07), "#56606A", 32, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.07, 0.015, 0.003, 4), cap="fan", style="cyl")),
    ("Sling_Swivel", "Paint", (0.05, 0.02, 0.02), (0.0, 0.03, 0.4), "#6B6F6A", 28, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.4, 0.01, 0.003, 4), cap="flat", style="cyl")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS if p[0] not in DETAIL_PARTS]   # 16 hull, 0 detail
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "WeaponRifle_Paint"}

TILE_PX = {
    "Butt_Stock": 512,
    "Barrel": 256, "Fore_End": 256, "Receiver": 256, "Scope_Tube": 256,
    "Buttplate": 128, "Magazine": 128, "Scope_Bell": 128, "Stock_Wrist": 128,
    "Bolt_Handle": 64, "Fore_End_Cap": 64, "Muzzle": 64, "Scope_Mount_A": 64,
    "Scope_Mount_B": 64, "Sling_Swivel": 64, "Trigger_Guard": 64,
}


def tile_rects():
    """Shelf-pack the 16 atlas tiles into the 1024 atlas. Returns name -> (x0,y0,x1,y1) px."""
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
