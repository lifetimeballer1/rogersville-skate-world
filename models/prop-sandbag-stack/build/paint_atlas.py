"""Hand-painted 1024 px atlas for prop-sandbag-stack (system Python + PIL).

Fix pass 3: clean atlas, no random weave dashes, hatching, blobs, zig-zag
creases or random marks. 14 rectangular face-band tiles (12 bags width 224 px,
2 tie knots width 128 px; height = width * UV_BAND, 2 px pad, no filler).
Every tile has 3 hard value bands plus crisp details:
- bags: crisp top hem with stitch ticks, crisp end seams with stitch ticks,
  one crisp fold line, and at most one clean blank patch box (on alternate bags).
- tie knots: 4 crisp diagonal twine wraps.
Palette is a small set per tile: base col, light, dark, deep, twine and patch
(colours from the layout hexes #B59E78 / #A58E68 bags, #8C7A64 ties). Luma
floor 44.5, PIL convert("L") min >= 44 on every atlas pixel.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "prop-sandbag-stack-paint.png")

CREAM = (255, 246, 226)


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class T:
    def __init__(self, dr, rect):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = float(self.x1 - self.x0)
        self.h = float(self.y1 - self.y0)
        self.k = self.w / 100.0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def line(self, pts, c, w=1.4):
        px = []
        for u, v in pts:
            x = min(max(self.x0 + u * self.w, self.x0), self.x1 - 1)
            y = min(max(self.y0 + v * self.h, self.y0), self.y1 - 1)
            px.append((x, y))
        self.d.line(px, fill=c, width=max(1, int(round(w * self.k))))

    def rect(self, u0, v0, u1, v1, c):
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def frame(self, u0, v0, u1, v1, c, w=1.6):
        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], c, w)


def lift_luma(img, floor=44.5):
    """Hard gate: every atlas pixel has luma >= floor. Lifts dark pixels by an
    equal RGB offset so hue is kept and luma rises by that offset."""
    px = img.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < floor:
                k = int(math.ceil(floor - lum))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def paint_bag(t, col, patch_on):
    light = mix(col, CREAM, 0.34)
    dark = mix(col, (86, 66, 46), 0.34)
    deep = mix(col, (52, 40, 30), 0.58)
    twine = mix(col, (96, 76, 54), 0.55)
    patchcol = mix(col, (242, 230, 204), 0.58)

    # 3 hard clean value bands
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)

    # crisp end seams with stitch ticks (left/right)
    for uu, side in ((0.065, 1), (0.935, -1)):
        t.line([(uu, 0.02), (uu, 0.98)], deep, 2.4)
        t.line([(uu + 0.020 * side, 0.02), (uu + 0.020 * side, 0.98)], light, 1.4)
        for k in range(8):
            vv = 0.08 + k * 0.12
            t.line([(uu - 0.016, vv), (uu + 0.016, vv + 0.018)], twine, 1.5)

    # crisp top hem with stitch ticks
    t.line([(0.06, 0.075), (0.94, 0.075)], deep, 2.2)
    t.line([(0.06, 0.105), (0.94, 0.105)], light, 1.4)
    for k in range(14):
        uu = 0.085 + k * 0.063
        t.line([(uu, 0.070), (uu + 0.012, 0.112)], twine, 1.5)

    # one crisp fold line down the face
    t.line([(0.50, 0.14), (0.50, 0.94)], deep, 1.8)
    t.line([(0.525, 0.14), (0.525, 0.94)], light, 1.3)

    # at most one clean blank patch box, with crisp stitched border
    if patch_on:
        pu, pv, pw, ph = 0.64, 0.34, 0.22, 0.22
        t.rect(pu, pv, pu + pw, pv + ph, patchcol)
        t.frame(pu, pv, pu + pw, pv + ph, twine, 1.8)
        for k in range(4):
            su = pu + 0.03 + k * (pw - 0.06) / 3.0
            t.line([(su, pv - 0.015), (su, pv + 0.012)], deep, 1.5)
            t.line([(su, pv + ph - 0.012), (su, pv + ph + 0.015)], deep, 1.5)


def paint_tie(t, col):
    light = mix(col, CREAM, 0.36)
    dark = mix(col, (58, 44, 32), 0.42)
    deep = mix(col, (40, 30, 22), 0.62)

    # 3 hard clean bands
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)

    # 4 crisp twine wraps
    for k in range(4):
        uu = 0.10 + k * 0.24
        t.line([(uu, 0.04), (uu + 0.10, 0.96)], deep, 2.8)
        t.line([(uu + 0.032, 0.04), (uu + 0.132, 0.96)], light, 1.6)


def main():
    global IMG
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (190, 168, 130))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 14, len(rects)
    for i, p in enumerate(L.PARTS):
        nm = p[0]
        col = H(p[4])
        dr = ImageDraw.Draw(IMG)
        t = T(dr, rects[nm])
        if nm.startswith("Bag_Tie"):
            paint_tie(t, col)
        else:
            paint_bag(t, col, patch_on=(i % 2 == 0))
    lifted = lift_luma(IMG, 44.5)
    pil_min = IMG.convert("L").getextrema()[0]
    px = IMG.load()
    minl = min(0.299 * px[x, y][0] + 0.587 * px[x, y][1] + 0.114 * px[x, y][2]
               for x in range(L.ATLAS) for y in range(L.ATLAS))
    print("LUMA_FLOOR lifted", lifted, "PIL min", pil_min, "Rec601 min", round(minl, 2))
    assert pil_min >= 44, pil_min
    assert minl >= 44.0, minl
    IMG.save(OUT, "PNG")
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "max_y",
          max(v[3] for v in rects.values()), "tile_area",
          sum((v[2] - v[0]) * (v[3] - v[1]) for v in rects.values()))


if __name__ == "__main__":
    main()
