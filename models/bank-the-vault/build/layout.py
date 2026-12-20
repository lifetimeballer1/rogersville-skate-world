"""Shared layout for bank-the-vault roof region rebuild (ledger BV-01..BV-12).

Spec coords (x, y up, z; front = -Z), Blender = (x, -z, y).
Model footprint 15.4 x 10.0 x 5.6 m: x -7.7..7.7, y 0..5.6, z -5..5.
Body 11.0 x 8.0 m at x -3.5..7.5, z -4..4 (centre x +2.0); canopy side on -X
(viewer's right), non-canopy side on +X. Roof plan 11.40 x 8.40 (overhang 0.20),
eave 4.60, ridge 5.20, rise 0.60, hip 45 deg, ridge x +0.50..+3.50 at z 0.
Chimney at x +5.20, z +1.60: brick shaft, stone cap, round iron pot, top 5.60.
Canopy shed roof x -7.70..-3.50, z -3.50..+3.50: outer underside 3.20 / top
3.38, wall underside 3.84 / top 4.02; 7 ribs, 3 timber fascia boards, 2 timber
brackets at z +-2.80, 2 square stone pier columns at x -7.00, z +-2.80.

Stage 1 (ROOF REGION) builds the roof group plus the supporting shell only
(Ground_Slab, Foundation, Body). Doors, windows, wall trim and ground detail
come in the next region pushes.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Vault"
ROOT_NAME = "bank-the-vault"
PAINTED_MAT = "mat_bank-the-vault"
ATLAS_IMG = "TX_Vault_paint"
NODE_NAME = {"Paint": "Vault_Paint", "ink": "Vault_ink"}

# Tile rects in the 1024 atlas (x0, y0, x1, y1), y down (PNG space)
TILES = {
    "Roof": (0, 0, 256, 256),
    "Canopy": (256, 0, 512, 128),
    "Body": (256, 128, 512, 384),
    "Slab": (512, 0, 768, 256),
    "Roof_Trim": (512, 256, 640, 384),
    "Brick": (640, 256, 768, 384),
    "Timber": (768, 0, 896, 128),
    "Column": (896, 0, 1024, 128),
    "Foundation": (768, 128, 896, 256),
    "Stone_Cap": (896, 128, 960, 192),
    "Iron": (960, 128, 1024, 192),
}


def tile_rects():
    return dict(TILES)


# ------------------------------------------------------------ geometry ------
QUAD = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (0, 1, 5, 4), (3, 7, 6, 2))


def sgn_vol(verts, faces):
    v = 0.0
    c = [sum(p[i] for p in verts) / len(verts) for i in range(3)]
    for f in faces:
        for k in range(1, len(f) - 1):
            a = [verts[f[0]][i] - c[i] for i in range(3)]
            b = [verts[f[k]][i] - c[i] for i in range(3)]
            d = [verts[f[k + 1]][i] - c[i] for i in range(3)]
            v += (a[0] * (b[1] * d[2] - b[2] * d[1])
                  - a[1] * (b[0] * d[2] - b[2] * d[0])
                  + a[2] * (b[0] * d[1] - b[1] * d[0]))
    return v


def orient(verts, faces):
    if sgn_vol(verts, faces) < 0.0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def merge(parts):
    verts, faces = [], []
    for v, f in parts:
        o = len(verts)
        verts += v
        faces += [tuple(o + i for i in ff) for ff in f]
    return verts, faces


def box(x0, x1, y0, y1, z0, z1):
    verts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    return verts, list(QUAD)


def prism8(verts):
    """Closed 8-vertex block from 8 corners in box order; faces fixed by orient()."""
    faces = [tuple(q) for q in QUAD]
    return orient(verts, faces)


def rib(p0, p1, half_w, h, embed=0.02):
    """Triangular standing-seam rib from p0 to p1 (spec coords, y up)."""
    dx, dz = p1[0] - p0[0], p1[2] - p0[2]
    ln = math.hypot(dx, dz)
    if ln < 1e-6:
        return [], []
    px, pz = -dz / ln * half_w, dx / ln * half_w
    a0 = (p0[0] + px, p0[1] - embed, p0[2] + pz)
    b0 = (p0[0] - px, p0[1] - embed, p0[2] - pz)
    a1 = (p1[0] + px, p1[1] - embed, p1[2] + pz)
    b1 = (p1[0] - px, p1[1] - embed, p1[2] - pz)
    t0 = (p0[0], p0[1] + h, p0[2])
    t1 = (p1[0], p1[1] + h, p1[2])
    verts = [a0, b0, a1, b1, t0, t1]
    faces = [(0, 2, 5, 4), (1, 4, 5, 3), (0, 1, 4), (2, 5, 3), (0, 1, 3, 2)]
    return orient(verts, faces)


def cyl(cx, cz, y0, y1, r, n=12):
    """Closed n-gon cylinder along y."""
    verts = []
    for y in (y0, y1):
        for j in range(n):
            a = 2.0 * math.pi * j / n
            verts.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    faces = []
    for j in range(n):
        k = (j + 1) % n
        faces.append((j, k, n + k, n + j))
    faces.append(tuple(range(n - 1, -1, -1)))
    faces.append(tuple(range(n, 2 * n)))
    return orient(verts, faces)


def aabb(verts):
    xs = [v[0] for v in verts]; ys = [v[1] for v in verts]; zs = [v[2] for v in verts]
    return (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))


# ------------------------------------------------------------ roof shapes ---
ROOF_X0, ROOF_X1 = -3.70, 7.70
ROOF_Z0, ROOF_Z1 = -4.20, 4.20
EAVE, RIDGE = 4.60, 5.20
RIDGE_X0, RIDGE_X1 = 0.50, 3.50


def roof_y(x, z):
    """Hip roof surface height at plan point (x, z)."""
    t = max(abs(z) / 4.20, (abs(x - 2.0) - 1.50) / 4.20)
    return RIDGE - 0.60 * t


def hip_roof():
    A = (ROOF_X0, EAVE, ROOF_Z0); B = (ROOF_X1, EAVE, ROOF_Z0)
    C = (ROOF_X1, EAVE, ROOF_Z1); D = (ROOF_X0, EAVE, ROOF_Z1)
    E = (RIDGE_X0, RIDGE, 0.0); F = (RIDGE_X1, RIDGE, 0.0)
    verts = [A, B, C, D, E, F]
    faces = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]
    return orient(verts, faces)


def roof_seams():
    parts = []
    hw, hh = 0.032, 0.045
    # front (-z) and back (+z) slope ribs running along z at constant x
    xs = []
    x = -3.50
    while x <= 7.501:
        xs.append(round(x, 3))
        x += 0.50
    for x in xs:
        if abs(x - 2.0) < 1.50:
            continue  # ridge-span seams handled with the same list below
        zc = min(4.20, abs(x - 2.0) - 1.50)
        for s in (-1.0, 1.0):
            p0 = (x, EAVE, s * 4.20)
            p1 = (x, roof_y(x, s * zc), s * zc)
            if math.hypot(p1[0] - p0[0], p1[2] - p0[2]) > 0.05:
                parts.append(rib(p0, p1, hw, hh))
    # ridge-span seams along z from eave to ridge (x 0.65..3.35 step 0.45)
    for x in (0.65, 1.10, 1.55, 2.00, 2.45, 2.90, 3.35):
        for s in (-1.0, 1.0):
            parts.append(rib((x, EAVE, s * 4.20), (x, RIDGE, 0.0), hw, hh))
    # hip-end seams along x at constant z (left -X hip and right +X hip)
    for z in (-3.5, -3.0, -2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
        xl = ROOF_X0
        xle = 0.50 - abs(z)
        if xle - xl > 0.05:
            parts.append(rib((xl, EAVE, z), (xle, roof_y(xle, z), z), hw, hh))
        xr = ROOF_X1
        xre = 3.50 + abs(z)
        if xr - xre > 0.05:
            parts.append(rib((xr, EAVE, z), (xre, roof_y(xre, z), z), hw, hh))
    # ridge cap and 4 hip caps
    parts.append(rib((RIDGE_X0, RIDGE, 0.0), (RIDGE_X1, RIDGE, 0.0), 0.090, 0.065, embed=0.03))
    for (px, pz) in ((ROOF_X0, ROOF_Z0), (ROOF_X0, ROOF_Z1), (ROOF_X1, ROOF_Z0), (ROOF_X1, ROOF_Z1)):
        ex = RIDGE_X0 if px < 2.0 else RIDGE_X1
        # start each hip cap 0.11 m in from the eave corner so the cap stays
        # inside the 15.4 x 10.0 m plan (no rib overhang past the footprint)
        hx_, hz_ = ex - px, 0.0 - pz
        hl = math.hypot(hx_, hz_)
        t = 0.11 / hl
        sx0, sz0 = px + hx_ * t, pz + hz_ * t
        sy0 = EAVE + (RIDGE - EAVE) * t
        parts.append(rib((sx0, sy0, sz0), (ex, RIDGE, 0.0), 0.090, 0.065, embed=0.02))
    return merge(parts)


def canopy_roof():
    xo, xi = -7.70, -3.50
    z0, z1 = -3.50, 3.50
    yto, ybo = 3.38, 3.20
    yti, ybi = 4.02, 3.84
    verts = [
        (xo, ybo, z0), (xi, ybi, z0), (xi, yti, z0), (xo, yto, z0),
        (xo, ybo, z1), (xi, ybi, z1), (xi, yti, z1), (xo, yto, z1),
    ]
    return prism8(verts)


def canopy_seams():
    parts = []
    for z in (-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0):
        parts.append(rib((-7.70, 3.38, z), (-3.50, 4.02, z), 0.032, 0.045))
    return merge(parts)


def canopy_fascia():
    parts = []
    # outer board along x = -7.70, z -3.5..+3.5, y 3.08..3.38
    parts.append(box(-7.70, -7.60, 3.08, 3.38, -3.50, 3.50))
    # side boards along z = -3.50..-3.40 and +3.40..+3.50, top follows slope
    for (z0, z1) in ((-3.50, -3.40), (3.40, 3.50)):
        verts = [
            (-7.70, 3.08, z0), (-3.50, 3.72, z0), (-3.50, 4.02, z0), (-7.70, 3.38, z0),
            (-7.70, 3.08, z1), (-3.50, 3.72, z1), (-3.50, 4.02, z1), (-7.70, 3.38, z1),
        ]
        parts.append(prism8(verts))
    return merge(parts)


def canopy_bracket(z):
    parts = []
    # vertical board on the wall face x -3.65..-3.50, y 3.29..3.84
    parts.append(box(-3.65, -3.50, 3.29, 3.84, z - 0.06, z + 0.06))
    # corbel arm under the roof, x -4.00..-3.50, y 3.70..3.84
    parts.append(box(-4.00, -3.50, 3.70, 3.84, z - 0.06, z + 0.06))
    return merge(parts)


def canopy_column(z):
    c = z
    parts = []
    parts.append(box(-7.36, -6.64, 0.15, 0.37, c - 0.36, c + 0.36))   # base 0.72 sq
    parts.append(box(-7.275, -6.725, 0.37, 3.06, c - 0.275, c + 0.275))  # shaft 0.55 sq
    # sloped cap: top meets the canopy underside across the cap width
    verts = []
    for (x, zz) in ((-7.36, c - 0.36), (-6.64, c - 0.36), (-6.64, c + 0.36), (-7.36, c + 0.36)):
        yt = 3.20 + (0.64 / 4.20) * (x + 7.70)
        verts += [(x, 3.06, zz), (x, yt, zz)]
    # box-order verts: bottom/top pairs per corner -> build faces manually
    faces = [(0, 2, 4, 6)[::-1], (1, 3, 5, 7), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0)]
    parts.append(orient(verts, faces))
    return merge(parts)


# ------------------------------------------------------------ parts ---------
def _mk(name, tile, geom):
    v, f = geom
    tris = sum(len(ff) - 2 for ff in f)
    return {"name": name, "tile": tile, "verts": v, "faces": f, "tris": tris, "aabb": aabb(v)}


PARTS = [
    _mk("Ground_Slab", "Slab", box(-7.70, 7.70, 0.0, 0.15, -5.00, 5.00)),
    _mk("Foundation", "Foundation", box(-3.55, 7.55, 0.15, 0.50, -4.05, 4.05)),
    _mk("Body", "Body", box(-3.50, 7.50, 0.50, 4.60, -4.00, 4.00)),
    _mk("Roof", "Roof", hip_roof()),
    _mk("Roof_Seams", "Roof_Trim", roof_seams()),
    _mk("Chimney_R", "Brick", box(4.80, 5.60, 4.70, 5.20, 1.20, 2.00)),
    _mk("Chimney_Cap", "Stone_Cap", box(4.72, 5.68, 5.20, 5.34, 1.12, 2.08)),
    _mk("Chimney_Pot", "Iron", merge([cyl(5.20, 1.60, 5.34, 5.56, 0.18), cyl(5.20, 1.60, 5.56, 5.60, 0.23)])),
    _mk("Canopy", "Canopy", canopy_roof()),
    _mk("Canopy_Seams", "Roof_Trim", canopy_seams()),
    _mk("Canopy_Fascia", "Timber", canopy_fascia()),
    _mk("Canopy_Bracket_1", "Timber", canopy_bracket(-2.80)),
    _mk("Canopy_Bracket_2", "Timber", canopy_bracket(2.80)),
    _mk("Canopy_Column_1", "Column", canopy_column(-2.80)),
    _mk("Canopy_Column_2", "Column", canopy_column(2.80)),
]

PART_BY_NAME = {p["name"]: p for p in PARTS}
NAMES = [p["name"] for p in PARTS]
HULL_PARTS = list(NAMES)
HULL_TRIS = sum(p["tris"] for p in PARTS)

if __name__ == "__main__":
    for p in PARTS:
        print("%-18s %-11s tris %4d  aabb %s" % (p["name"], p["tile"], p["tris"],
              " ".join("%.3f" % v for v in p["aabb"])))
    xs = [v[0] for p in PARTS for v in p["verts"]]
    ys = [v[1] for p in PARTS for v in p["verts"]]
    zs = [v[2] for p in PARTS for v in p["verts"]]
    print("PARTS", len(PARTS), "PAINT_TRIS", HULL_TRIS)
    print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
