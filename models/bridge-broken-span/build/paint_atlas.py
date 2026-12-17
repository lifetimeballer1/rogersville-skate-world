"""# fixpass1-bridge-broken-span-atlas
Hand-painted 1024 px atlas for bridge-broken-span (system Python + PIL).

28 tiles: Creek_Slab, Deck, Fallen_Chunk, Abutment_West 256 px; East_Stub,
Abutment_East, Pier 192 px; Guardrail_Front_Rail, Guardrail_Back_Rail,
Twisted_Guardrail, Barricade_Approach, Barricade_Collapse, Pier_Cap,
Kudzu_Bank_L, Kudzu_Deck 160 px; Rubble_A, Rubble_B, Kudzu_Bank_R, Deck_Rubble,
Guardrail_Front_Post_1..5, Guardrail_Back_Post_1..4 128 px.
Every tile gets 3 hard value bands, hatching on the dark step and edge wear.
Palette from the spec rows; no readable lettering (barricade stripes and the
blank sign panel carry no text, no arrows, no logos); creek water is matte
painted (no transparency, no emission); steel and asphalt are mid value
(#7A756C, #A6512A, #8B939C), not near-black.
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
                   "bridge-broken-span-paint.png")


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
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)


def cracks(t, rng, c, n=2, u0=0.1, u1=0.9, v0=0.2, v1=0.9, vertical=True, w=1.2):
    for _ in range(n):
        u = rng.uniform(u0, u1)
        v = rng.uniform(v0, v1 - 0.15)
        pts = [(u, v)]
        for _k in range(4):
            if vertical:
                pts.append((u + rng.uniform(-0.05, 0.05), pts[-1][1] + rng.uniform(0.03, 0.08)))
            else:
                pts.append((pts[-1][0] + rng.uniform(0.03, 0.08), v + rng.uniform(-0.04, 0.04)))
        t.line(pts, c, w)


def streaks_v(t, rng, col, n, u0, u1, v0, v1, lmin=0.08, lmax=0.22, wmin=1.4, wmax=2.4):
    for _ in range(n):
        u = rng.uniform(u0, u1)
        v = rng.uniform(v0, v1)
        ln = rng.uniform(lmin, lmax)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + ln)],
               mix(col, t.rng.choice([(20, 14, 10), (240, 230, 210)]), rng.uniform(0.10, 0.35)),
               rng.uniform(wmin, wmax))


# ------------------------------------------------------------------ palette --
WATER = H("#4F7C82")
CURRENT = H("#3B4A5A")
MUD = H("#6A5040")
MOSS = H("#5A7830")
MOSS_D = H("#384820")
MOSS_L = H("#7C9648")
ASPHALT = H("#7A756C")
CRACK = H("#56606A")
LINE = H("#C9AA56")
RUST = H("#A6512A")
RUST_D = H("#6E3320")
CONC = H("#B4B2A6")
STONE = H("#8C7A64")
GRASS = H("#6E7048")
STEEL = H("#8B939C")
POST = H("#56606A")
CREAM = H("#D6C3A3")
IRON_D = H("#43332A")


# ------------------------------------------------------------------ painters -
def paint_creek(t, col, rng):
    light = mix(WATER, (190, 226, 228), 0.42)
    dark = mix(WATER, CURRENT, 0.55)
    deep = mix(CURRENT, (16, 22, 28), 0.45)
    mud_l = mix(MUD, STONE, 0.40)
    mud_d = mix(MUD, (24, 16, 10), 0.45)
    t.fill(jit(col, rng, 5))
    # value bands: lighter water top, darker water bottom
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.66), (1, 0.60), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # current paint streaks (#3B4A5A) flowing along x (u)
    for _ in range(34):
        v = rng.uniform(0.06, 0.86)
        u = rng.uniform(0.02, 0.70)
        ln = rng.uniform(0.10, 0.28)
        c = mix(CURRENT, col, rng.uniform(0.10, 0.45))
        t.line([(u, v), (u + ln * 0.5, v + rng.uniform(-0.025, 0.025)), (u + ln, v + rng.uniform(-0.015, 0.015))],
               c, rng.uniform(1.6, 3.0))
        t.line([(u + 0.02, v - 0.018), (u + ln * 0.8, v - 0.018 + rng.uniform(-0.01, 0.01))],
               mix(col, light, 0.45), 1.0)
    # pale ripple glints
    for _ in range(16):
        u = rng.uniform(0.04, 0.86); v = rng.uniform(0.08, 0.62)
        ln = rng.uniform(0.04, 0.10)
        t.line([(u, v), (u + ln, v + rng.uniform(-0.01, 0.01))], mix(light, (240, 250, 250), 0.30), 1.4)
    # mud banks (#6A5040) along the z edges (v near 0 and 1) and as bars
    for (v0, v1) in ((0.0, 0.07), (0.93, 1.0)):
        pts = [(0.0, v0)]
        for k in range(1, 12):
            pts.append((k / 12.0, v0 + (v1 - v0) * rng.uniform(0.55, 1.0)))
        pts += [(1.0, v1), (1.0, 1.0 if v1 > 0.5 else 0.0), (0.0, 1.0 if v1 > 0.5 else 0.0)]
        t.poly(pts, jit(mud_d, rng, 4))
    for _ in range(12):
        cu = rng.uniform(0.04, 0.96); cv = rng.choice([rng.uniform(0.03, 0.10), rng.uniform(0.90, 0.97)])
        ru = rng.uniform(0.03, 0.08); rv = rng.uniform(0.015, 0.035)
        t.ell(cu, cv, ru, rv, jit(MUD, rng, 6))
        t.ell(cu - ru * 0.2, cv - rv * 0.25, ru * 0.55, rv * 0.5, mud_l)
    # moss (#5A7830) clumps on the banks
    for _ in range(14):
        cu = rng.uniform(0.04, 0.96); cv = rng.choice([rng.uniform(0.02, 0.08), rng.uniform(0.92, 0.98)])
        ru = rng.uniform(0.025, 0.06); rv = rng.uniform(0.015, 0.03)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, GRASS, 0.35))
    t.hatch(0.03, 0.70, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def _asphalt_base(t, col, rng):
    light = mix(col, (214, 208, 196), 0.40)
    dark = mix(col, CRACK, 0.55)
    deep = mix(CRACK, (18, 20, 24), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], mix(col, dark, 0.40))
    # aggregate speckle
    for _ in range(70):
        cu = rng.uniform(0.02, 0.98); cv = rng.uniform(0.02, 0.98)
        ru = rng.uniform(0.004, 0.010)
        c = mix(col, light if rng.random() < 0.5 else deep, rng.uniform(0.25, 0.55))
        t.ell(cu, cv, ru, ru * 0.8, c)
    return light, dark, deep


def paint_deck(t, col, rng):
    light, dark, deep = _asphalt_base(t, col, rng)
    # faded centre line (#C9AA56) along x (u) at z=0 (v=0.5), worn dashes
    for (u0, u1) in ((0.03, 0.24), (0.28, 0.50), (0.54, 0.74)):
        t.rect(u0, 0.475, u1, 0.525, mix(LINE, col, 0.35))
        t.rect(u0 + 0.01, 0.485, u1 - 0.01, 0.515, LINE)
        for _ in range(6):
            uu = rng.uniform(u0, u1 - 0.03)
            t.rect(uu, 0.480, uu + rng.uniform(0.01, 0.03), 0.520, mix(col, CRACK, 0.35))
    # lane edge wear lines
    t.line([(0.0, 0.10), (0.86, 0.10)], mix(col, light, 0.45), 1.6)
    t.line([(0.0, 0.90), (0.86, 0.90)], mix(col, deep, 0.35), 1.6)
    # cracks (#56606A)
    cracks(t, rng, deep, 5, 0.05, 0.82, 0.08, 0.88, vertical=True, w=1.4)
    cracks(t, rng, deep, 3, 0.05, 0.80, 0.15, 0.85, vertical=False, w=1.2)
    # jagged broken end at the collapse edge (x=6.8 -> u=1.0)
    jag = [(1.0, 0.0)]
    v = 0.0
    while v < 1.0:
        v = min(1.0, v + rng.uniform(0.06, 0.13))
        jag.append((rng.uniform(0.84, 0.94), v))
    jag += [(1.0, 1.0)]
    t.poly(jag, mix(CONC, STONE, 0.25))
    t.poly([(0.94, 0.0), (1.0, 0.0), (1.0, 1.0), (0.94, 1.0)], mix(CONC, (240, 238, 228), 0.30))
    for _ in range(8):
        vv = rng.uniform(0.08, 0.90)
        t.rect(rng.uniform(0.86, 0.93), vv, 0.97, vv + rng.uniform(0.02, 0.05), mix(STONE, CRACK, 0.35))
    # exposed rebar paint (#A6512A) at the broken end
    for _ in range(9):
        vv = rng.uniform(0.06, 0.92)
        u0 = rng.uniform(0.80, 0.88)
        t.line([(u0, vv), (u0 + rng.uniform(0.06, 0.14), vv + rng.uniform(-0.04, 0.04))],
               mix(RUST, RUST_D, rng.uniform(0.0, 0.45)), rng.uniform(1.8, 2.8))
        t.line([(u0, vv - 0.012), (u0 + 0.05, vv - 0.012)], mix(RUST, (240, 190, 150), 0.35), 1.0)
    t.hatch(0.03, 0.72, 0.80, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.80, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_stub(t, col, rng):
    light, dark, deep = _asphalt_base(t, col, rng)
    # faded centre line along x (u) at v=0.5
    t.rect(0.14, 0.475, 0.92, 0.525, mix(LINE, col, 0.35))
    t.rect(0.15, 0.485, 0.91, 0.515, LINE)
    for _ in range(6):
        uu = rng.uniform(0.16, 0.86)
        t.rect(uu, 0.480, uu + rng.uniform(0.01, 0.03), 0.520, mix(col, CRACK, 0.35))
    t.line([(0.12, 0.10), (1.0, 0.10)], mix(col, light, 0.45), 1.6)
    t.line([(0.12, 0.90), (1.0, 0.90)], mix(col, deep, 0.35), 1.6)
    cracks(t, rng, deep, 4, 0.14, 0.95, 0.08, 0.88, vertical=True, w=1.4)
    cracks(t, rng, deep, 2, 0.14, 0.92, 0.15, 0.85, vertical=False, w=1.2)
    # jagged broken end at the gap edge (x=7.7 -> u=0.0)
    jag = [(0.0, 0.0)]
    v = 0.0
    while v < 1.0:
        v = min(1.0, v + rng.uniform(0.06, 0.13))
        jag.append((rng.uniform(0.06, 0.16), v))
    jag += [(0.0, 1.0)]
    t.poly(jag, mix(CONC, STONE, 0.25))
    t.poly([(0.0, 0.0), (0.06, 0.0), (0.06, 1.0), (0.0, 1.0)], mix(CONC, (240, 238, 228), 0.30))
    for _ in range(6):
        vv = rng.uniform(0.08, 0.90)
        t.rect(0.03, vv, rng.uniform(0.08, 0.14), vv + rng.uniform(0.02, 0.05), mix(STONE, CRACK, 0.35))
    for _ in range(7):
        vv = rng.uniform(0.06, 0.92)
        u0 = rng.uniform(0.06, 0.12)
        t.line([(u0 + rng.uniform(0.04, 0.10), vv), (u0, vv + rng.uniform(-0.04, 0.04))],
               mix(RUST, RUST_D, rng.uniform(0.0, 0.45)), rng.uniform(1.8, 2.8))
    t.hatch(0.18, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.18, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_chunk(t, col, rng):
    light, dark, deep = _asphalt_base(t, col, rng)
    # broken concrete edges on both long sides (z edges -> v near 0 and 1)
    for (v0, v1) in ((0.0, 0.14), (0.86, 1.0)):
        pts = [(0.0, v0)]
        for k in range(1, 13):
            pts.append((k / 12.0, v0 + (v1 - v0) * rng.uniform(0.45, 1.0)))
        pts += [(1.0, v1), (1.0, 1.0 if v1 > 0.5 else 0.0), (0.0, 1.0 if v1 > 0.5 else 0.0)]
        t.poly(pts, mix(CONC, STONE, rng.uniform(0.15, 0.40)))
    # broken west end (x=7.4 -> u=0.0) and east end (x=12 -> u=1.0)
    for side in (0, 1):
        for _ in range(5):
            vv = rng.uniform(0.10, 0.86)
            uu = rng.uniform(0.0, 0.10) if side == 0 else rng.uniform(0.90, 1.0)
            t.rect(uu, vv, uu + rng.uniform(0.03, 0.07), vv + rng.uniform(0.03, 0.07),
                   mix(CONC, (240, 238, 228), rng.uniform(0.10, 0.35)))
    # cracks
    cracks(t, rng, deep, 5, 0.08, 0.92, 0.12, 0.88, vertical=True, w=1.4)
    cracks(t, rng, deep, 3, 0.08, 0.90, 0.18, 0.82, vertical=False, w=1.2)
    # exposed rebar paint (#A6512A) bent out of the broken ends
    for _ in range(10):
        vv = rng.uniform(0.12, 0.88)
        if rng.random() < 0.5:
            u0 = rng.uniform(0.02, 0.10)
            t.line([(u0, vv), (u0 + rng.uniform(0.08, 0.18), vv + rng.uniform(-0.06, 0.06))],
                   mix(RUST, RUST_D, rng.uniform(0.0, 0.45)), rng.uniform(1.8, 2.8))
        else:
            u0 = rng.uniform(0.90, 0.98)
            t.line([(u0, vv), (u0 - rng.uniform(0.08, 0.18), vv + rng.uniform(-0.06, 0.06))],
                   mix(RUST, RUST_D, rng.uniform(0.0, 0.45)), rng.uniform(1.8, 2.8))
    # moss (#5A7830) patches on the wet side
    for _ in range(16):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.06, 0.94)
        ru = rng.uniform(0.03, 0.07); rv = rng.uniform(0.02, 0.045)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, GRASS, 0.35))
    t.hatch(0.03, 0.70, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_rubble(t, col, rng, rebar=True):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # angular broken blocks
    for _ in range(9):
        cu = rng.uniform(0.12, 0.88); cv = rng.uniform(0.12, 0.88)
        ru = rng.uniform(0.08, 0.18); rv = rng.uniform(0.07, 0.15)
        pts = [(cu - ru, cv - rv * 0.6), (cu - ru * 0.2, cv - rv), (cu + ru, cv - rv * 0.4),
               (cu + ru * 0.8, cv + rv * 0.7), (cu - ru * 0.5, cv + rv)]
        t.poly(pts, jit(mix(col, STONE, rng.uniform(0.10, 0.45)), rng, 5))
        t.line(pts + [pts[0]], deep, 1.8)
        t.line([(pts[0][0] + 0.02, pts[0][1] + 0.02), (pts[1][0], pts[1][1] + 0.02)], mix(col, light, 0.45), 1.2)
    cracks(t, rng, deep, 3, 0.10, 0.90, 0.12, 0.88, vertical=True, w=1.4)
    if rebar:
        for _ in range(6):
            u = rng.uniform(0.10, 0.80); v = rng.uniform(0.15, 0.80)
            t.line([(u, v), (u + rng.uniform(0.10, 0.22), v + rng.uniform(-0.10, 0.10))],
                   mix(RUST, RUST_D, rng.uniform(0.0, 0.45)), rng.uniform(1.8, 2.8))
            t.line([(u, v - 0.012), (u + 0.08, v - 0.012)], mix(RUST, (240, 190, 150), 0.35), 1.0)
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_pier(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    stain = mix(CRACK, (24, 30, 36), 0.35)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # form-work courses (v=0 is the pier top y=7.0, v=1 the base y=0)
    for k in range(1, 8):
        v = k / 8.0
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.008), (1.0, v + 0.008)], mix(col, light, 0.35), 0.9)
    for k in range(8):
        v0 = k / 8.0; v1 = (k + 1) / 8.0
        u = 0.5 if k % 2 == 0 else 0.30
        t.line([(u, v0), (u, v1)], deep, 1.3)
    cracks(t, rng, deep, 4, 0.06, 0.94, 0.08, 0.86, vertical=True, w=1.4)
    # water stain (#56606A) band near the base
    t.rect(0.0, 0.80, 1.0, 1.0, mix(stain, col, 0.35))
    for _ in range(10):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.62, 0.82); ln = rng.uniform(0.10, 0.22)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + ln)], mix(stain, col, rng.uniform(0.15, 0.45)),
               rng.uniform(1.6, 2.6))
    # moss (#6E7048) at the base and in joints
    for _ in range(16):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.84, 0.98)
        ru = rng.uniform(0.04, 0.09); rv = rng.uniform(0.02, 0.05)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, GRASS, 0.40))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(GRASS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, GRASS, 0.40))
    for _ in range(8):
        cu = rng.uniform(0.05, 0.95); cv = rng.uniform(0.08, 0.55)
        t.ell(cu, cv, rng.uniform(0.03, 0.06), rng.uniform(0.015, 0.03), mix(GRASS, col, 0.35))
    t.hatch(0.03, 0.70, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_cap(t, col, rng):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # cap edge: top band lighter, bottom band darker
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.45))
    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, deep, 0.35))
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.08), (u, 0.90)], deep, 1.4)
    cracks(t, rng, deep, 3, 0.08, 0.92, 0.10, 0.88, vertical=True, w=1.4)
    t.blobs(mix(STONE, col, 0.35), 8, 0.06, 0.12, 0.94, 0.88, 0.045)
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_abutment(t, col, rng, cracks_on=True):
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.24), (0, 0.30)], mix(col, light, 0.30))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # stone block courses (v=0 is the abutment top y=7.0, v=1 the base y=0)
    rows = 8
    for k in range(1, rows):
        v = k / float(rows)
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.008), (1.0, v + 0.008)], mix(col, light, 0.35), 0.9)
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 6):
            u = (j + off) / 6.0
            if u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.3)
    if cracks_on:
        cracks(t, rng, deep, 5, 0.05, 0.95, 0.08, 0.90, vertical=True, w=1.4)
    # moss (#5A7830) at the base and in joints
    for _ in range(18):
        cu = rng.uniform(0.03, 0.97); cv = rng.uniform(0.82, 0.98)
        ru = rng.uniform(0.04, 0.09); rv = rng.uniform(0.02, 0.05)
        t.ell(cu, cv, ru, rv, mix(MOSS_D, MOSS, 0.35))
        t.ell(cu - ru * 0.15, cv - rv * 0.2, ru * 0.6, rv * 0.55, jit(MOSS, rng, 8))
        t.ell(cu - ru * 0.3, cv - rv * 0.3, ru * 0.3, rv * 0.3, mix(MOSS_L, GRASS, 0.35))
    for _ in range(8):
        cu = rng.uniform(0.05, 0.95); cv = rng.uniform(0.06, 0.5)
        t.ell(cu, cv, rng.uniform(0.03, 0.06), rng.uniform(0.015, 0.03), mix(MOSS, col, 0.35))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 14, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 7, 0.08, -0.55, 1.05)
    t.wear(light, 5, 1.5)


def paint_rail(t, col, rng):
    light = mix(STEEL, (220, 226, 232), 0.40)
    dark = mix(RUST_D, (22, 12, 8), 0.35)
    deep = mix(RUST_D, (14, 8, 6), 0.45)
    t.fill(jit(col, rng, 5))
    # value bands: worn steel top, rust body, dark rust bottom
    t.poly([(0, 0), (1, 0), (1, 0.22), (0, 0.28)], mix(STEEL, col, 0.45))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.45))
    # corrugated W-beam ridges along x (u)
    for v in (0.16, 0.50, 0.84):
        t.line([(0.0, v), (1.0, v)], deep, 2.2)
        t.line([(0.0, v - 0.035), (1.0, v - 0.035)], mix(col, (240, 200, 170), 0.35), 1.2)
        t.line([(0.0, v + 0.035), (1.0, v + 0.035)], mix(col, dark, 0.40), 1.4)
    # worn steel scrapes (#8B939C) on the top ridge
    for _ in range(14):
        u = rng.uniform(0.02, 0.80); v = rng.uniform(0.06, 0.30); ln = rng.uniform(0.06, 0.16)
        t.line([(u, v), (u + ln, v + rng.uniform(-0.02, 0.02))], mix(STEEL, light, rng.uniform(0.10, 0.45)),
               rng.uniform(1.4, 2.4))
    # rust blotches and streaks
    for _ in range(12):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.30, 0.92)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.015, 0.035)
        t.ell(cu, cv, ru, rv, mix(RUST_D, col, rng.uniform(0.10, 0.45)))
    for _ in range(8):
        u = rng.uniform(0.04, 0.94); v = rng.uniform(0.30, 0.70); ln = rng.uniform(0.08, 0.20)
        t.line([(u, v), (u + rng.uniform(-0.015, 0.015), v + ln)], mix(RUST_D, deep, 0.35), rng.uniform(1.4, 2.2))
    # bolt heads
    for u in (0.08, 0.30, 0.52, 0.74, 0.94):
        t.ell(u, 0.50, 0.022, 0.10, deep)
        t.ell(u, 0.50, 0.014, 0.065, mix(STEEL, light, 0.30))
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.22, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_post(t, col, rng):
    light = mix(STEEL, (220, 226, 232), 0.40)
    dark = mix(POST, (18, 22, 28), 0.40)
    t.fill(jit(col, rng, 4))
    t.poly([(0.0, 0.0), (0.34, 0.0), (0.30, 1.0), (0.0, 1.0)], mix(col, light, 0.35))
    t.poly([(0.68, 0.0), (1.0, 0.0), (1.0, 1.0), (0.62, 1.0)], mix(col, dark, 0.40))
    t.line([(0.34, 0.0), (0.30, 1.0)], mix(col, dark, 0.35), 1.4)
    t.line([(0.68, 0.0), (0.62, 1.0)], mix(col, dark, 0.35), 1.4)
    # top cap band (v=0 is the post top y=8.3)
    t.rect(0.0, 0.0, 1.0, 0.14, mix(STEEL, dark, 0.25))
    t.rect(0.0, 0.0, 1.0, 0.04, mix(STEEL, light, 0.35))
    t.rect(0.0, 0.14, 1.0, 0.17, dark)
    # rust streaks (#A6512A)
    for _ in range(8):
        u = rng.uniform(0.08, 0.92); v = rng.uniform(0.18, 0.70); ln = rng.uniform(0.08, 0.24)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + ln)], mix(RUST, col, rng.uniform(0.10, 0.45)),
               rng.uniform(1.4, 2.6))
    t.blobs(mix(RUST, col, 0.35), 5, 0.1, 0.2, 0.9, 0.9, 0.05)
    # bolt
    t.ell(0.5, 0.30, 0.07, 0.05, dark)
    t.ell(0.5, 0.30, 0.045, 0.032, mix(STEEL, light, 0.30))
    t.hatch(0.04, 0.68, 0.96, 0.96, dark, 8, 0.10, -0.7, 1.2)
    t.hatch(0.04, 0.20, 0.96, 0.44, mix(light, (255, 255, 255), 0.20), 5, 0.09, -0.55, 1.05)
    t.wear(light, 3, 1.3)


def paint_twisted(t, col, rng):
    light = mix(STEEL, (220, 226, 232), 0.40)
    dark = mix(RUST_D, (22, 12, 8), 0.35)
    deep = mix(RUST_D, (14, 8, 6), 0.45)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.22), (0, 0.28)], mix(col, light, 0.25))
    t.poly([(0, 0.70), (1, 0.64), (1, 1), (0, 1)], mix(col, dark, 0.45))
    # bent rail: kinked diagonal bands (twisted, hanging)
    for k in range(4):
        u0 = 0.06 + k * 0.24
        pts = [(u0, 0.08), (u0 + 0.14, 0.30), (u0 + 0.06, 0.56), (u0 + 0.18, 0.92)]
        t.line(pts, deep, 3.2)
        t.line([(p[0] - 0.025, p[1]) for p in pts], mix(col, (240, 200, 170), 0.35), 1.6)
        t.line([(p[0] + 0.025, p[1]) for p in pts], mix(col, dark, 0.40), 1.4)
    # worn steel scratches (#56606A) and rust blotches
    for _ in range(12):
        u = rng.uniform(0.04, 0.90); v = rng.uniform(0.08, 0.88); ln = rng.uniform(0.06, 0.16)
        t.line([(u, v), (u + ln, v + rng.uniform(-0.10, 0.10))], mix(POST, light, rng.uniform(0.10, 0.40)),
               rng.uniform(1.4, 2.4))
    for _ in range(10):
        cu = rng.uniform(0.04, 0.96); cv = rng.uniform(0.10, 0.92)
        ru = rng.uniform(0.02, 0.05); rv = rng.uniform(0.015, 0.035)
        t.ell(cu, cv, ru, rv, mix(RUST_D, col, rng.uniform(0.10, 0.45)))
    # kink creases
    for u in (0.30, 0.62):
        t.line([(u, 0.0), (u + 0.04, 1.0)], deep, 2.4)
        t.line([(u + 0.03, 0.0), (u + 0.07, 1.0)], mix(col, light, 0.35), 1.2)
    t.hatch(0.03, 0.72, 0.97, 0.97, deep, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.22, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_barricade(t, col, rng, sign=False):
    light = mix(CREAM, (255, 250, 235), 0.35)
    dark = mix(IRON_D, (14, 10, 8), 0.35)
    cream_d = mix(CREAM, STONE, 0.40)
    gold_l = mix(LINE, (255, 240, 180), 0.40)
    gold_d = mix(LINE, (80, 60, 20), 0.40)
    t.fill(jit(col, rng, 5))
    # sawhorse board: v=0 top (y=8.6), v=1 bottom (y=7.6)
    t.poly([(0, 0), (1, 0), (1, 0.20), (0, 0.26)], mix(col, light, 0.25))
    t.poly([(0, 0.74), (1, 0.68), (1, 1), (0, 1)], mix(col, dark, 0.35))
    # diagonal orange / cream stripes (#A6512A / #D6C3A3) across the board, no text
    n = 7
    for k in range(-1, n + 1):
        u0 = k / float(n)
        w = 0.5 / float(n)
        pts = [(u0, 0.06), (u0 + w, 0.06), (u0 + w + 0.22, 0.74), (u0 + 0.22, 0.74)]
        t.poly(pts, jit(CREAM, rng, 4) if k % 2 == 0 else jit(col, rng, 4))
    # stripe edge lines
    for k in range(-1, n + 1):
        u0 = k / float(n)
        t.line([(u0, 0.06), (u0 + 0.22, 0.74)], dark, 1.6)
    # top and bottom rails
    t.rect(0.0, 0.0, 1.0, 0.07, mix(CREAM, cream_d, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.025, light)
    t.rect(0.0, 0.07, 1.0, 0.10, dark)
    t.rect(0.0, 0.74, 1.0, 0.82, mix(LINE, gold_d, 0.30))
    t.rect(0.0, 0.74, 1.0, 0.765, gold_l)
    t.rect(0.0, 0.82, 1.0, 0.85, dark)
    # legs (#43332A) at the bottom
    t.rect(0.0, 0.85, 1.0, 1.0, mix(IRON_D, dark, 0.20))
    for u in (0.10, 0.34, 0.62, 0.88):
        t.rect(u, 0.85, u + 0.07, 1.0, mix(IRON_D, dark, 0.45))
        t.rect(u + 0.01, 0.85, u + 0.025, 1.0, mix(POST, light, 0.25))
    # bolts on the board
    for u in (0.08, 0.92):
        t.ell(u, 0.40, 0.022, 0.055, dark)
        t.ell(u, 0.40, 0.013, 0.034, mix(STEEL, light, 0.30))
    if sign:
        # blank sign panel (#43332A) with a cream border, no lettering, no arrow
        t.rect(0.24, 0.16, 0.76, 0.64, dark)
        t.rect(0.26, 0.18, 0.74, 0.62, mix(IRON_D, (20, 14, 10), 0.25))
        t.rect(0.29, 0.21, 0.71, 0.59, mix(CREAM, cream_d, 0.30))
        t.rect(0.29, 0.21, 0.71, 0.26, light)
        t.rect(0.29, 0.54, 0.71, 0.59, cream_d)
        t.line([(0.29, 0.21), (0.71, 0.21), (0.71, 0.59), (0.29, 0.59), (0.29, 0.21)], dark, 2.2)
        # blank faded lines only (no text)
        for k in range(2):
            v = 0.32 + k * 0.12
            t.line([(0.34, v), (rng.uniform(0.56, 0.66), v)], mix(STONE, CREAM, 0.40), 1.6)
        for _ in range(5):
            cu = rng.uniform(0.32, 0.68); cv = rng.uniform(0.24, 0.56)
            ru = rng.uniform(0.015, 0.035)
            t.ell(cu, cv, ru, ru * 0.7, mix(RUST, CREAM, rng.uniform(0.25, 0.55)))
    # rust streaks and wear
    for _ in range(10):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.10, 0.55); ln = rng.uniform(0.08, 0.20)
        t.line([(u, v), (u + rng.uniform(-0.015, 0.015), v + ln)], mix(RUST_D, col, rng.uniform(0.10, 0.40)),
               rng.uniform(1.4, 2.2))
    t.hatch(0.03, 0.84, 0.97, 0.98, dark, 10, 0.09, -0.7, 1.2)
    t.hatch(0.03, 0.04, 0.97, 0.20, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)


def paint_kudzu(t, col, rng):
    light = mix(MOSS_L, (196, 216, 132), 0.42)
    dark = mix(MOSS_D, (20, 30, 14), 0.42)
    deep = mix(MOSS_D, (8, 12, 6), 0.52)
    mid = col
    mid_l = mix(mid, MOSS_L, 0.45)
    bands_v(t, mid, rng, mix(mid, MOSS_L, 0.30), dark)
    t.blobs(deep, 16, 0.04, 0.06, 0.96, 0.96, 0.060)
    t.blobs(mix(dark, deep, 0.30), 18, 0.04, 0.06, 0.96, 0.96, 0.050)
    for _ in range(8):
        u = rng.uniform(0.06, 0.80)
        v = rng.uniform(0.05, 0.70)
        pts = [(u, v)]
        for _k in range(4):
            pts.append((min(0.97, pts[-1][0] + rng.uniform(0.03, 0.12)),
                        min(0.97, pts[-1][1] + rng.uniform(0.04, 0.12))))
        t.line(pts, mix(MUD, dark, 0.45), rng.uniform(1.6, 2.4))

    def leaf(cu, cv, ru, rv, c, ang=0.0):
        pts = []
        for k in range(7):
            a = 2.0 * math.pi * k / 6.0 + ang
            rr = 1.0 if k % 2 == 0 else 0.58
            pts.append((cu + ru * rr * math.cos(a), cv + rv * rr * math.sin(a)))
        t.poly(pts, c)
        t.ell(cu - ru * 0.18, cv - rv * 0.18, ru * 0.42, rv * 0.34, mix(c, light, 0.42))

    for layer, n, rr in ((0, 56, 0.058), (1, 64, 0.052), (2, 42, 0.046)):
        for _ in range(n):
            cu = rng.uniform(0.05, 0.95)
            cv = rng.uniform(0.04, 0.95)
            ru = rr * rng.uniform(0.7, 1.35)
            rv = ru * rng.uniform(0.75, 1.0)
            ang = rng.uniform(0.0, 1.2)
            if layer == 0:
                leaf(cu, cv, ru, rv, dark if rng.random() < 0.6 else mix(mid, dark, 0.55), ang)
            elif layer == 1:
                cc = mid if rng.random() < 0.6 else mix(mid, MOSS_L, 0.45)
                leaf(cu, cv, ru, rv, cc, ang)
                if rng.random() < 0.45:
                    t.line([(cu, cv), (cu + ru * 0.9 * math.cos(ang - 0.5), cv + rv * 0.9 * math.sin(ang - 0.5))],
                           deep, 1.0)
            else:
                cc = light if rng.random() < 0.5 else mid_l
                leaf(cu, cv, ru * 0.85, rv * 0.85, cc, ang)
                if rng.random() < 0.30:
                    t.line([(cu, cv), (cu - ru * 0.8, cv - rv * 0.8)], deep, 1.0)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.poly([(0, 0.90), (1, 0.90), (1, 0.97), (0, 0.97)], mix(deep, dark, 0.35))
    t.blobs(mix(deep, dark, 0.30), 10, 0.04, 0.86, 0.96, 0.99, 0.036)
    t.blobs(light, 10, 0.05, 0.06, 0.95, 0.54, 0.036)
    t.hatch(0.03, 0.68, 0.97, 0.97, deep, 16, 0.10, -0.7, 1.3)
    t.hatch(0.03, 0.06, 0.97, 0.34, mix(light, (224, 240, 180), 0.24), 10, 0.09, -0.55, 1.15)
    t.hatch(0.03, 0.30, 0.97, 0.70, deep, 9, 0.08, 0.75, 1.05)
    t.wear(light, 4, 1.4)


D = {
    "Creek_Slab": paint_creek,
    "Deck": paint_deck, "East_Stub": paint_stub,
    "Fallen_Chunk": paint_chunk,
    "Rubble_A": lambda t, c, r: paint_rubble(t, c, r, True),
    "Rubble_B": lambda t, c, r: paint_rubble(t, c, r, False),
    "Pier": paint_pier, "Pier_Cap": paint_cap,
    "Abutment_West": lambda t, c, r: paint_abutment(t, c, r, True),
    "Abutment_East": lambda t, c, r: paint_abutment(t, c, r, False),
    "Guardrail_Front_Rail": paint_rail, "Guardrail_Back_Rail": paint_rail,
    "Twisted_Guardrail": paint_twisted,
    "Barricade_Approach": lambda t, c, r: paint_barricade(t, c, r, False),
    "Barricade_Collapse": lambda t, c, r: paint_barricade(t, c, r, True),
    "Kudzu_Bank_L": paint_kudzu, "Kudzu_Bank_R": paint_kudzu, "Kudzu_Deck": paint_kudzu,
    "Deck_Rubble": lambda t, c, r: paint_rubble(t, c, r, True),
}
for _i in range(1, 6):
    D["Guardrail_Front_Post_%d" % _i] = paint_post
for _i in range(1, 5):
    D["Guardrail_Back_Post_%d" % _i] = paint_post


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect, rng)
    fn = D.get(name)
    if fn is None:
        raise RuntimeError("no painter for " + name)
    fn(t, col, rng)


def main():
    global IMG
    rng = random.Random(0xB21D6E5A)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 28, len(rects)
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
