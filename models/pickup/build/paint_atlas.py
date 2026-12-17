"""Hand-painted 1024 px atlas for pickup (system Python + PIL).

47 tiles (39 body + 8 wheel), one per part that uses mat_pickup_paint. Every tile
has 3 hard value bands, hatching, edge wear and a unique mark; muted Telltale
palette from the spec hexes (faded cream, timber bed rails, rusty arches, worn
steel wheels).
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/pickup/build/ writes ../pickup-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "pickup-paint.png")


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
        self.d.line([self.P(u, v) for u, v in pts], fill=c, width=max(1, int(round(w * self.k))))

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
            u = rng.choice([0.04, 0.96, rng.uniform(0.05, 0.95)])
            v = rng.uniform(0.05, 0.95) if u in (0.04, 0.96) else rng.choice([0.05, 0.95])
            ln = rng.uniform(0.08, 0.22)
            self.line([(u, v), (u + rng.uniform(-0.05, 0.05), v + ln * rng.choice([-1, 1]))], c, w)

    def blobs(self, c, n, u0=0.05, v0=0.05, u1=0.95, v1=0.95, r=0.05):
        rng = self.rng
        for _ in range(n):
            self.ell(rng.uniform(u0, u1), rng.uniform(v0, v1), rng.uniform(r * 0.5, r * 1.4),
                     rng.uniform(r * 0.5, r * 1.4), c)

    def streaks(self, c, n, u0=0.05, u1=0.95, v0=0.1, v1=0.9, ln=0.25, w=1.6):
        rng = self.rng
        for _ in range(n):
            u = rng.uniform(u0, u1)
            v = rng.uniform(v0, v1)
            self.line([(u, v), (u + rng.uniform(-0.03, 0.03), v + ln * rng.uniform(0.5, 1.2))], c, w)


def bands(t, base, light, dark, rng, hatch_n=6, light_frac=0.42, dark_frac=0.46):
    t.fill(jit(base, rng, 4))
    for _ in range(5):
        c = jit(mix(base, light if rng.random() < 0.5 else dark, 0.25), rng, 6)
        u = rng.uniform(0.0, 0.7)
        v = rng.uniform(0.05, 0.9)
        t.line([(u, v), (u + rng.uniform(0.2, 0.45), v + rng.uniform(-0.08, 0.08))], c, 3.2)
    j = rng.uniform(-0.04, 0.04)
    t.poly([(0, 0), (light_frac + j, 0), (0.10 + j, 0.30), (0, 0.52)], light)
    t.hatch(0.03, 0.04, light_frac * 0.7, 0.22, mix(light, (255, 255, 255), 0.25), 3, 0.14, -0.5, 1.6)
    t.poly([(1, 1), (dark_frac, 1), (0.52, 0.62), (1, 0.40)], dark)
    t.hatch(0.55, 0.62, 0.97, 0.96, sh(dark, 0.72), hatch_n, 0.16, -0.75, 1.5)
    t.hatch(0.58, 0.66, 0.95, 0.95, mix(dark, light, 0.30), max(2, hatch_n // 2), 0.12, -0.6, 1.2)


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    style = p[7].get("style", "body")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    light = mix(col, (255, 246, 226), 0.34)
    dark = mix(col, (26, 20, 16), 0.42)
    rust = H("#8E3E22")
    rust_d = H("#6B2D19")
    mud = H("#6A5A42")
    mud_d = H("#4E4130")
    chalk = mix(col, (232, 226, 208), 0.55)
    primer = H("#B9B4A4")

    if style == "body":
        bands(t, col, light, dark, rng, 8)
        t.blobs(chalk, 3, 0.15, 0.15, 0.8, 0.7, 0.09)
        t.blobs(mix(col, chalk, 0.5), 3, 0.1, 0.2, 0.9, 0.8, 0.06)
        for _ in range(5):
            u, v = rng.uniform(0.1, 0.8), rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.08, 0.22), v + rng.uniform(-0.06, 0.06))], primer, 1.8)
        t.blobs(rust, 3, 0.08, 0.6, 0.92, 0.94, 0.04)
        t.blobs(rust_d, 2, 0.1, 0.65, 0.9, 0.94, 0.022)
        t.blobs(mud, 5, 0.05, 0.78, 0.95, 0.97, 0.05)
        t.wear(light, 4, 2.2)
    elif style == "bed_floor":
        # timber planks running along the bed (seams at constant u)
        bands(t, sh(col, 0.78), mix(col, light, 0.30), sh(col, 0.48), rng, 7)
        for i in range(1, 5):
            u = i / 5.0
            t.line([(u, 0.0), (u, 1.0)], sh(col, 0.42), 2.6)
            t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, light, 0.35), 1.4)
        for _ in range(10):
            u = rng.uniform(0.05, 0.95)
            v = rng.uniform(0.05, 0.7)
            t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + rng.uniform(0.12, 0.3))], sh(col, 0.55), 1.4)
        t.blobs(mud_d, 6, 0.05, 0.1, 0.95, 0.9, 0.07)
        t.blobs(rust, 4, 0.1, 0.1, 0.9, 0.9, 0.045)
        t.streaks(sh(col, 0.5), 6, 0.05, 0.95, 0.1, 0.8, 0.2, 1.8)
        t.wear(light, 3, 2.0)
    elif style == "bed_side":
        bands(t, col, light, dark, rng, 7)
        t.line([(0.04, 0.30), (0.96, 0.30)], sh(col, 0.7), 2.2)
        t.line([(0.04, 0.33), (0.96, 0.33)], light, 1.4)
        t.blobs(chalk, 3, 0.12, 0.35, 0.88, 0.8, 0.09)
        t.blobs(rust, 4, 0.08, 0.82, 0.92, 0.97, 0.04)
        t.blobs(mud, 5, 0.05, 0.84, 0.95, 0.98, 0.045)
        t.wear(light, 4, 2.2)
    elif style == "bed_rail":
        # timber rail: long grain lines, knots, worn ends
        bands(t, col, mix(col, light, 0.4), sh(col, 0.55), rng, 7)
        for _ in range(9):
            v = rng.uniform(0.08, 0.92)
            u = rng.uniform(0.0, 0.5)
            t.line([(u, v), (u + rng.uniform(0.25, 0.5), v + rng.uniform(-0.03, 0.03))],
                   jit(sh(col, 0.62), rng, 8), 1.6)
        for _ in range(3):
            t.ell(rng.uniform(0.15, 0.85), rng.uniform(0.2, 0.8), 0.035, 0.05, sh(col, 0.5))
            t.ell(rng.uniform(0.15, 0.85), rng.uniform(0.2, 0.8), 0.018, 0.026, sh(col, 0.38))
        t.blobs(rust, 3, 0.04, 0.1, 0.16, 0.9, 0.035)
        t.blobs(rust, 3, 0.84, 0.1, 0.96, 0.9, 0.035)
        t.blobs(chalk, 2, 0.2, 0.2, 0.8, 0.8, 0.06)
        t.wear(light, 4, 2.0)
    elif style == "tailgate":
        bands(t, col, light, dark, rng, 7)
        # faded lettering strokes across the middle (not readable text)
        for row, v in enumerate((0.40, 0.50, 0.60)):
            u = 0.14
            while u < 0.84:
                w = rng.uniform(0.025, 0.06)
                if rng.random() < 0.82:
                    t.rect(u, v, u + w, v + 0.055, mix(col, H("#5A6A5E"), 0.55))
                    t.rect(u + 0.006, v + 0.008, u + w - 0.006, v + 0.022, mix(col, H("#7A8A7C"), 0.45))
                u += w + rng.uniform(0.018, 0.04)
        t.line([(0.04, 0.16), (0.96, 0.16)], sh(col, 0.7), 2.2)
        t.line([(0.04, 0.19), (0.96, 0.19)], light, 1.4)
        t.blobs(chalk, 2, 0.15, 0.2, 0.85, 0.35, 0.07)
        t.blobs(rust, 4, 0.08, 0.84, 0.92, 0.97, 0.04)
        t.blobs(mud, 4, 0.05, 0.86, 0.95, 0.98, 0.04)
        t.wear(light, 4, 2.2)
    elif style == "latch":
        bands(t, col, mix(col, light, 0.5), sh(col, 0.55), rng, 6)
        t.rect(0.18, 0.38, 0.82, 0.62, H("#1E1E1C"))
        t.rect(0.22, 0.42, 0.78, 0.50, H("#4A4A46"))
        t.rect(0.30, 0.52, 0.70, 0.58, H("#8A938C"))
        t.blobs(rust, 4, 0.08, 0.1, 0.92, 0.9, 0.05)
        t.blobs(mud_d, 3, 0.1, 0.15, 0.9, 0.9, 0.04)
        t.wear(light, 3, 1.8)
    elif style == "front_clip":
        bands(t, col, light, dark, rng, 7)
        t.line([(0.04, 0.34), (0.96, 0.34)], sh(col, 0.7), 2.2)
        t.line([(0.04, 0.37), (0.96, 0.37)], light, 1.4)
        t.blobs(chalk, 3, 0.12, 0.12, 0.88, 0.6, 0.09)
        for _ in range(4):
            u, v = rng.uniform(0.1, 0.8), rng.uniform(0.15, 0.75)
            t.line([(u, v), (u + rng.uniform(0.08, 0.2), v + rng.uniform(-0.05, 0.05))], primer, 1.8)
        t.blobs(rust, 4, 0.08, 0.82, 0.92, 0.97, 0.04)
        t.blobs(mud, 5, 0.05, 0.84, 0.95, 0.98, 0.045)
        t.wear(light, 4, 2.2)
    elif style == "hood":
        bands(t, col, light, dark, rng, 7)
        # centre crease + faded patch + rusty chip at the front edge (v < 0.2)
        t.line([(0.5, 0.02), (0.5, 0.98)], sh(col, 0.72), 2.6)
        t.line([(0.52, 0.02), (0.52, 0.98)], light, 1.6)
        t.blobs(chalk, 3, 0.15, 0.25, 0.85, 0.8, 0.1)
        t.blobs(rust, 5, 0.08, 0.02, 0.92, 0.17, 0.045)
        t.blobs(rust_d, 3, 0.1, 0.02, 0.9, 0.12, 0.025)
        t.blobs(primer, 2, 0.2, 0.05, 0.8, 0.14, 0.03)
        for _ in range(4):
            u, v = rng.uniform(0.1, 0.8), rng.uniform(0.2, 0.85)
            t.line([(u, v), (u + rng.uniform(0.08, 0.2), v + rng.uniform(-0.05, 0.05))], primer, 1.8)
        t.wear(light, 4, 2.2)
    elif style == "fascia":
        bands(t, col, light, dark, rng, 7)
        t.line([(0.04, 0.3), (0.96, 0.3)], sh(col, 0.7), 2.2)
        t.blobs(rust, 4, 0.08, 0.78, 0.92, 0.97, 0.04)
        t.blobs(mud, 5, 0.05, 0.82, 0.95, 0.98, 0.045)
        t.blobs(chalk, 2, 0.2, 0.1, 0.8, 0.5, 0.08)
        t.wear(light, 4, 2.2)
    elif style == "bumper":
        bands(t, col, light, dark, rng, 7)
        for _ in range(8):
            v = rng.uniform(0.08, 0.92)
            t.line([(rng.uniform(0.05, 0.3), v), (rng.uniform(0.6, 0.95), v + rng.uniform(-0.03, 0.03))],
                   jit(mix(col, light, 0.45), rng, 8), 1.6)
        # dark rubber rub strip along the middle
        t.rect(0.0, 0.42, 1.0, 0.58, H("#2E2E2C"))
        t.rect(0.0, 0.42, 1.0, 0.45, H("#4A4A46"))
        t.rect(0.0, 0.55, 1.0, 0.58, H("#1E1E1C"))
        t.blobs(rust, 4, 0.08, 0.62, 0.92, 0.95, 0.04)
        t.blobs(rust, 3, 0.08, 0.04, 0.92, 0.3, 0.035)
        t.wear(light, 4, 2.0)
    elif style == "grille":
        bands(t, col, mix(col, light, 0.45), sh(col, 0.55), rng, 6)
        for i in range(5):
            v = 0.14 + i * 0.18
            t.rect(0.06, v, 0.94, v + 0.07, H("#1E1E1C"))
            t.rect(0.06, v + 0.07, 0.94, v + 0.10, mix(col, light, 0.5))
        # blank centre emblem plate (no text)
        t.rect(0.38, 0.38, 0.62, 0.62, H("#6B6F6A"))
        t.rect(0.40, 0.40, 0.60, 0.60, H("#8A9A84"))
        t.rect(0.44, 0.44, 0.56, 0.56, H("#6F7F6B"))
        t.blobs(rust, 3, 0.08, 0.1, 0.92, 0.9, 0.03)
        t.wear(light, 3, 1.8)
    elif style == "headlight":
        bands(t, col, mix(col, (255, 255, 255), 0.4), mix(col, (60, 44, 30), 0.45), rng, 5)
        for i in range(4):
            v = 0.2 + i * 0.2
            t.line([(0.08, v), (0.92, v)], H("#8A7A5E"), 2.0)
            t.line([(0.08, v + 0.05), (0.92, v + 0.05)], H("#F2E8CC"), 1.6)
        t.ell(0.36, 0.34, 0.16, 0.14, H("#F4ECD4"))
        t.blobs(H("#6A5A42"), 4, 0.06, 0.08, 0.94, 0.92, 0.04)
        t.wear(H("#F2E8CC"), 2, 1.8)
    elif style == "roof":
        bands(t, col, light, dark, rng, 7)
        t.blobs(chalk, 4, 0.1, 0.1, 0.9, 0.8, 0.11)
        t.streaks(sh(col, 0.72), 7, 0.06, 0.94, 0.05, 0.6, 0.3, 1.8)
        t.blobs(rust, 3, 0.08, 0.82, 0.92, 0.96, 0.035)
        t.wear(light, 4, 2.0)
    elif style == "cab_back":
        bands(t, col, light, dark, rng, 7)
        t.line([(0.06, 0.5), (0.94, 0.5)], sh(col, 0.72), 2.2)
        t.blobs(chalk, 3, 0.12, 0.12, 0.88, 0.42, 0.09)
        t.blobs(rust, 4, 0.08, 0.84, 0.92, 0.97, 0.04)
        t.blobs(mud, 4, 0.05, 0.86, 0.95, 0.98, 0.04)
        t.wear(light, 4, 2.2)
    elif style == "cab_side":
        bands(t, col, light, dark, rng, 7)
        # door seam + handle + faded door graphic strokes (not readable text)
        t.line([(0.06, 0.02), (0.06, 0.98)], sh(col, 0.62), 2.6)
        t.line([(0.08, 0.02), (0.08, 0.98)], light, 1.4)
        t.line([(0.94, 0.02), (0.94, 0.98)], sh(col, 0.62), 2.6)
        t.rect(0.14, 0.22, 0.28, 0.29, H("#2E2E2C"))
        t.rect(0.15, 0.23, 0.27, 0.255, H("#6B6F6A"))
        for row, v in enumerate((0.42, 0.50, 0.58)):
            u = 0.24
            while u < 0.80:
                w = rng.uniform(0.02, 0.05)
                if rng.random() < 0.8:
                    t.rect(u, v, u + w, v + 0.05, mix(col, H("#5A6A5E"), 0.5))
                    t.rect(u + 0.005, v + 0.007, u + w - 0.005, v + 0.02, mix(col, H("#7A8A7C"), 0.4))
                u += w + rng.uniform(0.015, 0.035)
        t.blobs(chalk, 3, 0.15, 0.1, 0.85, 0.35, 0.08)
        t.blobs(rust, 5, 0.08, 0.84, 0.92, 0.98, 0.04)
        t.blobs(rust_d, 3, 0.1, 0.88, 0.9, 0.98, 0.024)
        t.blobs(mud, 4, 0.08, 0.88, 0.92, 0.98, 0.04)
        t.wear(light, 4, 2.2)
    elif style == "pillar":
        bands(t, col, light, dark, rng, 5)
        t.blobs(chalk, 2, 0.2, 0.15, 0.8, 0.6, 0.08)
        t.blobs(rust, 2, 0.1, 0.78, 0.9, 0.96, 0.03)
        t.wear(light, 3, 2.0)
    elif style == "mirror":
        bands(t, col, mix(col, light, 0.55), sh(col, 0.55), rng, 5)
        t.ell(0.36, 0.34, 0.14, 0.12, mix(col, light, 0.5))
        t.blobs(H("#6A5A42"), 3, 0.1, 0.2, 0.9, 0.9, 0.04)
        t.wear(mix(col, light, 0.6), 3, 1.8)
    elif style == "fender":
        bands(t, col, light, dark, rng, 7)
        # rusty arch: rust at the arch ends (top and bottom of tile) + mud
        t.blobs(rust, 5, 0.06, 0.02, 0.94, 0.2, 0.05)
        t.blobs(rust, 5, 0.06, 0.8, 0.94, 0.98, 0.05)
        t.blobs(rust_d, 4, 0.1, 0.02, 0.9, 0.16, 0.028)
        t.blobs(rust_d, 4, 0.1, 0.84, 0.9, 0.98, 0.028)
        t.blobs(mud, 6, 0.05, 0.1, 0.95, 0.9, 0.05)
        t.blobs(chalk, 2, 0.2, 0.3, 0.8, 0.7, 0.08)
        t.wear(light, 4, 2.2)
    elif style == "arch_lip":
        bands(t, col, light, dark, rng, 6)
        t.blobs(rust, 6, 0.05, 0.02, 0.95, 0.98, 0.05)
        t.blobs(rust_d, 4, 0.1, 0.05, 0.9, 0.95, 0.03)
        t.blobs(mud, 5, 0.05, 0.1, 0.95, 0.9, 0.05)
        t.wear(light, 3, 2.0)
    elif style == "axle":
        bands(t, col, mix(col, light, 0.5), sh(col, 0.55), rng, 6)
        t.blobs(rust, 4, 0.08, 0.1, 0.92, 0.9, 0.05)
        t.blobs(mud_d, 4, 0.1, 0.15, 0.9, 0.9, 0.05)
        t.streaks(mix(col, light, 0.4), 5, 0.05, 0.95, 0.1, 0.8, 0.18, 1.6)
        t.wear(light, 3, 1.8)
    elif style == "valance":
        bands(t, col, mix(col, light, 0.4), sh(col, 0.55), rng, 6)
        t.line([(0.04, 0.3), (0.96, 0.3)], sh(col, 0.6), 2.2)
        t.blobs(rust, 4, 0.08, 0.78, 0.92, 0.97, 0.04)
        t.blobs(mud, 5, 0.05, 0.82, 0.95, 0.98, 0.045)
        t.wear(light, 3, 2.0)
    elif style == "tyre":
        # top half (v 0..0.5) = tread, bottom half (v 0.5..1) = sidewall
        t.rect(0.0, 0.0, 1.0, 0.5, H("#2E2E2E"))
        for i in range(16):
            u = i / 16.0
            t.rect(u + 0.01, 0.06, u + 0.05, 0.44, H("#3E3E3A") if i % 2 == 0 else H("#232321"))
            t.rect(u + 0.015, 0.10, u + 0.04, 0.40, H("#4A4A44") if i % 2 == 0 else H("#1B1B19"))
        t.rect(0.0, 0.0, 1.0, 0.06, H("#3A3A36"))
        t.rect(0.0, 0.44, 1.0, 0.5, H("#1B1B19"))
        for _ in range(8):
            t.ell(rng.uniform(0.05, 0.95), rng.uniform(0.1, 0.4), 0.03, 0.03, mud)
        # sidewall: dark rubber with a painted rim ring and dirt
        t.rect(0.0, 0.5, 1.0, 1.0, H("#262624"))
        t.rect(0.0, 0.5, 1.0, 0.56, H("#3A3A36"))
        t.rect(0.0, 0.56, 1.0, 0.62, H("#1B1B19"))
        t.rect(0.0, 0.62, 1.0, 0.72, H("#3E3E3A"))
        t.rect(0.0, 0.72, 1.0, 0.78, H("#1B1B19"))
        t.rect(0.0, 0.78, 1.0, 0.86, H("#2E2E2C"))
        for i in range(12):
            u = (i + 0.5) / 12.0
            t.ell(u, 0.67, 0.018, 0.022, H("#6B6F6A"))
        t.blobs(mud, 7, 0.05, 0.72, 0.95, 0.98, 0.04)
        t.blobs(H("#8E3E22"), 2, 0.05, 0.6, 0.95, 0.9, 0.025)
    elif style == "hubcap":
        bands(t, col, mix(col, (255, 255, 255), 0.35), mix(col, (40, 44, 40), 0.45), rng, 5)
        # steel wheel: rim ring, 5 vent slots, centre cap, rust and dirt
        t.ell(0.5, 0.5, 0.46, 0.46, H("#6B6F6A"))
        t.ell(0.5, 0.5, 0.42, 0.42, col)
        t.ell(0.5, 0.5, 0.36, 0.36, H("#8A938C"))
        for i in range(5):
            a = 2 * math.pi * i / 5.0 - math.pi / 2.0
            cu, cv = 0.5 + 0.24 * math.cos(a), 0.5 + 0.24 * math.sin(a)
            t.ell(cu, cv, 0.085, 0.085, H("#1E1E1C"))
            t.ell(cu, cv, 0.06, 0.06, H("#2E2E2C"))
        t.ell(0.5, 0.5, 0.15, 0.15, H("#6B6F6A"))
        t.ell(0.5, 0.5, 0.11, 0.11, col)
        t.ell(0.5, 0.5, 0.05, 0.05, H("#3B3F3D"))
        t.ell(0.4, 0.4, 0.05, 0.04, H("#E4E8E0"))
        t.blobs(rust, 5, 0.12, 0.12, 0.88, 0.88, 0.045)
        t.blobs(mud, 5, 0.1, 0.1, 0.9, 0.9, 0.04)
        t.hatch(0.2, 0.2, 0.8, 0.8, mix(col, (40, 44, 40), 0.35), 5, 0.12, -0.6, 1.4)
    else:
        bands(t, col, light, dark, rng, 5)
        t.wear(light, 3, 2.0)
    dr.rectangle([t.x0, t.y0, t.x1 - 1, t.y1 - 1], outline=sh(col, 0.55), width=1)


def main():
    global IMG
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), H("#4A443C"))
    dr = ImageDraw.Draw(IMG)
    rng0 = random.Random(23)
    for _ in range(260):
        x, y = rng0.randint(0, 1023), rng0.randint(0, 1023)
        c = jit(H("#4A443C"), rng0, 10)
        dr.line([(x, y), (x + rng0.randint(-40, 40), y + rng0.randint(-14, 14))], fill=c, width=rng0.randint(2, 5))
    rects = L.tile_rects()
    for i, p in enumerate(L.PARTS):
        if p[0] not in rects:
            continue
        paint_tile(p[0], rects[p[0]], random.Random(3000 + i * 43))
    IMG.save(OUT, "PNG", optimize=True)
    print("ATLAS", OUT, IMG.size, os.path.getsize(OUT), "bytes, tiles", len(rects),
          "max_y", max(v[3] for v in rects.values()))


if __name__ == "__main__":
    main()
