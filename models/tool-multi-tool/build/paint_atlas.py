"""Hand-painted 1024 px atlas for tool-multi-tool (system Python + PIL).

8 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark. Palette from the spec hexes: dark handles #2E2E2C with
#8C949C wear edges, steel #8C949C, blue-grey pivot #56606A, grey stack #6B6F6A.
Cylindrical tiles: u = along the part (0 = front / -Z end, 1 = +Z end),
v = around the section (v 0.5 = top face, 0/1 = bottom seam).
Box tiles: the whole tile shows on the top / end caps.
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/tool-multi-tool/build/ writes ../tool-multi-tool-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "tool-multi-tool-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def sh(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


def jit(c, rng, a=10):
    d = rng.randint(-a, a)
    return tuple(max(0, min(255, v + d + rng.randint(-3, 3))) for v in c)


class T:
    def __init__(self, dr, rect, rng):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = self.x1 - self.x0
        self.h = self.y1 - self.y0
        self.rng = rng
        self.k = self.w / 100.0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=1.5):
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

    def ring(self, cu, cv, r, w_px, c):
        x, y = self.P(cu, cv)
        rx, ry = r * self.w, r * self.h
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=c, width=max(1, int(round(w_px * self.k))))

    def hatch(self, u0, v0, u1, v1, c, n, length=0.16, ang=-0.7, w=1.4, jitter=0.25):
        rng = self.rng
        for _ in range(n):
            u = rng.uniform(u0, u1)
            v = rng.uniform(v0, v1)
            ln = length * rng.uniform(0.6, 1.3)
            a = ang + rng.uniform(-jitter, jitter)
            du, dv = math.cos(a) * ln, math.sin(a) * ln
            self.line([(u, v), (u + du, v + dv)], c, w)

    def wear(self, c, n=4, w=2.0):
        rng = self.rng
        for _ in range(n):
            u = rng.choice([0.05, 0.95, rng.uniform(0.06, 0.94)])
            v = rng.uniform(0.06, 0.94) if u in (0.05, 0.95) else rng.choice([0.06, 0.94])
            ln = rng.uniform(0.08, 0.22)
            self.line([(u, v), (u + rng.uniform(-0.05, 0.05), v + ln * rng.choice([-1, 1]))], c, w)

    def blobs(self, c, n, u0=0.05, v0=0.05, u1=0.95, v1=0.95, r=0.05):
        rng = self.rng
        for _ in range(n):
            self.ell(rng.uniform(u0, u1), rng.uniform(v0, v1), rng.uniform(r * 0.5, r * 1.4),
                     rng.uniform(r * 0.5, r * 1.4), c)


def cyl_bands(t, col, light, dark, rng, hatch_n=6, light_lo=0.36, light_hi=0.64,
              dark_lo=0.86, dark_hi=0.14, hi=0.5):
    """3 value bands for a cylindrical tile: light band along the top (v 0.36..0.64),
    dark band along the bottom (v 0.86..1 and 0..0.14, continuous across the seam)."""
    t.fill(jit(col, rng, 4))
    for _ in range(6):
        c = jit(mix(col, light if rng.random() < 0.5 else dark, 0.22), rng, 6)
        v = rng.uniform(0.18, 0.82)
        u = rng.uniform(0.0, 0.55)
        t.line([(u, v), (u + rng.uniform(0.22, 0.45), v + rng.uniform(-0.04, 0.04))], c, 3.0)
    j = rng.uniform(-0.025, 0.025)
    t.poly([(0, light_lo + j), (1, light_lo - j), (1, light_hi - j), (0, light_hi + j)], light)
    t.poly([(0, hi - 0.06), (1, hi - 0.06), (1, hi + 0.06), (0, hi + 0.06)],
           mix(light, (255, 246, 226), 0.30))
    t.hatch(0.03, light_lo + 0.02, 0.97, light_hi - 0.02, mix(light, (255, 255, 255), 0.25), 3, 0.12, -0.5, 1.5)
    t.poly([(0, dark_lo), (1, dark_lo - 0.02), (1, 1.0), (0, 1.0)], dark)
    t.poly([(0, 0.0), (1, 0.0), (1, dark_hi - 0.02), (0, dark_hi)], dark)
    t.hatch(0.03, dark_lo + 0.03, 0.97, 0.99, sh(dark, 0.72), hatch_n, 0.12, -0.7, 1.4)
    t.hatch(0.03, 0.01, 0.97, dark_hi - 0.03, sh(dark, 0.72), max(2, hatch_n // 2), 0.12, -0.7, 1.4)
    t.hatch(0.55, dark_lo + 0.04, 0.95, 0.98, mix(dark, light, 0.30), max(2, hatch_n // 2), 0.10, -0.6, 1.1)


PAINT_STYLE = {
    "Handle_L": "handle", "Handle_R": "handle",
    "Tool_Stack": "stack", "Plier_Pivot": "pivot",
    "Plier_Upper": "jaw_upper", "Plier_Lower": "jaw_lower",
    "Plier_Jaw_Tip": "jaw_tip", "Lanyard_Loop": "lanyard",
}


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    style = PAINT_STYLE.get(name, "steel")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    light = mix(col, (255, 246, 226), 0.32)
    dark = mix(col, (26, 20, 16), 0.42)
    deep = mix(col, (22, 16, 12), 0.62)
    steel = H("#8C949C")
    bright = H("#C8C2B4")
    rust = H("#8E3E22")
    cord = H("#6E4A2E")

    if style == "handle":
        # dark handle #2E2E2C with #8C949C wear edges; u 0 = z -0.015 (pivot end), u 1 = z 0.055
        top = mix(col, steel, 0.34)
        cyl_bands(t, col, top, sh(col, 0.52), rng, 7)
        # worn steel dashes along the top chamfer ridges (v 0.355 / 0.645)
        for vv in (0.355, 0.645):
            for k in range(9):
                u = 0.03 + k * 0.105 + rng.uniform(-0.02, 0.02)
                if rng.random() < 0.78:
                    ln = rng.uniform(0.05, 0.12)
                    t.line([(u, vv), (u + ln, vv + rng.uniform(-0.008, 0.008))], steel, 1.8)
                    t.line([(u + 0.01, vv - 0.012), (u + ln * 0.8, vv - 0.016)], mix(steel, bright, 0.45), 1.2)
        # end wear on both ends (worn edges in steel grey)
        t.blobs(steel, 6, 0.0, 0.30, 0.05, 0.70, 0.05)
        t.blobs(steel, 6, 0.95, 0.30, 1.0, 0.70, 0.05)
        t.blobs(mix(steel, bright, 0.35), 3, 0.01, 0.40, 0.04, 0.60, 0.03)
        t.blobs(mix(steel, bright, 0.35), 3, 0.96, 0.40, 0.99, 0.60, 0.03)
        # worn top patch + rust specks near the pivot end
        t.blobs(mix(col, steel, 0.55), 5, 0.10, 0.42, 0.24, 0.58, 0.04)
        t.blobs(rust, 4, 0.06, 0.60, 0.16, 0.80, 0.025)
        # fold grooves near both ends of the channel
        for uu in (0.20, 0.80):
            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.2)
            t.line([(uu + 0.018, 0.0), (uu + 0.018, 1.0)], mix(col, steel, 0.50), 1.3)
        if name == "Handle_L":
            # unique mark L: 3 raised grip bars on the top face + diamond stamp
            for vv in (0.44, 0.50, 0.56):
                t.line([(0.44, vv), (0.56, vv)], deep, 2.0)
                t.line([(0.44, vv - 0.016), (0.56, vv - 0.016)], mix(col, steel, 0.55), 1.2)
            t.poly([(0.33, 0.43), (0.36, 0.50), (0.33, 0.57), (0.30, 0.50)], deep)
            t.poly([(0.33, 0.462), (0.345, 0.50), (0.33, 0.538), (0.315, 0.50)], steel)
        else:
            # unique mark R: crosshatch knurl patch + ring stamp
            t.hatch(0.58, 0.43, 0.74, 0.57, deep, 10, 0.07, 0.75, 1.1, 0.08)
            t.hatch(0.58, 0.43, 0.74, 0.57, deep, 10, 0.07, -0.75, 1.1, 0.08)
            t.ring(0.30, 0.50, 0.075, 2.2, steel)
            t.ell(0.30, 0.50, 0.028, 0.04, deep)
            t.ell(0.295, 0.49, 0.014, 0.02, mix(steel, bright, 0.5))
        for _ in range(6):
            u = rng.uniform(0.08, 0.90)
            v = rng.uniform(0.30, 0.70)
            t.line([(u, v), (u + rng.uniform(0.04, 0.10), v + rng.uniform(-0.02, 0.02))],
                   mix(steel, bright, 0.3), 1.3)
        t.wear(mix(steel, bright, 0.35), 4, 1.7)
    elif style == "stack":
        # box tile: u = along z (0 = front z -0.010, 1 = back z 0.050), v = height (0 top .. 1 bottom)
        hi = mix(col, bright, 0.40)
        lo = mix(col, deep, 0.45)
        t.fill(jit(col, rng, 4))
        t.poly([(0, 0.0), (1, 0.0), (1, 0.33), (0, 0.35)], hi)
        t.poly([(0, 0.66), (1, 0.64), (1, 1.0), (0, 1.0)], lo)
        # layer separation lines between the stacked folded tools
        for vv in (0.345, 0.655):
            t.line([(0.0, vv), (1.0, vv)], deep, 2.4)
            t.line([(0.0, vv + 0.028), (1.0, vv + 0.028)], mix(col, hi, 0.5), 1.2)
        # hatching in all three bands
        t.hatch(0.03, 0.04, 0.97, 0.30, mix(hi, (255, 255, 255), 0.3), 5, 0.10, -0.4, 1.4)
        t.hatch(0.03, 0.39, 0.97, 0.61, mix(col, deep, 0.45), 6, 0.12, -0.7, 1.3)
        t.hatch(0.03, 0.70, 0.97, 0.97, sh(lo, 0.70), 7, 0.12, -0.7, 1.4)
        # fold ends of the layered tools (unique marks)
        for uu in (0.58, 0.80):
            t.line([(uu, 0.04), (uu, 0.96)], deep, 2.2)
            t.line([(uu + 0.02, 0.04), (uu + 0.02, 0.96)], mix(col, bright, 0.5), 1.3)
        # nail nick on the top layer
        t.ell(0.30, 0.17, 0.05, 0.055, deep)
        t.ell(0.29, 0.155, 0.035, 0.035, mix(col, hi, 0.65))
        # worn edges + scratches
        t.blobs(mix(col, bright, 0.55), 4, 0.0, 0.05, 0.04, 0.95, 0.03)
        t.blobs(mix(col, bright, 0.55), 3, 0.96, 0.05, 1.0, 0.95, 0.03)
        t.blobs(hi, 4, 0.10, 0.05, 0.52, 0.28, 0.035)
        for _ in range(5):
            u = rng.uniform(0.08, 0.90)
            v = rng.uniform(0.10, 0.90)
            t.line([(u, v), (u + rng.uniform(0.05, 0.12), v + rng.uniform(-0.02, 0.02))],
                   mix(col, bright, 0.45), 1.3)
        t.wear(mix(col, bright, 0.45), 4, 1.7)
    elif style == "pivot":
        # box tile: the whole tile shows on the octagonal top cap; blue-grey steel #56606A
        hi = mix(col, steel, 0.50)
        lo = mix(col, deep, 0.42)
        t.fill(jit(col, rng, 4))
        t.poly([(0, 0.0), (1, 0.0), (1, 0.31), (0, 0.34)], hi)
        t.poly([(0, 0.67), (1, 0.64), (1, 1.0), (0, 1.0)], lo)
        t.hatch(0.06, 0.05, 0.94, 0.28, mix(hi, (255, 255, 255), 0.30), 6, 0.10, -0.5, 1.4)
        t.hatch(0.06, 0.72, 0.94, 0.95, sh(lo, 0.70), 7, 0.10, -0.7, 1.4)
        t.hatch(0.08, 0.40, 0.92, 0.60, mix(col, deep, 0.50), 5, 0.10, -0.7, 1.3)
        # worn octagonal rim outline
        octo = [(0.25, 0.05), (0.75, 0.05), (0.95, 0.25), (0.95, 0.75),
                (0.75, 0.95), (0.25, 0.95), (0.05, 0.75), (0.05, 0.25)]
        for i in range(len(octo)):
            a = octo[i]
            b = octo[(i + 1) % len(octo)]
            t.line([a, b], deep, 3.4)
            t.line([a, b], steel, 1.7)
        for (bu, bv) in ((0.25, 0.05), (0.76, 0.055), (0.945, 0.48), (0.62, 0.945),
                         (0.055, 0.62), (0.12, 0.30)):
            t.ell(bu, bv, 0.035, 0.04, mix(steel, bright, 0.45))
        # concentric ring + hex bolt socket (unique mark)
        t.ring(0.50, 0.50, 0.30, 2.0, mix(steel, bright, 0.25))
        t.ring(0.50, 0.50, 0.27, 1.4, deep)
        t.ell(0.50, 0.50, 0.17, 0.20, deep)
        hexpts = [(0.50 + 0.095 * math.cos(math.radians(60 * k + 30)),
                   0.50 + 0.115 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
        t.poly(hexpts, sh(deep, 0.55))
        t.line([hexpts[3], hexpts[4]], mix(steel, bright, 0.4), 1.3)
        t.line([(0.355, 0.37), (0.43, 0.305)], mix(hi, (255, 255, 255), 0.4), 1.7)
        # radial ticks at the four diagonals
        for ang in (45, 135, 225, 315):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            t.line([(0.50 + 0.34 * ca, 0.50 + 0.38 * sa), (0.50 + 0.40 * ca, 0.50 + 0.45 * sa)], deep, 1.8)
        for _ in range(4):
            u = rng.uniform(0.12, 0.88)
            v = rng.uniform(0.12, 0.88)
            t.line([(u, v), (u + rng.uniform(0.04, 0.09), v + rng.uniform(-0.02, 0.02))],
                   mix(col, steel, 0.6), 1.3)
        t.wear(mix(steel, bright, 0.3), 4, 1.6)
    elif style in ("jaw_upper", "jaw_lower"):
        # u 0 = z -0.055 (tip front), u 1 = z -0.015 (pivot back); v 0.5 = top face; steel #8C949C
        upper = style == "jaw_upper"
        hi = mix(col, (250, 244, 230), 0.50)
        lo = mix(col, deep, 0.46)
        cyl_bands(t, col, hi, lo, rng, 5)
        # serration teeth across the top face front (biting edge)
        n = 8 if upper else 5
        for k in range(n):
            uu = 0.04 + k * (0.24 / n)
            t.line([(uu, 0.44), (uu, 0.56)], deep, 2.0)
            t.line([(uu + 0.017, 0.44), (uu + 0.017, 0.56)], mix(hi, (255, 255, 255), 0.35), 1.1)
        # dark mouth line at the very front
        t.line([(0.012, 0.42), (0.012, 0.58)], deep, 2.2)
        # jaw spine groove along the top face
        t.line([(0.32, 0.50), (0.96, 0.50)], deep, 1.8)
        t.line([(0.32, 0.48), (0.96, 0.48)], mix(hi, (255, 255, 255), 0.30), 1.1)
        if upper:
            # unique mark upper: stamped triangle
            t.poly([(0.60, 0.56), (0.66, 0.56), (0.63, 0.46)], deep)
            t.poly([(0.615, 0.543), (0.645, 0.543), (0.63, 0.49)], mix(hi, (255, 255, 255), 0.45))
        else:
            # unique mark lower: wire-cutter hole + rust specks
            t.ell(0.42, 0.50, 0.045, 0.06, deep)
            t.ring(0.42, 0.50, 0.075, 1.8, mix(hi, (255, 255, 255), 0.30))
            t.blobs(rust, 4, 0.78, 0.57, 0.93, 0.67, 0.02)
        # worn bright ridge lines top chamfers + front tip wear + worn top patch
        for vv in (0.365, 0.635):
            for k in range(6):
                u = rng.uniform(0.03, 0.55)
                ln = rng.uniform(0.06, 0.14)
                t.line([(u, vv), (u + ln, vv)], mix(steel, bright, 0.5), 1.6)
        t.blobs(mix(hi, (255, 255, 255), 0.30), 5, 0.0, 0.36, 0.04, 0.64, 0.04)
        t.blobs(mix(col, steel, 0.40), 4, 0.40, 0.42, 0.90, 0.58, 0.04)
        for _ in range(5):
            u = rng.uniform(0.08, 0.90)
            v = rng.uniform(0.12, 0.86)
            t.line([(u, v), (u + rng.uniform(0.04, 0.10), v + rng.uniform(-0.02, 0.02))],
                   mix(hi, (255, 255, 255), 0.3), 1.3)
        t.wear(mix(hi, (255, 255, 255), 0.3), 4, 1.6)
    elif style == "jaw_tip":
        # u 0 = z -0.055 (front edge), u 1 = z -0.043 (back, inside the jaws); v 0.5 = top
        hi = mix(col, (250, 244, 230), 0.52)
        lo = mix(col, deep, 0.46)
        cyl_bands(t, col, hi, lo, rng, 5)
        # jaw split seam along the top face centre
        t.line([(0.0, 0.50), (0.45, 0.50)], deep, 2.4)
        t.line([(0.0, 0.52), (0.45, 0.52)], mix(hi, (255, 255, 255), 0.35), 1.1)
        # biting teeth: chevrons either side of the seam (unique mark)
        for k in range(7):
            uu = 0.035 + k * 0.058
            t.line([(uu, 0.435), (uu + 0.025, 0.50)], deep, 1.8)
            t.line([(uu, 0.565), (uu + 0.025, 0.50)], deep, 1.8)
        # inner shank (u > 0.45) tucked into the jaws: slightly darker
        back = mix(col, deep, 0.18)
        t.poly([(0.50, 0.0), (1.0, 0.0), (1.0, 1.0), (0.50, 1.0)], back)
        t.line([(0.45, 0.0), (0.45, 1.0)], deep, 2.0)
        t.line([(0.475, 0.06), (0.475, 0.94)], mix(hi, (255, 255, 255), 0.3), 1.2)
        t.hatch(0.52, 0.40, 0.97, 0.60, mix(col, deep, 0.55), 5, 0.10, -0.6, 1.3)
        # worn front edge + bright ridge blobs
        t.blobs(mix(hi, (255, 255, 255), 0.35), 5, 0.0, 0.38, 0.035, 0.62, 0.04)
        t.blobs(mix(col, steel, 0.45), 4, 0.52, 0.42, 0.90, 0.58, 0.04)
    elif style == "lanyard":
        # u 0 = z 0.043 (front, between the handles), u 1 = z 0.055 (tail end cap); v 0.5 = top
        hi = mix(col, (250, 244, 230), 0.50)
        lo = mix(col, deep, 0.46)
        cyl_bands(t, col, hi, lo, rng, 5)
        # worn end edges (both faces of the lug)
        t.blobs(mix(col, bright, 0.45), 6, 0.0, 0.20, 0.045, 0.80, 0.045)
        t.blobs(mix(col, bright, 0.45), 6, 0.955, 0.20, 1.0, 0.80, 0.045)
        # eyelet: worn steel rim + dark hole (unique mark, shows on the tail end cap)
        t.ring(0.50, 0.50, 0.285, 4.2, deep)
        t.ring(0.50, 0.50, 0.27, 2.6, mix(steel, bright, 0.40))
        t.ell(0.50, 0.50, 0.155, 0.195, deep)
        t.line([(0.40, 0.36), (0.50, 0.33), (0.59, 0.36)], mix(deep, steel, 0.30), 1.8)
        t.line([(0.42, 0.63), (0.52, 0.66)], mix(deep, steel, 0.22), 1.4)
        # lanyard cord stub through the hole (leather brown)
        t.line([(0.50, 0.50), (0.62, 0.40), (0.70, 0.30)], cord, 3.4)
        t.line([(0.50, 0.50), (0.62, 0.40), (0.70, 0.30)], mix(cord, (200, 160, 110), 0.35), 1.2)
        t.ell(0.715, 0.285, 0.032, 0.038, mix(cord, deep, 0.45))
        # bright glints on the rim, scratches, hatching
        t.ell(0.36, 0.28, 0.022, 0.028, mix(bright, (255, 250, 240), 0.5))
        t.ell(0.66, 0.72, 0.018, 0.024, mix(bright, (255, 250, 240), 0.4))
        for _ in range(4):
            u = rng.uniform(0.08, 0.92)
            v = rng.choice([rng.uniform(0.08, 0.26), rng.uniform(0.74, 0.92)])
            t.line([(u, v), (u + rng.uniform(0.05, 0.11), v + rng.uniform(-0.02, 0.02))],
                   mix(col, bright, 0.45), 1.4)
        t.wear(mix(col, bright, 0.4), 4, 1.6)
    else:
        cyl_bands(t, col, light, dark, rng, 5)
        t.wear(light, 3, 2.0)


def main():
    global IMG
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), H("#4A443C"))
    dr = ImageDraw.Draw(IMG)
    rng0 = random.Random(31)
    for _ in range(260):
        x, y = rng0.randint(0, 1023), rng0.randint(0, 1023)
        c = jit(H("#4A443C"), rng0, 10)
        dr.line([(x, y), (x + rng0.randint(-40, 40), y + rng0.randint(-14, 14))], fill=c,
                width=rng0.randint(2, 5))
    rects = L.tile_rects()
    for i, p in enumerate(L.PARTS):
        paint_tile(p[0], rects[p[0]], random.Random(4000 + i * 47))
    IMG.save(OUT, "PNG", optimize=True)
    print("ATLAS", OUT, IMG.size, os.path.getsize(OUT), "bytes, tiles", len(rects),
          "max_y", max(v[3] for v in rects.values()))


if __name__ == "__main__":
    main()
