# ROOF-PASS-5-lake-the-shallows
"""Pure-Python precheck of layout.py: tris, positive volume, exact AABB, bounds.
Uses the same gen_prism as build_lake_the_shallows.py (shared in layout.py)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

def build_geom(name, size, pos, prm):
    sh = getattr(L, "SHRINK", {}).get(name)
    if sh:
        size = (size[0] - sh[0], size[1] - sh[1], size[2] - sh[2])
    vs, fs = L.gen_prism(prm, pos, size)
    vs = list(vs); fs = list(fs)
    for b in getattr(L, "EXTRAS", {}).get(name, ()):
        bp = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(b[4], 0.0), (b[5], 0.0)])
        bpos = ((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, (b[4] + b[5]) * 0.5)
        bsz = (b[1] - b[0], b[3] - b[2], b[5] - b[4])
        bv, bf = L.gen_prism(bp, bpos, bsz)
        off = len(vs); vs.extend(bv)
        fs.extend([tuple(off + i for i in face) for face in bf])
    return vs, fs


bad = 0
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = build_geom(name, size, pos, prm)
    got = sum(len(f) - 2 for f in fs)
    v = L.signed_volume(vs, fs)
    msg = []
    if got != tris:
        msg.append("tris %d != %d" % (got, tris))
    if v <= 0:
        msg.append("vol %.4f" % v)
    for k in range(3):
        lo = min(x[k] for x in vs); hi = max(x[k] for x in vs)
        wl = pos[k] - size[k] * 0.5; wh = pos[k] + size[k] * 0.5
        if abs(lo - wl) > 1e-6 or abs(hi - wh) > 1e-6:
            msg.append("axis%d %.5f..%.5f != %.5f..%.5f" % (k, lo, hi, wl, wh))
    if msg:
        bad += 1
        print("BAD", name, "; ".join(msg))
    else:
        print("ok  %-18s tris %4d vol %9.3f" % (name, got, v))
allx = [x[0] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]
ally = [x[1] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]
allz = [x[2] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 9.0) > 1e-6 or abs(max(allx) - 9.0) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 2.5) > 1e-6
        or abs(min(allz) + 7.0) > 1e-6 or abs(max(allz) - 7.0) > 1e-6):
    bad += 1
    print("BOUNDS BAD")
print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
