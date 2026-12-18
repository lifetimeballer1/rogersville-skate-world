"""Pure-Python precheck of prop-wood-crate layout.py: tris, volume, AABB, bounds, contacts."""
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
        if abs(lo - wl) > 1e-6 or abs(hi - wh) > 1e-6:
            msg.append("axis%d %.5f..%.5f != %.5f..%.5f" % (k, lo, hi, wl, wh))
    if msg:
        bad += 1
        print("BAD", name, "; ".join(msg))
    else:
        print("ok  %-10s tris %3d vol %8.5f" % (name, got, v))
allx = [x[0] for v in geo.values() for x in v[0]]
ally = [x[1] for v in geo.values() for x in v[0]]
allz = [x[2] for v in geo.values() for x in v[0]]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 0.40) > 1e-6 or abs(max(allx) - 0.40) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 0.80) > 1e-6
        or abs(min(allz) + 0.40) > 1e-6 or abs(max(allz) - 0.40) > 1e-6):
    bad += 1
    print("BOUNDS BAD")
# contact checks (fixpass3): lid ends meet top rail inner faces; floors butt bottom rails and reach side rails.
def zr(n):
    vs, pos, size = geo[n]
    return (min(p[2] for p in vs), max(p[2] for p in vs))
def xr(n):
    vs, pos, size = geo[n]
    return (min(p[0] for p in vs), max(p[0] for p in vs))
contacts = [
    ("Lid_A z ends vs top rail inner faces", zr("Lid_A"), (-0.33, 0.33)),
    ("Lid_C z ends vs top rail inner faces", zr("Lid_C"), (-0.33, 0.33)),
    ("Floor_A z ends vs bottom rail inner faces", zr("Floor_A"), (-0.34, 0.34)),
    ("Floor_B z ends vs bottom rail inner faces", zr("Floor_B"), (-0.34, 0.34)),
    ("Floor_C z ends vs bottom rail inner faces", zr("Floor_C"), (-0.34, 0.34)),
]
for label, got, want in contacts:
    if abs(got[0] - want[0]) > 1e-6 or abs(got[1] - want[1]) > 1e-6:
        bad += 1
        print("CONTACT BAD", label, got, want)
    else:
        print("contact ok", label, got)
fx = (xr("Floor_A")[0], xr("Floor_C")[1])
if abs(fx[0] + 0.34) > 1e-6 or abs(fx[1] - 0.34) > 1e-6:
    bad += 1
    print("CONTACT BAD floor x outer vs side bottom rail inner faces", fx, (-0.34, 0.34))
else:
    print("contact ok floor x outer vs side bottom rail inner faces", fx)
print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
