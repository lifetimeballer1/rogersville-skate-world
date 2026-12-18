"""Pure-Python precheck of prop-floodlight layout.py: tris, volume, AABB, bounds, contacts."""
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
        print("ok  %-12s tris %3d vol %8.5f" % (name, got, v))
if len(L.PARTS) != 21:
    bad += 1
    print("BAD part count", len(L.PARTS))
allx = [x[0] for v in geo.values() for x in v[0]]
ally = [x[1] for v in geo.values() for x in v[0]]
allz = [x[2] for v in geo.values() for x in v[0]]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 0.30) > 1e-6 or abs(max(allx) - 0.30) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 4.00) > 1e-6
        or abs(min(allz) + 0.30) > 1e-6 or abs(max(allz) - 0.30) > 1e-6):
    bad += 1
    print("BOUNDS BAD")


def rng(nm):
    vs, pos, size = geo[nm]
    return [(min(p[k] for p in vs), max(p[k] for p in vs)) for k in range(3)]


bx, by, bz = rng("Yoke_Bar")
nx, ny, nz = rng("Yoke_Neck")
mx, my, mz = rng("Mast_Upper")
cx, cy, cz = rng("Conduit_Box")
lx, ly, lz = rng("Mast_Lower")
print("Yoke_Neck z %.4f..%.4f Mast_Upper z %.4f..%.4f Yoke_Bar z %.4f..%.4f" % (nz[0], nz[1], mz[0], mz[1], bz[0], bz[1]))
checks = []
# Yoke_Neck clears Mast_Upper by at least 2 mm, and touches Yoke_Bar front at z -0.032
ok_neck_mast = nz[1] <= mz[0] - 0.002 + 1e-9
ok_neck_bar = abs(nz[1] - bz[0]) < 1e-9 and ny[1] > by[0] and ny[0] < by[1]
checks.append(("Yoke_Neck 2mm clear of Mast_Upper", ok_neck_mast, (nz[1], mz[0])))
checks.append(("Yoke_Neck seated on Yoke_Bar front (-0.032)", ok_neck_bar, (nz[1], bz[0])))
# Lamp cases seat into Yoke_Bar in z, and lens backs touch case fronts
for side in ("L", "R"):
    kx, ky, kz = rng("Lamp_Case_" + side)
    checks.append(("Lamp_Case_%s seated on Yoke_Bar (z overlap 7 mm)" % side,
                   kz[1] > bz[0] and kz[0] < bz[1] and ky[1] > by[0] and ky[0] < by[1],
                   (kz[0], kz[1], bz[0], bz[1])))
    ax, ay, az = rng("Lamp_Lens_" + side)
    checks.append(("Lamp_Lens_%s back touches case front (-0.165)" % side, abs(az[1] - kz[0]) < 1e-9, (az[1], kz[0])))
# Conduit box butts mast front at z -0.04 (no intrusion)
ok_cond = abs(cz[1] - lz[0]) < 1e-9
checks.append(("Conduit_Box butts Mast_Lower front (-0.04, no intrusion)", ok_cond, (cz[1], lz[0])))
# Cable front touches mast back at z +0.04
cax, cay, caz = rng("Cable")
checks.append(("Cable touches Mast_Lower back (+0.04)", abs(caz[0] - lz[1]) < 1e-9, (caz[0], lz[1])))
for label, ok, got in checks:
    if ok:
        print("contact ok", label, got)
    else:
        bad += 1
        print("CONTACT BAD", label, got)
r = L.tile_rects()
print("tiles", len(r), "max y", max(v[3] for v in r.values()),
      "tile area", sum((v[2] - v[0]) * (v[3] - v[1]) for v in r.values()))
print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
