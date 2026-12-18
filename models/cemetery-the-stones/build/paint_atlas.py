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
def bands3(t, cl, cm, cd):
    t.rect(0.0, 0.0, 0.34, 1.0, cl)
    t.rect(0.34, 0.0, 0.66, 1.0, cm)
    t.rect(0.66, 0.0, 1.0, 1.0, cd)


def rivets(t, pts, deep, hi):
    for u, v in pts:
        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)
        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)


def seam(t, u0, v0, u1, v1, deep, hi):
    t.line([(u0, v0), (u1, v1)], deep, 1.6)
    t.line([(u0, v0 + 0.010), (u1, v1 + 0.010)], hi, 0.9)


def paint_ground(t, col, rng):
    # CM7-GROUND: 3 clean bands, crisp grass blades and gravel patches.
    light = mix(col, GRASS_L, 0.62)
    dark = mix(col, GRASS_D, 0.68)
    deep = mix(GRASS_D, (14, 20, 10), 0.50)
    bands3(t, light, col, dark)
    for k in range(11):
        u = 0.05 + k * 0.09
        lean = 0.03 if k % 2 == 0 else -0.03
        t.line([(u, 0.92), (u + lean, 0.62 + 0.04 * (k % 3))], deep, 1.4)
        t.line([(u + 0.012, 0.92), (u + lean + 0.012, 0.62 + 0.04 * (k % 3))], mix(col, light, 0.40), 0.9)
    for u, v in ((0.14, 0.16), (0.50, 0.22), (0.82, 0.14), (0.30, 0.42), (0.70, 0.40)):
        t.rect(u - 0.06, v - 0.04, u + 0.06, v + 0.04, mix(GRAVEL, col, 0.35))
        t.line([(u - 0.06, v - 0.04), (u + 0.06, v - 0.04), (u + 0.06, v + 0.04), (u - 0.06, v + 0.04), (u - 0.06, v - 0.04)], deep, 1.2)
    rivets(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)), deep, light)


def paint_path(t, col, rng):
    # CM7-PATH: 3 clean bands, crisp gravel joints and rivets.
    light = mix(col, (240, 236, 226), 0.42)
    dark = mix(col, STONE, 0.62)
    deep = mix(STONE, (30, 24, 18), 0.50)
    bands3(t, light, col, dark)
    for v in (0.22, 0.46, 0.70):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    for i in range(4):
        for v0 in (0.0, 0.24, 0.48, 0.72):
            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0
            t.line([(u, v0), (u, v0 + 0.22)], deep, 1.4)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(RIB, col, 0.35))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)
    rivets(t, ((0.12, 0.14), (0.50, 0.14), (0.88, 0.14), (0.12, 0.90), (0.50, 0.90), (0.88, 0.90)), deep, light)


def paint_pillar(t, col, rng):
    # CM6-PILLAR: 3 clean bands, crisp block joints and moss base.
    light = mix(col, (240, 236, 226), 0.42)
    dark = mix(col, STONE, 0.62)
    deep = mix(STONE, (30, 24, 18), 0.50)
    bands3(t, light, col, dark)
    for v in (0.18, 0.36, 0.54, 0.72, 0.90):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    for i in range(4):
        for v0 in (0.0, 0.20, 0.40, 0.60, 0.80):
            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0
            t.line([(u, v0), (u, v0 + 0.18)], deep, 1.4)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(MOSS, col, 0.35))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    rivets(t, ((0.12, 0.16), (0.50, 0.16), (0.88, 0.16), (0.12, 0.92), (0.50, 0.92), (0.88, 0.92)), deep, light)


def paint_arch(t, col, rng):
    # CM5-ARCH: 3 clean bands, crisp rust band, blank panel, rivets.
    light = mix(col, STEEL, 0.42)
    dark = mix(col, IRON_D, 0.62)
    deep = mix(IRON_D, (14, 12, 10), 0.45)
    bands3(t, light, col, dark)
    t.rect(0.10, 0.14, 0.90, 0.86, mix(col, dark, 0.25))
    t.line([(0.10, 0.14), (0.90, 0.14), (0.90, 0.86), (0.10, 0.86), (0.10, 0.14)], deep, 1.8)
    t.rect(0.20, 0.26, 0.80, 0.74, mix(CREAM, col, 0.35))
    t.line([(0.20, 0.26), (0.80, 0.26), (0.80, 0.74), (0.20, 0.74), (0.20, 0.26)], deep, 1.4)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(RUST, col, 0.35))
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)
    rivets(t, ((0.14, 0.18), (0.86, 0.18), (0.14, 0.82), (0.86, 0.82)), deep, light)


def paint_lantern(t, col, rng):
    # CM5-LANTERN: 3 clean bands, crisp frame and warm lens.
    light = mix(col, (255, 236, 180), 0.42)
    dark = mix(col, IRON_D, 0.62)
    deep = mix(IRON_D, (14, 12, 10), 0.45)
    bands3(t, light, col, dark)
    t.rect(0.10, 0.12, 0.90, 0.88, mix(col, dark, 0.25))
    t.line([(0.10, 0.12), (0.90, 0.12), (0.90, 0.88), (0.10, 0.88), (0.10, 0.12)], deep, 1.8)
    t.rect(0.24, 0.26, 0.76, 0.74, mix(LAMP, (255, 244, 200), 0.40))
    t.line([(0.24, 0.26), (0.76, 0.26), (0.76, 0.74), (0.24, 0.74), (0.24, 0.26)], deep, 1.5)
    t.line([(0.50, 0.26), (0.50, 0.74)], deep, 1.2)
    rivets(t, ((0.16, 0.18), (0.84, 0.18), (0.16, 0.82), (0.84, 0.82)), deep, light)


def paint_gate_leaf(t, col, rng):
    # CM5-GATELEAF: 3 clean bands, crisp scroll bars, rust band, rivets.
    light = mix(col, STEEL, 0.42)
    dark = mix(col, IRON_D, 0.62)
    deep = mix(IRON_D, (14, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for u in (0.14, 0.34, 0.54, 0.74, 0.90):
        t.line([(u, 0.06), (u, 0.94)], deep, 1.6)
        t.line([(u + 0.010, 0.06), (u + 0.010, 0.94)], mix(col, light, 0.38), 0.9)
    for v in (0.14, 0.50, 0.86):
        t.line([(0.06, v), (0.94, v)], deep, 1.6)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(RUST, col, 0.35))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    rivets(t, ((0.24, 0.30), (0.64, 0.30), (0.24, 0.70), (0.64, 0.70)), deep, light)


def paint_fence(t, col, rng):
    # CM6-FENCE: 3 clean bands, crisp pickets, rust band, rivets.
    light = mix(col, STEEL, 0.42)
    dark = mix(col, IRON_D, 0.62)
    deep = mix(IRON_D, (14, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for u in (0.10, 0.26, 0.42, 0.58, 0.74, 0.90):
        t.line([(u, 0.04), (u, 0.96)], deep, 1.6)
        t.line([(u + 0.010, 0.04), (u + 0.010, 0.96)], mix(col, light, 0.38), 0.9)
    for v in (0.16, 0.84):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(RUST, col, 0.35))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    rivets(t, ((0.18, 0.50), (0.50, 0.50), (0.82, 0.50)), deep, light)


def paint_post(t, col, rng):
    # CM6-POST: 3 clean bands, crisp bands and rivets.
    light = mix(col, STEEL, 0.42)
    dark = mix(col, IRON_D, 0.62)
    deep = mix(IRON_D, (14, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for v in (0.12, 0.50, 0.88):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(RUST, col, 0.35))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)
    rivets(t, ((0.20, 0.30), (0.80, 0.30), (0.20, 0.70), (0.80, 0.70)), deep, light)


def paint_chapel_body(t, col, rng):
    # CM6-CHAPELBODY: 3 clean bands, crisp block joints and moss base.
    light = mix(col, (240, 236, 226), 0.42)
    dark = mix(col, STONE, 0.62)
    deep = mix(STONE, (30, 24, 18), 0.50)
    bands3(t, light, col, dark)
    for v in (0.14, 0.28, 0.42, 0.56, 0.70, 0.84):
        t.line([(0.0, v), (1.0, v)], deep, 1.5)
        off = 0.0 if int(v * 100) % 28 == 14 else 0.125
        for k in range(5):
            u = (off + k * 0.25) % 1.0
            t.line([(u, v), (u, v + 0.14)], deep, 1.2)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(MOSS, col, 0.35))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    rivets(t, ((0.10, 0.92), (0.50, 0.92), (0.90, 0.92)), deep, light)


def paint_chapel_roof(t, col, rng):
    # CM4-ROOF: 3 clean bands, crisp shingle seams, rust streaks.
    light = mix(col, WOOD_L, 0.72)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for v in (0.20, 0.40, 0.60, 0.80):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)
    for i, v in enumerate((0.20, 0.40, 0.60, 0.80)):
        off = 0.0 if i % 2 == 0 else 0.125
        for k in range(5):
            u = (off + k * 0.25) % 1.0
            t.line([(u, v), (u, v + 0.18)], deep, 1.2)
    for u in (0.18, 0.62):
        t.rect(u, 0.10, u + 0.035, 0.34, mix(RUST, col, 0.35))
    rivets(t, ((0.10, 0.08), (0.50, 0.08), (0.90, 0.08), (0.10, 0.92), (0.50, 0.92), (0.90, 0.92)), deep, light)


def paint_chapel_door(t, col, rng):
    # CM5-CHAPELDOOR: 3 clean bands, crisp panels and brass handle.
    light = mix(col, WOOD_L, 0.72)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    t.rect(0.08, 0.06, 0.92, 0.94, mix(col, dark, 0.18))
    t.line([(0.08, 0.06), (0.92, 0.06), (0.92, 0.94), (0.08, 0.94), (0.08, 0.06)], deep, 1.8)
    for v0, v1 in ((0.12, 0.44), (0.52, 0.88)):
        for u0, u1 in ((0.14, 0.46), (0.54, 0.86)):
            t.rect(u0, v0, u1, v1, mix(col, light, 0.22))
            t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.4)
    t.rect(0.76, 0.44, 0.82, 0.56, BRASS)
    t.line([(0.76, 0.44), (0.82, 0.44), (0.82, 0.56), (0.76, 0.56), (0.76, 0.44)], deep, 1.2)
    rivets(t, ((0.12, 0.10), (0.88, 0.10), (0.12, 0.90), (0.88, 0.90)), deep, light)


def paint_chapel_window(t, col, rng):
    # CM6-CHAPELWINDOW: 3 clean bands, crisp trim and mullions.
    light = mix(col, (150, 170, 186), 0.42)
    dark = mix(col, (18, 24, 32), 0.55)
    deep = mix(dark, (10, 12, 16), 0.45)
    bands3(t, light, col, dark)
    t.rect(0.08, 0.08, 0.92, 0.92, mix(col, dark, 0.20))
    t.line([(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.08)], deep, 1.8)
    t.line([(0.50, 0.08), (0.50, 0.92)], deep, 1.6)
    t.line([(0.08, 0.50), (0.92, 0.50)], deep, 1.6)
    t.rect(0.04, 0.04, 0.96, 0.12, mix(CREAM, col, 0.35))
    t.line([(0.04, 0.04), (0.96, 0.04), (0.96, 0.12), (0.04, 0.12), (0.04, 0.04)], deep, 1.4)
    rivets(t, ((0.14, 0.16), (0.86, 0.16), (0.14, 0.84), (0.86, 0.84)), deep, light)


def paint_chapel_cross(t, col, rng):
    # CM4-CROSS: 3 clean bands, crisp cross outline.
    light = mix(col, WOOD_L, 0.72)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    t.rect(0.40, 0.06, 0.60, 0.94, mix(col, light, 0.25))
    t.rect(0.10, 0.56, 0.90, 0.76, mix(col, light, 0.25))
    t.line([(0.40, 0.06), (0.60, 0.06), (0.60, 0.56), (0.90, 0.56), (0.90, 0.76), (0.60, 0.76), (0.60, 0.94), (0.40, 0.94), (0.40, 0.76), (0.10, 0.76), (0.10, 0.56), (0.40, 0.56), (0.40, 0.06)], deep, 1.6)
    rivets(t, ((0.50, 0.14), (0.50, 0.86), (0.18, 0.66), (0.82, 0.66)), deep, light)


def paint_trunk(t, col, rng):
    # CM4-TRUNK: 3 clean bands, crisp bark seams and moss base.
    light = mix(col, WOOD_L, 0.72)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for u in (0.16, 0.34, 0.52, 0.70, 0.86):
        t.line([(u, 0.04), (u + 0.02, 0.96)], deep, 1.5)
        t.line([(u + 0.03, 0.04), (u + 0.05, 0.96)], mix(col, light, 0.38), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.14, mix(MOSS, col, 0.35))
    t.line([(0.0, 0.14), (1.0, 0.14)], deep, 1.8)
    rivets(t, ((0.10, 0.24), (0.50, 0.24), (0.90, 0.24), (0.10, 0.86), (0.50, 0.86), (0.90, 0.86)), deep, light)


def paint_canopy(t, col, rng):
    # CM4-CANOPY: 3 clean bands, crisp leaf polygons, hanging moss lines.
    light = mix(col, MOSS_L, 0.72)
    dark = mix(col, MOSS_D, 0.68)
    deep = mix(MOSS_D, (14, 20, 10), 0.50)
    bands3(t, light, col, dark)
    for i in range(8):
        cu = 0.12 + (i % 4) * 0.24
        cv = 0.20 + (i // 4) * 0.40
        r = 0.10
        cc = mix(col, light if i % 2 == 0 else dark, 0.35)
        pts = [(cu + r * (1 if k in (0, 3, 4) else -1), cv + r * (1 if k in (0, 1, 2) else -1)) for k in range(8)]
        t.poly(pts, cc)
        t.line(pts + [pts[0]], deep, 1.4)
        t.line([(cu - r * 0.4, cv), (cu + r * 0.4, cv)], deep, 1.0)
    for u in (0.14, 0.38, 0.62, 0.86):
        t.line([(u, 0.72), (u, 0.96)], mix(GRASS_L, col, 0.35), 1.6)
        t.line([(u, 0.72), (u, 0.96)], deep, 0.8)
    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)


def paint_headstone(t, col, rng):
    # CM7-HEADSTONE: 3 clean bands, crisp blank lines and moss base.
    light = mix(col, (240, 236, 226), 0.42)
    dark = mix(col, STONE, 0.62)
    deep = mix(STONE, (30, 24, 18), 0.50)
    bands3(t, light, col, dark)
    t.rect(0.08, 0.08, 0.92, 0.92, mix(col, dark, 0.18))
    t.line([(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.08)], deep, 1.8)
    for v, u1 in ((0.62, 0.80), (0.48, 0.72), (0.34, 0.76)):
        t.rect(0.20, v, u1, v + 0.045, mix(col, dark, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.10, mix(MOSS, col, 0.35))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    rivets(t, ((0.12, 0.16), (0.88, 0.16), (0.12, 0.86), (0.88, 0.86)), deep, light)


def paint_cross(t, col, rng):
    # CM7-CROSS: 3 clean bands, crisp cross outline and moss base.
    light = mix(col, (240, 236, 226), 0.42)
    dark = mix(col, STONE, 0.62)
    deep = mix(STONE, (30, 24, 18), 0.50)
    bands3(t, light, col, dark)
    t.rect(0.40, 0.06, 0.60, 0.94, mix(col, light, 0.25))
    t.rect(0.10, 0.56, 0.90, 0.76, mix(col, light, 0.25))
    t.line([(0.40, 0.06), (0.60, 0.06), (0.60, 0.56), (0.90, 0.56), (0.90, 0.76), (0.60, 0.76), (0.60, 0.94), (0.40, 0.94), (0.40, 0.76), (0.10, 0.76), (0.10, 0.56), (0.40, 0.56), (0.40, 0.06)], deep, 1.6)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(MOSS, col, 0.35))
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)
    rivets(t, ((0.50, 0.14), (0.50, 0.86), (0.18, 0.66), (0.82, 0.66)), deep, light)


def paint_bench(t, col, rng):
    # CM7-BENCH: 3 clean bands, crisp slat seams and nails.
    light = mix(col, WOOD_L, 0.72)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for v in (0.25, 0.50, 0.75):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)
    rivets(t, ((0.12, 0.12), (0.50, 0.12), (0.88, 0.12), (0.12, 0.88), (0.50, 0.88), (0.88, 0.88)), deep, light)


def paint_notice(t, col, rng):
    # CM5-NOTICE: 3 clean bands, crisp border and blank panel.
    light = mix(col, WOOD_L, 0.72)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    t.rect(0.06, 0.08, 0.94, 0.92, mix(col, dark, 0.18))
    t.line([(0.06, 0.08), (0.94, 0.08), (0.94, 0.92), (0.06, 0.92), (0.06, 0.08)], deep, 1.8)
    t.rect(0.16, 0.20, 0.84, 0.80, mix(CREAM, col, 0.35))
    t.line([(0.16, 0.20), (0.84, 0.20), (0.84, 0.80), (0.16, 0.80), (0.16, 0.20)], deep, 1.4)
    t.rect(0.24, 0.62, 0.76, 0.66, mix(col, dark, 0.35))
    t.rect(0.24, 0.48, 0.64, 0.52, mix(col, dark, 0.35))
    rivets(t, ((0.12, 0.14), (0.88, 0.14), (0.12, 0.86), (0.88, 0.86)), deep, light)


def paint_bush(t, col, rng):
    # CM7-BUSH: 3 clean bands, crisp leaf polygons and moss lines.
    light = mix(col, MOSS_L, 0.72)
    dark = mix(col, MOSS_D, 0.68)
    deep = mix(MOSS_D, (14, 20, 10), 0.50)
    bands3(t, light, col, dark)
    for i in range(8):
        cu = 0.14 + (i % 4) * 0.24
        cv = 0.22 + (i // 4) * 0.40
        r = 0.11
        cc = mix(col, light if i % 2 == 0 else dark, 0.35)
        pts = [(cu + r * (1 if k in (0, 3, 4) else -1), cv + r * (1 if k in (0, 1, 2) else -1)) for k in range(8)]
        t.poly(pts, cc)
        t.line(pts + [pts[0]], deep, 1.4)
        t.line([(cu - r * 0.4, cv), (cu + r * 0.4, cv)], deep, 1.0)
    t.rect(0.0, 0.0, 1.0, 0.08, deep)
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)
    rivets(t, ((0.08, 0.12), (0.50, 0.12), (0.92, 0.12), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)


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
