"""Hand-painted 1024 px atlas for prop-sandbag-stack (system Python + PIL).

14 tiles: 12 bags at 224 px + 2 tie knots at 128 px. Every tile gets 3 hard
value bands, hatching and edge wear. Palette from the spec: canvas cream/tan
#B59E78 and #A58E68 bags, weathered wood #8C7A64 tie knots; dirt is a darker
brown paint tone. UV v2 fit band: bag tiles are painted in the top band v 0..UV_BAND (the
L x B face at one mm/px scale; seams, stitched hem, fold crease, burlap weave,
patch, dirt, hatching) and the filler below is end grain. Luma floor 40.
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "prop-sandbag-stack-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def sh(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


def jit(c, rng, a=8):
    d = rng.randint(-a, a)
    return tuple(max(0, min(255, v + d + rng.randint(-3, 3))) for v in c)


class T:
    def __init__(self, dr, rect, rng):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = float(self.x1 - self.x0)
        self.h = float(self.y1 - self.y0)
        self.vb = 1.0
        self.rng = rng
        self.k = self.w / 100.0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h * self.vb)

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=1.4):
        px = []
        for u, v in pts:
            x = min(max(self.x0 + u * self.w, self.x0), self.x1 - 1)
            y = min(max(self.y0 + v * self.h * self.vb, self.y0), self.y1 - 1)
            px.append((x, y))
        self.d.line(px, fill=c, width=max(1, int(round(w * self.k))))

    def rect(self, u0, v0, u1, v1, c):
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def frame(self, u0, v0, u1, v1, c, w=1.6):
        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], c, w)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.h * self.vb, x + ru * self.w, y + rv * self.h * self.vb], fill=c)

    def hatch(self, u0, v0, u1, v1, c, n, length=0.14, ang=-0.7, w=1.3, jitter=0.25):
        rng = self.rng
        for _ in range(n):
            u = rng.uniform(u0, u1)
            v = rng.uniform(v0, v1)
            ln = length * rng.uniform(0.6, 1.3)
            a = ang + rng.uniform(-jitter, jitter)
            du, dv = math.cos(a) * ln, math.sin(a) * ln
            self.line([(u, v), (u + du, v + dv)], c, w)

    def blobs(self, c, n, u0=0.05, v0=0.05, u1=0.95, v1=0.95, r=0.05):
        rng = self.rng
        for _ in range(n):
            self.ell(rng.uniform(u0, u1), rng.uniform(v0, v1), rng.uniform(r * 0.5, r * 1.4),
                     rng.uniform(r * 0.5, r * 1.4), c)

    def wear(self, c, n=4, w=1.8):
        rng = self.rng
        for _ in range(n):
            e = rng.choice(["l", "r", "t", "b", "m"])
            if e == "l":
                u, v = 0.03, rng.uniform(0.08, 0.9)
                du, dv = rng.uniform(0.05, 0.16), rng.uniform(-0.04, 0.04)
            elif e == "r":
                u, v = 0.97, rng.uniform(0.08, 0.9)
                du, dv = -rng.uniform(0.05, 0.16), rng.uniform(-0.04, 0.04)
            elif e == "t":
                u, v = rng.uniform(0.08, 0.9), 0.03
                du, dv = rng.uniform(-0.04, 0.04), rng.uniform(0.05, 0.16)
            elif e == "b":
                u, v = rng.uniform(0.08, 0.9), 0.97
                du, dv = rng.uniform(-0.04, 0.04), -rng.uniform(0.05, 0.16)
            else:
                u, v = rng.uniform(0.12, 0.85), rng.uniform(0.15, 0.85)
                du, dv = rng.uniform(0.06, 0.18) * rng.choice([-1, 1]), rng.uniform(-0.05, 0.05)
            self.line([(u, v), (u + du, v + dv)], c, w)




def lift_luma(img, floor=40):
    """Hard gate: every atlas pixel has luma (Rec.601) >= floor. Lifts dark
    pixels by an equal RGB offset so hue is kept and luma rises by that offset."""
    px = img.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            r, g, b = p[0], p[1], p[2]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < floor:
                k = int(math.ceil(floor - lum))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def _filler(img, rect, fb, col, seed):
    """End-grain filler below the face band (v > fb): plain mid tone, grain
    dashes, a dark bottom band and hatching on it (3 value steps on the tile)."""
    rng = random.Random(0xF111 + sum(ord(c) for c in seed))
    dr = ImageDraw.Draw(img)
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    yb = y0 + int(round(fb * h))
    if yb >= y1 - 2:
        return
    base = mix(col, (46, 38, 30), 0.16)
    dr.rectangle([x0, yb, x1 - 1, y1 - 1], fill=jit(base, rng, 4))
    dr.line([(x0, yb), (x1 - 1, yb)], fill=mix(base, (20, 16, 12), 0.35), width=max(1, int(w / 96)))
    for _ in range(max(4, int(h / 24))):
        gy = rng.randint(yb + 2, max(yb + 2, y1 - 3))
        gx = rng.randint(x0, max(x0, x1 - w // 3))
        dr.line([(gx, gy), (min(x1 - 1, gx + rng.randint(w // 8, w // 3)), gy + rng.randint(-1, 1))],
                fill=mix(base, col, 0.45), width=1)
    by = y1 - max(4, int((y1 - yb) * 0.38))
    dr.rectangle([x0, by, x1 - 1, y1 - 1], fill=mix(base, (30, 24, 18), 0.30))
    for _ in range(max(4, int(w / 12))):
        hx = rng.randint(x0, x1 - 2)
        hy = rng.randint(by, y1 - 1)
        dr.line([(hx, hy), (min(x1 - 1, hx + max(4, w // 14)), max(by, hy - max(2, h // 20)))],
                fill=mix(base, (22, 18, 14), 0.45), width=1)
    dr.rectangle([x0, by, x0 + max(2, w // 6), y1 - 1], fill=mix(base, col, 0.30))

def paint_bag(t, col, rng):
    light = mix(col, (255, 246, 226), 0.36)
    dark = mix(col, (60, 44, 30), 0.42)
    deep = mix(col, (44, 32, 22), 0.62)
    dirt = (92, 74, 52)
    dirt_d = (66, 52, 38)
    twine = mix(col, (90, 72, 50), 0.55)
    t.fill(jit(col, rng, 4))
    # 3 hard value bands: light top, base mid, dark bottom
    t.poly([(0, 0), (1, 0), (1, 0.30), (0, 0.36)], light)
    t.poly([(0, 0.66), (1, 0.60), (1, 1), (0, 1)], dark)
    # burlap weave: short dashes across the face
    for _ in range(26):
        u = rng.uniform(0.06, 0.86)
        v = rng.uniform(0.10, 0.90)
        c = mix(col, light if v < 0.40 else dark, rng.uniform(0.25, 0.5))
        t.line([(u, v), (u + rng.uniform(0.04, 0.10), v + rng.uniform(-0.01, 0.01))], c, 1.4)
    # hatching: light top, dark bottom, mid cross
    t.hatch(0.05, 0.05, 0.95, 0.30, mix(light, (255, 255, 255), 0.22), 5, 0.12, -0.6, 1.3)
    t.hatch(0.05, 0.68, 0.95, 0.95, sh(dark, 0.72), 9, 0.13, -0.7, 1.3)
    t.hatch(0.06, 0.38, 0.94, 0.60, sh(col, 0.80), 4, 0.10, 0.75, 1.0)
    # end seams: dark pinched edges with stitching
    for uu, side in ((0.065, 1), (0.935, -1)):
        t.line([(uu, 0.02), (uu - 0.012 * side, 0.5), (uu, 0.98)], deep, 2.2)
        t.line([(uu + 0.018 * side, 0.03), (uu + 0.012 * side, 0.5), (uu + 0.018 * side, 0.97)],
               mix(col, light, 0.35), 1.4)
        for k in range(1, 9):
            vv = k / 9.0
            t.line([(uu - 0.014, vv), (uu + 0.014, vv + 0.012)], twine, 1.4)
    # top stitched hem with a gentle sag toward the middle
    t.line([(0.06, 0.075), (0.5, 0.095), (0.94, 0.075)], deep, 2.0)
    t.line([(0.06, 0.105), (0.5, 0.125), (0.94, 0.105)], mix(col, light, 0.40), 1.2)
    for k in range(14):
        uu = 0.09 + k * 0.062
        sv = 0.02 * math.sin(math.pi * (uu - 0.06) / 0.88)
        t.line([(uu, 0.070 + sv), (uu + 0.012, 0.112 + sv)], twine, 1.3)
    # soft fold crease near the middle with a light lip
    mu = rng.uniform(0.42, 0.60)
    t.line([(mu, 0.13), (mu + 0.04, 0.34), (mu + 0.01, 0.60), (mu + 0.05, 0.86)], deep, 1.8)
    t.line([(mu + 0.022, 0.14), (mu + 0.062, 0.34), (mu + 0.032, 0.60), (mu + 0.072, 0.85)],
           mix(col, light, 0.42), 1.4)
    # diagonal wrinkles
    for _ in range(3):
        su = rng.uniform(0.14, 0.80)
        sv = rng.uniform(0.16, 0.62)
        t.line([(su, sv), (su + rng.uniform(0.08, 0.2), sv + rng.uniform(-0.10, 0.10))],
               mix(col, dark, 0.45), 1.6)
    # canvas patch on about half of the bags, stitched on
    if rng.random() < 0.55:
        pu = rng.uniform(0.18, 0.60)
        pv = rng.uniform(0.22, 0.58)
        pw = rng.uniform(0.12, 0.20)
        ph = rng.uniform(0.12, 0.18)
        pc = mix(col, (214, 196, 164) if col[0] < 175 else (168, 146, 116), 0.45)
        t.rect(pu, pv, pu + pw, pv + ph, pc)
        t.frame(pu, pv, pu + pw, pv + ph, twine, 1.6)
        for k in range(5):
            su = pu + 0.015 + k * (pw - 0.03) / 4
            t.line([(su, pv - 0.012), (su, pv + 0.012)], deep, 1.4)
            t.line([(su, pv + ph - 0.012), (su, pv + ph + 0.012)], deep, 1.4)
        t.hatch(pu + 0.02, pv + 0.02, pu + pw - 0.02, pv + ph - 0.02,
                mix(pc, light, 0.35), 3, 0.08, -0.6, 1.1)
    # dirt / mud at the bottom edge and a few splashes
    t.blobs(dirt, 6, 0.10, 0.82, 0.90, 0.97, 0.045)
    t.blobs(dirt_d, 4, 0.12, 0.88, 0.88, 0.98, 0.032)
    t.blobs(mix(dirt, col, 0.45), 3, 0.15, 0.55, 0.85, 0.75, 0.03)
    t.wear(mix(col, light, 0.48), 4, 1.8)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)


def paint_tie(t, col, rng):
    light = mix(col, (255, 246, 226), 0.36)
    dark = mix(col, (48, 36, 26), 0.45)
    deep = mix(col, (36, 26, 18), 0.64)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.30), (0, 0.36)], light)
    t.poly([(0, 0.68), (1, 0.64), (1, 1), (0, 1)], dark)
    # twisted twine wraps: diagonal dark bands with light lips
    for k in range(4):
        uu = 0.10 + k * 0.24
        t.line([(uu, 0.04), (uu + 0.10, 0.96)], deep, 2.6)
        t.line([(uu + 0.03, 0.04), (uu + 0.13, 0.96)], mix(col, light, 0.42), 1.6)
    t.hatch(0.05, 0.05, 0.95, 0.30, mix(light, (255, 240, 216), 0.25), 4, 0.12, -0.6, 1.3)
    t.hatch(0.05, 0.68, 0.95, 0.95, sh(dark, 0.72), 6, 0.12, -0.7, 1.3)
    t.blobs(mix(col, dark, 0.5), 3, 0.15, 0.2, 0.85, 0.8, 0.05)
    t.wear(light, 3, 1.5)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)


def main():
    global IMG
    rng = random.Random(0x5A4DB4)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (181, 158, 120))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 14, len(rects)
    for p in L.PARTS:
        nm = p[0]
        col = H(p[4])
        dr = ImageDraw.Draw(IMG)
        t = T(dr, rects[nm], random.Random(rng.randrange(1 << 30)))
        t.vb = L.UV_BAND[nm]
        if nm.startswith("Bag_Tie"):
            paint_tie(t, col, t.rng)
        else:
            paint_bag(t, col, t.rng)
    for _p in L.PARTS:
        _fb = L.UV_BAND[_p[0]]
        if _fb < 0.999:
            _filler(IMG, rects[_p[0]], _fb, H(_p[4]), _p[0])
    _lifted = lift_luma(IMG, 40)
    _px = IMG.load()
    _minl = min(0.299 * _px[_x, _y][0] + 0.587 * _px[_x, _y][1] + 0.114 * _px[_x, _y][2]
                for _x in range(L.ATLAS) for _y in range(L.ATLAS))
    print("LUMA_FLOOR lifted", _lifted, "min luma", round(_minl, 2))
    assert _minl >= 36.0, _minl

    IMG.save(OUT, "PNG")
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles")


if __name__ == "__main__":
    main()
