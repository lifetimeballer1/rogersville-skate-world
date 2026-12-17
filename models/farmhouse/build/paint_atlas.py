"""# fixpass1-farmhouse-atlas
Hand-painted 1024 px atlas for farmhouse (system Python + PIL).

20 tiles: House_Body, Roof 256 px; Door, Win_Lower_L, Win_Lower_R, Win_Upper_L,
Win_Upper_R, Porch_Roof 192 px; Foundation, Chimney, Porch_Deck, Kudzu 160 px;
Win_Side_L, Win_Side_R, Porch_Rail, Porch_Steps 128 px; Porch_Post_1..4 64 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec: stone base #8C7A64 + #6A5A4A; white clapboard #D6C3A3 +
#A8946F peeling + #E8E1CF; tin roof #8B939C + #A6512A rust + #6E3320; stone
chimney #7A756C + #56606A + #5A7830 moss; porch deck #907060 + #6A5040; porch
roof tin #8B939C + #A6512A; posts #6A5040; rail #907060 + #6A5040 (broken sag
painted); steps #907060; door #6A5040 + #43332A panels + #56606A handle;
boarded lower windows #6A5040 boards + #6E7048 shutters + #D6C3A3 trim; upper
and side windows #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim; kudzu
#5A7830 + #384820 + #7C9648. No lettering, no house numbers, no signs.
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
                   "farmhouse-paint.png")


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

    def dash(self, pts, c, w=1.3, on=0.03, gap=0.025):
        for i in range(len(pts) - 1):
            u0, v0 = pts[i]
            u1, v1 = pts[i + 1]
            du, dv = u1 - u0, v1 - v0
            ln = math.hypot(du, dv)
            if ln < 1e-6:
                continue
            t = 0.0
            while t < ln:
                a = t / ln
                b = min(ln, t + on) / ln
                self.line([(u0 + du * a, v0 + dv * a), (u0 + du * b, v0 + dv * b)], c, w)
                t += on + gap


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


def cracks(t, rng, c, n=2, u0=0.1, u1=0.9, v0=0.2, v1=0.9):
    for _ in range(n):
        u = rng.uniform(u0, u1)
        v = rng.uniform(v0, v1 - 0.15)
        pts = [(u, v)]
        for _k in range(4):
            pts.append((u + rng.uniform(-0.05, 0.05), pts[-1][1] + rng.uniform(0.03, 0.08)))
        t.line(pts, c, 1.2)


def nail(t, cu, cv, deep, light, r=0.012, h=0.018):
    t.ell(cu, cv, r, h, deep)
    t.ell(cu - r * 0.3, cv - h * 0.3, r * 0.45, h * 0.45, light)


CONC = H("#8C7A64")
CONC_D = H("#6A5A4A")
CREAM = H("#D6C3A3")
PEEL = H("#A8946F")
WHITE = H("#E8E1CF")
TIN = H("#8B939C")
RUST = H("#A6512A")
RUST_D = H("#6E3320")
STONE = H("#7A756C")
SLATE = H("#56606A")
MOSS = H("#5A7830")
WOOD_L = H("#907060")
WOOD = H("#6A5040")
WOOD_D = H("#43332A")
OLIVE = H("#6E7048")
GLASS = H("#3B4A5A")
KUDZU = H("#5A7830")
KUDZU_D = H("#384820")
KUDZU_L = H("#7C9648")


def paint_foundation(t, col, rng):
    light = mix(col, (228, 214, 194), 0.42)
    dark = mix(col, CONC_D, 0.62)
    deep = mix(CONC_D, (34, 28, 22), 0.48)
    bands_v(t, col, rng, light, dark)
    # 5 courses of irregular stone blocks (geometry adds stone-course grooves)
    rows = 5
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        t.rect(0.0, v0, 1.0, v1, mix(col, dark if r % 2 else light, 0.14))
        u = 0.0 if r % 2 == 0 else -0.06
        k = 0
        while u < 1.0:
            w = rng.uniform(0.10, 0.20)
            a, b = max(0.0, u), min(1.0, u + w)
            u += w
            k += 1
            if b - a < 0.03:
                continue
            sc = mix(col, light if (r + k) % 2 == 0 else dark, rng.uniform(0.14, 0.30))
            t.rect(a + 0.006, v0 + 0.014, b - 0.006, v1 - 0.014, sc)
            t.rect(a + 0.006, v0 + 0.014, b - 0.006, v0 + 0.014 + (v1 - v0) * 0.24, mix(sc, light, 0.42))
            t.rect(a + 0.006, v1 - 0.014 - (v1 - v0) * 0.18, b - 0.006, v1 - 0.014, mix(sc, dark, 0.40))
            t.line([(a + 0.006, v1 - 0.014), (b - 0.006, v1 - 0.014)], deep, 1.3)
            t.line([(b - 0.006, v0 + 0.014), (b - 0.006, v1 - 0.014)], deep, 1.3)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.5)
    # damp band along the bottom (#6A5A4A) and splash stains
    t.rect(0.0, 0.80, 1.0, 1.0, mix(CONC_D, col, 0.18))
    t.rect(0.0, 0.90, 1.0, 1.0, CONC_D)
    t.rect(0.0, 0.97, 1.0, 1.0, deep)
    t.line([(0.0, 0.80), (1.0, 0.80)], deep, 1.6)
    t.blobs(mix(CONC_D, deep, 0.35), 8, 0.04, 0.78, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.48), 7, 0.04, 0.06, 0.96, 0.36, 0.026)
    cracks(t, rng, deep, 3, 0.06, 0.94, 0.10, 0.86)
    t.hatch(0.03, 0.04, 0.96, 0.22, mix(light, (255, 250, 236), 0.22), 8, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.82, 0.96, 0.98, deep, 11, 0.10, -0.7, 1.3)
    t.wear(light, 4, 1.4)


def paint_body(t, col, rng):
    light = mix(col, WHITE, 0.62)
    dark = mix(col, PEEL, 0.52)
    deep = mix(PEEL, WOOD, 0.48)
    bare = PEEL
    bare_d = mix(PEEL, WOOD_D, 0.45)
    grey = mix(PEEL, SLATE, 0.32)
    bands_v(t, col, rng, light, dark)
    # white clapboard: 24 laps (geometry adds 49 fine grooves)
    rows = 24
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        h = v1 - v0
        rt = mix(col, WHITE if r % 4 in (0, 1) else PEEL, rng.uniform(0.08, 0.20))
        t.rect(0.0, v0, 1.0, v1, rt)
        t.rect(0.0, v0, 1.0, v0 + h * 0.32, mix(rt, WHITE, 0.34))
        t.rect(0.0, v1 - h * 0.16, 1.0, v1, mix(rt, dark, 0.42))
        t.line([(0.0, v1), (1.0, v1)], mix(deep, col, 0.20), 1.3 if r % 4 else 1.6)
        t.line([(0.0, v0 + 0.004), (1.0, v0 + 0.004)], mix(rt, WHITE, 0.50), 0.8)
        # peeling paint showing bare wood (#A8946F) on some laps
        if rng.random() < 0.55:
            for _ in range(rng.randint(1, 2)):
                u = rng.uniform(0.04, 0.86)
                w = rng.uniform(0.05, 0.16) * (1.3 if r > rows * 0.6 else 0.8)
                pc = bare if rng.random() < 0.6 else grey
                t.rect(u, v0 + h * 0.22, min(1.0, u + w), v1 - h * 0.08, pc)
                t.rect(u, v0 + h * 0.22, min(1.0, u + w), v0 + h * 0.42, mix(pc, WHITE, 0.38))
                t.line([(u, v0 + h * 0.22), (u, v1 - h * 0.08)], bare_d, 1.2)
                t.line([(u, v1 - h * 0.08), (min(1.0, u + w), v1 - h * 0.08)], bare_d, 1.1)
    # heavier peeling near the base (v > 0.78) and grime under the porch roof line
    for _ in range(10):
        u = rng.uniform(0.03, 0.93)
        v = rng.uniform(0.80, 0.96)
        t.ell(u, v, rng.uniform(0.02, 0.06), rng.uniform(0.015, 0.032),
              bare if rng.random() < 0.6 else bare_d)
        t.ell(u - 0.008, v - 0.006, 0.016, 0.010, mix(WHITE, col, 0.35))
    # grime streaks running down from the eaves and the porch roof
    for _ in range(8):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.02, 0.20)
        t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 + rng.uniform(0.14, 0.34))],
               mix(col, dark, rng.uniform(0.30, 0.50)), rng.uniform(1.1, 2.1))
    t.rect(0.0, 0.0, 1.0, 0.045, mix(dark, deep, 0.35))
    t.poly([(0, 0.045), (1, 0.045), (1, 0.10), (0, 0.14)], mix(col, dark, 0.34))
    t.blobs(mix(col, light, 0.50), 8, 0.04, 0.07, 0.96, 0.34, 0.026)
    t.blobs(mix(dark, deep, 0.34), 8, 0.04, 0.84, 0.96, 0.99, 0.026)
    cracks(t, rng, deep, 2, 0.08, 0.92, 0.12, 0.88)
    t.hatch(0.02, 0.03, 0.97, 0.18, mix(light, (255, 252, 244), 0.22), 9, 0.09, -0.55, 1.15)
    t.hatch(0.02, 0.86, 0.97, 0.99, deep, 11, 0.10, -0.7, 1.3)
    t.hatch(0.02, 0.40, 0.97, 0.70, mix(dark, deep, 0.40), 7, 0.08, 0.75, 1.0)
    t.wear(mix(col, WHITE, 0.6), 4, 1.4)


def paint_roof(t, col, rng):
    light = mix(col, (220, 230, 238), 0.42)
    dark = mix(col, SLATE, 0.62)
    deep = mix(SLATE, (16, 20, 24), 0.48)
    rust = RUST
    rust_l = mix(RUST, (240, 176, 126), 0.40)
    rust_d = RUST_D
    bands_v(t, col, rng, light, dark)
    # 10 tin panels with standing seams
    ns = 10
    for k in range(ns):
        u0 = k / float(ns)
        u1 = (k + 1) / float(ns)
        if k % 2 == 0:
            t.rect(u0 + 0.006, 0.03, u1 - 0.006, 0.97, mix(col, light, 0.12))
    for k in range(1, ns):
        u = k / float(ns)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.9)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, light, 0.45), 1.0)
        for vv in (0.10, 0.30, 0.50, 0.70, 0.90):
            nail(t, u - 0.016, vv, deep, mix(light, (244, 248, 252), 0.42), 0.008, 0.012)
    # horizontal lap seams
    for vv in (0.33, 0.66):
        t.line([(0.0, vv), (1.0, vv)], deep, 1.7)
        t.line([(0.0, vv + 0.010), (1.0, vv + 0.010)], mix(col, light, 0.40), 1.0)
    # heavy rust along the eaves (v > 0.78), rust patches and streaks
    t.rect(0.0, 0.82, 1.0, 1.0, mix(rust, col, 0.30))
    t.poly([(0, 0.78), (0.18, 0.84), (0.36, 0.80), (0.55, 0.86), (0.74, 0.80), (0.90, 0.85), (1, 0.80),
            (1, 1), (0, 1)], mix(rust, col, 0.12))
    t.rect(0.0, 0.94, 1.0, 1.0, rust_d)
    for _ in range(8):
        cu = rng.uniform(0.05, 0.93)
        cv = rng.uniform(0.62, 0.92)
        ru = rng.uniform(0.04, 0.09)
        t.ell(cu, cv, ru, ru * 0.62, mix(rust, rust_d, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.16, ru * 0.52, ru * 0.30, rust_l)
    for _ in range(12):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.05, 0.60)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.14, 0.34))],
               mix(rust, col, rng.uniform(0.05, 0.40)), rng.uniform(1.2, 2.4))
    for _ in range(5):
        u = rng.uniform(0.04, 0.90)
        v0 = rng.uniform(0.05, 0.30)
        t.ell(u, v0, rng.uniform(0.02, 0.05), rng.uniform(0.012, 0.028), rust_d)
        t.ell(u - 0.01, v0 - 0.006, 0.014, 0.008, rust_l)
    # ridge cap (v < 0.05), dents, weather, hatching
    t.rect(0.0, 0.0, 1.0, 0.05, mix(col, light, 0.30))
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.blobs(mix(dark, deep, 0.38), 8, 0.03, 0.08, 0.96, 0.78, 0.020)
    t.blobs(mix(col, light, 0.48), 7, 0.04, 0.08, 0.96, 0.60, 0.020)
    t.hatch(0.03, 0.06, 0.96, 0.26, mix(light, (244, 250, 254), 0.22), 8, 0.09, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.96, 0.99, deep, 11, 0.10, -0.7, 1.3)
    t.hatch(0.04, 0.56, 0.96, 0.78, rust_d, 6, 0.08, -0.65, 1.05)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_chimney(t, col, rng):
    light = mix(col, (212, 206, 194), 0.42)
    dark = mix(col, SLATE, 0.62)
    deep = mix(SLATE, (18, 22, 26), 0.46)
    moss = MOSS
    moss_d = mix(KUDZU_D, (20, 28, 14), 0.34)
    moss_l = mix(MOSS, (150, 170, 96), 0.42)
    bands_v(t, col, rng, light, dark)
    # 8 courses of chimney stone
    rows = 8
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        t.rect(0.0, v0, 1.0, v1, mix(col, dark if r % 2 else light, 0.14))
        off = 0.5 if r % 2 else 0.0
        for k in range(-1, 2):
            a = max(0.0, k * 0.5 + off + 0.02)
            b = min(1.0, (k + 1) * 0.5 + off - 0.02)
            if b - a < 0.05:
                continue
            sc = mix(col, light if (r + k) % 2 == 0 else dark, rng.uniform(0.14, 0.30))
            t.rect(a, v0 + 0.010, b, v1 - 0.010, sc)
            t.rect(a, v0 + 0.010, b, v0 + 0.010 + (v1 - v0) * 0.26, mix(sc, light, 0.40))
            t.line([(a, v1 - 0.010), (b, v1 - 0.010)], deep, 1.2)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.4)
    # soot dark top band with a cap lip, moss creeping up from the ground
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.rect(0.0, 0.0, 1.0, 0.025, mix(light, (255, 252, 244), 0.28))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.8)
    t.rect(0.0, 0.06, 1.0, 0.15, mix(deep, SLATE, 0.45))
    t.poly([(0, 0.15), (0.3, 0.18), (0.6, 0.15), (0.85, 0.19), (1.0, 0.16), (1, 0.10), (0, 0.10)],
           mix(deep, SLATE, 0.36))
    t.rect(0.0, 0.84, 1.0, 1.0, mix(moss_d, col, 0.30))
    t.rect(0.0, 0.94, 1.0, 1.0, moss_d)
    t.blobs(moss, 12, 0.04, 0.74, 0.96, 0.97, 0.036)
    t.blobs(moss_l, 8, 0.05, 0.76, 0.95, 0.94, 0.026)
    t.blobs(moss_d, 8, 0.05, 0.82, 0.95, 0.98, 0.026)
    for _ in range(5):
        u = rng.uniform(0.06, 0.90)
        t.ell(u, rng.uniform(0.40, 0.72), rng.uniform(0.03, 0.06), rng.uniform(0.02, 0.04), moss)
        t.ell(u - 0.01, rng.uniform(0.42, 0.66), 0.02, 0.012, moss_l)
    t.blobs(mix(dark, deep, 0.36), 7, 0.04, 0.18, 0.96, 0.78, 0.024)
    t.blobs(mix(col, light, 0.46), 6, 0.04, 0.18, 0.96, 0.56, 0.024)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.20, 0.80)
    t.hatch(0.03, 0.18, 0.96, 0.36, mix(light, (255, 250, 236), 0.20), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.86, 0.96, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.wear(light, 4, 1.4)


def paint_porch_deck(t, col, rng):
    light = mix(col, (238, 208, 170), 0.42)
    dark = mix(col, WOOD, 0.62)
    deep = mix(WOOD, (18, 12, 8), 0.46)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 10)
    # 14 deck boards running along z: seams across u
    nb = 14
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.006, 0.0), (u + 0.006, 1.0)], mix(col, light, 0.30), 0.9)
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        if k % 2 == 0:
            t.rect(u0 + 0.006, 0.03, u1 - 0.006, 0.97, mix(col, light, 0.14))
        nail(t, u0 + 0.028, 0.16, deep, mix(TIN, (232, 238, 244), 0.42), 0.010, 0.016)
        nail(t, u0 + 0.028, 0.84, deep, mix(TIN, (232, 238, 244), 0.42), 0.010, 0.016)
    # worn path toward the door (u ~0.56), rim shadow at the back edge, scuffs
    t.ell(0.56, 0.52, 0.13, 0.34, mix(col, light, 0.32))
    t.ell(0.56, 0.52, 0.08, 0.22, mix(col, light, 0.50))
    t.blobs(mix(col, light, 0.50), 7, 0.48, 0.20, 0.64, 0.82, 0.026)
    t.rect(0.0, 0.0, 1.0, 0.045, light)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(dark, deep, 0.40))
    t.line([(0.0, 0.045), (1.0, 0.045)], deep, 1.4)
    t.line([(0.0, 0.93), (1.0, 0.93)], deep, 1.5)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.64, 0.96, 0.98, 0.026)
    t.blobs(mix(col, light, 0.46), 6, 0.04, 0.06, 0.96, 0.26, 0.024)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.10, 0.90)
    t.hatch(0.03, 0.05, 0.96, 0.22, mix(light, (255, 248, 232), 0.22), 8, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.82, 0.96, 0.99, deep, 10, 0.10, -0.7, 1.25)
    t.wear(light, 4, 1.4)


def paint_porch_roof(t, col, rng):
    light = mix(col, (220, 230, 238), 0.42)
    dark = mix(col, SLATE, 0.62)
    deep = mix(SLATE, (16, 20, 24), 0.48)
    rust = RUST
    rust_l = mix(RUST, (240, 176, 126), 0.40)
    rust_d = RUST_D
    bands_v(t, col, rng, light, dark)
    # ribs across the slope (the geometry adds 16 more) and panel joints along u
    for k in range(1, 8):
        v = k / 8.0
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.42), 1.0)
    for k in range(1, 5):
        u = k / 5.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.5)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.36), 0.9)
        for vv in (0.06, 0.25, 0.50, 0.75):
            nail(t, u - 0.014, vv, deep, mix(light, (244, 248, 252), 0.42), 0.010, 0.014)
    # sag shading band across the middle, rust at the front eave (v < 0.16) and streaks
    t.rect(0.0, 0.34, 1.0, 0.64, mix(col, dark, 0.28))
    t.rect(0.0, 0.44, 1.0, 0.54, mix(col, light, 0.20))
    t.rect(0.0, 0.0, 1.0, 0.12, mix(rust, col, 0.26))
    t.poly([(0, 0.10), (0.15, 0.17), (0.34, 0.12), (0.55, 0.19), (0.72, 0.13), (0.90, 0.18), (1, 0.12),
            (1, 0), (0, 0)], mix(rust, col, 0.10))
    t.rect(0.0, 0.0, 1.0, 0.035, rust_d)
    for _ in range(7):
        cu = rng.uniform(0.05, 0.93)
        cv = rng.uniform(0.05, 0.30)
        ru = rng.uniform(0.04, 0.08)
        t.ell(cu, cv, ru, ru * 0.6, mix(rust, rust_d, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.2, ru * 0.5, ru * 0.3, rust_l)
    for _ in range(10):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.02, 0.50)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.10, 0.28))],
               mix(rust, col, rng.uniform(0.08, 0.40)), rng.uniform(1.2, 2.2))
    # wall edge shadow (v ~1), blisters, hatching
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.42))
    t.line([(0.0, 0.92), (1.0, 0.92)], deep, 1.6)
    t.blobs(mix(dark, deep, 0.38), 8, 0.03, 0.14, 0.96, 0.86, 0.022)
    t.blobs(mix(col, light, 0.48), 6, 0.04, 0.14, 0.96, 0.80, 0.020)
    t.hatch(0.03, 0.16, 0.96, 0.40, mix(light, (244, 250, 254), 0.22), 8, 0.09, -0.55, 1.1)
    t.hatch(0.03, 0.60, 0.96, 0.96, deep, 10, 0.10, -0.7, 1.25)
    t.hatch(0.04, 0.02, 0.96, 0.16, rust_d, 6, 0.08, -0.6, 1.05)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_post(t, col, rng):
    light = mix(col, (210, 174, 136), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    grey = mix(col, SLATE, 0.34)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 10)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.26))
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.5)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.5)
    t.rect(0.0, 0.0, 0.08, 1.0, mix(col, dark, 0.30))
    t.rect(0.92, 0.0, 1.0, 1.0, mix(col, dark, 0.38))
    # weathered grey streaks and checks
    for _ in range(4):
        u = rng.uniform(0.14, 0.84)
        v0 = rng.uniform(0.12, 0.50)
        t.line([(u, v0), (u + rng.uniform(-0.02, 0.02), v0 + rng.uniform(0.18, 0.34))], grey, 1.4)
    cracks(t, rng, deep, 1, 0.16, 0.84, 0.15, 0.85)
    t.blobs(mix(dark, deep, 0.36), 5, 0.04, 0.76, 0.96, 0.98, 0.040)
    t.blobs(mix(col, light, 0.46), 5, 0.04, 0.12, 0.96, 0.50, 0.040)
    t.hatch(0.06, 0.10, 0.60, 0.44, mix(light, (255, 246, 230), 0.22), 6, 0.10, -0.55, 1.15)
    t.hatch(0.40, 0.56, 0.94, 0.94, deep, 8, 0.11, -0.7, 1.25)
    t.wear(light, 3, 1.5)


def paint_rail(t, col, rng):
    light = mix(col, (238, 208, 170), 0.42)
    dark = mix(col, WOOD, 0.62)
    deep = mix(WOOD, (16, 10, 8), 0.48)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 12)
    # top highlight and bottom shadow along the rail
    t.rect(0.0, 0.0, 1.0, 0.16, mix(col, light, 0.34))
    t.rect(0.0, 0.80, 1.0, 1.0, mix(dark, deep, 0.30))
    t.line([(0.0, 0.16), (1.0, 0.16)], deep, 1.4)
    # post joints with nails (post centres at u 0, 0.32, 0.68, 1.0)
    for u in (0.02, 0.32, 0.68, 0.98):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)
        nail(t, u + 0.018, 0.34, deep, mix(TIN, (232, 238, 244), 0.42), 0.010, 0.016)
        nail(t, u + 0.018, 0.66, deep, mix(TIN, (232, 238, 244), 0.42), 0.010, 0.016)
    # the broken gap (painted sag): jagged dark break around u 0.44..0.56
    t.poly([(0.435, 0.0), (0.50, 0.0), (0.515, 0.22), (0.475, 0.40), (0.535, 0.58), (0.49, 0.78),
            (0.505, 1.0), (0.440, 1.0), (0.452, 0.76), (0.415, 0.56), (0.46, 0.38), (0.428, 0.20)], deep)
    t.poly([(0.50, 0.0), (0.552, 0.0), (0.538, 0.26), (0.565, 0.46), (0.520, 0.60), (0.548, 0.82),
            (0.532, 1.0), (0.505, 1.0), (0.49, 0.78), (0.535, 0.58), (0.475, 0.40), (0.515, 0.22)],
           mix(dark, deep, 0.35))
    # splinters at the broken ends
    for (u0, v0, du, dv) in ((0.435, 0.20, -0.035, -0.10), (0.448, 0.76, 0.04, 0.08), (0.552, 0.30, 0.035, 0.12),
                             (0.540, 0.62, -0.03, 0.10)):
        t.line([(u0, v0), (u0 + du, v0 + dv)], mix(light, (255, 244, 224), 0.30), 1.8)
    # a second small split near u 0.62 and dirt at the bottom
    t.line([(0.615, 0.20), (0.625, 0.46), (0.610, 0.64)], deep, 1.5)
    t.blobs(mix(dark, deep, 0.34), 8, 0.03, 0.82, 0.97, 0.99, 0.022)
    t.blobs(mix(col, light, 0.48), 8, 0.03, 0.04, 0.97, 0.34, 0.022)
    t.blobs(mix(dark, deep, 0.32), 5, 0.06, 0.40, 0.40, 0.66, 0.020)
    cracks(t, rng, deep, 3, 0.06, 0.94, 0.10, 0.90)
    t.hatch(0.03, 0.04, 0.97, 0.26, mix(light, (255, 248, 232), 0.22), 8, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.97, 0.98, deep, 10, 0.10, -0.7, 1.25)
    t.hatch(0.56, 0.14, 0.80, 0.60, deep, 5, 0.08, -0.65, 1.1)
    t.wear(light, 4, 1.4)


def paint_steps(t, col, rng):
    light = mix(col, (238, 208, 170), 0.42)
    dark = mix(col, WOOD, 0.62)
    deep = mix(WOOD, (18, 12, 8), 0.46)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 9)
    # two tread boards with a seam across the middle
    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 1.8)
    t.line([(0.0, 0.515), (1.0, 0.515)], mix(col, light, 0.32), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.11, light)
    t.line([(0.0, 0.11), (1.0, 0.11)], deep, 1.5)
    t.line([(0.0, 0.56), (1.0, 0.56)], deep, 1.5)
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.36))
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.5)
    for u in (0.12, 0.88):
        nail(t, u, 0.28, deep, mix(TIN, (232, 238, 244), 0.42), 0.012, 0.018)
        nail(t, u, 0.72, deep, mix(TIN, (232, 238, 244), 0.42), 0.012, 0.018)
    # worn centre where feet land and split ends
    t.ell(0.48, 0.50, 0.24, 0.30, mix(col, light, 0.30))
    t.blobs(mix(col, light, 0.50), 6, 0.30, 0.30, 0.66, 0.70, 0.028)
    t.ell(0.30, 0.50, 0.06, 0.03, deep)
    t.ell(0.64, 0.52, 0.05, 0.025, deep)
    t.blobs(mix(dark, deep, 0.36), 6, 0.04, 0.86, 0.96, 0.99, 0.028)
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.12, 0.86)
    t.hatch(0.03, 0.03, 0.96, 0.22, mix(light, (255, 248, 232), 0.22), 7, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.84, 0.96, 0.98, deep, 8, 0.10, -0.7, 1.25)
    t.wear(light, 3, 1.4)


def paint_door(t, col, rng):
    light = mix(col, (204, 168, 130), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    pn = WOOD_D
    pn_l = mix(WOOD_D, WOOD_L, 0.42)
    pn_d = mix(WOOD_D, (12, 8, 6), 0.46)
    hd = SLATE
    hd_l = mix(TIN, (230, 238, 244), 0.42)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    # two recessed panels (#43332A) with bevel lines
    for (v0, v1) in ((0.12, 0.44), (0.56, 0.88)):
        u0, u1 = 0.18, 0.82
        h = v1 - v0
        t.rect(u0, v0, u1, v1, pn)
        t.rect(u0, v0, u1, v0 + h * 0.28, mix(pn, pn_l, 0.46))
        t.rect(u0, v1 - h * 0.24, u1, v1, pn_d)
        t.rect(u0 + 0.05, v0 + 0.022, u1 - 0.05, v1 - 0.022, mix(pn, pn_d, 0.26))
        t.rect(u0 + 0.05, v0 + 0.022, u1 - 0.05, v0 + h * 0.26, mix(pn, pn_l, 0.38))
        for (a, b) in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
            t.line([a, b], deep, 1.8)
        t.line([(u0 + 0.05, v0 + 0.022), (u1 - 0.05, v0 + 0.022)], pn_l, 1.2)
        t.line([(u0 + 0.05, v0 + 0.022), (u0 + 0.05, v1 - 0.022)], pn_l, 1.1)
        t.line([(u1 - 0.05, v0 + 0.022), (u1 - 0.05, v1 - 0.022)], deep, 1.2)
        t.line([(u0 + 0.05, v1 - 0.022), (u1 - 0.05, v1 - 0.022)], deep, 1.2)
        for _ in range(3):
            uu = rng.uniform(0.26, 0.52)
            vv = rng.uniform(v0 + 0.05, v1 - 0.05)
            t.line([(uu, vv), (uu + rng.uniform(0.08, 0.18), vv + rng.uniform(-0.015, 0.015))],
                   mix(pn_d, pn, rng.uniform(0.2, 0.5)), 1.0)
        t.hatch(u0 + 0.06, v1 - h * 0.30, u1 - 0.06, v1 - 0.03, deep, 5, 0.07, -0.7, 1.1)
        t.hatch(u0 + 0.06, v0 + 0.04, u1 - 0.06, v0 + h * 0.24, mix(pn_l, (240, 200, 170), 0.30), 4, 0.07, -0.5, 1.0)
    # frame stiles and rails
    t.rect(0.0, 0.0, 0.045, 1.0, mix(col, dark, 0.32))
    t.rect(0.955, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    t.rect(0.0, 0.0, 1.0, 0.045, mix(col, light, 0.26))
    t.rect(0.0, 0.955, 1.0, 1.0, deep)
    t.rect(0.0, 0.45, 1.0, 0.55, mix(col, dark, 0.20))
    t.line([(0.0, 0.45), (1.0, 0.45)], deep, 1.5)
    t.line([(0.0, 0.55), (1.0, 0.55)], deep, 1.5)
    # hinges on the left edge and the handle plate (#56606A paint) on the right
    for vv in (0.18, 0.74):
        t.rect(0.0, vv, 0.15, vv + 0.06, hd)
        t.rect(0.0, vv, 0.15, vv + 0.016, hd_l)
        t.line([(0.0, vv), (0.15, vv)], deep, 1.4)
        t.line([(0.0, vv + 0.06), (0.15, vv + 0.06)], deep, 1.4)
        nail(t, 0.05, vv + 0.03, deep, hd_l, 0.013, 0.018)
        nail(t, 0.11, vv + 0.03, deep, hd_l, 0.013, 0.018)
        t.hatch(0.02, vv + 0.020, 0.14, vv + 0.056, deep, 3, 0.05, -0.5, 1.0)
    t.rect(0.855, 0.44, 0.935, 0.56, hd)
    t.rect(0.855, 0.44, 0.935, 0.464, hd_l)
    t.rect(0.855, 0.52, 0.935, 0.56, mix(hd, deep, 0.35))
    t.line([(0.855, 0.44), (0.935, 0.44)], deep, 1.4)
    t.line([(0.855, 0.56), (0.935, 0.56)], deep, 1.4)
    t.ell(0.895, 0.50, 0.022, 0.032, deep)
    t.ell(0.889, 0.492, 0.010, 0.015, hd_l)
    # scuffs, damp bottom, peeling flakes and hatching
    t.blobs(mix(dark, deep, 0.36), 6, 0.03, 0.88, 0.96, 0.985, 0.022)
    t.blobs(mix(col, light, 0.46), 6, 0.03, 0.06, 0.14, 0.88, 0.020)
    t.rect(0.0, 0.0, 1.0, 0.02, deep)
    t.hatch(0.02, 0.04, 0.12, 0.90, deep, 7, 0.09, -0.8, 1.15)
    t.hatch(0.88, 0.04, 0.98, 0.90, deep, 6, 0.09, -0.8, 1.15)
    t.hatch(0.18, 0.92, 0.82, 0.99, deep, 6, 0.08, -0.6, 1.15)
    t.hatch(0.18, 0.03, 0.82, 0.08, mix(light, (255, 246, 230), 0.22), 5, 0.08, -0.5, 1.1)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def _shutter(t, u0, u1, v0, v1, rng, light, dark, deep):
    t.rect(u0, v0, u1, v1, OLIVE)
    h = v1 - v0
    w = u1 - u0
    t.rect(u0, v0, u1, v0 + h * 0.20, mix(OLIVE, (166, 170, 108), 0.42))
    t.rect(u0, v1 - h * 0.18, u1, v1, mix(OLIVE, KUDZU_D, 0.52))
    # louver slats
    ns = 12
    for k in range(ns):
        vv = v0 + h * (k + 0.5) / ns
        t.line([(u0 + 0.012, vv), (u1 - 0.012, vv)], dark, 1.2)
        t.line([(u0 + 0.012, vv + 0.010), (u1 - 0.012, vv + 0.010)], mix(OLIVE, (176, 180, 116), 0.40), 0.9)
    # frame and mid rail
    t.line([(u0, v0), (u0, v1)], deep, 1.6)
    t.line([(u1, v0), (u1, v1)], deep, 1.6)
    t.line([(u0, v0), (u1, v0)], deep, 1.6)
    t.line([(u0, v1), (u1, v1)], deep, 1.6)
    vm = (v0 + v1) * 0.5
    t.rect(u0, vm - 0.016, u1, vm + 0.016, mix(OLIVE, (150, 154, 96), 0.30))
    t.line([(u0, vm - 0.016), (u1, vm - 0.016)], deep, 1.3)
    t.line([(u0, vm + 0.016), (u1, vm + 0.016)], deep, 1.3)
    t.rect(u0 + w * 0.22, v0 + 0.018, u0 + w * 0.78, v0 + 0.045, mix(OLIVE, (166, 170, 108), 0.36))
    # peeling flakes and hinge dots
    t.blobs(mix(OLIVE, dark, 0.55), 3, u0 + 0.01, v0 + 0.04, u1 - 0.01, v1 - 0.04, 0.018)
    t.blobs(light, 2, u0 + 0.01, v0 + 0.04, u1 - 0.01, v0 + h * 0.36, 0.014)
    for vv in (v0 + h * 0.16, v0 + h * 0.84):
        t.ell(u1 - 0.014, vv, 0.008, 0.014, deep)
        t.ell(u1 - 0.016, vv - 0.004, 0.004, 0.007, light)
    t.hatch(u0 + 0.01, v1 - h * 0.30, u1 - 0.01, v1 - 0.02, deep, 4, 0.05, -0.7, 1.0)


def _trim_frame(t, rng, deep, f_light, f_dark):
    # cream trim frame border
    t.rect(0.0, 0.0, 1.0, 0.055, CREAM)
    t.rect(0.0, 0.945, 1.0, 1.0, CREAM)
    t.rect(0.0, 0.0, 0.05, 1.0, CREAM)
    t.rect(0.95, 0.0, 1.0, 1.0, CREAM)
    t.rect(0.0, 0.0, 1.0, 0.025, f_light)
    t.rect(0.0, 0.0, 0.025, 1.0, f_light)
    t.rect(0.0, 0.975, 1.0, 1.0, f_dark)
    t.rect(0.975, 0.0, 1.0, 1.0, f_dark)
    t.line([(0.05, 0.055), (0.95, 0.055)], deep, 1.5)
    t.line([(0.05, 0.945), (0.95, 0.945)], deep, 1.5)
    t.line([(0.05, 0.055), (0.05, 0.945)], deep, 1.5)
    t.line([(0.95, 0.055), (0.95, 0.945)], deep, 1.5)


def paint_win_lower(t, col, rng):
    light = mix(col, (206, 170, 132), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    f_light = mix(CREAM, (252, 246, 232), 0.42)
    f_dark = mix(CREAM, PEEL, 0.50)
    f_deep = mix(PEEL, (52, 42, 30), 0.48)
    hole = mix(WOOD_D, (10, 8, 6), 0.55)
    bands_v(t, col, rng, light, dark)
    # dark window opening behind the boards
    t.rect(0.05, 0.055, 0.95, 0.945, hole)
    # four weathered boards nailed across the opening (#6A5040)
    boards = [(0.12, 0.28), (0.36, 0.50), (0.58, 0.72), (0.78, 0.90)]
    for bi, (v0, v1) in enumerate(boards):
        u0 = 0.055 + (0.02 if bi == 1 else 0.0)
        u1 = 0.945 - (0.015 if bi == 3 else 0.0)
        bc = mix(WOOD, light if bi % 2 == 0 else dark, rng.uniform(0.16, 0.30))
        t.rect(u0, v0, u1, v1, bc)
        t.rect(u0, v0, u1, v0 + (v1 - v0) * 0.30, mix(bc, light, 0.40))
        t.rect(u0, v1 - (v1 - v0) * 0.20, u1, v1, mix(bc, dark, 0.42))
        t.line([(u0, v1), (u1, v1)], deep, 1.7)
        t.line([(u0, v0), (u1, v0)], deep, 1.5)
        grain_h(t, mix(bc, dark, 0.10), mix(bc, light, 0.4), deep, rng, 3)
        for cu in (u0 + 0.05, 0.5, u1 - 0.05):
            nail(t, cu, (v0 + v1) * 0.5, deep, mix(TIN, (232, 238, 244), 0.42), 0.009, 0.013)
        if bi == 2:
            # split in the third board with a splintered end
            t.line([(0.30, v0 + 0.02), (0.42, (v0 + v1) * 0.5), (0.56, v1 - 0.02)], deep, 1.4)
            t.poly([(0.86, v0), (0.945, v0), (0.945, v0 + 0.02), (0.90, (v0 + v1) * 0.5), (0.88, v1),
                    (0.84, v1)], hole)
    # peeling olive flakes on some board edges and dirty gap shadows
    t.blobs(OLIVE, 4, 0.08, 0.20, 0.90, 0.86, 0.018)
    t.blobs(mix(hole, SLATE, 0.30), 4, 0.08, 0.28, 0.92, 0.80, 0.014)
    # faded green shutters (#6E7048) either side
    _shutter(t, 0.058, 0.26, 0.06, 0.94, rng, light, dark, f_deep)
    _shutter(t, 0.74, 0.942, 0.06, 0.94, rng, light, dark, f_deep)
    # cream trim frame (#D6C3A3) on top
    _trim_frame(t, rng, f_deep, f_light, f_dark)
    # grime under the sill, hatch, wear
    t.rect(0.06, 0.925, 0.94, 0.945, mix(f_dark, f_deep, 0.35))
    t.blobs(mix(f_dark, f_deep, 0.40), 6, 0.08, 0.88, 0.92, 0.99, 0.020)
    t.hatch(0.02, 0.02, 0.98, 0.09, f_deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.02, 0.90, 0.98, 0.99, f_deep, 8, 0.08, -0.7, 1.15)
    t.hatch(0.07, 0.14, 0.25, 0.92, deep, 6, 0.07, -0.8, 1.05)
    t.hatch(0.75, 0.14, 0.93, 0.92, deep, 6, 0.07, -0.8, 1.05)
    t.wear(f_light, 3, 1.3)


def paint_win_upper(t, col, rng):
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(frame, PEEL, 0.50)
    f_deep = mix(PEEL, (52, 42, 30), 0.48)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    gdeep = mix(GLASS, (10, 14, 20), 0.55)
    bands_v(t, frame, rng, f_light, f_dark)
    # glass area between the shutters and trim
    u0, u1, v0, v1 = 0.29, 0.71, 0.10, 0.90
    vm = 0.50
    for (a0, b0, a1, b1) in ((u0, v0, u1, vm - 0.02), (u0, vm + 0.02, u1, v1)):
        t.rect(a0, b0, a1, b1, col)
        h = b1 - b0
        t.rect(a0, b0, a1, b0 + h * 0.30, gl)
        t.rect(a0, b0 + h * 0.66, a1, b1, gd)
        t.line([(a0 + 0.03, b1 - h * 0.12), (a0 + 0.13, b0 + h * 0.14)], mix(GLASS, (176, 196, 210), 0.45), 1.6)
        t.line([(a0 + 0.16, b1 - h * 0.12), (a0 + 0.23, b0 + h * 0.14)], mix(GLASS, (160, 180, 196), 0.35), 1.1)
        t.hatch(a0 + 0.02, b0 + h * 0.68, a1 - 0.02, b1 - 0.008, gdeep, 4, 0.07, -0.85, 1.1)
        t.hatch(a0 + 0.02, b0 + 0.008, a1 - 0.02, b0 + h * 0.24, mix(gl, (210, 224, 234), 0.30), 2, 0.06, -0.6, 1.0)
        t.line([(a0, b0), (a1, b0)], f_deep, 1.4)
        t.line([(a0, b1), (a1, b1)], f_deep, 1.4)
        t.line([(a0, b0), (a0, b1)], f_deep, 1.4)
        t.line([(a1, b0), (a1, b1)], f_deep, 1.4)
    # center vertical muntin and sash rails
    t.rect(0.48, v0, 0.52, v1, frame)
    t.line([(0.48, v0), (0.48, v1)], f_deep, 1.4)
    t.line([(0.52, v0), (0.52, v1)], f_deep, 1.4)
    t.line([(0.485, v0), (0.485, v1)], f_light, 0.9)
    t.rect(0.26, vm - 0.025, 0.74, vm + 0.025, frame)
    t.rect(0.26, vm - 0.025, 0.74, vm - 0.005, f_light)
    t.line([(0.26, vm - 0.025), (0.74, vm - 0.025)], f_deep, 1.5)
    t.line([(0.26, vm + 0.025), (0.74, vm + 0.025)], f_deep, 1.5)
    # crack in the lower-left pane
    t.line([(0.33, 0.68), (0.40, 0.72), (0.44, 0.66), (0.50, 0.70)], mix(gl, (206, 220, 230), 0.45), 1.2)
    # faded green shutters either side
    _shutter(t, 0.058, 0.26, 0.065, 0.935, rng, f_light, f_dark, f_deep)
    _shutter(t, 0.74, 0.942, 0.065, 0.935, rng, f_light, f_dark, f_deep)
    _trim_frame(t, rng, f_deep, f_light, f_dark)
    # soot under the eave, damp sill, dirt, hatching
    for _ in range(3):
        u = rng.uniform(0.30, 0.68)
        t.line([(u, 0.94), (u + rng.uniform(-0.01, 0.01), rng.uniform(1.04, 1.10))], mix(f_dark, GLASS, 0.40), 1.2)
    t.blobs(mix(f_dark, f_deep, 0.40), 6, 0.30, 0.085, 0.70, 0.14, 0.016)
    t.blobs(mix(f_dark, f_deep, 0.40), 6, 0.06, 0.06, 0.94, 0.12, 0.016)
    t.hatch(0.02, 0.02, 0.98, 0.09, f_deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.02, 0.90, 0.98, 0.99, f_deep, 8, 0.08, -0.7, 1.15)
    t.hatch(0.07, 0.14, 0.25, 0.92, f_deep, 6, 0.07, -0.8, 1.05)
    t.hatch(0.75, 0.14, 0.93, 0.92, f_deep, 6, 0.07, -0.8, 1.05)
    t.wear(f_light, 3, 1.3)


def paint_win_side(t, col, rng):
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(frame, PEEL, 0.50)
    f_deep = mix(PEEL, (52, 42, 30), 0.48)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    gdeep = mix(GLASS, (10, 14, 20), 0.55)
    bands_v(t, frame, rng, f_light, f_dark)
    u0, u1, v0, v1 = 0.26, 0.74, 0.09, 0.91
    vm = 0.50
    for (a0, b0, a1, b1) in ((u0, v0, u1, vm - 0.025), (u0, vm + 0.025, u1, v1)):
        t.rect(a0, b0, a1, b1, col)
        h = b1 - b0
        t.rect(a0, b0, a1, b0 + h * 0.30, gl)
        t.rect(a0, b0 + h * 0.66, a1, b1, gd)
        t.line([(a0 + 0.04, b1 - h * 0.12), (a0 + 0.15, b0 + h * 0.14)], mix(GLASS, (176, 196, 210), 0.45), 1.6)
        t.line([(a0 + 0.19, b1 - h * 0.12), (a0 + 0.27, b0 + h * 0.14)], mix(GLASS, (160, 180, 196), 0.35), 1.1)
        t.hatch(a0 + 0.02, b0 + h * 0.68, a1 - 0.02, b1 - 0.008, gdeep, 4, 0.07, -0.85, 1.1)
        t.hatch(a0 + 0.02, b0 + 0.008, a1 - 0.02, b0 + h * 0.24, mix(gl, (210, 224, 234), 0.30), 2, 0.06, -0.6, 1.0)
        t.line([(a0, b0), (a1, b0)], f_deep, 1.4)
        t.line([(a0, b1), (a1, b1)], f_deep, 1.4)
        t.line([(a0, b0), (a0, b1)], f_deep, 1.4)
        t.line([(a1, b0), (a1, b1)], f_deep, 1.4)
    t.rect(0.47, v0, 0.53, v1, frame)
    t.line([(0.47, v0), (0.47, v1)], f_deep, 1.4)
    t.line([(0.53, v0), (0.53, v1)], f_deep, 1.4)
    t.line([(0.478, v0), (0.478, v1)], f_light, 0.9)
    t.rect(0.23, vm - 0.028, 0.77, vm + 0.028, frame)
    t.rect(0.23, vm - 0.028, 0.77, vm - 0.006, f_light)
    t.line([(0.23, vm - 0.028), (0.77, vm - 0.028)], f_deep, 1.5)
    t.line([(0.23, vm + 0.028), (0.77, vm + 0.028)], f_deep, 1.5)
    t.line([(0.34, 0.66), (0.42, 0.72), (0.48, 0.68), (0.56, 0.74)], mix(gl, (206, 220, 230), 0.45), 1.2)
    _shutter(t, 0.045, 0.225, 0.06, 0.94, rng, f_light, f_dark, f_deep)
    _shutter(t, 0.775, 0.955, 0.06, 0.94, rng, f_light, f_dark, f_deep)
    _trim_frame(t, rng, f_deep, f_light, f_dark)
    t.blobs(mix(f_dark, f_deep, 0.40), 6, 0.28, 0.075, 0.72, 0.13, 0.016)
    t.blobs(mix(f_dark, f_deep, 0.40), 6, 0.05, 0.06, 0.95, 0.12, 0.016)
    t.hatch(0.02, 0.02, 0.98, 0.09, f_deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.02, 0.90, 0.98, 0.99, f_deep, 8, 0.08, -0.7, 1.15)
    t.hatch(0.06, 0.14, 0.21, 0.92, f_deep, 5, 0.07, -0.8, 1.05)
    t.hatch(0.79, 0.14, 0.94, 0.92, f_deep, 5, 0.07, -0.8, 1.05)
    t.wear(f_light, 3, 1.3)


def paint_kudzu(t, col, rng):
    light = mix(KUDZU_L, (182, 204, 122), 0.40)
    dark = mix(KUDZU_D, (24, 34, 16), 0.40)
    deep = mix(KUDZU_D, (8, 12, 6), 0.50)
    mid = col
    mid_l = mix(mid, KUDZU_L, 0.45)
    bands_v(t, mid, rng, mix(mid, KUDZU_L, 0.30), dark)
    # deep under-foliage shadows and vine stems
    t.blobs(deep, 16, 0.04, 0.06, 0.96, 0.96, 0.060)
    t.blobs(mix(dark, deep, 0.30), 18, 0.04, 0.06, 0.96, 0.96, 0.050)
    for _ in range(9):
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

    # dense leaf mass: dark layer, mid layer, light highlights on top
    for layer, n, rr in ((0, 60, 0.055), (1, 70, 0.050), (2, 46, 0.044)):
        for _ in range(n):
            cu = rng.uniform(0.05, 0.95)
            cv = rng.uniform(0.04, 0.95)
            ru = rr * rng.uniform(0.7, 1.35)
            rv = ru * rng.uniform(0.75, 1.0)
            ang = rng.uniform(0.0, 1.2)
            if layer == 0:
                leaf(cu, cv, ru, rv, dark if rng.random() < 0.6 else mix(mid, dark, 0.55), ang)
            elif layer == 1:
                cc = mid if rng.random() < 0.6 else mix(mid, KUDZU_L, 0.45)
                leaf(cu, cv, ru, rv, cc, ang)
                if rng.random() < 0.45:
                    t.line([(cu, cv), (cu + ru * 0.9 * math.cos(ang - 0.5), cv + rv * 0.9 * math.sin(ang - 0.5))],
                           deep, 1.0)
            else:
                cc = light if rng.random() < 0.5 else mid_l
                leaf(cu, cv, ru * 0.85, rv * 0.85, cc, ang)
                if rng.random() < 0.30:
                    t.line([(cu, cv), (cu - ru * 0.8, cv - rv * 0.8)], deep, 1.0)
    # trailing runners hanging down the base and dark crevice hatch
    for _ in range(8):
        u = rng.uniform(0.08, 0.92)
        v0 = rng.uniform(0.72, 0.90)
        pts = [(u, v0), (u + rng.uniform(-0.04, 0.04), min(0.99, v0 + rng.uniform(0.06, 0.14)))]
        t.line(pts, mix(WOOD_D, dark, 0.30), 1.6)
        leaf(pts[-1][0], pts[-1][1], 0.042, 0.034, mid_l if rng.random() < 0.5 else mid)
    # ground shadow at the bottom, a few bare stems, hatching on the dark step
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.poly([(0, 0.90), (1, 0.90), (1, 0.97), (0, 0.97)], mix(deep, dark, 0.35))
    t.blobs(mix(deep, dark, 0.30), 10, 0.04, 0.86, 0.96, 0.99, 0.036)
    t.blobs(light, 10, 0.05, 0.06, 0.95, 0.54, 0.036)
    t.hatch(0.03, 0.68, 0.97, 0.97, deep, 16, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.06, 0.97, 0.34, mix(light, (224, 240, 180), 0.24), 10, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.30, 0.97, 0.70, deep, 9, 0.08, 0.75, 1.05)
    t.wear(light, 4, 1.4)


D = {
    "Foundation": paint_foundation, "House_Body": paint_body, "Roof": paint_roof,
    "Chimney": paint_chimney, "Porch_Deck": paint_porch_deck, "Porch_Roof": paint_porch_roof,
    "Porch_Post_1": paint_post, "Porch_Post_2": paint_post, "Porch_Post_3": paint_post,
    "Porch_Post_4": paint_post, "Porch_Rail": paint_rail, "Porch_Steps": paint_steps,
    "Door": paint_door, "Win_Lower_L": paint_win_lower, "Win_Lower_R": paint_win_lower,
    "Win_Upper_L": paint_win_upper, "Win_Upper_R": paint_win_upper,
    "Win_Side_L": paint_win_side, "Win_Side_R": paint_win_side, "Kudzu": paint_kudzu,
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
    rng = random.Random(0xFA4B0C12)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 20, len(rects)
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
