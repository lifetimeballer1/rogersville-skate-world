"""# fixpass1-library-the-archive-atlas
Hand-painted 1024 px atlas for library-the-archive (system Python + PIL).

32 tiles: Ground_Slab, Body, Roof 256 px; Foundation, Door_Leaf_L, Door_Leaf_R,
Win_Front_L1, Win_Front_L2, Win_Front_R1 192 px; Win_Front_R2, Pediment,
Win_Side_PosX_1/2, Win_Side_NegX_1/2 160 px; Roof_Vent, Step_Lower, Step_Upper,
Landing, Column_L/R, Door_Transom, Door_Lantern, Plaque, Door_Side, Ramp_Slab,
Ramp_Rail, Ramp_Post_1/2, AC_Unit, Bush_Front, Bush_Rear 128 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec rows; no lettering on the plaque or above the doors
(blank stone plaque, blank door panels, paint only); roof is mid sage-green
metal (#6E7048 / #4E5434 / #8C8F63, not near-black); lantern lens is warm
paint, no emission.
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
                   "library-the-archive-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def jit(c, rng, a=8):
    d = rng.randint(-a, a)
    return tuple(max(0, min(255, v + d + rng.randint(-3, 3))) for v in c)


class T:
    def __init__(self, dr, rect, rng):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = float(self.x1 - self.x0)
        self.h = float(self.y1 - self.y0)
        self.rng = rng
        self.k = self.w / 100.0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=1.4):
        px = []
        for u, v in pts:
            x = min(max(self.x0 + u * self.w, self.x0), self.x1 - 1)
            y = min(max(self.y0 + v * self.h, self.y0), self.y1 - 1)
            px.append((x, y))
        self.d.line(px, fill=c, width=max(1, int(round(w * self.k))))

    def rect(self, u0, v0, u1, v1, c):
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.h, x + ru * self.w, y + rv * self.h], fill=c)

    def ring(self, cu, cv, ru, rv, c, w=1.4, n=20):
        pts = []
        for i in range(n + 1):
            a = 2.0 * math.pi * i / n
            pts.append((cu + ru * math.cos(a), cv + rv * math.sin(a)))
        self.line(pts, c, w)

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
                     rng.uniform(r * 0.5, r * 1.2), c)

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


def bands_v(t, col, rng, light, dark):
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)


def bands_u(t, col, rng, light, dark):
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (0.30, 0), (0.34, 1), (0, 1)], light)
    t.poly([(0.66, 0), (1, 0), (1, 1), (0.62, 1)], dark)


def grain_h(t, col, light, dark, rng, n=12, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    for _ in range(n):
        v = rng.uniform(v0 + 0.04, v1 - 0.04)
        a = rng.uniform(u0, u0 + (u1 - u0) * 0.45)
        ln = rng.uniform(0.22, 0.50) * (u1 - u0)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(a, v), (a + ln * 0.5, v + rng.uniform(-0.03, 0.03)),
                (a + ln, v + rng.uniform(-0.02, 0.02))], c, rng.uniform(1.0, 2.0))


def grain_v(t, col, light, dark, rng, n=10, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    for _ in range(n):
        u = rng.uniform(u0 + 0.05, u1 - 0.05)
        a = rng.uniform(v0, v0 + (v1 - v0) * 0.45)
        ln = rng.uniform(0.22, 0.50) * (v1 - v0)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(u, a), (u + rng.uniform(-0.03, 0.03), a + ln * 0.5),
                (u + rng.uniform(-0.02, 0.02), a + ln)], c, rng.uniform(1.0, 2.0))


def cracks(t, rng, c, n=2, u0=0.1, u1=0.9, v0=0.2, v1=0.9, vertical=True):
    for _ in range(n):
        u = rng.uniform(u0, u1)
        v = rng.uniform(v0, v1 - 0.15)
        pts = [(u, v)]
        for _k in range(4):
            if vertical:
                pts.append((u + rng.uniform(-0.05, 0.05), pts[-1][1] + rng.uniform(0.03, 0.08)))
            else:
                pts.append((pts[-1][0] + rng.uniform(0.03, 0.08), v + rng.uniform(-0.04, 0.04)))
        t.line(pts, c, 1.2)


def nail(t, cu, cv, deep, light, r=0.010, h=0.016):
    t.ell(cu, cv, r, h, deep)
    t.ell(cu - r * 0.3, cv - h * 0.3, r * 0.45, h * 0.45, light)


# ------------------------------------------------------------------ palette --
CONC = H("#B4B2A6")
WEEDS = H("#6E7048")
STONE = H("#8C7A64")
STONE_D = H("#6A5040")
BRICK = H("#984436")
BRICK_D = H("#6A2E25")
BRICK_L = H("#B8664F")
SAGE = H("#6E7048")
SAGE_D = H("#4E5434")
SAGE_L = H("#8C8F63")
RUST = H("#A6512A")
VENT = H("#8B939C")
IRON = H("#56606A")
CREAM = H("#D6C3A3")
RIB = H("#A8946F")
GREEN_D = H("#4E5434")
GREEN = H("#6E7048")
BRASS = H("#C9AA56")
GLASS = H("#3B4A5A")
WOOD = H("#6A5040")
WOOD_D = H("#43332A")
CANOPY = H("#5A7830")
CANOPY_D = H("#384820")
CANOPY_L = H("#7C9648")


# ------------------------------------------------------------------ painters -
def paint_ground(t, col, rng):
    light = mix(col, (240, 238, 228), 0.46)
    dark = mix(col, STONE_D, 0.52)
    deep = mix(STONE_D, (26, 22, 18), 0.46)
    weed_l = mix(WEEDS, (170, 176, 120), 0.42)
    weed_d = mix(WEEDS, (26, 32, 18), 0.46)
    stone_l = mix(STONE, (226, 214, 190), 0.42)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.30), (0, 0.36)], mix(col, (240, 238, 228), 0.26))
    t.poly([(0, 0.66), (1, 0.60), (1, 1), (0, 1)], dark)
    # concrete walk joints: grid of slabs
    for k in range(1, 8):
        u = k / 8.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.004, 0.0), (u + 0.004, 1.0)], mix(col, light, 0.36), 0.9)
    for k in range(1, 6):
        v = k / 6.0
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(col, light, 0.36), 0.9)
    # stone patches (#8C7A64) and cracks
    for _ in range(7):
        cu = rng.uniform(0.06, 0.94)
        cv = rng.uniform(0.06, 0.94)
        ru = rng.uniform(0.03, 0.07)
        t.ell(cu, cv, ru, ru * 0.62, mix(STONE, STONE_D, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, stone_l)
    cracks(t, rng, deep, 5, 0.04, 0.96, 0.04, 0.96, vertical=False)
    # building footprint shadow (x -6.8..6.8, z -4.2..5.0 -> u 0.075..0.925, v 0.15..0.917)
    t.rect(0.075, 0.15, 0.925, 0.917, mix(dark, deep, 0.30))
    t.rect(0.075, 0.15, 0.925, 0.18, deep)
    # entry steps pad (x -1.9..1.9, z -6..-4.2 -> u 0.381..0.619, v 0..0.15)
    t.rect(0.381, 0.0, 0.619, 0.15, mix(dark, col, 0.30))
    t.rect(0.381, 0.0, 0.619, 0.03, deep)
    # ramp pad (x 6.8..7.8, z -1.7..2.9 -> u 0.925..0.9875, v 0.192..0.575)
    t.rect(0.925, 0.192, 0.9875, 0.575, mix(dark, col, 0.26))
    t.rect(0.925, 0.192, 0.9875, 0.21, deep)
    # weeds: along the front edge, back edge, corners, around the bushes and cracks
    for _ in range(30):
        cu = rng.uniform(0.02, 0.98)
        cv = rng.choice([rng.uniform(0.01, 0.06), rng.uniform(0.94, 0.99), rng.uniform(0.02, 0.98)])
        if 0.2 < cv < 0.9:
            cv = rng.uniform(0.94, 0.99)
        ru = rng.uniform(0.03, 0.08)
        rv = rng.uniform(0.018, 0.040)
        t.ell(cu + 0.006, cv + 0.006, ru, rv, weed_d)
        t.ell(cu, cv, ru, rv, jit(WEEDS, rng, 8))
        t.ell(cu - ru * 0.22, cv - rv * 0.24, ru * 0.56, rv * 0.50, weed_l)
    for (cu, cv, ru, rv) in ((0.05, 0.085, 0.06, 0.05), (0.93, 0.88, 0.07, 0.06),
                             (0.04, 0.95, 0.04, 0.03), (0.96, 0.04, 0.04, 0.03)):
        t.ell(cu, cv, ru, rv, weed_d)
        t.ell(cu, cv, ru * 0.84, rv * 0.82, jit(WEEDS, rng, 8))
        t.ell(cu - ru * 0.2, cv - rv * 0.2, ru * 0.5, rv * 0.46, weed_l)
    for _ in range(10):
        cu = rng.uniform(0.03, 0.97)
        cv = rng.uniform(0.03, 0.14)
        ru = rng.uniform(0.02, 0.045)
        rv = rng.uniform(0.012, 0.024)
        t.ell(cu, cv, ru, rv, jit(WEEDS, rng, 8))
        t.ell(cu - ru * 0.2, cv - rv * 0.2, ru * 0.5, rv * 0.5, weed_l)
    t.blobs(mix(WEEDS, col, 0.30), 12, 0.02, 0.06, 0.06, 0.94, 0.014)
    t.blobs(mix(WEEDS, col, 0.30), 12, 0.94, 0.06, 0.99, 0.94, 0.014)
    t.hatch(0.03, 0.03, 0.97, 0.22, deep, 12, 0.08, -0.65, 1.15)
    t.hatch(0.03, 0.74, 0.97, 0.98, deep, 16, 0.09, -0.70, 1.25)
    t.hatch(0.03, 0.30, 0.97, 0.66, mix(dark, deep, 0.40), 11, 0.08, 0.72, 1.05)
    t.wear(mix(col, light, 0.5), 5, 1.5)


def paint_foundation(t, col, rng):
    light = mix(col, (226, 214, 190), 0.44)
    dark = mix(col, STONE_D, 0.66)
    deep = mix(STONE_D, (24, 18, 14), 0.46)
    bands_v(t, col, rng, light, dark)
    # two stone courses with staggered joints
    for row in range(2):
        v0 = row * 0.5
        v1 = v0 + 0.5
        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)
        t.line([(0.0, v0 + 0.012), (1.0, v0 + 0.012)], mix(col, light, 0.36), 0.9)
        nb = 6
        for k in range(nb):
            u = (k + (0.5 if row else 0.0)) / float(nb)
            t.line([(u, v0), (u, v1)], deep, 1.6)
            t.line([(u + 0.008, v0), (u + 0.008, v1)], mix(col, light, 0.30), 0.8)
            if rng.random() < 0.6:
                cu = u + 0.5 / nb
                cv = v0 + rng.uniform(0.15, 0.36)
                t.rect(u + 0.02, cv, u + 0.5 / nb - 0.02, cv + rng.uniform(0.04, 0.10),
                       mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.20, 0.40)))
    # damp band (#6A5040) at the base (v > 0.72) and moss flecks
    t.rect(0.0, 0.72, 1.0, 1.0, mix(dark, STONE_D, 0.34))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    for _ in range(10):
        cu = rng.uniform(0.04, 0.94)
        cv = rng.uniform(0.74, 0.96)
        ru = rng.uniform(0.03, 0.07)
        t.ell(cu, cv, ru, ru * 0.50, mix(STONE_D, deep, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.16, ru * 0.5, ru * 0.26, mix(col, dark, 0.30))
    t.blobs(mix(WEEDS, col, 0.36), 6, 0.04, 0.78, 0.96, 0.98, 0.022)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.40, 0.026)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.10, 0.90)
    t.hatch(0.03, 0.03, 0.97, 0.18, mix(light, (255, 250, 236), 0.22), 8, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.76, 0.97, 0.99, deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.30, 0.97, 0.66, mix(dark, deep, 0.40), 8, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.6), 4, 1.4)


def paint_body(t, col, rng):
    light = mix(col, BRICK_L, 0.72)
    dark = mix(col, BRICK_D, 0.74)
    deep = mix(BRICK_D, (26, 12, 10), 0.46)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # red-brick courses: horizontal mortar lines every 1/16 v, staggered vertical joints
    nc = 16
    for r in range(nc):
        v0 = r / float(nc)
        v1 = (r + 1) / float(nc)
        h = v1 - v0
        rt = mix(col, light if r % 2 == 0 else dark, rng.uniform(0.06, 0.18))
        t.rect(0.0, v0 + 0.006, 1.0, v1 - 0.006, rt)
        t.rect(0.0, v0 + 0.006, 1.0, v0 + 0.006 + h * 0.26, mix(rt, light, 0.36))
        t.rect(0.0, v1 - 0.006 - h * 0.20, 1.0, v1 - 0.006, mix(rt, dark, 0.40))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.6)
        t.line([(0.0, v0 + 0.008), (1.0, v0 + 0.008)], mix(rt, light, 0.42), 0.8)
        nb = 8
        for k in range(nb):
            u = (k + (0.5 if r % 2 else 0.0)) / float(nb)
            t.line([(u, v0 + 0.006), (u, v1 - 0.006)], deep, 1.4)
            if rng.random() < 0.35:
                cu = (u + 0.5 / nb) % 1.0
                t.rect(max(0.0, cu - 0.05), v0 + 0.012, min(1.0, cu + 0.05), v1 - 0.012,
                       mix(rt, light if rng.random() < 0.5 else dark, rng.uniform(0.20, 0.44)))
    # worn patches (#B8664F) and soot at the base
    for _ in range(10):
        cu = rng.uniform(0.06, 0.90)
        cv = rng.uniform(0.10, 0.86)
        ru = rng.uniform(0.03, 0.07)
        t.ell(cu, cv, ru, ru * 0.62, mix(BRICK_L, col, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, mix(BRICK_L, (240, 200, 170), 0.34))
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 1.0, 0.04, mix(dark, deep, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.015, deep)
    for _ in range(7):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.04, 0.14)
        t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 + rng.uniform(0.12, 0.30))],
               mix(col, dark, rng.uniform(0.30, 0.50)), rng.uniform(1.1, 2.1))
    t.blobs(mix(col, light, 0.46), 9, 0.04, 0.06, 0.96, 0.36, 0.026)
    t.blobs(mix(dark, deep, 0.34), 9, 0.04, 0.74, 0.96, 0.98, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.12, 0.84)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 236, 220), 0.22), 9, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.84, 0.97, 0.99, deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.40, 0.97, 0.70, mix(dark, deep, 0.40), 8, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.6), 4, 1.4)


def paint_roof(t, col, rng):
    light = mix(col, SAGE_L, 0.72)
    dark = mix(col, SAGE_D, 0.72)
    deep = mix(SAGE_D, (18, 22, 14), 0.44)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], mix(col, light, 0.34))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # standing seams along u every 1/8 with light seam (#8C8F63) and dark shadow
    for k in range(1, 8):
        u = k / 8.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, light, 0.46), 1.0)
        for vv in (0.10, 0.30, 0.52, 0.74, 0.92):
            nail(t, u - 0.016, vv, deep, mix(light, (226, 232, 196), 0.42), 0.009, 0.013)
    # horizontal panel seams
    for v in (0.34, 0.68):
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.40), 1.0)
    # rust patches (#A6512A) and light streaks
    for _ in range(11):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.06, 0.52)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.14, 0.34))],
               mix(SAGE_L, col, rng.uniform(0.10, 0.40)), rng.uniform(1.4, 2.8))
    for _ in range(9):
        cu = rng.uniform(0.06, 0.90)
        cv = rng.uniform(0.14, 0.88)
        ru = rng.uniform(0.035, 0.08)
        t.ell(cu, cv, ru, ru * 0.62, mix(RUST, BRICK_D, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, mix(BRICK_L, col, 0.30))
    # ridge cap band (v < 0.06) and eave band (v > 0.94)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.022, mix(light, (226, 232, 196), 0.34))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.8)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.62, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.08, 0.96, 0.50, 0.026)
    t.hatch(0.03, 0.06, 0.97, 0.24, mix(light, (226, 232, 196), 0.22), 8, 0.09, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.44, 0.97, 0.70, deep, 7, 0.08, 0.72, 1.05)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_roof_vent(t, col, rng):
    light = mix(col, (232, 238, 244), 0.46)
    dark = mix(col, IRON, 0.72)
    deep = mix(IRON, (18, 22, 26), 0.46)
    bands_v(t, col, rng, light, dark)
    # louver slats: horizontal lines every 1/10 v
    for k in range(1, 10):
        v = k / 10.0
        t.line([(0.06, v), (0.94, v)], deep, 1.7)
        t.line([(0.06, v + 0.014), (0.94, v + 0.014)], mix(col, light, 0.42), 1.0)
    # frame border and end caps
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, light, 0.30))
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.0, 0.06, 1.0, mix(col, light, 0.24))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(dark, deep, 0.24))
    for (a, b) in (((0.06, 0.06), (0.94, 0.06)), ((0.06, 0.94), (0.94, 0.94)), ((0.06, 0.06), (0.06, 0.94)),
                   ((0.94, 0.06), (0.94, 0.94))):
        t.line([a, b], deep, 1.8)
    for u in (0.12, 0.50, 0.88):
        nail(t, u, 0.03, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.010)
        nail(t, u, 0.97, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.010)
    for _ in range(6):
        u = rng.uniform(0.08, 0.92)
        v0 = rng.uniform(0.10, 0.50)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.12, 0.28))],
               mix(RUST, col, rng.uniform(0.15, 0.45)), rng.uniform(1.3, 2.4))
    for _ in range(4):
        cu = rng.uniform(0.10, 0.88)
        cv = rng.uniform(0.20, 0.80)
        ru = rng.uniform(0.03, 0.06)
        t.ell(cu, cv, ru, ru * 0.62, mix(RUST, BRICK_D, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, mix(BRICK_L, col, 0.30))
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.70, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.06, 0.96, 0.40, 0.026)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 255, 255), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 11, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.36, 0.97, 0.66, deep, 8, 0.08, 0.72, 1.05)
    t.wear(light, 3, 1.4)


def _step(t, col, rng, landing):
    light = mix(col, (242, 240, 230), 0.46)
    dark = mix(col, STONE_D, 0.52)
    deep = mix(STONE_D, (26, 22, 18), 0.46)
    bands_v(t, col, rng, light, dark)
    # stone blocks with joints
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.36), 0.9)
    for k in range(1, 3):
        v = k / 3.0
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.36), 0.9)
    for _ in range(6):
        cu = rng.uniform(0.08, 0.92)
        cv = rng.uniform(0.08, 0.92)
        ru = rng.uniform(0.04, 0.09)
        t.ell(cu, cv, ru, ru * 0.50, mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.20, 0.44)))
    if landing:
        # stone edge band (#8C7A64) at the front and sides
        t.rect(0.0, 0.0, 1.0, 0.10, mix(STONE, col, 0.30))
        t.rect(0.0, 0.0, 1.0, 0.035, mix(STONE, light, 0.34))
        t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.7)
        t.rect(0.0, 0.0, 0.06, 1.0, mix(STONE, col, 0.30))
        t.rect(0.94, 0.0, 1.0, 1.0, mix(STONE, col, 0.30))
        t.line([(0.06, 0.0), (0.06, 1.0)], deep, 1.6)
        t.line([(0.94, 0.0), (0.94, 1.0)], deep, 1.6)
    t.rect(0.0, 0.0, 1.0, 0.035, mix(light, (255, 252, 240), 0.30))
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.026)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.40, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.10, 0.90)
    t.hatch(0.03, 0.03, 0.97, 0.18, mix(light, (255, 250, 236), 0.22), 8, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.76, 0.97, 0.99, deep, 11, 0.10, -0.7, 1.25)
    t.hatch(0.03, 0.34, 0.97, 0.66, mix(dark, deep, 0.40), 7, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.6), 4, 1.4)


def paint_step(t, col, rng):
    _step(t, col, rng, False)


def paint_landing(t, col, rng):
    _step(t, col, rng, True)


def paint_column(t, col, rng):
    light = mix(col, (252, 242, 222), 0.44)
    dark = mix(col, RIB, 0.66)
    deep = mix(RIB, STONE_D, 0.56)
    bands_u(t, col, rng, light, dark)
    # fluted stone column: vertical flutes
    for k in range(1, 8):
        u = k / 8.0
        t.line([(u, 0.10), (u, 0.88)], deep, 1.6)
        t.line([(u + 0.012, 0.10), (u + 0.012, 0.88)], mix(col, light, 0.42), 0.9)
    # base and capital bands
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.035, mix(light, (255, 250, 236), 0.34))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(col, dark, 0.30))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.8)
    # stone mottling, chips, hatch
    for _ in range(7):
        cu = rng.uniform(0.08, 0.92)
        cv = rng.uniform(0.14, 0.84)
        ru = rng.uniform(0.04, 0.08)
        t.ell(cu, cv, ru, ru * 0.50, mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.20, 0.44)))
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.40, 0.026)
    cracks(t, rng, deep, 2, 0.12, 0.88, 0.14, 0.86)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 250, 236), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.36, 0.97, 0.66, deep, 7, 0.08, 0.72, 1.05)
    t.wear(light, 3, 1.4)


def paint_pediment(t, col, rng):
    light = mix(col, (252, 242, 222), 0.44)
    dark = mix(col, RIB, 0.66)
    deep = mix(RIB, STONE_D, 0.56)
    brick_sh = mix(BRICK, BRICK_D, 0.66)
    brick_deep = mix(BRICK_D, (26, 12, 10), 0.46)
    bands_v(t, col, rng, light, dark)
    # stone cornice bands
    for v in (0.10, 0.30, 0.52):
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.014), (1.0, v + 0.014)], mix(col, light, 0.42), 1.0)
    # dentil blocks under the cornice
    for k in range(12):
        u0 = 0.03 + k * 0.08
        t.rect(u0, 0.14, u0 + 0.045, 0.28, mix(col, light, 0.24))
        t.rect(u0, 0.14, u0 + 0.045, 0.18, mix(col, light, 0.44))
        t.line([(u0 + 0.045, 0.14), (u0 + 0.045, 0.28)], deep, 1.4)
        t.line([(u0, 0.28), (u0 + 0.045, 0.28)], deep, 1.4)
    # brick-red shadow band (#984436 / #6A2E25) under the pediment (v > 0.72)
    t.rect(0.0, 0.72, 1.0, 1.0, brick_sh)
    t.rect(0.0, 0.72, 1.0, 0.76, mix(brick_sh, brick_deep, 0.40))
    t.rect(0.0, 0.94, 1.0, 1.0, brick_deep)
    for k in range(1, 10):
        u = k / 10.0
        t.line([(u, 0.76), (u, 0.94)], brick_deep, 1.3)
    t.line([(0.0, 0.72), (1.0, 0.72)], deep, 1.9)
    t.line([(0.0, 0.76), (1.0, 0.76)], mix(brick_sh, light, 0.30), 1.0)
    # stone mottling, chips, hatch
    for _ in range(7):
        cu = rng.uniform(0.06, 0.94)
        cv = rng.uniform(0.34, 0.68)
        ru = rng.uniform(0.04, 0.08)
        t.ell(cu, cv, ru, ru * 0.50, mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.20, 0.44)))
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.76, 0.96, 0.98, 0.026)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.40, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.10, 0.68)
    t.hatch(0.03, 0.03, 0.97, 0.14, mix(light, (255, 250, 236), 0.22), 8, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.78, 0.97, 0.99, brick_deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.34, 0.97, 0.68, mix(dark, deep, 0.40), 8, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.6), 4, 1.4)


def _door_leaf(t, col, rng, handle_right):
    light = mix(col, SAGE, 0.72)
    light_l = mix(SAGE, (176, 184, 132), 0.44)
    dark = mix(col, (16, 20, 12), 0.46)
    deep = mix(col, (8, 10, 6), 0.56)
    brass_l = mix(BRASS, (246, 232, 170), 0.46)
    brass_d = mix(BRASS, (92, 70, 26), 0.52)
    bands_v(t, col, rng, light, dark)
    # frame border
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.24))
    t.rect(0.0, 0.0, 1.0, 0.025, light_l)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(col, dark, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.07, 1.0, mix(col, light, 0.20))
    t.rect(0.93, 0.0, 1.0, 1.0, mix(col, dark, 0.30))
    # two recessed panels (#6E7048 panels), blank (no lettering)
    for (v0, v1) in ((0.12, 0.46), (0.54, 0.88)):
        t.rect(0.13, v0, 0.87, v1, mix(col, SAGE, 0.40))
        t.rect(0.15, v0 + 0.02, 0.85, v1 - 0.02, mix(SAGE, light_l, 0.20))
        t.rect(0.15, v0 + 0.02, 0.85, v0 + 0.02 + (v1 - v0) * 0.24, mix(SAGE, light_l, 0.42))
        t.rect(0.15, v1 - 0.02 - (v1 - v0) * 0.18, 0.85, v1 - 0.02, mix(SAGE, dark, 0.40))
        for (a, b) in (((0.13, v0), (0.87, v0)), ((0.13, v1), (0.87, v1)), ((0.13, v0), (0.13, v1)),
                       ((0.87, v0), (0.87, v1))):
            t.line([a, b], deep, 1.7)
        t.line([(0.15, v0 + 0.02), (0.85, v0 + 0.02)], mix(SAGE, light_l, 0.50), 0.9)
    # brass handle paint (#C9AA56) on the meeting edge, hinges on the outer edge
    hu = 0.84 if handle_right else 0.16
    t.rect(hu - 0.035, 0.47, hu + 0.035, 0.55, BRASS)
    t.rect(hu - 0.035, 0.47, hu + 0.035, 0.495, brass_l)
    t.rect(hu - 0.035, 0.53, hu + 0.035, 0.55, brass_d)
    t.line([(hu - 0.035, 0.47), (hu + 0.035, 0.47), (hu + 0.035, 0.55), (hu - 0.035, 0.55), (hu - 0.035, 0.47)],
           deep, 1.4)
    t.ell(hu, 0.51, 0.018, 0.020, deep)
    t.ell(hu - 0.006, 0.505, 0.008, 0.009, brass_l)
    hinge_u = 0.0 if handle_right else 0.93
    for vv in (0.18, 0.50, 0.82):
        t.rect(hinge_u, vv - 0.035, hinge_u + 0.07, vv + 0.035, IRON)
        t.rect(hinge_u, vv - 0.035, hinge_u + 0.07, vv - 0.018, mix(IRON, (206, 216, 224), 0.42))
        t.line([(hinge_u, vv + 0.035), (hinge_u + 0.07, vv + 0.035)], deep, 1.4)
        nail(t, hinge_u + 0.035, vv, deep, mix(IRON, (220, 228, 234), 0.42), 0.010, 0.012)
    # kick plate, scuffs, hatch
    t.rect(0.09, 0.91, 0.91, 0.97, mix(dark, deep, 0.30))
    t.rect(0.09, 0.91, 0.91, 0.925, mix(col, light, 0.34))
    t.line([(0.09, 0.91), (0.91, 0.91)], deep, 1.6)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.80, 0.96, 0.99, 0.024)
    t.blobs(mix(col, light, 0.46), 8, 0.06, 0.06, 0.94, 0.40, 0.022)
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.12, 0.88)
    t.hatch(0.03, 0.03, 0.97, 0.12, deep, 6, 0.07, -0.5, 1.05)
    t.hatch(0.03, 0.86, 0.97, 0.99, deep, 9, 0.08, -0.7, 1.2)
    t.hatch(0.10, 0.14, 0.90, 0.86, deep, 8, 0.07, -0.8, 1.0)
    t.wear(light_l, 3, 1.3)


def paint_door_leaf_l(t, col, rng):
    _door_leaf(t, col, rng, True)


def paint_door_leaf_r(t, col, rng):
    _door_leaf(t, col, rng, False)


def paint_transom(t, col, rng):
    trim = CREAM
    trim_l = mix(trim, (252, 246, 232), 0.42)
    trim_d = mix(trim, RIB, 0.50)
    trim_deep = mix(RIB, STONE_D, 0.50)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    gdeep = mix(GLASS, (10, 14, 20), 0.55)
    bands_v(t, col, rng, gl, gd)
    # glass panes with reflections (u = y, v = z on the x caps; u = x, v = y on the sides)
    for (a0, b0, a1, b1) in ((0.10, 0.14, 0.48, 0.86), (0.52, 0.14, 0.90, 0.86)):
        t.rect(a0, b0, a1, b1, col)
        h = b1 - b0
        t.rect(a0, b0, a1, b0 + h * 0.30, gl)
        t.rect(a0, b0 + h * 0.66, a1, b1, gd)
        t.line([(a0 + 0.06, b1 - h * 0.16), (a0 + 0.22, b0 + h * 0.16)], mix(GLASS, (176, 196, 210), 0.45), 1.8)
        t.line([(a0 + 0.26, b1 - h * 0.16), (a0 + 0.36, b0 + h * 0.16)], mix(GLASS, (160, 180, 196), 0.35), 1.2)
        t.hatch(a0 + 0.03, b0 + h * 0.68, a1 - 0.03, b1 - 0.02, gdeep, 4, 0.08, -0.85, 1.1)
        t.hatch(a0 + 0.03, b0 + 0.02, a1 - 0.03, b0 + h * 0.24, mix(gl, (210, 224, 234), 0.30), 2, 0.07, -0.6, 1.0)
        for (p, q) in (((a0, b0), (a1, b0)), ((a0, b1), (a1, b1)), ((a0, b0), (a0, b1)), ((a1, b0), (a1, b1))):
            t.line([p, q], trim_deep, 1.6)
    # cream trim frame (#D6C3A3) and centre muntin
    t.rect(0.0, 0.0, 1.0, 0.12, trim)
    t.rect(0.0, 0.88, 1.0, 1.0, trim)
    t.rect(0.0, 0.0, 0.08, 1.0, trim)
    t.rect(0.92, 0.0, 1.0, 1.0, trim)
    t.rect(0.0, 0.0, 1.0, 0.04, trim_l)
    t.rect(0.0, 0.0, 0.03, 1.0, trim_l)
    t.rect(0.0, 0.96, 1.0, 1.0, trim_d)
    t.rect(0.97, 0.0, 1.0, 1.0, trim_d)
    t.rect(0.48, 0.12, 0.52, 0.88, trim)
    t.rect(0.48, 0.12, 0.492, 0.88, trim_l)
    t.rect(0.508, 0.12, 0.52, 0.88, trim_d)
    for (a, b) in (((0.08, 0.12), (0.92, 0.12)), ((0.08, 0.88), (0.92, 0.88)), ((0.08, 0.12), (0.08, 0.88)),
                   ((0.92, 0.12), (0.92, 0.88)), ((0.48, 0.12), (0.48, 0.88)), ((0.52, 0.12), (0.52, 0.88))):
        t.line([a, b], trim_deep, 1.6)
    t.blobs(mix(trim_d, RIB, 0.40), 5, 0.02, 0.06, 0.98, 0.94, 0.018)
    t.hatch(0.02, 0.02, 0.98, 0.10, trim_deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.02, 0.90, 0.98, 0.99, trim_deep, 8, 0.08, -0.7, 1.15)
    t.wear(trim_l, 3, 1.3)


def paint_lantern(t, col, rng):
    frame = WOOD_D
    f_light = mix(frame, (150, 130, 110), 0.42)
    f_dark = mix(frame, (10, 8, 6), 0.50)
    f_deep = mix(frame, (4, 4, 4), 0.56)
    lens_l = mix(col, (255, 244, 206), 0.52)
    lens_d = mix(col, RIB, 0.50)
    bands_v(t, col, rng, lens_l, lens_d)
    # dark iron frame border (#43332A)
    t.rect(0.0, 0.0, 1.0, 0.14, frame)
    t.rect(0.0, 0.86, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 0.14, 1.0, frame)
    t.rect(0.86, 0.0, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 1.0, 0.05, f_light)
    t.rect(0.0, 0.0, 0.05, 1.0, f_light)
    t.rect(0.0, 0.95, 1.0, 1.0, f_dark)
    t.rect(0.95, 0.0, 1.0, 1.0, f_dark)
    # warm lens panes (#D6C3A3 lens paint, no emission)
    for (a0, b0, a1, b1) in ((0.18, 0.18, 0.48, 0.48), (0.52, 0.18, 0.82, 0.48),
                             (0.18, 0.52, 0.48, 0.82), (0.52, 0.52, 0.82, 0.82)):
        t.rect(a0, b0, a1, b1, col)
        h = b1 - b0
        t.rect(a0, b0, a1, b0 + h * 0.34, lens_l)
        t.rect(a0, b0 + h * 0.68, a1, b1, lens_d)
        t.line([(a0 + 0.04, b1 - h * 0.16), (a0 + 0.16, b0 + h * 0.16)], mix(lens_l, (255, 252, 236), 0.44), 1.6)
        for (p, q) in (((a0, b0), (a1, b0)), ((a0, b1), (a1, b1)), ((a0, b0), (a0, b1)), ((a1, b0), (a1, b1))):
            t.line([p, q], f_deep, 1.5)
    t.rect(0.48, 0.14, 0.52, 0.86, frame)
    t.rect(0.14, 0.48, 0.86, 0.52, frame)
    for (a, b) in (((0.14, 0.14), (0.86, 0.14)), ((0.14, 0.86), (0.86, 0.86)), ((0.14, 0.14), (0.14, 0.86)),
                   ((0.86, 0.14), (0.86, 0.86)), ((0.48, 0.14), (0.48, 0.86)), ((0.52, 0.14), (0.52, 0.86)),
                   ((0.14, 0.48), (0.86, 0.48)), ((0.14, 0.52), (0.86, 0.52))):
        t.line([a, b], f_deep, 1.6)
    # top cap and hanging bracket
    t.rect(0.0, 0.0, 1.0, 0.06, mix(frame, f_light, 0.34))
    t.rect(0.42, 0.0, 0.58, 0.06, f_light)
    t.blobs(mix(lens_d, RIB, 0.40), 5, 0.16, 0.16, 0.84, 0.84, 0.020)
    t.hatch(0.02, 0.02, 0.98, 0.12, f_deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.02, 0.88, 0.98, 0.99, f_deep, 8, 0.08, -0.7, 1.15)
    t.hatch(0.16, 0.54, 0.46, 0.80, mix(lens_d, RIB, 0.50), 4, 0.07, -0.8, 1.0)
    t.hatch(0.54, 0.54, 0.84, 0.80, mix(lens_d, RIB, 0.50), 4, 0.07, -0.8, 1.0)
    t.wear(f_light, 3, 1.3)


def paint_plaque(t, col, rng):
    light = mix(col, (252, 242, 222), 0.44)
    dark = mix(col, RIB, 0.66)
    deep = mix(RIB, STONE_D, 0.56)
    bands_v(t, col, rng, light, dark)
    # blank stone name plaque: edge border (#A8946F), stone mottling, NO lettering
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, RIB, 0.44))
    t.rect(0.0, 0.90, 1.0, 1.0, mix(col, RIB, 0.44))
    t.rect(0.0, 0.0, 0.06, 1.0, mix(col, RIB, 0.44))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(col, RIB, 0.44))
    t.rect(0.0, 0.0, 1.0, 0.035, mix(light, (255, 250, 236), 0.34))
    t.rect(0.0, 0.0, 0.025, 1.0, mix(light, (255, 250, 236), 0.34))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.rect(0.975, 0.0, 1.0, 1.0, deep)
    for (a, b) in (((0.06, 0.10), (0.94, 0.10)), ((0.06, 0.90), (0.94, 0.90)), ((0.06, 0.10), (0.06, 0.90)),
                   ((0.94, 0.10), (0.94, 0.90))):
        t.line([a, b], deep, 1.8)
    t.line([(0.06, 0.10), (0.94, 0.10)], mix(col, light, 0.42), 0.9)
    t.line([(0.06, 0.10), (0.06, 0.90)], mix(col, light, 0.42), 0.9)
    # blank inner field: soft stone mottling only
    for _ in range(10):
        cu = rng.uniform(0.12, 0.88)
        cv = rng.uniform(0.16, 0.84)
        ru = rng.uniform(0.04, 0.09)
        t.ell(cu, cv, ru, ru * 0.50, mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.16, 0.36)))
    for u in (0.14, 0.86):
        nail(t, u, 0.14, deep, mix(light, (255, 250, 236), 0.42), 0.012, 0.012)
        nail(t, u, 0.86, deep, mix(light, (255, 250, 236), 0.42), 0.012, 0.012)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.40, 0.026)
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.14, 0.86)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 250, 236), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.36, 0.97, 0.66, deep, 7, 0.08, 0.72, 1.05)
    t.wear(light, 3, 1.4)


def _win_boarded(t, col, rng):
    light = mix(col, (214, 176, 136), 0.42)
    dark = mix(col, WOOD_D, 0.64)
    deep = mix(WOOD_D, (10, 8, 6), 0.44)
    trim = CREAM
    trim_l = mix(CREAM, (252, 246, 232), 0.42)
    trim_d = mix(CREAM, RIB, 0.50)
    trim_deep = mix(RIB, STONE_D, 0.50)
    bands_v(t, col, rng, light, dark)
    # cream trim frame (#D6C3A3)
    t.rect(0.0, 0.0, 1.0, 0.08, trim)
    t.rect(0.0, 0.92, 1.0, 1.0, trim)
    t.rect(0.0, 0.0, 0.08, 1.0, trim)
    t.rect(0.92, 0.0, 1.0, 1.0, trim)
    t.rect(0.0, 0.0, 1.0, 0.03, trim_l)
    t.rect(0.0, 0.0, 0.03, 1.0, trim_l)
    t.rect(0.0, 0.97, 1.0, 1.0, trim_d)
    t.rect(0.97, 0.0, 1.0, 1.0, trim_d)
    # dark window recess behind the boards
    t.rect(0.08, 0.08, 0.92, 0.92, mix(GLASS, (16, 20, 26), 0.50))
    # horizontal boards (#6A5040) with gaps
    nb = 6
    for k in range(nb):
        v0 = 0.10 + 0.80 * k / float(nb)
        v1 = 0.10 + 0.80 * (k + 1) / float(nb)
        h = v1 - v0
        rt = mix(col, light if k % 2 == 0 else dark, rng.uniform(0.10, 0.24))
        t.rect(0.10, v0 + 0.006, 0.90, v1 - 0.006, rt)
        t.rect(0.10, v0 + 0.006, 0.90, v0 + 0.006 + h * 0.26, mix(rt, light, 0.40))
        t.rect(0.10, v1 - 0.006 - h * 0.18, 0.90, v1 - 0.006, mix(rt, dark, 0.40))
        t.line([(0.10, v1), (0.90, v1)], deep, 1.8)
        t.line([(0.10, v0 + 0.006), (0.90, v0 + 0.006)], mix(rt, light, 0.46), 0.9)
        grain_h(t, mix(rt, dark, 0.10), mix(rt, light, 0.5), deep, rng, 3, 0.12, 0.88, v0 + 0.01, v1 - 0.01)
        for u in (0.16, 0.84):
            nail(t, u, (v0 + v1) * 0.5, deep, mix(IRON, (232, 238, 244), 0.42), 0.010, 0.014)
    # X braces (#43332A) across the boards
    for (p, q) in (((0.12, 0.14), (0.88, 0.86)), ((0.88, 0.14), (0.12, 0.86))):
        du, dv = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(du, dv)
        nu, nv = -dv / ln * 0.035, du / ln * 0.035
        t.poly([(p[0] + nu, p[1] + nv), (q[0] + nu, q[1] + nv), (q[0] - nu, q[1] - nv),
                (p[0] - nu, p[1] - nv)], WOOD_D)
        t.line([(p[0] + nu, p[1] + nv), (q[0] + nu, q[1] + nv)], deep, 1.8)
        t.line([(p[0] - nu, p[1] - nv), (q[0] - nu, q[1] - nv)], deep, 1.8)
        t.line([(p[0] + nu * 0.4, p[1] + nv * 0.4), (q[0] + nu * 0.4, q[1] + nv * 0.4)], mix(WOOD_D, WOOD, 0.42), 1.1)
        nail(t, p[0], p[1], deep, mix(IRON, (232, 238, 244), 0.42), 0.012, 0.016)
        nail(t, q[0], q[1], deep, mix(IRON, (232, 238, 244), 0.42), 0.012, 0.016)
    # frame edges, sill, scuffs, hatch
    for (a, b) in (((0.08, 0.08), (0.92, 0.08)), ((0.08, 0.92), (0.92, 0.92)), ((0.08, 0.08), (0.08, 0.92)),
                   ((0.92, 0.08), (0.92, 0.92))):
        t.line([a, b], trim_deep, 1.7)
    t.rect(0.0, 0.92, 1.0, 0.96, mix(trim_d, trim_deep, 0.30))
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.80, 0.96, 0.99, 0.024)
    t.blobs(mix(col, light, 0.46), 8, 0.06, 0.06, 0.94, 0.40, 0.022)
    t.blobs(mix(trim_d, RIB, 0.40), 5, 0.02, 0.06, 0.98, 0.94, 0.016)
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.12, 0.88, vertical=False)
    t.hatch(0.03, 0.03, 0.97, 0.12, trim_deep, 6, 0.07, -0.5, 1.05)
    t.hatch(0.03, 0.86, 0.97, 0.99, deep, 9, 0.08, -0.7, 1.2)
    t.hatch(0.10, 0.14, 0.90, 0.86, deep, 8, 0.07, -0.8, 1.0)
    t.wear(trim_l, 3, 1.3)


def paint_win_front(t, col, rng):
    _win_boarded(t, col, rng)


def paint_win_side_boarded(t, col, rng):
    _win_boarded(t, col, rng)


def paint_win_side_glass(t, col, rng):
    trim = CREAM
    trim_l = mix(trim, (252, 246, 232), 0.42)
    trim_d = mix(trim, RIB, 0.50)
    trim_deep = mix(RIB, STONE_D, 0.50)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    gdeep = mix(GLASS, (10, 14, 20), 0.55)
    bands_v(t, col, rng, gl, gd)
    # 2x2 sepia glass panes with reflections
    for (a0, b0, a1, b1) in ((0.10, 0.10, 0.48, 0.48), (0.52, 0.10, 0.90, 0.48),
                             (0.10, 0.52, 0.48, 0.90), (0.52, 0.52, 0.90, 0.90)):
        t.rect(a0, b0, a1, b1, col)
        h = b1 - b0
        t.rect(a0, b0, a1, b0 + h * 0.30, gl)
        t.rect(a0, b0 + h * 0.66, a1, b1, gd)
        t.line([(a0 + 0.05, b1 - h * 0.14), (a0 + 0.20, b0 + h * 0.16)], mix(GLASS, (176, 196, 210), 0.45), 1.8)
        t.line([(a0 + 0.24, b1 - h * 0.14), (a0 + 0.34, b0 + h * 0.16)], mix(GLASS, (160, 180, 196), 0.35), 1.2)
        t.hatch(a0 + 0.03, b0 + h * 0.68, a1 - 0.03, b1 - 0.02, gdeep, 4, 0.08, -0.85, 1.1)
        t.hatch(a0 + 0.03, b0 + 0.02, a1 - 0.03, b0 + h * 0.24, mix(gl, (210, 224, 234), 0.30), 2, 0.07, -0.6, 1.0)
        for (p, q) in (((a0, b0), (a1, b0)), ((a0, b1), (a1, b1)), ((a0, b0), (a0, b1)), ((a1, b0), (a1, b1))):
            t.line([p, q], trim_deep, 1.6)
    # cream trim frame (#D6C3A3), muntins and sill
    t.rect(0.0, 0.0, 1.0, 0.10, trim)
    t.rect(0.0, 0.90, 1.0, 1.0, trim)
    t.rect(0.0, 0.0, 0.10, 1.0, trim)
    t.rect(0.90, 0.0, 1.0, 1.0, trim)
    t.rect(0.0, 0.0, 1.0, 0.035, trim_l)
    t.rect(0.0, 0.0, 0.035, 1.0, trim_l)
    t.rect(0.0, 0.965, 1.0, 1.0, trim_d)
    t.rect(0.965, 0.0, 1.0, 1.0, trim_d)
    t.rect(0.48, 0.10, 0.52, 0.90, trim)
    t.rect(0.10, 0.48, 0.90, 0.52, trim)
    for (a, b) in (((0.10, 0.10), (0.90, 0.10)), ((0.10, 0.90), (0.90, 0.90)), ((0.10, 0.10), (0.10, 0.90)),
                   ((0.90, 0.10), (0.90, 0.90)), ((0.48, 0.10), (0.48, 0.90)), ((0.52, 0.10), (0.52, 0.90)),
                   ((0.10, 0.48), (0.90, 0.48)), ((0.10, 0.52), (0.90, 0.52))):
        t.line([a, b], trim_deep, 1.6)
    t.rect(0.0, 0.90, 1.0, 0.94, mix(trim_d, trim_deep, 0.30))
    t.blobs(mix(trim_d, trim_deep, 0.40), 6, 0.04, 0.88, 0.96, 0.99, 0.020)
    t.blobs(mix(trim_d, trim_deep, 0.40), 6, 0.04, 0.02, 0.96, 0.10, 0.020)
    t.hatch(0.02, 0.02, 0.98, 0.10, trim_deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.02, 0.90, 0.98, 0.99, trim_deep, 8, 0.08, -0.7, 1.15)
    t.wear(trim_l, 3, 1.3)


def paint_door_side(t, col, rng):
    light = mix(col, SAGE, 0.72)
    light_l = mix(SAGE, (176, 184, 132), 0.44)
    dark = mix(col, (16, 20, 12), 0.46)
    deep = mix(col, (8, 10, 6), 0.56)
    brass_l = mix(BRASS, (246, 232, 170), 0.46)
    brass_d = mix(BRASS, (92, 70, 26), 0.52)
    bands_v(t, col, rng, light, dark)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.24))
    t.rect(0.0, 0.0, 1.0, 0.03, light_l)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(col, dark, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.08, 1.0, mix(col, light, 0.20))
    t.rect(0.92, 0.0, 1.0, 1.0, mix(col, dark, 0.30))
    for (v0, v1) in ((0.12, 0.46), (0.54, 0.88)):
        t.rect(0.14, v0, 0.86, v1, mix(col, SAGE, 0.40))
        t.rect(0.16, v0 + 0.02, 0.84, v1 - 0.02, mix(SAGE, light_l, 0.20))
        t.rect(0.16, v0 + 0.02, 0.84, v0 + 0.02 + (v1 - v0) * 0.24, mix(SAGE, light_l, 0.42))
        t.rect(0.16, v1 - 0.02 - (v1 - v0) * 0.18, 0.84, v1 - 0.02, mix(SAGE, dark, 0.40))
        for (a, b) in (((0.14, v0), (0.86, v0)), ((0.14, v1), (0.86, v1)), ((0.14, v0), (0.14, v1)),
                       ((0.86, v0), (0.86, v1))):
            t.line([a, b], deep, 1.7)
        t.line([(0.16, v0 + 0.02), (0.84, v0 + 0.02)], mix(SAGE, light_l, 0.50), 0.9)
    t.rect(0.84, 0.47, 0.90, 0.55, BRASS)
    t.rect(0.84, 0.47, 0.90, 0.495, brass_l)
    t.rect(0.84, 0.53, 0.90, 0.55, brass_d)
    t.line([(0.84, 0.47), (0.90, 0.47), (0.90, 0.55), (0.84, 0.55), (0.84, 0.47)], deep, 1.4)
    t.ell(0.87, 0.51, 0.018, 0.020, deep)
    t.ell(0.865, 0.505, 0.008, 0.009, brass_l)
    for vv in (0.18, 0.50, 0.82):
        t.rect(0.0, vv - 0.035, 0.07, vv + 0.035, IRON)
        t.rect(0.0, vv - 0.035, 0.07, vv - 0.018, mix(IRON, (206, 216, 224), 0.42))
        t.line([(0.0, vv + 0.035), (0.07, vv + 0.035)], deep, 1.4)
        nail(t, 0.035, vv, deep, mix(IRON, (220, 228, 234), 0.42), 0.010, 0.012)
    t.rect(0.10, 0.90, 0.90, 0.97, mix(dark, deep, 0.30))
    t.rect(0.10, 0.90, 0.90, 0.915, mix(col, light, 0.34))
    t.line([(0.10, 0.90), (0.90, 0.90)], deep, 1.6)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.80, 0.96, 0.99, 0.024)
    t.blobs(mix(col, light, 0.46), 8, 0.06, 0.06, 0.94, 0.40, 0.022)
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.12, 0.88)
    t.hatch(0.03, 0.03, 0.97, 0.12, deep, 6, 0.07, -0.5, 1.05)
    t.hatch(0.03, 0.86, 0.97, 0.99, deep, 9, 0.08, -0.7, 1.2)
    t.hatch(0.10, 0.14, 0.90, 0.86, deep, 8, 0.07, -0.8, 1.0)
    t.wear(light_l, 3, 1.3)


def paint_ramp_slab(t, col, rng):
    light = mix(col, (242, 240, 230), 0.46)
    dark = mix(col, STONE_D, 0.52)
    deep = mix(STONE_D, (26, 22, 18), 0.46)
    bands_v(t, col, rng, light, dark)
    # concrete ramp with stone edge band (#8C7A64) along the outer side
    t.rect(0.0, 0.0, 1.0, 0.10, mix(STONE, col, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.035, mix(STONE, light, 0.34))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.7)
    t.rect(0.90, 0.0, 1.0, 1.0, mix(STONE, col, 0.30))
    t.line([(0.90, 0.0), (0.90, 1.0)], deep, 1.7)
    # expansion joints across the ramp
    for k in range(1, 5):
        v = k / 5.0
        t.line([(0.0, v), (0.90, v)], deep, 1.6)
        t.line([(0.0, v + 0.008), (0.90, v + 0.008)], mix(col, light, 0.36), 0.9)
    for _ in range(7):
        cu = rng.uniform(0.06, 0.86)
        cv = rng.uniform(0.06, 0.94)
        ru = rng.uniform(0.04, 0.08)
        t.ell(cu, cv, ru, ru * 0.50, mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.20, 0.44)))
    cracks(t, rng, deep, 3, 0.06, 0.86, 0.06, 0.94, vertical=False)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.026)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.40, 0.026)
    t.hatch(0.03, 0.03, 0.97, 0.18, mix(light, (255, 250, 236), 0.22), 8, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.76, 0.97, 0.99, deep, 11, 0.10, -0.7, 1.25)
    t.hatch(0.03, 0.34, 0.97, 0.66, mix(dark, deep, 0.40), 7, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.6), 4, 1.4)


def paint_ramp_rail(t, col, rng):
    light = mix(col, (176, 184, 132), 0.44)
    light_l = mix(col, (226, 232, 196), 0.42)
    dark = mix(col, SAGE_D, 0.72)
    deep = mix(SAGE_D, (16, 20, 12), 0.46)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 10)
    t.rect(0.0, 0.0, 1.0, 0.24, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.08, light_l)
    t.line([(0.0, 0.24), (1.0, 0.24)], deep, 1.4)
    t.rect(0.0, 0.74, 1.0, 1.0, mix(dark, deep, 0.34))
    t.line([(0.0, 0.74), (1.0, 0.74)], deep, 1.5)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    # post joints at z -1.5 and 2.7 (u = (z+1.7)/4.6 -> 0.043, 0.957)
    for u in (0.043, 0.957):
        t.rect(max(0.0, u - 0.045), 0.0, min(1.0, u + 0.045), 1.0, mix(col, dark, 0.34))
        t.line([(u + 0.045, 0.0), (u + 0.045, 1.0)], deep, 1.5)
        t.line([(u - 0.045, 0.0), (u - 0.045, 1.0)], deep, 1.5)
        nail(t, u, 0.36, deep, mix(IRON, (232, 238, 244), 0.42), 0.008, 0.014)
        nail(t, u, 0.62, deep, mix(IRON, (232, 238, 244), 0.42), 0.008, 0.014)
    for _ in range(6):
        cu = rng.uniform(0.10, 0.90)
        cv = rng.uniform(0.28, 0.90)
        ru = rng.uniform(0.03, 0.06)
        t.ell(cu, cv, ru, ru * 0.50, mix(RUST, BRICK_D, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.26, mix(BRICK_L, col, 0.30))
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.74, 0.96, 0.99, 0.026)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.34, 0.024)
    cracks(t, rng, deep, 4, 0.06, 0.94, 0.14, 0.86, vertical=False)
    t.hatch(0.03, 0.03, 0.97, 0.24, mix(light_l, (240, 244, 214), 0.22), 9, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.97, 0.98, deep, 11, 0.10, -0.7, 1.25)
    t.wear(light_l, 4, 1.4)


def paint_ramp_post(t, col, rng):
    light = mix(col, (176, 184, 132), 0.44)
    light_l = mix(col, (226, 232, 196), 0.42)
    dark = mix(col, SAGE_D, 0.72)
    deep = mix(SAGE_D, (16, 20, 12), 0.46)
    bands_u(t, col, rng, light, dark)
    t.rect(0.0, 0.0, 0.24, 1.0, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 0.08, 1.0, light_l)
    t.rect(0.72, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.03, light_l)
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.7)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    for v in (0.22, 0.78):
        t.rect(0.0, v - 0.035, 1.0, v + 0.035, mix(col, dark, 0.34))
        t.rect(0.0, v - 0.035, 1.0, v - 0.018, mix(col, light, 0.30))
        t.line([(0.0, v + 0.035), (1.0, v + 0.035)], deep, 1.4)
        nail(t, 0.50, v, deep, mix(IRON, (232, 238, 244), 0.42), 0.010, 0.012)
    for _ in range(5):
        cu = rng.uniform(0.10, 0.90)
        cv = rng.uniform(0.12, 0.88)
        ru = rng.uniform(0.04, 0.08)
        t.ell(cu, cv, ru, ru * 0.50, mix(RUST, BRICK_D, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.26, mix(BRICK_L, col, 0.30))
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.030)
    t.blobs(mix(col, light, 0.46), 7, 0.04, 0.06, 0.96, 0.40, 0.028)
    cracks(t, rng, deep, 2, 0.12, 0.88, 0.12, 0.88)
    t.hatch(0.03, 0.03, 0.97, 0.18, mix(light_l, (240, 244, 214), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.42, 0.97, 0.70, deep, 7, 0.08, 0.72, 1.05)
    t.wear(light_l, 3, 1.4)


def paint_ac_unit(t, col, rng):
    light = mix(col, (232, 238, 244), 0.46)
    dark = mix(col, IRON, 0.72)
    deep = mix(IRON, (18, 22, 26), 0.46)
    bands_v(t, col, rng, light, dark)
    # metal cabinet with louver grille (#56606A) and a fan circle
    t.rect(0.08, 0.10, 0.92, 0.90, mix(col, light, 0.14))
    t.rect(0.08, 0.10, 0.92, 0.16, mix(col, light, 0.34))
    t.rect(0.08, 0.84, 0.92, 0.90, mix(dark, deep, 0.30))
    for (a, b) in (((0.08, 0.10), (0.92, 0.10)), ((0.08, 0.90), (0.92, 0.90)), ((0.08, 0.10), (0.08, 0.90)),
                   ((0.92, 0.10), (0.92, 0.90))):
        t.line([a, b], deep, 1.8)
    # louver slats on the left half
    for k in range(9):
        v = 0.20 + 0.07 * k
        t.line([(0.12, v), (0.50, v)], deep, 1.7)
        t.line([(0.12, v + 0.014), (0.50, v + 0.014)], mix(col, light, 0.42), 1.0)
    # fan grille circle on the right half
    t.ring(0.71, 0.50, 0.17, 0.30, deep, 3.0, 22)
    t.ring(0.71, 0.50, 0.17, 0.30, IRON, 1.8, 22)
    t.ring(0.71, 0.50, 0.10, 0.18, deep, 1.6, 18)
    t.ell(0.71, 0.50, 0.045, 0.08, deep)
    t.ell(0.70, 0.49, 0.022, 0.04, mix(light, (255, 255, 255), 0.42))
    for a in (0.0, 1.047, 2.094, 3.141, 4.188, 5.236):
        t.line([(0.71, 0.50), (0.71 + 0.16 * math.cos(a), 0.50 + 0.28 * math.sin(a))], deep, 1.4)
    # rust patches (#A6512A), hatch
    for _ in range(6):
        cu = rng.uniform(0.10, 0.88)
        cv = rng.uniform(0.14, 0.86)
        ru = rng.uniform(0.03, 0.06)
        t.ell(cu, cv, ru, ru * 0.60, mix(RUST, BRICK_D, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, mix(BRICK_L, col, 0.30))
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.06, 0.96, 0.40, 0.026)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 255, 255), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 11, 0.09, -0.7, 1.25)
    t.hatch(0.10, 0.18, 0.50, 0.82, deep, 8, 0.07, -0.8, 1.05)
    t.wear(light, 3, 1.4)


def paint_bush(t, col, rng):
    light = mix(CANOPY_L, (196, 216, 132), 0.42)
    dark = mix(CANOPY_D, (20, 30, 14), 0.42)
    deep = mix(CANOPY_D, (8, 12, 6), 0.52)
    mid = col
    mid_l = mix(mid, CANOPY_L, 0.45)
    bands_v(t, mid, rng, mix(mid, CANOPY_L, 0.30), dark)
    t.blobs(deep, 16, 0.04, 0.06, 0.96, 0.96, 0.060)
    t.blobs(mix(dark, deep, 0.30), 18, 0.04, 0.06, 0.96, 0.96, 0.050)
    for _ in range(8):
        u = rng.uniform(0.06, 0.80)
        v = rng.uniform(0.05, 0.70)
        pts = [(u, v)]
        for _k in range(4):
            pts.append((min(0.97, pts[-1][0] + rng.uniform(0.03, 0.12)),
                        min(0.97, pts[-1][1] + rng.uniform(0.04, 0.12))))
        t.line(pts, mix(WOOD_D, dark, 0.45), rng.uniform(1.6, 2.4))

    def leaf(cu, cv, ru, rv, c, ang=0.0):
        pts = []
        for k in range(7):
            a = 2.0 * math.pi * k / 6.0 + ang
            rr = 1.0 if k % 2 == 0 else 0.58
            pts.append((cu + ru * rr * math.cos(a), cv + rv * rr * math.sin(a)))
        t.poly(pts, c)
        t.ell(cu - ru * 0.18, cv - rv * 0.18, ru * 0.42, rv * 0.34, mix(c, light, 0.42))

    for layer, n, rr in ((0, 56, 0.058), (1, 64, 0.052), (2, 42, 0.046)):
        for _ in range(n):
            cu = rng.uniform(0.05, 0.95)
            cv = rng.uniform(0.04, 0.95)
            ru = rr * rng.uniform(0.7, 1.35)
            rv = ru * rng.uniform(0.75, 1.0)
            ang = rng.uniform(0.0, 1.2)
            if layer == 0:
                leaf(cu, cv, ru, rv, dark if rng.random() < 0.6 else mix(mid, dark, 0.55), ang)
            elif layer == 1:
                cc = mid if rng.random() < 0.6 else mix(mid, CANOPY_L, 0.45)
                leaf(cu, cv, ru, rv, cc, ang)
                if rng.random() < 0.45:
                    t.line([(cu, cv), (cu + ru * 0.9 * math.cos(ang - 0.5), cv + rv * 0.9 * math.sin(ang - 0.5))],
                           deep, 1.0)
            else:
                cc = light if rng.random() < 0.5 else mid_l
                leaf(cu, cv, ru * 0.85, rv * 0.85, cc, ang)
                if rng.random() < 0.30:
                    t.line([(cu, cv), (cu - ru * 0.8, cv - rv * 0.8)], deep, 1.0)
    for _ in range(7):
        u = rng.uniform(0.08, 0.92)
        v0 = rng.uniform(0.72, 0.90)
        pts = [(u, v0), (u + rng.uniform(-0.04, 0.04), min(0.99, v0 + rng.uniform(0.06, 0.14)))]
        t.line(pts, mix(WOOD_D, dark, 0.30), 1.6)
        leaf(pts[-1][0], pts[-1][1], 0.042, 0.034, mid_l if rng.random() < 0.5 else mid)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.poly([(0, 0.90), (1, 0.90), (1, 0.97), (0, 0.97)], mix(deep, dark, 0.35))
    t.blobs(mix(deep, dark, 0.30), 10, 0.04, 0.86, 0.96, 0.99, 0.036)
    t.blobs(light, 10, 0.05, 0.06, 0.95, 0.54, 0.036)
    t.hatch(0.03, 0.68, 0.97, 0.97, deep, 16, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.06, 0.97, 0.34, mix(light, (224, 240, 180), 0.24), 10, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.30, 0.97, 0.70, deep, 9, 0.08, 0.75, 1.05)
    t.wear(light, 4, 1.4)


D = {
    "Ground_Slab": paint_ground, "Foundation": paint_foundation, "Body": paint_body,
    "Roof": paint_roof, "Roof_Vent": paint_roof_vent,
    "Step_Lower": paint_step, "Step_Upper": paint_step, "Landing": paint_landing,
    "Column_L": paint_column, "Column_R": paint_column, "Pediment": paint_pediment,
    "Door_Leaf_L": paint_door_leaf_l, "Door_Leaf_R": paint_door_leaf_r,
    "Door_Transom": paint_transom, "Door_Lantern": paint_lantern, "Plaque": paint_plaque,
    "Win_Front_L1": paint_win_front, "Win_Front_L2": paint_win_front,
    "Win_Front_R1": paint_win_front, "Win_Front_R2": paint_win_front,
    "Win_Side_PosX_1": paint_win_side_glass, "Win_Side_PosX_2": paint_win_side_glass,
    "Door_Side": paint_door_side, "Ramp_Slab": paint_ramp_slab, "Ramp_Rail": paint_ramp_rail,
    "Ramp_Post_1": paint_ramp_post, "Ramp_Post_2": paint_ramp_post,
    "Win_Side_NegX_1": paint_win_side_boarded, "Win_Side_NegX_2": paint_win_side_glass,
    "AC_Unit": paint_ac_unit, "Bush_Front": paint_bush, "Bush_Rear": paint_bush,
}


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect, rng)
    fn = D.get(name)
    if fn is None:
        raise RuntimeError("no painter for " + name)
    fn(t, col, rng)


def main():
    global IMG
    rng = random.Random(0x11B2A4C7)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 32, len(rects)
    for name in sorted(rects):
        paint_tile(name, rects[name], rng)
    # paint luma floor 40 (no pixel below 40 in the atlas)
    px = IMG.load()
    for yy in range(IMG.height):
        for xx in range(IMG.width):
            r0, g0, b0 = px[xx, yy]
            lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
            if lum < 40.0:
                add = int(math.ceil(40.0 - lum))
                px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
    IMG.save(OUT, optimize=True)
    print("ATLAS_DONE", OUT, IMG.size, "tiles", len(rects), "max_y", max(r[3] for r in rects.values()))


if __name__ == "__main__":
    main()
