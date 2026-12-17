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
    # WP7-PIERS: 3 clean value bands, crisp cinder-block joints/fasteners.
    mortar = H("#6A5A4A")
    light = mix(col, (222, 210, 190), 0.38)
    mid = col
    dark = mix(col, mortar, 0.58)
    deep = mix(mortar, (36, 30, 26), 0.35)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    rows = 8
    cols = 3
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)
        sh_c = light if r % 2 == 0 else mid
        if r % 3 == 1:
            sh_c = mix(mid, dark, 0.35)
        for k in range(cols):
            u0 = (k / float(cols) + (0.5 / cols if r % 2 else 0.0)) % 1.0
            u1 = min(1.0, u0 + 1.0 / cols - 0.012)
            if u0 < 0.995:
                t.rect(u0 + 0.006, v0 + 0.014, u1, v1 - 0.012,
                       sh_c if (k + r) % 2 == 0 else mix(sh_c, dark, 0.22))
        for k in range(cols):
            uj = (k / float(cols) + (0.5 / cols if r % 2 else 0.0)) % 1.0
            t.line([(uj, v0), (uj, v1)], deep, 1.6)
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)
    t.line([(0.0, 0.035), (1.0, 0.035)], deep, 1.8)
    t.line([(0.0, 0.955), (1.0, 0.955)], deep, 1.8)
    for r in range(1, rows, 2):
        vv = r / float(rows) + 0.045
        for k in (0.08, 0.42, 0.75):
            t.rect(k - 0.012, vv - 0.012, k + 0.012, vv + 0.012, deep)


def paint_nave(t, col, rng):
    # WP7-NAVE: 3 clean value bands, crisp clapboard laps, corner boards, fasteners.
    light = mix(col, (252, 246, 232), 0.42)
    mid = mix(col, PEEL, 0.14)
    dark = mix(PEEL, col, 0.30)
    deep = mix(PEEL, WOOD, 0.55)
    under = H("#8B6B4A")
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for i in range(1, 50):
        v = i / 50.0
        t.line([(0.0, v), (1.0, v)], mix(PEEL, under, 0.45), 1.6)
        t.line([(0.0, v - 0.008), (1.0, v - 0.008)], mix(light, (255, 252, 244), 0.25), 1.0)
    t.rect(0.0, 0.0, 0.026, 1.0, mix(col, PEEL, 0.45))
    t.rect(0.974, 0.0, 1.0, 1.0, mix(col, PEEL, 0.55))
    t.line([(0.026, 0.0), (0.026, 1.0)], deep, 1.8)
    t.line([(0.974, 0.0), (0.974, 1.0)], deep, 1.8)
    for r in range(1, 25):
        v = r / 25.0
        for u in (0.10, 0.30, 0.50, 0.70, 0.90):
            t.rect(u - 0.010, v + 0.012, u + 0.010, v + 0.026, deep)
            t.rect(u - 0.005, v + 0.016, u + 0.005, v + 0.022, light)
    for (cu, cv, ru, rv) in ((0.18, 0.72, 0.030, 0.018), (0.52, 0.44, 0.024, 0.016),
                             (0.76, 0.24, 0.028, 0.014), (0.40, 0.84, 0.020, 0.012)):
        t.rect(cu, cv, cu + ru, cv + rv, PEEL)
        t.rect(cu + ru * 0.25, cv + rv * 0.25, cu + ru * 0.70, cv + rv * 0.70, under)


def paint_roof(t, col, rng):
    # RP5-ROOF: 3 clean value bands, crisp standing seams and fasteners.
    light = mix(col, (222, 228, 232), 0.48)
    mid = mix(col, (140, 150, 160), 0.20)
    dark = mix(col, (44, 52, 60), 0.50)
    deep = mix(col, (24, 28, 34), 0.64)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, mid)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    t.rect(0.455, 0.0, 0.545, 1.0, mix(light, col, 0.10))
    t.line([(0.455, 0.0), (0.455, 1.0)], deep, 2.0)
    t.line([(0.545, 0.0), (0.545, 1.0)], deep, 2.0)
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    for i in range(1, 12):
        v = i / 12.0
        t.line([(0.02, v), (0.98, v)], deep, 1.8)
        t.line([(0.02, v + 0.007), (0.98, v + 0.007)], mix(light, (255, 255, 255), 0.22), 1.0)
        for u in (0.14, 0.36, 0.64, 0.86):
            t.rect(u - 0.012, v + 0.022, u + 0.012, v + 0.044, deep)
            t.rect(u - 0.007, v + 0.027, u + 0.007, v + 0.039, light)


def paint_clapboard(t, col, rng, laps=16):
    # WP7-CLAP: 3 clean value bands, crisp laps, corner boards, fastener marks.
    light = mix(col, (252, 246, 232), 0.42)
    mid = mix(col, PEEL, 0.14)
    dark = mix(PEEL, col, 0.30)
    deep = mix(PEEL, WOOD, 0.55)
    under = H("#8B6B4A")
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for i in range(1, laps):
        v = i / float(laps)
        t.line([(0.0, v), (1.0, v)], mix(PEEL, under, 0.45), 1.8)
        t.line([(0.0, v - 0.012), (1.0, v - 0.012)], mix(light, (255, 252, 244), 0.25), 1.0)
    t.rect(0.0, 0.0, 0.05, 1.0, mix(col, PEEL, 0.45))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(col, PEEL, 0.58))
    t.line([(0.05, 0.0), (0.05, 1.0)], deep, 1.8)
    t.line([(0.95, 0.0), (0.95, 1.0)], deep, 1.8)
    t.rect(0.0, 0.0, 1.0, 0.045, light)
    t.rect(0.0, 0.955, 1.0, 1.0, mix(dark, deep, 0.35))
    for r in range(1, laps):
        v = r / float(laps)
        for u in (0.16, 0.50, 0.84):
            t.rect(u - 0.012, v + 0.014, u + 0.012, v + 0.032, deep)
            t.rect(u - 0.005, v + 0.019, u + 0.005, v + 0.027, light)


def paint_belfry(t, col, rng):
    # RP5-BELFRY: 3 clean value bands, crisp louver slats and fasteners.
    light = mix(col, (252, 246, 232), 0.42)
    mid = mix(col, PEEL, 0.16)
    dark = mix(col, PEEL, 0.42)
    deep = mix(WOOD_D, (26, 22, 18), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.14, 1.0, light)
    t.rect(0.86, 0.0, 1.0, 1.0, dark)
    t.line([(0.14, 0.0), (0.14, 1.0)], deep, 2.0)
    t.line([(0.86, 0.0), (0.86, 1.0)], deep, 2.0)
    t.rect(0.20, 0.10, 0.80, 0.90, deep)
    for k in range(8):
        v0 = 0.13 + k * 0.090
        v1 = v0 + 0.056
        t.rect(0.215, v0, 0.785, v1, mix(WOOD, col, 0.35))
        t.rect(0.215, v0, 0.785, v0 + 0.016, light)
        t.rect(0.215, v1 - 0.012, 0.785, v1, dark)
        t.rect(0.235, v0 + 0.024, 0.258, v0 + 0.042, deep)
        t.rect(0.742, v0 + 0.024, 0.765, v0 + 0.042, deep)
    t.line([(0.20, 0.10), (0.20, 0.90)], deep, 2.0)
    t.line([(0.80, 0.10), (0.80, 0.90)], deep, 2.0)
    t.line([(0.20, 0.10), (0.80, 0.10)], deep, 2.0)
    t.line([(0.20, 0.90), (0.80, 0.90)], light, 1.5)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, dark)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.8)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.8)


def paint_spire(t, col, rng):
    # RP5-SPIRE: crisp 3 bands, raised rib lines, fasteners.
    light = mix(col, (224, 230, 234), 0.48)
    mid = mix(col, (146, 156, 166), 0.20)
    dark = mix(col, (42, 50, 58), 0.50)
    deep = mix(col, (22, 26, 32), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    for u in (0.125, 0.375, 0.625, 0.875):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(light, (255, 255, 255), 0.22), 1.0)
        for v in (0.16, 0.50, 0.84):
            t.rect(u + 0.022, v - 0.012, u + 0.044, v + 0.012, deep)
            t.rect(u + 0.027, v - 0.007, u + 0.039, v + 0.007, light)
    t.rect(0.0, 0.0, 1.0, 0.035, deep)
    t.rect(0.0, 0.035, 1.0, 0.055, light)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)


def paint_cross(t, col, rng):
    # CC9-CROSS: 3 clean value bands, crisp cross motif, fasteners; no hatch/wear.
    light = mix(col, WOOD_L, 0.55)
    dark = mix(col, WOOD_D, 0.58)
    deep = mix(WOOD_D, (14, 10, 8), 0.50)
    hi = mix(WOOD_L, (226, 196, 160), 0.35)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(light, (240, 220, 190), 0.35))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.5)
    t.line([(0.0, 0.34), (1.0, 0.34)], deep, 1.5)
    t.line([(0.0, 0.66), (1.0, 0.66)], deep, 1.5)
    # painted cross motif: vertical bar + horizontal arm, crisp painted edges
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
    for u, v in ((0.42, 0.12), (0.58, 0.12), (0.42, 0.88), (0.58, 0.88), (0.14, 0.34), (0.86, 0.34)):
        t.rect(u - 0.012, v - 0.020, u + 0.012, v + 0.020, deep)
        t.rect(u - 0.005, v - 0.008, u + 0.005, v + 0.008, hi)


def paint_stone(t, col, rng, joints=4):
    # GP8-STONE: 3 clean value bands, crisp block joints, dowel marks.
    light = mix(col, (240, 236, 224), 0.45)
    mid = col
    dark = mix(col, (108, 92, 76), 0.45)
    deep = mix(col, (62, 54, 46), 0.55)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for r in range(1, joints):
        v = r / float(joints)
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.45), 2.0)
        t.line([(0.0, v + 0.014), (1.0, v + 0.014)], mix(col, light, 0.40), 1.1)
    for r in range(joints):
        v0 = r / float(joints)
        v1 = (r + 1) / float(joints)
        uj = 0.30 if r % 2 == 0 else 0.70
        t.line([(uj, v0), (uj, v1)], mix(dark, deep, 0.40), 1.8)
        vc = light if r % 2 == 0 else mix(mid, light, 0.35)
        if r % 3 == 2:
            vc = mix(mid, dark, 0.25)
        if uj > 0.30:
            t.rect(0.01, v0 + 0.018, uj - 0.015, v1 - 0.018, vc)
        if uj < 0.72:
            t.rect(uj + 0.015, v0 + 0.018, 0.99, v1 - 0.018, mix(vc, mid, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, mix(dark, deep, 0.40))
    t.line([(0.0, 0.05), (1.0, 0.05)], mix(dark, deep, 0.45), 1.8)
    t.line([(0.0, 0.95), (1.0, 0.95)], mix(dark, deep, 0.45), 1.8)
    for r in range(joints):
        vv = r / float(joints) + 0.06
        for uu in (0.06, 0.94):
            t.rect(uu - 0.014, vv - 0.014, uu + 0.014, vv + 0.014, deep)
            t.rect(uu - 0.006, vv - 0.006, uu + 0.006, vv + 0.006, light)


def paint_door(t, col, rng):
    # DP6-DOOR: 3 clean value bands, crisp panel seams, small fastener marks.
    light = mix(col, WOOD_L, 0.50)
    mid = mix(col, WOOD_L, 0.16)
    dark = mix(col, WOOD_D, 0.52)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    panel = mix(WOOD_D, (52, 40, 30), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    for (u0, u1, c) in ((0.0, 0.11, light), (0.89, 1.0, dark)):
        t.rect(u0, 0.0, u1, 1.0, c)
        t.line([(u1 if u0 == 0.0 else u0, 0.0), (u1 if u0 == 0.0 else u0, 1.0)], deep, 2.0)
    for (v0, v1, c) in ((0.0, 0.055, light), (0.44, 0.52, mid), (0.94, 1.0, dark)):
        t.rect(0.0, v0, 1.0, v1, c)
        t.line([(0.0, v1), (1.0, v1)], deep, 2.0)
    for (v0, v1) in ((0.09, 0.42), (0.55, 0.90)):
        h = v1 - v0
        t.rect(0.15, v0, 0.85, v1, panel)
        t.rect(0.15, v0, 0.85, v0 + h * 0.26, mix(panel, (96, 76, 56), 0.45))
        t.rect(0.15, v1 - h * 0.22, 0.85, v1, mix(panel, (30, 24, 20), 0.35))
        t.line([(0.15, v0), (0.85, v0)], deep, 2.0)
        t.line([(0.15, v0), (0.15, v1)], deep, 2.0)
        t.line([(0.15, v1), (0.85, v1)], mix(light, WOOD_L, 0.45), 1.4)
        t.line([(0.85, v0), (0.85, v1)], mix(light, WOOD_L, 0.45), 1.4)
        for (nu, nv) in ((0.20, v0 + 0.024), (0.80, v0 + 0.024), (0.20, v1 - 0.026), (0.80, v1 - 0.026)):
            t.rect(nu - 0.014, nv - 0.012, nu + 0.014, nv + 0.012, deep)
            t.rect(nu - 0.007, nv - 0.006, nu + 0.007, nv + 0.006, mix(light, (226, 196, 160), 0.35))
    t.line([(0.0, 0.10), (0.50, 0.02), (1.0, 0.10)], deep, 1.6)
    for vv in (0.16, 0.80):
        t.rect(0.0, vv, 0.20, vv + 0.045, H("#56606A"))
        t.rect(0.0, vv, 0.20, vv + 0.014, mix(H("#56606A"), (214, 220, 224), 0.45))
        t.rect(0.0, vv + 0.032, 0.20, vv + 0.045, deep)
        for nu in (0.035, 0.10, 0.165):
            t.rect(nu - 0.010, vv + 0.018, nu + 0.010, vv + 0.028, deep)
    t.ell(0.075, 0.62, 0.042, 0.032, H("#56606A"))
    t.ell(0.075, 0.62, 0.024, 0.017, deep)
    t.ell(0.067, 0.612, 0.010, 0.007, mix(H("#56606A"), (214, 220, 224), 0.45))
    for uu in (0.30, 0.50, 0.70):
        t.rect(uu - 0.014, 0.468, uu + 0.014, 0.492, deep)
        t.rect(uu - 0.006, 0.474, uu + 0.006, 0.486, mix(light, (226, 196, 160), 0.35))


def paint_threshold(t, col, rng):
    # DP6-THRESH: 3 clean bands, crisp edges, small fastener marks.
    light = mix(col, (226, 196, 160), 0.40)
    mid = mix(col, WOOD_L, 0.16)
    dark = mix(col, WOOD_D, 0.52)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 1.0, 0.10, light)
    t.rect(0.0, 0.86, 1.0, 1.0, dark)
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.8)
    t.rect(0.10, 0.36, 0.90, 0.56, mix(col, (180, 150, 112), 0.30))
    t.rect(0.10, 0.46, 0.90, 0.56, mix(col, light, 0.35))
    for nu in (0.06, 0.16, 0.84, 0.94):
        t.rect(nu - 0.014, 0.60, nu + 0.014, 0.76, deep)
        t.rect(nu - 0.006, 0.66, nu + 0.006, 0.70, mix(light, (226, 196, 160), 0.35))


# glass pane v-ranges from the 25 window rings (v = (4.70 - y) / 2.80)
PANES = [(0.0500, 0.1750), (0.1893, 0.3143), (0.3500, 0.4750),
         (0.5107, 0.6357), (0.6714, 0.7964), (0.8321, 0.9571)]


def paint_window(t, col, rng, boarded=False):
    # DP6-WINDOW: clean 3-band trim, crisp pane seams, small fastener marks.
    trim = CREAM
    t_light = mix(trim, (252, 246, 232), 0.42)
    t_mid = mix(trim, PEEL, 0.16)
    t_dark = mix(PEEL, trim, 0.35)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, t_mid)
    t.rect(0.0, 0.0, 0.06, 1.0, t_light)
    t.rect(0.94, 0.0, 1.0, 1.0, t_dark)
    t.line([(0.06, 0.0), (0.06, 1.0)], deep, 1.8)
    t.line([(0.94, 0.0), (0.94, 1.0)], deep, 1.8)
    u0, u1 = 0.07, 0.93
    for (v0, v1) in PANES:
        h = v1 - v0
        if boarded:
            board = col
            bl = mix(board, WOOD_L, 0.50)
            bm = mix(board, WOOD_L, 0.16)
            bd = mix(board, WOOD_D, 0.52)
            ddeep = mix(WOOD_D, (22, 18, 14), 0.30)
            t.rect(u0, v0, u1, v1, bm)
            t.rect(u0, v0, u1, v0 + h * 0.30, bl)
            t.rect(u0, v0 + h * 0.68, u1, v1, bd)
            for k in (1, 2):
                vv = v0 + h * k / 3.0
                t.line([(u0, vv), (u1, vv)], ddeep, 1.8)
                t.line([(u0, vv + 0.005), (u1, vv + 0.005)], mix(bm, bl, 0.55), 1.0)
            for nv in (v0 + 0.012, v1 - 0.014):
                for nu in (u0 + 0.035, (u0 + u1) * 0.5, u1 - 0.035):
                    t.rect(nu - 0.012, nv - 0.010, nu + 0.012, nv + 0.010, ddeep)
                    t.rect(nu - 0.006, nv - 0.005, nu + 0.006, nv + 0.005, mix(bl, (226, 196, 160), 0.40))
        else:
            glass = col
            gl = mix(glass, (126, 146, 164), 0.40)
            gd = mix(glass, (44, 56, 70), 0.30)
            gdeep = mix(glass, (24, 30, 40), 0.42)
            t.rect(u0, v0, u1, v1, glass)
            t.rect(u0, v0, u1, v0 + h * 0.30, gl)
            t.rect(u0, v0 + h * 0.68, u1, v1, gd)
            t.poly([(u0 + 0.09, v1 - 0.008), (u0 + 0.25, v1 - 0.008),
                    (u0 + 0.13, v0 + 0.008), (u0 + 0.05, v0 + 0.008)],
                   mix(glass, (176, 196, 210), 0.45))
            t.poly([(u0 + 0.34, v1 - 0.008), (u0 + 0.43, v1 - 0.008),
                    (u0 + 0.31, v0 + 0.008), (u0 + 0.25, v0 + 0.008)],
                   mix(glass, (156, 176, 194), 0.32))
            t.line([(u0 + 0.04, v0 + 0.012), (u1 - 0.04, v0 + 0.012)], gdeep, 1.1)
            t.line([(u0 + 0.04, v1 - 0.012), (u1 - 0.04, v1 - 0.012)], mix(gl, (206, 220, 230), 0.30), 1.1)
        t.line([(u0, v0), (u1, v0)], deep, 1.8)
        t.line([(u0, v1), (u1, v1)], deep, 1.8)
        t.line([(u0, v0), (u0, v1)], deep, 1.8)
        t.line([(u1, v0), (u1, v1)], deep, 1.8)
        t.rect(u0 + 0.015, v0 + 0.006, u0 + 0.033, v0 + 0.018, deep)
        t.rect(u1 - 0.033, v0 + 0.006, u1 - 0.015, v0 + 0.018, deep)
    t.rect(0.0, 0.0, 1.0, 0.035, t_light)
    t.rect(0.0, 0.965, 1.0, 1.0, t_dark)
    t.line([(0.0, 0.035), (1.0, 0.035)], deep, 1.8)
    t.line([(0.0, 0.965), (1.0, 0.965)], deep, 1.8)
    for nu in (0.12, 0.30, 0.70, 0.88):
        t.rect(nu - 0.012, 0.010, nu + 0.012, 0.026, deep)
        t.rect(nu - 0.005, 0.014, nu + 0.005, 0.022, t_light)


def paint_sign_board(t, col, rng):
    # WP7-SIGN-BOARD: 3 clean bands, blank face, crisp frame, fasteners.
    light = mix(col, WOOD_L, 0.50)
    mid = mix(col, WOOD_L, 0.16)
    dark = mix(col, WOOD_D, 0.55)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    c_light = mix(CREAM, (254, 248, 234), 0.40)
    c_dark = mix(PEEL, CREAM, 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, dark)
    t.rect(0.065, 0.11, 0.935, 0.89, CREAM)
    t.rect(0.065, 0.11, 0.935, 0.28, c_light)
    t.rect(0.065, 0.70, 0.935, 0.89, c_dark)
    for vv in (0.28, 0.70):
        t.line([(0.065, vv), (0.935, vv)], mix(c_dark, PEEL, 0.30), 1.4)
    t.line([(0.065, 0.11), (0.935, 0.11)], deep, 2.0)
    t.line([(0.065, 0.89), (0.935, 0.89)], deep, 2.0)
    t.line([(0.065, 0.11), (0.065, 0.89)], deep, 2.0)
    t.line([(0.935, 0.11), (0.935, 0.89)], deep, 2.0)
    for (nu, nv) in ((0.032, 0.07), (0.968, 0.07), (0.032, 0.93), (0.968, 0.93)):
        t.rect(nu - 0.014, nv - 0.016, nu + 0.014, nv + 0.016, deep)
        t.rect(nu - 0.006, nv - 0.007, nu + 0.006, nv + 0.007, mix(light, (226, 196, 160), 0.35))


def paint_sign_post(t, col, rng):
    # WP7-SIGN-POST: 3 clean bands, crisp edges, fastener marks.
    light = mix(col, WOOD_L, 0.50)
    mid = mix(col, WOOD_L, 0.16)
    dark = mix(col, WOOD_D, 0.58)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    for vv in (0.22, 0.50, 0.78):
        t.rect(0.44, vv - 0.022, 0.56, vv + 0.022, deep)
        t.rect(0.485, vv - 0.008, 0.515, vv + 0.008, mix(light, (226, 196, 160), 0.35))


def paint_kudzu(t, col, rng):
    # CC11-KUDZU: 3 clean value bands, crisp diamond leaf clusters and vine stems; no hatch/blob/wear.
    gl = mix(col, G_LIGHT, 0.55)
    gd = mix(col, G_DARK, 0.65)
    mid = mix(col, G_LIGHT, 0.22)
    deep = mix(G_DARK, (20, 28, 14), 0.45)
    pale = mix(gl, (232, 240, 190), 0.40)
    t.rect(0.0, 0.0, 1.0, 0.34, gl)
    t.rect(0.0, 0.34, 1.0, 0.66, mid)
    t.rect(0.0, 0.66, 1.0, 1.0, gd)
    t.rect(0.0, 0.0, 1.0, 0.05, pale)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.34), (1.0, 0.34)], deep, 1.4)
    t.line([(0.0, 0.66), (1.0, 0.66)], deep, 1.4)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)
    # vine stems: clean angular runs
    for v, flip in ((0.20, 1), (0.50, -1), (0.80, 1)):
        pts = []
        for k in range(13):
            u = 0.02 + 0.96 * k / 12.0
            vv = v + flip * (0.045 if k % 2 else -0.045)
            pts.append((u, min(0.93, max(0.07, vv))))
        t.line(pts, deep, 1.9)
    # crisp diamond leaf clusters on a staggered grid
    rows, cols = 6, 8
    for r in range(rows):
        for c in range(cols):
            cu = (c + (0.5 if r % 2 else 0.0) + 0.5) / float(cols)
            cv = (r + 0.5) / float(rows)
            if cu < 0.07 or cu > 0.93:
                continue
            lc = [pale, mix(col, G_LIGHT, 0.30), col, mix(col, G_DARK, 0.55)][(r + c * 2) % 4]
            du, dv = 0.048, 0.042
            t.poly([(cu, cv - dv), (cu + du, cv), (cu, cv + dv), (cu - du, cv)], lc)
            t.line([(cu, cv - dv), (cu + du, cv), (cu, cv + dv), (cu - du, cv), (cu, cv - dv)], deep, 1.3)
            if (r + c) % 3 == 0:
                t.rect(cu - 0.008, cv - 0.030, cu + 0.008, cv + 0.030, mix(lc, (240, 246, 214), 0.45))
            else:
                t.line([(cu, cv - dv + 0.012), (cu, cv + dv - 0.012)], mix(lc, deep, 0.55), 1.2)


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
