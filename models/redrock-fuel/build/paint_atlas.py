# GROUND-PASS-7-redrock-fuel
# WALLS-PASS-6-redrock-fuel
# DOORS-PASS-5-redrock-fuel
"""Hand-painted 1024 px atlas for redrock-fuel (system Python + PIL).

28 tiles: Apron, Canopy, Canopy_Fascia, Kiosk_Body 256 px; Canopy_Cap,
Kiosk_Roof, Pump_00/01/10/11 192 px; Kiosk_DoorLeaf, Pylon_Sign,
Kiosk_WinGlass, Sandbags_A, Sandbags_B 160 px; Island_0/1, Kiosk_SideWin,
FillCaps, Pylon_Pole, Kiosk_DoorHead 96 px; Column_00..21 and
Kiosk_DoorThreshold 64 px. Every tile gets 3 hard value bands, hatching on
the dark step and edge wear. Palette from the spec: concrete #B4B2A6 with
#7A756C cracks and #56606A oil (weeds #5A7830 paint only); canopy deck
#7E8890; brick-red fascia #984436 / #6A2E25 / #B8664F; canopy cap #6A6E72;
steel columns #8B939C with #A6512A rust; islands #B4B2A6 with #E8A43A
hazard paint; pumps #56606A with #B8664F rust and a blank #D6C3A3 dial;
kiosk #8C7A64 with #2E2E2C scorch and #984436 paint; roof #8B939C with
#2E2E2C char (edge only, grey roof) and #A6512A rust; door #6A5040 with
#2E2E2C scorch; threshold #907060; windows #3B4A5A glass with #D6C3A3
frame; pylon pole #6A5040 and sign #984436 / #D6C3A3 blank panel; sandbags
#B59E78 / #7C6A4E; fill caps #56606A with #A6512A rust. No readable text,
no digits, no logo, no brand: fascia, pylon, dials and panels are blank.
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
                   "redrock-fuel-paint.png")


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

    def ring(self, cu, cv, ru, rv, c, w=1.4, n=28):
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
    t.ell(cu, cv, 0.028, 0.046, deep)
    t.ell(cu - 0.007, cv - 0.010, 0.012, 0.018, light)


CONC = H("#B4B2A6")
CRACK = H("#7A756C")
OIL = H("#56606A")
HAZ = H("#E8A43A")
DECK = H("#7E8890")
BRICK = H("#984436")
BRICK_D = H("#6A2E25")
BRICK_L = H("#B8664F")
CAPG = H("#6A6E72")
STEEL = H("#8B939C")
RUST = H("#A6512A")
PUMP = H("#56606A")
DIAL = H("#D6C3A3")
KIOSK = H("#8C7A64")
SCORCH = H("#2E2E2C")
ROOF = H("#8B939C")
WOOD = H("#6A5040")
THRESH = H("#907060")
GLASS = H("#3B4A5A")
CREAM = H("#D6C3A3")
SAND = H("#B59E78")
SAND_D = H("#7C6A4E")
WEED = H("#5A7830")
WEED_D = H("#3E5420")
WEED_L = H("#7E9A44")


def paint_apron(t, col, rng):
    # GROUND-PASS-7: 3 clean value bands, crisp joints, cracks, oil, weeds.
    light = mix(col, (238, 234, 222), 0.45)
    dark = mix(col, CRACK, 0.50)
    deep = mix(CRACK, (74, 68, 60), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for (u0, v0, u1, v1) in ((0.04, 0.06, 0.22, 0.20), (0.30, 0.10, 0.46, 0.24),
                             (0.56, 0.42, 0.72, 0.56), (0.78, 0.74, 0.94, 0.90)):
        t.rect(u0, v0, u1, v1, mix(col, light if (u0 * 10) % 2 < 1 else dark, 0.20))
    for u in (0.25, 0.50, 0.75):
        t.line([(u, 0.0), (u, 1.0)], deep, 2.0)
        t.line([(u + 0.006, 0.0), (u + 0.006, 1.0)], mix(col, light, 0.45), 1.0)
    for v in (0.33, 0.66):
        t.line([(0.0, v), (1.0, v)], deep, 2.0)
        t.line([(0.0, v + 0.008), (1.0, v + 0.008)], mix(col, light, 0.45), 1.0)
    for (u, v, du, dv) in ((0.12, 0.18, 0.08, 0.06), (0.38, 0.44, 0.07, 0.05),
                           (0.62, 0.24, 0.09, 0.04), (0.84, 0.58, 0.06, 0.07),
                           (0.18, 0.78, 0.08, 0.05)):
        t.line([(u, v), (u + du, v + dv)], mix(deep, CRACK, 0.25), 1.4)
    for cu, cv in ((0.325, 0.50), (0.675, 0.50), (0.325, 0.58), (0.675, 0.42)):
        t.ell(cu, cv, 0.040, 0.030, mix(OIL, col, 0.25))
        t.ell(cu, cv, 0.020, 0.015, OIL)
    for (u, v) in ((0.115, 0.085), (0.205, 0.108), (0.30, 0.30), (0.046, 0.12),
                   (0.60, 0.02), (0.52, 0.70), (0.86, 0.30)):
        t.ell(u, v, 0.016, 0.010, mix(WEED_D, deep, 0.35))
        t.line([(u, v), (u - 0.008, v - 0.030)], WEED, 1.2)
        t.line([(u, v), (u + 0.010, v - 0.026)], WEED_L, 1.1)
    for cu in (0.38, 0.56):
        pts = [(cu - 0.07 + 0.14 * i / 8.0, 0.16 + 0.03 * math.sin(math.pi * i / 8.0)) for i in range(9)]
        t.line(pts, mix(OIL, col, 0.60), 1.6)
    for (fu, fv) in ((0.04, 0.04), (0.96, 0.04), (0.04, 0.96), (0.96, 0.96)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, deep)


def paint_canopy(t, col, rng):
    # RR4-CANOPY: 3 clean value bands, crisp panel seams and fasteners.
    light = mix(col, (214, 222, 228), 0.42)
    dark = mix(col, (52, 60, 68), 0.42)
    deep = mix(col, (34, 40, 46), 0.55)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, col)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for k in range(1, 9):
        u = k / 9.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.35), 1.4)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.42), 0.9)
    for v in (0.33, 0.66):
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.30), 1.4)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.38), 0.9)
    for i in range(9):
        for j in range(2):
            u = (i + 0.5) / 9.0
            v = 0.33 * j + 0.06
            for vv in (v, v + 0.27):
                t.rect(u - 0.010, vv - 0.010, u + 0.010, vv + 0.010, deep)
                t.rect(u - 0.004, vv - 0.004, u + 0.004, vv + 0.004, mix(light, (255, 255, 250), 0.35))
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (255, 255, 250), 0.30))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.6)
    t.line([(0.0, 0.96), (1.0, 0.96)], deep, 1.6)
    # rust streak strips near the fire side: crisp stepped panels
    for u0, ln in ((0.72, 0.30), (0.78, 0.42), (0.84, 0.24)):
        t.rect(u0, 0.84, u0 + 0.025, 0.84 + ln * 0.15, mix(RUST, col, 0.45))
        t.rect(u0, 0.84 + ln * 0.15, u0 + 0.018, 0.84 + ln * 0.26, mix(RUST, deep, 0.35))


def paint_fascia(t, col, rng):
    # RR4-FASCIA: 3 clean value bands, crisp trim bands, ribs, seams, fasteners.
    light = mix(col, BRICK_L, 0.62)
    dark = mix(col, BRICK_D, 0.62)
    deep = mix(BRICK_D, (36, 14, 10), 0.50)
    primer = mix(BRICK_L, (232, 212, 190), 0.42)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, col)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for (v0, v1) in ((0.0, 0.075), (0.925, 1.0)):
        t.rect(0.0, v0, 1.0, v1, mix(col, BRICK_D, 0.28))
        t.rect(0.0, v0, 1.0, v0 + 0.014, mix(light, col, 0.35))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
    for i in range(1, 12):
        v = 0.075 + i * (0.85 / 12.0)
        t.line([(0.02, v), (0.98, v)], mix(dark, deep, 0.30), 1.0)
        t.line([(0.02, v + 0.009), (0.98, v + 0.009)], mix(col, light, 0.30), 0.8)
    for k in range(1, 8):
        u = k / 8.0
        t.line([(u, 0.075), (u, 0.925)], mix(dark, deep, 0.35), 1.4)
        t.line([(u + 0.006, 0.075), (u + 0.006, 0.925)], mix(col, light, 0.28), 0.8)
    for i in range(8):
        for vv in (0.12, 0.50, 0.88):
            u = (i + 0.5) / 8.0
            t.rect(u - 0.010, vv - 0.010, u + 0.010, vv + 0.010, deep)
            t.rect(u - 0.004, vv - 0.004, u + 0.004, vv + 0.004, primer)
    # crisp peeled-paint chips (rectangles)
    for i, (u0, v0, w, h) in enumerate(((0.10, 0.22, 0.06, 0.04), (0.42, 0.36, 0.05, 0.03),
                                        (0.68, 0.56, 0.07, 0.04), (0.24, 0.68, 0.05, 0.03),
                                        (0.80, 0.24, 0.04, 0.03))):
        t.rect(u0, v0, u0 + w, v0 + h, mix(dark, deep, 0.35))
        t.rect(u0 + w * 0.18, v0 + h * 0.18, u0 + w * 0.82, v0 + h * 0.82, primer)
    # water streak strips
    for u in (0.18, 0.36, 0.56, 0.76):
        t.rect(u, 0.66, u + 0.012, 0.90, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (255, 240, 220), 0.28))
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)


def paint_kiosk(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp siding, red band, scorch.
    light = mix(col, (230, 214, 188), 0.42)
    dark = mix(col, SCORCH, 0.42)
    deep = mix(SCORCH, (12, 12, 12), 0.45)
    red = H("#984436")
    red_d = mix(red, SCORCH, 0.40)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for i in range(1, 32):
        v = i / 32.0
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.35), 0.9)
        t.line([(0.0, v - 0.007), (1.0, v - 0.007)], mix(col, light, 0.35), 0.7)
    t.rect(0.0, 0.085, 1.0, 0.235, red)
    t.rect(0.0, 0.085, 1.0, 0.110, mix(red, light, 0.28))
    t.rect(0.0, 0.210, 1.0, 0.235, red_d)
    t.line([(0.0, 0.085), (1.0, 0.085)], deep, 1.5)
    t.line([(0.0, 0.235), (1.0, 0.235)], deep, 1.5)
    t.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.075), (0.62, 0.055), (0.30, 0.090), (0.0, 0.060)], SCORCH)
    t.poly([(0.80, 0.0), (1.0, 0.0), (1.0, 0.46), (0.92, 0.38), (0.86, 0.24), (0.82, 0.10)], SCORCH)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(H("#56606A"), (200, 208, 214), 0.35))


def paint_canopy_cap(t, col, rng):
    # RR4-CAP: 3 clean value bands, crisp cap seams and fasteners.
    light = mix(col, (196, 204, 212), 0.42)
    dark = mix(col, (42, 46, 50), 0.42)
    deep = mix(col, (26, 30, 34), 0.55)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, col)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for k in range(1, 10):
        u = k / 10.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.30), 1.2)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.40), 0.8)
    t.line([(0.0, 0.5), (1.0, 0.5)], mix(dark, deep, 0.30), 1.4)
    t.line([(0.0, 0.512), (1.0, 0.512)], mix(col, light, 0.38), 0.9)
    for i in range(10):
        u = (i + 0.5) / 10.0
        for vv in (0.12, 0.88):
            t.rect(u - 0.010, vv - 0.012, u + 0.010, vv + 0.012, deep)
            t.rect(u - 0.004, vv - 0.005, u + 0.004, vv + 0.005, mix(light, (255, 255, 250), 0.35))
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (232, 238, 244), 0.30))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)


def paint_roof(t, col, rng):
    # RR4-ROOF: 3 clean value bands, crisp standing seams, char strips, fasteners.
    light = mix(col, (226, 232, 236), 0.45)
    dark = mix(col, (58, 66, 76), 0.42)
    deep = mix(col, (36, 42, 50), 0.50)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, col)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for k in range(1, 9):
        u = k / 9.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.30), 1.5)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.42), 0.9)
    for i in range(9):
        u = (i + 0.5) / 9.0
        for vv in (0.16, 0.50, 0.84):
            t.rect(u - 0.010, vv - 0.010, u + 0.010, vv + 0.010, deep)
            t.rect(u - 0.004, vv - 0.004, u + 0.004, vv + 0.004, mix(light, (255, 255, 250), 0.35))
    # crisp rust streak strips
    for u, v0, v1 in ((0.18, 0.12, 0.28), (0.40, 0.38, 0.56), (0.66, 0.20, 0.34)):
        t.rect(u, v0, u + 0.022, v1, mix(RUST, col, 0.34))
        t.rect(u + 0.004, v0, u + 0.012, v1, mix(RUST, deep, 0.30))
    # charred right end and bottom edge: crisp stepped polygons
    t.poly([(0.82, 0.0), (1.0, 0.0), (1.0, 1.0), (0.88, 1.0), (0.91, 0.72), (0.85, 0.44), (0.89, 0.18)], SCORCH)
    t.poly([(0.0, 0.90), (0.62, 0.92), (0.86, 0.88), (1.0, 0.90), (1.0, 1.0), (0.0, 1.0)], SCORCH)
    t.rect(0.0, 0.0, 0.80, 0.035, mix(light, (255, 255, 250), 0.30))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.line([(0.0, 0.035), (0.80, 0.035)], deep, 1.5)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.5)
    t.line([(0.0, 0.975), (1.0, 0.975)], deep, 1.5)


def paint_pump(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp seams, blank dial, fasteners.
    light = mix(col, (156, 170, 184), 0.42)
    dark = mix(col, (24, 30, 36), 0.42)
    deep = mix(col, (14, 18, 22), 0.55)
    st_l = mix(H("#56606A"), (200, 208, 214), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 0.06, 1.0, mix(dark, deep, 0.30))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(dark, deep, 0.40))
    for v in (0.42, 0.45, 0.88, 0.92):
        t.line([(0.03, v), (0.97, v)], mix(dark, deep, 0.30), 1.2)
    t.rect(0.07, 0.165, 0.93, 0.415, mix(DIAL, col, 0.35))
    t.rect(0.10, 0.185, 0.90, 0.396, DIAL)
    t.rect(0.10, 0.185, 0.90, 0.245, mix(DIAL, (252, 246, 232), 0.45))
    t.rect(0.10, 0.335, 0.90, 0.396, mix(DIAL, SAND_D, 0.36))
    t.line([(0.10, 0.185), (0.90, 0.185)], deep, 1.8)
    t.line([(0.10, 0.396), (0.90, 0.396)], deep, 1.8)
    t.line([(0.10, 0.185), (0.10, 0.396)], deep, 1.8)
    t.line([(0.90, 0.185), (0.90, 0.396)], deep, 1.8)
    t.line([(0.07, 0.165), (0.93, 0.165)], mix(RUST, col, 0.30), 1.2)
    t.line([(0.07, 0.415), (0.93, 0.415)], mix(RUST, col, 0.30), 1.2)
    for (fu, fv) in ((0.08, 0.06), (0.92, 0.06), (0.08, 0.94), (0.92, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, st_l)


def paint_door(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp panels, hinges and ring pull.
    light = mix(col, THRESH, 0.58)
    dark = mix(col, SCORCH, 0.48)
    deep = mix(SCORCH, (12, 10, 8), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.035, 0.030, 0.965, 0.970, mix(col, dark, 0.22))
    t.line([(0.035, 0.030), (0.965, 0.030)], deep, 1.8)
    t.line([(0.035, 0.970), (0.965, 0.970)], deep, 1.8)
    t.line([(0.035, 0.030), (0.035, 0.970)], deep, 1.8)
    t.line([(0.965, 0.030), (0.965, 0.970)], deep, 1.8)
    t.rect(0.085, 0.075, 0.915, 0.925, mix(col, light, 0.14))
    t.line([(0.085, 0.075), (0.915, 0.075)], mix(light, THRESH, 0.40), 1.2)
    t.line([(0.085, 0.925), (0.915, 0.925)], deep, 1.4)
    t.line([(0.085, 0.075), (0.085, 0.925)], mix(light, THRESH, 0.30), 1.2)
    t.line([(0.915, 0.075), (0.915, 0.925)], deep, 1.4)
    for u in (0.292, 0.500, 0.708):
        t.line([(u, 0.085), (u, 0.915)], mix(dark, deep, 0.30), 1.1)
        t.line([(u + 0.008, 0.085), (u + 0.008, 0.915)], mix(col, light, 0.30), 0.7)
    for vv in (0.20, 0.78):
        t.rect(0.0, vv, 0.17, vv + 0.050, H("#56606A"))
        t.rect(0.0, vv, 0.17, vv + 0.012, mix(H("#56606A"), (214, 220, 224), 0.40))
        t.line([(0.03, vv + 0.032), (0.15, vv + 0.032)], deep, 1.2)
    t.ring(0.86, 0.52, 0.030, 0.024, H("#56606A"), 2.2, 16)
    t.ell(0.86, 0.52, 0.012, 0.010, deep)
    t.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.075), (0.70, 0.045), (0.34, 0.085), (0.0, 0.060)], SCORCH)
    t.poly([(0.0, 0.0), (0.075, 0.0), (0.06, 0.42), (0.085, 0.80), (0.0, 1.0)], SCORCH)


def paint_pylon_sign(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp frame, blank panel, fasteners.
    light = mix(col, BRICK_L, 0.62)
    dark = mix(col, BRICK_D, 0.62)
    deep = mix(BRICK_D, (34, 14, 10), 0.50)
    panel = CREAM
    p_light = mix(CREAM, (252, 246, 232), 0.42)
    p_dark = mix(SAND_D, CREAM, 0.38)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 1.0, col)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, BRICK_D, 0.30))
    t.rect(0.0, 0.92, 1.0, 1.0, mix(col, BRICK_D, 0.40))
    t.rect(0.0, 0.0, 0.08, 1.0, mix(col, light, 0.20))
    t.rect(0.92, 0.0, 1.0, 1.0, mix(col, BRICK_D, 0.32))
    t.rect(0.14, 0.14, 0.86, 0.86, panel)
    t.rect(0.14, 0.14, 0.86, 0.30, p_light)
    t.rect(0.14, 0.70, 0.86, 0.86, p_dark)
    t.poly([(0.14, 0.14), (0.30, 0.14), (0.14, 0.30)], p_light)
    t.line([(0.14, 0.14), (0.86, 0.14)], deep, 1.8)
    t.line([(0.14, 0.86), (0.86, 0.86)], deep, 1.8)
    t.line([(0.14, 0.14), (0.14, 0.86)], deep, 1.8)
    t.line([(0.86, 0.14), (0.86, 0.86)], deep, 1.8)
    t.line([(0.125, 0.125), (0.875, 0.125)], mix(light, (255, 240, 220), 0.30), 1.2)
    t.line([(0.125, 0.125), (0.125, 0.875)], mix(light, (255, 240, 220), 0.25), 1.1)
    for (fu, fv) in ((0.04, 0.04), (0.96, 0.04), (0.04, 0.96), (0.96, 0.96)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(light, (255, 240, 220), 0.30))


PANE_V = [(0.067, 0.229), (0.296, 0.458), (0.525, 0.688), (0.754, 0.921)]
MUNTIN_V = [(0.229, 0.296), (0.458, 0.525), (0.688, 0.754)]


def paint_win_front(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp panes, muntins and frame.
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(SAND_D, frame, 0.36)
    f_deep = mix(SAND_D, (52, 42, 30), 0.48)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    t.fill(frame)
    t.rect(0.0, 0.0, 1.0, 0.14, f_light)
    t.rect(0.0, 0.14, 1.0, 0.70, frame)
    t.rect(0.0, 0.70, 1.0, 1.0, f_dark)
    for (v0, v1) in PANE_V:
        u0, u1 = 0.032, 0.968
        t.rect(u0, v0, u1, v1, col)
        h = v1 - v0
        t.rect(u0, v0, u1, v0 + h * 0.30, gl)
        t.rect(u0, v0 + h * 0.68, u1, v1, gd)
        t.line([(u0 + 0.10, v1 - h * 0.10), (u0 + 0.30, v0 + h * 0.10)],
               mix(GLASS, (176, 196, 210), 0.45), 1.7)
        t.line([(u0 + 0.36, v1 - h * 0.10), (u0 + 0.48, v0 + h * 0.10)],
               mix(GLASS, (160, 180, 196), 0.35), 1.2)
        t.line([(u0, v0), (u1, v0)], f_deep, 1.5)
        t.line([(u0, v1), (u1, v1)], f_deep, 1.5)
        t.line([(u0, v0), (u0, v1)], f_deep, 1.5)
        t.line([(u1, v0), (u1, v1)], f_deep, 1.5)
        t.line([(u0 + 0.006, v1 - 0.006), (u1 - 0.006, v1 - 0.006)], mix(gl, (236, 242, 246), 0.40), 1.0)
    t.line([(0.42, 0.36), (0.50, 0.41), (0.56, 0.33), (0.64, 0.37)], mix(gl, (206, 220, 230), 0.45), 1.2)
    t.rect(0.0, 0.0, 0.032, 1.0, frame)
    t.rect(0.968, 0.0, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 1.0, 0.067, f_light)
    t.rect(0.0, 0.921, 1.0, 1.0, f_dark)
    for (v0, v1) in MUNTIN_V:
        t.rect(0.032, v0, 0.968, v1, frame)
        t.rect(0.032, v0, 0.968, v0 + (v1 - v0) * 0.34, f_light)
        t.line([(0.032, v0), (0.968, v0)], f_deep, 1.5)
        t.line([(0.032, v1), (0.968, v1)], f_deep, 1.5)
    t.line([(0.032, 0.0), (0.032, 1.0)], f_deep, 1.5)
    t.line([(0.968, 0.0), (0.968, 1.0)], f_deep, 1.5)
    t.line([(0.0, 0.067), (1.0, 0.067)], f_deep, 1.5)
    t.line([(0.0, 0.921), (1.0, 0.921)], f_deep, 1.5)


def paint_win_side(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp arch panes and mullions.
    frame = CREAM
    f_light = mix(frame, (252, 246, 232), 0.42)
    f_dark = mix(SAND_D, frame, 0.36)
    f_deep = mix(SAND_D, (52, 42, 30), 0.48)
    gl = mix(GLASS, (126, 146, 164), 0.40)
    gd = mix(GLASS, (18, 24, 32), 0.45)
    t.fill(frame)
    t.rect(0.0, 0.0, 1.0, 0.14, f_light)
    t.rect(0.0, 0.14, 1.0, 0.70, frame)
    t.rect(0.0, 0.70, 1.0, 1.0, f_dark)

    def v_arch(u):
        if u <= 0.5:
            return 0.225 * (1.0 - u / 0.5)
        return 0.225 * ((u - 0.5) / 0.5)

    panes = [(0.0583, 0.2833), (0.3583, 0.5833), (0.6583, 0.8833)]
    for (u0, u1) in panes:
        a0 = v_arch(u0) + 0.030
        a1 = v_arch(u1) + 0.030
        top = [(u0, a0)]
        if u0 < 0.5 < u1:
            top.append((0.5, 0.030))
        top.append((u1, a1))
        pts = top + [(u1, 0.958), (u0, 0.958)]
        t.poly(pts, col)
        mid0 = a0 + (0.958 - a0) * 0.32
        mid1 = a1 + (0.958 - a1) * 0.32
        t.poly(top + [(u1, mid1), (u0, mid0)], gl)
        bot0 = a0 + (0.958 - a0) * 0.66
        bot1 = a1 + (0.958 - a1) * 0.66
        t.poly([(u0, bot0), (u1, bot1), (u1, 0.958), (u0, 0.958)], gd)
        uc = (u0 + u1) * 0.5
        t.line([(uc - 0.045, a0 + 0.26), (uc - 0.005, a0 + 0.06)], mix(GLASS, (176, 196, 210), 0.45), 1.6)
        t.line([(uc + 0.015, a0 + 0.24), (uc + 0.045, a0 + 0.10)], mix(GLASS, (160, 180, 196), 0.35), 1.1)
        t.line(top + [(u1, 0.958), (u0, 0.958), top[0]], f_deep, 1.4)
        t.line([(u0 + 0.006, 0.952), (u1 - 0.006, 0.952)], mix(gl, (236, 242, 246), 0.40), 1.0)
    for (u0, u1) in ((0.2833, 0.3583), (0.5833, 0.6583)):
        a0 = v_arch(u0) + 0.020
        a1 = v_arch(u1) + 0.020
        top = [(u0, a0)]
        if u0 < 0.5 < u1:
            top.append((0.5, 0.020))
        top.append((u1, a1))
        t.poly(top + [(u1, 0.965), (u0, 0.965)], frame)
        t.line([(u0, a0), (u0, 0.965)], f_deep, 1.4)
        t.line([(u1, a1), (u1, 0.965)], f_deep, 1.4)
        um = (u0 + u1) * 0.5 - 0.012
        t.line([(um, v_arch(um) + 0.05), (um, 0.945)], f_light, 1.1)
    t.rect(0.0, 0.965, 1.0, 1.0, f_dark)
    t.line([(0.0, 0.965), (1.0, 0.965)], f_deep, 1.5)
    t.line([(0.0, 0.0), (0.0, 1.0)], f_deep, 1.4)
    t.line([(1.0, 0.0), (1.0, 1.0)], f_deep, 1.4)
    t.line([(0.0, 0.225), (0.5, 0.0)], f_deep, 1.6)
    t.line([(0.5, 0.0), (1.0, 0.225)], f_deep, 1.6)
    t.line([(0.02, 0.232), (0.5, 0.020), (0.98, 0.232)], f_light, 1.2)


def paint_island(t, col, rng):
    # GROUND-PASS-7: 3 clean value bands, crisp hazard stripes, cracks, oil.
    light = mix(col, (238, 234, 222), 0.45)
    dark = mix(col, CRACK, 0.48)
    deep = mix(CRACK, (66, 60, 54), 0.45)
    hz_l = mix(HAZ, (255, 236, 170), 0.35)
    hz_d = mix(HAZ, OIL, 0.62)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for (u0, u1) in ((0.0, 0.13), (0.87, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, HAZ)
        t.rect(u0, 0.0, u1, 0.30, hz_l)
        t.rect(u0, 0.68, u1, 1.0, mix(HAZ, (196, 132, 40), 0.45))
        step = 0.20
        for k in range(-1, 6):
            v0 = k * step
            pts = [(u0, v0), (u0, v0 + step * 0.5), (u1, v0 + step * 0.5 + (u1 - u0)),
                   (u1, v0 + (u1 - u0))]
            t.poly([(min(u1, max(u0, a)), min(1.0, max(0.0, b))) for a, b in pts], hz_d)
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.5)
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.5)
        for (fu, fv) in ((u0 + 0.04, 0.10), (u1 - 0.04, 0.90)):
            t.ell(fu, fv, 0.010, 0.014, mix(col, light, 0.35))
    for (u, v, du, dv) in ((0.22, 0.20, 0.08, 0.06), (0.58, 0.34, 0.07, 0.05),
                           (0.34, 0.72, 0.09, 0.04)):
        t.line([(u, v), (u + du, v + dv)], mix(deep, CRACK, 0.30), 1.2)
    t.ell(0.50, 0.52, 0.12, 0.09, mix(OIL, col, 0.30))
    t.ell(0.50, 0.52, 0.07, 0.05, OIL)
    for (fu, fv) in ((0.18, 0.06), (0.82, 0.06), (0.18, 0.94), (0.82, 0.94)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, deep)


def paint_sandbags(t, col, rng):
    # GROUND-PASS-7: 3 clean value bands, crisp woven rows, seams, stitches.
    light = mix(col, (240, 222, 188), 0.42)
    dark = mix(col, SAND_D, 0.55)
    deep = mix(SAND_D, (48, 38, 26), 0.50)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(1, 12):
        v = k / 12.0
        t.line([(0.0, v), (1.0, v)], mix(col, dark, 0.25), 0.8)
    rows = 4
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.6)
        t.line([(0.0, v0 + 0.012), (1.0, v0 + 0.012)], mix(light, (255, 250, 235), 0.25), 0.9)
        off = 0.5 if r % 2 else 0.0
        for k in range(-1, 3):
            u0 = k * 0.5 + off
            u1 = u0 + 0.5
            a, b = max(0.0, u0), min(1.0, u1)
            if b - a < 0.05:
                continue
            bc = mix(col, light if (r + k) % 2 == 0 else dark, 0.20)
            t.rect(a + 0.010, v0 + 0.022, b - 0.010, v1 - 0.022, bc)
            t.rect(a + 0.010, v0 + 0.022, b - 0.010, v0 + 0.022 + (v1 - v0) * 0.24,
                   mix(bc, light, 0.45))
            t.rect(a + 0.010, v1 - 0.022 - (v1 - v0) * 0.20, b - 0.010, v1 - 0.022,
                   mix(bc, dark, 0.40))
            if u0 > 0.0:
                t.line([(u0, v0 + 0.02), (u0, v1 - 0.02)], deep, 1.4)
            if u1 < 1.0:
                t.line([(u1, v0 + 0.02), (u1, v1 - 0.02)], deep, 1.4)
            for su in ((a + 0.06 + 0.07 * j) for j in range(int((b - a - 0.10) / 0.07) + 1)):
                t.line([(su, v0 + 0.030), (su + 0.028, v0 + 0.030)], deep, 1.2)
    t.ell(0.72, 0.16, 0.05, 0.035, mix(SAND_D, deep, 0.30))
    t.ell(0.72, 0.16, 0.03, 0.020, mix(col, light, 0.35))
    for (fu, fv) in ((0.04, 0.04), (0.96, 0.04), (0.04, 0.96), (0.96, 0.96)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, deep)


def paint_fillcaps(t, col, rng):
    # GROUND-PASS-7: 3 clean value bands, crisp pad seams, 4 caps, bolts.
    light = mix(col, (156, 168, 180), 0.42)
    dark = mix(col, (22, 28, 34), 0.42)
    deep = mix(col, (14, 18, 22), 0.55)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for v in (0.25, 0.75):
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.35), 1.2)
    for u in (0.33, 0.67):
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.30), 1.0)
    for cu in (0.2, 0.4, 0.6, 0.8):
        cv = 0.5
        t.ell(cu + 0.004, cv + 0.010, 0.058, 0.175, mix(deep, col, 0.25))
        t.ell(cu, cv, 0.054, 0.165, RUST)
        t.ell(cu, cv, 0.046, 0.145, mix(col, (110, 122, 136), 0.35))
        t.ell(cu - 0.006, cv - 0.030, 0.036, 0.100, mix(col, light, 0.42))
        t.ring(cu, cv, 0.040, 0.128, deep, 1.6, 24)
        t.ell(cu, cv, 0.014, 0.045, mix(col, RUST, 0.45))
        t.ell(cu, cv, 0.007, 0.022, deep)
        t.line([(cu - 0.030, cv + 0.030), (cu + 0.030, cv + 0.030)], deep, 1.4)
    for (fu, fv) in ((0.04, 0.06), (0.96, 0.06), (0.04, 0.94), (0.96, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(H("#56606A"), (200, 208, 214), 0.35))


def paint_column(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp shaft shading, bolts.
    light = mix(col, (226, 232, 238), 0.42)
    dark = mix(col, (46, 54, 64), 0.40)
    deep = mix(col, (28, 34, 42), 0.52)
    st_l = mix(col, light, 0.55)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 0.10, 1.0, mix(dark, deep, 0.30))
    t.rect(0.10, 0.0, 0.26, 1.0, mix(col, light, 0.25))
    t.rect(0.88, 0.0, 1.0, 1.0, mix(dark, deep, 0.42))
    t.rect(0.0, 0.0, 1.0, 0.06, mix(dark, deep, 0.35))
    t.rect(0.0, 0.06, 1.0, 0.085, mix(col, light, 0.30))
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, OIL, 0.35))
    for uu in (0.30, 0.50, 0.70):
        t.ell(uu, 0.50, 0.035, 0.018, deep)
        t.ell(uu - 0.006, 0.494, 0.014, 0.008, st_l)


def paint_pole(t, col, rng):
    # WALLS-PASS-6: 3 clean value bands, crisp grain lines, bracket notches.
    light = mix(col, THRESH, 0.58)
    dark = mix(col, SCORCH, 0.48)
    deep = mix(SCORCH, (12, 10, 8), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(4):
        u = 0.18 + k * 0.21
        t.line([(u, 0.04), (u + 0.02, 0.96)], mix(col, deep, 0.30), 1.2)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, THRESH, 0.30))
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.40))
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    for v in (0.12, 0.16):
        t.line([(0.05, v), (0.95, v)], deep, 1.4)
    for (fu, fv) in ((0.50, 0.06), (0.50, 0.94)):
        t.rect(fu - 0.05, fv - 0.012, fu + 0.05, fv + 0.012, deep)
        t.rect(fu - 0.03, fv - 0.006, fu + 0.03, fv + 0.006, mix(H("#56606A"), (200, 208, 214), 0.35))


def paint_doorhead(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp seams, scorched end.
    light = mix(col, THRESH, 0.58)
    dark = mix(col, SCORCH, 0.48)
    deep = mix(SCORCH, (12, 10, 8), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(light, THRESH, 0.30))
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.35))
    for u in (0.14, 0.50, 0.86):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.30), 0.8)
    t.poly([(0.80, 0.0), (1.0, 0.0), (1.0, 1.0), (0.86, 1.0), (0.90, 0.55), (0.82, 0.25)], SCORCH)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(H("#56606A"), (200, 208, 214), 0.35))


def paint_threshold(t, col, rng):
    # DOORS-PASS-5: 3 clean value bands, crisp grain lines, fasteners.
    light = mix(col, (232, 206, 172), 0.42)
    dark = mix(col, WOOD, 0.52)
    deep = mix(WOOD, (18, 14, 10), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.12, light)
    t.rect(0.0, 0.84, 1.0, 1.0, deep)
    t.rect(0.16, 0.34, 0.84, 0.66, mix(col, light, 0.40))
    for v in (0.24, 0.50, 0.76):
        t.line([(0.04, v), (0.96, v)], mix(dark, deep, 0.30), 1.2)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(H("#56606A"), (200, 208, 214), 0.35))


D = {
    "Apron": paint_apron, "Canopy": paint_canopy, "Canopy_Fascia": paint_fascia,
    "Canopy_Cap": paint_canopy_cap, "Kiosk_Body": paint_kiosk, "Kiosk_Roof": paint_roof,
    "Pump_00": paint_pump, "Pump_01": paint_pump, "Pump_10": paint_pump, "Pump_11": paint_pump,
    "Kiosk_DoorLeaf": paint_door, "Kiosk_DoorThreshold": paint_threshold,
    "Kiosk_DoorHead": paint_doorhead, "Kiosk_WinGlass": paint_win_front,
    "Kiosk_SideWin": paint_win_side, "Pylon_Pole": paint_pole, "Pylon_Sign": paint_pylon_sign,
    "Sandbags_A": paint_sandbags, "Sandbags_B": paint_sandbags, "FillCaps": paint_fillcaps,
    "Island_0": paint_island, "Island_1": paint_island,
    "Column_00": paint_column, "Column_01": paint_column, "Column_10": paint_column,
    "Column_11": paint_column, "Column_20": paint_column, "Column_21": paint_column,
}

CREAM_FRAME = {"Kiosk_WinGlass", "Kiosk_SideWin"}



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
    rng = random.Random(0x7EDC1)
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
