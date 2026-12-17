# DOORS-PASS-6-town-hall
# ROOF-PASS-5-town-hall
"""Hand-painted 1024 px atlas for town-hall (system Python + PIL).

29 tiles: Body, Cornice, Portico_Roof 256 px; Foundation, Win_Front_L1/L2/R1/R2
192 px; Belt_Course, Door_Leaf_L/R, Notice_Board, Portico_Floor, Roof_Flat,
Sandbags_L/R, Win_Side_L1/L2/R1/R2 160 px; Col_L1/L2/R1/R2, Flagpole_Stump,
Steps_Lower, Steps_Upper 128 px; Door_Threshold, Rear_Stoop 96 px. Every tile
gets 3 hard value bands, hatching on the dark step and edge wear. Palette from
the spec: red brick #984436 / #6A2E25 / #B8664F; stone #D6C3A3; concrete
#8C7A64 + #6A5A4A damp band; cornice #B8664F + #6A2E25; flat roof #56606A;
flagpole #8B939C; notice board #6A5040 + #D6C3A3 blank paper (no lettering);
portico stone #B4B2A6; door #43332A + #907060 panels; glass #3B4A5A + #D6C3A3
frame; sandbags #B59E78 + #7C6A4E. No signs or readable text anywhere.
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
                   "town-hall-paint.png")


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
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.h, x + ru * self.w, y + rv * self.h], fill=c)

    def ring(self, cu, cv, ru, rv, c, w=1.4, n=24):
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


def cracks(t, rng, deep, n=2, u0=0.1, u1=0.9, v0=0.2, v1=0.9):
    for _ in range(n):
        u = rng.uniform(u0, u1)
        v = rng.uniform(v0, v1 - 0.15)
        pts = [(u, v)]
        for _k in range(4):
            pts.append((u + rng.uniform(-0.05, 0.05), pts[-1][1] + rng.uniform(0.03, 0.08)))
        t.line(pts, deep, 1.2)


BRICK = H("#984436")
BRICK_D = H("#6A2E25")
BRICK_L = H("#B8664F")
CREAM = H("#D6C3A3")
STONE = H("#B4B2A6")
CONC = H("#8C7A64")
CONC_D = H("#6A5A4A")
ROOF = H("#56606A")
STEEL = H("#8B939C")
WOOD = H("#6A5040")
DOOR = H("#43332A")
DOOR_L = H("#907060")
GLASS = H("#3B4A5A")
SAND = H("#B59E78")
SAND_D = H("#7C6A4E")
PIPE = H("#56606A")


def paint_foundation(t, col, rng):
    light = mix(col, (222, 210, 192), 0.40)
    dark = mix(col, CONC_D, 0.62)
    deep = mix(CONC_D, (38, 32, 26), 0.48)
    bands_v(t, col, rng, light, dark)
    # 5 cinder-block courses with staggered joints (geometry adds fine grooves)
    rows = 5
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        off = 0.5 if r % 2 else 0.0
        for k in range(-1, 3):
            u0 = k * 0.5 + off
            a, b = max(0.0, u0), min(1.0, u0 + 0.5)
            if b - a < 0.04:
                continue
            bc = mix(col, light if (r + k) % 2 == 0 else dark, rng.uniform(0.14, 0.28))
            t.rect(a + 0.008, v0 + 0.012, b - 0.008, v1 - 0.012, bc)
            t.rect(a + 0.008, v0 + 0.012, b - 0.008, v0 + 0.012 + (v1 - v0) * 0.22,
                   mix(bc, light, 0.40))
        t.line([(0.0, v0), (1.0, v0)], deep, 1.5)
        for k in range(3):
            uj = (0.25 + k * 0.5 + (0.25 if r % 2 else 0.0)) % 1.0
            t.line([(uj, v0), (uj, v1)], deep, 1.3)
    # damp band along the bottom (#6A5A4A) with a wavy tide line
    tide = []
    for i in range(13):
        u = i / 12.0
        tide.append((u, 0.70 + 0.045 * math.sin(u * 9.0) + rng.uniform(-0.012, 0.012)))
    t.poly(tide + [(1.0, 1.0), (0.0, 1.0)], mix(CONC_D, col, 0.22))
    t.poly([(u, v + 0.05) for (u, v) in tide] + [(1.0, 1.0), (0.0, 1.0)], CONC_D)
    t.line(tide, deep, 1.5)
    t.hatch(0.03, 0.06, 0.96, 0.30, mix(light, (255, 250, 236), 0.20), 8, 0.10, -0.55, 1.15)
    t.hatch(0.03, 0.76, 0.96, 0.98, deep, 10, 0.10, -0.7, 1.25)
    t.blobs(mix(CONC_D, deep, 0.35), 6, 0.04, 0.74, 0.95, 0.97, 0.026)
    cracks(t, rng, deep, 2, 0.08, 0.92, 0.1, 0.9)
    t.wear(light, 4, 1.4)


def paint_body(t, col, rng):
    light = mix(col, (218, 134, 104), 0.40)
    dark = mix(col, BRICK_D, 0.62)
    deep = mix(BRICK_D, (34, 14, 10), 0.45)
    pale = mix(col, (228, 196, 164), 0.46)
    bands_v(t, col, rng, light, dark)
    # red-brick courses: 32 rows of stretcher bond (geometry adds 30 grooves)
    rows = 32
    bw = 0.125
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        off = 0.5 if r % 2 else 0.0
        rt = mix(col, light if r % 5 in (0, 1) else dark, rng.uniform(0.06, 0.20))
        t.rect(0.0, v0, 1.0, v1, rt)
        t.rect(0.0, v0, 1.0, v0 + (v1 - v0) * 0.32, mix(rt, light, 0.20))
        hi = rng.randint(0, 7)
        for k in range(-1, 9):
            u = (k + off) * bw
            if 0.0 < u < 1.0:
                t.line([(u, v0), (u, v1)], mix(deep, col, 0.25), 1.0)
            if 0 <= k + (0 if off == 0 else 1) < 8 and (k % 4) == hi % 4:
                ua = max(0.0, u + 0.012)
                ub = min(1.0, u + bw - 0.012)
                if ub - ua > 0.02:
                    t.rect(ua, v0 + (v1 - v0) * 0.26, ub, v1 - (v1 - v0) * 0.16,
                           mix(rt, light if rng.random() < 0.55 else dark, 0.30))
        t.line([(0.0, v0), (1.0, v0)], mix(deep, col, 0.18), 1.2 if r % 4 else 1.5)
        if r % 4 == 0:
            t.line([(0.0, v0 + 0.004), (1.0, v0 + 0.004)], mix(light, pale, 0.30), 0.8)
    # soot under the cornice (v < 0.10), shadow under the belt course (v ~0.55)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(dark, deep, 0.35))
    t.poly([(0, 0.05), (1, 0.05), (1, 0.11), (0, 0.15)], mix(col, deep, 0.38))
    t.rect(0.0, 0.551, 1.0, 0.585, mix(col, deep, 0.42))
    t.line([(0.0, 0.551), (1.0, 0.551)], deep, 1.8)
    t.poly([(0, 0.585), (1, 0.585), (1, 0.62), (0, 0.60)], mix(col, dark, 0.42))
    # grime streaks running down from the cornice and the belt
    for _ in range(9):
        u = rng.uniform(0.04, 0.94)
        t.line([(u, rng.uniform(0.05, 0.14)), (u + rng.uniform(-0.012, 0.012), rng.uniform(0.22, 0.46))],
               mix(col, deep, rng.uniform(0.18, 0.40)), rng.uniform(1.1, 2.1))
    for _ in range(5):
        u = rng.uniform(0.04, 0.94)
        t.line([(u, 0.59), (u + rng.uniform(-0.01, 0.01), rng.uniform(0.68, 0.86))],
               mix(col, deep, rng.uniform(0.15, 0.35)), rng.uniform(1.0, 1.8))
    # worn bricks, pale chips and damp splash back at the base
    t.blobs(mix(light, pale, 0.40), 10, 0.04, 0.06, 0.94, 0.92, 0.014)
    t.blobs(mix(dark, deep, 0.35), 8, 0.04, 0.10, 0.94, 0.90, 0.016)
    t.blobs(mix(col, deep, 0.42), 12, 0.03, 0.88, 0.96, 0.99, 0.030)
    t.rect(0.0, 0.955, 1.0, 1.0, mix(col, deep, 0.40))
    t.hatch(0.02, 0.03, 0.97, 0.16, deep, 12, 0.10, -0.6, 1.2)
    t.hatch(0.02, 0.56, 0.97, 0.66, deep, 8, 0.10, -0.65, 1.2)
    t.hatch(0.02, 0.88, 0.97, 0.99, deep, 14, 0.11, -0.7, 1.3)
    t.hatch(0.02, 0.20, 0.97, 0.42, mix(light, pale, 0.25), 10, 0.09, -0.55, 1.1)
    t.wear(mix(col, light, 0.45), 4, 1.4)


def paint_belt(t, col, rng):
    light = mix(col, (252, 244, 228), 0.40)
    dark = mix(col, (128, 112, 92), 0.52)
    deep = mix(dark, (58, 48, 36), 0.48)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 7)
    # stone blocks with vertical joints
    for k in (0.25, 0.5, 0.75):
        t.line([(k, 0.0), (k, 1.0)], deep, 1.5)
        t.line([(k + 0.008, 0.0), (k + 0.008, 1.0)], mix(light, (255, 250, 236), 0.25), 0.8)
    # molded top light lip and bottom shadow
    t.rect(0.0, 0.0, 1.0, 0.09, light)
    t.line([(0.0, 0.09), (1.0, 0.09)], deep, 1.5)
    t.line([(0.0, 0.15), (1.0, 0.15)], mix(col, dark, 0.40), 1.2)
    t.rect(0.0, 0.78, 1.0, 1.0, mix(col, dark, 0.42))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.line([(0.0, 0.78), (1.0, 0.78)], deep, 1.5)
    t.blobs(mix(dark, deep, 0.35), 5, 0.04, 0.18, 0.96, 0.74, 0.020)
    t.blobs(mix(col, light, 0.40), 5, 0.04, 0.16, 0.96, 0.70, 0.018)
    cracks(t, rng, deep, 2, 0.06, 0.94, 0.2, 0.8)
    t.hatch(0.03, 0.17, 0.96, 0.40, mix(light, (255, 250, 236), 0.20), 6, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.80, 0.96, 0.98, deep, 8, 0.10, -0.7, 1.25)
    t.wear(light, 3, 1.3)


def paint_cornice(t, col, rng):
    # ROOF-PASS-5: crisp 3-band molding, crisp dentils, gutter shadow line.
    light = mix(col, (240, 206, 178), 0.45)
    mid = mix(col, (172, 112, 92), 0.20)
    dark = mix(col, (70, 34, 26), 0.55)
    deep = mix(col, (36, 16, 12), 0.66)
    t.rect(0.0, 0.0, 1.0, 0.22, light)
    t.rect(0.0, 0.22, 1.0, 0.42, mid)
    t.rect(0.0, 0.42, 1.0, 1.0, mix(dark, col, 0.28))
    t.line([(0.0, 0.22), (1.0, 0.22)], deep, 2.0)
    t.line([(0.0, 0.42), (1.0, 0.42)], deep, 2.0)
    t.line([(0.0, 0.08), (1.0, 0.08)], mid, 1.2)
    nb = 18
    for k in range(nb):
        u0 = k / float(nb); u1 = (k + 0.60) / float(nb)
        t.rect(u0 + 0.006, 0.50, u1, 0.78, mix(col, light, 0.30) if k % 2 == 0 else mix(dark, col, 0.36))
        t.rect(u0 + 0.006, 0.50, u1, 0.545, light)
        t.rect(u0 + 0.006, 0.735, u1, 0.78, dark)
        t.line([(u0 + 0.006, 0.50), (u0 + 0.006, 0.78)], deep, 1.5)
        t.line([(u1, 0.50), (u1, 0.78)], deep, 1.5)
        t.rect(u0 + 0.020, 0.60, u0 + 0.036, 0.616, deep)
        t.rect(u0 + 0.020, 0.672, u0 + 0.036, 0.688, deep)
    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 1.8)
    t.line([(0.0, 0.78), (1.0, 0.78)], deep, 1.8)
    t.rect(0.0, 0.78, 1.0, 1.0, mix(dark, deep, 0.55))
    t.rect(0.0, 0.78, 1.0, 0.84, deep)
    t.rect(0.0, 0.90, 1.0, 0.94, mix(dark, col, 0.30))


def paint_roof_flat(t, col, rng):
    # ROOF-PASS-5: 3 clear value bands, crisp standing seam grid, fasteners.
    light = mix(col, (172, 186, 200), 0.48)
    mid = mix(col, (120, 132, 144), 0.22)
    dark = mix(col, (40, 48, 56), 0.48)
    deep = mix(col, (20, 26, 32), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.66, mid)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    for k in range(8):
        u = k / 8.0
        t.line([(u, 0.0), (u, 1.0)], deep, 2.0)
        t.line([(u + 0.006, 0.0), (u + 0.006, 1.0)], mix(light, (255, 255, 255), 0.22), 1.1)
        for v in (0.12, 0.42, 0.76):
            t.rect(u + 0.018, v - 0.012, u + 0.042, v + 0.012, deep)
            t.rect(u + 0.022, v - 0.008, u + 0.038, v + 0.004, light)
    for k in range(1, 4):
        v = k / 4.0
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(light, (255, 255, 255), 0.18), 1.0)
    t.rect(0.0, 0.0, 1.0, 0.035, deep)
    t.rect(0.0, 0.035, 1.0, 0.055, light)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)


def paint_flagpole(t, col, rng):
    light = mix(col, (214, 224, 234), 0.42)
    dark = mix(col, (26, 32, 40), 0.44)
    deep = mix(dark, (10, 14, 18), 0.45)
    rust = H("#A6512A")
    bands_v(t, col, rng, light, dark)
    # steel seams around the octagon-ish lump and a cap ring at the top
    for k in (0.33, 0.66):
        t.line([(k, 0.06), (k, 0.96)], mix(dark, deep, 0.35), 1.5)
        t.line([(k + 0.012, 0.06), (k + 0.012, 0.96)], mix(col, light, 0.35), 0.8)
    t.rect(0.0, 0.0, 1.0, 0.08, light)
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.5)
    t.rect(0.0, 0.09, 1.0, 0.14, mix(col, dark, 0.30))
    t.rect(0.0, 0.86, 1.0, 1.0, mix(col, dark, 0.42))
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.5)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    # rust streaks and dents
    for _ in range(4):
        u = rng.uniform(0.08, 0.92)
        t.line([(u, rng.uniform(0.15, 0.35)), (u + rng.uniform(-0.015, 0.015), rng.uniform(0.50, 0.82))],
               mix(rust, col, rng.uniform(0.15, 0.45)), rng.uniform(1.2, 2.0))
    t.blobs(mix(rust, col, 0.35), 4, 0.08, 0.72, 0.92, 0.95, 0.045)
    t.blobs(mix(col, light, 0.45), 4, 0.10, 0.18, 0.86, 0.42, 0.045)
    t.ell(0.5, 0.40, 0.05, 0.03, mix(dark, deep, 0.30))
    t.hatch(0.04, 0.10, 0.96, 0.28, mix(light, (240, 246, 250), 0.22), 6, 0.10, -0.55, 1.1)
    t.hatch(0.04, 0.74, 0.96, 0.98, deep, 9, 0.10, -0.7, 1.25)
    t.wear(mix(col, light, 0.5), 3, 1.4)


def paint_notice_board(t, col, rng):
    light = mix(col, (216, 186, 150), 0.40)
    dark = mix(col, (32, 22, 16), 0.50)
    deep = mix(dark, (12, 8, 6), 0.42)
    paper = CREAM
    paper_l = mix(CREAM, (252, 244, 226), 0.42)
    paper_d = mix(CREAM, (150, 126, 98), 0.46)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 12)
    # recessed board field behind the frame
    t.rect(0.07, 0.13, 0.93, 0.87, mix(col, dark, 0.42))
    t.rect(0.07, 0.13, 0.93, 0.80, mix(col, dark, 0.26))
    # three blank paper sheets (no writing, no lettering)
    sheets = [(0.115, 0.22, 0.325, 0.78), (0.375, 0.26, 0.615, 0.82), (0.665, 0.20, 0.885, 0.74)]
    for si, (u0, v0, u1, v1) in enumerate(sheets):
        t.rect(u0 + 0.008, v0 + 0.012, u1 + 0.008, v1 + 0.012, deep)
        t.rect(u0, v0, u1, v1, paper)
        h = v1 - v0
        t.rect(u0, v0, u1, v0 + h * 0.26, paper_l)
        t.rect(u0, v0 + h * 0.74, u1, v1, paper_d)
        # fold crease (blank paper, a single crease line)
        t.line([(u0, v0 + h * 0.52), (u1, v0 + h * 0.52)], mix(paper, paper_d, 0.45), 0.9)
        t.line([(u0, v0 + h * 0.52 + 0.008), (u1, v0 + h * 0.52 + 0.008)], mix(paper, paper_l, 0.55), 0.8)
        # push pin at the top centre
        cu = (u0 + u1) * 0.5
        t.ell(cu, v0 + 0.035, 0.014, 0.024, deep)
        t.ell(cu - 0.004, v0 + 0.029, 0.006, 0.010, mix(PIPE, (224, 232, 240), 0.45))
        # weather stain and torn corner
        t.blobs(mix(paper_d, paper, 0.35), 3, u0 + 0.02, v0 + 0.12, u1 - 0.02, v1 - 0.06, 0.035)
        if si == 1:
            t.poly([(u1, v1), (u1 - 0.045, v1), (u1, v1 - 0.07)], mix(col, dark, 0.35))
            t.line([(u1 - 0.045, v1), (u1, v1 - 0.07)], deep, 1.3)
        else:
            t.poly([(u0, v1), (u0 + 0.035, v1), (u0, v1 - 0.05)], mix(col, dark, 0.30))
            t.line([(u0 + 0.035, v1), (u0, v1 - 0.05)], deep, 1.2)
    # wooden frame planks around the field
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.26))
    t.rect(0.0, 0.10, 1.0, 0.125, mix(col, dark, 0.35))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.4)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(col, dark, 0.36))
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.4)
    t.rect(0.0, 0.10, 0.06, 0.90, mix(col, light, 0.12))
    t.rect(0.94, 0.10, 1.0, 0.90, mix(col, dark, 0.32))
    t.line([(0.065, 0.10), (0.065, 0.90)], deep, 1.4)
    t.line([(0.935, 0.10), (0.935, 0.90)], deep, 1.4)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.5)
    # frame nails and wet rot at the bottom edge
    for (nu, nv) in ((0.03, 0.05), (0.5, 0.05), (0.97, 0.05), (0.03, 0.95), (0.5, 0.95), (0.97, 0.95)):
        t.ell(nu, nv, 0.012, 0.018, deep)
        t.ell(nu - 0.004, nv - 0.005, 0.005, 0.008, mix(light, (255, 250, 235), 0.30))
    t.blobs(mix(dark, deep, 0.30), 5, 0.03, 0.90, 0.97, 0.99, 0.022)
    t.blobs(mix(col, dark, 0.30), 6, 0.02, 0.02, 0.98, 0.10, 0.020)
    t.hatch(0.01, 0.03, 0.99, 0.09, deep, 8, 0.08, -0.5, 1.1)
    t.hatch(0.01, 0.90, 0.99, 0.99, deep, 9, 0.09, -0.65, 1.2)
    t.hatch(0.78, 0.16, 0.92, 0.22, mix(col, dark, 0.5), 4, 0.07, -0.6, 1.0)
    t.wear(mix(col, light, 0.5), 3, 1.4)


def paint_portico_floor(t, col, rng):
    light = mix(col, (236, 234, 224), 0.40)
    dark = mix(col, (116, 112, 102), 0.52)
    deep = mix(dark, (50, 46, 40), 0.46)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 6)
    # paving slabs: 4 x 2 grid with joints and a worn centre path
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.5)
        t.line([(u + 0.007, 0.0), (u + 0.007, 1.0)], mix(light, (255, 252, 244), 0.25), 0.8)
    t.line([(0.0, 0.5), (1.0, 0.5)], deep, 1.5)
    t.line([(0.0, 0.507), (1.0, 0.507)], mix(light, (255, 252, 244), 0.22), 0.8)
    for k in range(4):
        for r in range(2):
            if (k + r) % 2 == 0:
                t.rect(k / 4.0 + 0.008, r / 2.0 + 0.010, (k + 1) / 4.0 - 0.008, (r + 1) / 2.0 - 0.010,
                       mix(col, light, 0.16))
    # worn path toward the door (center strip) and dirt at the edges
    t.ell(0.50, 0.50, 0.26, 0.34, mix(col, light, 0.36))
    t.ell(0.50, 0.50, 0.17, 0.22, mix(col, light, 0.54))
    t.blobs(mix(col, light, 0.50), 6, 0.34, 0.28, 0.66, 0.72, 0.030)
    t.blobs(mix(dark, deep, 0.35), 7, 0.03, 0.82, 0.97, 0.99, 0.030)
    t.blobs(mix(col, dark, 0.40), 6, 0.03, 0.02, 0.97, 0.12, 0.026)
    # chipped corners and hairline cracks
    for _ in range(4):
        u0 = rng.uniform(0.06, 0.86)
        v0 = rng.uniform(0.08, 0.86)
        t.poly([(u0, v0), (u0 + 0.035, v0 + 0.01), (u0 + 0.012, v0 + 0.04)], mix(light, (255, 252, 240), 0.30))
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.1, 0.9)
    t.hatch(0.03, 0.03, 0.96, 0.22, mix(light, (255, 252, 240), 0.20), 7, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.96, 0.98, deep, 10, 0.10, -0.7, 1.25)
    t.hatch(0.38, 0.28, 0.62, 0.72, mix(light, (255, 252, 240), 0.25), 6, 0.07, -0.6, 1.0)
    t.wear(light, 4, 1.4)


def paint_portico_roof(t, col, rng):
    # ROOF-PASS-5: 3 clean value bands on the gable field, crisp pediment
    # lines and dentils, small fastener marks. No hatch, blobs or wear.
    light = mix(col, (252, 244, 228), 0.42)
    mid = mix(col, (206, 184, 158), 0.22)
    dark = mix(col, (120, 104, 84), 0.52)
    deep = mix(dark, (48, 38, 28), 0.64)
    red = BRICK
    red_l = mix(BRICK, (222, 140, 110), 0.40)
    red_d = mix(BRICK, BRICK_D, 0.60)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.62, mid)
    t.rect(0.0, 0.62, 1.0, 0.86, dark)
    t.line([(0.0, 0.30), (1.0, 0.30)], deep, 1.4)
    t.line([(0.0, 0.62), (1.0, 0.62)], deep, 1.4)
    for sgn in (-1, 1):
        x0 = 0.5 + sgn * 0.035
        x1 = 0.5 + sgn * 0.50
        t.line([(0.5 + sgn * 0.14, 0.08), (0.5 + sgn * 0.46, 0.82)], deep, 1.8)
        t.line([(0.5 + sgn * 0.15, 0.09), (0.5 + sgn * 0.45, 0.81)], mix(light, (255, 252, 244), 0.30), 1.0)
        t.line([(x0, 0.0), (x1, 0.86)], deep, 1.9)
    t.poly([(0.20, 0.80), (0.50, 0.20), (0.80, 0.80)], mid)
    t.poly([(0.24, 0.78), (0.50, 0.28), (0.76, 0.78)], light)
    t.line([(0.20, 0.80), (0.50, 0.20), (0.80, 0.80)], deep, 1.8)
    t.line([(0.24, 0.78), (0.50, 0.28), (0.76, 0.78)], mix(col, dark, 0.40), 1.3)
    t.rect(0.0, 0.86, 1.0, 0.895, light)
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.7)
    t.line([(0.0, 0.895), (1.0, 0.895)], deep, 1.5)
    t.rect(0.0, 0.895, 1.0, 0.975, red)
    t.rect(0.0, 0.895, 1.0, 0.912, red_l)
    t.rect(0.0, 0.962, 1.0, 0.975, red_d)
    nb = 16
    for k in range(nb):
        u0 = k / float(nb)
        t.rect(u0 + 0.010, 0.925, u0 + 1.0 / nb - 0.014, 0.958, mix(red_l, col, 0.30))
        t.line([(u0 + 0.010, 0.925), (u0 + 0.010, 0.958)], deep, 1.1)
        t.rect(u0 + 0.038, 0.934, u0 + 0.048, 0.946, deep)
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    for k in range(1, 7):
        u = k / 7.0
        t.rect(u - 0.008, 0.915, u + 0.008, 0.925, deep)


def paint_step(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp top tread and block joints.
    light = mix(col, (240, 238, 228), 0.46)
    mid = mix(col, (176, 172, 160), 0.22)
    dark = mix(col, (108, 104, 94), 0.52)
    deep = mix(dark, (44, 40, 36), 0.62)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.18, light)
    t.line([(0.0, 0.18), (1.0, 0.18)], deep, 1.8)
    t.line([(0.0, 0.24), (1.0, 0.24)], dark, 1.2)
    t.rect(0.0, 0.80, 1.0, 1.0, dark)
    t.line([(0.0, 0.80), (1.0, 0.80)], deep, 1.6)
    for k in (0.2, 0.4, 0.6, 0.8):
        t.line([(k, 0.18), (k, 0.98)], deep, 1.5)
        t.line([(k + 0.008, 0.18), (k + 0.008, 0.80)], mix(light, (255, 252, 244), 0.24), 1.0)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)


def paint_rear_stoop(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp top tread and slab joint.
    light = mix(col, (224, 212, 196), 0.44)
    mid = mix(col, (156, 136, 112), 0.24)
    dark = mix(col, CONC_D, 0.56)
    deep = mix(CONC_D, (36, 30, 26), 0.62)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.12, light)
    t.line([(0.0, 0.12), (1.0, 0.12)], deep, 1.7)
    t.line([(0.5, 0.12), (0.5, 1.0)], deep, 1.5)
    t.line([(0.508, 0.12), (0.508, 1.0)], mix(light, (255, 250, 236), 0.22), 1.0)
    t.rect(0.0, 0.84, 1.0, 1.0, dark)
    t.line([(0.0, 0.84), (1.0, 0.84)], deep, 1.6)


def paint_column(t, col, rng):
    light = mix(col, (252, 244, 224), 0.42)
    dark = mix(col, (128, 112, 92), 0.50)
    deep = mix(dark, (58, 48, 36), 0.48)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 8)
    # three recessed flutes down the shaft
    for cu in (0.25, 0.5, 0.75):
        t.rect(cu - 0.06, 0.13, cu + 0.06, 0.85, mix(col, dark, 0.24))
        t.rect(cu - 0.06, 0.13, cu - 0.035, 0.85, deep)
        t.rect(cu + 0.030, 0.13, cu + 0.06, 0.85, mix(col, light, 0.34))
        t.line([(cu - 0.06, 0.13), (cu - 0.06, 0.85)], deep, 1.3)
        t.line([(cu + 0.06, 0.13), (cu + 0.06, 0.85)], deep, 1.3)
        t.ell(cu + 0.0, 0.13, 0.06, 0.035, mix(col, dark, 0.30))
        t.ell(cu - 0.015, 0.128, 0.03, 0.018, deep)
    # capital band top, base band bottom
    t.rect(0.0, 0.0, 1.0, 0.11, light)
    t.rect(0.0, 0.0, 1.0, 0.035, mix(light, (255, 252, 244), 0.30))
    t.line([(0.0, 0.11), (1.0, 0.11)], deep, 1.6)
    t.line([(0.0, 0.15), (1.0, 0.15)], mix(col, dark, 0.40), 1.3)
    t.rect(0.0, 0.85, 1.0, 1.0, mix(col, dark, 0.40))
    t.rect(0.0, 0.88, 1.0, 0.94, mix(light, col, 0.40))
    t.line([(0.0, 0.85), (1.0, 0.85)], deep, 1.6)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    # grime streaks, chips, splash back
    for _ in range(4):
        u = rng.uniform(0.08, 0.92)
        t.line([(u, rng.uniform(0.12, 0.30)), (u + rng.uniform(-0.012, 0.012), rng.uniform(0.50, 0.84))],
               mix(col, dark, rng.uniform(0.30, 0.52)), rng.uniform(1.0, 1.8))
    t.blobs(mix(col, dark, 0.42), 5, 0.06, 0.80, 0.94, 0.97, 0.026)
    t.blobs(mix(col, light, 0.42), 5, 0.08, 0.18, 0.92, 0.80, 0.024)
    t.hatch(0.03, 0.04, 0.97, 0.20, mix(light, (255, 252, 240), 0.22), 6, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.82, 0.97, 0.99, deep, 8, 0.09, -0.7, 1.25)
    t.wear(light, 3, 1.3)


def paint_door(t, col, rng, flip=False):
    # DOORS-PASS-6: 3 clean value bands, crisp raised panels, hinges, handle.
    light = mix(col, DOOR_L, 0.46)
    mid = mix(col, (54, 40, 30), 0.20)
    dark = mix(col, (18, 12, 8), 0.42)
    deep = mix(dark, (8, 6, 4), 0.44)
    pl = DOOR_L
    pl_l = mix(DOOR_L, (224, 188, 144), 0.42)
    pl_d = mix(DOOR_L, (58, 40, 28), 0.52)
    t.rect(0.0, 0.0, 1.0, 0.16, light)
    t.rect(0.0, 0.16, 1.0, 0.50, mid)
    t.rect(0.0, 0.50, 1.0, 1.0, dark)
    for (v0, v1) in ((0.10, 0.47), (0.55, 0.90)):
        h = v1 - v0
        t.rect(0.16, v0, 0.84, v1, pl)
        t.rect(0.16, v0, 0.84, v0 + h * 0.30, pl_l)
        t.rect(0.16, v0 + h * 0.30, 0.84, v1 - h * 0.22, pl)
        t.rect(0.16, v1 - h * 0.22, 0.84, v1, pl_d)
        t.rect(0.22, v0 + 0.022, 0.78, v1 - 0.022, mix(pl, pl_d, 0.18))
        t.rect(0.22, v0 + 0.022, 0.78, v0 + h * 0.26, mix(pl, pl_l, 0.45))
        t.rect(0.22, v1 - h * 0.20, 0.78, v1 - 0.022, pl_d)
        for (a, b) in (((0.16, v0), (0.84, v0)), ((0.84, v0), (0.84, v1)),
                       ((0.84, v1), (0.16, v1)), ((0.16, v1), (0.16, v0))):
            t.line([a, b], deep, 1.8)
        t.line([(0.22, v0 + 0.022), (0.78, v0 + 0.022)], pl_l, 1.2)
        t.line([(0.22, v0 + 0.022), (0.22, v1 - 0.022)], pl_l, 1.2)
        t.line([(0.78, v0 + 0.022), (0.78, v1 - 0.022)], deep, 1.3)
        t.line([(0.22, v1 - 0.022), (0.78, v1 - 0.022)], deep, 1.3)
    t.rect(0.0, 0.0, 0.05, 1.0, mix(col, dark, 0.30))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    t.rect(0.0, 0.0, 1.0, 0.035, mix(col, light, 0.22))
    t.rect(0.0, 0.945, 1.0, 1.0, deep)
    t.rect(0.0, 0.905, 1.0, 0.945, mix(col, dark, 0.40))
    h_sgn = -1 if flip else 1
    for vv in (0.18, 0.74):
        if h_sgn > 0:
            u0, u1 = 0.0, 0.15
        else:
            u0, u1 = 0.85, 1.0
        t.rect(u0, vv, u1, vv + 0.05, PIPE)
        t.rect(u0, vv, u1, vv + 0.014, mix(PIPE, (216, 224, 232), 0.42))
        t.line([(u0, vv), (u1, vv)], deep, 1.3)
        t.line([(u0, vv + 0.05), (u1, vv + 0.05)], deep, 1.3)
    hu0, hu1 = (0.865, 0.925) if h_sgn > 0 else (0.075, 0.135)
    t.rect(hu0, 0.44, hu1, 0.56, PIPE)
    t.rect(hu0, 0.44, hu1, 0.468, mix(PIPE, (216, 224, 232), 0.42))
    t.rect(hu0, 0.532, hu1, 0.56, mix(PIPE, deep, 0.38))
    t.line([(hu0, 0.44), (hu1, 0.44)], deep, 1.4)
    t.line([(hu0, 0.56), (hu1, 0.56)], deep, 1.4)
    t.line([(hu0, 0.44), (hu0, 0.56)], deep, 1.3)
    t.line([(hu1, 0.44), (hu1, 0.56)], deep, 1.3)


def paint_door_l(t, col, rng):
    paint_door(t, col, rng, flip=False)


def paint_door_r(t, col, rng):
    paint_door(t, col, rng, flip=True)


def paint_threshold(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp stone joints and edge line.
    light = mix(col, (240, 238, 228), 0.46)
    mid = mix(col, (176, 172, 160), 0.22)
    dark = mix(col, (108, 104, 94), 0.52)
    deep = mix(dark, (44, 40, 36), 0.62)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.rect(0.0, 0.06, 1.0, 0.10, deep)
    for k in (0.25, 0.50, 0.75):
        t.line([(k, 0.10), (k, 0.96)], deep, 1.6)
        t.line([(k + 0.008, 0.10), (k + 0.008, 0.96)], mix(light, (255, 255, 250), 0.22), 1.0)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.rect(0.0, 0.72, 1.0, 0.78, deep)


def win_segments(rings, ymax, span):
    runs = []
    i = 0
    while i < len(rings):
        if rings[i][1] > 0.0:
            j = i
            while j + 1 < len(rings) and rings[j + 1][1] > 0.0:
                j += 1
            runs.append((rings[i][0], rings[j][0]))
            i = j + 1
        else:
            i += 1
    panes = [((ymax - y1) / span, (ymax - y0) / span) for (y0, y1) in runs]
    muntins = [((ymax - runs[k + 1][0]) / span, (ymax - runs[k][1]) / span) for k in range(len(runs) - 1)]
    top_rail = (0.0, (ymax - runs[-1][1]) / span)
    bot_rail = ((ymax - runs[0][0]) / span, 1.0)
    return panes, muntins, top_rail, bot_rail


def paint_window(t, col, rng, rings, um, ymax, span):
    # DOORS-PASS-6: 3 clean value bands in glass and frame, crisp muntins.
    gl = mix(col, (150, 176, 198), 0.52)
    gm = mix(col, (72, 94, 114), 0.30)
    gd = mix(col, (28, 38, 50), 0.42)
    deep = mix(gd, (10, 14, 18), 0.58)
    frame = mix(col, (214, 196, 164), 0.56)
    f_light = mix(frame, (250, 242, 224), 0.46)
    f_dark = mix(frame, (128, 106, 80), 0.44)
    f_mid = mix(frame, (182, 160, 128), 0.18)
    f_deep = mix(f_dark, (48, 36, 24), 0.56)
    m = max(0.035, um)
    t.rect(m, 0.07, 1.0 - m, 0.93, gm)
    t.rect(m, 0.70, 1.0 - m, 0.93, gl)
    t.rect(m, 0.07, 1.0 - m, 0.34, gd)
    t.rect(m, 0.34, 1.0 - m, 0.70, gm)
    # crisp glass reflection bands and muntin cross
    t.rect(m + 0.04, 0.74, m + 0.14, 0.88, mix(gl, (240, 248, 255), 0.35))
    t.rect(0.48, 0.07, 0.52, 0.93, frame)
    t.rect(0.48, 0.07, 0.495, 0.93, f_light)
    t.line([(0.48, 0.07), (0.48, 0.93)], f_deep, 1.2)
    t.line([(0.52, 0.07), (0.52, 0.93)], f_deep, 1.2)
    t.rect(m, 0.48, 1.0 - m, 0.52, frame)
    t.rect(m, 0.48, 1.0 - m, 0.495, f_light)
    t.line([(m, 0.48), (1.0 - m, 0.48)], f_deep, 1.2)
    t.line([(m, 0.52), (1.0 - m, 0.52)], f_deep, 1.2)
    # frame border in 3 clean bands
    t.rect(0.0, 0.0, m, 1.0, f_light)
    t.rect(1.0 - m, 0.0, 1.0, 1.0, f_mid)
    t.rect(0.0, 0.0, 1.0, 0.07, f_light)
    t.rect(0.0, 0.07, 1.0, 0.085, f_dark)
    t.rect(0.0, 0.93, 1.0, 1.0, f_dark)
    t.rect(0.0, 0.93, 1.0, 0.945, f_light)
    t.line([(m, 0.0), (m, 1.0)], f_deep, 1.5)
    t.line([(1.0 - m, 0.0), (1.0 - m, 1.0)], f_deep, 1.5)
    t.line([(0.0, 0.07), (1.0, 0.07)], f_deep, 1.5)
    t.line([(0.0, 0.93), (1.0, 0.93)], f_deep, 1.5)
    for (uu, vv) in ((m * 0.45, 0.25), (1.0 - m * 0.45, 0.25), (m * 0.45, 0.75), (1.0 - m * 0.45, 0.75)):
        t.rect(uu - 0.010, vv - 0.008, uu + 0.010, vv + 0.008, f_deep)


def paint_win_front(t, col, rng):
    paint_window(t, col, rng, L.R_WINF, 0.045 / 1.4, 5.80, 2.40)


def paint_win_side(t, col, rng):
    paint_window(t, col, rng, L.R_WINS, 0.042 / 1.2, 5.60, 2.00)


def paint_sandbags(t, col, rng):
    light = mix(col, (238, 222, 188), 0.42)
    dark = mix(col, SAND_D, 0.58)
    deep = mix(SAND_D, (42, 34, 24), 0.48)
    bands_v(t, col, rng, light, dark)
    # burlap weave strokes
    for _ in range(36):
        u = rng.uniform(0.03, 0.92)
        v = rng.uniform(0.05, 0.95)
        ln = rng.uniform(0.04, 0.09)
        t.line([(u, v), (u + ln, v + rng.uniform(-0.02, 0.02))],
               mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.20, 0.45)), 1.0)
    # two rows of bags: horizontal seam at v 0.5, vertical seams staggered
    t.line([(0.0, 0.50), (0.25, 0.525), (0.5, 0.50), (0.75, 0.525), (1.0, 0.50)], deep, 1.8)
    t.line([(0.0, 0.47), (0.25, 0.495), (0.5, 0.47), (0.75, 0.495), (1.0, 0.47)], mix(col, light, 0.40), 1.0)
    for u in (1.0 / 3.0, 2.0 / 3.0):
        t.line([(u, 0.0), (u + 0.02, 0.22), (u - 0.01, 0.48)], deep, 1.6)
        t.line([(u - 0.008, 0.52), (u + 0.015, 0.75), (u, 1.0)], deep, 1.6)
    for cu in (0.16, 0.5, 0.83):
        t.ell(cu, 0.22, 0.10, 0.09, mix(col, light, 0.34))
        t.ell(cu - 0.02, 0.19, 0.05, 0.04, mix(col, (250, 236, 206), 0.40))
        t.ell(cu, 0.74, 0.10, 0.09, mix(col, light, 0.24))
        t.ell(cu - 0.02, 0.71, 0.05, 0.04, mix(col, (250, 236, 206), 0.34))
        t.ell(cu + 0.01, 0.30, 0.10, 0.05, mix(dark, deep, 0.30))
        t.ell(cu + 0.01, 0.82, 0.10, 0.05, mix(dark, deep, 0.34))
    # tied ends and stains
    t.rect(0.0, 0.0, 0.035, 1.0, mix(dark, deep, 0.30))
    t.rect(0.965, 0.0, 1.0, 1.0, mix(dark, deep, 0.34))
    t.blobs(mix(dark, deep, 0.38), 8, 0.05, 0.62, 0.95, 0.97, 0.030)
    t.blobs(mix(col, light, 0.46), 6, 0.05, 0.06, 0.95, 0.42, 0.030)
    t.hatch(0.03, 0.04, 0.96, 0.24, mix(light, (255, 246, 224), 0.22), 8, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.70, 0.96, 0.98, deep, 10, 0.10, -0.7, 1.25)
    t.hatch(0.03, 0.52, 0.96, 0.66, deep, 5, 0.08, -0.65, 1.1)
    t.wear(mix(col, light, 0.5), 4, 1.4)


D = {
    "Foundation": paint_foundation, "Body": paint_body, "Belt_Course": paint_belt,
    "Cornice": paint_cornice, "Roof_Flat": paint_roof_flat, "Flagpole_Stump": paint_flagpole,
    "Notice_Board": paint_notice_board, "Portico_Floor": paint_portico_floor,
    "Portico_Roof": paint_portico_roof, "Steps_Lower": paint_step, "Steps_Upper": paint_step,
    "Rear_Stoop": paint_rear_stoop, "Col_L1": paint_column, "Col_L2": paint_column,
    "Col_R1": paint_column, "Col_R2": paint_column, "Door_Leaf_L": paint_door_l,
    "Door_Leaf_R": paint_door_r, "Door_Threshold": paint_threshold,
    "Win_Front_L1": paint_win_front, "Win_Front_L2": paint_win_front,
    "Win_Front_R1": paint_win_front, "Win_Front_R2": paint_win_front,
    "Win_Side_L1": paint_win_side, "Win_Side_L2": paint_win_side,
    "Win_Side_R1": paint_win_side, "Win_Side_R2": paint_win_side,
    "Sandbags_L": paint_sandbags, "Sandbags_R": paint_sandbags,
}



def lift_luma(img, floor=40):
    """Hard gate: every atlas pixel has Rec.601 luma >= floor."""
    px = img.load()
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
    fn = D.get(name)
    if fn is None:
        raise RuntimeError("no painter for " + name)
    fn(t, col, rng)


def main():
    global IMG
    rng = random.Random(0x70A11A5E)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 29, len(rects)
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
