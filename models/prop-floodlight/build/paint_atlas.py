"""Hand-painted 1024 px atlas for prop-floodlight (system Python + PIL).

21 tiles, one per part. Every tile gets 3 hard value bands, hatching and edge
wear. Palette from the spec hexes: wet asphalt #3A4448 (base, gussets, cap,
yokes, visors), steel #56606A (bolts, lower mast, conduit box), #6B6F6A upper
mast, weathered wood #8C7A64 lamp cases with rust #A6512A paint, #2E2E2C cable,
warm lens #F5D9A0 paint only (not emissive). Wrapped tiles (masts, collar,
cable): u along the axis 0..1, v around the section once (UV v2). Box tiles
use the fit band: the L x B face fills v 0..UV_BAND, thin sides v 0..C/L, end
caps the bottom-left block; filler below the band. Luma floor 40 on every px.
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
                   "prop-floodlight-paint.png")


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

    def frame(self, u0, v0, u1, v1, c, w=1.6):
        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], c, w)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.h * self.vb, x + ru * self.w, y + rv * self.h * self.vb], fill=c)

    def ring(self, cu, cv, r, w_px, c):
        x, y = self.P(cu, cv)
        rx, ry = r * self.w, r * self.h * self.vb
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=c, width=max(1, int(round(w_px * self.k))))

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




def lift_luma(img, floor=40):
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

def cyl_bands(t, col, rng, light=None, dark=None, hatch_n=5):
    """3 value bands for a wrapped (axis, section) tile: light band at v 0.36..0.64
    (the side facing the viewer), dark seam at v 0..0.14 and 0.84..1."""
    light = light or mix(col, (255, 246, 226), 0.32)
    dark = dark or mix(col, (26, 20, 16), 0.42)
    t.fill(jit(col, rng, 4))
    for _ in range(5):
        c = jit(mix(col, light if rng.random() < 0.5 else dark, 0.22), rng, 6)
        v = rng.uniform(0.20, 0.80)
        u = rng.uniform(0.0, 0.55)
        t.line([(u, v), (u + rng.uniform(0.2, 0.4), v + rng.uniform(-0.03, 0.03))], c, 2.6)
    j = rng.uniform(-0.02, 0.02)
    t.poly([(0, 0.36 + j), (1, 0.36 - j), (1, 0.64 - j), (0, 0.64 + j)], light)
    t.poly([(0, 0.44), (1, 0.44), (1, 0.56), (0, 0.56)], mix(light, (255, 246, 226), 0.3))
    t.hatch(0.03, 0.39, 0.97, 0.61, mix(light, (255, 255, 255), 0.25), 3, 0.12, -0.5, 1.4)
    t.poly([(0, 0.86), (1, 0.84), (1, 1.0), (0, 1.0)], dark)
    t.poly([(0, 0.0), (1, 0.0), (1, 0.12), (0, 0.14)], dark)
    t.hatch(0.03, 0.88, 0.97, 1.0, sh(dark, 0.72), hatch_n, 0.12, -0.7, 1.3)
    t.hatch(0.03, 0.0, 0.97, 0.11, sh(dark, 0.72), max(2, hatch_n // 2), 0.12, -0.7, 1.3)


def box_bands(t, col, rng, light=None, dark=None, hatch_n=10):
    """3 value bands for a box-projected tile: light top, base mid, dark bottom + hatching."""
    light = light or mix(col, (255, 246, 226), 0.32)
    dark = dark or mix(col, (26, 20, 16), 0.42)
    t.fill(jit(col, rng, 4))
    for _ in range(8):
        c = jit(mix(col, light if rng.random() < 0.5 else dark, 0.22), rng, 6)
        u = rng.uniform(0.0, 0.75)
        v = rng.uniform(0.05, 0.95)
        t.line([(u, v), (u + rng.uniform(0.15, 0.3), v + rng.uniform(-0.02, 0.02))], c, 2.4)
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    t.hatch(0.04, 0.05, 0.96, 0.27, mix(light, (255, 255, 255), 0.25), hatch_n // 2, 0.13, -0.6, 1.3)
    t.hatch(0.04, 0.70, 0.96, 0.96, sh(dark, 0.72), hatch_n, 0.13, -0.7, 1.3)
    t.hatch(0.04, 0.38, 0.96, 0.60, sh(col, 0.80), max(3, hatch_n // 3), 0.10, 0.8, 1.0)


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    t.vb = L.UV_BAND[name]
    light = mix(col, (255, 246, 226), 0.34)
    dark = mix(col, (26, 20, 16), 0.44)
    deep = mix(col, (22, 16, 12), 0.64)
    rust = H("#A6512A")
    rust_d = H("#7A3A1E")
    cream = H("#E8DFC8")
    sage = H("#8A9B8B")
    steel = H("#56606A")

    if name == "Base_Plate":
        box_bands(t, col, rng, hatch_n=14)
        t.frame(0.04, 0.04, 0.96, 0.96, deep, 2.6)
        t.frame(0.08, 0.08, 0.92, 0.92, mix(col, light, 0.35), 1.2)
        for (cu, cv) in ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)):
            t.ell(cu, cv, 0.065, 0.065, deep)
            t.ring(cu, cv, 0.062, 2.2, steel)
            t.ell(cu, cv, 0.030, 0.030, mix(steel, light, 0.35))
            t.ell(cu - 0.010, cv - 0.010, 0.010, 0.010, mix(steel, cream, 0.55))
        t.line([(0.20, 0.50), (0.80, 0.50)], mix(col, deep, 0.45), 1.6)
        t.line([(0.50, 0.20), (0.50, 0.80)], mix(col, deep, 0.45), 1.6)
        t.blobs(mix(rust, col, 0.35), 6, 0.10, 0.55, 0.90, 0.95, 0.03)
        t.wear(mix(col, light, 0.45), 5, 2.0)
    elif name.startswith("Base_Bolt"):
        box_bands(t, col, rng, light=mix(col, cream, 0.40), hatch_n=6)
        t.frame(0.08, 0.08, 0.92, 0.92, deep, 2.4)
        t.ell(0.50, 0.50, 0.26, 0.26, mix(col, light, 0.30))
        t.ring(0.50, 0.50, 0.25, 2.0, deep)
        t.ell(0.50, 0.50, 0.11, 0.11, deep)
        t.ell(0.46, 0.46, 0.035, 0.035, mix(cream, col, 0.3))
        t.blobs(mix(rust, col, 0.3), 3, 0.15, 0.7, 0.85, 0.9, 0.03)
        t.wear(light, 3, 1.6)
    elif name.startswith("Gusset"):
        box_bands(t, col, rng, hatch_n=9)
        for u in (0.30, 0.50, 0.70):
            t.line([(u, 0.04), (u, 0.96)], mix(col, deep, 0.40), 2.0)
            t.line([(u + 0.035, 0.04), (u + 0.035, 0.96)], mix(col, light, 0.38), 1.2)
        for v in [0.10 + 0.08 * k for k in range(11)]:
            t.ell(0.09, v, 0.030, 0.024, mix(col, light, 0.30))
            t.ell(0.91, v, 0.030, 0.024, mix(col, light, 0.30))
            t.ell(0.09, v + 0.03, 0.026, 0.020, deep)
            t.ell(0.91, v + 0.03, 0.026, 0.020, deep)
        t.blobs(mix(rust, col, 0.25), 5, 0.12, 0.6, 0.88, 0.95, 0.035)
        t.wear(mix(col, light, 0.4), 4, 1.8)
    elif name == "Mast_Lower":
        cyl_bands(t, col, rng, light=mix(col, cream, 0.36), hatch_n=7)
        for uu, ww in ((0.03, 2.2), (0.50, 1.8), (0.965, 2.4)):
            t.line([(uu, 0.0), (uu, 1.0)], deep, ww)
            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(col, light, 0.35), 1.2)
        t.frame(0.18, 0.40, 0.30, 0.60, deep, 1.8)
        t.rect(0.19, 0.42, 0.29, 0.58, mix(col, light, 0.22))
        t.ell(0.24, 0.50, 0.018, 0.030, deep)
        for uu in (0.11, 0.27, 0.43, 0.59, 0.75, 0.91):
            t.ell(uu, 0.30, 0.016, 0.028, mix(col, light, 0.45))
            t.ell(uu, 0.70, 0.016, 0.028, deep)
        for _ in range(6):
            uu = rng.uniform(0.08, 0.90)
            vv = rng.uniform(0.65, 0.95)
            t.line([(uu, vv), (uu + rng.uniform(0.03, 0.08), vv + rng.uniform(0.02, 0.08))],
                   mix(rust, col, 0.30), 1.8)
        t.wear(mix(col, light, 0.45), 5, 1.8)
    elif name == "Mast_Upper":
        cyl_bands(t, col, rng, light=mix(col, cream, 0.42), dark=sh(col, 0.50), hatch_n=7)
        for uu in (0.04, 0.30, 0.62, 0.96):
            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.0)
            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(col, cream, 0.30), 1.2)
        for uu in (0.22, 0.54, 0.84):
            t.rect(uu, 0.42, uu + 0.045, 0.58, dark)
            t.rect(uu + 0.008, 0.44, uu + 0.020, 0.56, mix(col, light, 0.30))
            t.ell(uu + 0.022, 0.50, 0.014, 0.030, deep)
        t.blobs(mix(rust, col, 0.35), 5, 0.10, 0.65, 0.90, 0.95, 0.03)
        t.wear(mix(col, cream, 0.40), 5, 1.8)
    elif name == "Mast_Collar":
        cyl_bands(t, col, rng, hatch_n=5)
        for uu in (0.16, 0.80):
            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.4)
            t.line([(uu + 0.03, 0.0), (uu + 0.03, 1.0)], mix(col, light, 0.38), 1.4)
        for vv in (0.22, 0.50, 0.78):
            t.ell(0.48, vv, 0.030, 0.035, mix(col, light, 0.40))
            t.ell(0.50, vv + 0.025, 0.024, 0.028, deep)
        t.blobs(mix(rust, col, 0.30), 4, 0.10, 0.70, 0.90, 0.95, 0.03)
        t.wear(light, 4, 1.6)
    elif name == "Mast_Cap":
        box_bands(t, col, rng, hatch_n=8)
        t.poly([(0.0, 0.0), (1.0, 0.0), (0.78, 0.30), (0.22, 0.30)], mix(col, light, 0.45))
        t.rect(0.0, 0.30, 1.0, 0.38, deep)
        t.line([(0.22, 0.30), (0.0, 0.0)], mix(col, light, 0.55), 1.4)
        t.line([(0.78, 0.30), (1.0, 0.0)], mix(col, light, 0.55), 1.4)
        for uu in (0.30, 0.50, 0.70):
            t.line([(uu, 0.40), (uu + 0.02, 0.92)], mix(rust, col, 0.30), 1.8)
        t.wear(mix(col, light, 0.4), 4, 1.8)
    elif name == "Yoke_Bar":
        box_bands(t, col, rng, hatch_n=9)
        for uu in (0.05, 0.90):
            t.rect(uu, 0.0, uu + 0.05, 1.0, deep)
            t.line([(uu + 0.05, 0.0), (uu + 0.05, 1.0)], mix(col, light, 0.35), 1.4)
        for uu in (0.28, 0.68):
            t.ell(uu, 0.50, 0.022, 0.07, mix(col, light, 0.38))
            t.ell(uu + 0.012, 0.52, 0.018, 0.055, deep)
        t.blobs(mix(rust, col, 0.30), 5, 0.12, 0.62, 0.86, 0.92, 0.03)
        t.wear(light, 4, 1.6)
    elif name == "Yoke_Neck":
        box_bands(t, col, rng, hatch_n=6)
        t.rect(0.0, 0.10, 1.0, 0.18, deep)
        t.rect(0.0, 0.82, 1.0, 0.90, deep)
        t.rect(0.0, 0.18, 1.0, 0.22, mix(col, light, 0.38))
        for vv in (0.34, 0.50, 0.66):
            t.ell(0.26, vv, 0.05, 0.035, mix(col, light, 0.35))
            t.ell(0.74, vv, 0.05, 0.035, mix(col, light, 0.35))
        t.wear(light, 3, 1.6)
    elif name.startswith("Lamp_Case"):
        # weathered tan can with rust paint; axis-z tile maps the front face fully
        box_bands(t, col, rng, light=mix(col, cream, 0.36), dark=sh(col, 0.52), hatch_n=10)
        t.frame(0.05, 0.06, 0.95, 0.94, deep, 2.4)
        t.frame(0.09, 0.10, 0.91, 0.90, mix(col, light, 0.32), 1.2)
        for k in range(4):
            vv = 0.16 + k * 0.075
            t.rect(0.18, vv, 0.82, vv + 0.038, deep)
            t.rect(0.18, vv + 0.038, 0.82, vv + 0.050, mix(col, light, 0.30))
        t.blobs(rust, 9, 0.08, 0.66, 0.92, 0.93, 0.055)
        t.blobs(rust_d, 6, 0.10, 0.76, 0.90, 0.93, 0.035)
        for uu in (0.10, 0.90):
            t.line([(uu, 0.62), (uu + rng.uniform(-0.03, 0.03), 0.92)], rust, 2.6)
        for (cu, cv) in ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)):
            t.ell(cu, cv, 0.030, 0.045, mix(steel, light, 0.35))
            t.ell(cu + 0.008, cv + 0.012, 0.022, 0.032, deep)
        t.wear(mix(col, light, 0.5), 5, 1.8)
    elif name.startswith("Lamp_Lens"):
        # warm painted lens, NOT emissive: 3 warm value bands + rim + slats + glint
        warm_hi = mix(col, (250, 236, 208), 0.45)
        warm_mid = mix(col, (150, 120, 86), 0.22)
        warm_lo = mix(col, (84, 60, 42), 0.50)
        warm_deep = mix(col, (60, 42, 28), 0.68)
        t.fill(jit(warm_mid, rng, 4))
        t.rect(0.0, 0.0, 1.0, 0.20, warm_mid)
        t.poly([(0, 0.20), (1, 0.20), (1, 0.72), (0, 0.64)], warm_hi)
        t.rect(0.0, 0.84, 1.0, 1.0, warm_lo)
        t.poly([(0, 0.64), (1, 0.72), (1, 0.84), (0, 0.84)], mix(warm_hi, warm_mid, 0.5))
        for vv in (0.30, 0.44, 0.58):
            t.rect(0.12, vv, 0.88, vv + 0.022, mix(warm_lo, warm_deep, 0.6))
            t.rect(0.12, vv + 0.022, 0.88, vv + 0.034, mix(warm_hi, (255, 244, 220), 0.35))
        t.frame(0.07, 0.11, 0.93, 0.89, warm_deep, 2.6)
        t.frame(0.11, 0.15, 0.89, 0.85, mix(warm_lo, warm_deep, 0.5), 1.4)
        t.hatch(0.14, 0.22, 0.86, 0.60, mix(warm_hi, (255, 246, 226), 0.35), 6, 0.12, -0.5, 1.3)
        t.hatch(0.14, 0.74, 0.86, 0.84, warm_deep, 6, 0.12, -0.7, 1.3)
        t.line([(0.24, 0.28), (0.34, 0.22), (0.46, 0.20)], mix(warm_hi, (255, 244, 220), 0.5), 2.0)
        t.line([(0.28, 0.33), (0.38, 0.27)], mix(warm_hi, (255, 244, 220), 0.4), 1.4)
        t.blobs(mix(warm_lo, (110, 80, 54), 0.4), 5, 0.2, 0.25, 0.8, 0.8, 0.025)
    elif name.startswith("Lamp_Visor"):
        box_bands(t, col, rng, hatch_n=9)
        t.rect(0.0, 0.60, 1.0, 0.72, mix(col, sage, 0.35))
        t.rect(0.0, 0.92, 1.0, 1.0, deep)
        t.line([(0.0, 0.92), (1.0, 0.92)], mix(col, light, 0.42), 1.6)
        t.rect(0.0, 0.0, 0.06, 1.0, deep)
        t.line([(0.06, 0.0), (0.06, 1.0)], mix(col, light, 0.32), 1.2)
        t.blobs(rust, 5, 0.08, 0.80, 0.90, 0.94, 0.035)
        t.wear(mix(col, light, 0.45), 4, 1.8)
    elif name == "Cable":
        col = mix(col, steel, 0.35)
        cyl_bands(t, col, rng, light=mix(col, steel, 0.55), dark=sh(col, 0.74), hatch_n=5)
        for uu in (0.05, 0.34, 0.66, 0.95):
            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.2)
            t.line([(uu + 0.014, 0.0), (uu + 0.014, 1.0)], mix(col, steel, 0.55), 1.2)
        t.wear(mix(steel, cream, 0.30), 3, 1.4)
    elif name == "Conduit_Box":
        box_bands(t, col, rng, light=mix(col, cream, 0.36), hatch_n=9)
        t.frame(0.08, 0.10, 0.92, 0.90, deep, 2.4)
        t.rect(0.11, 0.13, 0.89, 0.87, mix(col, light, 0.18))
        t.frame(0.11, 0.13, 0.89, 0.87, mix(col, deep, 0.35), 1.2)
        for vv in (0.26, 0.74):
            t.rect(0.05, vv - 0.06, 0.13, vv + 0.06, mix(col, light, 0.34))
            t.line([(0.09, vv - 0.06), (0.09, vv + 0.06)], deep, 1.4)
        t.ell(0.76, 0.50, 0.055, 0.085, deep)
        t.ell(0.76, 0.50, 0.036, 0.058, mix(col, light, 0.38))
        for vv in (0.035, 0.965):
            t.ell(0.50, vv, 0.15, 0.035, deep)
            t.ell(0.50, vv, 0.10, 0.022, mix(col, light, 0.30))
        for vv in (0.20, 0.34, 0.48):
            t.ell(0.19, vv, 0.018, 0.028, mix(col, light, 0.42))
            t.ell(0.85, vv, 0.018, 0.028, deep)
        t.blobs(mix(rust, col, 0.25), 5, 0.14, 0.68, 0.86, 0.92, 0.035)
        t.wear(mix(col, light, 0.5), 4, 1.6)
    else:
        box_bands(t, col, rng)
        t.wear(light, 3, 1.8)


def main():
    global IMG
    rng = random.Random(0xF100D)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (58, 68, 72))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 21, len(rects)
    for p in L.PARTS:
        paint_tile(p[0], rects[p[0]], random.Random(rng.randrange(1 << 30)))
    for _p in L.PARTS:
        _fb = L.UV_BAND[_p[0]]
        if _fb < 0.999:
            _filler(IMG, rects[_p[0]], _fb, H(_p[4]), _p[0])
    _lifted = lift_luma(IMG, 40)
    _px = IMG.load()
    _minl = min(0.299 * _px[_x, _y][0] + 0.587 * _px[_x, _y][1] + 0.114 * _px[_x, _y][2]
                for _x in range(L.ATLAS) for _y in range(L.ATLAS))
    print("LUMA_FLOOR lifted", _lifted, "min luma", round(_minl, 2))
    assert _minl >= 36.0, _minl

    IMG.save(OUT, "PNG")
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles")


if __name__ == "__main__":
    main()

