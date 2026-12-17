"""# fixpass2-workbench-crafting-luma-floor-41
Hand-painted 1024 px atlas for workbench-crafting (system Python + PIL).

30 tiles: bench top, pegboard and skateboard 256 px; lamp shade, lower shelf,
parts bin and toolbox 192 px; apron and vise body 160 px; plans, rope and saw
128 px; hammer head, lamp base, legs, mug, toolbox handle and vise jaw 96 px;
hammer handle, lamp arm, peg posts, pliers, screwdriver, tape measure and
wrenches 64 px. Every tile gets 3 hard value bands, hatching and edge wear.
Palette from the spec: bench top #8B6B4A with #6A5040 grain, #907060 worn
edges and #A6512A rust stain; legs, apron, shelf and posts #6A5040 with
#43332A; pegboard #B98854 with #6A5040 frame and #43332A holes; steel tools
#56606A / #8B939C; handles #907060 and #C9AA56; saw #8B939C / #6B4630 /
#A6512A; vise #6B4630 / #56606A / #A6512A; work lamp #6E7048 / #4E5434 with
a #D6C3A3 / #C9AA56 warm lens and #56606A joints; mug and plans #D6C3A3
with #A8946F / #43332A lines; rope #B59E78 / #7C6A4E / #6B4630; toolbox
#6E7048 / #4E5434 / #A6512A / #C9AA56 latches; parts bin #8C7A64 / #6A5040
with a blank #D6C3A3 label; skateboard #8C7A64 deck, #43332A grip, #56606A
trucks, #B59E78 wheels, #A6512A rust. No readable text. Box UVs: axis-x
parts map u along the length and v = height (top to bottom, except top/shelf
faces where v = depth); axis-y parts map u across the face and v = height
top to bottom; the skateboard (axis z) maps u along z and v = height.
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
                   "workbench-crafting-paint.png")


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


def knot(t, cu, cv, r, dark, deep, light):
    t.ell(cu, cv, r * 1.2, r * 1.2, dark)
    t.ell(cu, cv, r * 0.55, r * 0.65, deep)
    t.line([(cu - r * 1.4, cv - r * 0.2), (cu - r * 0.7, cv), (cu - r * 1.2, cv + r * 0.4)], light, 1.2)


def nail(t, cu, cv, deep, light):
    t.ell(cu, cv, 0.020, 0.022, deep)
    t.ell(cu - 0.001, cv - 0.001, 0.009, 0.009, light)


# ------------------------------------------------------------ wood parts ----
def paint_bench_top(t, col, rng):
    grain = H("#6A5040")
    worn = H("#907060")
    rust = H("#A6512A")
    deep = mix(col, (30, 20, 12), 0.55)
    light = mix(col, worn, 0.55)
    dark = mix(col, grain, 0.60)
    bands_v(t, col, rng, light, dark)
    for _ in range(28):
        v = rng.uniform(0.10, 0.90)
        u0 = rng.uniform(0.0, 0.45)
        ln = rng.uniform(0.20, 0.46)
        c = mix(col, grain if rng.random() < 0.5 else worn, rng.uniform(0.25, 0.55))
        t.line([(u0, v), (u0 + ln * 0.5, v + rng.uniform(-0.025, 0.025)),
                (u0 + ln, v + rng.uniform(-0.02, 0.02))], c, rng.uniform(1.0, 2.2))
    # paint plank seams along the top
    for vv in (0.25, 0.50, 0.75):
        t.line([(0.02, vv), (0.98, vv)], deep, 2.2)
        t.line([(0.02, vv + 0.018), (0.98, vv + 0.018)], mix(col, worn, 0.38), 1.3)
    # worn front and back lips, chamfered ends
    t.rect(0.0, 0.0, 1.0, 0.045, mix(worn, (226, 196, 160), 0.30))
    t.rect(0.0, 0.955, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.018, 1.0, deep)
    t.rect(0.982, 0.0, 1.0, 1.0, deep)
    t.blobs(mix(worn, (226, 196, 160), 0.30), 8, 0.03, 0.006, 0.97, 0.055, 0.018)
    # rust stains and dark oil marks
    t.blobs(rust, 6, 0.10, 0.30, 0.90, 0.90, 0.040)
    t.blobs(mix(rust, grain, 0.40), 5, 0.12, 0.34, 0.88, 0.86, 0.030)
    t.blobs(deep, 4, 0.15, 0.20, 0.85, 0.80, 0.030)
    # knots, saw cuts, scratches
    for _ in range(3):
        knot(t, rng.uniform(0.10, 0.90), rng.uniform(0.16, 0.84), 0.026, dark, deep, worn)
    for _ in range(7):
        u = rng.uniform(0.08, 0.72)
        v = rng.uniform(0.12, 0.86)
        t.line([(u, v), (u + rng.uniform(0.05, 0.12), v + rng.uniform(-0.02, 0.02))], deep, 1.5)
    # hatching: light top band, dark bottom band, mid cross
    t.hatch(0.04, 0.06, 0.96, 0.30, mix(worn, (255, 250, 235), 0.22), 9, 0.12, -0.5, 1.35)
    t.hatch(0.04, 0.62, 0.96, 0.94, sh(deep, 0.72), 12, 0.13, -0.7, 1.35)
    t.hatch(0.08, 0.36, 0.92, 0.60, sh(col, 0.80), 6, 0.10, 0.75, 1.05)
    t.wear(mix(col, worn, 0.50), 6, 1.8)


def paint_leg(t, col, rng):
    dark = H("#43332A")
    light = mix(col, (160, 128, 96), 0.40)
    deep = mix(dark, (14, 10, 8), 0.45)
    mud = (92, 78, 56)
    bands_v(t, col, rng, light, mix(col, dark, 0.55))
    grain_h(t, col, light, dark, rng, 10)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.93, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], mix(col, light, 0.35), 1.2)
    t.blobs(mix(mud, col, 0.40), 4, 0.08, 0.84, 0.92, 0.98, 0.035)
    t.hatch(0.06, 0.08, 0.94, 0.28, mix(light, (240, 220, 190), 0.20), 5, 0.10, -0.6, 1.25)
    t.hatch(0.06, 0.66, 0.94, 0.92, deep, 7, 0.11, -0.7, 1.3)
    t.hatch(0.12, 0.36, 0.88, 0.60, sh(col, 0.80), 4, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.45), 3, 1.5)


def paint_apron(t, col, rng):
    dark = H("#43332A")
    light = mix(col, (170, 136, 100), 0.42)
    deep = mix(dark, (14, 10, 8), 0.45)
    cream = mix(col, (206, 190, 166), 0.50)
    bands_v(t, col, rng, light, mix(col, dark, 0.55))
    grain_h(t, col, light, dark, rng, 12)
    t.rect(0.0, 0.0, 0.025, 1.0, deep)
    t.rect(0.975, 0.0, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    for uu in (0.08, 0.30, 0.70, 0.92):
        nail(t, uu, 0.22, deep, cream)
        nail(t, uu, 0.78, deep, cream)
    t.hatch(0.06, 0.08, 0.94, 0.28, mix(light, (255, 250, 235), 0.20), 6, 0.10, -0.5, 1.25)
    t.hatch(0.06, 0.66, 0.94, 0.92, deep, 7, 0.11, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.60, sh(col, 0.80), 4, 0.09, 0.75, 1.0)
    t.wear(mix(col, light, 0.45), 3, 1.5)


def paint_shelf(t, col, rng):
    dark = H("#43332A")
    light = mix(col, (170, 136, 100), 0.42)
    deep = mix(dark, (14, 10, 8), 0.45)
    dust = (128, 110, 84)
    bands_v(t, col, rng, light, mix(col, dark, 0.58))
    grain_h(t, col, light, dark, rng, 16)
    t.rect(0.0, 0.0, 0.02, 1.0, deep)
    t.rect(0.98, 0.0, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 1.0, 0.04, light)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.blobs(dust, 8, 0.06, 0.14, 0.94, 0.86, 0.028)
    t.blobs(mix(dust, deep, 0.35), 5, 0.08, 0.70, 0.92, 0.92, 0.024)
    t.hatch(0.05, 0.06, 0.95, 0.28, mix(light, (255, 250, 235), 0.20), 7, 0.11, -0.5, 1.3)
    t.hatch(0.05, 0.66, 0.95, 0.93, deep, 9, 0.12, -0.7, 1.3)
    t.hatch(0.08, 0.36, 0.92, 0.60, sh(col, 0.80), 5, 0.10, 0.75, 1.0)
    t.wear(mix(col, light, 0.45), 4, 1.6)


def paint_pegpost(t, col, rng):
    dark = H("#43332A")
    light = mix(col, (170, 136, 100), 0.42)
    deep = mix(dark, (14, 10, 8), 0.45)
    bands_v(t, col, rng, light, mix(col, dark, 0.55))
    grain_h(t, col, light, dark, rng, 8)
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.04, 1.0, deep)
    t.rect(0.96, 0.0, 1.0, 1.0, deep)
    t.hatch(0.08, 0.08, 0.92, 0.28, mix(light, (255, 250, 235), 0.20), 4, 0.10, -0.6, 1.2)
    t.hatch(0.08, 0.66, 0.92, 0.92, deep, 6, 0.11, -0.7, 1.3)
    t.hatch(0.14, 0.38, 0.86, 0.58, sh(col, 0.80), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.45), 2, 1.3)


def paint_pegboard(t, col, rng):
    frame = H("#6A5040")
    hole = H("#43332A")
    light = mix(col, (236, 214, 170), 0.42)
    dark = mix(col, frame, 0.55)
    bands_v(t, col, rng, light, dark)
    # pegboard holes grid (paint only)
    for gy in range(6):
        cv = 0.14 + gy * (0.72 / 5.0)
        for gx in range(11):
            cu = 0.10 + gx * (0.80 / 10.0)
            hx, hy = t.P(cu, cv)
            t.d.ellipse([hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5], fill=hole)
            t.d.ellipse([hx - 0.5, hy - 0.5, hx + 0.5, hy + 0.5], fill=mix(col, light, 0.55))
    # wooden frame border
    t.rect(0.0, 0.0, 1.0, 0.055, frame)
    t.rect(0.0, 0.945, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 0.035, 1.0, frame)
    t.rect(0.965, 0.0, 1.0, 1.0, frame)
    t.line([(0.035, 0.055), (0.965, 0.055)], mix(frame, light, 0.40), 1.4)
    t.line([(0.035, 0.055), (0.035, 0.945)], mix(frame, light, 0.40), 1.4)
    t.line([(0.965, 0.055), (0.965, 0.945)], mix(frame, dark, 0.55), 1.4)
    for (nu, nv) in ((0.018, 0.028), (0.982, 0.028), (0.018, 0.972), (0.982, 0.972)):
        t.ell(nu, nv, 0.012, 0.016, hole)
        t.ell(nu - 0.004, nv - 0.004, 0.005, 0.006, mix(frame, light, 0.45))
    # hatching in the light top band, dark bottom band and mid wood
    t.hatch(0.05, 0.07, 0.95, 0.28, mix(light, (255, 250, 235), 0.22), 8, 0.11, -0.6, 1.3)
    t.hatch(0.05, 0.70, 0.95, 0.93, sh(dark, 0.72), 10, 0.12, -0.7, 1.3)
    t.hatch(0.08, 0.40, 0.92, 0.58, sh(col, 0.80), 5, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.50), 5, 1.7)


# ---------------------------------------------------------------- tools -----
def paint_hammer_head(t, col, rng):
    hi = H("#8B939C")
    deep = mix(col, (18, 24, 30), 0.58)
    light = mix(col, hi, 0.62)
    bands_v(t, col, rng, light, mix(col, deep, 0.80))
    for (u0, u1) in ((0.0, 0.07), (0.93, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, mix(hi, (230, 238, 242), 0.45))
    t.rect(0.07, 0.0, 0.10, 1.0, deep)
    t.rect(0.90, 0.0, 0.93, 1.0, deep)
    t.line([(0.50, 0.06), (0.50, 0.50)], deep, 2.6)
    t.line([(0.46, 0.06), (0.46, 0.44)], mix(hi, (255, 255, 255), 0.25), 1.2)
    t.hatch(0.14, 0.08, 0.44, 0.30, mix(hi, (240, 246, 250), 0.30), 4, 0.09, -0.6, 1.2)
    t.hatch(0.56, 0.66, 0.88, 0.92, deep, 5, 0.10, -0.7, 1.3)
    t.hatch(0.14, 0.66, 0.40, 0.90, sh(col, 0.78), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.50), 3, 1.4)


def paint_hammer_handle(t, col, rng):
    grain = H("#6A5040")
    light = mix(col, (232, 208, 172), 0.42)
    deep = mix(grain, (26, 18, 12), 0.55)
    bands_v(t, col, rng, light, mix(col, grain, 0.62))
    for _ in range(9):
        u = rng.uniform(0.12, 0.88)
        v0 = rng.uniform(0.02, 0.50)
        ln = rng.uniform(0.25, 0.45)
        t.line([(u, v0), (u + rng.uniform(-0.05, 0.05), v0 + ln)],
               mix(col, light if rng.random() < 0.45 else grain, rng.uniform(0.30, 0.60)), rng.uniform(1.2, 2.2))
    for k in range(4):
        vv = 0.54 + k * 0.10
        t.line([(0.06, vv), (0.94, vv + 0.012)], deep, 2.4)
        t.line([(0.06, vv + 0.04), (0.94, vv + 0.052)], mix(grain, col, 0.40), 1.4)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(light, (250, 236, 204), 0.30))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.hatch(0.08, 0.10, 0.92, 0.28, mix(light, (255, 250, 235), 0.20), 4, 0.10, -0.6, 1.2)
    t.hatch(0.08, 0.66, 0.92, 0.90, deep, 5, 0.11, -0.7, 1.3)
    t.hatch(0.14, 0.36, 0.86, 0.52, sh(col, 0.80), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.45), 2, 1.3)


def paint_wrench(t, col, rng):
    steel = H("#56606A")
    light = mix(col, (224, 232, 236), 0.44)
    deep = mix(steel, (18, 22, 28), 0.55)
    bands_v(t, col, rng, light, mix(col, steel, 0.80))
    t.ell(0.5, 0.055, 0.26, 0.040, deep)
    t.ell(0.5, 0.045, 0.12, 0.022, mix(col, light, 0.35))
    t.ell(0.5, 0.945, 0.26, 0.040, deep)
    t.ell(0.5, 0.955, 0.12, 0.022, mix(col, light, 0.35))
    t.ell(0.5, 0.50, 0.20, 0.030, deep)
    t.ell(0.5, 0.50, 0.15, 0.022, mix(col, light, 0.30))
    t.hatch(0.10, 0.14, 0.90, 0.30, mix(light, (255, 255, 255), 0.22), 4, 0.10, -0.6, 1.2)
    t.hatch(0.10, 0.68, 0.90, 0.86, deep, 5, 0.10, -0.7, 1.3)
    t.hatch(0.14, 0.38, 0.40, 0.58, sh(col, 0.80), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.48), 3, 1.4)


def paint_saw(t, col, rng):
    handle = H("#6B4630")
    rust = H("#A6512A")
    rust_d = H("#6E3520")
    hi = mix(col, (228, 236, 240), 0.42)
    deep = mix(col, (24, 30, 36), 0.60)
    bands_v(t, col, rng, hi, mix(col, deep, 0.70))
    # wooden handle at the top (v 0..0.30) with rivets
    t.rect(0.0, 0.0, 1.0, 0.30, handle)
    t.rect(0.0, 0.0, 1.0, 0.045, mix(handle, (226, 198, 160), 0.42))
    t.rect(0.0, 0.275, 1.0, 0.30, deep)
    for vv in (0.10, 0.18, 0.25):
        t.line([(0.06, vv), (0.94, vv + rng.uniform(-0.01, 0.01))], mix(handle, deep, 0.45), 1.5)
    for (ru, rv) in ((0.30, 0.16), (0.70, 0.16)):
        t.ell(ru, rv, 0.07, 0.035, deep)
        t.ell(ru - 0.015, rv - 0.010, 0.035, 0.018, hi)
    # blade: rust streaks creeping down from the handle
    for _ in range(6):
        u = rng.uniform(0.14, 0.84)
        t.line([(u, 0.31), (u + rng.uniform(-0.04, 0.04), rng.uniform(0.48, 0.80))],
               rust if rng.random() < 0.55 else rust_d, rng.uniform(1.8, 3.0))
    # teeth painted along the right blade edge
    for k in range(10):
        vv = 0.34 + k * 0.062
        t.line([(0.98, vv), (0.83, vv + 0.028)], deep, 1.8)
        t.line([(0.98, vv + 0.020), (0.84, vv + 0.012)], mix(hi, (255, 255, 255), 0.25), 1.2)
    t.blobs(rust, 5, 0.50, 0.62, 0.80, 0.95, 0.040)
    t.blobs(rust_d, 4, 0.52, 0.80, 0.78, 0.96, 0.028)
    t.hatch(0.08, 0.34, 0.50, 0.60, mix(hi, (255, 255, 255), 0.22), 5, 0.10, -0.6, 1.25)
    t.hatch(0.10, 0.72, 0.52, 0.94, deep, 6, 0.11, -0.7, 1.3)
    t.hatch(0.14, 0.56, 0.44, 0.76, sh(col, 0.80), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, hi, 0.48), 4, 1.6)


def paint_pliers(t, col, rng):
    grip = H("#A6512A")
    hi = H("#8B939C")
    deep = mix(col, (18, 22, 28), 0.60)
    light = mix(col, (200, 210, 214), 0.40)
    bands_v(t, col, rng, light, mix(col, deep, 0.75))
    # rust-red painted grips on the lower half
    for k in range(8):
        vv = 0.52 + k * 0.055
        t.line([(0.06, vv + 0.03), (0.94, vv)], grip, 2.6)
        t.line([(0.06, vv + 0.055), (0.94, vv + 0.025)], mix(grip, (60, 30, 18), 0.50), 1.6)
    # joint bolt and jaws
    t.ell(0.5, 0.40, 0.24, 0.075, deep)
    t.ell(0.5, 0.40, 0.14, 0.045, hi)
    t.line([(0.5, 0.06), (0.5, 0.34)], deep, 2.4)
    t.rect(0.0, 0.0, 1.0, 0.045, light)
    t.hatch(0.08, 0.08, 0.92, 0.24, mix(light, (255, 255, 255), 0.22), 4, 0.10, -0.6, 1.2)
    t.hatch(0.08, 0.70, 0.92, 0.94, deep, 5, 0.10, -0.7, 1.3)
    t.hatch(0.12, 0.46, 0.88, 0.62, sh(col, 0.78), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.45), 3, 1.4)


def paint_screwdriver(t, col, rng):
    shaft = H("#8B939C")
    hi = mix(col, (240, 224, 150), 0.42)
    handle_d = mix(col, (120, 90, 30), 0.50)
    steel_d = mix(shaft, (24, 30, 36), 0.60)
    light_s = mix(shaft, (228, 236, 240), 0.42)
    t.fill(jit(col, rng, 5))
    # handle (v 0..0.56): light top, base mid, dark shoulder
    t.poly([(0, 0), (1, 0), (1, 0.14), (0, 0.18)], hi)
    t.poly([(0, 0.42), (1, 0.38), (1, 0.56), (0, 0.56)], handle_d)
    # shaft (v 0.56..1.0): steel with light left, dark right
    t.rect(0.0, 0.56, 1.0, 1.0, shaft)
    t.poly([(0, 0.56), (0.34, 0.56), (0.34, 1.0), (0, 1.0)], light_s)
    t.poly([(0.66, 0.56), (1, 0.56), (1, 1.0), (0.66, 1.0)], steel_d)
    t.rect(0.0, 0.56, 1.0, 0.61, mix(shaft, (20, 24, 28), 0.50))
    for uu in (0.2, 0.4, 0.6, 0.8):
        t.line([(uu, 0.12), (uu, 0.46)], handle_d, 1.6)
    t.ell(0.5, 0.98, 0.28, 0.035, steel_d)
    t.hatch(0.06, 0.04, 0.94, 0.16, mix(hi, (255, 255, 240), 0.25), 5, 0.10, -0.6, 1.2)
    t.hatch(0.06, 0.86, 0.94, 0.96, steel_d, 6, 0.10, -0.7, 1.3)
    t.hatch(0.10, 0.60, 0.30, 0.84, mix(light_s, (255, 255, 255), 0.20), 4, 0.09, -0.6, 1.1)
    t.wear(mix(col, hi, 0.50), 2, 1.3)


def paint_tape_measure(t, col, rng):
    dark = H("#43332A")
    clip = H("#8B939C")
    hi = mix(col, (250, 236, 170), 0.42)
    bands_v(t, col, rng, hi, mix(col, (120, 96, 40), 0.60))
    t.rect(0.0, 0.38, 1.0, 0.56, dark)
    t.rect(0.0, 0.38, 1.0, 0.41, mix(dark, (90, 84, 76), 0.40))
    t.rect(0.38, 0.66, 0.62, 0.88, clip)
    t.rect(0.40, 0.68, 0.46, 0.86, mix(clip, (230, 236, 240), 0.45))
    t.rect(0.38, 0.66, 0.62, 0.70, mix(clip, (24, 28, 32), 0.50))
    t.hatch(0.08, 0.08, 0.92, 0.28, mix(hi, (255, 255, 240), 0.25), 4, 0.10, -0.6, 1.2)
    t.hatch(0.08, 0.68, 0.92, 0.94, dark, 5, 0.10, -0.7, 1.3)
    t.hatch(0.12, 0.44, 0.88, 0.58, sh(col, 0.78), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, hi, 0.48), 3, 1.4)


# ------------------------------------------------------- vise and lamp ------
def paint_vise_body(t, col, rng):
    steel = H("#56606A")
    rust = H("#A6512A")
    steel_l = mix(steel, (214, 220, 224), 0.42)
    deep = mix(col, (18, 12, 8), 0.55)
    light = mix(col, rust, 0.45)
    bands_v(t, col, rng, light, deep)
    # steel slide band across the middle
    t.rect(0.0, 0.42, 1.0, 0.62, steel)
    t.rect(0.0, 0.42, 1.0, 0.455, steel_l)
    t.rect(0.0, 0.585, 1.0, 0.62, mix(steel, (20, 26, 32), 0.55))
    t.hatch(0.08, 0.47, 0.92, 0.58, mix(steel, (20, 26, 32), 0.35), 5, 0.10, -0.65, 1.2)
    # rust bloom
    t.blobs(rust, 7, 0.08, 0.66, 0.92, 0.94, 0.050)
    t.blobs(mix(rust, col, 0.40), 5, 0.08, 0.10, 0.92, 0.36, 0.045)
    t.hatch(0.06, 0.06, 0.94, 0.30, mix(rust, (240, 170, 130), 0.35), 6, 0.10, -0.6, 1.25)
    t.hatch(0.06, 0.68, 0.94, 0.94, deep, 8, 0.11, -0.7, 1.3)
    t.wear(mix(col, light, 0.50), 4, 1.6)


def paint_vise_jaw(t, col, rng):
    hi = H("#8B939C")
    steel_d = mix(col, (18, 22, 28), 0.55)
    bands_v(t, col, rng, mix(col, hi, 0.62), steel_d)
    t.rect(0.0, 0.30, 1.0, 0.35, steel_d)
    t.line([(0.0, 0.35), (1.0, 0.35)], mix(col, hi, 0.45), 1.4)
    t.ell(0.5, 0.64, 0.22, 0.085, steel_d)
    t.ell(0.5, 0.64, 0.14, 0.050, hi)
    t.ell(0.5, 0.64, 0.06, 0.020, steel_d)
    for uu in (0.2, 0.35, 0.5, 0.65, 0.8):
        t.line([(uu, 0.04), (uu, 0.20)], steel_d, 1.6)
    t.hatch(0.08, 0.08, 0.92, 0.26, mix(hi, (255, 255, 255), 0.22), 4, 0.10, -0.6, 1.2)
    t.hatch(0.08, 0.74, 0.92, 0.94, steel_d, 5, 0.10, -0.7, 1.3)
    t.hatch(0.12, 0.42, 0.88, 0.56, sh(col, 0.78), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, hi, 0.48), 3, 1.4)


def paint_lamp_base(t, col, rng):
    dark = H("#4E5434")
    light = mix(col, (206, 212, 164), 0.42)
    deep = mix(dark, (18, 24, 14), 0.55)
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, dark, 0.82))
    t.rect(0.0, 0.0, 1.0, 0.14, mix(col, light, 0.40))
    t.rect(0.0, 0.86, 1.0, 1.0, deep)
    t.line([(0.0, 0.60), (1.0, 0.60)], mix(col, deep, 0.50), 1.8)
    t.line([(0.0, 0.635), (1.0, 0.635)], mix(col, light, 0.35), 1.2)
    t.ell(0.5, 0.44, 0.08, 0.05, deep)
    t.ell(0.47, 0.42, 0.035, 0.022, light)
    t.hatch(0.06, 0.16, 0.94, 0.30, mix(light, (250, 255, 230), 0.20), 5, 0.10, -0.6, 1.25)
    t.hatch(0.06, 0.66, 0.94, 0.92, deep, 6, 0.11, -0.7, 1.3)
    t.hatch(0.12, 0.36, 0.88, 0.58, sh(col, 0.80), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.48), 3, 1.4)


def paint_lamp_arm(t, col, rng):
    joint = H("#56606A")
    light = mix(col, (206, 212, 164), 0.42)
    dark = H("#4E5434")
    deep = mix(dark, (18, 24, 14), 0.55)
    joint_l = mix(joint, (214, 220, 224), 0.42)
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, dark, 0.82))
    t.rect(0.0, 0.40, 1.0, 0.60, joint)
    t.rect(0.0, 0.40, 1.0, 0.435, joint_l)
    t.rect(0.0, 0.565, 1.0, 0.60, mix(joint, (18, 22, 28), 0.55))
    t.ell(0.5, 0.50, 0.20, 0.070, mix(joint, (18, 22, 28), 0.55))
    t.ell(0.5, 0.50, 0.10, 0.035, joint_l)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, light, 0.42))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.hatch(0.08, 0.08, 0.92, 0.30, mix(light, (250, 255, 230), 0.20), 4, 0.10, -0.6, 1.2)
    t.hatch(0.08, 0.66, 0.92, 0.92, deep, 5, 0.11, -0.7, 1.3)
    t.hatch(0.14, 0.36, 0.86, 0.40, sh(col, 0.80), 2, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.48), 2, 1.3)


def paint_lamp_shade(t, col, rng):
    dark = H("#4E5434")
    light = mix(col, (206, 212, 164), 0.42)
    deep = mix(dark, (18, 24, 14), 0.55)
    lens = H("#D6C3A3")
    lens_w = H("#C9AA56")
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, dark, 0.82))
    for k in range(5):
        uc = 0.10 + k * 0.20
        t.line([(uc, 0.03), (uc, 0.78)], mix(col, deep, 0.55), 2.0)
        t.line([(uc + 0.028, 0.03), (uc + 0.028, 0.78)], mix(col, light, 0.40), 1.3)
    # warm lens band near the bottom rim (paint only, no emissive)
    t.rect(0.0, 0.78, 1.0, 0.90, lens_w)
    t.rect(0.0, 0.78, 1.0, 0.815, lens)
    t.rect(0.0, 0.87, 1.0, 0.90, mix(lens_w, (110, 84, 30), 0.50))
    t.rect(0.0, 0.90, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 1.0, 0.045, mix(col, light, 0.45))
    t.hatch(0.04, 0.05, 0.96, 0.28, mix(light, (250, 255, 230), 0.20), 7, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.60, 0.96, 0.78, sh(deep, 0.75), 6, 0.11, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.90, 0.58, sh(col, 0.80), 4, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.48), 4, 1.7)


# -------------------------------------------------- top and shelf items -----
def paint_mug(t, col, rng):
    rim = H("#56606A")
    rust = H("#A6512A")
    hi = mix(col, (250, 240, 216), 0.42)
    deep = mix(col, (60, 48, 34), 0.50)
    rim_l = mix(rim, (214, 220, 224), 0.42)
    bands_v(t, col, rng, hi, deep)
    t.rect(0.0, 0.0, 1.0, 0.12, rim)
    t.rect(0.0, 0.0, 1.0, 0.035, rim_l)
    t.line([(0.0, 0.12), (1.0, 0.12)], rim_l, 1.4)
    t.blobs(rust, 5, 0.10, 0.16, 0.90, 0.92, 0.040)
    t.blobs(mix(rust, (70, 30, 18), 0.40), 3, 0.12, 0.70, 0.88, 0.95, 0.030)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.hatch(0.06, 0.16, 0.94, 0.30, mix(hi, (255, 250, 235), 0.22), 5, 0.10, -0.6, 1.2)
    t.hatch(0.06, 0.68, 0.94, 0.92, deep, 6, 0.11, -0.7, 1.3)
    t.hatch(0.12, 0.38, 0.88, 0.56, mix(col, (170, 150, 120), 0.40), 3, 0.09, 0.8, 1.0)
    t.wear(hi, 2, 1.3)


def paint_plans(t, col, rng):
    shade = H("#A8946F")
    linec = H("#43332A")
    hi = mix(col, (250, 240, 216), 0.40)
    deep = mix(shade, (40, 30, 18), 0.45)
    bands_u(t, col, rng, hi, shade)
    t.rect(0.0, 0.0, 0.03, 1.0, deep)
    t.rect(0.97, 0.0, 1.0, 1.0, deep)
    # blank plan palette lines (no readable text or drawing)
    for k in range(4):
        vv = 0.28 + k * 0.15
        t.line([(0.10, vv), (rng.uniform(0.55, 0.88), vv + rng.uniform(-0.02, 0.02))], linec, 1.5)
        t.line([(0.12, vv + 0.06), (rng.uniform(0.45, 0.80), vv + 0.06 + rng.uniform(-0.02, 0.02))], shade, 1.4)
    t.rect(0.0, 0.0, 1.0, 0.05, hi)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.hatch(0.06, 0.08, 0.94, 0.26, mix(hi, (255, 250, 235), 0.20), 6, 0.10, -0.6, 1.2)
    t.hatch(0.06, 0.72, 0.94, 0.92, deep, 7, 0.11, -0.7, 1.3)
    t.wear(hi, 3, 1.4)


def paint_rope(t, col, rng):
    dark = H("#7C6A4E")
    deep = H("#6B4630")
    hi = mix(col, (236, 214, 170), 0.40)
    deep2 = mix(deep, (24, 16, 10), 0.45)
    bands_v(t, col, rng, mix(col, hi, 0.62), mix(col, dark, 0.78))
    for (r, w, c) in ((0.38, 4.5, deep), (0.30, 4.0, mix(dark, deep, 0.50)), (0.22, 4.0, dark),
                      (0.14, 3.6, mix(dark, deep, 0.50)), (0.06, 3.2, deep)):
        pts = [(0.5 + r * math.cos(2 * math.pi * j / 14), 0.5 + r * 0.80 * math.sin(2 * math.pi * j / 14))
               for j in range(15)]
        t.line(pts, c, w)
    for _ in range(26):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.choice((0.34, 0.26, 0.18, 0.10))
        cu = 0.5 + rr * math.cos(a)
        cv = 0.5 + rr * 0.80 * math.sin(a)
        t.line([(cu - 0.02, cv - 0.02), (cu + 0.02, cv + 0.02)], hi if rng.random() < 0.5 else deep2, 1.5)
    t.hatch(0.04, 0.05, 0.96, 0.24, mix(hi, (255, 250, 235), 0.20), 6, 0.10, -0.6, 1.2)
    t.hatch(0.04, 0.74, 0.96, 0.95, deep2, 7, 0.11, -0.7, 1.3)
    t.wear(mix(col, hi, 0.50), 3, 1.5)


def paint_toolbox(t, col, rng):
    dark = H("#4E5434")
    rust = H("#A6512A")
    rust_l = H("#B15E3A")
    rust_d = H("#6E3520")
    latch = H("#C9AA56")
    light = mix(col, (206, 212, 164), 0.42)
    deep = mix(dark, (18, 24, 14), 0.55)
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, dark, 0.82))
    # lid seam + latches
    t.line([(0.0, 0.34), (1.0, 0.34)], deep, 2.8)
    t.line([(0.0, 0.37), (1.0, 0.37)], mix(col, light, 0.42), 1.5)
    t.line([(0.0, 0.31), (1.0, 0.31)], deep, 1.6)
    for uu in (0.28, 0.72):
        t.rect(uu - 0.045, 0.30, uu + 0.045, 0.44, latch)
        t.rect(uu - 0.045, 0.30, uu + 0.045, 0.335, mix(latch, (250, 236, 170), 0.45))
        t.rect(uu - 0.045, 0.41, uu + 0.045, 0.44, mix(latch, (110, 88, 34), 0.50))
        t.ell(uu, 0.385, 0.018, 0.030, mix(latch, (70, 54, 20), 0.55))
    # rust bloom
    t.blobs(rust, 8, 0.08, 0.62, 0.92, 0.94, 0.045)
    t.blobs(rust_d, 5, 0.08, 0.78, 0.92, 0.96, 0.032)
    t.blobs(rust_l, 4, 0.10, 0.70, 0.90, 0.92, 0.026)
    t.blobs(mix(rust, col, 0.50), 4, 0.08, 0.08, 0.92, 0.28, 0.032)
    t.rect(0.0, 0.0, 1.0, 0.045, mix(col, light, 0.48))
    t.rect(0.0, 0.955, 1.0, 1.0, deep)
    t.hatch(0.04, 0.06, 0.96, 0.28, mix(light, (250, 255, 230), 0.20), 7, 0.11, -0.6, 1.3)
    t.hatch(0.04, 0.68, 0.96, 0.94, sh(deep, 0.75), 10, 0.12, -0.7, 1.3)
    t.hatch(0.10, 0.40, 0.90, 0.60, sh(col, 0.80), 4, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.48), 4, 1.7)


def paint_toolbox_handle(t, col, rng):
    light = mix(col, (214, 220, 224), 0.42)
    deep = mix(col, (18, 22, 28), 0.55)
    bands_v(t, col, rng, mix(col, light, 0.62), mix(col, deep, 0.78))
    t.rect(0.0, 0.0, 1.0, 0.10, light)
    t.rect(0.0, 0.92, 1.0, 1.0, deep)
    t.hatch(0.06, 0.12, 0.94, 0.30, mix(light, (255, 255, 255), 0.25), 5, 0.10, -0.6, 1.2)
    t.hatch(0.06, 0.66, 0.94, 0.90, deep, 6, 0.11, -0.7, 1.3)
    t.hatch(0.12, 0.38, 0.88, 0.58, sh(col, 0.82), 3, 0.09, 0.8, 1.0)
    t.wear(mix(col, light, 0.45), 3, 1.4)


def paint_parts_bin(t, col, rng):
    frame = H("#6A5040")
    label = H("#D6C3A3")
    hi = mix(col, (232, 208, 172), 0.38)
    dark = mix(col, frame, 0.58)
    deep = mix(frame, (26, 18, 12), 0.50)
    bands_v(t, col, rng, hi, dark)
    grain_h(t, col, hi, dark, rng, 14)
    # crate frame and slat gaps
    t.rect(0.0, 0.0, 1.0, 0.07, frame)
    t.rect(0.0, 0.93, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 0.05, 1.0, frame)
    t.rect(0.95, 0.0, 1.0, 1.0, frame)
    t.line([(0.0, 0.07), (1.0, 0.07)], mix(frame, hi, 0.35), 1.2)
    for vv in (0.30, 0.55, 0.80):
        t.line([(0.05, vv), (0.95, vv)], deep, 2.0)
        t.line([(0.05, vv + 0.025), (0.95, vv + 0.025)], hi, 1.2)
    # blank label (no text)
    t.rect(0.36, 0.34, 0.64, 0.50, label)
    t.rect(0.36, 0.34, 0.64, 0.365, mix(label, (250, 240, 216), 0.50))
    t.rect(0.36, 0.478, 0.64, 0.50, mix(label, (110, 96, 70), 0.50))
    t.ell(0.385, 0.37, 0.010, 0.012, deep)
    t.ell(0.615, 0.37, 0.010, 0.012, deep)
    for (nu, nv) in ((0.025, 0.035), (0.975, 0.035), (0.025, 0.965), (0.975, 0.965)):
        t.ell(nu, nv, 0.012, 0.016, deep)
        t.ell(nu - 0.004, nv - 0.004, 0.005, 0.006, hi)
    t.hatch(0.07, 0.09, 0.93, 0.27, mix(hi, (255, 250, 235), 0.20), 6, 0.10, -0.5, 1.2)
    t.hatch(0.07, 0.60, 0.93, 0.90, deep, 8, 0.11, -0.7, 1.3)
    t.hatch(0.10, 0.36, 0.30, 0.56, sh(col, 0.78), 4, 0.09, 0.75, 1.0)
    t.wear(hi, 4, 1.6)


def paint_skateboard(t, col, rng):
    grip = H("#43332A")
    trucks = H("#56606A")
    wheels = H("#B59E78")
    rust = H("#A6512A")
    hi = mix(col, (232, 208, 172), 0.38)
    deep = mix(col, (36, 26, 16), 0.55)
    tr_l = mix(trucks, (214, 220, 224), 0.40)
    tr_d = mix(trucks, (18, 22, 28), 0.55)
    bands_v(t, col, rng, hi, deep)
    # vertical deck grain (u along z, v = height)
    for _ in range(18):
        u = rng.uniform(0.08, 0.92)
        v0 = rng.uniform(0.02, 0.50)
        ln = rng.uniform(0.20, 0.45)
        t.line([(u, v0), (u + rng.uniform(-0.03, 0.03), v0 + ln)],
               mix(col, hi if rng.random() < 0.45 else deep, rng.uniform(0.30, 0.60)), rng.uniform(1.0, 2.0))
    # grip tape band down the middle of the deck (warm dark brown, not black)
    t.rect(0.26, 0.06, 0.74, 0.94, grip)
    for _ in range(18):
        u = rng.uniform(0.28, 0.72)
        v0 = rng.uniform(0.08, 0.55)
        ln = rng.uniform(0.15, 0.35)
        t.line([(u, v0), (u + rng.uniform(-0.02, 0.02), v0 + ln)], mix(grip, (88, 70, 54), rng.uniform(0.30, 0.60)), 1.4)
    t.line([(0.26, 0.06), (0.26, 0.94)], deep, 2.2)
    t.line([(0.74, 0.06), (0.74, 0.94)], deep, 2.2)
    # trucks near both deck ends
    for vv in (0.10, 0.80):
        t.rect(0.20, vv, 0.80, vv + 0.10, trucks)
        t.rect(0.20, vv, 0.80, vv + 0.028, tr_l)
        t.rect(0.20, vv + 0.075, 0.80, vv + 0.10, tr_d)
        t.hatch(0.24, vv + 0.035, 0.76, vv + 0.075, tr_d, 4, 0.09, -0.6, 1.1)
    # wheels: pale discs at the four truck corners
    for (wu, wv) in ((0.12, 0.15), (0.88, 0.15), (0.12, 0.85), (0.88, 0.85)):
        t.ell(wu, wv, 0.075, 0.045, deep)
        t.ell(wu, wv, 0.058, 0.034, wheels)
        t.ell(wu - 0.012, wv - 0.010, 0.022, 0.013, mix(wheels, (250, 240, 216), 0.45))
        t.ell(wu, wv, 0.020, 0.012, deep)
    # rust streaks + edge wear
    t.blobs(rust, 6, 0.28, 0.60, 0.86, 0.96, 0.035)
    t.blobs(mix(rust, (70, 30, 18), 0.40), 4, 0.30, 0.80, 0.84, 0.97, 0.026)
    t.rect(0.0, 0.0, 1.0, 0.035, mix(col, hi, 0.45))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.hatch(0.04, 0.05, 0.24, 0.30, mix(hi, (255, 250, 235), 0.20), 5, 0.10, -0.6, 1.2)
    t.hatch(0.04, 0.70, 0.24, 0.95, deep, 6, 0.11, -0.7, 1.3)
    t.hatch(0.76, 0.05, 0.96, 0.30, mix(hi, (255, 250, 235), 0.20), 5, 0.10, -0.6, 1.2)
    t.hatch(0.76, 0.70, 0.96, 0.95, deep, 6, 0.11, -0.7, 1.3)
    t.wear(hi, 4, 1.6)


D = {
    "Bench_Top": paint_bench_top, "Apron_Front": paint_apron, "Lower_Shelf": paint_shelf,
    "Pegboard": paint_pegboard, "Hammer_Head": paint_hammer_head, "Hammer_Handle": paint_hammer_handle,
    "Wrench_1": paint_wrench, "Wrench_2": paint_wrench, "Saw": paint_saw, "Pliers": paint_pliers,
    "Screwdriver": paint_screwdriver, "Tape_Measure": paint_tape_measure, "Vise_Body": paint_vise_body,
    "Vise_Jaw": paint_vise_jaw, "Lamp_Base": paint_lamp_base, "Lamp_Arm": paint_lamp_arm,
    "Lamp_Shade": paint_lamp_shade, "Mug": paint_mug, "Plans_Paper": paint_plans, "Rope_Coil": paint_rope,
    "Toolbox": paint_toolbox, "Toolbox_Handle": paint_toolbox_handle, "Parts_Bin": paint_parts_bin,
    "Skateboard": paint_skateboard, "Lamp_Joint": paint_lamp_arm,
}


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect, rng)
    t.vb = L.UV_BAND[name]
    if name.startswith("Leg_"):
        paint_leg(t, col, rng)
        return
    if name.startswith("Peg_Post"):
        paint_pegpost(t, col, rng)
        return
    fn = D.get(name)
    if fn is None:
        raise RuntimeError("no painter for " + name)
    fn(t, col, rng)


def main():
    global IMG
    rng = random.Random(0x8B3C1)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 31, len(rects)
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
