"""Precheck for the bank-the-vault roof-stage layout (system Python).

Checks part count, tri counts, spec bounds, key roof heights, contact gaps and
atlas statistics. Run from the build folder:  python precheck_layout.py
"""
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

ATLAS = os.path.normpath(os.path.join(HERE, "..", "bank-the-vault-paint.png"))
ok = True


def check(name, cond, detail=""):
    global ok
    print("%-42s %s %s" % (name, "PASS" if cond else "FAIL", detail))
    if not cond:
        ok = False


xs = [v[0] for p in L.PARTS for v in p["verts"]]
ys = [v[1] for p in L.PARTS for v in p["verts"]]
zs = [v[2] for p in L.PARTS for v in p["verts"]]
check("15 parts", len(L.PARTS) == 15, str(len(L.PARTS)))
check("paint tris <= 5500", L.HULL_TRIS <= 5500, str(L.HULL_TRIS))
check("bounds x -7.7..7.7", abs(min(xs) + 7.7) < 1e-4 and abs(max(xs) - 7.7) < 1e-4, "%.4f..%.4f" % (min(xs), max(xs)))
check("bounds y 0..5.6", abs(min(ys)) < 1e-4 and abs(max(ys) - 5.6) < 1e-4, "%.4f..%.4f" % (min(ys), max(ys)))
check("bounds z -5..5", abs(min(zs) + 5.0) < 1e-4 and abs(max(zs) - 5.0) < 1e-4, "%.4f..%.4f" % (min(zs), max(zs)))
P = L.PART_BY_NAME
check("roof eave 4.60 / ridge 5.20", abs(P["Roof"]["aabb"][1] - 4.6) < 1e-6 and abs(P["Roof"]["aabb"][4] - 5.2) < 1e-6)
check("roof plan 11.40 x 8.40", abs(P["Roof"]["aabb"][3] - P["Roof"]["aabb"][0] - 11.4) < 1e-6 and abs(P["Roof"]["aabb"][5] - P["Roof"]["aabb"][2] - 8.4) < 1e-6)
check("1 chimney, top 5.60", abs(P["Chimney_Pot"]["aabb"][4] - 5.6) < 1e-6 and P["Chimney_R"]["aabb"][0] == 4.8)
check("chimney x +5.20 z +1.60", abs(0.5 * (P["Chimney_R"]["aabb"][0] + P["Chimney_R"]["aabb"][3]) - 5.2) < 1e-6 and abs(0.5 * (P["Chimney_R"]["aabb"][2] + P["Chimney_R"]["aabb"][5]) - 1.6) < 1e-6)
check("canopy on -X, outer top 3.38 wall top 4.02", abs(P["Canopy"]["aabb"][3] + 3.5) < 1e-6 and abs(P["Canopy"]["aabb"][0] + 7.7) < 1e-6 and abs(P["Canopy"]["aabb"][4] - 4.02) < 1e-6)
# contacts
gaps = {
    "slab->foundation": P["Foundation"]["aabb"][1] - P["Ground_Slab"]["aabb"][4],
    "foundation->body": P["Body"]["aabb"][1] - P["Foundation"]["aabb"][4],
    "body->roof": P["Roof"]["aabb"][1] - P["Body"]["aabb"][4],
    "canopy->wall": P["Canopy"]["aabb"][3] - P["Body"]["aabb"][0],
    "column base->slab": P["Canopy_Column_1"]["aabb"][1] - P["Ground_Slab"]["aabb"][4],
}
for k, g in gaps.items():
    check("gap %s <= 0.020" % k, abs(g) <= 0.020, "%.4f m" % g)
# chimney penetration: shaft bottom below the roof plane at its centre
check("chimney shaft starts inside roof", P["Chimney_R"]["aabb"][1] < L.roof_y(5.2, 1.6), "shaft y0 %.3f < roof %.3f" % (P["Chimney_R"]["aabb"][1], L.roof_y(5.2, 1.6)))
# atlas
img = np.asarray(Image.open(ATLAS).convert("RGB"), dtype=float)
lum = 0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2]
check("atlas 1024", img.shape[:2] == (1024, 1024))
check("atlas L min >= 44", lum.min() >= 44, "%.1f" % lum.min())
check("atlas mean 100..110", 100.0 <= lum.mean() <= 110.0, "%.2f" % lum.mean())
rx0, ry0, rx1, ry1 = L.TILES["Roof"]
rt = lum[ry0:ry1, rx0:rx1]
check("roof tile min >= 60", rt.min() >= 60, "%.1f" % rt.min())
check("roof tile mean >= 95", rt.mean() >= 95, "%.2f" % rt.mean())
print("PRECHECK", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
