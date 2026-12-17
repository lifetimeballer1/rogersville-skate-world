"""Hand-painted 1024 px atlas for weapon-rifle (system Python + PIL).

16 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark; worn wood / dark steel / black polymer palette from the spec
hexes. Cylindrical tiles: u = along the part (0 = -Z end for axis z, -X end for
the bolt handle), v = around the section (v 0.5 = top, 0/1 = bottom seam).
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/weapon-rifle/build/ writes ../weapon-rifle-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "weapon-rifle-paint.png")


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
    "Butt_Stock": "stock", "Buttplate": "buttplate", "Stock_Wrist": "wrist",
    "Fore_End": "foreend", "Fore_End_Cap": "forecap", "Receiver": "receiver",
    "Trigger_Guard": "guard", "Magazine": "magazine", "Bolt_Handle": "bolt",
    "Barrel": "barrel", "Muzzle": "muzzle", "Scope_Tube": "scope",
    "Scope_Bell": "scopebell", "Scope_Mount_A": "mount", "Scope_Mount_B": "mount",
    "Sling_Swivel": "swivel",
}


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    style = PAINT_STYLE.get(name, "steel")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    light = mix(col, (255, 246, 226), 0.34)
    dark = mix(col, (26, 20, 16), 0.42)
    deep = mix(col, (22, 16, 12), 0.62)
    rust = H("#8E3E22")
    rustp = H("#A6512A")
    bright = H("#C8C2B4")
    steel_hi = H("#8C949C")
    cream = H("#C8B48A")
    grey = H("#6B6F6A")
    night = H("#1E2A32")

    def wood_grain(n=14, knots=()):
        cyl_bands(t, col, light, dark, rng, 6)
        for _ in range(n):
            v0 = rng.uniform(0.08, 0.92)
            pts = [(0.0, v0)]
            for k in range(1, 6):
                pts.append((k * 0.2, v0 + rng.uniform(-0.025, 0.025)))
            c = mix(col, dark, 0.55) if rng.random() < 0.6 else mix(col, cream, 0.35)
            t.line(pts, c, rng.uniform(1.0, 1.8))
        for (ku, kv) in knots:
            t.ell(ku, kv, 0.022, 0.045, mix(col, dark, 0.7))
            t.ell(ku, kv, 0.014, 0.030, mix(col, deep, 0.5))
            t.ell(ku, kv, 0.006, 0.014, deep)

    def scuffs(n=8):
        for _ in range(n):
            u = rng.uniform(0.08, 0.9)
            v = rng.uniform(0.12, 0.88)
            t.line([(u, v), (u + rng.uniform(0.03, 0.09), v + rng.uniform(-0.03, 0.03))],
                   mix(col, deep, 0.6) if rng.random() < 0.5 else mix(col, cream, 0.5), 1.6)

    def steel_grain(n=5, hc=None):
        hc = mix(col, steel_hi, 0.55) if hc is None else hc
        for _ in range(n):
            v = rng.uniform(0.15, 0.85)
            u = rng.uniform(0.05, 0.78)
            t.line([(u, v), (u + rng.uniform(0.06, 0.16), v + rng.uniform(-0.02, 0.02))],
                   mix(col, bright, 0.6) if rng.random() < 0.6 else mix(col, deep, 0.5), 1.3)

    if style == "stock":
        # u 0 = wrist end (z 0.20), u 1 = butt end (z 0.48)
        wood_grain(16, ((0.34, 0.52), (0.74, 0.42)))
        t.line([(0.0, 0.36), (1.0, 0.36)], deep, 1.5)
        t.line([(0.0, 0.64), (1.0, 0.64)], deep, 1.5)
        # worn cheek patch mid-stock
        t.blobs(mix(col, light, 0.35), 4, 0.42, 0.40, 0.76, 0.60, 0.05)
        # dark oil near the wrist end
        t.rect(0.0, 0.0, 0.06, 1.0, mix(col, deep, 0.40))
        t.line([(0.06, 0.0), (0.06, 1.0)], deep, 1.6)
        # sling swivel band (z 0.39..0.41 -> u 0.68..0.75)
        t.rect(0.68, 0.0, 0.75, 1.0, mix(col, dark, 0.30))
        t.line([(0.68, 0.0), (0.68, 1.0)], deep, 1.5)
        t.line([(0.75, 0.0), (0.75, 1.0)], deep, 1.5)
        # butt end band
        t.rect(0.93, 0.0, 1.0, 1.0, mix(col, deep, 0.32))
        t.line([(0.93, 0.0), (0.93, 1.0)], deep, 1.6)
        scuffs(8)
        t.wear(light, 4, 1.8)
    elif style == "buttplate":
        cyl_bands(t, col, mix(col, grey, 0.45), sh(col, 0.5), rng, 5)
        # checkered rubber pad across the middle
        t.hatch(0.12, 0.20, 0.88, 0.80, sh(col, 0.55), 10, 0.12, 0.7, 1.2, 0.08)
        t.hatch(0.12, 0.20, 0.88, 0.80, sh(col, 0.55), 10, 0.12, -0.7, 1.2, 0.08)
        t.rect(0.08, 0.17, 0.92, 0.20, sh(col, 0.5))
        t.rect(0.08, 0.80, 0.92, 0.83, sh(col, 0.5))
        # worn grey edges at both ends
        t.blobs(grey, 5, 0.0, 0.15, 0.08, 0.85, 0.04)
        t.blobs(grey, 5, 0.92, 0.15, 1.0, 0.85, 0.04)
        # two screw heads (unique marks)
        for uu in (0.30, 0.72):
            t.ell(uu, 0.50, 0.035, 0.055, mix(grey, (180, 180, 172), 0.4))
            t.ell(uu, 0.50, 0.018, 0.030, deep)
            t.line([(uu - 0.02, 0.50), (uu + 0.02, 0.50)], deep, 1.2)
        t.wear(mix(grey, (150, 150, 142), 0.5), 4, 1.8)
    elif style == "wrist":
        wood_grain(12, ((0.78, 0.46),))
        # checkered grip panel in the middle
        t.rect(0.30, 0.28, 0.70, 0.72, mix(col, deep, 0.50))
        t.hatch(0.32, 0.30, 0.68, 0.70, mix(col, cream, 0.30), 12, 0.09, 0.75, 1.2, 0.08)
        t.hatch(0.32, 0.30, 0.68, 0.70, mix(col, cream, 0.30), 12, 0.09, -0.75, 1.2, 0.08)
        t.line([(0.30, 0.28), (0.70, 0.28)], deep, 1.4)
        t.line([(0.30, 0.72), (0.70, 0.72)], deep, 1.4)
        # dark oil at the ends
        t.blobs(mix(col, deep, 0.5), 4, 0.0, 0.15, 0.06, 0.85, 0.03)
        t.blobs(mix(col, deep, 0.5), 4, 0.94, 0.15, 1.0, 0.85, 0.03)
        t.wear(light, 4, 1.8)
    elif style == "foreend":
        # u 0 = muzzle end (z -0.36), u 1 = receiver end (z 0)
        wood_grain(14, ((0.24, 0.50), (0.70, 0.56)))
        # dark band where the fore-end meets the receiver
        t.rect(0.92, 0.0, 1.0, 1.0, mix(col, deep, 0.35))
        t.line([(0.92, 0.0), (0.92, 1.0)], deep, 1.8)
        # hand-worn bright patch
        t.blobs(mix(col, light, 0.40), 5, 0.35, 0.38, 0.70, 0.62, 0.05)
        # front shadow under the cap
        t.rect(0.0, 0.0, 0.04, 1.0, mix(col, dark, 0.30))
        scuffs(7)
        t.wear(light, 4, 1.8)
    elif style == "forecap":
        wood_grain(6, ())
        # end grain rings (unique mark)
        t.ell(0.50, 0.50, 0.34, 0.30, mix(col, cream, 0.30))
        t.ell(0.50, 0.50, 0.26, 0.22, mix(col, cream, 0.16))
        t.ell(0.50, 0.50, 0.17, 0.14, mix(col, deep, 0.25))
        t.ell(0.50, 0.50, 0.08, 0.065, deep)
        # dark rim at the rear
        t.rect(0.86, 0.0, 1.0, 1.0, mix(col, deep, 0.45))
        t.line([(0.86, 0.0), (0.86, 1.0)], deep, 2.0)
        t.wear(light, 3, 1.6)
    elif style == "receiver":
        cyl_bands(t, col, mix(col, steel_hi, 0.55), sh(col, 0.45), rng, 6)
        # ejection port (top-right): dark slot with a bright lip
        t.rect(0.44, 0.38, 0.66, 0.56, sh(col, 0.35))
        t.rect(0.45, 0.40, 0.65, 0.425, mix(col, bright, 0.55))
        t.hatch(0.45, 0.43, 0.65, 0.55, mix(col, bright, 0.40), 5, 0.07, -0.3, 1.1, 0.08)
        # bolt track line
        t.line([(0.28, 0.30), (0.86, 0.30)], sh(col, 0.40), 2.0)
        # rivet dots
        for uu in (0.12, 0.26, 0.80, 0.90):
            t.ell(uu, 0.68, 0.022, 0.035, mix(col, steel_hi, 0.5))
            t.ell(uu, 0.68, 0.011, 0.019, deep)
        # rust and scratches
        t.blobs(rust, 5, 0.05, 0.1, 0.95, 0.9, 0.04)
        t.blobs(rustp, 3, 0.08, 0.15, 0.9, 0.85, 0.028)
        steel_grain(6)
        # stamped diamond mark (unique)
        t.poly([(0.60, 0.72), (0.63, 0.78), (0.60, 0.84), (0.57, 0.78)], deep)
        t.poly([(0.60, 0.745), (0.615, 0.78), (0.60, 0.815), (0.585, 0.78)], mix(col, bright, 0.55))
        t.wear(light, 3, 1.8)
    elif style == "guard":
        cyl_bands(t, col, mix(col, steel_hi, 0.50), sh(col, 0.45), rng, 5)
        # trigger slot: dark oval in the middle
        t.ell(0.50, 0.50, 0.10, 0.17, deep)
        t.ell(0.50, 0.50, 0.055, 0.10, (16, 12, 10))
        # bright worn edge along the bottom band
        t.hatch(0.08, 0.86, 0.92, 0.96, mix(col, bright, 0.55), 6, 0.08, 0.0, 1.2, 0.1)
        t.blobs(rust, 4, 0.08, 0.1, 0.9, 0.9, 0.04)
        steel_grain(4)
        t.wear(light, 3, 1.6)
    elif style == "magazine":
        # u 0 = bottom (z -0.06), u 1 = top (z 0.02)
        cyl_bands(t, col, mix(col, grey, 0.50), sh(col, 0.50), rng, 6)
        # stamped ribs
        for uu in (0.25, 0.50, 0.75):
            t.line([(uu, 0.05), (uu, 0.95)], sh(col, 0.45), 2.4)
            t.line([(uu + 0.028, 0.05), (uu + 0.028, 0.95)], mix(col, grey, 0.55), 1.2)
        # floor plate band at the bottom
        t.rect(0.0, 0.0, 0.09, 1.0, mix(col, grey, 0.30))
        t.line([(0.09, 0.0), (0.09, 1.0)], deep, 1.8)
        # worn grey edges
        t.blobs(grey, 5, 0.0, 0.12, 0.08, 0.88, 0.035)
        t.blobs(grey, 4, 0.93, 0.12, 1.0, 0.88, 0.035)
        t.wear(mix(grey, (150, 150, 142), 0.5), 4, 1.8)
    elif style == "bolt":
        # u 0 = root at the receiver (x 0.0005), u 1 = knob end (x 0.0255)
        cyl_bands(t, col, mix(col, bright, 0.55), sh(col, 0.45), rng, 5)
        t.rect(0.0, 0.0, 0.14, 1.0, mix(col, deep, 0.45))
        t.line([(0.14, 0.0), (0.14, 1.0)], deep, 1.8)
        t.rect(0.86, 0.0, 1.0, 1.0, mix(col, bright, 0.45))
        t.line([(0.86, 0.0), (0.86, 1.0)], deep, 1.8)
        # knurled knob hash
        t.hatch(0.87, 0.15, 0.99, 0.85, sh(col, 0.55), 6, 0.07, -0.7, 1.2, 0.08)
        t.blobs(rust, 3, 0.15, 0.1, 0.85, 0.9, 0.035)
        t.wear(light, 3, 1.6)
    elif style == "barrel":
        # u 0 = muzzle end (z -0.48), u 1 = receiver end (z 0.04)
        cyl_bands(t, col, mix(col, bright, 0.50), sh(col, 0.45), rng, 8)
        t.rect(0.0, 0.0, 0.07, 1.0, mix(col, deep, 0.45))
        t.line([(0.07, 0.0), (0.07, 1.0)], deep, 1.8)
        # long bright / dark scratch lines along the barrel
        for _ in range(10):
            v = rng.uniform(0.15, 0.85)
            u = rng.uniform(0.08, 0.72)
            t.line([(u, v), (u + rng.uniform(0.10, 0.22), v + rng.uniform(-0.02, 0.02))],
                   mix(col, bright, 0.65) if rng.random() < 0.6 else mix(col, deep, 0.6), 1.4)
        # worn bright ring mark (unique)
        t.line([(0.55, 0.0), (0.55, 1.0)], mix(col, bright, 0.45), 1.6)
        t.blobs(rust, 4, 0.08, 0.12, 0.90, 0.88, 0.03)
        t.wear(light, 4, 1.6)
    elif style == "muzzle":
        cyl_bands(t, col, mix(col, grey, 0.50), sh(col, 0.50), rng, 4)
        # bore (unique mark): dark circle at tile centre, seen on the front cap
        t.ell(0.50, 0.50, 0.22, 0.22, mix(col, (12, 10, 9), 0.70))
        t.ell(0.50, 0.50, 0.13, 0.13, (10, 8, 7))
        t.ell(0.44, 0.44, 0.035, 0.035, mix(grey, (160, 160, 152), 0.4))
        t.blobs(grey, 4, 0.0, 0.12, 0.07, 0.88, 0.035)
        t.blobs(grey, 4, 0.93, 0.12, 1.0, 0.88, 0.035)
        t.wear(mix(grey, (150, 150, 142), 0.5), 3, 1.6)
    elif style == "scope":
        # u 0 = front (z -0.14), u 1 = eyepiece end (z 0.14)
        cyl_bands(t, col, mix(col, grey, 0.50), sh(col, 0.50), rng, 6)
        for uu in (0.14, 0.86):
            t.rect(uu - 0.012, 0.0, uu + 0.012, 1.0, mix(col, grey, 0.45))
            t.line([(uu - 0.012, 0.0), (uu - 0.012, 1.0)], deep, 1.5)
            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], deep, 1.5)
        # elevation dial on top (unique mark)
        t.rect(0.42, 0.36, 0.58, 0.64, mix(col, grey, 0.35))
        t.rect(0.44, 0.38, 0.56, 0.62, sh(col, 0.45))
        for k in range(5):
            vv = 0.41 + k * 0.045
            t.line([(0.44, vv), (0.475, vv)], mix(grey, (170, 170, 162), 0.4), 1.2)
        # bright scratches along the tube
        for _ in range(5):
            v = rng.uniform(0.15, 0.85)
            u = rng.uniform(0.05, 0.78)
            t.line([(u, v), (u + rng.uniform(0.08, 0.16), v + rng.uniform(-0.02, 0.02))], mix(col, grey, 0.7), 1.3)
        t.blobs(grey, 4, 0.0, 0.12, 0.07, 0.88, 0.035)
        t.wear(mix(grey, (150, 150, 142), 0.5), 3, 1.6)
    elif style == "scopebell":
        # u 0 = objective front (z -0.145), u 1 = rear (z -0.095)
        cyl_bands(t, col, mix(col, grey, 0.50), sh(col, 0.50), rng, 4)
        # objective lens (unique mark): dark blue circle at tile centre (front cap)
        t.ell(0.50, 0.50, 0.30, 0.30, mix(col, (30, 44, 56), 0.65))
        t.ell(0.50, 0.50, 0.22, 0.22, night)
        t.ell(0.42, 0.42, 0.05, 0.05, mix(night, (150, 180, 196), 0.35))
        t.blobs(grey, 4, 0.0, 0.12, 0.08, 0.88, 0.035)
        t.blobs(grey, 4, 0.92, 0.12, 1.0, 0.88, 0.035)
        t.wear(mix(grey, (150, 150, 142), 0.5), 3, 1.6)
    elif style == "mount":
        cyl_bands(t, col, mix(col, bright, 0.55), sh(col, 0.45), rng, 4)
        # two screw dots and a bright top clamp band
        for uu in (0.28, 0.72):
            t.ell(uu, 0.50, 0.06, 0.10, mix(col, bright, 0.55))
            t.ell(uu, 0.50, 0.03, 0.05, deep)
        t.rect(0.86, 0.0, 1.0, 1.0, mix(col, bright, 0.30))
        t.line([(0.86, 0.0), (0.86, 1.0)], deep, 1.6)
        t.blobs(rust, 3, 0.08, 0.1, 0.82, 0.9, 0.04)
        t.wear(light, 3, 1.6)
    elif style == "swivel":
        cyl_bands(t, col, mix(col, bright, 0.55), sh(col, 0.45), rng, 4)
        # dark slot in the middle band and bright worn ends
        t.rect(0.30, 0.44, 0.70, 0.56, deep)
        t.rect(0.0, 0.0, 0.10, 1.0, mix(col, bright, 0.40))
        t.rect(0.90, 0.0, 1.0, 1.0, mix(col, bright, 0.40))
        t.line([(0.10, 0.0), (0.10, 1.0)], deep, 1.5)
        t.line([(0.90, 0.0), (0.90, 1.0)], deep, 1.5)
        t.blobs(rust, 3, 0.1, 0.12, 0.9, 0.88, 0.035)
        t.wear(light, 3, 1.6)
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
        dr.line([(x, y), (x + rng0.randint(-40, 40), y + rng0.randint(-14, 14))], fill=c, width=rng0.randint(2, 5))
    rects = L.tile_rects()
    for i, p in enumerate(L.PARTS):
        paint_tile(p[0], rects[p[0]], random.Random(4000 + i * 47))
    IMG.save(OUT, "PNG", optimize=True)
    print("ATLAS", OUT, IMG.size, os.path.getsize(OUT), "bytes, tiles", len(rects),
          "max_y", max(v[3] for v in rects.values()))


if __name__ == "__main__":
    main()
