"""# fixpass7-bank-the-vault-ground
# fixpass6-bank-the-vault-walls
# fixpass5-bank-the-vault-doors
# fixpass4-bank-the-vault-roof
Shared layout for bank-the-vault (spec models/specs/bank-the-vault.md).

The Vault: small pale-limestone bank on a 15.4 x 10 x 5.6 m lot footprint
(bounds x -7.7..7.7, y 0..5.6, z -5..5). Part table in SPEC coordinates
(x right, y up, z depth; front = -Z). Bank body x -7.5..3.5, z -4.0..4.0;
front entry steps reach z -4.98; drive-through canopy x 3.5..7.7, z -3.5..3.5
on columns at x 7.0; back service door at z +4.0. Blender coords = (x, -z, y).
Used by paint_atlas.py (system Python), precheck_layout.py and
build_bank_the_vault.py (in Blender). Pure-Python prism generator lives here
so the precheck and the Blender builder run the same code.

Tri accounting: 25 hull parts, 0 detail. Every spec row is met exactly:
paint 2968, ink 2968, total 5936 (caps 6000 / 20000). Chimney_L/R
carry a raised 0.96 m cap collar (19 rings, 148 tris each); the 10
door-region parts, the wall-region Body/Foundation/windows/canopy and
Ground_Slab are compound box parts (12 tris per box; Ground_Slab also
merges 4 low faceted weed clumps); the columns merge the 9-sided shaft
with 2 plinth/capital boxes, and the bushes merge 5 overlapping faceted
pent-prism lobes. Prism tris: fan caps
2nk, fan1 (one fan cap, one flat cap) 2nk - 2, flat caps 2nk - 4.
Profiles: rect (4), pent (5, house shape: flat full-width bottom, vertical
sides, shallow ridge), ngon9 (9-sided round column), hip (custom hipped roof
generator: k rings along x, each ring a trapezoid with flat bottom at the
eaves and a ridge top that rises over the hip length at each end).
Shapes that hit their exact counts: Roof 520 = hip k=65 (8k tris);
Ground_Slab 188 = 9 boxes (108) + 4 pent fan k=2 weed clumps (80);
Canopy_Column_1/2 114 = ngon9 fan k=5 (90) + 2 boxes (24) each;
Bush_L/R 100 = 5 pent fan k=2 lobes (20 tris each).
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Vault"
ROOT_NAME = "bank-the-vault"
PAINTED_MAT = "mat_bank-the-vault"
ATLAS_IMG = "TX_Vault_paint"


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
    if prof.startswith("ngon"):
        return _ngon_pts(int(prof[4:]), hx, hy)
    raise ValueError(prof)


def centroid(pts):
    n = float(len(pts))
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def gen_boxes(boxes):
    """Union of axis-aligned boxes (x0,x1,y0,y1,z0,z1 in SPEC coords), 12 tris each."""
    verts = []
    faces = []
    quad = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (0, 1, 5, 4), (3, 7, 6, 2))
    for (x0, x1, y0, y1, z0, z1) in boxes:
        o = len(verts)
        verts += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                  (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for q in quad:
            faces.append(tuple(o + i for i in q))
    return verts, faces


def _merge_geom(a, b):
    va, fa = a
    vb, fb = b
    o = len(va)
    return va + vb, fa + [tuple(o + i for i in f) for f in fb]


def gen_prism(p, pos, size):
    if "lobes" in p:
        out = gen_boxes(p["boxes"]) if "boxes" in p else ([], [])
        base = dict((k, v) for k, v in p.items() if k not in ("lobes", "boxes"))
        for (lp, ls, lr) in p["lobes"]:
            sub = dict(base)
            sub["rings"] = lr
            out = _merge_geom(out, gen_prism(sub, lp, ls))
        return out
    if "boxes" in p:
        out = gen_boxes(p["boxes"])
        if "rings" in p:
            base = dict((k, v) for k, v in p.items() if k != "boxes")
            out = _merge_geom(out, gen_prism(base, pos, size))
        return out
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


def gen_hip(p, pos, size):
    """Hipped roof: k rings along x, each ring a trapezoid (flat bottom at the
    eaves y0, top at y_top(x) with half-width w(x)); fan caps. 8k tris."""
    cx, cy, cz = pos
    sx, sy, sz = size
    y0, y1 = cy - sy * 0.5, cy + sy * 0.5
    z0, z1 = cz - sz * 0.5, cz + sz * 0.5
    rings = p["rings"]
    verts = []
    for (x, yt, w) in rings:
        verts += [(x, yt, cz - w), (x, yt, cz + w), (x, y0, z1), (x, y0, z0)]
    k = len(rings)
    faces = []
    for i in range(k - 1):
        for j in range(4):
            j1 = (j + 1) % 4
            a, b = i * 4 + j, i * 4 + j1
            c2, d2 = (i + 1) * 4 + j1, (i + 1) * 4 + j
            faces.append((a, b, c2, d2))
    i0 = len(verts); verts.append(centroid(verts[0:4]))
    for j in range(4):
        faces.append((i0, (j + 1) % 4, j))
    last = (k - 1) * 4
    i1 = len(verts); verts.append(centroid(verts[last:last + 4]))
    for j in range(4):
        faces.append((i1, last + j, last + (j + 1) % 4))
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


def hip_rings(t0, t1, k, y0, y1, hy, w_ridge, hip_len, amp_y=0.015, amp_w=0.025):
    out = []
    for i in range(k):
        x = round(t0 + (t1 - t0) * i / (k - 1.0), 5)
        d = min(x - t0, t1 - x)
        u = min(1.0, d / hip_len)
        yt = y0 + 0.03 + (y1 - y0 - 0.03) * u
        w = (hy - 0.02) + (w_ridge - (hy - 0.02)) * u
        if i % 2 == 1:
            yt -= amp_y
            w -= amp_w
        out.append((x, round(yt, 5), round(w, 5)))
    return out


# Ground slab: 33 rings along x -7.7..7.7, rect flat = 8*33 - 4 = 260
R_SLAB = alt(-7.7, 7.7, 33, 0.02)
# Foundation: 18 rings along z -4.1..4.1, rect flat = 8*18 - 4 = 140
R_FOUND = alt(-4.1, 4.1, 18, 0.02)
# Body: 95 rings along z -4.0..4.0, rect fan = 8*95 = 760
R_BODY = alt(-4.0, 4.0, 95, 0.025)
# Roof: 65 hip rings along x -7.5..3.5, hip = 8*65 = 520
R_ROOF = hip_rings(-7.5, 3.5, 65, 4.6, 5.5, 4.1, 0.35, 1.6)
# Chimneys: 18 rings along y 0..5.6, rect flat = 8*18 - 4 = 140 each
R_CHIM = alt(0.0, 5.6, 18, 0.025)
# fixpass4: shaft 0..4.941 + raised cap collar (0.96 m wide, 0.08 m proud)
R_CHIM_CAP = R_CHIM[:16] + [(5.25, 0.0), (5.32, 0.0), (5.6, 0.0)]
R_CHIM_SCALE = [(0.8333333333333334, 0.8333333333333334)] * 17 + [(1.0, 1.0)] * 2
# fixpass4: shaft 0..4.941 + raised cap collar (0.96 m wide, 0.08 m proud; shaft rings scale 0.8333)
R_CHIM_CAP = R_CHIM[:16] + [(5.25, 0.0), (5.32, 0.0), (5.6, 0.0)]
R_CHIM_SCALE = [(0.8333333333333334, 0.8333333333333334)] * 17 + [(1.0, 1.0)] * 2
# Entry surround: 20 rings along z -4.295..-3.945, rect fan = 8*20 = 160
R_ENTRY = alt(-4.295, -3.945, 20, 0.02)
# Door: 15 rings along z -4.39..-4.23, rect fan = 8*15 = 120
R_DOOR = alt(-4.39, -4.23, 15, 0.02)
# Steps: 8 rings along x, rect flat = 8*8 - 4 = 60 each
R_STEP1 = alt(-3.6, -0.4, 8, 0.015)
R_STEP2 = alt(-3.5, -0.5, 8, 0.015)
R_STEP3 = alt(-3.4, -0.6, 8, 0.015)
# Lanterns: 5 rings along z -4.16..-4.0, pent fan = 10*5 = 50 each
R_LANT = alt(-4.16, -4.0, 5, 0.02)
# Plaque: 6 rings along z -4.14..-4.0, rect flat = 8*6 - 4 = 44
R_PLAQUE = alt(-4.14, -4.0, 6, 0.015)
# Front windows: 18 rings along z -4.16..-4.0, rect flat = 8*18 - 4 = 140 each
R_WIN_F = alt(-4.16, -4.0, 18, 0.02)
# Side window: 14 rings along x -7.66..-7.5, rect fan1 = 8*14 - 2 = 110
R_WIN_S = alt(-7.66, -7.5, 14, 0.02)
# Back window: 14 rings along z 4.0..4.16, rect fan1 = 8*14 - 2 = 110
R_WIN_B = alt(4.0, 4.16, 14, 0.02)
# Back door: 13 rings along z 4.0..4.16, rect flat = 8*13 - 4 = 100
R_BDOOR = alt(4.0, 4.16, 13, 0.02)
# Back step: 5 rings along x 0.5..1.9, rect flat = 8*5 - 4 = 36
R_BSTEP = alt(0.5, 1.9, 5, 0.015)
# Canopy: 40 rings along x 3.5..7.7, rect fan = 8*40 = 320
R_CANOPY = alt(3.5, 7.7, 40, 0.025)
# Canopy columns: 5 rings along y 0.15..3.2, ngon9 fan = 18*5 = 90 each
R_COL = alt(0.15, 3.2, 5, 0.02)
# Bushes: 13 rings along z, pent fan = 10*13 = 130 each
R_BUSH_L = alt(-4.9, -3.5, 13, 0.05)
R_BUSH_R = alt(-4.9, -3.7, 13, 0.05)

for _nm, _r, _k in (("SLAB", R_SLAB, 33), ("FOUND", R_FOUND, 18), ("BODY", R_BODY, 95),
                    ("ROOF", R_ROOF, 65), ("CHIM_CAP", R_CHIM_CAP, 19), ("ENTRY", R_ENTRY, 20),
                    ("DOOR", R_DOOR, 15), ("STEP1", R_STEP1, 8), ("STEP2", R_STEP2, 8),
                    ("STEP3", R_STEP3, 8), ("LANT", R_LANT, 5), ("PLAQUE", R_PLAQUE, 6),
                    ("WIN_F", R_WIN_F, 18), ("WIN_S", R_WIN_S, 14), ("WIN_B", R_WIN_B, 14),
                    ("BDOOR", R_BDOOR, 13), ("BSTEP", R_BSTEP, 5), ("CANOPY", R_CANOPY, 40),
                    ("COL", R_COL, 5), ("BUSH_L", R_BUSH_L, 13), ("BUSH_R", R_BUSH_R, 13)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

def compound(name, boxes, col):
    """Compound part: union of boxes with an exact AABB, 12 tris per box."""
    xs = [b[0] for b in boxes] + [b[1] for b in boxes]
    ys = [b[2] for b in boxes] + [b[3] for b in boxes]
    zs = [b[4] for b in boxes] + [b[5] for b in boxes]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    z0, z1 = min(zs), max(zs)
    size = (x1 - x0, y1 - y0, z1 - z0)
    pos = ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5)
    return (name, "Paint", size, pos, col, 12 * len(boxes), "prism", dict(boxes=boxes))


def _lantern_boxes(cx):
    return [
        (cx - 0.12, cx + 0.12, 2.72, 3.08, -4.06, -3.96),   # wall backplate
        (cx - 0.07, cx + 0.07, 2.79, 3.03, -4.16, -4.04),   # lens body (warm panes)
        (cx - 0.10, cx + 0.10, 3.02, 3.07, -4.20, -4.12),   # top frame bar
        (cx - 0.10, cx + 0.10, 2.75, 2.80, -4.20, -4.12),   # bottom frame bar
        (cx - 0.10, cx - 0.06, 2.80, 3.02, -4.20, -4.12),   # left frame bar
        (cx + 0.06, cx + 0.10, 2.80, 3.02, -4.20, -4.12),   # right frame bar
        (cx - 0.02, cx + 0.02, 2.80, 3.02, -4.20, -4.12),   # center mullion bar
        (cx - 0.13, cx + 0.13, 3.07, 3.12, -4.22, -3.98),   # top hood
    ]


def _step_boxes(x0, x1, y0, y1, z0, z1, front_neg):
    """Step with a 0.03 m tread nosing and a riser relief panel, inside the same AABB."""
    if front_neg:
        return [
            (x0, x1, y0, y1, z0 + 0.04, z1),               # base step
            (x0, x1, y1 - 0.03, y1, z0, z0 + 0.08),        # 0.03 m tread nosing
            (x0 + 0.06, x1 - 0.06, y0, y1 - 0.06, z0 + 0.02, z0 + 0.08),  # riser relief
        ]
    return [
        (x0, x1, y0, y1, z0, z1 - 0.04),                   # base step
        (x0, x1, y1 - 0.03, y1, z1 - 0.08, z1),            # 0.03 m tread nosing
        (x0 + 0.06, x1 - 0.06, y0, y1 - 0.06, z1 - 0.08, z1 - 0.02),  # riser relief
    ]


def _ground_boxes():
    return [
        (-7.70, 7.70, 0.00, 0.15, -5.00, 5.00),      # flat slab 15.4 x 0.15 x 10 (top y 0.15 whole footprint)
        (-7.70, -3.80, 0.15, 0.22, -5.00, -4.85),    # front curb left of entry (0.15 wide, entry kept clear)
        (-0.20, 7.70, 0.15, 0.22, -5.00, -4.85),     # front curb right of entry
        (7.55, 7.70, 0.15, 0.22, -5.00, 5.00),       # +X edge curb (0.15 wide)
        (-7.70, -7.50, 0.15, 0.19, -4.30, 4.30),     # gravel apron strip left of foundation (0.04 proud)
        (3.50, 3.70, 0.15, 0.19, -4.30, 4.30),       # gravel apron strip right of foundation
        (-7.70, 3.70, 0.15, 0.19, 4.10, 4.30),       # gravel apron strip behind foundation
        (-7.70, 3.70, 0.15, 0.19, -4.30, -4.10),     # gravel apron strip in front of foundation
        (-3.85, -0.15, 0.15, 0.18, -4.98, -4.10),    # concrete step pad under Step_1
    ]


def _ground_lobes():
    out = []
    for (cx, cz, sx, sy, sz) in ((4.65, -4.60, 0.42, 0.08, 0.36), (5.20, 4.55, 0.38, 0.08, 0.32),
                                 (7.05, 0.20, 0.36, 0.08, 0.34), (-4.55, -4.55, 0.38, 0.08, 0.32)):
        cy = 0.15 + sy * 0.5
        out.append(((cx, cy, cz), (sx, sy, sz),
                    [(round(cz - sz * 0.5, 9), 0.0), (round(cz + sz * 0.5, 9), 0.0)]))
    return out


def ground():
    """Ground_Slab: flat slab + 9 raised detail boxes + 4 low faceted weed clumps."""
    return ("Ground_Slab", "Paint", (15.4, 0.23, 10.0), (0.0, 0.115, 0.0), "#B4B2A6", 188, "prism",
            dict(axis="z", prof="pent", c=0.0, cap="fan", boxes=_ground_boxes(), lobes=_ground_lobes()))


def _body_boxes():
    return [
        (-7.47, 3.47, 0.90, 4.30, -3.97, 3.97),     # recessed wall field (0.03 m behind trims)
        (-7.50, 3.50, 0.50, 0.90, -4.00, 4.00),     # raised plinth
        (-7.50, 3.50, 4.30, 4.60, -4.00, 4.00),     # raised cornice
        (-7.50, 3.50, 2.62, 2.82, -4.00, 4.00),     # raised belt course
        (-7.50, -7.22, 0.90, 4.30, -4.00, -3.72),   # corner pilaster FL
        (3.22, 3.50, 0.90, 4.30, -4.00, -3.72),     # corner pilaster FR
        (-7.50, -7.22, 0.90, 4.30, 3.72, 4.00),     # corner pilaster BL
        (3.22, 3.50, 0.90, 4.30, 3.72, 4.00),       # corner pilaster BR
        (-6.24, -4.96, 1.52, 3.28, -4.00, -3.95),   # window surround pad FL
        (0.96, 2.24, 1.52, 3.28, -4.00, -3.95),     # window surround pad FR
        (-3.24, -0.76, 3.81, 4.34, -4.00, -3.95),   # plaque backing pad
        (-7.50, -7.44, 1.55, 3.25, -0.65, 0.65),    # window surround pad side
        (-2.56, -1.44, 1.69, 3.11, 3.95, 4.00),     # window surround pad back
        (3.47, 3.50, 3.15, 3.55, -3.50, 3.50),      # canopy wall bearing pad
    ]


def _foundation_boxes():
    return [
        (-7.46, 3.46, 0.15, 0.40, -4.06, 4.06),     # inset base course
        (-7.50, 3.50, 0.36, 0.50, -4.10, 4.10),     # water-table ledge, 0.04 m proud
    ]


def _win_front_boxes(cx):
    return [
        (cx - 0.60, cx - 0.42, 1.72, 3.08, -4.16, -4.04),          # left frame stile (raised)
        (cx + 0.42, cx + 0.60, 1.72, 3.08, -4.16, -4.04),          # right frame stile (raised)
        (cx - 0.42, cx + 0.42, 3.08, 3.25, -4.16, -4.04),          # top frame rail (raised)
        (cx - 0.60, cx + 0.60, 1.55, 1.72, -4.16, -4.02),          # raised stone sill
        (cx - 0.40, cx + 0.40, 1.74, 3.06, -4.06, -4.00),          # recessed glass slab
        (cx - 0.025, cx + 0.025, 1.74, 3.06, -4.12, -4.04),        # raised vertical mullion
        (cx - 0.40, cx + 0.40, 2.37, 2.43, -4.12, -4.04),          # raised horizontal mullion
        (cx - 0.245, cx - 0.195, 1.74, 3.06, -4.155, -4.115),      # iron bar vertical 1
        (cx - 0.025, cx + 0.025, 1.74, 3.06, -4.155, -4.115),      # iron bar vertical 2
        (cx + 0.195, cx + 0.245, 1.74, 3.06, -4.155, -4.115),      # iron bar vertical 3
        (cx - 0.40, cx + 0.40, 2.37, 2.43, -4.16, -4.12),          # iron bar horizontal
    ]


def _win_side_boxes():
    return [
        (-7.66, -7.54, 1.80, 3.00, -0.55, -0.37),    # frame stile front
        (-7.66, -7.54, 1.80, 3.00, 0.37, 0.55),      # frame stile back
        (-7.66, -7.54, 3.00, 3.15, -0.37, 0.37),     # top frame rail
        (-7.66, -7.52, 1.65, 1.80, -0.55, 0.55),     # raised stone sill
        (-7.56, -7.50, 1.82, 2.98, -0.35, 0.35),     # recessed glass slab
        (-7.62, -7.55, 1.82, 2.98, -0.025, 0.025),   # raised vertical mullion
        (-7.62, -7.55, 2.37, 2.43, -0.35, 0.35),     # raised horizontal mullion
        (-7.655, -7.615, 1.82, 2.98, -0.265, -0.215),  # iron bar vertical 1
        (-7.655, -7.615, 1.82, 2.98, -0.025, 0.025),   # iron bar vertical 2
        (-7.655, -7.615, 1.82, 2.98, 0.215, 0.265),    # iron bar vertical 3
        (-7.66, -7.62, 2.37, 2.43, -0.35, 0.35),       # iron bar horizontal
    ]


def _win_back_boxes():
    return [
        (-2.50, -2.32, 1.88, 2.90, 4.04, 4.16),      # left frame stile
        (-1.68, -1.50, 1.88, 2.90, 4.04, 4.16),      # right frame stile
        (-2.32, -1.68, 2.90, 3.05, 4.04, 4.16),      # top frame rail
        (-2.50, -1.50, 1.75, 1.88, 4.02, 4.16),      # raised stone sill
        (-2.32, -1.68, 1.90, 2.88, 4.00, 4.06),      # recessed glass slab
        (-2.025, -1.975, 1.90, 2.88, 4.05, 4.13),    # raised vertical mullion
        (-2.32, -1.68, 2.37, 2.43, 4.05, 4.13),      # raised horizontal mullion
    ]


def _canopy_boxes():
    boxes = [
        (3.50, 7.70, 3.175, 3.44, -3.50, 3.50),      # metal roof deck
        (3.50, 7.70, 3.175, 3.47, -3.50, -3.42),     # timber fascia front board
        (3.50, 7.70, 3.175, 3.47, 3.42, 3.50),       # timber fascia back board
        (7.62, 7.70, 3.39, 3.525, -3.50, 3.50),      # drip edge
        (6.10, 6.70, 2.95, 3.175, -2.88, -2.72),     # bracket 1 (to column 1)
        (6.10, 6.70, 2.95, 3.175, 2.72, 2.88),       # bracket 2 (to column 2)
    ]
    for k in range(1, 8):
        zc = -3.5 + 7.0 * k / 8.0
        boxes.append((3.56, 7.62, 3.44, 3.525, zc - 0.025, zc + 0.025))  # standing-seam rib k/8
    return boxes


def _column_boxes(cx, cz):
    return [
        (cx - 0.30, cx + 0.30, 0.15, 0.55, cz - 0.30, cz + 0.30),   # square base plinth
        (cx - 0.30, cx + 0.30, 2.95, 3.20, cz - 0.30, cz + 0.30),   # square capital
    ]


def bush(name, cx, cy, cz, sx, sy, sz, col):
    """Bush: 5 overlapping faceted pent-prism lobes, pent fan k=2 = 20 tris each."""
    hz = sz * 0.5
    f = hz / 0.70
    lobes = []
    for (dx, dy, dz, lx, ly, lz) in (
        (-0.30, -0.08, 0.25, 0.60, 0.54, 0.90),
        (0.28, -0.05, -0.22, 0.64, 0.60, 0.96),
        (0.02, 0.13, 0.02, 0.70, 0.44, 0.86),
        (-0.22, 0.02, -0.30, 0.56, 0.50, 0.74),
        (0.20, 0.02, 0.28, 0.56, 0.46, 0.72),
    ):
        dz2 = round(dz * f, 9)
        sz2 = round(lz * f, 9)
        lpos = (round(cx + dx, 9), round(cy + dy, 9), round(cz + dz2, 9))
        lsize = (lx, ly, sz2)
        t0 = round(lpos[2] - sz2 * 0.5, 9)
        t1 = round(lpos[2] + sz2 * 0.5, 9)
        lobes.append((lpos, lsize, [(t0, 0.0), (t1, 0.0)]))
    return (name, "Paint", (sx, sy, sz), (cx, cy, cz), col, 100, "prism",
            dict(axis="z", prof="pent", c=0.0, cap="fan", lobes=lobes))


BOXES = {
    "Entry_Surround": [
        (-3.30, -0.70, 0.75, 3.85, -4.295, -3.945),        # surround slab
        (-3.30, -2.78, 0.75, 3.30, -4.43, -4.25),          # left pilaster (raised)
        (-1.22, -0.70, 0.75, 3.30, -4.43, -4.25),          # right pilaster (raised)
        (-3.30, -0.70, 3.30, 3.85, -4.43, -4.25),          # lintel (raised)
    ],
    "Door": [
        (-2.70, -1.30, 0.75, 3.25, -4.39, -4.23),          # door slab
        (-2.70, -2.57, 0.75, 3.25, -4.435, -4.36),         # left stile (raised)
        (-1.43, -1.30, 0.75, 3.25, -4.435, -4.36),         # right stile (raised)
        (-2.57, -1.43, 3.12, 3.25, -4.435, -4.36),         # top rail (raised)
        (-2.57, -1.43, 0.75, 0.92, -4.435, -4.36),         # bottom rail (raised)
        (-2.57, -1.43, 1.80, 1.88, -4.435, -4.36),         # mid rail (raised)
        (-2.54, -1.46, 1.91, 3.09, -4.42, -4.36),          # upper blank panel slab
        (-2.54, -1.46, 0.95, 1.77, -4.42, -4.36),          # lower blank panel slab
        (-1.56, -1.48, 1.62, 2.10, -4.50, -4.45),          # 3D handle bar (right side)
        (-1.56, -1.48, 1.64, 1.72, -4.45, -4.36),          # upper handle mount
        (-1.56, -1.48, 2.00, 2.08, -4.45, -4.36),          # lower handle mount
    ],
    "Lantern_L": _lantern_boxes(-4.0),
    "Lantern_R": _lantern_boxes(0.0),
    "Plaque": [
        (-3.20, -0.80, 3.85, 4.30, -4.14, -4.00),          # plaque slab
        (-3.20, -0.80, 4.21, 4.30, -4.20, -4.10),          # top border (raised)
        (-3.20, -0.80, 3.85, 3.94, -4.20, -4.10),          # bottom border (raised)
        (-3.20, -3.11, 3.94, 4.21, -4.20, -4.10),          # left border (raised)
        (-0.89, -0.80, 3.94, 4.21, -4.20, -4.10),          # right border (raised)
    ],
    "Back_Door": [
        (0.70, 1.70, 0.65, 2.85, 4.00, 4.16),              # door slab
        (0.70, 0.82, 0.65, 2.85, 4.13, 4.205),             # left stile (raised)
        (1.58, 1.70, 0.65, 2.85, 4.13, 4.205),             # right stile (raised)
        (0.82, 1.58, 2.73, 2.85, 4.13, 4.205),             # top rail (raised)
        (0.82, 1.58, 0.65, 0.80, 4.13, 4.205),             # bottom rail (raised)
        (0.82, 1.58, 1.68, 1.75, 4.13, 4.205),             # mid rail (raised)
        (0.85, 1.55, 1.76, 2.70, 4.13, 4.19),              # upper blank panel slab
        (0.85, 1.55, 0.83, 1.65, 4.13, 4.19),              # lower blank panel slab
        (0.80, 0.88, 1.50, 1.90, 4.22, 4.27),              # 3D handle bar (left side)
        (0.80, 0.88, 1.53, 1.61, 4.13, 4.22),              # upper handle mount
        (0.80, 0.88, 1.79, 1.87, 4.13, 4.22),              # lower handle mount
    ],
    "Step_1": _step_boxes(-3.60, -0.40, 0.15, 0.35, -4.98, -4.18, True),
    "Step_2": _step_boxes(-3.50, -0.50, 0.35, 0.55, -4.70, -4.10, True),
    "Step_3": _step_boxes(-3.40, -0.60, 0.55, 0.75, -4.53, -4.03, True),
    "Back_Step": _step_boxes(0.50, 1.90, 0.15, 0.65, 4.05, 4.55, False),
}

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Vault_Paint (25 parts, 3040 tris; all hull) ----------------
    ground(),
    compound("Foundation", _foundation_boxes(), "#8C7A64"),
    compound("Body", _body_boxes(), "#D6C3A3"),
    ("Roof", "Paint", (11.0, 0.9, 8.2), (-2.0, 5.05, 0.0), "#8B939C", 520, "hip",
     dict(rings=R_ROOF)),
    ("Chimney_L", "Paint", (0.96, 5.6, 0.96), (-6.6, 2.8, 2.0), "#B4B2A6", 148, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CHIM_CAP, scale=R_CHIM_SCALE)),
    ("Chimney_R", "Paint", (0.96, 5.6, 0.96), (2.6, 2.8, 2.0), "#B4B2A6", 148, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CHIM_CAP, scale=R_CHIM_SCALE)),
    compound("Entry_Surround", BOXES["Entry_Surround"], "#D6C3A3"),
    compound("Door", BOXES["Door"], "#4E5434"),
    compound("Step_1", BOXES["Step_1"], "#B4B2A6"),
    compound("Step_2", BOXES["Step_2"], "#B4B2A6"),
    compound("Step_3", BOXES["Step_3"], "#B4B2A6"),
    compound("Lantern_L", BOXES["Lantern_L"], "#E8A43A"),
    compound("Lantern_R", BOXES["Lantern_R"], "#E8A43A"),
    compound("Plaque", BOXES["Plaque"], "#D6C3A3"),
    compound("Win_Front_L", _win_front_boxes(-5.6), "#3B4A5A"),
    compound("Win_Front_R", _win_front_boxes(1.6), "#3B4A5A"),
    compound("Win_Side", _win_side_boxes(), "#3B4A5A"),
    compound("Win_Back", _win_back_boxes(), "#3B4A5A"),
    compound("Back_Door", BOXES["Back_Door"], "#4E5434"),
    compound("Back_Step", BOXES["Back_Step"], "#B4B2A6"),
    compound("Canopy", _canopy_boxes(), "#8B939C"),
    ("Canopy_Column_1", "Paint", (0.6, 3.05, 0.6), (7.0, 1.675, -2.8), "#D6C3A3", 114, "prism",
     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL, boxes=_column_boxes(7.0, -2.8))),
    ("Canopy_Column_2", "Paint", (0.6, 3.05, 0.6), (7.0, 1.675, 2.8), "#D6C3A3", 114, "prism",
     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL, boxes=_column_boxes(7.0, 2.8))),
    bush("Bush_L", -6.7, 0.5, -4.2, 1.2, 0.7, 1.4, "#5A7830"),
    bush("Bush_R", 6.6, 0.5, -4.3, 1.2, 0.7, 1.2, "#5A7830"),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Vault_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Ground_Slab": 256, "Body": 256, "Roof": 256,
    "Foundation": 192, "Canopy": 192, "Entry_Surround": 192,
    "Chimney_L": 160, "Chimney_R": 160, "Win_Front_L": 160, "Win_Front_R": 160,
    "Win_Side": 160, "Win_Back": 160, "Door": 160, "Back_Door": 160,
    "Step_1": 128, "Step_2": 128, "Step_3": 128, "Lantern_L": 128, "Lantern_R": 128,
    "Plaque": 128, "Back_Step": 128, "Canopy_Column_1": 128, "Canopy_Column_2": 128,
    "Bush_L": 128, "Bush_R": 128,
}


def tile_rects():
    """Shelf pack of the 25 atlas tiles (rows sorted by tile size). Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 25 and tot == 2968 and len(HULL_PARTS) == 25 and not DETAIL_PARTS
    assert HULL_TRIS == 2968
    assert len(TILE_PX) == 25 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Vault_Paint" and PREFIX + "_ink" == "Vault_ink"
    for _n in ("Vault_Door", "Vault_Back_Door", "Vault_Win_Front_L", "Vault_Win_Front_R",
               "Vault_Win_Side", "Vault_Win_Back", "Vault_Canopy", "Vault_Canopy_Column_1",
               "Vault_Canopy_Column_2"):
        assert _n in PRESERVED, _n
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "bank-the-vault"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
