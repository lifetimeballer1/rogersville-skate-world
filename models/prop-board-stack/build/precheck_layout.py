"""# fixpass3-prop-board-stack
Pure-Python precheck of prop-board-stack layout.py: tris, volume, AABB,
bounds, contacts, tile pack, and saved PNG luma (when PIL is available)."""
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


def gen_prism(prm, pos, size):
    axis = prm["axis"]; prof = prm["prof"]; c = prm.get("c", 0.0); rings = prm["rings"]; cap = prm["cap"]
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
        print("ok  %-15s tris %3d vol %8.5f" % (name, got, v))
if len(L.PARTS) != 15:
    bad += 1
    print("BAD part count", len(L.PARTS))
allx = [x[0] for vs in geo.values() for x in vs]
ally = [x[1] for vs in geo.values() for x in vs]
allz = [x[2] for vs in geo.values() for x in vs]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 0.80) > 1e-6 or abs(max(allx) - 0.80) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 0.70) > 1e-6
        or abs(min(allz) + 0.30) > 1e-6 or abs(max(allz) - 0.30) > 1e-6):
    bad += 1
    print("BOUNDS BAD")


def aabb(nm):
    vs = geo[nm]
    return tuple((min(x[k] for x in vs), max(x[k] for x in vs)) for k in range(3))


def overlap(a, b):
    return tuple(min(a[k][1], b[k][1]) - max(a[k][0], b[k][0]) for k in range(3))


checks = []
for nm in ("Bearer_A", "Bearer_B"):
    b = aabb(nm)
    checks.append((nm + " y 0..0.08 z -0.06..0.30", abs(b[1][0]) < 1e-6 and abs(b[1][1] - 0.08) < 1e-6
                   and abs(b[2][0] + 0.06) < 1e-6 and abs(b[2][1] - 0.30) < 1e-6, (b[1], b[2])))
plank_bottoms = []
for i in range(1, 7):
    nm = "Plank_%d" % i
    b = aabb(nm)
    plank_bottoms.append((nm, b[1][0], b[1][1]))
    checks.append((nm + " y %.3f..%.3f z -0.14..0.30 x inside ±0.80" % (b[1][0], b[1][1]),
                   abs(b[2][0] + 0.14) < 1e-6 and abs(b[2][1] - 0.30) < 1e-6
                   and b[0][0] >= -0.80 - 1e-6 and b[0][1] <= 0.80 + 1e-6, (b[0], b[1], b[2])))
checks.append(("Plank_1 bottom = bearer top y 0.08", abs(plank_bottoms[0][1] - 0.08) < 1e-6, plank_bottoms[0]))
for i in range(1, 6):
    checks.append(("Plank_%d top = Plank_%d bottom" % (i, i + 1),
                   abs(plank_bottoms[i - 1][2] - plank_bottoms[i][1]) < 1e-6,
                   (plank_bottoms[i - 1][2], plank_bottoms[i][1])))
p6 = aabb("Plank_6")
checks.append(("Plank_6 top y 0.296", abs(p6[1][1] - 0.296) < 1e-6, p6[1]))
sa = aabb("Sheet_A"); sb = aabb("Sheet_B"); ra = aabb("Sheet_Rim_A"); rb = aabb("Sheet_Rim_B")
checks.append(("Sheet_A bottom = Plank_6 top y 0.296", abs(sa[1][0] - 0.296) < 1e-6, sa[1]))
checks.append(("Sheet_B bottom = Plank_6 top y 0.296", abs(sb[1][0] - 0.296) < 1e-6, sb[1]))
checks.append(("Sheet_A top y 0.68 inside Rim_A y 0.66..0.70", abs(sa[1][1] - 0.68) < 1e-6
               and abs(ra[1][0] - 0.66) < 1e-6 and abs(ra[1][1] - 0.70) < 1e-6, (sa[1], ra[1])))
checks.append(("Sheet_B top y 0.62 inside Rim_B y 0.60..0.64", abs(sb[1][1] - 0.62) < 1e-6
               and abs(rb[1][0] - 0.60) < 1e-6 and abs(rb[1][1] - 0.64) < 1e-6, (sb[1], rb[1])))
checks.append(("Rim_A top y 0.70, Rim_B top y 0.64", abs(ra[1][1] - 0.70) < 1e-6 and abs(rb[1][1] - 0.64) < 1e-6, (ra[1][1], rb[1][1])))
for nm, b in (("Sheet_A", sa), ("Sheet_B", sb)):
    checks.append((nm + " z inside ±0.30", b[2][0] >= -0.30 - 1e-6 and b[2][1] <= 0.30 + 1e-6, b[2]))
lb = aabb("Loose_Board")
checks.append(("Loose_Board y 0..0.036 on ground", abs(lb[1][0]) < 1e-6 and abs(lb[1][1] - 0.036) < 1e-6, lb[1]))
checks.append(("Loose_Board z -0.30..-0.06", abs(lb[2][0] + 0.30) < 1e-6 and abs(lb[2][1] + 0.06) < 1e-6, lb[2]))
checks.append(("Loose_Board back face touches bearer front z -0.06",
               abs(lb[2][1] - aabb("Bearer_A")[2][0]) < 1e-6, (lb[2][1], aabb("Bearer_A")[2][0])))
checks.append(("Loose_Board x inside ±0.80", lb[0][0] >= -0.80 - 1e-6 and lb[0][1] <= 0.80 + 1e-6, lb[0]))
for nm in ("Shim_A", "Shim_B"):
    b = aabb(nm)
    checks.append((nm + " bottom = Plank_6 top y 0.296", abs(b[1][0] - 0.296) < 1e-6, b[1]))
checks.append(("15 hull parts, 0 detail, 960 tris", len(L.HULL_PARTS) == 15 and len(L.PARTS) == 15
               and sum(p[5] for p in L.PARTS) == 960,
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
if len(r) != 15:
    bad += 1
    print("TILE BAD count", len(r))
for n in sorted(r):
    x0, y0, x1, y1 = r[n]
    print("  %-15s %4d x %-4d at (%4d,%4d)" % (n, x1 - x0, y1 - y0, x0, y0))
    if x0 < 2 or y0 < 2 or x1 > L.ATLAS - 2 or y1 > L.ATLAS - 2:
        bad += 1
        print("TILE BAD bounds", n)
    if x1 - x0 != L.TILE_PX[n] or y1 - y0 != L.TILE_H[n]:
        bad += 1
        print("TILE BAD size", n)
    if n.startswith("Sheet_Rim"):
        if y1 - y0 != L.RIM_STRIP_H:
            bad += 1
            print("TILE BAD rim strip height", n)
    else:
        want = max(2, int(round(L.TILE_PX[n] * L.UV_BAND[n])))
        if y1 - y0 != want:
            bad += 1
            print("TILE BAD height formula", n, y1 - y0, want)
names = sorted(r)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a = r[names[i]]; b = r[names[j]]
        if a[0] < b[2] + 2 and b[0] < a[2] + 2 and a[1] < b[3] + 2 and b[1] < a[3] + 2:
            bad += 1
            print("TILE BAD overlap/pad", names[i], names[j])

# saved PNG luma check (PIL)
PNG = os.path.join(os.path.dirname(HERE), "prop-board-stack-paint.png")
try:
    from PIL import Image
    im = Image.open(PNG).convert("RGB")
    g = im.convert("L")
    pmin = g.getextrema()[0]
    px = im.load()
    r7 = 255.0
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            rr, gg, bb = px[x, y][:3]
            v = 0.2126 * rr + 0.7152 * gg + 0.0722 * bb
            if v < r7:
                r7 = v
    print("PNG", im.size, "PIL min", pmin, "Rec709 min", round(r7, 2))
    if im.size != (L.ATLAS, L.ATLAS):
        bad += 1
        print("PNG BAD size", im.size)
    if pmin < 44.5 or pmin < 44:
        bad += 1
        print("PNG BAD PIL min", pmin)
    if r7 < 44.0:
        bad += 1
        print("PNG BAD Rec709 min", r7)
    for n in ("Bearer_A", "Bearer_B", "Shim_A", "Shim_B"):
        tm = g.crop(r[n]).getextrema()[0]
        print("  tile", n, "PIL min", tm)
        if tm < 48:
            bad += 1
            print("PNG BAD dark tile min", n, tm)
except ImportError:
    print("PNG check skipped (no PIL)")

print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
