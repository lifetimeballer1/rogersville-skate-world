"""Hand-painted 1024 px atlas for lakeside-cabin (system Python + PIL).

22 tiles: Foundation, Cabin_Body, Main_Roof, Porch_Roof, Firewood 256 px;
Door_Slab, Win_Front_L, Win_Front_R, Win_Side_R, FishingNet, Moss 192 px;
Porch_Deck, Porch_Step, Paddle, RainBarrel, Reeds 160 px; Chimney,
Porch_Post_L, Porch_Post_R, Porch_Beam 128 px; Door_Threshold, Door_Knob
96 px. Every tile gets 3 hard value bands, hatching on the dark step and
edge wear. Palette from the spec: cinder block #8C7A64 with #5A7830 moss;
weathered siding #6A5040 / #43332A / #907060; tin roofs #8B939C with
#A6512A rust streaks (grey roofs, no near-black roof); stovepipe #56606A;
porch deck and step #907060; porch posts/beam #6A5040; screen door #6A5040
with a painted #B59E78 screen (not transparent); threshold #907060; knob
#56606A; windows #3B4A5A glass + #D6C3A3 frame; paddle #907060 with #B59E78
blade; firewood #6A5040 with #43332A log ends; rain barrel #56606A with
#A6512A hoops; fishing net #B59E78 / #7C6A4E; reeds #6E7048 / #8C8F63;
moss #5A7830 / #384820. No lettering or signs anywhere.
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
                   "lakeside-cabin-paint.png")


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


def nail(t, cu, cv, deep, light):
    t.ell(cu, cv, 0.022, 0.036, deep)
    t.ell(cu - 0.006, cv - 0.008, 0.010, 0.015, light)


CONC = H("#8C7A64")
MOSS = H("#5A7830")
MOSS_D = H("#384820")
WOOD = H("#6A5040")
WOOD_D = H("#43332A")
WOOD_L = H("#907060")
CREAM = H("#D6C3A3")
GLASS = H("#3B4A5A")
METAL = H("#8B939C")
RUST = H("#A6512A")
PIPE = H("#56606A")
SAND = H("#B59E78")
SAND_D = H("#7C6A4E")
REED = H("#6E7048")
REED_L = H("#8C8F63")


def paint_foundation(t, col, rng):
    light = mix(col, (226, 216, 198), 0.42)
    dark = mix(col, (84, 72, 62), 0.52)
    deep = mix(dark, (36, 30, 26), 0.45)
    moss_l = mix(MOSS, (150, 166, 92), 0.40)
    moss_d = mix(MOSS_D, (26, 36, 18), 0.40)
    bands_v(t, col, rng, light, dark)
    # 6 cinder-block courses with staggered joints (geometry adds fine grooves)
    rows = 6
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        off = 0.5 if r % 2 else 0.0
        for k in range(-1, 3):
            u0 = k * 0.5 + off
            a, b = max(0.0, u0), min(1.0, u0 + 0.5)
            if b - a < 0.04:
                continue
            bc = mix(col, light if (r + k) % 2 == 0 else dark, rng.uniform(0.14, 0.30))
            t.rect(a + 0.008, v0 + 0.012, b - 0.008, v1 - 0.012, bc)
            t.rect(a + 0.008, v0 + 0.012, b - 0.008, v0 + 0.012 + (v1 - v0) * 0.22,
                   mix(bc, light, 0.40))
        t.line([(0.0, v0), (1.0, v0)], deep, 1.5)
        for k in range(3):
            uj = (0.25 + k * 0.5 + (0.25 if r % 2 else 0.0)) % 1.0
            t.line([(uj, v0), (uj, v1)], deep, 1.3)
    # moss creeping up from the ground (v 0.70..1.0) and in joints
    t.blobs(mix(moss_d, deep, 0.35), 12, 0.03, 0.80, 0.97, 0.99, 0.040)
    t.blobs(MOSS, 16, 0.04, 0.72, 0.96, 0.94, 0.032)
    t.blobs(moss_l, 10, 0.06, 0.74, 0.94, 0.88, 0.022)
    for _ in range(7):
        u = rng.uniform(0.08, 0.90)
        v0 = rng.uniform(0.55, 0.78)
        t.line([(u, v0), (u + rng.uniform(-0.02, 0.02), v0 + rng.uniform(0.06, 0.16))],
               mix(MOSS, dark, 0.45), 1.4)
    # wet base, loose chips, cracks
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.955, 1.0, 1.0, mix(deep, dark, 0.30))
    for _ in range(6):
        u = rng.uniform(0.03, 0.97)
        t.ell(u, rng.uniform(0.10, 0.50), rng.uniform(0.015, 0.03), rng.uniform(0.010, 0.020),
              mix(dark, deep, 0.35))
    for _ in range(4):
        u = rng.uniform(0.10, 0.84)
        v = rng.uniform(0.12, 0.62)
        pts = [(u, v)]
        for _k in range(3):
            u += rng.uniform(0.02, 0.06) * rng.choice([-1, 1])
            v += rng.uniform(0.03, 0.06)
            pts.append((u, v))
        t.line(pts, deep, 1.1)
    t.hatch(0.04, 0.03, 0.96, 0.20, mix(light, (255, 250, 235), 0.22), 10, 0.11, -0.55, 1.25)
    t.hatch(0.04, 0.72, 0.96, 0.98, deep, 14, 0.12, -0.7, 1.35)
    t.hatch(0.08, 0.34, 0.92, 0.58, mix(col, dark, 0.50), 8, 0.09, 0.75, 1.05)
    t.wear(mix(col, light, 0.5), 5, 1.6)


def paint_body(t, col, rng):
    light = mix(col, WOOD_L, 0.58)
    dark = mix(col, WOOD_D, 0.58)
    deep = mix(WOOD_D, (14, 10, 8), 0.45)
    grey = mix(col, (152, 138, 118), 0.42)
    bands_v(t, col, rng, light, dark)
    # 48 horizontal siding boards (aligned with the 48 geometry grooves)
    for i in range(48):
        v = i / 48.0
        if i % 2 == 0:
            t.rect(0.0, v, 1.0, (i + 1) / 48.0, mix(col, grey if i % 5 == 0 else dark, 0.16))
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.35), 0.9)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(col, light, 0.30), 0.7)
    # weathered grey peel patches
    for _ in range(16):
        cu = rng.uniform(0.06, 0.94)
        cv = rng.uniform(0.06, 0.90)
        ru = rng.uniform(0.02, 0.06)
        rv = rng.uniform(0.010, 0.024)
        t.ell(cu, cv, ru, rv, mix(col, grey, 0.55))
        t.ell(cu + ru * 0.18, cv + rv * 0.15, ru * 0.55, rv * 0.55, grey)
    # dark damp / rot at the bottom and under the eaves
    t.blobs(mix(dark, deep, 0.40), 14, 0.03, 0.86, 0.97, 0.99, 0.034)
    t.poly([(0.0, 0.90), (0.24, 0.88), (0.46, 0.91), (0.70, 0.87), (1.0, 0.90), (1.0, 1.0), (0.0, 1.0)],
           mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.035, mix(deep, dark, 0.35))
    # corner boards
    t.rect(0.0, 0.0, 0.03, 1.0, mix(col, dark, 0.35))
    t.rect(0.97, 0.0, 1.0, 1.0, mix(col, deep, 0.35))
    t.line([(0.03, 0.0), (0.03, 1.0)], deep, 1.3)
    t.line([(0.97, 0.0), (0.97, 1.0)], deep, 1.3)
    # knots, nail pairs, water streaks
    for _ in range(6):
        ku = rng.uniform(0.08, 0.90)
        kv = rng.uniform(0.10, 0.84)
        t.ell(ku, kv, 0.016, 0.010, mix(dark, deep, 0.40))
        t.ell(ku, kv, 0.007, 0.005, deep)
    for _ in range(10):
        u = rng.uniform(0.08, 0.90)
        v0 = rng.uniform(0.34, 0.72)
        t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 + rng.uniform(0.10, 0.24))],
               mix(dark, col, 0.35), rng.uniform(1.1, 2.0))
    for vv in (0.20, 0.46, 0.72):
        for uu in (0.20, 0.50, 0.80):
            nail(t, uu, vv, deep, mix(light, grey, 0.35))
    t.blobs(mix(grey, light, 0.45), 8, 0.06, 0.10, 0.94, 0.34, 0.024)
    t.hatch(0.04, 0.04, 0.30, 0.94, mix(light, (255, 250, 235), 0.20), 9, 0.10, -0.6, 1.25)
    t.hatch(0.70, 0.06, 0.96, 0.94, deep, 12, 0.11, -0.75, 1.35)
    t.hatch(0.34, 0.10, 0.66, 0.86, mix(col, dark, 0.45), 7, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 6, 1.6)


def paint_main_roof(t, col, rng):
    light = mix(col, (226, 232, 236), 0.45)
    dark = mix(col, (56, 64, 74), 0.42)
    deep = mix(col, (36, 42, 50), 0.50)
    bands_v(t, col, rng, light, dark)
    # ridge cap highlight at the top centre (u 0.5) and eave shadows at the bottom corners
    t.poly([(0.40, 0.0), (0.60, 0.0), (0.56, 0.10), (0.50, 0.06), (0.44, 0.10)],
           mix(light, (255, 255, 250), 0.30))
    t.line([(0.50, 0.05), (0.50, 1.0)], mix(dark, deep, 0.30), 1.3)
    t.poly([(0.0, 0.62), (0.0, 1.0), (0.40, 1.0)], mix(dark, deep, 0.40))
    t.poly([(1.0, 0.62), (1.0, 1.0), (0.60, 1.0)], mix(dark, deep, 0.40))
    # sheet laps across the slopes
    for v, half in ((0.26, 0.40), (0.48, 0.32), (0.70, 0.22)):
        t.line([(0.5 - half, v), (0.5 + half, v)], mix(dark, deep, 0.30), 1.4)
        t.line([(0.5 - half, v + 0.012), (0.5 + half, v + 0.012)], mix(col, light, 0.40), 0.9)
    # standing seams as raised lines fanning down the two slopes
    for k in range(1, 8):
        d = k * 0.115
        t.line([(0.5 - d, 0.07 + k * 0.05), (0.5 - d * 1.75, 0.98)], mix(dark, deep, 0.35), 1.4)
        t.line([(0.5 + d, 0.07 + k * 0.05), (0.5 + d * 1.75, 0.98)], mix(dark, deep, 0.35), 1.4)
        t.line([(0.5 - d + 0.010, 0.08 + k * 0.05), (0.5 - d * 1.75 + 0.010, 0.97)],
               mix(col, light, 0.42), 0.8)
        t.line([(0.5 + d + 0.010, 0.08 + k * 0.05), (0.5 + d * 1.75 + 0.010, 0.97)],
               mix(col, light, 0.42), 0.8)
    # panel tone variation on the grey tin
    for _ in range(14):
        u0 = rng.uniform(0.06, 0.80)
        v0 = rng.uniform(0.10, 0.84)
        t.rect(u0, v0, u0 + rng.uniform(0.08, 0.16), v0 + rng.uniform(0.03, 0.06),
               mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.16, 0.34)))
    # rust streaks running down from the ridge and seams
    for _ in range(18):
        u = rng.uniform(0.08, 0.92)
        v0 = rng.uniform(0.08, 0.46)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.20, 0.44))],
               mix(RUST, col, rng.uniform(0.08, 0.36)), rng.uniform(1.1, 2.3))
    t.blobs(RUST, 12, 0.06, 0.64, 0.94, 0.86, 0.030)
    t.blobs(mix(RUST, dark, 0.35), 8, 0.06, 0.78, 0.94, 0.94, 0.024)
    t.blobs(mix(col, light, 0.42), 8, 0.12, 0.10, 0.88, 0.40, 0.026)
    t.hatch(0.06, 0.03, 0.44, 0.22, mix(light, (255, 255, 250), 0.22), 10, 0.10, -0.65, 1.25)
    t.hatch(0.56, 0.03, 0.94, 0.22, mix(light, (255, 255, 250), 0.20), 8, 0.10, 0.65, 1.25)
    t.hatch(0.04, 0.70, 0.96, 0.97, deep, 14, 0.11, -0.7, 1.35)
    t.hatch(0.26, 0.34, 0.74, 0.62, sh(col, 0.78), 8, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.5), 5, 1.5)


def paint_chimney(t, col, rng):
    light = mix(col, (156, 168, 180), 0.42)
    dark = mix(col, (20, 26, 32), 0.42)
    deep = mix(col, (12, 16, 20), 0.55)
    bands_v(t, col, rng, light, dark)
    t.rect(0.0, 0.0, 0.10, 1.0, mix(dark, deep, 0.30))
    t.rect(0.12, 0.10, 0.30, 0.92, mix(col, light, 0.30))
    t.rect(0.88, 0.0, 1.0, 1.0, mix(dark, deep, 0.40))
    for u in (0.25, 0.50, 0.75):
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.35), 1.1)
    # cap band at the top, soot and rust
    t.rect(0.0, 0.0, 1.0, 0.11, mix(dark, PIPE, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.035, mix(light, (226, 230, 234), 0.30))
    t.line([(0.0, 0.11), (1.0, 0.11)], deep, 1.4)
    for _ in range(7):
        u = rng.uniform(0.10, 0.90)
        v0 = rng.uniform(0.12, 0.44)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.18, 0.40))],
               mix(RUST, col, rng.uniform(0.08, 0.35)), rng.uniform(1.1, 2.0))
    t.blobs(RUST, 7, 0.10, 0.66, 0.90, 0.96, 0.036)
    t.blobs(mix(RUST, deep, 0.30), 5, 0.12, 0.84, 0.90, 0.98, 0.028)
    t.blobs(mix(deep, col, 0.35), 5, 0.10, 0.12, 0.90, 0.26, 0.022)
    t.hatch(0.06, 0.12, 0.94, 0.26, mix(light, (255, 255, 250), 0.22), 5, 0.09, -0.55, 1.15)
    t.hatch(0.06, 0.76, 0.94, 0.98, deep, 8, 0.10, -0.7, 1.25)
    t.hatch(0.20, 0.40, 0.80, 0.64, mix(col, dark, 0.45), 5, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 3, 1.4)


def paint_deck(t, col, rng):
    light = mix(col, (226, 200, 166), 0.42)
    dark = mix(col, WOOD, 0.55)
    deep = mix(WOOD, (18, 14, 10), 0.50)
    moss_d = mix(MOSS_D, (30, 40, 20), 0.35)
    bands_v(t, col, rng, light, dark)
    # 10 deck boards across the depth (v lines aligned with the geometry grooves)
    for k in range(9):
        v = (2 * k + 1) / 19.0
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(light, (255, 248, 232), 0.25), 0.9)
        t.rect(0.0, v + 0.012, 1.0, v + 0.012 + 0.045, mix(col, light if k % 2 == 0 else dark, 0.16))
    # board grain along u (boards run across the porch)
    for _ in range(16):
        v = rng.randint(0, 9) / 9.5 + rng.uniform(0.02, 0.07)
        u0 = rng.uniform(0.02, 0.80)
        t.line([(u0, min(0.98, v)), (u0 + rng.uniform(0.10, 0.24), min(0.98, v) + rng.uniform(-0.006, 0.006))],
               mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.25, 0.50)), rng.uniform(1.0, 1.8))
    # worn path in the middle and damp/moss at the outer edge
    t.rect(0.24, 0.18, 0.76, 0.86, mix(col, light, 0.26))
    t.blobs(mix(col, light, 0.55), 9, 0.28, 0.24, 0.72, 0.80, 0.028)
    t.blobs(moss_d, 10, 0.02, 0.02, 0.98, 0.10, 0.026)
    t.blobs(MOSS, 7, 0.03, 0.02, 0.40, 0.09, 0.018)
    t.blobs(moss_d, 7, 0.02, 0.10, 0.06, 0.90, 0.024)
    t.blobs(moss_d, 7, 0.94, 0.10, 0.99, 0.90, 0.024)
    for _ in range(7):
        u = rng.uniform(0.08, 0.88)
        vv = (rng.randint(0, 8) * 2 + 1) / 19.0 - 0.012
        nail(t, u, max(0.02, vv), deep, mix(light, (226, 196, 160), 0.35))
    t.hatch(0.04, 0.03, 0.96, 0.22, mix(light, (255, 250, 235), 0.22), 9, 0.10, -0.55, 1.25)
    t.hatch(0.04, 0.74, 0.96, 0.98, deep, 12, 0.11, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.62, sh(col, 0.80), 7, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 5, 1.5)


def paint_step(t, col, rng):
    light = mix(col, (232, 206, 172), 0.44)
    dark = mix(col, WOOD, 0.52)
    deep = mix(WOOD, (18, 14, 10), 0.48)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 12)
    # worn light tread centre and dark front/back edges
    t.rect(0.05, 0.22, 0.95, 0.78, mix(col, light, 0.34))
    t.blobs(mix(col, light, 0.55), 8, 0.10, 0.28, 0.90, 0.72, 0.026)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(light, (255, 250, 235), 0.25))
    t.rect(0.0, 0.92, 1.0, 1.0, deep)
    t.poly([(0.0, 0.78), (0.0, 0.92), (0.10, 0.92), (0.04, 0.78)], deep)
    t.blobs(deep, 6, 0.05, 0.66, 0.95, 0.94, 0.026)
    for _ in range(5):
        u = rng.uniform(0.08, 0.76)
        v = rng.uniform(0.14, 0.78)
        t.line([(u, v), (u + rng.uniform(0.08, 0.16), v + rng.uniform(-0.04, 0.04))], deep, 1.2)
    t.hatch(0.04, 0.04, 0.96, 0.22, mix(light, (255, 250, 235), 0.22), 6, 0.09, -0.5, 1.15)
    t.hatch(0.04, 0.70, 0.96, 0.96, deep, 9, 0.10, -0.7, 1.25)
    t.hatch(0.12, 0.36, 0.88, 0.58, sh(col, 0.82), 5, 0.08, 0.75, 1.0)
    t.wear(light, 4, 1.4)


def paint_post(t, col, rng):
    light = mix(col, WOOD_L, 0.58)
    dark = mix(col, WOOD_D, 0.55)
    deep = mix(WOOD_D, (14, 10, 8), 0.45)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(light, WOOD_L, 0.30))
    t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, deep, 0.40))
    t.rect(0.0, 0.0, 0.05, 1.0, deep)
    t.rect(0.95, 0.0, 1.0, 1.0, deep)
    for v in (0.10, 0.78):
        t.line([(0.05, v), (0.95, v)], deep, 1.3)
    for _ in range(3):
        u = rng.uniform(0.20, 0.80)
        v0 = rng.uniform(0.14, 0.50)
        t.line([(u, v0), (u + rng.uniform(-0.02, 0.02), v0 + rng.uniform(0.14, 0.30))], deep, 1.2)
    t.blobs(mix(dark, deep, 0.35), 5, 0.06, 0.78, 0.94, 0.96, 0.028)
    t.blobs(mix(col, light, 0.42), 5, 0.08, 0.10, 0.92, 0.44, 0.024)
    t.hatch(0.08, 0.06, 0.92, 0.24, mix(light, (255, 250, 235), 0.22), 5, 0.09, -0.6, 1.15)
    t.hatch(0.08, 0.74, 0.92, 0.96, deep, 7, 0.10, -0.7, 1.25)
    t.hatch(0.14, 0.40, 0.86, 0.58, sh(col, 0.80), 4, 0.08, 0.8, 1.0)
    t.wear(light, 3, 1.4)


def paint_beam(t, col, rng):
    light = mix(col, WOOD_L, 0.58)
    dark = mix(col, WOOD_D, 0.55)
    deep = mix(WOOD_D, (14, 10, 8), 0.45)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 12)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(light, WOOD_L, 0.30))
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.40))
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    # check cracks along the beam
    for _ in range(3):
        v = rng.uniform(0.20, 0.74)
        u0 = rng.uniform(0.04, 0.60)
        t.line([(u0, v), (u0 + rng.uniform(0.14, 0.30), v + rng.uniform(-0.025, 0.025))], deep, 1.3)
    # sag shading in the middle
    t.poly([(0.30, 0.62), (0.70, 0.62), (0.66, 0.86), (0.34, 0.86)], mix(dark, deep, 0.25))
    t.blobs(mix(dark, deep, 0.35), 6, 0.06, 0.66, 0.94, 0.96, 0.028)
    t.blobs(mix(col, light, 0.42), 5, 0.08, 0.10, 0.92, 0.44, 0.022)
    t.hatch(0.04, 0.05, 0.96, 0.26, mix(light, (255, 250, 235), 0.22), 7, 0.10, -0.55, 1.2)
    t.hatch(0.04, 0.72, 0.96, 0.97, deep, 9, 0.11, -0.7, 1.3)
    t.hatch(0.12, 0.38, 0.88, 0.60, sh(col, 0.80), 5, 0.09, 0.75, 1.0)
    t.wear(light, 4, 1.5)


def paint_porch_roof(t, col, rng):
    light = mix(col, (224, 230, 236), 0.45)
    dark = mix(col, (58, 66, 76), 0.42)
    deep = mix(col, (38, 44, 52), 0.50)
    bands_v(t, col, rng, light, dark)
    # 20 corrugated ribs along the slope (u lines aligned with the geometry ribs)
    for k in range(20):
        u = (2 * k + 1) / 39.0
        t.line([(u - 0.006, 0.0), (u - 0.006, 1.0)], mix(dark, deep, 0.30), 1.5)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.42), 0.9)
        t.rect(min(0.99, u + 0.014), 0.0, min(0.995, u + 0.032), 1.0, mix(col, dark, 0.22))
    # panel tone variation on the grey tin
    for _ in range(12):
        u0 = rng.uniform(0.04, 0.86)
        v0 = rng.uniform(0.08, 0.82)
        t.rect(u0, v0, u0 + rng.uniform(0.05, 0.11), v0 + rng.uniform(0.06, 0.14),
               mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.16, 0.32)))
    # sag line across the middle (paint only) and outer-edge water stains
    t.poly([(0.0, 0.44), (0.5, 0.52), (1.0, 0.44), (1.0, 0.52), (0.5, 0.60), (0.0, 0.52)],
           mix(dark, deep, 0.25))
    t.line([(0.0, 0.50), (0.5, 0.58), (1.0, 0.50)], mix(col, light, 0.30), 1.1)
    # rust streaks running down-slope (along v) and rust at the outer edge (v near 0)
    for _ in range(18):
        u = rng.uniform(0.04, 0.96)
        v0 = rng.uniform(0.10, 0.60)
        t.line([(u, v0), (u + rng.uniform(-0.01, 0.01), v0 + rng.uniform(0.16, 0.38))],
               mix(RUST, col, rng.uniform(0.08, 0.36)), rng.uniform(1.1, 2.2))
    t.blobs(RUST, 12, 0.04, 0.02, 0.96, 0.14, 0.028)
    t.blobs(mix(RUST, deep, 0.35), 8, 0.04, 0.02, 0.96, 0.09, 0.020)
    t.blobs(mix(RUST, col, 0.45), 10, 0.06, 0.24, 0.94, 0.76, 0.022)
    t.blobs(mix(col, light, 0.42), 8, 0.06, 0.72, 0.94, 0.96, 0.024)
    # screw dots along the outer edge
    for k in range(10):
        t.ell((k + 0.5) / 10.0, 0.06, 0.012, 0.010, deep)
        t.ell((k + 0.5) / 10.0 - 0.004, 0.056, 0.005, 0.004, mix(col, light, 0.5))
    t.hatch(0.04, 0.03, 0.96, 0.20, mix(light, (255, 255, 250), 0.22), 10, 0.10, -0.6, 1.25)
    t.hatch(0.04, 0.74, 0.96, 0.98, deep, 12, 0.11, -0.7, 1.3)
    t.hatch(0.10, 0.34, 0.90, 0.64, sh(col, 0.78), 8, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.5), 5, 1.5)


def paint_door(t, col, rng):
    light = mix(col, WOOD_L, 0.58)
    dark = mix(col, WOOD_D, 0.55)
    deep = mix(WOOD_D, (14, 10, 8), 0.45)
    scr = SAND
    scr_l = mix(SAND, (238, 222, 190), 0.42)
    scr_d = mix(SAND_D, SAND, 0.40)
    mesh = mix(SAND_D, WOOD_D, 0.45)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    # painted screen panel (#B59E78, not transparent) with a diamond mesh
    su0, su1, sv0, sv1 = 0.15, 0.85, 0.10, 0.86
    t.rect(su0, sv0, su1, sv1, scr)
    t.rect(su0, sv0, su1, sv0 + (sv1 - sv0) * 0.26, scr_l)
    t.rect(su0, sv1 - (sv1 - sv0) * 0.24, su1, sv1, scr_d)
    step = 0.085
    for k in range(-8, 16):
        a = su0 + k * step
        t.line([(max(su0, a), sv0), (min(su1, a + (sv1 - sv0) * 0.62), sv1)], mesh, 1.0)
        t.line([(min(su1, a + (sv1 - sv0) * 0.62 + (su1 - su0)), sv0),
                (max(su0, a + (su1 - su0)), sv1)], mesh, 1.0)
    # weaker second pass so the weave reads as netting, then a sag highlight
    for k in range(-4, 12):
        a = su0 + k * step * 2
        t.line([(max(su0, a), sv0), (min(su1, a + (sv1 - sv0) * 0.62), sv1)], scr_d, 0.8)
    t.poly([(su0, 0.80), ((su0 + su1) / 2, 0.88), (su1, 0.80), (su1, 0.86), ((su0 + su1) / 2, 0.93),
            (su0, 0.86)], scr_d)
    # torn corner and dirt on the screen
    t.poly([(0.66, 0.86), (0.85, 0.86), (0.85, 0.68)], scr_d)
    t.line([(0.66, 0.86), (0.85, 0.68)], mesh, 1.5)
    t.blobs(mix(SAND_D, scr, 0.30), 6, 0.20, 0.30, 0.80, 0.78, 0.016)
    # screen frame inner shadows
    t.line([(su0, sv0), (su1, sv0)], deep, 2.0)
    t.line([(su0, sv1), (su1, sv1)], deep, 2.0)
    t.line([(su0, sv0), (su0, sv1)], deep, 2.0)
    t.line([(su1, sv0), (su1, sv1)], deep, 2.0)
    t.line([(su0 - 0.008, sv0 + 0.008), (su0 - 0.008, sv1 - 0.008)], mix(light, WOOD_L, 0.45), 1.2)
    t.line([(su1 + 0.008, sv0 + 0.008), (su1 + 0.008, sv1 - 0.008)], mix(light, WOOD_L, 0.35), 1.2)
    # frame stiles and rails shading, hinges, handle, kick scuff
    t.rect(0.0, 0.0, 0.04, 1.0, mix(col, dark, 0.25))
    t.rect(0.96, 0.0, 1.0, 1.0, mix(col, dark, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.04, mix(col, light, 0.25))
    t.rect(0.0, 0.92, 1.0, 1.0, mix(col, dark, 0.30))
    t.line([(0.0, 0.5), (0.15, 0.5)], deep, 1.5)
    t.line([(0.85, 0.5), (1.0, 0.5)], deep, 1.5)
    for vv in (0.18, 0.74):
        t.rect(0.0, vv, 0.17, vv + 0.045, PIPE)
        t.rect(0.0, vv, 0.17, vv + 0.011, mix(PIPE, (214, 220, 224), 0.40))
        t.hatch(0.03, vv + 0.016, 0.15, vv + 0.040, deep, 3, 0.06, -0.5, 1.0)
    t.rect(0.885, 0.46, 0.925, 0.54, PIPE)
    t.ell(0.905, 0.50, 0.022, 0.030, deep)
    t.ell(0.900, 0.494, 0.010, 0.014, mix(PIPE, (214, 220, 224), 0.45))
    t.blobs(mix(dark, deep, 0.35), 6, 0.02, 0.86, 0.98, 0.99, 0.024)
    t.blobs(mix(col, light, 0.45), 6, 0.02, 0.06, 0.14, 0.90, 0.020)
    t.hatch(0.02, 0.04, 0.14, 0.92, deep, 7, 0.10, -0.8, 1.2)
    t.hatch(0.86, 0.04, 0.98, 0.92, deep, 6, 0.10, -0.8, 1.2)
    t.hatch(0.16, 0.90, 0.84, 0.99, deep, 6, 0.09, -0.6, 1.2)
    t.hatch(0.16, 0.03, 0.84, 0.08, mix(light, (255, 250, 235), 0.22), 5, 0.08, -0.5, 1.1)
    t.wear(mix(col, light, 0.5), 4, 1.5)


def paint_threshold(t, col, rng):
    light = mix(col, (232, 206, 172), 0.42)
    dark = mix(col, WOOD, 0.52)
    deep = mix(WOOD, (18, 14, 10), 0.45)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 8)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.82, 1.0, 1.0, deep)
    t.rect(0.12, 0.34, 0.88, 0.66, mix(col, light, 0.40))
    t.blobs(mix(col, light, 0.55), 5, 0.16, 0.38, 0.84, 0.62, 0.030)
    t.blobs(deep, 5, 0.08, 0.68, 0.92, 0.94, 0.028)
    for _ in range(4):
        u = rng.uniform(0.08, 0.74)
        v = rng.uniform(0.18, 0.78)
        t.line([(u, v), (u + rng.uniform(0.08, 0.16), v + rng.uniform(-0.04, 0.04))], deep, 1.2)
    t.hatch(0.04, 0.06, 0.96, 0.28, mix(light, (255, 250, 235), 0.22), 6, 0.09, -0.5, 1.15)
    t.hatch(0.04, 0.66, 0.96, 0.94, deep, 7, 0.10, -0.7, 1.25)
    t.hatch(0.10, 0.38, 0.90, 0.58, sh(col, 0.82), 4, 0.08, 0.75, 1.0)
    t.wear(light, 3, 1.4)


def paint_knob(t, col, rng):
    light = mix(col, (176, 190, 204), 0.42)
    dark = mix(col, (16, 22, 28), 0.42)
    deep = mix(col, (10, 14, 18), 0.55)
    bands_v(t, col, rng, light, dark)
    t.ell(0.38, 0.34, 0.20, 0.16, mix(light, (236, 242, 246), 0.40))
    t.ell(0.62, 0.68, 0.26, 0.20, mix(dark, deep, 0.30))
    t.ring(0.5, 0.5, 0.30, 0.30, deep, 1.5, 20)
    t.blobs(RUST, 4, 0.30, 0.60, 0.80, 0.84, 0.06)
    t.hatch(0.10, 0.10, 0.50, 0.40, mix(light, (255, 255, 250), 0.22), 5, 0.10, -0.6, 1.1)
    t.hatch(0.40, 0.60, 0.90, 0.90, deep, 6, 0.11, -0.75, 1.2)
    t.wear(light, 3, 1.3)


def win_segments(rings, ymax=2.30, span=1.20):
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


def paint_window(t, col, rng, rings, um):
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(SAND_D, frame, 0.36)
    f_deep = mix(SAND_D, (52, 42, 30), 0.48)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    gdeep = mix(GLASS, (10, 14, 20), 0.55)
    panes, muntins, top_rail, bot_rail = win_segments(rings)
    bands_v(t, frame, rng, f_light, f_dark)
    u0, u1 = um + 0.014, 1.0 - um - 0.014
    # glass panes
    for pi, (v0, v1) in enumerate(panes):
        t.rect(u0, v0, u1, v1, col)
        h = v1 - v0
        t.rect(u0, v0, u1, v0 + h * 0.30, gl)
        t.rect(u0, v0 + h * 0.66, u1, v1, gd)
        t.line([(u0 + 0.08, v1 - h * 0.12), (u0 + 0.30, v0 + h * 0.14)],
               mix(GLASS, (176, 196, 210), 0.45), 1.7)
        t.line([(u0 + 0.36, v1 - h * 0.12), (u0 + 0.48, v0 + h * 0.14)],
               mix(GLASS, (160, 180, 196), 0.35), 1.2)
        t.hatch(u0 + 0.03, v0 + h * 0.68, u1 - 0.03, v1 - 0.006, gdeep, 4, 0.08, -0.85, 1.1)
        t.hatch(u0 + 0.03, v0 + 0.006, u1 - 0.03, v0 + h * 0.24, mix(gl, (210, 224, 234), 0.30), 2, 0.07, -0.6, 1.0)
        t.line([(u0, v0), (u1, v0)], f_deep, 1.4)
        t.line([(u0, v1), (u1, v1)], f_deep, 1.4)
        t.line([(u0, v0), (u0, v1)], f_deep, 1.4)
        t.line([(u1, v0), (u1, v1)], f_deep, 1.4)
        t.line([(u0 + 0.005, v1 - 0.006), (u1 - 0.005, v1 - 0.006)], mix(gl, (236, 242, 246), 0.40), 0.9)
    # one cracked pane (second from the bottom)
    if len(panes) >= 2:
        pv0, pv1 = panes[1]
        pvm = (pv0 + pv1) * 0.5
        t.line([(0.36, pvm - 0.04), (0.48, pvm + 0.02), (0.56, pvm - 0.03), (0.68, pvm + 0.03)],
               mix(gl, (206, 220, 230), 0.45), 1.2)
    # frame vertical margins, rails and muntins over the glass
    t.rect(0.0, 0.0, um, 1.0, frame)
    t.rect(1.0 - um, 0.0, 1.0, 1.0, frame)
    t.rect(0.0, top_rail[0], 1.0, top_rail[1], f_light)
    t.rect(0.0, bot_rail[0], 1.0, bot_rail[1], f_dark)
    for (v0, v1) in muntins:
        t.rect(0.0, v0, 1.0, v1, frame)
        t.rect(0.0, v0, 1.0, v0 + (v1 - v0) * 0.34, f_light)
        t.line([(0.0, v0), (1.0, v0)], f_deep, 1.4)
        t.line([(0.0, v1), (1.0, v1)], f_deep, 1.4)
        t.hatch(um + 0.02, v0 + 0.004, 1.0 - um - 0.02, v1 - 0.002, f_dark, 4, 0.07, -0.7, 1.0)
    t.line([(um, 0.0), (um, 1.0)], f_deep, 1.5)
    t.line([(1.0 - um, 0.0), (1.0 - um, 1.0)], f_deep, 1.5)
    t.line([(0.0, top_rail[1]), (1.0, top_rail[1])], f_deep, 1.5)
    t.line([(0.0, bot_rail[0]), (1.0, bot_rail[0])], f_deep, 1.5)
    t.line([(0.0, top_rail[1] + 0.006), (1.0, top_rail[1] + 0.006)], mix(frame, (255, 250, 235), 0.30), 0.9)
    # weathering, soot under the eave, damp bottom rail, wear
    for _ in range(3):
        u = rng.uniform(0.10, 0.80)
        t.line([(u, bot_rail[0] + 0.004), (u + rng.uniform(-0.008, 0.008), bot_rail[0] + rng.uniform(0.10, 0.22))],
               mix(f_dark, GLASS, 0.40), 1.2)
    t.blobs(mix(f_dark, f_deep, 0.40), 6, um + 0.02, 0.02, 1.0 - um - 0.02, top_rail[1] - 0.01, 0.016)
    t.blobs(mix(f_dark, f_deep, 0.40), 5, 0.04, bot_rail[0] + 0.01, 0.96, 0.99, 0.016)
    t.hatch(0.04, 0.015, 0.96, max(0.05, top_rail[1] - 0.02), f_deep, 7, 0.09, -0.5, 1.15)
    t.hatch(0.04, bot_rail[0] + 0.02, 0.96, 0.985, f_deep, 7, 0.10, -0.7, 1.2)
    t.hatch(0.02, 0.10, max(0.05, um - 0.008), 0.90, f_deep, 4, 0.08, -0.8, 1.1)
    t.hatch(1.0 - um + 0.008, 0.10, 0.98, 0.90, f_deep, 4, 0.08, -0.8, 1.1)
    t.wear(f_light, 4, 1.4)


def paint_win_front_l(t, col, rng):
    paint_window(t, col, rng, L.R_WIN_SMALL, 0.042 / 0.9)


def paint_win_front_r(t, col, rng):
    paint_window(t, col, rng, L.R_WIN_BIG, 0.042 / 1.4)


def paint_win_side_r(t, col, rng):
    paint_window(t, col, rng, L.R_WIN_SMALL, 0.042 / 1.2)


def paint_paddle(t, col, rng):
    light = mix(col, (226, 200, 166), 0.44)
    dark = mix(col, WOOD, 0.52)
    deep = mix(WOOD, (18, 14, 10), 0.48)
    blade = SAND
    blade_l = mix(SAND, (240, 224, 192), 0.42)
    blade_d = mix(SAND_D, SAND, 0.40)
    bands_v(t, col, rng, light, dark)
    # shaft (v 0..0.50) wood with grip wrap, blade (v 0.50..1.0) pale wood
    t.rect(0.0, 0.0, 1.0, 0.50, col)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(light, (255, 250, 235), 0.30))
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.30))
    grain_v(t, col, light, dark, rng, 8)
    t.rect(0.0, 0.50, 1.0, 1.0, blade)
    t.rect(0.0, 0.50, 1.0, 0.62, blade_l)
    t.rect(0.0, 0.84, 1.0, 1.0, blade_d)
    grain_v(t, blade, blade_l, blade_d, rng, 6)
    # grip wrap
    t.rect(0.0, 0.06, 1.0, 0.15, mix(dark, WOOD_D, 0.45))
    for v in (0.08, 0.11, 0.14):
        t.line([(0.05, v), (0.95, v)], deep, 1.2)
    # blade centre ridge (paddle is oriented ridge toward the wall)
    t.rect(0.44, 0.50, 0.56, 1.0, mix(blade, blade_l, 0.35))
    t.line([(0.50, 0.50), (0.50, 1.0)], mix(blade_d, deep, 0.30), 1.1)
    t.line([(0.44, 0.52), (0.44, 1.0)], mix(blade_d, deep, 0.25), 1.0)
    t.line([(0.56, 0.52), (0.56, 1.0)], mix(blade_d, deep, 0.25), 1.0)
    # throat joint, wet dark tip, scuffs
    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 1.6)
    t.blobs(mix(dark, deep, 0.40), 6, 0.06, 0.90, 0.94, 0.99, 0.036)
    t.blobs(mix(blade_d, SAND_D, 0.50), 5, 0.10, 0.56, 0.90, 0.80, 0.024)
    for _ in range(4):
        u = rng.uniform(0.14, 0.80)
        v = rng.uniform(0.54, 0.86)
        t.line([(u, v), (u + rng.uniform(0.06, 0.14), v + rng.uniform(-0.05, 0.05))], blade_d, 1.2)
    t.hatch(0.06, 0.02, 0.94, 0.18, mix(light, (255, 250, 235), 0.22), 5, 0.09, -0.6, 1.15)
    t.hatch(0.06, 0.42, 0.94, 0.60, mix(col, dark, 0.45), 4, 0.08, -0.7, 1.0)
    t.hatch(0.06, 0.82, 0.94, 0.985, deep, 7, 0.09, -0.7, 1.25)
    t.wear(mix(col, light, 0.5), 3, 1.4)


def paint_firewood(t, col, rng):
    light = mix(col, WOOD_L, 0.55)
    dark = mix(col, WOOD_D, 0.58)
    deep = mix(WOOD_D, (12, 9, 7), 0.50)
    end = WOOD_D
    end_l = mix(WOOD_D, WOOD_L, 0.42)
    end_ll = mix(WOOD_D, (214, 184, 148), 0.42)
    bands_v(t, col, rng, light, dark)
    # 4 rows x 5 columns of log ends, rows offset by half a log
    rows, cols = 4, 5
    dh = 1.0 / rows
    du = 1.0 / cols
    for r in range(rows):
        cv = (r + 0.5) * dh
        off = 0.5 * du if r % 2 else 0.0
        for c in range(-1, cols + 1):
            cu = c * du + du * 0.5 + off
            if cu < -0.06 or cu > 1.06:
                continue
            rr = 0.47 * dh
            ru = 0.47 * du
            # gap shadow, bark ring, cut end, growth rings, cracks
            t.ell(cu, cv, ru, rr, deep)
            t.ell(cu, cv, ru * 0.90, rr * 0.90, mix(col, light if (r + c) % 2 == 0 else dark, 0.25))
            t.ell(cu, cv, ru * 0.74, rr * 0.74, end)
            t.ell(cu - ru * 0.10, cv - rr * 0.08, ru * 0.52, rr * 0.52, mix(end, end_l, 0.45))
            t.ring(cu - ru * 0.10, cv - rr * 0.08, ru * 0.34, rr * 0.34, end_l, 1.1, 14)
            t.ring(cu - ru * 0.10, cv - rr * 0.08, ru * 0.16, rr * 0.16, end_ll, 0.9, 10)
            t.ell(cu - ru * 0.10, cv - rr * 0.08, ru * 0.07, rr * 0.07, deep)
            t.line([(cu - ru * 0.10, cv - rr * 0.08), (cu + ru * 0.42, cv + rr * 0.24)], deep, 1.0)
            t.line([(cu - ru * 0.10, cv - rr * 0.08), (cu - ru * 0.40, cv - rr * 0.30)], deep, 1.0)
    # bark texture lines in the gaps and on the top/bark faces
    for _ in range(16):
        u0 = rng.uniform(0.04, 0.86)
        v0 = rng.uniform(0.06, 0.90)
        c = mix(col, dark if rng.random() < 0.5 else light, rng.uniform(0.25, 0.50))
        t.line([(u0, v0), (u0 + rng.uniform(0.06, 0.14), v0 + rng.uniform(-0.04, 0.04))], c, rng.uniform(1.0, 1.8))
    t.blobs(mix(deep, end, 0.35), 10, 0.04, 0.82, 0.96, 0.99, 0.026)
    t.blobs(end_ll, 8, 0.06, 0.06, 0.94, 0.24, 0.018)
    t.hatch(0.03, 0.03, 0.97, 0.20, mix(end_ll, (255, 250, 235), 0.22), 9, 0.10, -0.55, 1.2)
    t.hatch(0.03, 0.78, 0.97, 0.98, deep, 12, 0.11, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.62, mix(col, dark, 0.45), 7, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 4, 1.5)


def paint_rainbarrel(t, col, rng):
    light = mix(col, (156, 170, 184), 0.42)
    dark = mix(col, (22, 28, 34), 0.42)
    deep = mix(col, (12, 16, 20), 0.55)
    hoop = RUST
    hoop_l = mix(RUST, (236, 180, 130), 0.40)
    hoop_d = mix(RUST, (74, 28, 14), 0.45)
    bands_v(t, col, rng, light, dark)
    # 10 staves
    for k in range(1, 10):
        u = k / 10.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.35), 1.5)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.30), 0.8)
    t.rect(0.0, 0.0, 0.06, 1.0, mix(dark, deep, 0.30))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(dark, deep, 0.42))
    # three rust hoops (y 0.90, 0.50, 0.10 -> v 0.10, 0.50, 0.90)
    for cv in (0.10, 0.50, 0.90):
        v0, v1 = cv - 0.038, cv + 0.038
        t.rect(0.0, v0, 1.0, v1, hoop)
        t.rect(0.0, v0, 1.0, v0 + 0.020, hoop_l)
        t.rect(0.0, v1 - 0.020, 1.0, v1, hoop_d)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.4)
        t.line([(0.0, v1), (1.0, v1)], deep, 1.4)
        for k in range(10):
            uu = (k + 0.5) / 10.0
            t.ell(uu, cv, 0.014, 0.016, deep)
            t.ell(uu - 0.004, cv - 0.004, 0.006, 0.006, mix(hoop_l, (255, 240, 220), 0.35))
        t.hatch(0.04, v0 + 0.004, 0.96, v1 - 0.004, hoop_d, 6, 0.08, -0.7, 1.1)
    # rust streaks under the hoops, dents and scuffs on the staves
    for cv in (0.10, 0.50, 0.90):
        for _ in range(4):
            u = rng.uniform(0.06, 0.92)
            t.line([(u, cv + 0.036), (u + rng.uniform(-0.012, 0.012), cv + rng.uniform(0.10, 0.22))],
                   mix(RUST, col, rng.uniform(0.10, 0.40)), rng.uniform(1.1, 2.0))
    t.blobs(mix(RUST, col, 0.30), 8, 0.06, 0.78, 0.94, 0.98, 0.026)
    t.blobs(mix(col, light, 0.42), 6, 0.08, 0.20, 0.60, 0.40, 0.030)
    t.rect(0.0, 0.0, 1.0, 0.03, mix(light, (226, 232, 236), 0.30))
    t.rect(0.0, 0.97, 1.0, 1.0, deep)
    t.hatch(0.06, 0.03, 0.86, 0.15, mix(light, (255, 255, 250), 0.22), 7, 0.09, -0.55, 1.15)
    t.hatch(0.06, 0.80, 0.94, 0.98, deep, 9, 0.10, -0.7, 1.25)
    t.hatch(0.20, 0.34, 0.80, 0.64, mix(col, dark, 0.45), 5, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_net(t, col, rng):
    light = mix(col, (238, 222, 190), 0.42)
    dark = mix(col, SAND_D, 0.58)
    deep = mix(SAND_D, (48, 38, 26), 0.48)
    cord = mix(SAND_D, WOOD, 0.35)
    bands_v(t, col, rng, light, dark)
    # diamond mesh netting
    step = 0.125
    for k in range(-8, 17):
        a = k * step
        t.line([(max(0.0, a), 0.0), (min(1.0, a + 1.0), 1.0)], cord, 1.2)
        t.line([(max(0.0, a), 1.0), (min(1.0, a + 1.0), 0.0)], cord, 1.2)
    # knots at the mesh crossings
    for r in range(1, 8):
        cv = r / 8.0
        for c in range(1, 8):
            cu = c / 8.0 + (0.06 if r % 2 else 0.0)
            if cu < 0.98:
                t.ell(cu, cv, 0.018, 0.022, deep)
                t.ell(cu - 0.005, cv - 0.006, 0.008, 0.010, mix(cord, light, 0.45))
    # top rope and weighted bottom rope
    t.rect(0.0, 0.0, 1.0, 0.07, mix(cord, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.024, mix(cord, light, 0.35))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    t.rect(0.0, 0.92, 1.0, 0.975, mix(cord, deep, 0.35))
    t.line([(0.0, 0.92), (1.0, 0.92)], deep, 1.5)
    # floats, sag shading, hanging loops
    for cu in (0.18, 0.44, 0.70, 0.90):
        t.ell(cu, 0.045, 0.036, 0.022, mix(SAND_D, WOOD, 0.50))
        t.ell(cu - 0.008, 0.040, 0.014, 0.009, mix(light, (255, 250, 235), 0.35))
    t.poly([(0.0, 0.74), (0.35, 0.80), (0.65, 0.80), (1.0, 0.74), (1.0, 0.92), (0.0, 0.92)],
           mix(dark, SAND_D, 0.35))
    for cu, cv in ((0.12, 0.16), (0.58, 0.20), (0.84, 0.30)):
        t.ring(cu, cv, 0.055, 0.060, cord, 1.4, 16)
    t.blobs(mix(dark, deep, 0.35), 8, 0.04, 0.78, 0.96, 0.97, 0.024)
    t.blobs(mix(light, (255, 246, 224), 0.30), 7, 0.04, 0.10, 0.96, 0.32, 0.020)
    t.hatch(0.04, 0.09, 0.96, 0.30, mix(light, (255, 250, 235), 0.25), 8, 0.10, -0.6, 1.2)
    t.hatch(0.04, 0.74, 0.96, 0.96, deep, 11, 0.11, -0.7, 1.3)
    t.hatch(0.10, 0.38, 0.90, 0.66, mix(col, dark, 0.45), 7, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 5, 1.5)


def paint_reeds(t, col, rng):
    light = mix(col, REED_L, 0.62)
    dark = mix(col, MOSS_D, 0.55)
    deep = mix(MOSS_D, (22, 30, 14), 0.45)
    bands_v(t, col, rng, light, dark)
    # dark base clump and lighter tips
    t.poly([(0.0, 0.80), (0.22, 0.86), (0.48, 0.82), (0.74, 0.87), (1.0, 0.82), (1.0, 1.0), (0.0, 1.0)],
           mix(deep, dark, 0.30))
    t.blobs(mix(REED_L, (214, 212, 150), 0.35), 8, 0.06, 0.06, 0.94, 0.28, 0.022)
    # vertical reed stalks with slight lean
    for _ in range(18):
        u = rng.uniform(0.05, 0.95)
        v0 = rng.uniform(0.02, 0.18)
        ln = rng.uniform(0.62, 0.88)
        du = rng.uniform(-0.06, 0.06)
        c = rng.choice([col, light, mix(col, REED_L, 0.35), mix(col, dark, 0.45)])
        t.line([(u, v0), (u + du * 0.5, v0 + ln * 0.5), (u + du, v0 + ln)], c, rng.uniform(1.6, 2.6))
        # leaf blade
        if rng.random() < 0.7:
            vb = rng.uniform(0.25, 0.65)
            ub = u + du * vb
            side = rng.choice([-1, 1])
            t.line([(ub, vb), (ub + side * rng.uniform(0.06, 0.12), vb - rng.uniform(0.08, 0.16))],
                   mix(light, col, 0.35), rng.uniform(1.2, 1.8))
    # cattail seed heads on some stalks
    for cu, cv in ((0.22, 0.26), (0.48, 0.18), (0.70, 0.30), (0.86, 0.22), (0.36, 0.42)):
        t.ell(cu, cv, 0.032, 0.075, mix(WOOD_D, col, 0.30))
        t.ell(cu - 0.006, cv - 0.020, 0.014, 0.036, mix(WOOD_D, WOOD_L, 0.40))
        t.line([(cu, cv + 0.07), (cu + 0.01, cv + 0.20)], col, 1.5)
    t.blobs(deep, 10, 0.04, 0.84, 0.96, 0.99, 0.026)
    t.blobs(mix(dark, REED, 0.40), 8, 0.06, 0.58, 0.94, 0.82, 0.024)
    t.hatch(0.04, 0.04, 0.96, 0.24, mix(light, (234, 232, 178), 0.28), 10, 0.10, -0.6, 1.25)
    t.hatch(0.04, 0.78, 0.96, 0.98, deep, 12, 0.11, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.64, mix(col, dark, 0.45), 8, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 5, 1.5)


def paint_moss(t, col, rng):
    light = mix(col, REED_L, 0.55)
    dark = mix(col, MOSS_D, 0.62)
    deep = mix(MOSS_D, (20, 28, 14), 0.45)
    bands_v(t, col, rng, light, dark)
    # lumpy moss clusters in three greens
    for _ in range(26):
        cu = rng.uniform(0.08, 0.92)
        cv = rng.uniform(0.10, 0.92)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.65))
        t.ell(cu, cv, rng.uniform(0.05, 0.11), rng.uniform(0.04, 0.09), c)
    for _ in range(60):
        cu = rng.uniform(0.04, 0.96)
        cv = rng.uniform(0.04, 0.96)
        c = rng.choice([light, mix(col, light, 0.35), col, mix(col, dark, 0.45), dark])
        t.ell(cu, cv, rng.uniform(0.016, 0.040), rng.uniform(0.012, 0.028), c)
    # dark damp base and bright top clumps
    t.poly([(0.0, 0.80), (0.26, 0.86), (0.52, 0.82), (0.78, 0.87), (1.0, 0.82), (1.0, 1.0), (0.0, 1.0)], dark)
    t.blobs(deep, 10, 0.04, 0.84, 0.96, 0.99, 0.032)
    t.blobs(mix(light, (212, 216, 156), 0.35), 9, 0.06, 0.05, 0.94, 0.28, 0.026)
    # tiny sporophyte stems
    for _ in range(10):
        u = rng.uniform(0.08, 0.92)
        v = rng.uniform(0.20, 0.76)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v - rng.uniform(0.05, 0.10))], mix(light, (222, 220, 170), 0.30), 1.2)
    t.hatch(0.04, 0.04, 0.96, 0.26, mix(light, (234, 240, 184), 0.28), 10, 0.10, -0.6, 1.25)
    t.hatch(0.04, 0.76, 0.96, 0.98, deep, 13, 0.11, -0.7, 1.35)
    t.hatch(0.10, 0.36, 0.90, 0.62, mix(col, dark, 0.50), 8, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.5), 5, 1.5)


D = {
    "Foundation": paint_foundation, "Cabin_Body": paint_body, "Main_Roof": paint_main_roof,
    "Chimney": paint_chimney, "Porch_Deck": paint_deck, "Porch_Step": paint_step,
    "Porch_Post_L": paint_post, "Porch_Post_R": paint_post, "Porch_Beam": paint_beam,
    "Porch_Roof": paint_porch_roof, "Door_Slab": paint_door, "Door_Threshold": paint_threshold,
    "Door_Knob": paint_knob, "Win_Front_L": paint_win_front_l, "Win_Front_R": paint_win_front_r,
    "Win_Side_R": paint_win_side_r, "Paddle": paint_paddle, "Firewood": paint_firewood,
    "RainBarrel": paint_rainbarrel, "FishingNet": paint_net, "Reeds": paint_reeds,
    "Moss": paint_moss,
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
    rng = random.Random(0x1A4E5C)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 22, len(rects)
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
