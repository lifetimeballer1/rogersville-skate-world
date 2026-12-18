"""<!-- CM7-layout -->
<!-- CM6-layout -->
<!-- CM5-layout -->
<!-- CM4-layout -->
# fixpass3-cemetery-the-stones-clear-overlaps
# fixpass1-cemetery-the-stones-layout
Shared layout for cemetery-the-stones (spec models/specs/cemetery-the-stones.md).

The Stones cemetery grounds module on a 28 x 22 x 8.6 m footprint (bounds
x -14..14, y 0..8.6, z -11..11). Part table in SPEC coordinates (x right,
y up, z depth; front = -Z: gate, front fence and gravel path face -Z;
chapel shed rear-left (-X, +Z), old oak rear-right (+X, +Z)). Blender
coords = (x, -z, y). Used by paint_atlas.py (system Python),
precheck_layout.py and build_cemetery_the_stones.py (in Blender).
Pure-Python prism generator lives here so the precheck and the Blender
builder run the same code.

Tri accounting: 48 hull parts, 0 detail. Every spec row is met exactly:
paint 5806, ink 5806, total 11612 (caps 6000 / 20000). Prism tris: fan caps
2nk, fan1 (one fan cap, one flat cap) 2nk - 2, flat caps 2nk - 4.
Profiles: rect (4), pent (5, house shape: flat full-width bottom, vertical
sides, shallow ridge), gable (10, folded roof slab), cross (12, stone cross
silhouette), ngon8 (oct), ngon10 (10-gon).
Rows that need a non-rectangular profile to hit their exact count:
Gate_Arch 130 = pent fan k=13; Chapel_Roof 380 = gable fan k=19;
Chapel_Door 90 = pent fan k=9; Chapel_Lantern 50 = pent fan k=5;
Headstone_1..12 50 = pent fan k=5; Cross_1/2 46 = cross fan1 k=2;
Oak_Trunk 260 = ngon10 fan k=13 (10-sided); Oak_Canopy 620 = oct flat k=39.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Cemetery"
ROOT_NAME = "cemetery-the-stones"
PAINTED_MAT = "mat_cemetery-the-stones"
ATLAS_IMG = "TX_Cemetery_paint"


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
    if prof == "gable":
        # folded gable roof slab in (u, v): ridge at v=+1, eaves at v=-1
        base = [(1.00, -1.00), (1.00, -0.72), (0.06, 1.00), (-0.06, 1.00), (-1.00, -0.72),
                (-1.00, -1.00), (-0.86, -0.651), (-0.34, 0.301), (0.34, 0.301), (0.86, -0.651)]
        return [(hx * p[0], hy * p[1]) for p in base]
    if prof == "cross":
        # stone cross silhouette: vertical bar + crossbar, exact AABB +-hx, +-hy
        aw = 0.32 * hx
        v0 = 0.0833 * hy
        v1 = 0.4167 * hy
        return [(-aw, -hy), (aw, -hy), (aw, v0), (hx, v0), (hx, v1), (aw, v1),
                (aw, hy), (-aw, hy), (-aw, v1), (-hx, v1), (-hx, v0), (-aw, v0)]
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


# Ground slab: 58 rings along x -14..14, alternating 0 / 0.02 m ground relief. 8*58 - 4 = 460
R_SLAB = alt(-14.0, 14.0, 58, 0.02)
# Gravel path: 10 rings along z -9..3, rect fan = 8*10 = 80
R_PATH = alt(-9.0, 3.0, 10, 0.02)
# Gate pillars: 25 rings along y 0.2..2.1, rect fan = 8*25 = 200
R_PILLAR = alt(0.2, 2.1, 25, 0.025)
# Gate arch: 13 rings along x -2.2..2.2, pent fan = 10*13 = 130
R_ARCH = alt(-2.2, 2.2, 13, 0.02)
# Gate lantern: 8 rings along y 2.1..2.5, rect flat = 8*8 - 4 = 60
R_GLANT = alt(2.1, 2.5, 8, 0.02)
# Gate leaves: 20 rings along x, rect fan = 8*20 = 160 each
R_GLEAF_L = alt(-1.6, 0.0, 20, 0.02)
R_GLEAF_R = alt(0.0, 1.6, 20, 0.02)
# Front fence panels: 23 rings along x, rect flat = 8*23 - 4 = 180 each
R_FFL = alt(-13.9, -2.6, 23, 0.02)
R_FFR = alt(2.6, 13.9, 23, 0.02)
# Back fence: 25 rings along x -13.9..13.9, rect fan = 8*25 = 200
R_FBACK = alt(-13.9, 13.9, 25, 0.02)
# Side fences: 19 rings along z -10.45..10.75, rect fan1 = 8*19 - 2 = 150 each
R_FLX = alt(-10.45, 10.75, 19, 0.02)
# Fence posts: 5 rings along y 0.2..1.9, rect fan = 8*5 = 40 each
R_FPOST = alt(0.2, 2.0, 5, 0.015)
# Chapel body: 53 rings along x -8.6..-4.4, rect flat = 8*53 - 4 = 420
R_CBODY = alt(-8.6, -4.4, 53, 0.025)
# Chapel roof: 19 rings along x -8.9..-4.1, gable fan = 20*19 = 380
R_CROOF = alt(-8.9, -4.1, 19, 0.03)
# Chapel door: 9 rings along z 4.28..4.42, pent fan = 10*9 = 90
R_CDOOR = alt(4.25, 4.41, 9, 0.02)
# Chapel window: 8 rings along z 5.8..6.6, rect flat = 8*8 - 4 = 60
R_CWIN = alt(5.8, 6.6, 8, 0.02)
# Chapel lantern: 5 rings along z 4.26..4.42, pent fan = 10*5 = 50
R_CLANT = alt(4.25, 4.41, 5, 0.02)
# Chapel cross: 5 rings along y 4.4..5.1, rect fan = 8*5 = 40
R_CCROSS = alt(4.4, 5.25, 5, 0.015)
# Oak trunk: 13 rings along y 0.2..4.2, ngon10 fan = 20*13 = 260 (10-sided)
R_TRUNK = alt(0.2, 4.2, 13, 0.03)
# Oak canopy: 39 rings along x 0.4..8.0, oct flat = 16*39 - 4 = 620
R_CANOPY = alt(0.4, 8.0, 39, 0.06)
# Benches: 13 rings along x, rect flat = 8*13 - 4 = 100 each
R_BENCH1 = alt(-4.9, -3.1, 13, 0.025)
R_BENCH2 = alt(5.1, 6.9, 13, 0.025)
# Notice board: 6 rings along x -4.8..-3.6, rect flat = 8*6 - 4 = 44
R_NOTICE = alt(-4.8, -3.6, 6, 0.015)
# Bushes: 20 rings along x, rect fan = 8*20 = 160 each
R_BUSH_G = alt(-10.6, -8.4, 20, 0.05)
R_BUSH_C = alt(-4.9, -3.1, 20, 0.05)

for _nm, _r, _k in (("SLAB", R_SLAB, 58), ("PATH", R_PATH, 10), ("PILLAR", R_PILLAR, 25),
                    ("ARCH", R_ARCH, 13), ("GLANT", R_GLANT, 8), ("GLEAF_L", R_GLEAF_L, 20),
                    ("GLEAF_R", R_GLEAF_R, 20), ("FFL", R_FFL, 23), ("FFR", R_FFR, 23),
                    ("FBACK", R_FBACK, 25), ("FLX", R_FLX, 19), ("FPOST", R_FPOST, 5),
                    ("CBODY", R_CBODY, 53), ("CROOF", R_CROOF, 19), ("CDOOR", R_CDOOR, 9),
                    ("CWIN", R_CWIN, 8), ("CLANT", R_CLANT, 5), ("CCROSS", R_CCROSS, 5),
                    ("TRUNK", R_TRUNK, 13), ("CANOPY", R_CANOPY, 39), ("BENCH1", R_BENCH1, 13),
                    ("BENCH2", R_BENCH2, 13), ("NOTICE", R_NOTICE, 6), ("BUSH_G", R_BUSH_G, 20),
                    ("BUSH_C", R_BUSH_C, 20)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

# Headstones: (name, size, pos, colour, z-range rings) - pent fan k=5 = 50 each
HEADSTONES = [
    ("Headstone_1", (0.8, 1.2, 0.18), (-11.0, 0.8, -7.5), "#B4B2A6"),
    ("Headstone_2", (0.8, 1.2, 0.18), (-8.5, 0.8, -8.0), "#B4B2A6"),
    ("Headstone_3", (0.7, 1.1, 0.16), (-5.8, 0.75, -7.2), "#B4B2A6"),
    ("Headstone_4", (0.8, 1.3, 0.18), (3.2, 0.85, -7.5), "#B4B2A6"),
    ("Headstone_5", (0.7, 1.0, 0.16), (5.6, 0.7, -8.2), "#B4B2A6"),
    ("Headstone_6", (0.8, 1.2, 0.18), (9.0, 0.8, -7.4), "#B4B2A6"),
    ("Headstone_7", (0.7, 1.1, 0.16), (-10.8, 0.75, -3.6), "#B4B2A6"),
    ("Headstone_8", (0.7, 1.0, 0.16), (-7.8, 0.7, -3.0), "#B4B2A6"),
    ("Headstone_9", (0.8, 1.2, 0.18), (6.4, 0.8, -2.4), "#B4B2A6"),
    ("Headstone_10", (0.7, 1.1, 0.16), (9.8, 0.75, -3.2), "#B4B2A6"),
    ("Headstone_11", (0.8, 1.2, 0.18), (-3.4, 0.8, 2.6), "#B4B2A6"),
    ("Headstone_12", (0.7, 1.0, 0.16), (10.4, 0.7, 4.0), "#B4B2A6"),
]
R_HEAD = {}
for _nm, _sz, _pos, _col in HEADSTONES:
    R_HEAD[_nm] = alt(_pos[2] - _sz[2] * 0.5, _pos[2] + _sz[2] * 0.5, 5, 0.02)
# Stone crosses: 2 rings along z (depth 0.16), cross fan1 = 24*2 - 2 = 46 each
R_CROSS1 = alt(1.52, 1.68, 2, 0.02)
R_CROSS2 = alt(7.32, 7.48, 2, 0.02)

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Cemetery_Paint (48 parts, 5806 tris; all hull) ----------------
    ("Ground_Slab", "Paint", (28.0, 0.2, 22.0), (0.0, 0.1, 0.0), "#6E7048", 460, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_SLAB)),
    ("Gravel_Path", "Paint", (3.0, 0.08, 12.0), (0.0, 0.24, -3.0), "#B4B2A6", 80, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_PATH)),
    ("Gate_Pillar_L", "Paint", (1.0, 1.9, 1.0), (-2.1, 1.15, -10.45), "#B4B2A6", 200, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_PILLAR)),
    ("Gate_Pillar_R", "Paint", (1.0, 1.9, 1.0), (2.1, 1.15, -10.45), "#B4B2A6", 200, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_PILLAR)),
    ("Gate_Arch", "Paint", (4.4, 0.5, 0.35), (0.0, 2.35, -10.48), "#43332A", 130, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_ARCH, swap=True)),
    ("Gate_Lantern", "Paint", (0.3, 0.4, 0.3), (-2.4, 2.3, -10.48), "#E8A43A", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_GLANT)),
    ("Gate_Leaf_L", "Paint", (1.6, 1.7, 0.1), (-0.8, 1.05, -10.49), "#43332A", 160, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_GLEAF_L)),
    ("Gate_Leaf_R", "Paint", (1.6, 1.7, 0.1), (0.8, 1.05, -10.49), "#43332A", 160, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_GLEAF_R)),
    ("Fence_Front_L", "Paint", (11.3, 1.4, 0.1), (-8.25, 0.9, -10.45), "#43332A", 180, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_FFL)),
    ("Fence_Front_R", "Paint", (11.3, 1.4, 0.1), (8.25, 0.9, -10.45), "#43332A", 180, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_FFR)),
    ("Fence_Back", "Paint", (27.8, 1.4, 0.1), (0.0, 0.9, 10.75), "#43332A", 200, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_FBACK)),
    ("Fence_Left_X", "Paint", (0.1, 1.4, 21.2), (-13.9, 0.9, 0.15), "#43332A", 150, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_FLX)),
    ("Fence_Right_X", "Paint", (0.1, 1.4, 21.2), (13.9, 0.9, 0.15), "#43332A", 150, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_FLX)),
    ("Fence_Post_1", "Paint", (0.14, 1.8, 0.14), (-12.0, 1.1, -10.33), "#43332A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Fence_Post_2", "Paint", (0.14, 1.8, 0.14), (-6.5, 1.1, -10.33), "#43332A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Fence_Post_3", "Paint", (0.14, 1.8, 0.14), (6.5, 1.1, -10.33), "#43332A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Fence_Post_4", "Paint", (0.14, 1.8, 0.14), (12.0, 1.1, -10.33), "#43332A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Fence_Post_5", "Paint", (0.14, 1.8, 0.14), (-13.78, 1.1, -5.0), "#43332A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Fence_Post_6", "Paint", (0.14, 1.8, 0.14), (13.78, 1.1, 5.0), "#43332A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Fence_Post_7", "Paint", (0.14, 1.8, 0.14), (-9.0, 1.1, 10.63), "#43332A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Fence_Post_8", "Paint", (0.14, 1.8, 0.14), (9.0, 1.1, 10.63), "#43332A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Chapel_Body", "Paint", (4.2, 2.8, 3.6), (-6.5, 1.6, 6.2), "#B4B2A6", 420, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_CBODY)),
    ("Chapel_Roof", "Paint", (4.8, 1.4, 4.2), (-6.5, 3.7, 6.2), "#6A5040", 380, "prism",
     dict(axis="x", prof="gable", c=0.0, cap="fan", rings=R_CROOF, swap=True)),
    ("Chapel_Door", "Paint", (1.0, 2.0, 0.16), (-6.5, 1.2, 4.33), "#6A5040", 90, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_CDOOR)),
    ("Chapel_Window", "Paint", (0.16, 0.8, 0.8), (-4.33, 1.9, 6.2), "#3B4A5A", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_CWIN)),
    ("Chapel_Lantern", "Paint", (0.2, 0.3, 0.16), (-5.8, 2.2, 4.33), "#E8A43A", 50, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_CLANT)),
    ("Chapel_Cross", "Paint", (0.14, 0.85, 0.14), (-6.5, 4.825, 6.2), "#6A5040", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_CCROSS)),
    ("Oak_Trunk", "Paint", (1.4, 4.0, 1.4), (4.2, 2.2, 3.4), "#6A5040", 260, "prism",
     dict(axis="y", prof="ngon10", c=0.0, cap="fan", rings=R_TRUNK)),
    ("Oak_Canopy", "Paint", (7.6, 4.4, 7.0), (4.2, 6.4, 3.4), "#5A7830", 620, "prism",
     dict(axis="x", prof="ngon8", c=0.0, cap="flat", rings=R_CANOPY)),
]
for _nm, _sz, _pos, _col in HEADSTONES:
    PARTS.append((_nm, "Paint", _sz, _pos, _col, 50, "prism",
                  dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_HEAD[_nm])))
PARTS += [
    ("Cross_1", "Paint", (0.5, 1.3, 0.16), (-10.2, 0.85, 1.6), "#B4B2A6", 46, "prism",
     dict(axis="z", prof="cross", c=0.0, cap="fan1", rings=R_CROSS1)),
    ("Cross_2", "Paint", (0.5, 1.2, 0.16), (8.6, 0.8, 7.4), "#B4B2A6", 46, "prism",
     dict(axis="z", prof="cross", c=0.0, cap="fan1", rings=R_CROSS2)),
    ("Bench_1", "Paint", (1.8, 0.9, 0.6), (-4.0, 0.65, 1.2), "#6A5040", 100, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_BENCH1)),
    ("Bench_2", "Paint", (1.8, 0.9, 0.6), (6.0, 0.65, 8.8), "#6A5040", 100, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_BENCH2)),
    ("Notice_Board", "Paint", (1.2, 0.8, 0.12), (-4.2, 0.9, -10.44), "#6A5040", 44, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_NOTICE)),
    ("Bush_Gate", "Paint", (2.2, 1.0, 1.4), (-9.5, 0.7, -9.7), "#5A7830", 160, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_BUSH_G)),
    ("Bush_Chapel", "Paint", (1.8, 0.9, 1.6), (-4.0, 0.65, 8.8), "#5A7830", 160, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_BUSH_C)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Cemetery_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Ground_Slab": 256, "Oak_Canopy": 256, "Chapel_Body": 256,
    "Chapel_Roof": 192, "Fence_Back": 192, "Gate_Pillar_L": 192, "Gate_Pillar_R": 192,
    "Fence_Front_L": 128, "Fence_Front_R": 128, "Gate_Arch": 128, "Gate_Leaf_L": 128,
    "Gate_Leaf_R": 128, "Oak_Trunk": 128, "Fence_Left_X": 128, "Fence_Right_X": 128,
    "Chapel_Door": 128, "Gate_Lantern": 128, "Chapel_Window": 128, "Chapel_Lantern": 128,
    "Chapel_Cross": 128, "Bench_1": 128, "Bench_2": 128, "Notice_Board": 128,
    "Bush_Gate": 128, "Bush_Chapel": 128, "Gravel_Path": 128,
    "Headstone_1": 80, "Headstone_2": 80, "Headstone_3": 80, "Headstone_4": 80,
    "Headstone_5": 80, "Headstone_6": 80, "Headstone_7": 80, "Headstone_8": 80,
    "Headstone_9": 80, "Headstone_10": 80, "Headstone_11": 80, "Headstone_12": 80,
    "Cross_1": 80, "Cross_2": 80,
    "Fence_Post_1": 80, "Fence_Post_2": 80, "Fence_Post_3": 80, "Fence_Post_4": 80,
    "Fence_Post_5": 80, "Fence_Post_6": 80, "Fence_Post_7": 80, "Fence_Post_8": 80,
}


def tile_rects():
    """Shelf pack of the 48 atlas tiles (rows sorted by tile size). Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 48 and tot == 5806 and len(HULL_PARTS) == 48 and not DETAIL_PARTS
    assert HULL_TRIS == 5806
    assert len(TILE_PX) == 48 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Cemetery_Paint" and PREFIX + "_ink" == "Cemetery_ink"
    assert "Cemetery_Gate_Pillar_L" in PRESERVED and "Cemetery_Headstone_1" in PRESERVED
    assert "Cemetery_Cross_1" in PRESERVED and "Cemetery_Oak_Canopy" in PRESERVED
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "cemetery-the-stones"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
