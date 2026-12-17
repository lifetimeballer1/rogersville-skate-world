"""# fixpass1-cemetery-the-stones-atlas
Hand-painted 1024 px atlas for cemetery-the-stones (system Python + PIL).

48 tiles: Ground_Slab, Oak_Canopy, Chapel_Body 256 px; Chapel_Roof, Fence_Back,
Gate_Pillar_L/R 192 px; Fence_Front_L/R, Gate_Arch, Gate_Leaf_L/R, Oak_Trunk,
Fence_Left_X, Fence_Right_X, Chapel_Door, Gate_Lantern, Chapel_Window,
Chapel_Lantern, Chapel_Cross, Bench_1/2, Notice_Board, Bush_Gate, Bush_Chapel,
Gravel_Path 128 px; Headstone_1..12, Cross_1/2, Fence_Post_1..8 80 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec rows; no readable lettering (gate arch is a blank rusted
panel, headstone inscriptions are blank weathered lines, notice board is
blank); roof shingles are mid brown (#6A5040 / #907060 with rust streaks),
not near-black; lanterns are warm paint, no emission; no transparent glass.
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
                   "cemetery-the-stones-paint.png")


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


def rust_streaks(t, rng, col, n, u0, u1, v0, v1, lmin=0.08, lmax=0.22, wmin=1.4, wmax=2.4):
    for _ in range(n):
        u = rng.uniform(u0, u1)
        v = rng.uniform(v0, v1)
        ln = rng.uniform(lmin, lmax)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + ln)],
               mix(RUST, col, rng.uniform(0.10, 0.45)), rng.uniform(wmin, wmax))


# ------------------------------------------------------------------ palette --
GRASS = H("#6E7048")
GRASS_D = H("#384820")
GRASS_L = H("#8C8F63")
STONE = H("#8C7A64")
GRAVEL = H("#B4B2A6")
RIB = H("#A8946F")
MOSS = H("#5A7830")
MOSS_D = H("#384820")
MOSS_L = H("#7C9648")
IRON_D = H("#43332A")
RUST = H("#A6512A")
STEEL = H("#56606A")
CREAM = H("#D6C3A3")
WOOD = H("#6A5040")
WOOD_L = H("#907060")
WOOD_D = H("#43332A")
BRASS = H("#C9AA56")
GLASS = H("#3B4A5A")
LAMP = H("#E8A43A")


# ------------------------------------------------------------------ painters -
def paint_ground(t, col, rng):
    light = mix(GRASS, GRASS_L, 0.45)
    dark = mix(GRASS, GRASS_D, 0.55)
    deep = mix(GRASS_D, (18, 24, 12), 0.45)
    t.fill(jit(col, rng, 5))
    # value bands: lighter top, darker bottom
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.66), (1, 0.60), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # overgrown patches
    t.blobs(mix(GRASS, GRASS_L, 0.50), 26, 0.03, 0.03, 0.97, 0.97, 0.030)
    t.blobs(mix(GRASS, GRASS_D, 0.60), 24, 0.03, 0.03, 0.97, 0.97, 0.028)
    t.blobs(mix(MOSS, GRASS, 0.35), 16, 0.03, 0.03, 0.97, 0.97, 0.026)
    # gravel path strip (x -1.5..1.5 -> u 0.446..0.554, z -9..3 -> v 0.091..0.636)
    t.rect(0.446, 0.091, 0.554, 0.636, mix(GRAVEL, STONE, 0.35))
    t.rect(0.452, 0.095, 0.548, 0.632, jit(GRAVEL, rng, 5))
    for _ in range(40):
        cu = rng.uniform(0.455, 0.545); cv = rng.uniform(0.10, 0.63)
        ru = rng.uniform(0.006, 0.014)
        t.ell(cu, cv, ru, ru * 0.8, mix(GRAVEL, RIB if rng.random() < 0.5 else STONE, 0.55))
    t.line([(0.446, 0.091), (0.446, 0.636)], mix(STONE, GRASS_D, 0.35), 1.8)
    t.line([(0.554, 0.091), (0.554, 0.636)], mix(STONE, GRASS_D, 0.35), 1.8)
    # chapel footprint shadow (x -8.6..-4.4 -> u 0.193..0.343, z 4.4..8.0 -> v 0.700..0.864)
    t.rect(0.193, 0.700, 0.343, 0.864, mix(dark, deep, 0.30))
    t.rect(0.193, 0.700, 0.343, 0.712, deep)
    # oak footprint shadow (x 0.4..8.0 -> u 0.514..0.786, z -0.1..6.9 -> v 0.495..0.814)
    t.ell(0.650, 0.655, 0.140, 0.160, mix(dark, deep, 0.35))
    t.ell(0.650, 0.655, 0.100, 0.115, mix(dark, deep, 0.15))
    # painted stone markers in rows either side of the path (paint only, no geometry)
    for _ in range(26):
        side = rng.choice([-1, 1])
        cu = 0.5 + side * rng.uniform(0.10, 0.42)
        cv = rng.uniform(0.12, 0.86)
        if 0.44 < cu < 0.56:
            continue
        ru = rng.uniform(0.008, 0.014); rv = rng.uniform(0.010, 0.018)
        t.rect(cu - ru, cv - rv, cu + ru, cv + rv, mix(STONE, GRASS_D, 0.30))
        t.rect(cu - ru * 0.8, cv - rv * 0.8, cu + ru * 0.8, cv + rv * 0.8, mix(GRAVEL, STONE, 0.35))
        t.rect(cu - ru * 0.8, cv - rv * 0.8, cu + ru * 0.8, cv - rv * 0.3, mix(GRAVEL, (240, 238, 228), 0.35))
    # weeds along the fence lines and corners
    for _ in range(30):
        cu = rng.uniform(0.02, 0.98)
        cv = rng.choice([rng.uniform(0.01, 0.05), rng.uniform(0.95, 0.99), rng.uniform(0.02, 0.98)])
        if 0.2 < cv < 0.9:
            cv = rng.uniform(0.95, 0.99)
        ru = rng.uniform(0.025, 0.06); rv = rng.uniform(0.015, 0.032)
        t.ell(cu + 0.005, cv + 0.005, ru, rv, deep)
        t.ell(cu, cv, ru, rv, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.22, cv - rv * 0.24, ru * 0.56, rv * 0.50, mix(MOSS_L, GRASS_L, 0.35))
    t.hatch(0.03, 0.03, 0.97, 0.22, deep, 14, 0.08, -0.65, 1.15)
    t.hatch(0.03, 0.76, 0.97, 0.98, deep, 16, 0.09, -0.70, 1.25)
    t.hatch(0.03, 0.30, 0.97, 0.66, mix(dark, deep, 0.40), 12, 0.08, 0.72, 1.05)
    t.wear(mix(col, light, 0.5), 5, 1.5)


def paint_path(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # pebbles in #A8946F and #8C7A64
    for _ in range(46):
        cu = rng.uniform(0.05, 0.95); cv = rng.uniform(0.05, 0.95)
        ru = rng.uniform(0.02, 0.05); rv = ru * rng.uniform(0.6, 0.9)
        c = mix(RIB, col, rng.uniform(0.15, 0.55)) if rng.random() < 0.5 else mix(STONE, col, rng.uniform(0.15, 0.50))
        t.ell(cu + 0.006, cv + 0.008, ru, rv, deep)
        t.ell(cu, cv, ru, rv, c)
        t.ell(cu - ru * 0.25, cv - rv * 0.25, ru * 0.45, rv * 0.40, mix(c, (255, 250, 235), 0.35))
    # worn edges
    t.rect(0.0, 0.0, 0.05, 1.0, mix(dark, deep, 0.30))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))
    t.hatch(0.04, 0.70, 0.96, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.04, 0.05, 0.96, 0.26, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_pillar(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # stone courses
    for k in range(1, 7):
        v = k / 7.0
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.35), 0.9)
    for k in range(7):
        v0 = k / 7.0; v1 = (k + 1) / 7.0
        u = 0.5 if k % 2 == 0 else 0.28
        t.line([(u, v0), (u, v1)], deep, 1.4)
        if k % 2 == 1:
            t.line([(0.78, v0), (0.78, v1)], deep, 1.4)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.1, 0.9, vertical=True)
    # moss (#5A7830) at the bottom and in joints
    for _ in range(14):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.80, 0.98)
        ru = rng.uniform(0.04, 0.09); rv = rng.uniform(0.02, 0.05)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, GRASS_L, 0.35))
    for _ in range(6):
        cu = rng.uniform(0.05, 0.95); cv = rng.uniform(0.05, 0.5)
        t.ell(cu, cv, rng.uniform(0.03, 0.06), rng.uniform(0.015, 0.03), mix(MOSS, col, 0.35))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_arch(t, col, rng):
    light = mix(STEEL, (200, 208, 214), 0.35)
    dark = mix(IRON_D, (16, 12, 10), 0.35)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # iron frame bars
    t.rect(0.0, 0.0, 1.0, 0.08, mix(STEEL, dark, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.03, mix(STEEL, light, 0.35))
    t.rect(0.0, 0.92, 1.0, 1.0, mix(STEEL, dark, 0.35))
    # blank rusted name panel (no lettering)
    t.rect(0.28, 0.20, 0.72, 0.80, mix(IRON_D, dark, 0.25))
    t.rect(0.30, 0.23, 0.70, 0.77, mix(CREAM, STONE, 0.45))
    t.rect(0.30, 0.23, 0.70, 0.30, mix(CREAM, (255, 250, 235), 0.30))
    t.rect(0.30, 0.70, 0.70, 0.77, mix(STONE, IRON_D, 0.35))
    t.line([(0.30, 0.23), (0.70, 0.23), (0.70, 0.77), (0.30, 0.77), (0.30, 0.23)], mix(IRON_D, dark, 0.2), 2.2)
    # rust blotches on the blank panel and streaks on the frame
    for _ in range(8):
        cu = rng.uniform(0.33, 0.67); cv = rng.uniform(0.28, 0.72)
        ru = rng.uniform(0.02, 0.05)
        t.ell(cu, cv, ru, ru * 0.7, mix(RUST, STONE, rng.uniform(0.25, 0.55)))
    rust_streaks(t, rng, col, 12, 0.04, 0.96, 0.08, 0.60, 0.08, 0.22, 1.4, 2.4)
    t.hatch(0.03, 0.74, 0.97, 0.97, dark, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_lantern(t, col, rng):
    frame = IRON_D
    frame_l = mix(STEEL, (200, 208, 214), 0.30)
    frame_d = mix(IRON_D, (14, 10, 8), 0.40)
    lamp_l = mix(LAMP, (255, 236, 170), 0.45)
    lamp_d = mix(LAMP, (120, 70, 16), 0.40)
    t.fill(jit(frame, rng, 4))
    # warm lens panes (paint only, no emission)
    for (u0, v0, u1, v1) in ((0.14, 0.14, 0.47, 0.47), (0.53, 0.14, 0.86, 0.47),
                             (0.14, 0.53, 0.47, 0.86), (0.53, 0.53, 0.86, 0.86)):
        t.rect(u0, v0, u1, v1, lamp_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, LAMP)
        t.rect(u0 + 0.04, v0 + 0.04, u1 - 0.04, v0 + (v1 - v0) * 0.55, lamp_l)
        t.rect(u0 + 0.06, v0 + 0.06, u1 - 0.06, v0 + (v1 - v0) * 0.30, mix(CREAM, (255, 250, 235), 0.35))
        t.hatch(u0 + 0.03, v1 - 0.10, u1 - 0.03, v1 - 0.02, lamp_d, 3, 0.05, -0.7, 1.0)
    # frame bars and cap
    t.rect(0.0, 0.0, 1.0, 0.10, mix(frame, frame_d, 0.25))
    t.rect(0.0, 0.0, 1.0, 0.03, frame_l)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(frame, frame_d, 0.25))
    t.rect(0.0, 0.0, 0.10, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.90, 0.0, 1.0, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.46, 0.0, 0.54, 1.0, mix(frame, frame_d, 0.15))
    t.rect(0.0, 0.46, 1.0, 0.54, mix(frame, frame_d, 0.15))
    t.hatch(0.03, 0.90, 0.97, 0.98, frame_d, 8, 0.08, -0.7, 1.2)
    t.wear(frame_l, 3, 1.3)


def paint_gate_leaf(t, col, rng):
    light = mix(STEEL, (200, 208, 214), 0.35)
    dark = mix(IRON_D, (16, 12, 10), 0.35)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.28))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # vertical pickets (solid panel with painted picket pattern)
    for k in range(7):
        u0 = 0.06 + k * 0.135
        t.rect(u0, 0.06, u0 + 0.075, 0.94, mix(STEEL, dark, 0.35))
        t.rect(u0 + 0.012, 0.06, u0 + 0.030, 0.94, mix(STEEL, light, 0.35))
        t.rect(u0 + 0.058, 0.06, u0 + 0.075, 0.94, mix(IRON_D, dark, 0.30))
    # top and bottom rails
    t.rect(0.0, 0.04, 1.0, 0.12, mix(STEEL, dark, 0.30))
    t.rect(0.0, 0.04, 1.0, 0.065, mix(STEEL, light, 0.35))
    t.rect(0.0, 0.88, 1.0, 0.96, mix(STEEL, dark, 0.35))
    t.rect(0.0, 0.88, 1.0, 0.90, mix(STEEL, light, 0.25))
    # scroll curls painted in #56606A
    for (cu, cv, r) in ((0.28, 0.34, 0.10), (0.72, 0.34, 0.10), (0.50, 0.64, 0.12)):
        t.ring(cu, cv, r, r, mix(STEEL, dark, 0.20), 2.6, 18)
        t.ring(cu, cv, r, r, mix(STEEL, light, 0.35), 1.2, 18)
        t.ring(cu, cv, r * 0.5, r * 0.5, mix(STEEL, dark, 0.20), 2.0, 14)
        t.ell(cu, cv, r * 0.14, r * 0.14, mix(STEEL, light, 0.30))
    rust_streaks(t, rng, col, 10, 0.05, 0.95, 0.10, 0.60, 0.08, 0.22, 1.4, 2.4)
    t.hatch(0.03, 0.74, 0.97, 0.97, dark, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_fence(t, col, rng):
    light = mix(STEEL, (200, 208, 214), 0.35)
    dark = mix(IRON_D, (16, 12, 10), 0.35)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.28))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # pickets: vertical bars with dark gaps
    n = 12
    for k in range(n):
        u0 = k / float(n)
        u1 = u0 + 1.0 / float(n)
        t.rect(u0, 0.0, u0 + 0.045, 1.0, mix(STEEL, dark, 0.35))
        t.rect(u0 + 0.008, 0.0, u0 + 0.020, 1.0, mix(STEEL, light, 0.35))
        t.rect(u0 + 0.045, 0.0, u1, 1.0, mix(IRON_D, dark, 0.45))
    # rails
    t.rect(0.0, 0.08, 1.0, 0.16, mix(STEEL, dark, 0.30))
    t.rect(0.0, 0.08, 1.0, 0.105, mix(STEEL, light, 0.35))
    t.rect(0.0, 0.84, 1.0, 0.92, mix(STEEL, dark, 0.35))
    t.rect(0.0, 0.84, 1.0, 0.865, mix(STEEL, light, 0.25))
    rust_streaks(t, rng, col, 14, 0.03, 0.97, 0.10, 0.60, 0.08, 0.22, 1.4, 2.4)
    t.hatch(0.03, 0.74, 0.97, 0.97, dark, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_post(t, col, rng):
    light = mix(STEEL, (200, 208, 214), 0.35)
    dark = mix(IRON_D, (16, 12, 10), 0.35)
    t.fill(jit(col, rng, 4))
    t.poly([(0.0, 0.0), (0.34, 0.0), (0.30, 1.0), (0.0, 1.0)], mix(col, light, 0.35))
    t.poly([(0.68, 0.0), (1.0, 0.0), (1.0, 1.0), (0.62, 1.0)], mix(col, dark, 0.40))
    t.line([(0.34, 0.0), (0.30, 1.0)], mix(col, dark, 0.35), 1.4)
    t.line([(0.68, 0.0), (0.62, 1.0)], mix(col, dark, 0.35), 1.4)
    # finial band at the top
    t.rect(0.0, 0.0, 1.0, 0.14, mix(STEEL, dark, 0.25))
    t.rect(0.0, 0.0, 1.0, 0.04, mix(STEEL, light, 0.35))
    t.rect(0.0, 0.14, 1.0, 0.17, dark)
    rust_streaks(t, rng, col, 8, 0.08, 0.92, 0.18, 0.70, 0.08, 0.24, 1.4, 2.6)
    t.blobs(mix(RUST, col, 0.35), 5, 0.1, 0.2, 0.9, 0.9, 0.05)
    t.hatch(0.04, 0.68, 0.96, 0.96, dark, 8, 0.10, -0.7, 1.2)
    t.hatch(0.04, 0.20, 0.96, 0.44, mix(light, (255, 255, 255), 0.20), 5, 0.09, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_chapel_body(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # stone block courses
    rows = 7
    for k in range(1, rows):
        v = k / float(rows)
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.008), (1.0, v + 0.008)], mix(col, light, 0.35), 0.9)
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 6):
            u = (j + off) / 6.0
            if u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.3)
    cracks(t, rng, deep, 4, 0.05, 0.95, 0.1, 0.9, vertical=True)
    # moss at the bottom and in joints
    for _ in range(18):
        cu = rng.uniform(0.03, 0.97); cv = rng.uniform(0.82, 0.98)
        ru = rng.uniform(0.04, 0.09); rv = rng.uniform(0.02, 0.05)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, GRASS_L, 0.35))
    for _ in range(8):
        cu = rng.uniform(0.05, 0.95); cv = rng.uniform(0.06, 0.5)
        t.ell(cu, cv, rng.uniform(0.03, 0.06), rng.uniform(0.015, 0.03), mix(MOSS, col, 0.35))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 7, 0.08, -0.55, 1.05)
    t.wear(light, 5, 1.5)


def paint_chapel_roof(t, col, rng):
    light = mix(WOOD_L, (214, 186, 156), 0.30)
    dark = mix(WOOD_D, (26, 18, 14), 0.35)
    deep = mix(WOOD_D, (12, 8, 6), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.22), (0, 0.28)], mix(col, light, 0.30))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.35))
    # shingle rows (mid brown, not near-black)
    rows = 8
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        c = mix(WOOD, WOOD_L, 0.30 if k % 2 == 0 else 0.12)
        t.rect(0.0, v0, 1.0, v1, jit(c, rng, 4))
        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)
        t.line([(0.0, v0 + 0.012), (1.0, v0 + 0.012)], mix(WOOD, light, 0.45), 0.9)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 8):
            u = (j + off) / 8.0
            if u < 0.99:
                t.line([(u, v0), (u, v1)], deep, 1.3)
        # shingle tabs: short vertical highlights
        for j in range(8):
            u = (j + off + 0.5) / 8.0
            if 0.02 < u < 0.98:
                t.line([(u, v0 + 0.03), (u, v1 - 0.02)], mix(WOOD, light, 0.40), 1.0)
    # rust streaks (#A6512A) and moss at the lower edge
    for _ in range(12):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.06, 0.55); ln = rng.uniform(0.10, 0.28)
        t.line([(u, v), (u + rng.uniform(-0.015, 0.015), v + ln)],
               mix(RUST, col, rng.uniform(0.15, 0.45)), rng.uniform(1.6, 2.6))
        t.ell(u, v, 0.014, 0.020, mix(RUST, WOOD_D, 0.25))
    for _ in range(10):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.88, 0.98)
        ru = rng.uniform(0.04, 0.08); rv = rng.uniform(0.015, 0.035)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
    t.hatch(0.03, 0.74, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_chapel_door(t, col, rng):
    light = mix(WOOD_L, (214, 186, 156), 0.30)
    dark = mix(WOOD_D, (20, 14, 10), 0.35)
    brass_l = mix(BRASS, (255, 240, 180), 0.40)
    brass_d = mix(BRASS, (70, 52, 18), 0.45)
    t.fill(jit(col, rng, 5))
    # vertical planks
    for k in range(5):
        u0 = k / 5.0; u1 = (k + 1) / 5.0
        c = mix(WOOD, WOOD_L, 0.32 if k % 2 == 0 else 0.12)
        t.rect(u0, 0.0, u1, 1.0, jit(c, rng, 4))
        t.line([(u0, 0.0), (u0, 1.0)], dark, 1.8)
        t.line([(u0 + 0.010, 0.0), (u0 + 0.010, 1.0)], mix(WOOD, light, 0.45), 0.9)
    grain_v(t, col, light, dark, rng, 12, 0.02, 0.98, 0.02, 0.98)
    # dark iron strap hinges
    for v in (0.22, 0.74):
        t.rect(0.0, v, 0.34, v + 0.07, mix(IRON_D, dark, 0.25))
        t.rect(0.0, v, 0.34, v + 0.02, mix(STEEL, light, 0.30))
        t.ell(0.30, v + 0.035, 0.022, 0.030, mix(IRON_D, dark, 0.15))
    # brass handle paint at the right side
    t.rect(0.80, 0.46, 0.88, 0.58, brass_d)
    t.rect(0.81, 0.47, 0.87, 0.57, BRASS)
    t.rect(0.81, 0.47, 0.87, 0.50, brass_l)
    t.ell(0.84, 0.52, 0.018, 0.024, brass_d)
    t.ell(0.84, 0.52, 0.010, 0.014, brass_l)
    t.hatch(0.03, 0.76, 0.97, 0.97, dark, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.04, 0.97, 0.24, light, 6, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_chapel_window(t, col, rng):
    trim = CREAM
    trim_l = mix(CREAM, (255, 250, 235), 0.35)
    trim_d = mix(CREAM, STONE, 0.45)
    glass_l = mix(GLASS, (140, 150, 160), 0.35)
    glass_d = mix(GLASS, (16, 20, 26), 0.40)
    t.fill(jit(trim, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], trim_l)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], trim_d)
    # sepia glass panes (painted, no transparency)
    for (u0, v0, u1, v1) in ((0.12, 0.12, 0.46, 0.46), (0.54, 0.12, 0.88, 0.46),
                             (0.12, 0.54, 0.46, 0.88), (0.54, 0.54, 0.88, 0.88)):
        t.rect(u0, v0, u1, v1, glass_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, GLASS)
        t.poly([(u0 + 0.02, v0 + 0.02), (u1 - 0.02, v0 + 0.02), (u1 - 0.02, v0 + 0.14), (u0 + 0.02, v0 + 0.20)], glass_l)
        t.line([(u0 + 0.04, v1 - 0.06), (u0 + 0.14, v0 + 0.06)], mix(glass_l, (255, 250, 235), 0.35), 1.4)
        t.line([(u0 + 0.10, v1 - 0.05), (u0 + 0.20, v0 + 0.07)], mix(glass_l, (255, 250, 235), 0.20), 1.0)
        t.hatch(u0 + 0.03, v1 - 0.12, u1 - 0.03, v1 - 0.03, glass_d, 3, 0.05, -0.7, 1.0)
    # mullions
    t.rect(0.46, 0.0, 0.54, 1.0, trim_d)
    t.rect(0.0, 0.46, 1.0, 0.54, trim_d)
    t.rect(0.47, 0.0, 0.50, 1.0, trim_l)
    t.rect(0.0, 0.47, 1.0, 0.50, trim_l)
    t.hatch(0.03, 0.88, 0.97, 0.98, trim_d, 8, 0.08, -0.7, 1.2)
    t.wear(trim_l, 3, 1.3)


def paint_chapel_cross(t, col, rng):
    light = mix(WOOD_L, (214, 186, 156), 0.30)
    dark = mix(WOOD_D, (20, 14, 10), 0.35)
    t.fill(jit(col, rng, 5))
    t.poly([(0.0, 0.0), (0.34, 0.0), (0.30, 1.0), (0.0, 1.0)], mix(col, light, 0.35))
    t.poly([(0.68, 0.0), (1.0, 0.0), (1.0, 1.0), (0.62, 1.0)], mix(col, dark, 0.40))
    grain_v(t, col, light, dark, rng, 8, 0.04, 0.96, 0.02, 0.98)
    # painted cross mark (no lettering)
    t.rect(0.40, 0.06, 0.60, 0.94, mix(WOOD_D, dark, 0.25))
    t.rect(0.42, 0.08, 0.46, 0.92, mix(WOOD_D, dark, 0.10))
    t.rect(0.12, 0.24, 0.88, 0.38, mix(WOOD_D, dark, 0.25))
    t.rect(0.12, 0.24, 0.88, 0.28, mix(WOOD_D, dark, 0.10))
    t.hatch(0.03, 0.76, 0.97, 0.97, dark, 8, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.04, 0.97, 0.20, light, 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_trunk(t, col, rng):
    light = mix(WOOD_L, (214, 186, 156), 0.30)
    dark = mix(WOOD_D, (20, 14, 10), 0.35)
    t.fill(jit(col, rng, 5))
    t.poly([(0.0, 0.0), (0.30, 0.0), (0.26, 1.0), (0.0, 1.0)], mix(col, light, 0.35))
    t.poly([(0.70, 0.0), (1.0, 0.0), (1.0, 1.0), (0.64, 1.0)], mix(col, dark, 0.42))
    # bark grooves
    for k in range(7):
        u = 0.08 + k * 0.14
        pts = [(u, 0.02)]
        for _j in range(6):
            pts.append((u + rng.uniform(-0.035, 0.035), pts[-1][1] + rng.uniform(0.12, 0.18)))
        t.line(pts, mix(WOOD_D, dark, 0.30), rng.uniform(1.6, 2.6))
        t.line([(p[0] + 0.02, p[1]) for p in pts], mix(col, light, 0.40), 1.0)
    grain_v(t, col, light, dark, rng, 10, 0.04, 0.96, 0.02, 0.98)
    # moss (#5A7830) at the base
    for _ in range(14):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.80, 0.98)
        ru = rng.uniform(0.04, 0.09); rv = rng.uniform(0.02, 0.05)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, GRASS_L, 0.35))
    t.hatch(0.03, 0.72, 0.97, 0.97, dark, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, light, 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_canopy(t, col, rng):
    light = mix(MOSS_L, (196, 216, 132), 0.42)
    dark = mix(MOSS_D, (20, 30, 14), 0.42)
    deep = mix(MOSS_D, (8, 12, 6), 0.52)
    mid = col
    mid_l = mix(mid, MOSS_L, 0.45)
    moss_c = GRASS_L
    bands_v(t, mid, rng, mix(mid, MOSS_L, 0.30), dark)
    t.blobs(deep, 20, 0.04, 0.06, 0.96, 0.96, 0.060)
    t.blobs(mix(dark, deep, 0.30), 22, 0.04, 0.06, 0.96, 0.96, 0.050)
    for _ in range(10):
        u = rng.uniform(0.06, 0.80)
        v = rng.uniform(0.05, 0.70)
        pts = [(u, v)]
        for _k in range(4):
            pts.append((min(0.97, pts[-1][0] + rng.uniform(0.03, 0.12)),
                        min(0.97, pts[-1][1] + rng.uniform(0.04, 0.12))))
        t.line(pts, mix(WOOD_D, dark, 0.45), rng.uniform(1.8, 2.8))

    def leaf(cu, cv, ru, rv, c, ang=0.0):
        pts = []
        for k in range(7):
            a = 2.0 * math.pi * k / 6.0 + ang
            rr = 1.0 if k % 2 == 0 else 0.58
            pts.append((cu + ru * rr * math.cos(a), cv + rv * rr * math.sin(a)))
        t.poly(pts, c)
        t.ell(cu - ru * 0.18, cv - rv * 0.18, ru * 0.42, rv * 0.34, mix(c, light, 0.42))

    for layer, n, rr in ((0, 60, 0.062), (1, 70, 0.055), (2, 46, 0.048)):
        for _ in range(n):
            cu = rng.uniform(0.05, 0.95)
            cv = rng.uniform(0.04, 0.95)
            ru = rr * rng.uniform(0.7, 1.35)
            rv = ru * rng.uniform(0.75, 1.0)
            ang = rng.uniform(0.0, 1.2)
            if layer == 0:
                leaf(cu, cv, ru, rv, dark if rng.random() < 0.6 else mix(mid, dark, 0.55), ang)
            elif layer == 1:
                cc = mid if rng.random() < 0.6 else mix(mid, MOSS_L, 0.45)
                leaf(cu, cv, ru, rv, cc, ang)
                if rng.random() < 0.45:
                    t.line([(cu, cv), (cu + ru * 0.9 * math.cos(ang - 0.5), cv + rv * 0.9 * math.sin(ang - 0.5))],
                           deep, 1.0)
            else:
                cc = light if rng.random() < 0.5 else mid_l
                leaf(cu, cv, ru * 0.85, rv * 0.85, cc, ang)
                if rng.random() < 0.30:
                    t.line([(cu, cv), (cu - ru * 0.8, cv - rv * 0.8)], deep, 1.0)
    # hanging moss paint (#8C8F63) trailing down
    for _ in range(16):
        u = rng.uniform(0.06, 0.94)
        v0 = rng.uniform(0.55, 0.86)
        ln = rng.uniform(0.08, 0.22)
        pts = [(u, v0)]
        for _k in range(3):
            pts.append((pts[-1][0] + rng.uniform(-0.03, 0.03), min(0.98, pts[-1][1] + ln / 3.0)))
        t.line(pts, mix(moss_c, dark, 0.30), rng.uniform(1.8, 3.0))
        t.line([(p[0] + 0.008, p[1]) for p in pts], mix(moss_c, light, 0.30), 1.0)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.poly([(0, 0.90), (1, 0.90), (1, 0.97), (0, 0.97)], mix(deep, dark, 0.35))
    t.blobs(mix(deep, dark, 0.30), 12, 0.04, 0.86, 0.96, 0.99, 0.036)
    t.blobs(light, 12, 0.05, 0.06, 0.95, 0.54, 0.036)
    t.hatch(0.03, 0.68, 0.97, 0.97, deep, 16, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.06, 0.97, 0.34, mix(light, (224, 240, 180), 0.24), 10, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.30, 0.97, 0.70, deep, 9, 0.08, 0.75, 1.05)
    t.wear(light, 4, 1.4)


def paint_headstone(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # weathered edge
    t.rect(0.0, 0.0, 0.06, 1.0, mix(dark, deep, 0.30))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.05, mix(dark, deep, 0.25))
    cracks(t, rng, deep, 2, 0.12, 0.88, 0.15, 0.85, vertical=True)
    # blank weathered inscription lines (paint only, no readable text)
    for k in range(3):
        v = 0.30 + k * 0.11
        u0 = rng.uniform(0.20, 0.28); u1 = rng.uniform(0.70, 0.82)
        t.line([(u0, v), (u1, v)], mix(IRON_D, STONE, 0.35), 1.8)
        t.line([(u0 + 0.02, v + 0.012), (u1 - 0.02, v + 0.012)], mix(col, light, 0.40), 0.9)
    # moss at the base
    for _ in range(8):
        cu = rng.uniform(0.06, 0.94); cv = rng.uniform(0.84, 0.98)
        ru = rng.uniform(0.05, 0.10); rv = rng.uniform(0.02, 0.045)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, GRASS_L, 0.35))
    t.hatch(0.03, 0.74, 0.97, 0.97, deep, 9, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_cross(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    cracks(t, rng, deep, 2, 0.15, 0.85, 0.15, 0.85, vertical=True)
    # moss at the base
    for _ in range(8):
        cu = rng.uniform(0.10, 0.90); cv = rng.uniform(0.84, 0.98)
        ru = rng.uniform(0.05, 0.10); rv = rng.uniform(0.02, 0.045)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, GRASS_L, 0.35))
    t.hatch(0.03, 0.74, 0.97, 0.97, deep, 9, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 5, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_bench(t, col, rng):
    light = mix(WOOD_L, (214, 186, 156), 0.30)
    dark = mix(WOOD_D, (20, 14, 10), 0.35)
    t.fill(jit(col, rng, 5))
    for k in range(4):
        v0 = k * 0.25; v1 = v0 + 0.25
        c = mix(WOOD, WOOD_L, 0.35 if k % 2 == 0 else 0.12)
        t.rect(0.0, v0, 1.0, v1, jit(c, rng, 4))
        t.line([(0.0, v0), (1.0, v0)], dark, 1.6)
        t.line([(0.0, v0 + 0.014), (1.0, v0 + 0.014)], mix(WOOD, light, 0.45), 0.9)
    grain_h(t, col, light, dark, rng, 14, 0.02, 0.98, 0.02, 0.98)
    for u in (0.06, 0.94):
        nail(t, u, 0.12, dark, light)
        nail(t, u, 0.62, dark, light)
    t.hatch(0.03, 0.74, 0.97, 0.97, dark, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.04, 0.97, 0.24, light, 6, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_notice(t, col, rng):
    light = mix(WOOD_L, (214, 186, 156), 0.30)
    dark = mix(WOOD_D, (20, 14, 10), 0.35)
    t.fill(jit(col, rng, 5))
    grain_h(t, col, light, dark, rng, 10, 0.02, 0.98, 0.02, 0.98)
    # wood frame border
    t.rect(0.0, 0.0, 1.0, 0.10, mix(WOOD, light, 0.25))
    t.rect(0.0, 0.90, 1.0, 1.0, mix(WOOD, dark, 0.35))
    t.rect(0.0, 0.0, 0.08, 1.0, mix(WOOD, light, 0.18))
    t.rect(0.92, 0.0, 1.0, 1.0, mix(WOOD, dark, 0.30))
    t.line([(0.0, 0.10), (1.0, 0.10)], dark, 2.0)
    t.line([(0.0, 0.90), (1.0, 0.90)], dark, 2.0)
    t.line([(0.08, 0.0), (0.08, 1.0)], dark, 2.0)
    t.line([(0.92, 0.0), (0.92, 1.0)], dark, 2.0)
    # blank cream panel with blank lines (no lettering)
    t.rect(0.12, 0.16, 0.88, 0.84, mix(CREAM, STONE, 0.25))
    t.rect(0.12, 0.16, 0.88, 0.26, mix(CREAM, (255, 250, 235), 0.35))
    t.rect(0.12, 0.74, 0.88, 0.84, mix(CREAM, STONE, 0.45))
    t.line([(0.12, 0.16), (0.88, 0.16), (0.88, 0.84), (0.12, 0.84), (0.12, 0.16)], mix(WOOD_D, dark, 0.2), 2.0)
    for k in range(4):
        v = 0.32 + k * 0.11
        t.line([(0.18, v), (rng.uniform(0.62, 0.82), v)], mix(IRON_D, STONE, 0.45), 1.6)
    t.hatch(0.14, 0.60, 0.86, 0.82, mix(STONE, CREAM, 0.35), 5, 0.06, -0.7, 1.0)
    t.hatch(0.03, 0.90, 0.97, 0.98, dark, 8, 0.08, -0.7, 1.2)
    t.wear(light, 3, 1.3)


def paint_bush(t, col, rng):
    light = mix(MOSS_L, (196, 216, 132), 0.42)
    dark = mix(MOSS_D, (20, 30, 14), 0.42)
    deep = mix(MOSS_D, (8, 12, 6), 0.52)
    mid = col
    mid_l = mix(mid, MOSS_L, 0.45)
    bands_v(t, mid, rng, mix(mid, MOSS_L, 0.30), dark)
    t.blobs(deep, 16, 0.04, 0.06, 0.96, 0.96, 0.060)
    t.blobs(mix(dark, deep, 0.30), 18, 0.04, 0.06, 0.96, 0.96, 0.050)
    for _ in range(8):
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

    for layer, n, rr in ((0, 56, 0.058), (1, 64, 0.052), (2, 42, 0.046)):
        for _ in range(n):
            cu = rng.uniform(0.05, 0.95)
            cv = rng.uniform(0.04, 0.95)
            ru = rr * rng.uniform(0.7, 1.35)
            rv = ru * rng.uniform(0.75, 1.0)
            ang = rng.uniform(0.0, 1.2)
            if layer == 0:
                leaf(cu, cv, ru, rv, dark if rng.random() < 0.6 else mix(mid, dark, 0.55), ang)
            elif layer == 1:
                cc = mid if rng.random() < 0.6 else mix(mid, MOSS_L, 0.45)
                leaf(cu, cv, ru, rv, cc, ang)
                if rng.random() < 0.45:
                    t.line([(cu, cv), (cu + ru * 0.9 * math.cos(ang - 0.5), cv + rv * 0.9 * math.sin(ang - 0.5))],
                           deep, 1.0)
            else:
                cc = light if rng.random() < 0.5 else mid_l
                leaf(cu, cv, ru * 0.85, rv * 0.85, cc, ang)
                if rng.random() < 0.30:
                    t.line([(cu, cv), (cu - ru * 0.8, cv - rv * 0.8)], deep, 1.0)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.poly([(0, 0.90), (1, 0.90), (1, 0.97), (0, 0.97)], mix(deep, dark, 0.35))
    t.blobs(mix(deep, dark, 0.30), 10, 0.04, 0.86, 0.96, 0.99, 0.036)
    t.blobs(light, 10, 0.05, 0.06, 0.95, 0.54, 0.036)
    t.hatch(0.03, 0.68, 0.97, 0.97, deep, 16, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.06, 0.97, 0.34, mix(light, (224, 240, 180), 0.24), 10, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.30, 0.97, 0.70, deep, 9, 0.08, 0.75, 1.05)
    t.wear(light, 4, 1.4)


D = {
    "Ground_Slab": paint_ground, "Gravel_Path": paint_path,
    "Gate_Pillar_L": paint_pillar, "Gate_Pillar_R": paint_pillar,
    "Gate_Arch": paint_arch, "Gate_Lantern": paint_lantern,
    "Gate_Leaf_L": paint_gate_leaf, "Gate_Leaf_R": paint_gate_leaf,
    "Fence_Front_L": paint_fence, "Fence_Front_R": paint_fence, "Fence_Back": paint_fence,
    "Fence_Left_X": paint_fence, "Fence_Right_X": paint_fence,
    "Fence_Post_1": paint_post, "Fence_Post_2": paint_post, "Fence_Post_3": paint_post,
    "Fence_Post_4": paint_post, "Fence_Post_5": paint_post, "Fence_Post_6": paint_post,
    "Fence_Post_7": paint_post, "Fence_Post_8": paint_post,
    "Chapel_Body": paint_chapel_body, "Chapel_Roof": paint_chapel_roof,
    "Chapel_Door": paint_chapel_door, "Chapel_Window": paint_chapel_window,
    "Chapel_Lantern": paint_lantern, "Chapel_Cross": paint_chapel_cross,
    "Oak_Trunk": paint_trunk, "Oak_Canopy": paint_canopy,
    "Cross_1": paint_cross, "Cross_2": paint_cross,
    "Bench_1": paint_bench, "Bench_2": paint_bench,
    "Notice_Board": paint_notice, "Bush_Gate": paint_bush, "Bush_Chapel": paint_bush,
}
for _i in range(1, 13):
    D["Headstone_%d" % _i] = paint_headstone


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect, rng)
    fn = D.get(name)
    if fn is None:
        raise RuntimeError("no painter for " + name)
    fn(t, col, rng)


def main():
    global IMG
    rng = random.Random(0xC3E7E7E1)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 48, len(rects)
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
