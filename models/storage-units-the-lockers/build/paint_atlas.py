"""# fixpass1-storage-units-the-lockers-atlas
Hand-painted 1024 px atlas for storage-units-the-lockers (system Python + PIL).

26 tiles: Ground_Apron, Block_Body, Block_Roof 256 px; Door_Rollup_1..5,
Fence_Panel_1, Fence_Panel_2, Gate_Leaf 192 px; Door_Side, Fascia_Front 160 px;
Roof_Vent_1..4, Bollard_1..3, Door_Light, Fence_Post_1..4, Gate_Padlock 128 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec rows; no lettering, no unit numbers, no padlock markings,
no 'THE LOCKERS' sign (door number plates are blank painted rectangles, paint
only); roof is mid brown weathered metal (#8C7A64 / #6A5040 with light and
rust paint), never near-black; the door light is warm lens paint, no emission.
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
                   "storage-units-the-lockers-paint.png")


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


def bands_u(t, col, rng, light, dark):
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (0.30, 0), (0.34, 1), (0, 1)], light)
    t.poly([(0.66, 0), (1, 0), (1, 1), (0.62, 1)], dark)


def grain_h(t, col, light, dark, rng, n=12, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    for _ in range(n):
        v = rng.uniform(v0 + 0.04, v1 - 0.04)
        a = rng.uniform(u0, u0 + (u1 - u0) * 0.45)
        ln = rng.uniform(0.22, 0.50) * (u1 - u0)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(a, v), (a + ln * 0.5, v + rng.uniform(-0.03, 0.03)),
                (a + ln, v + rng.uniform(-0.02, 0.02))], c, rng.uniform(1.0, 2.0))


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


# ------------------------------------------------------------------ palette --
GRAVEL = H("#B4B2A6")
WEEDS = H("#6E7048")
CREAM = H("#D6C3A3")
RIB = H("#A8946F")
RUST = H("#A6512A")
ROOF = H("#8C7A64")
ROOF_D = H("#6A5040")
RUST_L = H("#C97A3F")
SAGE = H("#6E7048")
SLAT = H("#4E5434")
VENT = H("#8B939C")
IRON = H("#56606A")
RUST_D = H("#6E3320")
BRASS = H("#C9AA56")


# ------------------------------------------------------------------ painters -
def paint_ground(t, col, rng):
    light = mix(col, (238, 236, 226), 0.46)
    dark = mix(col, ROOF_D, 0.52)
    deep = mix(ROOF_D, (26, 22, 18), 0.46)
    weed_l = mix(WEEDS, (170, 176, 120), 0.42)
    weed_d = mix(WEEDS, (26, 32, 18), 0.46)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.30), (0, 0.36)], mix(col, (238, 236, 226), 0.26))
    t.poly([(0, 0.66), (1, 0.60), (1, 1), (0, 1)], dark)
    # gravel pebbles all over
    for _ in range(90):
        cu = rng.uniform(0.02, 0.98)
        cv = rng.uniform(0.02, 0.98)
        r = rng.uniform(0.008, 0.022)
        t.ell(cu + 0.004, cv + 0.006, r * 1.1, r * 0.8, deep)
        cc = mix(col, light if rng.random() < 0.5 else dark, rng.uniform(0.25, 0.60))
        t.ell(cu, cv, r, r * 0.72, cc)
        t.ell(cu - r * 0.2, cv - r * 0.2, r * 0.45, r * 0.32, mix(cc, (255, 252, 240), 0.42))
    # building footprint shadow (u 0.011..0.933, v 0.30..0.95) and fence line (u 0.975)
    t.rect(0.011, 0.30, 0.933, 0.95, mix(dark, deep, 0.30))
    t.rect(0.011, 0.30, 0.933, 0.33, deep)
    t.rect(0.955, 0.05, 0.985, 0.95, mix(dark, deep, 0.26))
    # dirt tracks from the five roll-up doors and the side door to the front edge
    for u in (0.133, 0.283, 0.433, 0.583, 0.733):
        t.rect(u - 0.055, 0.03, u + 0.055, 0.30, mix(dark, col, 0.30))
        t.rect(u - 0.040, 0.03, u + 0.040, 0.30, mix(col, ROOF_D, 0.34))
        t.rect(u - 0.022, 0.03, u + 0.022, 0.30, mix(col, light, 0.30))
        for _ in range(4):
            vv = rng.uniform(0.05, 0.28)
            t.line([(u - 0.045, vv), (u + 0.045, vv + rng.uniform(-0.01, 0.01))], dark, 1.3)
    t.rect(0.867 - 0.028, 0.03, 0.867 + 0.028, 0.30, mix(dark, col, 0.30))
    t.rect(0.867 - 0.016, 0.03, 0.867 + 0.016, 0.30, mix(col, ROOF_D, 0.30))
    # bollard pads (x -7.8, -1.2, 5.5 at z -1.85) and fence post pads
    for u in (0.067, 0.433, 0.806):
        t.ell(u, 0.269, 0.022, 0.030, deep)
        t.ell(u, 0.269, 0.015, 0.022, mix(dark, RUST_D, 0.40))
    for v in (0.05, 0.325, 0.60, 0.8625):
        t.ell(0.975, v, 0.016, 0.022, deep)
    # weeds: along the front edge, back edge, corners, fence line and cracks
    for _ in range(26):
        cu = rng.uniform(0.02, 0.98)
        cv = rng.choice([rng.uniform(0.01, 0.05), rng.uniform(0.95, 0.99), rng.uniform(0.02, 0.98)])
        if cv > 0.2 and cv < 0.9:
            cv = rng.uniform(0.95, 0.99)
        ru = rng.uniform(0.03, 0.08)
        rv = rng.uniform(0.018, 0.040)
        t.ell(cu + 0.006, cv + 0.006, ru, rv, weed_d)
        t.ell(cu, cv, ru, rv, jit(WEEDS, rng, 8))
        t.ell(cu - ru * 0.22, cv - rv * 0.24, ru * 0.56, rv * 0.50, weed_l)
    for _ in range(10):
        cu = rng.uniform(0.03, 0.93)
        cv = rng.uniform(0.04, 0.28)
        ru = rng.uniform(0.02, 0.045)
        rv = rng.uniform(0.012, 0.024)
        t.ell(cu, cv, ru, rv, jit(WEEDS, rng, 8))
        t.ell(cu - ru * 0.2, cv - rv * 0.2, ru * 0.5, rv * 0.5, weed_l)
    t.blobs(mix(WEEDS, col, 0.30), 12, 0.96, 0.06, 0.99, 0.94, 0.014)
    # cracks, hatch, wear
    cracks(t, rng, deep, 4, 0.04, 0.94, 0.04, 0.28, vertical=False)
    t.hatch(0.03, 0.03, 0.97, 0.22, deep, 12, 0.08, -0.65, 1.15)
    t.hatch(0.03, 0.74, 0.97, 0.98, deep, 16, 0.09, -0.70, 1.25)
    t.hatch(0.03, 0.30, 0.97, 0.66, mix(dark, deep, 0.40), 11, 0.08, 0.72, 1.05)
    t.wear(mix(col, light, 0.5), 5, 1.5)


def paint_block_body(t, col, rng):
    light = mix(col, (252, 242, 222), 0.44)
    dark = mix(col, RIB, 0.62)
    deep = mix(RIB, ROOF_D, 0.56)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], light)
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], dark)
    # cream corrugated metal: vertical ribs every 1/16 u with rib shadow #A8946F
    nb = 16
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        w = u1 - u0
        rt = mix(col, light if k % 2 == 0 else dark, rng.uniform(0.06, 0.16))
        t.rect(u0 + 0.004, 0.0, u1 - 0.004, 1.0, rt)
        t.rect(u0 + 0.004, 0.0, u0 + 0.004 + w * 0.20, 1.0, mix(rt, light, 0.42))
        t.rect(u0 + 0.004 + w * 0.20, 0.0, u0 + 0.004 + w * 0.30, 1.0, mix(rt, RIB, 0.66))
        t.line([(u0 + 0.004, 0.0), (u0 + 0.004, 1.0)], deep, 1.6)
        t.line([(u1 - 0.004, 0.0), (u1 - 0.004, 1.0)], deep, 1.6)
        t.line([(u0 + 0.004 + w * 0.30, 0.0), (u0 + 0.004 + w * 0.30, 1.0)], mix(rt, RIB, 0.50), 1.0)
    # horizontal girt seam and panel joints
    for v in (0.52,):
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.42), 1.0)
    for u in (0.25, 0.50, 0.75):
        t.line([(u, 0.0), (u, 1.0)], mix(col, dark, 0.50), 1.5)
    # rust at the base (#A6512A) with streaks rising, and rust spots at the top edge
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, RUST, 0.34))
    t.rect(0.0, 0.965, 1.0, 1.0, mix(RUST_D, deep, 0.34))
    for _ in range(12):
        u = rng.uniform(0.03, 0.95)
        v0 = rng.uniform(0.80, 0.94)
        t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 - rng.uniform(0.10, 0.30))],
               mix(RUST, col, rng.uniform(0.10, 0.42)), rng.uniform(1.3, 2.6))
    for _ in range(8):
        cu = rng.uniform(0.05, 0.92)
        cv = rng.uniform(0.84, 0.97)
        ru = rng.uniform(0.025, 0.06)
        t.ell(cu, cv, ru, ru * 0.62, mix(RUST, RUST_D, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, RUST_L)
    for _ in range(5):
        cu = rng.uniform(0.05, 0.92)
        cv = rng.uniform(0.02, 0.10)
        ru = rng.uniform(0.02, 0.05)
        t.ell(cu, cv, ru, ru * 0.6, mix(RUST, col, 0.30))
    # peeling paint patches (#A8946F) and bare spots
    for _ in range(9):
        u = rng.uniform(0.03, 0.90)
        v = rng.uniform(0.14, 0.80)
        t.rect(u, v, min(0.97, u + rng.uniform(0.03, 0.08)), min(0.84, v + rng.uniform(0.03, 0.07)), RIB)
        t.line([(u, v), (u, min(0.84, v + 0.06))], deep, 1.2)
    # grime under the eave (v < 0.05), streaks, hatch
    t.rect(0.0, 0.0, 1.0, 0.05, mix(dark, deep, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.018, deep)
    for _ in range(7):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.03, 0.12)
        t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 + rng.uniform(0.12, 0.30))],
               mix(col, dark, rng.uniform(0.30, 0.50)), rng.uniform(1.1, 2.1))
    t.blobs(mix(col, light, 0.50), 9, 0.04, 0.06, 0.96, 0.36, 0.026)
    t.blobs(mix(dark, deep, 0.34), 9, 0.04, 0.76, 0.96, 0.98, 0.026)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.12, 0.84)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 250, 236), 0.22), 9, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.84, 0.97, 0.99, deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.40, 0.97, 0.70, mix(dark, deep, 0.40), 8, 0.08, 0.75, 1.0)
    t.wear(mix(col, light, 0.6), 4, 1.4)


def paint_block_roof(t, col, rng):
    light = mix(col, RUST_L, 0.62)
    dark = mix(col, ROOF_D, 0.72)
    deep = mix(ROOF_D, (30, 22, 16), 0.42)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], mix(col, light, 0.34))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # standing seams along u every 1/8 with light edge and dark shadow
    for k in range(1, 8):
        u = k / 8.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, light, 0.42), 1.0)
        for vv in (0.10, 0.30, 0.52, 0.74, 0.92):
            nail(t, u - 0.016, vv, deep, mix(light, (250, 226, 190), 0.42), 0.009, 0.013)
    # horizontal panel seams
    for v in (0.34, 0.68):
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.38), 1.0)
    # rust patches (#A6512A) and light streaks (#C97A3F)
    for _ in range(11):
        u = rng.uniform(0.04, 0.94)
        v0 = rng.uniform(0.06, 0.52)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.14, 0.34))],
               mix(RUST_L, col, rng.uniform(0.10, 0.40)), rng.uniform(1.4, 2.8))
    for _ in range(9):
        cu = rng.uniform(0.06, 0.90)
        cv = rng.uniform(0.14, 0.88)
        ru = rng.uniform(0.035, 0.08)
        t.ell(cu, cv, ru, ru * 0.62, mix(RUST, RUST_D, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, mix(RUST_L, col, 0.30))
    # ridge cap band (v < 0.06) and eave band (v > 0.94)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.022, mix(light, (252, 232, 200), 0.34))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.8)
    t.rect(0.0, 0.94, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.62, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.08, 0.96, 0.50, 0.026)
    t.hatch(0.03, 0.06, 0.97, 0.24, mix(light, (255, 236, 204), 0.22), 8, 0.09, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 12, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.44, 0.97, 0.70, deep, 7, 0.08, 0.72, 1.05)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def _rollup(t, col, rng, rust_edge):
    light = mix(col, (176, 184, 132), 0.44)
    dark = mix(col, SLAT, 0.72)
    deep = mix(SLAT, (16, 20, 12), 0.46)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], dark)
    # horizontal slats (v=0 top y 2.56, v=1 bottom y 0.16)
    ns = 16
    for k in range(ns):
        v0 = k / float(ns)
        v1 = (k + 1) / float(ns)
        h = v1 - v0
        rt = mix(col, light if k % 2 == 0 else dark, rng.uniform(0.08, 0.20))
        t.rect(0.0, v0 + 0.004, 1.0, v1 - 0.004, rt)
        t.rect(0.0, v0 + 0.004, 1.0, v0 + 0.004 + h * 0.28, mix(rt, light, 0.42))
        t.rect(0.0, v1 - 0.004 - h * 0.24, 1.0, v1 - 0.004, mix(rt, SLAT, 0.72))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.7)
        t.line([(0.0, v0 + 0.008), (1.0, v0 + 0.008)], mix(rt, light, 0.46), 0.9)
        if k % 4 == 2:
            for u in (0.14, 0.86):
                nail(t, u, (v0 + v1) * 0.5, deep, mix(light, (236, 240, 210), 0.42), 0.010, 0.008)
    # side guide rails
    for (u0, u1) in ((0.0, 0.05), (0.95, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, mix(col, dark, 0.44))
        t.rect(u0, 0.0, u0 + 0.016, 1.0, mix(col, light, 0.30))
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.7)
    # bottom rail and handle
    t.rect(0.0, 0.93, 1.0, 1.0, mix(SLAT, deep, 0.30))
    t.rect(0.0, 0.93, 1.0, 0.955, mix(col, light, 0.34))
    t.line([(0.0, 0.93), (1.0, 0.93)], deep, 1.8)
    t.rect(0.42, 0.865, 0.58, 0.905, IRON)
    t.rect(0.42, 0.865, 0.58, 0.878, mix(IRON, (206, 216, 224), 0.42))
    t.line([(0.42, 0.905), (0.58, 0.905)], deep, 1.4)
    t.ell(0.50, 0.885, 0.022, 0.014, deep)
    t.ell(0.494, 0.880, 0.010, 0.006, mix(IRON, (220, 228, 234), 0.42))
    # blank painted number plate (paint only, no letters or numbers)
    t.rect(0.36, 0.10, 0.64, 0.24, mix(CREAM, col, 0.34))
    t.rect(0.375, 0.115, 0.625, 0.225, mix(CREAM, (250, 244, 230), 0.40))
    t.line([(0.36, 0.10), (0.64, 0.10), (0.64, 0.24), (0.36, 0.24), (0.36, 0.10)], deep, 1.4)
    t.blobs(mix(col, dark, 0.40), 3, 0.40, 0.14, 0.60, 0.20, 0.012)
    # rust edge (#A6512A) on doors 1, 2 and 5: bottom band and side streaks
    if rust_edge:
        t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, RUST, 0.36))
        t.rect(0.0, 0.965, 1.0, 1.0, mix(RUST_D, deep, 0.34))
        for _ in range(9):
            u = rng.uniform(0.04, 0.94)
            v0 = rng.uniform(0.86, 0.96)
            t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 - rng.uniform(0.10, 0.26))],
                   mix(RUST, col, rng.uniform(0.10, 0.42)), rng.uniform(1.3, 2.6))
        for _ in range(7):
            cu = rng.uniform(0.05, 0.92)
            cv = rng.uniform(0.88, 0.98)
            ru = rng.uniform(0.025, 0.06)
            t.ell(cu, cv, ru, ru * 0.60, mix(RUST, RUST_D, rng.uniform(0.10, 0.40)))
            t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, RUST_L)
        for _ in range(5):
            u = rng.choice([rng.uniform(0.02, 0.06), rng.uniform(0.94, 0.98)])
            v0 = rng.uniform(0.10, 0.70)
            t.line([(u, v0), (u + rng.uniform(-0.008, 0.008), v0 + rng.uniform(0.12, 0.26))],
                   mix(RUST, col, rng.uniform(0.15, 0.45)), rng.uniform(1.3, 2.4))
    # scuffs, hatch
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.76, 0.96, 0.98, 0.026)
    t.blobs(mix(col, light, 0.46), 8, 0.06, 0.06, 0.94, 0.40, 0.024)
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.10, 0.88, vertical=False)
    t.hatch(0.03, 0.03, 0.97, 0.14, deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.03, 0.86, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.08, 0.28, 0.92, 0.84, deep, 9, 0.07, -0.8, 1.05)
    t.wear(mix(col, light, 0.5), 4, 1.4)


def paint_rollup_plain(t, col, rng):
    _rollup(t, col, rng, False)


def paint_rollup_rust(t, col, rng):
    _rollup(t, col, rng, True)


def paint_door_side(t, col, rng):
    light = mix(col, (176, 184, 132), 0.44)
    dark = mix(col, SLAT, 0.72)
    deep = mix(SLAT, (16, 20, 12), 0.46)
    handle = CREAM
    handle_l = mix(CREAM, (252, 246, 232), 0.42)
    bands_v(t, col, rng, light, dark)
    # frame border
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.24))
    t.rect(0.0, 0.0, 1.0, 0.03, light)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(col, dark, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.08, 1.0, mix(col, light, 0.20))
    t.rect(0.92, 0.0, 1.0, 1.0, mix(col, dark, 0.30))
    # two recessed panels
    for (v0, v1) in ((0.12, 0.46), (0.54, 0.88)):
        t.rect(0.14, v0, 0.86, v1, mix(col, dark, 0.22))
        t.rect(0.16, v0 + 0.02, 0.84, v1 - 0.02, mix(col, light, 0.14))
        t.rect(0.16, v0 + 0.02, 0.84, v0 + 0.02 + (v1 - v0) * 0.24, mix(col, light, 0.34))
        t.rect(0.16, v1 - 0.02 - (v1 - v0) * 0.18, 0.84, v1 - 0.02, mix(col, dark, 0.40))
        for (a, b) in (((0.14, v0), (0.86, v0)), ((0.14, v1), (0.86, v1)), ((0.14, v0), (0.14, v1)),
                       ((0.86, v0), (0.86, v1))):
            t.line([a, b], deep, 1.7)
        t.line([(0.16, v0 + 0.02), (0.84, v0 + 0.02)], mix(col, light, 0.42), 0.9)
    # cream handle paint (#D6C3A3) and hinges
    t.rect(0.84, 0.47, 0.90, 0.55, handle)
    t.rect(0.84, 0.47, 0.90, 0.495, handle_l)
    t.line([(0.84, 0.47), (0.90, 0.47), (0.90, 0.55), (0.84, 0.55), (0.84, 0.47)], deep, 1.4)
    t.ell(0.87, 0.51, 0.018, 0.020, deep)
    t.ell(0.865, 0.505, 0.008, 0.009, handle_l)
    for vv in (0.18, 0.50, 0.82):
        t.rect(0.0, vv - 0.035, 0.07, vv + 0.035, IRON)
        t.rect(0.0, vv - 0.035, 0.07, vv - 0.018, mix(IRON, (206, 216, 224), 0.42))
        t.line([(0.0, vv + 0.035), (0.07, vv + 0.035)], deep, 1.4)
        nail(t, 0.035, vv, deep, mix(IRON, (220, 228, 234), 0.42), 0.010, 0.012)
    # kick plate, scuffs, hatch
    t.rect(0.10, 0.90, 0.90, 0.97, mix(SLAT, deep, 0.30))
    t.rect(0.10, 0.90, 0.90, 0.915, mix(col, light, 0.34))
    t.line([(0.10, 0.90), (0.90, 0.90)], deep, 1.6)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.80, 0.96, 0.99, 0.024)
    t.blobs(mix(col, light, 0.46), 8, 0.06, 0.06, 0.94, 0.40, 0.022)
    cracks(t, rng, deep, 2, 0.10, 0.90, 0.12, 0.88)
    t.hatch(0.03, 0.03, 0.97, 0.12, deep, 6, 0.07, -0.5, 1.05)
    t.hatch(0.03, 0.86, 0.97, 0.99, deep, 9, 0.08, -0.7, 1.2)
    t.hatch(0.10, 0.14, 0.90, 0.86, deep, 8, 0.07, -0.8, 1.0)
    t.wear(handle_l, 3, 1.3)


def paint_vent(t, col, rng):
    light = mix(col, (232, 238, 244), 0.46)
    dark = mix(col, IRON, 0.72)
    deep = mix(IRON, (18, 22, 26), 0.46)
    bands_v(t, col, rng, light, dark)
    # turbine fins: vertical lines every 1/10 u
    for k in range(1, 10):
        u = k / 10.0
        t.line([(u, 0.14), (u, 0.86)], deep, 1.7)
        t.line([(u + 0.012, 0.14), (u + 0.012, 0.86)], mix(col, light, 0.42), 1.0)
    # top cap band and base flange
    t.rect(0.0, 0.0, 1.0, 0.14, mix(col, light, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (250, 252, 255), 0.34))
    t.line([(0.0, 0.14), (1.0, 0.14)], deep, 1.8)
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.8)
    for u in (0.10, 0.30, 0.50, 0.70, 0.90):
        nail(t, u, 0.07, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.010)
        nail(t, u, 0.93, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.010)
    # rust streaks and patches
    for _ in range(6):
        u = rng.uniform(0.06, 0.94)
        v0 = rng.uniform(0.16, 0.50)
        t.line([(u, v0), (u + rng.uniform(-0.015, 0.015), v0 + rng.uniform(0.12, 0.28))],
               mix(RUST, col, rng.uniform(0.15, 0.45)), rng.uniform(1.3, 2.4))
    for _ in range(4):
        cu = rng.uniform(0.10, 0.88)
        cv = rng.uniform(0.20, 0.80)
        ru = rng.uniform(0.03, 0.06)
        t.ell(cu, cv, ru, ru * 0.62, mix(RUST, RUST_D, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, RUST_L)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.70, 0.96, 0.98, 0.028)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.06, 0.96, 0.40, 0.026)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 255, 255), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 11, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.36, 0.97, 0.66, deep, 8, 0.08, 0.72, 1.05)
    t.wear(light, 3, 1.4)


def paint_fascia(t, col, rng):
    light = mix(col, (176, 184, 132), 0.44)
    dark = mix(col, SLAT, 0.72)
    deep = mix(SLAT, (16, 20, 12), 0.46)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 10)
    t.rect(0.0, 0.0, 1.0, 0.24, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.08, mix(light, (226, 232, 196), 0.34))
    t.line([(0.0, 0.24), (1.0, 0.24)], deep, 1.4)
    t.rect(0.0, 0.74, 1.0, 1.0, mix(dark, deep, 0.34))
    t.line([(0.0, 0.74), (1.0, 0.74)], deep, 1.5)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    # seams at the door bays (x -5.4, -2.7, 0.0, 2.7, 5.4 -> u 0.205, 0.367, 0.530, 0.693, 0.855)
    for u in (0.205, 0.367, 0.530, 0.693, 0.855):
        t.rect(u - 0.014, 0.0, u + 0.014, 1.0, mix(col, dark, 0.40))
        t.line([(u - 0.014, 0.0), (u - 0.014, 1.0)], deep, 1.5)
        t.line([(u + 0.014, 0.0), (u + 0.014, 1.0)], deep, 1.5)
        nail(t, u, 0.36, deep, mix(IRON, (232, 238, 244), 0.42), 0.008, 0.014)
        nail(t, u, 0.62, deep, mix(IRON, (232, 238, 244), 0.42), 0.008, 0.014)
    # rust spots, scuffs, hatch
    for _ in range(6):
        cu = rng.uniform(0.04, 0.92)
        cv = rng.uniform(0.30, 0.90)
        ru = rng.uniform(0.020, 0.045)
        t.ell(cu, cv, ru, ru * 0.60, mix(RUST, RUST_D, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, RUST_L)
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.74, 0.96, 0.99, 0.026)
    t.blobs(mix(col, light, 0.48), 8, 0.04, 0.06, 0.96, 0.34, 0.024)
    cracks(t, rng, deep, 4, 0.06, 0.94, 0.14, 0.86, vertical=False)
    t.hatch(0.03, 0.03, 0.97, 0.24, mix(light, (240, 244, 214), 0.22), 9, 0.09, -0.5, 1.1)
    t.hatch(0.03, 0.76, 0.97, 0.98, deep, 11, 0.10, -0.7, 1.25)
    t.wear(light, 4, 1.4)


def paint_bollard(t, col, rng):
    light = mix(col, (236, 170, 120), 0.44)
    dark = mix(col, RUST_D, 0.72)
    deep = mix(RUST_D, (22, 12, 8), 0.46)
    bands_u(t, col, rng, light, dark)
    # steel bollard: lit left face, dark right face, top cap, band, base
    t.rect(0.0, 0.0, 0.22, 1.0, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 0.08, 1.0, mix(light, (255, 220, 190), 0.34))
    t.rect(0.74, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.035, mix(light, (255, 226, 196), 0.34))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.7)
    t.rect(0.0, 0.30, 1.0, 0.40, mix(col, light, 0.30))
    t.line([(0.0, 0.30), (1.0, 0.30)], deep, 1.4)
    t.line([(0.0, 0.40), (1.0, 0.40)], deep, 1.4)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    # rust patches and chips
    for _ in range(6):
        cu = rng.uniform(0.08, 0.92)
        cv = rng.uniform(0.14, 0.86)
        ru = rng.uniform(0.04, 0.09)
        t.ell(cu, cv, ru, ru * 0.50, mix(RUST_D, col, rng.uniform(0.10, 0.40)))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.26, mix(light, col, 0.30))
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.030)
    t.blobs(mix(col, light, 0.46), 7, 0.04, 0.06, 0.96, 0.40, 0.028)
    cracks(t, rng, deep, 2, 0.12, 0.88, 0.12, 0.88)
    t.hatch(0.03, 0.03, 0.97, 0.18, mix(light, (255, 230, 204), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.42, 0.97, 0.70, deep, 7, 0.08, 0.72, 1.05)
    t.wear(light, 3, 1.4)


def paint_door_light(t, col, rng):
    frame = IRON
    f_light = mix(frame, (206, 216, 224), 0.42)
    f_dark = mix(frame, (18, 22, 26), 0.50)
    f_deep = mix(frame, (8, 10, 12), 0.56)
    lens_l = mix(col, (255, 244, 206), 0.52)
    lens_d = mix(col, RIB, 0.50)
    bands_v(t, col, rng, lens_l, lens_d)
    # iron frame border (#56606A)
    t.rect(0.0, 0.0, 1.0, 0.12, frame)
    t.rect(0.0, 0.88, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 0.12, 1.0, frame)
    t.rect(0.88, 0.0, 1.0, 1.0, frame)
    t.rect(0.0, 0.0, 1.0, 0.045, f_light)
    t.rect(0.0, 0.0, 0.045, 1.0, f_light)
    t.rect(0.0, 0.955, 1.0, 1.0, f_dark)
    t.rect(0.955, 0.0, 1.0, 1.0, f_dark)
    # warm lens panes (#D6C3A3 lens paint, no emission)
    for (a0, b0, a1, b1) in ((0.16, 0.16, 0.48, 0.48), (0.52, 0.16, 0.84, 0.48),
                             (0.16, 0.52, 0.48, 0.84), (0.52, 0.52, 0.84, 0.84)):
        t.rect(a0, b0, a1, b1, col)
        h = b1 - b0
        t.rect(a0, b0, a1, b0 + h * 0.34, lens_l)
        t.rect(a0, b0 + h * 0.68, a1, b1, lens_d)
        t.line([(a0 + 0.04, b1 - h * 0.16), (a0 + 0.16, b0 + h * 0.16)], mix(lens_l, (255, 252, 236), 0.44), 1.6)
        t.line([(a0, b0), (a1, b0)], f_deep, 1.5)
        t.line([(a0, b1), (a1, b1)], f_deep, 1.5)
        t.line([(a0, b0), (a0, b1)], f_deep, 1.5)
        t.line([(a1, b0), (a1, b1)], f_deep, 1.5)
    t.rect(0.48, 0.12, 0.52, 0.88, frame)
    t.rect(0.12, 0.48, 0.88, 0.52, frame)
    for (a, b) in (((0.12, 0.12), (0.88, 0.12)), ((0.12, 0.88), (0.88, 0.88)), ((0.12, 0.12), (0.12, 0.88)),
                   ((0.88, 0.12), (0.88, 0.88)), ((0.48, 0.12), (0.48, 0.88)), ((0.52, 0.12), (0.52, 0.88)),
                   ((0.12, 0.48), (0.88, 0.48)), ((0.12, 0.52), (0.88, 0.52))):
        t.line([a, b], f_deep, 1.6)
    # top cap, hatch
    t.rect(0.0, 0.0, 1.0, 0.05, mix(frame, f_light, 0.34))
    t.blobs(mix(lens_d, RIB, 0.40), 5, 0.14, 0.14, 0.86, 0.86, 0.020)
    t.hatch(0.02, 0.02, 0.98, 0.10, f_deep, 7, 0.07, -0.5, 1.05)
    t.hatch(0.02, 0.90, 0.98, 0.99, f_deep, 8, 0.08, -0.7, 1.15)
    t.hatch(0.14, 0.54, 0.46, 0.82, mix(lens_d, RIB, 0.50), 4, 0.07, -0.8, 1.0)
    t.hatch(0.54, 0.54, 0.86, 0.82, mix(lens_d, RIB, 0.50), 4, 0.07, -0.8, 1.0)
    t.wear(f_light, 3, 1.3)


def paint_fence_post(t, col, rng):
    light = mix(col, (206, 216, 224), 0.44)
    dark = mix(col, (18, 22, 26), 0.50)
    deep = mix(col, (8, 10, 12), 0.56)
    bands_u(t, col, rng, light, dark)
    t.rect(0.0, 0.0, 0.24, 1.0, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 0.08, 1.0, mix(light, (240, 246, 250), 0.34))
    t.rect(0.72, 0.0, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.03, mix(light, (250, 252, 255), 0.34))
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.7)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.34))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    # rail clamps at the panel heights (v ~0.22 and 0.78)
    for v in (0.22, 0.78):
        t.rect(0.0, v - 0.035, 1.0, v + 0.035, mix(col, dark, 0.34))
        t.rect(0.0, v - 0.035, 1.0, v - 0.018, mix(col, light, 0.30))
        t.line([(0.0, v + 0.035), (1.0, v + 0.035)], deep, 1.4)
        nail(t, 0.50, v, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.012)
    for _ in range(5):
        cu = rng.uniform(0.10, 0.90)
        cv = rng.uniform(0.12, 0.88)
        ru = rng.uniform(0.04, 0.08)
        t.ell(cu, cv, ru, ru * 0.50, mix(RUST, RUST_D, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.26, RUST_L)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.030)
    t.blobs(mix(col, light, 0.46), 7, 0.04, 0.06, 0.96, 0.40, 0.028)
    cracks(t, rng, deep, 2, 0.12, 0.88, 0.12, 0.88)
    t.hatch(0.03, 0.03, 0.97, 0.18, mix(light, (255, 255, 255), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.42, 0.97, 0.70, deep, 7, 0.08, 0.72, 1.05)
    t.wear(light, 3, 1.4)


def _diamond(t, col, rng, rust):
    light = mix(col, (232, 238, 244), 0.46)
    dark = mix(col, IRON, 0.72)
    deep = mix(IRON, (18, 22, 26), 0.46)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # chain-link diamond lattice (#56606A) on the solid mesh panel (#8B939C)
    step = 0.125
    for k in range(-8, 17):
        u0 = k * step
        t.line([(u0, 0.0), (u0 + 1.0, 1.0)], IRON, 1.7)
        t.line([(u0 + 0.012, 0.0), (u0 + 1.012, 1.0)], mix(col, light, 0.30), 0.8)
        t.line([(u0 + 1.0, 0.0), (u0, 1.0)], IRON, 1.7)
        t.line([(u0 + 0.988, 0.0), (u0 - 0.012, 1.0)], mix(col, light, 0.30), 0.8)
    # mesh glints in the diamond cells
    for _ in range(14):
        cu = rng.uniform(0.08, 0.92)
        cv = rng.uniform(0.08, 0.92)
        t.ell(cu, cv, 0.020, 0.020, mix(col, light, 0.46))
    # frame border (#56606A) with light edge
    t.rect(0.0, 0.0, 1.0, 0.06, IRON)
    t.rect(0.0, 0.94, 1.0, 1.0, IRON)
    t.rect(0.0, 0.0, 0.06, 1.0, IRON)
    t.rect(0.94, 0.0, 1.0, 1.0, IRON)
    t.rect(0.0, 0.0, 1.0, 0.022, light)
    t.rect(0.0, 0.0, 0.022, 1.0, light)
    t.rect(0.0, 0.978, 1.0, 1.0, deep)
    t.rect(0.978, 0.0, 1.0, 1.0, deep)
    for (a, b) in (((0.06, 0.06), (0.94, 0.06)), ((0.06, 0.94), (0.94, 0.94)), ((0.06, 0.06), (0.06, 0.94)),
                   ((0.94, 0.06), (0.94, 0.94))):
        t.line([a, b], deep, 1.7)
    for u in (0.10, 0.30, 0.50, 0.70, 0.90):
        nail(t, u, 0.03, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.010)
        nail(t, u, 0.97, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.010)
    if rust:
        # rust patches (#A6512A) at the bottom and along the edges
        t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, RUST, 0.34))
        t.rect(0.0, 0.965, 1.0, 1.0, mix(RUST_D, deep, 0.34))
        for _ in range(10):
            u = rng.uniform(0.04, 0.94)
            v0 = rng.uniform(0.84, 0.96)
            t.line([(u, v0), (u + rng.uniform(-0.012, 0.012), v0 - rng.uniform(0.10, 0.26))],
                   mix(RUST, col, rng.uniform(0.10, 0.42)), rng.uniform(1.3, 2.6))
        for _ in range(8):
            cu = rng.uniform(0.05, 0.92)
            cv = rng.uniform(0.86, 0.98)
            ru = rng.uniform(0.025, 0.06)
            t.ell(cu, cv, ru, ru * 0.60, mix(RUST, RUST_D, rng.uniform(0.10, 0.40)))
            t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.30, RUST_L)
        for _ in range(5):
            u = rng.choice([rng.uniform(0.02, 0.06), rng.uniform(0.94, 0.98)])
            v0 = rng.uniform(0.10, 0.70)
            t.line([(u, v0), (u + rng.uniform(-0.008, 0.008), v0 + rng.uniform(0.12, 0.26))],
                   mix(RUST, col, rng.uniform(0.15, 0.45)), rng.uniform(1.3, 2.4))
        # hinges on the post side (u < 0.10) and latch on the free edge (u > 0.90)
        for vv in (0.22, 0.78):
            t.rect(0.0, vv - 0.05, 0.10, vv + 0.05, IRON)
            t.rect(0.0, vv - 0.05, 0.10, vv - 0.028, light)
            t.line([(0.0, vv + 0.05), (0.10, vv + 0.05)], deep, 1.5)
            nail(t, 0.05, vv, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.014)
        t.rect(0.90, 0.46, 1.0, 0.56, IRON)
        t.rect(0.90, 0.46, 1.0, 0.48, light)
        t.line([(0.90, 0.56), (1.0, 0.56)], deep, 1.5)
        t.ell(0.95, 0.51, 0.022, 0.026, deep)
        t.ell(0.944, 0.504, 0.010, 0.012, mix(light, (255, 255, 255), 0.42))
    t.blobs(mix(dark, deep, 0.36), 9, 0.04, 0.74, 0.96, 0.98, 0.026)
    t.blobs(mix(col, light, 0.46), 8, 0.04, 0.06, 0.96, 0.40, 0.024)
    t.hatch(0.03, 0.03, 0.97, 0.16, mix(light, (255, 255, 255), 0.22), 8, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.82, 0.97, 0.99, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.08, 0.20, 0.92, 0.80, deep, 10, 0.07, -0.8, 1.05)
    t.wear(light, 4, 1.4)


def paint_fence_panel(t, col, rng):
    _diamond(t, col, rng, False)


def paint_gate_leaf(t, col, rng):
    _diamond(t, col, rng, True)


def paint_padlock(t, col, rng):
    light = mix(col, (206, 216, 224), 0.44)
    dark = mix(col, (18, 22, 26), 0.50)
    deep = mix(col, (8, 10, 12), 0.56)
    brass_l = mix(BRASS, (246, 232, 170), 0.46)
    brass_d = mix(BRASS, (92, 70, 26), 0.52)
    bands_v(t, col, rng, light, dark)
    # brass shackle arc (#C9AA56) at the top
    t.ring(0.50, 0.40, 0.22, 0.26, deep, 5.0, 22)
    t.ring(0.50, 0.40, 0.22, 0.26, BRASS, 3.0, 22)
    t.ring(0.50, 0.40, 0.22, 0.26, brass_l, 1.2, 22)
    t.rect(0.28, 0.38, 0.72, 0.52, deep)
    t.rect(0.30, 0.38, 0.70, 0.50, BRASS)
    t.rect(0.30, 0.38, 0.70, 0.42, brass_l)
    t.rect(0.30, 0.46, 0.70, 0.50, brass_d)
    # steel body (#56606A)
    t.rect(0.14, 0.42, 0.86, 0.94, col)
    t.rect(0.14, 0.42, 0.86, 0.56, mix(col, light, 0.34))
    t.rect(0.14, 0.42, 0.24, 0.94, mix(col, light, 0.24))
    t.rect(0.14, 0.82, 0.86, 0.94, mix(dark, deep, 0.30))
    t.rect(0.76, 0.42, 0.86, 0.94, mix(dark, deep, 0.24))
    for (a, b) in (((0.14, 0.42), (0.86, 0.42)), ((0.14, 0.94), (0.86, 0.94)), ((0.14, 0.42), (0.14, 0.94)),
                   ((0.86, 0.42), (0.86, 0.94))):
        t.line([a, b], deep, 1.8)
    # brass keyhole plate (blank, no markings)
    t.rect(0.40, 0.56, 0.60, 0.80, BRASS)
    t.rect(0.40, 0.56, 0.60, 0.62, brass_l)
    t.rect(0.40, 0.74, 0.60, 0.80, brass_d)
    t.line([(0.40, 0.56), (0.60, 0.56), (0.60, 0.80), (0.40, 0.80), (0.40, 0.56)], deep, 1.5)
    t.ell(0.50, 0.66, 0.045, 0.050, deep)
    t.rect(0.47, 0.68, 0.53, 0.76, deep)
    # rivets, rust, hatch
    for u in (0.20, 0.80):
        nail(t, u, 0.48, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.012)
        nail(t, u, 0.88, deep, mix(light, (255, 255, 255), 0.42), 0.010, 0.012)
    for _ in range(4):
        cu = rng.uniform(0.18, 0.82)
        cv = rng.uniform(0.46, 0.90)
        ru = rng.uniform(0.03, 0.06)
        t.ell(cu, cv, ru, ru * 0.55, mix(RUST, RUST_D, 0.30))
        t.ell(cu - ru * 0.2, cv - ru * 0.18, ru * 0.5, ru * 0.28, RUST_L)
    t.blobs(mix(dark, deep, 0.36), 8, 0.04, 0.72, 0.96, 0.98, 0.030)
    t.blobs(mix(col, light, 0.46), 7, 0.04, 0.06, 0.96, 0.40, 0.028)
    t.hatch(0.03, 0.03, 0.97, 0.18, mix(light, (255, 255, 255), 0.22), 7, 0.08, -0.55, 1.1)
    t.hatch(0.03, 0.80, 0.97, 0.99, deep, 10, 0.09, -0.7, 1.25)
    t.hatch(0.16, 0.44, 0.38, 0.92, deep, 5, 0.07, -0.8, 1.0)
    t.hatch(0.62, 0.44, 0.84, 0.92, deep, 5, 0.07, -0.8, 1.0)
    t.wear(light, 3, 1.4)


D = {
    "Ground_Apron": paint_ground, "Block_Body": paint_block_body, "Block_Roof": paint_block_roof,
    "Door_Rollup_1": paint_rollup_rust, "Door_Rollup_2": paint_rollup_rust,
    "Door_Rollup_3": paint_rollup_plain, "Door_Rollup_4": paint_rollup_plain,
    "Door_Rollup_5": paint_rollup_rust,
    "Door_Side": paint_door_side,
    "Roof_Vent_1": paint_vent, "Roof_Vent_2": paint_vent, "Roof_Vent_3": paint_vent, "Roof_Vent_4": paint_vent,
    "Fascia_Front": paint_fascia,
    "Bollard_1": paint_bollard, "Bollard_2": paint_bollard, "Bollard_3": paint_bollard,
    "Door_Light": paint_door_light,
    "Fence_Post_1": paint_fence_post, "Fence_Post_2": paint_fence_post,
    "Fence_Post_3": paint_fence_post, "Fence_Post_4": paint_fence_post,
    "Fence_Panel_1": paint_fence_panel, "Fence_Panel_2": paint_fence_panel,
    "Gate_Leaf": paint_gate_leaf, "Gate_Padlock": paint_padlock,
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
    rng = random.Random(0x10C4E25)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 26, len(rects)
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
