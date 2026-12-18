# GROUND-PASS-11-beacon-tower
# WALLS-PASS-10-beacon-tower
# GROUND-PASS-8-beacon-tower
# WALLS-PASS-7-beacon-tower
# DOORS-PASS-6-beacon-tower
# ROOF-PASS-5-beacon-tower
"""# fixpass1-beacon-tower-layout
Shared layout for beacon-tower (spec models/specs/beacon-tower.md).

Beacon Tower: four-legged timber scaffold watchtower on concrete pad footings
with X-braced panels, timber deck at 3.2 m with rail, ladder, mast to a top
beacon lamp at 8.6 m, microwave dish, Yagi antenna, patched tarp sunshade,
floodlight on a bracket, tilted solar panel on a ground foot, portable
generator with jerry can, battery bank and a faded warning flag. Bounds
x -2.3..2.3, y 0..8.6, z -2.1..2.1 (4.6 x 4.2 x 8.6 m). Part table in SPEC
coordinates (x right, y up, z depth; front = -Z). Blender coords = (x, -z, y).
Used by paint_atlas.py (system Python), precheck_layout.py and
build_beacon_tower.py (in Blender). Pure-Python prism generator lives here so
the precheck and the Blender builder run the same code.

Tri accounting: 47 hull parts, 0 detail. Every spec row is met exactly:
paint 4108, ink 4108, total 8216 (caps 6000 / 20000). Prism tris: fan caps
2nk, fan1 (one fan cap, one flat cap) 2nk - 2, flat caps 2nk - 4.
Profiles: rect (4), pent (5, house shape: flat full-width bottom, vertical
sides, shallow ridge). Solar_Panel uses a custom tilted-slab generator
(gen_tilt: k rings along z, each ring a rotated rectangle whose AABB is
exactly the part size; flat caps = 8k - 4 tris).
Rows that need a non-rectangular shape to hit their exact count:
Footing 50 = pent fan k=5; Leg 70 = pent fan k=7; Brace 70 = pent fan k=7;
Rail_Post 48 = rect fan k=6; Ladder_Rail 44 = rect flat k=6;
Rung 40 = rect fan k=5; Mast 100 = pent fan k=10; Dish 130 = pent fan k=13;
Tarp_Canopy 180 = pent fan k=18; Floodlight_Head 140 = pent fan k=14;
Solar_Panel 180 = tilt flat k=23; Solar_Foot 56 = pent flat k=6;
Fuel_Can 90 = pent fan k=9.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Beacon"
ROOT_NAME = "beacon-tower"
PAINTED_MAT = "mat_beacon-tower"
ATLAS_IMG = "TX_Beacon_paint"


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


def _tilt_corners(W, H, thick):
    """Corners (CCW) of a rectangle rotated by theta in (0, pi/2) with
    thickness `thick` whose AABB is exactly W x H, centred on (0, 0)."""
    b = thick * 0.5
    lo, hi = 0.0, math.pi * 0.5 - 0.02
    for _ in range(90):
        th = 0.5 * (lo + hi)
        f = (W * 0.5 - b * math.sin(th)) * math.tan(th) + b * math.cos(th) - H * 0.5
        if f < 0.0:
            lo = th
        else:
            hi = th
    th = 0.5 * (lo + hi)
    a = (W * 0.5 - b * math.sin(th)) / math.cos(th)
    c, s = math.cos(th), math.sin(th)
    return [(a * c + b * s, a * s - b * c),
            (a * c - b * s, a * s + b * c),
            (-a * c - b * s, -a * s + b * c),
            (-a * c + b * s, -a * s - b * c)]


def gen_tilt(p, pos, size):
    """Tilted slab: k rings along z, each ring a rotated rectangle (thickness
    p['thick']) whose AABB is exactly size; rings with frac > 0 shrink toward
    the centre for facet relief; flat caps. 8k - 4 tris."""
    cx, cy, cz = pos
    sx, sy, sz = size
    base = _tilt_corners(sx, sy, p["thick"])
    verts = []
    for (z, frac) in p["rings"]:
        f = 1.0 - frac
        for (u, v) in base:
            verts.append((cx + u * f, cy + v * f, z))
    k = len(p["rings"])
    n = 4
    faces = []
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            a, b = i * n + j, i * n + j1
            c2, d2 = (i + 1) * n + j1, (i + 1) * n + j
            faces.append((a, b, c2, d2))
    last = (k - 1) * n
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


# Footings: 5 rings along z, pent fan = 10*5 = 50 each (front z -1.4..-0.8, back z 0.8..1.4)
R_FOOT_F = alt(-1.4, -0.8, 5, 0.02)
R_FOOT_B = alt(0.8, 1.4, 5, 0.02)
# Legs: 7 rings along y 0.25..3.05, pent fan = 10*7 = 70 each
R_LEG = alt(0.25, 3.05, 7, 0.02)
# Braces: 7 rings along x/z -1.15..1.15, pent fan = 10*7 = 70 each
R_BRACE = alt(-1.15, 1.15, 7, 0.015)
# Deck: 35 rings along y 3.05..3.25, rect fan = 8*35 = 280
R_DECK = alt(3.05, 3.25, 35, 0.008)
# Rail posts: 6 rings along y 3.25..4.25, rect fan = 8*6 = 48 each
R_POST = alt(3.25, 4.25, 6, 0.015)
# Rails: 8 rings along x/z, rect flat = 8*8 - 4 = 60 each
R_RAIL_F = alt(-1.4, 1.4, 8, 0.012)
R_RAIL_S = alt(-1.35, 1.35, 8, 0.012)
# Ladder rails: 6 rings along y 0..3.25, rect flat = 8*6 - 4 = 44 each
R_LRAIL = alt(0.0, 3.25, 6, 0.012)
# Ladder rungs: 5 rings along x -0.33..0.33, rect fan = 8*5 = 40 each
R_RUNG = alt(-0.33, 0.33, 5, 0.01)
# Mast: 10 rings along y 3.25..8.4, pent fan = 10*10 = 100
R_MAST = alt(3.25, 8.4, 10, 0.02)
# Top light: 8 rings along y 8.4..8.6, rect flat = 8*8 - 4 = 60
R_LIGHT = alt(8.4, 8.6, 8, 0.01)
# Dish: 13 rings along x 0.05..0.65, pent fan = 10*13 = 130
R_DISH = alt(0.05, 0.65, 13, 0.02)
# Yagi boom: 6 rings along x -1..1, rect fan = 8*6 = 48
R_BOOM = alt(-1.0, 1.0, 6, 0.01)
# Yagi elements: 5 rings along y 7.95..8.55, rect fan = 8*5 = 40 each
R_ELEM = alt(7.95, 8.55, 5, 0.01)
# Tarp canopy: 18 rings along x -1.25..0.75, pent fan = 10*18 = 180
R_TARP = alt(-1.25, 0.75, 18, 0.03)
# Floodlight arm: 6 rings along x 1.3..1.9, rect fan = 8*6 = 48
R_ARM = alt(1.3, 1.9, 6, 0.01)
# Floodlight head: 14 rings along x 1.7..2.3, pent fan = 10*14 = 140
R_HEAD = alt(1.7, 2.3, 14, 0.02)
# Solar panel: 23 rings along z -0.9..1.3, tilt flat = 8*23 - 4 = 180
R_SOLAR = alt(-0.9, 1.3, 23, 0.012)
# Solar foot: 6 rings along z -0.3..0.7, pent flat = 10*6 - 4 = 56
R_SFOOT = alt(-0.3, 0.7, 6, 0.015)
# Generator: 25 rings along z -2.1..-1.3, rect fan = 8*25 = 200
R_GEN = alt(-2.1, -1.5, 25, 0.02)
# Fuel can: 9 rings along y 0..0.55, pent fan = 10*9 = 90
R_CAN = alt(0.0, 0.55, 9, 0.015)
# Battery bank: 15 rings along z 1.4..2.1, rect fan = 8*15 = 120
R_BATT = alt(1.4, 2.1, 15, 0.02)
# Flag: 8 rings along x 0.09..0.99, rect flat = 8*8 - 4 = 60
R_FLAG = alt(0.09, 0.99, 8, 0.012)

for _nm, _r, _k in (("FOOT_F", R_FOOT_F, 5), ("FOOT_B", R_FOOT_B, 5), ("LEG", R_LEG, 7), ("BRACE", R_BRACE, 7),
                    ("DECK", R_DECK, 35), ("POST", R_POST, 6), ("RAIL_F", R_RAIL_F, 8),
                    ("RAIL_S", R_RAIL_S, 8), ("LRAIL", R_LRAIL, 6), ("RUNG", R_RUNG, 5),
                    ("MAST", R_MAST, 10), ("LIGHT", R_LIGHT, 8), ("DISH", R_DISH, 13),
                    ("BOOM", R_BOOM, 6), ("ELEM", R_ELEM, 5), ("TARP", R_TARP, 18),
                    ("ARM", R_ARM, 6), ("HEAD", R_HEAD, 14), ("SOLAR", R_SOLAR, 23),
                    ("SFOOT", R_SFOOT, 6), ("GEN", R_GEN, 25), ("CAN", R_CAN, 9),
                    ("BATT", R_BATT, 15), ("FLAG", R_FLAG, 8)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Beacon_Paint (47 parts, 4108 tris; all hull) ----------------
    ("Footing_FL", "Paint", (0.6, 0.32, 0.6), (-1.1, 0.16, -1.1), "#B4B2A6", 98, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_FOOT_F)),
    ("Footing_FR", "Paint", (0.6, 0.32, 0.6), (1.1, 0.16, -1.1), "#B4B2A6", 98, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_FOOT_F)),
    ("Footing_BL", "Paint", (0.6, 0.32, 0.6), (-1.1, 0.16, 1.1), "#B4B2A6", 98, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_FOOT_B)),
    ("Footing_BR", "Paint", (0.6, 0.32, 0.6), (1.1, 0.16, 1.1), "#B4B2A6", 98, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_FOOT_B)),
    ("Leg_FL", "Paint", (0.30, 2.8, 0.30), (-1.2, 1.65, -1.2), "#907060", 94, "prism",
     dict(axis="y", prof="pent", c=0.0, cap="fan", rings=R_LEG)),
    ("Leg_FR", "Paint", (0.30, 2.8, 0.30), (1.2, 1.65, -1.2), "#907060", 94, "prism",
     dict(axis="y", prof="pent", c=0.0, cap="fan", rings=R_LEG)),
    ("Leg_BL", "Paint", (0.30, 2.8, 0.30), (-1.2, 1.65, 1.2), "#907060", 94, "prism",
     dict(axis="y", prof="pent", c=0.0, cap="fan", rings=R_LEG)),
    ("Leg_BR", "Paint", (0.30, 2.8, 0.30), (1.2, 1.65, 1.2), "#907060", 94, "prism",
     dict(axis="y", prof="pent", c=0.0, cap="fan", rings=R_LEG)),
    ("Brace_Front", "Paint", (2.3, 1.6, 0.15), (0.0, 1.6, -1.225), "#907060", 82, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_BRACE)),
    ("Brace_Back", "Paint", (2.3, 1.6, 0.15), (0.0, 1.6, 1.225), "#907060", 82, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_BRACE)),
    ("Brace_Left", "Paint", (0.15, 1.6, 2.3), (-1.225, 1.6, 0.0), "#907060", 82, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BRACE)),
    ("Brace_Right", "Paint", (0.15, 1.6, 2.3), (1.225, 1.6, 0.0), "#907060", 82, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BRACE)),
    ("Deck", "Paint", (2.92, 0.2, 2.92), (0.0, 3.15, 0.0), "#8C7A64", 328, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_DECK)),
    ("Rail_Post_FL", "Paint", (0.12, 1.04, 0.12), (-1.35, 3.77, -1.35), "#6A5040", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_POST)),
    ("Rail_Post_FR", "Paint", (0.12, 1.04, 0.12), (1.35, 3.77, -1.35), "#6A5040", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_POST)),
    ("Rail_Post_BL", "Paint", (0.12, 1.04, 0.12), (-1.35, 3.77, 1.35), "#6A5040", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_POST)),
    ("Rail_Post_BR", "Paint", (0.12, 1.04, 0.12), (1.35, 3.77, 1.35), "#6A5040", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_POST)),
    ("Rail_Front", "Paint", (2.8, 0.1, 0.1), (0.0, 4.15, -1.35), "#6A5040", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_RAIL_F)),
    ("Rail_Back", "Paint", (2.8, 0.1, 0.1), (0.0, 4.15, 1.35), "#6A5040", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_RAIL_F)),
    ("Rail_Left", "Paint", (0.1, 0.1, 2.7), (-1.35, 4.15, 0.0), "#6A5040", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_RAIL_S)),
    ("Rail_Right", "Paint", (0.1, 0.1, 2.7), (1.35, 4.15, 0.0), "#6A5040", 60, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_RAIL_S)),
    ("Ladder_Rail_L", "Paint", (0.1, 3.25, 0.1), (-0.38, 1.625, -1.37), "#907060", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_LRAIL)),
    ("Ladder_Rail_R", "Paint", (0.1, 3.25, 0.1), (0.38, 1.625, -1.37), "#907060", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_LRAIL)),
    ("Ladder_Rung_1", "Paint", (0.66, 0.08, 0.08), (0.0, 0.45, -1.44), "#8C7A64", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_RUNG)),
    ("Ladder_Rung_2", "Paint", (0.66, 0.08, 0.08), (0.0, 0.8, -1.44), "#8C7A64", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_RUNG)),
    ("Ladder_Rung_3", "Paint", (0.66, 0.08, 0.08), (0.0, 1.15, -1.44), "#8C7A64", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_RUNG)),
    ("Ladder_Rung_4", "Paint", (0.66, 0.08, 0.08), (0.0, 1.5, -1.44), "#8C7A64", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_RUNG)),
    ("Ladder_Rung_5", "Paint", (0.66, 0.08, 0.08), (0.0, 1.85, -1.44), "#8C7A64", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_RUNG)),
    ("Ladder_Rung_6", "Paint", (0.66, 0.08, 0.08), (0.0, 2.2, -1.44), "#8C7A64", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_RUNG)),
    ("Ladder_Rung_7", "Paint", (0.66, 0.08, 0.08), (0.0, 2.55, -1.44), "#8C7A64", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_RUNG)),
    ("Ladder_Rung_8", "Paint", (0.66, 0.08, 0.08), (0.0, 2.9, -1.44), "#8C7A64", 40, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_RUNG)),
    ("Mast", "Paint", (0.18, 5.15, 0.18), (0.0, 5.825, 0.0), "#6B4630", 100, "prism",
     dict(axis="y", prof="pent", c=0.0, cap="fan", rings=R_MAST)),
    ("Top_Light", "Paint", (0.18, 0.2, 0.18), (0.0, 8.5, 0.0), "#C9AA56", 60, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_LIGHT)),
    ("Dish", "Paint", (0.6, 0.7, 0.3), (0.35, 6.3, 0.0), "#B4B2A6", 130, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_DISH)),
    ("Yagi_Boom", "Paint", (2.0, 0.08, 0.08), (0.0, 7.95, 0.0), "#8B939C", 48, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_BOOM)),
    ("Yagi_Elem_1", "Paint", (0.08, 0.6, 0.08), (-0.7, 8.25, 0.0), "#8B939C", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_ELEM)),
    ("Yagi_Elem_2", "Paint", (0.08, 0.6, 0.08), (0.35, 8.25, 0.0), "#8B939C", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_ELEM)),
    ("Yagi_Elem_3", "Paint", (0.08, 0.6, 0.08), (0.7, 8.25, 0.0), "#8B939C", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_ELEM)),
    ("Tarp_Canopy", "Paint", (2.0, 0.115, 1.8), (-0.25, 4.2575, 0.6), "#6E7048", 252, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_TARP)),
    ("Floodlight_Arm", "Paint", (0.6, 0.12, 0.12), (1.6, 4.15, -0.4), "#56606A", 48, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_ARM)),
    ("Floodlight_Head", "Paint", (0.6, 0.5, 0.6), (2.0, 4.1, -0.4), "#56606A", 140, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_HEAD)),
    ("Solar_Panel", "Paint", (1.0, 1.6, 2.2), (-1.8, 0.95, 0.2), "#3B4A5A", 180, "tilt",
     dict(thick=0.12, rings=R_SOLAR)),
    ("Solar_Foot", "Paint", (1.0, 0.23, 1.0), (-1.8, 0.115, 0.2), "#B4B2A6", 80, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="flat", rings=R_SFOOT)),
    ("Generator", "Paint", (1.13, 0.8, 0.6), (0.615, 0.4, -1.8), "#C97A3F", 272, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_GEN)),
    ("Fuel_Can", "Paint", (0.44, 0.55, 0.38), (1.35, 0.275, -1.5), "#A6512A", 114, "prism",
     dict(axis="y", prof="pent", c=0.0, cap="fan", rings=R_CAN)),
    ("Battery_Bank", "Paint", (0.9, 0.6, 0.74), (0.75, 0.3, 1.73), "#56606A", 192, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_BATT)),
    ("Flag", "Paint", (0.9, 0.5, 0.08), (0.54, 7.5, 0.0), "#A6512A", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_FLAG)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}


# ROOF-PASS-5-beacon-tower: raised tarp hems and seam strips on Tarp_Canopy.
def roof_extras(name):
    if name != "Tarp_Canopy":
        return [], []
    boxes = [
        (-1.25, -1.19, 4.30, 4.315, -0.30, 1.50),   # left hem
        (0.69, 0.75, 4.30, 4.315, -0.30, 1.50),     # right hem
        (-0.85, -0.79, 4.30, 4.312, -0.26, 1.46),   # seam 1
        (-0.35, -0.29, 4.30, 4.312, -0.26, 1.46),   # seam 2
        (0.15, 0.21, 4.30, 4.312, -0.26, 1.46),     # seam 3
        (0.55, 0.61, 4.30, 4.312, -0.26, 1.46),     # seam 4
    ]
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        p = dict(axis="x", prof="rect", c=0.0, cap="flat",
                 rings=[(x0, 0.0), (x1, 0.0)])
        v, f = gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                         (x1 - x0, y1 - y0, z1 - z0))
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs



# DOORS-PASS-6-beacon-tower: generator service door and battery cabinet door.
def door_extras(name):
    if name == "Generator":
        boxes = [
            (1.15, 1.17, 0.12, 0.68, -2.02, -1.96),   # left post
            (1.15, 1.17, 0.12, 0.68, -1.64, -1.58),   # right post
            (1.15, 1.17, 0.62, 0.68, -1.96, -1.64),   # top rail
            (1.15, 1.17, 0.12, 0.18, -1.96, -1.64),   # bottom rail
            (1.15, 1.16, 0.18, 0.62, -1.96, -1.64),   # recessed leaf
            (1.16, 1.18, 0.34, 0.44, -1.74, -1.68),   # handle
        ]
    elif name == "Battery_Bank":
        boxes = [
            (0.42, 0.48, 0.08, 0.52, 1.37, 1.40),     # left post
            (1.02, 1.08, 0.08, 0.52, 1.37, 1.40),     # right post
            (0.48, 1.02, 0.46, 0.52, 1.37, 1.40),     # top rail
            (0.48, 1.02, 0.08, 0.14, 1.37, 1.40),     # bottom rail
            (0.48, 1.02, 0.14, 0.46, 1.385, 1.40),    # recessed leaf
            (0.90, 0.96, 0.26, 0.34, 1.36, 1.385),    # handle
        ]
    else:
        return [], []
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        p = dict(axis="x", prof="rect", c=0.0, cap="flat",
                 rings=[(x0, 0.0), (x1, 0.0)])
        v, f = gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                         (x1 - x0, y1 - y0, z1 - z0))
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs



# WALLS-PASS-7-beacon-tower: raised collars, brace rail, deck fascia, post caps.
def wall_extras(name):
    boxes = []
    if name in ("Leg_FL", "Leg_FR", "Leg_BL", "Leg_BR"):
        cx = -1.2 if name.endswith("L") else 1.2
        cz = -1.2 if name[-2] == "F" else 1.2
        boxes = [
            (cx - 0.15, cx + 0.15, 0.25, 0.35, cz - 0.15, cz + 0.15),   # base collar
            (cx - 0.15, cx + 0.15, 2.95, 3.05, cz - 0.15, cz + 0.15),   # cap collar
        ]
    elif name == "Brace_Front":
        boxes = [(-1.15, 1.15, 1.52, 1.68, -1.30, -1.24)]
    elif name == "Brace_Back":
        boxes = [(-1.15, 1.15, 1.52, 1.68, 1.24, 1.30)]
    elif name == "Brace_Left":
        boxes = [(-1.30, -1.24, 1.52, 1.68, -1.15, 1.15)]
    elif name == "Brace_Right":
        boxes = [(1.24, 1.30, 1.52, 1.68, -1.15, 1.15)]
    elif name == "Deck":
        boxes = [
            (-1.42, 1.42, 3.07, 3.17, -1.46, -1.42),   # front fascia
            (-1.42, 1.42, 3.07, 3.17, 1.42, 1.46),     # back fascia
            (-1.46, -1.42, 3.07, 3.17, -1.42, 1.42),   # left fascia
            (1.42, 1.46, 3.07, 3.17, -1.42, 1.42),     # right fascia
        ]
    elif name in ("Rail_Post_FL", "Rail_Post_FR", "Rail_Post_BL", "Rail_Post_BR"):
        cx = -1.35 if name.endswith("L") else 1.35
        cz = -1.35 if name[-2] == "F" else 1.35
        boxes = [(cx - 0.06, cx + 0.06, 4.25, 4.29, cz - 0.06, cz + 0.06)]
    if not boxes:
        return [], []
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        p = dict(axis="x", prof="rect", c=0.0, cap="flat",
                 rings=[(x0, 0.0), (x1, 0.0)])
        v, f = gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                         (x1 - x0, y1 - y0, z1 - z0))
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs



# GROUND-PASS-8-beacon-tower: anchor plates, solar mount rails, fuel can skids.
def ground_extras(name):
    boxes = []
    if name in ("Footing_FL", "Footing_FR", "Footing_BL", "Footing_BR"):
        cx = -1.1 if name.endswith("L") else 1.1
        cz = -1.1 if name[-2] == "F" else 1.1
        for dx in (-0.22, 0.22):
            for dz in (-0.22, 0.22):
                boxes.append((cx + dx - 0.04, cx + dx + 0.04, 0.28, 0.32,
                              cz + dz - 0.04, cz + dz + 0.04))
    elif name == "Solar_Foot":
        boxes = [
            (-2.25, -1.35, 0.19, 0.23, -0.15, -0.05),
            (-2.25, -1.35, 0.19, 0.23, 0.45, 0.55),
        ]
    elif name == "Fuel_Can":
        boxes = [
            (1.13, 1.57, 0.0, 0.04, -1.69, -1.65),
            (1.13, 1.57, 0.0, 0.04, -1.35, -1.31),
        ]
    if not boxes:
        return [], []
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        p = dict(axis="x", prof="rect", c=0.0, cap="flat",
                 rings=[(x0, 0.0), (x1, 0.0)])
        v, f = gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                         (x1 - x0, y1 - y0, z1 - z0))
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs

DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Beacon_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Deck": 224, "Generator": 224, "Solar_Panel": 224,
    "Tarp_Canopy": 160, "Floodlight_Head": 160, "Mast": 160, "Dish": 160, "Battery_Bank": 160,
    "Footing_FL": 112, "Footing_FR": 112, "Footing_BL": 112, "Footing_BR": 112,
    "Leg_FL": 112, "Leg_FR": 112, "Leg_BL": 112, "Leg_BR": 112,
    "Brace_Front": 112, "Brace_Back": 112, "Brace_Left": 112, "Brace_Right": 112,
    "Fuel_Can": 112, "Flag": 112,
    "Rail_Post_FL": 112, "Rail_Post_FR": 112, "Rail_Post_BL": 112, "Rail_Post_BR": 112,
    "Floodlight_Arm": 112,
    "Rail_Front": 96, "Rail_Back": 96, "Rail_Left": 96, "Rail_Right": 96,
    "Ladder_Rail_L": 96, "Ladder_Rail_R": 96,
    "Ladder_Rung_1": 96, "Ladder_Rung_2": 96, "Ladder_Rung_3": 96, "Ladder_Rung_4": 96,
    "Ladder_Rung_5": 96, "Ladder_Rung_6": 96, "Ladder_Rung_7": 96, "Ladder_Rung_8": 96,
    "Top_Light": 96, "Solar_Foot": 96, "Yagi_Boom": 96,
    "Yagi_Elem_1": 96, "Yagi_Elem_2": 96, "Yagi_Elem_3": 96,
}


def tile_rects():
    """Shelf pack of the 47 atlas tiles (rows sorted by tile size). Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 47 and tot == 4108 and len(HULL_PARTS) == 47 and not DETAIL_PARTS
    assert HULL_TRIS == 4108
    assert len(TILE_PX) == 47 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Beacon_Paint" and PREFIX + "_ink" == "Beacon_ink"
    for _n in ("Beacon_Deck", "Beacon_Mast", "Beacon_Top_Light", "Beacon_Dish", "Beacon_Yagi_Boom",
               "Beacon_Tarp_Canopy", "Beacon_Floodlight_Head", "Beacon_Solar_Panel",
               "Beacon_Generator", "Beacon_Battery_Bank", "Beacon_Ladder_Rail_L",
               "Beacon_Ladder_Rail_R"):
        assert _n in PRESERVED, _n
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "beacon-tower"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
