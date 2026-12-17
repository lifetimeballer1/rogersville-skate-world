"""# fixpass2-garden-plot-luma-floor-41
Hand-painted 1024 px atlas for garden-plot (system Python + PIL).

20 tiles: frames and soil 256 px; Frame_L/R, both tomato plants, greens row
and can body 192 px; herb row 160 px; corner posts 128 px; spout and handle
96 px; stakes 64 px. Every tile gets 3 hard value bands, hatching and edge
wear. Palette from the spec: raised-bed timber #6A5040 with #43332A grain
and #907060 worn edges, corner posts #43332A with #56606A steel brackets,
tilled soil #5C4A3A with #43332A furrows and #6A5040 clod tops, stakes
#B98854 with #907060, tomato foliage #5A7830 / #7C9648 / #384820 with
#A6512A fruit, greens #5A7830 / #7C9648 / #8C8F63, herbs #6E7048 / #8C8F63
/ #384820, watering can #6E7048 / #4E5434 with #A6512A rust bloom. No
readable text. Box UVs: wood boards map u along the length and v = height
(top to bottom); axis-y parts (posts, stakes, tomatoes, can body) map u
across the face and v = height top to bottom; axis-x rows and parts map u
along the length.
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
                   "garden-plot-paint.png")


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
        self.vb = 1.0
        self.rng = rng
        self.k = self.w / 100.0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h * self.vb)

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=1.4):
        px = []
        for u, v in pts:
            x = min(max(self.x0 + u * self.w, self.x0), self.x1 - 1)
            y = min(max(self.y0 + v * self.h * self.vb, self.y0), self.y1 - 1)
            px.append((x, y))
        self.d.line(px, fill=c, width=max(1, int(round(w * self.k))))

    def rect(self, u0, v0, u1, v1, c):
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.w, x + ru * self.w, y + rv * self.w], fill=c)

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
                     rng.uniform(r * 0.5, r * 1.4), c)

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




def lift_luma(img, floor=41):
    """Hard gate: every atlas pixel has luma (Rec.601) >= floor. Lifts dark
    pixels by an equal RGB offset so hue is kept and luma rises by that offset."""
    px = img.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            r, g, b = p[0], p[1], p[2]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < floor:
                k = int(math.ceil(floor - lum))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def _filler(img, rect, fb, col, seed):
    """End-grain filler below the face band (v > fb): plain mid tone, grain
    dashes, a dark bottom band and hatching on it (3 value steps on the tile)."""
    rng = random.Random(0xF111 + sum(ord(c) for c in seed))
    dr = ImageDraw.Draw(img)
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    yb = y0 + int(round(fb * h))
    if yb >= y1 - 2:
        return
    base = mix(col, (46, 38, 30), 0.16)
    dr.rectangle([x0, yb, x1 - 1, y1 - 1], fill=jit(base, rng, 4))
    dr.line([(x0, yb), (x1 - 1, yb)], fill=mix(base, (20, 16, 12), 0.35), width=max(1, int(w / 96)))
    for _ in range(max(4, int(h / 24))):
        gy = rng.randint(yb + 2, max(yb + 2, y1 - 3))
        gx = rng.randint(x0, max(x0, x1 - w // 3))
        dr.line([(gx, gy), (min(x1 - 1, gx + rng.randint(w // 8, w // 3)), gy + rng.randint(-1, 1))],
                fill=mix(base, col, 0.45), width=1)
    by = y1 - max(4, int((y1 - yb) * 0.38))
    dr.rectangle([x0, by, x1 - 1, y1 - 1], fill=mix(base, (30, 24, 18), 0.30))
    for _ in range(max(4, int(w / 12))):
        hx = rng.randint(x0, x1 - 2)
        hy = rng.randint(by, y1 - 1)
        dr.line([(hx, hy), (min(x1 - 1, hx + max(4, w // 14)), max(by, hy - max(2, h // 20)))],
                fill=mix(base, (22, 18, 14), 0.45), width=1)
    dr.rectangle([x0, by, x0 + max(2, w // 6), y1 - 1], fill=mix(base, col, 0.30))

def bands_v(t, col, rng, light, dark):
    """3 hard value bands stacked along v: light top, base mid, dark bottom."""
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)


def bands_u(t, col, rng, light, dark):
    """3 hard value bands side by side along u: light left, base mid, dark right."""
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


def knot(t, cu, cv, r, dark, deep, light):
    t.ell(cu, cv, r * 1.2, r * 1.2, dark)
    t.ell(cu, cv, r * 0.55, r * 0.65, deep)
    t.line([(cu - r * 1.4, cv - r * 0.2), (cu - r * 0.7, cv), (cu - r * 1.2, cv + r * 0.4)], light, 1.2)


def nail(t, cu, cv, deep, light):
    t.ell(cu, cv, 0.020, 0.022, deep)
    t.ell(cu - 0.001, cv - 0.001, 0.009, 0.009, light)


def paint_board(t, col, rng):
    """Raised-bed board: grain along u, 3 bands across v, worn top lip, nails, knots, moss."""
    light = mix(col, H("#907060"), 0.55)
    dark = mix(col, H("#43332A"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    worn = mix(H("#907060"), (214, 182, 146), 0.30)
    mud = (96, 82, 60)
    cream = mix(col, (206, 190, 166), 0.50)
    bands_v(t, col, rng, light, dark)
    # grain strokes along u: dark #43332A and worn #907060
    for _ in range(16):
        v = rng.uniform(0.10, 0.90)
        u0 = rng.uniform(0.0, 0.45)
        ln = rng.uniform(0.20, 0.48)
        c = mix(col, H("#43332A") if rng.random() < 0.55 else H("#907060"), rng.uniform(0.30, 0.60))
        t.line([(u0, v), (u0 + ln * 0.5, v + rng.uniform(-0.025, 0.025)),
                (u0 + ln, v + rng.uniform(-0.02, 0.02))], c, rng.uniform(1.0, 2.2))
    # chamfered ends
    t.rect(0.0, 0.0, 0.022, 1.0, deep)
    t.rect(0.978, 0.0, 1.0, 1.0, deep)
    t.line([(0.022, 0.03), (0.022, 0.97)], mix(col, light, 0.40), 1.2)
    t.line([(0.978, 0.03), (0.978, 0.97)], mix(col, light, 0.40), 1.2)
    # worn top lip and dark bottom edge
    t.rect(0.0, 0.0, 1.0, 0.05, worn)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.blobs(worn, 6, 0.04, 0.008, 0.96, 0.062, 0.022)
    t.line([(0.0, 0.05), (1.0, 0.05)], mix(col, light, 0.30), 1.2)
    # nail heads along top and bottom rows
    for uu in (0.10, 0.31, 0.69, 0.90):
        nail(t, uu, 0.13, deep, cream)
        nail(t, uu, 0.845, deep, cream)
    # knots, scuffs, moss and mud low on the board
    if rng.random() < 0.85:
        knot(t, rng.uniform(0.14, 0.86), rng.uniform(0.30, 0.68), 0.032, dark, deep, worn)
    for _ in range(4):
        u = rng.uniform(0.08, 0.82)
        v = rng.uniform(0.15, 0.85)
        t.line([(u, v), (u + rng.uniform(0.05, 0.12), v + rng.uniform(-0.04, 0.04))],
               mix(col, worn if rng.random() < 0.5 else dark, 0.45), 1.7)
    t.blobs(mix(H("#6E7048"), col, 0.30), 5, 0.06, 0.82, 0.94, 0.98, 0.026)
    t.blobs(mix(mud, col, 0.45), 4, 0.06, 0.86, 0.94, 0.97, 0.024)
    # hatching: light top band, dark bottom band, mid cross
    t.hatch(0.05, 0.07, 0.95, 0.30, mix(worn, (255, 250, 235), 0.20), 7, 0.11, -0.5, 1.3)
    t.hatch(0.05, 0.62, 0.95, 0.93, sh(deep, 0.72), 10, 0.12, -0.7, 1.35)
    t.hatch(0.08, 0.38, 0.92, 0.56, sh(col, 0.80), 5, 0.09, 0.75, 1.05)
    t.wear(mix(col, worn, 0.50), 5, 1.7)


def paint_post(t, col, rng):
    """Corner post: dark timber with 3 bands, painted steel bracket band, moss and mud."""
    light = mix(col, (158, 128, 96), 0.38)
    dark = mix(col, (16, 12, 10), 0.50)
    deep = mix(col, (12, 9, 7), 0.70)
    steel = H("#56606A")
    steel_l = mix(steel, (214, 220, 224), 0.45)
    steel_d = mix(steel, (22, 28, 34), 0.55)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 9)
    # steel bracket band painted around the top of the post
    t.rect(0.0, 0.06, 1.0, 0.25, steel)
    t.rect(0.0, 0.06, 1.0, 0.095, steel_l)
    t.rect(0.0, 0.215, 1.0, 0.25, steel_d)
    t.line([(0.0, 0.095), (1.0, 0.095)], mix(steel, steel_l, 0.40), 1.2)
    t.hatch(0.06, 0.10, 0.94, 0.21, sh(steel_d, 0.80), 6, 0.10, -0.7, 1.2)
    for (bu, bv) in ((0.28, 0.155), (0.72, 0.155)):
        t.ell(bu, bv, 0.055, 0.024, steel_d)
        t.ell(bu - 0.012, bv - 0.008, 0.026, 0.011, steel_l)
    t.line([(0.0, 0.262), (1.0, 0.262)], deep, 2.0)
    # chamfered top, dark base, moss and mud
    t.rect(0.0, 0.0, 1.0, 0.035, mix(col, light, 0.40))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.hatch(0.06, 0.30, 0.94, 0.60, sh(light, 0.85), 5, 0.10, -0.6, 1.25)
    t.hatch(0.06, 0.66, 0.94, 0.94, sh(deep, 0.75), 8, 0.11, -0.7, 1.3)
    t.blobs(H("#6E7048"), 6, 0.08, 0.80, 0.92, 0.97, 0.035)
    t.blobs((96, 82, 60), 4, 0.08, 0.88, 0.92, 0.98, 0.028)
    t.wear(mix(col, light, 0.45), 4, 1.6)


def paint_soil(t, col, rng):
    """Tilled soil bed top: 3 bands, 6 wavy furrows along u, clods, pebbles, straw, rim dirt."""
    light = mix(col, H("#6A5040"), 0.50)
    light2 = mix(light, (160, 132, 100), 0.40)
    furrow = H("#43332A")
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    peb = (124, 118, 106)
    peb_l = (166, 158, 142)
    straw = (146, 126, 82)
    moss = H("#6E7048")
    bands_v(t, col, rng, mix(col, light, 0.75), mix(col, furrow, 0.70))
    # tilled furrows along u: dark valley line + light ridge lip
    for k in range(6):
        vf = 0.14 + k * 0.135
        pts = []
        pts2 = []
        for j in range(9):
            u = 0.02 + j * 0.12
            dv = 0.022 * math.sin(u * 8.5 + k * 1.7)
            pts.append((u, vf + dv))
            pts2.append((u, vf - 0.040 + dv * 0.8))
        t.line(pts, furrow, 3.2)
        t.line(pts2, mix(col, light2, 0.55), 1.8)
    # clods: dark bodies with light tops
    for _ in range(30):
        u = rng.uniform(0.05, 0.95)
        v = rng.uniform(0.06, 0.94)
        r = rng.uniform(0.016, 0.034)
        t.ell(u, v, r * 1.25, r, mix(col, furrow, rng.uniform(0.30, 0.55)))
        t.ell(u - 0.006, v - 0.008, r * 0.85, r * 0.60, mix(col, light2, rng.uniform(0.30, 0.55)))
    # pebbles, straw, moss flecks
    for _ in range(10):
        u = rng.uniform(0.06, 0.94)
        v = rng.uniform(0.06, 0.94)
        t.ell(u, v, 0.012, 0.010, peb)
        t.ell(u - 0.004, v - 0.004, 0.006, 0.005, peb_l)
    for _ in range(12):
        u = rng.uniform(0.08, 0.86)
        v = rng.uniform(0.08, 0.90)
        t.line([(u, v), (u + rng.uniform(0.03, 0.06), v + rng.uniform(-0.03, 0.03))], straw, 1.4)
    t.blobs(moss, 4, 0.08, 0.14, 0.92, 0.86, 0.022)
    # hatching: light top band, dark bottom band, mid cross
    t.hatch(0.04, 0.05, 0.96, 0.26, mix(light2, (235, 214, 184), 0.22), 7, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.72, 0.96, 0.95, sh(deep, 0.72), 10, 0.12, -0.7, 1.3)
    t.hatch(0.10, 0.40, 0.90, 0.62, sh(col, 0.78), 5, 0.10, 0.8, 1.0)
    # rim dirt against the bed boards
    t.rect(0.0, 0.0, 1.0, 0.03, deep)
    t.rect(0.0, 0.97, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.022, 1.0, deep)
    t.rect(0.978, 0.0, 1.0, 1.0, deep)
    t.wear(mix(col, light2, 0.45), 4, 1.6)


def paint_stake(t, col, rng):
    """Plant stake: 3 bands, vertical grain, node bands, dry top, soil line, hatching."""
    light = mix(col, (238, 216, 172), 0.45)
    dark = mix(col, H("#907060"), 0.55)
    deep = mix(col, (44, 30, 18), 0.62)
    mud = (92, 78, 56)
    bands_v(t, col, rng, mix(col, light, 0.65), mix(col, dark, 0.62))
    for _ in range(10):
        u = rng.uniform(0.10, 0.90)
        v0 = rng.uniform(0.02, 0.50)
        ln = rng.uniform(0.25, 0.45)
        t.line([(u, v0), (u + rng.uniform(-0.05, 0.05), v0 + ln)],
               mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.30, 0.60)), rng.uniform(1.2, 2.2))
    for vv in (0.24, 0.52, 0.78):
        t.line([(0.05, vv), (0.95, vv + rng.uniform(-0.03, 0.03))], mix(col, dark, 0.55), 1.8)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(light, (250, 236, 204), 0.40))
    t.rect(0.0, 0.90, 1.0, 1.0, deep)
    t.blobs(mix(mud, col, 0.45), 3, 0.10, 0.82, 0.90, 0.98, 0.045)
    t.hatch(0.06, 0.10, 0.94, 0.28, mix(light, (255, 250, 235), 0.22), 5, 0.10, -0.6, 1.2)
    t.hatch(0.06, 0.66, 0.94, 0.90, sh(deep, 0.72), 6, 0.11, -0.7, 1.3)
    t.hatch(0.12, 0.36, 0.88, 0.58, sh(col, 0.82), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.45), 2, 1.3)


def paint_tomato(t, col, rng, n_fruit):
    """Staked tomato foliage mass: 3 bands, leafy daubs, twigs, red fruit, hatching."""
    light = H("#7C9648")
    pale = mix(light, (196, 204, 128), 0.45)
    deep = H("#384820")
    fruit = H("#A6512A")
    fruit_l = mix(fruit, (232, 150, 106), 0.45)
    fruit_d = mix(fruit, (66, 28, 16), 0.55)
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, deep, 0.70))
    # foliage daubs
    for _ in range(48):
        u = rng.uniform(0.03, 0.97)
        v = rng.uniform(0.05, 0.95)
        r = rng.uniform(0.022, 0.048)
        t.ell(u, v, r * 1.4, r, mix(col, deep if rng.random() < 0.55 else light, rng.uniform(0.28, 0.62)))
    for _ in range(28):
        u = rng.uniform(0.04, 0.94)
        v = rng.uniform(0.08, 0.90)
        r = rng.uniform(0.018, 0.040)
        t.ell(u - 0.008, v - 0.012, r * 1.3, r * 0.85,
              mix(col, pale if rng.random() < 0.35 else light, rng.uniform(0.35, 0.65)))
    # dry twig lines
    for _ in range(6):
        u = rng.uniform(0.08, 0.82)
        v = rng.uniform(0.10, 0.82)
        t.line([(u, v), (u + rng.uniform(0.05, 0.12), v + rng.uniform(0.04, 0.10))],
               mix(col, (150, 132, 84), 0.55), 1.6)
    # tomatoes with calyx and highlight
    for _ in range(n_fruit):
        cu = rng.uniform(0.18, 0.82)
        cv = rng.uniform(0.26, 0.80)
        r = rng.uniform(0.055, 0.078)
        t.ell(cu, cv, r * 1.06, r * 1.06, fruit_d)
        t.ell(cu, cv, r * 0.92, r * 0.92, fruit)
        t.ell(cu - r * 0.30, cv - r * 0.32, r * 0.36, r * 0.34, fruit_l)
        t.ell(cu, cv - r * 0.94, r * 0.36, r * 0.16, deep)
    # top and bottom edge shading + hatching
    t.rect(0.0, 0.0, 1.0, 0.03, mix(col, light, 0.40))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.hatch(0.04, 0.05, 0.96, 0.28, mix(light, (240, 246, 200), 0.22), 7, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.68, 0.96, 0.95, sh(deep, 0.75), 10, 0.12, -0.7, 1.3)
    t.hatch(0.12, 0.36, 0.88, 0.62, sh(col, 0.80), 4, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.50), 4, 1.7)


def paint_greens(t, col, rng):
    """Leafy greens row: 3 bands, rosette daubs, pale frills, deep gaps, veins, hatching."""
    light = H("#7C9648")
    pale = H("#8C8F63")
    deep = mix(col, (24, 36, 18), 0.60)
    pale_l = mix(pale, (198, 200, 142), 0.45)
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, deep, 0.72))
    for _ in range(56):
        u = rng.uniform(0.03, 0.97)
        v = rng.uniform(0.05, 0.95)
        r = rng.uniform(0.020, 0.044)
        t.ell(u, v, r * 1.5, r, mix(col, deep if rng.random() < 0.50 else light, rng.uniform(0.28, 0.62)))
    for _ in range(30):
        u = rng.uniform(0.04, 0.94)
        v = rng.uniform(0.08, 0.90)
        r = rng.uniform(0.016, 0.036)
        c = pale_l if rng.random() < 0.45 else pale
        t.ell(u - 0.008, v - 0.012, r * 1.4, r * 0.85, mix(c, col, rng.uniform(0.15, 0.45)))
    # deep gaps between plants + pale leaf veins
    t.blobs(deep, 8, 0.06, 0.30, 0.94, 0.88, 0.030)
    for _ in range(10):
        u = rng.uniform(0.08, 0.86)
        v = rng.uniform(0.12, 0.82)
        t.line([(u, v), (u + rng.uniform(0.04, 0.09), v + rng.uniform(-0.05, 0.05))],
               mix(light, (220, 230, 170), 0.35), 1.4)
    t.rect(0.0, 0.0, 1.0, 0.03, mix(col, light, 0.40))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.hatch(0.04, 0.05, 0.96, 0.28, mix(light, (240, 246, 200), 0.22), 8, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.68, 0.96, 0.95, sh(deep, 0.75), 10, 0.12, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.62, sh(col, 0.80), 5, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.50), 4, 1.7)


def paint_herbs(t, col, rng):
    """Low herb row: 3 bands, small daubs, pale tips, deep shadow clumps, twigs, hatching."""
    light = H("#8C8F63")
    deep = H("#384820")
    pale = mix(light, (204, 204, 152), 0.45)
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, deep, 0.72))
    for _ in range(44):
        u = rng.uniform(0.03, 0.97)
        v = rng.uniform(0.06, 0.94)
        r = rng.uniform(0.018, 0.040)
        t.ell(u, v, r * 1.3, r, mix(col, deep if rng.random() < 0.52 else light, rng.uniform(0.28, 0.60)))
    for _ in range(22):
        u = rng.uniform(0.04, 0.94)
        v = rng.uniform(0.10, 0.90)
        r = rng.uniform(0.014, 0.030)
        t.ell(u - 0.008, v - 0.010, r * 1.3, r * 0.85, mix(col, pale, rng.uniform(0.30, 0.60)))
    for _ in range(6):
        u = rng.uniform(0.10, 0.82)
        v = rng.uniform(0.12, 0.82)
        t.line([(u, v), (u + rng.uniform(0.04, 0.10), v + rng.uniform(0.04, 0.09))],
               mix(col, (150, 132, 84), 0.50), 1.5)
    t.rect(0.0, 0.0, 1.0, 0.03, mix(col, light, 0.40))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.hatch(0.04, 0.05, 0.96, 0.28, mix(light, (238, 240, 196), 0.22), 7, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.68, 0.96, 0.95, sh(deep, 0.75), 9, 0.12, -0.7, 1.3)
    t.hatch(0.12, 0.36, 0.88, 0.62, sh(col, 0.80), 4, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.50), 4, 1.6)


def paint_can(t, col, rng):
    """Sage metal watering can body: 3 bands, facet seams, rolled rim, rust bloom, dents."""
    dark = H("#4E5434")
    light = mix(col, (206, 212, 164), 0.42)
    deep = mix(dark, (18, 24, 14), 0.55)
    rust = H("#A6512A")
    rust_l = H("#B15E3A")
    rust_d = H("#6E3520")
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, dark, 0.82))
    # vertical facet seams of the 10-sided body
    for k in range(5):
        uc = 0.10 + k * 0.20
        t.line([(uc, 0.07), (uc, 0.96)], mix(col, deep, 0.55), 2.0)
        t.line([(uc + 0.028, 0.07), (uc + 0.028, 0.96)], mix(col, light, 0.40), 1.3)
    # rolled top rim and dark base
    t.rect(0.0, 0.0, 1.0, 0.05, mix(col, light, 0.50))
    t.rect(0.0, 0.05, 1.0, 0.075, deep)
    t.line([(0.0, 0.075), (1.0, 0.075)], mix(col, light, 0.28), 1.2)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)
    # rust bloom: patches and streaks near the base seam and on the facets
    t.blobs(rust, 8, 0.08, 0.74, 0.92, 0.95, 0.045)
    t.blobs(rust_d, 6, 0.08, 0.83, 0.92, 0.96, 0.032)
    t.blobs(rust_l, 4, 0.10, 0.80, 0.90, 0.94, 0.026)
    t.blobs(mix(rust, col, 0.50), 5, 0.08, 0.30, 0.92, 0.72, 0.038)
    for _ in range(5):
        u = rng.uniform(0.10, 0.90)
        t.line([(u, rng.uniform(0.30, 0.55)), (u + rng.uniform(-0.03, 0.03), rng.uniform(0.70, 0.90))],
               rust_d, rng.uniform(1.6, 2.6))
    # dents and hatching
    for (du, dv) in ((0.30, 0.38), (0.70, 0.56)):
        t.ell(du, dv, 0.045, 0.050, mix(col, dark, 0.35))
        t.ell(du - 0.010, dv - 0.012, 0.030, 0.034, mix(col, light, 0.35))
    t.hatch(0.04, 0.08, 0.96, 0.28, mix(light, (250, 255, 230), 0.20), 7, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.66, 0.96, 0.94, sh(deep, 0.75), 10, 0.12, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.62, sh(col, 0.80), 4, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.48), 4, 1.7)


def paint_metal(t, col, rng):
    """Small sage metal part (spout / handle): 3 bands, seam lines, rust flecks, hatching."""
    dark = H("#4E5434")
    light = mix(col, (206, 212, 164), 0.42)
    deep = mix(dark, (18, 24, 14), 0.55)
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, dark, 0.82))
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.50))
    t.rect(0.0, 0.92, 1.0, 1.0, deep)
    for vv in (0.34, 0.62):
        t.line([(0.04, vv), (0.96, vv)], mix(col, deep, 0.50), 1.8)
        t.line([(0.04, vv + 0.05), (0.96, vv + 0.05)], mix(col, light, 0.35), 1.2)
    t.blobs(mix(H("#A6512A"), col, 0.45), 3, 0.12, 0.58, 0.88, 0.90, 0.050)
    t.hatch(0.06, 0.10, 0.94, 0.30, mix(light, (250, 255, 230), 0.22), 5, 0.10, -0.6, 1.2)
    t.hatch(0.06, 0.66, 0.94, 0.90, sh(deep, 0.75), 6, 0.11, -0.7, 1.3)
    t.hatch(0.12, 0.38, 0.88, 0.58, sh(col, 0.80), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.45), 3, 1.4)


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect, rng)
    t.vb = L.UV_BAND[name]
    if name.startswith("Frame"):
        paint_board(t, col, rng)
    elif name.startswith("Corner"):
        paint_post(t, col, rng)
    elif name == "Soil":
        paint_soil(t, col, rng)
    elif name.startswith("Stake"):
        paint_stake(t, col, rng)
    elif name == "Tomato_Plant_1":
        paint_tomato(t, col, rng, 4)
    elif name == "Tomato_Plant_2":
        paint_tomato(t, col, rng, 3)
    elif name == "Greens_Row":
        paint_greens(t, col, rng)
    elif name == "Herbs_Row":
        paint_herbs(t, col, rng)
    elif name == "Watering_Can_Body":
        paint_can(t, col, rng)
    elif name in ("Watering_Can_Spout", "Watering_Can_Handle"):
        paint_metal(t, col, rng)
    elif name.startswith("Watering_Can_Handle_Post"):
        paint_metal(t, col, rng)
    else:
        raise RuntimeError("no painter for " + name)


def main():
    global IMG
    rng = random.Random(0x6A4D3)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 22, len(rects)
    for name in sorted(rects):
        paint_tile(name, rects[name], rng)
    for _p in L.PARTS:
        _fb = L.UV_BAND[_p[0]]
        if _fb < 0.999:
            _filler(IMG, rects[_p[0]], _fb, H(_p[4]), _p[0])
    _lifted = lift_luma(IMG, 41)
    _px = IMG.load()
    _minl = min(0.299 * _px[_x, _y][0] + 0.587 * _px[_x, _y][1] + 0.114 * _px[_x, _y][2]
                for _x in range(L.ATLAS) for _y in range(L.ATLAS))
    print("LUMA_FLOOR lifted", _lifted, "min luma", round(_minl, 2))
    assert _minl >= 36.0, _minl

    IMG.save(OUT, optimize=True)
    print("ATLAS_DONE", OUT, IMG.size, "tiles", len(rects), "max_y", max(r[3] for r in rects.values()))


if __name__ == "__main__":
    main()
