"""# fixpass4-bank-the-vault-roof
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
paint 3976, ink 3976, total 7952 (caps 6000 / 20000). Chimney_L/R
carry a raised 0.96 m cap collar (19 rings, 148 tris each). Prism tris: fan caps
2nk, fan1 (one fan cap, one flat cap) 2nk - 2, flat caps 2nk - 4.
Profiles: rect (4), pent (5, house shape: flat full-width bottom, vertical
sides, shallow ridge), ngon9 (9-sided round column), hip (custom hipped roof
generator: k rings along x, each ring a trapezoid with flat bottom at the
eaves and a ridge top that rises over the hip length at each end).
Rows that need a non-rectangular shape to hit their exact count:
Roof 520 = hip k=65 (8k tris); Canopy_Column_1/2 90 = ngon9 fan k=5;
Lantern_L/R 50 = pent fan k=5; Bush_L/R 130 = pent fan k=13.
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

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Vault_Paint (25 parts, 3960 tris; all hull) ----------------
    ("Ground_Slab", "Paint", (15.4, 0.15, 10.0), (0.0, 0.075, 0.0), "#B4B2A6", 260, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_SLAB)),
    ("Foundation", "Paint", (11.0, 0.35, 8.2), (-2.0, 0.325, 0.0), "#8C7A64", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_FOUND)),
    ("Body", "Paint", (11.0, 4.1, 8.0), (-2.0, 2.55, 0.0), "#D6C3A3", 760, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_BODY)),
    ("Roof", "Paint", (11.0, 0.9, 8.2), (-2.0, 5.05, 0.0), "#8B939C", 520, "hip",
     dict(rings=R_ROOF)),
    ("Chimney_L", "Paint", (0.96, 5.6, 0.96), (-6.6, 2.8, 2.0), "#B4B2A6", 148, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CHIM_CAP, scale=R_CHIM_SCALE)),
    ("Chimney_R", "Paint", (0.96, 5.6, 0.96), (2.6, 2.8, 2.0), "#B4B2A6", 148, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_CHIM_CAP, scale=R_CHIM_SCALE)),
    ("Entry_Surround", "Paint", (2.6, 3.1, 0.35), (-2.0, 2.3, -4.12), "#D6C3A3", 160, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_ENTRY)),
    ("Door", "Paint", (1.4, 2.5, 0.16), (-2.0, 2.0, -4.31), "#4E5434", 120, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_DOOR)),
    ("Step_1", "Paint", (3.2, 0.2, 0.8), (-2.0, 0.25, -4.58), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP1)),
    ("Step_2", "Paint", (3.0, 0.2, 0.6), (-2.0, 0.45, -4.4), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP2)),
    ("Step_3", "Paint", (2.8, 0.2, 0.5), (-2.0, 0.65, -4.28), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP3)),
    ("Lantern_L", "Paint", (0.2, 0.32, 0.16), (-4.0, 2.9, -4.08), "#E8A43A", 50, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_LANT)),
    ("Lantern_R", "Paint", (0.2, 0.32, 0.16), (0.0, 2.9, -4.08), "#E8A43A", 50, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_LANT)),
    ("Plaque", "Paint", (2.4, 0.45, 0.14), (-2.0, 4.075, -4.07), "#D6C3A3", 44, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_PLAQUE)),
    ("Win_Front_L", "Paint", (1.2, 1.7, 0.16), (-5.6, 2.4, -4.08), "#3B4A5A", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_WIN_F)),
    ("Win_Front_R", "Paint", (1.2, 1.7, 0.16), (1.6, 2.4, -4.08), "#3B4A5A", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_WIN_F)),
    ("Win_Side", "Paint", (0.16, 1.5, 1.1), (-7.58, 2.4, 0.0), "#3B4A5A", 110, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan1", rings=R_WIN_S)),
    ("Win_Back", "Paint", (1.0, 1.3, 0.16), (-2.0, 2.4, 4.08), "#3B4A5A", 110, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_WIN_B)),
    ("Back_Door", "Paint", (1.0, 2.2, 0.16), (1.2, 1.75, 4.08), "#4E5434", 100, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_BDOOR)),
    ("Back_Step", "Paint", (1.4, 0.5, 0.5), (1.2, 0.4, 4.3), "#B4B2A6", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_BSTEP)),
    ("Canopy", "Paint", (4.2, 0.35, 7.0), (5.6, 3.35, 0.0), "#8B939C", 320, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_CANOPY)),
    ("Canopy_Column_1", "Paint", (0.6, 3.05, 0.6), (7.0, 1.675, -2.8), "#D6C3A3", 90, "prism",
     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL)),
    ("Canopy_Column_2", "Paint", (0.6, 3.05, 0.6), (7.0, 1.675, 2.8), "#D6C3A3", 90, "prism",
     dict(axis="y", prof="ngon9", c=0.0, cap="fan", rings=R_COL)),
    ("Bush_L", "Paint", (1.2, 0.7, 1.4), (-6.7, 0.5, -4.2), "#5A7830", 130, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BUSH_L)),
    ("Bush_R", "Paint", (1.2, 0.7, 1.2), (6.6, 0.5, -4.3), "#5A7830", 130, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_BUSH_R)),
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
    assert len(PARTS) == 25 and tot == 3976 and len(HULL_PARTS) == 25 and not DETAIL_PARTS
    assert HULL_TRIS == 3976
    assert len(TILE_PX) == 25 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Vault_Paint" and PREFIX + "_ink" == "Vault_ink"
    for _n in ("Vault_Door", "Vault_Back_Door", "Vault_Win_Front_L", "Vault_Win_Front_R",
               "Vault_Win_Side", "Vault_Win_Back", "Vault_Canopy", "Vault_Canopy_Column_1",
               "Vault_Canopy_Column_2"):
        assert _n in PRESERVED, _n
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "bank-the-vault"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
