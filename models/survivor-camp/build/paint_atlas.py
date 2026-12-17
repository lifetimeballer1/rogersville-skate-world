"""# fixpass1-survivor-camp-atlas
Hand-painted 1024 px atlas for survivor-camp (system Python + PIL).

26 tiles: Tent_A, Tent_B, Wall_Back 256 px; Gate_Leaf, Tower_Cabin, Tower_Roof,
Wall_L, Wall_R 192 px; Camp_Tarp_Ground, Tower_Platform, Trader_Counter,
Trader_Canopy, Wall_Front_L, Wall_Front_R, Campfire_Ring, Stash_Crate 160 px;
Gate_Post_L, Gate_Post_R, Tower_Post_1..4, Campfire_Logs 128 px;
Gate_Crossbar, Trader_Post_L, Trader_Post_R 96 px. Every tile gets 3 hard
value bands, hatching on the dark step and edge wear. Palette from the spec:
dirt/tarp pad #8C7A64 + #6A5A4A; scrap walls #7E8890 + #A6512A rust +
#6A5040 planks; gate posts #6A5040 + #E8A43A hazard paint; crossbar/legs
#6A5040; platform #907060 + #6A5040; tower cabin #6A5040 + #B59E78 tarp;
tin roof #8B939C + #A6512A rust; Tent_A #6E7048/#4E5434/#8C8F63; Tent_B
#B59E78/#7C6A4E/#D6C3A3; counter #907060 + #6A5040; canopy #B59E78 +
#6E7048 patch; campfire ring #7A756C + #56606A; charred logs #43332A +
#2E2E2C (no flame, no emission); stash crate #6A5040 + #56606A brackets +
#6E7048 tarp. No signs, no lettering, no readable text anywhere.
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
                   "survivor-camp-paint.png")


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
        """Stitched line: short dashes along each segment."""
        for i in range(len(pts) - 1):
            u0, v0 = pts[i]
            u1, v1 = pts[i + 1]
            du, dv = u1 - u0, v1 - v0
            ln = math.hypot(du, dv)
            if ln < 1e-6:
                continue
            nu, nv = du / ln, dv / ln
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
STEEL = H("#7E8890")
RUST = H("#A6512A")
WOOD = H("#6A5040")
WOOD_L = H("#907060")
WOOD_D = H("#43332A")
CREAM = H("#D6C3A3")
TIN = H("#8B939C")
SAND = H("#B59E78")
SAND_D = H("#7C6A4E")
OLIVE = H("#6E7048")
OLIVE_D = H("#4E5434")
OLIVE_L = H("#8C8F63")
DANGER = H("#E8A43A")
STONE = H("#7A756C")
SLATE = H("#56606A")
CHAR = H("#2E2E2C")


def paint_pad(t, col, rng):
    light = mix(col, (226, 212, 190), 0.40)
    dark = mix(col, CONC_D, 0.62)
    deep = mix(CONC_D, (36, 30, 24), 0.48)
    tarp = mix(CONC_D, SLATE, 0.38)
    tarp_l = mix(CONC_D, SAND_D, 0.40)
    bands_v(t, col, rng, light, dark)
    # packed dirt: footprint and cart scuffs from the gate (front = v 0) inward
    t.poly([(0.40, 0.0), (0.60, 0.0), (0.62, 0.36), (0.60, 0.58), (0.40, 0.58), (0.38, 0.34)],
           mix(col, light, 0.26))
    t.poly([(0.46, 0.54), (0.56, 0.54), (0.56, 0.62), (0.46, 0.62)], mix(col, light, 0.30))
    t.poly([(0.56, 0.60), (0.76, 0.80), (0.80, 0.76), (0.62, 0.56)], mix(col, light, 0.24))
    t.poly([(0.40, 0.58), (0.34, 0.58), (0.26, 0.34), (0.30, 0.32)], mix(col, light, 0.22))
    # stitched tarp pad in the middle (painted cloth, not geometry)
    tu0, tv0, tu1, tv1 = 0.29, 0.18, 0.72, 0.70
    t.rect(tu0 + 0.008, tv0 + 0.010, tu1 + 0.008, tv1 + 0.010, deep)
    t.rect(tu0, tv0, tu1, tv1, tarp)
    t.rect(tu0, tv0, tu1, tv0 + (tv1 - tv0) * 0.22, tarp_l)
    t.rect(tu0, tv1 - (tv1 - tv0) * 0.20, tu1, tv1, mix(tarp, CONC_D, 0.45))
    t.dash([(tu0 + 0.02, tv0 + 0.03), (tu1 - 0.02, tv0 + 0.03)], mix(CREAM, tarp, 0.35), 1.2, 0.025, 0.022)
    t.dash([(tu0 + 0.02, tv1 - 0.03), (tu1 - 0.02, tv1 - 0.03)], mix(CREAM, tarp, 0.35), 1.2, 0.025, 0.022)
    t.dash([(tu0 + 0.02, tv0 + 0.03), (tu0 + 0.02, tv1 - 0.03)], mix(CREAM, tarp, 0.35), 1.2, 0.025, 0.022)
    t.dash([(tu1 - 0.02, tv0 + 0.03), (tu1 - 0.02, tv1 - 0.03)], mix(CREAM, tarp, 0.35), 1.2, 0.025, 0.022)
    for k in (0.42, 0.58):
        t.line([(tu0 + 0.02, tv0 + (tv1 - tv0) * k), (tu1 - 0.02, tv0 + (tv1 - tv0) * k + 0.012)],
               mix(tarp, CONC_D, 0.45), 1.3)
        t.line([(tu0 + (tu1 - tu0) * k, tv0 + 0.02), (tu0 + (tu1 - tu0) * k - 0.01, tv1 - 0.02)],
               mix(tarp, CONC_D, 0.45), 1.3)
    t.blobs(mix(tarp_l, tarp, 0.4), 5, 0.32, 0.22, 0.68, 0.48, 0.030)
    # damp ring around the campfire spot (u 0.443, v 0.333) and dirt spots
    t.ell(0.443, 0.333, 0.13, 0.11, mix(dark, deep, 0.35))
    t.ell(0.443, 0.333, 0.075, 0.062, mix(deep, CHAR, 0.35))
    # puddles, tracks, stones
    for _ in range(3):
        cu = rng.uniform(0.08, 0.92)
        cv = rng.uniform(0.10, 0.90)
        ru = rng.uniform(0.045, 0.085)
        rv = ru * 0.6
        t.ell(cu, cv, ru, rv, mix(col, SLATE, 0.42))
        t.ell(cu, cv - rv * 0.25, ru * 0.66, rv * 0.45, mix(col, light, 0.42))
        t.line([(cu - ru * 0.5, cv), (cu + ru * 0.4, cv - rv * 0.15)], mix(light, (240, 240, 230), 0.28), 1.0)
    for _ in range(10):
        u = rng.uniform(0.04, 0.94)
        v = rng.uniform(0.04, 0.94)
        t.ell(u, v, 0.014, 0.010, mix(col, light if rng.random() < 0.5 else dark, 0.45))
    for _ in range(8):
        u = rng.uniform(0.06, 0.86)
        v = rng.uniform(0.04, 0.80)
        t.ell(u, v, 0.016, 0.009, mix(col, dark, 0.42))
        t.ell(u + 0.035, v + 0.004, 0.016, 0.009, mix(col, dark, 0.42))
    t.blobs(mix(dark, deep, 0.35), 8, 0.04, 0.82, 0.96, 0.99, 0.030)
    t.blobs(mix(col, light, 0.42), 8, 0.04, 0.03, 0.96, 0.24, 0.030)
    cracks(t, rng, deep, 3, 0.06, 0.94, 0.2, 0.8)
    t.hatch(0.02, 0.03, 0.97, 0.20, mix(light, (255, 246, 226), 0.22), 9, 0.10, -0.5, 1.15)
    t.hatch(0.02, 0.82, 0.97, 0.99, deep, 12, 0.11, -0.7, 1.3)
    t.wear(light, 4, 1.4)


def paint_scrap_wall(t, col, rng, variant=0):
    light = mix(col, (206, 216, 224), 0.40)
    dark = mix(col, SLATE, 0.58)
    deep = mix(SLATE, (18, 22, 26), 0.48)
    wl = mix(WOOD, (176, 140, 108), 0.36)
    wd = mix(WOOD_D, (20, 14, 10), 0.40)
    bands_v(t, col, rng, light, dark)
    # corrugated sheet: vertical ribs over the upper part
    rib_bot = 0.64 if variant == 0 else (0.54 if variant == 1 else 0.60)
    nrib = 16
    for k in range(nrib):
        u = (k + 0.5) / nrib
        t.line([(u - 0.018, 0.0), (u - 0.018, rib_bot)], mix(dark, deep, 0.30), 1.4)
        t.line([(u + 0.018, 0.0), (u + 0.018, rib_bot)], mix(col, light, 0.45), 1.0)
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.5)
    t.rect(0.0, rib_bot - 0.03, 1.0, rib_bot + 0.01, mix(dark, deep, 0.42))
    t.line([(0.0, rib_bot), (1.0, rib_bot)], deep, 1.8)
    # scrap plank wainscot below the sheet (painted boards #6A5040)
    t.rect(0.0, rib_bot + 0.01, 1.0, 1.0, WOOD)
    nb = 14
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        bc = mix(WOOD, wl if (k + variant) % 3 == 0 else wd, rng.uniform(0.12, 0.30))
        t.rect(u0 + 0.004, rib_bot + 0.02, u1 - 0.004, 0.985, bc)
        t.rect(u0 + 0.004, rib_bot + 0.02, u1 - 0.004, rib_bot + 0.07, mix(bc, wl, 0.40))
        t.line([(u0, rib_bot + 0.01), (u0, 1.0)], deep, 1.4)
        nail(t, u0 + 0.022, rib_bot + 0.06, deep, mix(STEEL, (226, 232, 238), 0.4))
        nail(t, u0 + 0.022, 0.95, deep, mix(STEEL, (226, 232, 238), 0.4))
    t.line([(0.0, 0.995), (1.0, 0.995)], deep, 1.6)
    # patched sheet or plank boards in the upper field
    if variant == 0:
        pu0, pv0, pu1, pv1 = 0.10, 0.10, 0.40, 0.46
    elif variant == 1:
        pu0, pv0, pu1, pv1 = 0.56, 0.08, 0.88, 0.44
    else:
        pu0, pv0, pu1, pv1 = 0.62, 0.14, 0.90, 0.50
    t.rect(pu0 + 0.006, pv0 + 0.008, pu1 + 0.006, pv1 + 0.008, deep)
    t.rect(pu0, pv0, pu1, pv1, mix(WOOD, wl, 0.30))
    t.rect(pu0, pv0, pu1, pv0 + (pv1 - pv0) * 0.25, mix(WOOD, wl, 0.52))
    for k in range(1, 4):
        uu = pu0 + (pu1 - pu0) * k / 4.0
        t.line([(uu, pv0), (uu, pv1)], deep, 1.4)
    t.line([(pu0, pv1), (pu1, pv1)], deep, 1.8)
    t.line([(pu0, pv0), (pu0, pv1)], deep, 1.8)
    t.line([(pu1, pv0), (pu1, pv1)], deep, 1.8)
    for cu in (pu0 + 0.03, pu1 - 0.03):
        nail(t, cu, pv0 + 0.045, deep, mix(STEEL, (226, 232, 238), 0.4))
        nail(t, cu, pv1 - 0.05, deep, mix(STEEL, (226, 232, 238), 0.4))
    # rust blooms, streaks under bolts and sheet edge
    for _ in range(7):
        u = rng.uniform(0.05, 0.92)
        t.blobs(mix(RUST, col, rng.uniform(0.05, 0.30)), 1, u, rng.uniform(0.08, rib_bot - 0.10), u + 0.02,
                rib_bot - 0.02, rng.uniform(0.030, 0.060))
    for _ in range(7):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.08, rib_bot - 0.12)
        t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 + rng.uniform(0.10, 0.24))],
               mix(RUST, col, rng.uniform(0.10, 0.40)), rng.uniform(1.2, 2.1))
    t.rect(0.0, rib_bot - 0.08, 1.0, rib_bot - 0.03, mix(RUST, WOOD, 0.30))
    # bolt heads along the top rail and the sheet lower edge
    for k in range(1, 12):
        u = k / 12.0
        t.ell(u, 0.10, 0.009, 0.014, deep)
        t.ell(u - 0.002, 0.096, 0.004, 0.007, mix(light, (240, 246, 250), 0.35))
        t.ell(u, rib_bot - 0.075, 0.009, 0.014, deep)
        t.ell(u - 0.002, rib_bot - 0.079, 0.004, 0.007, mix(light, (240, 246, 250), 0.35))
    # weather streaks, dents, hatching
    for _ in range(5):
        u = rng.uniform(0.05, 0.95)
        t.line([(u, 0.07), (u + rng.uniform(-0.01, 0.01), rng.uniform(0.28, rib_bot - 0.04))],
               mix(dark, deep, rng.uniform(0.25, 0.5)), rng.uniform(1.0, 1.8))
    t.blobs(mix(dark, deep, 0.40), 6, 0.03, 0.10, 0.96, rib_bot - 0.06, 0.020)
    t.blobs(mix(col, light, 0.45), 5, 0.04, 0.08, 0.96, rib_bot - 0.06, 0.018)
    t.blobs(mix(wd, deep, 0.35), 8, 0.03, rib_bot + 0.06, 0.96, 0.98, 0.022)
    t.blobs(mix(WOOD, wl, 0.50), 6, 0.04, rib_bot + 0.06, 0.96, 0.60, 0.020)
    t.hatch(0.02, 0.08, 0.96, rib_bot - 0.10, deep, 9, 0.10, -0.6, 1.2)
    t.hatch(0.02, rib_bot + 0.05, 0.96, 0.99, deep, 11, 0.10, -0.7, 1.25)
    t.hatch(0.04, 0.04, 0.84, 0.20, mix(light, (255, 252, 240), 0.22), 6, 0.08, -0.5, 1.05)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_wall_back(t, col, rng):
    paint_scrap_wall(t, col, rng, 0)


def paint_wall_side(t, col, rng):
    paint_scrap_wall(t, col, rng, 1)


def paint_wall_front(t, col, rng):
    paint_scrap_wall(t, col, rng, 2)


def paint_gate_post(t, col, rng):
    light = mix(col, (208, 174, 136), 0.40)
    dark = mix(col, (26, 18, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    hz = DANGER
    hz_l = mix(DANGER, (255, 232, 160), 0.42)
    hz_d = mix(DANGER, (110, 66, 18), 0.55)
    hz_dark = mix(WOOD_D, SLATE, 0.35)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 10)
    # hazard paint bands (#E8A43A) with diagonal dark stripes: top 0.02..0.24 and 0.74..0.96
    for (v0, v1) in ((0.02, 0.24), (0.74, 0.96)):
        t.rect(0.0, v0, 1.0, v1, hz)
        h = v1 - v0
        t.rect(0.0, v0, 1.0, v0 + h * 0.30, hz_l)
        t.rect(0.0, v1 - h * 0.26, 1.0, v1, hz_d)
        step = 0.16
        for k in range(-2, 9):
            a = k * step
            t.poly([(a, v0), (a + step * 0.45, v0), (a + step * 0.45 + h * 0.9, v1), (a + h * 0.9, v1)],
                   hz_dark)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
        # chipped paint
        t.blobs(mix(hz_d, WOOD, 0.65), 5, 0.05, v0 + 0.02, 0.95, v1 - 0.02, 0.018)
        t.blobs(hz_l, 4, 0.05, v0 + 0.02, 0.95, v1 - 0.04, 0.016)
        t.hatch(0.03, v1 - h * 0.34, 0.96, v1 - 0.01, deep, 6, 0.08, -0.7, 1.1)
    # middle wood shaft: bolts, grain, cracks, damp foot
    t.rect(0.0, 0.24, 1.0, 0.26, deep)
    t.rect(0.0, 0.72, 1.0, 0.74, deep)
    for vv in (0.34, 0.52, 0.66):
        nail(t, 0.5, vv, deep, mix(STEEL, (226, 232, 238), 0.42), 0.016, 0.024)
    t.blobs(mix(light, (255, 244, 224), 0.25), 5, 0.08, 0.28, 0.4, 0.70, 0.022)
    t.blobs(mix(dark, deep, 0.40), 6, 0.04, 0.30, 0.96, 0.70, 0.024)
    cracks(t, rng, deep, 2, 0.1, 0.9, 0.30, 0.70)
    t.hatch(0.03, 0.28, 0.42, 0.70, mix(light, (255, 246, 230), 0.22), 6, 0.09, -0.55, 1.1)
    t.hatch(0.56, 0.28, 0.96, 0.70, deep, 7, 0.10, -0.7, 1.2)
    t.hatch(0.03, 0.80, 0.96, 0.93, deep, 6, 0.08, -0.65, 1.1)
    t.wear(light, 4, 1.4)


def paint_gate_leaf(t, col, rng):
    light = mix(col, (206, 170, 132), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    st = STEEL
    st_l = mix(STEEL, (224, 232, 238), 0.42)
    st_d = mix(STEEL, SLATE, 0.62)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 14)
    # 7 vertical boards (geometry adds vertical plank ridges)
    nb = 7
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.06), (u, 0.97)], deep, 1.8)
        t.line([(u + 0.008, 0.06), (u + 0.008, 0.97)], mix(col, light, 0.32), 0.9)
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        if k % 3 == 0:
            t.rect(u0 + 0.01, 0.10, u1 - 0.01, 0.94, mix(col, light, 0.14))
    for v in (0.08, 0.92):
        nail(t, 0.04, v, deep, st_l)
        nail(t, 0.54, v, deep, st_l)
        nail(t, 0.96, v, deep, st_l)
    # diagonal brace plank from lower-left to upper-right
    t.poly([(0.06, 0.86), (0.12, 0.92), (0.94, 0.16), (0.88, 0.10)], mix(WOOD_L, col, 0.30))
    t.poly([(0.06, 0.86), (0.12, 0.92), (0.56, 0.50), (0.50, 0.44)], mix(WOOD_L, col, 0.10))
    t.line([(0.06, 0.86), (0.94, 0.16)], deep, 1.7)
    t.line([(0.12, 0.92), (0.88, 0.10)], deep, 1.7)
    for (cu, cv) in ((0.14, 0.82), (0.50, 0.48), (0.84, 0.17)):
        nail(t, cu, cv, deep, st_l)
    # tin patch sheet lower right (#7E8890) with ribs and rust streaks
    su0, sv0, su1, sv1 = 0.58, 0.50, 0.94, 0.88
    t.rect(su0 + 0.006, sv0 + 0.008, su1 + 0.006, sv1 + 0.008, deep)
    t.rect(su0, sv0, su1, sv1, st)
    for k in range(1, 6):
        uu = su0 + (su1 - su0) * k / 6.0
        t.line([(uu, sv0), (uu, sv1)], st_d, 1.3)
        t.line([(uu + 0.008, sv0), (uu + 0.008, sv1)], st_l, 0.9)
    t.rect(su0, sv0, su1, sv0 + (sv1 - sv0) * 0.24, mix(st, (226, 234, 240), 0.38))
    t.rect(su0, sv1 - (sv1 - sv0) * 0.22, su1, sv1, st_d)
    for (cu, cv) in ((su0 + 0.03, sv0 + 0.035), (su1 - 0.03, sv0 + 0.035), (su0 + 0.03, sv1 - 0.035),
                     (su1 - 0.03, sv1 - 0.035)):
        nail(t, cu, cv, deep, st_l, 0.014, 0.020)
    for _ in range(4):
        u = rng.uniform(su0 + 0.04, su1 - 0.04)
        t.line([(u, rng.uniform(sv0 + 0.04, sv0 + 0.16)), (u + rng.uniform(-0.01, 0.01),
                                                             rng.uniform(sv1 - 0.14, sv1 - 0.02))],
               mix(RUST, st, rng.uniform(0.10, 0.40)), rng.uniform(1.3, 2.1))
    t.blobs(mix(RUST, st, 0.25), 4, su0 + 0.03, sv1 - 0.14, su1 - 0.03, sv1 - 0.02, 0.028)
    t.line([(su0, sv0), (su1, sv0)], deep, 1.7)
    t.line([(su0, sv1), (su1, sv1)], deep, 1.7)
    t.line([(su0, sv0), (su0, sv1)], deep, 1.7)
    t.line([(su1, sv0), (su1, sv1)], deep, 1.7)
    # hinge straps on the left edge and latch plate on the right
    for vv in (0.20, 0.74):
        t.rect(0.0, vv, 0.15, vv + 0.07, st_d)
        t.rect(0.0, vv, 0.15, vv + 0.02, st_l)
        t.line([(0.0, vv), (0.15, vv)], deep, 1.4)
        t.line([(0.0, vv + 0.07), (0.15, vv + 0.07)], deep, 1.4)
        t.line([(0.15, vv), (0.15, vv + 0.07)], deep, 1.4)
        nail(t, 0.045, vv + 0.035, deep, st_l, 0.014, 0.020)
        nail(t, 0.105, vv + 0.035, deep, st_l, 0.014, 0.020)
    t.rect(0.84, 0.44, 0.93, 0.56, st_d)
    t.rect(0.84, 0.44, 0.93, 0.465, st_l)
    t.line([(0.84, 0.44), (0.93, 0.44)], deep, 1.4)
    t.line([(0.84, 0.56), (0.93, 0.56)], deep, 1.4)
    t.ell(0.885, 0.50, 0.020, 0.030, deep)
    t.ell(0.880, 0.492, 0.009, 0.013, st_l)
    # top and bottom rails shading, kick scuffs, rust, hatching
    t.rect(0.0, 0.0, 1.0, 0.05, mix(col, light, 0.24))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.035, 1.0, mix(col, dark, 0.32))
    t.rect(0.965, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    t.blobs(mix(dark, deep, 0.38), 7, 0.04, 0.88, 0.96, 0.99, 0.024)
    t.blobs(mix(col, light, 0.45), 6, 0.04, 0.06, 0.96, 0.20, 0.020)
    t.blobs(mix(RUST, col, 0.30), 5, 0.03, 0.82, 0.40, 0.98, 0.026)
    t.hatch(0.03, 0.06, 0.96, 0.22, mix(light, (255, 246, 230), 0.22), 7, 0.09, -0.55, 1.1)
    t.hatch(0.03, 0.86, 0.96, 0.98, deep, 9, 0.10, -0.7, 1.25)
    t.hatch(0.02, 0.08, 0.12, 0.90, deep, 6, 0.09, -0.8, 1.15)
    t.hatch(0.88, 0.08, 0.98, 0.90, deep, 5, 0.09, -0.8, 1.15)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_crossbar(t, col, rng):
    light = mix(col, (208, 172, 134), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    st = SLATE
    st_l = mix(STEEL, (226, 234, 240), 0.42)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 10)
    # iron straps near both ends
    for (u0, u1) in ((0.05, 0.15), (0.85, 0.95)):
        t.rect(u0, 0.0, u1, 1.0, st)
        t.rect(u0, 0.0, u0 + (u1 - u0) * 0.3, 1.0, mix(st, (206, 218, 226), 0.40))
        t.rect(u1 - (u1 - u0) * 0.2, 0.0, u1, 1.0, mix(st, (20, 24, 28), 0.42))
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.6)
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.6)
        nail(t, (u0 + u1) * 0.5, 0.25, deep, st_l, 0.014, 0.022)
        nail(t, (u0 + u1) * 0.5, 0.75, deep, st_l, 0.014, 0.022)
        t.hatch(u0 + 0.01, 0.56, u1 - 0.01, 0.94, deep, 4, 0.07, -0.7, 1.05)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.26))
    t.rect(0.0, 0.90, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.5)
    t.blobs(mix(dark, deep, 0.35), 5, 0.18, 0.56, 0.84, 0.88, 0.026)
    t.blobs(mix(col, light, 0.48), 5, 0.18, 0.08, 0.84, 0.42, 0.024)
    cracks(t, rng, deep, 2, 0.18, 0.82, 0.15, 0.85)
    t.hatch(0.17, 0.05, 0.84, 0.24, mix(light, (255, 246, 230), 0.22), 6, 0.09, -0.5, 1.1)
    t.hatch(0.17, 0.72, 0.84, 0.97, deep, 7, 0.09, -0.65, 1.2)
    t.wear(light, 4, 1.4)


def paint_tower_post(t, col, rng):
    light = mix(col, (208, 172, 134), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    st = SLATE
    st_l = mix(STEEL, (226, 234, 240), 0.42)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    for vv in (0.10, 0.90):
        t.rect(0.0, vv - 0.05, 1.0, vv + 0.05, st)
        t.rect(0.0, vv - 0.05, 1.0, vv - 0.028, mix(st, (206, 218, 226), 0.40))
        t.line([(0.0, vv - 0.05), (1.0, vv - 0.05)], deep, 1.4)
        t.line([(0.0, vv + 0.05), (1.0, vv + 0.05)], deep, 1.4)
        nail(t, 0.30, vv, deep, st_l, 0.014, 0.022)
        nail(t, 0.70, vv, deep, st_l, 0.014, 0.022)
    # diagonal brace shadow marks on the shaft and bolt rows
    for vv in (0.30, 0.50, 0.70):
        t.line([(0.06, vv + 0.05), (0.94, vv - 0.05)], mix(dark, deep, 0.30), 1.3)
        nail(t, 0.50, vv, deep, st_l, 0.012, 0.018)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(col, light, 0.24))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.05, 1.0, mix(col, dark, 0.30))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(col, dark, 0.38))
    t.blobs(mix(dark, deep, 0.38), 6, 0.04, 0.86, 0.96, 0.98, 0.022)
    t.blobs(mix(col, light, 0.46), 5, 0.04, 0.16, 0.96, 0.44, 0.020)
    cracks(t, rng, deep, 2, 0.08, 0.92, 0.16, 0.88)
    t.hatch(0.03, 0.06, 0.36, 0.44, mix(light, (255, 246, 230), 0.22), 6, 0.09, -0.55, 1.1)
    t.hatch(0.60, 0.50, 0.96, 0.90, deep, 7, 0.10, -0.7, 1.2)
    t.wear(light, 4, 1.4)


def paint_tower_platform(t, col, rng):
    light = mix(col, (226, 196, 160), 0.40)
    dark = mix(col, WOOD, 0.62)
    deep = mix(WOOD, (18, 12, 8), 0.46)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 10)
    # 9 deck boards across (u), staggered butt joints
    nb = 9
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.30), 0.9)
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        t.rect(u0 + 0.008, 0.03, u1 - 0.008, 0.97, mix(col, light if k % 2 else dark, rng.uniform(0.10, 0.20)))
        vj = rng.uniform(0.30, 0.70)
        t.line([(u0, vj), (u1, vj)], deep, 1.4)
        nail(t, u0 + 0.030, vj - 0.03, deep, mix(STEEL, (226, 234, 240), 0.42))
        nail(t, u0 + 0.030, vj + 0.03, deep, mix(STEEL, (226, 234, 240), 0.42))
    # edge rim board shading, worn lookout centre
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.line([(0.0, 0.035), (1.0, 0.035)], deep, 1.5)
    t.line([(0.0, 0.965), (1.0, 0.965)], deep, 1.5)
    t.ell(0.5, 0.50, 0.25, 0.25, mix(col, light, 0.30))
    t.blobs(mix(col, light, 0.50), 7, 0.30, 0.30, 0.70, 0.70, 0.030)
    t.blobs(mix(dark, deep, 0.36), 7, 0.04, 0.88, 0.96, 0.99, 0.026)
    t.blobs(mix(dark, deep, 0.30), 6, 0.04, 0.04, 0.96, 0.12, 0.022)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.12, 0.88)
    t.hatch(0.03, 0.04, 0.96, 0.22, mix(light, (255, 248, 232), 0.22), 8, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.80, 0.96, 0.99, deep, 10, 0.10, -0.7, 1.25)
    t.hatch(0.34, 0.34, 0.66, 0.64, mix(col, dark, 0.40), 5, 0.08, 0.70, 1.0)
    t.wear(light, 4, 1.4)


def paint_tower_cabin(t, col, rng):
    light = mix(col, (208, 172, 134), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    tp = SAND
    tp_l = mix(SAND, (240, 224, 192), 0.42)
    tp_d = mix(SAND, SAND_D, 0.55)
    tp_deep = mix(SAND_D, (44, 34, 24), 0.48)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    # vertical corner posts and board seams
    nb = 6
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.28), 0.9)
    # horizontal rail bands with dark lookout gaps (painted; rail gaps are paint)
    for r in range(1, 4):
        v = r / 4.0
        t.rect(0.0, v - 0.035, 1.0, v + 0.035, deep)
        t.rect(0.0, v - 0.035, 1.0, v - 0.020, mix(dark, deep, 0.35))
        t.line([(0.0, v + 0.035), (1.0, v + 0.035)], mix(col, light, 0.42), 1.6)
    # tarp patch draped over the top-right corner and a smaller one lower-left
    def tarp_patch(u0, v0, u1, v1):
        t.rect(u0 + 0.008, v0 + 0.010, u1 + 0.008, v1 + 0.010, deep)
        t.rect(u0, v0, u1, v1, tp)
        h = v1 - v0
        w = u1 - u0
        t.rect(u0, v0, u1, v0 + h * 0.28, tp_l)
        t.rect(u0, v1 - h * 0.22, u1, v1, tp_d)
        t.poly([(u0 + w * 0.3, v0), (u0 + w * 0.42, v0), (u0 + w * 0.22, v1), (u0 + w * 0.10, v1)], tp_d)
        t.poly([(u0 + w * 0.72, v0), (u0 + w * 0.80, v0), (u0 + w * 0.60, v1), (u0 + w * 0.52, v1)], tp_l)
        t.line([(u0, v0), (u1, v0)], tp_deep, 1.6)
        t.line([(u0, v1), (u1, v1)], tp_deep, 1.6)
        t.line([(u0, v0), (u0, v1)], tp_deep, 1.6)
        t.line([(u1, v0), (u1, v1)], tp_deep, 1.6)
        t.dash([(u0 + 0.015, v0 + 0.02), (u1 - 0.015, v0 + 0.02)], mix(CREAM, tp, 0.30), 1.2, 0.022, 0.020)
        t.dash([(u0 + 0.015, v1 - 0.02), (u1 - 0.015, v1 - 0.02)], mix(CREAM, tp, 0.30), 1.2, 0.022, 0.020)
        for (cu, cv) in ((u0 + 0.03, v0 + 0.04), (u1 - 0.03, v0 + 0.04), (u0 + 0.03, v1 - 0.04),
                         (u1 - 0.03, v1 - 0.04)):
            t.ell(cu, cv, 0.012, 0.018, tp_deep)
            t.ell(cu - 0.004, cv - 0.005, 0.005, 0.008, tp_l)
        t.hatch(u0 + 0.02, v1 - h * 0.32, u1 - 0.02, v1 - 0.02, tp_deep, 5, 0.07, -0.7, 1.05)
        t.hatch(u0 + 0.02, v0 + 0.03, u1 - 0.02, v0 + h * 0.30, mix(tp_l, (255, 250, 236), 0.22), 4, 0.07, -0.55, 1.0)

    tarp_patch(0.52, 0.04, 0.94, 0.40)
    tarp_patch(0.08, 0.56, 0.34, 0.84)
    # corner boards, bolts, weather
    t.rect(0.0, 0.0, 0.05, 1.0, mix(col, dark, 0.30))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(col, dark, 0.38))
    t.rect(0.0, 0.0, 1.0, 0.04, mix(col, light, 0.24))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    for vv in (0.12, 0.36, 0.60, 0.84):
        nail(t, 0.03, vv, deep, mix(STEEL, (226, 234, 240), 0.42), 0.011, 0.017)
        nail(t, 0.97, vv, deep, mix(STEEL, (226, 234, 240), 0.42), 0.011, 0.017)
    t.blobs(mix(dark, deep, 0.36), 7, 0.06, 0.86, 0.94, 0.99, 0.022)
    t.blobs(mix(col, light, 0.46), 6, 0.06, 0.08, 0.94, 0.30, 0.020)
    t.hatch(0.03, 0.05, 0.50, 0.28, mix(light, (255, 246, 230), 0.22), 7, 0.09, -0.55, 1.1)
    t.hatch(0.04, 0.78, 0.96, 0.98, deep, 8, 0.09, -0.7, 1.2)
    t.hatch(0.36, 0.40, 0.50, 0.96, deep, 6, 0.09, -0.7, 1.15)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_tower_roof(t, col, rng):
    light = mix(col, (216, 226, 234), 0.42)
    dark = mix(col, (26, 32, 40), 0.44)
    deep = mix(dark, (10, 14, 18), 0.45)
    rust = RUST
    bands_v(t, col, rng, light, dark)
    # 5 standing seams (vertical in u) and panel tint blocks
    ns = 5
    for k in range(ns):
        u0 = k / float(ns)
        u1 = (k + 1) / float(ns)
        if k % 2 == 0:
            t.rect(u0 + 0.01, 0.05, u1 - 0.01, 0.94, mix(col, light, 0.12))
    for k in range(1, ns):
        u = k / float(ns)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.9)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, light, 0.45), 1.0)
    t.rect(0.0, 0.0, 1.0, 0.07, light)
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.40))
    t.line([(0.0, 0.92), (1.0, 0.92)], deep, 1.6)
    # rust patches, streaks and dents
    for _ in range(4):
        cu = rng.uniform(0.08, 0.92)
        cv = rng.uniform(0.62, 0.94)
        t.ell(cu, cv, rng.uniform(0.05, 0.10), rng.uniform(0.03, 0.06), mix(rust, col, rng.uniform(0.10, 0.30)))
        t.ell(cu - 0.01, cv - 0.012, rng.uniform(0.03, 0.05), rng.uniform(0.015, 0.03),
              mix(rust, (236, 170, 120), 0.35))
    for _ in range(7):
        u = rng.uniform(0.06, 0.94)
        v0 = rng.uniform(0.10, 0.50)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.16, 0.36))],
               mix(rust, col, rng.uniform(0.10, 0.40)), rng.uniform(1.2, 2.2))
    for k in range(1, 9):
        u = k / 9.0
        t.ell(u, 0.13, 0.009, 0.014, deep)
        t.ell(u - 0.002, 0.126, 0.004, 0.007, mix(light, (244, 248, 252), 0.40))
        t.ell(u, 0.88, 0.009, 0.014, deep)
        t.ell(u - 0.002, 0.876, 0.004, 0.007, mix(light, (244, 248, 252), 0.40))
    t.blobs(mix(dark, deep, 0.40), 7, 0.03, 0.12, 0.96, 0.80, 0.020)
    t.blobs(mix(col, light, 0.48), 6, 0.04, 0.10, 0.96, 0.44, 0.020)
    t.hatch(0.03, 0.08, 0.96, 0.28, mix(light, (240, 248, 252), 0.22), 7, 0.09, -0.55, 1.1)
    t.hatch(0.03, 0.74, 0.96, 0.99, deep, 10, 0.10, -0.7, 1.25)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_canvas(t, col, rng, light, dark, deep, patch, patch_l, patch_d, seam, flap=False, patched=True):
    bands_v(t, col, rng, light, dark)
    # canvas panels: vertical seams with stitched lines
    npan = 5
    for k in range(1, npan):
        u = k / float(npan)
        t.line([(u, 0.02), (u, 0.98)], seam, 1.5)
        t.dash([(u + 0.014, 0.04), (u + 0.014, 0.96)], mix(col, light, 0.45), 1.0, 0.022, 0.020)
    # ridge cap / top hem and bottom hem
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.line([(0.0, 0.06), (1.0, 0.06)], seam, 1.5)
    t.dash([(0.0, 0.09), (1.0, 0.09)], light, 1.0, 0.03, 0.022)
    t.rect(0.0, 0.90, 1.0, 1.0, dark)
    t.line([(0.0, 0.90), (1.0, 0.90)], seam, 1.6)
    t.dash([(0.0, 0.875), (1.0, 0.875)], mix(col, light, 0.40), 1.0, 0.03, 0.022)
    # fold shading across the canvas slopes
    for k in range(3):
        v = 0.22 + k * 0.22
        t.line([(0.0, v), (0.5, v + 0.025), (1.0, v)], mix(col, dark, 0.35), 1.6)
        t.line([(0.0, v + 0.018), (0.5, v + 0.043), (1.0, v + 0.018)], mix(col, light, 0.30), 1.0)
    if patched:
        # stitched repair patches
        patches = [(0.08, 0.26, 0.30, 0.52), (0.64, 0.46, 0.88, 0.74)]
        for pi, (u0, v0, u1, v1) in enumerate(patches):
            pc = patch if pi == 0 else mix(patch, col, 0.35)
            pl = patch_l if pi == 0 else mix(patch_l, col, 0.35)
            pd = patch_d if pi == 0 else mix(patch_d, col, 0.35)
            t.rect(u0 + 0.008, v0 + 0.010, u1 + 0.008, v1 + 0.010, deep)
            t.rect(u0, v0, u1, v1, pc)
            h = v1 - v0
            t.rect(u0, v0, u1, v0 + h * 0.28, pl)
            t.rect(u0, v1 - h * 0.22, u1, v1, pd)
            t.line([(u0, v0), (u1, v0)], deep, 1.5)
            t.line([(u0, v1), (u1, v1)], deep, 1.5)
            t.line([(u0, v0), (u0, v1)], deep, 1.5)
            t.line([(u1, v0), (u1, v1)], deep, 1.5)
            t.dash([(u0 + 0.014, v0 + 0.018), (u1 - 0.014, v0 + 0.018)], pl, 1.1, 0.020, 0.018)
            t.dash([(u0 + 0.014, v1 - 0.018), (u1 - 0.014, v1 - 0.018)], pd, 1.1, 0.020, 0.018)
            t.dash([(u0 + 0.018, v0 + 0.014), (u0 + 0.018, v1 - 0.014)], pl, 1.1, 0.020, 0.018)
            t.dash([(u1 - 0.018, v0 + 0.014), (u1 - 0.018, v1 - 0.014)], pd, 1.1, 0.020, 0.018)
            t.blobs(mix(pd, deep, 0.35), 4, u0 + 0.03, v0 + 0.04, u1 - 0.03, v1 - 0.04, 0.022)
            t.blobs(pl, 3, u0 + 0.03, v0 + 0.03, u1 - 0.03, v0 + h * 0.40, 0.020)
    if flap:
        # painted tent opening flap at the bottom centre (no geometry)
        t.poly([(0.34, 0.98), (0.38, 0.70), (0.50, 0.60), (0.62, 0.70), (0.66, 0.98)], deep)
        t.poly([(0.37, 0.98), (0.405, 0.73), (0.50, 0.64), (0.595, 0.73), (0.63, 0.98)], seam)
        t.line([(0.34, 0.98), (0.38, 0.70), (0.50, 0.60), (0.62, 0.70), (0.66, 0.98)], deep, 1.8)
        t.dash([(0.36, 0.70), (0.50, 0.61), (0.64, 0.70)], light, 1.1, 0.022, 0.018)
        t.line([(0.50, 0.62), (0.46, 0.86)], mix(col, dark, 0.35), 1.4)
        t.line([(0.50, 0.62), (0.57, 0.84)], mix(seam, deep, 0.30), 1.4)
    # guy-line eyelets / pegs along the bottom hem
    for k in range(1, 7):
        u = k / 7.0
        t.ell(u, 0.945, 0.014, 0.022, deep)
        t.ell(u - 0.004, 0.940, 0.006, 0.010, mix(STEEL, (232, 238, 244), 0.42))
    # weather stains, scuffs, creases and hatching
    for _ in range(6):
        u = rng.uniform(0.05, 0.95)
        v0 = rng.uniform(0.10, 0.50)
        t.line([(u, v0), (u + rng.uniform(-0.08, 0.08), v0 + rng.uniform(0.12, 0.28))],
               mix(col, dark, rng.uniform(0.28, 0.50)), rng.uniform(1.1, 2.0))
    t.blobs(mix(dark, deep, 0.34), 8, 0.04, 0.84, 0.96, 0.99, 0.026)
    t.blobs(mix(col, light, 0.46), 7, 0.04, 0.08, 0.96, 0.30, 0.024)
    t.blobs(mix(col, dark, 0.38), 7, 0.04, 0.24, 0.96, 0.86, 0.022)
    t.hatch(0.03, 0.04, 0.96, 0.22, mix(light, (255, 250, 236), 0.22), 9, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.80, 0.96, 0.99, deep, 12, 0.11, -0.7, 1.3)
    t.hatch(0.03, 0.30, 0.96, 0.55, mix(col, dark, 0.45), 6, 0.08, 0.75, 1.0)
    t.wear(light, 4, 1.4)


def paint_tent_a(t, col, rng):
    light = mix(col, OLIVE_L, 0.42)
    dark = mix(col, OLIVE_D, 0.62)
    deep = mix(OLIVE_D, (16, 20, 10), 0.48)
    paint_canvas(t, col, rng, light, dark, deep,
                 patch=OLIVE_L, patch_l=mix(OLIVE_L, (214, 216, 172), 0.40),
                 patch_d=mix(OLIVE_D, OLIVE, 0.40), seam=mix(OLIVE_D, (14, 16, 10), 0.42))


def paint_tent_b(t, col, rng):
    light = mix(col, CREAM, 0.42)
    dark = mix(col, SAND_D, 0.62)
    deep = mix(SAND_D, (38, 28, 18), 0.48)
    paint_canvas(t, col, rng, light, dark, deep,
                 patch=CREAM, patch_l=mix(CREAM, (254, 248, 234), 0.40),
                 patch_d=mix(SAND_D, SAND, 0.40), seam=mix(SAND_D, (44, 32, 20), 0.42), flap=True)


def paint_counter(t, col, rng):
    light = mix(col, (238, 208, 170), 0.40)
    dark = mix(col, WOOD, 0.62)
    deep = mix(WOOD, (18, 12, 8), 0.46)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    # counter board seams (vertical) on the face, plank tints
    nb = 8
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.06), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.008, 0.06), (u + 0.008, 1.0)], mix(col, light, 0.30), 0.9)
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        if k % 2 == 0:
            t.rect(u0 + 0.008, 0.08, u1 - 0.008, 0.97, mix(col, light, 0.14))
    # thick counter top lip with shadow under it
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.rect(0.0, 0.06, 1.0, 0.11, mix(col, light, 0.30))
    t.rect(0.0, 0.11, 1.0, 0.17, mix(dark, deep, 0.30))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.7)
    t.line([(0.0, 0.17), (1.0, 0.17)], deep, 1.7)
    # apron shelf line and kick board
    t.rect(0.0, 0.62, 1.0, 0.66, mix(dark, deep, 0.30))
    t.line([(0.0, 0.62), (1.0, 0.62)], deep, 1.4)
    t.rect(0.0, 0.86, 1.0, 1.0, mix(col, dark, 0.42))
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.6)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    for k in range(1, nb, 1):
        u = k / float(nb)
        nail(t, u - 0.02, 0.08, deep, mix(STEEL, (226, 234, 240), 0.42), 0.010, 0.016)
        nail(t, u - 0.02, 0.84, deep, mix(STEEL, (226, 234, 240), 0.42), 0.010, 0.016)
    # worn counter lip, scuffs, stains, hatching
    t.blobs(mix(col, light, 0.55), 6, 0.06, 0.07, 0.94, 0.30, 0.022)
    t.blobs(mix(dark, deep, 0.36), 7, 0.04, 0.64, 0.96, 0.98, 0.024)
    cracks(t, rng, deep, 2, 0.08, 0.92, 0.20, 0.84)
    t.hatch(0.03, 0.07, 0.96, 0.16, mix(light, (255, 248, 232), 0.22), 6, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.88, 0.96, 0.99, deep, 9, 0.10, -0.7, 1.25)
    t.hatch(0.03, 0.66, 0.96, 0.84, mix(col, dark, 0.45), 6, 0.08, 0.75, 1.0)
    t.wear(light, 4, 1.4)


def paint_canopy(t, col, rng):
    light = mix(col, (240, 224, 192), 0.42)
    dark = mix(col, SAND_D, 0.62)
    deep = mix(SAND_D, (40, 30, 20), 0.48)
    pat = OLIVE
    pat_l = mix(OLIVE, OLIVE_L, 0.50)
    pat_d = mix(OLIVE, OLIVE_D, 0.60)
    bands_v(t, col, rng, light, dark)
    # tarp seams with stitching
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.5)
        t.dash([(u + 0.014, 0.04), (u + 0.014, 0.96)], light, 1.0, 0.024, 0.020)
    # sag shading and diagonal creases
    t.poly([(0.0, 0.5), (0.25, 0.46), (0.5, 0.50), (0.75, 0.46), (1.0, 0.50), (1.0, 0.60), (0.0, 0.60)],
           mix(col, dark, 0.30))
    for _ in range(4):
        u0 = rng.uniform(0.04, 0.62)
        v0 = rng.uniform(0.10, 0.80)
        t.line([(u0, v0), (u0 + rng.uniform(0.16, 0.30), v0 + rng.uniform(-0.08, 0.08))],
               mix(col, dark, rng.uniform(0.30, 0.50)), rng.uniform(1.2, 2.0))
    # olive repair patch (#6E7048) with stitches
    u0, v0, u1, v1 = 0.30, 0.24, 0.62, 0.74
    t.rect(u0 + 0.008, v0 + 0.010, u1 + 0.008, v1 + 0.010, deep)
    t.rect(u0, v0, u1, v1, pat)
    h = v1 - v0
    t.rect(u0, v0, u1, v0 + h * 0.28, pat_l)
    t.rect(u0, v1 - h * 0.22, u1, v1, pat_d)
    t.line([(u0, v0), (u1, v0)], deep, 1.6)
    t.line([(u0, v1), (u1, v1)], deep, 1.6)
    t.line([(u0, v0), (u0, v1)], deep, 1.6)
    t.line([(u1, v0), (u1, v1)], deep, 1.6)
    t.dash([(u0 + 0.016, v0 + 0.02), (u1 - 0.016, v0 + 0.02)], pat_l, 1.1, 0.022, 0.020)
    t.dash([(u0 + 0.016, v1 - 0.02), (u1 - 0.016, v1 - 0.02)], pat_d, 1.1, 0.022, 0.020)
    t.dash([(u0 + 0.02, v0 + 0.016), (u0 + 0.02, v1 - 0.016)], pat_l, 1.1, 0.022, 0.020)
    t.dash([(u1 - 0.02, v0 + 0.016), (u1 - 0.02, v1 - 0.016)], pat_d, 1.1, 0.022, 0.020)
    # metal eyelets along top and bottom edges
    for k in range(1, 6):
        u = k / 6.0
        for vv in (0.05, 0.95):
            t.ell(u, vv, 0.016, 0.030, deep)
            t.ell(u - 0.004, vv - 0.006, 0.008, 0.014, mix(STEEL, (236, 242, 246), 0.42))
    # hems, stains, scuffs, hatching
    t.rect(0.0, 0.0, 1.0, 0.04, light)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 7, 0.04, 0.84, 0.96, 0.99, 0.026)
    t.blobs(mix(col, light, 0.48), 6, 0.04, 0.04, 0.96, 0.24, 0.024)
    t.hatch(0.03, 0.04, 0.96, 0.22, mix(light, (255, 250, 236), 0.22), 8, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.82, 0.96, 0.99, deep, 11, 0.10, -0.7, 1.3)
    t.hatch(0.66, 0.20, 0.96, 0.70, mix(col, dark, 0.45), 6, 0.08, 0.75, 1.0)
    t.wear(light, 4, 1.4)


def paint_trader_post(t, col, rng):
    light = mix(col, (206, 170, 132), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 8)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.26))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.5)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.5)
    t.rect(0.0, 0.0, 0.07, 1.0, mix(col, dark, 0.30))
    t.rect(0.93, 0.0, 1.0, 1.0, mix(col, dark, 0.38))
    for vv in (0.22, 0.50, 0.78):
        nail(t, 0.5, vv, deep, mix(STEEL, (226, 234, 240), 0.42), 0.018, 0.024)
    t.blobs(mix(dark, deep, 0.36), 5, 0.04, 0.80, 0.96, 0.98, 0.030)
    t.blobs(mix(col, light, 0.46), 5, 0.04, 0.10, 0.96, 0.40, 0.028)
    cracks(t, rng, deep, 1, 0.14, 0.86, 0.15, 0.85)
    t.hatch(0.06, 0.08, 0.60, 0.42, mix(light, (255, 246, 230), 0.22), 6, 0.09, -0.55, 1.1)
    t.hatch(0.40, 0.56, 0.94, 0.92, deep, 7, 0.10, -0.7, 1.2)
    t.wear(light, 3, 1.4)


def paint_fire_ring(t, col, rng):
    light = mix(col, (206, 200, 188), 0.42)
    dark = mix(col, SLATE, 0.58)
    deep = mix(SLATE, (18, 20, 24), 0.46)
    ash = mix(SLATE, (22, 22, 22), 0.55)
    bands_v(t, col, rng, light, dark)
    # central ash pit (no flame) and the ring of 9 painted stones
    t.ell(0.5, 0.5, 0.30, 0.30, mix(dark, SLATE, 0.30))
    t.ell(0.5, 0.5, 0.24, 0.24, ash)
    t.ell(0.47, 0.46, 0.13, 0.11, mix(ash, col, 0.30))
    t.blobs(mix(ash, col, 0.45), 6, 0.36, 0.36, 0.64, 0.64, 0.030)
    t.blobs(mix(RUST, CHAR, 0.35), 3, 0.44, 0.44, 0.58, 0.58, 0.016)
    nst = 9
    for k in range(nst):
        a = 2.0 * math.pi * k / nst + 0.25
        cu = 0.5 + 0.365 * math.cos(a)
        cv = 0.5 + 0.365 * math.sin(a)
        ru = 0.092
        rv = 0.080
        t.ell(cu + 0.010, cv + 0.012, ru + 0.014, rv + 0.014, deep)
        sc = mix(col, light if k % 2 == 0 else dark, 0.22)
        t.ell(cu, cv, ru, rv, sc)
        t.ell(cu - ru * 0.20, cv - rv * 0.28, ru * 0.62, rv * 0.50, mix(sc, light, 0.48))
        t.ell(cu + ru * 0.25, cv + rv * 0.30, ru * 0.55, rv * 0.42, mix(sc, dark, 0.45))
        t.ell(cu + ru * 0.10, cv + rv * 0.52, ru * 0.70, rv * 0.28, mix(dark, ash, 0.35))
        t.ell(cu - ru * 0.32, cv - rv * 0.10, ru * 0.22, rv * 0.20, mix(dark, deep, 0.35))
        for _ in range(2):
            uu = cu + rng.uniform(-ru * 0.5, ru * 0.5)
            vv = cv + rng.uniform(-rv * 0.4, rv * 0.4)
            t.line([(uu, vv), (uu + rng.uniform(0.03, 0.06), vv + rng.uniform(-0.03, 0.03))], deep, 1.1)
    # soot spill, chips and hatching
    t.blobs(mix(ash, deep, 0.30), 7, 0.10, 0.10, 0.90, 0.90, 0.022)
    t.blobs(mix(col, light, 0.46), 6, 0.06, 0.06, 0.94, 0.70, 0.022)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.10, 0.90)
    t.hatch(0.04, 0.04, 0.96, 0.24, mix(light, (250, 246, 236), 0.22), 7, 0.09, -0.5, 1.1)
    t.hatch(0.06, 0.76, 0.96, 0.98, deep, 10, 0.10, -0.7, 1.25)
    t.hatch(0.38, 0.38, 0.62, 0.62, deep, 6, 0.08, -0.7, 1.1)
    t.wear(light, 4, 1.4)


def paint_fire_logs(t, col, rng):
    light = mix(col, (122, 92, 66), 0.42)
    dark = mix(col, (14, 14, 14), 0.48)
    deep = mix(CHAR, (10, 10, 10), 0.50)
    ash_l = mix(CHAR, STEEL, 0.45)
    ash_d = mix(CHAR, (16, 16, 16), 0.40)
    end_o = mix(col, light, 0.30)
    end_i = mix(light, (190, 150, 104), 0.40)
    bands_v(t, col, rng, light, dark)
    # crossed charred logs with round ends
    for (u0, v0, u1, v1, wdt) in ((0.12, 0.62, 0.86, 0.36, 0.11), (0.16, 0.30, 0.84, 0.70, 0.10),
                                 (0.30, 0.76, 0.72, 0.24, 0.09)):
        du, dv = u1 - u0, v1 - v0
        ln = math.hypot(du, dv)
        nu, nv = -dv / ln * wdt, du / ln * wdt
        t.poly([(u0 + nu, v0 + nv), (u1 + nu, v1 + nv), (u1 - nu, v1 - nv), (u0 - nu, v0 - nv)], col)
        t.poly([(u0, v0), (u1, v1), (u1 - nu, v1 - nv), (u0 - nu, v0 - nv)], mix(col, light, 0.22))
        t.poly([(u0 + nu, v0 + nv), (u1 + nu, v1 + nv), (u1, v1), (u0, v0)], dark)
        t.line([(u0 + nu, v0 + nv), (u1 + nu, v1 + nv)], deep, 1.6)
        t.line([(u0 - nu, v0 - nv), (u1 - nu, v1 - nv)], deep, 1.6)
        t.ell(u0, v0, wdt * 0.55, wdt * 0.55 * 0.9, end_o)
        t.ring(u0, v0, wdt * 0.55, wdt * 0.55 * 0.9, deep, 1.5, 16)
        t.ring(u0, v0, wdt * 0.30, wdt * 0.28, end_i, 1.4, 14)
        t.ell(u0, v0, wdt * 0.12, wdt * 0.11, col)
        t.ell(u1, v1, wdt * 0.42, wdt * 0.40, deep)
    # split char marks along the logs
    for _ in range(6):
        u = rng.uniform(0.24, 0.76)
        v = rng.uniform(0.28, 0.72)
        t.line([(u, v), (u + rng.uniform(0.05, 0.12), v + rng.uniform(-0.06, 0.06))], deep, 1.3)
        t.line([(u + 0.01, v - 0.015), (u + rng.uniform(0.06, 0.13), v + rng.uniform(-0.06, 0.06))],
               mix(light, (200, 160, 116), 0.30), 1.0)
    # ash bed at the base, tiny dull ember specks (paint only, no glow)
    t.blobs(ash_l, 7, 0.08, 0.78, 0.92, 0.98, 0.030)
    t.blobs(ash_d, 6, 0.08, 0.76, 0.92, 0.96, 0.026)
    for _ in range(4):
        u = rng.uniform(0.30, 0.70)
        v = rng.uniform(0.34, 0.62)
        t.ell(u, v, 0.012, 0.010, mix(RUST, (236, 120, 50), 0.35))
        t.ell(u + 0.020, v + 0.025, 0.008, 0.007, mix(RUST, CHAR, 0.25))
    t.blobs(mix(light, (210, 160, 110), 0.30), 5, 0.06, 0.06, 0.94, 0.34, 0.022)
    t.hatch(0.04, 0.04, 0.96, 0.22, mix(light, (255, 236, 210), 0.22), 7, 0.09, -0.5, 1.1)
    t.hatch(0.04, 0.76, 0.96, 0.98, deep, 11, 0.10, -0.7, 1.3)
    t.hatch(0.20, 0.30, 0.80, 0.70, deep, 8, 0.08, -0.7, 1.1)
    t.wear(light, 4, 1.4)


def paint_stash(t, col, rng):
    light = mix(col, (206, 170, 132), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    st = SLATE
    st_l = mix(STEEL, (226, 234, 240), 0.42)
    st_d = mix(SLATE, (18, 22, 26), 0.46)
    tp = OLIVE
    tp_l = mix(OLIVE, OLIVE_L, 0.50)
    tp_d = mix(OLIVE, OLIVE_D, 0.60)
    tp_deep = mix(OLIVE_D, (14, 16, 10), 0.48)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    # crate boards (vertical seams) on the front face
    nb = 6
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.30), 0.9)
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        if k % 2 == 1:
            t.rect(u0 + 0.008, 0.03, u1 - 0.008, 0.97, mix(col, light, 0.14))
    # lid seam line (peaked lid painted as hinge line) and metal brackets
    for (u0, u1) in ((0.14, 0.22), (0.78, 0.86)):
        t.rect(u0, 0.08, u1, 0.96, st)
        t.rect(u0, 0.08, u0 + (u1 - u0) * 0.34, 0.96, mix(st, (204, 218, 228), 0.40))
        t.rect(u1 - (u1 - u0) * 0.22, 0.08, u1, 0.96, st_d)
        t.line([(u0, 0.08), (u0, 0.96)], deep, 1.6)
        t.line([(u1, 0.08), (u1, 0.96)], deep, 1.6)
        t.line([(u0, 0.08), (u1, 0.08)], deep, 1.6)
        t.line([(u0, 0.96), (u1, 0.96)], deep, 1.6)
        for vv in (0.20, 0.42, 0.66, 0.88):
            nail(t, (u0 + u1) * 0.5, vv, deep, st_l, 0.012, 0.018)
        t.hatch(u0 + 0.01, 0.56, u1 - 0.01, 0.94, deep, 4, 0.06, -0.7, 1.05)
    # corner plates and a latch plate in the middle
    for (u0, v0, u1, v1) in ((0.02, 0.02, 0.13, 0.13), (0.87, 0.02, 0.98, 0.13),
                             (0.02, 0.87, 0.13, 0.98), (0.87, 0.87, 0.98, 0.98)):
        t.rect(u0, v0, u1, v1, st)
        t.rect(u0, v0, u1, v0 + (v1 - v0) * 0.30, mix(st, (204, 218, 228), 0.40))
        t.line([(u0, v0), (u1, v0)], deep, 1.5)
        t.line([(u0, v1), (u1, v1)], deep, 1.5)
        t.line([(u0, v0), (u0, v1)], deep, 1.5)
        t.line([(u1, v0), (u1, v1)], deep, 1.5)
        nail(t, (u0 + u1) * 0.5, (v0 + v1) * 0.5, deep, st_l, 0.012, 0.018)
    t.rect(0.40, 0.42, 0.60, 0.56, st)
    t.rect(0.40, 0.42, 0.60, 0.462, mix(st, (204, 218, 228), 0.40))
    t.rect(0.40, 0.52, 0.60, 0.56, st_d)
    t.line([(0.40, 0.42), (0.60, 0.42)], deep, 1.6)
    t.line([(0.40, 0.56), (0.60, 0.56)], deep, 1.6)
    t.ell(0.50, 0.49, 0.024, 0.034, deep)
    t.ell(0.494, 0.482, 0.010, 0.015, st_l)
    # olive tarp patch draped over the top-left corner (#6E7048)
    t.rect(0.02, 0.02, 0.46, 0.34, tp)
    t.rect(0.02, 0.02, 0.46, 0.115, tp_l)
    t.rect(0.02, 0.27, 0.46, 0.34, tp_d)
    t.poly([(0.36, 0.34), (0.46, 0.34), (0.46, 0.40), (0.40, 0.34)], tp)
    t.poly([(0.18, 0.02), (0.26, 0.02), (0.30, 0.34), (0.22, 0.34)], tp_d)
    t.poly([(0.30, 0.02), (0.34, 0.02), (0.40, 0.34), (0.36, 0.34)], tp_l)
    t.line([(0.02, 0.02), (0.46, 0.02)], tp_deep, 1.7)
    t.line([(0.02, 0.34), (0.46, 0.34)], tp_deep, 1.7)
    t.line([(0.02, 0.02), (0.02, 0.34)], tp_deep, 1.7)
    t.line([(0.46, 0.02), (0.46, 0.34)], tp_deep, 1.7)
    t.dash([(0.03, 0.31), (0.45, 0.31)], mix(CREAM, tp, 0.32), 1.1, 0.022, 0.018)
    t.dash([(0.03, 0.05), (0.45, 0.05)], mix(CREAM, tp, 0.32), 1.1, 0.022, 0.018)
    t.hatch(0.04, 0.20, 0.44, 0.30, tp_deep, 4, 0.06, -0.7, 1.05)
    # weather: scuffs, chips, rust, hatching
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 7, 0.04, 0.86, 0.96, 0.99, 0.024)
    t.blobs(mix(col, light, 0.46), 6, 0.06, 0.06, 0.94, 0.40, 0.022)
    t.blobs(mix(RUST, col, 0.30), 4, 0.14, 0.78, 0.86, 0.96, 0.022)
    cracks(t, rng, deep, 2, 0.08, 0.92, 0.18, 0.88)
    t.hatch(0.03, 0.04, 0.96, 0.20, mix(light, (255, 246, 230), 0.22), 7, 0.09, -0.55, 1.1)
    t.hatch(0.04, 0.80, 0.96, 0.99, deep, 10, 0.10, -0.7, 1.25)
    t.hatch(0.60, 0.50, 0.78, 0.96, deep, 5, 0.08, -0.7, 1.1)
    t.wear(mix(col, light, 0.5), 4, 1.4)


D = {
    "Camp_Tarp_Ground": paint_pad, "Wall_Back": paint_wall_back, "Wall_L": paint_wall_side,
    "Wall_R": paint_wall_side, "Wall_Front_L": paint_wall_front, "Wall_Front_R": paint_wall_front,
    "Gate_Post_L": paint_gate_post, "Gate_Post_R": paint_gate_post, "Gate_Crossbar": paint_crossbar,
    "Gate_Leaf": paint_gate_leaf,
    "Tower_Post_1": paint_tower_post, "Tower_Post_2": paint_tower_post,
    "Tower_Post_3": paint_tower_post, "Tower_Post_4": paint_tower_post,
    "Tower_Platform": paint_tower_platform, "Tower_Cabin": paint_tower_cabin, "Tower_Roof": paint_tower_roof,
    "Tent_A": paint_tent_a, "Tent_B": paint_tent_b, "Trader_Counter": paint_counter,
    "Trader_Canopy": paint_canopy, "Trader_Post_L": paint_trader_post, "Trader_Post_R": paint_trader_post,
    "Campfire_Ring": paint_fire_ring, "Campfire_Logs": paint_fire_logs, "Stash_Crate": paint_stash,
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
    rng = random.Random(0x5C4B0A11)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 26, len(rects)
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
