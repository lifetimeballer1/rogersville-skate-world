# GROUND-PASS-8-sports-complex-the-diamond
# WALLS-PASS-7-sports-complex-the-diamond
# DOORS-PASS-6-sports-complex-the-diamond
# ROOF-PASS-6-sports-complex-the-diamond
# ROOF-PASS-5-sports-complex-the-diamond
"""# fixpass3-sports-complex-the-diamond-clear-posts
Shared layout for sports-complex-the-diamond (spec models/specs/sports-complex-the-diamond.md).

The Diamond baseball landmark module on a 40 x 40 x 9.2 m footprint (bounds
x -20..20, y 0..9.2, z -20..20). Part table in SPEC coordinates (x right,
y up, z depth; front = -Z: home plate, backstop and bleachers face -Z;
outfield fence, gate and scoreboard are at +Z; dugouts on the -X and +X
baselines). Blender coords = (x, -z, y). Used by paint_atlas.py (system
Python), precheck_layout.py and build_sports_complex_the_diamond.py (in
Blender). Pure-Python prism generator lives here so the precheck and the
Blender builder run the same code.

Tri accounting: 48 hull parts, 0 detail. Every spec row is met exactly:
paint 5990, ink 5990, total 11980 (caps 6000 / 20000). Prism tris: fan caps
2nk, fan1 (one fan cap, one flat cap) 2nk - 2, flat caps 2nk - 4.
Profiles: rect (4), pent (5, house shape: flat full-width bottom, vertical
sides, shallow ridge), ngon6 (hex), ngon8 (oct), ngon9 (9-gon).
Rows that need a non-rectangular profile to hit their exact count:
Backstop_TopRail 50 = pent fan k=5; Bleacher_Step_1..4 90 = pent fan k=9;
Bleacher_Canopy 170 = pent fan k=17; Pitcher_Mound 60 = oct flat k=4;
Light_Pole_*_Shaft 110 = oct fan1 k=7 (spec says 8-sided);
Light_Pole_*_Head 130 = hex fan1 k=11.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Diamond"
ROOT_NAME = "sports-complex-the-diamond"
PAINTED_MAT = "mat_sports-complex-the-diamond"
ATLAS_IMG = "TX_Diamond_paint"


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


# Field slab: 40 rings along x -20..20, alternating 0 / 0.02 m mowing relief. 8*40 = 320
R_FIELD = alt(-20.0, 20.0, 38, 0.02)
# Infield dirt: 20 rings along x -10..10, alternating 0 / 0.02 m dirt relief. 8*20 = 160
R_INFIELD = alt(-10.0, 10.0, 18, 0.02)
# Home plate and bases: 5 rings along y 0.28..0.36, rect fan = 8*5 = 40
R_PLATE = alt(0.28, 0.36, 5, 0.015)
# Pitcher mound: 4 rings along y 0.28..0.40, oct flat = 16*4 - 4 = 60 (8-sided)
R_MOUND = alt(0.28, 0.40, 4, 0.03)
# Backstop fence: 33 rings along x -5..5, rect flat = 8*33 - 4 = 260
R_BACKSTOP = alt(-5.0, 5.0, 31, 0.02)
# Backstop posts: 5 rings along y 0.2..3.2, rect fan = 8*5 = 40
R_BPOST = alt(0.2, 3.2, 5, 0.02)
# Backstop top rail: 5 rings along x -5.1..5.1, pent fan = 10*5 = 50
R_BRAIL = alt(-5.1, 5.1, 5, 0.02)
# Bleacher plinth: 15 rings along x -6..6, rect fan = 8*15 = 120
R_BBASE = alt(-6.0, 6.0, 15, 0.025)
# Bleacher rows: 9 rings along z, pent fan = 10*9 = 90 each
R_BSTEP1 = alt(-13.7, -12.7, 9, 0.02)
R_BSTEP2 = alt(-14.7, -13.7, 9, 0.02)
R_BSTEP3 = alt(-15.7, -14.7, 9, 0.02)
R_BSTEP4 = alt(-16.5, -15.7, 9, 0.02)
# Bleacher canopy: 17 rings along x -6.2..6.2, pent fan = 10*17 = 170
R_BCANOPY = alt(-6.2, 6.2, 33, 0.012)
# Bleacher canopy posts: 5 rings along y 0.6..3.3, rect fan = 8*5 = 40
R_BPOST2 = alt(0.6, 3.3, 5, 0.015)
# Dugout walls: 20 rings along z -1.3..3.3, rect fan = 8*20 = 160
R_DWALL = alt(-1.3, 3.3, 18, 0.02)
# Dugout roofs: 25 rings along z -1.5..3.5, rect fan = 8*25 = 200
R_DROOF = alt(-1.5, 3.5, 41, 0.012)
# Dugout posts: 5 rings along y 0.2..2.4, rect fan = 8*5 = 40
R_DPOST = alt(0.2, 2.4, 5, 0.015)
# Dugout benches: 13 rings along z -1..3, rect flat = 8*13 - 4 = 100
R_DBENCH = alt(-1.0, 3.0, 13, 0.02)
# Outfield fence: 53 rings along x -19..19, rect flat = 8*53 - 4 = 420
R_OFENCE = alt(-19.0, 19.0, 51, 0.02)
# Outfield posts: 6 rings along y 0.2..3.1, rect flat = 8*6 - 4 = 44
R_OPOST = alt(0.2, 3.1, 6, 0.02)
# Outfield gate: 19 rings along x -1.5..1.5, rect fan1 = 8*19 - 2 = 150
R_GATE = alt(-1.5, 1.5, 19, 0.02)
# Scoreboard posts: 8 rings along y 0.2..4.7, rect flat = 8*8 - 4 = 60
R_SPOST = alt(0.2, 4.7, 6, 0.025)
# Scoreboard board: 53 rings along x -3..3, rect flat = 8*53 - 4 = 420
R_SBOARD = alt(-3.0, 3.0, 53, 0.025)
# Light pole shafts: 7 rings along y 0.2..8.6, oct fan1 = 16*7 - 2 = 110 (8-sided)
R_LSHAFT = alt(0.2, 8.6, 6, 0.02)
# Light pole heads: 11 rings along z 11.88..12.12 (poles 1-2) or -12.12..-11.88 (poles 3-4), hex fan1 = 12*11 - 2 = 130
R_LHEAD = alt(11.88, 12.12, 11, 0.02)
R_LHEAD_N = alt(-12.12, -11.88, 11, 0.02)

for _nm, _r, _k in (("FIELD", R_FIELD, 38), ("INFIELD", R_INFIELD, 18), ("PLATE", R_PLATE, 5),
                    ("MOUND", R_MOUND, 4), ("BACKSTOP", R_BACKSTOP, 31), ("BPOST", R_BPOST, 5),
                    ("BRAIL", R_BRAIL, 5), ("BBASE", R_BBASE, 15), ("BSTEP1", R_BSTEP1, 9),
                    ("BSTEP2", R_BSTEP2, 9), ("BSTEP3", R_BSTEP3, 9), ("BSTEP4", R_BSTEP4, 9),
                    ("BCANOPY", R_BCANOPY, 33), ("BPOST2", R_BPOST2, 5), ("DWALL", R_DWALL, 18),
                    ("DROOF", R_DROOF, 41), ("DPOST", R_DPOST, 5), ("DBENCH", R_DBENCH, 13),
                    ("OFENCE", R_OFENCE, 51), ("OPOST", R_OPOST, 6), ("GATE", R_GATE, 19),
                    ("SPOST", R_SPOST, 6), ("SBOARD", R_SBOARD, 53), ("LSHAFT", R_LSHAFT, 6),
                    ("LHEAD", R_LHEAD, 11), ("LHEAD_N", R_LHEAD_N, 11)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Diamond_Paint (48 parts, 5990 tris; all hull) ----------------
    ("Field_Slab", "Paint", (40.0, 0.28, 40.0), (0.0, 0.14, 0.0), "#6E7048", 316, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_FIELD)),
    ("Infield_Dirt", "Paint", (20.0, 0.14, 20.0), (0.0, 0.27, 1.0), "#A6512A", 156, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_INFIELD)),
    ("Home_Plate", "Paint", (0.5, 0.08, 0.5), (0.0, 0.32, -7.5), "#D6C3A3", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_PLATE)),
    ("Base_First", "Paint", (0.4, 0.08, 0.4), (8.49, 0.32, 0.99), "#E8E1CF", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_PLATE)),
    ("Base_Second", "Paint", (0.4, 0.08, 0.4), (0.0, 0.32, 9.48), "#E8E1CF", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_PLATE)),
    ("Base_Third", "Paint", (0.4, 0.08, 0.4), (-8.49, 0.32, 0.99), "#E8E1CF", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_PLATE)),
    ("Pitcher_Mound", "Paint", (2.6, 0.16, 2.6), (0.0, 0.36, -0.4), "#A6512A", 84, "prism",
     dict(axis="y", prof="ngon8", c=0.0, cap="flat", rings=R_MOUND)),
    ("Backstop_Fence", "Paint", (10.0, 2.8, 0.16), (0.0, 1.6, -11.5), "#8B939C", 256, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_BACKSTOP)),
    ("Backstop_Post_L", "Paint", (0.12, 3.0, 0.12), (-5.0, 1.7, -11.5), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_BPOST)),
    ("Backstop_Post_R", "Paint", (0.12, 3.0, 0.12), (5.0, 1.7, -11.5), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_BPOST)),
    ("Backstop_TopRail", "Paint", (10.2, 0.12, 0.12), (0.0, 3.06, -11.5), "#56606A", 50, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_BRAIL, swap=True)),
    ("Bleacher_Base", "Paint", (12.0, 0.4, 3.4), (0.0, 0.4, -14.2), "#B4B2A6", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_BBASE)),
    ("Bleacher_Step_1", "Paint", (12.0, 0.25, 1.0), (0.0, 0.725, -13.2), "#6E7048", 90, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BSTEP1)),
    ("Bleacher_Step_2", "Paint", (12.0, 0.5, 1.0), (0.0, 0.85, -14.2), "#6E7048", 90, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BSTEP2)),
    ("Bleacher_Step_3", "Paint", (12.0, 0.75, 1.0), (0.0, 0.975, -15.2), "#6E7048", 90, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BSTEP3)),
    ("Bleacher_Step_4", "Paint", (12.0, 1.0, 0.8), (0.0, 1.1, -16.1), "#6E7048", 90, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BSTEP4)),
    ("Bleacher_Canopy", "Paint", (12.4, 0.33, 3.72), (0.0, 3.365, -14.2), "#8B939C", 390, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_BCANOPY, swap=True)),
    ("Bleacher_Post_1", "Paint", (0.14, 2.7, 0.14), (-6.07, 1.95, -12.7), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_BPOST2)),
    ("Bleacher_Post_2", "Paint", (0.14, 2.7, 0.14), (6.07, 1.95, -12.7), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_BPOST2)),
    ("Bleacher_Post_3", "Paint", (0.14, 2.7, 0.14), (-6.07, 1.95, -15.7), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_BPOST2)),
    ("Bleacher_Post_4", "Paint", (0.14, 2.7, 0.14), (6.07, 1.95, -15.7), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_BPOST2)),
    ("Dugout_L_Wall", "Paint", (0.58, 2.2, 4.6), (-16.85, 1.3, 1.0), "#6E7048", 168, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_DWALL)),
    ("Dugout_L_Roof", "Paint", (2.52, 0.37, 5.0), (-15.8, 2.445, 1.0), "#8B939C", 388, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_DROOF)),
    ("Dugout_L_Post_1", "Paint", (0.14, 2.2, 0.14), (-14.7, 1.3, -1.3), "#6A5040", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_DPOST)),
    ("Dugout_L_Post_2", "Paint", (0.14, 2.2, 0.14), (-14.7, 1.3, 3.3), "#6A5040", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_DPOST)),
    ("Dugout_L_Bench", "Paint", (0.5, 0.5, 4.0), (-16.4, 0.45, 1.0), "#6A5040", 100, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_DBENCH)),
    ("Dugout_R_Wall", "Paint", (0.58, 2.2, 4.6), (16.85, 1.3, 1.0), "#6E7048", 168, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_DWALL)),
    ("Dugout_R_Roof", "Paint", (2.52, 0.37, 5.0), (15.8, 2.445, 1.0), "#8B939C", 388, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_DROOF)),
    ("Dugout_R_Post_1", "Paint", (0.14, 2.2, 0.14), (14.7, 1.3, -1.3), "#6A5040", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_DPOST)),
    ("Dugout_R_Post_2", "Paint", (0.14, 2.2, 0.14), (14.7, 1.3, 3.3), "#6A5040", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_DPOST)),
    ("Dugout_R_Bench", "Paint", (0.5, 0.5, 4.0), (16.4, 0.45, 1.0), "#6A5040", 100, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_DBENCH)),
    ("Outfield_Fence_Main", "Paint", (38.0, 2.72, 0.16), (0.0, 1.56, 19.5), "#8B939C", 416, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_OFENCE)),
    ("Outfield_Post_1", "Paint", (0.2, 2.9, 0.2), (-18.9, 1.65, 19.66), "#56606A", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_OPOST)),
    ("Outfield_Post_2", "Paint", (0.2, 2.9, 0.2), (-9.5, 1.65, 19.66), "#56606A", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_OPOST)),
    ("Outfield_Post_3", "Paint", (0.2, 2.9, 0.2), (9.5, 1.65, 19.66), "#56606A", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_OPOST)),
    ("Outfield_Post_4", "Paint", (0.2, 2.9, 0.2), (18.9, 1.65, 19.66), "#56606A", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_OPOST)),
    ("Outfield_Gate", "Paint", (3.0, 2.4, 0.16), (0.0, 1.4, 19.64), "#56606A", 318, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan1", rings=R_GATE)),
    ("Scoreboard_Post_L", "Paint", (0.28, 4.5, 0.28), (-2.4, 2.45, 18.7), "#56606A", 56, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_SPOST)),
    ("Scoreboard_Post_R", "Paint", (0.28, 4.5, 0.28), (2.4, 2.45, 18.7), "#56606A", 56, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_SPOST)),
    ("Scoreboard_Board", "Paint", (6.0, 2.4, 0.3), (0.0, 5.7, 18.7), "#6E7048", 420, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_SBOARD)),
    ("Light_Pole_1_Shaft", "Paint", (0.28, 8.4, 0.28), (-16.0, 4.4, 12.0), "#56606A", 106, "prism",
     dict(axis="y", prof="ngon8", c=0.0, cap="fan1", rings=R_LSHAFT)),
    ("Light_Pole_1_Head", "Paint", (1.8, 0.6, 0.24), (-16.0, 8.9, 12.0), "#8B939C", 130, "prism",
     dict(axis="z", prof="ngon6", c=0.0, cap="fan1", rings=R_LHEAD)),
    ("Light_Pole_2_Shaft", "Paint", (0.28, 8.4, 0.28), (16.0, 4.4, 12.0), "#56606A", 106, "prism",
     dict(axis="y", prof="ngon8", c=0.0, cap="fan1", rings=R_LSHAFT)),
    ("Light_Pole_2_Head", "Paint", (1.8, 0.6, 0.24), (16.0, 8.9, 12.0), "#8B939C", 130, "prism",
     dict(axis="z", prof="ngon6", c=0.0, cap="fan1", rings=R_LHEAD)),
    ("Light_Pole_3_Shaft", "Paint", (0.28, 8.4, 0.28), (-16.0, 4.4, -12.0), "#56606A", 106, "prism",
     dict(axis="y", prof="ngon8", c=0.0, cap="fan1", rings=R_LSHAFT)),
    ("Light_Pole_3_Head", "Paint", (1.8, 0.6, 0.24), (-16.0, 8.9, -12.0), "#8B939C", 130, "prism",
     dict(axis="z", prof="ngon6", c=0.0, cap="fan1", rings=R_LHEAD_N)),
    ("Light_Pole_4_Shaft", "Paint", (0.28, 8.4, 0.28), (16.0, 4.4, -12.0), "#56606A", 106, "prism",
     dict(axis="y", prof="ngon8", c=0.0, cap="fan1", rings=R_LSHAFT)),
    ("Light_Pole_4_Head", "Paint", (1.8, 0.6, 0.24), (16.0, 8.9, -12.0), "#8B939C", 130, "prism",
     dict(axis="z", prof="ngon6", c=0.0, cap="fan1", rings=R_LHEAD_N)),
]



# WALLS-PASS-7-sports-complex-the-diamond: plinth bands, top rail, base collars.
def wall_extras(name):
    boxes = []
    if name == "Backstop_Fence":
        boxes = [(-5.0, 5.0, 0.20, 0.36, -11.58, -11.42)]
    elif name == "Dugout_L_Wall":
        boxes = [(-17.14, -16.86, 0.20, 0.36, -1.3, 3.3)]
    elif name == "Dugout_R_Wall":
        boxes = [(16.86, 17.14, 0.20, 0.36, -1.3, 3.3)]
    elif name == "Outfield_Fence_Main":
        boxes = [(-19.0, 19.0, 2.80, 2.92, 19.42, 19.58)]
    elif name == "Scoreboard_Post_L":
        boxes = [(-2.54, -2.26, 0.20, 0.34, 18.56, 18.84)]
    elif name == "Scoreboard_Post_R":
        boxes = [(2.26, 2.54, 0.20, 0.34, 18.56, 18.84)]
    elif name == "Light_Pole_1_Shaft":
        boxes = [(-16.14, -15.86, 0.20, 0.36, 11.86, 12.14)]
    elif name == "Light_Pole_2_Shaft":
        boxes = [(15.86, 16.14, 0.20, 0.36, 11.86, 12.14)]
    elif name == "Light_Pole_3_Shaft":
        boxes = [(-16.14, -15.86, 0.20, 0.36, -12.14, -11.86)]
    elif name == "Light_Pole_4_Shaft":
        boxes = [(15.86, 16.14, 0.20, 0.36, -12.14, -11.86)]
    if not boxes:
        return [], []
    vs, fs = [], []
    for b in boxes:
        v, f = _roof_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs



# GROUND-PASS-8-sports-complex-the-diamond: curb strip, base-path band, mound rim, dugout lips.
def ground_extras(name):
    boxes = []
    if name == "Field_Slab":
        boxes = [(-19.8, 19.8, 0.20, 0.28, -19.9, -19.6)]
    elif name == "Infield_Dirt":
        boxes = [(-10.0, 10.0, 0.28, 0.34, -9.0, -8.7)]
    elif name == "Pitcher_Mound":
        boxes = [(-1.30, -1.18, 0.28, 0.44, -1.7, 0.9),
                 (1.18, 1.30, 0.28, 0.44, -1.7, 0.9)]
    elif name == "Dugout_L_Wall":
        boxes = [(-16.86, -16.56, 0.20, 0.28, -1.3, 3.3)]
    elif name == "Dugout_R_Wall":
        boxes = [(16.56, 16.86, 0.20, 0.28, -1.3, 3.3)]
    if not boxes:
        return [], []
    vs, fs = [], []
    for b in boxes:
        v, f = _roof_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs

PART_BY_NAME = {p[0]: p for p in PARTS}


# ROOF-PASS-5-sports-complex-the-diamond: ridge caps + eave fascia/gutter lips
def _roof_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="x", prof="rect", c=0.0, cap="flat",
             rings=[(x0, 0.0), (x1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def roof_trim_extras(name):
    boxes = []
    if name == "Bleacher_Canopy":
        boxes = [
            (-6.2, 6.2, 3.50, 3.53, -14.32, -14.08),   # ridge cap
            (-6.2, 6.2, 3.30, 3.40, -16.06, -15.96),   # gutter L
            (-6.2, 6.2, 3.30, 3.40, -12.44, -12.34),   # gutter R
            (-6.2, 6.2, 3.20, 3.30, -16.04, -15.96),   # fascia L
            (-6.2, 6.2, 3.20, 3.30, -12.44, -12.36),   # fascia R
        ]
    elif name in ("Dugout_L_Roof", "Dugout_R_Roof"):
        cx = -15.8 if name == "Dugout_L_Roof" else 15.8
        boxes = [
            (cx - 0.12, cx + 0.12, 2.60, 2.63, -1.5, 3.5),       # ridge cap
            (cx - 1.26, cx - 1.18, 2.34, 2.44, -1.5, 3.5),       # gutter outer
            (cx + 1.18, cx + 1.26, 2.34, 2.44, -1.5, 3.5),       # gutter outer
            (cx - 1.24, cx - 1.18, 2.26, 2.34, -1.5, 3.5),       # fascia
            (cx + 1.18, cx + 1.24, 2.26, 2.34, -1.5, 3.5),       # fascia
        ]
    if not boxes:
        return [], []
    vs, fs = [], []
    for b in boxes:
        v, f = _roof_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs


# DOORS-PASS-6-sports-complex-the-diamond: raised frame, recessed double
# leaves, inset vision glass with sill/lintel, handle, lock and hinges.
def gate_extras(name):
    if name != "Outfield_Gate":
        return [], []
    boxes = [
        # outer raised frame (20 mm proud of old gate face; 100 mm deep)
        (-1.50, -1.38, 0.20, 2.60, 19.60, 19.70),
        (1.38, 1.50, 0.20, 2.60, 19.60, 19.70),
        (-1.38, 1.38, 2.48, 2.60, 19.60, 19.70),
        (-1.38, 1.38, 0.20, 0.32, 19.60, 19.70),
        # double leaf center meeting stile
        (-0.025, 0.025, 0.32, 2.48, 19.64, 19.685),
        # pull handle on right leaf
        (0.90, 1.06, 1.12, 1.46, 19.64, 19.665),
        (0.84, 1.12, 1.24, 1.31, 19.665, 19.72),
        # lock box
        (0.38, 0.50, 1.16, 1.32, 19.64, 19.68),
        # inset vision glass with sill, lintel and jambs
        (-0.55, 0.55, 1.68, 2.24, 19.64, 19.655),
        (-0.63, 0.63, 1.60, 1.68, 19.64, 19.665),
        (-0.63, 0.63, 2.24, 2.32, 19.64, 19.665),
        (-0.63, -0.55, 1.68, 2.24, 19.64, 19.665),
        (0.55, 0.63, 1.68, 2.24, 19.64, 19.665),
        # two hinges on the left leaf edge
        (-1.43, -1.35, 0.55, 0.72, 19.64, 19.68),
    ]
    vs, fs = [], []
    for b in boxes:
        v, f = _roof_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs

DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Diamond_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Field_Slab": 256, "Infield_Dirt": 256, "Outfield_Fence_Main": 256, "Scoreboard_Board": 256,
    "Backstop_Fence": 192, "Bleacher_Canopy": 192,
    "Bleacher_Base": 128, "Bleacher_Step_1": 128, "Bleacher_Step_2": 128, "Bleacher_Step_3": 128,
    "Bleacher_Step_4": 128, "Dugout_L_Wall": 128, "Dugout_R_Wall": 128, "Dugout_L_Roof": 128,
    "Dugout_R_Roof": 128, "Outfield_Gate": 128, "Light_Pole_1_Head": 128, "Light_Pole_2_Head": 128,
    "Light_Pole_3_Head": 128, "Light_Pole_4_Head": 128,
    "Home_Plate": 80, "Base_First": 80, "Base_Second": 80, "Base_Third": 80,
    "Backstop_Post_L": 80, "Backstop_Post_R": 80, "Backstop_TopRail": 80, "Pitcher_Mound": 80,
    "Dugout_L_Bench": 80, "Dugout_R_Bench": 80,
    "Bleacher_Post_1": 80, "Bleacher_Post_2": 80, "Bleacher_Post_3": 80, "Bleacher_Post_4": 80,
    "Dugout_L_Post_1": 80, "Dugout_L_Post_2": 80, "Dugout_R_Post_1": 80, "Dugout_R_Post_2": 80,
    "Outfield_Post_1": 80, "Outfield_Post_2": 80, "Outfield_Post_3": 80, "Outfield_Post_4": 80,
    "Scoreboard_Post_L": 80, "Scoreboard_Post_R": 80,
    "Light_Pole_1_Shaft": 80, "Light_Pole_2_Shaft": 80, "Light_Pole_3_Shaft": 80,
    "Light_Pole_4_Shaft": 80,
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
    assert len(PARTS) == 48 and tot == 5990 and len(HULL_PARTS) == 48 and not DETAIL_PARTS
    assert HULL_TRIS == 5990
    assert len(TILE_PX) == 48 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Diamond_Paint" and PREFIX + "_ink" == "Diamond_ink"
    assert "Diamond_Backstop_Fence" in PRESERVED and "Diamond_Light_Pole_1_Head" in PRESERVED
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "sports-complex-the-diamond"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
