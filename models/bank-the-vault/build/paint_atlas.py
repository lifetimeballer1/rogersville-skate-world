"""# fixpass1-bank-the-vault-atlas
Hand-painted 1024 px atlas for bank-the-vault (system Python + PIL).

25 tiles: Ground_Slab, Body, Roof 256 px; Foundation, Canopy, Entry_Surround
192 px; Chimney_L, Chimney_R, Win_Front_L, Win_Front_R, Win_Side, Win_Back,
Door, Back_Door 160 px; Step_1..3, Lantern_L/R, Plaque, Back_Step,
Canopy_Column_1/2, Bush_L/R 128 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec rows; no readable lettering (the stone plaque and the
door panels are blank, no '$' sign, no bank logo, no opening-hours text); the
roof is mid sage-grey metal (#8B939C / #56606A with #A6512A rust bloom, not
near-black); window glass is sepia paint, bars are paint; lantern lenses are
warm paint, no emission; ivy and moss are paint.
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
                   "bank-the-vault-paint.png")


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
CONC = H("#B4B2A6")
STONE = H("#8C7A64")
WEED = H("#6E7048")
DAMP = H("#6A5040")
CREAM = H("#D6C3A3")
SAND = H("#A8946F")
IVY = H("#5A7830")
ROOF = H("#8B939C")
SEAM = H("#56606A")
RUST = H("#A6512A")
SHADOW = H("#984436")
GLASS = H("#3B4A5A")
BARS = H("#43332A")
DOOR = H("#4E5434")
DOOR_L = H("#6E7048")
BRASS = H("#C9AA56")
LAMP = H("#E8A43A")
TIMBER = H("#6A5040")
MOSS = H("#5A7830")
MOSS_D = H("#384820")
MOSS_L = H("#7C9648")


# ------------------------------------------------------------------ painters -
def paint_lot(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # concrete slab joints
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.006, 0.0), (u + 0.006, 1.0)], mix(col, light, 0.35), 0.8)
    for k in range(1, 4):
        v = k / 4.0
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.008), (1.0, v + 0.008)], mix(col, light, 0.35), 0.8)
    # gravel patches (#8C7A64) in the joints and along the edges
    for _ in range(26):
        cu = rng.uniform(0.03, 0.97); cv = rng.choice([rng.uniform(0.02, 0.10), rng.uniform(0.90, 0.98), rng.uniform(0.05, 0.95)])
        ru = rng.uniform(0.03, 0.08); rv = rng.uniform(0.015, 0.04)
        t.ell(cu, cv, ru, rv, jit(STONE, rng, 6))
        t.ell(cu - ru * 0.2, cv - rv * 0.25, ru * 0.55, rv * 0.5, mix(STONE, light, 0.35))
    for _ in range(40):
        cu = rng.uniform(0.03, 0.97); cv = rng.uniform(0.03, 0.97)
        ru = rng.uniform(0.006, 0.014)
        t.ell(cu, cv, ru, ru * 0.8, mix(STONE, col, rng.uniform(0.15, 0.55)))
    cracks(t, rng, deep, 5, 0.06, 0.94, 0.06, 0.92, vertical=True, w=1.3)
    # weeds (#6E7048) along the edges and in the cracks
    for _ in range(24):
        cu = rng.choice([rng.uniform(0.02, 0.98), rng.uniform(0.02, 0.07), rng.uniform(0.93, 0.98)])
        cv = rng.choice([rng.uniform(0.01, 0.06), rng.uniform(0.94, 0.99), rng.uniform(0.02, 0.98)])
        ru = rng.uniform(0.020, 0.055); rv = rng.uniform(0.012, 0.030)
        t.ell(cu + 0.004, cv + 0.004, ru, rv, deep)
        t.ell(cu, cv, ru, rv, jit(WEED, rng, 8))
        t.ell(cu - ru * 0.22, cv - rv * 0.24, ru * 0.56, rv * 0.50, mix(MOSS_L, WEED, 0.35))
    t.hatch(0.03, 0.70, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_limestone(t, col, rng):
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    worn = mix(CONC, col, 0.35)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.22), (0, 0.28)], mix(col, light, 0.30))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.35))
    # ashlar stone courses: v=0 is the wall top y 4.6, v=1 the wall bottom y 0.5
    rows = 10
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        c = mix(col, SAND, 0.30 if k % 2 == 0 else 0.10)
        t.rect(0.0, v0, 1.0, v1, jit(c, rng, 4))
        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)
        t.line([(0.0, v0 + 0.008), (1.0, v0 + 0.008)], mix(col, light, 0.45), 0.9)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 9):
            u = (j + off) / 9.0
            if u < 0.995:
                t.line([(u, v0), (u, v1)], deep, 1.3)
    # worn patches (#B4B2A6)
    for _ in range(22):
        cu = rng.uniform(0.03, 0.97); cv = rng.uniform(0.04, 0.94)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.012, 0.028)
        t.ell(cu, cv, ru, rv, mix(worn, col, rng.uniform(0.15, 0.50)))
        t.ell(cu - ru * 0.2, cv - rv * 0.2, ru * 0.5, rv * 0.45, mix(worn, (255, 255, 255), 0.30))
    cracks(t, rng, deep, 4, 0.06, 0.94, 0.08, 0.92, vertical=True, w=1.3)
    # ivy paint (#5A7830) climbing the left front corner (u near 0)
    for _ in range(26):
        cu = rng.uniform(0.0, 0.16) * rng.uniform(0.3, 1.0)
        cv = rng.uniform(0.20, 0.98)
        ru = rng.uniform(0.025, 0.055); rv = rng.uniform(0.018, 0.040)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, WEED, 0.35))
    for _ in range(8):
        u = rng.uniform(0.02, 0.14); v = rng.uniform(0.30, 0.80)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + rng.uniform(0.06, 0.14))], mix(MOSS_D, deep, 0.35), 1.6)
    # moss at the base
    for _ in range(10):
        cu = rng.uniform(0.10, 0.96); cv = rng.uniform(0.90, 0.99)
        ru = rng.uniform(0.03, 0.07); rv = rng.uniform(0.012, 0.028)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_roof(t, col, rng):
    light = mix(col, (226, 230, 234), 0.40)
    dark = mix(col, SEAM, 0.55)
    deep = mix(SEAM, (18, 22, 28), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # standing seams running down the slope (along z -> vertical lines in v)
    n = 13
    for k in range(1, n):
        u = k / float(n)
        t.line([(u, 0.0), (u, 1.0)], deep, 2.2)
        t.line([(u - 0.008, 0.0), (u - 0.008, 1.0)], mix(col, light, 0.45), 1.1)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, dark, 0.35), 1.1)
    # ridge cap band across the middle (z=0 -> v=0.5)
    t.rect(0.0, 0.47, 1.0, 0.53, mix(col, dark, 0.30))
    t.rect(0.0, 0.47, 1.0, 0.485, mix(col, light, 0.40))
    t.line([(0.0, 0.47), (1.0, 0.47)], deep, 1.8)
    t.line([(0.0, 0.53), (1.0, 0.53)], deep, 1.8)
    # hip lines at the ends (diagonal seams)
    for (u0, u1) in ((0.0, 0.10), (0.90, 1.0)):
        t.line([(u0, 0.0), (u1, 0.5)], deep, 2.0)
        t.line([(u0, 1.0), (u1, 0.5)], deep, 2.0)
    # rust bloom (#A6512A) around the seams
    for _ in range(18):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.04, 0.92)
        ru = rng.uniform(0.015, 0.04); rv = rng.uniform(0.02, 0.06)
        t.ell(u, v, ru, rv, mix(RUST, col, rng.uniform(0.20, 0.55)))
        t.ell(u - ru * 0.2, v - rv * 0.2, ru * 0.5, rv * 0.5, mix(RUST, (240, 190, 150), 0.30))
    for _ in range(10):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.06, 0.70); ln = rng.uniform(0.08, 0.20)
        t.line([(u, v), (u + rng.uniform(-0.015, 0.015), v + ln)], mix(RUST, col, rng.uniform(0.15, 0.45)),
               rng.uniform(1.6, 2.6))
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
    # stone blocks: v=0 top y 0.5, v=1 bottom y 0.15
    for k in range(1, 3):
        v = k / 3.0
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.014), (1.0, v + 0.014)], mix(col, light, 0.35), 0.9)
    for k in range(3):
        v0 = k / 3.0; v1 = (k + 1) / 3.0
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 10):
            u = (j + off) / 10.0
            if u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.3)
    # damp band (#6A5040) along the bottom
    t.rect(0.0, 0.58, 1.0, 1.0, mix(DAMP, col, 0.35))
    for _ in range(14):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.36, 0.62); ln = rng.uniform(0.08, 0.20)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + ln)], mix(damp_l, col, rng.uniform(0.10, 0.40)),
               rng.uniform(1.4, 2.4))
    t.rect(0.0, 0.94, 1.0, 1.0, damp_d)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.08, 0.56, vertical=True, w=1.3)
    t.hatch(0.03, 0.72, 0.97, 0.97, damp_d, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_canopy(t, col, rng):
    light = mix(col, (226, 230, 234), 0.40)
    dark = mix(col, SEAM, 0.55)
    deep = mix(SEAM, (18, 22, 28), 0.45)
    tim_l = mix(TIMBER, (160, 120, 90), 0.35)
    tim_d = mix(TIMBER, (24, 16, 10), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # metal roof panels: seams across the canopy (along x -> lines at constant v)
    n = 9
    for k in range(1, n):
        v = k / float(n)
        t.line([(0.0, v), (1.0, v)], deep, 2.0)
        t.line([(0.0, v - 0.010), (1.0, v - 0.010)], mix(col, light, 0.45), 1.0)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, dark, 0.35), 1.0)
    # panel joints along x
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.10), (u, 0.90)], mix(col, dark, 0.30), 1.3)
    # rust streaks (#A6512A)
    for _ in range(14):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.12, 0.60); ln = rng.uniform(0.08, 0.22)
        t.line([(u, v), (u + rng.uniform(-0.015, 0.015), v + ln)], mix(RUST, col, rng.uniform(0.15, 0.45)),
               rng.uniform(1.6, 2.6))
        t.ell(u, v, 0.014, 0.020, mix(RUST, deep, 0.25))
    # timber fascia (#6A5040) along both long edges (v near 0 and 1)
    for (v0, v1, hl) in ((0.0, 0.10, 0.0), (0.90, 1.0, 0.0)):
        t.rect(0.0, v0, 1.0, v1, tim_d)
        t.rect(0.0, v0 + 0.012, 1.0, v1 - 0.012, TIMBER)
        t.rect(0.0, v0 + 0.012, 1.0, v0 + 0.035, tim_l)
        for k in range(1, 10):
            u = k / 10.0
            t.line([(u, v0 + 0.012), (u, v1 - 0.012)], tim_d, 1.3)
    t.hatch(0.03, 0.72, 0.97, 0.90, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.12, 0.97, 0.30, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_entry(t, col, rng):
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    shadow = mix(SHADOW, col, 0.35)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], light)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], dark)
    # stone blocks: v=0 top y 3.85, v=1 bottom y 0.75
    for k in range(1, 5):
        v = k / 5.0
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], light, 0.9)
    for k in range(5):
        v0 = k / 5.0; v1 = (k + 1) / 5.0
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 6):
            u = (j + off) / 6.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.2)
    # pilasters at the sides and a lintel at the top
    for (u0, u1) in ((0.0, 0.14), (0.86, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, mix(col, SAND, 0.25))
        t.rect(u0, 0.0, u0 + 0.03, 1.0, light)
        t.rect(u1 - 0.03, 0.0, u1, 1.0, dark)
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.8)
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.8)
    t.rect(0.0, 0.0, 1.0, 0.12, mix(col, light, 0.35))
    t.rect(0.0, 0.12, 1.0, 0.15, deep)
    t.rect(0.0, 0.15, 1.0, 0.17, light)
    # shadow band (#984436 shadow) at the bottom
    t.rect(0.0, 0.86, 1.0, 1.0, shadow)
    t.rect(0.0, 0.86, 1.0, 0.885, mix(shadow, deep, 0.35))
    cracks(t, rng, deep, 3, 0.16, 0.84, 0.16, 0.84, vertical=True, w=1.3)
    t.hatch(0.03, 0.74, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_chimney(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    cap = BARS
    cap_l = mix(SEAM, (200, 208, 214), 0.30)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # stone blocks: v=0 top y 5.6, v=1 bottom y 0
    rows = 9
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.5)
        t.line([(0.0, v0 + 0.008), (1.0, v0 + 0.008)], mix(col, light, 0.35), 0.8)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 4):
            u = (j + off) / 4.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.2)
    # dark cap (#43332A) at the top
    t.rect(0.0, 0.0, 1.0, 0.09, cap)
    t.rect(0.0, 0.0, 1.0, 0.025, cap_l)
    t.rect(0.0, 0.09, 1.0, 0.11, deep)
    # moss at the base
    for _ in range(10):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.86, 0.98)
        ru = rng.uniform(0.04, 0.09); rv = rng.uniform(0.02, 0.045)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.14, 0.84, vertical=True, w=1.2)
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.14, 0.97, 0.30, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_window(t, col, rng):
    frame = CREAM
    frame_l = mix(CREAM, (255, 250, 235), 0.35)
    frame_d = mix(CREAM, SAND, 0.45)
    glass_l = mix(GLASS, (140, 150, 160), 0.35)
    glass_d = mix(GLASS, (16, 20, 26), 0.40)
    bar_l = mix(SEAM, (200, 208, 214), 0.30)
    t.fill(jit(frame, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], frame_l)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], frame_d)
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
    t.rect(0.46, 0.0, 0.54, 1.0, frame_d)
    t.rect(0.0, 0.46, 1.0, 0.54, frame_d)
    t.rect(0.47, 0.0, 0.50, 1.0, frame_l)
    t.rect(0.0, 0.47, 1.0, 0.50, frame_l)
    # iron bars (#43332A) over the glass: 3 vertical, 1 horizontal
    for u in (0.28, 0.50, 0.72):
        t.rect(u - 0.030, 0.06, u + 0.030, 0.90, BARS)
        t.rect(u - 0.030, 0.06, u - 0.012, 0.90, bar_l)
        t.rect(u + 0.016, 0.06, u + 0.030, 0.90, mix(BARS, (10, 8, 6), 0.40))
    t.rect(0.06, 0.30, 0.94, 0.36, BARS)
    t.rect(0.06, 0.30, 0.94, 0.318, bar_l)
    t.rect(0.06, 0.345, 0.94, 0.36, mix(BARS, (10, 8, 6), 0.40))
    # stone sill (#D6C3A3) at the bottom
    t.rect(0.0, 0.90, 1.0, 1.0, frame_d)
    t.rect(0.0, 0.90, 1.0, 0.955, frame)
    t.rect(0.0, 0.90, 1.0, 0.92, frame_l)
    t.rect(0.0, 0.975, 1.0, 1.0, frame_d)
    t.hatch(0.03, 0.88, 0.97, 0.98, frame_d, 8, 0.08, -0.7, 1.2)
    t.wear(frame_l, 3, 1.3)


def paint_win_back(t, col, rng):
    trim = CREAM
    trim_l = mix(CREAM, (255, 250, 235), 0.35)
    trim_d = mix(CREAM, SAND, 0.45)
    glass_l = mix(GLASS, (140, 150, 160), 0.35)
    glass_d = mix(GLASS, (16, 20, 26), 0.40)
    t.fill(jit(trim, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], trim_l)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], trim_d)
    for (u0, v0, u1, v1) in ((0.12, 0.12, 0.46, 0.46), (0.54, 0.12, 0.88, 0.46),
                             (0.12, 0.54, 0.46, 0.88), (0.54, 0.54, 0.88, 0.88)):
        t.rect(u0, v0, u1, v1, glass_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, GLASS)
        t.poly([(u0 + 0.02, v0 + 0.02), (u1 - 0.02, v0 + 0.02), (u1 - 0.02, v0 + 0.12), (u0 + 0.02, v0 + 0.18)], glass_l)
        t.line([(u0 + 0.04, v1 - 0.06), (u0 + 0.14, v0 + 0.06)], mix(glass_l, (255, 250, 235), 0.35), 1.4)
        t.line([(u0 + 0.10, v1 - 0.05), (u0 + 0.20, v0 + 0.07)], mix(glass_l, (255, 250, 235), 0.20), 1.0)
        t.hatch(u0 + 0.03, v1 - 0.12, u1 - 0.03, v1 - 0.03, glass_d, 3, 0.05, -0.7, 1.0)
    t.rect(0.46, 0.0, 0.54, 1.0, trim_d)
    t.rect(0.0, 0.46, 1.0, 0.54, trim_d)
    t.rect(0.47, 0.0, 0.50, 1.0, trim_l)
    t.rect(0.0, 0.47, 1.0, 0.50, trim_l)
    t.rect(0.0, 0.92, 1.0, 1.0, trim_d)
    t.rect(0.0, 0.92, 1.0, 0.945, trim_l)
    t.hatch(0.03, 0.88, 0.97, 0.98, trim_d, 8, 0.08, -0.7, 1.2)
    t.wear(trim_l, 3, 1.3)


def paint_door(t, col, rng, handle_side="r"):
    light = mix(DOOR_L, (170, 176, 120), 0.35)
    dark = mix(DOOR, (16, 20, 10), 0.40)
    deep = mix(DOOR, (10, 12, 6), 0.50)
    brass_l = mix(BRASS, (255, 240, 180), 0.40)
    brass_d = mix(BRASS, (70, 52, 18), 0.45)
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
    # recessed blank panels (#6E7048 outlines), no lettering
    for (u0, v0, u1, v1) in ((0.13, 0.10, 0.87, 0.44), (0.13, 0.50, 0.87, 0.90)):
        t.rect(u0, v0, u1, v1, mix(col, dark, 0.25))
        t.rect(u0 + 0.025, v0 + 0.025, u1 - 0.025, v1 - 0.025, mix(col, DOOR_L, 0.35))
        t.rect(u0 + 0.025, v0 + 0.025, u1 - 0.025, v0 + 0.06, mix(DOOR_L, light, 0.35))
        t.rect(u0 + 0.025, v1 - 0.06, u1 - 0.025, v1 - 0.025, mix(col, dark, 0.30))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.8)
    # brass handle paint (#C9AA56)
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
    t.rect(0.07, 0.90, 0.93, 0.94, mix(SEAM, col, 0.35))
    t.rect(0.07, 0.90, 0.93, 0.912, mix(SEAM, (200, 208, 214), 0.35))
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
    frame = BARS
    frame_l = mix(SEAM, (200, 208, 214), 0.30)
    frame_d = mix(BARS, (14, 10, 8), 0.40)
    lens_l = mix(col, (255, 236, 170), 0.45)
    lens_d = mix(col, (120, 70, 16), 0.40)
    t.fill(jit(frame, rng, 4))
    # warm lens panes (paint only, no emission)
    for (u0, v0, u1, v1) in ((0.16, 0.16, 0.46, 0.50), (0.54, 0.16, 0.84, 0.50),
                             (0.16, 0.56, 0.46, 0.86), (0.54, 0.56, 0.84, 0.86)):
        t.rect(u0, v0, u1, v1, lens_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, col)
        t.rect(u0 + 0.04, v0 + 0.04, u1 - 0.04, v0 + (v1 - v0) * 0.55, lens_l)
        t.rect(u0 + 0.06, v0 + 0.06, u1 - 0.06, v0 + (v1 - v0) * 0.30, mix(CREAM, (255, 250, 235), 0.35))
        t.hatch(u0 + 0.03, v1 - 0.10, u1 - 0.03, v1 - 0.02, lens_d, 3, 0.05, -0.7, 1.0)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(frame, frame_d, 0.25))
    t.rect(0.0, 0.0, 1.0, 0.03, frame_l)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(frame, frame_d, 0.25))
    t.rect(0.0, 0.0, 0.12, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.88, 0.0, 1.0, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.46, 0.0, 0.54, 1.0, mix(frame, frame_d, 0.15))
    t.rect(0.0, 0.50, 1.0, 0.56, mix(frame, frame_d, 0.15))
    t.hatch(0.03, 0.90, 0.97, 0.98, frame_d, 8, 0.08, -0.7, 1.2)
    t.wear(frame_l, 3, 1.3)


def paint_plaque(t, col, rng):
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], light)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], dark)
    # stone edge (#A8946F) border
    t.rect(0.0, 0.0, 1.0, 0.12, dark)
    t.rect(0.0, 0.88, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 0.07, 1.0, dark)
    t.rect(0.93, 0.0, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.rect(0.0, 0.0, 0.025, 1.0, light)
    t.line([(0.07, 0.12), (0.93, 0.12), (0.93, 0.88), (0.07, 0.88), (0.07, 0.12)], deep, 2.0)
    # blank plaque face: two faded blank lines only (no lettering, no '$' sign)
    for k in range(2):
        v = 0.36 + k * 0.22
        t.line([(0.22, v), (rng.uniform(0.62, 0.80), v)], mix(SAND, col, 0.35), 1.8)
        t.line([(0.24, v + 0.016), (rng.uniform(0.60, 0.76), v + 0.016)], light, 0.9)
    for _ in range(6):
        cu = rng.uniform(0.12, 0.88); cv = rng.uniform(0.18, 0.82)
        ru = rng.uniform(0.015, 0.035)
        t.ell(cu, cv, ru, ru * 0.7, mix(SAND, col, rng.uniform(0.25, 0.55)))
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.14, 0.86, vertical=True, w=1.2)
    t.hatch(0.09, 0.72, 0.91, 0.86, deep, 8, 0.07, -0.7, 1.15)
    t.hatch(0.09, 0.14, 0.91, 0.30, light, 4, 0.07, -0.55, 1.0)
    t.wear(light, 3, 1.3)


def paint_column(t, col, rng):
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # stone blocks: v=0 top y 3.2, v=1 bottom y 0.15
    rows = 6
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.6)
        t.line([(0.0, v0 + 0.010), (1.0, v0 + 0.010)], mix(col, light, 0.35), 0.9)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 3):
            u = (j + off) / 3.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.2)
    # capital band at the top and base band at the bottom
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.35))
    t.rect(0.0, 0.08, 1.0, 0.10, deep)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, deep, 0.30))
    # moss (#5A7830) at the base
    for _ in range(12):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.82, 0.98)
        ru = rng.uniform(0.04, 0.09); rv = rng.uniform(0.02, 0.05)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, WEED, 0.35))
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.12, 0.86, vertical=True, w=1.2)
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.12, 0.97, 0.30, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_bush(t, col, rng):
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
    "Ground_Slab": paint_lot, "Body": paint_limestone, "Roof": paint_roof,
    "Foundation": paint_foundation, "Canopy": paint_canopy, "Entry_Surround": paint_entry,
    "Chimney_L": paint_chimney, "Chimney_R": paint_chimney,
    "Win_Front_L": paint_window, "Win_Front_R": paint_window, "Win_Side": paint_window,
    "Win_Back": paint_win_back,
    "Door": lambda t, c, r: paint_door(t, c, r, "r"),
    "Back_Door": lambda t, c, r: paint_door(t, c, r, "l"),
    "Step_1": paint_step, "Step_2": paint_step, "Step_3": paint_step, "Back_Step": paint_step,
    "Lantern_L": paint_lantern, "Lantern_R": paint_lantern,
    "Plaque": paint_plaque,
    "Canopy_Column_1": paint_column, "Canopy_Column_2": paint_column,
    "Bush_L": paint_bush, "Bush_R": paint_bush,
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
    rng = random.Random(0xBA4C7A11)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 25, len(rects)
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
