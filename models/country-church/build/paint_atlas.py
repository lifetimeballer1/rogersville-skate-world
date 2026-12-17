"""Hand-painted 1024 px atlas for country-church (system Python + PIL).

28 tiles: Base_Piers, Nave_Body, Roof and Kudzu_Rear 256 px; Steeple_Base,
Steeple_Belfry, Steeple_Spire, Kudzu_Front, Window_Front_L/R 192 px;
Sign_Board and Steps_Landing 160 px; the 6 side and 2 rear windows 128 px;
Door_Leaf_L/R, Door_Threshold, Steeple_Cross, Steps_Lower/Upper and
Sign_Post_L/R 96 px. Every tile gets 3 hard value bands, hatching and edge
wear. Palette from the spec: clapboard #D6C3A3 with #A8946F peeling paint;
cinder block #8C7A64 with #6A5A4A mortar; roof and spire #8B939C with #A6512A
rust streaks; stone steps #B4B2A6; doors, sign and posts #6A5040 with #43332A
panels; threshold #907060; window glass #3B4A5A with #D6C3A3 trim (PosX_2 and
Rear_1 boarded with #6A5040 planks); kudzu #5A7830 / #384820 / #7C9648. No
readable text: the sign face is blank, the cross motif is paint only.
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
                   "country-church-paint.png")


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
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)


def bands_u(t, col, rng, light, dark):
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


def grain_v(t, col, light, dark, rng, n=10):
    for _ in range(n):
        u = rng.uniform(0.08, 0.92)
        v0 = rng.uniform(0.0, 0.45)
        ln = rng.uniform(0.22, 0.50)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(u, v0), (u + rng.uniform(-0.03, 0.03), v0 + ln * 0.5),
                (u + rng.uniform(-0.02, 0.02), v0 + ln)], c, rng.uniform(1.0, 2.0))


def nail(t, cu, cv, deep, light):
    t.ell(cu, cv, 0.028, 0.046, deep)
    t.ell(cu - 0.007, cv - 0.010, 0.012, 0.018, light)


CREAM = H("#D6C3A3")
PEEL = H("#A8946F")
WOOD = H("#6A5040")
WOOD_D = H("#43332A")
WOOD_L = H("#907060")
METAL = H("#8B939C")
RUST = H("#A6512A")
STONE = H("#B4B2A6")
GLASS = H("#3B4A5A")
G_DARK = H("#384820")
G_LIGHT = H("#7C9648")


def paint_base_piers(t, col, rng):
    mortar = H("#6A5A4A")
    light = mix(col, (222, 210, 190), 0.38)
    dark = mix(col, mortar, 0.58)
    deep = mix(mortar, (30, 24, 20), 0.45)
    moss = (86, 96, 58)
    bands_v(t, col, rng, light, dark)
    rows = 8
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        for k in range(3):
            u0 = (0.02 + k * 0.34 + (0.17 if r % 2 else 0.0)) % 1.0
            bc = mix(col, (220, 206, 184) if rng.random() < 0.4 else mortar, rng.uniform(0.10, 0.30))
            if u0 + 0.30 <= 1.0:
                t.rect(u0 + 0.012, v0 + 0.014, u0 + 0.288, v1 - 0.014, bc)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.6)
        for k in range(3):
            uj = (0.17 + k * 0.34 + (0.17 if r % 2 else 0.0)) % 1.0
            t.line([(uj, v0), (uj, v1)], deep, 1.5)
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.rect(0.0, 0.955, 1.0, 1.0, mix(dark, deep, 0.4))
    t.blobs(moss, 10, 0.05, 0.82, 0.95, 0.99, 0.045)
    t.blobs(mix(moss, deep, 0.45), 7, 0.04, 0.90, 0.96, 1.0, 0.035)
    t.blobs(mix(col, deep, 0.35), 6, 0.08, 0.20, 0.92, 0.70, 0.035)
    for _ in range(5):
        u = rng.uniform(0.08, 0.84)
        v = rng.uniform(0.12, 0.78)
        t.line([(u, v), (u + rng.uniform(0.04, 0.10), v + rng.uniform(0.03, 0.07))], deep, 1.2)
    t.hatch(0.04, 0.05, 0.96, 0.28, mix(light, (255, 250, 235), 0.22), 8, 0.12, -0.55, 1.3)
    t.hatch(0.04, 0.66, 0.96, 0.93, sh(deep, 0.75), 11, 0.13, -0.7, 1.35)
    t.hatch(0.08, 0.36, 0.92, 0.60, sh(col, 0.80), 6, 0.10, 0.75, 1.05)
    t.wear(mix(col, light, 0.5), 5, 1.6)


def paint_nave(t, col, rng):
    light = mix(col, (252, 246, 232), 0.42)
    dark = mix(PEEL, col, 0.30)
    deep = mix(PEEL, WOOD, 0.55)
    under = H("#8B6B4A")
    bands_v(t, col, rng, light, dark)
    # 50 clapboard laps (0.10 m each on the 5 m wall): shadow line + lit lip
    for i in range(1, 50):
        v = i / 50.0
        t.line([(0.0, v), (1.0, v)], mix(PEEL, under, 0.45), 0.42)
        t.line([(0.0, v - 0.009), (1.0, v - 0.009)], mix(light, (255, 252, 244), 0.25), 0.36)
    # corner boards
    t.rect(0.0, 0.0, 0.026, 1.0, mix(col, PEEL, 0.45))
    t.rect(0.974, 0.0, 1.0, 1.0, mix(col, PEEL, 0.55))
    t.line([(0.026, 0.0), (0.026, 1.0)], deep, 1.4)
    t.line([(0.974, 0.0), (0.974, 1.0)], deep, 1.4)
    # peeling paint patches: pale peel with darker board showing
    for _ in range(12):
        cu = rng.uniform(0.06, 0.90)
        cv = rng.uniform(0.08, 0.90)
        ru = rng.uniform(0.03, 0.075)
        rv = rng.uniform(0.018, 0.040)
        t.ell(cu, cv, ru, rv, mix(PEEL, col, 0.35))
        t.ell(cu + ru * 0.18, cv + rv * 0.12, ru * 0.62, rv * 0.60, PEEL)
        t.ell(cu + ru * 0.22, cv + rv * 0.18, ru * 0.30, rv * 0.30, under)
    for _ in range(5):
        u = rng.uniform(0.10, 0.88)
        v0 = rng.uniform(0.08, 0.35)
        ln = rng.uniform(0.18, 0.42)
        c = mix(PEEL, col, rng.uniform(0.30, 0.55))
        t.line([(u, v0), (u + rng.uniform(-0.02, 0.02), v0 + ln)], c, rng.uniform(1.2, 2.2))
    # water streaks under laps near the bottom
    for _ in range(7):
        u = rng.uniform(0.06, 0.94)
        v0 = rng.uniform(0.62, 0.80)
        t.line([(u, v0), (u + rng.uniform(-0.01, 0.01), v0 + rng.uniform(0.08, 0.16))],
               mix(PEEL, under, 0.40), 1.3)
    t.hatch(0.04, 0.04, 0.96, 0.28, mix(light, (255, 252, 244), 0.25), 10, 0.12, -0.5, 1.3)
    t.hatch(0.04, 0.66, 0.96, 0.93, mix(deep, PEEL, 0.35), 12, 0.13, -0.7, 1.35)
    t.hatch(0.08, 0.36, 0.92, 0.60, mix(col, PEEL, 0.55), 7, 0.10, 0.75, 1.05)
    t.wear(mix(col, light, 0.5), 6, 1.6)


def paint_roof(t, col, rng):
    light = mix(col, (222, 228, 232), 0.45)
    dark = mix(col, (40, 46, 54), 0.50)
    deep = mix(col, (24, 28, 34), 0.58)
    bands_u(t, col, rng, light, dark)
    # ridge highlight at u 0.44..0.56 and eave shadows at both edges
    t.rect(0.0, 0.0, 1.0, 0.0, col)
    t.rect(0.46, 0.0, 0.54, 1.0, mix(col, (232, 236, 238), 0.35))
    t.line([(0.46, 0.0), (0.46, 1.0)], dark, 1.5)
    t.line([(0.54, 0.0), (0.54, 1.0)], dark, 1.5)
    t.rect(0.0, 0.0, 0.06, 1.0, mix(dark, deep, 0.4))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(dark, deep, 0.4))
    # pitch seams down the slopes (multiple of the 11 standing seams)
    for i in range(1, 12):
        v = i / 12.0
        t.line([(0.02, v), (0.98, v)], mix(dark, deep, 0.35), 1.0)
        t.line([(0.02, v + 0.008), (0.98, v + 0.008)], mix(col, light, 0.40), 0.7)
    # metal panel tones
    for _ in range(14):
        v = rng.uniform(0.04, 0.92)
        u0 = rng.uniform(0.04, 0.42)
        ln = rng.uniform(0.18, 0.40)
        c = mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.18, 0.40))
        t.rect(u0, v, min(0.96, u0 + ln), v + rng.uniform(0.03, 0.06), c)
    # rust streaks running down the slopes (along u)
    for _ in range(16):
        v = rng.uniform(0.04, 0.94)
        side = rng.choice([-1, 1])
        u0 = 0.48 + side * rng.uniform(0.02, 0.10)
        u1 = u0 + side * rng.uniform(0.16, 0.40)
        c = mix(RUST, col, rng.uniform(0.05, 0.30))
        t.line([(u0, v), (u0 + (u1 - u0) * 0.5, v + rng.uniform(-0.015, 0.015)),
                (u1, v + rng.uniform(-0.02, 0.02))], c, rng.uniform(1.1, 2.4))
    t.blobs(RUST, 12, 0.06, 0.05, 0.94, 0.20, 0.035)
    t.blobs(mix(RUST, deep, 0.35), 8, 0.06, 0.80, 0.94, 0.95, 0.030)
    t.blobs(mix(RUST, col, 0.45), 8, 0.10, 0.30, 0.90, 0.70, 0.028)
    # scratches and hatching
    for _ in range(8):
        u = rng.uniform(0.10, 0.60)
        v = rng.uniform(0.10, 0.90)
        t.line([(u, v), (u + rng.uniform(0.06, 0.18), v + rng.uniform(-0.03, 0.03))], deep, 1.2)
    t.hatch(0.08, 0.04, 0.30, 0.96, mix(light, (255, 255, 250), 0.22), 12, 0.10, -0.9, 1.3)
    t.hatch(0.70, 0.04, 0.94, 0.96, deep, 14, 0.11, -0.8, 1.35)
    t.hatch(0.36, 0.10, 0.64, 0.90, sh(col, 0.78), 8, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.5), 6, 1.6)


def paint_clapboard(t, col, rng, laps=16):
    light = mix(col, (252, 246, 232), 0.42)
    dark = mix(PEEL, col, 0.30)
    deep = mix(PEEL, WOOD, 0.55)
    under = H("#8B6B4A")
    bands_v(t, col, rng, light, dark)
    for i in range(1, laps):
        v = i / float(laps)
        t.line([(0.0, v), (1.0, v)], mix(PEEL, under, 0.45), 1.0)
        t.line([(0.0, v - 0.012), (1.0, v - 0.012)], mix(light, (255, 252, 244), 0.25), 0.8)
    t.rect(0.0, 0.0, 0.05, 1.0, mix(col, PEEL, 0.45))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(col, PEEL, 0.58))
    t.line([(0.05, 0.0), (0.05, 1.0)], deep, 1.6)
    t.line([(0.95, 0.0), (0.95, 1.0)], deep, 1.6)
    for _ in range(9):
        cu = rng.uniform(0.10, 0.86)
        cv = rng.uniform(0.10, 0.88)
        ru = rng.uniform(0.035, 0.085)
        rv = rng.uniform(0.020, 0.045)
        t.ell(cu, cv, ru, rv, mix(PEEL, col, 0.35))
        t.ell(cu + ru * 0.15, cv + rv * 0.12, ru * 0.60, rv * 0.58, PEEL)
        t.ell(cu + ru * 0.20, cv + rv * 0.18, ru * 0.28, rv * 0.28, under)
    for _ in range(4):
        u = rng.uniform(0.12, 0.88)
        v0 = rng.uniform(0.10, 0.40)
        t.line([(u, v0), (u + rng.uniform(-0.02, 0.02), v0 + rng.uniform(0.14, 0.30))],
               mix(PEEL, col, 0.40), rng.uniform(1.2, 2.0))
    t.rect(0.0, 0.0, 1.0, 0.045, light)
    t.rect(0.0, 0.955, 1.0, 1.0, mix(dark, deep, 0.35))
    t.hatch(0.07, 0.06, 0.93, 0.28, mix(light, (255, 252, 244), 0.25), 8, 0.11, -0.55, 1.25)
    t.hatch(0.07, 0.66, 0.93, 0.93, mix(deep, PEEL, 0.35), 10, 0.12, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.60, mix(col, PEEL, 0.55), 6, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 4, 1.5)


def paint_belfry(t, col, rng):
    dark = WOOD_D
    deeper = mix(dark, (16, 12, 10), 0.45)
    light = mix(col, (252, 246, 232), 0.42)
    bands_v(t, col, rng, light, mix(PEEL, col, 0.30))
    # corner posts
    for (u0, u1) in ((0.0, 0.14), (0.86, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, mix(col, PEEL, 0.30 if u0 == 0.0 else 0.50))
        t.rect(u0, 0.0, u0 + 0.024, 1.0, mix(light, col, 0.35))
        t.line([(u0, 0.0), (u0, 1.0)], deeper, 1.6)
        t.hatch(u0 + 0.04, 0.12, u1 - 0.03, 0.88, mix(PEEL, WOOD, 0.40), 3, 0.12, -0.8, 1.0)
    # louvered opening (dark shadow behind slats)
    t.rect(0.20, 0.09, 0.80, 0.91, dark)
    t.rect(0.20, 0.09, 0.80, 0.15, deeper)
    t.rect(0.20, 0.85, 0.80, 0.91, mix(dark, PEEL, 0.30))
    for k in range(9):
        v0 = 0.15 + k * 0.0778
        t.rect(0.215, v0, 0.785, v0 + 0.034, mix(WOOD, col, 0.35))
        t.rect(0.215, v0 + 0.034, 0.785, v0 + 0.050, deeper)
        t.line([(0.215, v0 + 0.004), (0.785, v0 + 0.004)], mix(light, col, 0.35), 1.0)
        t.hatch(0.23, v0 + 0.034, 0.77, v0 + 0.050, dark, 3, 0.10, -0.5, 1.0)
    t.line([(0.20, 0.09), (0.20, 0.91)], deeper, 1.8)
    t.line([(0.80, 0.09), (0.80, 0.91)], deeper, 1.8)
    t.line([(0.20, 0.09), (0.80, 0.09)], mix(col, light, 0.45), 1.6)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, mix(PEEL, WOOD, 0.50))
    t.hatch(0.16, 0.04, 0.84, 0.08, mix(light, (255, 252, 244), 0.25), 5, 0.08, -0.5, 1.1)
    t.hatch(0.22, 0.90, 0.78, 0.945, deeper, 4, 0.09, -0.7, 1.1)
    t.wear(mix(col, light, 0.5), 4, 1.5)


def paint_spire(t, col, rng):
    light = mix(col, (224, 230, 234), 0.45)
    dark = mix(col, (40, 46, 54), 0.50)
    deep = mix(col, (24, 28, 34), 0.58)
    bands_v(t, col, rng, light, dark)
    for u in (0.125, 0.375, 0.625, 0.875):
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.35), 1.4)
        t.line([(u + 0.014, 0.0), (u + 0.014, 1.0)], mix(col, light, 0.40), 1.0)
    for _ in range(12):
        u = rng.uniform(0.08, 0.92)
        v0 = rng.uniform(0.06, 0.40)
        ln = rng.uniform(0.22, 0.52)
        c = mix(RUST, col, rng.uniform(0.05, 0.30))
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + ln)], c, rng.uniform(1.1, 2.2))
    t.blobs(RUST, 9, 0.08, 0.70, 0.92, 0.95, 0.032)
    t.blobs(mix(RUST, deep, 0.35), 6, 0.08, 0.84, 0.92, 0.97, 0.026)
    t.blobs(mix(col, light, 0.40), 6, 0.10, 0.12, 0.90, 0.50, 0.022)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, mix(dark, deep, 0.45))
    t.hatch(0.05, 0.06, 0.95, 0.28, mix(light, (255, 255, 250), 0.25), 9, 0.11, -0.55, 1.25)
    t.hatch(0.05, 0.66, 0.95, 0.93, deep, 12, 0.12, -0.7, 1.35)
    t.hatch(0.10, 0.36, 0.90, 0.60, sh(col, 0.78), 6, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 4, 1.5)


def paint_cross(t, col, rng):
    light = mix(col, WOOD_L, 0.55)
    dark = mix(col, WOOD_D, 0.58)
    deep = mix(WOOD_D, (14, 10, 8), 0.50)
    hi = mix(WOOD_L, (226, 196, 160), 0.35)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 10)
    # paint-only cross motif: vertical bar + horizontal arm, dark with worn edges
    t.rect(0.39, 0.03, 0.61, 0.97, WOOD_D)
    t.rect(0.09, 0.25, 0.91, 0.43, WOOD_D)
    t.rect(0.405, 0.05, 0.585, 0.95, mix(WOOD_D, (74, 56, 40), 0.35))
    t.rect(0.11, 0.265, 0.89, 0.415, mix(WOOD_D, (74, 56, 40), 0.35))
    t.line([(0.39, 0.03), (0.39, 0.97)], deep, 1.6)
    t.line([(0.61, 0.03), (0.61, 0.97)], deep, 1.6)
    t.line([(0.39, 0.03), (0.61, 0.03)], deep, 1.6)
    t.line([(0.39, 0.97), (0.61, 0.97)], deep, 1.6)
    t.line([(0.09, 0.25), (0.91, 0.25)], deep, 1.6)
    t.line([(0.09, 0.43), (0.91, 0.43)], deep, 1.6)
    t.line([(0.09, 0.25), (0.09, 0.43)], deep, 1.6)
    t.line([(0.91, 0.25), (0.91, 0.43)], deep, 1.6)
    t.line([(0.415, 0.06), (0.415, 0.94)], hi, 1.2)
    t.line([(0.12, 0.275), (0.88, 0.275)], hi, 1.2)
    t.rect(0.0, 0.0, 1.0, 0.04, light)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.hatch(0.42, 0.10, 0.58, 0.60, deep, 6, 0.09, -0.8, 1.1)
    t.hatch(0.14, 0.30, 0.86, 0.40, deep, 6, 0.09, -0.8, 1.1)
    t.hatch(0.04, 0.06, 0.34, 0.22, mix(light, (255, 250, 235), 0.20), 4, 0.09, -0.6, 1.1)
    t.hatch(0.04, 0.66, 0.34, 0.94, deep, 5, 0.10, -0.7, 1.2)
    t.wear(hi, 3, 1.4)


def paint_stone(t, col, rng, joints=4):
    light = mix(col, (240, 236, 224), 0.45)
    dark = mix(col, (108, 92, 76), 0.45)
    deep = mix(col, (62, 54, 46), 0.55)
    moss = (96, 104, 66)
    bands_v(t, col, rng, light, dark)
    for r in range(1, joints):
        v = r / float(joints)
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.45), 1.6)
        t.line([(0.0, v + 0.014), (1.0, v + 0.014)], mix(col, light, 0.40), 1.0)
    for r in range(joints):
        v0 = r / float(joints)
        v1 = (r + 1) / float(joints)
        uj = rng.uniform(0.22, 0.78)
        t.line([(uj, v0), (uj, v1)], mix(dark, deep, 0.40), 1.3)
        bc = mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.15, 0.35))
        if uj > 0.30:
            t.rect(0.01, v0 + 0.018, uj - 0.015, v1 - 0.018, bc)
        if uj < 0.72:
            t.rect(uj + 0.015, v0 + 0.018, 0.99, v1 - 0.018, bc)
    for _ in range(5):
        u = rng.uniform(0.08, 0.82)
        v = rng.uniform(0.10, 0.86)
        pts = [(u, v)]
        for _k in range(3):
            u += rng.uniform(0.02, 0.07) * rng.choice([-1, 1])
            v += rng.uniform(0.02, 0.06)
            pts.append((u, v))
        t.line(pts, mix(deep, dark, 0.35), 1.2)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, mix(dark, deep, 0.40))
    t.blobs(moss, 5, 0.04, 0.86, 0.36, 0.99, 0.032)
    t.blobs(mix(col, light, 0.45), 6, 0.06, 0.08, 0.94, 0.30, 0.024)
    t.hatch(0.05, 0.06, 0.95, 0.27, mix(light, (255, 255, 248), 0.25), 8, 0.11, -0.55, 1.25)
    t.hatch(0.05, 0.66, 0.95, 0.93, mix(deep, dark, 0.30), 10, 0.12, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.60, mix(col, dark, 0.50), 6, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 4, 1.5)


def paint_door(t, col, rng):
    light = mix(col, WOOD_L, 0.50)
    dark = mix(col, WOOD_D, 0.58)
    deep = mix(WOOD_D, (14, 10, 8), 0.50)
    panel = mix(WOOD_D, (52, 40, 30), 0.30)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 16)
    # stiles and rails
    for (u0, u1) in ((0.0, 0.11), (0.89, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, mix(col, dark, 0.25))
        t.line([(u1 if u0 == 0.0 else u0, 0.0), (u1 if u0 == 0.0 else u0, 1.0)], deep, 1.8)
    for (v0, v1) in ((0.0, 0.055), (0.44, 0.52), (0.94, 1.0)):
        t.rect(0.0, v0, 1.0, v1, mix(col, light, 0.25))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
    # two tall recessed panels (paint only, dark #43332A)
    for (v0, v1) in ((0.09, 0.42), (0.55, 0.90)):
        t.rect(0.15, v0, 0.85, v1, panel)
        t.line([(0.15, v0), (0.85, v0)], deep, 2.0)
        t.line([(0.15, v0), (0.15, v1)], deep, 2.0)
        t.line([(0.15, v1), (0.85, v1)], mix(light, WOOD_L, 0.45), 1.4)
        t.line([(0.85, v0), (0.85, v1)], mix(light, WOOD_L, 0.45), 1.4)
        t.line([(0.18, v0 + 0.012), (0.18, v1 - 0.012)], mix(panel, (94, 74, 54), 0.45), 1.2)
        t.hatch(0.20, v0 + 0.03, 0.80, v1 - 0.03, deep, 8, 0.11, -0.8, 1.15)
        t.hatch(0.22, v0 + 0.03, 0.78, v0 + 0.10, mix(panel, (104, 82, 60), 0.35), 3, 0.09, -0.5, 1.0)
    # arch head shading at the top
    t.line([(0.0, 0.10), (0.50, 0.02), (1.0, 0.10)], deep, 1.6)
    # hinge straps and ring pull (paint)
    for vv in (0.16, 0.80):
        t.rect(0.0, vv, 0.20, vv + 0.045, H("#56606A"))
        t.rect(0.0, vv, 0.20, vv + 0.012, mix(H("#56606A"), (214, 220, 224), 0.40))
        t.hatch(0.03, vv + 0.016, 0.18, vv + 0.042, deep, 3, 0.07, -0.5, 1.0)
    t.ell(0.075, 0.62, 0.040, 0.030, H("#56606A"))
    t.ell(0.075, 0.62, 0.022, 0.016, deep)
    t.ell(0.068, 0.612, 0.010, 0.007, mix(H("#56606A"), (214, 220, 224), 0.45))
    # studs on rails
    for uu in (0.30, 0.50, 0.70):
        nail(t, uu, 0.48, deep, mix(light, (226, 196, 160), 0.35))
    # weather and wear
    t.blobs(mix(WOOD_D, col, 0.35), 5, 0.16, 0.72, 0.84, 0.94, 0.028)
    t.rect(0.0, 0.97, 1.0, 1.0, mix(deep, col, 0.30))
    t.hatch(0.04, 0.04, 0.34, 0.20, mix(light, (255, 250, 235), 0.20), 4, 0.09, -0.6, 1.1)
    t.hatch(0.04, 0.66, 0.34, 0.94, deep, 5, 0.10, -0.7, 1.2)
    t.wear(mix(col, light, 0.5), 4, 1.5)


def paint_threshold(t, col, rng):
    light = mix(col, (226, 196, 160), 0.40)
    dark = mix(col, WOOD_D, 0.52)
    deep = mix(WOOD_D, (14, 10, 8), 0.45)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 10)
    t.rect(0.0, 0.0, 1.0, 0.10, light)
    t.rect(0.0, 0.86, 1.0, 1.0, deep)
    t.blobs(mix(col, (180, 150, 112), 0.40), 8, 0.10, 0.12, 0.90, 0.40, 0.030)
    t.blobs(deep, 6, 0.08, 0.60, 0.92, 0.92, 0.032)
    for _ in range(6):
        u = rng.uniform(0.08, 0.74)
        v = rng.uniform(0.16, 0.80)
        t.line([(u, v), (u + rng.uniform(0.08, 0.16), v + rng.uniform(-0.03, 0.03))], deep, 1.3)
    t.hatch(0.05, 0.06, 0.95, 0.28, mix(light, (255, 250, 235), 0.22), 6, 0.10, -0.5, 1.2)
    t.hatch(0.05, 0.66, 0.95, 0.93, deep, 8, 0.11, -0.7, 1.25)
    t.hatch(0.08, 0.36, 0.92, 0.60, sh(col, 0.80), 5, 0.09, 0.75, 1.0)
    t.wear(light, 4, 1.5)


# glass pane v-ranges from the 25 window rings (v = (4.70 - y) / 2.80)
PANES = [(0.0500, 0.1750), (0.1893, 0.3143), (0.3500, 0.4750),
         (0.5107, 0.6357), (0.6714, 0.7964), (0.8321, 0.9571)]


def paint_window(t, col, rng, boarded=False):
    trim = CREAM
    t_light = mix(trim, (252, 246, 232), 0.42)
    t_dark = mix(PEEL, trim, 0.35)
    deep = mix(PEEL, WOOD, 0.55)
    bands_v(t, trim, rng, t_light, t_dark)
    # side margins of the window trim
    t.rect(0.0, 0.0, 0.05, 1.0, mix(trim, PEEL, 0.42))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(trim, PEEL, 0.58))
    t.line([(0.05, 0.0), (0.05, 1.0)], deep, 1.5)
    t.line([(0.95, 0.0), (0.95, 1.0)], deep, 1.5)
    u0, u1 = 0.062, 0.938
    for (v0, v1) in PANES:
        if boarded:
            board = col
            bl = mix(board, WOOD_L, 0.50)
            bd = mix(board, WOOD_D, 0.55)
            ddeep = mix(WOOD_D, (14, 10, 8), 0.50)
            t.rect(u0, v0, u1, v1, board)
            h = v1 - v0
            t.rect(u0, v0, u1, v0 + h * 0.26, bl)
            t.rect(u0, v0 + h * 0.66, u1, v1, bd)
            for k in (1, 2):
                vv = v0 + h * k / 3.0
                t.line([(u0, vv), (u1, vv)], ddeep, 1.5)
                t.line([(u0, vv + 0.004), (u1, vv + 0.004)], mix(board, bl, 0.45), 0.9)
            for _ in range(4):
                uu = rng.uniform(u0 + 0.04, u1 - 0.20)
                vv = rng.uniform(v0 + 0.012, v1 - 0.016)
                t.line([(uu, vv), (uu + rng.uniform(0.08, 0.18), vv + rng.uniform(-0.004, 0.004))],
                       mix(board, bl if rng.random() < 0.5 else ddeep, 0.40), 1.0)
            for (nu, nv) in ((u0 + 0.03, v0 + 0.012), (u1 - 0.03, v0 + 0.012),
                             (u0 + 0.03, v1 - 0.014), (u1 - 0.03, v1 - 0.014)):
                nail(t, nu, nv, ddeep, mix(bl, (226, 196, 160), 0.35))
            t.hatch(u0 + 0.03, v0 + h * 0.68, u1 - 0.03, v1 - 0.01, ddeep, 4, 0.09, -0.75, 1.1)
            t.hatch(u0 + 0.03, v0 + 0.01, u1 - 0.03, v0 + h * 0.24, mix(bl, (255, 250, 235), 0.20), 2, 0.08, -0.5, 1.0)
        else:
            glass = col
            gl = mix(glass, (126, 146, 164), 0.40)
            gd = mix(glass, (18, 24, 32), 0.45)
            gdeep = mix(glass, (10, 14, 20), 0.55)
            t.rect(u0, v0, u1, v1, glass)
            h = v1 - v0
            t.rect(u0, v0, u1, v0 + h * 0.28, gl)
            t.rect(u0, v0 + h * 0.68, u1, v1, gd)
            t.line([(u0 + 0.07, v1 - 0.008), (u0 + 0.27, v0 + 0.008)],
                   mix(glass, (176, 196, 210), 0.45), 1.7)
            t.line([(u0 + 0.32, v1 - 0.008), (u0 + 0.44, v0 + 0.008)],
                   mix(glass, (160, 180, 196), 0.35), 1.2)
            t.line([(u0 + 0.56, v1 - 0.008), (u0 + 0.64, v0 + 0.008)],
                   mix(glass, (160, 180, 196), 0.30), 1.0)
            t.hatch(u0 + 0.04, v0 + h * 0.68, u1 - 0.04, v1 - 0.008, gdeep, 4, 0.10, -0.85, 1.1)
            t.hatch(u0 + 0.04, v0 + 0.008, u1 - 0.04, v0 + h * 0.24, mix(gl, (210, 224, 234), 0.30), 2, 0.08, -0.6, 1.0)
        for (x0, x1, y0, y1) in ((u0, u1, v0, v0), (u0, u1, v1, v1), (u0, u0, v0, v1), (u1, u1, v0, v1)):
            t.line([(x0, y0), (x1, y1)], deep, 1.3)
        t.line([(u0 + 0.006, v0 + 0.007), (u1 - 0.006, v0 + 0.007)], t_light, 0.9)
        t.rect(u0, v1, u1, min(1.0, v1 + 0.007), t_dark)
    t.rect(0.0, 0.0, 1.0, 0.03, t_light)
    t.rect(0.0, 0.97, 1.0, 1.0, mix(t_dark, deep, 0.35))
    t.line([(0.0, 0.957), (1.0, 0.957)], deep, 1.2)
    t.blobs(mix(PEEL, trim, 0.35), 5, 0.10, 0.02, 0.70, 0.90, 0.022)
    t.hatch(0.07, 0.03, 0.93, 0.048, mix(t_light, (255, 252, 244), 0.25), 5, 0.08, -0.5, 1.0)
    t.hatch(0.07, 0.962, 0.93, 0.985, deep, 4, 0.09, -0.7, 1.1)
    t.wear(t_light, 4, 1.5)


def paint_sign_board(t, col, rng):
    light = mix(col, WOOD_L, 0.50)
    dark = mix(col, WOOD_D, 0.55)
    deep = mix(WOOD_D, (14, 10, 8), 0.50)
    c_light = mix(CREAM, (254, 248, 234), 0.40)
    c_dark = mix(PEEL, CREAM, 0.30)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 12)
    # blank sign face (no lettering)
    t.rect(0.065, 0.11, 0.935, 0.89, CREAM)
    t.rect(0.065, 0.11, 0.935, 0.28, c_light)
    t.rect(0.065, 0.70, 0.935, 0.89, c_dark)
    for _ in range(14):
        u = rng.uniform(0.09, 0.68)
        v = rng.uniform(0.14, 0.86)
        c = mix(CREAM, PEEL if rng.random() < 0.6 else (252, 246, 232), rng.uniform(0.20, 0.45))
        t.line([(u, v), (u + rng.uniform(0.10, 0.24), v + rng.uniform(-0.012, 0.012))], c, rng.uniform(1.0, 1.8))
    t.line([(0.065, 0.11), (0.935, 0.11)], deep, 1.8)
    t.line([(0.065, 0.89), (0.935, 0.89)], deep, 1.8)
    t.line([(0.065, 0.11), (0.065, 0.89)], deep, 1.8)
    t.line([(0.935, 0.11), (0.935, 0.89)], deep, 1.8)
    t.rect(0.065, 0.11, 0.935, 0.128, mix(c_dark, PEEL, 0.30))
    t.line([(0.085, 0.896), (0.915, 0.896)], mix(c_light, (255, 255, 250), 0.35), 1.2)
    # weather streak on the blank face
    for _ in range(4):
        u = rng.uniform(0.12, 0.88)
        v0 = rng.uniform(0.14, 0.28)
        t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 + rng.uniform(0.12, 0.28))],
               mix(PEEL, CREAM, 0.35), 1.2)
    for (nu, nv) in ((0.032, 0.07), (0.968, 0.07), (0.032, 0.93), (0.968, 0.93)):
        nail(t, nu, nv, deep, mix(light, (226, 196, 160), 0.35))
    t.hatch(0.09, 0.72, 0.91, 0.87, mix(PEEL, deep, 0.25), 8, 0.12, -0.65, 1.25)
    t.hatch(0.09, 0.13, 0.91, 0.26, mix(c_light, (255, 255, 250), 0.25), 6, 0.11, -0.5, 1.15)
    t.hatch(0.02, 0.62, 0.05, 0.95, deep, 4, 0.10, -0.7, 1.2)
    t.hatch(0.02, 0.04, 0.98, 0.10, mix(light, (255, 250, 235), 0.20), 5, 0.09, -0.55, 1.1)
    t.wear(light, 4, 1.5)


def paint_sign_post(t, col, rng):
    light = mix(col, WOOD_L, 0.50)
    dark = mix(col, WOOD_D, 0.58)
    deep = mix(WOOD_D, (14, 10, 8), 0.50)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    t.blobs(mix(col, dark, 0.45), 5, 0.08, 0.10, 0.92, 0.90, 0.030)
    t.hatch(0.07, 0.08, 0.93, 0.28, mix(light, (255, 250, 235), 0.22), 5, 0.10, -0.6, 1.2)
    t.hatch(0.07, 0.66, 0.93, 0.92, deep, 7, 0.11, -0.7, 1.25)
    t.hatch(0.11, 0.38, 0.89, 0.58, sh(col, 0.80), 4, 0.09, 0.8, 1.0)
    t.wear(light, 3, 1.4)


def paint_kudzu(t, col, rng):
    gl = mix(col, G_LIGHT, 0.55)
    gd = mix(col, G_DARK, 0.65)
    deep = mix(G_DARK, (20, 28, 14), 0.45)
    bands_v(t, col, rng, gl, gd)
    # large leafy clusters
    for _ in range(26):
        cu = rng.uniform(0.06, 0.94)
        cv = rng.uniform(0.06, 0.94)
        c = mix(col, gl if rng.random() < 0.45 else gd, rng.uniform(0.25, 0.70))
        t.ell(cu, cv, rng.uniform(0.05, 0.11), rng.uniform(0.04, 0.09), c)
    # leaf daubs in the three greens
    for _ in range(70):
        cu = rng.uniform(0.04, 0.96)
        cv = rng.uniform(0.04, 0.96)
        c = rng.choice([G_LIGHT, mix(col, G_LIGHT, 0.35), col, mix(col, G_DARK, 0.45), G_DARK])
        t.ell(cu, cv, rng.uniform(0.016, 0.042), rng.uniform(0.012, 0.030), c)
    # vines
    for _ in range(6):
        u = rng.uniform(0.05, 0.85)
        v = rng.uniform(0.04, 0.60)
        pts = [(u, v)]
        for _k in range(5):
            u += rng.uniform(0.02, 0.07) * rng.choice([-1, 1])
            v += rng.uniform(0.05, 0.10)
            pts.append((min(0.98, max(0.02, u)), min(0.98, v)))
        t.line(pts, deep, rng.uniform(1.2, 1.9))
    t.blobs(deep, 9, 0.06, 0.70, 0.94, 0.97, 0.040)
    t.blobs(mix(G_LIGHT, (222, 232, 178), 0.30), 8, 0.06, 0.06, 0.94, 0.34, 0.030)
    t.hatch(0.05, 0.05, 0.95, 0.28, mix(G_LIGHT, (232, 240, 190), 0.40), 10, 0.11, -0.55, 1.25)
    t.hatch(0.05, 0.66, 0.95, 0.94, deep, 13, 0.12, -0.7, 1.35)
    t.hatch(0.10, 0.36, 0.90, 0.60, mix(col, G_DARK, 0.50), 7, 0.09, 0.75, 1.0)
    t.wear(mix(col, gl, 0.55), 5, 1.5)


D = {
    "Base_Piers": paint_base_piers, "Nave_Body": paint_nave, "Roof": paint_roof,
    "Steeple_Base": paint_clapboard, "Steeple_Belfry": paint_belfry, "Steeple_Spire": paint_spire,
    "Steeple_Cross": paint_cross, "Steps_Lower": paint_stone, "Steps_Upper": paint_stone,
    "Steps_Landing": paint_stone, "Door_Leaf_L": paint_door, "Door_Leaf_R": paint_door,
    "Door_Threshold": paint_threshold, "Sign_Board": paint_sign_board, "Sign_Post_L": paint_sign_post,
    "Sign_Post_R": paint_sign_post, "Kudzu_Rear": paint_kudzu, "Kudzu_Front": paint_kudzu,
}
BOARDED = {"Window_PosX_2", "Window_Rear_1"}



def lift_luma(img, floor=40):
    """Hard gate: every atlas pixel has Rec.601 luma >= floor."""
    px = IMG.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < floor:
                k = int(__import__("math").ceil(floor - lum))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect, rng)
    if name.startswith("Window_"):
        paint_window(t, col, rng, boarded=(name in BOARDED))
        return
    fn = D.get(name)
    if fn is None:
        raise RuntimeError("no painter for " + name)
    fn(t, col, rng)


def main():
    global IMG
    rng = random.Random(0xCC0C1)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 28, len(rects)
    for name in sorted(rects):
        paint_tile(name, rects[name], rng)
    lifted = lift_luma(IMG, 40)
    px = IMG.load()
    minl = min(0.299 * px[x, y][0] + 0.587 * px[x, y][1] + 0.114 * px[x, y][2]
               for x in range(L.ATLAS) for y in range(L.ATLAS))
    print("LUMA_FLOOR lifted %d min luma %.2f" % (lifted, minl))
    assert minl >= 40.0, minl
    IMG.save(OUT, optimize=True)
    print("ATLAS_DONE", OUT, IMG.size, "tiles", len(rects), "max_y", max(r[3] for r in rects.values()))


if __name__ == "__main__":
    main()
