# DOORS-PASS-6-sports-complex-the-diamond
# ROOF-PASS-5-sports-complex-the-diamond
"""# fixpass1-sports-complex-the-diamond-atlas
Hand-painted 1024 px atlas for sports-complex-the-diamond (system Python + PIL).

48 tiles: Field_Slab, Infield_Dirt, Outfield_Fence_Main, Scoreboard_Board
256 px; Backstop_Fence, Bleacher_Canopy 192 px; Bleacher_Base, Bleacher_Step_1..4,
Dugout_L/R_Wall, Dugout_L/R_Roof, Outfield_Gate, Light_Pole_1..4_Head 128 px;
Home_Plate, Base_First/Second/Third, Backstop_Post_L/R, Backstop_TopRail,
Pitcher_Mound, Dugout_L/R_Bench, Bleacher_Post_1..4, Dugout_L/R_Post_1/2,
Outfield_Post_1..4, Scoreboard_Post_L/R, Light_Pole_1..4_Shaft 80 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec rows; no readable text or logos (scoreboard is a blank
panel with painted grid lines only, outfield wall ads are blank muted paint
patches); light lenses are warm bone/ochre paint, no emission; steel and roof
stay mid-value (#8B939C / #56606A / #6E7048), not near-black.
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
                   "sports-complex-the-diamond-paint.png")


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


def mesh_diamond(t, c, step, w, offset=0.0):
    """Chain-link diamond mesh: two families of 45-degree lines clipped to the tile."""
    n = int(1.0 / step) + 2
    for k in range(-n, n + 1):
        a = k * step + offset
        v0 = max(0.0, -a)
        v1 = min(1.0, 1.0 - a)
        if v1 > v0:
            t.line([(a + v0, v0), (a + v1, v1)], c, w)
        v0 = max(0.0, a - 1.0)
        v1 = min(1.0, a)
        if v1 > v0:
            t.line([(a - v0, v0), (a - v1, v1)], c, w)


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
DIRT = H("#A6512A")
DIRT_L = H("#C97A3F")
CHALK = H("#D6C3A3")
STONE = H("#8C7A64")
CREAM = H("#D6C3A3")
RIB = H("#A8946F")
BASE_W = H("#E8E1CF")
STEEL = H("#8B939C")
IRON = H("#56606A")
RUST = H("#A6512A")
CONC = H("#B4B2A6")
CONC_D = H("#8C7A64")
SEAT = H("#6E7048")
FRAME = H("#56606A")
WOOD = H("#6A5040")
WOOD_L = H("#907060")
WOOD_D = H("#43332A")
GREEN = H("#6E7048")
GREEN_D = H("#4E5434")
BRASS = H("#C9AA56")
LAMP = H("#E8A43A")


# ------------------------------------------------------------------ painters -
def paint_field(t, col, rng):
    t.fill(jit(col, rng, 4))
    n = 16
    for k in range(n):
        u0 = k / float(n); u1 = (k + 1) / float(n)
        c = mix(GRASS, GRASS_D, 0.55) if k % 2 else mix(GRASS, GRASS_L, 0.18)
        t.rect(u0, 0.0, u1, 1.0, jit(c, rng, 3))
    for k in range(1, n):
        t.line([(k / float(n), 0.0), (k / float(n), 1.0)], mix(GRASS_D, (20, 26, 14), 0.30), 1.0)
    # warning track ring around the infield dirt slab (u 0.25..0.75, v 0.275..0.775)
    t.rect(0.232, 0.257, 0.768, 0.793, mix(STONE, DIRT, 0.35))
    t.rect(0.25, 0.275, 0.75, 0.775, mix(GRASS, GRASS_D, 0.55))
    # home plate dirt circle (u 0.5, v 0.3125)
    t.ell(0.5, 0.3125, 0.080, 0.080, mix(STONE, DIRT, 0.30))
    t.ell(0.5, 0.3125, 0.058, 0.058, jit(DIRT, rng, 5))
    # backstop and bleacher dirt apron (v 0.05..0.26, u 0.28..0.72)
    t.rect(0.28, 0.05, 0.72, 0.26, mix(STONE, DIRT, 0.30))
    t.rect(0.30, 0.07, 0.70, 0.24, mix(DIRT, STONE, 0.35))
    # dugout pads (x +-14.6..17.1 -> u 0.0725..0.135 / 0.865..0.9275, z -1.5..3.5 -> v 0.4625..0.5875)
    for (u0, u1) in ((0.0725, 0.135), (0.865, 0.9275)):
        t.rect(u0, 0.4625, u1, 0.5875, mix(STONE, DIRT, 0.30))
    # light pole pads (u 0.1 / 0.9, v 0.2 / 0.8)
    for (cu, cv) in ((0.1, 0.2), (0.9, 0.2), (0.1, 0.8), (0.9, 0.8)):
        t.ell(cu, cv, 0.036, 0.036, mix(STONE, DIRT, 0.35))
        t.ell(cu, cv, 0.022, 0.022, mix(DIRT, STONE, 0.40))
    # outfield warning track along the fence (v 0.955..1.0)
    t.rect(0.0, 0.955, 1.0, 1.0, mix(STONE, DIRT, 0.35))
    # worn grass patches and weeds at the corners
    t.blobs(mix(GRASS, GRASS_L, 0.45), 22, 0.03, 0.03, 0.97, 0.97, 0.022)
    t.blobs(mix(GRASS, GRASS_D, 0.55), 18, 0.03, 0.03, 0.97, 0.97, 0.020)
    for (cu, cv) in ((0.03, 0.03), (0.97, 0.03), (0.03, 0.97), (0.97, 0.97)):
        t.ell(cu, cv, 0.05, 0.05, mix(GRASS_D, (20, 26, 14), 0.35))
        t.ell(cu - 0.012, cv - 0.012, 0.032, 0.032, mix(GRASS, GRASS_L, 0.40))
    t.hatch(0.03, 0.03, 0.97, 0.20, mix(GRASS_D, (16, 20, 12), 0.35), 14, 0.07, -0.65, 1.15)
    t.hatch(0.03, 0.80, 0.97, 0.97, mix(GRASS_D, (16, 20, 12), 0.35), 14, 0.07, -0.65, 1.15)
    t.hatch(0.03, 0.30, 0.97, 0.70, mix(GRASS, GRASS_L, 0.45), 12, 0.06, 0.72, 1.0)
    t.wear(mix(GRASS, GRASS_L, 0.55), 5, 1.5)


def paint_infield(t, col, rng):
    t.fill(jit(col, rng, 5))
    # lighter worn base paths and center
    t.poly([(0.5, 0.075), (0.9245, 0.4995), (0.5, 0.924), (0.0755, 0.4995)], mix(DIRT, DIRT_L, 0.35))
    t.blobs(mix(DIRT, DIRT_L, 0.55), 26, 0.04, 0.04, 0.96, 0.96, 0.035)
    t.blobs(mix(DIRT, STONE, 0.45), 18, 0.04, 0.04, 0.96, 0.96, 0.028)
    # chalk base paths: home (0.5, 0.075) -> first (0.9245, 0.4995) -> second (0.5, 0.924) -> third (0.0755, 0.4995)
    pts = [(0.5, 0.075), (0.9245, 0.4995), (0.5, 0.924), (0.0755, 0.4995), (0.5, 0.075)]
    t.line(pts, CHALK, 2.6)
    # foul lines from home through first and third to the tile edges
    t.line([(0.5, 0.075), (1.0, 0.575)], CHALK, 2.2)
    t.line([(0.5, 0.075), (0.0, 0.575)], CHALK, 2.2)
    # pitcher circle (0.5, 0.43) and rubber
    t.ring(0.5, 0.43, 0.085, 0.085, CHALK, 2.0, 28)
    t.ell(0.5, 0.43, 0.045, 0.045, mix(DIRT, DIRT_L, 0.50))
    t.rect(0.47, 0.423, 0.53, 0.437, mix(CHALK, (255, 250, 235), 0.30))
    # batter boxes near home
    for (u0, u1) in ((0.435, 0.475), (0.525, 0.565)):
        t.rect(u0, 0.045, u1, 0.105, mix(DIRT, DIRT_L, 0.40))
        t.line([(u0, 0.045), (u1, 0.045), (u1, 0.105), (u0, 0.105), (u0, 0.045)], CHALK, 1.6)
    # base cutouts
    for (cu, cv) in ((0.9245, 0.4995), (0.5, 0.924), (0.0755, 0.4995)):
        t.ell(cu, cv, 0.035, 0.035, mix(DIRT, DIRT_L, 0.55))
    t.hatch(0.03, 0.03, 0.97, 0.30, mix(DIRT, STONE, 0.55), 14, 0.07, -0.6, 1.1)
    t.hatch(0.03, 0.70, 0.97, 0.97, mix(DIRT, STONE, 0.55), 14, 0.07, -0.6, 1.1)
    t.hatch(0.03, 0.30, 0.97, 0.70, mix(DIRT, DIRT_L, 0.60), 10, 0.06, 0.7, 1.0)
    t.wear(mix(DIRT, DIRT_L, 0.60), 5, 1.5)


def paint_plate(t, col, rng):
    bands_v(t, col, rng, mix(col, (255, 250, 235), 0.35), mix(RIB, col, 0.35))
    pts = [(0.5, 0.14), (0.84, 0.36), (0.84, 0.86), (0.16, 0.86), (0.16, 0.36), (0.5, 0.14)]
    t.line(pts, RIB, 2.4)
    t.line([(0.5, 0.20), (0.78, 0.40), (0.78, 0.80), (0.22, 0.80), (0.22, 0.40), (0.5, 0.20)],
           mix(col, (255, 250, 235), 0.40), 1.4)
    t.hatch(0.06, 0.70, 0.94, 0.96, mix(RIB, (60, 50, 40), 0.40), 8, 0.10, -0.7, 1.2)
    t.hatch(0.06, 0.08, 0.94, 0.30, mix(col, (255, 250, 235), 0.50), 5, 0.09, -0.55, 1.1)
    t.wear(RIB, 3, 1.4)


def paint_base(t, col, rng):
    bands_v(t, col, rng, (250, 246, 234), mix(RIB, col, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.07, mix(RIB, col, 0.25))
    t.rect(0.0, 0.93, 1.0, 1.0, mix(RIB, (70, 58, 44), 0.35))
    t.rect(0.0, 0.0, 0.07, 1.0, mix(RIB, col, 0.25))
    t.rect(0.93, 0.0, 1.0, 1.0, mix(RIB, (70, 58, 44), 0.35))
    t.blobs(mix(DIRT, RIB, 0.40), 4, 0.1, 0.1, 0.9, 0.9, 0.05)
    t.hatch(0.08, 0.66, 0.92, 0.92, mix(RIB, (70, 58, 44), 0.45), 7, 0.10, -0.7, 1.2)
    t.hatch(0.08, 0.08, 0.92, 0.34, (255, 252, 240), 5, 0.09, -0.55, 1.1)
    t.wear(RIB, 3, 1.3)


def paint_mound(t, col, rng):
    t.fill(jit(col, rng, 5))
    t.ell(0.5, 0.5, 0.42, 0.42, mix(DIRT, DIRT_L, 0.45))
    t.ell(0.5, 0.5, 0.30, 0.30, mix(DIRT, DIRT_L, 0.25))
    t.blobs(mix(DIRT, DIRT_L, 0.60), 14, 0.1, 0.1, 0.9, 0.9, 0.04)
    t.blobs(mix(DIRT, STONE, 0.40), 10, 0.1, 0.1, 0.9, 0.9, 0.03)
    # rubber strip along u at center v
    t.rect(0.30, 0.455, 0.70, 0.545, mix(CHALK, (255, 250, 235), 0.30))
    t.rect(0.30, 0.455, 0.70, 0.475, (250, 246, 232))
    t.rect(0.30, 0.525, 0.70, 0.545, mix(CHALK, STONE, 0.45))
    t.line([(0.30, 0.455), (0.70, 0.455), (0.70, 0.545), (0.30, 0.545), (0.30, 0.455)],
           mix(STONE, DIRT, 0.40), 1.6)
    t.hatch(0.06, 0.06, 0.94, 0.30, mix(DIRT, STONE, 0.50), 10, 0.08, -0.65, 1.15)
    t.hatch(0.06, 0.70, 0.94, 0.94, mix(DIRT, STONE, 0.50), 10, 0.08, -0.65, 1.15)
    t.wear(mix(DIRT, DIRT_L, 0.60), 4, 1.4)


def paint_backstop(t, col, rng):
    light = mix(STEEL, (220, 224, 228), 0.35)
    dark = mix(IRON, (24, 28, 32), 0.35)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.22), (0, 0.28)], mix(col, light, 0.35))
    t.poly([(0, 0.72), (1, 0.66), (1, 1), (0, 1)], mix(col, dark, 0.45))
    mesh_diamond(t, mix(IRON, dark, 0.25), 0.125, 1.6)
    mesh_diamond(t, mix(STEEL, light, 0.40), 0.125, 0.9, offset=0.012)
    # top rail band and bottom band
    t.rect(0.0, 0.0, 1.0, 0.055, mix(IRON, dark, 0.20))
    t.rect(0.0, 0.0, 1.0, 0.018, mix(STEEL, light, 0.30))
    t.rect(0.0, 0.945, 1.0, 1.0, mix(IRON, dark, 0.25))
    # end posts
    t.rect(0.0, 0.0, 0.018, 1.0, mix(IRON, dark, 0.15))
    t.rect(0.982, 0.0, 1.0, 1.0, mix(IRON, dark, 0.15))
    rust_streaks(t, rng, col, 10, 0.05, 0.95, 0.06, 0.60, 0.08, 0.22, 1.4, 2.4)
    t.hatch(0.03, 0.72, 0.97, 0.97, dark, 14, 0.08, -0.7, 1.2)
    t.hatch(0.03, 0.06, 0.97, 0.26, mix(light, (255, 255, 255), 0.20), 6, 0.07, -0.55, 1.0)
    t.wear(light, 3, 1.3)


def paint_toprail(t, col, rng):
    light = mix(STEEL, (224, 228, 232), 0.35)
    dark = mix(IRON, (22, 26, 30), 0.35)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.30), (0, 0.36)], mix(col, light, 0.45))
    t.poly([(0, 0.64), (1, 0.58), (1, 1), (0, 1)], mix(col, dark, 0.45))
    t.line([(0, 0.36), (1, 0.30)], mix(col, dark, 0.30), 1.3)
    t.line([(0, 0.64), (1, 0.58)], mix(col, dark, 0.30), 1.3)
    for _ in range(8):
        u = rng.uniform(0.05, 0.85); v = rng.uniform(0.1, 0.7)
        t.line([(u, v), (u + rng.uniform(0.05, 0.16), v + rng.uniform(-0.04, 0.04))],
               mix(RUST, col, 0.30), rng.uniform(1.4, 2.4))
    t.hatch(0.03, 0.68, 0.97, 0.97, dark, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.05, 0.97, 0.28, light, 6, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_steel_post(t, col, rng):
    light = mix(STEEL, (224, 228, 232), 0.35)
    dark = mix(IRON, (22, 26, 30), 0.35)
    t.fill(jit(col, rng, 4))
    t.poly([(0.0, 0.0), (0.34, 0.0), (0.30, 1.0), (0.0, 1.0)], mix(col, light, 0.42))
    t.poly([(0.68, 0.0), (1.0, 0.0), (1.0, 1.0), (0.62, 1.0)], mix(col, dark, 0.42))
    t.line([(0.34, 0.0), (0.30, 1.0)], mix(col, dark, 0.35), 1.4)
    t.line([(0.68, 0.0), (0.62, 1.0)], mix(col, dark, 0.35), 1.4)
    rust_streaks(t, rng, col, 7, 0.08, 0.92, 0.05, 0.70, 0.08, 0.24, 1.4, 2.6)
    t.blobs(mix(RUST, col, 0.35), 5, 0.1, 0.1, 0.9, 0.9, 0.05)
    t.hatch(0.04, 0.68, 0.96, 0.96, dark, 8, 0.10, -0.7, 1.2)
    t.hatch(0.04, 0.06, 0.96, 0.30, mix(light, (255, 255, 255), 0.20), 5, 0.09, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_wood_post(t, col, rng):
    light = mix(WOOD_L, (210, 180, 150), 0.30)
    dark = mix(WOOD_D, (20, 14, 10), 0.35)
    t.fill(jit(col, rng, 5))
    t.poly([(0.0, 0.0), (0.32, 0.0), (0.28, 1.0), (0.0, 1.0)], mix(col, light, 0.40))
    t.poly([(0.70, 0.0), (1.0, 0.0), (1.0, 1.0), (0.64, 1.0)], mix(col, dark, 0.45))
    grain_v(t, col, light, dark, rng, 10, 0.04, 0.96, 0.02, 0.98)
    cracks(t, rng, dark, 2, 0.1, 0.9, 0.15, 0.85, vertical=True)
    t.hatch(0.04, 0.68, 0.96, 0.96, dark, 8, 0.10, -0.7, 1.2)
    t.hatch(0.04, 0.06, 0.96, 0.30, light, 5, 0.09, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_bleacher_base(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, CONC_D, 0.55)
    deep = mix(CONC_D, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.005, 0.0), (u + 0.005, 1.0)], mix(col, light, 0.35), 0.9)
    cracks(t, rng, deep, 4, 0.05, 0.95, 0.08, 0.92, vertical=False)
    for _ in range(6):
        cu = rng.uniform(0.08, 0.92); cv = rng.uniform(0.1, 0.9); ru = rng.uniform(0.03, 0.06)
        t.ell(cu, cv, ru, ru * 0.6, mix(CONC_D, col, 0.35))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.3, mix(CONC_D, light, 0.40))
    for _ in range(10):
        cu = rng.uniform(0.03, 0.97); cv = rng.uniform(0.93, 0.99); ru = rng.uniform(0.03, 0.06)
        t.ell(cu, cv, ru, ru * 0.45, mix(GRASS, (26, 32, 18), 0.40))
        t.ell(cu - ru * 0.2, cv - ru * 0.15, ru * 0.5, ru * 0.25, mix(GRASS, (170, 176, 120), 0.35))
    t.hatch(0.03, 0.70, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.06, 0.97, 0.26, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_bleacher_step(t, col, rng):
    seat_l = mix(SEAT, (170, 176, 120), 0.40)
    seat_d = mix(SEAT, (26, 32, 18), 0.45)
    fr_l = mix(FRAME, (200, 208, 214), 0.35)
    fr_d = mix(FRAME, (20, 24, 28), 0.40)
    t.fill(jit(col, rng, 5))
    for k in range(4):
        v0 = k * 0.20; v1 = v0 + 0.20
        c = mix(SEAT, seat_l, 0.30 if k % 2 == 0 else 0.12)
        t.rect(0.0, v0, 1.0, v1, jit(c, rng, 4))
        t.line([(0.0, v0), (1.0, v0)], seat_d, 1.6)
        t.line([(0.0, v0 + 0.012), (1.0, v0 + 0.012)], mix(SEAT, seat_l, 0.45), 0.9)
    # steel frame: bottom band and vertical ribs
    t.rect(0.0, 0.80, 1.0, 1.0, mix(FRAME, fr_d, 0.25))
    t.rect(0.0, 0.80, 1.0, 0.83, fr_l)
    for u in (0.02, 0.25, 0.50, 0.75, 0.98):
        t.rect(u - 0.012, 0.0, u + 0.012, 1.0, mix(FRAME, fr_d, 0.15))
        t.rect(u - 0.012, 0.0, u - 0.006, 1.0, fr_l)
    rust_streaks(t, rng, SEAT, 8, 0.05, 0.95, 0.10, 0.70, 0.08, 0.20, 1.4, 2.2)
    t.blobs(mix(SEAT, seat_d, 0.40), 8, 0.04, 0.04, 0.96, 0.76, 0.035)
    t.blobs(mix(SEAT, seat_l, 0.50), 6, 0.04, 0.04, 0.96, 0.40, 0.030)
    t.hatch(0.03, 0.82, 0.97, 0.98, fr_d, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.04, 0.97, 0.24, seat_l, 6, 0.08, -0.55, 1.05)
    t.hatch(0.03, 0.30, 0.97, 0.74, seat_d, 8, 0.08, 0.72, 1.0)
    t.wear(seat_l, 3, 1.3)


def paint_corrugated(t, col, rng, ribs=14):
    # ROOF-PASS-5: crisp 3 value bands, standing seam lines and fastener marks.
    light = mix(col, (226, 230, 234), 0.50)
    mid = mix(col, (150, 156, 162), 0.18)
    dark = mix(col, (34, 40, 46), 0.48)
    edge = mix(col, (18, 22, 26), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    for k in range(ribs):
        u0 = k / float(ribs); u1 = (k + 1) / float(ribs)
        t.rect(u0, 0.0, u1, 0.34, mix(light, col, 0.12) if k % 2 else light)
        t.rect(u0, 0.34, u1, 0.68, mix(mid, col, 0.10) if k % 2 else mid)
        t.rect(u0, 0.68, u1, 1.0, mix(dark, col, 0.10) if k % 2 else dark)
        t.line([(u0, 0.0), (u0, 1.0)], edge, 1.6)
        t.line([(u0 + 0.007, 0.0), (u0 + 0.007, 1.0)], mix(light, (255, 255, 255), 0.25), 1.0)
        for v in (0.22, 0.56, 0.84):
            t.ell(u0 + 0.035, v, 0.010, 0.012, edge)
            t.ell(u0 + 0.035, v, 0.005, 0.006, light)
    # crisp ridge and eave edge bands
    t.rect(0.0, 0.0, 1.0, 0.035, edge)
    t.rect(0.0, 0.035, 1.0, 0.055, light)
    t.rect(0.0, 0.955, 1.0, 1.0, edge)


def paint_dugout_wall(t, col, rng):
    light = mix(GREEN, (170, 176, 120), 0.40)
    dark = mix(GREEN, (26, 32, 18), 0.45)
    t.fill(jit(col, rng, 5))
    for k in range(8):
        u0 = k / 8.0; u1 = (k + 1) / 8.0
        c = mix(GREEN, light, 0.30 if k % 2 == 0 else 0.10)
        t.rect(u0, 0.0, u1, 1.0, jit(c, rng, 4))
        t.line([(u0, 0.0), (u0, 1.0)], dark, 1.6)
        t.line([(u0 + 0.008, 0.0), (u0 + 0.008, 1.0)], mix(GREEN, light, 0.45), 0.9)
    # cream top cap band
    t.rect(0.0, 0.0, 1.0, 0.10, mix(CREAM, (255, 250, 235), 0.25))
    t.rect(0.0, 0.10, 1.0, 0.13, mix(CREAM, WOOD_D, 0.35))
    # chain-link mesh paint over the timber
    mesh_diamond(t, mix(WOOD_D, dark, 0.30), 0.16, 1.5)
    mesh_diamond(t, mix(CREAM, light, 0.35), 0.16, 0.8, offset=0.014)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, WOOD_D, 0.35))
    rust_streaks(t, rng, GREEN, 8, 0.05, 0.95, 0.12, 0.70, 0.08, 0.20, 1.3, 2.2)
    t.hatch(0.03, 0.72, 0.97, 0.97, dark, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.14, 0.97, 0.34, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_dugout_bench(t, col, rng):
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


def paint_outfield_fence(t, col, rng):
    light = mix(STEEL, (222, 226, 230), 0.35)
    dark = mix(IRON, (22, 26, 30), 0.35)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.18), (0, 0.22)], mix(col, light, 0.35))
    t.poly([(0, 0.62), (1, 0.58), (1, 0.72), (0, 0.72)], mix(col, dark, 0.25))
    mesh_diamond(t, mix(IRON, dark, 0.25), 0.0625, 1.5)
    mesh_diamond(t, mix(STEEL, light, 0.40), 0.0625, 0.8, offset=0.008)
    # top rail
    t.rect(0.0, 0.0, 1.0, 0.045, mix(IRON, dark, 0.20))
    t.rect(0.0, 0.0, 1.0, 0.014, mix(STEEL, light, 0.30))
    # wall pad along the bottom (v 0.72..1.0)
    t.rect(0.0, 0.72, 1.0, 1.0, mix(GREEN, (26, 32, 18), 0.30))
    t.rect(0.0, 0.72, 1.0, 0.75, mix(GREEN, (170, 176, 120), 0.35))
    for k in range(1, 12):
        u = k / 12.0
        t.line([(u, 0.75), (u, 1.0)], mix(GREEN, (26, 32, 18), 0.50), 1.2)
    t.rect(0.0, 0.985, 1.0, 1.0, mix(GREEN, (26, 32, 18), 0.55))
    # blank muted ad patches (no text, no logos) in the middle band
    ads = [(0.06, 0.30, 0.16, 0.56, mix(CREAM, IRON, 0.25)), (0.24, 0.30, 0.34, 0.56, mix(RIB, GREEN, 0.35)),
           (0.42, 0.30, 0.52, 0.56, mix(GREEN, CREAM, 0.35)), (0.60, 0.30, 0.70, 0.56, mix(STEEL, CREAM, 0.30)),
           (0.78, 0.30, 0.88, 0.56, mix(RIB, IRON, 0.30))]
    for (u0, v0, u1, v1, c) in ads:
        t.rect(u0, v0, u1, v1, c)
        t.rect(u0, v0, u1, v0 + 0.018, mix(c, (255, 250, 235), 0.30))
        t.rect(u0, v1 - 0.018, u1, v1, mix(c, (26, 22, 18), 0.35))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], mix(c, (26, 22, 18), 0.45), 1.4)
        t.hatch(u0 + 0.01, v0 + 0.03, u1 - 0.01, v1 - 0.03, mix(c, (26, 22, 18), 0.40), 4, 0.05, -0.7, 1.0)
    rust_streaks(t, rng, col, 18, 0.02, 0.98, 0.05, 0.60, 0.08, 0.24, 1.4, 2.4)
    t.hatch(0.03, 0.76, 0.97, 0.97, mix(GREEN, (20, 24, 14), 0.50), 14, 0.08, -0.7, 1.2)
    t.hatch(0.03, 0.05, 0.97, 0.22, mix(light, (255, 255, 255), 0.20), 7, 0.07, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_gate(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp seams, small fastener marks.
    light = mix(col, (222, 228, 234), 0.40)
    mid = col
    dark = mix(col, (26, 32, 38), 0.42)
    deep = mix(dark, (12, 16, 20), 0.60)
    glass_l = mix((150, 176, 188), (230, 240, 244), 0.34)
    glass_d = mix((82, 104, 118), (150, 176, 188), 0.25)
    brass_l = mix(BRASS, (255, 240, 180), 0.45)
    brass_d = mix(BRASS, (70, 52, 18), 0.50)
    # three clean value bands
    t.rect(0.0, 0.0, 1.0, 0.10, light)
    t.rect(0.0, 0.10, 1.0, 0.36, mid)
    t.rect(0.0, 0.36, 1.0, 0.70, mix(mid, dark, 0.35))
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.05, deep)
    # raised frame seams: left/right posts, top/bottom rails
    for (u0, v0, u1, v1) in ((0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0),
                             (0.08, 0.0, 0.92, 0.085), (0.08, 0.915, 0.92, 1.0)):
        t.rect(u0, v0, u1, v1, mix(mid, light, 0.35))
        t.rect(u0, v0, u0 + 0.012, v1, mid)
        t.rect(u1 - 0.012, v0, u1, v1, dark)
    t.rect(0.08, 0.085, 0.92, 0.10, deep)
    t.rect(0.08, 0.90, 0.92, 0.915, deep)
    t.rect(0.07, 0.0, 0.085, 1.0, deep)
    t.rect(0.915, 0.0, 0.93, 1.0, deep)
    # double leaf seam and inset vision panel
    t.rect(0.488, 0.10, 0.512, 0.90, deep)
    t.rect(0.495, 0.10, 0.505, 0.90, mix(mid, light, 0.25))
    t.rect(0.275, 0.30, 0.725, 0.86, deep)
    t.rect(0.29, 0.315, 0.71, 0.845, mix(mid, dark, 0.55))
    t.rect(0.315, 0.36, 0.685, 0.79, glass_d)
    t.rect(0.315, 0.36, 0.685, 0.63, glass_l)
    t.rect(0.315, 0.36, 0.685, 0.385, mix(glass_l, (255, 255, 255), 0.55))
    t.line([(0.33, 0.76), (0.46, 0.40)], mix(glass_l, (255, 255, 255), 0.40), 2.0)
    # sill and lintel lines
    t.rect(0.25, 0.245, 0.75, 0.30, dark)
    t.rect(0.25, 0.245, 0.75, 0.258, light)
    t.rect(0.25, 0.86, 0.75, 0.915, dark)
    t.rect(0.25, 0.86, 0.75, 0.873, light)
    # pull handle, lock box and small fastener marks
    t.rect(0.70, 0.42, 0.73, 0.68, brass_d)
    t.rect(0.705, 0.43, 0.725, 0.67, brass_l)
    t.rect(0.63, 0.48, 0.68, 0.56, brass_d)
    t.rect(0.635, 0.485, 0.675, 0.555, BRASS)
    t.rect(0.645, 0.505, 0.655, 0.525, brass_d)
    for (fu, fv) in ((0.04, 0.16), (0.04, 0.50), (0.04, 0.84), (0.96, 0.16),
                     (0.96, 0.50), (0.96, 0.84), (0.30, 0.96), (0.70, 0.96),
                     (0.30, 0.04), (0.70, 0.04), (0.50, 0.16), (0.50, 0.84)):
        t.rect(fu - 0.009, fv - 0.009, fu + 0.009, fv + 0.009, deep)
        t.rect(fu - 0.006, fv - 0.006, fu + 0.003, fv + 0.003, light)


def paint_scoreboard(t, col, rng):
    light = mix(GREEN, (170, 176, 120), 0.40)
    dark = mix(GREEN, (26, 32, 18), 0.45)
    board = mix(IRON, (20, 24, 28), 0.35)
    board_l = mix(IRON, (140, 150, 160), 0.30)
    line_c = mix(CREAM, (255, 250, 235), 0.20)
    line_d = mix(CREAM, IRON, 0.45)
    t.fill(jit(col, rng, 5))
    # green frame border
    t.rect(0.0, 0.0, 1.0, 0.10, mix(GREEN, light, 0.25))
    t.rect(0.0, 0.90, 1.0, 1.0, mix(GREEN, dark, 0.35))
    t.rect(0.0, 0.0, 0.07, 1.0, mix(GREEN, light, 0.18))
    t.rect(0.93, 0.0, 1.0, 1.0, mix(GREEN, dark, 0.30))
    t.line([(0.0, 0.10), (1.0, 0.10)], dark, 2.0)
    t.line([(0.0, 0.90), (1.0, 0.90)], dark, 2.0)
    t.line([(0.07, 0.0), (0.07, 1.0)], dark, 2.0)
    t.line([(0.93, 0.0), (0.93, 1.0)], dark, 2.0)
    # dark board
    t.rect(0.09, 0.13, 0.91, 0.87, board)
    t.poly([(0.09, 0.13), (0.91, 0.13), (0.91, 0.22), (0.09, 0.26)], mix(board, board_l, 0.35))
    t.poly([(0.09, 0.74), (0.91, 0.70), (0.91, 0.87), (0.09, 0.87)], mix(board, (10, 12, 14), 0.35))

    def cell(u0, v0, u1, v1):
        t.rect(u0, v0, u1, v1, mix(board, board_l, 0.12))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], line_c, 2.2)
        t.line([(u0 + 0.008, v0 + 0.012), (u1 - 0.008, v0 + 0.012)], line_d, 1.0)
        t.hatch(u0 + 0.02, v0 + 0.03, u1 - 0.02, v1 - 0.03, mix(board, (10, 12, 14), 0.40), 3, 0.05, -0.7, 1.0)

    # blank painted grid: header row of 3 cells, main 2 x 4 grid, footer strip of 2 cells (no text)
    for k in range(3):
        u0 = 0.12 + k * 0.26
        cell(u0, 0.16, u0 + 0.24, 0.30)
    for r in range(2):
        for cidx in range(4):
            u0 = 0.12 + cidx * 0.195
            v0 = 0.34 + r * 0.19
            cell(u0, v0, u0 + 0.175, v0 + 0.17)
    cell(0.12, 0.74, 0.50, 0.84)
    cell(0.52, 0.74, 0.88, 0.84)
    for _ in range(10):
        u = rng.uniform(0.02, 0.98); v = rng.uniform(0.86, 0.98); ln = rng.uniform(0.04, 0.10)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v - ln)], mix(RUST, GREEN, 0.30), rng.uniform(1.4, 2.4))
    t.hatch(0.02, 0.90, 0.98, 0.99, mix(dark, (10, 12, 10), 0.40), 12, 0.08, -0.7, 1.2)
    t.hatch(0.02, 0.02, 0.98, 0.09, mix(light, (255, 255, 255), 0.20), 6, 0.07, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_light_head(t, col, rng):
    light = mix(STEEL, (226, 230, 234), 0.40)
    dark = mix(IRON, (22, 26, 30), 0.35)
    lamp_l = mix(LAMP, (255, 236, 170), 0.45)
    lamp_d = mix(LAMP, (120, 70, 16), 0.40)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.22), (0, 0.28)], mix(col, light, 0.35))
    t.poly([(0, 0.74), (1, 0.68), (1, 1), (0, 1)], mix(col, dark, 0.42))
    # frame border
    t.rect(0.0, 0.0, 1.0, 0.06, mix(IRON, dark, 0.20))
    t.rect(0.0, 0.94, 1.0, 1.0, mix(IRON, dark, 0.20))
    t.rect(0.0, 0.0, 0.03, 1.0, mix(IRON, dark, 0.20))
    t.rect(0.97, 0.0, 1.0, 1.0, mix(IRON, dark, 0.20))
    # four lamps in a row (warm bone/ochre paint, no emission)
    for k in range(4):
        cu = 0.155 + k * 0.23
        t.rect(cu - 0.085, 0.34, cu + 0.085, 0.72, mix(IRON, dark, 0.25))
        t.rect(cu - 0.072, 0.36, cu + 0.072, 0.70, lamp_d)
        t.rect(cu - 0.066, 0.38, cu + 0.066, 0.68, LAMP)
        t.rect(cu - 0.060, 0.40, cu + 0.060, 0.56, lamp_l)
        t.rect(cu - 0.050, 0.42, cu + 0.050, 0.50, mix(CREAM, (255, 250, 235), 0.35))
        t.line([(cu - 0.072, 0.36), (cu + 0.072, 0.36), (cu + 0.072, 0.70), (cu - 0.072, 0.70),
                (cu - 0.072, 0.36)], mix(IRON, dark, 0.40), 1.6)
        t.hatch(cu - 0.06, 0.58, cu + 0.06, 0.68, lamp_d, 3, 0.05, -0.7, 1.0)
    for _ in range(8):
        u = rng.uniform(0.05, 0.95); v = rng.uniform(0.08, 0.30); ln = rng.uniform(0.06, 0.16)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + ln)], mix(RUST, col, 0.30), rng.uniform(1.4, 2.2))
    t.hatch(0.03, 0.76, 0.97, 0.97, dark, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.07, 0.97, 0.26, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def _corr_canopy(t, col, rng):
    paint_corrugated(t, col, rng, ribs=16)


def _corr_roof(t, col, rng):
    paint_corrugated(t, col, rng, ribs=20)


D = {
    "Field_Slab": paint_field, "Infield_Dirt": paint_infield,
    "Home_Plate": paint_plate, "Base_First": paint_base, "Base_Second": paint_base,
    "Base_Third": paint_base, "Pitcher_Mound": paint_mound,
    "Backstop_Fence": paint_backstop, "Backstop_Post_L": paint_steel_post,
    "Backstop_Post_R": paint_steel_post, "Backstop_TopRail": paint_toprail,
    "Bleacher_Base": paint_bleacher_base, "Bleacher_Step_1": paint_bleacher_step,
    "Bleacher_Step_2": paint_bleacher_step, "Bleacher_Step_3": paint_bleacher_step,
    "Bleacher_Step_4": paint_bleacher_step, "Bleacher_Canopy": _corr_canopy,
    "Bleacher_Post_1": paint_steel_post, "Bleacher_Post_2": paint_steel_post,
    "Bleacher_Post_3": paint_steel_post, "Bleacher_Post_4": paint_steel_post,
    "Dugout_L_Wall": paint_dugout_wall, "Dugout_L_Roof": _corr_roof,
    "Dugout_L_Post_1": paint_wood_post, "Dugout_L_Post_2": paint_wood_post,
    "Dugout_L_Bench": paint_dugout_bench,
    "Dugout_R_Wall": paint_dugout_wall, "Dugout_R_Roof": _corr_roof,
    "Dugout_R_Post_1": paint_wood_post, "Dugout_R_Post_2": paint_wood_post,
    "Dugout_R_Bench": paint_dugout_bench,
    "Outfield_Fence_Main": paint_outfield_fence, "Outfield_Post_1": paint_steel_post,
    "Outfield_Post_2": paint_steel_post, "Outfield_Post_3": paint_steel_post,
    "Outfield_Post_4": paint_steel_post, "Outfield_Gate": paint_gate,
    "Scoreboard_Post_L": paint_steel_post, "Scoreboard_Post_R": paint_steel_post,
    "Scoreboard_Board": paint_scoreboard,
    "Light_Pole_1_Shaft": paint_steel_post, "Light_Pole_1_Head": paint_light_head,
    "Light_Pole_2_Shaft": paint_steel_post, "Light_Pole_2_Head": paint_light_head,
    "Light_Pole_3_Shaft": paint_steel_post, "Light_Pole_3_Head": paint_light_head,
    "Light_Pole_4_Shaft": paint_steel_post, "Light_Pole_4_Head": paint_light_head,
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
    rng = random.Random(0x5D1A30D7)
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
