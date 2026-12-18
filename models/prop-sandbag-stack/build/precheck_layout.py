"""Pure-Python precheck of prop-sandbag-stack layout.py: tris, volume, AABB, bounds, seams, rows."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L


def profile_pts(prof, hx, hy, c, inset):
    hx = hx - inset
    hy = hy - inset
    if prof == "rect":
        return [(hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
    if prof == "oct":
        cc = min(c, 0.45 * min(hx, hy))
        return [(hx - cc, -hy), (hx, -hy + cc), (hx, hy - cc), (hx - cc, hy),
                (-hx + cc, hy), (-hx, hy - cc), (-hx, -hy + cc), (-hx + cc, -hy)]
    if prof == "hex":
        return [(hx, 0.0), (hx * 0.5, hy), (-hx * 0.5, hy), (-hx, 0.0), (-hx * 0.5, -hy), (hx * 0.5, -hy)]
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
    shifts = p.get("shift")
    for ri, (t, ins) in enumerate(rings):
        fx, fy = scales[ri] if scales else (1.0, 1.0)
        sh_y, sh_z = shifts[ri] if shifts else (0.0, 0.0)
        pts = profile_pts(prof, hx * fx, hy * fy, c, ins)
        n = len(pts)
        for (u, v) in pts:
            if axis == "z":
                verts.append((cx + u, cy + v + sh_y, t))
            elif axis == "x":
                verts.append((t, cy + u + sh_y, cz + v + sh_z))
            else:
                verts.append((cx + u + sh_y, t, cz + v + sh_z))
    k = len(rings)
    faces = []
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            a, b = i * n + j, i * n + j1
            c2, d2 = (i + 1) * n + j1, (i + 1) * n + j
            faces.append((a, d2, c2, b) if axis == "y" else (a, b, c2, d2))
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


bad = 0
geo = {}
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = gen_prism(prm, pos, size)
    geo[name] = (vs, pos, size)
    got = sum(len(f) - 2 for f in fs)
    v = signed_volume(vs, fs)
    msg = []
    if got != tris:
        msg.append("tris %d != %d" % (got, tris))
    if v <= 0:
        msg.append("vol %.6f" % v)
    for k in range(3):
        lo = min(x[k] for x in vs); hi = max(x[k] for x in vs)
        wl = pos[k] - size[k] * 0.5; wh = pos[k] + size[k] * 0.5
        if abs(lo - wl) > 2e-4 or abs(hi - wh) > 2e-4:
            msg.append("axis%d %.5f..%.5f != %.5f..%.5f" % (k, lo, hi, wl, wh))
    if msg:
        bad += 1
        print("BAD", name, "; ".join(msg))
    else:
        print("ok  %-11s tris %3d vol %8.5f" % (name, got, v))
if len(L.PARTS) != 14:
    bad += 1
    print("BAD part count", len(L.PARTS))
allx = [x[0] for v in geo.values() for x in v[0]]
ally = [x[1] for v in geo.values() for x in v[0]]
allz = [x[2] for v in geo.values() for x in v[0]]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 0.60) > 1e-6 or abs(max(allx) - 0.60) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 0.48) > 1e-6
        or abs(min(allz) + 0.305) > 1e-6 or abs(max(allz) - 0.305) > 1e-6):
    bad += 1
    print("BOUNDS BAD")


def xr(nm):
    vs = geo[nm][0]
    return (min(p[0] for p in vs), max(p[0] for p in vs))


def zr(nm):
    vs = geo[nm][0]
    return (min(p[2] for p in vs), max(p[2] for p in vs))


checks = []
# course 1 overlap 10 mm; course 3 butt at x 0 (no overlap); course 2 overlap 10 mm
for row, a, b, want in (("c1 front", "Bag_1_1", "Bag_1_2", 0.010), ("c1 back", "Bag_1_3", "Bag_1_4", 0.010),
                        ("c2 front", "Bag_2_1", "Bag_2_2", 0.010), ("c2 back", "Bag_2_3", "Bag_2_4", 0.010),
                        ("c3 front", "Bag_3_1", "Bag_3_2", 0.0), ("c3 back", "Bag_3_3", "Bag_3_4", 0.0)):
    ov = xr(a)[1] - xr(b)[0]
    checks.append(("%s x seam overlap %.4f (want %.4f)" % (row, ov, want), abs(ov - want) < 1e-6, ov))
# all rows symmetric at z +-0.135; row overlap 10 mm
for nm in ("Bag_1_1", "Bag_1_2", "Bag_2_1", "Bag_2_2", "Bag_3_1", "Bag_3_2"):
    checks.append((nm + " z centre -0.135", abs(geo[nm][1][2] + 0.135) < 1e-9, geo[nm][1][2]))
for nm in ("Bag_1_3", "Bag_1_4", "Bag_2_3", "Bag_2_4", "Bag_3_3", "Bag_3_4"):
    checks.append((nm + " z centre +0.135", abs(geo[nm][1][2] - 0.135) < 1e-9, geo[nm][1][2]))
for front, back in (("Bag_1_1", "Bag_1_3"), ("Bag_1_2", "Bag_1_4"), ("Bag_2_1", "Bag_2_3"),
                    ("Bag_2_2", "Bag_2_4"), ("Bag_3_1", "Bag_3_3"), ("Bag_3_2", "Bag_3_4")):
    ov = zr(front)[1] - zr(back)[0]
    checks.append(("%s/%s z row overlap %.4f (want 0.010)" % (front, back, ov), abs(ov - 0.010) < 1e-6, ov))
bx = [xr("Bag_%d_%d" % (c, i)) for c in (1, 2, 3) for i in (1, 2, 3, 4)]
bz = [zr("Bag_%d_%d" % (c, i)) for c in (1, 2, 3) for i in (1, 2, 3, 4)]
checks.append(("bags inside x +-0.58", abs(min(a for a, b in bx) + 0.58) < 1e-6 and abs(max(b for a, b in bx) - 0.58) < 1e-6,
               (min(a for a, b in bx), max(b for a, b in bx))))
checks.append(("bags inside z +-0.275", abs(min(a for a, b in bz) + 0.275) < 1e-6 and abs(max(b for a, b in bz) - 0.275) < 1e-6,
               (min(a for a, b in bz), max(b for a, b in bz))))
for tie, bag in (("Bag_Tie_L", "Bag_3_3"), ("Bag_Tie_R", "Bag_3_2")):
    tx = xr(tie); tz = zr(tie)
    bxr = xr(bag); bzr = zr(bag)
    ovx = min(tx[1], bxr[1]) - max(tx[0], bxr[0])
    ovz = min(tz[1], bzr[1]) - max(tz[0], bzr[0])
    checks.append(("%s touches %s (x/z overlap)" % (tie, bag), ovx > 0.015 and ovz > 0.015, (round(ovx, 4), round(ovz, 4))))
for label, ok, got in checks:
    if ok:
        print("check ok", label, got)
    else:
        bad += 1
        print("CHECK BAD", label, got)
r = L.tile_rects()
print("tiles", len(r), "max y", max(v[3] for v in r.values()),
      "tile area", sum((v[2] - v[0]) * (v[3] - v[1]) for v in r.values()))
print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
