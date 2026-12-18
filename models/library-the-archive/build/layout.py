"""<!-- LB8-layout -->
# fixpass2-library-the-archive-move-landing
<!-- LB7-layout -->
<!-- LB6-layout -->
<!-- LB5-layout -->
<!-- LB4-layout -->
# fixpass1-library-the-archive-layout
Shared layout for library-the-archive (spec models/specs/library-the-archive.md).

The Archive red-brick library on a 16 x 12 x 7 m module (bounds x -8..8,
y 0..7, z -6..6). Part table in SPEC coordinates (x right, y up, z depth;
front = -Z, entry steps, doors and pediment face -Z; wheelchair ramp on the
+X side). Blender coords = (x, -z, y). Used by paint_atlas.py (system Python),
precheck_layout.py and build_library_the_archive.py (in Blender). Pure-Python
prism generator lives here so the precheck and the Blender builder run the
same code.

Tri accounting: 32 hull parts, 0 detail. Every spec row is met exactly:
paint 5096, ink 5096, total 10192 (caps 6000 / 20000). Prism tris: fan caps
2nk, fan1 (one fan cap, one flat cap) 2nk - 2, flat caps 2nk - 4. Two rows
need a non-rectangular profile to hit their exact count: Column_L/R are
9-gons (spec says 8-sided; an 8-gon gives 16k, 16k - 2 or 16k - 4 tris, never
90) and Door_Transom is a 9-gon bar along x (a rectangular prism gives 8k,
8k - 2 or 8k - 4 tris, never 90). The gable roof is a 10-point folded chevron
profile extruded along x (ridge along x, swap=True maps profile u -> z, v -> y):
20 * 31 = 620 tris.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Library"
ROOT_NAME = "library-the-archive"
PAINTED_MAT = "mat_library-the-archive"
ATLAS_IMG = "TX_Library_paint"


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
    if prof == "oct":
        cc = min(c, 0.45 * min(hx, hy))
        return [(hx - cc, -hy), (hx, -hy + cc), (hx, hy - cc), (hx - cc, hy),
                (-hx + cc, hy), (-hx, hy - cc), (-hx, -hy + cc), (-hx + cc, -hy)]
    if prof == "gable":
        # folded gable roof slab in (u, v): ridge at v=+1, eaves at v=-1
        base = [(1.00, -1.00), (1.00, -0.72), (0.06, 1.00), (-0.06, 1.00), (-1.00, -0.72),
                (-1.00, -1.00), (-0.86, -0.651), (-0.34, 0.301), (0.34, 0.301), (0.86, -0.651)]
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
    verts = []
    n = 0
    scales = p.get("scale")
    for ri, (t, ins) in enumerate(rings):
        fx, fy = scales[ri] if scales else (1.0, 1.0)
        pts = profile_pts(prof, hx * fx, hy * fy, c, ins)
        n = len(pts)
        for (u, v) in pts:
            if axis == "z":
                verts.append((cx + u, cy + v, t))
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


def lin(t0, t1, k, ins):
    return [(round(t0 + (t1 - t0) * i / (k - 1.0), 5), ins[i]) for i in range(k)]


# Ground slab: 40 rings along x -8..8, alternating 0 / 0.02 m walk relief. 8*40 = 320
R_SLAB = alt(-8.0, 8.0, 40, 0.02)
# Foundation: 20 rings along x -7..7, alternating 0 / 0.02 m stone course relief. 8*20 = 160
R_FOUND = alt(-7.0, 7.0, 20, 0.02)
# Body: 103 rings along x -6.8..6.8, alternating 0 / 0.03 m brick course relief. 8*103-4 = 820
R_BODY = alt(-6.8, 6.8, 103, 0.03)
# Roof: 31 rings along x -7.3..7.3, alternating 0 / 0.035 m standing seams. 20*31 = 620
R_ROOF = alt(-7.3, 7.3, 31, 0.035)
# Roof vent: 8 rings along x -0.6..0.6, alternating 0 / 0.03 m louver relief. 8*8-4 = 60
R_VENT = alt(-0.6, 0.6, 8, 0.03)
# Steps and landing: 8 rings along x, rect flat = 8*8-4 = 60 each
R_STEP1 = alt(-1.8, 1.8, 8, 0.02)
R_STEP2 = alt(-1.6, 1.6, 8, 0.02)
R_LAND = alt(-1.9, 1.9, 8, 0.02)
# Columns: 5 rings along y 0.62..3.48, ngon9 fan = 18*5 = 90 (8-gon cannot give 90)
R_COL = alt(0.62, 3.48, 5, 0.02)
# Pediment: 23 rings along x -1.9..1.9, rect flat = 8*23-4 = 180
R_PED = alt(-1.9, 1.9, 23, 0.025)
# Door leaves: 19 rings along y 0.62..3.12, rect fan1 = 8*19-2 = 150
R_DOOR = alt(0.62, 3.12, 19, 0.025)
# Transom: 5 rings along x -1..1, ngon9 fan = 18*5 = 90 (rect cannot give 90)
R_TRANSOM = alt(-1.0, 1.0, 5, 0.02)
# Lantern: 8 rings along y 2.15..2.45, rect flat = 8*8-4 = 60
R_LANTERN = alt(2.15, 2.45, 8, 0.02)
# Plaque: 6 rings along x -1.2..1.2, rect flat = 8*6-4 = 44
R_PLAQUE = alt(-1.2, 1.2, 6, 0.02)
# Front windows: 19 rings along y 1.4..3.4, rect fan1 = 8*19-2 = 150
R_WIN = alt(1.4, 3.4, 19, 0.025)
# Side windows: 18 rings along z, rect flat = 8*18-4 = 140
R_SWIN_PX1 = alt(-3.2, -2.0, 18, 0.025)
R_SWIN_PX2 = alt(0.0, 1.2, 18, 0.025)
R_SWIN_NX1 = alt(-2.8, -1.6, 18, 0.025)
R_SWIN_NX2 = alt(1.2, 2.4, 18, 0.025)
# Side door: 15 rings along z 2.1..3.1, rect fan = 8*15 = 120
R_SDOOR = alt(2.1, 3.1, 15, 0.03)
# Ramp slab: 20 rings along z -1.7..2.9, rect fan = 8*20 = 160
R_RAMP = alt(-1.7, 3.1, 20, 0.025)
# Ramp rail: 13 rings along z -1.7..2.9, rect flat = 8*13-4 = 100
R_RAIL = alt(-1.7, 3.1, 13, 0.02)
# Ramp posts: 5 rings along y 0.12..1.42, rect flat = 8*5-4 = 36
R_RPOST = lin(0.12, 1.42, 5, [0.012, 0.0, 0.008, 0.0, 0.012])
# AC unit: 14 rings along x -7.2..-6.0, rect fan1 = 8*14-2 = 110
R_AC = alt(-7.2, -6.0, 14, 0.025)
# Bushes: 23 rings along y, rect flat = 8*23-4 = 180 each
R_BUSH_F = alt(0.12, 1.32, 23, 0.05)
R_BUSH_R = alt(0.12, 1.62, 23, 0.05)

for _nm, _r, _k in (("SLAB", R_SLAB, 40), ("FOUND", R_FOUND, 20), ("BODY", R_BODY, 103),
                    ("ROOF", R_ROOF, 31), ("VENT", R_VENT, 8), ("STEP1", R_STEP1, 8),
                    ("STEP2", R_STEP2, 8), ("LAND", R_LAND, 8), ("COL", R_COL, 5), ("PED", R_PED, 23),
                    ("DOOR", R_DOOR, 19), ("TRANSOM", R_TRANSOM, 5), ("LANTERN", R_LANTERN, 8),
                    ("PLAQUE", R_PLAQUE, 6), ("WIN", R_WIN, 19), ("SWIN_PX1", R_SWIN_PX1, 18),
                    ("SWIN_PX2", R_SWIN_PX2, 18), ("SWIN_NX1", R_SWIN_NX1, 18), ("SWIN_NX2", R_SWIN_NX2, 18),
                    ("SDOOR", R_SDOOR, 15), ("RAMP", R_RAMP, 20), ("RAIL", R_RAIL, 13),
                    ("RPOST", R_RPOST, 5), ("AC", R_AC, 14), ("BUSH_F", R_BUSH_F, 23), ("BUSH_R", R_BUSH_R, 23)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Library_Paint (32 parts, 5096 tris; all hull) ----------------
    ("Ground_Slab", "Paint", (16.0, 0.12, 12.0), (0.0, 0.06, 0.0), "#B4B2A6", 320, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_SLAB)),
    ("Foundation", "Paint", (14.0, 0.5, 9.6), (0.0, 0.37, 0.4), "#8C7A64", 160, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_FOUND)),
    ("Body", "Paint", (13.6, 4.2, 9.2), (0.0, 2.72, 0.4), "#984436", 820, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_BODY)),
    ("Roof", "Paint", (14.6, 1.9, 10.2), (0.0, 5.77, 0.4), "#6E7048", 620, "prism",
     dict(axis="x", prof="gable", c=0.0, cap="fan", rings=R_ROOF, swap=True)),
    ("Roof_Vent", "Paint", (1.2, 0.32, 1.0), (0.0, 6.84, 0.4), "#8B939C", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_VENT)),
    ("Step_Lower", "Paint", (3.6, 0.18, 1.0), (0.0, 0.21, -5.5), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP1)),
    ("Step_Upper", "Paint", (3.2, 0.18, 0.575), (0.0, 0.39, -5.3625), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP2)),
    ("Landing", "Paint", (3.8, 0.50, 0.675), (0.0, 0.37, -4.7375), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_LAND)),
    ("Column_L", "Paint", (0.32, 2.86, 0.32), (-1.6, 2.05, -4.6), "#D6C3A3", 90, "prism",
     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL)),
    ("Column_R", "Paint", (0.32, 2.86, 0.32), (1.6, 2.05, -4.6), "#D6C3A3", 90, "prism",
     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL)),
    ("Pediment", "Paint", (3.8, 0.35, 1.04), (0.0, 3.65, -4.7), "#D6C3A3", 180, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_PED)),
    ("Door_Leaf_L", "Paint", (0.95, 2.5, 0.20), (-0.5, 1.87, -4.28), "#4E5434", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Door_Leaf_R", "Paint", (0.95, 2.5, 0.20), (0.5, 1.87, -4.28), "#4E5434", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Door_Transom", "Paint", (2.0, 0.32, 0.20), (0.0, 3.28, -4.28), "#3B4A5A", 90, "prism",
     dict(axis="x", prof="ngon9", c=0.0, cap="fan", rings=R_TRANSOM)),
    ("Door_Lantern", "Paint", (0.18, 0.3, 0.20), (1.35, 2.3, -4.28), "#D6C3A3", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_LANTERN)),
    ("Plaque", "Paint", (2.4, 0.5, 0.18), (0.0, 4.0, -4.27), "#D6C3A3", 44, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_PLAQUE)),
    ("Win_Front_L1", "Paint", (1.3, 2.0, 0.20), (-5.8, 2.4, -4.28), "#6A5040", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_WIN)),
    ("Win_Front_L2", "Paint", (1.3, 2.0, 0.20), (-3.6, 2.4, -4.28), "#6A5040", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_WIN)),
    ("Win_Front_R1", "Paint", (1.3, 2.0, 0.20), (3.6, 2.4, -4.28), "#6A5040", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_WIN)),
    ("Win_Front_R2", "Paint", (1.3, 2.0, 0.20), (5.8, 2.4, -4.28), "#6A5040", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_WIN)),
    ("Win_Side_PosX_1", "Paint", (0.20, 1.8, 1.2), (6.88, 2.4, -2.6), "#3B4A5A", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_SWIN_PX1)),
    ("Win_Side_PosX_2", "Paint", (0.20, 1.8, 1.2), (6.88, 2.4, 0.6), "#3B4A5A", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_SWIN_PX2)),
    ("Door_Side", "Paint", (0.20, 2.2, 1.0), (6.88, 1.72, 2.6), "#4E5434", 120, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_SDOOR)),
    ("Ramp_Slab", "Paint", (1.04, 0.5, 4.8), (7.48, 0.37, 0.70), "#B4B2A6", 160, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_RAMP)),
    ("Ramp_Rail", "Paint", (0.14, 0.20, 4.8), (7.93, 1.51, 0.70), "#6E7048", 100, "prism",
     dict(axis="z", prof="rect", c=0.05, cap="flat", rings=R_RAIL)),
    ("Ramp_Post_1", "Paint", (0.14, 1.3, 0.18), (7.93, 0.77, -1.5), "#6E7048", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_RPOST)),
    ("Ramp_Post_2", "Paint", (0.14, 1.3, 0.18), (7.93, 0.77, 2.7), "#6E7048", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_RPOST)),
    ("Win_Side_NegX_1", "Paint", (0.20, 1.8, 1.2), (-6.88, 2.4, -2.2), "#6A5040", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_SWIN_NX1)),
    ("Win_Side_NegX_2", "Paint", (0.20, 1.8, 1.2), (-6.88, 2.4, 1.8), "#3B4A5A", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_SWIN_NX2)),
    ("AC_Unit", "Paint", (1.2, 0.94, 0.8), (-6.6, 0.59, 5.6), "#8B939C", 110, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan1", rings=R_AC)),
    ("Bush_Front", "Paint", (1.6, 1.2, 1.24), (-7.2, 0.72, -5.0), "#5A7830", 180, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_BUSH_F)),
    ("Bush_Rear", "Paint", (1.04, 1.5, 0.8), (7.4, 0.87, 5.6), "#5A7830", 180, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_BUSH_R)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Library_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Ground_Slab": 256, "Body": 256, "Roof": 256,
    "Foundation": 192, "Door_Leaf_L": 192, "Door_Leaf_R": 192,
    "Win_Front_L1": 192, "Win_Front_L2": 192, "Win_Front_R1": 192,
    "Win_Front_R2": 160, "Pediment": 160, "Win_Side_PosX_1": 160, "Win_Side_PosX_2": 160,
    "Win_Side_NegX_1": 160, "Win_Side_NegX_2": 160,
    "Roof_Vent": 128, "Step_Lower": 128, "Step_Upper": 128, "Landing": 128,
    "Column_L": 128, "Column_R": 128, "Door_Transom": 128, "Door_Lantern": 128,
    "Plaque": 128, "Door_Side": 128, "Ramp_Slab": 128, "Ramp_Rail": 128,
    "Ramp_Post_1": 128, "Ramp_Post_2": 128, "AC_Unit": 128, "Bush_Front": 128,
    "Bush_Rear": 128,
}


def tile_rects():
    """Shelf pack of the 32 atlas tiles (rows sorted by tile size). Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 32 and tot == 5096 and len(HULL_PARTS) == 32 and not DETAIL_PARTS
    assert HULL_TRIS == 5096
    assert len(TILE_PX) == 32 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Library_Paint" and PREFIX + "_ink" == "Library_ink"
    assert "Library_Door_Leaf_L" in PRESERVED and "Library_Ramp_Rail" in PRESERVED
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "library-the-archive"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
