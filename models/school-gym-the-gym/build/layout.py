"""<!-- SG7-layout -->
<!-- SG6-layout -->
<!-- SG5-layout -->
<!-- SG4-layout -->
# fixpass2-school-gym-the-gym-back-door
# fixpass1-school-gym-the-gym-layout
Shared layout for school-gym-the-gym (spec models/specs/school-gym-the-gym.md).

The Gym: small-town red-brick school gymnasium on a 9 x 21.2 x 8.55 m footprint
(bounds x -4.5..4.5, y 0..8.55, z -10.6..10.6). Part table in SPEC coordinates
(x right, y up, z depth; front = -Z). Barrel roof ridge runs along Z; front
entry on -Z, back exit on +Z, five arched windows near each long side (+-X) at
x +-4.11. Blender coords = (x, -z, y). Used by paint_atlas.py (system Python),
precheck_layout.py and build_school_gym_the_gym.py (in Blender). Pure-Python
prism generator lives here so the precheck and the Blender builder run the
same code.

Tri accounting: 29 hull parts, 0 detail. Every spec row is met exactly:
paint 4654, ink 4654, total 9308 (caps 6000 / 20000). Prism tris: fan caps
2nk, fan1 (one fan cap, one flat cap) 2nk - 2, flat caps 2nk - 4.
Profiles: rect (4), pent (5, house shape: flat full-width bottom, vertical
sides, shallow ridge), barrel (10, arched barrel roof cross-section: flat
bottom, short vertical sides, rounded arch top).
Rows that need a non-rectangular profile to hit their exact count:
Roof 640 = barrel fan k=32; Entry_Pediment 150 = pent fan k=15;
Door_Lantern_L/R 50 = pent fan k=5.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Gym"
ROOT_NAME = "school-gym-the-gym"
PAINTED_MAT = "mat_school-gym-the-gym"
ATLAS_IMG = "TX_Gym_paint"


# ------------------------------------------------------------ profiles ------
def _ngon_pts(n, hx, hy):
    """Closed n-gon in (u, v), CCW, exact AABB +-hx, +-hy."""
    if n % 2 == 0:
        my = 1.0 if n % 4 == 0 else math.cos(math.pi / n)
        return [(hx * math.cos(2.0 * math.pi * j / n), hy * math.sin(2.0 * math.pi * j / n) / my)
                for j in range(n)]
    m = (n - 1) // 2
    vals = []
    for j in range(1, m + 1):
        a = 2.0 * math.pi * j / n
        vals.append((math.sin(a), math.cos(a)))
    xmax = max(v[0] for v in vals)
    ymin = min(v[1] for v in vals)
    sy = lambda v: v if v >= 0.0 else v / (-ymin)
    pts = [(0.0, hy)]
    for (x, y) in vals:
        pts.append((-hx * x / xmax, hy * sy(y)))
    for (x, y) in reversed(vals):
        pts.append((hx * x / xmax, hy * sy(y)))
    return pts


def profile_pts(prof, hx, hy, c, inset):
    hx = hx - inset
    hy = hy - inset
    if hx <= 1e-6 or hy <= 1e-6:
        raise RuntimeError("profile collapsed %s inset %.4f" % (prof, inset))
    if prof == "rect":
        return [(hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
    if prof == "pent":
        # house shape: full-width flat bottom, vertical sides, shallow ridge
        return [(hx, -hy), (hx, hy * 0.15), (0.0, hy), (-hx, hy * 0.15), (-hx, -hy)]
    if prof == "barrel":
        # arched barrel roof cross-section: flat bottom, short sides, rounded top
        base = [(1.00, -1.00), (1.00, -0.30), (0.88, 0.42), (0.55, 0.84), (0.18, 1.00),
                (-0.18, 1.00), (-0.55, 0.84), (-0.88, 0.42), (-1.00, -0.30), (-1.00, -1.00)]
        return [(hx * p[0], hy * p[1]) for p in base]
    if prof.startswith("ngon"):
        return _ngon_pts(int(prof[4:]), hx, hy)
    raise ValueError(prof)


def centroid(pts):
    n = float(len(pts))
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def gen_prism(p, pos, size):
    axis = p["axis"]; prof = p["prof"]; c = p.get("c", 0.0); rings = p["rings"]; cap = p["cap"]
    swap = bool(p.get("swap", False))
    cx, cy, cz = pos
    sx, sy, sz = size
    if axis == "z":
        hx, hy = sx * 0.5, sy * 0.5
    elif axis == "x":
        if swap:
            hx, hy = sz * 0.5, sy * 0.5
        else:
            hx, hy = sy * 0.5, sz * 0.5
    else:
        hx, hy = sx * 0.5, sz * 0.5
    flip = (axis == "y") or (axis == "x" and swap)
    _zoff = (cz - 0.5 * (rings[0][0] + rings[-1][0])) if axis == "z" else 0.0
    verts = []
    n = 0
    scales = p.get("scale")
    for ri, (t, ins) in enumerate(rings):
        fx, fy = scales[ri] if scales else (1.0, 1.0)
        pts = profile_pts(prof, hx * fx, hy * fy, c, ins)
        n = len(pts)
        for (u, v) in pts:
            if axis == "z":
                verts.append((cx + u, cy + v, t + _zoff))
            elif axis == "x":
                if swap:
                    verts.append((t, cy + v, cz + u))
                else:
                    verts.append((t, cy + u, cz + v))
            else:
                verts.append((cx + u, t, cz + v))
    k = len(rings)
    faces = []
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            a, b = i * n + j, i * n + j1
            c2, d2 = (i + 1) * n + j1, (i + 1) * n + j
            if flip:
                faces.append((a, d2, c2, b))
            else:
                faces.append((a, b, c2, d2))
    last = (k - 1) * n
    if cap in ("fan", "fan1"):
        i0 = len(verts); verts.append(centroid(verts[0:n]))
        for j in range(n):
            j1 = (j + 1) % n
            if flip:
                faces.append((i0, j, j1))
            else:
                faces.append((i0, j1, j))
    if cap == "fan":
        i1 = len(verts); verts.append(centroid(verts[last:last + n]))
        for j in range(n):
            j1 = (j + 1) % n
            if flip:
                faces.append((i1, last + j1, last + j))
            else:
                faces.append((i1, last + j, last + j1))
    else:
        if flip:
            if cap == "flat":
                faces.append(tuple(range(n)))
            faces.append(tuple(range(last + n - 1, last - 1, -1)))
        else:
            if cap == "flat":
                faces.append(tuple(range(n - 1, -1, -1)))
            faces.append(tuple(range(last, last + n)))
    return verts, faces


def signed_volume(verts, faces):
    v = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b = verts[f[i]]
            c = verts[f[i + 1]]
            v += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                  + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return v


# -------------------------------------------------------------- rings -------
def alt(t0, t1, k, amp):
    return [(round(t0 + (t1 - t0) * i / (k - 1.0), 5), 0.0 if i % 2 == 0 else amp) for i in range(k)]


# Ground slab: 43 rings along x -4.5..4.5, rect flat = 8*43 - 4 = 340
R_SLAB = alt(-4.5, 4.5, 43, 0.02)
# Foundation: 19 rings along z -9.2..9.6, rect fan1 = 8*19 - 2 = 150
R_FOUND = alt(-9.2, 9.6, 19, 0.02)
# Body: 98 rings along z -9.0..9.4, rect flat = 8*98 - 4 = 780
R_BODY = alt(-9.0, 9.4, 98, 0.03)
# Roof: 32 rings along z -9.4..9.8, barrel fan = 20*32 = 640
R_ROOF = alt(-9.4, 9.8, 32, 0.03)
# Entry block: 33 rings along z -9.6..-9.0, rect flat = 8*33 - 4 = 260
R_ENTRY = alt(-9.6, -9.0, 33, 0.025)
# Entry pediment: 15 rings along z -9.8..-8.8, pent fan = 10*15 = 150
R_PED = alt(-9.8, -8.8, 15, 0.02)
# Door leaves: 19 rings along z -9.72..-9.56, rect fan1 = 8*19 - 2 = 150 each
R_DOOR = alt(-9.72, -9.56, 19, 0.02)
# Steps: 8 rings along x, rect flat = 8*8 - 4 = 60 each
R_STEP1 = alt(-1.8, 1.8, 8, 0.015)
R_STEP2 = alt(-1.7, 1.7, 8, 0.015)
R_STEP3 = alt(-1.6, 1.6, 8, 0.015)
# Door lanterns: 5 rings along z -9.72..-9.56, pent fan = 10*5 = 50 each
R_LANT = alt(-9.72, -9.56, 5, 0.02)
# Name tablet: 6 rings along z -9.68..-9.56, rect flat = 8*6 - 4 = 44
R_TABLET = alt(-9.68, -9.56, 6, 0.015)
# Windows: 15 rings along x, rect fan = 8*15 = 120 each
R_WIN_P = alt(4.03, 4.21, 15, 0.02)
R_WIN_N = alt(-4.21, -4.03, 15, 0.02)
# Back door and back window: 13 rings along z 9.35..9.51, rect flat = 8*13 - 4 = 100 each
R_BDOOR = alt(9.35, 9.51, 13, 0.02)
R_BWIN = alt(9.35, 9.51, 13, 0.02)
# Gable vent: 9 rings along z -9.13..-8.99, rect fan1 = 8*9 - 2 = 70
R_VENT = alt(-9.13, -8.99, 9, 0.015)
# Weeds: 15 rings along z, rect fan = 8*15 = 120 each
R_WEED_F = alt(-9.1, -8.1, 15, 0.05)
R_WEED_R = alt(7.7, 8.7, 15, 0.05)

for _nm, _r, _k in (("SLAB", R_SLAB, 43), ("FOUND", R_FOUND, 19), ("BODY", R_BODY, 98),
                    ("ROOF", R_ROOF, 32), ("ENTRY", R_ENTRY, 33), ("PED", R_PED, 15),
                    ("DOOR", R_DOOR, 19), ("STEP1", R_STEP1, 8), ("STEP2", R_STEP2, 8),
                    ("STEP3", R_STEP3, 8), ("LANT", R_LANT, 5), ("TABLET", R_TABLET, 6),
                    ("WIN_P", R_WIN_P, 15), ("WIN_N", R_WIN_N, 15), ("BDOOR", R_BDOOR, 13),
                    ("BWIN", R_BWIN, 13), ("VENT", R_VENT, 9), ("WEED_F", R_WEED_F, 15),
                    ("WEED_R", R_WEED_R, 15)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Gym_Paint (29 parts, 4654 tris; all hull) ----------------
    ("Ground_Slab", "Paint", (9.0, 0.15, 21.2), (0.0, 0.075, 0.0), "#7A756C", 340, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_SLAB)),
    ("Foundation", "Paint", (8.3, 0.5, 18.8), (0.0, 0.4, 0.2), "#8C7A64", 150, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_FOUND)),
    ("Body", "Paint", (8.1, 6.2, 18.4), (0.0, 3.75, 0.2), "#984436", 780, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_BODY)),
    ("Roof", "Paint", (8.9, 1.7, 19.2), (0.0, 7.7, 0.2), "#8B939C", 640, "prism",
     dict(axis="z", prof="barrel", c=0.0, cap="fan", rings=R_ROOF)),
    ("Entry_Block", "Paint", (4.6, 4.8, 0.6), (0.0, 3.05, -9.3), "#984436", 260, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_ENTRY)),
    ("Entry_Pediment", "Paint", (5.2, 0.5, 1.0), (0.0, 5.7, -9.3), "#D6C3A3", 150, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_PED)),
    ("Door_Leaf_L", "Paint", (1.1, 2.6, 0.16), (-0.58, 2.05, -9.67), "#4E5434", 150, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Door_Leaf_R", "Paint", (1.1, 2.6, 0.16), (0.58, 2.05, -9.67), "#4E5434", 150, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Step_1", "Paint", (3.6, 0.2, 0.8), (0.0, 0.25, -10.2), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP1)),
    ("Step_2", "Paint", (3.4, 0.2, 0.6), (0.0, 0.45, -9.9), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP2)),
    ("Step_3", "Paint", (3.2, 0.2, 0.5), (0.0, 0.65, -9.75), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP3)),
    ("Door_Lantern_L", "Paint", (0.2, 0.32, 0.16), (-2.0, 3.0, -9.67), "#D6C3A3", 50, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_LANT)),
    ("Door_Lantern_R", "Paint", (0.2, 0.32, 0.16), (2.0, 3.0, -9.67), "#D6C3A3", 50, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_LANT)),
    ("Name_Tablet", "Paint", (2.6, 0.5, 0.12), (0.0, 3.75, -9.65), "#D6C3A3", 44, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_TABLET)),
    ("Win_PosX_1", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, -6.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_P)),
    ("Win_PosX_2", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, -3.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_P)),
    ("Win_PosX_3", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, 0.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_P)),
    ("Win_PosX_4", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, 3.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_P)),
    ("Win_PosX_5", "Paint", (0.18, 2.6, 1.1), (4.12, 3.4, 6.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_P)),
    ("Win_NegX_1", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, -6.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_N)),
    ("Win_NegX_2", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, -3.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_N)),
    ("Win_NegX_3", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, 0.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_N)),
    ("Win_NegX_4", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, 3.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_N)),
    ("Win_NegX_5", "Paint", (0.18, 2.6, 1.1), (-4.12, 3.4, 6.0), "#3B4A5A", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WIN_N)),
    ("Back_Door", "Paint", (1.1, 2.75, 0.16), (2.2, 1.525, 9.47), "#4E5434", 100, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_BDOOR)),
    ("Back_Window", "Paint", (1.2, 1.6, 0.16), (-2.2, 2.4, 9.45), "#3B4A5A", 100, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_BWIN)),
    ("Gable_Vent", "Paint", (1.0, 0.8, 0.14), (0.0, 6.3, -9.10), "#D6C3A3", 70, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_VENT)),
    ("Weed_Front", "Paint", (0.8, 0.5, 1.0), (-3.8, 0.4, -9.68), "#5A7830", 120, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_WEED_F)),
    ("Weed_Rear", "Paint", (0.8, 0.5, 1.0), (3.8, 0.4, 10.08), "#5A7830", 120, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_WEED_R)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Gym_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Ground_Slab": 256, "Body": 256, "Roof": 256,
    "Foundation": 160, "Entry_Block": 160, "Entry_Pediment": 160,
    "Win_PosX_1": 160, "Win_PosX_2": 160, "Win_PosX_3": 160, "Win_PosX_4": 160, "Win_PosX_5": 160,
    "Win_NegX_1": 160, "Win_NegX_2": 160, "Win_NegX_3": 160, "Win_NegX_4": 160, "Win_NegX_5": 160,
    "Door_Leaf_L": 128, "Door_Leaf_R": 128,
    "Step_1": 128, "Step_2": 128, "Step_3": 128,
    "Door_Lantern_L": 128, "Door_Lantern_R": 128,
    "Name_Tablet": 128, "Back_Door": 128, "Back_Window": 128, "Gable_Vent": 128,
    "Weed_Front": 128, "Weed_Rear": 128,
}


def tile_rects():
    """Shelf pack of the 29 atlas tiles (rows sorted by tile size). Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-TILE_PX[p[0]], p[0]))
    rects = {}
    x = 2
    y = 2
    row_h = 0
    for p in order:
        s = TILE_PX[p[0]]
        if x + s > ATLAS - 2:
            x = 2
            y += row_h + 2
            row_h = 0
        rects[p[0]] = (x, y, x + s, y + s)
        x += s + 2
        row_h = max(row_h, s)
    if y + row_h > ATLAS - 2:
        raise RuntimeError("atlas overflow: %d" % (y + row_h))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "hull_tris", HULL_TRIS,
          "detail", len(DETAIL_PARTS))
    assert len(PARTS) == 29 and tot == 4654 and len(HULL_PARTS) == 29 and not DETAIL_PARTS
    assert HULL_TRIS == 4654
    assert len(TILE_PX) == 29 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Gym_Paint" and PREFIX + "_ink" == "Gym_ink"
    for _n in ("Gym_Door_Leaf_L", "Gym_Door_Leaf_R", "Gym_Door_Lantern_L", "Gym_Door_Lantern_R",
               "Gym_Back_Door", "Gym_Win_PosX_1", "Gym_Win_NegX_5", "Gym_Back_Window"):
        assert _n in PRESERVED, _n
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "school-gym-the-gym"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
