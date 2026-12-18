"""<!-- BR7-layout -->
<!-- BR6-layout -->
<!-- BR5-layout -->
<!-- BR4-layout -->
# fixpass2-bridge-broken-span-raise-guardrail
# fixpass1-bridge-broken-span-layout
Shared layout for bridge-broken-span (spec models/specs/bridge-broken-span.md).

The Broken Span collapsed two-lane highway bridge over a creek on a
24 x 9 x 8.6 m footprint (bounds x -12..12, y 0..8.6, z -4.5..4.5). Part
table in SPEC coordinates (x right, y up, z depth; front = -Z). Approach and
west abutment at -X; broken gap x 6.8..7.7 and fallen chunk at +X; creek slab
top y 0.30. Blender coords = (x, -z, y). Used by paint_atlas.py (system
Python), precheck_layout.py and build_bridge_broken_span.py (in Blender).
Pure-Python prism generator lives here so the precheck and the Blender
builder run the same code.

Tri accounting: 28 hull parts, 0 detail. Every spec row is met exactly:
paint 4354, ink 4354, total 8708 (caps 6000 / 20000). Prism tris: fan caps
2nk, fan1 (one fan cap, one flat cap) 2nk - 2, flat caps 2nk - 4.
Profiles: rect (4), pent (5, house shape: flat full-width bottom, vertical
sides, shallow ridge).
Rows that need a non-rectangular profile to hit their exact count:
Rubble_B 90 = pent fan k=9; Kudzu_Bank_L 170 = pent fan k=17;
Deck_Rubble 130 = pent fan k=13.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "BrokenSpan"
ROOT_NAME = "bridge-broken-span"
PAINTED_MAT = "mat_bridge-broken-span"
ATLAS_IMG = "TX_BrokenSpan_paint"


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
    _xoff = (cx - 0.5 * (rings[0][0] + rings[-1][0])) if axis == "x" else 0.0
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
                    verts.append((t + _xoff, cy + v, cz + u))
                else:
                    verts.append((t + _xoff, cy + u, cz + v))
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


# Creek slab: 53 rings along x -12..12, rect flat = 8*53 - 4 = 420
R_CREEK = alt(-12.0, 12.0, 53, 0.02)
# Deck: 70 rings along x -12..6.8, rect fan = 8*70 = 560
R_DECK = alt(-12.0, 6.8, 70, 0.025)
# East stub: 23 rings along x 7.7..12, rect flat = 8*23 - 4 = 180
R_STUB = alt(7.7, 12.0, 23, 0.025)
# Fallen chunk: 35 rings along x 7.4..12, rect fan = 8*35 = 280
R_CHUNK = alt(7.4, 12.0, 35, 0.04)
# Rubble A: 15 rings along x 7.5..9.3, rect fan = 8*15 = 120
R_RUBBLE_A = alt(7.5, 9.3, 15, 0.05)
# Rubble B: 9 rings along z -3.6..-2.4, pent fan = 10*9 = 90
R_RUBBLE_B = alt(-3.6, -2.4, 9, 0.04)
# Pier: 28 rings along y 0..7, rect flat = 8*28 - 4 = 220
R_PIER = alt(0.0, 7.0, 28, 0.03)
# Pier cap: 13 rings along x 0.7..3.3, rect flat = 8*13 - 4 = 100
R_CAP = alt(0.7, 3.3, 13, 0.025)
# West abutment: 43 rings along y 0..7, rect flat = 8*43 - 4 = 340
R_ABUT_W = alt(0.0, 7.0, 43, 0.03)
# East abutment: 35 rings along y 0..7, rect fan = 8*35 = 280
R_ABUT_E = alt(0.0, 7.0, 35, 0.03)
# Front guardrail: 23 rings along x -11.9..5.1, rect flat = 8*23 - 4 = 180
R_FRAIL = alt(-11.9, 5.1, 23, 0.02)
# Front posts: 5 rings along y 7.6..8.3, rect fan = 8*5 = 40 each
R_FPOST = alt(7.6, 8.4, 5, 0.015)
# Back guardrail: 20 rings along x -11.9..5.1, rect fan = 8*20 = 160
R_BRAIL = alt(-11.9, 5.1, 20, 0.02)
# Back posts: 5 rings along y 7.6..8.3, rect flat = 8*5 - 4 = 36 each
R_BPOST = alt(7.6, 8.4, 5, 0.015)
# Twisted guardrail: 19 rings along x 5.1..8.1, rect fan1 = 8*19 - 2 = 150
R_TWIST = alt(5.1, 8.1, 19, 0.03)
# Approach barricade: 23 rings along z -3.2..2.4, rect flat = 8*23 - 4 = 180
R_BARR_A = alt(-3.2, 2.4, 23, 0.025)
# Collapse barricade: 20 rings along z -2.5..1.7, rect fan = 8*20 = 160
R_BARR_C = alt(-2.5, 1.7, 20, 0.025)
# Kudzu bank L: 17 rings along z -4.5..-2.5, pent fan = 10*17 = 170
R_KUDZU_L = alt(-4.5, -2.5, 17, 0.06)
# Kudzu bank R: 18 rings along z 2.8..4.4, rect flat = 8*18 - 4 = 140
R_KUDZU_R = alt(2.8, 4.4, 18, 0.06)
# Kudzu deck: 19 rings along x -11.7..-10.1, rect fan1 = 8*19 - 2 = 150
R_KUDZU_D = alt(-11.7, -10.1, 19, 0.05)
# Deck rubble: 13 rings along z 0.9..3.5, pent fan = 10*13 = 130
R_DRUBBLE = alt(0.9, 3.5, 13, 0.03)

for _nm, _r, _k in (("CREEK", R_CREEK, 53), ("DECK", R_DECK, 70), ("STUB", R_STUB, 23),
                    ("CHUNK", R_CHUNK, 35), ("RUBBLE_A", R_RUBBLE_A, 15), ("RUBBLE_B", R_RUBBLE_B, 9),
                    ("PIER", R_PIER, 28), ("CAP", R_CAP, 13), ("ABUT_W", R_ABUT_W, 43),
                    ("ABUT_E", R_ABUT_E, 35), ("FRAIL", R_FRAIL, 23), ("FPOST", R_FPOST, 5),
                    ("BRAIL", R_BRAIL, 20), ("BPOST", R_BPOST, 5), ("TWIST", R_TWIST, 19),
                    ("BARR_A", R_BARR_A, 23), ("BARR_C", R_BARR_C, 20), ("KUDZU_L", R_KUDZU_L, 17),
                    ("KUDZU_R", R_KUDZU_R, 18), ("KUDZU_D", R_KUDZU_D, 19), ("DRUBBLE", R_DRUBBLE, 13)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- BrokenSpan_Paint (28 parts, 4354 tris; all hull) ----------------
    ("Creek_Slab", "Paint", (24.0, 0.3, 9.0), (0.0, 0.15, 0.0), "#4F7C82", 420, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_CREEK)),
    ("Deck", "Paint", (18.8, 0.65, 7.3), (-2.6, 7.325, 0.0), "#7A756C", 560, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_DECK)),
    ("East_Stub", "Paint", (4.3, 0.6, 7.3), (9.85, 7.3, 0.0), "#7A756C", 180, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STUB)),
    ("Fallen_Chunk", "Paint", (4.6, 0.7, 5.4), (6.7, 0.55, 1.0), "#7A756C", 280, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_CHUNK)),
    ("Rubble_A", "Paint", (1.8, 1.0, 1.6), (8.4, 0.7, -2.2), "#B4B2A6", 120, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_RUBBLE_A)),
    ("Rubble_B", "Paint", (1.2, 0.8, 1.2), (7.6, 0.6, -3.0), "#B4B2A6", 90, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_RUBBLE_B)),
    ("Pier", "Paint", (1.4, 7.0, 2.4), (2.0, 3.5, 0.0), "#B4B2A6", 220, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_PIER)),
    ("Pier_Cap", "Paint", (2.6, 0.4, 4.8), (2.0, 6.8, 0.0), "#B4B2A6", 100, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_CAP)),
    ("Abutment_West", "Paint", (4.0, 7.0, 8.6), (-10.0, 3.5, 0.0), "#B4B2A6", 340, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_ABUT_W)),
    ("Abutment_East", "Paint", (3.0, 7.0, 8.6), (10.5, 3.5, 0.0), "#B4B2A6", 280, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_ABUT_E)),
    ("Guardrail_Front_Rail", "Paint", (17.0, 0.35, 0.2), (-3.4, 8.0, -3.55), "#A6512A", 180, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_FRAIL)),
    ("Guardrail_Front_Post_1", "Paint", (0.16, 0.8, 0.16), (-11.0, 8.0, -3.58), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Guardrail_Front_Post_2", "Paint", (0.16, 0.8, 0.16), (-7.0, 8.0, -3.58), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Guardrail_Front_Post_3", "Paint", (0.16, 0.8, 0.16), (-3.0, 8.0, -3.58), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Guardrail_Front_Post_4", "Paint", (0.16, 0.8, 0.16), (1.0, 8.0, -3.58), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Guardrail_Front_Post_5", "Paint", (0.16, 0.8, 0.16), (5.0, 8.0, -3.58), "#56606A", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_FPOST)),
    ("Guardrail_Back_Rail", "Paint", (17.0, 0.35, 0.2), (-3.4, 8.0, 3.55), "#A6512A", 160, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_BRAIL)),
    ("Guardrail_Back_Post_1", "Paint", (0.16, 0.8, 0.16), (-11.0, 8.0, 3.58), "#56606A", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_BPOST)),
    ("Guardrail_Back_Post_2", "Paint", (0.16, 0.8, 0.16), (-7.0, 8.0, 3.58), "#56606A", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_BPOST)),
    ("Guardrail_Back_Post_3", "Paint", (0.16, 0.8, 0.16), (-3.0, 8.0, 3.58), "#56606A", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_BPOST)),
    ("Guardrail_Back_Post_4", "Paint", (0.16, 0.8, 0.16), (1.0, 8.0, 3.58), "#56606A", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_BPOST)),
    ("Twisted_Guardrail", "Paint", (3.0, 0.4, 0.9), (5.3, 7.8, 3.4), "#A6512A", 150, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan1", rings=R_TWIST)),
    ("Barricade_Approach", "Paint", (0.5, 1.0, 5.6), (-8.8, 8.1, -0.4), "#A6512A", 180, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_BARR_A)),
    ("Barricade_Collapse", "Paint", (0.5, 1.0, 4.2), (5.9, 8.1, -0.4), "#A6512A", 160, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_BARR_C)),
    ("Kudzu_Bank_L", "Paint", (2.4, 1.3, 2.0), (-5.0, 0.95, -3.5), "#5A7830", 170, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_KUDZU_L)),
    ("Kudzu_Bank_R", "Paint", (2.0, 1.1, 1.6), (3.2, 0.85, 3.6), "#5A7830", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_KUDZU_R)),
    ("Kudzu_Deck", "Paint", (1.6, 0.9, 1.4), (-10.9, 8.05, -2.9), "#5A7830", 150, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan1", rings=R_KUDZU_D)),
    ("Deck_Rubble", "Paint", (1.8, 0.5, 2.6), (5.8, 7.85, 2.2), "#B4B2A6", 130, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_DRUBBLE)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "BrokenSpan_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Creek_Slab": 256, "Deck": 256, "Fallen_Chunk": 256, "Abutment_West": 256,
    "East_Stub": 192, "Abutment_East": 192, "Pier": 192,
    "Guardrail_Front_Rail": 160, "Guardrail_Back_Rail": 160, "Twisted_Guardrail": 160,
    "Barricade_Approach": 160, "Barricade_Collapse": 160, "Pier_Cap": 160,
    "Kudzu_Bank_L": 160, "Kudzu_Deck": 160,
    "Rubble_A": 128, "Rubble_B": 128, "Kudzu_Bank_R": 128, "Deck_Rubble": 128,
    "Guardrail_Front_Post_1": 128, "Guardrail_Front_Post_2": 128, "Guardrail_Front_Post_3": 128,
    "Guardrail_Front_Post_4": 128, "Guardrail_Front_Post_5": 128,
    "Guardrail_Back_Post_1": 128, "Guardrail_Back_Post_2": 128, "Guardrail_Back_Post_3": 128,
    "Guardrail_Back_Post_4": 128,
}


def tile_rects():
    """Shelf pack of the 28 atlas tiles (rows sorted by tile size). Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 28 and tot == 4354 and len(HULL_PARTS) == 28 and not DETAIL_PARTS
    assert HULL_TRIS == 4354
    assert len(TILE_PX) == 28 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "BrokenSpan_Paint" and PREFIX + "_ink" == "BrokenSpan_ink"
    assert "BrokenSpan_Deck" in PRESERVED and "BrokenSpan_East_Stub" in PRESERVED
    assert "BrokenSpan_Twisted_Guardrail" in PRESERVED and "BrokenSpan_Fallen_Chunk" in PRESERVED
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "bridge-broken-span"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
