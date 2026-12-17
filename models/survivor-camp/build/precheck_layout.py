# precheck-yoff-survivor-camp
# ROOF-PASS-5-survivor-camp
"""Pure-Python precheck of layout.py geometry rules (tris, volume sign, AABB).

Mirrors gen_prism / profile_pts from build_survivor_camp.py without bpy.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L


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
    if prof == "pent":
        return [(-hx, -hy), (hx, -hy), (hx, hy * 0.55), (0.0, hy), (-hx, hy * 0.55)]
    if prof == "gable":
        return [(hx, -hy), (hx, -hy * 0.72), (hx * 0.06, hy), (-hx * 0.06, hy),
                (-hx, -hy * 0.72), (-hx, -hy), (-hx * 0.86, -hy * 0.651),
                (-hx * 0.34, hy * 0.301), (hx * 0.34, hy * 0.301), (hx * 0.86, -hy * 0.651)]
    if prof == "15":
        pts = []
        for j in range(15):
            a = 2.0 * math.pi * j / 15.0
            x = math.cos(a)
            y = math.sin(a)
            if x < 0.0:
                x = x / 0.9781476
            y = y / 0.9945219
            pts.append((hx * x, hy * y))
        return pts
    if prof == "arch":
        # pointed arch: apex +u (up), shoulders at 0.55, base at -u
        return [(-hx, hy), (-hx, -hy), (hx * 0.55, -hy), (hx, 0.0), (hx * 0.55, hy)]
    if prof == "10":
        pts = []
        for j in range(10):
            a = 2.0 * math.pi * j / 10.0
            pts.append((hx * math.cos(a), hy * math.sin(a) / 0.9510565))
        return pts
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
                verts.append((cx + u, t + (cy - 0.5 * (rings[0][0] + rings[-1][0])), cz + v))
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


def vol(verts, faces):
    v = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b = verts[f[i]]
            c = verts[f[i + 1]]
            v += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                  + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return v


def build_geom(name, size, pos, prm):
    sh = getattr(L, "SHRINK", {}).get(name)
    if sh:
        size = (size[0] - sh[0], size[1] - sh[1], size[2] - sh[2])
    vs, fs = gen_prism(prm, pos, size)
    vs = list(vs); fs = list(fs)
    for b in getattr(L, "EXTRAS", {}).get(name, ()):
        bp = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(b[4], 0.0), (b[5], 0.0)])
        bpos = ((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, (b[4] + b[5]) * 0.5)
        bsz = (b[1] - b[0], b[3] - b[2], b[5] - b[4])
        bv, bf = gen_prism(bp, bpos, bsz)
        off = len(vs); vs.extend(bv)
        fs.extend([tuple(off + i for i in face) for face in bf])
    return vs, fs


bad = 0
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = build_geom(name, size, pos, prm)
    got = sum(len(f) - 2 for f in fs)
    v = vol(vs, fs)
    msg = []
    if got != tris:
        msg.append("tris %d != %d" % (got, tris))
    if v <= 0:
        msg.append("vol %.4f" % v)
    for k in range(3):
        lo = min(x[k] for x in vs); hi = max(x[k] for x in vs)
        wl = pos[k] - size[k] * 0.5; wh = pos[k] + size[k] * 0.5
        if abs(lo - wl) > 1e-6 or abs(hi - wh) > 1e-6:
            msg.append("axis%d %.4f..%.4f != %.4f..%.4f" % (k, lo, hi, wl, wh))
    if msg:
        bad += 1
        print("BAD", name, "; ".join(msg))
    else:
        print("ok  %-20s tris %4d vol %8.2f" % (name, got, v))
allx = [x[0] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]
ally = [x[1] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]
allz = [x[2] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 7.0) > 1e-6 or abs(max(allx) - 7.0) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 6.5) > 1e-6
        or abs(min(allz) + 6.0) > 1e-6 or abs(max(allz) - 6.0) > 1e-6):
    bad += 1
    print("BOUNDS BAD")
print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
