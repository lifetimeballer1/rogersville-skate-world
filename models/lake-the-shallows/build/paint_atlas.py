"""# fixpass1-lake-the-shallows-atlas
Hand-painted 1024 px atlas for lake-the-shallows (system Python + PIL).

42 tiles: Ground_Bank, Water_Slab, Dock_Deck, Rowboat_Hull 256 px; Tent_Green,
Tent_Rust, Tarp_Canopy 192 px; Reeds_1, Supply_Crate, Campfire_Tripod 160 px;
Reeds_2..4, Campfire_Ring, Campfire_Logs, Campfire_Pot, Lily_Pads_1,
Fence_Rail_Top/Low, Log_Bench_1..3, Rowboat_Oar 128 px; Shore_Rock_1/2/3,
Lily_Pads_2, Log_Bench_4, Dock_Lantern, Rowboat_Seat_1/2, Tarp_Post_1..4,
Fence_Post_1..3, Dock_Post_1..4 96 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec (per part row); no lettering, crate stencil is a blank
faded rectangle (paint only).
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
                   "lake-the-shallows-paint.png")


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
EARTH = H("#6A5040")
GRASS = H("#6E7048")
GRASS_L = H("#8C8F63")
WATER = H("#4F7C82")
WATER_D = H("#3B4A5A")
SHALLOW = H("#6A5040")
STONE = H("#8C7A64")
SLATE = H("#56606A")
REED = H("#6E7048")
REED_L = H("#8C8F63")
REED_D = H("#4E5434")
SEED = H("#43332A")
WOOD_L = H("#907060")
WOOD = H("#6A5040")
WOOD_D = H("#43332A")
MOSS = H("#5A7830")
LENS = H("#E8A43A")
T_OLIVE = H("#6E7048")
T_OLIVE_D = H("#4E5434")
T_OLIVE_L = H("#8C8F63")
T_RUST = H("#A6512A")
T_RUST_D = H("#6E3320")
T_RUST_L = H("#C97A3F")
TARP = H("#B59E78")
TARP_D = H("#7C6A4E")
TARP_OL = H("#6E7048")
IRON = H("#56606A")
IRON_D = H("#43332A")
EMBER = H("#E8A43A")
LILY = H("#5A7830")
LILY_L = H("#7C9648")
BLOOM = H("#E8E1CF")


# ------------------------------------------------------------------ painters -
def paint_ground(t, col, rng):
    light = mix(EARTH, GRASS_L, 0.42)
    dark = mix(EARTH, (26, 18, 12), 0.46)
    deep = mix(GRASS, (22, 26, 14), 0.52)
    t.fill(jit(EARTH, rng, 5))
    # 3 value bands on the bare earth
    t.poly([(0, 0), (1, 0), (1, 0.30), (0, 0.36)], mix(EARTH, GRASS_L, 0.22))
    t.poly([(0, 0.66), (1, 0.60), (1, 1), (0, 1)], dark)
    # grass cover: big irregular patches with light tops and dark roots
    for _ in range(46):
        cu = rng.uniform(0.02, 0.98)
        cv = rng.uniform(0.06, 0.98)
        ru = rng.uniform(0.05, 0.13)
        rv = rng.uniform(0.03, 0.07)
        t.ell(cu + 0.006, cv + 0.008, ru, rv, deep)
        t.ell(cu, cv, ru, rv, jit(GRASS, rng, 8))
        t.ell(cu - ru * 0.22, cv - rv * 0.24, ru * 0.56, rv * 0.50, mix(GRASS, GRASS_L, rng.uniform(0.45, 0.75)))
    # campsite clearings (trampled earth) around fire, tents, tarp, crate, dock landing
    for (cu, cv, ru, rv) in ((0.567, 0.225, 0.075, 0.060), (0.233, 0.40, 0.075, 0.045),
                             (0.433, 0.45, 0.060, 0.040), (0.733, 0.575, 0.075, 0.048),
                             (0.339, 0.7375, 0.035, 0.028), (0.39, 0.055, 0.085, 0.035)):
        t.ell(cu + 0.008, cv + 0.006, ru * 1.08, rv * 1.12, deep)
        t.ell(cu, cv, ru, rv, mix(EARTH, GRASS_L, 0.30))
        t.ell(cu - ru * 0.18, cv - rv * 0.20, ru * 0.62, rv * 0.60, mix(EARTH, GRASS_L, 0.48))
        t.hatch(cu - ru * 0.7, cv - rv * 0.5, cu + ru * 0.7, cv + rv * 0.5, deep, 5, 0.06, -0.4, 1.0)
    # worn path from the dock landing (u 0.39, v 0.05) to the fire ring
    pts = [(0.39, 0.09), (0.43, 0.14), (0.50, 0.19), (0.55, 0.21)]
    for i in range(len(pts) - 1):
        t.line([pts[i], pts[i + 1]], mix(EARTH, GRASS_L, 0.45), 3.2)
        t.line([pts[i], pts[i + 1]], mix(EARTH, GRASS_L, 0.62), 1.3)
    # path to the tents and to the tarp lean-to
    for seg in (((0.53, 0.24), (0.47, 0.33), (0.43, 0.42)), ((0.60, 0.24), (0.67, 0.38), (0.72, 0.52)),
                ((0.44, 0.47), (0.39, 0.58), (0.34, 0.70))):
        for i in range(len(seg) - 1):
            t.line([seg[i], seg[i + 1]], mix(EARTH, GRASS_L, 0.40), 2.6)
    # fence line wear along v ~0.95 from u 0.52 to u 0.85
    t.line([(0.52, 0.948), (0.85, 0.948)], mix(EARTH, GRASS_L, 0.34), 2.4)
    # wet muddy shoreline strip at v=0 (z=-1, the bank edge)
    t.rect(0.0, 0.0, 1.0, 0.045, mix(EARTH, (20, 16, 10), 0.42))
    t.poly([(0, 0.045), (0.18, 0.065), (0.38, 0.050), (0.60, 0.070), (0.82, 0.052), (1, 0.062),
            (1, 0.10), (0, 0.095)], mix(EARTH, GRASS_L, 0.24))
    t.rect(0.0, 0.0, 1.0, 0.016, mix(EARTH, WATER_D, 0.36))
    # pebbles, tufts, reeds bases near the two reed corners
    t.blobs(mix(STONE, (230, 222, 204), 0.40), 14, 0.04, 0.08, 0.96, 0.96, 0.018)
    t.blobs(mix(STONE, SLATE, 0.45), 16, 0.04, 0.08, 0.96, 0.96, 0.016)
    t.blobs(mix(GRASS_L, (206, 208, 150), 0.36), 22, 0.03, 0.08, 0.97, 0.96, 0.022)
    t.blobs(deep, 18, 0.03, 0.08, 0.97, 0.97, 0.024)
    # hatch on the dark bands and edges
    t.hatch(0.03, 0.05, 0.97, 0.20, deep, 12, 0.08, -0.65, 1.15)
    t.hatch(0.03, 0.72, 0.97, 0.98, deep, 16, 0.09, -0.70, 1.25)
    t.hatch(0.03, 0.30, 0.97, 0.66, dark, 11, 0.08, 0.72, 1.05)
    t.hatch(0.03, 0.02, 0.97, 0.07, deep, 10, 0.07, -0.5, 1.1)
    t.wear(mix(GRASS, GRASS_L, 0.5), 5, 1.5)


def paint_water(t, col, rng):
    light = mix(WATER, (160, 208, 210), 0.42)
    dark = mix(WATER, WATER_D, 0.68)
    deep = mix(WATER_D, (14, 22, 30), 0.48)
    shallow_l = mix(SHALLOW, GRASS_L, 0.30)
    bands_v(t, col, rng, light, dark)
    # deeper water at v=0 (far lake, z=-7) and the muddy shallows band at v>0.84 (bank edge z=-1)
    t.rect(0.0, 0.0, 1.0, 0.15, mix(dark, deep, 0.30))
    t.rect(0.0, 0.84, 1.0, 1.0, mix(SHALLOW, WATER, 0.42))
    t.poly([(0, 0.80), (0.16, 0.86), (0.34, 0.82), (0.52, 0.87), (0.70, 0.82), (0.86, 0.86), (1, 0.81),
            (1, 1), (0, 1)], mix(SHALLOW, col, 0.30))
    t.rect(0.0, 0.95, 1.0, 1.0, mix(SHALLOW, (28, 20, 14), 0.36))
    # ripples: long wavy strokes across u in alternating light and dark
    for k in range(22):
        v = 0.06 + 0.80 * (k + rng.uniform(0.1, 0.9)) / 22.0
        u = rng.uniform(0.0, 0.55)
        ln = rng.uniform(0.22, 0.44)
        pts = [(u, v)]
        for s in range(1, 5):
            pts.append((u + ln * s / 4.0, v + rng.uniform(-0.018, 0.018)))
        cc = light if k % 2 == 0 else dark
        t.line(pts, mix(cc, col, 0.20), rng.uniform(1.8, 3.4))
        if k % 2 == 0:
            t.line([(pts[1][0], pts[1][1] - 0.012), (pts[3][0], pts[3][1] - 0.012)],
                   mix(light, (226, 244, 244), 0.40), 1.1)
    # shallow ripple bands near the bank and mud strokes
    for k in range(8):
        v = 0.86 + 0.12 * (k + rng.uniform(0.1, 0.9)) / 8.0
        u = rng.uniform(0.0, 0.6)
        t.line([(u, v), (u + rng.uniform(0.16, 0.34), v + rng.uniform(-0.012, 0.012))],
               shallow_l if k % 2 else mix(SHALLOW, WATER, 0.55), 2.2)
    # dark shadow under the dock (x -3.3..-0.7 -> u 0.317..0.461, full z) and the boat (u 0.115..0.227, v 0.22..0.74)
    t.rect(0.325, 0.02, 0.455, 0.98, mix(dark, deep, 0.25))
    for k in range(9):
        vv = 0.06 + 0.11 * k
        t.line([(0.332, vv), (0.448, vv + rng.uniform(-0.012, 0.012))], deep, 2.0)
    t.ell(0.171, 0.47, 0.055, 0.24, mix(dark, deep, 0.30))
    t.ell(0.171, 0.47, 0.032, 0.17, mix(WATER_D, (10, 16, 24), 0.45))
    # pearly glints on the light band
    t.blobs(mix(light, (236, 246, 244), 0.42), 14, 0.04, 0.18, 0.96, 0.62, 0.024)
    t.blobs(mix(dark, deep, 0.30), 16, 0.04, 0.04, 0.96, 0.80, 0.026)
    t.hatch(0.03, 0.02, 0.97, 0.16, deep, 12, 0.09, -0.55, 1.2)
    t.hatch(0.03, 0.84, 0.97, 0.99, mix(SHALLOW, (22, 16, 10), 0.45), 12, 0.08, -0.6, 1.2)
    t.hatch(0.03, 0.34, 0.31, 0.60, deep, 5, 0.08, -0.6, 1.1)
    t.wear(light, 4, 1.4)


def _rock(t, col, rng, tint):
    light = mix(col, (232, 220, 198), 0.42)
    dark = mix(col, SLATE, 0.68)
    deep = mix(SLATE, (16, 20, 24), 0.46)
    bands_v(t, col, rng, light, dark)
    # angular facets: light upper-left planes, dark lower-right planes
    for _ in range(5):
        cu = rng.uniform(0.14, 0.80)
        cv = rng.uniform(0.14, 0.62)
        w = rng.uniform(0.16, 0.34)
        h = rng.uniform(0.14, 0.28)
        t.poly([(cu, cv), (cu + w, cv + h * 0.18), (cu + w * 0.72, cv + h * 0.80), (cu - w * 0.10, cv + h * 0.62)],
               mix(col, light, rng.uniform(0.30, 0.62)))
        t.poly([(cu + w * 0.72, cv + h * 0.80), (cu + w, cv + h * 0.18), (cu + w * 0.92, cv + h * 1.10),
                (cu + w * 0.50, cv + h * 1.28)], mix(col, dark, rng.uniform(0.30, 0.58)))
        t.line([(cu, cv), (cu + w, cv + h * 0.18), (cu + w * 0.72, cv + h * 0.80)], deep, 1.4)
    # damp base band, moss-free per spec; slate chips and cracks
    t.rect(0.0, 0.82, 1.0, 1.0, mix(dark, deep, 0.28))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.blobs(mix(SLATE, (24, 28, 32), 0.30), 8, 0.04, 0.76, 0.96, 0.99, 0.032)
    t.blobs(mix(col, light, 0.50), 9, 0.04, 0.06, 0.96, 0.44, 0.028)
    t.blobs(mix(dark, deep, 0.30), 8, 0.04, 0.40, 0.96, 0.80, 0.026)
    cracks(t, rng, deep, 2, 0.12, 0.88, 0.14, 0.82)
    t.hatch(0.03, 0.04, 0.97, 0.24, mix(light, (255, 250, 238), 0.22), 9, 0.08, -0.5, 1.1)
    t.hatch(0.03, 0.74, 0.97, 0.99, deep, 13, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.36, 0.97, 0.62, deep, 7, 0.07, 0.72, 1.05)
    t.wear(light, 4, 1.4)


def paint_rock1(t, col, rng):
    _rock(t, col, rng, 0.0)


def paint_rock2(t, col, rng):
    _rock(t, col, rng, 1.0)


def paint_rock3(t, col, rng):
    _rock(t, col, rng, 2.0)


def _reeds(t, col, rng, seeds, warm):
    light = mix(col, REED_L, 0.72)
    dark = mix(col, REED_D, 0.66)
    deep = mix(REED_D, (18, 24, 14), 0.50)
    t.fill(jit(mix(col, dark, 0.30), rng, 5))
    # 3 value bands: light blades upper-left, dark roots lower-right
    t.poly([(0, 0), (0.62, 0), (0.44, 1), (0, 1)], mix(col, light, 0.22))
    t.poly([(0.58, 0), (1, 0), (1, 1), (0.42, 1)], mix(dark, deep, 0.34))
    # deep inner clump shadow at the base
    t.poly([(0.04, 0.62), (0.96, 0.58), (0.98, 1.0), (0.02, 1.0)], deep)
    # blades: tapered vertical strokes from the base up
    for k in range(46):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.08, 0.46)
        lean = rng.uniform(-0.10, 0.10)
        w = rng.uniform(0.018, 0.040)
        cc = light if k % 3 == 0 else (col if k % 3 == 1 else mix(col, dark, 0.55))
        pts = [(u - w, 0.99), (u + w, 0.99), (u + w * 0.4 + lean * 0.5, (v0 + 0.99) * 0.5),
               (u + lean, v0)]
        t.poly(pts, jit(cc, rng, 8))
        t.line([(u, 0.99), (u + lean, v0)], mix(cc, deep, 0.42), 1.1)
        if k % 4 == 0:
            t.line([(u - w * 0.4, 0.96), (u + lean - w * 0.3, v0 + 0.05)], mix(cc, light, 0.52), 0.9)
    # cattail seed heads / seed plumes
    ns = 7 if seeds else 6
    for k in range(ns):
        u = rng.uniform(0.10, 0.88)
        lean = rng.uniform(-0.08, 0.08)
        v0 = rng.uniform(0.10, 0.36)
        vt = v0 + rng.uniform(0.22, 0.36)
        # stalk
        t.line([(u, 0.99), (u + lean * 0.5, (v0 + 0.99) * 0.5), (u + lean, v0)], mix(col, dark, 0.30), 2.0)
        if seeds:
            hc = SEED if warm else mix(SEED, col, 0.22)
            hl = mix(SEED, (150, 122, 86), 0.46)
            t.line([(u + lean, v0 + 0.02), (u + lean + rng.uniform(-0.02, 0.02), vt)], hl, 1.6)
            t.ell(u + lean, (v0 + vt) * 0.5, 0.030, (vt - v0) * 0.34, hc)
            t.ell(u + lean - 0.010, (v0 + vt) * 0.5 - 0.02, 0.011, (vt - v0) * 0.18, hl)
            t.line([(u + lean, vt - 0.02), (u + lean + rng.uniform(-0.03, 0.03), vt - 0.09)],
                   mix(REED_L, (222, 222, 170), 0.35), 1.3)
        else:
            hc = mix(REED_L, (208, 208, 150), 0.30)
            t.ell(u + lean, (v0 + vt) * 0.5, 0.024, (vt - v0) * 0.30, hc)
            t.ell(u + lean - 0.008, (v0 + vt) * 0.5 - 0.02, 0.009, (vt - v0) * 0.15,
                  mix(REED_L, (238, 236, 190), 0.40))
    # bent tips and dark pockets
    for _ in range(7):
        u = rng.uniform(0.08, 0.86)
        v = rng.uniform(0.22, 0.60)
        t.line([(u, v), (u + rng.uniform(0.04, 0.12), v - rng.uniform(0.03, 0.08))],
               mix(REED_L, (214, 214, 156), 0.30), 1.5)
    t.blobs(deep, 12, 0.04, 0.56, 0.96, 0.98, 0.040)
    t.blobs(mix(light, (226, 226, 168), 0.34), 8, 0.04, 0.06, 0.96, 0.40, 0.030)
    t.hatch(0.03, 0.02, 0.97, 0.20, deep, 8, 0.08, -0.75, 1.1)
    t.hatch(0.03, 0.72, 0.97, 0.99, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.34, 0.97, 0.58, deep, 8, 0.08, 0.72, 1.05)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)
    t.wear(light, 4, 1.4)


def paint_reeds1(t, col, rng):
    _reeds(t, col, rng, True, True)


def paint_reeds(t, col, rng):
    _reeds(t, col, rng, False, False)


def paint_dock_deck(t, col, rng):
    light = mix(col, (242, 212, 170), 0.42)
    dark = mix(col, WOOD, 0.66)
    deep = mix(WOOD_D, (16, 10, 8), 0.48)
    moss = MOSS
    moss_l = mix(MOSS, (176, 196, 110), 0.42)
    moss_d = mix(MOSS, (26, 38, 18), 0.50)
    bands_v(t, col, rng, light, dark)
    # 16 planks laid across the deck (rings along z): bands across v, seams along u
    nb = 16
    for r in range(nb):
        v0 = r / float(nb)
        v1 = (r + 1) / float(nb)
        h = v1 - v0
        rt = mix(col, light if r % 2 == 0 else dark, rng.uniform(0.10, 0.25))
        t.rect(0.0, v0, 1.0, v1, rt)
        t.rect(0.0, v0, 1.0, v0 + h * 0.30, mix(rt, light, 0.40))
        t.rect(0.0, v1 - h * 0.20, 1.0, v1, mix(rt, dark, 0.44))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
        t.line([(0.0, v0 + 0.006), (1.0, v0 + 0.006)], mix(rt, (255, 240, 214), 0.28), 0.9)
        grain_h(t, mix(rt, dark, 0.10), mix(rt, light, 0.5), deep, rng, 3, 0.04, 0.96, v0, v1)
        nail(t, 0.07, (v0 + v1) * 0.5, deep, mix(SLATE, (232, 238, 244), 0.42), 0.012, 0.010)
        nail(t, 0.93, (v0 + v1) * 0.5, deep, mix(SLATE, (232, 238, 244), 0.42), 0.012, 0.010)
        # one split plank and a lifted end
        if r == 5:
            t.line([(0.28, v0 + h * 0.2), (0.42, v0 + h * 0.6), (0.36, v1 - h * 0.1)], deep, 1.5)
        if r == 11:
            t.rect(0.84, v0 + h * 0.06, 0.985, v1 - h * 0.06, deep)
    # edge beams along both sides
    t.rect(0.0, 0.0, 0.06, 0.04, deep)
    t.rect(0.0, 0.0, 0.055, 1.0, mix(dark, deep, 0.30))
    t.rect(0.945, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))
    t.line([(0.055, 0.0), (0.055, 1.0)], deep, 1.8)
    t.line([(0.945, 0.0), (0.945, 1.0)], deep, 1.8)
    # worn walking line down the middle
    t.ell(0.50, 0.50, 0.17, 0.36, mix(col, light, 0.30))
    t.blobs(mix(col, light, 0.52), 9, 0.40, 0.18, 0.60, 0.82, 0.030)
    # moss along edges, heaviest at the lake end (v<0.14) and the bank end
    t.rect(0.0, 0.86, 1.0, 1.0, mix(moss_d, dark, 0.30))
    t.blobs(moss, 12, 0.02, 0.84, 0.98, 0.99, 0.032)
    t.blobs(moss_l, 6, 0.04, 0.86, 0.96, 0.98, 0.022)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(moss_d, dark, 0.35))
    t.blobs(moss, 10, 0.02, 0.0, 0.98, 0.10, 0.030)
    t.blobs(moss_d, 8, 0.02, 0.86, 0.98, 0.99, 0.028)
    for _ in range(6):
        vv = rng.uniform(0.10, 0.80)
        side = rng.choice([0.03, 0.97])
        t.ell(side, vv, rng.uniform(0.02, 0.045), rng.uniform(0.035, 0.07), moss_d)
        t.ell(side, vv - 0.01, rng.uniform(0.012, 0.026), rng.uniform(0.02, 0.04), moss)
        t.ell(side - 0.006, vv - 0.02, 0.010, 0.016, moss_l)
    t.blobs(mix(dark, deep, 0.36), 10, 0.04, 0.04, 0.96, 0.98, 0.026)
    cracks(t, rng, deep, 4, 0.08, 0.92, 0.06, 0.92, vertical=False)
    t.hatch(0.03, 0.02, 0.97, 0.14, deep, 10, 0.09, -0.6, 1.2)
    t.hatch(0.03, 0.86, 0.97, 0.99, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.04, 0.16, 0.96, 0.40, mix(light, (255, 246, 226), 0.22), 8, 0.09, -0.5, 1.1)
    t.wear(light, 4, 1.4)


def _post(t, col, rng, waterline=False, gauge=False):
    light = mix(col, (224, 186, 146), 0.42)
    dark = mix(col, WOOD_D, 0.64)
    deep = mix(WOOD_D, (10, 8, 6), 0.44)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    # lit left edge, shaded right edge and top cut
    t.rect(0.0, 0.0, 0.10, 1.0, mix(col, light, 0.30))
    t.rect(0.90, 0.0, 1.0, 1.0, mix(col, dark, 0.36))
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.022, mix(light, (255, 244, 224), 0.28))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.5)
    if gauge:
        # rope lashing near the top of the pile
        for vv in (0.115, 0.155, 0.195):
            t.rect(0.0, vv, 1.0, vv + 0.028, mix(TARP, col, 0.30))
            t.rect(0.0, vv, 1.0, vv + 0.010, mix(TARP, (240, 232, 210), 0.45))
            t.line([(0.0, vv + 0.028), (1.0, vv + 0.028)], deep, 1.3)
        t.hatch(0.04, 0.10, 0.20, 0.24, deep, 4, 0.05, -0.6, 1.0)
    if waterline:
        # dark wet band below y=0.2 (v > 0.81) and a lighter scum line
        t.rect(0.0, 0.80, 1.0, 1.0, mix(dark, deep, 0.30))
        t.rect(0.0, 0.80, 1.0, 0.825, mix(MOSS, dark, 0.42))
        t.rect(0.0, 0.92, 1.0, 1.0, deep)
        t.blobs(mix(MOSS, dark, 0.40), 5, 0.04, 0.82, 0.96, 0.95, 0.030)
    t.blobs(mix(col, light, 0.48), 6, 0.06, 0.10, 0.94, 0.48, 0.034)
    t.blobs(mix(dark, deep, 0.36), 7, 0.06, 0.56, 0.94, 0.98, 0.034)
    cracks(t, rng, deep, 2, 0.14, 0.86, 0.12, 0.86)
    t.hatch(0.04, 0.06, 0.56, 0.34, mix(light, (255, 246, 230), 0.22), 6, 0.09, -0.55, 1.1)
    t.hatch(0.04, 0.70, 0.96, 0.98, deep, 10, 0.10, -0.7, 1.25)
    t.wear(light, 3, 1.5)


def paint_dock_post(t, col, rng):
    _post(t, col, rng, waterline=True, gauge=False)


def paint_tarp_post(t, col, rng):
    _post(t, col, rng, waterline=False, gauge=False)


def paint_fence_post(t, col, rng):
    _post(t, col, rng, waterline=False, gauge=False)


def paint_dock_lantern(t, col, rng):
    iron = IRON
    iron_l = mix(IRON, (206, 216, 224), 0.42)
    iron_d = mix(IRON, (18, 22, 26), 0.50)
    iron_deep = mix(IRON_D, (8, 8, 8), 0.40)
    lens_l = mix(LENS, (255, 232, 170), 0.52)
    lens_d = mix(LENS, (150, 84, 22), 0.52)
    t.fill(jit(col, rng, 4))
    # 3 value bands on the warm lens: bright centre-left, amber mid, deep amber right
    t.rect(0.0, 0.0, 1.0, 0.11, mix(iron, iron_l, 0.30))       # top cap
    t.rect(0.0, 0.0, 1.0, 0.03, iron_l)
    t.rect(0.0, 0.11, 1.0, 0.27, iron)                         # lid
    t.rect(0.0, 0.11, 1.0, 0.145, iron_l)
    t.rect(0.0, 0.235, 1.0, 0.27, iron_d)
    t.line([(0.0, 0.11), (1.0, 0.11)], iron_deep, 1.8)
    t.line([(0.0, 0.27), (1.0, 0.27)], iron_deep, 1.8)
    # glass body v 0.27..0.74
    t.rect(0.0, 0.27, 1.0, 0.74, mix(LENS, lens_d, 0.25))
    t.rect(0.0, 0.27, 0.72, 0.74, LENS)
    t.rect(0.10, 0.30, 0.46, 0.70, lens_l)
    t.rect(0.16, 0.34, 0.34, 0.66, mix(lens_l, (255, 248, 222), 0.48))
    t.rect(0.72, 0.27, 1.0, 0.74, lens_d)
    # iron cage bars wrap around the 7 sides (drawn at u 0, 0.24, 0.50, 0.76, 1.0)
    for u in (0.0, 0.24, 0.50, 0.76):
        t.rect(u, 0.27, min(1.0, u + 0.055), 0.74, iron)
        t.rect(u, 0.27, min(1.0, u + 0.020), 0.74, iron_l)
        t.line([(min(1.0, u + 0.055), 0.27), (min(1.0, u + 0.055), 0.74)], iron_deep, 1.5)
    t.line([(0.0, 0.27), (1.0, 0.27)], iron_deep, 1.7)
    t.line([(0.0, 0.74), (1.0, 0.74)], iron_deep, 1.7)
    # base, bail handle loop at the top and a flame flicker inside the lens
    t.rect(0.0, 0.74, 1.0, 0.93, iron)
    t.rect(0.0, 0.74, 1.0, 0.78, iron_l)
    t.rect(0.0, 0.88, 1.0, 1.0, iron_d)
    t.rect(0.0, 0.965, 1.0, 1.0, iron_deep)
    t.ring(0.5, 0.055, 0.16, 0.045, iron_deep, 2.2)
    t.ring(0.5, 0.055, 0.16, 0.045, iron, 1.2)
    t.poly([(0.26, 0.50), (0.36, 0.58), (0.42, 0.44), (0.46, 0.60), (0.56, 0.50), (0.50, 0.64),
            (0.30, 0.64)], mix(lens_l, (255, 250, 226), 0.50))
    # rivets, hatch on the iron and warm amber hatch
    for (ru, rv) in ((0.10, 0.19), (0.35, 0.19), (0.62, 0.19), (0.88, 0.19), (0.12, 0.83), (0.40, 0.83),
                     (0.68, 0.83), (0.92, 0.83)):
        t.ell(ru, rv, 0.035, 0.024, iron_deep)
        t.ell(ru - 0.010, rv - 0.008, 0.016, 0.011, iron_l)
    t.blobs(mix(iron_d, iron_deep, 0.30), 5, 0.04, 0.74, 0.96, 0.98, 0.030)
    t.hatch(0.03, 0.74, 0.97, 0.99, iron_deep, 9, 0.08, -0.7, 1.2)
    t.hatch(0.03, 0.12, 0.97, 0.27, iron_deep, 6, 0.07, -0.6, 1.05)
    t.hatch(0.50, 0.30, 0.98, 0.72, mix(lens_d, iron_deep, 0.45), 8, 0.08, -0.75, 1.15)
    t.wear(lens_l, 3, 1.3)


def paint_rowboat_hull(t, col, rng):
    light = mix(col, WOOD_L, 0.62)
    bare = STONE
    bare_l = mix(STONE, (238, 228, 208), 0.42)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (10, 8, 6), 0.46)
    bands_v(t, col, rng, light, dark)
    # weathered grey gunwale/bow band at the top (v < 0.13)
    t.rect(0.0, 0.0, 1.0, 0.13, mix(bare, col, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.05, bare_l)
    t.rect(0.0, 0.11, 1.0, 0.13, deep)
    t.line([(0.0, 0.13), (1.0, 0.13)], deep, 1.8)
    # strakes: 4 clinker planks with light upper edges (v 0.13..0.76)
    ns = 4
    for k in range(ns):
        v0 = 0.13 + 0.63 * k / float(ns)
        v1 = 0.13 + 0.63 * (k + 1) / float(ns)
        h = v1 - v0
        rt = mix(col, light if k % 2 == 0 else dark, rng.uniform(0.08, 0.22))
        t.rect(0.0, v0, 1.0, v1, rt)
        t.rect(0.0, v0, 1.0, v0 + h * 0.26, mix(rt, light, 0.42))
        t.rect(0.0, v1 - h * 0.18, 1.0, v1, mix(rt, dark, 0.44))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.7)
        t.line([(0.0, v0 + 0.006), (1.0, v0 + 0.006)], mix(rt, bare_l, 0.30), 0.9)
        grain_h(t, mix(rt, dark, 0.10), mix(rt, light, 0.5), deep, rng, 4, 0.04, 0.96, v0, v1)
        # rivets / nail rows along each strake
        for u in (0.08, 0.26, 0.44, 0.62, 0.80, 0.94):
            nail(t, u, (v0 + v1) * 0.5, deep, mix(IRON, (232, 238, 244), 0.42), 0.008, 0.012)
    # tarred dark bottom band (v > 0.76, at the waterline) and the keel shadow
    t.rect(0.0, 0.76, 1.0, 1.0, dark)
    t.rect(0.0, 0.76, 1.0, 0.80, mix(dark, light, 0.24))
    t.poly([(0, 0.92), (0.18, 0.95), (0.36, 0.91), (0.55, 0.96), (0.74, 0.91), (0.90, 0.95), (1, 0.92),
            (1, 1), (0, 1)], deep)
    t.rect(0.0, 0.97, 1.0, 1.0, mix(deep, (6, 6, 6), 0.40))
    # scuffed bare patches, with a peel-back highlight
    for (cu, cv, ru, rv) in ((0.22, 0.34, 0.055, 0.045), (0.51, 0.52, 0.070, 0.040), (0.72, 0.30, 0.048, 0.036),
                             (0.40, 0.66, 0.052, 0.030)):
        t.ell(cu, cv, ru, rv, bare)
        t.ell(cu - ru * 0.2, cv - rv * 0.22, ru * 0.6, rv * 0.55, bare_l)
        t.line([(cu + ru, cv - rv), (cu + ru * 1.25, cv - rv * 0.6)], deep, 1.3)
    # bow/stern end shading and a painted mooring rope wale at the bow third
    t.rect(0.0, 0.0, 0.05, 1.0, mix(dark, deep, 0.30))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.15, 0.16, 0.19, 0.74, mix(TARP, col, 0.34))
    t.rect(0.15, 0.16, 0.162, 0.74, mix(TARP, (242, 234, 212), 0.42))
    t.line([(0.19, 0.16), (0.19, 0.74)], deep, 1.4)
    for vv in (0.28, 0.40, 0.52, 0.64):
        t.line([(0.15, vv), (0.19, vv + 0.02)], deep, 1.2)
    t.blobs(mix(dark, deep, 0.34), 9, 0.04, 0.76, 0.96, 0.99, 0.026)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.16, 0.96, 0.54, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.16, 0.92, vertical=False)
    t.hatch(0.03, 0.02, 0.97, 0.12, deep, 8, 0.08, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.97, 0.99, deep, 13, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.36, 0.97, 0.64, deep, 8, 0.08, 0.72, 1.05)
    t.wear(bare_l, 4, 1.4)


def paint_seat(t, col, rng):
    light = mix(col, (246, 222, 186), 0.46)
    dark = mix(col, WOOD, 0.62)
    deep = mix(WOOD, (22, 14, 10), 0.48)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 12)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.34))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.6)
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.36))
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.6)
    t.rect(0.0, 0.0, 0.05, 1.0, mix(col, dark, 0.34))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    # worn seat hollow in the middle and nails at both ends
    t.ell(0.48, 0.52, 0.22, 0.26, mix(col, light, 0.28))
    t.ell(0.46, 0.50, 0.13, 0.16, mix(col, light, 0.44))
    for u in (0.09, 0.91):
        nail(t, u, 0.26, deep, mix(IRON, (232, 238, 244), 0.42), 0.014, 0.020)
        nail(t, u, 0.74, deep, mix(IRON, (232, 238, 244), 0.42), 0.014, 0.020)
    t.blobs(mix(dark, deep, 0.36), 6, 0.04, 0.84, 0.96, 0.99, 0.028)
    t.blobs(mix(col, light, 0.50), 7, 0.06, 0.12, 0.94, 0.48, 0.028)
    cracks(t, rng, deep, 2, 0.12, 0.88, 0.14, 0.86, vertical=False)
    t.hatch(0.03, 0.03, 0.97, 0.24, mix(light, (255, 248, 232), 0.22), 7, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 9, 0.10, -0.7, 1.25)
    t.wear(light, 3, 1.4)


def paint_oar(t, col, rng):
    light = mix(col, (246, 222, 186), 0.46)
    dark = mix(col, WOOD, 0.66)
    deep = mix(WOOD, (20, 12, 8), 0.48)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 10)
    # blade: top-left region (v < 0.56 and u < 0.56) darker and worn; shaft light wood
    t.rect(0.0, 0.0, 0.56, 0.56, mix(WOOD, dark, 0.30))
    t.rect(0.0, 0.0, 0.50, 0.06, mix(WOOD_L, (250, 232, 202), 0.40))
    t.rect(0.0, 0.50, 0.56, 0.56, deep)
    t.line([(0.0, 0.56), (0.56, 0.56)], deep, 1.7)
    t.line([(0.56, 0.0), (0.56, 0.56)], deep, 1.7)
    t.rect(0.52, 0.0, 0.56, 1.0, deep)
    # painted wear stripe down the blade centre (visible on the flat face)
    t.poly([(0.24, 0.04), (0.33, 0.04), (0.36, 0.50), (0.27, 0.50)], mix(WOOD_L, (244, 218, 182), 0.34))
    # leather grip wrap at the handle end (u > 0.90, v > 0.86)
    t.rect(0.90, 0.86, 1.0, 1.0, mix(WOOD_D, WOOD, 0.28))
    for k in range(4):
        t.line([(0.90, 0.86 + 0.035 * k), (1.0, 0.86 + 0.035 * k + 0.03)], deep, 1.4)
    t.rect(0.90, 0.86, 1.0, 0.87, mix(WOOD_L, (236, 208, 170), 0.30))
    # oarlock wear band mid-shaft and water stains
    t.rect(0.56, 0.30, 0.70, 0.36, mix(WOOD_L, (250, 232, 202), 0.40))
    t.line([(0.56, 0.30), (0.70, 0.30)], deep, 1.3)
    t.line([(0.56, 0.36), (0.70, 0.36)], deep, 1.3)
    t.blobs(mix(dark, deep, 0.34), 7, 0.04, 0.80, 0.96, 0.99, 0.030)
    t.blobs(mix(col, light, 0.48), 7, 0.04, 0.06, 0.94, 0.42, 0.028)
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.60, 0.96)
    t.hatch(0.03, 0.02, 0.96, 0.20, mix(light, (255, 248, 232), 0.22), 7, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.82, 0.96, 0.99, deep, 9, 0.10, -0.7, 1.25)
    t.hatch(0.03, 0.36, 0.50, 0.54, deep, 4, 0.08, -0.7, 1.1)
    t.wear(light, 3, 1.4)


def _tent(t, col, rng, darkc, lightc, mid_light):
    light = mix(col, lightc, 0.72)
    dark = mix(col, darkc, 0.68)
    deep = mix(darkc, (14, 12, 10), 0.46)
    bands_v(t, col, rng, light, dark)
    # canvas panels: 4 vertical seams, sag folds and stitch ticks
    for u in (0.2, 0.4, 0.6, 0.8):
        t.line([(u, 0.0), (u + rng.uniform(-0.012, 0.012), 1.0)], mix(col, dark, 0.46), 1.4)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.34), 0.8)
    for k in range(5):
        v = 0.16 + 0.15 * k
        pts = [(0.0, v)]
        for s in range(1, 6):
            pts.append((s / 5.0, v + 0.025 * math.sin(s * 1.7 + k) + rng.uniform(-0.012, 0.012)))
        t.line(pts, mix(col, dark if k % 2 else light, 0.30), 1.3)
    # ridge highlight along the top edge (v < 0.08)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.42))
    t.rect(0.0, 0.0, 1.0, 0.022, mix(light, (250, 244, 226), 0.34))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    # entrance flap in the middle: dark opening with rolled-back lighter flaps
    t.poly([(0.40, 0.30), (0.60, 0.30), (0.615, 0.95), (0.385, 0.95)], mix(dark, deep, 0.42))
    t.poly([(0.40, 0.30), (0.455, 0.32), (0.43, 0.95), (0.385, 0.95)], mix(col, light, 0.36))
    t.poly([(0.60, 0.30), (0.545, 0.32), (0.57, 0.95), (0.615, 0.95)], mix(col, dark, 0.24))
    t.line([(0.40, 0.30), (0.60, 0.30)], deep, 1.9)
    t.line([(0.40, 0.30), (0.385, 0.95)], deep, 1.7)
    t.line([(0.60, 0.30), (0.615, 0.95)], deep, 1.7)
    t.line([(0.50, 0.32), (0.50, 0.94)], deep, 1.3)
    for vv in (0.42, 0.60, 0.78):
        t.ell(0.50, vv, 0.014, 0.016, mix(WOOD_L, col, 0.34))
        t.ell(0.495, vv - 0.006, 0.006, 0.007, mix(WOOD_L, (240, 220, 186), 0.4))
    # tie-back ropes with pegs and a small awning pulled aside
    for (a, b) in (((0.40, 0.34), (0.20, 0.52)), ((0.60, 0.34), (0.80, 0.52)), ((0.12, 0.40), (0.02, 0.93)),
                   ((0.88, 0.40), (0.98, 0.93))):
        t.line([a, b], mix(TARP, col, 0.40), 2.0)
        t.line([a, b], mix(TARP, (238, 228, 204), 0.34), 0.9)
        t.ell(b[0], b[1], 0.018, 0.016, mix(WOOD, deep, 0.40))
    # stitched canvas patches (rectangles with cross stitches)
    for (cu, cv, s) in ((0.17, 0.30, 0.055), (0.76, 0.24, 0.050), (0.28, 0.70, 0.060), (0.80, 0.72, 0.052)):
        pc = mix(col, lightc if rng.random() < 0.5 else mid_light, rng.uniform(0.30, 0.55))
        t.poly([(cu - s, cv - s * 0.7), (cu + s, cv - s * 0.8), (cu + s * 1.05, cv + s * 0.7),
                (cu - s * 0.95, cv + s * 0.8)], pc)
        for q in range(-2, 3):
            t.line([(cu + q * s * 0.4, cv - s * 0.7), (cu + q * s * 0.4, cv + s * 0.7)], deep, 1.0)
        t.line([(cu - s, cv - s * 0.7), (cu + s, cv - s * 0.8)], deep, 1.3)
        t.line([(cu - s * 0.95, cv + s * 0.8), (cu + s * 1.05, cv + s * 0.7)], deep, 1.3)
    # damp mud band along the base (v > 0.92) and grass tufts at the corners
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.36))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.blobs(mix(dark, WOOD, 0.36), 8, 0.04, 0.86, 0.96, 0.99, 0.030)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.08, 0.96, 0.46, 0.028)
    t.blobs(mix(dark, deep, 0.34), 8, 0.04, 0.60, 0.96, 0.94, 0.028)
    t.hatch(0.03, 0.02, 0.97, 0.14, deep, 7, 0.08, -0.5, 1.1)
    t.hatch(0.03, 0.78, 0.97, 0.99, deep, 13, 0.09, -0.7, 1.25)
    t.hatch(0.04, 0.32, 0.38, 0.90, deep, 7, 0.08, -0.8, 1.05)
    t.hatch(0.62, 0.32, 0.97, 0.90, deep, 7, 0.08, 0.72, 1.05)
    t.wear(light, 4, 1.4)


def paint_tent_green(t, col, rng):
    _tent(t, col, rng, T_OLIVE_D, T_OLIVE_L, T_OLIVE_L)


def paint_tent_rust(t, col, rng):
    _tent(t, col, rng, T_RUST_D, T_RUST_L, T_RUST_L)


def paint_tarp(t, col, rng):
    light = mix(col, (244, 230, 202), 0.46)
    dark = mix(col, TARP_D, 0.66)
    deep = mix(TARP_D, (26, 22, 16), 0.46)
    olive = TARP_OL
    olive_l = mix(TARP_OL, (176, 180, 116), 0.42)
    bands_v(t, col, rng, light, dark)
    # canvas panels: seams every 1/6 along u with grommets at the edges
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.0), (u + rng.uniform(-0.01, 0.01), 1.0)], mix(col, dark, 0.48), 1.5)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.36), 0.9)
    for (gu, gv) in ((0.06, 0.08), (0.50, 0.06), (0.94, 0.08), (0.06, 0.92), (0.50, 0.94), (0.94, 0.92)):
        t.ell(gu, gv, 0.028, 0.026, deep)
        t.ell(gu, gv, 0.016, 0.015, mix(SLATE, (210, 214, 218), 0.40))
        t.ell(gu, gv, 0.007, 0.007, deep)
    # sag folds: diagonal light/dark strokes, heavier dark in the middle
    for k in range(6):
        v0 = 0.12 + 0.14 * k
        pts = [(0.0, v0)]
        for s in range(1, 6):
            pts.append((s / 5.0, v0 + 0.10 * s / 5.0 + 0.03 * math.sin(s * 2.0 + k)))
        t.line(pts, mix(col, dark, 0.36), 1.8)
        t.line([(p[0], p[1] - 0.022) for p in pts], mix(col, light, 0.44), 1.0)
    # olive patch stitched over the front-right corner (u > 0.62, v > 0.62) and a small patch
    t.poly([(0.62, 0.64), (0.90, 0.60), (1.0, 0.70), (1.0, 1.0), (0.70, 1.0), (0.60, 0.82)], olive)
    t.poly([(0.62, 0.64), (0.90, 0.60), (0.92, 0.66), (0.64, 0.70)], olive_l)
    t.poly([(0.66, 0.78), (0.92, 0.74), (1.0, 0.80), (0.96, 1.0), (0.74, 1.0)], mix(olive, deep, 0.30))
    t.line([(0.62, 0.64), (0.90, 0.60), (1.0, 0.70), (1.0, 1.0), (0.70, 1.0), (0.60, 0.82), (0.62, 0.64)],
           deep, 1.9)
    for q in range(5):
        t.line([(0.64 + q * 0.07, 0.645 - q * 0.006), (0.66 + q * 0.07, 0.685 - q * 0.006)], deep, 1.1)
    t.poly([(0.14, 0.20), (0.32, 0.17), (0.34, 0.34), (0.16, 0.37)], mix(col, light, 0.42))
    t.line([(0.14, 0.20), (0.32, 0.17), (0.34, 0.34), (0.16, 0.37), (0.14, 0.20)], deep, 1.5)
    # rain streaks, stains and worn thin spots
    for _ in range(7):
        u = rng.uniform(0.05, 0.90)
        t.line([(u, rng.uniform(0.05, 0.30)), (u + rng.uniform(-0.02, 0.02), rng.uniform(0.50, 0.90))],
               mix(col, dark, rng.uniform(0.30, 0.50)), rng.uniform(1.4, 2.4))
    t.blobs(mix(col, light, 0.48), 9, 0.04, 0.06, 0.58, 0.52, 0.030)
    t.blobs(mix(dark, deep, 0.34), 10, 0.04, 0.56, 0.58, 0.98, 0.030)
    t.rect(0.0, 0.0, 1.0, 0.035, mix(col, light, 0.40))
    t.rect(0.0, 0.96, 1.0, 1.0, mix(dark, deep, 0.36))
    t.hatch(0.03, 0.02, 0.58, 0.18, deep, 8, 0.08, -0.5, 1.1)
    t.hatch(0.03, 0.62, 0.58, 0.99, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.66, 0.70, 0.98, 0.99, mix(olive, deep, 0.55), 9, 0.08, -0.7, 1.15)
    t.wear(light, 4, 1.4)


def paint_fire_ring(t, col, rng):
    light = mix(col, (236, 224, 202), 0.42)
    dark = mix(col, SLATE, 0.70)
    deep = mix(SLATE, (14, 18, 22), 0.48)
    ash = mix(SLATE, (150, 146, 138), 0.36)
    t.fill(jit(col, rng, 4))
    # center: ash bed and charcoal in slate tones (top face); perimeter ring of stones
    t.rect(0.20, 0.20, 0.80, 0.80, mix(SLATE, deep, 0.22))
    t.rect(0.26, 0.26, 0.74, 0.74, ash)
    t.blobs(mix(ash, light, 0.36), 9, 0.28, 0.28, 0.72, 0.72, 0.040)
    t.blobs(deep, 12, 0.26, 0.26, 0.74, 0.74, 0.034)
    t.blobs(mix(SLATE, deep, 0.30), 10, 0.24, 0.24, 0.76, 0.76, 0.036)
    t.line([(0.30, 0.34), (0.42, 0.40), (0.50, 0.36)], deep, 1.6)
    t.line([(0.56, 0.62), (0.66, 0.56)], deep, 1.6)
    # ring of stones around the border (u or v outside 0.20)
    stones = []
    for k in range(6):
        p = (k + 0.5) / 6.0
        stones += [(p, 0.10, 0.066, 0.085), (p, 0.90, 0.066, 0.085),
                   (0.10, p, 0.085, 0.066), (0.90, p, 0.085, 0.066)]
    for (cu, cv, ru, rv) in stones:
        t.ell(cu + 0.010, cv + 0.014, ru * 1.06, rv * 1.06, deep)
        sc = mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.10, 0.30))
        t.ell(cu, cv, ru, rv, sc)
        t.ell(cu - ru * 0.22, cv - rv * 0.26, ru * 0.58, rv * 0.48, mix(sc, light, 0.46))
        t.ell(cu + ru * 0.25, cv + rv * 0.30, ru * 0.42, rv * 0.34, mix(sc, dark, 0.46))
    # soot at the inner edge, cracks, hatch
    t.blobs(mix(deep, ash, 0.30), 8, 0.22, 0.22, 0.78, 0.78, 0.026)
    cracks(t, rng, deep, 3, 0.14, 0.86, 0.10, 0.90)
    t.hatch(0.03, 0.03, 0.97, 0.16, deep, 10, 0.08, -0.5, 1.1)
    t.hatch(0.03, 0.84, 0.97, 0.99, deep, 10, 0.08, 0.68, 1.15)
    t.hatch(0.22, 0.30, 0.78, 0.74, deep, 14, 0.08, -0.7, 1.2)
    t.wear(light, 4, 1.4)


def paint_fire_logs(t, col, rng):
    light = mix(col, WOOD, 0.70)
    log_l = mix(WOOD, (214, 174, 132), 0.40)
    dark = mix(col, (18, 12, 8), 0.42)
    deep = mix(col, (8, 6, 4), 0.52)
    ember_l = mix(EMBER, (255, 240, 190), 0.50)
    ember_d = mix(EMBER, (150, 70, 16), 0.50)
    bands_v(t, col, rng, light, dark)
    # two crossed logs in an X across the pile (plan view)
    for (a, b) in (((0.06, 0.10), (0.94, 0.90)), ((0.94, 0.10), (0.06, 0.90))):
        du, dv = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(du, dv)
        nu, nv = -dv / ln * 0.115, du / ln * 0.115
        pts = [(a[0] + nu, a[1] + nv), (b[0] + nu, b[1] + nv), (b[0] - nu, b[1] - nv), (a[0] - nu, a[1] - nv)]
        t.poly(pts, deep)
        pts2 = [(p[0] * 0.94 + 0.03, p[1] * 0.94 + 0.03) for p in pts]
        t.poly(pts2, jit(WOOD, rng, 8))
        # log lit top edge
        t.line([(a[0] + nu * 0.55, a[1] + nv * 0.55), (b[0] + nu * 0.55, b[1] + nv * 0.55)], log_l, 2.4)
        # charred ends and ember crack down the middle
        for (cu, cv) in (a, b):
            t.ell(cu, cv, 0.085, 0.085, deep)
            t.ell(cu, cv, 0.058, 0.058, mix(WOOD, col, 0.30))
            t.ell(cu, cv, 0.030, 0.030, deep)
        mid = ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)
        t.line([(mid[0] - du * 0.20, mid[1] - dv * 0.20), (mid[0] + du * 0.16, mid[1] + dv * 0.16)],
               ember_d, 3.4)
        t.line([(mid[0] - du * 0.16, mid[1] - dv * 0.16), (mid[0] + du * 0.12, mid[1] + dv * 0.12)],
               ember_l, 1.6)
    # glowing embers in the centre and charred bark flecks
    t.ell(0.50, 0.50, 0.10, 0.09, ember_d)
    t.ell(0.49, 0.49, 0.065, 0.055, EMBER)
    t.ell(0.48, 0.48, 0.032, 0.026, ember_l)
    for _ in range(7):
        u = rng.uniform(0.30, 0.72)
        v = rng.uniform(0.30, 0.72)
        t.ell(u, v, rng.uniform(0.012, 0.026), rng.uniform(0.010, 0.020), EMBER if rng.random() < 0.5 else ember_l)
    t.blobs(deep, 12, 0.04, 0.04, 0.96, 0.96, 0.034)
    t.blobs(mix(col, WOOD, 0.36), 7, 0.06, 0.50, 0.94, 0.96, 0.028)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.hatch(0.03, 0.03, 0.97, 0.22, deep, 8, 0.08, -0.55, 1.15)
    t.hatch(0.03, 0.78, 0.97, 0.99, deep, 11, 0.09, -0.7, 1.25)
    t.hatch(0.04, 0.40, 0.96, 0.60, deep, 8, 0.07, 0.72, 1.05)
    t.wear(ember_l, 4, 1.4)


def paint_tripod(t, col, rng):
    light = mix(col, (222, 230, 238), 0.42)
    dark = mix(col, IRON_D, 0.72)
    deep = mix(IRON_D, (8, 6, 6), 0.46)
    bands_v(t, col, rng, light, dark)
    # dark gaps between the three legs (hatched shadow) behind the legs
    t.poly([(0.02, 0.96), (0.30, 0.96), (0.46, 0.04), (0.36, 0.04)], mix(dark, deep, 0.38))
    t.poly([(0.36, 0.96), (0.64, 0.96), (0.52, 0.04), (0.48, 0.04)], mix(dark, deep, 0.30))
    t.poly([(0.70, 0.96), (0.98, 0.96), (0.60, 0.04), (0.52, 0.04)], mix(dark, deep, 0.40))
    # three iron legs converging to the hook at the top (v=0 is the apex)
    for (b0, b1, t0, t1) in ((0.04, 0.24, 0.40, 0.50), (0.38, 0.62, 0.47, 0.53), (0.76, 0.96, 0.50, 0.60)):
        pts = [(b0, 1.0), (b1, 1.0), (t1, 0.03), (t0, 0.03)]
        t.poly(pts, jit(col, rng, 5))
        t.line([(b0 + (t0 - b0) * 0.02, 0.97), (t0, 0.04)], light, 2.0)
        t.line([(b1, 1.0), (t1, 0.03)], deep, 2.0)
    # cross brace, rivets, chain and hook painted at the top centre
    t.rect(0.05, 0.74, 0.95, 0.79, col)
    t.rect(0.05, 0.74, 0.95, 0.752, light)
    t.line([(0.05, 0.79), (0.95, 0.79)], deep, 1.6)
    for u in (0.14, 0.50, 0.86):
        t.ell(u, 0.765, 0.030, 0.022, deep)
        t.ell(u - 0.008, 0.76, 0.014, 0.010, light)
    for k in range(4):
        v = 0.10 + 0.06 * k
        t.ring(0.50, v, 0.026, 0.026, deep, 2.0, 10)
        t.ring(0.50, v, 0.020, 0.020, light, 1.0, 10)
    t.rect(0.0, 0.0, 1.0, 0.055, mix(col, dark, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.02, light)
    t.line([(0.0, 0.055), (1.0, 0.055)], deep, 1.7)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(dark, deep, 0.30))
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.40, 0.96, 0.98, 0.034)
    t.blobs(mix(col, light, 0.46), 7, 0.04, 0.06, 0.96, 0.30, 0.028)
    t.hatch(0.03, 0.02, 0.97, 0.16, deep, 8, 0.08, -0.5, 1.1)
    t.hatch(0.05, 0.60, 0.95, 0.98, deep, 13, 0.09, -0.7, 1.25)
    t.hatch(0.28, 0.06, 0.44, 0.70, deep, 7, 0.08, -0.85, 1.05)
    t.hatch(0.60, 0.06, 0.74, 0.70, deep, 7, 0.08, -0.85, 1.05)
    t.wear(light, 4, 1.4)


def paint_pot(t, col, rng):
    light = mix(col, IRON, 0.62)
    light_l = mix(IRON, (214, 224, 232), 0.42)
    dark = mix(col, (16, 12, 10), 0.42)
    deep = mix(col, (6, 6, 6), 0.50)
    bands_v(t, col, rng, light, dark)
    # rim lip and dark interior hint at the top (v < 0.15)
    t.rect(0.0, 0.0, 1.0, 0.14, IRON)
    t.rect(0.0, 0.0, 1.0, 0.04, light_l)
    t.rect(0.0, 0.10, 1.0, 0.14, deep)
    t.line([(0.0, 0.14), (1.0, 0.14)], deep, 1.9)
    # pot belly: slate sheen on the left, soot on the lower right
    t.rect(0.08, 0.20, 0.34, 0.72, mix(IRON, light_l, 0.28))
    t.rect(0.12, 0.26, 0.24, 0.62, mix(IRON, light_l, 0.46))
    t.rect(0.62, 0.30, 1.0, 1.0, mix(dark, deep, 0.30))
    # bail handle arc and hanger ring painted across the top
    t.line([(0.06, 0.30), (0.10, 0.14), (0.30, 0.05), (0.70, 0.05), (0.90, 0.14), (0.94, 0.30)],
           mix(IRON, (206, 216, 224), 0.30), 2.6)
    t.ring(0.50, 0.035, 0.075, 0.030, IRON, 2.2, 12)
    # rim rivets and a rim band line
    for u in (0.12, 0.34, 0.66, 0.88):
        t.ell(u, 0.075, 0.028, 0.020, deep)
        t.ell(u - 0.008, 0.07, 0.012, 0.009, light_l)
    # soot streaks running down the belly
    for _ in range(6):
        u = rng.uniform(0.20, 0.86)
        v0 = rng.uniform(0.24, 0.44)
        t.line([(u, v0), (u + rng.uniform(-0.03, 0.03), min(0.96, v0 + rng.uniform(0.20, 0.42)))],
               mix(deep, dark, 0.30), rng.uniform(1.4, 2.4))
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.99, 0.034)
    t.blobs(mix(col, light, 0.44), 7, 0.06, 0.18, 0.80, 0.50, 0.028)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.hatch(0.03, 0.16, 0.97, 0.32, deep, 7, 0.08, -0.5, 1.1)
    t.hatch(0.04, 0.70, 0.97, 0.99, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.04, 0.34, 0.34, 0.70, deep, 5, 0.07, -0.8, 1.05)
    t.wear(light_l, 4, 1.4)


def paint_bench(t, col, rng):
    light = mix(col, WOOD_L, 0.78)
    light_l = mix(WOOD_L, (246, 224, 190), 0.40)
    dark = mix(col, (22, 14, 10), 0.46)
    deep = mix(col, (8, 6, 4), 0.52)
    bands_v(t, col, rng, light, dark)
    # planed top face band (v < 0.34) in light wood with long grain
    t.rect(0.0, 0.0, 1.0, 0.34, mix(WOOD_L, col, 0.12))
    t.rect(0.0, 0.0, 1.0, 0.09, light_l)
    t.rect(0.0, 0.28, 1.0, 0.34, mix(WOOD_L, WOOD, 0.42))
    t.line([(0.0, 0.34), (1.0, 0.34)], deep, 1.9)
    grain_h(t, WOOD_L, light_l, WOOD, rng, 8, 0.05, 0.95, 0.03, 0.33)
    grain_h(t, col, light, dark, rng, 10, 0.02, 0.98, 0.36, 0.96)
    # bark: dark plates and mossy flecks on the round back (v 0.34..0.95)
    t.poly([(0.0, 0.38), (0.30, 0.36), (0.60, 0.40), (1.0, 0.37), (1.0, 0.56), (0.64, 0.52),
            (0.30, 0.58), (0.0, 0.54)], mix(col, WOOD, 0.24))
    for _ in range(6):
        cu = rng.uniform(0.08, 0.84)
        cv = rng.uniform(0.42, 0.86)
        w = rng.uniform(0.10, 0.22)
        h = rng.uniform(0.06, 0.12)
        t.poly([(cu, cv), (cu + w, cv + rng.uniform(-0.03, 0.03)), (cu + w * 0.9, cv + h),
                (cu + w * 0.1, cv + h + rng.uniform(-0.02, 0.02))], mix(col, dark, rng.uniform(0.20, 0.44)))
        t.line([(cu, cv), (cu + w, cv + 0.01), (cu + w * 0.9, cv + h)], deep, 1.4)
    # sawn end-grain arcs at both ends (u < 0.08, u > 0.92)
    for base in (0.0, 1.0):
        for k in range(3):
            off = 0.025 + 0.022 * k
            u = off if base == 0.0 else 1.0 - off
            t.line([(u, 0.06), (u, 0.94)], mix(light_l, deep, 0.30 + 0.15 * k), 1.6)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.36))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    # loose strip of bark peeling off and moss in the crease
    t.poly([(0.34, 0.36), (0.52, 0.35), (0.50, 0.42), (0.36, 0.43)], mix(WOOD_L, WOOD, 0.42))
    t.line([(0.34, 0.36), (0.52, 0.35), (0.50, 0.42)], deep, 1.4)
    t.blobs(mix(MOSS, col, 0.42), 5, 0.06, 0.34, 0.94, 0.44, 0.024)
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.66, 0.96, 0.99, 0.030)
    t.blobs(mix(light, light_l, 0.46), 7, 0.06, 0.04, 0.94, 0.30, 0.026)
    cracks(t, rng, deep, 3, 0.10, 0.90, 0.10, 0.90, vertical=False)
    t.hatch(0.03, 0.02, 0.97, 0.12, mix(light_l, (255, 248, 232), 0.22), 7, 0.08, -0.5, 1.1)
    t.hatch(0.03, 0.62, 0.97, 0.99, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.04, 0.40, 0.96, 0.60, deep, 7, 0.08, 0.72, 1.05)
    t.wear(light_l, 4, 1.4)


def paint_crate(t, col, rng):
    light = mix(col, (238, 228, 206), 0.42)
    dark = mix(col, (26, 20, 14), 0.50)
    deep = mix(dark, (8, 6, 4), 0.42)
    light_l = mix(col, (252, 244, 226), 0.46)
    olive = TARP_OL
    olive_l = mix(TARP_OL, (176, 180, 116), 0.42)
    bands_v(t, col, rng, light, dark)
    # horizontal planks with deep gaps
    np_ = 4
    for k in range(np_):
        v0 = 0.10 + 0.80 * k / float(np_)
        v1 = 0.10 + 0.80 * (k + 1) / float(np_)
        h = v1 - v0
        rt = mix(col, light if k % 2 == 0 else dark, rng.uniform(0.10, 0.24))
        t.rect(0.10, v0 + 0.006, 0.90, v1 - 0.006, rt)
        t.rect(0.10, v0 + 0.006, 0.90, v0 + 0.006 + h * 0.26, mix(rt, light, 0.40))
        t.rect(0.10, v1 - 0.006 - h * 0.18, 0.90, v1 - 0.006, mix(rt, dark, 0.40))
        t.line([(0.10, v1), (0.90, v1)], deep, 1.8)
        t.line([(0.10, v0 + 0.006), (0.90, v0 + 0.006)], mix(rt, light_l, 0.30), 0.9)
        grain_h(t, mix(rt, dark, 0.10), mix(rt, light, 0.5), deep, rng, 3, 0.12, 0.88, v0 + 0.01, v1 - 0.01)
        for u in (0.16, 0.84):
            nail(t, u, (v0 + v1) * 0.5, deep, mix(SLATE, (232, 238, 244), 0.42), 0.010, 0.014)
    # frame: corner posts and top/bottom rails
    for (u0, u1) in ((0.0, 0.10), (0.90, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, col)
        t.rect(u0, 0.0, u0 + 0.035, 1.0, light)
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.8)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.20))
    t.rect(0.0, 0.0, 1.0, 0.035, light_l)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(col, dark, 0.26))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.8)
    # diagonal brace
    t.poly([(0.12, 0.80), (0.20, 0.86), (0.86, 0.22), (0.78, 0.16)], mix(col, light, 0.24))
    t.line([(0.12, 0.80), (0.86, 0.22)], deep, 1.6)
    t.line([(0.20, 0.86), (0.78, 0.16)], deep, 1.6)
    t.line([(0.155, 0.80), (0.82, 0.225)], mix(col, light_l, 0.34), 1.0)
    # blank faded stencil rectangle (paint only, no letters or numbers)
    t.poly([(0.28, 0.36), (0.62, 0.34), (0.64, 0.60), (0.27, 0.62)], mix(col, light_l, 0.36))
    t.poly([(0.30, 0.385), (0.60, 0.365), (0.615, 0.575), (0.29, 0.595)], mix(col, light_l, 0.20))
    t.line([(0.28, 0.36), (0.62, 0.34), (0.64, 0.60), (0.27, 0.62), (0.28, 0.36)], mix(dark, col, 0.30), 1.3)
    t.blobs(mix(col, dark, 0.42), 4, 0.31, 0.40, 0.58, 0.56, 0.018)
    # olive tarp corner draped over the top-right (u > 0.60, v < 0.36)
    t.poly([(0.60, 0.0), (1.0, 0.0), (1.0, 0.36), (0.84, 0.30), (0.70, 0.16)], olive)
    t.poly([(0.60, 0.0), (1.0, 0.0), (1.0, 0.06), (0.66, 0.07)], olive_l)
    t.poly([(0.76, 0.16), (1.0, 0.24), (1.0, 0.36), (0.84, 0.30)], mix(olive, deep, 0.32))
    t.line([(0.60, 0.0), (0.70, 0.16), (0.84, 0.30), (1.0, 0.36)], deep, 1.8)
    t.line([(0.70, 0.16), (0.74, 0.02)], mix(olive, deep, 0.40), 1.5)
    t.line([(0.84, 0.30), (0.90, 0.10)], mix(olive, deep, 0.40), 1.5)
    # scuffs, damp base, cracks, hatching
    t.blobs(mix(dark, deep, 0.34), 9, 0.04, 0.74, 0.96, 0.99, 0.030)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.06, 0.96, 0.40, 0.028)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.12, 0.88)
    t.hatch(0.03, 0.02, 0.97, 0.12, deep, 7, 0.07, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.97, 0.99, deep, 11, 0.09, -0.7, 1.25)
    t.hatch(0.62, 0.04, 0.98, 0.32, mix(olive, deep, 0.55), 8, 0.07, -0.7, 1.1)
    t.hatch(0.12, 0.40, 0.26, 0.58, deep, 5, 0.07, -0.8, 1.0)
    t.wear(light_l, 4, 1.4)


def paint_fence_rail(t, col, rng):
    light = mix(col, (244, 216, 176), 0.44)
    light_l = mix(col, (250, 232, 204), 0.42)
    dark = mix(col, WOOD, 0.66)
    deep = mix(WOOD_D, (16, 10, 8), 0.46)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 14)
    # top lit strip and shadowed underside (v=0 is the top of the rail)
    t.rect(0.0, 0.0, 1.0, 0.20, mix(col, light, 0.36))
    t.rect(0.0, 0.0, 1.0, 0.07, light_l)
    t.line([(0.0, 0.20), (1.0, 0.20)], deep, 1.4)
    t.rect(0.0, 0.78, 1.0, 1.0, mix(dark, deep, 0.34))
    t.line([(0.0, 0.78), (1.0, 0.78)], deep, 1.5)
    # post joints at u 0.048, 0.5, 0.952 with nails and wear shadow
    for u in (0.048, 0.50, 0.952):
        t.rect(max(0.0, u - 0.045), 0.0, min(1.0, u + 0.045), 1.0, mix(col, dark, 0.34))
        t.rect(max(0.0, u - 0.045), 0.0, max(0.0, u - 0.020), 1.0, mix(col, dark, 0.48))
        t.line([(u + 0.045, 0.0), (u + 0.045, 1.0)], deep, 1.5)
        t.line([(u - 0.045, 0.0), (u - 0.045, 1.0)], deep, 1.5)
        nail(t, u, 0.34, deep, mix(SLATE, (232, 238, 244), 0.42), 0.008, 0.016)
        nail(t, u, 0.62, deep, mix(SLATE, (232, 238, 244), 0.42), 0.008, 0.016)
    # split rail: a long split with a lifted splinter near u 0.24 and knots
    t.line([(0.20, 0.42), (0.30, 0.50), (0.27, 0.64), (0.34, 0.70)], deep, 1.6)
    t.poly([(0.30, 0.50), (0.36, 0.46), (0.33, 0.62)], mix(light, light_l, 0.34))
    t.line([(0.70, 0.36), (0.76, 0.46), (0.72, 0.54)], deep, 1.5)
    for (ku, kv) in ((0.64, 0.44), (0.86, 0.60), (0.14, 0.56)):
        t.ell(ku, kv, 0.022, 0.040, deep)
        t.ell(ku, kv, 0.012, 0.024, mix(dark, col, 0.40))
    # weathered grey ends and moss flecks along the underside
    t.rect(0.0, 0.0, 0.035, 1.0, mix(STONE, col, 0.40))
    t.rect(0.965, 0.0, 1.0, 1.0, mix(STONE, col, 0.40))
    t.line([(0.035, 0.0), (0.035, 1.0)], deep, 1.5)
    t.line([(0.965, 0.0), (0.965, 1.0)], deep, 1.5)
    t.blobs(mix(MOSS, col, 0.40), 6, 0.08, 0.80, 0.92, 0.98, 0.022)
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.76, 0.96, 0.99, 0.024)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.34, 0.022)
    cracks(t, rng, deep, 4, 0.08, 0.92, 0.14, 0.86, vertical=False)
    t.hatch(0.03, 0.03, 0.97, 0.24, mix(light_l, (255, 248, 232), 0.22), 9, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.97, 0.98, deep, 11, 0.10, -0.7, 1.25)
    t.wear(light_l, 4, 1.4)


def _lily(t, col, rng, blooms):
    gap = mix(LILY, (26, 38, 18), 0.62)
    gap_l = mix(WATER_D, LILY, 0.30)
    dark = mix(LILY, (22, 32, 14), 0.52)
    light = mix(LILY_L, (196, 216, 132), 0.42)
    bands_v(t, col, rng, mix(LILY, LILY_L, 0.36), dark)
    # dark water gaps between the pads
    t.fill(jit(gap, rng, 4))
    t.blobs(gap_l, 8, 0.04, 0.04, 0.96, 0.96, 0.055)
    # lily pads: round pads with a V notch, 3 tones (dark under, main, light top)
    pads = []
    for _ in range(22):
        pads.append((rng.uniform(0.10, 0.90), rng.uniform(0.10, 0.90), rng.uniform(0.075, 0.135),
                     rng.uniform(0.0, 2.0 * math.pi), rng.uniform(0.5, 1.0)))

    def pad(cu, cv, r, ang, notch, c):
        pts = []
        for k in range(13):
            a = ang + notch * 0.55 + (2.0 * math.pi - notch * 1.1) * k / 12.0
            pts.append((cu + r * math.cos(a), cv + r * 0.86 * math.sin(a)))
        pts.append((cu, cv))
        t.poly(pts, c)
        return pts

    for (cu, cv, r, ang, nt) in pads:
        pad(cu + 0.008, cv + 0.010, r * 1.04, ang, nt, dark)
        sc = mix(col, LILY_L if rng.random() < 0.45 else dark, rng.uniform(0.10, 0.34))
        pad(cu, cv, r, ang, nt, sc)
        # lit upper-left sector and a highlight crescent
        pts = []
        for k in range(7):
            a = ang + nt * 0.55 + (2.0 * math.pi - nt * 1.1) * k / 6.0
            if math.sin(a) < 0.25 and math.cos(a) < 0.35:
                pts.append((cu + r * 0.86 * math.cos(a), cv + r * 0.74 * math.sin(a)))
        if len(pts) >= 3:
            t.poly(pts, mix(sc, light, 0.52))
        t.line([(cu, cv), (cu + r * math.cos(ang - 0.12), cv + r * 0.86 * math.sin(ang - 0.12))], dark, 1.3)
        t.line([(cu, cv), (cu + r * math.cos(ang + 0.12), cv + r * 0.86 * math.sin(ang + 0.12))], dark, 1.3)
        t.ring(cu, cv, r, r * 0.86, dark, 1.5, 16)
    # white blooms (paint only) on Lily_Pads_1
    if blooms:
        for (cu, cv) in ((0.34, 0.30), (0.62, 0.66), (0.72, 0.26), (0.28, 0.72)):
            for k in range(6):
                a = 2.0 * math.pi * k / 6.0 + 0.3
                t.ell(cu + 0.036 * math.cos(a), cv + 0.030 * math.sin(a), 0.030, 0.022, BLOOM)
                t.ell(cu + 0.034 * math.cos(a), cv + 0.028 * math.sin(a), 0.016, 0.011,
                      mix(BLOOM, (255, 255, 246), 0.50))
            t.ell(cu, cv, 0.020, 0.016, mix(EMBER, BLOOM, 0.35))
            t.ell(cu - 0.004, cv - 0.003, 0.010, 0.008, mix(EMBER, (255, 244, 190), 0.45))
    # ripples in the gaps, hatch on the dark step, edge wear
    for _ in range(6):
        u = rng.uniform(0.06, 0.86)
        v = rng.uniform(0.08, 0.86)
        t.line([(u, v), (u + rng.uniform(0.08, 0.20), v + rng.uniform(-0.02, 0.02))], gap_l, 1.6)
    t.blobs(mix(gap, dark, 0.34), 10, 0.03, 0.03, 0.97, 0.97, 0.034)
    t.blobs(light, 10, 0.04, 0.04, 0.96, 0.94, 0.024)
    t.hatch(0.03, 0.04, 0.97, 0.24, mix(gap, (10, 14, 8), 0.30), 8, 0.08, -0.5, 1.15)
    t.hatch(0.03, 0.74, 0.97, 0.98, gap, 11, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.34, 0.97, 0.60, dark, 8, 0.08, 0.72, 1.05)
    t.wear(light, 4, 1.4)


def paint_lily1(t, col, rng):
    _lily(t, col, rng, True)


def paint_lily2(t, col, rng):
    _lily(t, col, rng, False)


D = {
    "Ground_Bank": paint_ground, "Water_Slab": paint_water,
    "Shore_Rock_1": paint_rock1, "Shore_Rock_2": paint_rock2, "Shore_Rock_3": paint_rock3,
    "Reeds_1": paint_reeds1, "Reeds_2": paint_reeds, "Reeds_3": paint_reeds, "Reeds_4": paint_reeds,
    "Dock_Deck": paint_dock_deck,
    "Dock_Post_1": paint_dock_post, "Dock_Post_2": paint_dock_post, "Dock_Post_3": paint_dock_post,
    "Dock_Post_4": paint_dock_post, "Dock_Lantern": paint_dock_lantern,
    "Rowboat_Hull": paint_rowboat_hull, "Rowboat_Seat_1": paint_seat, "Rowboat_Seat_2": paint_seat,
    "Rowboat_Oar": paint_oar,
    "Tent_Green": paint_tent_green, "Tent_Rust": paint_tent_rust, "Tarp_Canopy": paint_tarp,
    "Tarp_Post_1": paint_tarp_post, "Tarp_Post_2": paint_tarp_post, "Tarp_Post_3": paint_tarp_post,
    "Tarp_Post_4": paint_tarp_post,
    "Campfire_Ring": paint_fire_ring, "Campfire_Logs": paint_fire_logs,
    "Campfire_Tripod": paint_tripod, "Campfire_Pot": paint_pot,
    "Log_Bench_1": paint_bench, "Log_Bench_2": paint_bench, "Log_Bench_3": paint_bench,
    "Log_Bench_4": paint_bench,
    "Supply_Crate": paint_crate,
    "Fence_Post_1": paint_fence_post, "Fence_Post_2": paint_fence_post, "Fence_Post_3": paint_fence_post,
    "Fence_Rail_Top": paint_fence_rail, "Fence_Rail_Low": paint_fence_rail,
    "Lily_Pads_1": paint_lily1, "Lily_Pads_2": paint_lily2,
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
    rng = random.Random(0x5A110A11)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 42, len(rects)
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
