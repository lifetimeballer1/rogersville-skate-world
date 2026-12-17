# DOORS-PASS-6-sports-complex-the-diamond
"""Pure-Python precheck of layout.py: tris, positive volume, exact AABB, bounds.
Uses the same gen_prism as build_sports_complex_the_diamond.py (shared in layout.py)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L


# DOORS-PASS-6: use the real build_geom (roof trim + gate extras) via AST.
import ast as _ast
_BP = os.path.join(HERE, "build_sports_complex_the_diamond.py")
_src = open(_BP, "r", encoding="utf-8").read()
_fn = {n.name: n for n in _ast.parse(_src).body if isinstance(n, _ast.FunctionDef)}
_ns = {"L": L}
exec(compile(_ast.Module(body=[_fn["build_geom"]], type_ignores=[]), _BP, "exec"), _ns)
build_geom = _ns["build_geom"]

bad = 0
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = build_geom(p)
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
        print("ok  %-20s tris %4d vol %9.3f" % (name, got, v))
allx = [x[0] for p in L.PARTS for x in build_geom(p)[0]]
ally = [x[1] for p in L.PARTS for x in build_geom(p)[0]]
allz = [x[2] for p in L.PARTS for x in build_geom(p)[0]]
print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
if (abs(min(allx) + 20.0) > 1e-6 or abs(max(allx) - 20.0) > 1e-6
        or abs(min(ally)) > 1e-6 or abs(max(ally) - 9.2) > 1e-6
        or abs(min(allz) + 20.0) > 1e-6 or abs(max(allz) - 20.0) > 1e-6):
    bad += 1
    print("BOUNDS BAD")
print("PRECHECK_OK" if bad == 0 else "PRECHECK_BAD %d" % bad)
sys.exit(0 if bad == 0 else 1)
