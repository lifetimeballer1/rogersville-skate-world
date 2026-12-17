"""# fixpass2-prop-planter-box-luma-floor-41
Hand-painted 1024 px atlas for prop-planter-box (system Python + PIL).

19 tiles: soil 256 px; boards and Shrub_1 192 px; Shrub_2 and Shrub_3 160 px;
stone corners, lids and Shrub_4 128 px; Shrub_Top 96 px; dry stems 64 px.
Every tile gets 3 hard value bands, hatching and edge wear. Palette from the
spec: planter boards #8C7A64 (front/back) and #6B4630 (sides, rim boards),
stone corners #56606A, dry soil #5C4A3A, shrub greens #5A7830 / #6E7048 /
#4F5F4A, dry stems #8C7A64. Moss #6E7048, mud #6C5C42, rust-free timber.
Moss, cracks, leaves, twigs, soil clods, nails and board joints are paint
only; no readable text. Box UVs: wood boards map u along the length and v =
height (top to bottom); axis-y parts (corners, shrubs, stems) map u across
the face and v = height top to bottom.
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
                   "prop-planter-box-paint.png")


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

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.w, x + ru * self.w, y + rv * self.w], fill=c)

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


def grain_h(t, col, light, dark, rng, n=12):
    for _ in range(n):
        v = rng.uniform(0.08, 0.92)
        u0 = rng.uniform(0.0, 0.45)
        ln = rng.uniform(0.22, 0.50)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(u0, v), (u0 + ln * 0.5, v + rng.uniform(-0.03, 0.03)),
                (u0 + ln, v + rng.uniform(-0.02, 0.02))], c, rng.uniform(1.0, 2.0))


def knot(t, cu, cv, r, dark, deep, light):
    t.ell(cu, cv, r * 1.2, r * 1.2, dark)
    t.ell(cu, cv, r * 0.55, r * 0.65, deep)
    t.line([(cu - r * 1.4, cv - r * 0.2), (cu - r * 0.7, cv), (cu - r * 1.2, cv + r * 0.4)], light, 1.2)


def nail(t, cu, cv, deep, light):
    t.ell(cu, cv, 0.020, 0.022, deep)
    t.ell(cu - 0.001, cv - 0.001, 0.009, 0.009, light)


def paint_board(t, col, rng):
    """Planter board face: grain along u, 3 bands across v, board joints, nails, moss, mud."""
    light = mix(col, (232, 208, 172), 0.36)
    dark = mix(col, (52, 38, 26), 0.44)
    deep = mix(col, (34, 24, 16), 0.64)
    cream = mix(col, (222, 208, 180), 0.55)
    moss = mix(H("#6E7048"), col, 0.25)
    mud = (108, 92, 66)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 16)
    # end grain + chamfer lips at both ends
    t.rect(0.0, 0.0, 0.03, 1.0, deep)
    t.rect(0.97, 0.0, 1.0, 1.0, deep)
    t.line([(0.03, 0.04), (0.03, 0.96)], mix(col, light, 0.38), 1.4)
    t.line([(0.97, 0.04), (0.97, 0.96)], mix(col, light, 0.38), 1.4)
    # top lip and bottom shadow
    t.rect(0.0, 0.0, 1.0, 0.03, mix(col, light, 0.42))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    # vertical joints between the three boards of the face (paint only) + nails
    for uj in (0.335, 0.665):
        t.line([(uj, 0.05), (uj, 0.99)], deep, 2.6)
        t.line([(uj - 0.008, 0.05), (uj - 0.008, 0.99)], mix(col, light, 0.40), 1.4)
        nail(t, uj - 0.055, 0.14, deep, cream)
        nail(t, uj + 0.055, 0.14, deep, cream)
        nail(t, uj - 0.055, 0.80, deep, cream)
        nail(t, uj + 0.055, 0.80, deep, cream)
    # hatching: light top band, dark bottom band, mid cross
    t.hatch(0.05, 0.06, 0.95, 0.30, mix(light, (255, 250, 235), 0.22), 7, 0.12, -0.5, 1.4)
    t.hatch(0.05, 0.64, 0.95, 0.93, sh(dark, 0.72), 10, 0.13, -0.7, 1.4)
    t.hatch(0.08, 0.38, 0.92, 0.58, sh(col, 0.82), 5, 0.10, 0.75, 1.1)
    # knots, scuffs, moss and mud low on the board
    if rng.random() < 0.8:
        knot(t, rng.uniform(0.14, 0.86), rng.uniform(0.30, 0.66), 0.038, dark, deep, light)
    for _ in range(4):
        u = rng.uniform(0.08, 0.82)
        v = rng.uniform(0.15, 0.85)
        t.line([(u, v), (u + rng.uniform(0.05, 0.12), v + rng.uniform(-0.04, 0.04))],
               mix(col, light if rng.random() < 0.5 else dark, 0.42), 1.7)
    t.blobs(moss, 5, 0.06, 0.80, 0.94, 0.98, 0.030)
    t.blobs(mix(mud, col, 0.45), 4, 0.06, 0.84, 0.94, 0.97, 0.026)
    t.wear(mix(col, light, 0.48), 5, 1.8)


def paint_lid(t, col, rng):
    """Rim board strip: 3 bands along u, light top lip, dark bottom, nails, moss, wear."""
    light = mix(col, (226, 198, 160), 0.36)
    dark = mix(col, (34, 22, 14), 0.48)
    deep = mix(col, (24, 16, 10), 0.68)
    cream = mix(col, (222, 208, 180), 0.55)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 10)
    t.rect(0.0, 0.0, 1.0, 0.22, mix(col, light, 0.45))
    t.rect(0.0, 0.84, 1.0, 1.0, deep)
    t.line([(0.0, 0.22), (1.0, 0.22)], mix(col, light, 0.28), 1.2)
    t.rect(0.0, 0.0, 0.025, 1.0, deep)
    t.rect(0.975, 0.0, 1.0, 1.0, deep)
    for uu in (0.14, 0.32, 0.68, 0.86):
        nail(t, uu, 0.50, deep, cream)
    t.hatch(0.04, 0.24, 0.30, 0.82, mix(light, (250, 235, 210), 0.20), 4, 0.10, -0.5, 1.2)
    t.hatch(0.66, 0.24, 0.96, 0.82, sh(deep, 0.75), 6, 0.11, -0.7, 1.3)
    t.hatch(0.36, 0.30, 0.60, 0.76, sh(col, 0.82), 3, 0.09, 0.8, 1.0)
    knot(t, rng.uniform(0.40, 0.60), rng.uniform(0.42, 0.62), 0.07, dark, deep, light)
    t.blobs(mix(H("#6E7048"), col, 0.40), 4, 0.08, 0.60, 0.92, 0.90, 0.035)
    t.wear(mix(col, light, 0.45), 3, 1.5)


def paint_stone(t, col, rng):
    """Bevelled stone corner block face: 3 bands, mottling, cracks, speckles, moss, mud."""
    light = mix(col, (206, 212, 214), 0.42)
    dark = mix(col, (30, 36, 44), 0.50)
    deep = mix(col, (18, 22, 28), 0.68)
    moss = H("#6E7048")
    moss_d = mix(moss, deep, 0.35)
    mud = (108, 92, 66)
    bands_v(t, col, rng, mix(col, light, 0.70), mix(col, dark, 0.78))
    # bevelled edges: light top lip, dark bottom and sides
    t.rect(0.0, 0.0, 1.0, 0.035, mix(col, light, 0.45))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    # stone mottling + cracks + speckles
    t.blobs(mix(col, light, 0.55), 6, 0.08, 0.10, 0.90, 0.62, 0.045)
    t.blobs(mix(col, dark, 0.50), 7, 0.08, 0.40, 0.90, 0.94, 0.050)
    for _ in range(3):
        u = rng.uniform(0.10, 0.80)
        v = rng.uniform(0.12, 0.72)
        t.line([(u, v), (u + rng.uniform(0.10, 0.22), v + rng.uniform(0.06, 0.16))], deep, 1.6)
    for _ in range(18):
        t.ell(rng.uniform(0.06, 0.94), rng.uniform(0.06, 0.94), 0.012, 0.008,
              mix(col, light if rng.random() < 0.5 else dark, 0.55))
    # hatching: light top band, dark bottom band, mid cross
    t.hatch(0.04, 0.05, 0.96, 0.28, mix(light, (255, 255, 255), 0.22), 6, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.68, 0.96, 0.95, sh(deep, 0.75), 9, 0.12, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.60, sh(col, 0.80), 4, 0.09, 0.8, 1.0)
    # moss creeping up from the ground and mud at the base
    t.blobs(moss, 7, 0.06, 0.80, 0.94, 0.97, 0.045)
    t.blobs(moss_d, 5, 0.08, 0.86, 0.92, 0.98, 0.030)
    t.blobs(mix(mud, col, 0.45), 4, 0.08, 0.88, 0.92, 0.98, 0.026)
    t.wear(mix(col, light, 0.50), 4, 1.7)


def paint_soil(t, col, rng):
    """Dry soil fill top: 3 bands, clods, pebbles, cracks, straw bits, moss, rim dirt."""
    light = mix(col, (150, 124, 92), 0.42)
    dark = mix(col, (30, 22, 16), 0.50)
    deep = mix(col, (22, 16, 12), 0.68)
    peb = (124, 118, 106)
    peb_l = (166, 158, 142)
    straw = (146, 126, 82)
    moss = H("#6E7048")
    bands_v(t, col, rng, mix(col, light, 0.65), mix(col, dark, 0.75))
    # clods: dark bodies with light tops
    for _ in range(26):
        u = rng.uniform(0.06, 0.94)
        v = rng.uniform(0.08, 0.92)
        r = rng.uniform(0.020, 0.045)
        t.ell(u, v, r * 1.25, r, mix(col, dark, rng.uniform(0.30, 0.55)))
        t.ell(u - r * 0.25, v - r * 0.30, r * 0.85, r * 0.60, mix(col, light, rng.uniform(0.30, 0.55)))
    # pebbles
    for _ in range(12):
        u = rng.uniform(0.08, 0.92)
        v = rng.uniform(0.08, 0.92)
        t.ell(u, v, 0.016, 0.014, peb)
        t.ell(u - 0.006, v - 0.006, 0.008, 0.007, peb_l)
    # dry cracks
    for _ in range(9):
        u = rng.uniform(0.10, 0.74)
        v = rng.uniform(0.12, 0.84)
        t.line([(u, v), (u + rng.uniform(0.08, 0.20), v + rng.uniform(-0.06, 0.06)),
                (u + rng.uniform(0.16, 0.28), v + rng.uniform(-0.04, 0.10))], deep, rng.uniform(1.4, 2.4))
    # straw bits + moss flecks
    for _ in range(14):
        u = rng.uniform(0.08, 0.86)
        v = rng.uniform(0.10, 0.90)
        t.line([(u, v), (u + rng.uniform(0.03, 0.07), v + rng.uniform(-0.04, 0.04))], straw, 1.5)
    t.blobs(moss, 5, 0.08, 0.14, 0.92, 0.86, 0.030)
    # hatching: light top band, dark bottom band, mid cross
    t.hatch(0.04, 0.06, 0.96, 0.28, mix(light, (235, 214, 184), 0.22), 7, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.68, 0.96, 0.94, sh(deep, 0.75), 10, 0.12, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.62, sh(col, 0.80), 5, 0.10, 0.8, 1.0)
    # rim dirt against the boards
    t.rect(0.0, 0.0, 1.0, 0.03, deep)
    t.rect(0.0, 0.97, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.025, 1.0, deep)
    t.rect(0.975, 0.0, 1.0, 1.0, deep)
    t.wear(mix(col, light, 0.45), 4, 1.7)


def paint_shrub(t, col, rng):
    """Overgrown shrub cone face: 3 bands, leafy daubs, dry twigs, edge shading, hatching."""
    light = mix(col, (196, 214, 128), 0.42)
    dark = mix(col, (24, 36, 18), 0.52)
    deep = mix(col, (16, 24, 12), 0.70)
    dry = mix(col, (150, 132, 84), 0.55)
    bands_v(t, col, rng, mix(col, light, 0.70), mix(col, dark, 0.78))
    # leafy daubs: dark undersides and light tops
    for _ in range(44):
        u = rng.uniform(0.03, 0.97)
        v = rng.uniform(0.06, 0.94)
        r = rng.uniform(0.020, 0.045)
        t.ell(u, v, r * 1.4, r, mix(col, dark if rng.random() < 0.55 else light, rng.uniform(0.25, 0.60)))
    for _ in range(26):
        u = rng.uniform(0.04, 0.94)
        v = rng.uniform(0.10, 0.90)
        r = rng.uniform(0.018, 0.038)
        t.ell(u - 0.010, v - 0.014, r * 1.3, r * 0.85, mix(col, light, rng.uniform(0.35, 0.65)))
    # a few dry twig lines poking out
    for _ in range(5):
        u = rng.uniform(0.10, 0.82)
        v = rng.uniform(0.12, 0.82)
        t.line([(u, v), (u + rng.uniform(0.05, 0.12), v + rng.uniform(0.04, 0.10))], dry, 1.6)
    # top and bottom edge shading of the cone section
    t.rect(0.0, 0.0, 1.0, 0.03, mix(col, light, 0.40))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    # hatching: light top band, dark bottom band, mid cross
    t.hatch(0.04, 0.05, 0.96, 0.28, mix(light, (240, 246, 200), 0.22), 7, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.68, 0.96, 0.95, sh(deep, 0.75), 10, 0.12, -0.7, 1.3)
    t.hatch(0.12, 0.36, 0.88, 0.62, sh(col, 0.80), 4, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.50), 4, 1.7)


def paint_stem(t, col, rng):
    """Dry stem: 3 bands, vertical grain, node bands, dry tip, dirt base, hatching."""
    light = mix(col, (232, 212, 176), 0.40)
    dark = mix(col, (48, 36, 24), 0.48)
    deep = mix(col, (32, 24, 16), 0.68)
    bands_v(t, col, rng, mix(col, light, 0.70), mix(col, dark, 0.78))
    # vertical grain along the stem (v = height)
    for _ in range(9):
        u = rng.uniform(0.10, 0.90)
        v0 = rng.uniform(0.02, 0.45)
        ln = rng.uniform(0.25, 0.50)
        t.line([(u, v0), (u + rng.uniform(-0.05, 0.05), v0 + ln)],
               mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55)), rng.uniform(1.2, 2.2))
    # node bands + dry split tip
    for vv in (0.30, 0.58, 0.82):
        t.line([(0.05, vv), (0.95, vv + rng.uniform(-0.03, 0.03))], deep, 2.0)
        t.line([(0.05, vv + 0.04), (0.95, vv + 0.04 + rng.uniform(-0.03, 0.03))], mix(col, light, 0.35), 1.2)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.45))
    t.rect(0.0, 0.90, 1.0, 1.0, deep)
    t.hatch(0.06, 0.10, 0.94, 0.26, mix(light, (255, 250, 235), 0.22), 5, 0.10, -0.6, 1.2)
    t.hatch(0.06, 0.70, 0.94, 0.90, sh(deep, 0.75), 6, 0.11, -0.7, 1.3)
    t.blobs(mix((108, 92, 66), col, 0.45), 3, 0.10, 0.84, 0.90, 0.98, 0.040)
    t.wear(mix(col, light, 0.45), 2, 1.3)


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect, rng)
    t.vb = L.UV_BAND[name]
    if name in ("Box_Front", "Box_Back", "Box_L", "Box_R"):
        paint_board(t, col, rng)
    elif name in ("Lid_F", "Lid_B"):
        paint_lid(t, col, rng)
    elif name.startswith("Corner"):
        paint_stone(t, col, rng)
    elif name == "Soil":
        paint_soil(t, col, rng)
    elif name.startswith("Shrub"):
        paint_shrub(t, col, rng)
    elif name.startswith("Dry_Stem"):
        paint_stem(t, col, rng)
    else:
        raise RuntimeError("no painter for " + name)


def main():
    global IMG
    rng = random.Random(0x91A47)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 19, len(rects)
    for name in sorted(rects):
        paint_tile(name, rects[name], rng)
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

    IMG.save(OUT, optimize=True)
    print("ATLAS_DONE", OUT, IMG.size, "tiles", len(rects), "max_y", max(r[3] for r in rects.values()))


if __name__ == "__main__":
    main()
