"""Pure-Python precheck of prop-steel-drum layout.py: tris, volume, AABB, bounds, contacts, tile pack."""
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
    if prof == "dodec":
        return [(hx * math.cos(2.0 * math.pi * j / 12.0), hy * math.sin(2.0 * math.pi * j / 12.0)) for j in range(12)]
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
    for (t, ins) in rings:
        pts = profile_pts(prof, hx, hy, c, ins)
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
        print("ok  %-12s tris %3d vol %8.5f" % (name, got, v))
if len(L.PARTS) != 11:
    bad += 1
    print("BAD part count", len(L.PARTS))
allx = [x[0] for vs in geo.values() for x in vs]
ally = [x[1] for vs in geo.values() for x in vs]
allz = [x[2] for vs in geo.values() for x in vs]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 0.29) > 1e-6 or abs(max(allx) - 0.29) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 0.93) > 1e-6
        or abs(min(allz) + 0.29) > 1e-6 or abs(max(allz) - 0.29) > 1e-6):
    bad += 1
    print("BOUNDS BAD")


def aabb(nm):
    vs = geo[nm]
    return tuple((min(x[k] for x in vs), max(x[k] for x in vs)) for k in range(3))


checks = []
# body intersects every rim/hoop and all stay inside bounds
for nm in ("Rim_Bottom", "Hoop_Lower", "Hoop_Mid", "Hoop_Upper", "Rim_Top"):
    a = aabb("Drum_Body"); b = aabb(nm)
    ovy = min(a[1][1], b[1][1]) - max(a[1][0], b[1][0])
    ovx = min(a[0][1], b[0][1]) - max(a[0][0], b[0][0])
    checks.append(("body touches %s (y %.3f, x %.3f)" % (nm, ovy, ovx), ovy >= -1e-9 and ovx > 0.0, (round(ovy, 4), round(ovx, 4))))
# lid sits exactly on Rim_Top at y 0.86
a = aabb("Rim_Top"); b = aabb("Lid")
checks.append(("Lid base = Rim_Top top y 0.86", abs(a[1][1] - 0.86) < 1e-6 and abs(b[1][0] - 0.86) < 1e-6, (a[1][1], b[1][0])))
# bung and handles sit on lid top y 0.90
a = aabb("Lid")
for nm in ("Bung_Cap", "Lid_Handle_A", "Lid_Handle_B"):
    b = aabb(nm)
    checks.append(("%s base = Lid top y 0.90" % nm, abs(a[1][1] - 0.90) < 1e-6 and abs(b[1][0] - 0.90) < 1e-6, (a[1][1], b[1][0])))
    inside = b[0][0] >= a[0][0] - 1e-9 and b[0][1] <= a[0][1] + 1e-9 and b[2][0] >= a[2][0] - 1e-9 and b[2][1] <= a[2][1] + 1e-9
    checks.append(("%s inside lid x/z" % nm, inside, (nm, b[0], b[2])))
# label embedded in body front (z -0.288..-0.268, body front -0.28), y 0.61..0.82 between Hoop_Upper (top .605) and Rim_Top (base .82)
b = aabb("Label_Plate")
checks.append(("Label z crosses body front -0.28", b[2][0] < -0.28 < b[2][1], b[2]))
checks.append(("Label y 0.61..0.82 clear of hoops/rim", abs(b[1][0] - 0.61) < 1e-6 and abs(b[1][1] - 0.82) < 1e-6, b[1]))
# 11 hull parts, 0 detail, 956 tris
checks.append(("11 hull parts, 0 detail", len(L.HULL_PARTS) == 11 and len(L.DETAIL_PARTS) == 0, (len(L.HULL_PARTS), len(L.DETAIL_PARTS))))
checks.append(("956 paint tris", sum(p[5] for p in L.PARTS) == 956, sum(p[5] for p in L.PARTS)))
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
    print("  %-12s %4d x %-4d at (%4d,%4d)" % (n, x1 - x0, y1 - y0, x0, y0))
print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
