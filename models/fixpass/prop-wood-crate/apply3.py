"""Fix pass 3 for prop-wood-crate (branch model/prop-wood-crate, PR #99).

Judge crate 2/10 FAIL fix list:
  1. All 34 tiles clean: no hatch/wear/blobs/cracks; 3 hard value bands,
     crisp seams, 2 nails per end. Drop the unused filler and repack the
     atlas with rectangular face-band tiles (no filler waste).
  2. Slat_F2/F3 blank stencil: one crisp clean rectangle + bar, no blobs/hatch.
  3. Lift Batten (now #8A664A) and Rail_B (now #6A5848) palettes; PIL luma
     floor 44+; bottom rails have 3 readable bands.
  4. Slats: clean 3 bands, bevel seams, nails, no clutter.
  5. Top and bottom rails: clean 3 bands and chamfer lines.
  6. Lid_A/Lid_C length 0.644 -> 0.66 (z ends meet top rail inner faces).
  7. Floor_A/B/C: 0.22 x 0.036 x 0.68 (butt bottom rails z +-0.34, reach
     side rails x +-0.34; no overlap, no gap).
  8. Docs: README crate section, manifest bytes, COORDINATION line, spec ink
     text/0.008 nominal 0.0121 max/luma floor 44+, PR #99 title+body.
Same-path guard. Idempotent.
"""
import os
import re
import sys

ROOT = os.getcwd()
ATLAS = os.path.join("models", "prop-wood-crate", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "prop-wood-crate", "build", "layout.py")
BUILD = os.path.join("models", "prop-wood-crate", "build", "build_prop_wood_crate.py")
PRECHECK = os.path.join("models", "prop-wood-crate", "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "prop-wood-crate.md")
README = os.path.join("models", "README.md")
CHANGED = []
MARKER = "# fixpass3-prop-wood-crate-clean-atlas"


def guard():
    here = os.path.realpath(ROOT)
    seen = set()
    for p in (ATLAS, LAYOUT, BUILD, SPEC, README):
        rp = os.path.realpath(p)
        if rp in seen or not rp.startswith(here + os.sep) or not os.path.isfile(rp):
            raise SystemExit("ERROR guard: " + p)
        seen.add(rp)


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    CHANGED.append(path)


def lf(s):
    return s.replace("\r\n", "\n")


def crlf(s, sample):
    return s.replace("\n", "\r\n") if "\r\n" in sample else s


def replace_exact(path, old, new, count=1):
    raw = read(path)
    t = lf(raw)
    if new in t:
        return False
    n = t.count(old)
    if n != count:
        raise SystemExit("ERROR anchor count %d != %d in %s: %r" % (n, count, path, old[:70]))
    write(path, crlf(t.replace(old, new, count), raw))
    return True


def replace_once(path, old, new):
    return replace_exact(path, old, new, 1)


NEW_PAINT = r'''# fixpass3-prop-wood-crate-clean-atlas
# Hand-painted 1024 px atlas for prop-wood-crate (system Python + PIL).
#
# 34 rectangular face-band tiles (no unused filler): each tile is
# width TILE_PX x height round(TILE_PX * UV_BAND), 2 px padding, shelf-packed.
# Every tile has 3 hard value bands, crisp seams/bevel/chamfer lines and
# 2 nails per end. No hatching, wear, blobs or cracks. The blank stencil on
# Slat_F2/F3 is one crisp rectangle + bar (no text). PIL luma floor 44+.
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "prop-wood-crate-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class T:
    def __init__(self, dr, rect, rng):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = float(self.x1 - self.x0)
        self.h = float(self.y1 - self.y0)
        self.rng = rng

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def rect(self, u0, v0, u1, v1, c):
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def line(self, pts, c, w=1.4):
        px = [self.P(u, v) for u, v in pts]
        self.d.line(px, fill=c, width=max(1, int(round(w * self.w / 100.0))))

    def frame(self, u0, v0, u1, v1, c, w=2.0):
        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], c, w)

    def nail(self, cu, cv, deep, light):
        x, y = self.P(cu, cv)
        r = max(2.0, 0.07 * self.h)
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=deep)
        r2 = max(1.0, r * 0.45)
        self.d.ellipse([x - r2 - r * 0.15, y - r2 - r * 0.15, x + r2 - r * 0.15, y + r2 - r * 0.15], fill=light)


def lift_luma(img, floor=44.5):
    """Lift every pixel with Rec.601 luma below floor by an equal RGB offset."""
    px = img.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < floor:
                k = int(math.ceil(floor - lum))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def bands_v(t, col, light, dark):
    """3 hard value bands across v: light top, mid base, dark bottom."""
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    t.line([(0.0, 0.30), (1.0, 0.30)], mix(light, col, 0.5), 0.8)
    t.line([(0.0, 0.66), (1.0, 0.66)], mix(col, dark, 0.5), 0.8)


def paint_batten(t, col, rng):
    # Bare wood corner post: clean 3 bands, crisp chamfer seams, 2 nails per end.
    light = mix(col, (232, 204, 168), 0.38)
    dark = mix(col, (44, 30, 20), 0.40)
    deep = mix(col, (26, 18, 12), 0.55)
    cream = mix(col, (230, 214, 186), 0.55)
    bands_v(t, col, light, dark)
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    for (uu, side) in ((0.10, 1), (0.90, -1)):
        t.line([(uu, 0.0), (uu, 1.0)], deep, 2.2)
        t.line([(uu + 0.04 * side, 0.0), (uu + 0.04 * side, 1.0)], mix(col, light, 0.45), 1.2)
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.2)
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.2)
    for vv in (0.055, 0.945):
        t.nail(0.33, vv, deep, cream)
        t.nail(0.67, vv, deep, cream)


def paint_slat(t, col, rng, name):
    # Bevelled slat: clean 3 bands, bevelled long edges, crisp end seams, 2 nails per end.
    light = mix(col, (232, 208, 172), 0.36)
    dark = mix(col, (54, 40, 28), 0.40)
    deep = mix(col, (34, 24, 16), 0.58)
    cream = mix(col, (226, 212, 184), 0.58)
    bands_v(t, col, light, dark)
    # bevel long edges
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.62))
    t.rect(0.0, 0.93, 1.0, 1.0, mix(col, dark, 0.55))
    t.line([(0.0, 0.07), (1.0, 0.07)], mix(col, light, 0.30), 1.0)
    t.line([(0.0, 0.93), (1.0, 0.93)], deep, 1.4)
    # crisp end seams (chamfered ends meet the battens)
    t.rect(0.0, 0.07, 0.022, 0.93, deep)
    t.rect(0.978, 0.07, 1.0, 0.93, deep)
    t.line([(0.030, 0.08), (0.030, 0.92)], mix(col, light, 0.42), 1.0)
    t.line([(0.970, 0.08), (0.970, 0.92)], mix(col, light, 0.42), 1.0)
    # 2 nails per end at both ends
    for vv in (0.32, 0.68):
        t.nail(0.072, vv, deep, cream)
        t.nail(0.928, vv, deep, cream)
    # blank stencil: one crisp clean rectangle + bar, no blobs/hatch/lettering
    if name == "Slat_F3":
        st = mix(col, cream, 0.72)
        u0, v0, u1, v1 = 0.30, 0.20, 0.70, 0.80
        t.rect(u0, v0, u1, v1, mix(col, dark, 0.18))
        t.frame(u0, v0, u1, v1, st, 2.2)
        t.rect(u0 + 0.06, v0 + 0.09, u1 - 0.06, v0 + 0.24, st)
    elif name == "Slat_F2":
        st = mix(col, cream, 0.62)
        u0, v0, u1, v1 = 0.35, 0.26, 0.65, 0.74
        t.rect(u0, v0, u1, v1, mix(col, dark, 0.14))
        t.frame(u0, v0, u1, v1, st, 2.0)
        t.rect(u0 + 0.05, v0 + 0.09, u1 - 0.05, v0 + 0.21, st)


def paint_toprail(t, col, rng):
    # Top rail: clean 3 bands, chamfer lines at the ends, 2 nails per end.
    light = mix(col, (232, 204, 166), 0.38)
    dark = mix(col, (42, 28, 18), 0.42)
    deep = mix(col, (26, 18, 12), 0.56)
    cream = mix(col, (226, 206, 176), 0.55)
    bands_v(t, col, light, dark)
    t.rect(0.0, 0.0, 1.0, 0.12, mix(col, light, 0.55))
    t.rect(0.0, 0.88, 1.0, 1.0, mix(col, dark, 0.50))
    t.line([(0.0, 0.12), (1.0, 0.12)], mix(col, light, 0.25), 0.9)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.2)
    for (uu, side) in ((0.045, 1), (0.955, -1)):
        t.line([(uu, 0.0), (uu, 1.0)], deep, 2.0)
        t.line([(uu + 0.032 * side, 0.0), (uu + 0.032 * side, 1.0)], mix(col, light, 0.42), 1.2)
    for uu in (0.085, 0.915):
        t.nail(uu, 0.32, deep, cream)
        t.nail(uu, 0.68, deep, cream)


def paint_bottomrail(t, col, rng):
    # Bottom rail: lifted palette, 3 readable bands, chamfer lines, 2 nails per end.
    light = mix(col, (204, 178, 146), 0.44)
    dark = mix(col, (50, 38, 28), 0.34)
    deep = mix(col, (28, 20, 14), 0.48)
    cream = mix(col, (226, 206, 176), 0.55)
    bands_v(t, col, light, dark)
    t.rect(0.0, 0.0, 1.0, 0.12, mix(col, light, 0.55))
    t.rect(0.0, 0.88, 1.0, 1.0, mix(col, dark, 0.50))
    t.line([(0.0, 0.12), (1.0, 0.12)], mix(col, light, 0.25), 0.9)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.2)
    for (uu, side) in ((0.045, 1), (0.955, -1)):
        t.line([(uu, 0.0), (uu, 1.0)], deep, 2.0)
        t.line([(uu + 0.032 * side, 0.0), (uu + 0.032 * side, 1.0)], mix(col, light, 0.42), 1.2)
    for uu in (0.085, 0.915):
        t.nail(uu, 0.32, deep, cream)
        t.nail(uu, 0.68, deep, cream)


def paint_lid(t, col, rng):
    # Lid / floor board: clean 3 bands, crisp end seams, 2 nails per end.
    light = mix(col, (232, 208, 172), 0.36)
    dark = mix(col, (54, 40, 28), 0.40)
    deep = mix(col, (34, 24, 16), 0.58)
    cream = mix(col, (226, 212, 184), 0.58)
    bands_v(t, col, light, dark)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.55))
    t.rect(0.0, 0.92, 1.0, 1.0, mix(col, dark, 0.50))
    t.line([(0.0, 0.08), (1.0, 0.08)], mix(col, light, 0.28), 1.0)
    t.line([(0.0, 0.92), (1.0, 0.92)], deep, 1.4)
    for uu in (0.035, 0.965):
        t.rect(uu - 0.016, 0.0, uu + 0.016, 1.0, deep)
    for uu in (0.085, 0.915):
        t.nail(uu, 0.32, deep, cream)
        t.nail(uu, 0.68, deep, cream)


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    if name.startswith("Batten"):
        paint_batten(t, col, rng)
    elif name.startswith("Slat"):
        paint_slat(t, col, rng, name)
    elif name.startswith("Rail_T"):
        paint_toprail(t, col, rng)
    elif name.startswith("Rail_B"):
        paint_bottomrail(t, col, rng)
    else:
        paint_lid(t, col, rng)


def main():
    global IMG
    rng = random.Random(0xC4A7E3)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (140, 122, 100))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 34, len(rects)
    for p in L.PARTS:
        paint_tile(p[0], rects[p[0]], random.Random(rng.randrange(1 << 30)))
    _lifted = lift_luma(IMG, 44.5)
    _g = IMG.convert("L")
    _px = list(_g.get_flattened_data()) if hasattr(_g, "get_flattened_data") else list(_g.getdata())
    _minl = min(_px)
    print("LUMA_FLOOR lifted", _lifted, "PIL min luma", _minl)
    assert _minl >= 44, _minl
    IMG.save(OUT, "PNG", optimize=True)
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "max_y", max(v[3] for v in rects.values()))


if __name__ == "__main__":
    main()
'''

NEW_TAIL = r'''TILE_W = {"Batten": 238, "Slat": 357, "Rail_T": 208, "Rail_B": 208, "Lid": 357, "Floor": 298}
TILE_PX = {}
for _p in PARTS:
    _n = _p[0]
    if _n.startswith("Batten"):
        TILE_PX[_n] = TILE_W["Batten"]
    elif _n.startswith("Slat"):
        TILE_PX[_n] = TILE_W["Slat"]
    elif _n.startswith("Rail_T"):
        TILE_PX[_n] = TILE_W["Rail_T"]
    elif _n.startswith("Rail_B"):
        TILE_PX[_n] = TILE_W["Rail_B"]
    elif _n.startswith("Lid"):
        TILE_PX[_n] = TILE_W["Lid"]
    elif _n.startswith("Floor"):
        TILE_PX[_n] = TILE_W["Floor"]
    else:
        TILE_PX[_n] = 128


def _uv_band(p):
    _kind, _size, _prm = p[6], p[2], p[7]
    if _kind == "prism" and _prm.get("style") == "cyl":
        return 1.0
    _s = sorted(_size, reverse=True)
    return round(_s[1] / _s[0], 5) if _s[0] > 0 else 1.0


UV_BAND = {p[0]: _uv_band(p) for p in PARTS}
TILE_H = {n: max(2, int(round(TILE_PX[n] * UV_BAND[n]))) for n in TILE_PX}


def tile_rects():
    """Rectangular tiles: width TILE_PX, height = round(width * UV_BAND) (the used face band), 2 px pad. Returns name -> (x0,y0,x1,y1) px."""
    order = sorted(PARTS, key=lambda p: (-TILE_H[p[0]], -TILE_PX[p[0]], p[0]))
    rects = {}
    x = 2
    y = 2
    row_h = 0
    for p in order:
        n = p[0]
        w = TILE_PX[n]
        h = TILE_H[n]
        if x + w > ATLAS - 2:
            x = 2
            y += row_h + 2
            row_h = 0
        rects[n] = (x, y, x + w, y + h)
        x += w + 2
        row_h = max(row_h, h)
    if y + row_h > ATLAS - 2:
        raise RuntimeError("atlas overflow: %d" % (y + row_h))
    return rects


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    print("parts", len(PARTS), "tris", tot, "hull", len(HULL_PARTS), "detail", len(DETAIL_PARTS))
    print("hull tris", sum(p[5] for p in PARTS if p[0] in HULL_PARTS))
    r = tile_rects()
    print("tiles", len(r), "max y", max(v[3] for v in r.values()),
          "tile area", sum((v[2] - v[0]) * (v[3] - v[1]) for v in r.values()))
'''

PRECHECK_SRC = r'''"""Pure-Python precheck of prop-wood-crate layout.py: tris, volume, AABB, bounds, contacts."""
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
'''

README_PARA = """`prop-wood-crate` was rebuilt in the ink-and-paint style
(`models/specs/prop-wood-crate.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): a clean
0.80 x 0.80 x 0.80 m slatted wooden shipping crate with four chamfered corner
battens, 4 slats per side, top and bottom rails, three lid boards, three floor
boards and a blank stencil rectangle + bar (paint only, no text). The prop id
is wired in base `web/model_pack.js` (`nightProps.wood_crate:
'prop-wood-crate'`, preloaded by `web/game.js`); no game code places night
props yet. 34 parts, all hull, 0 detail, on one painted mesh
`PropWoodCrate_Paint`: 4 oct corner battens (0.068 x 0.78 x 0.068 m, ends
inside the rails, inner faces at x/z ±0.33, 48 tris each), 16 bevelled slats
(0.66 x 0.14 x 0.036 m at y 0.13 / 0.31 / 0.49 / 0.66; bottom row on the bottom
rails, top row meets the top rails; slat ends meet the battens; gaps 0.04 /
0.04 / 0.03 m; 36 tris each), 4 top rails (0.80 x 0.07 x 0.07 front/back,
0.07 x 0.07 x 0.66 sides, 40 tris each), 4 bottom rails (0.80 x 0.06 x 0.06
front/back at z ±0.37, 0.06 x 0.06 x 0.66 sides between them, 32 tris each),
3 lid boards (0.24 x 0.036 x 0.66; Lid_A / Lid_C 0.66 with z ends meeting the
top rail inner faces at ±0.33; 40 tris each) and 3 floor boards along Z
(0.22 x 0.036 x 0.68 at y 0.06..0.096 resting on the bottom rails, x centres
-0.23 / 0 / 0.23: z ends butt the front/back bottom rails at ±0.34 and outer
x faces meet the side bottom rails at ±0.34; 36 tris each). 1284 paint tris +
1284 ink tris = 2568, 2 draws, 2 materials (`mat_prop-wood-crate`, `ink`),
one 1024 px hand-painted atlas (`models/prop-wood-crate/prop-wood-crate-paint.png`,
34 rectangular face-band tiles repacked with no filler: widths 238 px battens,
357 px slats and lids, 298 px floors, 208 px rails; height = width x face-band
ratio; packed to max y __MAXY__; 3 clean hard value bands, crisp bevel/end
seams and chamfer lines, 2 nails per end, no hatching/wear/blobs/cracks; blank
stencil rectangle + bar on Slat_F2/F3; PIL luma floor 44+, actual min
__LUMA__). Nodes: `PropWoodCrate_Root`, `PropWoodCrate_Paint`,
`PropWoodCrate_ink` (one merged ink mesh, 34 shells, one per hull part at
0.008 m nominal / 0.0121 m max grow, prop class; no detail rows). 1 root empty
(`PropWoodCrate_Root`), no other empties. Bounds x -0.40..0.40, y 0.00..0.80,
z -0.40..0.40 m: 0.80 m cube on the ground. Collision box x -0.40..0.40,
y 0.00..0.80, z -0.40..0.40 m (matching the mesh). The ink material follows
the style/verifier rule (roughness 1.0, metallic 0, specular 0, backface cull,
no `COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the spec; `Col`
3-step vertex colour is on the painted mesh only. Fix pass 1: no same-facing
coplanar faces (bottom slats lifted onto the bottom rails at y 0.06, battens
full-section with ends inside the rails 2 mm behind the outer face, lid end
caps inside the side rails, bottom side rails 0.66 m meeting the batten inner
faces), slats rest on the rails and meet the battens at x/z ±0.33, 3 floor
boards added (was an open bottom frame), UV v2 fit mapping at one mm/px scale
with round nails/knots, atlas luma floor 40. Fix pass 2: luma floor 41. Fix
pass 3 (judge FAIL): all 34 tiles repainted clean (3 hard value bands, crisp
seams, 2 nails per end; no hatch/wear/blobs/cracks; Slat_F2/F3 blank stencil as
one crisp rectangle + bar), unused filler dropped and the atlas repacked into
rectangular face-band tiles (was ~21% of each square tile used), Batten
palette lifted to #8A664A and bottom rails to #6A5848 with 3 readable bands,
PIL luma floor 44+, Lid_A/Lid_C 0.66 and Floor_A/B/C 0.22 x 0.036 x 0.68
(contacts fixed, no overlap/gap). Builder scripts:
`models/prop-wood-crate/build/` (+ `precheck_layout.py`, `apply` history in
`models/fixpass/prop-wood-crate/`). Editable source
`models/prop-wood-crate/prop-wood-crate.blend` (packed atlas); GLB __GLB__
bytes, SHA-256 `__SHA__`."""

SPEC_REPS = [
    ("- **Ink thickness:** 0.008 m",
     "- **Ink thickness:** 0.008 m nominal (max grow 0.0121 m)"),
    ("- 0.80 × 0.80 × 0.80 m slatted crate: four corner battens (full oct section, ends inside the rails), 4 horizontal slats per side at y 0.13 / 0.31 / 0.49 / 0.66 (gaps 0.04 / 0.04 / 0.03 m; bottom row rests on the bottom rails, top row meets the top rails; slat ends meet the batten inner faces at x/z ±0.33), top and bottom rails forming closed frames (rail ends meet the batten inner faces), three lid boards (Lid_A / Lid_C shortened to 0.644 with ends inside the side rails) and three floor boards along Z on the bottom rails at y 0.06..0.096; open slat sides (no solid core box).",
     "- 0.80 × 0.80 × 0.80 m slatted crate: four corner battens (full oct section, ends inside the rails), 4 horizontal slats per side at y 0.13 / 0.31 / 0.49 / 0.66 (gaps 0.04 / 0.04 / 0.03 m; bottom row rests on the bottom rails, top row meets the top rails; slat ends meet the batten inner faces at x/z ±0.33), top and bottom rails forming closed frames (rail ends meet the batten inner faces), three lid boards 0.24 × 0.036 × 0.66 (Lid_A / Lid_C 0.66 with z ends meeting the front/back top rail inner faces at ±0.33) and three floor boards along Z on the bottom rails at y 0.06..0.096, each 0.22 × 0.036 × 0.68 at x -0.23 / 0 / 0.23 (z ends butt the bottom rails at ±0.34, outer x faces meet the side bottom rails at ±0.34); open slat sides (no solid core box)."),
    ("| Batten_FL | corner batten, chamfered | 0.068 × 0.78 × 0.068 | -0.364, 0.4, -0.364 | #6B4630 | 48 | hull |",
     "| Batten_FL | corner batten, chamfered | 0.068 × 0.78 × 0.068 | -0.364, 0.4, -0.364 | #8A664A | 48 | hull |"),
    ("| Batten_FR | corner batten, chamfered | 0.068 × 0.78 × 0.068 | 0.364, 0.4, -0.364 | #6B4630 | 48 | hull |",
     "| Batten_FR | corner batten, chamfered | 0.068 × 0.78 × 0.068 | 0.364, 0.4, -0.364 | #8A664A | 48 | hull |"),
    ("| Batten_BL | corner batten, chamfered | 0.068 × 0.78 × 0.068 | -0.364, 0.4, 0.364 | #6B4630 | 48 | hull |",
     "| Batten_BL | corner batten, chamfered | 0.068 × 0.78 × 0.068 | -0.364, 0.4, 0.364 | #8A664A | 48 | hull |"),
    ("| Batten_BR | corner batten, chamfered | 0.068 × 0.78 × 0.068 | 0.364, 0.4, 0.364 | #6B4630 | 48 | hull |",
     "| Batten_BR | corner batten, chamfered | 0.068 × 0.78 × 0.068 | 0.364, 0.4, 0.364 | #8A664A | 48 | hull |"),
    ("| Rail_BF | bottom rail | 0.8 × 0.06 × 0.06 | 0, 0.03, -0.37 | #43332A | 32 | hull |",
     "| Rail_BF | bottom rail | 0.8 × 0.06 × 0.06 | 0, 0.03, -0.37 | #6A5848 | 32 | hull |"),
    ("| Rail_BB | bottom rail | 0.8 × 0.06 × 0.06 | 0, 0.03, 0.37 | #43332A | 32 | hull |",
     "| Rail_BB | bottom rail | 0.8 × 0.06 × 0.06 | 0, 0.03, 0.37 | #6A5848 | 32 | hull |"),
    ("| Rail_BL | bottom rail | 0.06 × 0.06 × 0.66 | -0.37, 0.03, 0 | #43332A | 32 | hull |",
     "| Rail_BL | bottom rail | 0.06 × 0.06 × 0.66 | -0.37, 0.03, 0 | #6A5848 | 32 | hull |"),
    ("| Rail_BR | bottom rail | 0.06 × 0.06 × 0.66 | 0.37, 0.03, 0 | #43332A | 32 | hull |",
     "| Rail_BR | bottom rail | 0.06 × 0.06 × 0.66 | 0.37, 0.03, 0 | #6A5848 | 32 | hull |"),
    ("| Lid_A | lid board, bevelled | 0.24 × 0.036 × 0.644 | -0.26, 0.75, 0 | #8C7A64 | 40 | hull |",
     "| Lid_A | lid board, bevelled | 0.24 × 0.036 × 0.66 | -0.26, 0.75, 0 | #8C7A64 | 40 | hull |"),
    ("| Lid_C | lid board, bevelled | 0.24 × 0.036 × 0.644 | 0.26, 0.75, 0 | #8C7A64 | 40 | hull |",
     "| Lid_C | lid board, bevelled | 0.24 × 0.036 × 0.66 | 0.26, 0.75, 0 | #8C7A64 | 40 | hull |"),
    ("| Floor_A | floor board | 0.21 × 0.036 × 0.69 | -0.22, 0.078, 0 | #8C7A64 | 36 | hull |",
     "| Floor_A | floor board | 0.22 × 0.036 × 0.68 | -0.23, 0.078, 0 | #8C7A64 | 36 | hull |"),
    ("| Floor_B | floor board | 0.21 × 0.036 × 0.69 | 0, 0.078, 0 | #8C7A64 | 36 | hull |",
     "| Floor_B | floor board | 0.22 × 0.036 × 0.68 | 0, 0.078, 0 | #8C7A64 | 36 | hull |"),
    ("| Floor_C | floor board | 0.21 × 0.036 × 0.69 | 0.22, 0.078, 0 | #8C7A64 | 36 | hull |",
     "| Floor_C | floor board | 0.22 × 0.036 × 0.68 | 0.23, 0.078, 0 | #8C7A64 | 36 | hull |"),
    ("- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m).",
     "- Solidify 0.008 m nominal (0.0121 m max grow), offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (prop = 0.008 m nominal / 0.0121 m max)."),
    ("- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).",
     "- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0` (style/verifier rule). Paint vertex colour `Col` (Byte Color, Face Corner) only on the painted mesh: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75))."),
    ("- Painted material `mat_prop-wood-crate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.",
     "- Painted material `mat_prop-wood-crate`: one 1024 px sRGB atlas repacked into 34 rectangular face-band tiles (no unused filler; dimensions 238/357/298/208 px wide x face-band height), 3 clean hard value bands, crisp seams/bevel/chamfer lines and 2 nails per end, no hatching/wear/blobs/cracks, blank stencil rectangle + bar on Slat_F2/F3, PIL luma floor 44+; roughness 0.95, metallic 0, specular 0.10, no other maps."),
    ("- [ ] Hull manifest: 34 hull, 0 detail parts (see Ink)",
     "- [ ] Hull manifest: 34 hull, 0 detail parts (see Ink)\n- [ ] Atlas: one 1024 px atlas, 34 rectangular tiles (no filler), PIL luma min >= 44, no readable lettering"),
]


def main():
    guard()
    # ---- paint_atlas.py full clean rewrite
    raw_a = read(ATLAS)
    if MARKER not in raw_a:
        write(ATLAS, crlf(NEW_PAINT, raw_a))
    # ---- layout.py
    for old, new in [
        ("Fix pass 1: UV v2 fit/cyl mapping, luma floor 40, contact fixes (no same-facing\ncoplanar faces, slats on battens/rails, floor boards added).\n34 parts, all hull, 0 detail: 1284 paint + 1284 ink tris, 2 draws, prop\nclass ink 0.008 m.",
         "Fix pass 1: UV v2 fit/cyl mapping, luma floor 40, contact fixes (no same-facing\ncoplanar faces, slats on battens/rails, floor boards added).\nFix pass 2: luma floor 41.\nFix pass 3: clean 3-band tiles (no hatch/wear/blobs/cracks), rectangular\nface-band atlas tiles (no filler waste), luma floor 44, lifted batten\n(#8A664A) and bottom rail (#6A5848) palettes, Lid_A/Lid_C 0.66, Floor_A/B/C\n0.22 x 0.036 x 0.68 (contacts fixed, no overlap/gap).\n34 parts, all hull, 0 detail: 1284 paint + 1284 ink tris, 2 draws, prop\nclass ink 0.008 m nominal (0.0121 m max)."),
        ("R_LID_S = [(-0.322, 0.006), (-0.310, 0.0), (0.0, 0.0), (0.310, 0.0), (0.322, 0.006)]",
         "# fixpass3: Lid_A/Lid_C use R_LID (0.66) so z ends meet the top rail inner faces."),
        ("R_FLOOR = [(-0.345, 0.006), (-0.333, 0.0), (0.0, 0.0), (0.333, 0.0), (0.345, 0.006)]",
         "R_FLOOR = [(-0.34, 0.006), (-0.328, 0.0), (0.0, 0.0), (0.328, 0.0), (0.34, 0.006)]"),
    ]:
        replace_once(LAYOUT, old, new)
    replace_exact(LAYOUT, ', "#6B4630", 48, "prism",', ', "#8A664A", 48, "prism",', 4)
    replace_exact(LAYOUT, ', "#43332A", 32, "prism",', ', "#6A5848", 32, "prism",', 4)
    for old, new in [
        ('    ("Lid_A", "Paint", (0.24, 0.036, 0.644), (-0.26, 0.75, 0.0), "#8C7A64", 40, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID_S)),',
         '    ("Lid_A", "Paint", (0.24, 0.036, 0.66), (-0.26, 0.75, 0.0), "#8C7A64", 40, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),'),
        ('    ("Lid_C", "Paint", (0.24, 0.036, 0.644), (0.26, 0.75, 0.0), "#8C7A64", 40, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID_S)),',
         '    ("Lid_C", "Paint", (0.24, 0.036, 0.66), (0.26, 0.75, 0.0), "#8C7A64", 40, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="fan", style="box", rings=R_LID)),'),
        ('    ("Floor_A", "Paint", (0.21, 0.036, 0.69), (-0.22, 0.078, 0.0), "#8C7A64", 36, "prism",',
         '    ("Floor_A", "Paint", (0.22, 0.036, 0.68), (-0.23, 0.078, 0.0), "#8C7A64", 36, "prism",'),
        ('    ("Floor_B", "Paint", (0.21, 0.036, 0.69), (0.0, 0.078, 0.0), "#8C7A64", 36, "prism",',
         '    ("Floor_B", "Paint", (0.22, 0.036, 0.68), (0.0, 0.078, 0.0), "#8C7A64", 36, "prism",'),
        ('    ("Floor_C", "Paint", (0.21, 0.036, 0.69), (0.22, 0.078, 0.0), "#8C7A64", 36, "prism",',
         '    ("Floor_C", "Paint", (0.22, 0.036, 0.68), (0.23, 0.078, 0.0), "#8C7A64", 36, "prism",'),
    ]:
        replace_once(LAYOUT, old, new)
    raw_l = read(LAYOUT)
    t = lf(raw_l)
    if "TILE_W = {" not in t:
        i = t.index("TILE_PX = {}")
        write(LAYOUT, crlf(t[:i] + NEW_TAIL, raw_l))
    # ---- build script: normalize box UV v by UV_BAND for rectangular tiles
    replace_once(BUILD,
                 "    def put(li, u, v):\n        px = x0 + clamp01(u) * tw\n        py = y0 + clamp01(v) * th\n        uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)",
                 "    def put(li, u, v):\n        px = x0 + clamp01(u) * tw\n        # fixpass3: rectangular tiles are the exact face band; normalize v by UV_BAND\n        vv = clamp01(v) if cyl else clamp01(v / L.UV_BAND[name])\n        py = y0 + vv * th\n        uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)")
    replace_once(BUILD,
                 "# never factory reset. 34 parts (34 hull, 0 detail), 1284 paint tris, 1284 ink\n# tris, 2 draws, 2 mats, prop class ink 0.008 m.",
                 "# never factory reset. 34 parts (34 hull, 0 detail), 1284 paint tris, 1284 ink\n# tris, 2 draws, 2 mats, prop class ink 0.008 m nominal (0.0121 m max).\n# fixpass3: clean 3-band tile atlas, rectangular face-band tiles.")
    # ---- precheck script
    if not os.path.exists(PRECHECK):
        write(PRECHECK, crlf(PRECHECK_SRC, "\r\n"))
    # ---- spec
    for old, new in SPEC_REPS:
        replace_once(SPEC, old, new)
    if "<!-- fixpass3-prop-wood-crate -->" not in lf(read(SPEC)):
        raw_s = read(SPEC)
        note = ("\n## fix pass 3 (judge FAIL)\n\n"
                "- All 34 tiles repainted clean: 3 hard value bands, crisp bevel/end seams and chamfer lines, 2 nails per end; no hatching, wear, blobs or cracks. Slat_F2/F3 blank stencil is one crisp rectangle + bar (no blobs/hatch/lettering).\n"
                "- Unused hatched filler dropped; atlas repacked into 34 rectangular face-band tiles (widths 238/357/298/208 px, height = width × face-band ratio, 2 px pad; no per-tile filler waste).\n"
                "- Batten palette lifted to #8A664A and bottom rails to #6A5848 with 3 readable bands; PIL luma floor 44+.\n"
                "- Lid_A/Lid_C length 0.66 (z ends meet top rail inner faces at ±0.33); Floor_A/B/C 0.22 × 0.036 × 0.68 at x -0.23 / 0 / 0.23 (z ends butt bottom rails at ±0.34, outer x meets side bottom rails at ±0.34; no 5 mm overlap, no 15 mm gap).\n"
                "- Counts unchanged: 34 parts, 1284 paint + 1284 ink = 2568 tris, 2 draws, 2 materials.\n\n"
                "<!-- fixpass3-prop-wood-crate -->\n")
        write(SPEC, crlf(lf(raw_s).rstrip("\n") + "\n" + note, raw_s))
    # ---- README crate section (lines 229-270)
    raw_r = read(README)
    t = lf(raw_r)
    if "Fix pass 3 (judge FAIL)" not in t:
        start = t.index("`prop-wood-crate` was rebuilt in the ink-and-paint style")
        end = t.index("\n\n## Buildings", start)
        import hashlib
        gp = os.path.join("models", "prop-wood-crate", "prop-wood-crate.glb")
        gb = open(gp, "rb").read()
        sha = hashlib.sha256(gb).hexdigest()
        import subprocess
        out = subprocess.check_output([sys.executable, os.path.join("models", "prop-wood-crate", "build", "layout.py")], text=True)
        maxy = re.search(r"max y (\d+)", out).group(1)
        from PIL import Image
        pp = os.path.join("models", "prop-wood-crate", "prop-wood-crate-paint.png")
        im = Image.open(pp).convert("L")
        luma = min(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else min(im.getdata())
        para = (README_PARA.replace("__MAXY__", maxy).replace("__LUMA__", str(luma))
                .replace("__GLB__", "{:,}".format(len(gb))).replace("__SHA__", sha))
        write(README, crlf(t[:start] + para + t[end:], raw_r))
    print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")


if __name__ == "__main__":
    main()
