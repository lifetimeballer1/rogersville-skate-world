# LB9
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
def bands3(t, cl, cm, cd):
    t.rect(0.0, 0.0, 0.34, 1.0, cl)
    t.rect(0.34, 0.0, 0.66, 1.0, cm)
    t.rect(0.66, 0.0, 1.0, 1.0, cd)


def fasten(t, pts, deep, hi):
    for u, v in pts:
        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)
        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)


def paint_ground(t, col, rng):
    # LB8/LB9-GROUND: 3 clean bands, 6x8 panel tone variation, no inset fill,
    # joint grid on top; corner, border and 4 interior joint weed clumps; fasteners.
    light = mix(col, (240, 238, 228), 0.46)
    dark = mix(col, STONE_D, 0.52)
    deep = mix(STONE_D, (26, 22, 18), 0.46)
    stone_l = mix(STONE, (226, 214, 190), 0.42)
    bands3(t, light, col, dark)
    for r in range(6):
        v0 = r / 6.0
        v1 = (r + 1) / 6.0
        for c in range(8):
            u0 = c / 8.0
            u1 = (c + 1) / 8.0
            tone = 0.06 + 0.06 * ((r * 5 + c * 3) % 4)
            pc = mix(dark if r >= 4 else (col if r >= 1 else light), col if r >= 4 else dark, tone)
            t.rect(u0 + 0.004, v0 + 0.004, u1 - 0.004, v1 - 0.004, pc)
    # LB9: inset fill removed; the 6x8 panel tone variation stays visible
    for k in range(1, 8):
        u = k / 8.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.004, 0.0), (u + 0.004, 1.0)], mix(col, light, 0.36), 0.9)
    for k in range(1, 6):
        v = k / 6.0
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(col, light, 0.36), 0.9)
    # LB9: 4 interior weed clumps at joint crossings (u = k/8, v = k/6)
    for (iu, iv) in ((2, 2), (5, 1), (3, 4), (6, 5)):
        cu = iu / 8.0
        cv = iv / 6.0
        w = rng.uniform(0.024, 0.038)
        h = rng.uniform(0.020, 0.032)
        wl = mix(WEEDS, (172, 178, 122), rng.uniform(0.30, 0.54))
        t.rect(cu - w * 0.5, cv - h * 0.5, cu + w * 0.5, cv + h * 0.5, wl)
        t.rect(cu - w * 0.24, cv - h * 0.10, cu + w * 0.24, cv + h * 0.60, mix(WEEDS, CANOPY_D, 0.24))
    for (a0, b0, a1, b1) in ((0.04, 0.04, 0.10, 0.08), (0.90, 0.04, 0.96, 0.08),
                             (0.04, 0.92, 0.10, 0.96), (0.90, 0.92, 0.96, 0.96)):
        t.rect(a0, b0, a1, b1, mix(STONE, STONE_D, 0.30))
        t.rect(a0, b0, a1, b0 + 0.015, stone_l)
    # varied corner clumps
    for (cu, cv) in ((0.05, 0.055), (0.95, 0.055), (0.05, 0.945), (0.95, 0.945)):
        w = rng.uniform(0.028, 0.044)
        h = rng.uniform(0.022, 0.036)
        wl = mix(WEEDS, (172, 178, 122), rng.uniform(0.30, 0.52))
        t.rect(cu - w * 0.5, cv - h * 0.5, cu + w * 0.5, cv + h * 0.5, wl)
        t.rect(cu - w * 0.25, cv + h * 0.1, cu + w * 0.25, cv + h * 0.75, mix(WEEDS, CANOPY_D, 0.22))
    # varied joint clumps along the top and bottom borders
    for k in range(1, 8):
        u = k / 8.0
        for (top, sgn) in ((True, 1.0), (False, -1.0)):
            w = rng.uniform(0.022, 0.038)
            h = rng.uniform(0.020, 0.036)
            cv = 0.03 if top else 0.97
            wl = mix(WEEDS, (166, 174, 118), rng.uniform(0.24, 0.56))
            t.rect(u - w * 0.5, cv - h * sgn * 0.5, u + w * 0.5, cv + h * sgn * 0.5, wl)
            t.rect(u - w * 0.22, cv, u + w * 0.22, cv + sgn * h * 0.70, mix(WEEDS, CANOPY_D, 0.26))
    fasten(t, ((0.03, 0.03), (0.50, 0.03), (0.97, 0.03), (0.03, 0.97), (0.50, 0.97), (0.97, 0.97)),
           deep, mix(col, light, 0.5))


def paint_foundation(t, col, rng):
    # LB6-FOUNDATION: 3 clean bands, crisp stone courses, joints, fasteners.
    light = mix(col, (226, 214, 190), 0.44)
    dark = mix(col, STONE_D, 0.66)
    deep = mix(STONE_D, (24, 18, 14), 0.46)
    bands3(t, light, col, dark)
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
    t.rect(0.0, 0.72, 1.0, 1.0, mix(dark, STONE_D, 0.34))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.line([(0.0, 0.72), (1.0, 0.72)], deep, 1.8)
    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),
           deep, mix(col, light, 0.5))


def paint_body(t, col, rng):
    # LB6-BODY: 3 clean bands, crisp brick courses and mortar joints, fasteners.
    light = mix(col, BRICK_L, 0.72)
    dark = mix(col, BRICK_D, 0.74)
    deep = mix(BRICK_D, (26, 12, 10), 0.46)
    bands3(t, light, col, dark)
    nc = 16
    for r in range(nc):
        v0 = r / float(nc)
        v1 = (r + 1) / float(nc)
        h = v1 - v0
        rt = mix(col, light if r % 2 == 0 else dark, 0.16)
        t.rect(0.0, v0 + 0.006, 1.0, v1 - 0.006, rt)
        t.rect(0.0, v0 + 0.006, 1.0, v0 + 0.006 + h * 0.26, mix(rt, light, 0.36))
        t.rect(0.0, v1 - 0.006 - h * 0.20, 1.0, v1 - 0.006, mix(rt, dark, 0.40))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.6)
        nb = 8
        for k in range(nb):
            u = (k + (0.5 if r % 2 else 0.0)) / float(nb)
            if 0.0 < u < 1.0:
                t.line([(u, v0 + 0.006), (u, v1 - 0.006)], deep, 1.4)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 1.0, 0.04, mix(dark, deep, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.015, deep)
    fasten(t, ((0.04, 0.06), (0.50, 0.06), (0.96, 0.06), (0.04, 0.94), (0.50, 0.94), (0.96, 0.94)),
           deep, mix(light, (245, 210, 190), 0.35))


def paint_roof(t, col, rng):
    # LB4-ROOF: 3 clean bands, crisp standing seams, fasteners, straight streaks.
    light = mix(col, SAGE_L, 0.72)
    dark = mix(col, SAGE_D, 0.72)
    deep = mix(SAGE_D, (18, 22, 14), 0.44)
    bands3(t, light, col, dark)
    for u in (0.12, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, light, 0.46), 0.9)
    for v in (0.34, 0.68):
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.42), 0.9)
    for u in (0.20, 0.56, 0.88):
        t.rect(u, 0.10, u + 0.028, 0.34, mix(RUST, col, 0.35))
        t.line([(u, 0.10), (u, 0.34)], deep, 1.2)
    fasten(t, ((0.06, 0.08), (0.50, 0.08), (0.94, 0.08), (0.06, 0.92), (0.50, 0.92), (0.94, 0.92)),
           deep, mix(light, (226, 232, 196), 0.42))


def paint_roof_vent(t, col, rng):
    # LB4-VENT: 3 clean bands, crisp louvers, frame border and fasteners.
    light = mix(col, (232, 238, 244), 0.46)
    dark = mix(col, IRON, 0.72)
    deep = mix(IRON, (18, 22, 26), 0.46)
    bands3(t, light, col, dark)
    for v in (0.12, 0.22, 0.32, 0.42, 0.52, 0.62, 0.72, 0.82, 0.92):
        t.line([(0.08, v), (0.92, v)], deep, 1.7)
        t.line([(0.08, v + 0.012), (0.92, v + 0.012)], mix(col, light, 0.42), 0.9)
    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.06), (0.0, 0.94, 1.0, 1.0),
                             (0.0, 0.0, 0.06, 1.0), (0.94, 0.0, 1.0, 1.0)):
        t.rect(a0, b0, a1, b1, mix(col, light, 0.30))
    t.line([(0.06, 0.06), (0.94, 0.06), (0.94, 0.94), (0.06, 0.94), (0.06, 0.06)], deep, 1.8)
    fasten(t, ((0.12, 0.03), (0.50, 0.03), (0.88, 0.03), (0.12, 0.97), (0.50, 0.97), (0.88, 0.97)),
           deep, mix(light, (255, 255, 255), 0.42))


def _step(t, col, rng, landing):
    # LB7-STEP: 3 clean bands, crisp block joints, landing edge, fasteners.
    light = mix(col, (242, 240, 230), 0.46)
    dark = mix(col, STONE_D, 0.52)
    deep = mix(STONE_D, (26, 22, 18), 0.46)
    bands3(t, light, col, dark)
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.36), 0.9)
    for k in range(1, 3):
        v = k / 3.0
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.36), 0.9)
    if landing:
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
    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),
           deep, mix(col, light, 0.5))


def paint_step(t, col, rng):
    _step(t, col, rng, False)


def paint_landing(t, col, rng):
    _step(t, col, rng, True)


def paint_column(t, col, rng):
    # LB6-COLUMN: 3 clean bands, crisp flutes, base/capital bands, fasteners.
    light = mix(col, (252, 242, 222), 0.44)
    dark = mix(col, RIB, 0.66)
    deep = mix(RIB, STONE_D, 0.56)
    bands3(t, light, col, dark)
    for k in range(1, 8):
        u = k / 8.0
        t.line([(u, 0.10), (u, 0.88)], deep, 1.6)
        t.line([(u + 0.012, 0.10), (u + 0.012, 0.88)], mix(col, light, 0.42), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.30))
    t.rect(0.0, 0.88, 1.0, 1.0, mix(col, dark, 0.30))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.8)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),
           deep, mix(light, (255, 250, 236), 0.42))


def paint_pediment(t, col, rng):
    # LB6-PEDIMENT: 3 clean bands, crisp cornice, dentils, brick shadow, fasteners.
    light = mix(col, (252, 242, 222), 0.44)
    dark = mix(col, RIB, 0.66)
    deep = mix(RIB, STONE_D, 0.56)
    brick_sh = mix(BRICK, BRICK_D, 0.66)
    brick_deep = mix(BRICK_D, (26, 12, 10), 0.46)
    bands3(t, light, col, dark)
    for v in (0.10, 0.30, 0.52):
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.014), (1.0, v + 0.014)], mix(col, light, 0.42), 1.0)
    for k in range(12):
        u0 = 0.03 + k * 0.08
        t.rect(u0, 0.14, u0 + 0.045, 0.28, mix(col, light, 0.24))
        t.rect(u0, 0.14, u0 + 0.045, 0.18, mix(col, light, 0.44))
        t.line([(u0 + 0.045, 0.14), (u0 + 0.045, 0.28)], deep, 1.4)
        t.line([(u0, 0.28), (u0 + 0.045, 0.28)], deep, 1.4)
    t.rect(0.0, 0.72, 1.0, 1.0, brick_sh)
    t.rect(0.0, 0.72, 1.0, 0.76, mix(brick_sh, brick_deep, 0.40))
    t.rect(0.0, 0.94, 1.0, 1.0, brick_deep)
    for k in range(1, 10):
        t.line([(k / 10.0, 0.76), (k / 10.0, 0.94)], brick_deep, 1.3)
    t.line([(0.0, 0.72), (1.0, 0.72)], deep, 1.9)
    t.line([(0.0, 0.76), (1.0, 0.76)], mix(brick_sh, light, 0.30), 1.0)
    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),
           deep, mix(light, (255, 250, 236), 0.42))


def _door_leaf(t, col, rng, handle_right):
    # LB5-DOORLEAF: 3 clean bands, crisp blank panels, brass handle, hinges, fasteners.
    light = mix(col, SAGE, 0.72)
    light_l = mix(SAGE, (176, 184, 132), 0.44)
    dark = mix(col, (16, 20, 12), 0.46)
    deep = mix(col, (8, 10, 6), 0.56)
    brass_l = mix(BRASS, (246, 232, 170), 0.46)
    brass_d = mix(BRASS, (92, 70, 26), 0.52)
    bands3(t, light, col, dark)
    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.07), (0.0, 0.93, 1.0, 1.0),
                             (0.0, 0.0, 0.07, 1.0), (0.93, 0.0, 1.0, 1.0)):
        t.rect(a0, b0, a1, b1, mix(col, light if b0 == 0.0 else dark, 0.26))
    for (v0, v1) in ((0.12, 0.46), (0.54, 0.88)):
        t.rect(0.13, v0, 0.87, v1, mix(col, SAGE, 0.40))
        t.rect(0.15, v0 + 0.02, 0.85, v1 - 0.02, mix(SAGE, light_l, 0.20))
        t.line([(0.13, v0), (0.87, v0), (0.87, v1), (0.13, v1), (0.13, v0)], deep, 1.7)
        t.line([(0.15, v0 + 0.02), (0.85, v0 + 0.02)], mix(SAGE, light_l, 0.50), 0.9)
    hu = 0.84 if handle_right else 0.16
    t.rect(hu - 0.035, 0.47, hu + 0.035, 0.55, BRASS)
    t.rect(hu - 0.035, 0.47, hu + 0.035, 0.495, brass_l)
    t.rect(hu - 0.035, 0.53, hu + 0.035, 0.55, brass_d)
    t.line([(hu - 0.035, 0.47), (hu + 0.035, 0.47), (hu + 0.035, 0.55), (hu - 0.035, 0.55), (hu - 0.035, 0.47)],
           deep, 1.4)
    hinge_u = 0.0 if handle_right else 0.93
    for vv in (0.18, 0.50, 0.82):
        t.rect(hinge_u, vv - 0.035, hinge_u + 0.07, vv + 0.035, IRON)
        t.rect(hinge_u, vv - 0.035, hinge_u + 0.07, vv - 0.018, mix(IRON, (206, 216, 224), 0.42))
        t.line([(hinge_u, vv + 0.035), (hinge_u + 0.07, vv + 0.035)], deep, 1.4)
    t.rect(0.09, 0.91, 0.91, 0.97, mix(dark, deep, 0.30))
    t.rect(0.09, 0.91, 0.91, 0.925, mix(col, light, 0.34))
    t.line([(0.09, 0.91), (0.91, 0.91)], deep, 1.6)
    fasten(t, ((0.045, 0.045), (0.50, 0.045), (0.955, 0.045), (0.045, 0.955), (0.50, 0.955), (0.955, 0.955)),
           deep, light_l)


def paint_door_leaf_l(t, col, rng):
    _door_leaf(t, col, rng, True)


def paint_door_leaf_r(t, col, rng):
    _door_leaf(t, col, rng, False)


def paint_transom(t, col, rng):
    # LB5-TRANSOM: 3 clean bands, crisp glass panes, cream trim, fasteners.
    trim = CREAM
    trim_l = mix(trim, (252, 246, 232), 0.42)
    trim_d = mix(trim, RIB, 0.50)
    trim_deep = mix(RIB, STONE_D, 0.50)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    bands3(t, gl, col, gd)
    for (a0, b0, a1, b1) in ((0.10, 0.14, 0.48, 0.86), (0.52, 0.14, 0.90, 0.86)):
        t.rect(a0, b0, a1, b1, col)
        h = b1 - b0
        t.rect(a0, b0, a1, b0 + h * 0.30, gl)
        t.rect(a0, b0 + h * 0.66, a1, b1, gd)
        t.line([(a0 + 0.06, b1 - h * 0.16), (a0 + 0.22, b0 + h * 0.16)],
               mix(GLASS, (176, 196, 210), 0.45), 1.8)
        t.line([(a0 + 0.26, b1 - h * 0.16), (a0 + 0.36, b0 + h * 0.16)],
               mix(GLASS, (160, 180, 196), 0.35), 1.2)
        t.line([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], trim_deep, 1.6)
    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.12), (0.0, 0.88, 1.0, 1.0),
                             (0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0),
                             (0.48, 0.12, 0.52, 0.88)):
        t.rect(a0, b0, a1, b1, trim)
    t.rect(0.0, 0.0, 1.0, 0.04, trim_l)
    t.rect(0.0, 0.96, 1.0, 1.0, trim_d)
    t.line([(0.08, 0.12), (0.92, 0.12), (0.92, 0.88), (0.08, 0.88), (0.08, 0.12)], trim_deep, 1.6)
    fasten(t, ((0.04, 0.04), (0.50, 0.04), (0.96, 0.04), (0.04, 0.96), (0.50, 0.96), (0.96, 0.96)),
           trim_deep, trim_l)


def paint_lantern(t, col, rng):
    # LB5-LANTERN: 3 clean bands, warm lens panes, dark frame, fasteners.
    frame = WOOD_D
    f_light = mix(frame, (150, 130, 110), 0.42)
    f_deep = mix(frame, (4, 4, 4), 0.56)
    lens_l = mix(col, (255, 244, 206), 0.52)
    lens_d = mix(col, RIB, 0.50)
    bands3(t, lens_l, col, lens_d)
    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.14), (0.0, 0.86, 1.0, 1.0),
                             (0.0, 0.0, 0.14, 1.0), (0.86, 0.0, 1.0, 1.0)):
        t.rect(a0, b0, a1, b1, frame)
    for (a0, b0, a1, b1) in ((0.18, 0.18, 0.48, 0.48), (0.52, 0.18, 0.82, 0.48),
                             (0.18, 0.52, 0.48, 0.82), (0.52, 0.52, 0.82, 0.82)):
        t.rect(a0, b0, a1, b1, col)
        h = b1 - b0
        t.rect(a0, b0, a1, b0 + h * 0.34, lens_l)
        t.rect(a0, b0 + h * 0.68, a1, b1, lens_d)
        t.line([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], f_deep, 1.5)
    t.rect(0.48, 0.14, 0.52, 0.86, frame)
    t.rect(0.14, 0.48, 0.86, 0.52, frame)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(frame, f_light, 0.34))
    t.line([(0.14, 0.14), (0.86, 0.14), (0.86, 0.86), (0.14, 0.86), (0.14, 0.14)], f_deep, 1.6)
    fasten(t, ((0.07, 0.07), (0.93, 0.07), (0.07, 0.93), (0.93, 0.93)), f_deep, f_light)


def paint_plaque(t, col, rng):
    # LB5-PLAQUE: 3 clean bands, blank stone field (no lettering), border and fasteners.
    light = mix(col, (252, 242, 222), 0.44)
    dark = mix(col, RIB, 0.66)
    deep = mix(RIB, STONE_D, 0.56)
    bands3(t, light, col, dark)
    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.10), (0.0, 0.90, 1.0, 1.0),
                             (0.0, 0.0, 0.06, 1.0), (0.94, 0.0, 1.0, 1.0)):
        t.rect(a0, b0, a1, b1, mix(col, RIB, 0.44))
    t.rect(0.06, 0.10, 0.94, 0.90, col)
    t.rect(0.06, 0.10, 0.94, 0.16, light)
    t.rect(0.06, 0.84, 0.94, 0.90, dark)
    t.line([(0.06, 0.10), (0.94, 0.10), (0.94, 0.90), (0.06, 0.90), (0.06, 0.10)], deep, 1.8)
    fasten(t, ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)),
           deep, mix(light, (255, 250, 236), 0.42))


def _win_boarded(t, col, rng):
    # LB6-WINBOARD: 3 clean bands, crisp boards, X braces, trim, fasteners.
    light = mix(col, (214, 176, 136), 0.42)
    dark = mix(col, WOOD_D, 0.64)
    deep = mix(WOOD_D, (10, 8, 6), 0.44)
    trim = CREAM
    trim_l = mix(CREAM, (252, 246, 232), 0.42)
    trim_d = mix(CREAM, RIB, 0.50)
    trim_deep = mix(RIB, STONE_D, 0.50)
    bands3(t, light, col, dark)
    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.08), (0.0, 0.92, 1.0, 1.0),
                             (0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0)):
        t.rect(a0, b0, a1, b1, trim)
    t.rect(0.0, 0.0, 1.0, 0.03, trim_l)
    t.rect(0.0, 0.97, 1.0, 1.0, trim_d)
    t.rect(0.08, 0.08, 0.92, 0.92, mix(GLASS, (16, 20, 26), 0.50))
    nb = 6
    for k in range(nb):
        v0 = 0.10 + 0.80 * k / float(nb)
        v1 = 0.10 + 0.80 * (k + 1) / float(nb)
        h = v1 - v0
        rt = mix(col, light if k % 2 == 0 else dark, 0.18)
        t.rect(0.10, v0 + 0.006, 0.90, v1 - 0.006, rt)
        t.rect(0.10, v0 + 0.006, 0.90, v0 + 0.006 + h * 0.26, mix(rt, light, 0.40))
        t.rect(0.10, v1 - 0.006 - h * 0.18, 0.90, v1 - 0.006, mix(rt, dark, 0.40))
        t.line([(0.10, v1), (0.90, v1)], deep, 1.8)
        t.line([(0.10, v0 + 0.006), (0.90, v0 + 0.006)], mix(rt, light, 0.46), 0.9)
    for (p, q) in (((0.12, 0.14), (0.88, 0.86)), ((0.88, 0.14), (0.12, 0.86))):
        du, dv = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(du, dv)
        nu, nv = -dv / ln * 0.035, du / ln * 0.035
        t.poly([(p[0] + nu, p[1] + nv), (q[0] + nu, q[1] + nv),
                (q[0] - nu, q[1] - nv), (p[0] - nu, p[1] - nv)], WOOD_D)
        t.line([(p[0] + nu, p[1] + nv), (q[0] + nu, q[1] + nv)], deep, 1.8)
        t.line([(p[0] - nu, p[1] - nv), (q[0] - nu, q[1] - nv)], deep, 1.8)
    t.line([(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.08)], trim_deep, 1.7)
    t.rect(0.0, 0.92, 1.0, 0.96, mix(trim_d, trim_deep, 0.30))
    fasten(t, ((0.16, 0.045), (0.50, 0.045), (0.84, 0.045), (0.16, 0.955),
               (0.50, 0.955), (0.84, 0.955), (0.045, 0.50), (0.955, 0.50)), trim_deep, trim_l)


def paint_win_front(t, col, rng):
    _win_boarded(t, col, rng)


def paint_win_side_boarded(t, col, rng):
    _win_boarded(t, col, rng)


def paint_win_side_glass(t, col, rng):
    # LB6-WINGLASS: 3 clean bands, crisp glass panes, cream trim, fasteners.
    trim = CREAM
    trim_l = mix(trim, (252, 246, 232), 0.42)
    trim_d = mix(trim, RIB, 0.50)
    trim_deep = mix(RIB, STONE_D, 0.50)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    bands3(t, gl, col, gd)
    for (a0, b0, a1, b1) in ((0.10, 0.10, 0.48, 0.48), (0.52, 0.10, 0.90, 0.48),
                             (0.10, 0.52, 0.48, 0.90), (0.52, 0.52, 0.90, 0.90)):
        t.rect(a0, b0, a1, b1, col)
        h = b1 - b0
        t.rect(a0, b0, a1, b0 + h * 0.30, gl)
        t.rect(a0, b0 + h * 0.66, a1, b1, gd)
        t.line([(a0 + 0.05, b1 - h * 0.14), (a0 + 0.20, b0 + h * 0.16)],
               mix(GLASS, (176, 196, 210), 0.45), 1.8)
        t.line([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], trim_deep, 1.6)
    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.10), (0.0, 0.90, 1.0, 1.0),
                             (0.0, 0.0, 0.10, 1.0), (0.90, 0.0, 1.0, 1.0),
                             (0.48, 0.10, 0.52, 0.90), (0.10, 0.48, 0.90, 0.52)):
        t.rect(a0, b0, a1, b1, trim)
    t.rect(0.0, 0.0, 1.0, 0.035, trim_l)
    t.rect(0.0, 0.965, 1.0, 1.0, trim_d)
    t.line([(0.10, 0.10), (0.90, 0.10), (0.90, 0.90), (0.10, 0.90), (0.10, 0.10)], trim_deep, 1.6)
    t.rect(0.0, 0.90, 1.0, 0.94, mix(trim_d, trim_deep, 0.30))
    fasten(t, ((0.05, 0.05), (0.50, 0.05), (0.95, 0.05), (0.05, 0.95), (0.50, 0.95), (0.95, 0.95)),
           trim_deep, trim_l)


def paint_door_side(t, col, rng):
    # LB5-DOORSIDE: 3 clean bands, crisp blank panels, brass handle, hinges, fasteners.
    light = mix(col, SAGE, 0.72)
    light_l = mix(SAGE, (176, 184, 132), 0.44)
    dark = mix(col, (16, 20, 12), 0.46)
    deep = mix(col, (8, 10, 6), 0.56)
    brass_l = mix(BRASS, (246, 232, 170), 0.46)
    brass_d = mix(BRASS, (92, 70, 26), 0.52)
    bands3(t, light, col, dark)
    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.08), (0.0, 0.92, 1.0, 1.0),
                             (0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0)):
        t.rect(a0, b0, a1, b1, mix(col, light if b0 == 0.0 else dark, 0.26))
    for (v0, v1) in ((0.12, 0.46), (0.54, 0.88)):
        t.rect(0.14, v0, 0.86, v1, mix(col, SAGE, 0.40))
        t.rect(0.16, v0 + 0.02, 0.84, v1 - 0.02, mix(SAGE, light_l, 0.20))
        t.line([(0.14, v0), (0.86, v0), (0.86, v1), (0.14, v1), (0.14, v0)], deep, 1.7)
        t.line([(0.16, v0 + 0.02), (0.84, v0 + 0.02)], mix(SAGE, light_l, 0.50), 0.9)
    t.rect(0.84, 0.47, 0.90, 0.55, BRASS)
    t.rect(0.84, 0.47, 0.90, 0.495, brass_l)
    t.rect(0.84, 0.53, 0.90, 0.55, brass_d)
    t.line([(0.84, 0.47), (0.90, 0.47), (0.90, 0.55), (0.84, 0.55), (0.84, 0.47)], deep, 1.4)
    for vv in (0.18, 0.50, 0.82):
        t.rect(0.0, vv - 0.035, 0.07, vv + 0.035, IRON)
        t.rect(0.0, vv - 0.035, 0.07, vv - 0.018, mix(IRON, (206, 216, 224), 0.42))
        t.line([(0.0, vv + 0.035), (0.07, vv + 0.035)], deep, 1.4)
    t.rect(0.10, 0.90, 0.90, 0.97, mix(dark, deep, 0.30))
    t.rect(0.10, 0.90, 0.90, 0.915, mix(col, light, 0.34))
    t.line([(0.10, 0.90), (0.90, 0.90)], deep, 1.6)
    fasten(t, ((0.04, 0.04), (0.50, 0.04), (0.96, 0.04), (0.04, 0.96), (0.50, 0.96), (0.96, 0.96)),
           deep, light_l)


def paint_ramp_slab(t, col, rng):
    # LB7-RAMPSLAB: 3 clean bands, crisp joints, stone edge, fasteners.
    light = mix(col, (242, 240, 230), 0.46)
    dark = mix(col, STONE_D, 0.52)
    deep = mix(STONE_D, (26, 22, 18), 0.46)
    bands3(t, light, col, dark)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(STONE, col, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.035, mix(STONE, light, 0.34))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.7)
    t.rect(0.90, 0.0, 1.0, 1.0, mix(STONE, col, 0.30))
    t.line([(0.90, 0.0), (0.90, 1.0)], deep, 1.7)
    for k in range(1, 5):
        v = k / 5.0
        t.line([(0.0, v), (0.90, v)], deep, 1.6)
        t.line([(0.0, v + 0.008), (0.90, v + 0.008)], mix(col, light, 0.36), 0.9)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),
           deep, mix(col, light, 0.5))


def paint_ramp_rail(t, col, rng):
    # LB7-RAMPRAIL: 3 clean bands, crisp post joints and fasteners.
    light = mix(col, (176, 184, 132), 0.44)
    light_l = mix(col, (226, 232, 196), 0.42)
    dark = mix(col, SAGE_D, 0.72)
    deep = mix(SAGE_D, (16, 20, 12), 0.46)
    bands3(t, light, col, dark)
    t.rect(0.0, 0.0, 1.0, 0.24, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.08, light_l)
    t.rect(0.0, 0.74, 1.0, 1.0, mix(dark, deep, 0.34))
    t.line([(0.0, 0.24), (1.0, 0.24)], deep, 1.4)
    t.line([(0.0, 0.74), (1.0, 0.74)], deep, 1.5)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    for u in (0.043, 0.957):
        t.rect(max(0.0, u - 0.045), 0.0, min(1.0, u + 0.045), 1.0, mix(col, dark, 0.34))
        t.line([(u + 0.045, 0.0), (u + 0.045, 1.0)], deep, 1.5)
        t.line([(u - 0.045, 0.0), (u - 0.045, 1.0)], deep, 1.5)
    fasten(t, ((0.043, 0.36), (0.043, 0.62), (0.957, 0.36), (0.957, 0.62), (0.50, 0.20), (0.50, 0.80)),
           deep, mix(IRON, (232, 238, 244), 0.42))


def paint_ramp_post(t, col, rng):
    # LB7-RAMPPOST: 3 clean bands, crisp bands and fasteners.
    light = mix(col, (176, 184, 132), 0.44)
    dark = mix(col, SAGE_D, 0.72)
    deep = mix(SAGE_D, (16, 20, 12), 0.46)
    bands3(t, light, col, dark)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.30))
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.0, 0.24, 1.0, mix(col, light, 0.30))
    t.rect(0.72, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    for v in (0.22, 0.78):
        t.rect(0.0, v - 0.035, 1.0, v + 0.035, mix(col, dark, 0.34))
        t.rect(0.0, v - 0.035, 1.0, v - 0.018, mix(col, light, 0.30))
        t.line([(0.0, v + 0.035), (1.0, v + 0.035)], deep, 1.4)
    fasten(t, ((0.12, 0.12), (0.88, 0.12), (0.12, 0.88), (0.88, 0.88), (0.50, 0.50)),
           deep, mix(IRON, (232, 238, 244), 0.42))


def paint_ac_unit(t, col, rng):
    # LB6-ACUNIT: 3 clean bands, crisp louvers, grille frame, fasteners.
    light = mix(col, (232, 238, 244), 0.46)
    dark = mix(col, IRON, 0.72)
    deep = mix(IRON, (18, 22, 26), 0.46)
    bands3(t, light, col, dark)
    t.rect(0.08, 0.10, 0.92, 0.90, mix(col, light, 0.14))
    t.rect(0.08, 0.10, 0.92, 0.16, mix(col, light, 0.34))
    t.rect(0.08, 0.84, 0.92, 0.90, mix(dark, deep, 0.30))
    t.line([(0.08, 0.10), (0.92, 0.10), (0.92, 0.90), (0.08, 0.90), (0.08, 0.10)], deep, 1.8)
    for k in range(9):
        v = 0.20 + 0.07 * k
        t.line([(0.12, v), (0.50, v)], deep, 1.7)
        t.line([(0.12, v + 0.014), (0.50, v + 0.014)], mix(col, light, 0.42), 1.0)
    for (a0, b0, a1, b1) in ((0.58, 0.24, 0.86, 0.76), (0.62, 0.28, 0.82, 0.72),
                             (0.66, 0.32, 0.78, 0.68)):
        t.line([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], deep, 1.6)
    t.line([(0.58, 0.50), (0.86, 0.50)], deep, 1.4)
    t.line([(0.72, 0.24), (0.72, 0.76)], deep, 1.4)
    t.rect(0.82, 0.12, 0.90, 0.22, mix(RUST, col, 0.30))
    fasten(t, ((0.04, 0.04), (0.50, 0.04), (0.96, 0.04), (0.04, 0.96), (0.50, 0.96), (0.96, 0.96)),
           deep, mix(light, (255, 255, 255), 0.42))


def paint_bush(t, col, rng):
    # LB6-BUSH: 3 clean bands, crisp leaf polygons, edge bands, fasteners.
    light = mix(CANOPY_L, (196, 216, 132), 0.42)
    dark = mix(CANOPY_D, (20, 30, 14), 0.42)
    deep = mix(CANOPY_D, (8, 12, 6), 0.52)
    mid_l = mix(col, CANOPY_L, 0.45)
    bands3(t, mid_l, col, dark)
    for i in range(12):
        cu = 0.12 + (i % 4) * 0.25
        cv = 0.18 + (i // 4) * 0.30
        r = 0.10
        cc = light if i % 3 == 0 else (col if i % 3 == 1 else dark)
        pts = [(cu - r, cv), (cu - r * 0.3, cv - r), (cu + r, cv - r * 0.2), (cu + r * 0.4, cv + r)]
        t.poly(pts, cc)
        t.line(pts + [pts[0]], deep, 1.4)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 1.0, 0.04, deep)
    fasten(t, ((0.06, 0.08), (0.50, 0.08), (0.94, 0.08), (0.06, 0.92), (0.50, 0.92), (0.94, 0.92)),
           deep, mid_l)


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
    # LB9: paint luma floor 45 on the PIL convert("L") (ITU-R 601) formula
    # L = 0.299 R + 0.587 G + 0.114 B, so PIL L min and Rec.709 both stay >= 44
    px = IMG.load()
    for yy in range(IMG.height):
        for xx in range(IMG.width):
            r0, g0, b0 = px[xx, yy]
            lum601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
            lum709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
            lum = lum601 if lum601 < lum709 else lum709
            if lum < 45.0:
                add = int(math.ceil(45.0 - lum))
                px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
    IMG.save(OUT, optimize=True)
    print("ATLAS_DONE", OUT, IMG.size, "tiles", len(rects), "max_y", max(r[3] for r in rects.values()))


if __name__ == "__main__":
    main()
