"""Hand-painted 1024 px atlas for fire-station (system Python + PIL).

76 tiles, one per part (see layout.TILE_PX). Every tile gets 3 hard value bands,
ink hatching on the dark step, edge wear, chips and rust. Palette from Drive
sheet 06: brick red #9E4A3A, bay-door cream #E2D6B8, truck red faded #A64B3E,
concrete grey #98968E, brass #C29A46. Lettering only from the sheet's own sign
art: FIRE STATION No. 2, bay digits 1 and 2. Emblem is the sheet's round red
and brass fire seal (no text).
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "fire-station-paint.png")
FONT_BOLD = "C:/Windows/Fonts/georgiab.ttf"
FONT_SERIF = "C:/Windows/Fonts/georgia.ttf"

BRICK = (158, 74, 58)
BRICK_D = (118, 54, 44)
BRICK_L = (182, 106, 84)
MORTAR = (200, 169, 143)
CREAM = (226, 214, 184)
CREAM_D = (182, 166, 132)
CREAM_L = (240, 232, 210)
CREAM_H = (140, 123, 92)
CONC = (152, 150, 142)
CONC_D = (116, 115, 108)
CONC_L = (180, 178, 168)
SLATE = (108, 115, 121)
SLATE_D = (84, 91, 97)
SLATE_L = (135, 142, 148)
STEEL = (138, 141, 137)
STEEL_D = (98, 101, 95)
STEEL_L = (168, 171, 165)
BRASS = (194, 154, 70)
BRASS_D = (142, 108, 44)
BRASS_L = (224, 192, 112)
TRUCK = (166, 75, 62)
TRUCK_D = (122, 53, 45)
TRUCK_L = (192, 106, 86)
GLASS = (70, 84, 94)
GLASS_D = (50, 61, 69)
GLASS_L = (100, 116, 124)
DOOR = (135, 146, 127)
DOOR_D = (95, 107, 92)
DOOR_L = (166, 176, 158)
INTERIOR = (122, 106, 92)
INTERIOR_D = (92, 78, 68)
INTERIOR_L = (147, 128, 110)
RED = (177, 72, 59)
RED_D = (130, 50, 42)
RED_L = (206, 101, 82)
RUST = (166, 81, 42)
RUST_D = (130, 62, 36)
LIMESTONE = (217, 201, 166)
LIMESTONE_D = (176, 160, 128)
LIMESTONE_L = (232, 220, 190)
WEED = (110, 116, 72)
WEED_D = (84, 90, 56)
INK = (74, 54, 42)


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def jit(c, rng, a=9):
    d = rng.randint(-a, a)
    return tuple(max(0, min(255, v + d + rng.randint(-3, 3))) for v in c)


class T:
    def __init__(self, dr, rect, rng):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = float(self.x1 - self.x0)
        self.h = float(self.y1 - self.y0)
        self.rng = rng
        self.k = max(self.w, self.h) / 100.0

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
        wpx = max(1, int(round(w * max(1.0, self.k))))
        self.d.line(px, fill=c, width=wpx)

    def rect(self, u0, v0, u1, v1, c):
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.h, x + ru * self.w, y + rv * self.h], fill=c)

    def ring(self, cu, cv, ru, rv, c, w=1.4, n=22):
        pts = [(cu + ru * math.cos(2 * math.pi * i / n), cv + rv * math.sin(2 * math.pi * i / n))
               for i in range(n + 1)]
        self.line(pts, c, w)

    def hatch(self, u0, v0, u1, v1, c, n, length=0.14, ang=-0.7, w=1.3, jitter=0.25):
        rng = self.rng
        for _ in range(n):
            u = rng.uniform(u0, u1); v = rng.uniform(v0, v1)
            ln = length * rng.uniform(0.6, 1.3)
            a = ang + rng.uniform(-jitter, jitter)
            du, dv = math.cos(a) * ln, math.sin(a) * ln
            self.line([(u, v), (u + du, v + dv)], c, w)

    def blobs(self, c, n, u0=0.05, v0=0.05, u1=0.95, v1=0.95, r=0.05):
        rng = self.rng
        for _ in range(n):
            self.ell(rng.uniform(u0, u1), rng.uniform(v0, v1), rng.uniform(r * 0.5, r * 1.4) * self.w / max(self.w, self.h),
                     rng.uniform(r * 0.5, r * 1.2) * self.h / max(self.w, self.h), c)

    def wear(self, c, n=4, w=1.5):
        rng = self.rng
        for _ in range(n):
            e = rng.choice("lr tbm")
            if e == "l":
                u, v = 0.03, rng.uniform(0.08, 0.9); du, dv = rng.uniform(0.05, 0.16), rng.uniform(-0.04, 0.04)
            elif e == "r":
                u, v = 0.97, rng.uniform(0.08, 0.9); du, dv = -rng.uniform(0.05, 0.16), rng.uniform(-0.04, 0.04)
            elif e == "t":
                u, v = rng.uniform(0.08, 0.9), 0.03; du, dv = rng.uniform(-0.04, 0.04), rng.uniform(0.05, 0.16)
            elif e == "b":
                u, v = rng.uniform(0.08, 0.9), 0.97; du, dv = rng.uniform(-0.04, 0.04), -rng.uniform(0.05, 0.16)
            else:
                u, v = rng.uniform(0.1, 0.9), rng.uniform(0.1, 0.9); du, dv = rng.uniform(-0.08, 0.08), rng.uniform(-0.1, 0.1)
            self.line([(u, v), (u + du, v + dv)], c, w)


# ----------------------------------------------------------------- painters --
def brick_tile(t, rng, rows, cols, weeds=True, cool=True, louver=False, quoins=False):
    t.fill(MORTAR)
    mw = 0.004
    for r in range(rows):
        v0 = r / float(rows) + mw * 0.5
        v1 = (r + 1) / float(rows) - mw * 0.5
        off = (0.5 if r % 2 else 0.0) / cols
        for cidx in range(-1, cols + 1):
            u0 = (cidx + off) / cols + mw * 0.5
            u1 = (cidx + 1 + off) / cols - mw * 0.5
            u0c, u1c = max(0.0, u0), min(1.0, u1)
            if u1c - u0c < 0.004:
                continue
            p = rng.random()
            if p < 0.22:
                col = jit(mix(BRICK, BRICK_D, 0.42), rng, 5)
            elif p < 0.46:
                col = jit(mix(BRICK, BRICK_L, 0.34), rng, 5)
            else:
                col = jit(BRICK, rng, 5)
            if not cool:
                col = jit(mix(col, CONC, 0.25), rng, 6)
            t.rect(u0c, v0, u1c, v1, col)
            if rng.random() < 0.10:
                t.hatch(u0c + 0.01, v0 + 0.01, max(u0c + 0.02, u1c - 0.01), max(v0 + 0.02, v1 - 0.01),
                        mix(BRICK_D, INK, 0.3), 1, length=0.04, ang=-0.9, w=1.0)
            if rng.random() < 0.08:
                t.rect(u0c + (u1c - u0c) * 0.3, v0 + (v1 - v0) * 0.25, u0c + (u1c - u0c) * 0.7,
                       v1 - (v1 - v0) * 0.2, jit(mix(col, BRICK_D, 0.5), rng, 5))
    # dark shadow grime at base + weed stains
    if weeds:
        # damp grime band and small weed tufts at the base
        t.rect(0.0, 0.955, 1.0, 1.0, mix(CONC_D, BRICK_D, 0.45))
        for i in range(max(3, int(6 * t.w / 100))):
            u = rng.uniform(0.03, 0.95)
            t.line([(u, 0.985), (u + rng.uniform(-0.02, 0.02), 0.90 + rng.uniform(-0.02, 0.02))], WEED_D, 1.5)
            t.line([(u + 0.012, 0.985), (u + 0.03, 0.925)], WEED, 1.2)
        t.hatch(0.02, 0.90, 0.98, 0.99, INK, max(3, int(6 * t.w / 100)), length=0.06, ang=-0.9, w=1.2)
    t.wear(RUST, n=3, w=1.3)
    if louver:
        # stone-framed louver vent panel near the top centre (u 0.22..0.78, v 0.05..0.19)
        u0, u1, v0, v1 = 0.22, 0.78, 0.05, 0.19
        t.rect(u0 - 0.03, v0 - 0.014, u1 + 0.03, v1 + 0.014, LIMESTONE)
        t.rect(u0 - 0.03, v1, u1 + 0.03, v1 + 0.022, LIMESTONE_D)
        t.rect(u0, v0, u1, v1, (70, 58, 48))
        ns = 7
        for i in range(ns):
            va = v0 + (v1 - v0) * (i / float(ns)) + 0.004
            t.rect(u0 + 0.02, va, u1 - 0.02, va + (v1 - v0) / ns * 0.42, (156, 140, 116))
            t.line([(u0 + 0.02, va + (v1 - v0) / ns * 0.55), (u1 - 0.02, va + (v1 - v0) / ns * 0.55)], INK, 1.2)
        t.hatch(u0, v0 + 0.04, u1, v1 - 0.02, mix(LIMESTONE_D, INK, 0.4), 4, length=0.08, ang=-0.5, w=1.2)
    if quoins:
        for side in (0, 1):
            ua, ub = (0.0, 0.095) if side == 0 else (0.905, 1.0)
            for r in range(rows):
                v0 = r / float(rows); v1 = (r + 1) / float(rows)
                if side == 1 and r % 2:
                    ua, ub = 0.875, 1.0
                elif side == 1:
                    ua, ub = 0.905, 1.0
                col = jit(LIMESTONE if r % 2 else LIMESTONE_L, rng, 7)
                t.rect(ua, v0 + 0.006, ub, v1 - 0.006, col)
                t.line([(ua, v1 - 0.006), (ub, v1 - 0.006)], LIMESTONE_D, 1.6)
                if rng.random() < 0.3:
                    t.hatch(ua + 0.01, v0 + 0.01, ub - 0.01, v1 - 0.02, mix(LIMESTONE_D, INK, 0.35), 2, length=0.06, w=1.0)


def slate_tile(t, rng, seams=8, rows=6, dust=True):
    t.fill(SLATE)
    cols = [SLATE_L, SLATE, SLATE_D]
    for i in range(seams):
        u0, u1 = i / float(seams), (i + 1) / float(seams)
        base = cols[(i * 7 + rng.randint(0, 2)) % 3]
        t.rect(u0, 0.0, u1, 1.0, jit(base, rng, 7))
    for r in range(rows):
        v0 = r / float(rows); v1 = (r + 1) / float(rows)
        off = 0.5 / seams if r % 2 else 0.0
        for i in range(-1, seams + 1):
            u0 = (i + off) / seams; u1 = (i + 1 + off) / seams
            u0c, u1c = max(0.0, u0), min(1.0, u1)
            if u1c - u0c < 0.01:
                continue
            p = rng.random()
            col = jit(SLATE_D if p < 0.3 else (SLATE_L if p < 0.55 else SLATE), rng, 9)
            t.rect(u0c + 0.004, v0 + 0.012, u1c - 0.004, v1 - 0.012, col)
            t.line([(u0c + 0.004, v0 + 0.012), (u1c - 0.004, v0 + 0.012)], mix(SLATE_D, INK, 0.25), 1.6)
            t.line([(u0c + 0.004, v1 - 0.012), (u1c - 0.004, v1 - 0.012)], mix(SLATE_D, INK, 0.5), 2.0)
            if rng.random() < 0.35:
                t.hatch(u0c + 0.02, v0 + 0.03, u1c - 0.02, v1 - 0.03, mix(SLATE_D, INK, 0.35), 3, length=0.10, ang=-0.8, w=1.1)
    if dust:
        t.blobs(mix(CONC_L, SLATE, 0.45), 3, 0.06, 0.12, 0.94, 0.88, r=0.04)
        t.blobs(mix(WEED, SLATE, 0.62), 2, 0.06, 0.12, 0.94, 0.88, r=0.03)
    t.wear(SLATE_D, n=3, w=1.4)


def concrete_tile(t, rng, h=1.0, weeds=True, steps=0):
    t.fill(CONC)
    # 3 flat value bands as patches
    for i in range(5):
        pts = [(rng.uniform(0, 1), rng.uniform(0, ht)) for ht in (h, h, h, h) for _ in [0]]
        u0 = rng.uniform(0, 0.7); v0 = rng.uniform(0, 0.7 * h)
        pts = [(u0, v0), (u0 + rng.uniform(0.15, 0.4), v0 + rng.uniform(-0.05, 0.05)),
               (u0 + rng.uniform(0.2, 0.5), v0 + rng.uniform(0.1, 0.28)), (u0 - rng.uniform(0.0, 0.08), v0 + rng.uniform(0.12, 0.3))]
        t.poly([(min(max(u, 0.0), 1.0), min(max(v, 0.0), h)) for u, v in pts],
               jit(rng.choice([CONC_L, CONC_D, mix(CONC, CONC_L, 0.4)]), rng, 6))
    # cracks
    for i in range(3):
        u, v = rng.uniform(0.1, 0.7), rng.uniform(0.1, 0.6 * h)
        pts = [(u, v)]
        for k in range(4):
            u += rng.uniform(0.04, 0.14); v += rng.uniform(-0.05, 0.08)
            pts.append((min(u, 0.98), min(max(v, 0.02), h - 0.02)))
        t.line(pts, mix(CONC_D, INK, 0.4), 1.6)
    t.hatch(0.03, 0.12 * h, 0.97, 0.8 * h, mix(CONC_D, INK, 0.3), max(6, int(14 * t.w / 100)), length=0.10, ang=-0.75, w=1.2)
    if weeds:
        for i in range(5):
            u = rng.uniform(0.02, 0.9)
            v = rng.uniform(0.78 * h, 0.9 * h)
            t.ell(u, v, rng.uniform(0.03, 0.08) * t.w / max(t.w, t.h), 0.05 * t.h / max(t.w, t.h) + 0.02, WEED_D if i % 2 else WEED)
        t.hatch(0.02, 0.82 * h, 0.98, 0.98 * h, INK, max(4, int(9 * t.w / 100)), length=0.08, ang=-0.9, w=1.2)
    t.wear(CONC_D, n=3, w=1.4)


def stone_band_tile(t, rng, blocks=6):
    t.fill(CREAM)
    for i in range(blocks):
        u0, u1 = i / float(blocks), (i + 1) / float(blocks)
        col = jit(rng.choice([CREAM, CREAM_L, CREAM_D]), rng, 6)
        t.rect(u0 + 0.004, 0.0, u1 - 0.004, 1.0, col)
        t.line([(u1 - 0.004, 0.0), (u1 - 0.004, 1.0)], CREAM_H, 1.8)
        if rng.random() < 0.4:
            t.hatch(u0 + 0.02, 0.2, u1 - 0.02, 0.8, mix(CREAM_H, INK, 0.25), 2, length=0.12, ang=-0.6, w=1.1)
    # top light edge and bottom shadow
    t.rect(0.0, 0.0, 1.0, 0.10, CREAM_L)
    t.rect(0.0, 0.84, 1.0, 1.0, mix(CREAM_D, CONC_D, 0.4))
    t.hatch(0.02, 0.84, 0.98, 0.98, INK, max(4, int(8 * t.w / 100)), length=0.08, ang=-0.85, w=1.2)
    t.wear(RUST, n=3, w=1.3)


def quoin_tile(t, rng, rows=10):
    t.fill(LIMESTONE_D)
    for r in range(rows):
        v0, v1 = r / float(rows), (r + 1) / float(rows)
        if r % 2:
            ua, ub = 0.0, 0.72
        else:
            ua, ub = 0.28, 1.0
        col = jit(rng.choice([LIMESTONE, LIMESTONE_L, LIMESTONE]), rng, 7)
        t.rect(ua, v0 + 0.006, ub, v1 - 0.006, col)
        t.line([(ua, v0 + 0.006), (ub, v0 + 0.006)], LIMESTONE_L, 1.6)
        t.line([(ua, v1 - 0.006), (ub, v1 - 0.006)], LIMESTONE_D, 1.8)
        if rng.random() < 0.45:
            t.hatch(ua + 0.04, v0 + 0.02, ub - 0.04, v1 - 0.02, mix(LIMESTONE_D, INK, 0.35), 3, length=0.12, ang=-0.7, w=1.1)
    t.wear(RUST, n=2, w=1.2)


def window_tile(t, rng):
    t.fill(CREAM)
    # stone frame
    t.rect(0.0, 0.0, 1.0, 0.09, CREAM_L)
    t.rect(0.0, 0.09, 1.0, 0.15, CREAM_D)
    t.rect(0.0, 0.86, 1.0, 1.0, CREAM_L)          # sill
    t.rect(0.0, 0.93, 1.0, 1.0, CREAM_D)
    t.hatch(0.02, 0.0, 0.98, 0.07, CREAM_H, 3, length=0.6, ang=0.0, w=1.0)
    # dusty dark glass with lighter reflection band
    t.rect(0.14, 0.17, 0.86, 0.86, GLASS)
    t.poly([(0.14, 0.17), (0.55, 0.17), (0.30, 0.86), (0.14, 0.86)], GLASS_L)
    t.poly([(0.55, 0.17), (0.70, 0.17), (0.45, 0.86), (0.30, 0.86)], mix(GLASS, GLASS_L, 0.5))
    t.poly([(0.60, 0.55), (0.86, 0.40), (0.86, 0.70), (0.66, 0.86)], GLASS_D)
    t.hatch(0.16, 0.2, 0.84, 0.84, mix(GLASS_D, INK, 0.3), max(4, int(8 * t.w / 100)), length=0.14, ang=-0.9, w=1.2)
    # sash bars
    t.rect(0.47, 0.17, 0.53, 0.86, CREAM_D)
    t.rect(0.14, 0.48, 0.86, 0.54, CREAM_D)
    t.line([(0.47, 0.17), (0.47, 0.86)], CREAM_L, 1.2)
    # crack
    t.line([(0.24, 0.30), (0.36, 0.42), (0.33, 0.60)], CREAM_L, 1.0)
    t.wear(CONC_D, n=2, w=1.2)


def door_tile(t, rng, ped=False, side=False):
    t.fill(DOOR)
    # stone lintel at top
    t.rect(0.0, 0.0, 1.0, 0.085, CREAM_L)
    t.rect(0.0, 0.085, 1.0, 0.11, CREAM_D)
    t.hatch(0.03, 0.0, 0.97, 0.09, CREAM_H, 2, length=0.5, ang=0.0, w=1.1)
    # frame
    t.rect(0.06, 0.11, 0.94, 0.94, DOOR_D)
    t.rect(0.11, 0.14, 0.89, 0.92, DOOR)
    # leaf 3 value bands
    t.poly([(0.11, 0.14), (0.50, 0.14), (0.30, 0.92), (0.11, 0.92)], DOOR_L)
    t.poly([(0.55, 0.14), (0.89, 0.14), (0.89, 0.55), (0.72, 0.92), (0.45, 0.92)], mix(DOOR, DOOR_D, 0.35))
    # upper window (dark dusty glass, cracked)
    t.rect(0.22, 0.19, 0.78, 0.46, GLASS_D)
    t.rect(0.22, 0.19, 0.78, 0.26, GLASS)
    t.poly([(0.24, 0.20), (0.46, 0.20), (0.30, 0.45), (0.22, 0.45)], GLASS_L)
    t.hatch(0.24, 0.30, 0.76, 0.45, mix(GLASS_D, INK, 0.3), 4, length=0.16, ang=-0.9, w=1.1)
    t.line([(0.38, 0.28), (0.52, 0.36), (0.48, 0.44)], CREAM_D, 1.1)
    t.line([(0.52, 0.36), (0.68, 0.40)], CREAM_D, 1.0)
    # lower panels
    t.rect(0.20, 0.52, 0.80, 0.86, DOOR_D)
    t.rect(0.24, 0.55, 0.76, 0.72, mix(DOOR, DOOR_D, 0.45))
    t.rect(0.24, 0.76, 0.76, 0.83, DOOR_L)
    t.hatch(0.26, 0.56, 0.74, 0.82, mix(DOOR_D, INK, 0.35), 4, length=0.16, ang=-0.8, w=1.1)
    # kick plate + brass handle
    t.rect(0.14, 0.845, 0.86, 0.915, mix(DOOR_D, STEEL_D, 0.5))
    t.rect(0.70, 0.49, 0.77, 0.55, BRASS)
    t.rect(0.72, 0.50, 0.75, 0.53, BRASS_L)
    # concrete threshold strip at the base
    t.rect(0.0, 0.94, 1.0, 1.0, CONC)
    t.rect(0.0, 0.97, 1.0, 1.0, CONC_D)
    t.hatch(0.04, 0.94, 0.96, 0.99, INK, max(4, int(8 * t.w / 100)), length=0.08, ang=-0.9, w=1.2)
    t.wear(RUST, n=3, w=1.3)
    t.hatch(0.12, 0.3, 0.88, 0.9, mix(DOOR_D, INK, 0.3), max(4, int(6 * t.w / 100)), length=0.12, ang=-0.7, w=1.0)


def baydoor_tile(t, rng):
    t.fill(CREAM_D)
    cols, rows = 5, 5
    t.rect(0.0, 0.0, 1.0, 0.035, mix(CREAM_D, CONC_D, 0.5))  # top track shadow
    for r in range(rows):
        for c in range(cols):
            u0 = 0.04 + c * 0.184; u1 = u0 + 0.172
            v0 = 0.05 + r * 0.182; v1 = v0 + 0.170
            if r == 2:
                # dark dusty glazing row with broken panes
                t.rect(u0, v0, u1, v1, GLASS_D)
                t.rect(u0, v0, u1, v0 + 0.05, GLASS)
                t.poly([(u0 + 0.02, v0 + 0.02), (u0 + 0.10, v0 + 0.02), (u0 + 0.05, v1 - 0.02), (u0 + 0.02, v1 - 0.02)], GLASS_L)
                if (r + c) % 2 == 0:
                    t.line([(u0 + 0.03, v0 + 0.04), (u0 + 0.09, v0 + 0.09), (u0 + 0.06, v1 - 0.03)], CREAM_L, 1.1)
                    t.line([(u0 + 0.09, v0 + 0.09), (u0 + 0.14, v0 + 0.05)], CREAM_D, 1.0)
                t.hatch(u0 + 0.01, v0 + 0.02, u1 - 0.01, v1 - 0.02, mix(GLASS_D, INK, 0.3), 3, length=0.08, ang=-0.8, w=1.1)
                t.rect(u0 - 0.012, v0 - 0.012, u1 + 0.012, v0, CREAM_D)
                t.rect(u0 - 0.012, v1, u1 + 0.012, v1 + 0.012, CREAM)
                continue
            p = rng.random()
            col = jit(CREAM_L if p < 0.28 else (CREAM_D if p < 0.48 else CREAM), rng, 6)
            t.rect(u0, v0, u1, v1, col)
            # bevel
            t.line([(u0, v0), (u1, v0)], CREAM_L, 1.3)
            t.line([(u0, v0), (u0, v1)], CREAM_L, 1.1)
            t.line([(u0, v1), (u1, v1)], mix(CREAM_D, CREAM_H, 0.5), 1.5)
            t.line([(u1, v0), (u1, v1)], mix(CREAM_D, CREAM_H, 0.5), 1.5)
            # weather patches / rust chips inside panel
            if rng.random() < 0.55:
                ua = rng.uniform(u0 + 0.015, u0 + 0.105); va = rng.uniform(v0 + 0.02, v0 + 0.10)
                t.poly([(ua, va), (ua + 0.030, va + 0.008), (ua + 0.045, va + 0.035), (ua + 0.020, va + 0.055), (ua - 0.008, va + 0.030)],
                       jit(rng.choice([mix(RUST, CREAM_D, 0.35), CREAM_D, mix(CREAM_D, CONC, 0.5)]), rng, 7))
            if rng.random() < 0.4:
                t.hatch(u0 + 0.02, v0 + 0.03, u1 - 0.02, v1 - 0.03, mix(CREAM_H, INK, 0.25), 3, length=0.07, ang=-0.8, w=1.1)
        # row seams
        t.line([(0.02, 0.05 + (r + 1) * 0.182 - 0.008), (0.98, 0.05 + (r + 1) * 0.182 - 0.008)], mix(CREAM_D, CONC_D, 0.6), 1.8)
    # painted digits: sheet shows "1" in row 1 and row 3, centre column
    try:
        f1 = ImageFont.truetype(FONT_BOLD, int(t.h * 0.17))
    except Exception:
        f1 = ImageFont.load_default()
    for r in (1, 3):
        cx = t.x0 + (0.04 + 2 * 0.184 + 0.086) * t.w
        cy = t.y0 + (0.05 + r * 0.182 + 0.086) * t.h
        t.d.text((cx, cy), "1", font=f1, fill=(84, 60, 44), anchor="mm", stroke_width=1, stroke_fill=(70, 50, 38))
    # bottom dirt band + weeds
    t.rect(0.0, 0.955, 1.0, 1.0, mix(CONC, CREAM_D, 0.35))
    t.hatch(0.03, 0.90, 0.97, 0.99, INK, 8, length=0.06, ang=-0.95, w=1.3)
    t.wear(RUST, n=5, w=1.4)


def rolldoor_tile(t, rng):
    t.fill(CREAM)
    for i in range(6):
        v0 = i / 6.0
        t.rect(0.0, v0, 1.0, v0 + 0.055, CREAM_L if i % 2 else CREAM)
        t.rect(0.0, v0 + 0.145, 1.0, (i + 1) / 6.0, CREAM_D)
        t.line([(0.0, v0 + 0.165), (1.0, v0 + 0.165)], CREAM_H, 1.8)
        t.line([(0.0, v0 + 0.02), (1.0, v0 + 0.02)], CREAM_L, 1.4)
    t.hatch(0.02, 0.1, 0.98, 0.95, CREAM_H, max(6, int(16 * t.w / 100)), length=0.10, ang=-0.8, w=1.1)
    t.blobs(RUST, 5, 0.05, 0.1, 0.95, 0.9, r=0.04)
    t.blobs(mix(CREAM_D, CONC_D, 0.5), 5, 0.05, 0.1, 0.95, 0.9, r=0.05)
    try:
        f2 = ImageFont.truetype(FONT_BOLD, int(t.h * 0.46))
    except Exception:
        f2 = ImageFont.load_default()
    t.d.text((t.x0 + 0.5 * t.w, t.y0 + 0.5 * t.h), "2", font=f2, fill=(96, 72, 54), anchor="mm")
    t.hatch(0.02, 0.86, 0.98, 0.99, INK, 8, length=0.06, ang=-0.9, w=1.2)
    t.wear(RUST, n=4, w=1.3)


def sign_tile(t, rng):
    t.fill(CREAM)
    # weathered painted board: 3 value bands, streaks, chips, border
    t.rect(0.0, 0.0, 1.0, 0.14, CREAM_L)
    t.rect(0.0, 0.72, 1.0, 0.88, CREAM_D)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(CREAM_D, CONC_D, 0.5))
    for i in range(14):
        u = rng.uniform(0.02, 0.95); v = rng.uniform(0.08, 0.86)
        t.ell(u, v, rng.uniform(0.005, 0.02), rng.uniform(0.02, 0.08),
              jit(rng.choice([CREAM_D, RUST, mix(CREAM, CONC, 0.4)]), rng, 10))
    t.hatch(0.01, 0.05, 0.99, 0.95, CREAM_H, 26, length=0.08, ang=-0.15, w=1.1, jitter=0.3)
    t.hatch(0.01, 0.82, 0.99, 0.97, INK, 12, length=0.06, ang=-0.9, w=1.3)
    # border line
    for (u0, v0, u1, v1) in ((0.012, 0.06, 0.988, 0.06), (0.012, 0.90, 0.988, 0.90),
                            (0.012, 0.06, 0.012, 0.90), (0.988, 0.06, 0.988, 0.90)):
        t.line([(u0, v0), (u1, v1)], mix(CREAM_H, INK, 0.3), 1.6)
    # lettering from the sheet's own sign art: "FIRE STATION" dark, "No. 2" red
    def _fit(text, start, maxw, maxfs):
        fs2 = maxfs
        while fs2 > 8:
            f = ImageFont.truetype(FONT_BOLD if text.startswith("No") else FONT_SERIF, fs2)
            if t.d.textlength(text, font=f) <= maxw:
                return f, fs2
            fs2 -= 1
        return ImageFont.load_default(), 8
    ty = t.y0 + 0.50 * t.h
    f_main, _ = _fit("FIRE STATION", 0.06, 0.70 * t.w, int(t.h * 0.56))
    f_no, _ = _fit("No. 2", 0.80, 0.160 * t.w, int(t.h * 0.44))
    t.d.text((t.x0 + 0.06 * t.w, ty), "FIRE STATION", font=f_main, fill=(72, 54, 42), anchor="lm",
             stroke_width=1, stroke_fill=(72, 54, 42))
    t.d.text((t.x0 + 0.955 * t.w, ty), "No. 2", font=f_no, fill=(177, 72, 59), anchor="rm",
             stroke_width=1, stroke_fill=(150, 60, 50))
    # chips over the letters (worn paint)
    for i in range(10):
        t.ell(rng.uniform(0.04, 0.96), rng.uniform(0.30, 0.70), rng.uniform(0.002, 0.006), rng.uniform(0.02, 0.06), jit(CREAM, rng, 5))
    t.wear(RUST, n=5, w=1.4)


def emblem_tile(t, rng):
    t.fill(CREAM)
    t.rect(0.0, 0.0, 1.0, 0.10, CREAM_L)
    t.rect(0.0, 0.86, 1.0, 1.0, CREAM_D)
    t.hatch(0.03, 0.06, 0.97, 0.95, CREAM_H, 10, length=0.10, ang=-0.6, w=1.1)
    cx, cy = 0.5, 0.5
    # outer ring + weathered cream disc
    t.ell(cx, cy, 0.36, 0.36, mix(LIMESTONE_D, CREAM_H, 0.4))
    t.ell(cx, cy, 0.335, 0.335, CREAM_L)
    t.ring(cx, cy, 0.335, 0.335, INK, 2.0)
    # 4 red cross arms on diagonals (maltese style)
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        p_in = 0.07; p_out = 0.315
        wi, wo = 0.055, 0.135
        pts = [(cx + ca * p_in - nx * wi, cy + sa * p_in - ny * wi),
               (cx + ca * p_out - nx * wo, cy + sa * p_out - ny * wo),
               (cx + ca * p_out + nx * wo, cy + sa * p_out + ny * wo),
               (cx + ca * p_in + nx * wi, cy + sa * p_in + ny * wi)]
        t.poly(pts, RED)
        # light upper facet + dark hatch on each arm
        pts2 = [pts[0], pts[1], ((pts[1][0] + pts[2][0]) * 0.5, (pts[1][1] + pts[2][1]) * 0.5), pts[3]]
        t.poly(pts2, RED_L)
        t.line(pts + [pts[0]], mix(RED_D, INK, 0.4), 1.6)
        t.hatch(min(p[0] for p in pts) + 0.02, min(p[1] for p in pts) + 0.02,
                max(p[0] for p in pts) - 0.02, max(p[1] for p in pts) - 0.02, mix(RED_D, INK, 0.3), 3, length=0.07, ang=-0.8, w=1.1)
    # brass ring + cream centre + red core
    t.ell(cx, cy, 0.145, 0.145, BRASS)
    t.ring(cx, cy, 0.145, 0.145, BRASS_D, 1.8)
    t.ell(cx, cy, 0.115, 0.115, CREAM_L)
    t.ell(cx, cy, 0.06, 0.06, RED)
    t.ell(cx, cy, 0.03, 0.03, BRASS_L)
    t.ring(cx, cy, 0.06, 0.06, RED_D, 1.4)
    # chips worn to cream
    t.blobs(CREAM, 7, 0.12, 0.12, 0.88, 0.88, r=0.04)
    t.hatch(0.14, 0.12, 0.86, 0.88, mix(CREAM_H, INK, 0.3), 8, length=0.08, ang=-0.7, w=1.1)
    t.wear(RUST, n=3, w=1.3)


def lamp_tile(t, rng):
    t.fill(BRASS_D)
    if t.w > t.h:
        t.poly([(0.06, 0.10), (0.94, 0.10), (0.70, 0.52), (0.30, 0.52)], BRASS)
        t.poly([(0.06, 0.10), (0.50, 0.10), (0.44, 0.52), (0.30, 0.52)], BRASS_L)
        t.rect(0.28, 0.52, 0.72, 0.86, mix(CREAM, BRASS_L, 0.5))
        t.rect(0.28, 0.74, 0.72, 0.86, mix(CREAM_D, CONC, 0.5))
        t.hatch(0.30, 0.55, 0.70, 0.85, mix(BRASS_D, INK, 0.3), 4, length=0.08, ang=-0.8, w=1.1)
    else:
        t.poly([(0.05, 0.12), (0.95, 0.12), (0.70, 0.50), (0.30, 0.50)], BRASS)
        t.poly([(0.05, 0.12), (0.50, 0.12), (0.44, 0.50), (0.30, 0.50)], BRASS_L)
        t.rect(0.26, 0.50, 0.74, 0.86, mix(CREAM, BRASS_L, 0.5))
        t.rect(0.26, 0.74, 0.74, 0.86, mix(CREAM_D, CONC, 0.5))
        t.hatch(0.28, 0.52, 0.72, 0.85, mix(BRASS_D, INK, 0.3), 5, length=0.08, ang=-0.8, w=1.1)
    t.hatch(0.06, 0.10, 0.94, 0.45, mix(BRASS_D, INK, 0.4), 5, length=0.10, ang=-0.4, w=1.2)
    t.wear(RUST, n=2, w=1.2)


def steel_tile(t, rng):
    t.fill(STEEL)
    t.poly([(0.0, 0.0), (0.55, 0.0), (0.35, 1.0), (0.0, 1.0)], STEEL_L)
    t.rect(0.0, 0.74, 1.0, 1.0, STEEL_D)
    t.rect(0.0, 0.70, 1.0, 0.76, RUST)
    t.hatch(0.03, 0.08, 0.97, 0.92, mix(STEEL_D, INK, 0.35), max(4, int(7 * t.w / 100)), length=0.12, ang=-0.8, w=1.2)
    t.hatch(0.03, 0.72, 0.97, 0.98, INK, max(3, int(5 * t.w / 100)), length=0.07, ang=-0.9, w=1.2)
    for r in range(3):
        t.ell(rng.uniform(0.2, 0.8), rng.uniform(0.15, 0.6), 0.03 * t.w / max(t.w, t.h), 0.03, STEEL_L)
        t.ring(rng.uniform(0.2, 0.8), rng.uniform(0.15, 0.6), 0.03, 0.03, STEEL_D, 1.2)
    t.wear(RUST, n=2, w=1.2)


def rail_tile(t, rng):
    # reads as 2 horizontal railing bars over dark gaps
    t.fill((84, 86, 82))
    for (v0, v1) in ((0.0, 0.26), (0.40, 0.62), (0.78, 1.0)):
        t.rect(0.0, v0, 1.0, v1, STEEL_L)
        t.rect(0.0, v0 + (v1 - v0) * 0.55, 1.0, v1, STEEL)
        t.line([(0.0, v1 - 0.02), (1.0, v1 - 0.02)], STEEL_D, 1.8)
    t.hatch(0.02, 0.02, 0.98, 0.98, mix(STEEL_D, INK, 0.3), max(4, int(8 * t.w / 100)), length=0.08, ang=-0.8, w=1.1)
    t.blobs(RUST, 3, 0.05, 0.05, 0.95, 0.95, r=0.04)


def redbox_tile(t, rng):
    t.fill(RED)
    t.poly([(0.0, 0.0), (0.55, 0.0), (0.35, 1.0), (0.0, 1.0)], RED_L)
    t.rect(0.0, 0.80, 1.0, 1.0, RED_D)
    t.rect(0.08, 0.08, 0.92, 0.88, mix(RED_D, INK, 0.25))
    t.rect(0.12, 0.12, 0.88, 0.84, RED)
    t.ell(0.5, 0.42, 0.20, 0.22, CREAM_L)
    t.ring(0.5, 0.42, 0.20, 0.22, INK, 1.8)
    t.ell(0.5, 0.42, 0.09, 0.10, RED_D)
    t.rect(0.44, 0.60, 0.56, 0.72, BRASS)
    t.hatch(0.10, 0.55, 0.90, 0.86, mix(RED_D, INK, 0.35), 5, length=0.09, ang=-0.8, w=1.2)
    t.hatch(0.04, 0.82, 0.96, 0.98, INK, 4, length=0.07, ang=-0.9, w=1.2)
    t.wear(RUST, n=3, w=1.3)


def elecbox_tile(t, rng):
    t.fill(STEEL)
    t.poly([(0.0, 0.0), (0.6, 0.0), (0.4, 1.0), (0.0, 1.0)], STEEL_L)
    t.rect(0.08, 0.06, 0.92, 0.78, mix(STEEL, STEEL_D, 0.35))
    t.rect(0.12, 0.10, 0.88, 0.74, STEEL)
    t.rect(0.12, 0.14, 0.88, 0.24, STEEL_L)
    t.ell(0.5, 0.5, 0.06, 0.06, STEEL_L)
    t.ring(0.5, 0.5, 0.06, 0.06, STEEL_D, 1.4)
    t.rect(0.45, 0.86, 0.55, 1.0, STEEL_D)
    t.rect(0.20, 0.95, 0.80, 1.0, RUST)
    t.hatch(0.10, 0.30, 0.90, 0.80, mix(STEEL_D, INK, 0.3), 5, length=0.08, ang=-0.8, w=1.2)
    t.wear(RUST, n=3, w=1.3)


def interior_tile(t, rng):
    t.fill(mix(INTERIOR_D, INK, 0.08))
    rows, cols = 12, 6
    for r in range(rows):
        v0, v1 = r / float(rows), (r + 1) / float(rows)
        off = 0.5 / cols if r % 2 else 0.0
        for c in range(-1, cols + 1):
            u0, u1 = (c + off) / cols, (c + 1 + off) / cols
            u0c, u1c = max(0.0, u0 + 0.003), min(1.0, u1 - 0.003)
            if u1c - u0c < 0.01:
                continue
            p = rng.random()
            col = jit(INTERIOR_D if p < 0.3 else (INTERIOR_L if p < 0.55 else INTERIOR), rng, 8)
            t.rect(u0c, v0 + 0.004, u1c, v1 - 0.004, col)
    t.hatch(0.03, 0.1, 0.97, 0.95, mix(INTERIOR_D, INK, 0.35), max(6, int(12 * t.w / 100)), length=0.12, ang=-0.8, w=1.3)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(INTERIOR_D, CONC_D, 0.4))
    t.wear(RUST, n=3, w=1.2)


def truck_tile(t, rng):
    t.fill(TRUCK)
    # dusty faded red fire truck front: windshield band, grille, headlights
    t.poly([(0.0, 0.0), (0.55, 0.0), (0.35, 1.0), (0.0, 1.0)], TRUCK_L)
    t.rect(0.0, 0.78, 1.0, 1.0, TRUCK_D)
    # dusty windshield band
    t.rect(0.14, 0.10, 0.86, 0.34, GLASS_D)
    t.rect(0.14, 0.10, 0.86, 0.17, GLASS)
    t.poly([(0.16, 0.12), (0.42, 0.12), (0.28, 0.32), (0.16, 0.32)], GLASS_L)
    t.line([(0.50, 0.10), (0.50, 0.34)], TRUCK_D, 2.0)
    t.hatch(0.16, 0.16, 0.84, 0.32, mix(GLASS_D, INK, 0.3), 4, length=0.10, ang=-0.8, w=1.1)
    # cream stripe
    t.rect(0.0, 0.44, 1.0, 0.50, mix(CREAM_D, TRUCK, 0.25))
    # grille
    t.rect(0.26, 0.54, 0.74, 0.80, (70, 62, 56))
    for i in range(4):
        v = 0.57 + i * 0.06
        t.rect(0.29, v, 0.71, v + 0.025, STEEL_L)
    # headlights
    for u in (0.10, 0.90):
        t.ell(u, 0.62, 0.07, 0.07, CREAM_L)
        t.ring(u, 0.62, 0.07, 0.07, TRUCK_D, 1.6)
    # bumper
    t.rect(0.0, 0.86, 1.0, 1.0, STEEL)
    t.rect(0.0, 0.94, 1.0, 1.0, STEEL_D)
    t.hatch(0.04, 0.86, 0.96, 0.99, INK, 6, length=0.07, ang=-0.9, w=1.2)
    t.blobs(mix(TRUCK, CONC, 0.45), 7, 0.05, 0.1, 0.95, 0.85, r=0.05)
    t.hatch(0.05, 0.12, 0.95, 0.84, mix(TRUCK_D, INK, 0.3), 7, length=0.10, ang=-0.7, w=1.2)
    t.wear(RUST, n=4, w=1.4)


def generator_tile(t, rng):
    t.fill(STEEL)
    t.poly([(0.0, 0.0), (0.5, 0.0), (0.3, 1.0), (0.0, 1.0)], STEEL_L)
    t.rect(0.0, 0.84, 1.0, 1.0, STEEL_D)
    # top vent grille
    t.rect(0.10, 0.06, 0.62, 0.24, (72, 70, 64))
    for i in range(4):
        v = 0.08 + i * 0.04
        t.rect(0.13, v, 0.59, v + 0.018, STEEL_L)
    # round gauge
    t.ell(0.80, 0.15, 0.11, 0.11, CREAM_L)
    t.ring(0.80, 0.15, 0.11, 0.11, STEEL_D, 2.0)
    t.line([(0.80, 0.15), (0.86, 0.10)], RED_D, 1.6)
    # side panel doors
    t.rect(0.08, 0.34, 0.56, 0.80, mix(STEEL, STEEL_D, 0.35))
    t.rect(0.11, 0.37, 0.53, 0.77, STEEL)
    t.rect(0.11, 0.37, 0.53, 0.46, STEEL_L)
    t.ring(0.20, 0.56, 0.04, 0.04, STEEL_D, 1.4)
    t.rect(0.62, 0.34, 0.92, 0.80, mix(STEEL, STEEL_D, 0.35))
    t.rect(0.65, 0.37, 0.89, 0.77, mix(STEEL, STEEL_D, 0.2))
    t.line([(0.62, 0.34), (0.92, 0.80)], RUST, 1.6)
    # rust and grime at base
    t.rect(0.0, 0.78, 1.0, 0.86, RUST)
    t.blobs(RUST, 6, 0.05, 0.55, 0.95, 0.9, r=0.05)
    t.hatch(0.04, 0.30, 0.96, 0.96, mix(STEEL_D, INK, 0.35), 10, length=0.10, ang=-0.8, w=1.2)
    t.hatch(0.04, 0.84, 0.96, 0.99, INK, 6, length=0.07, ang=-0.9, w=1.2)
    t.wear(RUST, n=4, w=1.3)


def tank_tile(t, rng):
    t.fill((142, 139, 130))
    t.poly([(0.0, 0.0), (1.0, 0.0), (1.0, 0.30), (0.0, 0.42)], (168, 164, 152))
    t.rect(0.0, 0.64, 1.0, 1.0, (112, 108, 100))
    # two strap bands and seam lines
    for u0 in (0.22, 0.72):
        t.rect(u0, 0.0, u0 + 0.05, 1.0, STEEL_D)
        t.line([(u0 + 0.05, 0.0), (u0 + 0.05, 1.0)], STEEL, 1.4)
    for v in (0.34, 0.66):
        t.line([(0.0, v), (1.0, v)], (100, 96, 88), 1.4)
    # rust patches along lower half + hatch
    t.blobs(RUST, 7, 0.05, 0.45, 0.95, 0.9, r=0.07)
    t.blobs(RUST_D, 5, 0.08, 0.6, 0.92, 0.92, r=0.05)
    t.hatch(0.04, 0.12, 0.96, 0.92, mix(STEEL_D, INK, 0.35), 12, length=0.12, ang=-0.75, w=1.2)
    t.hatch(0.04, 0.76, 0.96, 0.98, INK, 7, length=0.08, ang=-0.9, w=1.2)
    # filler cap collar painted top centre
    t.ell(0.5, 0.16, 0.08, 0.08, STEEL)
    t.ring(0.5, 0.16, 0.08, 0.08, STEEL_D, 1.6)
    t.wear(RUST, n=4, w=1.4)


def paint_tile(name, t, rng):
    if name == "Roof_Flat":
        slate_tile(t, rng, seams=8, rows=6, dust=True)
    elif name == "Tower_Roof":
        slate_tile(t, rng, seams=4, rows=5, dust=False)
        for i in range(4):
            t.line([(0.5, 0.0), (i / 4.0, 1.0)], SLATE_D, 2.0)
    elif name in ("Cornice_F", "Cornice_B", "Cornice_W", "Cornice_E", "Tower_Band", "Parapet_Cap_C"):
        stone_band_tile(t, rng, blocks=6 if t.w >= 100 else 3)
    elif name in ("Parapet_F", "Parapet_B", "Parapet_W", "Parapet_E", "Raised_Parapet"):
        # stone cap band on top, brick below
        brick_tile(t, rng, rows=2, cols=10 if t.w >= t.h else 2, weeds=False)
        t.rect(0.0, 0.0, 1.0, 0.28, CREAM_L)
        t.rect(0.0, 0.28, 1.0, 0.36, CREAM_D)
        t.hatch(0.02, 0.0, 0.98, 0.28, CREAM_H, 6, length=0.2, ang=0.0, w=1.1)
        t.hatch(0.02, 0.62, 0.98, 0.98, INK, 5, length=0.08, ang=-0.9, w=1.2)
    elif name == "Tower_Shaft":
        brick_tile(t, rng, rows=28, cols=6, weeds=True, louver=True, quoins=True)
    elif name == "Tower_Belfry":
        t.fill((88, 74, 62))
        # tall louver slats top and bottom half
        for (v0, v1) in ((0.06, 0.46), (0.54, 0.94)):
            t.rect(0.10, v0, 0.90, v1, (62, 52, 44))
            ns = 7
            for i in range(ns):
                va = v0 + (v1 - v0) * (i + 0.25) / ns
                t.rect(0.13, va, 0.87, va + (v1 - v0) / ns * 0.42, (156, 140, 116))
                t.line([(0.13, va + (v1 - v0) / ns * 0.55), (0.87, va + (v1 - v0) / ns * 0.55)], INK, 1.4)
            t.line([(0.10, v0), (0.90, v0)], LIMESTONE, 2.0)
            t.line([(0.10, v1), (0.90, v1)], LIMESTONE, 2.0)
            t.hatch(0.12, v0 + 0.06, 0.88, v1 - 0.02, mix(LIMESTONE_D, INK, 0.45), 5, length=0.08, ang=-0.5, w=1.2)
        t.wear(RUST, n=2, w=1.2)
    elif name.startswith("Quoin_"):
        quoin_tile(t, rng, rows=10)
    elif name in ("Wall_E", "Wall_W", "Wall_Back", "Front_Bay1_Header", "Front_Bay2_Header"):
        brick_tile(t, rng, rows=22 if name.startswith("Wall") else 7, cols=14 if name.startswith("Wall") else 10, weeds=True)
    elif name.startswith("Front_Pier_"):
        brick_tile(t, rng, rows=22, cols=4, weeds=True)
    elif name == "Bay1_Door":
        baydoor_tile(t, rng)
    elif name == "Bay2_RollDoor":
        rolldoor_tile(t, rng)
    elif name in ("Bay2_Wall_A", "Bay2_Wall_B", "Bay2_Back", "Bay2_Ceiling"):
        interior_tile(t, rng)
    elif name == "Truck_Body":
        truck_tile(t, rng)
    elif name == "Pedestrian_Door":
        door_tile(t, rng, ped=True)
    elif name.startswith("Side_Door_"):
        door_tile(t, rng, side=True)
    elif name.startswith("Win_"):
        window_tile(t, rng)
    elif name in ("Lamp_Front", "Lamp_E"):
        lamp_tile(t, rng)
    elif name == "Alarm_Box":
        redbox_tile(t, rng)
    elif name == "Electric_Box":
        elecbox_tile(t, rng)
    elif name == "Sign_Board":
        sign_tile(t, rng)
    elif name == "Emblem_Board":
        emblem_tile(t, rng)
    elif name == "Foundation":
        concrete_tile(t, rng, weeds=True)
    elif name in ("Step_E1", "Step_E2", "Pad_Gen"):
        concrete_tile(t, rng, weeds=True, steps=1)
    elif name == "Generator":
        generator_tile(t, rng)
    elif name == "Tank":
        tank_tile(t, rng)
    elif name in ("Saddle_1", "Saddle_2", "Tank_Cap", "Lamp_Front_Arm", "Lamp_E_Arm",
                  "Front_Lamp_1", "Front_Lamp_2", "Downspout_E1", "Downspout_E2", "Downspout_W1"):
        steel_tile(t, rng)
    elif name.startswith("Tower_Rail_") or name.startswith("Tower_Post_"):
        rail_tile(t, rng)
    elif name == "Tower_Deck":
        steel_tile(t, rng)
    else:
        raise RuntimeError("no painter for " + name)


def luma_floor(im, floor=50):
    px = im.convert("RGB")
    g = px.convert("L")
    import numpy as np
    Lv = np.asarray(g, dtype=np.float32)
    rgb = np.asarray(px, dtype=np.float32).copy()
    mask = Lv < floor
    if mask.any():
        cur = np.maximum(Lv[mask], 1.0)
        scale = floor / cur
        rgb[mask] = np.clip(rgb[mask] * scale[:, None] + 4.0, 0, 255)
    return Image.fromarray(rgb.astype("uint8"), "RGB")


def main():
    rects = L.tile_rects()
    im = Image.new("RGB", (L.ATLAS, L.ATLAS), (96, 92, 86))
    dr = ImageDraw.Draw(im)
    for idx, p in enumerate(L.PARTS):
        name = p[0]
        rng = random.Random(1000 + idx * 17 + sum(ord(c) for c in name))
        t = T(dr, rects[name], rng)
        paint_tile(name, t, rng)
    im = luma_floor(im, 50)
    im.save(OUT)
    g = im.convert("L")
    import numpy as np
    gv = np.asarray(g, dtype=np.float32)
    print("ATLAS %s %dx%d minL=%d maxL=%d meanL=%.1f" % (OUT, im.size[0], im.size[1], int(gv.min()), int(gv.max()), float(gv.mean())))
    tiles = []
    for name, (x0, y0, x1, y1) in rects.items():
        tv = gv[y0:y1, x0:x1]
        tiles.append((float(tv.mean()), name))
    tiles.sort()
    print("DARKEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[:6]))
    print("BRIGHTEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[-6:]))


if __name__ == "__main__":
    main()
