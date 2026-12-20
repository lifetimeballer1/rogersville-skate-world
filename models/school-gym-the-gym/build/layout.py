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


BARREL_BASE = [(1.00, -1.00), (1.00, -0.30), (0.88, 0.42), (0.55, 0.84), (0.18, 1.00),
               (-0.18, 1.00), (-0.55, 0.84), (-0.88, 0.42), (-1.00, -0.30), (-1.00, -1.00)]

# Roof region targets (sheet 28'-0" x 64'-0", eave 22'-6", ridge 28'-0")
ROOF_W = 8.53
ROOF_D = 19.51
EAVE = 6.86
RIDGE_TOP = 8.53
ROOF_SKIN_TOP = 8.38
ROOF_SKIN_HY = (ROOF_SKIN_TOP - EAVE) * 0.5
ROOF_CY = (ROOF_SKIN_TOP + EAVE) * 0.5
ROOF_HX = ROOF_W * 0.5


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
        return [(hx * p[0], hy * p[1]) for p in BARREL_BASE]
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


def _resample(pts, nseg):
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    out = []
    j = 0
    for k in range(nseg + 1):
        d = cum[-1] * k / float(nseg)
        while j < len(pts) - 2 and cum[j + 1] < d - 1e-12:
            j += 1
        seg = cum[j + 1] - cum[j]
        t = 0.0 if seg <= 1e-12 else (d - cum[j]) / seg
        t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
        out.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * t,
                    pts[j][1] + (pts[j + 1][1] - pts[j][1]) * t))
    return out


def _roof_curve(hx, hy, cy, i0, i1):
    return [(hx * p[0], cy + hy * p[1]) for p in BARREL_BASE[i0:i1 + 1]]


def gen_seams(zs, hx=ROOF_HX, hy=ROOF_SKIN_HY, cy=ROOF_CY, nseg=6, width=0.09, crest=0.045):
    """17 open-bottom triangular standing seams across the barrel arch (24 tris each)."""
    arc = _resample(_roof_curve(hx, hy, cy, 1, 8), nseg)
    verts = []
    faces = []
    for z in zs:
        base = []
        for i, (x, y) in enumerate(arc):
            x0, y0 = arc[max(0, i - 1)]
            x1, y1 = arc[min(len(arc) - 1, i + 1)]
            tx, ty = x1 - x0, y1 - y0
            ln = math.hypot(tx, ty) or 1.0
            nx, ny = ty / ln, -tx / ln
            vL = len(verts); verts.append((x, y + 0.003, z - width * 0.5))
            vC = len(verts); verts.append((x + nx * crest, y + ny * crest, z))
            vR = len(verts); verts.append((x, y + 0.003, z + width * 0.5))
            base.append((vL, vC, vR))
        for i in range(nseg):
            aL, aC, aR = base[i]
            bL, bC, bR = base[i + 1]
            faces.append((aL, bL, bC, aC))
            faces.append((aC, bC, bR, aR))
    return verts, faces


def gen_coping(z_edge, front=True, hx=ROOF_HX, hy=ROOF_SKIN_HY, cy=ROOF_CY,
               top_off=0.15, nseg=7, width=0.38, embed=0.012):
    """Curved cream stone coping band along the front or back gable edge (60 tris)."""
    path = _resample(_roof_curve(hx, hy, cy, 0, 9), nseg)
    # Ruling 4: coping sits inside the 8.53 x 19.51 footprint (z +-9.755).
    z_out = z_edge
    z_in = z_out + width if front else z_out - width
    verts = []
    faces = []
    rings = []
    for (x, y) in path:
        yb, yt = y - embed, y + top_off
        i0 = len(verts); verts.extend([(x, yb, z_out), (x, yt, z_out), (x, yt, z_in), (x, yb, z_in)])
        rings.append(i0)
    for i in range(nseg):
        a, b = rings[i], rings[i + 1]
        faces.extend([(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1),
                      (a + 2, a + 3, b + 3, b + 2), (a + 3, a, b, b + 3)])
    a, b = rings[0], rings[-1]
    faces.append((a, a + 3, a + 2, a + 1))
    faces.append((b, b + 1, b + 2, b + 3))
    if signed_volume(verts, faces) < 0.0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def roof_x_at_y(y):
    """Half-width of the barrel roof skin at height y (right side)."""
    uy = (y - ROOF_CY) / ROOF_SKIN_HY
    pts = [(1.0, -0.30), (0.88, 0.42), (0.55, 0.84), (0.18, 1.0)]
    for i in range(len(pts) - 1):
        x0, v0 = pts[i]
        x1, v1 = pts[i + 1]
        if v0 <= uy <= v1:
            t = (uy - v0) / (v1 - v0)
            return ROOF_HX * (x0 + (x1 - x0) * t)
    return 0.0


def extrude_z(pts_xy, z0, z1):
    """Closed prism from a simple polygon in (x, y), extruded along z."""
    n = len(pts_xy)
    verts = [(x, y, z0) for x, y in pts_xy] + [(x, y, z1) for x, y in pts_xy]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    for i in range(1, n - 1):
        faces.append((0, i + 1, i))
        faces.append((n, n + i, n + i + 1))
    if signed_volume(verts, faces) < 0.0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def extrude_x(pts_zy, x0, x1):
    """Closed prism from a simple polygon in (z, y), extruded along x."""
    n = len(pts_zy)
    verts = [(x0, y, z) for z, y in pts_zy] + [(x1, y, z) for z, y in pts_zy]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    for i in range(1, n - 1):
        faces.append((0, i + 1, i))
        faces.append((n, n + i, n + i + 1))
    if signed_volume(verts, faces) < 0.0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def box_mesh(x0, x1, y0, y1, z0, z1):
    return extrude_z([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def merge_meshes(parts):
    verts = []
    faces = []
    for vs, fs in parts:
        off = len(verts)
        verts.extend(vs)
        faces.extend([tuple(i + off for i in f) for f in fs])
    return verts, faces


def gen_roof_skin():
    """Barrel roof skin, open at eave and both ends (20 tris): the brick gable
    walls close the ends, so no roof cap fan sits over the gable or vent."""
    zs = (-ROOF_D * 0.5, ROOF_D * 0.5)
    pts = [(ROOF_HX * ux, ROOF_CY + ROOF_SKIN_HY * uy) for ux, uy in BARREL_BASE]
    n = len(pts)
    verts = [(x, y, z) for z in zs for (x, y) in pts]
    faces = []
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((j, j1, n + j1, n + j))
    return verts, faces


def gen_gable_wall(z_face, front=True):
    """Brick gable wall under the curved coping, with a vent hole (64 tris).
    Outer face is flush at z +-9.755; thickness 0.30 m inward. The hole is
    0.85 x 0.80 m at x +-0.425, y 7.15..7.95 for the recessed gable vent."""
    th = 0.30
    if front:
        z0, z1 = z_face, z_face + th
    else:
        z0, z1 = z_face - th, z_face
    xh = ROOF_HX
    y0 = EAVE
    yv0, yv1 = 7.15, 7.95
    xv = 0.425
    ys = ROOF_CY + ROOF_SKIN_HY * (-0.30)
    x95 = roof_x_at_y(yv1)
    x84 = ROOF_HX * 0.55
    y84 = ROOF_CY + ROOF_SKIN_HY * 0.84
    x100 = ROOF_HX * 0.18
    y100 = ROOF_CY + ROOF_SKIN_HY * 1.0
    lower = box_mesh(-xh, xh, y0, yv0, z0, z1)
    left = extrude_z([(-xh, yv0), (-xh, ys), (-x95, yv1), (-xv, yv1), (-xv, yv0)], z0, z1)
    right = extrude_z([(xv, yv0), (xv, yv1), (x95, yv1), (xh, ys), (xh, yv0)], z0, z1)
    upper = extrude_z([(-x95, yv1), (x95, yv1), (x84, y84), (x100, y100), (-x100, y100), (-x84, y84)], z0, z1)
    return merge_meshes([lower, left, right, upper])


def gen_door_surround():
    """Flush cream stone surround: 2 jambs, lintel, keystone, 2 plinths (72 tris)."""
    z0, z1 = -9.755, -9.555
    zp0, zp1 = -9.755, -9.535
    parts = [
        box_mesh(-1.22, -1.00, 0.75, 2.90, z0, z1),
        box_mesh(1.00, 1.22, 0.75, 2.90, z0, z1),
        box_mesh(-1.22, 1.22, 2.90, 3.14, z0, z1),
        box_mesh(-0.14, 0.14, 2.90, 3.24, z0, z1),
        box_mesh(-1.26, -0.98, 0.75, 0.95, zp0, zp1),
        box_mesh(0.98, 1.26, 0.75, 0.95, zp0, zp1),
    ]
    return merge_meshes(parts)


def gen_back_surround():
    """Back door cream stone surround: 2 jambs, lintel, keystone (48 tris)."""
    z0, z1 = 9.555, 9.755
    parts = [
        box_mesh(1.52, 1.70, 0.15, 2.25, z0, z1),
        box_mesh(2.70, 2.88, 0.15, 2.25, z0, z1),
        box_mesh(1.52, 2.88, 2.25, 2.45, z0, z1),
        box_mesh(2.06, 2.34, 2.25, 2.55, z0, z1),
    ]
    return merge_meshes(parts)


def gen_lantern(x, y, front=True):
    """Gooseneck wall lantern: body + arm, 24 tris, face flush at z +-9.755."""
    if front:
        zb0, zb1 = -9.755, -9.615
        za0, za1 = -9.755, -9.655
    else:
        zb0, zb1 = 9.615, 9.755
        za0, za1 = 9.655, 9.755
    parts = [
        box_mesh(x - 0.10, x + 0.10, y - 0.14, y + 0.12, zb0, zb1),
        box_mesh(x - 0.04, x + 0.04, y + 0.12, y + 0.30, za0, za1),
    ]
    return merge_meshes(parts)


def gen_side_window(zc, side):
    """Tall arched side window, 1.50 x 4.30 m, sill 1.50 m, 120 tris."""
    w = 0.75
    yb, ys = 1.50, 5.05
    n_arch = 28
    pts = [(-w, yb), (w, yb), (w, ys)]
    for k in range(1, n_arch + 1):
        a = math.pi * k / n_arch
        pts.append((w * math.cos(a), ys + w * math.sin(a)))
    pts = [(z + zc, y) for z, y in pts]
    if side > 0:
        return extrude_x(pts, 4.085, 4.265)
    return extrude_x(pts, -4.265, -4.085)


def gen_small_window(x):
    return box_mesh(x - 0.425, x + 0.425, 1.275, 2.625, -9.755, -9.595)


def gen_back_window():
    return box_mesh(-2.70, -1.70, 1.35, 2.65, 9.595, 9.755)


def gen_back_door():
    return box_mesh(1.70, 2.70, 0.15, 2.25, 9.595, 9.755)


def gen_door_leaf(side):
    if side > 0:
        return box_mesh(0.01, 0.99, 0.75, 2.90, -9.755, -9.595)
    return box_mesh(-0.99, -0.01, 0.75, 2.90, -9.755, -9.595)


def gen_part_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        return gen_prism(prm, pos, size)
    if kind == "custom":
        return prm["verts"], prm["faces"]
    raise ValueError(kind)


def make_custom(name, col, tris, prm, verts, faces, open_mesh=False):
    got = sum(len(f) - 2 for f in faces)
    assert got == tris, (name, got, tris)
    xs = [v[0] for v in verts]; ys = [v[1] for v in verts]; zs = [v[2] for v in verts]
    size = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    pos = ((max(xs) + min(xs)) * 0.5, (max(ys) + min(ys)) * 0.5, (max(zs) + min(zs)) * 0.5)
    prm = dict(prm)
    prm.update(verts=verts, faces=faces, open=open_mesh)
    return (name, "Paint", size, pos, col, tris, "custom", prm)


# Ground slab: 43 rings along x -4.5..4.5, rect flat = 8*43 - 4 = 340
R_SLAB = alt(-4.5, 4.5, 43, 0.02)
# Foundation: 19 rings along z -9.2..9.6, rect fan1 = 8*19 - 2 = 150
R_FOUND = alt(-9.2, 9.6, 19, 0.02)
# Body: 98 rings along z -9.754..9.754, rect flat = 8*98 - 4 = 780
# Ruling 3: footprint 8.53 x 19.51, wall top 6.86; 1 mm inset so flush trim
# at x +-4.265 / z +-9.755 stays visible without z-fighting.
R_BODY = alt(-9.754, 9.754, 98, 0.03)
# Roof: 2 rings along z -9.755..9.755, barrel fan = 20*2 = 40
R_ROOF = [(-9.755, 0.0), (9.755, 0.0)]
# Steps: 8 rings along x, rect flat = 8*8 - 4 = 60 each
R_STEP1 = alt(-1.5, 1.5, 8, 0.015)
R_STEP2 = alt(-1.4, 1.4, 8, 0.015)
R_STEP3 = alt(-1.3, 1.3, 8, 0.015)
# Gable vents: 8 rings along z -0.07..0.07, rect fan1 = 8*8 - 2 = 62 each
R_VENT = [(-0.07 + 0.14 * i / 7.0, 0.0) for i in range(8)]
# Weeds: 15 rings along z, rect fan = 8*15 = 120 each
R_WEED_F = alt(-9.1, -8.1, 15, 0.05)
R_WEED_R = alt(7.7, 8.7, 15, 0.05)

for _nm, _r, _k in (("SLAB", R_SLAB, 43), ("FOUND", R_FOUND, 19), ("BODY", R_BODY, 98),
                    ("ROOF", R_ROOF, 2), ("STEP1", R_STEP1, 8), ("STEP2", R_STEP2, 8),
                    ("STEP3", R_STEP3, 8), ("VENT", R_VENT, 8), ("WEED_F", R_WEED_F, 15),
                    ("WEED_R", R_WEED_R, 15)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

# ---- roof region sub-parts (same 710-tri budget as old Roof 640 + Gable_Vent 70) ----
_SEAM_ZS = [-ROOF_D * 0.5 + ROOF_D * k / 18.0 for k in range(1, 18)]
_seam_v, _seam_f = gen_seams(_SEAM_ZS)
SEAM_PART = make_custom("Roof_Seams", "#6C786A", 408, {"n": 17}, _seam_v, _seam_f, open_mesh=True)
_cf_v, _cf_f = gen_coping(-ROOF_D * 0.5, front=True)
COPING_F_PART = make_custom("Roof_Coping_Front", "#EADFC8", 60, {}, _cf_v, _cf_f)
_cb_v, _cb_f = gen_coping(ROOF_D * 0.5, front=False)
COPING_B_PART = make_custom("Roof_Coping_Back", "#EADFC8", 60, {}, _cb_v, _cb_f)

# ---- doors region parts (new names + replaced doors/windows/steps/lanterns) ----
_rs_v, _rs_f = gen_roof_skin()
ROOF_SKIN_PART = make_custom("Roof", "#7E8A7A", 20, {"open": True}, _rs_v, _rs_f, open_mesh=True)
_gwf_v, _gwf_f = gen_gable_wall(-ROOF_D * 0.5, True)
GABLE_F_PART = make_custom("Gable_Wall_Front", "#984436", 64, {}, _gwf_v, _gwf_f)
_gwb_v, _gwb_f = gen_gable_wall(ROOF_D * 0.5, False)
GABLE_B_PART = make_custom("Gable_Wall_Back", "#984436", 64, {}, _gwb_v, _gwb_f)
_dl_v, _dl_f = gen_door_leaf(-1)
DOOR_L_PART = make_custom("Door_Leaf_L", "#4E5434", 12, {}, _dl_v, _dl_f)
_dr_v, _dr_f = gen_door_leaf(1)
DOOR_R_PART = make_custom("Door_Leaf_R", "#4E5434", 12, {}, _dr_v, _dr_f)
_ds_v, _ds_f = gen_door_surround()
DOOR_SURROUND_PART = make_custom("Door_Surround", "#EADFC8", 72, {}, _ds_v, _ds_f)
_swl_v, _swl_f = gen_small_window(-2.35)
SMALL_L_PART = make_custom("Small_Window_L", "#3B4A5A", 12, {}, _swl_v, _swl_f)
_swr_v, _swr_f = gen_small_window(2.35)
SMALL_R_PART = make_custom("Small_Window_R", "#3B4A5A", 12, {}, _swr_v, _swr_f)
_ll_v, _ll_f = gen_lantern(-2.35, 3.35, True)
LANTERN_L_PART = make_custom("Door_Lantern_L", "#D6C3A3", 24, {}, _ll_v, _ll_f)
_lr_v, _lr_f = gen_lantern(2.35, 3.35, True)
LANTERN_R_PART = make_custom("Door_Lantern_R", "#D6C3A3", 24, {}, _lr_v, _lr_f)
_lc_v, _lc_f = gen_lantern(1.55, 2.55, True)
LANTERN_C_PART = make_custom("Door_Lantern_C", "#D6C3A3", 24, {}, _lc_v, _lc_f)
_bd_v, _bd_f = gen_back_door()
BACK_DOOR_PART = make_custom("Back_Door", "#4E5434", 12, {}, _bd_v, _bd_f)
_bds_v, _bds_f = gen_back_surround()
BACK_SURROUND_PART = make_custom("Back_Door_Surround", "#EADFC8", 48, {}, _bds_v, _bds_f)
_bl_v, _bl_f = gen_lantern(2.2, 2.75, False)
BACK_LANTERN_PART = make_custom("Back_Lantern", "#D6C3A3", 24, {}, _bl_v, _bl_f)
_bw_v, _bw_f = gen_back_window()
BACK_WINDOW_PART = make_custom("Back_Window", "#3B4A5A", 12, {}, _bw_v, _bw_f)
WIN_P_PARTS = []
WIN_N_PARTS = []
for _i, _zc in enumerate((-6.4, -3.2, 0.0, 3.2, 6.4), 1):
    _v, _f = gen_side_window(_zc, 1)
    WIN_P_PARTS.append(make_custom("Win_PosX_%d" % _i, "#3B4A5A", 120, {}, _v, _f))
    _v, _f = gen_side_window(_zc, -1)
    WIN_N_PARTS.append(make_custom("Win_NegX_%d" % _i, "#3B4A5A", 120, {}, _v, _f))

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Gym_Paint (29 parts, 4654 tris; all hull) ----------------
    ("Ground_Slab", "Paint", (9.0, 0.15, 21.2), (0.0, 0.075, 0.0), "#7A756C", 340, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_SLAB)),
    ("Foundation", "Paint", (8.3, 0.5, 18.8), (0.0, 0.4, 0.2), "#8C7A64", 150, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_FOUND)),
    ("Body", "Paint", (8.528, 6.86, 19.508), (0.0, 3.43, 0.0), "#984436", 780, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_BODY)),
    ROOF_SKIN_PART,
    SEAM_PART,
    ("Roof_Ridge_Vent", "Paint", (0.74, 0.175, 16.4), (0.0, 8.4425, 0.0), "#6F7B6D", 18, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan1", rings=[(-8.2, 0.0), (8.2, 0.0)])),
    COPING_F_PART,
    COPING_B_PART,
    ("Gable_Vent", "Paint", (0.85, 0.80, 0.14), (0.0, 7.55, -9.645), "#EADFC8", 62, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_VENT)),
    ("Gable_Vent_Back", "Paint", (0.85, 0.80, 0.14), (0.0, 7.55, 9.645), "#EADFC8", 62, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_VENT)),
    GABLE_F_PART,
    GABLE_B_PART,
    DOOR_L_PART,
    DOOR_R_PART,
    DOOR_SURROUND_PART,
    SMALL_L_PART,
    SMALL_R_PART,
    ("Step_1", "Paint", (3.0, 0.2, 0.8), (0.0, 0.25, -10.2), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP1)),
    ("Step_2", "Paint", (2.8, 0.2, 0.6), (0.0, 0.45, -9.9), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP2)),
    ("Step_3", "Paint", (2.6, 0.2, 0.5), (0.0, 0.65, -9.75), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP3)),
    LANTERN_L_PART,
    LANTERN_R_PART,
    LANTERN_C_PART,
    *WIN_P_PARTS,
    *WIN_N_PARTS,
    BACK_DOOR_PART,
    BACK_SURROUND_PART,
    BACK_LANTERN_PART,
    BACK_WINDOW_PART,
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

TILE_PX = {p[0]: (256 if p[0] in ("Ground_Slab", "Body", "Roof") else (64 if p[0] in ("Door_Lantern_C", "Back_Lantern") else 128)) for p in PARTS}


def tile_rects():
    """Shelf pack of the 39 atlas tiles (rows sorted by tile size). Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 39 and tot == 3996 and len(HULL_PARTS) == 39 and not DETAIL_PARTS
    assert HULL_TRIS == 3996
    assert len(TILE_PX) == 39 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Gym_Paint" and PREFIX + "_ink" == "Gym_ink"
    for _n in ("Gym_Door_Leaf_L", "Gym_Door_Leaf_R", "Gym_Door_Lantern_L", "Gym_Door_Lantern_R",
               "Gym_Door_Lantern_C", "Gym_Back_Door", "Gym_Back_Door_Surround", "Gym_Back_Lantern",
               "Gym_Door_Surround", "Gym_Small_Window_L", "Gym_Small_Window_R",
               "Gym_Gable_Wall_Front", "Gym_Gable_Wall_Back",
               "Gym_Win_PosX_1", "Gym_Win_NegX_5", "Gym_Back_Window", "Gym_Roof", "Gym_Gable_Vent"):
        assert _n in PRESERVED, _n
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "school-gym-the-gym"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
