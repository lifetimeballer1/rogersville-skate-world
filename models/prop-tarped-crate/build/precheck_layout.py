"""Pure-Python precheck of prop-tarped-crate layout.py: tris, volume, AABB, bounds, contacts, tile pack."""
import math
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
    if prof == "24":
        return [(hx * math.cos(2.0 * math.pi * j / 24.0), hy * math.sin(2.0 * math.pi * j / 24.0)) for j in range(24)]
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
    geo[name] = vs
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
        print("ok  %-15s tris %3d vol %8.5f" % (name, got, v))
if len(L.PARTS) != 15:
    bad += 1
    print("BAD part count", len(L.PARTS))
allx = [x[0] for vs in geo.values() for x in vs]
ally = [x[1] for vs in geo.values() for x in vs]
allz = [x[2] for vs in geo.values() for x in vs]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 0.50) > 1e-6 or abs(max(allx) - 0.50) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 0.86) > 1e-6
        or abs(min(allz) + 0.40) > 1e-6 or abs(max(allz) - 0.40) > 1e-6):
    bad += 1
    print("BOUNDS BAD")


def aabb(nm):
    vs = geo[nm]
    return tuple((min(x[k] for x in vs), max(x[k] for x in vs)) for k in range(3))


def overlap(a, b):
    return tuple(min(a[k][1], b[k][1]) - max(a[k][0], b[k][0]) for k in range(3))


checks = []
body = aabb("Crate_Body")
for nm in ("Crate_Batten_FL", "Crate_Batten_FR", "Crate_Batten_RL", "Crate_Batten_RR"):
    b = aabb(nm)
    ov = overlap(body, b)
    checks.append((nm + " overlaps body in xyz", all(v > 0.0 for v in ov), tuple(round(v, 4) for v in ov)))
    # 5 mm proud of the body face on x and z
    px = abs(b[0][0]) - 0.46 if b[0][0] < 0 else b[0][1] - 0.46
    pz = abs(b[2][0]) - 0.36 if b[2][0] < 0 else b[2][1] - 0.36
    checks.append((nm + " 5 mm proud (x %.3f, z %.3f)" % (px, pz), abs(px - 0.005) < 1e-6 and abs(pz - 0.005) < 1e-6, (round(px, 4), round(pz, 4))))
top = aabb("Tarp_Top")
checks.append(("Tarp_Top base = Crate_Body top y 0.64", abs(body[1][1] - 0.64) < 1e-6 and abs(top[1][0] - 0.64) < 1e-6, (body[1][1], top[1][0])))
for nm in ("Tarp_Front", "Tarp_Back", "Tarp_Side_L", "Tarp_Side_R"):
    b = aabb(nm)
    ov = overlap(top, b)
    checks.append((nm + " overlaps Tarp_Top xyz", all(v > 0.0 for v in ov), tuple(round(v, 4) for v in ov)))
ridge = aabb("Tarp_Ridge")
checks.append(("Tarp_Ridge base = Tarp_Top top y 0.74", abs(top[1][1] - 0.74) < 1e-6 and abs(ridge[1][0] - 0.74) < 1e-6, (top[1][1], ridge[1][0])))
for nm in ("Rope_Cross_A", "Rope_Cross_B"):
    b = aabb(nm)
    checks.append((nm + " base = Tarp_Top top y 0.74 (y %.3f..%.3f)" % (b[1][0], b[1][1]),
                   abs(b[1][0] - 0.74) < 1e-6 and abs(b[1][1] - 0.776) < 1e-6, b[1]))
    inside = b[0][0] >= top[0][0] and b[0][1] <= top[0][1] and b[2][0] >= top[2][0] and b[2][1] <= top[2][1]
    checks.append((nm + " inside Tarp_Top x/z", inside, (b[0], b[2])))
    out_ridge = b[0][0] >= ridge[0][1] or b[0][1] <= ridge[0][0]
    checks.append((nm + " outside ridge fold x ±0.12", out_ridge, b[0]))
flap = aabb("Tarp_Flap_F"); hem = aabb("Tarp_Hem_F"); front = aabb("Tarp_Front")
checks.append(("Tarp_Flap_F y 0.07..0.27", abs(flap[1][0] - 0.07) < 1e-6 and abs(flap[1][1] - 0.27) < 1e-6, flap[1]))
checks.append(("Tarp_Hem_F y 0.27..0.33", abs(hem[1][0] - 0.27) < 1e-6 and abs(hem[1][1] - 0.33) < 1e-6, hem[1]))
ovf = overlap(flap, hem)
checks.append(("flap/hem y overlap removed (overlap %.6f)" % ovf[1], abs(ovf[1]) <= 1e-9, ovf))
checks.append(("flap touches hem (y touch 0.27, x/z overlap)", abs(flap[1][1] - hem[1][0]) < 1e-6 and ovf[0] > 0 and ovf[2] > 0, (round(ovf[0], 4), round(ovf[2], 4))))
ovh = overlap(hem, front)
checks.append(("hem overlaps front drape", all(v > 0.0 for v in ovh), tuple(round(v, 4) for v in ovh)))
checks.append(("Tarp_Hem_F z centred -0.3825 (z %.4f..%.4f)" % (hem[2][0], hem[2][1]),
               abs((hem[2][0] + hem[2][1]) * 0.5 + 0.3825) < 1e-6, (hem[2][0], hem[2][1])))
checks.append(("15 hull parts, 0 detail, 988 tris", len(L.HULL_PARTS) == 15 and len(L.PARTS) == 15 and sum(p[5] for p in L.PARTS) == 988,
               (len(L.HULL_PARTS), len(L.PARTS), sum(p[5] for p in L.PARTS))))
for label, ok, got in checks:
    if ok:
        print("check ok", label, got)
    else:
        bad += 1
        print("CHECK BAD", label, got)
r = L.tile_rects()
print("UV_BAND", L.UV_BAND)
print("TILE_H", L.TILE_H)
print("tiles", len(r), "max y", max(v[3] for v in r.values()),
      "tile area", sum((v[2] - v[0]) * (v[3] - v[1]) for v in r.values()))
for n in sorted(r):
    x0, y0, x1, y1 = r[n]
    print("  %-15s %4d x %-4d at (%4d,%4d)" % (n, x1 - x0, y1 - y0, x0, y0))
print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
