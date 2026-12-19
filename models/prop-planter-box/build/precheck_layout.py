"""# fixpass3-prop-planter-box
Pure-Python precheck of prop-planter-box layout.py: tris, volume, AABB,
bounds, contacts, timber corners flush with boards, weeds over the rim,
tile pack, and saved PNG luma (when PIL is available)."""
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
    scales = prm.get("scale")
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
if len(L.PARTS) != 19:
    bad += 1
    print("BAD part count", len(L.PARTS))
allx = [x[0] for vs in geo.values() for x in vs]
ally = [x[1] for vs in geo.values() for x in vs]
allz = [x[2] for vs in geo.values() for x in vs]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 0.45) > 1e-6 or abs(max(allx) - 0.45) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 0.62) > 1e-6
        or abs(min(allz) + 0.30) > 1e-6 or abs(max(allz) - 0.30) > 1e-6):
    bad += 1
    print("BOUNDS BAD")


def aabb(nm):
    vs = geo[nm]
    return tuple((min(x[k] for x in vs), max(x[k] for x in vs)) for k in range(3))


def overlap(a, b):
    return tuple(min(a[k][1], b[k][1]) - max(a[k][0], b[k][0]) for k in range(3))


checks = []
# timber corners flush with boards: same wood palette, 0.08 m thick, outer faces flush
for nm in ("Corner_FL", "Corner_FR", "Corner_BL", "Corner_BR"):
    p = L.PART_BY_NAME[nm]
    b = aabb(nm)
    checks.append((nm + " timber #6B4630", p[4] == "#6B4630", p[4]))
    checks.append((nm + " 0.08 m thick, y 0..0.44", abs(b[0][1] - b[0][0] - 0.08) < 1e-6
                   and abs(b[2][1] - b[2][0] - 0.08) < 1e-6
                   and abs(b[1][0]) < 1e-6 and abs(b[1][1] - 0.44) < 1e-6, b))
    checks.append((nm + " outer faces flush x ±0.45 z ±0.30",
                   abs(max(abs(b[0][0]), abs(b[0][1])) - 0.45) < 1e-6
                   and abs(max(abs(b[2][0]), abs(b[2][1])) - 0.30) < 1e-6, (b[0], b[2])))
    checks.append((nm + " inner faces x ±0.37 z ±0.22",
                   abs(min(abs(b[0][0]), abs(b[0][1])) - 0.37) < 1e-6
                   and abs(min(abs(b[2][0]), abs(b[2][1])) - 0.22) < 1e-6, (b[0], b[2])))
for nm in ("Box_Front", "Box_Back"):
    b = aabb(nm)
    zlo, zhi = sorted((abs(b[2][0]), abs(b[2][1])))
    checks.append((nm + " x -0.37..0.37 z ±(0.22..0.30) y 0..0.40",
                   abs(b[0][0] + 0.37) < 1e-6 and abs(b[0][1] - 0.37) < 1e-6
                   and abs(b[1][0]) < 1e-6 and abs(b[1][1] - 0.40) < 1e-6
                   and abs(zlo - 0.22) < 1e-6 and abs(zhi - 0.30) < 1e-6, b))
for nm in ("Box_L", "Box_R"):
    b = aabb(nm)
    xlo, xhi = sorted((abs(b[0][0]), abs(b[0][1])))
    checks.append((nm + " z -0.22..0.22 x ±(0.37..0.45) y 0..0.40",
                   abs(b[2][0] + 0.22) < 1e-6 and abs(b[2][1] - 0.22) < 1e-6
                   and abs(b[1][0]) < 1e-6 and abs(b[1][1] - 0.40) < 1e-6
                   and abs(xlo - 0.37) < 1e-6 and abs(xhi - 0.45) < 1e-6, b))
for nm in ("Lid_F", "Lid_B"):
    b = aabb(nm)
    zlo, zhi = sorted((abs(b[2][0]), abs(b[2][1])))
    checks.append((nm + " x -0.37..0.37 y 0.40..0.44 z ±(0.24..0.30)",
                   abs(b[0][0] + 0.37) < 1e-6 and abs(b[0][1] - 0.37) < 1e-6
                   and abs(b[1][0] - 0.40) < 1e-6 and abs(b[1][1] - 0.44) < 1e-6
                   and abs(zlo - 0.24) < 1e-6 and abs(zhi - 0.30) < 1e-6, b))
soil = aabb("Soil")
checks.append(("Soil x -0.37..0.37 z -0.22..0.22 y 0.38..0.44",
               abs(soil[0][0] + 0.37) < 1e-6 and abs(soil[0][1] - 0.37) < 1e-6
               and abs(soil[2][0] + 0.22) < 1e-6 and abs(soil[2][1] - 0.22) < 1e-6
               and abs(soil[1][0] - 0.38) < 1e-6 and abs(soil[1][1] - 0.44) < 1e-6, soil))
# weeds over the rim: shrubs overhang rim inner edge (x ±0.37, z ±0.22), tips <= 0.62
for nm in ("Shrub_1", "Shrub_2", "Shrub_3", "Shrub_4", "Shrub_Top"):
    b = aabb(nm)
    checks.append((nm + " y 0.42..<=0.62", b[1][0] >= 0.42 - 1e-6 and b[1][1] <= 0.62 + 1e-6, b[1]))
    if nm != "Shrub_Top":
        over = (b[0][0] < -0.37 - 1e-6 or b[0][1] > 0.37 + 1e-6
                or b[2][0] < -0.22 - 1e-6 or b[2][1] > 0.22 + 1e-6)
        checks.append((nm + " overhangs rim inner edge", over, (b[0], b[2])))
    checks.append((nm + " inside bounds x ±0.45 z ±0.30",
                   b[0][0] >= -0.45 - 1e-6 and b[0][1] <= 0.45 + 1e-6
                   and b[2][0] >= -0.30 - 1e-6 and b[2][1] <= 0.30 + 1e-6, (b[0], b[2])))
for nm in ("Dry_Stem_1", "Dry_Stem_2", "Dry_Stem_3"):
    b = aabb(nm)
    checks.append((nm + " y 0.40..0.62 over rim/corner top",
                   abs(b[1][0] - 0.40) < 1e-6 and abs(b[1][1] - 0.62) < 1e-6
                   and (abs(abs(b[0][0] + b[0][1]) * 0.5) > 0.37 or abs(abs(b[2][0] + b[2][1]) * 0.5) > 0.22), b))
checks.append(("19 hull parts, 0 detail, 992 tris", len(L.HULL_PARTS) == 19 and len(L.PARTS) == 19
               and sum(p[5] for p in L.PARTS) == 992,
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
if len(r) != 19:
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
    if n.startswith("Lid"):
        if y1 - y0 != L.LID_STRIP_H:
            bad += 1
            print("TILE BAD lid strip height", n)
    elif n.startswith("Dry_Stem"):
        if y1 - y0 != L.STEM_STRIP_H:
            bad += 1
            print("TILE BAD stem strip height", n)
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

PNG = os.path.join(os.path.dirname(HERE), "prop-planter-box-paint.png")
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
    for n in sorted(r):
        tp = g.crop(r[n]).getextrema()[0]
        if tp < 44:
            bad += 1
            print("PNG BAD tile min", n, tp)
except ImportError:
    print("PNG check skipped (no PIL)")

print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
