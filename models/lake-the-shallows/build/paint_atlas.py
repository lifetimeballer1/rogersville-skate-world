# GROUND-PASS-8-lake-the-shallows
# WALLS-PASS-7-lake-the-shallows
# DOORS-PASS-6-lake-the-shallows
# ROOF-PASS-5-lake-the-shallows
"""# fixpass1-lake-the-shallows-atlas
Hand-painted 1024 px atlas for lake-the-shallows (system Python + PIL).

42 tiles: Ground_Bank, Water_Slab, Dock_Deck, Rowboat_Hull 256 px; Tent_Green,
Tent_Rust, Tarp_Canopy 192 px; Reeds_1, Supply_Crate, Campfire_Tripod 160 px;
Reeds_2..4, Campfire_Ring, Campfire_Logs, Campfire_Pot, Lily_Pads_1,
Fence_Rail_Top/Low, Log_Bench_1..3, Rowboat_Oar 128 px; Shore_Rock_1/2/3,
Lily_Pads_2, Log_Bench_4, Dock_Lantern, Rowboat_Seat_1/2, Tarp_Post_1..4,
Fence_Post_1..3, Dock_Post_1..4 96 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec (per part row); no lettering, crate stencil is a blank
faded rectangle (paint only).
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
                   "lake-the-shallows-paint.png")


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
EARTH = H("#6A5040")
GRASS = H("#6E7048")
GRASS_L = H("#8C8F63")
WATER = H("#4F7C82")
WATER_D = H("#3B4A5A")
SHALLOW = H("#6A5040")
STONE = H("#8C7A64")
SLATE = H("#56606A")
REED = H("#6E7048")
REED_L = H("#8C8F63")
REED_D = H("#4E5434")
SEED = H("#43332A")
WOOD_L = H("#907060")
WOOD = H("#6A5040")
WOOD_D = H("#43332A")
MOSS = H("#5A7830")
LENS = H("#E8A43A")
T_OLIVE = H("#6E7048")
T_OLIVE_D = H("#4E5434")
T_OLIVE_L = H("#8C8F63")
T_RUST = H("#A6512A")
T_RUST_D = H("#6E3320")
T_RUST_L = H("#C97A3F")
TARP = H("#B59E78")
TARP_D = H("#7C6A4E")
TARP_OL = H("#6E7048")
IRON = H("#56606A")
IRON_D = H("#43332A")
EMBER = H("#E8A43A")
LILY = H("#5A7830")
LILY_L = H("#7C9648")
BLOOM = H("#E8E1CF")


# ------------------------------------------------------------------ painters -
def bands3(t, cl, cm, cd):
    t.rect(0.0, 0.0, 0.34, 1.0, cl)
    t.rect(0.34, 0.0, 0.66, 1.0, cm)
    t.rect(0.66, 0.0, 1.0, 1.0, cd)


def rivets(t, pts, deep, hi):
    for u, v in pts:
        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)
        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)


def paint_ground(t, col, rng):
    # GROUND-PASS-8: clean tile: 3 flat value bands, crisp patch edges, straight paths.
    dark = mix(EARTH, (26, 18, 12), 0.46)
    deep = mix(GRASS, (22, 26, 14), 0.52)
    grass_l = mix(GRASS, GRASS_L, 0.72)
    earth_l = mix(EARTH, GRASS_L, 0.30)
    # 3 flat value bands: grass top, earth middle, dark lower bank
    t.rect(0.0, 0.0, 1.0, 0.32, mix(GRASS, grass_l, 0.30))
    t.rect(0.0, 0.32, 1.0, 0.68, mix(EARTH, grass_l, 0.18))
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    # crisp shoreline strip and mud band at v=0 (bank edge z=-1)
    t.rect(0.0, 0.0, 1.0, 0.045, mix(EARTH, (20, 16, 10), 0.42))
    t.rect(0.0, 0.045, 1.0, 0.085, mix(EARTH, grass_l, 0.34))
    t.line([(0.0, 0.045), (1.0, 0.045)], mix(dark, (10, 8, 6), 0.40), 1.6)
    t.line([(0.0, 0.085), (1.0, 0.085)], mix(dark, EARTH, 0.30), 1.2)
    # crisp grass patches: flat rectangles, 2 tones, dark straight outlines
    patches = [(0.04, 0.14, 0.30, 0.26), (0.46, 0.12, 0.72, 0.24), (0.78, 0.16, 0.96, 0.28),
               (0.08, 0.42, 0.22, 0.56), (0.54, 0.40, 0.70, 0.54), (0.82, 0.44, 0.96, 0.60),
               (0.16, 0.74, 0.34, 0.88), (0.60, 0.72, 0.80, 0.86), (0.86, 0.70, 0.97, 0.84)]
    for (u0, v0, u1, v1) in patches:
        h = v1 - v0
        t.rect(u0, v0, u1, v1, mix(GRASS, grass_l, 0.36))
        t.rect(u0, v0, u1, v0 + h * 0.34, grass_l)
        t.rect(u0, v1 - h * 0.26, u1, v1, mix(GRASS, deep, 0.34))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.5)
    # campsite clearings: flat earth patches with crisp edges
    for (u0, v0, u1, v1) in ((0.51, 0.19, 0.63, 0.27), (0.19, 0.36, 0.28, 0.44),
                             (0.40, 0.42, 0.46, 0.48), (0.69, 0.54, 0.78, 0.61),
                             (0.32, 0.72, 0.36, 0.76), (0.33, 0.03, 0.45, 0.08)):
        h = v1 - v0
        t.rect(u0, v0, u1, v1, earth_l)
        t.rect(u0, v0, u1, v0 + h * 0.30, mix(earth_l, (236, 222, 190), 0.22))
        t.rect(u0, v1 - h * 0.24, u1, v1, mix(EARTH, dark, 0.34))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], mix(EARTH, (22, 16, 12), 0.50), 1.5)
    # straight worn path from the dock landing (u 0.39, v 0.09) to the fire ring and tents
    def strip(pts, w, c):
        for i in range(len(pts) - 1):
            t.line([pts[i], pts[i + 1]], c, w)
    strip([(0.39, 0.09), (0.50, 0.18), (0.57, 0.22)], 3.4, earth_l)
    strip([(0.39, 0.09), (0.50, 0.18), (0.57, 0.22)], 1.4, mix(earth_l, (240, 226, 196), 0.34))
    strip([(0.55, 0.23), (0.45, 0.36), (0.42, 0.44)], 2.6, earth_l)
    strip([(0.60, 0.24), (0.68, 0.40), (0.73, 0.54)], 2.6, earth_l)
    strip([(0.44, 0.47), (0.39, 0.58), (0.34, 0.72)], 2.6, earth_l)
    # fence line strip along v 0.948 from u 0.52 to 0.85
    t.rect(0.52, 0.938, 0.85, 0.958, earth_l)
    t.line([(0.52, 0.938), (0.85, 0.938)], mix(EARTH, dark, 0.40), 1.2)
    t.line([(0.52, 0.958), (0.85, 0.958)], mix(EARTH, dark, 0.40), 1.2)


def paint_water(t, col, rng):
    # GROUND-PASS-8: clean tile: 3 flat value bands, crisp ripple lines, flat shadows.
    light = mix(WATER, (160, 208, 210), 0.44)
    dark = mix(WATER, WATER_D, 0.68)
    deep = mix(WATER_D, (14, 22, 30), 0.48)
    shallow = mix(SHALLOW, WATER, 0.42)
    # 3 flat value bands: shallow near shore (v high), mid, deep far (v low)
    t.rect(0.0, 0.0, 1.0, 0.30, mix(WATER, WATER_D, 0.52))
    t.rect(0.0, 0.30, 1.0, 0.72, WATER)
    t.rect(0.0, 0.72, 1.0, 1.0, mix(WATER, (150, 196, 198), 0.36))
    t.rect(0.0, 0.0, 1.0, 0.12, dark)
    t.rect(0.0, 0.84, 1.0, 1.0, shallow)
    t.line([(0.0, 0.12), (1.0, 0.12)], deep, 1.5)
    t.line([(0.0, 0.72), (1.0, 0.72)], mix(WATER_D, WATER, 0.40), 1.3)
    t.line([(0.0, 0.84), (1.0, 0.84)], mix(SHALLOW, (24, 18, 12), 0.42), 1.5)
    t.rect(0.0, 0.95, 1.0, 1.0, mix(SHALLOW, (28, 20, 14), 0.38))
    # crisp horizontal ripple lines with light under-line
    for (v, u0, u1, c) in ((0.20, 0.06, 0.32, dark), (0.26, 0.42, 0.70, light), (0.36, 0.12, 0.40, light),
                           (0.46, 0.52, 0.82, dark), (0.54, 0.05, 0.30, dark), (0.62, 0.62, 0.94, light),
                           (0.78, 0.10, 0.38, light), (0.90, 0.46, 0.74, shallow)):
        t.line([(u0, v), (u1, v)], c, 2.2)
        t.line([(u0 + 0.03, v + 0.014), (u1 - 0.03, v + 0.014)], mix(c, (226, 244, 244), 0.30), 1.0)
    # dock shadow: flat dark rectangle + crisp shadow bars; boat shadow: flat octagons
    t.rect(0.325, 0.02, 0.455, 0.98, mix(dark, deep, 0.30))
    for k in range(5):
        vv = 0.10 + 0.19 * k
        t.line([(0.332, vv), (0.448, vv)], deep, 1.8)
    t.poly([(0.115, 0.46), (0.140, 0.24), (0.200, 0.24), (0.227, 0.46), (0.200, 0.70), (0.140, 0.70)],
           mix(dark, deep, 0.34))
    t.poly([(0.140, 0.46), (0.156, 0.32), (0.186, 0.32), (0.202, 0.46), (0.186, 0.60), (0.156, 0.60)],
           mix(WATER_D, (10, 16, 24), 0.45))
    # small crisp shore glints at the shallow band
    for u in (0.06, 0.24, 0.36, 0.58, 0.70, 0.86):
        t.rect(u, 0.87, u + 0.07, 0.882, mix(shallow, (236, 244, 240), 0.40))


def _rock(t, col, rng, tint):
    # LS9-ROCK: 3 clean value bands, crisp angular facets, joints.
    light = mix(col, (232, 220, 198), 0.42)
    mid = mix(col, SLATE, 0.24)
    dark = mix(col, SLATE, 0.68)
    deep = mix(SLATE, (16, 20, 24), 0.46)
    bands3(t, light, mid, dark)
    for i, (u0, v0, u1, v1) in enumerate(((0.08, 0.14, 0.44, 0.48), (0.52, 0.10, 0.90, 0.42),
                                          (0.18, 0.56, 0.56, 0.86), (0.62, 0.54, 0.92, 0.88))):
        c = mix(mid, light if i % 2 == 0 else dark, 0.36)
        t.poly([(u0, v0), (u1, v0 + 0.04), (u1 - 0.05, v1), (u0 + 0.04, v1 - 0.03)], c)
        t.line([(u0, v0), (u1, v0 + 0.04), (u1 - 0.05, v1), (u0 + 0.04, v1 - 0.03), (u0, v0)], deep, 1.4)
        t.line([(u0 + 0.10, v0 + 0.10), (u1 - 0.12, v0 + 0.30)], mix(c, light, 0.40), 1.1)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (255, 250, 238), 0.28))
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.6)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.6)
    rivets(t, ((0.12, 0.08), (0.50, 0.08), (0.88, 0.08), (0.12, 0.94), (0.50, 0.94), (0.88, 0.94)), deep, light)


def paint_rock1(t, col, rng):
    _rock(t, col, rng, 0.0)


def paint_rock2(t, col, rng):
    _rock(t, col, rng, 1.0)


def paint_rock3(t, col, rng):
    _rock(t, col, rng, 2.0)


def _reeds(t, col, rng, seeds, warm):
    # LS9-REEDS: 3 clean value bands, crisp reed blades and seed heads.
    light = mix(col, REED_L, 0.72)
    dark = mix(col, REED_D, 0.66)
    deep = mix(REED_D, (18, 24, 14), 0.50)
    bands3(t, light, col, dark)
    t.rect(0.0, 0.90, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (224, 236, 190), 0.30))
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.5)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.5)
    for k in range(9):
        u = 0.06 + k * 0.105
        lean = 0.04 if k % 2 == 0 else -0.04
        w = 0.020
        v0 = 0.14 + 0.05 * (k % 3)
        cc = light if k % 3 == 0 else (col if k % 3 == 1 else mix(col, dark, 0.55))
        t.poly([(u - w, 0.90), (u + w, 0.90), (u + w * 0.6 + lean, (v0 + 0.90) * 0.5), (u + lean, v0)], cc)
        t.line([(u, 0.90), (u + lean, v0)], deep, 1.2)
        if k % 3 == 1:
            t.line([(u - w * 0.5, 0.86), (u + lean + w * 0.4, v0 + 0.06)], mix(cc, light, 0.45), 0.9)
        if seeds and k in (1, 4, 7):
            t.rect(u + lean - 0.014, v0 - 0.02, u + lean + 0.014, v0 + 0.14, SEED)
            t.rect(u + lean - 0.006, v0, u + lean + 0.006, v0 + 0.12, mix(SEED, light, 0.30))
            t.line([(u + lean, v0), (u + lean, 0.90)], deep, 1.3)
    rivets(t, ((0.10, 0.94), (0.90, 0.94)), deep, light)


def paint_reeds1(t, col, rng):
    _reeds(t, col, rng, True, True)


def paint_reeds(t, col, rng):
    _reeds(t, col, rng, False, False)


def paint_dock_deck(t, col, rng):
    # GROUND-PASS-8: clean tile: 3 flat value bands, crisp plank seams, nails, flat moss.
    light = mix(col, (242, 212, 170), 0.42)
    dark = mix(col, WOOD, 0.66)
    deep = mix(WOOD_D, (16, 10, 8), 0.48)
    moss = MOSS
    moss_l = mix(MOSS, (176, 196, 110), 0.42)
    moss_d = mix(MOSS, (26, 38, 18), 0.50)
    # 3 flat value bands across the deck
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.30))
    t.rect(0.0, 0.30, 1.0, 0.64, col)
    t.rect(0.0, 0.64, 1.0, 1.0, mix(col, dark, 0.42))
    nb = 16
    for r in range(nb):
        v0 = r / float(nb)
        v1 = (r + 1) / float(nb)
        h = v1 - v0
        rt = mix(col, light if r % 2 == 0 else dark, 0.16)
        t.rect(0.06, v0, 0.94, v1, rt)
        t.rect(0.06, v0, 0.94, v0 + h * 0.30, mix(rt, light, 0.36))
        t.rect(0.06, v1 - h * 0.22, 0.94, v1, mix(rt, dark, 0.40))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
        t.line([(0.06, v0 + 0.006), (0.94, v0 + 0.006)], mix(rt, light, 0.46), 0.9)
        nail(t, 0.07, (v0 + v1) * 0.5, deep, mix(SLATE, (232, 238, 244), 0.42), 0.012, 0.010)
        nail(t, 0.93, (v0 + v1) * 0.5, deep, mix(SLATE, (232, 238, 244), 0.42), 0.012, 0.010)
        if r == 5:
            t.line([(0.28, v0 + h * 0.20), (0.40, v0 + h * 0.55), (0.36, v1 - h * 0.10)], deep, 1.5)
        if r == 11:
            t.rect(0.84, v0 + h * 0.08, 0.94, v1 - h * 0.08, mix(rt, deep, 0.55))
            t.line([(0.84, v0 + h * 0.08), (0.84, v1 - h * 0.08)], deep, 1.5)
    # edge beams along both sides, crisp
    t.rect(0.0, 0.0, 0.06, 1.0, mix(dark, deep, 0.30))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 0.06, 0.35, mix(dark, light, 0.14))
    t.line([(0.06, 0.0), (0.06, 1.0)], deep, 1.8)
    t.line([(0.94, 0.0), (0.94, 1.0)], deep, 1.8)
    # flat moss strips at the lake end (v<0.08) and the bank end (v>0.92)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(moss_d, dark, 0.30))
    t.rect(0.0, 0.92, 1.0, 0.938, moss)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(moss_d, dark, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.018, moss)
    for u in (0.16, 0.42, 0.68, 0.90):
        t.rect(u, 0.94, u + 0.05, 0.958, moss_l)
        t.rect(u + 0.06, 0.02, u + 0.10, 0.036, mix(moss, moss_l, 0.5))


def _post(t, col, rng, waterline=False, gauge=False):
    # WALLS-PASS-7: clean tile: 3 flat value bands, crisp grain seams, nails.
    light = mix(col, (224, 186, 146), 0.46)
    dark = mix(col, WOOD_D, 0.64)
    deep = mix(WOOD_D, (10, 8, 6), 0.44)
    # 3 flat value bands across the post face
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.42))
    t.rect(0.0, 0.30, 1.0, 0.64, col)
    t.rect(0.0, 0.64, 1.0, 1.0, mix(col, dark, 0.50))
    # crisp vertical grain seams (straight, 3 per side)
    for u in (0.20, 0.44, 0.68):
        t.line([(u, 0.08), (u, 0.97)], mix(col, dark, 0.55), 1.3)
        t.line([(u + 0.016, 0.10), (u + 0.016, 0.95)], mix(col, light, 0.34), 0.9)
    # lit left edge, shaded right edge and top cut
    t.rect(0.0, 0.0, 0.10, 1.0, mix(col, light, 0.34))
    t.rect(0.90, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.10, 0.0), (0.10, 1.0)], deep, 1.3)
    t.line([(0.90, 0.0), (0.90, 1.0)], deep, 1.3)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.36))
    t.rect(0.0, 0.0, 1.0, 0.022, mix(light, (255, 244, 224), 0.30))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.5)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.30))
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.5)
    if gauge:
        for vv in (0.115, 0.155, 0.195):
            t.rect(0.0, vv, 1.0, vv + 0.028, mix(TARP, col, 0.30))
            t.rect(0.0, vv, 1.0, vv + 0.010, mix(TARP, (240, 232, 210), 0.45))
            t.line([(0.0, vv + 0.028), (1.0, vv + 0.028)], deep, 1.3)
    if waterline:
        # dark wet band below y=0.2 (v > 0.80) with a crisp scum line
        t.rect(0.0, 0.80, 1.0, 1.0, mix(dark, deep, 0.30))
        t.rect(0.0, 0.80, 1.0, 0.825, mix(MOSS, dark, 0.42))
        t.rect(0.0, 0.92, 1.0, 1.0, deep)
        t.line([(0.0, 0.80), (1.0, 0.80)], deep, 1.5)
    # fastener marks: two nails near the top, two near the bottom
    for (nu, nv) in ((0.06, 0.16), (0.94, 0.16), (0.06, 0.84), (0.94, 0.84)):
        t.ell(nu, nv, 0.026, 0.020, deep)
        t.ell(nu - 0.008, nv - 0.006, 0.011, 0.008, mix(SLATE, (232, 238, 244), 0.42))


def paint_dock_post(t, col, rng):
    _post(t, col, rng, waterline=True, gauge=False)


def paint_tarp_post(t, col, rng):
    _post(t, col, rng, waterline=False, gauge=False)


def paint_fence_post(t, col, rng):
    _post(t, col, rng, waterline=False, gauge=False)


def paint_dock_lantern(t, col, rng):
    # DOORS-PASS-6: clean tile: 3 flat value bands, crisp seams, rivets.
    iron = IRON
    iron_l = mix(IRON, (206, 216, 224), 0.42)
    iron_d = mix(IRON, (18, 22, 26), 0.50)
    iron_deep = mix(IRON_D, (8, 8, 8), 0.40)
    lens_l = mix(LENS, (255, 232, 170), 0.52)
    lens_d = mix(LENS, (150, 84, 22), 0.52)
    # 3 flat value bands on the lens: light top, amber mid, deep amber bottom
    t.rect(0.0, 0.27, 1.0, 0.43, lens_l)
    t.rect(0.0, 0.43, 1.0, 0.60, LENS)
    t.rect(0.0, 0.60, 1.0, 0.74, lens_d)
    # cap and lid
    t.rect(0.0, 0.0, 1.0, 0.11, mix(iron, iron_l, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.03, iron_l)
    t.rect(0.0, 0.11, 1.0, 0.27, iron)
    t.rect(0.0, 0.11, 1.0, 0.145, iron_l)
    t.rect(0.0, 0.235, 1.0, 0.27, iron_d)
    t.line([(0.0, 0.11), (1.0, 0.11)], iron_deep, 1.8)
    t.line([(0.0, 0.27), (1.0, 0.27)], iron_deep, 1.8)
    # cage bars around the 7 sides, crisp edges
    for u in (0.0, 0.24, 0.50, 0.76):
        t.rect(u, 0.27, min(1.0, u + 0.055), 0.74, iron)
        t.rect(u, 0.27, min(1.0, u + 0.020), 0.74, iron_l)
        t.line([(min(1.0, u + 0.055), 0.27), (min(1.0, u + 0.055), 0.74)], iron_deep, 1.5)
    t.line([(0.0, 0.74), (1.0, 0.74)], iron_deep, 1.7)
    # base
    t.rect(0.0, 0.74, 1.0, 0.93, iron)
    t.rect(0.0, 0.74, 1.0, 0.78, iron_l)
    t.rect(0.0, 0.88, 1.0, 1.0, iron_d)
    t.rect(0.0, 0.965, 1.0, 1.0, iron_deep)
    # bail handle ring
    t.ring(0.5, 0.055, 0.16, 0.045, iron_deep, 2.2)
    t.ring(0.5, 0.055, 0.16, 0.045, iron, 1.2)
    # flat flame polygon inside the lens
    t.poly([(0.30, 0.66), (0.36, 0.50), (0.42, 0.58), (0.46, 0.40), (0.54, 0.62), (0.48, 0.38),
            (0.38, 0.36), (0.32, 0.52)], mix(lens_l, (255, 250, 226), 0.50))
    # rivets on the lid and base
    for (ru, rv) in ((0.10, 0.19), (0.35, 0.19), (0.62, 0.19), (0.88, 0.19), (0.12, 0.83), (0.40, 0.83),
                     (0.68, 0.83), (0.92, 0.83)):
        t.ell(ru, rv, 0.032, 0.022, iron_deep)
        t.ell(ru - 0.009, rv - 0.007, 0.014, 0.010, iron_l)


def paint_rowboat_hull(t, col, rng):
    # LS9-ROWBOAT: 3 clean bands, crisp plank seams and fasteners.
    light = mix(col, WOOD_L, 0.78)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.40)
    bands3(t, light, col, dark)
    for v in (0.20, 0.40, 0.60, 0.80):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)
    rivets(t, ((0.08, 0.10), (0.50, 0.10), (0.92, 0.10), (0.10, 0.70), (0.50, 0.70), (0.90, 0.70),
               (0.10, 0.94), (0.50, 0.94), (0.90, 0.94)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(light, (240, 220, 190), 0.35))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.6)


def paint_seat(t, col, rng):
    # LS9-SEAT: 3 clean bands, crisp board seams and fasteners.
    light = mix(col, WOOD_L, 0.78)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.40)
    bands3(t, light, col, dark)
    for v in (0.33, 0.66):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.40), 0.9)
    rivets(t, ((0.10, 0.14), (0.90, 0.14), (0.10, 0.50), (0.90, 0.50), (0.10, 0.86), (0.90, 0.86)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (240, 220, 190), 0.35))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)


def paint_oar(t, col, rng):
    # LS9-OAR: 3 clean bands, crisp shaft bands and fasteners.
    light = mix(col, WOOD_L, 0.78)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.40)
    bands3(t, light, col, dark)
    for v in (0.10, 0.28, 0.72, 0.90):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    t.rect(0.20, 0.28, 0.80, 0.72, mix(col, dark, 0.30))
    t.line([(0.20, 0.28), (0.80, 0.28), (0.80, 0.72), (0.20, 0.72), (0.20, 0.28)], deep, 1.5)
    rivets(t, ((0.50, 0.18), (0.50, 0.82)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)


def _tent(t, col, rng, darkc, lightc, mid_light):
    # ROOF-PASS-5: 3 flat value bands, crisp canvas seams, ridge line, tie pegs.
    light = mix(col, lightc, 0.72)
    mid = mix(col, (150, 140, 110), 0.16)
    dark = mix(col, darkc, 0.68)
    deep = mix(darkc, (26, 22, 16), 0.55)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.075, mix(col, light, 0.46))
    t.rect(0.0, 0.0, 1.0, 0.022, mix(light, (250, 244, 226), 0.34))
    t.line([(0.0, 0.075), (1.0, 0.075)], deep, 1.8)
    for k in range(1, 12):
        u = k / 12.0
        t.rect(u - 0.010, 0.024, u + 0.010, 0.056, deep)
        t.rect(u - 0.005, 0.030, u + 0.005, 0.050, mix(light, (255, 250, 236), 0.30))
    for u in (0.2, 0.4, 0.6, 0.8):
        t.line([(u, 0.075), (u, 0.965)], deep, 1.6)
        t.line([(u + 0.010, 0.075), (u + 0.010, 0.965)], mix(col, light, 0.34), 1.0)
    t.poly([(0.40, 0.30), (0.60, 0.30), (0.615, 0.95), (0.385, 0.95)], mix(dark, deep, 0.55))
    t.poly([(0.40, 0.30), (0.455, 0.32), (0.43, 0.95), (0.385, 0.95)], mix(col, light, 0.36))
    t.poly([(0.60, 0.30), (0.545, 0.32), (0.57, 0.95), (0.615, 0.95)], mix(col, dark, 0.24))
    t.line([(0.40, 0.30), (0.60, 0.30)], deep, 1.9)
    t.line([(0.40, 0.30), (0.385, 0.95)], deep, 1.7)
    t.line([(0.60, 0.30), (0.615, 0.95)], deep, 1.7)
    t.line([(0.50, 0.32), (0.50, 0.94)], deep, 1.3)
    for vv in (0.42, 0.60, 0.78):
        t.rect(0.486, vv - 0.014, 0.514, vv + 0.014, deep)
        t.rect(0.493, vv - 0.007, 0.507, vv + 0.007, mix(WOOD_L, (240, 220, 186), 0.4))
    for (a, b) in (((0.40, 0.34), (0.20, 0.52)), ((0.60, 0.34), (0.80, 0.52)),
                   ((0.12, 0.40), (0.02, 0.93)), ((0.88, 0.40), (0.98, 0.93))):
        t.line([a, b], mix(TARP, col, 0.40), 2.0)
        t.line([a, b], mix(TARP, (238, 228, 204), 0.34), 0.9)
        t.rect(b[0] - 0.018, b[1] - 0.018, b[0] + 0.018, b[1] + 0.018, deep)
    for (cu, cv, s) in ((0.17, 0.30, 0.050), (0.76, 0.24, 0.046), (0.28, 0.70, 0.054), (0.80, 0.72, 0.048)):
        pc = mix(col, lightc if (int(cu * 100) + int(cv * 100)) % 2 == 0 else mid_light, 0.40)
        t.rect(cu - s, cv - s * 0.7, cu + s, cv + s * 0.7, pc)
        t.rect(cu - s, cv - s * 0.7, cu + s, cv - s * 0.7 + s * 0.5, mix(pc, light, 0.40))
        t.rect(cu - s, cv + s * 0.2, cu + s, cv + s * 0.7, mix(pc, dark, 0.35))
        t.line([(cu - s, cv - s * 0.7), (cu + s, cv - s * 0.7)], deep, 1.5)
        t.line([(cu - s, cv + s * 0.7), (cu + s, cv + s * 0.7)], deep, 1.5)
        t.line([(cu - s, cv - s * 0.7), (cu - s, cv + s * 0.7)], deep, 1.5)
        t.line([(cu + s, cv - s * 0.7), (cu + s, cv + s * 0.7)], deep, 1.5)
        for q in (-0.5, 0.0, 0.5):
            t.rect(cu + q * s - 0.008, cv - s * 0.7 - 0.006, cu + q * s + 0.008, cv - s * 0.7 + 0.006, deep)
            t.rect(cu + q * s - 0.008, cv + s * 0.7 - 0.006, cu + q * s + 0.008, cv + s * 0.7 + 0.006, deep)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(dark, deep, 0.40))
    t.line([(0.0, 0.93), (1.0, 0.93)], deep, 1.8)


def paint_tent_green(t, col, rng):
    _tent(t, col, rng, T_OLIVE_D, T_OLIVE_L, T_OLIVE_L)


def paint_tent_rust(t, col, rng):
    _tent(t, col, rng, T_RUST_D, T_RUST_L, T_RUST_L)


def paint_tarp(t, col, rng):
    # ROOF-PASS-5: 3 flat value bands, crisp panel seams, grommets, olive patch.
    light = mix(col, (244, 230, 202), 0.46)
    mid = mix(col, TARP_D, 0.18)
    dark = mix(col, TARP_D, 0.66)
    deep = mix(TARP_D, (40, 32, 22), 0.58)
    olive = TARP_OL
    olive_l = mix(TARP_OL, (176, 180, 116), 0.42)
    olive_d = mix(TARP_OL, (44, 48, 28), 0.50)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.36), 1.0)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.46))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    t.rect(0.0, 0.94, 1.0, 1.0, dark)
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.6)
    for (gu, gv) in ((0.06, 0.08), (0.50, 0.06), (0.94, 0.08), (0.06, 0.92), (0.50, 0.94), (0.94, 0.92)):
        t.rect(gu - 0.026, gv - 0.024, gu + 0.026, gv + 0.024, deep)
        t.rect(gu - 0.015, gv - 0.014, gu + 0.015, gv + 0.014, mix(SLATE, (210, 214, 218), 0.40))
        t.rect(gu - 0.006, gv - 0.006, gu + 0.006, gv + 0.006, deep)
    t.poly([(0.62, 0.64), (0.90, 0.60), (0.94, 0.70), (0.94, 0.94), (0.70, 0.94), (0.60, 0.82)], olive)
    t.poly([(0.62, 0.64), (0.90, 0.60), (0.92, 0.66), (0.64, 0.70)], olive_l)
    t.poly([(0.66, 0.78), (0.94, 0.74), (0.94, 0.94), (0.72, 0.94)], olive_d)
    t.line([(0.62, 0.64), (0.90, 0.60), (0.94, 0.70), (0.94, 0.94), (0.70, 0.94), (0.60, 0.82),
            (0.62, 0.64)], deep, 1.9)
    for q in range(5):
        t.rect(0.64 + q * 0.065, 0.64 - q * 0.006, 0.66 + q * 0.065, 0.70 - q * 0.006, deep)
    t.rect(0.14, 0.20, 0.32, 0.34, mix(col, light, 0.42))
    t.rect(0.14, 0.20, 0.32, 0.24, mix(col, light, 0.58))
    t.line([(0.14, 0.20), (0.32, 0.20), (0.32, 0.34), (0.14, 0.34), (0.14, 0.20)], deep, 1.5)


def paint_fire_ring(t, col, rng):
    # LS9-FIRERING: 3 clean bands, crisp stone block joints and soot bands.
    light = mix(col, (224, 210, 190), 0.42)
    dark = mix(col, SLATE, 0.55)
    deep = mix(SLATE, (14, 14, 16), 0.50)
    bands3(t, light, col, dark)
    for v in (0.18, 0.38, 0.58, 0.78):
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
    for i in range(4):
        for v0 in (0.0, 0.20, 0.40, 0.60, 0.80):
            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0
            t.line([(u, v0), (u, v0 + 0.18)], deep, 1.5)
    rivets(t, ((0.12, 0.10), (0.44, 0.10), (0.76, 0.10), (0.28, 0.70), (0.62, 0.70), (0.92, 0.70)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (255, 240, 220), 0.30))
    t.rect(0.0, 0.92, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.92), (1.0, 0.92)], deep, 1.6)


def paint_fire_logs(t, col, rng):
    # LS9-FIRELOGS: 3 clean bands, crisp log seams, char band and end rings.
    light = mix(col, WOOD_L, 0.72)
    dark = mix(col, WOOD_D, 0.78)
    deep = mix(WOOD_D, (14, 10, 8), 0.50)
    ash = mix(SLATE, (190, 186, 178), 0.45)
    bands3(t, light, col, dark)
    for v in (0.22, 0.50, 0.78):
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.36), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.07, ash)
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    t.rect(0.0, 0.90, 1.0, 1.0, deep)
    t.rect(0.44, 0.24, 0.56, 0.78, mix(dark, deep, 0.30))
    t.line([(0.44, 0.24), (0.56, 0.24), (0.56, 0.78), (0.44, 0.78), (0.44, 0.24)], deep, 1.5)
    rivets(t, ((0.12, 0.36), (0.86, 0.36), (0.12, 0.66), (0.86, 0.66)), deep, ash)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)


def paint_tripod(t, col, rng):
    # LS9-TRIPOD: 3 clean bands, crisp leg seams and rivets.
    light = mix(col, (190, 198, 206), 0.42)
    dark = mix(col, IRON_D, 0.62)
    deep = mix(IRON_D, (16, 18, 20), 0.46)
    bands3(t, light, col, dark)
    for u in (0.16, 0.38, 0.62, 0.84):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.38), 0.9)
    for v in (0.16, 0.84):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    rivets(t, ((0.27, 0.50), (0.50, 0.50), (0.73, 0.50), (0.27, 0.26), (0.73, 0.26), (0.50, 0.74)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (232, 236, 240), 0.30))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.6)
    t.line([(0.0, 0.96), (1.0, 0.96)], deep, 1.6)


def paint_pot(t, col, rng):
    # LS9-POT: 3 clean bands, crisp rim bands and rivets.
    light = mix(col, (190, 198, 206), 0.42)
    dark = mix(col, IRON_D, 0.62)
    deep = mix(IRON_D, (16, 18, 20), 0.46)
    bands3(t, light, col, dark)
    for v in (0.10, 0.24, 0.76, 0.90):
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    t.rect(0.0, 0.24, 1.0, 0.76, mix(col, dark, 0.22))
    rivets(t, ((0.12, 0.50), (0.32, 0.50), (0.68, 0.50), (0.88, 0.50), (0.50, 0.36), (0.50, 0.64)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (232, 236, 240), 0.30))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.6)
    t.line([(0.0, 0.96), (1.0, 0.96)], deep, 1.6)


def paint_bench(t, col, rng):
    # LS9-BENCH: 3 clean bands, crisp slat seams, end caps and fasteners.
    light = mix(col, WOOD_L, 0.78)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.40)
    bands3(t, light, col, dark)
    for v in (0.20, 0.40, 0.60, 0.80):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)
    t.rect(0.0, 0.40, 0.06, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 0.06, 0.60, mix(dark, deep, 0.30))
    rivets(t, ((0.18, 0.10), (0.50, 0.10), (0.82, 0.10), (0.18, 0.50), (0.82, 0.50), (0.18, 0.90), (0.82, 0.90)),
           deep, light)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (240, 220, 190), 0.35))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)


def paint_crate(t, col, rng):
    # DOORS-PASS-6: clean tile: 3 flat value bands, crisp plank seams, nails, flat tarp corner.
    light = mix(col, (238, 228, 206), 0.42)
    dark = mix(col, (26, 20, 14), 0.50)
    deep = mix(dark, (8, 6, 4), 0.42)
    light_l = mix(col, (252, 244, 226), 0.46)
    olive = TARP_OL
    olive_l = mix(TARP_OL, (176, 180, 116), 0.42)
    olive_d = mix(TARP_OL, (44, 48, 28), 0.50)
    # 3 flat value bands across the face
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.30))
    t.rect(0.0, 0.30, 1.0, 0.64, col)
    t.rect(0.0, 0.64, 1.0, 1.0, mix(col, dark, 0.42))
    # 4 horizontal planks with crisp dark gaps and light top edges
    for k in range(4):
        v0 = 0.10 + 0.20 * k
        v1 = v0 + 0.20
        rt = mix(col, light if k % 2 == 0 else dark, 0.14)
        t.rect(0.10, v0 + 0.006, 0.90, v1 - 0.006, rt)
        t.rect(0.10, v0 + 0.006, 0.90, v0 + 0.030, mix(rt, light, 0.38))
        t.rect(0.10, v1 - 0.038, 0.90, v1 - 0.006, mix(rt, dark, 0.36))
        t.line([(0.10, v1), (0.90, v1)], deep, 1.8)
        t.line([(0.10, v0 + 0.006), (0.90, v0 + 0.006)], mix(rt, light_l, 0.30), 0.9)
        for u in (0.16, 0.84):
            nail(t, u, (v0 + v1) * 0.5 - 0.02, deep, mix(SLATE, (232, 238, 244), 0.42), 0.011, 0.015)
    # frame: corner posts + top/bottom rails, crisp seams
    for (u0, u1) in ((0.0, 0.10), (0.90, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, col)
        t.rect(u0, 0.0, u0 + 0.035, 1.0, mix(col, light, 0.36))
        t.rect(u1 - 0.02, 0.0, u1, 1.0, mix(col, dark, 0.30))
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.8)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.24))
    t.rect(0.0, 0.0, 1.0, 0.035, light_l)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(col, dark, 0.26))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.8)
    # diagonal brace with crisp edges
    t.poly([(0.12, 0.80), (0.20, 0.86), (0.86, 0.22), (0.78, 0.16)], mix(col, light, 0.26))
    t.line([(0.12, 0.80), (0.86, 0.22)], deep, 1.6)
    t.line([(0.20, 0.86), (0.78, 0.16)], deep, 1.6)
    t.line([(0.155, 0.80), (0.82, 0.225)], mix(col, light_l, 0.34), 1.0)
    # blank faded stencil rectangle (crisp, paint only, no lettering)
    t.poly([(0.28, 0.36), (0.62, 0.34), (0.64, 0.60), (0.27, 0.62)], mix(col, light_l, 0.36))
    t.poly([(0.30, 0.385), (0.60, 0.365), (0.615, 0.575), (0.29, 0.595)], mix(col, light_l, 0.20))
    t.line([(0.28, 0.36), (0.62, 0.34), (0.64, 0.60), (0.27, 0.62), (0.28, 0.36)], deep, 1.3)
    # olive tarp corner over the top-right: 3 flat facets and crisp seams
    t.poly([(0.60, 0.0), (1.0, 0.0), (1.0, 0.36), (0.84, 0.30), (0.70, 0.16)], olive)
    t.poly([(0.60, 0.0), (1.0, 0.0), (1.0, 0.06), (0.66, 0.07)], olive_l)
    t.poly([(0.76, 0.16), (1.0, 0.24), (1.0, 0.36), (0.84, 0.30)], olive_d)
    t.line([(0.60, 0.0), (0.70, 0.16), (0.84, 0.30), (1.0, 0.36)], deep, 1.8)
    t.line([(0.70, 0.16), (0.74, 0.02)], mix(olive, deep, 0.55), 1.5)
    t.line([(0.84, 0.30), (0.90, 0.10)], mix(olive, deep, 0.55), 1.5)


def paint_fence_rail(t, col, rng):
    # WALLS-PASS-7: clean tile: 3 flat value bands, crisp joint seams, nails.
    light = mix(col, (244, 216, 176), 0.46)
    light_l = mix(col, (250, 232, 204), 0.42)
    dark = mix(col, WOOD, 0.66)
    deep = mix(WOOD_D, (16, 10, 8), 0.46)
    # 3 flat value bands across the rail face
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.42))
    t.rect(0.0, 0.30, 1.0, 0.64, col)
    t.rect(0.0, 0.64, 1.0, 1.0, mix(col, dark, 0.52))
    # crisp horizontal grain seams
    for v in (0.24, 0.44, 0.62, 0.80):
        t.line([(0.0, v), (1.0, v)], mix(col, dark, 0.55), 1.2)
        t.line([(0.0, v + 0.016), (1.0, v + 0.016)], mix(col, light, 0.34), 0.9)
    # top lit strip and shadowed underside
    t.rect(0.0, 0.0, 1.0, 0.20, mix(col, light, 0.38))
    t.rect(0.0, 0.0, 1.0, 0.07, light_l)
    t.line([(0.0, 0.20), (1.0, 0.20)], deep, 1.4)
    t.rect(0.0, 0.78, 1.0, 1.0, mix(dark, deep, 0.34))
    t.line([(0.0, 0.78), (1.0, 0.78)], deep, 1.5)
    # post joints at u 0.048, 0.5, 0.952 with nails
    for u in (0.048, 0.50, 0.952):
        t.rect(max(0.0, u - 0.045), 0.0, min(1.0, u + 0.045), 1.0, mix(col, dark, 0.34))
        t.rect(max(0.0, u - 0.045), 0.0, max(0.0, u - 0.020), 1.0, mix(col, dark, 0.48))
        t.line([(u + 0.045, 0.0), (u + 0.045, 1.0)], deep, 1.5)
        t.line([(u - 0.045, 0.0), (u - 0.045, 1.0)], deep, 1.5)
        nail(t, u, 0.34, deep, mix(SLATE, (232, 238, 244), 0.42), 0.008, 0.016)
        nail(t, u, 0.62, deep, mix(SLATE, (232, 238, 244), 0.42), 0.008, 0.016)
    # crisp split line and one knot ring
    t.line([(0.20, 0.42), (0.26, 0.48), (0.25, 0.58), (0.32, 0.64)], deep, 1.6)
    t.line([(0.70, 0.36), (0.74, 0.44), (0.71, 0.52)], deep, 1.5)
    t.ring(0.64, 0.44, 0.020, 0.035, deep, 1.4, 12)
    t.ring(0.64, 0.44, 0.011, 0.020, mix(dark, col, 0.40), 1.0, 10)
    # weathered grey ends
    t.rect(0.0, 0.0, 0.035, 1.0, mix(STONE, col, 0.40))
    t.rect(0.965, 0.0, 1.0, 1.0, mix(STONE, col, 0.40))
    t.line([(0.035, 0.0), (0.035, 1.0)], deep, 1.5)
    t.line([(0.965, 0.0), (0.965, 1.0)], deep, 1.5)


def _lily(t, col, rng, blooms):
    # LS9-LILY: 3 clean value bands, crisp lily pad polygons, flower petals.
    dark = mix(LILY, (22, 32, 14), 0.52)
    light = mix(LILY_L, (196, 216, 132), 0.42)
    gap = mix(WATER_D, LILY, 0.30)
    deep = mix(LILY, (14, 22, 10), 0.55)
    bands3(t, light, mix(LILY, LILY_L, 0.36), dark)
    t.rect(0.0, 0.0, 1.0, 0.05, gap)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)
    pads = ((0.20, 0.24, 0.12, 0.0), (0.52, 0.20, 0.11, 1.0), (0.80, 0.30, 0.12, 2.0),
            (0.26, 0.58, 0.13, 3.0), (0.60, 0.54, 0.12, 4.0), (0.82, 0.68, 0.11, 5.0),
            (0.36, 0.80, 0.11, 6.0), (0.64, 0.82, 0.10, 7.0))
    for i, (cu, cv, r, ang) in enumerate(pads):
        cc = mix(mix(col, LILY_L, 0.30), dark, 0.20 if i % 2 == 0 else 0.45)
        pts = [(cu + r * math.cos(ang + k * math.pi / 4.0), cv + r * 0.86 * math.sin(ang + k * math.pi / 4.0))
               for k in range(8)]
        t.poly(pts, cc)
        t.line(pts + [pts[0]], deep, 1.5)
        t.line([(cu, cv), (cu + r * math.cos(ang), cv + r * 0.86 * math.sin(ang))], deep, 1.3)
        t.rect(cu - 0.05, cv - 0.05, cu - 0.01, cv - 0.01, mix(cc, light, 0.45))
    if blooms:
        for cu, cv in ((0.34, 0.30), (0.62, 0.66), (0.72, 0.26)):
            for k in range(6):
                a = 2.0 * math.pi * k / 6.0 + 0.3
                px, py = cu + 0.045 * math.cos(a), cv + 0.038 * math.sin(a)
                t.poly([(cu, cv), (px - 0.020, py - 0.016), (px + 0.020, py + 0.016)], BLOOM)
                t.line([(cu, cv), (px, py)], deep, 1.0)
            t.rect(cu - 0.014, cv - 0.012, cu + 0.014, cv + 0.012, mix(EMBER, BLOOM, 0.35))
    t.line([(0.06, 0.12), (0.94, 0.12)], gap, 1.4)
    t.line([(0.06, 0.46), (0.94, 0.46)], gap, 1.2)
    t.line([(0.06, 0.72), (0.94, 0.72)], gap, 1.2)


def paint_lily1(t, col, rng):
    _lily(t, col, rng, True)


def paint_lily2(t, col, rng):
    _lily(t, col, rng, False)


D = {
    "Ground_Bank": paint_ground, "Water_Slab": paint_water,
    "Shore_Rock_1": paint_rock1, "Shore_Rock_2": paint_rock2, "Shore_Rock_3": paint_rock3,
    "Reeds_1": paint_reeds1, "Reeds_2": paint_reeds, "Reeds_3": paint_reeds, "Reeds_4": paint_reeds,
    "Dock_Deck": paint_dock_deck,
    "Dock_Post_1": paint_dock_post, "Dock_Post_2": paint_dock_post, "Dock_Post_3": paint_dock_post,
    "Dock_Post_4": paint_dock_post, "Dock_Lantern": paint_dock_lantern,
    "Rowboat_Hull": paint_rowboat_hull, "Rowboat_Seat_1": paint_seat, "Rowboat_Seat_2": paint_seat,
    "Rowboat_Oar": paint_oar,
    "Tent_Green": paint_tent_green, "Tent_Rust": paint_tent_rust, "Tarp_Canopy": paint_tarp,
    "Tarp_Post_1": paint_tarp_post, "Tarp_Post_2": paint_tarp_post, "Tarp_Post_3": paint_tarp_post,
    "Tarp_Post_4": paint_tarp_post,
    "Campfire_Ring": paint_fire_ring, "Campfire_Logs": paint_fire_logs,
    "Campfire_Tripod": paint_tripod, "Campfire_Pot": paint_pot,
    "Log_Bench_1": paint_bench, "Log_Bench_2": paint_bench, "Log_Bench_3": paint_bench,
    "Log_Bench_4": paint_bench,
    "Supply_Crate": paint_crate,
    "Fence_Post_1": paint_fence_post, "Fence_Post_2": paint_fence_post, "Fence_Post_3": paint_fence_post,
    "Fence_Rail_Top": paint_fence_rail, "Fence_Rail_Low": paint_fence_rail,
    "Lily_Pads_1": paint_lily1, "Lily_Pads_2": paint_lily2,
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
    rng = random.Random(0x5A110A11)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 42, len(rects)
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
