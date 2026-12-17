"""# fixpass1-beacon-tower-atlas
Hand-painted 1024 px atlas for beacon-tower (system Python + PIL).

47 tiles: Deck, Generator, Solar_Panel 224 px; Tarp_Canopy, Floodlight_Head,
Mast, Dish, Battery_Bank 160 px; Footing_FL/FR/BL/BR, Leg_FL/FR/BL/BR,
Brace_Front/Back/Left/Right, Fuel_Can, Flag, Rail_Post_FL/FR/BL/BR,
Floodlight_Arm 112 px; Rail_Front/Back/Left/Right, Ladder_Rail_L/R,
Ladder_Rung_1..8, Top_Light, Solar_Foot, Yagi_Boom, Yagi_Elem_1..3 96 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec rows; no readable lettering (generator labels, battery
warning text, fuel can markings and flag warnings are blank paint stripes; no
numbers, no call-sign lettering, no logos); no emissive paint (top light and
floodlight lens are warm amber paint only); no near-black panels (deck warm
timber #8C7A64, mast #6B4630, generator #C97A3F, solar cells #3B4A5A slate
blue with a steel frame).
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
                   "beacon-tower-paint.png")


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
RUST = H("#A6512A")
SEAM = H("#56606A")
STEEL_L = H("#8B939C")
DARK = H("#43332A")
CEL = H("#3B4A5A")
BRASS = H("#C9AA56")
LAMP = H("#E8A43A")
TAN_D = H("#907060")
TAN = H("#8C7A64")
WOOD = H("#6A5040")
WOOD_W = H("#B59E78")
MASTC = H("#6B4630")
ORANGE = H("#C97A3F")
JUICE = H("#6E3320")
MOSS = H("#5A7830")
MOSS_D = H("#384820")
MOSS_L = H("#7C9648")


# ------------------------------------------------------------------ painters -
def paint_footing(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # pad joints and gravel patches (#8C7A64)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.42))
    t.rect(0.0, 0.10, 1.0, 0.125, deep)
    t.line([(0.5, 0.125), (0.5, 0.98)], deep, 1.5)
    for _ in range(10):
        cu = rng.uniform(0.05, 0.95); cv = rng.uniform(0.16, 0.90)
        ru = rng.uniform(0.03, 0.08); rv = rng.uniform(0.015, 0.04)
        t.ell(cu, cv, ru, rv, jit(STONE, rng, 6))
        t.ell(cu - ru * 0.2, cv - rv * 0.25, ru * 0.55, rv * 0.5, mix(STONE, light, 0.35))
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.14, 0.90, vertical=True, w=1.3)
    # moss (#6E7048) at the base
    for _ in range(12):
        cu = rng.uniform(0.05, 0.95); cv = rng.uniform(0.84, 0.98)
        ru = rng.uniform(0.035, 0.075); rv = rng.uniform(0.016, 0.036)
        t.ell(cu + 0.004, cv + 0.004, ru, rv, deep)
        t.ell(cu, cv, ru, rv, jit(WEED, rng, 8))
        t.ell(cu - ru * 0.22, cv - rv * 0.24, ru * 0.56, rv * 0.50, mix(MOSS_L, WEED, 0.35))
    t.hatch(0.03, 0.70, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.14, 0.97, 0.30, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.4)


def paint_leg(t, col, rng):
    light = mix(col, (214, 184, 160), 0.40)
    dark = mix(col, WOOD, 0.60)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    bolt = SEAM
    bolt_l = mix(SEAM, (200, 208, 214), 0.35)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # timber grain running along the leg (v = y, v=0 top y 3.05, v=1 bottom y 0.25)
    for _ in range(12):
        u = rng.uniform(0.10, 0.90)
        v = rng.uniform(0.04, 0.78)
        ln = rng.uniform(0.10, 0.24)
        t.line([(u, v), (u + rng.uniform(-0.03, 0.03), v + ln)], mix(WOOD, deep, rng.uniform(0.1, 0.5)),
               rng.uniform(1.2, 2.2))
    for _ in range(5):
        u = rng.uniform(0.15, 0.85)
        v = rng.uniform(0.10, 0.80)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + rng.uniform(0.06, 0.14))],
               mix(col, light, 0.45), 1.2)
    # steel bolt paint (#56606A) bands near the top, middle and bottom
    for v in (0.14, 0.50, 0.86):
        t.rect(0.0, v - 0.035, 1.0, v + 0.035, mix(SEAM, deep, 0.30))
        t.rect(0.0, v - 0.035, 1.0, v - 0.018, bolt_l)
        t.rect(0.0, v + 0.018, 1.0, v + 0.035, mix(SEAM, (16, 18, 22), 0.35))
        for u in (0.28, 0.72):
            t.ell(u, v, 0.075, 0.030, bolt)
            t.ell(u - 0.015, v - 0.008, 0.035, 0.014, bolt_l)
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.04, 0.97, 0.12, mix(light, (255, 255, 255), 0.20), 4, 0.07, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_brace(t, col, rng):
    light = mix(col, (214, 184, 160), 0.40)
    dark = mix(col, WOOD, 0.60)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    xc = mix(WOOD, (40, 28, 18), 0.45)
    xc_l = mix(col, light, 0.30)
    bolt = SEAM
    bolt_l = mix(SEAM, (200, 208, 214), 0.35)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # frame: top/bottom rails and side stiles
    for (u0, v0, u1, v1) in ((0.0, 0.0, 1.0, 0.10), (0.0, 0.90, 1.0, 1.0),
                             (0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0)):
        t.rect(u0, v0, u1, v1, mix(col, dark, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.03, light)
    t.rect(0.0, 0.0, 0.03, 1.0, light)
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.8)
    t.line([(0.08, 0.0), (0.08, 1.0)], deep, 1.8)
    t.line([(0.92, 0.0), (0.92, 1.0)], deep, 1.8)
    # X-brace paint (#6A5040) across the panel with worn highlights
    for (a, b) in (((0.10, 0.12), (0.90, 0.88)), ((0.90, 0.12), (0.10, 0.88))):
        t.line([a, b], deep, 7.5)
        t.line([a, b], xc, 5.6)
        t.line([(a[0] + 0.02, a[1] + 0.02), (b[0] + 0.02, b[1] + 0.02)], xc_l, 1.4)
        t.line([(a[0] + 0.03, a[1] + 0.055), (b[0] + 0.03, b[1] + 0.055)], mix(WOOD, deep, 0.25), 1.2)
    # steel bolts at the corners and the crossing
    for (u, v) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94), (0.50, 0.50)):
        t.ell(u, v, 0.055, 0.055, bolt)
        t.ell(u - 0.012, v - 0.012, 0.028, 0.028, bolt_l)
        t.ell(u, v, 1.0 * 0.03, 0.03, mix(SEAM, deep, 0.35))
    # wood grain dashes in the open areas
    for _ in range(10):
        u = rng.uniform(0.12, 0.88); v = rng.uniform(0.14, 0.86)
        t.line([(u, v), (u + rng.uniform(-0.06, 0.06), v + rng.uniform(0.04, 0.10))],
               mix(WOOD, deep, rng.uniform(0.15, 0.45)), 1.3)
    t.hatch(0.04, 0.72, 0.96, 0.96, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.04, 0.04, 0.96, 0.28, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_deck(t, col, rng):
    light = mix(col, WOOD_W, 0.60)
    dark = mix(col, WOOD, 0.60)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    worn = WOOD_W
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # plank seams: v=0 top y 3.25, v=1 bottom y 3.05; planks run along x -> seams at constant v
    n = 9
    for k in range(1, n):
        v = k / float(n)
        t.line([(0.0, v), (1.0, v)], deep, 2.2)
        t.line([(0.0, v - 0.010), (1.0, v - 0.010)], mix(col, light, 0.45), 1.0)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, dark, 0.40), 1.0)
    # plank end joints (staggered)
    for k in range(n):
        v0 = k / float(n); v1 = (k + 1) / float(n)
        off = 0.5 if k % 2 == 0 else 0.0
        for j in range(3):
            u = (j + 0.5 + off) / 3.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.6)
    # worn traffic patches (#B59E78) and grain dashes
    for _ in range(26):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.06, 0.94)
        ru = rng.uniform(0.025, 0.07); rv = rng.uniform(0.010, 0.026)
        t.ell(cu, cv, ru, rv, mix(worn, col, rng.uniform(0.15, 0.50)))
        t.ell(cu - ru * 0.2, cv - rv * 0.2, ru * 0.5, rv * 0.45, mix(worn, (255, 250, 235), 0.30))
    for _ in range(18):
        u = rng.uniform(0.04, 0.86); v = rng.uniform(0.06, 0.94)
        t.line([(u, v), (u + rng.uniform(0.04, 0.12), v + rng.uniform(-0.008, 0.008))],
               mix(WOOD, deep, rng.uniform(0.10, 0.35)), rng.uniform(1.1, 1.8))
    # moss paint (#5A7830) along the edges
    for _ in range(16):
        cu = rng.choice([rng.uniform(0.03, 0.97), rng.uniform(0.02, 0.06), rng.uniform(0.94, 0.98)])
        cv = rng.choice([rng.uniform(0.02, 0.07), rng.uniform(0.93, 0.98), rng.uniform(0.05, 0.95)])
        ru = rng.uniform(0.025, 0.060); rv = rng.uniform(0.014, 0.032)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.04, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_post(t, col, rng):
    light = mix(col, TAN_D, 0.45)
    dark = mix(col, DARK, 0.55)
    deep = mix(DARK, (10, 8, 6), 0.45)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # vertical grain along the post (v = y, v=0 top y 4.25)
    for _ in range(10):
        u = rng.uniform(0.10, 0.90); v = rng.uniform(0.06, 0.78)
        t.line([(u, v), (u + rng.uniform(-0.03, 0.03), v + rng.uniform(0.08, 0.20))],
               mix(col, deep, rng.uniform(0.15, 0.45)), rng.uniform(1.2, 2.0))
    # dark cap band (#43332A) at the top and a dark foot band at the bottom
    t.rect(0.0, 0.0, 1.0, 0.07, DARK)
    t.rect(0.0, 0.0, 1.0, 0.02, mix(DARK, SEAM, 0.40))
    t.rect(0.0, 0.07, 1.0, 0.09, deep)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(DARK, col, 0.35))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.14, 0.97, 0.30, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_rail(t, col, rng):
    light = mix(col, TAN_D, 0.55)
    dark = mix(col, DARK, 0.50)
    deep = mix(DARK, (10, 8, 6), 0.45)
    worn = TAN_D
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # grain along the rail length (u): rails run along x or z, v is thickness
    for _ in range(14):
        u = rng.uniform(0.03, 0.80); v = rng.uniform(0.15, 0.85)
        t.line([(u, v), (u + rng.uniform(0.08, 0.18), v + rng.uniform(-0.04, 0.04))],
               mix(col, deep, rng.uniform(0.10, 0.40)), rng.uniform(1.1, 1.9))
    # worn top face (#907060) streaks
    t.rect(0.0, 0.0, 1.0, 0.14, mix(col, light, 0.35))
    t.rect(0.0, 0.14, 1.0, 0.17, deep)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, deep, 0.35))
    for _ in range(12):
        cu = rng.uniform(0.05, 0.95); cv = rng.uniform(0.02, 0.13)
        ru = rng.uniform(0.03, 0.08); rv = rng.uniform(0.010, 0.024)
        t.ell(cu, cv, ru, rv, mix(worn, (255, 244, 226), 0.25))
        t.ell(cu - ru * 0.2, cv, ru * 0.5, rv * 0.5, mix(worn, col, 0.30))
    t.hatch(0.03, 0.68, 0.97, 0.96, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.18, 0.97, 0.34, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_ladder_rail(t, col, rng):
    light = mix(col, (214, 184, 160), 0.40)
    dark = mix(col, WOOD, 0.55)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    bolt = SEAM
    bolt_l = mix(SEAM, (200, 208, 214), 0.35)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    for _ in range(14):
        u = rng.uniform(0.10, 0.90); v = rng.uniform(0.04, 0.80)
        t.line([(u, v), (u + rng.uniform(-0.03, 0.03), v + rng.uniform(0.08, 0.18))],
               mix(WOOD, deep, rng.uniform(0.10, 0.45)), rng.uniform(1.2, 2.0))
    for _ in range(5):
        u = rng.uniform(0.15, 0.85); v = rng.uniform(0.08, 0.80)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + rng.uniform(0.05, 0.12))],
               mix(col, light, 0.45), 1.2)
    # rung bolt paint (#56606A) every 0.35 m along the 3.25 m rail
    for k in range(8):
        v = 0.12 + k * (0.76 / 7.0)
        t.ell(0.50, v, 0.16, 0.020, bolt)
        t.ell(0.48, v - 0.004, 0.07, 0.009, bolt_l)
        t.rect(0.12, v - 0.008, 0.34, v + 0.008, mix(bolt, deep, 0.30))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.04, 0.97, 0.12, mix(light, (255, 255, 255), 0.20), 4, 0.07, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_rung(t, col, rng):
    light = mix(col, WOOD_W, 0.55)
    dark = mix(col, WOOD, 0.60)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # worn top face where boots step
    t.rect(0.0, 0.0, 1.0, 0.20, mix(col, light, 0.40))
    t.rect(0.0, 0.20, 1.0, 0.24, deep)
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.35))
    for _ in range(10):
        cu = rng.uniform(0.05, 0.95); cv = rng.uniform(0.03, 0.18)
        ru = rng.uniform(0.04, 0.09); rv = rng.uniform(0.012, 0.030)
        t.ell(cu, cv, ru, rv, mix(light, (255, 250, 235), 0.25))
        t.ell(cu - ru * 0.2, cv, ru * 0.5, rv * 0.5, mix(col, dark, 0.30))
    for _ in range(8):
        u = rng.uniform(0.04, 0.84); v = rng.uniform(0.30, 0.84)
        t.line([(u, v), (u + rng.uniform(0.06, 0.14), v + rng.uniform(-0.03, 0.03))],
               mix(WOOD, deep, rng.uniform(0.15, 0.45)), rng.uniform(1.1, 1.8))
    t.hatch(0.03, 0.66, 0.97, 0.96, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.22, 0.97, 0.38, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_mast(t, col, rng):
    light = mix(col, (176, 124, 92), 0.42)
    dark = mix(col, (32, 20, 14), 0.50)
    deep = mix(MASTC, (16, 10, 6), 0.60)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # timber grain running up the mast (v = y, v=0 top y 8.4)
    for _ in range(16):
        u = rng.uniform(0.10, 0.90); v = rng.uniform(0.03, 0.82)
        t.line([(u, v), (u + rng.uniform(-0.03, 0.03), v + rng.uniform(0.06, 0.16))],
               mix(dark, deep, rng.uniform(0.1, 0.5)), rng.uniform(1.1, 2.0))
    # steel band paint (#56606A) wrapping the mast at intervals
    for v in (0.08, 0.26, 0.46, 0.66, 0.88):
        t.rect(0.0, v - 0.030, 1.0, v + 0.030, mix(SEAM, deep, 0.35))
        t.rect(0.0, v - 0.030, 1.0, v - 0.012, mix(SEAM, (200, 208, 214), 0.35))
        t.rect(0.0, v + 0.016, 1.0, v + 0.030, mix(SEAM, (16, 18, 22), 0.40))
        for u in (0.24, 0.50, 0.76):
            t.ell(u, v, 0.045, 0.014, mix(SEAM, (220, 226, 232), 0.45))
    # rust bloom (#A6512A) under the bands and streaks
    for _ in range(14):
        u = rng.uniform(0.06, 0.94); v = rng.uniform(0.10, 0.92)
        ru = rng.uniform(0.03, 0.07); rv = rng.uniform(0.015, 0.035)
        t.ell(u, v, ru, rv, mix(RUST, col, rng.uniform(0.20, 0.55)))
        t.ell(u - ru * 0.2, v - rv * 0.2, ru * 0.45, rv * 0.45, mix(RUST, (240, 190, 150), 0.30))
    for _ in range(10):
        u = rng.uniform(0.06, 0.94); v = rng.uniform(0.08, 0.70); ln = rng.uniform(0.06, 0.14)
        t.line([(u, v), (u + rng.uniform(-0.015, 0.015), v + ln)], mix(RUST, col, rng.uniform(0.15, 0.45)),
               rng.uniform(1.4, 2.2))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.04, 0.97, 0.16, mix(light, (255, 255, 255), 0.20), 5, 0.07, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_top_light(t, col, rng):
    frame = DARK
    frame_l = mix(SEAM, (200, 208, 214), 0.30)
    frame_d = mix(DARK, (14, 10, 8), 0.45)
    lens_l = mix(col, (255, 240, 180), 0.50)
    lens_d = mix(col, (120, 76, 18), 0.40)
    t.fill(jit(frame, rng, 4))
    # amber lens panes (warm paint only, no emission): 2 x 2 grid
    for (u0, v0, u1, v1) in ((0.14, 0.14, 0.46, 0.48), (0.54, 0.14, 0.86, 0.48),
                             (0.14, 0.56, 0.46, 0.90), (0.54, 0.56, 0.86, 0.90)):
        t.rect(u0, v0, u1, v1, lens_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, col)
        t.rect(u0 + 0.04, v0 + 0.04, u1 - 0.04, v0 + (v1 - v0) * 0.55, lens_l)
        t.rect(u0 + 0.06, v0 + 0.06, u1 - 0.06, v0 + (v1 - v0) * 0.28, mix(CREAM, (255, 250, 235), 0.40))
        t.hatch(u0 + 0.03, v1 - 0.10, u1 - 0.03, v1 - 0.02, lens_d, 3, 0.05, -0.7, 1.0)
    # dark cap band (#43332A) at the top and frame bars
    t.rect(0.0, 0.0, 1.0, 0.10, frame_d)
    t.rect(0.0, 0.0, 1.0, 0.03, frame_l)
    t.rect(0.0, 0.10, 1.0, 0.125, mix(frame, frame_l, 0.35))
    t.rect(0.0, 0.92, 1.0, 1.0, mix(frame, frame_d, 0.25))
    t.rect(0.0, 0.0, 0.10, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.90, 0.0, 1.0, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.46, 0.0, 0.54, 1.0, mix(frame, frame_d, 0.15))
    t.rect(0.0, 0.48, 1.0, 0.56, mix(frame, frame_d, 0.15))
    t.hatch(0.03, 0.90, 0.97, 0.98, frame_d, 8, 0.08, -0.7, 1.2)
    t.wear(frame_l, 3, 1.3)


def paint_dish(t, col, rng):
    light = mix(col, (255, 252, 244), 0.45)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    mount = SEAM
    mount_l = mix(SEAM, (200, 208, 214), 0.35)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # dish face: concentric arcs opening toward the front (+x -> u=0)
    cx, cy = 0.06, 0.50
    for i in range(4):
        pu = 0.30 + i * 0.19
        t.line([(pu, 0.06), (cx + pu * 0.86, 0.26), (cx + pu, 0.50), (cx + pu * 0.86, 0.74), (pu, 0.94)],
               mix(dark, deep, 0.35), 2.2)
        t.line([(pu + 0.018, 0.08), (cx + pu * 0.88, 0.28), (cx + pu + 0.018, 0.50),
                (cx + pu * 0.88, 0.72), (pu + 0.018, 0.92)], mix(col, light, 0.45), 1.0)
    t.ell(0.34, 0.50, 0.10, 0.07, mix(col, light, 0.35))
    t.ell(0.32, 0.47, 0.045, 0.030, light)
    # steel mount paint (#56606A) at the back of the dish (u near 1)
    t.rect(0.84, 0.0, 1.0, 1.0, mix(mount, deep, 0.25))
    t.rect(0.84, 0.0, 1.0, 1.0, mount)
    t.rect(0.86, 0.0, 0.90, 1.0, mount_l)
    t.rect(0.96, 0.0, 1.0, 1.0, mix(mount, (16, 18, 22), 0.40))
    t.line([(0.84, 0.0), (0.84, 1.0)], deep, 2.0)
    for v in (0.20, 0.50, 0.80):
        t.ell(0.93, v, 0.030, 0.030, mix(mount, (220, 226, 232), 0.45))
        t.ell(0.93, v, 0.014, 0.014, mount_l)
    for _ in range(8):
        cu = rng.uniform(0.08, 0.80); cv = rng.uniform(0.08, 0.92)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.012, 0.03)
        t.ell(cu, cv, ru, rv, mix(STONE, col, rng.uniform(0.20, 0.50)))
    t.hatch(0.06, 0.72, 0.82, 0.96, deep, 10, 0.08, -0.7, 1.2)
    t.hatch(0.06, 0.04, 0.82, 0.26, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_yagi(t, col, rng):
    light = mix(col, (226, 230, 234), 0.42)
    dark = mix(col, SEAM, 0.60)
    deep = mix(SEAM, (18, 22, 28), 0.50)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # metal tube: bright band along the length (u) and dark edges in v
    long_axis = (t.w >= t.h)
    if long_axis:
        t.rect(0.0, 0.0, 1.0, 0.12, mix(col, light, 0.40))
        t.rect(0.0, 0.12, 1.0, 0.16, deep)
        t.rect(0.0, 0.84, 1.0, 1.0, mix(dark, deep, 0.35))
        for k in range(1, 6):
            u = k / 6.0
            t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
            t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.40), 0.9)
        t.hatch(0.03, 0.66, 0.97, 0.96, deep, 9, 0.09, -0.7, 1.2)
        t.hatch(0.03, 0.02, 0.97, 0.14, mix(light, (255, 255, 255), 0.20), 4, 0.07, -0.55, 1.05)
    else:
        t.rect(0.0, 0.0, 0.12, 1.0, mix(col, light, 0.40))
        t.rect(0.12, 0.0, 0.16, 1.0, deep)
        t.rect(0.84, 0.0, 1.0, 1.0, mix(dark, deep, 0.35))
        for k in range(1, 4):
            v = k / 4.0
            t.line([(0.0, v), (1.0, v)], deep, 1.6)
            t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)
        t.hatch(0.60, 0.05, 0.98, 0.95, deep, 9, 0.08, -0.7, 1.2)
        t.hatch(0.02, 0.05, 0.16, 0.95, mix(light, (255, 255, 255), 0.20), 4, 0.07, -0.55, 1.05)
    for _ in range(6):
        cu = rng.uniform(0.08, 0.92); cv = rng.uniform(0.08, 0.92)
        ru = rng.uniform(0.012, 0.03); rv = rng.uniform(0.010, 0.025)
        t.ell(cu, cv, ru, rv, mix(RUST, col, rng.uniform(0.20, 0.55)))
    t.wear(light, 3, 1.3)


def paint_tarp(t, col, rng):
    light = mix(col, (176, 178, 120), 0.42)
    dark = mix(col, (30, 34, 20), 0.45)
    deep = mix(col, (12, 14, 8), 0.55)
    patch = SAND
    patch_d = mix(SAND, (50, 40, 24), 0.45)
    grom = SEAM
    grom_l = mix(SEAM, (200, 208, 214), 0.35)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # woven canvas cross-hatch
    for k in range(1, 9):
        v = k / 9.0
        t.line([(0.0, v), (1.0, v)], mix(col, dark, 0.35), 1.0)
    for k in range(1, 11):
        u = k / 11.0
        t.line([(u, 0.0), (u, 1.0)], mix(col, dark, 0.25), 0.9)
    # patched rectangles (#A8946F), blank, with stitch marks
    for (u0, v0, u1, v1) in ((0.10, 0.14, 0.34, 0.36), (0.54, 0.10, 0.78, 0.30),
                             (0.36, 0.52, 0.62, 0.80), (0.70, 0.58, 0.92, 0.84)):
        t.rect(u0 - 0.012, v0 - 0.012, u1 + 0.012, v1 + 0.012, deep)
        t.rect(u0, v0, u1, v1, patch)
        t.rect(u0, v0, u1, v0 + (v1 - v0) * 0.28, mix(patch, (255, 246, 220), 0.35))
        t.rect(u0, v0 + (v1 - v0) * 0.72, u1, v1, mix(patch, patch_d, 0.45))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], patch_d, 1.6)
        for k in range(4):
            uu = u0 + (u1 - u0) * (k + 0.5) / 4.0
            t.line([(uu, v0 - 0.018), (uu, v0 - 0.004)], deep, 1.2)
            t.line([(uu, v1 + 0.004), (uu, v1 + 0.018)], deep, 1.2)
    # wrinkles / fold lines
    for _ in range(8):
        u = rng.uniform(0.06, 0.82); v = rng.uniform(0.06, 0.84)
        t.line([(u, v), (u + rng.uniform(0.08, 0.18), v + rng.uniform(-0.10, 0.12))],
               mix(col, dark, rng.uniform(0.25, 0.50)), rng.uniform(1.3, 2.2))
    # steel grommets (#56606A) along the edges
    for u in (0.06, 0.28, 0.50, 0.72, 0.94):
        for v in (0.05, 0.95):
            t.ell(u, v, 0.040, 0.028, deep)
            t.ell(u, v, 0.032, 0.022, grom)
            t.ell(u - 0.008, v - 0.006, 0.016, 0.010, grom_l)
            t.ell(u, v, 0.012, 0.008, deep)
    for v in (0.28, 0.50, 0.72):
        for u in (0.04, 0.96):
            t.ell(u, v, 0.028, 0.040, deep)
            t.ell(u, v, 0.022, 0.032, grom)
            t.ell(u - 0.006, v - 0.008, 0.010, 0.016, grom_l)
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.04, 0.97, 0.20, mix(light, (230, 236, 190), 0.22), 5, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_arm(t, col, rng):
    light = mix(col, STEEL_L, 0.55)
    dark = mix(col, (18, 22, 28), 0.50)
    deep = mix(col, (10, 12, 16), 0.60)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    t.rect(0.0, 0.0, 1.0, 0.14, mix(col, light, 0.40))
    t.rect(0.0, 0.14, 1.0, 0.18, deep)
    t.rect(0.0, 0.84, 1.0, 1.0, mix(dark, deep, 0.35))
    # bracket plates at both ends and the middle
    for u0 in (0.0, 0.42, 0.84):
        t.rect(u0, 0.0, u0 + 0.16, 1.0, mix(col, dark, 0.30))
        t.rect(u0, 0.0, u0 + 0.16, 0.04, light)
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.8)
        t.line([(u0 + 0.16, 0.0), (u0 + 0.16, 1.0)], deep, 1.8)
        t.ell(u0 + 0.08, 0.50, 0.022, 0.10, mix(col, (220, 226, 232), 0.40))
        t.ell(u0 + 0.08, 0.50, 0.010, 0.05, deep)
    # rust streaks (#A6512A)
    for _ in range(12):
        u = rng.uniform(0.04, 0.94); v = rng.uniform(0.20, 0.62); ln = rng.uniform(0.10, 0.24)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + ln)], mix(RUST, col, rng.uniform(0.15, 0.50)),
               rng.uniform(1.5, 2.4))
        t.ell(u, v, 0.016, 0.030, mix(RUST, deep, 0.25))
    t.hatch(0.03, 0.66, 0.97, 0.96, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.02, 0.97, 0.14, mix(light, (255, 255, 255), 0.20), 4, 0.07, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_head(t, col, rng):
    light = mix(col, STEEL_L, 0.60)
    dark = mix(col, (18, 22, 28), 0.50)
    deep = mix(col, (10, 12, 16), 0.60)
    lens = LAMP
    lens_l = mix(LAMP, (255, 244, 190), 0.50)
    lens_d = mix(LAMP, (120, 66, 14), 0.40)
    refl = CREAM
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # floodlight housing: steel body with a warm lens window (paint only, no emission)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.45))
    t.rect(0.0, 0.08, 1.0, 0.11, deep)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.35))
    # lens window: cream reflector rim (#D6C3A3) and warm amber panes (#E8A43A)
    lx0, lx1, ly0, ly1 = 0.14, 0.86, 0.18, 0.82
    t.rect(lx0 - 0.035, ly0 - 0.035, lx1 + 0.035, ly1 + 0.035, deep)
    t.rect(lx0 - 0.022, ly0 - 0.022, lx1 + 0.022, ly1 + 0.022, refl)
    t.rect(lx0 - 0.022, ly0 - 0.022, lx1 + 0.022, ly0 + 0.02, mix(CREAM, (255, 250, 235), 0.40))
    t.rect(lx0 - 0.022, ly1 - 0.02, lx1 + 0.022, ly1 + 0.022, mix(CREAM, SAND, 0.45))
    for (u0, v0, u1, v1) in ((lx0, ly0, 0.47, 0.47), (0.53, ly0, lx1, 0.47),
                             (lx0, 0.53, 0.47, ly1), (0.53, 0.53, lx1, ly1)):
        t.rect(u0, v0, u1, v1, lens_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, lens)
        t.rect(u0 + 0.04, v0 + 0.04, u1 - 0.04, v0 + (v1 - v0) * 0.55, lens_l)
        t.rect(u0 + 0.06, v0 + 0.06, u1 - 0.06, v0 + (v1 - v0) * 0.28, mix(CREAM, (255, 255, 240), 0.50))
        t.hatch(u0 + 0.03, v1 - 0.10, u1 - 0.03, v1 - 0.02, lens_d, 3, 0.05, -0.7, 1.0)
    t.rect(0.47, ly0, 0.53, ly1, mix(col, dark, 0.45))
    t.rect(lx0, 0.47, lx1, 0.53, mix(col, dark, 0.45))
    # vent slats on the top band and bolts in the corners
    for k in range(4):
        v = 0.035 + k * 0.012
        t.line([(0.10, v), (0.40, v)], deep, 1.6)
        t.line([(0.60, v), (0.90, v)], deep, 1.6)
    for (u, v) in ((0.06, 0.08), (0.94, 0.08), (0.06, 0.92), (0.94, 0.92)):
        t.ell(u, v, 0.028, 0.028, mix(col, (220, 226, 232), 0.45))
        t.ell(u, v, 0.013, 0.013, deep)
    for _ in range(8):
        u = rng.uniform(0.04, 0.94); v = rng.uniform(0.10, 0.94)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.012, 0.03)
        t.ell(u, v, ru, rv, mix(RUST, col, rng.uniform(0.20, 0.55)))
    t.hatch(0.03, 0.90, 0.97, 0.98, deep, 8, 0.08, -0.7, 1.2)
    t.hatch(0.03, 0.02, 0.97, 0.10, mix(light, (255, 255, 255), 0.20), 4, 0.07, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_solar(t, col, rng):
    frame = STEEL_L
    frame_l = mix(STEEL_L, (226, 230, 234), 0.42)
    frame_d = mix(SEAM, (18, 22, 28), 0.45)
    cell = col
    cell_l = mix(col, (140, 160, 178), 0.40)
    cell_d = mix(col, (16, 22, 30), 0.40)
    grid = SEAM
    bands_v(t, col, rng, mix(col, cell_l, 0.30), mix(col, cell_d, 0.40))
    # steel frame border (#8B939C)
    fb = 0.055
    t.rect(0.0, 0.0, 1.0, fb, frame)
    t.rect(0.0, 1.0 - fb, 1.0, 1.0, mix(frame, frame_d, 0.35))
    t.rect(0.0, 0.0, fb, 1.0, frame)
    t.rect(1.0 - fb, 0.0, 1.0, 1.0, mix(frame, frame_d, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.018, frame_l)
    t.rect(0.0, 0.0, 0.018, 1.0, frame_l)
    t.line([(0.0, fb), (1.0, fb)], frame_d, 2.0)
    t.line([(0.0, 1.0 - fb), (1.0, 1.0 - fb)], frame_d, 2.0)
    t.line([(fb, 0.0), (fb, 1.0)], frame_d, 2.0)
    t.line([(1.0 - fb, 0.0), (1.0 - fb, 1.0)], frame_d, 2.0)
    # cell grid: 4 x 7 slate-blue cells (#3B4A5A) with steel grid lines (#56606A)
    cu0, cv0, cu1, cv1 = 0.085, 0.085, 0.915, 0.915
    nc, nr = 4, 7
    for r in range(nr):
        for c in range(nc):
            u0 = cu0 + (cu1 - cu0) * c / nc; u1 = cu0 + (cu1 - cu0) * (c + 1) / nc
            v0 = cv0 + (cv1 - cv0) * r / nr; v1 = cv0 + (cv1 - cv0) * (r + 1) / nr
            gap = 0.010
            cc = mix(cell, cell_l, rng.uniform(0.0, 0.25)) if (r + c) % 3 else mix(cell, cell_d, 0.25)
            t.rect(u0 + gap, v0 + gap, u1 - gap, v1 - gap, jit(cc, rng, 4))
            t.rect(u0 + gap, v0 + gap, u1 - gap, v0 + gap + (v1 - v0 - 2 * gap) * 0.20,
                   mix(cell_l, col, 0.30))
            t.line([(u0 + gap + 0.02, v1 - gap - 0.03), (u1 - gap - 0.02, v0 + gap + 0.04)], cell_d, 1.0)
    # a soft diagonal sheen band (paint, keeps the panel slate blue, not near-black)
    t.poly([(0.10, 0.52), (0.52, 0.10), (0.66, 0.10), (0.10, 0.66)], mix(col, (200, 214, 226), 0.30))
    t.poly([(0.16, 0.52), (0.52, 0.16), (0.58, 0.16), (0.16, 0.58)], mix(col, (226, 236, 244), 0.42))
    # dust and wear along the frame
    for _ in range(10):
        cu = rng.uniform(0.06, 0.94); cv = rng.uniform(0.06, 0.94)
        ru = rng.uniform(0.02, 0.06); rv = rng.uniform(0.012, 0.03)
        t.ell(cu, cv, ru, rv, mix(STONE, col, rng.uniform(0.25, 0.55)))
    by = SEAM
    for (u, v) in ((0.03, 0.03), (0.97, 0.03), (0.03, 0.97), (0.97, 0.97),
                   (0.03, 0.50), (0.97, 0.50), (0.50, 0.03), (0.50, 0.97)):
        t.ell(u, v, 0.020, 0.016, mix(by, (226, 232, 238), 0.45))
    t.hatch(0.08, 0.72, 0.92, 0.92, cell_d, 12, 0.08, -0.7, 1.2)
    t.hatch(0.08, 0.08, 0.92, 0.26, mix(cell_l, (226, 236, 244), 0.25), 5, 0.08, -0.55, 1.05)
    t.wear(frame_l, 4, 1.4)


def paint_solar_foot(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # concrete foot: top face band and side blocks
    t.rect(0.0, 0.0, 1.0, 0.16, mix(col, light, 0.40))
    t.rect(0.0, 0.16, 1.0, 0.19, deep)
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.19), (u, 1.0)], deep, 1.5)
        t.line([(u + 0.008, 0.19), (u + 0.008, 1.0)], mix(col, light, 0.30), 0.8)
    for _ in range(12):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.20, 0.92)
        ru = rng.uniform(0.03, 0.07); rv = rng.uniform(0.015, 0.04)
        t.ell(cu, cv, ru, rv, jit(STONE, rng, 6))
        t.ell(cu - ru * 0.2, cv - rv * 0.25, ru * 0.55, rv * 0.5, mix(STONE, light, 0.35))
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.22, 0.90, vertical=True, w=1.3)
    for _ in range(8):
        cu = rng.uniform(0.06, 0.94); cv = rng.uniform(0.86, 0.98)
        ru = rng.uniform(0.03, 0.07); rv = rng.uniform(0.014, 0.03)
        t.ell(cu, cv, ru, rv, mix(WEED, STONE, 0.40))
        t.ell(cu - ru * 0.2, cv - rv * 0.2, ru * 0.55, rv * 0.5, jit(WEED, rng, 8))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.20, 0.97, 0.34, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_generator(t, col, rng):
    light = mix(col, (246, 186, 128), 0.42)
    dark = mix(col, RUST, 0.55)
    deep = mix(RUST, (40, 20, 10), 0.50)
    grille = SEAM
    grille_l = mix(SEAM, (200, 208, 214), 0.35)
    cap = DARK
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # orange housing: top fuel-tank cap (#43332A) and base rail
    t.rect(0.0, 0.0, 1.0, 0.09, cap)
    t.rect(0.0, 0.0, 1.0, 0.025, mix(cap, SEAM, 0.40))
    t.rect(0.0, 0.09, 1.0, 0.115, deep)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(dark, deep, 0.40))
    # steel grille (#56606A): horizontal slats on the right half
    gx0, gx1, gy0, gy1 = 0.56, 0.92, 0.18, 0.80
    t.rect(gx0 - 0.02, gy0 - 0.02, gx1 + 0.02, gy1 + 0.02, deep)
    t.rect(gx0, gy0, gx1, gy1, mix(grille, deep, 0.30))
    for k in range(9):
        v = gy0 + (gy1 - gy0) * k / 8.0
        t.rect(gx0, v - 0.022, gx1, v + 0.022, grille)
        t.rect(gx0, v - 0.022, gx1, v - 0.010, grille_l)
        t.line([(gx0, v + 0.026), (gx1, v + 0.026)], deep, 1.4)
    # blank label plate on the left half (no lettering): rounded blank panel
    lx0, lx1, ly0, ly1 = 0.08, 0.44, 0.24, 0.52
    t.rect(lx0 - 0.018, ly0 - 0.018, lx1 + 0.018, ly1 + 0.018, deep)
    t.rect(lx0, ly0, lx1, ly1, mix(CREAM, col, 0.35))
    t.rect(lx0, ly0, lx1, ly0 + (ly1 - ly0) * 0.25, mix(CREAM, (255, 250, 235), 0.40))
    # two blank stripes only (no numbers, no words)
    t.line([(lx0 + 0.04, ly0 + 0.075), (lx1 - 0.06, ly0 + 0.075)], mix(SAND, deep, 0.25), 1.4)
    t.line([(lx0 + 0.04, ly0 + 0.040), (lx1 - 0.12, ly0 + 0.040)], mix(SAND, deep, 0.20), 1.2)
    # recoil handle, filler cap and switch paint
    t.ell(0.26, 0.68, 0.075, 0.050, deep)
    t.ell(0.26, 0.68, 0.050, 0.032, cap)
    t.ell(0.24, 0.66, 0.018, 0.012, mix(cap, grille_l, 0.40))
    t.rect(0.10, 0.76, 0.20, 0.86, deep)
    t.rect(0.115, 0.775, 0.185, 0.845, RUST)
    t.rect(0.115, 0.775, 0.185, 0.795, mix(RUST, (240, 190, 150), 0.35))
    # rust streaks (#A6512A) and scuffs
    for _ in range(14):
        u = rng.uniform(0.04, 0.94); v = rng.uniform(0.14, 0.66); ln = rng.uniform(0.08, 0.20)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + ln)], mix(RUST, col, rng.uniform(0.10, 0.45)),
               rng.uniform(1.4, 2.4))
        t.ell(u, v, 0.014, 0.026, mix(RUST, deep, 0.25))
    for _ in range(10):
        cu = rng.uniform(0.06, 0.94); cv = rng.uniform(0.14, 0.90)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.012, 0.03)
        t.ell(cu, cv, ru, rv, mix(dark, col, rng.uniform(0.20, 0.50)))
    t.hatch(0.03, 0.74, 0.97, 0.96, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.12, 0.97, 0.22, mix(light, (255, 255, 255), 0.20), 4, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_fuel_can(t, col, rng):
    light = mix(col, (240, 160, 120), 0.42)
    dark = mix(col, JUICE, 0.55)
    deep = mix(JUICE, (26, 12, 8), 0.50)
    cap = DARK
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # jerry can: stamped X ribbing and border frame
    t.rect(0.0, 0.0, 0.10, 1.0, mix(col, dark, 0.35))
    t.rect(0.90, 0.0, 1.0, 1.0, mix(col, dark, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, dark, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.025, light)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.10, 0.08), (0.90, 0.08), (0.90, 0.92), (0.10, 0.92), (0.10, 0.08)], deep, 2.0)
    # X ribs (#6E3320) across the face
    for (a, b) in (((0.16, 0.16), (0.84, 0.84)), ((0.84, 0.16), (0.16, 0.84))):
        t.line([a, b], deep, 6.0)
        t.line([a, b], dark, 4.0)
        t.line([(a[0] + 0.025, a[1] + 0.03), (b[0] + 0.025, b[1] + 0.03)], mix(light, col, 0.35), 1.2)
    # blank paint stripe (no markings, no words)
    t.rect(0.30, 0.44, 0.70, 0.56, mix(col, dark, 0.45))
    t.rect(0.32, 0.46, 0.68, 0.54, mix(col, light, 0.15))
    # spout cap (#43332A) at the top
    t.rect(0.62, 0.0, 0.84, 0.09, cap)
    t.rect(0.62, 0.0, 0.84, 0.03, mix(cap, SEAM, 0.40))
    t.ell(0.73, 0.045, 0.05, 0.025, mix(cap, (10, 8, 6), 0.40))
    # handle paint
    t.rect(0.20, 0.02, 0.58, 0.06, deep)
    t.rect(0.20, 0.02, 0.58, 0.035, mix(cap, SEAM, 0.30))
    for _ in range(10):
        cu = rng.uniform(0.12, 0.88); cv = rng.uniform(0.12, 0.88)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.012, 0.03)
        t.ell(cu, cv, ru, rv, mix(dark, col, rng.uniform(0.20, 0.50)))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.10, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_battery(t, col, rng):
    light = mix(col, STEEL_L, 0.55)
    dark = mix(col, (18, 22, 28), 0.50)
    deep = mix(col, (10, 12, 16), 0.60)
    warn = BRASS
    warn_l = mix(BRASS, (255, 240, 180), 0.40)
    cable = RUST
    cable_l = mix(RUST, (240, 170, 130), 0.35)
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # steel case: top lid band, base rail and corner bolts
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.40))
    t.rect(0.0, 0.10, 1.0, 0.125, deep)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.35))
    for u in (0.0, 0.94):
        t.rect(u, 0.10, u + 0.06, 0.92, mix(col, dark, 0.35))
    for (u, v) in ((0.04, 0.05), (0.96, 0.05), (0.04, 0.95), (0.96, 0.95)):
        t.ell(u, v, 0.030, 0.028, mix(col, (220, 226, 232), 0.45))
        t.ell(u, v, 0.014, 0.013, deep)
    # dark vent panel (#43332A) with slots on the left
    t.rect(0.10, 0.22, 0.40, 0.60, deep)
    t.rect(0.115, 0.235, 0.385, 0.585, DARK)
    for k in range(5):
        v = 0.27 + k * 0.065
        t.rect(0.14, v, 0.36, v + 0.028, deep)
        t.rect(0.14, v, 0.36, v + 0.009, mix(SEAM, (200, 208, 214), 0.30))
    # blank warning strip paint (#C9AA56): two blank bands only, no text
    t.rect(0.10, 0.70, 0.62, 0.86, deep)
    t.rect(0.112, 0.712, 0.608, 0.848, warn)
    t.rect(0.112, 0.712, 0.608, 0.752, warn_l)
    for k in range(4):
        u = 0.16 + k * 0.11
        t.poly([(u, 0.712), (u + 0.05, 0.712), (u + 0.03, 0.848), (u - 0.02, 0.848)], mix(DARK, col, 0.40))
    t.rect(0.112, 0.712, 0.608, 0.722, mix(warn, (255, 255, 255), 0.30))
    # cables paint (#A6512A): two thick cables looping from the terminals
    for (u0, v0) in ((0.54, 0.14), (0.68, 0.14)):
        pts = [(u0, v0), (u0 + 0.03, v0 + 0.22), (u0 + 0.12, v0 + 0.40), (u0 + 0.10, v0 + 0.60)]
        t.line(pts, deep, 6.5)
        t.line(pts, cable, 4.4)
        t.line([(p[0] - 0.018, p[1]) for p in pts], cable_l, 1.2)
        t.ell(u0, v0, 0.045, 0.035, deep)
        t.ell(u0, v0, 0.032, 0.024, mix(SEAM, (220, 226, 232), 0.45))
    for _ in range(10):
        cu = rng.uniform(0.06, 0.94); cv = rng.uniform(0.14, 0.90)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.012, 0.03)
        t.ell(cu, cv, ru, rv, mix(RUST, col, rng.uniform(0.20, 0.55)))
    t.hatch(0.03, 0.74, 0.97, 0.90, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.14, 0.97, 0.30, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_flag(t, col, rng):
    light = mix(col, (240, 150, 110), 0.42)
    dark = mix(col, (70, 26, 14), 0.55)
    deep = mix(col, (30, 12, 8), 0.60)
    stripe = BRASS
    stripe_l = mix(BRASS, (255, 244, 196), 0.40)
    worn = STONE
    bands_v(t, col, rng, mix(col, light, 0.30), mix(col, dark, 0.40))
    # faded warning flag: alternating blank stripes (#C9AA56), no lettering
    for k in range(5):
        v0 = 0.16 + k * 0.14
        if k % 2 == 0:
            t.rect(0.06, v0, 0.94, v0 + 0.09, stripe)
            t.rect(0.06, v0, 0.94, v0 + 0.025, stripe_l)
            t.rect(0.06, v0 + 0.07, 0.94, v0 + 0.09, mix(stripe, dark, 0.40))
    # hoist edge (left, near the mast) and fly end frayed
    t.rect(0.0, 0.0, 0.07, 1.0, mix(col, dark, 0.35))
    t.rect(0.0, 0.0, 0.02, 1.0, light)
    t.line([(0.07, 0.0), (0.07, 1.0)], deep, 1.8)
    for k in range(8):
        v = 0.08 + k * 0.12
        ln = rng.uniform(0.03, 0.11)
        t.poly([(0.94, v), (0.94 - ln, v + 0.045), (0.94, v + 0.10)], mix(col, dark, 0.35))
    # worn patches (#8C7A64) and fade holes
    for _ in range(14):
        cu = rng.uniform(0.10, 0.90); cv = rng.uniform(0.08, 0.92)
        ru = rng.uniform(0.03, 0.08); rv = rng.uniform(0.02, 0.05)
        t.ell(cu, cv, ru, rv, mix(worn, col, rng.uniform(0.20, 0.55)))
        t.ell(cu - ru * 0.2, cv - rv * 0.2, ru * 0.5, rv * 0.5, mix(worn, (240, 226, 200), 0.35))
    for _ in range(6):
        u = rng.uniform(0.14, 0.80); v = rng.uniform(0.12, 0.80)
        t.line([(u, v), (u + rng.uniform(0.06, 0.16), v + rng.uniform(-0.08, 0.10))],
               mix(col, dark, rng.uniform(0.30, 0.55)), rng.uniform(1.3, 2.0))
    t.hatch(0.10, 0.72, 0.94, 0.94, deep, 10, 0.09, -0.7, 1.2)
    t.hatch(0.10, 0.06, 0.94, 0.22, mix(light, (255, 240, 220), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


D = {
    "Footing_FL": paint_footing, "Footing_FR": paint_footing, "Footing_BL": paint_footing,
    "Footing_BR": paint_footing,
    "Leg_FL": paint_leg, "Leg_FR": paint_leg, "Leg_BL": paint_leg, "Leg_BR": paint_leg,
    "Brace_Front": paint_brace, "Brace_Back": paint_brace, "Brace_Left": paint_brace,
    "Brace_Right": paint_brace,
    "Deck": paint_deck,
    "Rail_Post_FL": paint_post, "Rail_Post_FR": paint_post, "Rail_Post_BL": paint_post,
    "Rail_Post_BR": paint_post,
    "Rail_Front": paint_rail, "Rail_Back": paint_rail, "Rail_Left": paint_rail,
    "Rail_Right": paint_rail,
    "Ladder_Rail_L": paint_ladder_rail, "Ladder_Rail_R": paint_ladder_rail,
    "Ladder_Rung_1": paint_rung, "Ladder_Rung_2": paint_rung, "Ladder_Rung_3": paint_rung,
    "Ladder_Rung_4": paint_rung, "Ladder_Rung_5": paint_rung, "Ladder_Rung_6": paint_rung,
    "Ladder_Rung_7": paint_rung, "Ladder_Rung_8": paint_rung,
    "Mast": paint_mast, "Top_Light": paint_top_light, "Dish": paint_dish,
    "Yagi_Boom": paint_yagi, "Yagi_Elem_1": paint_yagi, "Yagi_Elem_2": paint_yagi,
    "Yagi_Elem_3": paint_yagi,
    "Tarp_Canopy": paint_tarp, "Floodlight_Arm": paint_arm, "Floodlight_Head": paint_head,
    "Solar_Panel": paint_solar, "Solar_Foot": paint_solar_foot, "Generator": paint_generator,
    "Fuel_Can": paint_fuel_can, "Battery_Bank": paint_battery, "Flag": paint_flag,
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
    rng = random.Random(0xBEA0C0DE)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 47, len(rects)
    assert set(rects) == set(L.PART_BY_NAME), sorted(set(L.PART_BY_NAME) - set(rects))
    assert set(D) == set(L.PART_BY_NAME), sorted(set(L.PART_BY_NAME) ^ set(D))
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
