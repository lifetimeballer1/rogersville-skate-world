"""Pure-Python precheck of redrock-fuel layout + atlas (+ GLB if present)."""
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402
from geometry import gen_prism, gen_extrude, tri_count, signed_volume, bbox_of  # noqa: E402

bad = 0


def fail(msg):
    global bad
    bad += 1
    print("BAD", msg)


def geom_of(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        return gen_prism(prm, pos, size)
    if kind == "extrude":
        return gen_extrude(prm["pts"], prm["axis"], prm["t0"], prm["t1"], prm.get("seg", 1))
    raise RuntimeError(kind)


def bb(p):
    px, py, pz = p[3]; sx, sy, sz = p[2]
    return (px - sx / 2, px + sx / 2, py - sy / 2, py + sy / 2, pz - sz / 2, pz + sz / 2)


def gap(a, b):
    d = []
    for amin, amax, bmin, bmax in ((a[0], a[1], b[0], b[1]), (a[2], a[3], b[2], b[3]), (a[4], a[5], b[4], b[5])):
        d.append(max(bmin - amax, amin - bmax, 0.0))
    return math.sqrt(sum(x * x for x in d))


allv = []
for p in L.PARTS:
    name = p[0]
    vs, fs = geom_of(p)
    got = tri_count(vs, fs)
    if got != p[5]:
        fail("%s tris %d != %d" % (name, got, p[5]))
    v = signed_volume(vs, fs)
    if v <= 0:
        fail("%s vol %.4f" % (name, v))
    pos, size = bbox_of(vs)
    if abs(pos[0] - p[3][0]) > 1e-4 or abs(pos[1] - p[3][1]) > 1e-4 or abs(pos[2] - p[3][2]) > 1e-4 \
            or abs(size[0] - p[2][0]) > 1e-4 or abs(size[1] - p[2][1]) > 1e-4 or abs(size[2] - p[2][2]) > 1e-4:
        fail("%s AABB %s %s != %s %s" % (name, pos, size, p[3], p[2]))
    if min(p[2]) < 2 * L.INK_T + 0.004 - 1e-9:
        fail("%s hull min dim %.3f < 0.064" % (name, min(p[2])))
    allv.extend(vs)
allx = [x[0] for x in allv]; ally = [x[1] for x in allv]; allz = [x[2] for x in allv]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) - L.BOUNDS[0]) > 1e-4 or abs(max(allx) - L.BOUNDS[1]) > 1e-4 or abs(min(ally) - L.BOUNDS[2]) > 1e-4
        or abs(max(ally) - L.BOUNDS[3]) > 1e-4 or abs(min(allz) - L.BOUNDS[4]) > 1e-4 or abs(max(allz) - L.BOUNDS[5]) > 1e-4):
    fail("bounds")

boxes = [bb(p) for p in L.PARTS]
n = len(L.PARTS)
adj = [[] for _ in range(n)]
for i in range(n):
    for j in range(i + 1, n):
        if gap(boxes[i], boxes[j]) <= 0.0205:
            adj[i].append(j); adj[j].append(i)
seen = set(i for i in range(n) if boxes[i][2] <= 0.001)
stack = list(seen)
while stack:
    k = stack.pop()
    for nb in adj[k]:
        if nb not in seen:
            seen.add(nb); stack.append(nb)
fl = [L.PARTS[i][0] for i in range(n) if i not in seen]
if fl:
    fail("floating parts: " + ", ".join(fl))
def _point_in_solid(vs, fs, pt, eps=0.001):
    cen = [sum(v[k] for v in vs) / len(vs) for k in range(3)]
    for f in fs:
        a, b, c = vs[f[0]], vs[f[1]], vs[f[2]]
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        w = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        nn = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        ln = math.sqrt(nn[0] ** 2 + nn[1] ** 2 + nn[2] ** 2)
        if ln < 1e-12:
            continue
        nn = (nn[0] / ln, nn[1] / ln, nn[2] / ln)
        dc = (cen[0] - a[0]) * nn[0] + (cen[1] - a[1]) * nn[1] + (cen[2] - a[2]) * nn[2]
        dp = (pt[0] - a[0]) * nn[0] + (pt[1] - a[1]) * nn[1] + (pt[2] - a[2]) * nn[2]
        if dc < 0:
            nn = (-nn[0], -nn[1], -nn[2]); dp = -dp; dc = -dc
        if dp > -eps:
            return False
    return True


geoms = {p[0]: geom_of(p) for p in L.PARTS}
for i in range(n):
    a = boxes[i]
    for j in range(n):
        if i == j:
            continue
        b = boxes[j]
        if (a[0] > b[0] + 0.001 and a[1] < b[1] - 0.001 and a[2] > b[2] + 0.001 and a[3] < b[3] - 0.001
                and a[4] > b[4] + 0.001 and a[5] < b[5] - 0.001):
            jv, jf = geoms[L.PARTS[j][0]]
            iv, _if = geoms[L.PARTS[i][0]]
            if all(_point_in_solid(jv, jf, v) for v in iv):
                fail("hidden part %s inside %s" % (L.PARTS[i][0], L.PARTS[j][0]))
                break
paint = sum(p[5] for p in L.PARTS)
ink = sum(p[5] for p in L.PARTS if p[0] in L.HULL_PARTS)
print("PARTS %d hull %d detail %d paint %d ink %d total %d" % (
    n, len(L.HULL_PARTS), len(L.DETAIL_PARTS), paint, ink, paint + ink))
for g, names in L.STAGES.items():
    print("stage", g, len(names), "tris", sum(L.PART_BY_NAME[x][5] for x in names))
if not (3000 <= paint <= 5500):
    fail("paint tris %d out of 3000..5500" % paint)
if paint + ink > 20000:
    fail("total tris over 20000")

# atlas
ap = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "redrock-fuel-paint.png")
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
    rects = L.tile_rects()
    dark = []
    for name, (x0, y0, x1, y1) in rects.items():
        tm = float(g[y0:y1, x0:x1].mean())
        if tm < 80:
            dark.append((name, round(tm, 1)))
        if float(g[y0:y1, x0:x1].std()) < 2.0:
            fail("tile %s looks unpainted" % name)
    if dark:
        fail("near-black tiles: %s" % dark)
    _roof_strips = ()
    _roof_full = ("Canopy_Roof", "Store_Roof")
    _rsum = 0.0
    _rn = 0
    for rn in _roof_strips + _roof_full:
        x0, y0, x1, y1 = rects[rn]
        rv = g[y0:y1, x0:x1]
        print("ROOF TILE %s min=%d mean=%.1f (%dx%d)" % (rn, int(rv.min()), float(rv.mean()), x1 - x0, y1 - y0))
        if int(rv.min()) < 60:
            fail("roof tile %s min %d < 60" % (rn, int(rv.min())))
        if rn in _roof_full and float(rv.mean()) < 95.0:
            fail("roof tile %s mean %.1f < 95" % (rn, float(rv.mean())))
        if rn in _roof_strips:
            _rsum += float(rv.mean()) * rv.size
            _rn += rv.size
    # UV contract: per-side shared fit (same grouping as assign_uv in
    # build_country_church.py): polygons are grouped by dominant axis+sign; each
    # group gets one in-plane basis from its area-weighted average normal, so
    # sloped roof faces and ring-tapered strips map with one uniform texel
    # scale. Anisotropy is measured for real: 2x2 Jacobian J from triangle-plane
    # metres to tile pixels, singular values s1 >= s2, ratio s1/s2 per triangle.
    def _sub(a, b):
        return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

    def _dot(a, b):
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    def _cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

    def _key_of(nn):
        ax, ay, az = abs(nn[0]), abs(nn[1]), abs(nn[2])
        if ax >= ay and ax >= az:
            return ("x", -1 if nn[0] < 0 else 1)
        if ay >= az:
            return ("y", -1 if nn[1] < 0 else 1)
        return ("z", -1 if nn[2] < 0 else 1)

    def _basis(key, n):
        if abs(n[1]) > 0.999:
            return (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)
        dx, dy, dz = -n[0], -n[1], -n[2]
        rx, rz = -dz, dx
        rl = math.sqrt(rx * rx + rz * rz)
        r = (rx / rl, 0.0, rz / rl)
        dn = (dy * r[2] - dz * r[1], dz * r[0] - dx * r[2], dx * r[1] - dy * r[0])
        return r, dn

    _recs = []
    _tot = 0.0
    _covers = {}
    for p in L.PARTS:
        _n = p[0]
        _vs, _fs = geom_of(p)
        _x0, _y0, _x1, _y1 = rects[_n]
        _tw, _th = float(_x1 - _x0), float(_y1 - _y0)
        _nsum = {}
        _faces = []
        for _f in _fs:
            _vv = [_vs[_i] for _i in _f]
            _nn = _cross(_sub(_vv[1], _vv[0]), _sub(_vv[2], _vv[0]))
            _l = math.sqrt(_dot(_nn, _nn))
            if _l < 1e-12:
                continue
            _nn = (_nn[0] / _l, _nn[1] / _l, _nn[2] / _l)
            _area = 0.0
            for _k in range(1, len(_f) - 1):
                _cr = _cross(_sub(_vs[_f[_k]], _vs[_f[0]]), _sub(_vs[_f[_k + 1]], _vs[_f[0]]))
                _area += 0.5 * math.sqrt(_dot(_cr, _cr))
            _key = _key_of(_nn)
            _s = _nsum.get(_key, (0.0, 0.0, 0.0))
            _nsum[_key] = (_s[0] + _nn[0] * _area, _s[1] + _nn[1] * _area, _s[2] + _nn[2] * _area)
            _faces.append((_f, _key, _area > 1e-9 and True or True))
        _sides = {}
        for _f, _key, _ok in _faces:
            _s = _nsum[_key]
            _sl = math.sqrt(_dot(_s, _s))
            _nrm = (_s[0] / _sl, _s[1] / _sl, _s[2] / _sl)
            _bs = _basis(_key, _nrm)
            _pts = [(_dot(_vs[_i], _bs[0]), _dot(_vs[_i], _bs[1])) for _i in _f]
            _sides.setdefault(_key, []).append((_f, _pts))
        _best = None
        for _sd, _fl in _sides.items():
            _av = [q[0] for _f, _pts in _fl for q in _pts]
            _bv = [q[1] for _f, _pts in _fl for q in _pts]
            _amin, _amax, _bmin, _bmax = min(_av), max(_av), min(_bv), max(_bv)
            _aw, _ah = _amax - _amin, _bmax - _bmin
            _cand = []
            if _aw > 1e-6:
                _cand.append((_tw - 2.0) / _aw)
            if _ah > 1e-6:
                _cand.append((_th - 2.0) / _ah)
            if not _cand:
                continue
            _sc = min(_cand)
            _ox = _x0 + 1.0 + ((_tw - 2.0) - _aw * _sc) * 0.5
            _oy = _y0 + 1.0 + ((_th - 2.0) - _ah * _sc) * 0.5
            _fit = min(_aw * _sc / _tw, _ah * _sc / _th)
            if _best is None or _fit > _best[0] + 1e-9:
                _best = (_fit, _sd, _aw, _ah, _aw * _sc / _tw, _ah * _sc / _th, _sc)
            for _f, _pts in _fl:
                _uv = [(_ox + (_q[0] - _amin) * _sc, _oy + (_q[1] - _bmin) * _sc) for _q in _pts]
                for _k in range(1, len(_f) - 1):
                    _p0, _p1, _p2 = _vs[_f[0]], _vs[_f[_k]], _vs[_f[_k + 1]]
                    _q0, _q1, _q2 = _uv[0], _uv[_k], _uv[_k + 1]
                    _e1 = _sub(_p1, _p0)
                    _e2 = _sub(_p2, _p0)
                    _cr = _cross(_e1, _e2)
                    _area = 0.5 * math.sqrt(_dot(_cr, _cr))
                    if _area < 1e-12:
                        continue
                    _l1 = math.sqrt(_dot(_e1, _e1))
                    if _l1 < 1e-12:
                        continue
                    _t1 = (_e1[0] / _l1, _e1[1] / _l1, _e1[2] / _l1)
                    _nr = (_cr[0] / (2 * _area), _cr[1] / (2 * _area), _cr[2] / (2 * _area))
                    _t2 = _cross(_nr, _t1)
                    _A = [[_dot(_e1, _t1), _dot(_e2, _t1)], [_dot(_e1, _t2), _dot(_e2, _t2)]]
                    _du1 = (_q1[0] - _q0[0], _q1[1] - _q0[1])
                    _du2 = (_q2[0] - _q0[0], _q2[1] - _q0[1])
                    _B = [[_du1[0], _du2[0]], [_du1[1], _du2[1]]]
                    _det = _A[0][0] * _A[1][1] - _A[0][1] * _A[1][0]
                    if abs(_det) < 1e-14:
                        continue
                    _ia = [[_A[1][1] / _det, -_A[0][1] / _det], [-_A[1][0] / _det, _A[0][0] / _det]]
                    _J = [[_B[i][0] * _ia[0][j] + _B[i][1] * _ia[1][j] for j in range(2)] for i in range(2)]
                    _ja, _jb, _jc, _jd = _J[0][0], _J[0][1], _J[1][0], _J[1][1]
                    _ee = (_ja * _ja + _jb * _jb + _jc * _jc + _jd * _jd) * 0.5
                    _ff = (_ja * _ja + _jb * _jb - _jc * _jc - _jd * _jd) * 0.5
                    _gg = _ja * _jc + _jb * _jd
                    _dd = math.sqrt(max(0.0, _ff * _ff + _gg * _gg))
                    _s1 = math.sqrt(max(0.0, _ee + _dd))
                    _s2 = math.sqrt(max(0.0, _ee - _dd))
                    if _s2 < 1e-9:
                        continue
                    _recs.append((_area, _s1 / _s2, _n))
                    _tot += _area
        if _best is not None:
            _covers[_n] = _best
    _recs.sort()
    _acc = 0.0
    _med = 1.0
    for _area, _r, _n in _recs:
        _acc += _area
        if _acc >= 0.5 * _tot:
            _med = _r
            break
    _big = [r[1] for r in _recs if r[0] >= 0.5]
    _mx_all = max(r[1] for r in _recs)
    _mx_big = max(_big) if _big else 1.0
    _mn = min(r[1] for r in _recs)
    print("UV_ANISO tris=%d area=%.2f m2 median=%.3f min=%.3f max=%.3f max_ge_0.5m2=%.3f big_tris=%d worst=%s" % (
        len(_recs), _tot, _med, _mn, _mx_all, _mx_big, len(_big), max(_recs, key=lambda z: z[1])[2]))
    if _med > 1.2 or _mx_big > 2.0:
        fail("UV anisotropy median %.3f max(area>=0.5m2) %.3f" % (_med, _mx_big))
    _keys = ("Canopy_Roof", "Canopy_Fascia", "Store_Roof", "Store_Body", "Store_Door",
             "Store_Window_L", "Store_Sign_Band", "Pump_00", "Pylon_Sign", "Apron",
             "Column_00", "Store_Plinth", "Dumpster", "Island_0", "Store_Door_Threshold")
    for _k in _keys:
        _ar, _sd, _aw, _ah, _uw, _uh, _sc = _covers[_k]
        _rx0, _ry0, _rx1, _ry1 = rects[_k]
        print("UV_SIDE %-18s side=%s face=%.2fx%.2f m tile=%dx%d px used=%.1f%%x%.1f%% scale=%.1f px/m" % (
            _k, _sd, _aw, _ah, _rx1 - _rx0, _ry1 - _ry0,
            100.0 * _uw, 100.0 * _uh, _sc))
        if min(_uw, _uh) < 0.85:
            fail("UV side fit %s uses only %.0f%% x %.0f%% of tile" % (_k, 100.0 * _uw, 100.0 * _uh))
else:
    print("ATLAS missing (run paint_atlas.py)")

# GLB contract (only when built)
gp = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "redrock-fuel.glb")
if os.path.isfile(gp):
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
    if len(doc.get("images", [])) != 1:
        fail("GLB images %d != 1" % len(doc.get("images", [])))


if os.path.isfile(gp):
    ap2 = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "redrock-fuel-paint.png")
    import hashlib
    if os.path.isfile(ap2):
        png = open(ap2, "rb").read()
        bin_off = 20 + jl + 8
        imgs = doc.get("images", [])
        okimg = False
        if len(imgs) == 1 and "bufferView" in imgs[0]:
            bv = doc["bufferViews"][imgs[0]["bufferView"]]
            emb = d[bin_off + bv.get("byteOffset", 0): bin_off + bv.get("byteOffset", 0) + bv["byteLength"]]
            okimg = (emb == png)
            print("GLB_IMAGE_EMBEDDED %d bytes sha256=%s PNG %d bytes sha256=%s IDENTICAL=%s" % (
                len(emb), hashlib.sha256(emb).hexdigest(), len(png), hashlib.sha256(png).hexdigest(), okimg))
        if not okimg:
            fail("GLB embedded image not byte-identical to committed PNG")

print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
