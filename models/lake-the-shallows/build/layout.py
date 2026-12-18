# GROUND-PASS-8-lake-the-shallows
# WALLS-PASS-7-lake-the-shallows
# DOORS-PASS-6-lake-the-shallows
# ROOF-PASS-5-lake-the-shallows
"""# fixpass2-lake-the-shallows-move-bench
Shared layout for lake-the-shallows (spec models/specs/lake-the-shallows.md).

The Shallows lakeside survivor camp on an 18 x 14 x 2.5 m module (bounds x -9..9,
y 0..2.5, z -7..7). Part table in SPEC coordinates (x right, y up, z depth; front
= -Z, lake side). Blender coords = (x, -z, y). Used by paint_atlas.py
(system Python), precheck_layout.py and build_lake_the_shallows.py (in Blender).
This file also holds the pure-Python prism generator so the precheck and the
Blender builder use exactly the same code.

Deviations from the spec tris column (closed solids always have an even tri
count: 2V - 4 per shell; an 8-sided prism gives 16k or 16k - 4 tris):
  Shore_Rock_3   56 (spec 55; odd count impossible for a closed hull, +1)
  Dock_Post_1..4 60 each (spec 56; 8-sided oct flat k=4; +4 each, +16)
  Supply_Crate   108 (spec 110; rect flat k=14; -2)
Net +15 -> paint 4666 tris (spec 4651, cap 6000); ink 4666; total 9332 (cap 20000).
Region polish ROOF pass: +36 ridge/hem boxes on each tent + 36 lip/batten boxes
on Tarp_Canopy -> paint 4774 tris; ink 4774; total 9548.
Region polish DOORS pass: 4 casing boxes on each tent + 5 rim/latch boxes on
Supply_Crate -> paint 4930 tris; ink 4930; total 9860.
Region polish WALLS pass: 2 cap/cleat boxes on each of 7 posts + 2 end collar
boxes on each fence rail -> paint 5146 tris; ink 5146; total 10292.
Region polish GROUND pass: 3 curb/pad boxes on Ground_Bank, 3 lip/apron boxes
on Water_Slab, 2 rim boxes on Dock_Deck -> paint 5242 tris; ink 5242; total 10484.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Shallows"
ROOT_NAME = "lake-the-shallows"
PAINTED_MAT = "mat_lake-the-shallows"
ATLAS_IMG = "TX_Shallows_paint"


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
    if prof == "tent":
        # ridge tent cross-section in (u=x, v=y): ridge at v=+1, walls at u=+-1
        base = [(1.00, 0.30), (0.60, 0.68), (0.12, 1.00), (-0.12, 1.00), (-0.60, 0.68),
                (-1.00, 0.30), (-1.00, -0.30), (-0.94, -1.00), (0.94, -1.00), (1.00, -0.30)]
        return [(hx * p[0], hy * p[1]) for p in base]
    if prof == "boat":
        # rowboat hull cross-section in (u=x, v=y): flat top at v=+1, keel at v=-1
        base = [(1.00, 1.00), (-1.00, 1.00), (-0.93, 0.62), (-0.76, 0.10), (-0.48, -0.62),
                (-0.20, -1.00), (0.20, -1.00), (0.48, -0.62), (0.76, 0.10), (0.93, 0.62)]
        return [(hx * p[0], hy * p[1]) for p in base]
    if prof == "half8":
        # half-log bench cross-section in (u=up y, v=side z): flat base at u=-1
        base = [(-1.00, -0.90), (-0.35, -1.00), (0.40, -0.70), (1.00, -0.26),
                (1.00, 0.26), (0.40, 0.70), (-0.35, 1.00), (-1.00, 0.90)]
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
    if cap == "fan":
        i0 = len(verts); verts.append(centroid(verts[0:n]))
        i1 = len(verts); verts.append(centroid(verts[last:last + n]))
        for j in range(n):
            j1 = (j + 1) % n
            if axis == "y":
                faces.append((i0, j, j1)); faces.append((i1, last + j1, last + j))
            else:
                faces.append((i0, j1, j)); faces.append((i1, last + j, last + j1))
    else:
        if axis == "y":
            faces.append(tuple(range(n)))
            faces.append(tuple(range(last + n - 1, last - 1, -1)))
        else:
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


# Ground bank: 53 rings along x, alternating 0 / 0.02 m terrain dips. 8*53-4 = 420
R_BANK = alt(-9.0, 9.0, 53, 0.02)
# Water slab: 40 rings along x, alternating 0 / 0.010 m ripple ridges. 8*40 = 320
R_WATER = alt(-9.0, 9.0, 40, 0.010)
# Shore rocks (axis y): lumps with inset bases/tops. ngon7 fan k=5 = 70; ngon8 flat k=4 = 60;
# ngon6 flat k=5 = 56 (spec 55; closed solids have even tri counts)
R_ROCK1 = lin(0.20, 0.70, 5, [0.13, 0.04, 0.0, 0.05, 0.14])
S_ROCK1 = [(0.82, 0.86), (0.96, 0.95), (1.0, 1.0), (0.94, 0.96), (0.74, 0.80)]
R_ROCK2 = lin(0.20, 0.60, 4, [0.11, 0.02, 0.0, 0.10])
S_ROCK2 = [(0.80, 0.85), (0.98, 0.98), (1.0, 1.0), (0.82, 0.86)]
R_ROCK3 = lin(0.20, 0.56, 5, [0.09, 0.02, 0.0, 0.03, 0.12])
S_ROCK3 = [(0.82, 0.80), (0.98, 0.97), (1.0, 1.0), (0.95, 0.94), (0.70, 0.72)]
# Reed and cattail clumps (axis y, lumpy masses): ngon10 fan k=5 = 100; ngon9 fan k=5 = 90;
# ngon8 fan k=5 = 80
R_REED1 = lin(0.30, 1.80, 5, [0.10, 0.04, 0.0, 0.06, 0.22])
S_REED1 = [(0.62, 0.58), (0.88, 0.90), (1.0, 1.0), (0.86, 0.84), (0.48, 0.52)]
R_REED2 = lin(0.30, 1.60, 5, [0.08, 0.03, 0.0, 0.05, 0.20])
S_REED2 = [(0.66, 0.62), (0.92, 0.90), (1.0, 1.0), (0.84, 0.88), (0.45, 0.50)]
R_REED3 = lin(0.30, 1.60, 5, [0.08, 0.03, 0.0, 0.05, 0.20])
S_REED3 = [(0.70, 0.64), (0.90, 0.94), (1.0, 1.0), (0.86, 0.84), (0.48, 0.46)]
R_REED4 = lin(0.30, 1.50, 5, [0.07, 0.02, 0.0, 0.04, 0.18])
S_REED4 = [(0.68, 0.66), (0.92, 0.90), (1.0, 1.0), (0.82, 0.86), (0.44, 0.48)]
# Dock deck: 33 rings along z, alternating 0 / 0.02 m plank ridges. 8*33-4 = 260
R_DOCK = alt(-7.0, -1.0, 33, 0.02)
# Dock piles (axis y, 8-sided oct flat k=4 = 60; spec 56 is not reachable with an octagon)
R_PILE = lin(0.0, 1.05, 4, [0.02, 0.0, 0.0, 0.035])
# Dock lantern: 5 rings along y 1.05..1.29, ngon7 fan k=5 = 70
R_LANTERN = lin(1.05, 1.29, 5, [0.045, 0.02, 0.0, 0.025, 0.06])
# Rowboat hull: 19 rings along z -6.3..-2.1, boat profile fan = 20k = 380; bow (z -6.3) tapers
R_BOAT = [(round(-6.3 + 4.2 * i / 18.0, 5), 0.0) for i in range(19)]
S_BOAT = [(s, 1.0) for s in (0.24, 0.52, 0.78, 0.92, 0.98, 1.0, 1.0, 1.0, 1.0, 1.0,
                             1.0, 1.0, 1.0, 1.0, 0.99, 0.97, 0.94, 0.90, 0.84)]
# Rowboat thwarts: 4 rings along x, rect fan k=4 = 32
R_SEAT = lin(-6.9, -5.1, 4, [0.015, 0.0, 0.0, 0.015])
# Rowboat oar: 5 rings along z -5.7..-3.5, rect fan k=5 = 40 (blade full, shaft inset)
R_OAR = lin(-5.7, -3.5, 5, [0.016, 0.0, 0.004, 0.017, 0.012])
# Tents: ridges along z, tent profile fan = 20k. Tent_Green k=21 = 420; Tent_Rust k=18 = 360
R_TENT_G = alt(0.7, 3.7, 21, 0.028)
R_TENT_R = alt(1.3, 3.9, 18, 0.028)
# Tarp lean-to roof: 25 rings along x 2.7..5.7, rect fan k=25 = 200
R_TARP = alt(2.7, 5.7, 25, 0.016)
# Tarp posts: 5 rings along y 0.30..2.02, rect fan k=5 = 40
R_TPOST = lin(0.30, 2.02, 5, [0.012, 0.0, 0.010, 0.0, 0.012])
# Campfire ring: 5 rings along y 0.30..0.64, ngon16 fan k=5 = 160
R_FIRERING = lin(0.30, 0.64, 5, [0.05, 0.0, 0.02, 0.0, 0.035])
# Campfire logs: 9 rings along y 0.64..0.90, ngon5 fan k=9 = 90
R_FIRELOGS = lin(0.64, 0.90, 9, [0.10, 0.05, 0.0, 0.03, 0.06, 0.02, 0.0, 0.05, 0.11])
S_FIRELOGS = [(0.80, 0.80), (0.94, 0.92), (1.0, 1.0), (0.96, 0.95), (0.90, 0.92),
              (0.96, 0.94), (1.0, 1.0), (0.92, 0.90), (0.78, 0.78)]
# Campfire tripod: 5 rings along y 0.90..2.20, ngon10 fan k=5 = 100; cone tapering to the hook
R_TRIPOD = lin(0.90, 2.20, 5, [0.0, 0.0, 0.0, 0.0, 0.0])
S_TRIPOD = [(1.0, 1.0), (0.62, 0.62), (0.40, 0.40), (0.24, 0.24), (0.10, 0.10)]
# Campfire pot: 5 rings along y 1.95..2.31, ngon7 fan k=5 = 70
R_POT = lin(1.95, 2.31, 5, [0.10, 0.035, 0.0, 0.02, 0.07])
# Log benches: 4 rings along x 1.6 m long, half8 fan k=4 = 64 (rings shifted per bench)
BENCH_INS = [0.04, 0.0, 0.0, 0.04]
R_BENCH = {p: lin(p - 0.8, p + 0.8, 4, BENCH_INS) for p in (-0.4, 2.6, 1.0, 1.2)}
# Supply crate: 14 rings along y 0.30..1.00, rect flat k=14 = 108 (spec 110)
R_CRATE = alt(0.30, 1.00, 14, 0.022)
# Fence posts: 6 rings along y 0.30..1.40, rect flat k=6 = 44
R_FPOST = lin(0.30, 1.40, 6, [0.015, 0.0, 0.012, 0.014, 0.0, 0.018])
# Fence rails: 8 rings along x 0.30..6.50, rect flat k=8 = 60
R_FRAIL = lin(0.30, 6.50, 8, [0.02, 0.0, 0.012, 0.0, 0.015, 0.0, 0.012, 0.02])
# Lily pad masses: axis y. Lily_Pads_1 ngon9 fan k=5 = 90; Lily_Pads_2 ngon8 flat k=4 = 60
R_LILY1 = lin(0.20, 0.29, 5, [0.035, 0.0, 0.012, 0.0, 0.04])
R_LILY2 = lin(0.20, 0.29, 4, [0.045, 0.0, 0.0, 0.05])

for _nm, _r, _k in (("BANK", R_BANK, 53), ("WATER", R_WATER, 40), ("ROCK1", R_ROCK1, 5),
                    ("ROCK2", R_ROCK2, 4), ("ROCK3", R_ROCK3, 5), ("REED1", R_REED1, 5),
                    ("REED2", R_REED2, 5), ("REED3", R_REED3, 5), ("REED4", R_REED4, 5),
                    ("DOCK", R_DOCK, 33), ("PILE", R_PILE, 4), ("LANTERN", R_LANTERN, 5),
                    ("BOAT", R_BOAT, 19), ("SEAT", R_SEAT, 4), ("OAR", R_OAR, 5),
                    ("TENT_G", R_TENT_G, 21), ("TENT_R", R_TENT_R, 18), ("TARP", R_TARP, 25),
                    ("TPOST", R_TPOST, 5), ("FIRERING", R_FIRERING, 5), ("FIRELOGS", R_FIRELOGS, 9),
                    ("TRIPOD", R_TRIPOD, 5), ("POT", R_POT, 5), ("BENCH-0.4", R_BENCH[-0.4], 4),
                    ("BENCH-2.6", R_BENCH[2.6], 4), ("BENCH-1.0", R_BENCH[1.0], 4),
                    ("BENCH-1.2", R_BENCH[1.2], 4),
                    ("CRATE", R_CRATE, 14), ("FPOST", R_FPOST, 6), ("FRAIL", R_FRAIL, 8),
                    ("LILY1", R_LILY1, 5), ("LILY2", R_LILY2, 4)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm
for _nm, _s, _k in (("ROCK1", S_ROCK1, 5), ("ROCK2", S_ROCK2, 4), ("ROCK3", S_ROCK3, 5),
                    ("REED1", S_REED1, 5), ("REED2", S_REED2, 5), ("REED3", S_REED3, 5),
                    ("REED4", S_REED4, 5), ("BOAT", S_BOAT, 19), ("FIRELOGS", S_FIRELOGS, 9),
                    ("TRIPOD", S_TRIPOD, 5)):
    assert len(_s) == _k, (_nm, len(_s), _k)

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Shallows_Paint (42 parts, 5242 tris; all hull) ----------------
    ("Ground_Bank", "Paint", (18.0, 0.3, 8.0), (0.0, 0.15, 3.0), "#6A5040", 456, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_BANK)),
    ("Water_Slab", "Paint", (18.0, 0.2, 6.0), (0.0, 0.1, -4.0), "#4F7C82", 356, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_WATER)),
    ("Shore_Rock_1", "Paint", (1.6, 0.5, 0.9), (-6.6, 0.45, -1.25), "#8C7A64", 70, "prism",
     dict(axis="y", prof="ngon7", c=0.0, cap="fan", rings=R_ROCK1, scale=S_ROCK1)),
    ("Shore_Rock_2", "Paint", (1.2, 0.4, 0.8), (-0.4, 0.4, -1.2), "#8C7A64", 60, "prism",
     dict(axis="y", prof="ngon8", c=0.0, cap="flat", rings=R_ROCK2, scale=S_ROCK2)),
    ("Shore_Rock_3", "Paint", (1.0, 0.36, 0.9), (2.0, 0.38, -1.15), "#8C7A64", 56, "prism",
     dict(axis="y", prof="ngon6", c=0.0, cap="flat", rings=R_ROCK3, scale=S_ROCK3)),
    ("Reeds_1", "Paint", (1.6, 1.5, 1.2), (-7.6, 1.05, -0.3), "#6E7048", 100, "prism",
     dict(axis="y", prof="ngon10", c=0.0, cap="fan", rings=R_REED1, scale=S_REED1)),
    ("Reeds_2", "Paint", (1.4, 1.3, 1.0), (-5.6, 0.95, -0.7), "#6E7048", 90, "prism",
     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_REED2, scale=S_REED2)),
    ("Reeds_3", "Paint", (1.4, 1.3, 1.0), (6.8, 0.95, -0.5), "#6E7048", 90, "prism",
     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_REED3, scale=S_REED3)),
    ("Reeds_4", "Paint", (1.2, 1.2, 0.9), (8.2, 0.9, 1.2), "#6E7048", 80, "prism",
     dict(axis="y", prof="ngon8", c=0.0, cap="fan", rings=R_REED4, scale=S_REED4)),
    ("Dock_Deck", "Paint", (2.6, 0.18, 6.0), (-2.0, 0.62, -4.0), "#907060", 284, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_DOCK)),
    ("Dock_Post_1", "Paint", (0.24, 1.05, 0.24), (-3.1, 0.525, -6.5), "#6A5040", 60, "prism",
     dict(axis="y", prof="oct", c=0.05, cap="flat", rings=R_PILE)),
    ("Dock_Post_2", "Paint", (0.24, 1.05, 0.24), (-0.9, 0.525, -6.5), "#6A5040", 60, "prism",
     dict(axis="y", prof="oct", c=0.05, cap="flat", rings=R_PILE)),
    ("Dock_Post_3", "Paint", (0.24, 1.05, 0.24), (-3.1, 0.525, -3.5), "#6A5040", 60, "prism",
     dict(axis="y", prof="oct", c=0.05, cap="flat", rings=R_PILE)),
    ("Dock_Post_4", "Paint", (0.24, 1.05, 0.24), (-0.9, 0.525, -3.5), "#6A5040", 60, "prism",
     dict(axis="y", prof="oct", c=0.05, cap="flat", rings=R_PILE)),
    ("Dock_Lantern", "Paint", (0.16, 0.24, 0.16), (-3.1, 1.17, -6.5), "#E8A43A", 70, "prism",
     dict(axis="y", prof="ngon7", c=0.0, cap="fan", rings=R_LANTERN)),
    ("Rowboat_Hull", "Paint", (2.0, 0.55, 4.2), (-6.0, 0.475, -4.2), "#6A5040", 380, "prism",
     dict(axis="z", prof="boat", c=0.0, cap="fan", rings=R_BOAT, scale=S_BOAT)),
    ("Rowboat_Seat_1", "Paint", (1.8, 0.1, 0.3), (-6.0, 0.8, -3.4), "#907060", 32, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_SEAT)),
    ("Rowboat_Seat_2", "Paint", (1.8, 0.1, 0.3), (-6.0, 0.8, -2.5), "#907060", 32, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_SEAT)),
    ("Rowboat_Oar", "Paint", (0.14, 0.1, 2.2), (-5.1, 0.8, -4.6), "#907060", 40, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_OAR)),
    ("Tent_Green", "Paint", (3.2, 2.2, 3.06), (-4.8, 1.4, 2.17), "#6E7048", 504, "prism",
     dict(axis="z", prof="tent", c=0.0, cap="fan", rings=R_TENT_G)),
    ("Tent_Rust", "Paint", (2.8, 1.9, 2.66), (-1.2, 1.25, 2.57), "#A6512A", 444, "prism",
     dict(axis="z", prof="tent", c=0.0, cap="fan", rings=R_TENT_R)),
    ("Tarp_Canopy", "Paint", (3.0, 0.12, 2.2), (4.2, 2.04, 3.6), "#B59E78", 236, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_TARP)),
    ("Tarp_Post_1", "Paint", (0.14, 1.72, 0.14), (2.85, 1.16, 2.6), "#6A5040", 64, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_TPOST)),
    ("Tarp_Post_2", "Paint", (0.14, 1.72, 0.14), (5.55, 1.16, 2.6), "#6A5040", 64, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_TPOST)),
    ("Tarp_Post_3", "Paint", (0.14, 1.72, 0.14), (2.85, 1.16, 4.6), "#6A5040", 64, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_TPOST)),
    ("Tarp_Post_4", "Paint", (0.14, 1.72, 0.14), (5.55, 1.16, 4.6), "#6A5040", 64, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_TPOST)),
    ("Campfire_Ring", "Paint", (1.3, 0.34, 1.3), (1.2, 0.47, 0.8), "#8C7A64", 160, "prism",
     dict(axis="y", prof="ngon16", c=0.0, cap="fan", rings=R_FIRERING)),
    ("Campfire_Logs", "Paint", (0.9, 0.26, 0.9), (1.2, 0.77, 0.8), "#43332A", 90, "prism",
     dict(axis="y", prof="ngon5", c=0.0, cap="fan", rings=R_FIRELOGS, scale=S_FIRELOGS)),
    ("Campfire_Tripod", "Paint", (0.9, 1.3, 0.9), (1.2, 1.55, 0.8), "#56606A", 100, "prism",
     dict(axis="y", prof="ngon10", c=0.0, cap="fan", rings=R_TRIPOD, scale=S_TRIPOD)),
    ("Campfire_Pot", "Paint", (0.42, 0.36, 0.42), (1.2, 2.13, 0.8), "#43332A", 70, "prism",
     dict(axis="y", prof="ngon7", c=0.0, cap="fan", rings=R_POT)),
    ("Log_Bench_1", "Paint", (1.6, 0.42, 0.5), (-0.4, 0.51, 0.8), "#6A5040", 64, "prism",
     dict(axis="x", prof="half8", c=0.0, cap="fan", rings=R_BENCH[-0.4])),
    ("Log_Bench_2", "Paint", (1.6, 0.42, 0.5), (2.6, 0.51, 1.0), "#6A5040", 64, "prism",
     dict(axis="x", prof="half8", c=0.0, cap="fan", rings=R_BENCH[2.6])),
    ("Log_Bench_3", "Paint", (1.6, 0.42, 0.5), (1.0, 0.51, -0.3), "#6A5040", 64, "prism",
     dict(axis="x", prof="half8", c=0.0, cap="fan", rings=R_BENCH[1.0])),
    ("Log_Bench_4", "Paint", (1.6, 0.42, 0.5), (1.2, 0.51, 2.7), "#6A5040", 64, "prism",
     dict(axis="x", prof="half8", c=0.0, cap="fan", rings=R_BENCH[1.2])),
    ("Supply_Crate", "Paint", (0.9, 0.7, 0.8), (-2.9, 0.65, 4.9), "#8C7A64", 168, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CRATE)),
    ("Fence_Post_1", "Paint", (0.16, 1.1, 0.16), (0.6, 0.85, 6.6), "#6A5040", 68, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Post_2", "Paint", (0.16, 1.1, 0.16), (3.4, 0.85, 6.6), "#6A5040", 68, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Post_3", "Paint", (0.16, 1.1, 0.16), (6.2, 0.85, 6.6), "#6A5040", 68, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Rail_Top", "Paint", (6.2, 0.16, 0.16), (3.4, 1.05, 6.6), "#907060", 84, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_FRAIL)),
    ("Fence_Rail_Low", "Paint", (6.2, 0.16, 0.16), (3.4, 0.8, 6.6), "#907060", 84, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_FRAIL)),
    ("Lily_Pads_1", "Paint", (1.6, 0.09, 1.4), (4.2, 0.245, -4.6), "#5A7830", 90, "prism",
     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_LILY1)),
    ("Lily_Pads_2", "Paint", (1.2, 0.09, 1.0), (6.4, 0.245, -5.8), "#5A7830", 60, "prism",
     dict(axis="y", prof="ngon8", c=0.0, cap="flat", rings=R_LILY2)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Shallows_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

# atlas tiles: 256: Ground_Bank, Water_Slab, Dock_Deck, Rowboat_Hull
#              192: Tent_Green, Tent_Rust, Tarp_Canopy
#              160: Reeds_1, Supply_Crate, Campfire_Tripod
#              128: Reeds_2..4, Campfire_Ring, Campfire_Logs, Campfire_Pot, Lily_Pads_1,
#                   Fence_Rail_Top/Low, Log_Bench_1..3, Rowboat_Oar
#               96: Shore_Rock_1/2/3, Lily_Pads_2, Log_Bench_4, Dock_Lantern,
#                   Rowboat_Seat_1/2, Tarp_Post_1..4, Fence_Post_1..3, Dock_Post_1..4
# region-polish extras (ROOF-PASS-5-lake-the-shallows): raised boxes inside each part AABB.
# SHRINK trims the base prism symmetrically so raised trim can reach the AABB edge.
SHRINK = {"Tarp_Canopy": (0.0, 0.04, 0.04), "Supply_Crate": (0.06, 0.0, 0.06),
          "Tarp_Post_1": (0.02, 0.0, 0.02), "Tarp_Post_2": (0.02, 0.0, 0.02),
          "Tarp_Post_3": (0.02, 0.0, 0.02), "Tarp_Post_4": (0.02, 0.0, 0.02),
          "Fence_Post_1": (0.02, 0.0, 0.02), "Fence_Post_2": (0.02, 0.0, 0.02),
          "Fence_Post_3": (0.02, 0.0, 0.02),
          "Fence_Rail_Top": (0.0, 0.02, 0.02), "Fence_Rail_Low": (0.0, 0.02, 0.02),
          "Ground_Bank": (0.0, 0.04, 0.0), "Water_Slab": (0.0, 0.02, 0.0),
          "Dock_Deck": (0.04, 0.02, 0.0)}
EXTRAS = {
    "Tent_Green": [
        (-5.04, -4.56, 2.44, 2.50, 0.70, 3.70),   # ridge cap
        (-6.40, -6.24, 0.30, 0.44, 0.70, 3.70),   # left hem lip
        (-3.36, -3.20, 0.30, 0.44, 0.70, 3.70),   # right hem lip
        (-5.42, -5.30, 0.30, 1.98, 0.64, 0.76),   # door jamb left
        (-4.30, -4.18, 0.30, 1.98, 0.64, 0.76),   # door jamb right
        (-5.42, -4.18, 1.90, 1.98, 0.64, 0.76),   # door lintel
        (-5.30, -4.30, 0.30, 0.38, 0.64, 0.76),   # door sill
    ],
    "Tent_Rust": [
        (-1.40, -1.00, 2.14, 2.20, 1.30, 3.90),   # ridge cap
        (-2.60, -2.44, 0.30, 0.44, 1.30, 3.90),   # left hem lip
        (0.04, 0.20, 0.30, 0.44, 1.30, 3.90),     # right hem lip
        (-1.77, -1.65, 0.30, 1.83, 1.24, 1.36),   # door jamb left
        (-0.75, -0.63, 0.30, 1.83, 1.24, 1.36),   # door jamb right
        (-1.77, -0.63, 1.75, 1.83, 1.24, 1.36),   # door lintel
        (-1.65, -0.75, 0.30, 0.38, 1.24, 1.36),   # door sill
    ],
    "Tarp_Canopy": [
        (2.70, 5.70, 1.98, 2.04, 2.50, 2.62),     # front fascia lip
        (2.70, 5.70, 1.98, 2.04, 4.58, 4.70),     # back fascia lip
        (2.70, 5.70, 2.04, 2.10, 3.50, 3.70),     # ridge batten
    ],
    "Supply_Crate": [
        (-3.35, -2.45, 0.94, 1.00, 4.50, 4.56),   # lid rim front
        (-3.35, -2.45, 0.94, 1.00, 5.24, 5.30),   # lid rim back
        (-3.35, -3.29, 0.94, 1.00, 4.56, 5.24),   # lid rim left
        (-2.51, -2.45, 0.94, 1.00, 4.56, 5.24),   # lid rim right
        (-3.02, -2.78, 0.78, 0.92, 4.50, 4.56),   # front latch
    ],
    "Tarp_Post_1": [
        (2.7800, 2.9200, 1.9400, 2.0200, 2.5300, 2.6700),
        (2.7800, 2.9200, 0.3000, 0.3800, 2.5300, 2.6700),
    ],
    "Tarp_Post_2": [
        (5.4800, 5.6200, 1.9400, 2.0200, 2.5300, 2.6700),
        (5.4800, 5.6200, 0.3000, 0.3800, 2.5300, 2.6700),
    ],
    "Tarp_Post_3": [
        (2.7800, 2.9200, 1.9400, 2.0200, 4.5300, 4.6700),
        (2.7800, 2.9200, 0.3000, 0.3800, 4.5300, 4.6700),
    ],
    "Tarp_Post_4": [
        (5.4800, 5.6200, 1.9400, 2.0200, 4.5300, 4.6700),
        (5.4800, 5.6200, 0.3000, 0.3800, 4.5300, 4.6700),
    ],
    "Fence_Post_1": [
        (0.5200, 0.6800, 1.3000, 1.4000, 6.5200, 6.6800),
        (0.5200, 0.6800, 0.3000, 0.4000, 6.5200, 6.6800),
    ],
    "Fence_Post_2": [
        (3.3200, 3.4800, 1.3000, 1.4000, 6.5200, 6.6800),
        (3.3200, 3.4800, 0.3000, 0.4000, 6.5200, 6.6800),
    ],
    "Fence_Post_3": [
        (6.1200, 6.2800, 1.3000, 1.4000, 6.5200, 6.6800),
        (6.1200, 6.2800, 0.3000, 0.4000, 6.5200, 6.6800),
    ],
    "Fence_Rail_Top": [
        (0.3000, 0.4400, 0.9700, 1.1300, 6.5200, 6.6800),
        (6.3600, 6.5000, 0.9700, 1.1300, 6.5200, 6.6800),
    ],
    "Fence_Rail_Low": [
        (0.3000, 0.4400, 0.7200, 0.8800, 6.5200, 6.6800),
        (6.3600, 6.5000, 0.7200, 0.8800, 6.5200, 6.6800),
    ],
    "Ground_Bank": [
        (-8.96, 8.96, 0.00, 0.30, -0.96, -0.86),   # shoreline curb
        (-3.40, -0.60, 0.28, 0.30, -0.96, 0.20),   # dock approach pad
        (0.40, 2.00, 0.28, 0.30, 0.00, 1.60),      # campfire pad
    ],
    "Water_Slab": [
        (-8.96, 8.96, 0.00, 0.20, -6.96, -6.86),   # front lip
        (-8.96, 8.96, 0.14, 0.20, -1.24, -1.04),   # shore strip
        (-3.50, -0.50, 0.14, 0.20, -6.96, -1.04),  # dock apron
    ],
    "Dock_Deck": [
        (-3.30, -3.22, 0.53, 0.71, -6.96, -1.04),  # left rim board
        (-0.78, -0.70, 0.53, 0.71, -6.96, -1.04),  # right rim board
    ],
}

TILE_PX = {
    "Ground_Bank": 256, "Water_Slab": 256, "Dock_Deck": 256, "Rowboat_Hull": 256,
    "Tent_Green": 192, "Tent_Rust": 192, "Tarp_Canopy": 192,
    "Reeds_1": 160, "Supply_Crate": 160, "Campfire_Tripod": 160,
    "Reeds_2": 128, "Reeds_3": 128, "Reeds_4": 128,
    "Campfire_Ring": 128, "Campfire_Logs": 128, "Campfire_Pot": 128,
    "Lily_Pads_1": 128,
    "Fence_Rail_Top": 128, "Fence_Rail_Low": 128,
    "Log_Bench_1": 128, "Log_Bench_2": 128, "Log_Bench_3": 128,
    "Rowboat_Oar": 128,
    "Lily_Pads_2": 96, "Shore_Rock_1": 96, "Log_Bench_4": 96,
    "Shore_Rock_2": 96, "Shore_Rock_3": 96, "Dock_Lantern": 96,
    "Rowboat_Seat_1": 96, "Rowboat_Seat_2": 96,
    "Tarp_Post_1": 96, "Tarp_Post_2": 96, "Tarp_Post_3": 96, "Tarp_Post_4": 96,
    "Fence_Post_1": 96, "Fence_Post_2": 96, "Fence_Post_3": 96,
    "Dock_Post_1": 96, "Dock_Post_2": 96, "Dock_Post_3": 96, "Dock_Post_4": 96,
}


def tile_rects():
    """Shelf-pack the 42 atlas tiles (first fit, tallest first). Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-TILE_PX[p[0]], p[0]))
    rects = {}
    rows = []  # [y, height, next_x]
    y = 2
    for p in order:
        s = TILE_PX[p[0]]
        for row in rows:
            if s <= row[1] and row[2] + s <= ATLAS - 2:
                rects[p[0]] = (row[2], row[0], row[2] + s, row[0] + s)
                row[2] += s + 4
                break
        else:
            rects[p[0]] = (2, y, 2 + s, y + s)
            rows.append([y, s, 2 + s + 4])
            y += s + 4
    if max(r[3] for r in rects.values()) > ATLAS - 2:
        raise RuntimeError("atlas overflow: %d" % max(r[3] for r in rects.values()))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "hull_tris", HULL_TRIS,
          "detail", len(DETAIL_PARTS))
    assert len(PARTS) == 42 and tot == 5242 and len(HULL_PARTS) == 42 and not DETAIL_PARTS
    assert HULL_TRIS == 5242
    assert len(TILE_PX) == 42 and set(TILE_PX) == set(PART_BY_NAME)
    assert "Shallows_Paint" == NODE_NAME["Paint"] and PREFIX + "_ink" == "Shallows_ink"
    assert "Shallows_Dock_Lantern" in PRESERVED
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "lake-the-shallows"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
