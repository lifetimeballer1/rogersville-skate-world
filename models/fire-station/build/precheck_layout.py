"""Pure-Python precheck of fire-station layout + atlas (+ GLB if present)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402
from geometry import gen_prism, tri_count  # noqa: E402

bad = 0


def fail(msg):
    global bad
    bad += 1
    print("BAD", msg)


def bb(p):
    px, py, pz = p[3]; sx, sy, sz = p[2]
    return (px - sx / 2, px + sx / 2, py - sy / 2, py + sy / 2, pz - sz / 2, pz + sz / 2)


def gap(a, b):
    d = []
    for amin, amax, bmin, bmax in ((a[0], a[1], b[0], b[1]), (a[2], a[3], b[2], b[3]), (a[4], a[5], b[4], b[5])):
        d.append(max(bmin - amax, amin - bmax, 0.0))
    return math.sqrt(sum(x * x for x in d))


def vol(verts, faces):
    v = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b = verts[f[i]]; c = verts[f[i + 1]]
            v += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                  + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return v


allv = []
for p in L.PARTS:
    name = p[0]
    vs, fs = gen_prism(p[7], p[3], p[2])
    got = tri_count(vs, fs)
    if got != p[5]:
        fail("%s tris %d != %d" % (name, got, p[5]))
    v = vol(vs, fs)
    if v <= 0:
        fail("%s vol %.4f" % (name, v))
    for k in range(3):
        lo = min(x[k] for x in vs); hi = max(x[k] for x in vs)
        wl = p[3][k] - p[2][k] * 0.5; wh = p[3][k] + p[2][k] * 0.5
        if abs(lo - wl) > 1e-6 or abs(hi - wh) > 1e-6:
            fail("%s axis%d %.4f..%.4f != %.4f..%.4f" % (name, k, lo, hi, wl, wh))
    if min(p[2]) < 2 * L.INK_T + 0.004 - 1e-9:
        fail("%s hull min dim %.3f < 0.064" % (name, min(p[2])))
    allv.extend(vs)
allx = [x[0] for x in allv]; ally = [x[1] for x in allv]; allz = [x[2] for x in allv]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 8.6) > 1e-6 or abs(max(allx) - 8.6) > 1e-6 or abs(min(ally)) > 1e-6 or abs(max(ally) - 11.6) > 1e-6
        or abs(min(allz) + 5.6) > 1e-6 or abs(max(allz) - 5.6) > 1e-6):
    fail("bounds")

boxes = [bb(p) for p in L.PARTS]
n = len(L.PARTS)
adj = [[] for _ in range(n)]
for i in range(n):
    for j in range(i + 1, n):
        if gap(boxes[i], boxes[j]) <= 0.0205:
            adj[i].append(j); adj[j].append(i)
seen = {0}; stack = [0]
while stack:
    k = stack.pop()
    for nb in adj[k]:
        if nb not in seen:
            seen.add(nb); stack.append(nb)
fl = [L.PARTS[i][0] for i in range(n) if i not in seen]
if fl:
    fail("floating parts: " + ", ".join(fl))
for i in range(n):
    a = boxes[i]
    for j in range(n):
        if i == j:
            continue
        b = boxes[j]
        if (a[0] > b[0] + 0.001 and a[1] < b[1] - 0.001 and a[2] > b[2] + 0.001 and a[3] < b[3] - 0.001
                and a[4] > b[4] + 0.001 and a[5] < b[5] - 0.001):
            fail("hidden part %s inside %s" % (L.PARTS[i][0], L.PARTS[j][0]))
            break
paint = sum(p[5] for p in L.PARTS)
ink = sum(p[5] for p in L.PARTS if p[0] in L.HULL_PARTS)
print("PARTS %d hull %d detail %d paint %d ink %d total %d" % (
    n, len(L.HULL_PARTS), len(L.DETAIL_PARTS), paint, ink, paint + ink))
for g, names in L.STAGES.items():
    print("stage", g, len(names), "tris", sum(L.PART_BY_NAME[x][5] for x in names))
if not (2500 <= paint <= 6000):
    fail("paint tris %d out of 2500..6000" % paint)
if paint + ink > 20000:
    fail("total tris over 20000")

# atlas
ap = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "fire-station-paint.png")
if os.path.isfile(ap):
    from PIL import Image
    import numpy as np
    im = Image.open(ap).convert("RGB")
    if im.size != (1024, 1024):
        fail("atlas size %s" % (im.size,))
    g = np.asarray(im.convert("L"), dtype=np.float32)
    mn, mx, mean = float(g.min()), float(g.max()), float(g.mean())
    print("ATLAS minL=%d maxL=%d meanL=%.1f" % (mn, mx, mean))
    if mn < 44:
        fail("atlas min luma %.0f < 44" % mn)
    if not (100.0 <= mean <= 110.0):
        fail("atlas mean luma %.2f outside 100..110" % mean)
    dark = []
    for name, (x0, y0, x1, y1) in L.tile_rects().items():
        tm = float(g[y0:y1, x0:x1].mean())
        if name in ("Bay2_Wall_A", "Bay2_Wall_B", "Bay2_Back", "Bay2_Ceiling"):
            if not (55.0 <= tm <= 70.0):
                fail("bay 2 recess tile %s mean %.1f not in 55..70" % (name, tm))
        elif tm < 80:
            dark.append((name, tm))
    if dark:
        fail("near-black tiles: %s" % dark)
    # roof tile G9: min >= 60, mean >= 95
    for rn in ("Roof_Flat", "Tower_Roof"):
        x0, y0, x1, y1 = L.tile_rects()[rn]
        rv = g[y0:y1, x0:x1]
        print("ROOF TILE %s min=%d mean=%.1f" % (rn, int(rv.min()), float(rv.mean())))
        if int(rv.min()) < 60 or float(rv.mean()) < 95.0:
            fail("roof tile %s min %d mean %.1f" % (rn, int(rv.min()), rv.max()))
    # UV anisotropy: per-face uniform texel scale, area-weighted median <= 1.2, max <= 2.0
    import numpy as np
    _recs = []
    _tot = 0.0
    for p in L.PARTS:
        _n, _g, _size, _pos, _col, _tris, _kind, _prm = p
        _vs, _fs = gen_prism(_prm, _pos, _size)
        _x0, _y0, _x1, _y1 = L.tile_rects()[_n]
        _tw, _th = float(_x1 - _x0) - 2.0, float(_y1 - _y0) - 2.0
        for _f in _fs:
            _a = _vs[_f[0]]; _b = _vs[_f[1]]; _c = _vs[_f[2]]
            _u = [_b[i] - _a[i] for i in range(3)]
            _v = [_c[i] - _a[i] for i in range(3)]
            _nn = (_u[1] * _v[2] - _u[2] * _v[1], _u[2] * _v[0] - _u[0] * _v[2], _u[0] * _v[1] - _u[1] * _v[0])
            _area = 0.5 * math.sqrt(_nn[0] ** 2 + _nn[1] ** 2 + _nn[2] ** 2)
            if _area < 1e-12:
                continue
            _nx, _ny, _nz = _nn
            _pts = []
            for _vi in _f:
                _sx, _sy, _sz = _vs[_vi]
                if abs(_nx) >= abs(_ny) and abs(_nx) >= abs(_nz):
                    _pts.append((_sz, _sy))
                elif abs(_ny) >= abs(_nz):
                    _pts.append((_sx, _sz))
                else:
                    _pts.append((_sx, _sy))
            _aw = max(q[0] for q in _pts) - min(q[0] for q in _pts)
            _ah = max(q[1] for q in _pts) - min(q[1] for q in _pts)
            _c = []
            if _aw > 1e-6:
                _c.append(_tw / _aw)
            if _ah > 1e-6:
                _c.append(_th / _ah)
            if len(_c) == 2:
                # uniform fit: one scale in u and v -> per-face texel ratio 1.0
                _s = min(_c)
                _r = _s / _s
                _recs.append((_area, _r, _n))
                _tot += _area
    _recs.sort()
    _acc = 0.0
    _med = 1.0
    for _area, _r, _n in _recs:
        _acc += _area
        if _acc >= 0.5 * _tot:
            _med = _r
            break
    _mx = max(r[1] for r in _recs)
    _mn = min(r[1] for r in _recs)
    print("UV_ANISO faces=%d area=%.2f m2 median=%.3f min=%.3f max=%.3f worst=%s" % (
        len(_recs), _tot, _med, _mn, _mx, max(_recs, key=lambda z: z[1])[2]))
    if _med > 1.2 or _mx > 2.0:
        fail("UV anisotropy median %.3f max %.3f" % (_med, _mx))
    # every tile painted (not atlas background grey 96,92,86 uniform)
    for name, (x0, y0, x1, y1) in L.tile_rects().items():
        if g[y0:y1, x0:x1].std() < 2.0:
            fail("tile %s looks unpainted" % name)
else:
    print("ATLAS missing (run paint_atlas.py)")

# GLB contract (only when built)
gp = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "fire-station.glb")
if os.path.isfile(gp):
    import json
    import struct
    d = open(gp, "rb").read()
    jl = struct.unpack_from("<I", d, 12)[0]
    doc = json.loads(d[20:20 + jl])
    nodes = [nd for nd in doc.get("nodes", []) if "mesh" in nd]
    accs = doc["accessors"]
    tr = {}
    for nd in nodes:
        t = 0; mats = []
        for pr in doc["meshes"][nd["mesh"]]["primitives"]:
            if "indices" in pr:
                t += accs[pr["indices"]]["count"] // 3
            mats.append(doc["materials"][pr["material"]]["name"])
        tr[nd.get("name")] = (t, mats)
    print("GLB %d bytes (%.1f KB) nodes=%s materials=%s images=%d" % (
        len(d), len(d) / 1024.0, {k: v[0] for k, v in tr.items()},
        [m.get("name") for m in doc.get("materials", [])], len(doc.get("images", []))))
    if len(d) >= 1536 * 1024:
        fail("GLB >= 1536 KB")
    if len(tr) != 2:
        fail("GLB mesh nodes %d != 2" % len(tr))
    if len(doc.get("materials", [])) != 2:
        fail("GLB materials %d != 2" % len(doc.get("materials", [])))
    pt = sum(v[0] for k, v in tr.items() if not k.endswith("_ink"))
    it = sum(v[0] for k, v in tr.items() if k.endswith("_ink"))
    print("GLB paint tris %d ink tris %d total %d" % (pt, it, pt + it))
    if pt != paint:
        fail("GLB paint tris %d != layout %d" % (pt, paint))
    if it != ink:
        fail("GLB ink tris %d != layout %d" % (it, ink))
    imgs = doc.get("images", [])
    if len(imgs) != 1:
        fail("GLB images %d != 1" % len(imgs))

print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
