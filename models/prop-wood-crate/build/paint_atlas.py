"""# fixpass2-prop-wood-crate-luma-floor-41
Hand-painted 1024 px atlas for prop-wood-crate (system Python + PIL).

34 tiles, one per part: 4 battens + 16 slats + 3 floor boards at 128 px, 4 top
rails + 4 bottom rails at 96 px, 3 lids at 160 px. Every tile gets 3 hard value bands, wood
grain, hatching and edge wear. Palette from the spec: weathered wood #8C7A64
slats and lids, #6B4630 battens and top rails, #43332A bottom rails; the
faded stencil rectangle on the front slats is a blank box, no text.
UV v2 fit band: painter art lives in the top band v 0..UV_BAND (u along the
board length, v across it, one mm/px scale); filler below the band is end
grain; nails and knots are drawn round in pixels; luma floor 40.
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
                   "prop-wood-crate-paint.png")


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
        self.d.ellipse([x - ru * self.w, y - rv * self.w, x + ru * self.w, y + rv * self.w], fill=c)

    def ring(self, cu, cv, r, w_px, c):
        x, y = self.P(cu, cv)
        rx, ry = r * self.w, r * self.w
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=c, width=max(1, int(round(w_px * self.k))))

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




def lift_luma(img, floor=41):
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

def bands_v(t, col, rng, light, dark):
    """3 hard value bands stacked along v: light top, base mid, dark bottom."""
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)


def bands_u(t, col, rng, light, dark):
    """3 hard value bands side by side along u: light left, base mid, dark right."""
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (0.30, 0), (0.34, 1), (0, 1)], light)
    t.poly([(0.66, 0), (1, 0), (1, 1), (0.62, 1)], dark)


def grain_h(t, col, light, dark, rng, n=10):
    for _ in range(n):
        v = rng.uniform(0.08, 0.92)
        u0 = rng.uniform(0.0, 0.50)
        ln = rng.uniform(0.22, 0.55)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(u0, v), (u0 + ln * 0.5, v + rng.uniform(-0.03, 0.03)),
                (u0 + ln, v + rng.uniform(-0.02, 0.02))], c, rng.uniform(1.0, 2.0))


def grain_v(t, col, light, dark, rng, n=10):
    for _ in range(n):
        u = rng.uniform(0.08, 0.92)
        v0 = rng.uniform(0.0, 0.50)
        ln = rng.uniform(0.22, 0.55)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(u, v0), (u + rng.uniform(-0.03, 0.03), v0 + ln * 0.5),
                (u + rng.uniform(-0.02, 0.02), v0 + ln)], c, rng.uniform(1.0, 2.0))


def knot(t, cu, cv, r, dark, deep, light):
    t.ell(cu, cv, r, r * 1.15, dark)
    t.ell(cu, cv, r * 0.55, r * 0.65, deep)
    t.line([(cu - r * 1.3, cv - r * 0.2), (cu - r * 0.7, cv), (cu - r * 1.2, cv + r * 0.4)], light, 1.2)


def nail(t, cu, cv, deep, light):
    t.ell(cu, cv, 0.040, 0.040, deep)
    t.ell(cu - 0.008, cv - 0.010, 0.018, 0.018, light)


def paint_batten(t, col, rng):
    """Corner batten: tall post, vertical grain, chamfered edges, nail rows."""
    light = mix(col, (226, 198, 160), 0.36)
    dark = mix(col, (34, 22, 14), 0.48)
    deep = mix(col, (24, 16, 10), 0.68)
    cream = mix(col, (214, 190, 154), 0.55)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    # chamfered side edges: dark line + light inner lip
    for uu, side in ((0.07, 1), (0.93, -1)):
        t.line([(uu, 0.0), (uu, 1.0)], deep, 2.2)
        t.line([(uu + 0.035 * side, 0.0), (uu + 0.035 * side, 1.0)], mix(col, light, 0.42), 1.2)
    t.hatch(0.12, 0.05, 0.88, 0.28, mix(light, (255, 250, 235), 0.22), 5, 0.12, -0.6, 1.3)
    t.hatch(0.12, 0.68, 0.88, 0.95, sh(dark, 0.72), 8, 0.12, -0.7, 1.3)
    t.hatch(0.14, 0.38, 0.86, 0.60, sh(col, 0.82), 3, 0.10, 0.8, 1.0)
    # knots and nail heads where rails meet the batten
    knot(t, rng.uniform(0.25, 0.75), rng.uniform(0.18, 0.50), 0.055, dark, deep, light)
    for vv in (0.08, 0.30, 0.50, 0.70, 0.92):
        nail(t, 0.50, vv, deep, cream)
    t.blobs(dark, 5, 0.15, 0.86, 0.85, 0.97, 0.045)      # damp foot dirt
    t.wear(mix(col, light, 0.48), 4, 1.8)
    t.rect(0.0, 0.97, 1.0, 1.0, deep)


def paint_slat(t, col, rng, name):
    """Bevelled slat: horizontal grain, gap shadows top/bottom, nails, blank stencil."""
    light = mix(col, (232, 208, 172), 0.36)
    dark = mix(col, (52, 38, 26), 0.44)
    deep = mix(col, (34, 24, 16), 0.64)
    cream = mix(col, (222, 208, 180), 0.55)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 12)
    # gap shadow lines along the long edges (0.04 m gaps between slats)
    t.rect(0.0, 0.0, 1.0, 0.055, deep)
    t.rect(0.0, 0.945, 1.0, 1.0, deep)
    t.line([(0.0, 0.055), (1.0, 0.055)], mix(col, light, 0.30), 1.2)
    t.hatch(0.06, 0.10, 0.94, 0.28, mix(light, (255, 250, 235), 0.22), 4, 0.12, -0.6, 1.3)
    t.hatch(0.06, 0.66, 0.94, 0.92, sh(dark, 0.72), 7, 0.13, -0.7, 1.3)
    t.hatch(0.08, 0.38, 0.92, 0.58, sh(col, 0.82), 3, 0.10, 0.8, 1.0)
    # nails at both ends into the battens
    nail(t, 0.075, 0.50, deep, cream)
    nail(t, 0.925, 0.50, deep, cream)
    # end wear: dark chamfer shadow at the ends
    t.rect(0.0, 0.06, 0.022, 0.94, deep)
    t.rect(0.978, 0.06, 1.0, 0.94, deep)
    t.line([(0.03, 0.08), (0.03, 0.92)], mix(col, light, 0.38), 1.2)
    t.line([(0.97, 0.08), (0.97, 0.92)], mix(col, light, 0.38), 1.2)
    # knots on some boards
    if rng.random() < 0.6:
        knot(t, rng.uniform(0.22, 0.78), rng.uniform(0.30, 0.72), 0.07, dark, deep, light)
    # faded blank stencil rectangle on the two middle front slats (paint only, no text)
    if name == "Slat_F3":
        st = mix(col, cream, 0.58)
        u0, v0, u1, v1 = 0.30, 0.20, 0.70, 0.62
        t.frame(u0, v0, u1, v1, st, 2.0)
        t.rect(u0 + 0.05, v0 + 0.055, u1 - 0.05, v0 + 0.105, st)
        # wear breaks through the stencil
        t.blobs(mix(col, dark, 0.35), 5, u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, 0.035)
        t.hatch(u0 + 0.03, v0 + 0.03, u1 - 0.03, v1 - 0.03, mix(col, light, 0.35), 4, 0.09, -0.5, 1.3)
    elif name == "Slat_F2":
        st = mix(col, cream, 0.50)
        u0, v0, u1, v1 = 0.34, 0.38, 0.66, 0.66
        t.frame(u0, v0, u1, v1, st, 1.8)
        t.rect(u0 + 0.07, v0 + 0.035, u1 - 0.07, v0 + 0.075, st)
        t.blobs(mix(col, dark, 0.35), 4, u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, 0.030)
        t.hatch(u0 + 0.03, v0 + 0.03, u1 - 0.03, v1 - 0.03, mix(col, light, 0.35), 3, 0.09, -0.5, 1.3)
    t.wear(mix(col, light, 0.50), 4, 1.8)


def paint_toprail(t, col, rng):
    """Top rail: dark wood beam, horizontal grain, end chamfer, nail pairs."""
    light = mix(col, (232, 204, 166), 0.36)
    dark = mix(col, (34, 22, 14), 0.48)
    deep = mix(col, (24, 16, 10), 0.68)
    cream = mix(col, (214, 190, 154), 0.55)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 9)
    # top lip highlight + bottom shadow
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, light, 0.45))
    t.rect(0.0, 0.92, 1.0, 1.0, deep)
    # chamfered ends
    for uu, side in ((0.045, 1), (0.955, -1)):
        t.line([(uu, 0.0), (uu, 1.0)], deep, 2.0)
        t.line([(uu + 0.035 * side, 0.0), (uu + 0.035 * side, 1.0)], mix(col, light, 0.40), 1.2)
    t.hatch(0.08, 0.10, 0.92, 0.28, mix(light, (255, 250, 235), 0.22), 4, 0.12, -0.6, 1.3)
    t.hatch(0.08, 0.64, 0.92, 0.90, sh(dark, 0.72), 6, 0.12, -0.7, 1.3)
    nail(t, 0.12, 0.50, deep, cream)
    nail(t, 0.88, 0.50, deep, cream)
    knot(t, rng.uniform(0.25, 0.75), rng.uniform(0.30, 0.70), 0.075, dark, deep, light)
    t.wear(mix(col, light, 0.48), 3, 1.7)


def paint_bottomrail(t, col, rng):
    """Bottom rail: near-black wood skid, dusty mud band, grain, nails."""
    light = mix(col, (150, 120, 92), 0.40)
    dark = mix(col, (18, 12, 8), 0.50)
    deep = mix(col, (14, 10, 6), 0.70)
    dust = (118, 96, 72)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 8)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.40))
    for uu, side in ((0.045, 1), (0.955, -1)):
        t.line([(uu, 0.0), (uu, 1.0)], deep, 2.0)
    t.hatch(0.08, 0.08, 0.92, 0.28, mix(light, (235, 214, 184), 0.25), 4, 0.12, -0.6, 1.3)
    t.hatch(0.08, 0.62, 0.92, 0.92, sh(dark, 0.72), 6, 0.12, -0.7, 1.3)
    t.blobs(dust, 7, 0.10, 0.74, 0.90, 0.97, 0.045)
    t.blobs(dust, 3, 0.18, 0.36, 0.82, 0.58, 0.030)
    nail(t, 0.11, 0.46, deep, mix(dust, light, 0.5))
    nail(t, 0.89, 0.46, deep, mix(dust, light, 0.5))
    t.wear(mix(col, dust, 0.40), 3, 1.7)


def paint_lid(t, col, rng):
    """Lid board: top-view plank, grain along v (board length), bands across u."""
    light = mix(col, (232, 208, 172), 0.36)
    dark = mix(col, (52, 38, 26), 0.44)
    deep = mix(col, (34, 24, 16), 0.64)
    cream = mix(col, (222, 208, 180), 0.55)
    bands_u(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    # end seams + nails at four corners
    t.rect(0.0, 0.0, 1.0, 0.05, deep)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], mix(col, light, 0.32), 1.2)
    t.line([(0.0, 0.95), (1.0, 0.95)], mix(col, dark, 0.40), 1.2)
    for uu in (0.035, 0.965):
        t.rect(uu - 0.018, 0.05, uu + 0.018, 0.95, deep)
    t.hatch(0.06, 0.08, 0.28, 0.92, mix(light, (255, 250, 235), 0.22), 5, 0.12, -0.6, 1.3)
    t.hatch(0.70, 0.08, 0.94, 0.92, sh(dark, 0.72), 7, 0.12, -0.7, 1.3)
    t.hatch(0.38, 0.10, 0.60, 0.90, sh(col, 0.82), 3, 0.10, 0.8, 1.0)
    nail(t, 0.24, 0.10, deep, cream)
    nail(t, 0.76, 0.10, deep, cream)
    nail(t, 0.24, 0.90, deep, cream)
    nail(t, 0.76, 0.90, deep, cream)
    if rng.random() < 0.7:
        knot(t, rng.uniform(0.30, 0.72), rng.uniform(0.28, 0.72), 0.055, dark, deep, light)
    t.wear(mix(col, light, 0.50), 4, 1.8)


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    t.vb = L.UV_BAND[name]
    if name.startswith("Batten"):
        paint_batten(t, col, rng)
    elif name.startswith("Slat"):
        paint_slat(t, col, rng, name)
    elif name.startswith("Rail_T"):
        paint_toprail(t, col, rng)
    elif name.startswith("Rail_B"):
        paint_bottomrail(t, col, rng)
    elif name.startswith("Lid"):
        paint_lid(t, col, rng)
    elif name.startswith("Floor"):
        paint_lid(t, col, rng)
    else:
        bands_v(t, col, rng, mix(col, (232, 208, 172), 0.36), mix(col, (34, 22, 14), 0.48))


def main():
    global IMG
    rng = random.Random(0xC4A7E)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (140, 122, 100))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 34, len(rects)
    for p in L.PARTS:
        paint_tile(p[0], rects[p[0]], random.Random(rng.randrange(1 << 30)))
    for _p in L.PARTS:
        _fb = L.UV_BAND[_p[0]]
        if _fb < 0.999:
            _filler(IMG, rects[_p[0]], _fb, H(_p[4]), _p[0])
    _lifted = lift_luma(IMG, 41)
    _px = IMG.load()
    _minl = min(0.299 * _px[_x, _y][0] + 0.587 * _px[_x, _y][1] + 0.114 * _px[_x, _y][2]
                for _x in range(L.ATLAS) for _y in range(L.ATLAS))
    print("LUMA_FLOOR lifted", _lifted, "min luma", round(_minl, 2))
    assert _minl >= 36.0, _minl

    IMG.save(OUT, "PNG")
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles")


if __name__ == "__main__":
    main()
