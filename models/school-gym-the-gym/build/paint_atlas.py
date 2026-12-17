"""# fixpass1-school-gym-the-gym-atlas
Hand-painted 1024 px atlas for school-gym-the-gym (system Python + PIL).

29 tiles: Ground_Slab, Body, Roof 256 px; Foundation, Entry_Block,
Entry_Pediment, Win_PosX_1..5, Win_NegX_1..5 160 px; Door_Leaf_L/R, Step_1..3,
Door_Lantern_L/R, Name_Tablet, Back_Door, Back_Window, Gable_Vent, Weed_Front,
Weed_Rear 128 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec rows; no readable lettering (the stone name tablet is
blank, doors are blank, the apron has faded court lines only, no banner, no
mascot, no logo); barrel roof is sage-grey (#8B939C / #6E7048 / #56606A with
#A6512A rust streaks), mid value, not near-black; windows are sepia painted
glass, not transparent; lantern lenses are warm paint, no emission.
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
                   "school-gym-the-gym-paint.png")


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
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)


def cracks(t, rng, c, n=2, u0=0.1, u1=0.9, v0=0.2, v1=0.9, vertical=True, w=1.2):
    for _ in range(n):
        u = rng.uniform(u0, u1)
        v = rng.uniform(v0, v1 - 0.15)
        pts = [(u, v)]
        for _k in range(4):
            if vertical:
                pts.append((u + rng.uniform(-0.05, 0.05), pts[-1][1] + rng.uniform(0.03, 0.08)))
            else:
                pts.append((pts[-1][0] + rng.uniform(0.03, 0.08), v + rng.uniform(-0.04, 0.04)))
        t.line(pts, c, w)


# ------------------------------------------------------------------ palette --
ASPHALT = H("#7A756C")
CREAM = H("#D6C3A3")
CRACK = H("#56606A")
WEED = H("#6E7048")
STONE = H("#8C7A64")
DAMP = H("#6A5040")
BRICK = H("#984436")
BRICK_D = H("#6A2E25")
BRICK_L = H("#B8664F")
ROOF = H("#8B939C")
SAGE = H("#6E7048")
SEAM = H("#56606A")
RUST = H("#A6512A")
SAND = H("#A8946F")
DOOR = H("#4E5434")
DOOR_L = H("#6E7048")
GLASS = H("#3B4A5A")
BRASS = H("#C9AA56")
IRON_D = H("#43332A")
CONC = H("#B4B2A6")
MOSS = H("#5A7830")
MOSS_D = H("#384820")
MOSS_L = H("#7C9648")


# ------------------------------------------------------------------ painters -
def paint_apron(t, col, rng):
    light = mix(col, (214, 208, 196), 0.40)
    dark = mix(col, CRACK, 0.55)
    deep = mix(CRACK, (18, 20, 24), 0.45)
    line_c = mix(CREAM, col, 0.25)
    line_l = mix(CREAM, (255, 250, 235), 0.30)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], mix(col, dark, 0.40))
    for _ in range(70):
        cu = rng.uniform(0.02, 0.98); cv = rng.uniform(0.02, 0.98)
        ru = rng.uniform(0.004, 0.010)
        t.ell(cu, cv, ru, ru * 0.8, mix(col, light if rng.random() < 0.5 else deep, rng.uniform(0.25, 0.55)))
    # faded court lines (#D6C3A3), plan view: u = x, v = z
    # boundary
    t.line([(0.10, 0.05), (0.90, 0.05), (0.90, 0.95), (0.10, 0.95), (0.10, 0.05)], line_c, 2.6)
    t.line([(0.115, 0.06), (0.885, 0.06)], line_l, 1.0)
    # centre line and centre circle
    t.line([(0.10, 0.50), (0.90, 0.50)], line_c, 2.4)
    t.ring(0.50, 0.50, 0.115, 0.115, line_c, 2.4, 24)
    t.ring(0.50, 0.50, 0.115, 0.115, line_l, 0.9, 24)
    # keys at both ends and free-throw circles
    for (v0, v1, vc) in ((0.05, 0.19, 0.19), (0.95, 0.81, 0.81)):
        t.line([(0.36, v0), (0.36, v1), (0.64, v1), (0.64, v0)], line_c, 2.4)
        t.ring(0.50, vc, 0.10, 0.075, line_c, 2.2, 20)
    # worn paint: break the lines with asphalt dabs
    for _ in range(40):
        cu = rng.uniform(0.08, 0.92); cv = rng.uniform(0.04, 0.96)
        ru = rng.uniform(0.010, 0.030); rv = rng.uniform(0.006, 0.018)
        t.ell(cu, cv, ru, rv, mix(col, dark, rng.uniform(0.10, 0.40)))
    # cracks (#56606A)
    cracks(t, rng, deep, 6, 0.06, 0.94, 0.06, 0.92, vertical=True, w=1.4)
    cracks(t, rng, deep, 4, 0.06, 0.92, 0.08, 0.90, vertical=False, w=1.2)
    # weeds (#6E7048) in the cracks and along the edges
    for _ in range(26):
        cu = rng.choice([rng.uniform(0.02, 0.98), rng.uniform(0.02, 0.08), rng.uniform(0.92, 0.98)])
        cv = rng.choice([rng.uniform(0.01, 0.06), rng.uniform(0.94, 0.99), rng.uniform(0.02, 0.98)])
        ru = rng.uniform(0.020, 0.055); rv = rng.uniform(0.012, 0.030)
        t.ell(cu + 0.004, cv + 0.004, ru, rv, deep)
        t.ell(cu, cv, ru, rv, jit(WEED, rng, 8))
        t.ell(cu - ru * 0.22, cv - rv * 0.24, ru * 0.56, rv * 0.50, mix(MOSS_L, WEED, 0.35))
    t.hatch(0.03, 0.70, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_brick(t, col, rng):
    light = mix(BRICK_L, (240, 190, 160), 0.35)
    dark = mix(BRICK_D, (26, 12, 10), 0.35)
    deep = mix(BRICK_D, (14, 6, 6), 0.45)
    stone_l = mix(CREAM, (255, 250, 235), 0.30)
    stone_d = mix(CREAM, STONE, 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.22), (0, 0.28)], mix(col, light, 0.25))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.35))
    # brick courses: v=0 is the wall top y 6.85, v=1 the wall bottom y 0.65
    rows = 22
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        c = mix(BRICK, BRICK_L, 0.30 if k % 2 == 0 else 0.10)
        t.rect(0.0, v0, 1.0, v1, jit(c, rng, 4))
        t.line([(0.0, v0), (1.0, v0)], deep, 1.4)
        t.line([(0.0, v0 + 0.006), (1.0, v0 + 0.006)], mix(BRICK, light, 0.40), 0.8)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 16):
            u = (j + off) / 16.0
            if u < 0.995:
                t.line([(u, v0), (u, v1)], deep, 1.1)
    # worn brick patches (#B8664F)
    for _ in range(26):
        cu = rng.uniform(0.03, 0.97); cv = rng.uniform(0.04, 0.82)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.012, 0.025)
        t.ell(cu, cv, ru, rv, mix(BRICK_L, col, rng.uniform(0.15, 0.50)))
        t.ell(cu - ru * 0.2, cv - rv * 0.2, ru * 0.5, rv * 0.45, mix(BRICK_L, (255, 230, 210), 0.30))
    # stone base paint (#D6C3A3) along the bottom of the wall
    t.rect(0.0, 0.86, 1.0, 1.0, stone_d)
    t.rect(0.0, 0.86, 1.0, 0.885, stone_l)
    t.rect(0.0, 0.86, 1.0, 0.875, deep)
    for j in range(1, 8):
        u = j / 8.0
        t.line([(u, 0.885), (u, 1.0)], mix(stone_d, deep, 0.35), 1.2)
    t.rect(0.0, 0.985, 1.0, 1.0, mix(stone_d, deep, 0.35))
    # moss and damp at the base
    for _ in range(10):
        cu = rng.uniform(0.03, 0.97); cv = rng.uniform(0.90, 0.99)
        ru = rng.uniform(0.03, 0.07); rv = rng.uniform(0.012, 0.028)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
    t.hatch(0.03, 0.72, 0.97, 0.86, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.04, 0.97, 0.22, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_roof(t, col, rng):
    light = mix(col, (226, 230, 234), 0.40)
    dark = mix(col, SEAM, 0.55)
    deep = mix(SEAM, (18, 22, 28), 0.45)
    sage_l = mix(SAGE, (150, 160, 110), 0.35)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # sage weathering bands (#6E7048) along the barrel
    for _ in range(18):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.04, 0.92)
        ru = rng.uniform(0.04, 0.10); rv = rng.uniform(0.03, 0.08)
        t.ell(cu, cv, ru, rv, mix(SAGE, col, rng.uniform(0.20, 0.55)))
        t.ell(cu - ru * 0.2, cv - rv * 0.2, ru * 0.5, rv * 0.45, mix(sage_l, col, 0.30))
    # standing seams across the roof (#56606A): lines along u at constant v (z)
    n = 11
    for k in range(1, n):
        v = k / float(n)
        t.line([(0.0, v), (1.0, v)], deep, 2.4)
        t.line([(0.0, v - 0.010), (1.0, v - 0.010)], mix(col, light, 0.45), 1.2)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, dark, 0.35), 1.2)
    # panel joints along z (vertical in v)
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.0), (u, 1.0)], mix(col, dark, 0.30), 1.4)
    # rust streaks (#A6512A) running along z from the seams
    for _ in range(16):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.04, 0.70); ln = rng.uniform(0.10, 0.26)
        t.line([(u, v), (u + rng.uniform(-0.015, 0.015), v + ln)],
               mix(RUST, col, rng.uniform(0.15, 0.45)), rng.uniform(1.6, 2.8))
        t.ell(u, v, 0.014, 0.020, mix(RUST, deep, 0.25))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_foundation(t, col, rng):
    light = mix(col, (240, 238, 228), 0.40)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    damp_l = mix(DAMP, STONE, 0.35)
    damp_d = mix(DAMP, (20, 14, 10), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # stone blocks: v=0 top y 0.65, v=1 bottom y 0.15
    for k in range(1, 4):
        v = k / 4.0
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.35), 0.9)
    for k in range(4):
        v0 = k / 4.0; v1 = (k + 1) / 4.0
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 8):
            u = (j + off) / 8.0
            if u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.3)
    # damp band (#6A5040) along the bottom
    t.rect(0.0, 0.62, 1.0, 1.0, mix(DAMP, col, 0.35))
    for _ in range(14):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.40, 0.66); ln = rng.uniform(0.08, 0.20)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + ln)], mix(damp_l, col, rng.uniform(0.10, 0.40)),
               rng.uniform(1.4, 2.4))
    t.rect(0.0, 0.94, 1.0, 1.0, damp_d)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.08, 0.60, vertical=True, w=1.3)
    t.hatch(0.03, 0.72, 0.97, 0.97, damp_d, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_entry(t, col, rng):
    light = mix(BRICK_L, (240, 190, 160), 0.35)
    dark = mix(BRICK_D, (26, 12, 10), 0.35)
    deep = mix(BRICK_D, (14, 6, 6), 0.45)
    stone_l = mix(CREAM, (255, 250, 235), 0.30)
    stone_d = mix(CREAM, STONE, 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.22), (0, 0.28)], mix(col, light, 0.25))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.35))
    # brick courses: v=0 top y 5.45, v=1 bottom y 0.65
    rows = 16
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        c = mix(BRICK, BRICK_L, 0.30 if k % 2 == 0 else 0.10)
        t.rect(0.0, v0, 1.0, v1, jit(c, rng, 4))
        t.line([(0.0, v0), (1.0, v0)], deep, 1.4)
        t.line([(0.0, v0 + 0.008), (1.0, v0 + 0.008)], mix(BRICK, light, 0.40), 0.8)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 10):
            u = (j + off) / 10.0
            if u < 0.995:
                t.line([(u, v0), (u, v1)], deep, 1.1)
    # stone trim (#D6C3A3): cornice band at the top and quoins at the sides
    t.rect(0.0, 0.0, 1.0, 0.10, stone_d)
    t.rect(0.0, 0.0, 1.0, 0.035, stone_l)
    t.rect(0.0, 0.085, 1.0, 0.10, deep)
    for j in range(1, 6):
        u = j / 6.0
        t.line([(u, 0.0), (u, 0.085)], mix(stone_d, deep, 0.35), 1.2)
    for (u0, u1) in ((0.0, 0.07), (0.93, 1.0)):
        t.rect(u0, 0.10, u1, 1.0, stone_d)
        t.rect(u0, 0.10, u0 + 0.02, 1.0, stone_l)
        for k in range(1, 9):
            v = 0.10 + k * 0.10
            t.line([(u0, v), (u1, v)], mix(stone_d, deep, 0.35), 1.2)
    # worn brick patches
    for _ in range(14):
        cu = rng.uniform(0.10, 0.90); cv = rng.uniform(0.14, 0.90)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.012, 0.025)
        t.ell(cu, cv, ru, rv, mix(BRICK_L, col, rng.uniform(0.15, 0.50)))
    t.hatch(0.10, 0.72, 0.90, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.10, 0.12, 0.90, 0.30, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_pediment(t, col, rng):
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    shadow = mix(BRICK_D, col, 0.35)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], light)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], dark)
    # stone blocks
    for k in range(1, 4):
        v = k / 4.0
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], light, 0.9)
    for k in range(4):
        v0 = k / 4.0; v1 = (k + 1) / 4.0
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 8):
            u = (j + off) / 8.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.2)
    # cornice: top band lighter, bottom shadow band (#984436 shadow)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.45))
    t.rect(0.0, 0.10, 1.0, 0.13, deep)
    t.rect(0.0, 0.84, 1.0, 1.0, shadow)
    t.rect(0.0, 0.84, 1.0, 0.87, mix(shadow, deep, 0.35))
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.12, 0.84, vertical=True, w=1.3)
    t.hatch(0.03, 0.74, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_window(t, col, rng):
    arch = CREAM
    arch_l = mix(CREAM, (255, 250, 235), 0.35)
    arch_d = mix(CREAM, SAND, 0.45)
    sill = SAND
    sill_l = mix(SAND, (240, 220, 190), 0.35)
    sill_d = mix(SAND, (50, 40, 28), 0.45)
    glass_l = mix(GLASS, (140, 150, 160), 0.35)
    glass_d = mix(GLASS, (16, 20, 26), 0.40)
    t.fill(jit(arch, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], arch_l)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], arch_d)
    # stone arch frame: outer border and arched head (v=0 is the window top y 4.7)
    t.rect(0.0, 0.0, 0.10, 1.0, arch_d)
    t.rect(0.90, 0.0, 1.0, 1.0, arch_d)
    t.rect(0.0, 0.0, 0.04, 1.0, arch_l)
    t.rect(0.96, 0.0, 1.0, 1.0, arch_d)
    # arch head: cream voussoirs around the top
    for k in range(7):
        a0 = math.pi * (k / 7.0)
        a1 = math.pi * ((k + 1) / 7.0)
        u0 = 0.5 - 0.40 * math.cos(a0); v0 = 0.26 - 0.20 * math.sin(a0)
        u1 = 0.5 - 0.40 * math.cos(a1); v1 = 0.26 - 0.20 * math.sin(a1)
        t.line([(u0, v0), (u1, v1)], arch_d, 2.0)
        t.line([(u0, v0 - 0.012), (u1, v1 - 0.012)], arch_l, 1.0)
    # sepia glass panes (painted, no transparency) inside the arch
    pts = [(0.12, 0.90), (0.12, 0.26)]
    for k in range(1, 12):
        a = math.pi * (1.0 - k / 12.0)
        pts.append((0.5 - 0.38 * math.cos(a), 0.26 - 0.17 * math.sin(a)))
    pts += [(0.88, 0.26), (0.88, 0.90)]
    t.poly(pts, glass_d)
    pts2 = [(0.14, 0.88), (0.14, 0.26)]
    for k in range(1, 12):
        a = math.pi * (1.0 - k / 12.0)
        pts2.append((0.5 - 0.36 * math.cos(a), 0.26 - 0.15 * math.sin(a)))
    pts2 += [(0.86, 0.26), (0.86, 0.88)]
    t.poly(pts2, GLASS)
    # glass value bands and reflections
    t.poly([(0.14, 0.30), (0.86, 0.30), (0.86, 0.40), (0.14, 0.46)], glass_l)
    for (u0, v0, u1, v1) in ((0.14, 0.46, 0.46, 0.88), (0.54, 0.46, 0.86, 0.88)):
        t.line([(u0 + 0.06, v1 - 0.06), (u0 + 0.16, v0 + 0.06)], mix(glass_l, (255, 250, 235), 0.35), 1.6)
        t.line([(u0 + 0.12, v1 - 0.05), (u0 + 0.22, v0 + 0.07)], mix(glass_l, (255, 250, 235), 0.20), 1.0)
    # mullions: vertical centre bar and horizontal bars
    t.rect(0.46, 0.10, 0.54, 0.90, arch_d)
    t.rect(0.47, 0.10, 0.50, 0.90, arch_l)
    for v in (0.46, 0.68):
        t.rect(0.10, v, 0.90, v + 0.05, arch_d)
        t.rect(0.10, v, 0.90, v + 0.015, arch_l)
    # stone sill (#A8946F) at the bottom
    t.rect(0.0, 0.90, 1.0, 1.0, sill_d)
    t.rect(0.0, 0.90, 1.0, 0.955, sill)
    t.rect(0.0, 0.90, 1.0, 0.92, sill_l)
    t.rect(0.0, 0.975, 1.0, 1.0, sill_d)
    # hatching on the dark glass step and wear
    t.hatch(0.14, 0.72, 0.86, 0.88, glass_d, 8, 0.06, -0.7, 1.1)
    t.hatch(0.14, 0.50, 0.44, 0.66, glass_d, 4, 0.06, -0.7, 1.1)
    t.hatch(0.54, 0.50, 0.86, 0.66, glass_d, 4, 0.06, -0.7, 1.1)
    t.wear(arch_l, 3, 1.3)


def paint_door(t, col, rng, handle_side="r", glass=True):
    light = mix(DOOR_L, (170, 176, 120), 0.35)
    dark = mix(DOOR, (16, 20, 10), 0.40)
    deep = mix(DOOR, (10, 12, 6), 0.50)
    brass_l = mix(BRASS, (255, 240, 180), 0.40)
    brass_d = mix(BRASS, (70, 52, 18), 0.45)
    glass_l = mix(GLASS, (140, 150, 160), 0.35)
    glass_d = mix(GLASS, (16, 20, 26), 0.40)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.22), (0, 0.28)], mix(col, light, 0.25))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # outer stile and rail frame
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, dark, 0.30))
    t.rect(0.0, 0.94, 1.0, 1.0, mix(col, dark, 0.35))
    t.rect(0.0, 0.0, 0.07, 1.0, mix(col, dark, 0.25))
    t.rect(0.93, 0.0, 1.0, 1.0, mix(col, dark, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.025, light)
    t.rect(0.0, 0.0, 0.025, 1.0, light)
    # recessed panels (#6E7048 outlines)
    panels = [(0.13, 0.10, 0.87, 0.40), (0.13, 0.46, 0.87, 0.90)] if glass else \
             [(0.13, 0.10, 0.87, 0.44), (0.13, 0.50, 0.87, 0.90)]
    for (u0, v0, u1, v1) in panels:
        t.rect(u0, v0, u1, v1, mix(col, dark, 0.25))
        t.rect(u0 + 0.025, v0 + 0.025, u1 - 0.025, v1 - 0.025, mix(col, DOOR_L, 0.35))
        t.rect(u0 + 0.025, v0 + 0.025, u1 - 0.025, v0 + 0.06, mix(DOOR_L, light, 0.35))
        t.rect(u0 + 0.025, v1 - 0.06, u1 - 0.025, v1 - 0.025, mix(col, dark, 0.30))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.8)
    if glass:
        # upper glass pane (#3B4A5A) with a cream/steel frame, no transparency
        gu0, gv0, gu1, gv1 = 0.20, 0.16, 0.80, 0.34
        t.rect(gu0 - 0.02, gv0 - 0.02, gu1 + 0.02, gv1 + 0.02, deep)
        t.rect(gu0, gv0, gu1, gv1, glass_d)
        t.rect(gu0 + 0.02, gv0 + 0.02, gu1 - 0.02, gv1 - 0.02, GLASS)
        t.poly([(gu0 + 0.02, gv0 + 0.02), (gu1 - 0.02, gv0 + 0.02), (gu1 - 0.02, gv0 + 0.06), (gu0 + 0.02, gv0 + 0.09)], glass_l)
        t.line([(gu0 + 0.06, gv1 - 0.04), (gu0 + 0.16, gv0 + 0.04)], mix(glass_l, (255, 250, 235), 0.35), 1.4)
        t.rect(0.47, gv0, 0.53, gv1, deep)
        t.rect(0.485, gv0, 0.505, gv1, mix(DOOR_L, light, 0.30))
        t.hatch(gu0 + 0.02, gv1 - 0.08, gu1 - 0.02, gv1 - 0.02, glass_d, 4, 0.05, -0.7, 1.0)
    # brass handle paint (#C9AA56) near the meeting edge
    if handle_side == "r":
        hu0, hu1 = 0.80, 0.88
    else:
        hu0, hu1 = 0.12, 0.20
    t.rect(hu0, 0.44, hu1, 0.56, brass_d)
    t.rect(hu0 + 0.01, 0.45, hu1 - 0.01, 0.55, BRASS)
    t.rect(hu0 + 0.01, 0.45, hu1 - 0.01, 0.48, brass_l)
    t.ell((hu0 + hu1) * 0.5, 0.50, 0.018, 0.024, brass_d)
    t.ell((hu0 + hu1) * 0.5, 0.50, 0.010, 0.014, brass_l)
    # kick plate at the bottom
    t.rect(0.07, 0.90, 0.93, 0.94, mix(STEEL_D if False else CRACK, col, 0.35))
    t.rect(0.07, 0.90, 0.93, 0.912, mix(CRACK, (200, 208, 214), 0.35))
    t.hatch(0.03, 0.76, 0.97, 0.97, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.04, 0.97, 0.22, light, 6, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_step(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # tread top band lighter, riser bottom darker
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.45))
    t.rect(0.0, 0.10, 1.0, 0.13, deep)
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.35))
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.13), (u, 0.86)], deep, 1.4)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.14, 0.86, vertical=True, w=1.3)
    t.blobs(mix(STONE, col, 0.35), 8, 0.06, 0.16, 0.94, 0.84, 0.045)
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_lantern(t, col, rng):
    frame = IRON_D
    frame_l = mix(CRACK, (200, 208, 214), 0.30)
    frame_d = mix(IRON_D, (14, 10, 8), 0.40)
    lens_l = mix(col, (255, 250, 235), 0.45)
    lens_d = mix(col, (120, 90, 50), 0.40)
    t.fill(jit(frame, rng, 4))
    # warm lens panes (paint only, no emission)
    for (u0, v0, u1, v1) in ((0.16, 0.16, 0.46, 0.50), (0.54, 0.16, 0.84, 0.50),
                             (0.16, 0.56, 0.46, 0.86), (0.54, 0.56, 0.84, 0.86)):
        t.rect(u0, v0, u1, v1, lens_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, col)
        t.rect(u0 + 0.04, v0 + 0.04, u1 - 0.04, v0 + (v1 - v0) * 0.55, lens_l)
        t.rect(u0 + 0.06, v0 + 0.06, u1 - 0.06, v0 + (v1 - v0) * 0.30, mix(col, (255, 250, 235), 0.60))
        t.hatch(u0 + 0.03, v1 - 0.10, u1 - 0.03, v1 - 0.02, lens_d, 3, 0.05, -0.7, 1.0)
    # frame bars and cap
    t.rect(0.0, 0.0, 1.0, 0.10, mix(frame, frame_d, 0.25))
    t.rect(0.0, 0.0, 1.0, 0.03, frame_l)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(frame, frame_d, 0.25))
    t.rect(0.0, 0.0, 0.12, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.88, 0.0, 1.0, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.46, 0.0, 0.54, 1.0, mix(frame, frame_d, 0.15))
    t.rect(0.0, 0.50, 1.0, 0.56, mix(frame, frame_d, 0.15))
    t.hatch(0.03, 0.90, 0.97, 0.98, frame_d, 8, 0.08, -0.7, 1.2)
    t.wear(frame_l, 3, 1.3)


def paint_tablet(t, col, rng):
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], light)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], dark)
    # stone edge (#A8946F) border
    t.rect(0.0, 0.0, 1.0, 0.10, dark)
    t.rect(0.0, 0.90, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 0.06, 1.0, dark)
    t.rect(0.94, 0.0, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.03, light)
    t.rect(0.0, 0.0, 0.02, 1.0, light)
    t.line([(0.06, 0.10), (0.94, 0.10), (0.94, 0.90), (0.06, 0.90), (0.06, 0.10)], deep, 2.0)
    # blank tablet face: weathered blank lines only (no lettering)
    for k in range(2):
        v = 0.36 + k * 0.20
        t.line([(0.20, v), (rng.uniform(0.62, 0.80), v)], mix(SAND, col, 0.35), 1.8)
        t.line([(0.22, v + 0.014), (rng.uniform(0.60, 0.76), v + 0.014)], light, 0.9)
    for _ in range(6):
        cu = rng.uniform(0.12, 0.88); cv = rng.uniform(0.16, 0.84)
        ru = rng.uniform(0.015, 0.035)
        t.ell(cu, cv, ru, ru * 0.7, mix(SAND, col, rng.uniform(0.25, 0.55)))
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.12, 0.88, vertical=True, w=1.2)
    t.hatch(0.08, 0.74, 0.92, 0.88, deep, 8, 0.07, -0.7, 1.15)
    t.hatch(0.08, 0.12, 0.92, 0.28, light, 4, 0.07, -0.55, 1.0)
    t.wear(light, 3, 1.3)


def paint_back_window(t, col, rng):
    trim = CREAM
    trim_l = mix(CREAM, (255, 250, 235), 0.35)
    trim_d = mix(CREAM, SAND, 0.45)
    glass_l = mix(GLASS, (140, 150, 160), 0.35)
    glass_d = mix(GLASS, (16, 20, 26), 0.40)
    t.fill(jit(trim, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], trim_l)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], trim_d)
    # sepia glass panes (painted, no transparency): 2 x 2 grid
    for (u0, v0, u1, v1) in ((0.12, 0.12, 0.46, 0.46), (0.54, 0.12, 0.88, 0.46),
                             (0.12, 0.54, 0.46, 0.88), (0.54, 0.54, 0.88, 0.88)):
        t.rect(u0, v0, u1, v1, glass_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, GLASS)
        t.poly([(u0 + 0.02, v0 + 0.02), (u1 - 0.02, v0 + 0.02), (u1 - 0.02, v0 + 0.12), (u0 + 0.02, v0 + 0.18)], glass_l)
        t.line([(u0 + 0.04, v1 - 0.06), (u0 + 0.14, v0 + 0.06)], mix(glass_l, (255, 250, 235), 0.35), 1.4)
        t.line([(u0 + 0.10, v1 - 0.05), (u0 + 0.20, v0 + 0.07)], mix(glass_l, (255, 250, 235), 0.20), 1.0)
        t.hatch(u0 + 0.03, v1 - 0.12, u1 - 0.03, v1 - 0.03, glass_d, 3, 0.05, -0.7, 1.0)
    # mullions
    t.rect(0.46, 0.0, 0.54, 1.0, trim_d)
    t.rect(0.0, 0.46, 1.0, 0.54, trim_d)
    t.rect(0.47, 0.0, 0.50, 1.0, trim_l)
    t.rect(0.0, 0.47, 1.0, 0.50, trim_l)
    # sill
    t.rect(0.0, 0.92, 1.0, 1.0, trim_d)
    t.rect(0.0, 0.92, 1.0, 0.945, trim_l)
    t.hatch(0.03, 0.88, 0.97, 0.98, trim_d, 8, 0.08, -0.7, 1.2)
    t.wear(trim_l, 3, 1.3)


def paint_vent(t, col, rng):
    frame = col
    frame_l = mix(col, (255, 250, 235), 0.35)
    frame_d = mix(col, SAND, 0.45)
    slat = IRON_D
    slat_l = mix(CRACK, (200, 208, 214), 0.30)
    slat_d = mix(IRON_D, (14, 10, 8), 0.40)
    t.fill(jit(frame, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], frame_l)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], frame_d)
    # frame border
    t.rect(0.0, 0.0, 1.0, 0.10, frame_d)
    t.rect(0.0, 0.90, 1.0, 1.0, frame_d)
    t.rect(0.0, 0.0, 0.10, 1.0, frame_d)
    t.rect(0.90, 0.0, 1.0, 1.0, frame_d)
    t.rect(0.0, 0.0, 1.0, 0.03, frame_l)
    t.rect(0.0, 0.0, 0.03, 1.0, frame_l)
    t.line([(0.10, 0.10), (0.90, 0.10), (0.90, 0.90), (0.10, 0.90), (0.10, 0.10)], slat_d, 2.0)
    # dark louver slats (#43332A) with steel highlights
    for k in range(6):
        v0 = 0.16 + k * 0.115
        t.rect(0.14, v0, 0.86, v0 + 0.075, slat)
        t.rect(0.14, v0, 0.86, v0 + 0.018, slat_l)
        t.rect(0.14, v0 + 0.060, 0.86, v0 + 0.075, slat_d)
    t.hatch(0.12, 0.78, 0.88, 0.88, slat_d, 6, 0.06, -0.7, 1.1)
    t.hatch(0.12, 0.12, 0.88, 0.26, frame_l, 4, 0.06, -0.55, 1.0)
    t.wear(frame_l, 3, 1.3)


def paint_weeds(t, col, rng):
    light = mix(MOSS_L, (196, 216, 132), 0.42)
    dark = mix(MOSS_D, (20, 30, 14), 0.42)
    deep = mix(MOSS_D, (8, 12, 6), 0.52)
    mid = col
    mid_l = mix(mid, MOSS_L, 0.45)
    bands_v(t, mid, rng, mix(mid, MOSS_L, 0.30), dark)
    t.blobs(deep, 14, 0.04, 0.06, 0.96, 0.96, 0.060)
    t.blobs(mix(dark, deep, 0.30), 16, 0.04, 0.06, 0.96, 0.96, 0.050)
    for _ in range(8):
        u = rng.uniform(0.06, 0.80)
        v = rng.uniform(0.05, 0.70)
        pts = [(u, v)]
        for _k in range(4):
            pts.append((min(0.97, pts[-1][0] + rng.uniform(0.03, 0.12)),
                        min(0.97, pts[-1][1] + rng.uniform(0.04, 0.12))))
        t.line(pts, mix(DAMP, dark, 0.45), rng.uniform(1.6, 2.4))

    def leaf(cu, cv, ru, rv, c, ang=0.0):
        pts = []
        for k in range(7):
            a = 2.0 * math.pi * k / 6.0 + ang
            rr = 1.0 if k % 2 == 0 else 0.58
            pts.append((cu + ru * rr * math.cos(a), cv + rv * rr * math.sin(a)))
        t.poly(pts, c)
        t.ell(cu - ru * 0.18, cv - rv * 0.18, ru * 0.42, rv * 0.34, mix(c, light, 0.42))

    for layer, n, rr in ((0, 52, 0.058), (1, 60, 0.052), (2, 40, 0.046)):
        for _ in range(n):
            cu = rng.uniform(0.05, 0.95)
            cv = rng.uniform(0.04, 0.95)
            ru = rr * rng.uniform(0.7, 1.35)
            rv = ru * rng.uniform(0.75, 1.0)
            ang = rng.uniform(0.0, 1.2)
            if layer == 0:
                leaf(cu, cv, ru, rv, dark if rng.random() < 0.6 else mix(mid, dark, 0.55), ang)
            elif layer == 1:
                cc = mid if rng.random() < 0.6 else mix(mid, MOSS_L, 0.45)
                leaf(cu, cv, ru, rv, cc, ang)
                if rng.random() < 0.45:
                    t.line([(cu, cv), (cu + ru * 0.9 * math.cos(ang - 0.5), cv + rv * 0.9 * math.sin(ang - 0.5))],
                           deep, 1.0)
            else:
                cc = light if rng.random() < 0.5 else mid_l
                leaf(cu, cv, ru * 0.85, rv * 0.85, cc, ang)
                if rng.random() < 0.30:
                    t.line([(cu, cv), (cu - ru * 0.8, cv - rv * 0.8)], deep, 1.0)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.poly([(0, 0.90), (1, 0.90), (1, 0.97), (0, 0.97)], mix(deep, dark, 0.35))
    t.blobs(mix(deep, dark, 0.30), 10, 0.04, 0.86, 0.96, 0.99, 0.036)
    t.blobs(light, 10, 0.05, 0.06, 0.95, 0.54, 0.036)
    t.hatch(0.03, 0.68, 0.97, 0.97, deep, 16, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.06, 0.97, 0.34, mix(light, (224, 240, 180), 0.24), 10, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.30, 0.97, 0.70, deep, 9, 0.08, 0.75, 1.05)
    t.wear(light, 4, 1.4)


D = {
    "Ground_Slab": paint_apron, "Body": paint_brick, "Roof": paint_roof,
    "Foundation": paint_foundation, "Entry_Block": paint_entry, "Entry_Pediment": paint_pediment,
    "Door_Leaf_L": lambda t, c, r: paint_door(t, c, r, "r", True),
    "Door_Leaf_R": lambda t, c, r: paint_door(t, c, r, "l", True),
    "Step_1": paint_step, "Step_2": paint_step, "Step_3": paint_step,
    "Door_Lantern_L": paint_lantern, "Door_Lantern_R": paint_lantern,
    "Name_Tablet": paint_tablet,
    "Back_Door": lambda t, c, r: paint_door(t, c, r, "l", False),
    "Back_Window": paint_back_window, "Gable_Vent": paint_vent,
    "Weed_Front": paint_weeds, "Weed_Rear": paint_weeds,
}
for _i in range(1, 6):
    D["Win_PosX_%d" % _i] = paint_window
    D["Win_NegX_%d" % _i] = paint_window


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect, rng)
    fn = D.get(name)
    if fn is None:
        raise RuntimeError("no painter for " + name)
    fn(t, col, rng)


def main():
    global IMG
    rng = random.Random(0x5C40016E)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 29, len(rects)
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
