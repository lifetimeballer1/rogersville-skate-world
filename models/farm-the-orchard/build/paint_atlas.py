"""# fixpass1-farm-the-orchard-atlas
Hand-painted 1024 px atlas for farm-the-orchard (system Python + PIL).

42 tiles: Ground_Slab, Barn_Body, Barn_Roof, Silo_Body 256 px; Shed_Body,
Tree1_Canopy, Tractor_Body 192 px; Barn_Door, Shed_Roof, Silo_Cap, Silo_Ladder,
Tree2_Canopy 160 px; Tree3_Canopy, Tree4_Canopy, Tractor_Wheel_RL/RR, Barrel,
Crate_1, Crate_2, Fruit_Crate_1/2, Tractor_Seat, Tree1_Trunk, Tilled_Row_1..3,
Fence_Rail_Top/Low 128 px; Barn_Win_L/R, Shed_Post_L/R, Tree2..4_Trunk,
Tractor_Wheel_FL/FR, Pallet_1/2, Fence_Post_1..3 96 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec rows; no lettering, no stencils (crate marks are blank
faded rectangles, paint only); roofs are rust-red tin, never near-black.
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
                   "farm-the-orchard-paint.png")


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
GRASS = H("#6E7048")
DIRT = H("#7A6A4E")
GRASS_L = H("#8C8F63")
CREAM = H("#D6C3A3")
PEEL = H("#A8946F")
BARE = H("#B98854")
RUST = H("#A6512A")
RUST_D = H("#6E3320")
RUST_L = H("#C97A3F")
WOOD = H("#6A5040")
WOOD_D = H("#43332A")
WOOD_L = H("#907060")
GLASS = H("#3B4A5A")
IRON = H("#56606A")
STONE = H("#8C7A64")
ORANGE = H("#C97A3F")
CANOPY = H("#5A7830")
CANOPY_D = H("#384820")
CANOPY_L = H("#7C9648")
TIRE = H("#2B2A28")
SOIL = H("#5C4A3A")
SEAT = H("#6B4630")


# ------------------------------------------------------------------ painters -
def bands3(t, cl, cm, cd):
    t.rect(0.0, 0.0, 0.34, 1.0, cl)
    t.rect(0.34, 0.0, 0.66, 1.0, cm)
    t.rect(0.66, 0.0, 1.0, 1.0, cd)


def rivets(t, pts, deep, hi):
    for u, v in pts:
        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)
        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)


def paint_ground(t, col, rng):
    light = mix(col, GRASS_L, 0.62)
    dark = mix(col, (26, 30, 16), 0.48)
    deep = mix(CANOPY_D, (14, 18, 10), 0.46)
    dirt_l = mix(DIRT, GRASS_L, 0.42)
    dirt_d = mix(DIRT, (30, 22, 14), 0.46)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.30), (0, 0.36)], mix(col, GRASS_L, 0.26))
    t.poly([(0, 0.66), (1, 0.60), (1, 1), (0, 1)], dark)
    # grass tufts and clumps all over
    for _ in range(40):
        cu = rng.uniform(0.02, 0.98)
        cv = rng.uniform(0.03, 0.98)
        ru = rng.uniform(0.04, 0.10)
        rv = rng.uniform(0.025, 0.055)
        t.ell(cu + 0.006, cv + 0.008, ru, rv, deep)
        t.ell(cu, cv, ru, rv, jit(col, rng, 8))
        t.ell(cu - ru * 0.22, cv - rv * 0.24, ru * 0.56, rv * 0.50, mix(col, GRASS_L, rng.uniform(0.45, 0.75)))
    # dirt farmyard: barn footprint + front yard + tractor yard + shed pad + silo pad
    def pad(u0, v0, u1, v1, c, edge):
        t.rect(u0 - 0.006, v0 - 0.006, u1 + 0.006, v1 + 0.006, edge)
        t.rect(u0, v0, u1, v1, c)
    pad(0.046, 0.339, 0.579, 0.883, mix(DIRT, col, 0.22), dirt_d)       # barn footprint
    pad(0.10, 0.10, 0.62, 0.34, mix(DIRT, col, 0.16), dirt_d)            # front yard
    pad(0.50, 0.28, 0.63, 0.44, mix(DIRT, col, 0.10), dirt_d)            # tractor yard
    pad(0.72, 0.24, 0.95, 0.48, mix(DIRT, col, 0.18), dirt_d)            # shed pad
    t.ell(0.675, 0.756, 0.085, 0.11, dirt_d)                             # silo pad
    t.ell(0.675, 0.756, 0.075, 0.10, mix(DIRT, col, 0.12))
    # tilled soil patch under the three rows (u 0.75..0.99, v 0.52..0.77)
    pad(0.755, 0.525, 0.985, 0.765, mix(SOIL, DIRT, 0.30), dirt_d)
    for k in range(3):
        vv = 0.555 + 0.085 * k
        t.rect(0.765, vv - 0.022, 0.975, vv + 0.022, mix(SOIL, (26, 18, 12), 0.30))
        t.line([(0.765, vv - 0.022), (0.975, vv - 0.022)], mix(SOIL, GRASS_L, 0.30), 1.4)
    # dirt paths: barn door to front edge, door to tractor, yard to shed, to tilled rows
    for seg, w in ((((0.31, 0.34), (0.30, 0.20), (0.29, 0.04)), 3.4),
                   (((0.33, 0.33), (0.44, 0.33), (0.55, 0.34)), 3.0),
                   (((0.60, 0.36), (0.68, 0.38), (0.74, 0.40)), 2.8),
                   (((0.80, 0.47), (0.82, 0.52), (0.84, 0.56)), 2.6)):
        for i in range(len(seg) - 1):
            t.line([seg[i], seg[i + 1]], dirt_d, w + 1.6)
            t.line([seg[i], seg[i + 1]], dirt_l, w)
            t.line([seg[i], seg[i + 1]], mix(dirt_l, GRASS_L, 0.45), w * 0.4)
    # worn dirt around crates, barrel, pallets, fence line and tree bases
    for (cu, cv, ru, rv) in ((0.13, 0.36, 0.075, 0.045), (0.585, 0.34, 0.045, 0.035),
                             (0.192, 0.10, 0.045, 0.032), (0.417, 0.178, 0.038, 0.028),
                             (0.592, 0.144, 0.034, 0.026), (0.925, 0.133, 0.032, 0.024)):
        t.ell(cu, cv, ru, rv, dirt_d)
        t.ell(cu, cv, ru * 0.86, rv * 0.84, mix(DIRT, col, 0.20))
    t.line([(0.70, 0.972), (0.985, 0.972)], dirt_d, 3.0)
    t.line([(0.70, 0.972), (0.985, 0.972)], dirt_l, 1.6)
    # pebbles, tufts, hatch
    t.blobs(mix(STONE, (236, 226, 204), 0.40), 16, 0.03, 0.05, 0.97, 0.97, 0.016)
    t.blobs(mix(STONE, IRON, 0.45), 16, 0.03, 0.05, 0.97, 0.97, 0.014)
    t.blobs(mix(GRASS_L, (206, 208, 150), 0.36), 24, 0.03, 0.05, 0.97, 0.97, 0.020)
    t.blobs(deep, 18, 0.03, 0.05, 0.97, 0.97, 0.022)
    t.hatch(0.03, 0.04, 0.97, 0.22, deep, 12, 0.08, -0.65, 1.15)
    t.hatch(0.03, 0.74, 0.97, 0.98, deep, 16, 0.09, -0.70, 1.25)
    t.hatch(0.03, 0.30, 0.97, 0.66, dirt_d, 11, 0.08, 0.72, 1.05)
    t.wear(mix(GRASS, GRASS_L, 0.5), 5, 1.5)


def _battens(t, col, rng, light, dark, deep, peel, bare, nb=12):
    """Cream board-and-batten wall: vertical battens, peeling paint, bare wood."""
    bands_v(t, col, rng, light, dark)
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        w = u1 - u0
        rt = mix(col, light if k % 2 == 0 else dark, rng.uniform(0.06, 0.16))
        t.rect(u0 + 0.006, 0.0, u1 - 0.006, 1.0, rt)
        # batten strip on the left of each board
        t.rect(u0 + 0.006, 0.0, u0 + 0.006 + w * 0.16, 1.0, mix(rt, light, 0.42))
        t.rect(u0 + 0.006 + w * 0.16, 0.0, u0 + 0.006 + w * 0.22, 1.0, mix(rt, dark, 0.44))
        t.line([(u0 + 0.006, 0.0), (u0 + 0.006, 1.0)], deep, 1.6)
        t.line([(u1 - 0.006, 0.0), (u1 - 0.006, 1.0)], deep, 1.6)
        # peeling paint and bare wood patches on some boards
        if rng.random() < 0.6:
            for _ in range(rng.randint(1, 2)):
                v = rng.uniform(0.12, 0.84)
                h = rng.uniform(0.05, 0.14)
                pc = peel if rng.random() < 0.6 else bare
                t.rect(u0 + 0.02, v, u1 - 0.02, min(0.97, v + h), pc)
                t.rect(u0 + 0.02, v, u1 - 0.02, v + h * 0.30, mix(pc, light, 0.40))
                t.line([(u0 + 0.02, v), (u0 + 0.02, min(0.97, v + h))], deep, 1.2)
                t.line([(u0 + 0.02, min(0.97, v + h)), (u1 - 0.02, min(0.97, v + h))], deep, 1.1)
    # grime under the eaves (v < 0.08), damp base (v > 0.90), streaks
    t.rect(0.0, 0.0, 1.0, 0.06, mix(dark, deep, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.02, deep)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, peel, 0.30))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    for _ in range(7):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.04, 0.16)
        t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 + rng.uniform(0.14, 0.34))],
               mix(col, dark, rng.uniform(0.30, 0.50)), rng.uniform(1.1, 2.1))
    t.blobs(mix(col, light, 0.50), 9, 0.04, 0.08, 0.96, 0.40, 0.026)
    t.blobs(mix(dark, deep, 0.34), 9, 0.04, 0.74, 0.96, 0.98, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.12, 0.88)
    t.hatch(0.03, 0.03, 0.97, 0.18, mix(light, (255, 250, 236), 0.22), 9, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.84, 0.97, 0.99, deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.40, 0.97, 0.70, mix(dark, deep, 0.40), 8, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.6), 4, 1.4)


def paint_barn_body(t, col, rng):
    light = mix(col, (250, 240, 220), 0.42)
    dark = mix(col, PEEL, 0.56)
    deep = mix(PEEL, WOOD, 0.50)
    _battens(t, col, rng, light, dark, deep, PEEL, BARE, nb=12)


def paint_silo_body(t, col, rng):
    light = mix(col, (250, 240, 220), 0.42)
    dark = mix(col, PEEL, 0.56)
    deep = mix(PEEL, WOOD, 0.50)
    bands_v(t, col, rng, light, dark)
    # 13 horizontal rib bands (rings along y); v=0 top (y 8.3), v=1 base (y 0.3)
    nb = 13
    for r in range(nb):
        v0 = r / float(nb)
        v1 = (r + 1) / float(nb)
        h = v1 - v0
        rt = mix(col, light if r % 2 == 0 else dark, rng.uniform(0.06, 0.16))
        t.rect(0.0, v0 + 0.004, 1.0, v1 - 0.004, rt)
        t.rect(0.0, v0 + 0.004, 1.0, v0 + h * 0.26, mix(rt, light, 0.40))
        t.rect(0.0, v1 - h * 0.20, 1.0, v1 - 0.004, mix(rt, dark, 0.42))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
        t.line([(0.0, v0 + 0.008), (1.0, v0 + 0.008)], mix(rt, light, 0.50), 0.9)
    # vertical panel seams every 1/6
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.0), (u, 1.0)], mix(col, dark, 0.50), 1.5)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.36), 0.9)
    # rust streaks running down from the cap (v small) and rust patches (#A6512A)
    for _ in range(9):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.0, 0.14)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.16, 0.42))],
               mix(RUST, col, rng.uniform(0.10, 0.40)), rng.uniform(1.4, 2.8))
    for _ in range(6):
        cu = rng.uniform(0.06, 0.90)
        cv = rng.uniform(0.04, 0.30)
        ru = rng.uniform(0.03, 0.07)
        t.ell(cu, cv, ru, ru * 0.7, mix(RUST, RUST_D, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.32, RUST_L)
    # peeling patches and bare wood
    for _ in range(8):
        u = rng.uniform(0.04, 0.90)
        v = rng.uniform(0.20, 0.86)
        t.rect(u, v, min(0.98, u + rng.uniform(0.04, 0.10)), min(0.94, v + rng.uniform(0.02, 0.05)),
               PEEL if rng.random() < 0.6 else BARE)
    # base dirt band and hatch
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.blobs(mix(col, light, 0.50), 9, 0.04, 0.06, 0.96, 0.40, 0.026)
    t.blobs(mix(dark, deep, 0.34), 9, 0.04, 0.72, 0.96, 0.98, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.12, 0.88)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 250, 236), 0.22), 9, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.84, 0.97, 0.99, deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.40, 0.97, 0.70, mix(dark, deep, 0.40), 8, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.6), 4, 1.4)


def _rust_roof(t, col, rng, nribs, nseams, ridge_top=True):
    light = mix(col, RUST_L, 0.72)
    dark = mix(col, RUST_D, 0.68)
    deep = mix(RUST_D, (26, 14, 10), 0.46)
    bands_v(t, col, rng, light, dark)
    # corrugation ribs: horizontal lines across the tile (constant v)
    for k in range(1, nribs):
        v = k / float(nribs)
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.44), 1.0)
    # panel seams along u with rivets
    for k in range(1, nseams):
        u = k / float(nseams)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.38), 0.9)
        for vv in (0.08, 0.28, 0.50, 0.72, 0.92):
            nail(t, u - 0.014, vv, deep, mix(light, (250, 214, 180), 0.42), 0.008, 0.012)
    # light streaks (#C97A3F) and dark rust patches (#6E3320)
    for _ in range(10):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.04, 0.50)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.14, 0.34))],
               mix(RUST_L, col, rng.uniform(0.10, 0.40)), rng.uniform(1.4, 2.8))
    for _ in range(8):
        cu = rng.uniform(0.06, 0.90)
        cv = rng.uniform(0.14, 0.88)
        ru = rng.uniform(0.035, 0.08)
        t.ell(cu, cv, ru, ru * 0.62, mix(RUST_D, col, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, mix(RUST_L, col, 0.30))
    if ridge_top:
        t.rect(0.0, 0.0, 1.0, 0.055, mix(col, light, 0.34))
        t.rect(0.0, 0.0, 1.0, 0.020, mix(light, (252, 226, 190), 0.34))
        t.line([(0.0, 0.055), (1.0, 0.055)], deep, 1.7)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.62, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.08, 0.96, 0.50, 0.026)
    t.hatch(0.03, 0.06, 0.97, 0.24, mix(light, (255, 236, 204), 0.22), 8, 0.09, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.44, 0.97, 0.70, deep, 7, 0.08, 0.72, 1.05)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_barn_roof(t, col, rng):
    # FO4-BARNROOF: 3 clean bands, crisp ribs, seams, rust streaks.
    light = mix(col, RUST_L, 0.62)
    dark = mix(col, RUST_D, 0.68)
    deep = mix(RUST_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for u in (0.12, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.38), 0.9)
    for v in (0.30, 0.62):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    for u in (0.20, 0.56, 0.88):
        t.rect(u, 0.10, u + 0.03, 0.36, mix(RUST, col, 0.35))
    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)


def paint_shed_roof(t, col, rng):
    # FO4-SHEDROOF: 3 clean bands, crisp ribs and seams.
    light = mix(col, RUST_L, 0.62)
    dark = mix(col, RUST_D, 0.68)
    deep = mix(RUST_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for u in (0.14, 0.30, 0.46, 0.62, 0.78, 0.90):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.38), 0.9)
    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 1.6)
    rivets(t, ((0.10, 0.10), (0.50, 0.10), (0.90, 0.10), (0.10, 0.90), (0.50, 0.90), (0.90, 0.90)), deep, light)


def paint_silo_cap(t, col, rng):
    # FO4-SILOCAP: 3 clean bands, crisp dome ribs and rivets.
    light = mix(col, RUST_L, 0.62)
    dark = mix(col, RUST_D, 0.68)
    deep = mix(RUST_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for u in (0.16, 0.34, 0.50, 0.66, 0.84):
        t.line([(u, 0.06), (u, 0.94)], deep, 1.5)
        t.line([(u + 0.010, 0.06), (u + 0.010, 0.94)], mix(col, light, 0.38), 0.9)
    for v in (0.20, 0.50, 0.80):
        t.line([(0.06, v), (0.94, v)], deep, 1.4)
    rivets(t, ((0.10, 0.10), (0.50, 0.10), (0.90, 0.10), (0.10, 0.90), (0.50, 0.90), (0.90, 0.90)), deep, light)


def paint_silo_ladder(t, col, rng):
    # FO4-LADDER: 3 clean bands, crisp rails and rungs.
    light = mix(col, WOOD_L, 0.72)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for u in (0.12, 0.88):
        t.line([(u, 0.0), (u, 1.0)], deep, 2.0)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, light, 0.40), 0.9)
    for v in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.94):
        t.line([(0.12, v), (0.88, v)], deep, 1.6)
        t.line([(0.12, v + 0.010), (0.88, v + 0.010)], mix(col, light, 0.38), 0.9)
    rivets(t, ((0.12, 0.06), (0.88, 0.06), (0.12, 0.94), (0.88, 0.94)), deep, light)


def paint_barn_door(t, col, rng):
    light = mix(col, (214, 176, 136), 0.42)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    brace = WOOD_D
    brace_l = mix(WOOD_D, WOOD_L, 0.42)
    trim = CREAM
    trim_l = mix(CREAM, (252, 246, 232), 0.42)
    trim_d = mix(CREAM, PEEL, 0.50)
    bands_v(t, col, rng, light, dark)
    # two leaves with vertical planks (v=0 top, v=1 bottom)
    for leaf in (0, 1):
        u0 = 0.05 + leaf * 0.45
        u1 = u0 + 0.45
        for k in range(5):
            a = u0 + (u1 - u0) * k / 5.0
            b = u0 + (u1 - u0) * (k + 1) / 5.0
            rt = mix(col, light if (k + leaf) % 2 == 0 else dark, rng.uniform(0.08, 0.22))
            t.rect(a + 0.004, 0.05, b - 0.004, 0.95, rt)
            t.rect(a + 0.004, 0.05, a + 0.018, 0.95, mix(rt, light, 0.36))
            t.line([(a, 0.05), (a, 0.95)], deep, 1.5)
            grain_v(t, rt, light, dark, rng, 3, a + 0.01, b - 0.01, 0.06, 0.94)
        # X brace on each leaf
        for (p, q) in (((u0 + 0.02, 0.10), (u1 - 0.02, 0.90)), ((u1 - 0.02, 0.10), (u0 + 0.02, 0.90))):
            du, dv = q[0] - p[0], q[1] - p[1]
            ln = math.hypot(du, dv)
            nu, nv = -dv / ln * 0.030, du / ln * 0.030
            t.poly([(p[0] + nu, p[1] + nv), (q[0] + nu, q[1] + nv), (q[0] - nu, q[1] - nv),
                    (p[0] - nu, p[1] - nv)], brace)
            t.line([(p[0] + nu, p[1] + nv), (q[0] + nu, q[1] + nv)], deep, 1.7)
            t.line([(p[0] - nu, p[1] - nv), (q[0] - nu, q[1] - nv)], deep, 1.7)
            t.line([(p[0] + nu * 0.4, p[1] + nv * 0.4), (q[0] + nu * 0.4, q[1] + nv * 0.4)], brace_l, 1.1)
        # hinges and a ring handle
        for vv in (0.16, 0.84):
            t.rect(u0 - 0.02, vv - 0.035, u0 + 0.10, vv + 0.035, IRON)
            t.rect(u0 - 0.02, vv - 0.035, u0 + 0.10, vv - 0.018, mix(IRON, (206, 216, 224), 0.42))
            t.line([(u0 - 0.02, vv + 0.035), (u0 + 0.10, vv + 0.035)], deep, 1.4)
            nail(t, u0 + 0.03, vv, deep, mix(IRON, (220, 228, 234), 0.42), 0.010, 0.014)
            nail(t, u0 + 0.075, vv, deep, mix(IRON, (220, 228, 234), 0.42), 0.010, 0.014)
        hu = u1 - 0.07 if leaf == 0 else u0 + 0.07
        t.ring(hu, 0.52, 0.035, 0.045, deep, 2.6, 14)
        t.ring(hu, 0.52, 0.035, 0.045, IRON, 1.4, 14)
        t.ell(hu, 0.47, 0.022, 0.022, deep)
        t.ell(hu - 0.006, 0.465, 0.010, 0.010, mix(IRON, (220, 228, 234), 0.42))
    # cream trim frame and centre post
    t.rect(0.0, 0.0, 1.0, 0.05, trim)
    t.rect(0.0, 0.95, 1.0, 1.0, trim)
    t.rect(0.0, 0.0, 0.05, 1.0, trim)
    t.rect(0.95, 0.0, 1.0, 1.0, trim)
    t.rect(0.0, 0.0, 1.0, 0.022, trim_l)
    t.rect(0.0, 0.0, 0.022, 1.0, trim_l)
    t.rect(0.0, 0.978, 1.0, 1.0, trim_d)
    t.rect(0.978, 0.0, 1.0, 1.0, trim_d)
    t.rect(0.475, 0.05, 0.525, 0.95, trim)
    t.rect(0.475, 0.05, 0.492, 0.95, trim_l)
    t.rect(0.508, 0.05, 0.525, 0.95, trim_d)
    for (a, b) in (((0.05, 0.05), (0.95, 0.05)), ((0.05, 0.95), (0.95, 0.95)), ((0.05, 0.05), (0.05, 0.95)),
                   ((0.95, 0.05), (0.95, 0.95)), ((0.475, 0.05), (0.475, 0.95)), ((0.525, 0.05), (0.525, 0.95))):
        t.line([a, b], deep, 1.7)
    # scuffs, mud at the base, peeling trim, hatch
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.86, 0.96, 0.99, 0.026)
    t.blobs(mix(col, light, 0.46), 8, 0.06, 0.10, 0.94, 0.50, 0.024)
    t.blobs(mix(trim_d, PEEL, 0.40), 5, 0.02, 0.06, 0.98, 0.94, 0.018)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.10, 0.90)
    t.hatch(0.03, 0.03, 0.97, 0.14, deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.03, 0.86, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.08, 0.14, 0.44, 0.86, deep, 7, 0.07, -0.8, 1.05)
    t.hatch(0.56, 0.14, 0.92, 0.86, deep, 7, 0.07, 0.72, 1.05)
    t.wear(trim_l, 4, 1.3)


def paint_barn_win(t, col, rng):
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(frame, PEEL, 0.50)
    f_deep = mix(PEEL, (52, 42, 30), 0.48)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    gdeep = mix(GLASS, (10, 14, 20), 0.55)
    bands_v(t, frame, rng, f_light, f_dark)
    # 2x2 panes of dark glass with reflections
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
        t.line([(a0, b0), (a1, b0)], f_deep, 1.5)
        t.line([(a0, b1), (a1, b1)], f_deep, 1.5)
        t.line([(a0, b0), (a0, b1)], f_deep, 1.5)
        t.line([(a1, b0), (a1, b1)], f_deep, 1.5)
    # frame border, muntins and sill
    t.rect(0.0, 0.0, 1.0, 0.10, frame)
    t.rect(0.0, 0.90, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 0.10, 1.0, frame)
    t.rect(0.90, 0.0, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 1.0, 0.035, f_light)
    t.rect(0.0, 0.0, 0.035, 1.0, f_light)
    t.rect(0.0, 0.965, 1.0, 1.0, f_dark)
    t.rect(0.965, 0.0, 1.0, 1.0, f_dark)
    t.rect(0.48, 0.10, 0.52, 0.90, frame)
    t.rect(0.10, 0.48, 0.90, 0.52, frame)
    for (a, b) in (((0.10, 0.10), (0.90, 0.10)), ((0.10, 0.90), (0.90, 0.90)), ((0.10, 0.10), (0.10, 0.90)),
                   ((0.90, 0.10), (0.90, 0.90)), ((0.48, 0.10), (0.48, 0.90)), ((0.52, 0.10), (0.52, 0.90)),
                   ((0.10, 0.48), (0.90, 0.48)), ((0.10, 0.52), (0.90, 0.52))):
        t.line([a, b], f_deep, 1.6)
    t.rect(0.0, 0.90, 1.0, 0.94, mix(f_dark, f_deep, 0.30))
    t.blobs(mix(f_dark, f_deep, 0.40), 6, 0.04, 0.88, 0.96, 0.99, 0.020)
    t.blobs(mix(f_dark, f_deep, 0.40), 6, 0.04, 0.02, 0.96, 0.10, 0.020)
    t.hatch(0.02, 0.02, 0.98, 0.10, f_deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.02, 0.90, 0.98, 0.99, f_deep, 8, 0.08, -0.7, 1.15)
    t.wear(f_light, 3, 1.3)


def paint_shed_body(t, col, rng):
    light = mix(col, (250, 240, 220), 0.42)
    dark = mix(col, PEEL, 0.56)
    deep = mix(PEEL, WOOD, 0.50)
    _battens(t, col, rng, light, dark, deep, PEEL, BARE, nb=10)
    # dark open front with shelves and hanging tools (paint only, no labels)
    hole = mix(WOOD_D, (16, 12, 10), 0.50)
    hole_d = mix(WOOD_D, (8, 6, 6), 0.60)
    t.rect(0.10, 0.14, 0.62, 0.90, hole)
    t.poly([(0.10, 0.14), (0.62, 0.14), (0.62, 0.24), (0.10, 0.30)], hole_d)
    t.rect(0.10, 0.14, 0.62, 0.18, hole_d)
    # shelves across the opening
    for v in (0.50, 0.72):
        t.rect(0.10, v, 0.62, v + 0.035, WOOD)
        t.rect(0.10, v, 0.62, v + 0.012, mix(WOOD, WOOD_L, 0.42))
        t.line([(0.10, v + 0.035), (0.62, v + 0.035)], hole_d, 1.6)
    # jars, cans and boxes on the shelves (iron and wood tones)
    for (u, v, w, h, c) in ((0.15, 0.42, 0.06, 0.08, IRON), (0.23, 0.44, 0.05, 0.06, WOOD_L),
                            (0.31, 0.41, 0.07, 0.09, mix(IRON, WOOD_D, 0.35)), (0.42, 0.43, 0.06, 0.07, IRON),
                            (0.50, 0.42, 0.08, 0.08, mix(WOOD, IRON, 0.30)),
                            (0.16, 0.64, 0.07, 0.08, mix(WOOD_L, WOOD, 0.30)), (0.26, 0.66, 0.05, 0.06, IRON),
                            (0.36, 0.63, 0.09, 0.09, mix(IRON, (150, 160, 168), 0.30)),
                            (0.48, 0.65, 0.06, 0.07, WOOD_L)):
        t.rect(u, v, u + w, v + h, c)
        t.rect(u, v, u + w, v + h * 0.28, mix(c, (230, 236, 240), 0.34))
        t.line([(u, v), (u, v + h)], hole_d, 1.2)
        t.line([(u, v + h), (u + w, v + h)], hole_d, 1.3)
    # hanging tools: rake, shovel, saw, wrench (iron silhouettes with wood handles)
    # rake
    t.line([(0.18, 0.16), (0.18, 0.44)], WOOD_L, 2.2)
    t.rect(0.13, 0.14, 0.23, 0.17, IRON)
    for k in range(4):
        t.line([(0.14 + 0.03 * k, 0.17), (0.14 + 0.03 * k, 0.21)], IRON, 1.6)
    # shovel
    t.line([(0.30, 0.16), (0.30, 0.36)], WOOD_L, 2.2)
    t.poly([(0.26, 0.36), (0.34, 0.36), (0.33, 0.46), (0.27, 0.46)], IRON)
    t.line([(0.26, 0.36), (0.34, 0.36)], hole_d, 1.3)
    # saw
    t.poly([(0.40, 0.18), (0.56, 0.20), (0.56, 0.28), (0.40, 0.30)], IRON)
    for k in range(6):
        t.poly([(0.41 + 0.025 * k, 0.30), (0.42 + 0.025 * k, 0.30), (0.415 + 0.025 * k, 0.33)], IRON)
    t.rect(0.40, 0.18, 0.44, 0.30, WOOD_L)
    # wrench and a coil of rope on a hook
    t.line([(0.52, 0.16), (0.52, 0.34)], IRON, 2.4)
    t.ring(0.52, 0.15, 0.030, 0.026, IRON, 2.2, 10)
    t.ring(0.52, 0.35, 0.030, 0.026, IRON, 2.2, 10)
    t.ring(0.57, 0.42, 0.028, 0.034, mix(WOOD_L, WOOD, 0.30), 2.0, 12)
    # frame posts around the opening
    for (u0, u1) in ((0.06, 0.10), (0.62, 0.66)):
        t.rect(u0, 0.10, u1, 0.94, col)
        t.rect(u0, 0.10, u0 + 0.012, 0.94, light)
        t.line([(u1, 0.10), (u1, 0.94)], deep, 1.7)
    t.rect(0.06, 0.10, 0.66, 0.14, mix(col, light, 0.20))
    t.rect(0.06, 0.10, 0.66, 0.115, light)
    t.line([(0.06, 0.14), (0.66, 0.14)], deep, 1.7)
    t.line([(0.10, 0.14), (0.10, 0.90)], deep, 1.7)
    t.line([(0.62, 0.14), (0.62, 0.90)], deep, 1.7)
    t.rect(0.10, 0.90, 0.62, 0.94, mix(col, dark, 0.24))
    t.line([(0.10, 0.90), (0.62, 0.90)], deep, 1.7)
    # interior hatching, dirt at the base, wear
    t.hatch(0.12, 0.16, 0.60, 0.48, hole_d, 9, 0.07, -0.7, 1.15)
    t.hatch(0.12, 0.54, 0.60, 0.70, hole_d, 7, 0.07, -0.7, 1.1)
    t.hatch(0.12, 0.76, 0.60, 0.88, hole_d, 6, 0.07, -0.7, 1.1)
    t.blobs(mix(dark, deep, 0.34), 8, 0.04, 0.86, 0.96, 0.99, 0.024)
    t.blobs(mix(col, light, 0.50), 8, 0.04, 0.06, 0.96, 0.30, 0.024)
    t.hatch(0.68, 0.06, 0.96, 0.94, deep, 8, 0.08, -0.8, 1.05)
    t.wear(light, 4, 1.4)


def _post(t, col, rng):
    light = mix(col, (224, 186, 146), 0.42)
    dark = mix(col, WOOD_D, 0.64)
    deep = mix(WOOD_D, (10, 8, 6), 0.44)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    t.rect(0.0, 0.0, 0.10, 1.0, mix(col, light, 0.30))
    t.rect(0.90, 0.0, 1.0, 1.0, mix(col, dark, 0.36))
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.022, mix(light, (255, 244, 224), 0.28))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.5)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.36))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.blobs(mix(col, light, 0.48), 6, 0.06, 0.10, 0.94, 0.48, 0.034)
    t.blobs(mix(dark, deep, 0.36), 7, 0.06, 0.56, 0.94, 0.98, 0.034)
    cracks(t, rng, deep, 2, 0.14, 0.86, 0.12, 0.86)
    t.hatch(0.04, 0.06, 0.56, 0.34, mix(light, (255, 246, 230), 0.22), 6, 0.09, -0.55, 1.1)
    t.hatch(0.04, 0.70, 0.96, 0.98, deep, 10, 0.10, -0.7, 1.25)
    t.wear(light, 3, 1.5)


def paint_shed_post(t, col, rng):
    _post(t, col, rng)


def paint_fence_post(t, col, rng):
    _post(t, col, rng)


def paint_trunk(t, col, rng):
    light = mix(col, (214, 174, 132), 0.42)
    dark = mix(col, WOOD_D, 0.66)
    deep = mix(WOOD_D, (10, 8, 6), 0.46)
    bands_v(t, col, rng, light, dark)
    # bark ridges: wavy vertical strokes, lit left side, dark right side
    for k in range(14):
        u = rng.uniform(0.06, 0.94)
        v0 = rng.uniform(0.04, 0.40)
        ln = rng.uniform(0.30, 0.56)
        pts = [(u, v0)]
        for s in range(1, 5):
            pts.append((u + rng.uniform(-0.035, 0.035), v0 + ln * s / 4.0))
        cc = mix(col, light if k % 3 == 0 else dark, rng.uniform(0.30, 0.60))
        t.line(pts, cc, rng.uniform(1.6, 2.8))
    t.rect(0.0, 0.0, 0.10, 1.0, mix(col, light, 0.30))
    t.rect(0.90, 0.0, 1.0, 1.0, mix(col, dark, 0.36))
    # knots and a hollow
    for (ku, kv) in ((0.36, 0.42), (0.68, 0.66)):
        t.ell(ku, kv, 0.055, 0.045, deep)
        t.ell(ku, kv, 0.034, 0.028, mix(dark, col, 0.36))
        t.ell(ku - 0.008, kv - 0.008, 0.014, 0.012, deep)
    # root flare shadow at the base (v > 0.88) and moss flecks
    t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.blobs(mix(CANOPY, col, 0.42), 5, 0.06, 0.84, 0.94, 0.98, 0.026)
    t.blobs(mix(col, light, 0.48), 7, 0.06, 0.06, 0.94, 0.40, 0.030)
    t.blobs(mix(dark, deep, 0.36), 8, 0.06, 0.62, 0.94, 0.98, 0.030)
    cracks(t, rng, deep, 3, 0.12, 0.88, 0.10, 0.88)
    t.hatch(0.04, 0.04, 0.56, 0.30, mix(light, (255, 246, 230), 0.22), 6, 0.09, -0.55, 1.1)
    t.hatch(0.04, 0.70, 0.96, 0.98, deep, 10, 0.10, -0.7, 1.25)
    t.wear(light, 3, 1.5)


def _canopy(t, col, rng, apples):
    light = mix(CANOPY_L, (196, 216, 132), 0.42)
    dark = mix(CANOPY_D, (20, 30, 14), 0.42)
    deep = mix(CANOPY_D, (8, 12, 6), 0.52)
    mid = col
    mid_l = mix(mid, CANOPY_L, 0.45)
    bands_v(t, mid, rng, mix(mid, CANOPY_L, 0.30), dark)
    t.blobs(deep, 16, 0.04, 0.06, 0.96, 0.96, 0.060)
    t.blobs(mix(dark, deep, 0.30), 18, 0.04, 0.06, 0.96, 0.96, 0.050)
    # branches showing through the leaves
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
    # apples (#C97A3F) hanging in the outer foliage
    if apples:
        for _ in range(16):
            cu = rng.uniform(0.10, 0.90)
            cv = rng.uniform(0.10, 0.86)
            r = rng.uniform(0.030, 0.044)
            t.ell(cu + 0.008, cv + 0.012, r * 1.08, r * 1.08, deep)
            t.ell(cu, cv, r, r * 0.96, ORANGE)
            t.ell(cu - r * 0.28, cv - r * 0.30, r * 0.46, r * 0.42, mix(ORANGE, (255, 224, 176), 0.52))
            t.ell(cu + r * 0.30, cv + r * 0.34, r * 0.40, r * 0.36, mix(ORANGE, RUST, 0.55))
            t.line([(cu, cv - r * 0.9), (cu + r * 0.25, cv - r * 1.35)], mix(WOOD_D, dark, 0.30), 1.4)
            t.ell(cu + r * 0.45, cv - r * 1.25, r * 0.36, r * 0.20, mix(CANOPY_L, light, 0.30))
    # hanging leaf runners, dark crevice hatch and light hatch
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


def paint_canopy_apples(t, col, rng):
    # FO4-CANOPY: 3 clean bands, crisp leaf polygons, apple dots.
    light = mix(col, CANOPY_L, 0.72)
    dark = mix(col, CANOPY_D, 0.68)
    deep = mix(CANOPY_D, (14, 20, 10), 0.50)
    bands3(t, light, col, dark)
    for i in range(8):
        cu = 0.14 + (i % 4) * 0.24
        cv = 0.22 + (i // 4) * 0.40
        r = 0.11
        cc = mix(col, light if i % 2 == 0 else dark, 0.35)
        pts = [(cu + r * (1 if k in (0, 3, 4) else -1), cv + r * (1 if k in (0, 1, 2) else -1)) for k in range(8)]
        t.poly(pts, cc)
        t.line(pts + [pts[0]], deep, 1.4)
        t.line([(cu - r * 0.4, cv), (cu + r * 0.4, cv)], deep, 1.0)
    for u, v in ((0.20, 0.30), (0.46, 0.24), (0.72, 0.34), (0.30, 0.66), (0.58, 0.72), (0.82, 0.62)):
        t.rect(u - 0.025, v - 0.025, u + 0.025, v + 0.025, ORANGE)
        t.line([(u - 0.025, v - 0.025), (u + 0.025, v - 0.025), (u + 0.025, v + 0.025), (u - 0.025, v + 0.025), (u - 0.025, v - 0.025)], deep, 1.2)
    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)


def paint_canopy_plain(t, col, rng):
    # FO4-CANOPYPLAIN: 3 clean bands, crisp leaf polygons.
    light = mix(col, CANOPY_L, 0.72)
    dark = mix(col, CANOPY_D, 0.68)
    deep = mix(CANOPY_D, (14, 20, 10), 0.50)
    bands3(t, light, col, dark)
    for i in range(8):
        cu = 0.14 + (i % 4) * 0.24
        cv = 0.22 + (i // 4) * 0.40
        r = 0.11
        cc = mix(col, light if i % 2 == 0 else dark, 0.35)
        pts = [(cu + r * (1 if k in (0, 3, 4) else -1), cv + r * (1 if k in (0, 1, 2) else -1)) for k in range(8)]
        t.poly(pts, cc)
        t.line(pts + [pts[0]], deep, 1.4)
        t.line([(cu - r * 0.4, cv), (cu + r * 0.4, cv)], deep, 1.0)
    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)


def paint_tractor_body(t, col, rng):
    light = mix(col, (250, 214, 160), 0.46)
    dark = mix(col, RUST, 0.70)
    deep = mix(RUST_D, (24, 14, 10), 0.46)
    grille = IRON
    grille_l = mix(IRON, (206, 216, 224), 0.42)
    grille_d = mix(IRON, (18, 22, 26), 0.50)
    bands_v(t, col, rng, light, dark)
    # hood panels: horizontal seam lines and a centre crease
    for v in (0.30, 0.58, 0.80):
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.40), 1.0)
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.7)
    t.line([(0.0, 0.092), (1.0, 0.092)], mix(col, light, 0.40), 1.0)
    # front grille (#56606A) with vertical slats and round headlights
    t.rect(0.20, 0.26, 0.80, 0.70, grille_d)
    t.rect(0.23, 0.29, 0.77, 0.67, grille)
    for k in range(7):
        u = 0.26 + 0.075 * k
        t.rect(u, 0.30, u + 0.030, 0.66, grille_d)
        t.rect(u, 0.30, u + 0.010, 0.66, grille_l)
    t.line([(0.23, 0.29), (0.77, 0.29)], deep, 1.8)
    t.line([(0.23, 0.67), (0.77, 0.67)], deep, 1.8)
    t.line([(0.23, 0.29), (0.23, 0.67)], deep, 1.8)
    t.line([(0.77, 0.29), (0.77, 0.67)], deep, 1.8)
    for hu in (0.12, 0.88):
        t.ell(hu, 0.20, 0.055, 0.050, deep)
        t.ell(hu, 0.20, 0.042, 0.038, mix(col, light, 0.30))
        t.ell(hu, 0.20, 0.030, 0.027, mix(light, (255, 244, 210), 0.50))
        t.ell(hu - 0.010, 0.19, 0.012, 0.010, (255, 250, 232))
    # fender arcs and rust patches (#A6512A)
    for (cu, cv, ru, rv) in ((0.10, 0.86, 0.16, 0.12), (0.90, 0.86, 0.16, 0.12)):
        t.ell(cu, cv, ru, rv, mix(dark, deep, 0.30))
        t.ell(cu, cv, ru * 0.82, rv * 0.78, mix(col, dark, 0.40))
        t.line([(cu - ru, cv), (cu + ru, cv)], deep, 1.6)
    for _ in range(8):
        cu = rng.uniform(0.06, 0.90)
        cv = rng.uniform(0.12, 0.86)
        ru = rng.uniform(0.03, 0.07)
        t.ell(cu, cv, ru, ru * 0.62, mix(RUST, RUST_D, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, mix(RUST_L, col, 0.30))
    # exhaust stack and rivets
    t.rect(0.86, 0.06, 0.92, 0.30, grille)
    t.rect(0.86, 0.06, 0.88, 0.30, grille_l)
    t.line([(0.92, 0.06), (0.92, 0.30)], deep, 1.5)
    t.rect(0.84, 0.04, 0.94, 0.08, grille_d)
    for u in (0.08, 0.30, 0.50, 0.70, 0.92):
        nail(t, u, 0.33, deep, mix(light, (255, 244, 214), 0.42), 0.010, 0.012)
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.66, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.08, 0.96, 0.50, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.12, 0.88)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 244, 214), 0.22), 8, 0.09, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.24, 0.32, 0.76, 0.64, grille_d, 8, 0.07, -0.8, 1.1)
    t.wear(light, 4, 1.4)


def _wheel(t, col, rng, hub):
    light = mix(col, (120, 116, 110), 0.42)
    dark = mix(col, WOOD_D, 0.62)
    deep = mix(col, (6, 6, 6), 0.50)
    hub_l = mix(hub, (250, 226, 190), 0.42)
    hub_d = mix(hub, (24, 16, 10), 0.50)
    bands_v(t, col, rng, light, dark)
    # wheel face (u=z, v=y): tire ring with tread lugs, sidewall and hub
    cx, cy = 0.5, 0.5
    t.ell(cx, cy, 0.50, 0.50, deep)
    t.ell(cx, cy, 0.47, 0.47, col)
    # tread lugs around the rim
    for k in range(18):
        a = 2.0 * math.pi * k / 18.0
        cu = cx + 0.415 * math.cos(a)
        cv = cy + 0.415 * math.sin(a)
        t.ell(cu, cv, 0.052, 0.052, mix(col, dark, 0.55))
        t.ell(cu - 0.008, cv - 0.008, 0.030, 0.030, mix(col, light, 0.34))
    t.ring(cx, cy, 0.36, 0.36, deep, 2.6, 28)
    t.ring(cx, cy, 0.34, 0.34, mix(col, light, 0.30), 1.6, 28)
    # sidewall ring and hub
    t.ell(cx, cy, 0.30, 0.30, mix(col, dark, 0.40))
    t.ell(cx, cy, 0.26, 0.26, mix(col, light, 0.20))
    t.ell(cx, cy, 0.20, 0.20, hub)
    t.ell(cx - 0.03, cy - 0.035, 0.13, 0.13, hub_l)
    t.ell(cx + 0.03, cy + 0.035, 0.11, 0.11, hub_d)
    t.ell(cx, cy, 0.075, 0.075, hub)
    t.ell(cx - 0.012, cy - 0.014, 0.040, 0.040, hub_l)
    t.ring(cx, cy, 0.20, 0.20, deep, 2.2, 22)
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0 + 0.3
        bu = cx + 0.145 * math.cos(a)
        bv = cy + 0.145 * math.sin(a)
        t.ell(bu, bv, 0.022, 0.022, deep)
        t.ell(bu - 0.006, bv - 0.006, 0.010, 0.010, hub_l)
    # corner tread shading, hatch on the dark rubber
    t.rect(0.0, 0.0, 1.0, 0.04, deep)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.04, 0.96, 0.96, 0.030)
    t.blobs(mix(col, light, 0.40), 8, 0.06, 0.06, 0.94, 0.94, 0.024)
    t.hatch(0.03, 0.03, 0.97, 0.20, deep, 8, 0.08, -0.55, 1.15)
    t.hatch(0.03, 0.80, 0.97, 0.98, deep, 11, 0.09, -0.7, 1.25)
    t.hatch(0.10, 0.10, 0.90, 0.90, deep, 12, 0.07, -0.8, 1.05)
    t.wear(mix(col, light, 0.4), 4, 1.4)


def paint_wheel_rear(t, col, rng):
    _wheel(t, col, rng, WOOD_L)


def paint_wheel_front(t, col, rng):
    _wheel(t, col, rng, WOOD_D)


def paint_seat(t, col, rng):
    light = mix(col, SEAT, 0.72)
    light_l = mix(SEAT, (206, 166, 124), 0.42)
    dark = mix(col, (16, 12, 10), 0.42)
    deep = mix(col, (6, 6, 6), 0.50)
    bands_v(t, col, rng, light, dark)
    # seat cushion band (v 0.10..0.46) and backrest band (v 0.56..0.90)
    t.rect(0.06, 0.10, 0.94, 0.46, SEAT)
    t.rect(0.06, 0.10, 0.94, 0.20, light_l)
    t.rect(0.06, 0.38, 0.94, 0.46, mix(SEAT, dark, 0.44))
    t.line([(0.06, 0.10), (0.94, 0.10)], deep, 1.8)
    t.line([(0.06, 0.46), (0.94, 0.46)], deep, 1.8)
    t.line([(0.06, 0.10), (0.06, 0.46)], deep, 1.7)
    t.line([(0.94, 0.10), (0.94, 0.46)], deep, 1.7)
    t.rect(0.10, 0.56, 0.90, 0.90, mix(SEAT, col, 0.30))
    t.rect(0.10, 0.56, 0.90, 0.64, mix(SEAT, light_l, 0.40))
    t.rect(0.10, 0.82, 0.90, 0.90, mix(SEAT, dark, 0.44))
    t.line([(0.10, 0.56), (0.90, 0.56)], deep, 1.8)
    t.line([(0.10, 0.90), (0.90, 0.90)], deep, 1.8)
    t.line([(0.10, 0.56), (0.10, 0.90)], deep, 1.7)
    t.line([(0.90, 0.56), (0.90, 0.90)], deep, 1.7)
    # stitched seams and a worn centre
    for u in (0.28, 0.5, 0.72):
        t.line([(u, 0.12), (u, 0.44)], mix(SEAT, dark, 0.50), 1.3)
        t.line([(u, 0.58), (u, 0.88)], mix(SEAT, dark, 0.50), 1.3)
    t.ell(0.5, 0.28, 0.20, 0.10, mix(SEAT, light_l, 0.34))
    # steering wheel painted on the top face (ring, spokes, hub)
    t.ring(0.5, 0.50, 0.34, 0.10, deep, 3.4, 24)
    t.ring(0.5, 0.50, 0.34, 0.10, SEAT, 2.0, 24)
    t.ring(0.5, 0.50, 0.34, 0.10, light_l, 0.9, 24)
    for a in (0.0, 2.094, 4.189):
        t.line([(0.5, 0.50), (0.5 + 0.30 * math.cos(a), 0.50 + 0.085 * math.sin(a))], deep, 2.6)
        t.line([(0.5, 0.50), (0.5 + 0.30 * math.cos(a), 0.50 + 0.085 * math.sin(a))], SEAT, 1.4)
    t.ell(0.5, 0.50, 0.075, 0.045, deep)
    t.ell(0.5, 0.50, 0.055, 0.032, light_l)
    t.ell(0.492, 0.492, 0.022, 0.014, deep)
    # pedestal shadow at the base, hatch
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.80, 0.96, 0.99, 0.030)
    t.blobs(mix(col, light, 0.44), 7, 0.06, 0.06, 0.94, 0.40, 0.026)
    t.hatch(0.03, 0.03, 0.97, 0.16, deep, 7, 0.08, -0.5, 1.1)
    t.hatch(0.03, 0.84, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.04, 0.50, 0.96, 0.94, deep, 8, 0.07, 0.72, 1.05)
    t.wear(light_l, 4, 1.4)


def _crate(t, col, rng, fruit):
    light = mix(col, (240, 230, 208), 0.42)
    light_l = mix(col, (252, 244, 226), 0.46)
    dark = mix(col, (26, 20, 14), 0.50)
    deep = mix(dark, (8, 6, 4), 0.42)
    olive = GRASS
    olive_l = mix(GRASS, GRASS_L, 0.42)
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
            nail(t, u, (v0 + v1) * 0.5, deep, mix(IRON, (232, 238, 244), 0.42), 0.010, 0.014)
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
    if fruit:
        # apples (#C97A3F) and leaves (#6E7048) heaped along the top band (v < 0.30)
        t.rect(0.10, 0.0, 0.90, 0.30, mix(dark, deep, 0.30))
        for _ in range(16):
            cu = rng.uniform(0.14, 0.86)
            cv = rng.uniform(0.05, 0.24)
            r = rng.uniform(0.045, 0.065)
            t.ell(cu + 0.010, cv + 0.014, r * 1.06, r * 1.04, deep)
            t.ell(cu, cv, r, r * 0.94, ORANGE)
            t.ell(cu - r * 0.28, cv - r * 0.30, r * 0.46, r * 0.40, mix(ORANGE, (255, 224, 176), 0.52))
            t.ell(cu + r * 0.30, cv + r * 0.34, r * 0.40, r * 0.34, mix(ORANGE, RUST, 0.55))
        for _ in range(9):
            cu = rng.uniform(0.12, 0.88)
            cv = rng.uniform(0.03, 0.26)
            t.ell(cu, cv, rng.uniform(0.035, 0.060), rng.uniform(0.018, 0.030), olive if rng.random() < 0.5 else olive_l)
            t.line([(cu - 0.04, cv), (cu + 0.04, cv + 0.01)], mix(olive, deep, 0.45), 1.1)
        t.line([(0.10, 0.30), (0.90, 0.30)], deep, 1.9)
        t.rect(0.10, 0.30, 0.90, 0.33, mix(col, light, 0.30))
        t.line([(0.10, 0.33), (0.90, 0.33)], deep, 1.6)
    # scuffs, damp base, cracks, hatching
    t.blobs(mix(dark, deep, 0.34), 9, 0.04, 0.74, 0.96, 0.99, 0.030)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.06, 0.96, 0.40, 0.028)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.12, 0.88)
    t.hatch(0.03, 0.02, 0.97, 0.12, deep, 7, 0.07, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.97, 0.99, deep, 11, 0.09, -0.7, 1.25)
    t.hatch(0.12, 0.40, 0.26, 0.58, deep, 5, 0.07, -0.8, 1.0)
    t.wear(light_l, 4, 1.4)


def paint_crate(t, col, rng):
    _crate(t, col, rng, False)


def paint_fruit_crate(t, col, rng):
    _crate(t, col, rng, True)


def paint_barrel(t, col, rng):
    light = mix(col, (224, 186, 146), 0.42)
    dark = mix(col, WOOD_D, 0.64)
    deep = mix(WOOD_D, (10, 8, 6), 0.44)
    iron_l = mix(IRON, (206, 216, 224), 0.42)
    iron_d = mix(IRON, (18, 22, 26), 0.50)
    bands_v(t, col, rng, light, dark)
    # vertical staves (v=0 top y 1.3, v=1 base y 0.3)
    ns = 10
    for k in range(ns):
        u0 = k / float(ns)
        u1 = (k + 1) / float(ns)
        rt = mix(col, light if k % 2 == 0 else dark, rng.uniform(0.08, 0.22))
        t.rect(u0 + 0.008, 0.0, u1 - 0.008, 1.0, rt)
        t.rect(u0 + 0.008, 0.0, u0 + 0.030, 1.0, mix(rt, light, 0.36))
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.6)
        grain_v(t, rt, light, dark, rng, 3, u0 + 0.02, u1 - 0.02, 0.04, 0.96)
    # three iron hoops (#56606A)
    for v in (0.14, 0.50, 0.86):
        t.rect(0.0, v - 0.045, 1.0, v + 0.045, IRON)
        t.rect(0.0, v - 0.045, 1.0, v - 0.020, iron_l)
        t.rect(0.0, v + 0.022, 1.0, v + 0.045, iron_d)
        t.line([(0.0, v - 0.045), (1.0, v - 0.045)], deep, 1.7)
        t.line([(0.0, v + 0.045), (1.0, v + 0.045)], deep, 1.7)
        for u in (0.10, 0.30, 0.50, 0.70, 0.90):
            nail(t, u, v, deep, mix(iron_l, (240, 246, 250), 0.42), 0.008, 0.012)
    # top rim and base shadow
    t.rect(0.0, 0.0, 1.0, 0.05, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.016, mix(light, (255, 244, 224), 0.28))
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.36))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.70, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.48), 7, 0.04, 0.06, 0.96, 0.40, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.10, 0.90)
    t.hatch(0.03, 0.04, 0.97, 0.18, mix(light, (255, 246, 230), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.84, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.22, 0.97, 0.42, deep, 7, 0.07, 0.72, 1.05)
    t.wear(light, 3, 1.4)


def paint_pallet(t, col, rng):
    light = mix(col, (246, 222, 186), 0.46)
    dark = mix(col, WOOD, 0.66)
    deep = mix(WOOD, (20, 12, 8), 0.48)
    bands_v(t, col, rng, light, dark)
    # slats across v (u=x along the 1.4 m length, v=z across 1.2 m): 5 boards with dark gaps
    nb = 5
    for k in range(nb):
        v0 = k / float(nb)
        v1 = (k + 1) / float(nb)
        h = v1 - v0
        rt = mix(col, light if k % 2 == 0 else dark, rng.uniform(0.08, 0.22))
        t.rect(0.0, v0 + 0.018, 1.0, v1 - 0.018, rt)
        t.rect(0.0, v0 + 0.018, 1.0, v0 + 0.018 + h * 0.26, mix(rt, light, 0.40))
        t.rect(0.0, v1 - 0.018 - h * 0.16, 1.0, v1 - 0.018, mix(rt, dark, 0.42))
        t.line([(0.0, v1 - 0.018), (1.0, v1 - 0.018)], deep, 1.7)
        t.line([(0.0, v0 + 0.018), (1.0, v0 + 0.018)], deep, 1.7)
        grain_h(t, mix(rt, dark, 0.10), mix(rt, light, 0.5), deep, rng, 4, 0.04, 0.96, v0 + 0.02, v1 - 0.02)
        for u in (0.10, 0.36, 0.64, 0.90):
            nail(t, u, (v0 + v1) * 0.5, deep, mix(IRON, (232, 238, 244), 0.42), 0.010, 0.012)
    # dark gaps between slats
    for k in range(nb + 1):
        v = k / float(nb)
        t.rect(0.0, max(0.0, v - 0.018), 1.0, min(1.0, v + 0.018), deep)
    # stringer shadows and a split slat
    t.line([(0.30, 0.0), (0.30, 1.0)], mix(dark, deep, 0.30), 2.0)
    t.line([(0.70, 0.0), (0.70, 1.0)], mix(dark, deep, 0.30), 2.0)
    t.line([(0.42, 0.42), (0.56, 0.46), (0.50, 0.56)], deep, 1.5)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.06, 0.96, 0.98, 0.026)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.94, 0.024)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.10, 0.90, vertical=False)
    t.hatch(0.03, 0.03, 0.97, 0.18, mix(light, (255, 248, 232), 0.22), 7, 0.08, -0.5, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.wear(light, 3, 1.4)


def paint_tilled_row(t, col, rng):
    light = mix(col, (150, 126, 100), 0.46)
    dark = mix(col, WOOD_D, 0.62)
    deep = mix(WOOD_D, (10, 8, 6), 0.46)
    bands_v(t, col, rng, light, dark)
    # furrows: dark valleys across v with lit ridge tops (v=z across the 1 m row)
    nf = 7
    for k in range(nf):
        v0 = k / float(nf)
        v1 = (k + 1) / float(nf)
        h = v1 - v0
        t.rect(0.0, v0, 1.0, v1, mix(col, light if k % 2 == 0 else dark, rng.uniform(0.06, 0.18)))
        t.rect(0.0, v0, 1.0, v0 + h * 0.30, mix(col, light, 0.40))
        t.rect(0.0, v1 - h * 0.34, 1.0, v1, mix(dark, deep, 0.40))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
        t.line([(0.0, v0 + 0.006), (1.0, v0 + 0.006)], mix(col, light, 0.50), 0.9)
    # clods and stones along the ridges
    for _ in range(22):
        cu = rng.uniform(0.03, 0.97)
        cv = rng.uniform(0.04, 0.96)
        r = rng.uniform(0.018, 0.040)
        t.ell(cu + 0.006, cv + 0.008, r * 1.06, r * 0.72, deep)
        t.ell(cu, cv, r, r * 0.66, mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.25, 0.55)))
        t.ell(cu - r * 0.2, cv - r * 0.2, r * 0.5, r * 0.3, mix(col, light, 0.55))
    # sprout flecks (olive) and damp ends
    t.blobs(mix(GRASS, col, 0.40), 8, 0.04, 0.06, 0.96, 0.94, 0.020)
    t.rect(0.0, 0.0, 0.04, 1.0, mix(dark, deep, 0.30))
    t.rect(0.96, 0.0, 1.0, 1.0, mix(dark, deep, 0.34))
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.04, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.04, 0.96, 0.94, 0.026)
    t.hatch(0.03, 0.03, 0.97, 0.20, mix(light, (240, 220, 190), 0.22), 8, 0.08, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.97, 0.99, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.36, 0.97, 0.62, deep, 8, 0.08, 0.72, 1.05)
    t.wear(light, 4, 1.4)


def paint_fence_rail(t, col, rng):
    light = mix(col, (244, 216, 176), 0.44)
    light_l = mix(col, (250, 232, 204), 0.42)
    dark = mix(col, WOOD, 0.66)
    deep = mix(WOOD_D, (16, 10, 8), 0.46)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 14)
    t.rect(0.0, 0.0, 1.0, 0.20, mix(col, light, 0.36))
    t.rect(0.0, 0.0, 1.0, 0.07, light_l)
    t.line([(0.0, 0.20), (1.0, 0.20)], deep, 1.4)
    t.rect(0.0, 0.78, 1.0, 1.0, mix(dark, deep, 0.34))
    t.line([(0.0, 0.78), (1.0, 0.78)], deep, 1.5)
    # post joints at u 0.043, 0.5, 0.957 with nails and wear shadow
    for u in (0.043, 0.50, 0.957):
        t.rect(max(0.0, u - 0.045), 0.0, min(1.0, u + 0.045), 1.0, mix(col, dark, 0.34))
        t.rect(max(0.0, u - 0.045), 0.0, max(0.0, u - 0.020), 1.0, mix(col, dark, 0.48))
        t.line([(u + 0.045, 0.0), (u + 0.045, 1.0)], deep, 1.5)
        t.line([(u - 0.045, 0.0), (u - 0.045, 1.0)], deep, 1.5)
        nail(t, u, 0.34, deep, mix(IRON, (232, 238, 244), 0.42), 0.008, 0.016)
        nail(t, u, 0.62, deep, mix(IRON, (232, 238, 244), 0.42), 0.008, 0.016)
    # split rail: a long split with a lifted splinter and knots
    t.line([(0.20, 0.42), (0.30, 0.50), (0.27, 0.64), (0.34, 0.70)], deep, 1.6)
    t.poly([(0.30, 0.50), (0.36, 0.46), (0.33, 0.62)], mix(light, light_l, 0.34))
    t.line([(0.70, 0.36), (0.76, 0.46), (0.72, 0.54)], deep, 1.5)
    for (ku, kv) in ((0.64, 0.44), (0.86, 0.60), (0.14, 0.56)):
        t.ell(ku, kv, 0.022, 0.040, deep)
        t.ell(ku, kv, 0.012, 0.024, mix(dark, col, 0.40))
    t.rect(0.0, 0.0, 0.035, 1.0, mix(STONE, col, 0.40))
    t.rect(0.965, 0.0, 1.0, 1.0, mix(STONE, col, 0.40))
    t.line([(0.035, 0.0), (0.035, 1.0)], deep, 1.5)
    t.line([(0.965, 0.0), (0.965, 1.0)], deep, 1.5)
    t.blobs(mix(GRASS, col, 0.40), 6, 0.08, 0.80, 0.92, 0.98, 0.022)
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.76, 0.96, 0.99, 0.024)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.34, 0.022)
    cracks(t, rng, deep, 4, 0.08, 0.92, 0.14, 0.86, vertical=False)
    t.hatch(0.03, 0.03, 0.97, 0.24, mix(light_l, (255, 248, 232), 0.22), 9, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.97, 0.98, deep, 11, 0.10, -0.7, 1.25)
    t.wear(light_l, 4, 1.4)


D = {
    "Ground_Slab": paint_ground, "Barn_Body": paint_barn_body, "Barn_Roof": paint_barn_roof,
    "Barn_Door": paint_barn_door, "Barn_Win_L": paint_barn_win, "Barn_Win_R": paint_barn_win,
    "Silo_Body": paint_silo_body, "Silo_Cap": paint_silo_cap, "Silo_Ladder": paint_silo_ladder,
    "Shed_Body": paint_shed_body, "Shed_Roof": paint_shed_roof,
    "Shed_Post_L": paint_shed_post, "Shed_Post_R": paint_shed_post,
    "Tree1_Trunk": paint_trunk, "Tree1_Canopy": paint_canopy_apples,
    "Tree2_Trunk": paint_trunk, "Tree2_Canopy": paint_canopy_apples,
    "Tree3_Trunk": paint_trunk, "Tree3_Canopy": paint_canopy_plain,
    "Tree4_Trunk": paint_trunk, "Tree4_Canopy": paint_canopy_apples,
    "Tractor_Body": paint_tractor_body,
    "Tractor_Wheel_RL": paint_wheel_rear, "Tractor_Wheel_RR": paint_wheel_rear,
    "Tractor_Wheel_FL": paint_wheel_front, "Tractor_Wheel_FR": paint_wheel_front,
    "Tractor_Seat": paint_seat,
    "Crate_1": paint_crate, "Crate_2": paint_crate,
    "Fruit_Crate_1": paint_fruit_crate, "Fruit_Crate_2": paint_fruit_crate,
    "Barrel": paint_barrel, "Pallet_1": paint_pallet, "Pallet_2": paint_pallet,
    "Tilled_Row_1": paint_tilled_row, "Tilled_Row_2": paint_tilled_row, "Tilled_Row_3": paint_tilled_row,
    "Fence_Post_1": paint_fence_post, "Fence_Post_2": paint_fence_post, "Fence_Post_3": paint_fence_post,
    "Fence_Rail_Top": paint_fence_rail, "Fence_Rail_Low": paint_fence_rail,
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
    rng = random.Random(0xFA4A0C4D)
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
