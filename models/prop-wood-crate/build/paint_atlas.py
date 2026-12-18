# fixpass3-prop-wood-crate-clean-atlas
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
