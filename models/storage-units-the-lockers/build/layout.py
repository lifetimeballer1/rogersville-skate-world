"""<!-- LK7-layout -->
<!-- LK6-layout -->
<!-- LK5-layout -->
<!-- LK4-layout -->
# fixpass2-storage-units-the-lockers-seat-fence
Shared layout for storage-units-the-lockers (spec models/specs/storage-units-the-lockers.md).

The Lockers self-storage block on an 18 x 8 x 4.6 m module (bounds x -9..9,
y 0..4.6, z -4..4). Part table in SPEC coordinates (x right, y up, z depth;
front = -Z, roll-up doors and side door face -Z; chain-link fence and gate on
the +X side). Blender coords = (x, -z, y). Used by paint_atlas.py (system
Python), precheck_layout.py and build_storage_units_the_lockers.py (in
Blender). Pure-Python prism generator lives here so the precheck and the
Blender builder run the same code.

Tri accounting: 26 hull parts, 0 detail. Every spec row is met exactly:
paint 3610, ink 3610, total 7220 (caps 6000 / 20000). Prism tris: fan caps
2nk, fan1 (one fan cap, one flat cap) 2nk - 2, flat caps 2nk - 4. The gable
roof is a 10-point folded chevron profile extruded along x (ridge along x,
swap=True maps profile u -> z, v -> y): 20 * 31 = 620 tris.
"""
import math

ATLAS = 1024
INK_T = 0.030
CLASS = "building"
PREFIX = "Lockers"
ROOT_NAME = "storage-units-the-lockers"
PAINTED_MAT = "mat_storage-units-the-lockers"
ATLAS_IMG = "TX_Lockers_paint"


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
        # folded gable roof slab in (u, v): ridge at v=+1, eaves at v=-1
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


# Ground apron: 43 rings along x -9..9, alternating 0 / 0.025 m gravel dips. 8*43-4 = 340
R_APRON = alt(-9.0, 9.0, 43, 0.025)
# Block body: 103 rings along x -8.8..7.8, alternating 0 / 0.03 m corrugation ribs. 8*103-4 = 820
R_BODY = alt(-8.8, 7.8, 103, 0.03)
# Block roof: 31 rings along x -9..8, alternating 0 / 0.035 m corrugation ribs. 20*31 = 620
R_ROOF = alt(-9.0, 8.0, 31, 0.035)
# Roll-up doors: 19 rings along y 0.16..2.56, alternating 0 / 0.025 m slat relief. 8*19-2 = 150
R_DOOR = alt(0.16, 2.56, 19, 0.025)
# Side door: 15 rings along y 0.16..2.36, alternating 0 / 0.03 m panel relief. 8*15 = 120
R_SDOOR = alt(0.16, 2.36, 15, 0.03)
# Roof vents: 3 rings along y 4.2..4.6, oct flat = 16*3-4 = 44 (stem, turbine body, cap)
R_VENT = lin(4.2, 4.6, 3, [0.15, 0.0, 0.08])
# Front fascia: 10 rings along x -8.8..7.8, alternating 0 / 0.02 m trim relief. 8*10 = 80
R_FASCIA = alt(-8.8, 7.8, 10, 0.02)
# Bollards: 6 rings along y 0.16..0.81, rect flat = 8*6-4 = 44
R_BOLLARD = lin(0.16, 0.81, 6, [0.015, 0.0, 0.012, 0.014, 0.0, 0.018])
# Door light: 5 rings along y 2.42..2.70, rect fan = 8*5 = 40
R_LIGHT = alt(2.42, 2.70, 5, 0.02)
# Fence posts: 5 rings along y 0.16..1.76, rect flat = 8*5-4 = 36
R_FPOST = lin(0.16, 1.76, 5, [0.012, 0.0, 0.008, 0.0, 0.012])
# Fence panels: 14 rings along z, rect fan1 = 8*14-2 = 110 (mesh relief)
R_FPANEL1 = alt(-3.55, -1.45, 14, 0.012)
R_FPANEL2 = alt(-1.35, 0.75, 14, 0.012)
# Gate leaf: 18 rings along z 0.86..2.88, rect flat = 8*18-4 = 140
R_GATE = alt(0.86, 2.88, 18, 0.012)
# Padlock: 4 rings along y 0.92..1.08, rect flat = 8*4-4 = 28
R_PADLOCK = lin(0.92, 1.08, 4, [0.015, 0.0, 0.0, 0.015])

for _nm, _r, _k in (("APRON", R_APRON, 43), ("BODY", R_BODY, 103), ("ROOF", R_ROOF, 31),
                    ("DOOR", R_DOOR, 19), ("SDOOR", R_SDOOR, 15), ("VENT", R_VENT, 3),
                    ("FASCIA", R_FASCIA, 10), ("BOLLARD", R_BOLLARD, 6), ("LIGHT", R_LIGHT, 5),
                    ("FPOST", R_FPOST, 5), ("FPANEL1", R_FPANEL1, 14), ("FPANEL2", R_FPANEL2, 14),
                    ("GATE", R_GATE, 18), ("PADLOCK", R_PADLOCK, 4)):
    assert len(_r) == _k, (_nm, len(_r), _k)
    assert all(_r[j][0] < _r[j + 1][0] for j in range(len(_r) - 1)), _nm

# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- Lockers_Paint (26 parts, 3610 tris; all hull) ----------------
    ("Ground_Apron", "Paint", (18.0, 0.18, 8.0), (0.0, 0.09, 0.0), "#B4B2A6", 340, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_APRON)),
    ("Block_Body", "Paint", (16.6, 2.9, 5.2), (-0.5, 1.61, 1.0), "#D6C3A3", 820, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_BODY)),
    ("Block_Roof", "Paint", (17.0, 1.34, 5.8), (-0.5, 3.73, 1.0), "#8C7A64", 620, "prism",
     dict(axis="x", prof="gable", c=0.0, cap="fan", rings=R_ROOF, swap=True)),
    ("Door_Rollup_1", "Paint", (2.4, 2.4, 0.12), (-6.6, 1.36, -1.68), "#6E7048", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Door_Rollup_2", "Paint", (2.4, 2.4, 0.12), (-3.9, 1.36, -1.68), "#6E7048", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Door_Rollup_3", "Paint", (2.4, 2.4, 0.12), (-1.2, 1.36, -1.68), "#6E7048", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Door_Rollup_4", "Paint", (2.4, 2.4, 0.12), (1.5, 1.36, -1.68), "#6E7048", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Door_Rollup_5", "Paint", (2.4, 2.4, 0.12), (4.2, 1.36, -1.68), "#6E7048", 150, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan1", rings=R_DOOR)),
    ("Door_Side", "Paint", (1.0, 2.2, 0.12), (6.6, 1.26, -1.68), "#6E7048", 120, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_SDOOR)),
    ("Roof_Vent_1", "Paint", (0.6, 0.4, 0.6), (-5.4, 4.4, 1.0), "#8B939C", 44, "prism",
     dict(axis="y", prof="oct", c=0.09, cap="flat", rings=R_VENT)),
    ("Roof_Vent_2", "Paint", (0.6, 0.4, 0.6), (-2.4, 4.4, 1.0), "#8B939C", 44, "prism",
     dict(axis="y", prof="oct", c=0.09, cap="flat", rings=R_VENT)),
    ("Roof_Vent_3", "Paint", (0.6, 0.4, 0.6), (0.6, 4.4, 1.0), "#8B939C", 44, "prism",
     dict(axis="y", prof="oct", c=0.09, cap="flat", rings=R_VENT)),
    ("Roof_Vent_4", "Paint", (0.6, 0.4, 0.6), (3.6, 4.4, 1.0), "#8B939C", 44, "prism",
     dict(axis="y", prof="oct", c=0.09, cap="flat", rings=R_VENT)),
    ("Fascia_Front", "Paint", (16.6, 0.18, 0.18), (-0.5, 3.02, -1.72), "#6E7048", 80, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_FASCIA)),
    ("Bollard_1", "Paint", (0.16, 0.65, 0.16), (-7.8, 0.485, -1.88), "#A6512A", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_BOLLARD)),
    ("Bollard_2", "Paint", (0.16, 0.65, 0.16), (-1.2, 0.485, -1.88), "#A6512A", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_BOLLARD)),
    ("Bollard_3", "Paint", (0.16, 0.65, 0.16), (5.5, 0.485, -1.88), "#A6512A", 44, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_BOLLARD)),
    ("Door_Light", "Paint", (0.24, 0.28, 0.2), (6.6, 2.56, -1.68), "#D6C3A3", 40, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", rings=R_LIGHT)),
    ("Fence_Post_1", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, -3.6), "#56606A", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Post_2", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, -1.4), "#56606A", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Post_3", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, 0.8), "#56606A", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Post_4", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, 2.9), "#56606A", 36, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_FPOST)),
    ("Fence_Panel_1", "Paint", (0.07, 1.4, 2.1), (8.55, 0.86, -2.5), "#8B939C", 110, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_FPANEL1)),
    ("Fence_Panel_2", "Paint", (0.07, 1.4, 2.1), (8.55, 0.86, -0.3), "#8B939C", 110, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan1", rings=R_FPANEL2)),
    ("Gate_Leaf", "Paint", (0.07, 1.4, 2.02), (8.57, 0.86, 1.87), "#8B939C", 140, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_GATE)),
    ("Gate_Padlock", "Paint", (0.12, 0.16, 0.08), (8.48, 1.0, 0.9), "#56606A", 28, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_PADLOCK)),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = []
HULL_PARTS = [p[0] for p in PARTS]
GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Lockers_Paint"}
PRESERVED = [PREFIX + "_" + p[0] for p in PARTS]
HULL_TRIS = sum(p[5] for p in PARTS)

TILE_PX = {
    "Ground_Apron": 256, "Block_Body": 256, "Block_Roof": 256,
    "Door_Rollup_1": 192, "Door_Rollup_2": 192, "Door_Rollup_3": 192, "Door_Rollup_4": 192,
    "Door_Rollup_5": 192, "Fence_Panel_1": 192, "Fence_Panel_2": 192, "Gate_Leaf": 192,
    "Door_Side": 160, "Fascia_Front": 160,
    "Roof_Vent_1": 128, "Roof_Vent_2": 128, "Roof_Vent_3": 128, "Roof_Vent_4": 128,
    "Bollard_1": 128, "Bollard_2": 128, "Bollard_3": 128, "Door_Light": 128,
    "Fence_Post_1": 128, "Fence_Post_2": 128, "Fence_Post_3": 128, "Fence_Post_4": 128,
    "Gate_Padlock": 128,
}


def tile_rects():
    """Skyline bottom-left pack of the 26 atlas tiles. Returns name -> (x0,y0,x1,y1) px."""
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
    assert len(PARTS) == 26 and tot == 3610 and len(HULL_PARTS) == 26 and not DETAIL_PARTS
    assert HULL_TRIS == 3610
    assert len(TILE_PX) == 26 and set(TILE_PX) == set(PART_BY_NAME)
    assert NODE_NAME["Paint"] == "Lockers_Paint" and PREFIX + "_ink" == "Lockers_ink"
    assert "Lockers_Door_Rollup_1" in PRESERVED and "Lockers_Gate_Padlock" in PRESERVED
    assert INK_T == 0.030 and CLASS == "building" and ROOT_NAME == "storage-units-the-lockers"
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()))
