"""<!-- FO7-layout -->
<!-- FO6-layout -->
<!-- FO5-layout -->
<!-- FO4-layout -->
# fixpass2-farm-the-orchard-move-tractor-posts
Shared layout for farm-the-orchard (spec models/specs/farm-the-orchard.md).

The Orchard farmstead on a 24 x 18 x 9 m module (bounds x -12..12, y 0..9,
z -9..9). Part table in SPEC coordinates (x right, y up, z depth; front = -Z,
barn doors / shed opening / tractor face -Z; silo rear-right +X +Z). Blender
coords = (x, -z, y). Used by paint_atlas.py (system Python), precheck_layout.py
and build_farm_the_orchard.py (in Blender). Pure-Python prism generator lives
here so the precheck and the Blender builder run the same code.

Tri accounting: 42 hull parts, 0 detail. Spec table sums to 5996 (cap 6000).
Closed solids always have an even tri count (2V - 4 per shell); the prism
generator gives 2nk (fan caps), 2nk - 2 (fan1: one fan cap, one flat cap) or
2nk - 4 (flat caps) tris for an n-sided profile with k rings. Every spec row
is met exactly except Crate_1: 92 tris (spec 90; a rectangular prism gives
8k, 8k - 2 or 8k - 4 tris, so 90 is not reachable) -> paint 5998, ink 5998,
total 11996 (caps 6000 / 20000). Profiles: Silo_Body is a 14-gon (spec says
12-sided; 12-gon cannot give 390 tris), Silo_Cap a 17-gon dome, tractor
wheels are 9-gons (spec 12-sided rear / 10-sided front; 9-gon hits 90 and 70
exactly), tree trunks/canopies use 5..12-gons.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Farm"
ROOT_NAME = "farm-the-orchard"
PAINTED_MAT = "mat_farm-the-orchard"
ATLAS_IMG = "TX_Farm_paint"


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
        # folded gable roof slab in (u=x, v=y): ridge at v=+1, eaves at v=-1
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
    cx, cy, cz = pos
    sx, sy, sz = size
    if axis == "z":
        hx, hy = sx * 0.5, sy * 0.5
    elif axis == "x":
        hx, hy = sy * 0.5, sz * 0.5
    else:
        hx, hy = sx * 0.5, sz * 0.5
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
            if axis == "y":
                faces.append((a, d2, c2, b))
            else:
                faces.append((a, b, c2, d2))
    last = (k - 1) * n
    if cap in ("fan", "fan1"):
        i0 = len(verts); verts.append(centroid(verts[0:n]))
        for j in range(n):
            j1 = (j + 1) % n
            if axis == "y":
                faces.append((i0, j, j1))
            else:
                faces.append((i0, j1, j))
    if cap == "fan":
        i1 = len(verts); verts.append(centroid(verts[last:last + n]))
        for j in range(n):
            j1 = (j + 1) % n
            if axis == "y":
                faces.append((i1, last + j1, last + j))
            else:
                faces.append((i1, last + j, last + j1))
    else:
        if axis == "y":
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


# Ground slab: 50 rings along x -12..12, alternating 0 / 0.025 m terrain dips. 8*50 = 400
R_GROUND = alt(-12.0, 12.0, 50, 0.025)
# Barn body: 85 rings along x -10.5..1.5, alternating 0 / 0.03 m board-and-batten grooves. 8*85 = 680
R_BARN = alt(-10.5, 1.5, 85, 0.03)
# Barn roof: 25 rings along z -1.9..6.9, alternating 0 / 0.035 m corrugation ribs. 20*25 = 500
R_BROOF = alt(-1.9, 6.9, 25, 0.035)
# Barn door: 19 rings along y 0.3..3.1, alternating 0 / 0.025 m rail relief. 8*19-2 = 150
R_DOOR = alt(0.3, 3.1, 19, 0.025)
# Loft windows: 9 rings along y 2.9..3.9, alternating 0 / 0.03 m sash relief. 8*9-2 = 70
R_WIN = alt(2.9, 3.9, 9, 0.03)
# Silo body: 14 rings along y 0.3..8.3, alternating 0 / 0.035 m rib bands; ngon14 fan1 = 28*14-2 = 390
R_SILO = alt(0.3, 8.3, 14, 0.035)
# Silo cap: 5 rings along y 8.3..9.0, dome scales; ngon17 fan = 34*5 = 170
R_SCAP = [(round(8.3 + 0.7 * i / 4.0, 5), 0.0) for i in range(5)]
S_SCAP = [(1.0, 1.0), (0.99, 0.99), (0.88, 0.88), (0.66, 0.66), (0.30, 0.30)]
# Silo ladder: 15 rings along y 0.3..8.3, alternating 0 / 0.04 m rung relief. 8*15 = 120
R_LADDER = alt(0.3, 8.3, 15, 0.04)
# Shed body: 43 rings along x 5.5..10.5, alternating 0 / 0.03 m batten grooves. 8*43-4 = 340
R_SHED = alt(5.5, 10.5, 43, 0.03)
# Shed roof: 29 rings along z -4.7..-0.3, alternating 0 / 0.02 m tin ribs. 8*29-2 = 230
R_SROOF = alt(-4.7, -0.3, 29, 0.02)
# Shed posts: 5 rings along y 0.30..2.90, rect fan = 40
R_SPOST = lin(0.30, 2.90, 5, [0.012, 0.0, 0.010, 0.0, 0.012])
# Tree 1 trunk: 5 rings along y 0.3..2.1, ngon7 fan = 70
R_T1T = lin(0.3, 2.1, 5, [0.0, 0.02, 0.02, 0.025, 0.03])
S_T1T = [(1.0, 1.0), (0.95, 0.95), (0.88, 0.88), (0.80, 0.80), (0.68, 0.68)]
# Tree 1 canopy: 15 rings along y 2.1..4.9, ngon12 fan = 360
R_T1C = alt(2.1, 4.9, 15, 0.05)
S_T1C = [(0.48, 0.50), (0.70, 0.66), (0.86, 0.82), (0.96, 0.92), (1.00, 1.00),
         (0.94, 0.98), (1.00, 0.96), (0.95, 1.00), (0.88, 0.92), (0.98, 0.95),
         (0.90, 0.90), (0.82, 0.86), (0.72, 0.74), (0.56, 0.60), (0.34, 0.38)]
# Tree 2 trunk: 5 rings along y 0.3..1.7, ngon5 fan = 50
R_T2T = lin(0.3, 1.7, 5, [0.0, 0.02, 0.02, 0.02, 0.025])
S_T2T = [(1.0, 1.0), (0.94, 0.94), (0.86, 0.86), (0.78, 0.78), (0.70, 0.70)]
# Tree 2 canopy: 12 rings along y 1.7..3.7, ngon10 fan = 240
R_T2C = alt(1.7, 3.7, 12, 0.045)
S_T2C = [(0.50, 0.52), (0.74, 0.70), (0.90, 0.86), (0.98, 0.95), (1.00, 1.00), (0.93, 0.97),
         (1.00, 0.93), (0.92, 1.00), (0.84, 0.88), (0.98, 0.90), (0.74, 0.78), (0.44, 0.48)]
# Tree 3 trunk: 4 rings along y 0.3..1.5, ngon6 flat = 44
R_T3T = lin(0.3, 1.5, 4, [0.0, 0.015, 0.02, 0.035])
S_T3T = [(1.0, 1.0), (0.93, 0.93), (0.84, 0.84), (0.74, 0.74)]
# Tree 3 canopy: 8 rings along y 1.5..3.3, ngon12 fan1 = 24*8-2 = 190
R_T3C = alt(1.5, 3.3, 8, 0.04)
S_T3C = [(0.46, 0.48), (0.68, 0.64), (0.86, 0.82), (0.94, 0.90), (1.00, 1.00), (0.96, 0.98),
         (0.86, 0.90), (0.52, 0.56)]
# Tree 4 trunk: 4 rings along y 0.3..1.3, ngon5 fan = 40
R_T4T = lin(0.3, 1.3, 4, [0.0, 0.015, 0.02, 0.03])
S_T4T = [(1.0, 1.0), (0.92, 0.92), (0.84, 0.84), (0.74, 0.74)]
# Tree 4 canopy: 8 rings along y 1.3..2.9, ngon10 fan = 160
R_T4C = alt(1.3, 2.9, 8, 0.04)
S_T4C = [(0.46, 0.48), (0.68, 0.64), (0.86, 0.84), (0.94, 0.90), (1.00, 1.00), (0.96, 0.96),
         (0.84, 0.88), (0.50, 0.56)]
# Tractor body: 29 rings along z -3.7..-1.1, rect fan1 = 8*29-2 = 230; hood tapers toward -Z
R_TBODY = alt(-4.2, -1.6, 29, 0.02)
S_TBODY = [(s, 1.0) for s in (0.84, 0.87, 0.90, 0.92, 0.94, 0.96, 0.97, 0.98, 0.99, 1.0,
                              1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,
                              1.0, 0.99, 0.98, 0.99, 1.0, 0.99, 1.0, 0.99, 0.97)]
# Rear wheels: 5 rings along x, ngon9 fan = 90 (RL x 0.45..0.79, RR x 2.01..2.35)
R_WRL = lin(0.45, 0.79, 5, [0.075, 0.0, 0.02, 0.0, 0.075])
R_WRR = lin(2.01, 2.35, 5, [0.075, 0.0, 0.02, 0.0, 0.075])
# Front wheels: 4 rings along x, ngon9 fan1 = 18*4-2 = 70 (FL x 0.59..0.85, FR x 1.95..2.21)
R_WFL = lin(0.59, 0.85, 4, [0.055, 0.0, 0.0, 0.055])
R_WFR = lin(1.95, 2.21, 4, [0.055, 0.0, 0.0, 0.055])
# Tractor seat: 9 rings along y 1.7..2.2, rect fan1 = 70
R_SEAT = lin(1.7, 2.2, 9, [0.10, 0.06, 0.02, 0.0, 0.0, 0.02, 0.05, 0.08, 0.12])
# Crates: Crate_1 rect flat k=12 = 92 (spec 90); Crate_2 rect fan k=10 = 80;
# fruit crates rect flat k=13 = 100
R_CRATE1 = alt(0.3, 1.1, 12, 0.025)
R_CRATE2 = alt(0.3, 1.0, 10, 0.022)
R_FCRATE1 = alt(0.3, 1.0, 13, 0.022)
R_FCRATE2 = alt(1.0, 1.7, 13, 0.022)
# Barrel: 5 rings along y 0.3..1.3, ngon10 fan = 100
R_BARREL = lin(0.3, 1.3, 5, [0.10, 0.02, 0.0, 0.02, 0.10])
# Pallets: 8 rings along z -3.5..-2.3, rect flat = 60
R_PALLET = alt(-3.5, -2.3, 8, 0.015)
# Tilled rows: 8 rings along z, rect flat = 60 (furrow valleys at rings 1, 3, 5)
ROW_INS = [0.0, 0.04, 0.0, 0.04, 0.0, 0.04, 0.0, 0.0]
R_ROW1 = lin(0.5, 1.5, 8, ROW_INS)
R_ROW2 = lin(2.1, 3.1, 8, ROW_INS)
R_ROW3 = lin(3.7, 4.7, 8, ROW_INS)
# Fence posts: 6 rings along y 0.3..1.4, rect flat = 44
R_FPOST = lin(0.3, 1.4, 6, [0.015, 0.0, 0.012, 0.014, 0.0, 0.018])
# Fence rails: 8 rings along x 4.7..11.7, rect flat = 60
R_FRAIL = lin(4.7, 11.7, 8, [0.02, 0.0, 0.012, 0.0, 0.015, 0.0, 0.012, 0.02])

for _nm, _r, _k in (("GROUND", R_GROUND, 50), ("BARN", R_BARN, 85), ("BROOF", R_BROOF, 25),
                    ("DOOR", R_DOOR, 19), ("WIN", R_WIN, 9), ("SILO", R_SILO, 14),
                    ("SCAP", R_SCAP, 5), ("LADDER", R_LADDER, 15), ("SHED", R_SHED, 43),
                    ("SROOF", R_SROOF, 29), ("SPOST", R_SPOST, 5), ("T1T", R_T1T, 5),
                    ("T1C", R_T1C, 15), ("T2T", R_T2T, 5), ("T2C", R_T2C, 12), ("T3T", R_T3T, 4),
                    ("T3C", R_T3C, 8), ("T4T", R_T4T, 4), ("T4C", R_T4C, 8), ("TBODY", R_TBODY, 29),
                    ("WRL", R_WRL, 5), ("WRR", R_WRR, 5), ("WFL", R_WFL, 4), ("WFR", R_WFR, 4),
                    ("SEAT", R_SEAT, 9), ("CRATE1", R_CRATE1, 12), ("CRATE2", R_CRATE2, 10),
                    ("FCRATE1", R_FCRATE1, 13), ("FCRATE2", R_FCRATE2, 13), ("BARREL", R_BARREL, 5),
                    ("PALLET", R_PALLET, 8), ("ROW1", R_ROW1, 8), ("ROW2", R_ROW2, 8),
                    ("ROW3", R_ROW3, 8), ("FPOST", R_FPOST, 6), ("FRAIL", R_FRAIL, 8)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm
for _nm, _s, _k in (("SCAP", S_SCAP, 5), ("T1T", S_T1T, 5), ("T1C", S_T1C, 15), ("T2T", S_T2T, 5),
                    ("T2C", S_T2C, 12), ("T3T", S_T3T, 4), ("T3C", S_T3C, 8), ("T4T", S_T4T, 4),
                    ("T4C", S_T4C, 8), ("TBODY", S_TBODY, 29)):
    assert len(_s) == _k, (_nm, len(_s), _k)

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Farm_Paint (42 parts, 5998 tris; all hull) ----------------
    ("Ground_Slab", "Paint", (24.0, 0.3, 18.0), (0.0, 0.15, 0.0), "#6E7048", 400, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_GROUND)),
    ("Barn_Body", "Paint", (12.0, 4.2, 8.0), (-4.5, 2.4, 2.5), "#D6C3A3", 680, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_BARN)),
    ("Barn_Roof", "Paint", (12.8, 2.3, 8.8), (-4.5, 5.65, 2.5), "#A6512A", 500, "prism",
     dict(axis="z", prof="gable", c=0.0, cap="fan", rings=R_BROOF)),
    ("Barn_Door", "Paint", (2.4, 2.8, 0.16), (-4.5, 1.7, -1.60), "#6A5040", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Barn_Win_L", "Paint", (1.0, 1.0, 0.16), (-8.2, 3.4, -1.60), "#3B4A5A", 70, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_WIN)),
    ("Barn_Win_R", "Paint", (1.0, 1.0, 0.16), (-0.8, 3.4, -1.60), "#3B4A5A", 70, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_WIN)),
    ("Silo_Body", "Paint", (3.2, 8.0, 3.2), (4.2, 4.3, 4.6), "#D6C3A3", 390, "prism",
     dict(axis="y", prof="ngon14", c=0.0, cap="fan1", rings=R_SILO)),
    ("Silo_Cap", "Paint", (3.4, 0.7, 3.4), (4.2, 8.65, 4.6), "#A6512A", 170, "prism",
     dict(axis="y", prof="ngon17", c=0.0, cap="fan", rings=R_SCAP, scale=S_SCAP)),
    ("Silo_Ladder", "Paint", (0.5, 8.0, 0.2), (4.2, 4.3, 2.95), "#6A5040", 120, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_LADDER)),
    ("Shed_Body", "Paint", (5.0, 2.6, 3.8), (8.0, 1.6, -2.5), "#D6C3A3", 340, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_SHED)),
    ("Shed_Roof", "Paint", (5.6, 0.3, 4.4), (8.0, 3.05, -2.5), "#A6512A", 230, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_SROOF)),
    ("Shed_Post_L", "Paint", (0.14, 2.6, 0.14), (5.7, 1.6, -4.50), "#6A5040", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_SPOST)),
    ("Shed_Post_R", "Paint", (0.14, 2.6, 0.14), (10.3, 1.6, -4.50), "#6A5040", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_SPOST)),
    ("Tree1_Trunk", "Paint", (0.5, 1.8, 0.5), (-7.4, 1.2, -7.2), "#6A5040", 70, "prism",
     dict(axis="y", prof="ngon7", c=0.0, cap="fan", rings=R_T1T, scale=S_T1T)),
    ("Tree1_Canopy", "Paint", (3.8, 2.8, 3.6), (-7.4, 3.5, -7.2), "#5A7830", 360, "prism",
     dict(axis="y", prof="ngon12", c=0.0, cap="fan", rings=R_T1C, scale=S_T1C)),
    ("Tree2_Trunk", "Paint", (0.4, 1.4, 0.4), (-2.0, 1.0, -5.8), "#6A5040", 50, "prism",
     dict(axis="y", prof="ngon5", c=0.0, cap="fan", rings=R_T2T, scale=S_T2T)),
    ("Tree2_Canopy", "Paint", (2.6, 2.0, 2.4), (-2.0, 2.7, -5.8), "#5A7830", 240, "prism",
     dict(axis="y", prof="ngon10", c=0.0, cap="fan", rings=R_T2C, scale=S_T2C)),
    ("Tree3_Trunk", "Paint", (0.34, 1.2, 0.34), (2.2, 0.9, -6.4), "#6A5040", 44, "prism",
     dict(axis="y", prof="ngon6", c=0.0, cap="flat", rings=R_T3T, scale=S_T3T)),
    ("Tree3_Canopy", "Paint", (2.0, 1.8, 2.0), (2.2, 2.4, -6.4), "#5A7830", 190, "prism",
     dict(axis="y", prof="ngon12", c=0.0, cap="fan1", rings=R_T3C, scale=S_T3C)),
    ("Tree4_Trunk", "Paint", (0.3, 1.0, 0.3), (10.2, 0.8, -6.6), "#6A5040", 40, "prism",
     dict(axis="y", prof="ngon5", c=0.0, cap="fan", rings=R_T4T, scale=S_T4T)),
    ("Tree4_Canopy", "Paint", (1.8, 1.6, 1.8), (10.2, 2.1, -6.6), "#5A7830", 160, "prism",
     dict(axis="y", prof="ngon10", c=0.0, cap="fan", rings=R_T4C, scale=S_T4C)),
    ("Tractor_Body", "Paint", (1.4, 1.0, 2.6), (1.4, 1.3, -2.9), "#C97A3F", 230, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_TBODY, scale=S_TBODY)),
    ("Tractor_Wheel_RL", "Paint", (0.34, 1.2, 1.1), (0.62, 0.9, -2.1), "#2B2A28", 90, "prism",
     dict(axis="x", prof="ngon9", c=0.0, cap="fan", rings=R_WRL)),
    ("Tractor_Wheel_RR", "Paint", (0.34, 1.2, 1.1), (2.18, 0.9, -2.1), "#2B2A28", 90, "prism",
     dict(axis="x", prof="ngon9", c=0.0, cap="fan", rings=R_WRR)),
    ("Tractor_Wheel_FL", "Paint", (0.26, 0.9, 0.8), (0.72, 0.75, -3.7), "#2B2A28", 70, "prism",
     dict(axis="x", prof="ngon9", c=0.0, cap="fan1", rings=R_WFL)),
    ("Tractor_Wheel_FR", "Paint", (0.26, 0.9, 0.8), (2.08, 0.75, -3.7), "#2B2A28", 70, "prism",
     dict(axis="x", prof="ngon9", c=0.0, cap="fan1", rings=R_WFR)),
    ("Tractor_Seat", "Paint", (0.6, 0.5, 0.6), (1.4, 1.95, -2.4), "#43332A", 70, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_SEAT)),
    ("Crate_1", "Paint", (1.0, 0.8, 1.0), (-8.8, 0.7, -2.6), "#8C7A64", 92, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CRATE1)),
    ("Crate_2", "Paint", (0.9, 0.7, 0.9), (-7.6, 0.65, -2.5), "#8C7A64", 80, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_CRATE2)),
    ("Fruit_Crate_1", "Paint", (1.2, 0.7, 0.9), (-4.0, 0.65, -2.6), "#8C7A64", 100, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FCRATE1)),
    ("Fruit_Crate_2", "Paint", (1.2, 0.7, 0.9), (-4.0, 1.35, -2.6), "#8C7A64", 100, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FCRATE2)),
    ("Barrel", "Paint", (0.8, 1.0, 0.8), (-10.6, 0.8, -2.4), "#6A5040", 100, "prism",
     dict(axis="y", prof="ngon10", c=0.0, cap="fan", rings=R_BARREL)),
    ("Pallet_1", "Paint", (1.4, 0.16, 1.2), (3.8, 0.38, -2.9), "#907060", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_PALLET)),
    ("Pallet_2", "Paint", (1.4, 0.16, 1.2), (3.9, 0.54, -2.9), "#907060", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_PALLET)),
    ("Tilled_Row_1", "Paint", (5.4, 0.20, 1.0), (9.0, 0.40, 1.0), "#5C4A3A", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_ROW1)),
    ("Tilled_Row_2", "Paint", (5.4, 0.20, 1.0), (9.0, 0.40, 2.6), "#5C4A3A", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_ROW2)),
    ("Tilled_Row_3", "Paint", (5.4, 0.20, 1.0), (9.0, 0.40, 4.2), "#5C4A3A", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_ROW3)),
    ("Fence_Post_1", "Paint", (0.16, 1.1, 0.16), (5.0, 0.85, 8.62), "#6A5040", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Post_2", "Paint", (0.16, 1.1, 0.16), (8.2, 0.85, 8.62), "#6A5040", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Post_3", "Paint", (0.16, 1.1, 0.16), (11.4, 0.85, 8.62), "#6A5040", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Rail_Top", "Paint", (7.0, 0.16, 0.16), (8.2, 1.05, 8.6), "#907060", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_FRAIL)),
    ("Fence_Rail_Low", "Paint", (7.0, 0.16, 0.16), (8.2, 0.72, 8.6), "#907060", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_FRAIL)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Farm_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Ground_Slab": 256, "Barn_Body": 256, "Barn_Roof": 256, "Silo_Body": 256,
    "Shed_Body": 192, "Tree1_Canopy": 192, "Tractor_Body": 192,
    "Barn_Door": 160, "Shed_Roof": 160, "Silo_Cap": 160, "Silo_Ladder": 160, "Tree2_Canopy": 160,
    "Tree3_Canopy": 128, "Tree4_Canopy": 128, "Tractor_Wheel_RL": 128, "Tractor_Wheel_RR": 128,
    "Barrel": 128, "Crate_1": 128, "Crate_2": 128, "Fruit_Crate_1": 128, "Fruit_Crate_2": 128,
    "Tractor_Seat": 128, "Tree1_Trunk": 128, "Tilled_Row_1": 128, "Tilled_Row_2": 128,
    "Tilled_Row_3": 128, "Fence_Rail_Top": 128, "Fence_Rail_Low": 128,
    "Barn_Win_L": 96, "Barn_Win_R": 96, "Shed_Post_L": 96, "Shed_Post_R": 96,
    "Tree2_Trunk": 96, "Tree3_Trunk": 96, "Tree4_Trunk": 96, "Tractor_Wheel_FL": 96,
    "Tractor_Wheel_FR": 96, "Pallet_1": 96, "Pallet_2": 96, "Fence_Post_1": 96,
    "Fence_Post_2": 96, "Fence_Post_3": 96,
}


def tile_rects():
    """Skyline bottom-left pack of the 42 atlas tiles. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-TILE_PX[p[0]], p[0]))
    sky = [(2, ATLAS - 2, 2)]  # (x0, x1, y) segments
    rects = {}
    for p in order:
        s = TILE_PX[p[0]]
        best = None
        for (x0, x1, y0) in sky:
            x = x0
            if x + s > ATLAS - 2:
                continue
            ybase = max(seg[2] for seg in sky if seg[0] < x + s and seg[1] > x)
            if best is None or (ybase, x) < (best[1], best[0]):
                best = (x, ybase)
        if best is None:
            raise RuntimeError("atlas overflow at " + p[0])
        x, y = best
        rects[p[0]] = (x, y, x + s, y + s)
        new = []
        for (a, b, yy) in sky:
            if b <= x or a >= x + s:
                new.append((a, b, yy))
            else:
                if a < x:
                    new.append((a, x, yy))
                if b > x + s:
                    new.append((x + s, b, yy))
        new.append((x, x + s, y + s))
        new.sort()
        merged = []
        for seg in new:
            if merged and merged[-1][1] == seg[0] and merged[-1][2] == seg[2]:
                merged[-1] = (merged[-1][0], seg[1], seg[2])
            else:
                merged.append(seg)
        sky = merged
    if max(r[3] for r in rects.values()) > ATLAS - 2:
        raise RuntimeError("atlas overflow: %d" % max(r[3] for r in rects.values()))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "hull_tris", HULL_TRIS,
          "detail", len(DETAIL_PARTS))
    assert len(PARTS) == 42 and tot == 5998 and len(HULL_PARTS) == 42 and not DETAIL_PARTS
    assert HULL_TRIS == 5998
    assert len(TILE_PX) == 42 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Farm_Paint" and PREFIX + "_ink" == "Farm_ink"
    assert "Farm_Barn_Door" in PRESERVED and "Farm_Tractor_Wheel_RL" in PRESERVED
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "farm-the-orchard"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
