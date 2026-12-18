"""# fixpass7-bank-the-vault-ground
# fixpass6-bank-the-vault-walls
# fixpass5-bank-the-vault-doors
# fixpass4-bank-the-vault-roof
# fixpass1-bank-the-vault-atlas
Hand-painted 1024 px atlas for bank-the-vault (system Python + PIL).

25 tiles: Ground_Slab, Body, Roof 256 px; Foundation, Canopy, Entry_Surround
192 px; Chimney_L, Chimney_R, Win_Front_L, Win_Front_R, Win_Side, Win_Back,
Door, Back_Door 160 px; Step_1..3, Lantern_L/R, Plaque, Back_Step,
Canopy_Column_1/2, Bush_L/R 128 px.
Every tile gets 3 clean flat value bands; crisp joints, panels and leaves only, no hatching, wear, cracks, blobs or ellipses.
Palette from the spec rows; no readable lettering (the stone plaque and the
door panels are blank, no '$' sign, no bank logo, no opening-hours text); the
roof is mid sage-grey metal (#8B939C / #56606A with #A6512A rust bloom, not
near-black); window glass is sepia paint, bars are paint; lantern lenses are
warm paint, no emission; ivy and moss are paint.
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
                   "bank-the-vault-paint.png")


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


# ------------------------------------------------------------------ palette --
CONC = H("#B4B2A6")
STONE = H("#8C7A64")
WEED = H("#6E7048")
DAMP = H("#6A5040")
CREAM = H("#D6C3A3")
SAND = H("#A8946F")
IVY = H("#5A7830")
ROOF = H("#8B939C")
SEAM = H("#56606A")
RUST = H("#A6512A")
SHADOW = H("#984436")
GLASS = H("#3B4A5A")
BARS = H("#43332A")
DOOR = H("#4E5434")
DOOR_L = H("#6E7048")
BRASS = H("#C9AA56")
LAMP = H("#E8A43A")
TIMBER = H("#6A5040")
MOSS = H("#5A7830")
MOSS_D = H("#384820")
MOSS_L = H("#7C9648")


# ------------------------------------------------------------------ painters -
def paint_lot(t, col, rng):
    # fixpass7: clean 3-band concrete slab: crisp 6x4 joint grid, curb border, edge gravel strip, angular patches/leaf clumps; no ell/hatch/wear/cracks.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    gravel = STONE
    gravel_l = mix(STONE, (240, 238, 228), 0.38)
    gravel_d = mix(STONE, (30, 26, 20), 0.40)
    weed = WEED
    weed_l = mix(WEED, MOSS_L, 0.45)
    weed_d = mix(WEED, (30, 40, 20), 0.45)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.30))
    t.rect(0.0, 0.30, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(col, dark, 0.30))
    # clean panel tone variation (4 x 3 crisp panel tones)
    for r in range(4):
        for c in range(6):
            u0, u1 = c / 6.0, (c + 1) / 6.0
            v0, v1 = r / 4.0, (r + 1) / 4.0
            if (r + c) % 2 == 0:
                t.rect(u0, v0, u1, v1, mix(col, light, 0.10))
            else:
                t.rect(u0, v0, u1, v1, mix(col, dark, 0.10))
    # crisp 6 x 4 joint grid
    for c in range(1, 6):
        u = c / 6.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)
        t.line([(u + 0.006, 0.0), (u + 0.006, 1.0)], mix(col, light, 0.45), 0.7)
    for r in range(1, 4):
        v = r / 4.0
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.008), (1.0, v + 0.008)], mix(col, light, 0.45), 0.7)
    # edge gravel strip: crisp border frame, 0.04 wide
    e = 0.04
    g2 = mix(gravel, col, 0.25)
    t.rect(0.0, 0.0, 1.0, e, g2)
    t.rect(0.0, 1.0 - e, 1.0, 1.0, g2)
    t.rect(0.0, e, e, 1.0 - e, g2)
    t.rect(1.0 - e, e, 1.0, 1.0 - e, g2)
    t.line([(0.0, e), (1.0, e)], deep, 1.2)
    t.line([(0.0, 1.0 - e), (1.0, 1.0 - e)], deep, 1.2)
    t.line([(e, e), (e, 1.0 - e)], deep, 1.2)
    t.line([(1.0 - e, e), (1.0 - e, 1.0 - e)], deep, 1.2)
    # clean concrete curb border bands along the +X (right) and front (bottom) edges
    cb0, cb1 = 0.04, 0.10
    curb = mix(col, light, 0.40)
    t.rect(1.0 - cb1, 0.0, 1.0 - cb0, 1.0, curb)
    t.rect(1.0 - cb1, 0.0, 1.0 - cb1 + 0.012, 1.0, mix(col, light, 0.62))
    t.line([(1.0 - cb1, 0.0), (1.0 - cb1, 1.0)], deep, 1.3)
    t.line([(1.0 - cb0, 0.0), (1.0 - cb0, 1.0)], deep, 1.3)
    t.rect(0.0, 1.0 - cb1, 1.0, 1.0 - cb0, curb)
    t.rect(0.0, 1.0 - cb1, 1.0, 1.0 - cb1 + 0.012, mix(col, light, 0.62))
    t.line([(0.0, 1.0 - cb1), (1.0, 1.0 - cb1)], deep, 1.3)
    t.line([(0.0, 1.0 - cb0), (1.0, 1.0 - cb0)], deep, 1.3)
    # 5 compact angular gravel patches (6-sided polygons, 3 clean tones, no ellipses)
    patches = [
        (0.20, 0.18, 0.050, 0.034), (0.47, 0.34, 0.042, 0.030), (0.72, 0.61, 0.048, 0.032),
        (0.30, 0.70, 0.044, 0.030), (0.62, 0.82, 0.040, 0.028),
    ]
    for (cu, cv, ru, rv) in patches:
        pts = [(cu - ru, cv - rv * 0.25), (cu - ru * 0.25, cv - rv), (cu + ru * 0.70, cv - rv * 0.70),
               (cu + ru, cv + rv * 0.20), (cu + ru * 0.20, cv + rv), (cu - ru * 0.70, cv + rv * 0.60)]
        t.poly(pts, gravel)
        t.poly([(cu - ru * 0.45, cv - rv * 0.35), (cu + ru * 0.35, cv - rv * 0.45),
                (cu + ru * 0.10, cv + rv * 0.15), (cu - ru * 0.35, cv + rv * 0.20)], gravel_l)
        t.poly([(cu + ru * 0.10, cv + rv * 0.35), (cu + ru * 0.80, cv + rv * 0.10),
                (cu + ru * 0.30, cv + rv * 0.85)], gravel_d)
        t.line(pts + [pts[0]], deep, 0.9)
    # 5 crisp angular leaf weed clumps at joint crossings/corners (no ellipses/hatch)
    clumps = [(0.17, 0.27), (0.52, 0.47), (0.82, 0.22), (0.36, 0.73), (0.77, 0.74)]
    for (cu, cv) in clumps:
        leaves = [(-0.045, 0.010, 0.040, 0.022, -0.5, weed_d),
                  (0.040, 0.020, 0.044, 0.024, 0.4, weed),
                  (-0.010, -0.035, 0.038, 0.020, 0.1, weed_l),
                  (0.030, -0.030, 0.032, 0.018, -0.6, weed)]
        for (du, dv, ru, rv, ang, cc) in leaves:
            pts = []
            for k in range(5):
                a = 2.0 * math.pi * k / 5.0 + ang
                rr = 1.0 if k % 2 == 0 else 0.55
                pts.append((cu + du + ru * rr * math.cos(a), cv + dv + rv * rr * math.sin(a)))
            t.poly(pts, cc)
            t.line(pts + [pts[0]], deep, 0.8)

def paint_limestone(t, col, rng):
    # fixpass6: clean 3-band limestone body, crisp ashlar courses, plinth/belt/cornice bands; no hatch/wear/cracks/ivy.
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.55)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.32))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(col, dark, 0.30))
    # crisp 8 stone courses between cornice and plinth (v=0 top y 4.6, v=1 bottom y 0.5)
    rows = 8
    v_top, v_bot = 0.074, 0.902
    for k in range(rows + 1):
        v = v_top + (v_bot - v_top) * k / rows
        t.line([(0.0, v), (1.0, v)], deep, 1.3)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], hi, 0.6)
    for k in range(rows):
        v0 = v_top + (v_bot - v_top) * k / rows
        v1 = v_top + (v_bot - v_top) * (k + 1) / rows
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 7):
            u = (j + off) / 7.0
            if 0.04 < u < 0.96:
                t.line([(u, v0), (u, v1)], deep, 1.1)
    # corner pilaster faces at both edges: crisp quoins
    for (u0, u1, inner) in ((0.0, 0.032, 0.026), (1.0, 0.968, 0.974)):
        t.rect(min(u0, u1), v_top, max(u0, u1), v_bot, mix(col, light, 0.18))
        t.rect(inner, v_top, inner + 0.006 if u0 == 0.0 else inner, v_bot, deep)
        t.line([(u0, v_top), (u0, v_bot)], deep, 1.2)
        t.line([(u1, v_top), (u1, v_bot)], deep, 1.2)
        for k in range(1, rows):
            v = v_top + (v_bot - v_top) * k / rows
            t.line([(min(u0, u1), v), (max(u0, u1), v)], deep, 1.0)
    # raised belt course band (y 2.62..2.82 -> v 0.434..0.483)
    t.rect(0.0, 0.434, 1.0, 0.483, mix(col, light, 0.28))
    t.rect(0.0, 0.434, 1.0, 0.444, hi)
    t.rect(0.0, 0.473, 1.0, 0.483, deep)
    t.line([(0.0, 0.434), (1.0, 0.434)], deep, 1.3)
    t.line([(0.0, 0.483), (1.0, 0.483)], deep, 1.3)
    # cornice band at the top, plinth band at the bottom
    t.rect(0.0, 0.0, 1.0, 0.074, mix(col, light, 0.36))
    t.rect(0.0, 0.0, 1.0, 0.022, hi)
    t.rect(0.0, 0.064, 1.0, 0.074, deep)
    t.line([(0.0, 0.074), (1.0, 0.074)], deep, 1.4)
    t.rect(0.0, 0.902, 1.0, 1.0, mix(dark, col, 0.25))
    t.rect(0.0, 0.902, 1.0, 0.918, mix(col, dark, 0.15))
    t.line([(0.0, 0.902), (1.0, 0.902)], deep, 1.5)

def paint_roof(t, col, rng):
    # fixpass4: clean 3-band standing-seam roof; no hatch, wear or rust.
    light = mix(col, (226, 230, 234), 0.40)
    dark = mix(col, SEAM, 0.55)
    deep = mix(SEAM, (18, 22, 28), 0.45)
    hi = mix(col, light, 0.50)
    clip_d = mix(SEAM, (16, 20, 24), 0.55)
    clip_l = mix(SEAM, (236, 240, 244), 0.60)
    # 3 clean value bands (light top, base mid, dark bottom)
    t.rect(0.0, 0.0, 1.0, 0.25, light)
    t.rect(0.0, 0.25, 1.0, 0.50, col)
    t.rect(0.0, 0.50, 1.0, 1.0, dark)
    t.line([(0.0, 0.25), (1.0, 0.25)], mix(light, col, 0.40), 0.7)
    t.line([(0.0, 0.50), (1.0, 0.50)], mix(col, dark, 0.40), 0.7)
    # 16 crisp standing seams per tile: they line up with every 2nd roof rib
    n = 16
    for k in range(n):
        u = k / float(n)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.0)
        t.line([(u - 0.010, 0.0), (u - 0.010, 1.0)], hi, 0.5)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(col, deep, 0.45), 0.5)
    # fixed clip / rivet marks on every seam, two rows
    for k in range(n):
        u = k / float(n)
        for vv in (0.18, 0.64):
            t.rect(u - 0.014, vv - 0.022, u + 0.014, vv + 0.022, clip_d)
            t.rect(u - 0.014, vv - 0.022, u + 0.014, vv - 0.011, clip_l)


def paint_foundation(t, col, rng):
    # fixpass6: clean 3-band foundation course with raised water-table ledge; no hatch/wear/cracks/streaks.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.50)
    # 3 clean value bands (v=0 top y 0.5, v=1 bottom y 0.15)
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.30))
    t.rect(0.0, 0.30, 1.0, 0.62, col)
    t.rect(0.0, 0.62, 1.0, 1.0, mix(col, dark, 0.30))
    # water-table ledge strip (y 0.36..0.50 -> v 0..0.40)
    t.rect(0.0, 0.0, 1.0, 0.40, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.06, hi)
    t.rect(0.0, 0.355, 1.0, 0.40, deep)
    t.line([(0.0, 0.40), (1.0, 0.40)], deep, 1.6)
    # crisp block joints in the base course below the ledge
    for k in range(1, 3):
        u = k / 3.0
        t.line([(u, 0.40), (u, 1.0)], deep, 1.2)
    t.line([(0.5, 0.40), (0.5, 1.0)], mix(deep, col, 0.30), 0.8)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, deep, 0.25))
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.4)

def paint_canopy(t, col, rng):
    # fixpass6: clean 3-band standing-seam canopy, 7 ribs at v=k/8, timber fascia both edges, drip edge; no rust/hatch/wear.
    light = mix(col, (226, 230, 234), 0.40)
    dark = mix(col, SEAM, 0.55)
    deep = mix(SEAM, (18, 22, 28), 0.45)
    hi = mix(col, light, 0.50)
    tim = TIMBER
    tim_l = mix(TIMBER, (170, 130, 96), 0.35)
    tim_d = mix(TIMBER, (24, 16, 10), 0.45)
    # 3 clean value bands on the metal deck
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    # 7 crisp standing seams aligned with the raised ribs at v = k/8
    for k in range(1, 8):
        v = k / 8.0
        t.line([(0.0, v), (1.0, v)], deep, 2.0)
        t.line([(0.0, v - 0.008), (1.0, v - 0.008)], hi, 0.8)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, dark, 0.40), 0.8)
    # crisp panel joints along x
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.08), (u, 0.92)], mix(col, dark, 0.35), 1.0)
    # timber fascia boards on both long edges (v 0..0.08 and 0.92..1.0)
    for (v0, v1) in ((0.0, 0.08), (0.92, 1.0)):
        t.rect(0.0, v0, 1.0, v1, tim)
        t.rect(0.0, v0, 1.0, v0 + 0.022, tim_l)
        t.rect(0.0, v1 - 0.018, 1.0, v1, tim_d)
        t.line([(0.0, v0), (1.0, v0)], tim_d, 1.2)
        t.line([(0.0, v1), (1.0, v1)], tim_d, 1.2)
        for k in range(1, 5):
            u = k / 5.0
            t.line([(u, v0), (u, v1)], tim_d, 1.0)
    # crisp drip edge band at the outer end
    t.rect(0.97, 0.0, 1.0, 1.0, deep)
    t.rect(0.97, 0.0, 0.985, 1.0, mix(SEAM, (200, 208, 214), 0.30))
    t.line([(0.97, 0.0), (0.97, 1.0)], deep, 1.2)

def paint_entry(t, col, rng):
    # fixpass5: clean 3-band limestone surround, crisp joints; no hatch/wear/cracks.
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    shadow = mix(SHADOW, col, 0.35)
    hi = mix(col, light, 0.55)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.35))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(dark, col, 0.20))
    # crisp stone courses (v=0 top y 3.85, v=1 bottom y 0.75)
    for k in range(1, 5):
        v = k / 5.0
        t.line([(0.0, v), (1.0, v)], deep, 1.2)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], hi, 0.5)
    for k in range(5):
        v0 = k / 5.0; v1 = (k + 1) / 5.0
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 6):
            u = (j + off) / 6.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.0)
    # raised pilaster and lintel faces: crisp borders
    for (u0, u1) in ((0.0, 0.14), (0.86, 1.0)):
        t.rect(u0, 0.0, u0 + 0.02, 1.0, hi)
        t.rect(u1 - 0.02, 0.0, u1, 1.0, deep)
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.2)
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.2)
    t.line([(0.0, 0.12), (1.0, 0.12)], deep, 1.4)
    t.line([(0.0, 0.14), (1.0, 0.14)], hi, 0.6)
    # shadow band (#984436 shadow) at the bottom, crisp edge
    t.rect(0.0, 0.86, 1.0, 1.0, shadow)
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.2)


def paint_chimney(t, col, rng):
    # fixpass4: clean 3-band stone courses, straps + rivets, cap band; no hatch, wear, moss or cracks.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    cap = BARS
    cap_l = mix(SEAM, (200, 208, 214), 0.30)
    strap = mix(SEAM, (24, 28, 32), 0.55)
    strap_l = mix(SEAM, (206, 214, 220), 0.36)
    rivet = mix(BARS, (210, 200, 180), 0.42)
    # 3 clean value bands: v=0 top y 5.6, v=1 bottom y 0
    t.rect(0.0, 0.0, 1.0, 0.30, mix(col, light, 0.32))
    t.rect(0.0, 0.30, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    # crisp 9 stone courses
    rows = 9
    for k in range(rows):
        v0 = k / float(rows); v1 = (k + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.2)
        t.line([(0.0, v0 + 0.009), (1.0, v0 + 0.009)], mix(col, light, 0.40), 0.5)
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 4):
            u = (j + off) / 4.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.0)
    # strap bands with fixed rivet rows
    for vv in (0.36, 0.72):
        t.rect(0.0, vv, 1.0, vv + 0.045, strap)
        t.rect(0.0, vv, 1.0, vv + 0.012, strap_l)
        t.line([(0.0, vv + 0.045), (1.0, vv + 0.045)], deep, 1.0)
        for cu in (0.10, 0.32, 0.54, 0.76, 0.92):
            t.rect(cu - 0.022, vv + 0.010, cu + 0.022, vv + 0.034, rivet)
            t.rect(cu - 0.014, vv + 0.014, cu + 0.014, vv + 0.022, mix(rivet, (255, 250, 235), 0.40))
    # crisp cap band at the top
    t.rect(0.0, 0.0, 1.0, 0.09, cap)
    t.rect(0.0, 0.0, 1.0, 0.025, cap_l)
    t.rect(0.0, 0.09, 1.0, 0.11, deep)
    t.line([(0.0, 0.09), (1.0, 0.09)], deep, 1.2)


def paint_window(t, col, rng):
    # fixpass6: clean 3-band barred window: sepia panes, crisp frame/mullions/bars/sill; no hatch/wear/glare.
    frame = CREAM
    frame_l = mix(CREAM, (255, 250, 235), 0.38)
    frame_d = mix(CREAM, SAND, 0.48)
    glass_l = mix(GLASS, (150, 160, 170), 0.32)
    glass_d = mix(GLASS, (16, 20, 26), 0.38)
    deep = mix(BARS, (10, 8, 6), 0.40)
    bar_l = mix(SEAM, (200, 208, 214), 0.30)
    t.fill(mix(frame, frame_l, 0.25))
    # 3 clean value bands on the frame
    t.rect(0.0, 0.0, 1.0, 0.30, frame_l)
    t.rect(0.0, 0.30, 1.0, 0.64, frame)
    t.rect(0.0, 0.64, 1.0, 1.0, frame_d)
    # 2 x 2 sepia glass panes, crisp edges, no glare or hatch
    for (u0, v0, u1, v1) in ((0.10, 0.10, 0.46, 0.46), (0.54, 0.10, 0.90, 0.46),
                             (0.10, 0.54, 0.46, 0.90), (0.54, 0.54, 0.90, 0.90)):
        t.rect(u0, v0, u1, v1, glass_d)
        t.rect(u0 + 0.018, v0 + 0.018, u1 - 0.018, v1 - 0.018, GLASS)
        t.rect(u0 + 0.018, v0 + 0.018, u1 - 0.018, v0 + 0.11, mix(GLASS, glass_l, 0.55))
        t.rect(u0 + 0.018, v1 - 0.07, u1 - 0.018, v1 - 0.018, glass_d)
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.1)
    # crisp mullions
    t.rect(0.46, 0.0, 0.54, 1.0, frame_d)
    t.rect(0.0, 0.46, 1.0, 0.54, frame_d)
    t.rect(0.47, 0.0, 0.50, 1.0, frame_l)
    t.rect(0.0, 0.47, 1.0, 0.50, frame_l)
    t.line([(0.46, 0.0), (0.46, 1.0)], deep, 1.0)
    t.line([(0.54, 0.0), (0.54, 1.0)], deep, 1.0)
    t.line([(0.0, 0.46), (1.0, 0.46)], deep, 1.0)
    t.line([(0.0, 0.54), (1.0, 0.54)], deep, 1.0)
    # iron bars: 3 vertical + 1 horizontal, 3 value steps each
    for u in (0.28, 0.50, 0.72):
        t.rect(u - 0.030, 0.06, u + 0.030, 0.90, BARS)
        t.rect(u - 0.030, 0.06, u - 0.012, 0.90, bar_l)
        t.rect(u + 0.016, 0.06, u + 0.030, 0.90, deep)
    t.rect(0.06, 0.30, 0.94, 0.36, BARS)
    t.rect(0.06, 0.30, 0.94, 0.318, bar_l)
    t.rect(0.06, 0.345, 0.94, 0.36, deep)
    # raised stone sill at the bottom
    t.rect(0.0, 0.90, 1.0, 1.0, frame_d)
    t.rect(0.0, 0.90, 1.0, 0.955, frame_l)
    t.rect(0.0, 0.90, 1.0, 0.922, frame)
    t.rect(0.0, 0.975, 1.0, 1.0, frame_d)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.2)

def paint_win_back(t, col, rng):
    # fixpass6: clean 3-band back window: sepia panes, crisp trim/mullions/sill; no hatch/wear/glare.
    trim = CREAM
    trim_l = mix(CREAM, (255, 250, 235), 0.38)
    trim_d = mix(CREAM, SAND, 0.48)
    glass_l = mix(GLASS, (150, 160, 170), 0.32)
    glass_d = mix(GLASS, (16, 20, 26), 0.38)
    deep = mix(SAND, (30, 26, 20), 0.45)
    t.fill(mix(trim, trim_l, 0.25))
    t.rect(0.0, 0.0, 1.0, 0.30, trim_l)
    t.rect(0.0, 0.30, 1.0, 0.64, trim)
    t.rect(0.0, 0.64, 1.0, 1.0, trim_d)
    for (u0, v0, u1, v1) in ((0.10, 0.10, 0.46, 0.46), (0.54, 0.10, 0.90, 0.46),
                             (0.10, 0.54, 0.46, 0.90), (0.54, 0.54, 0.90, 0.90)):
        t.rect(u0, v0, u1, v1, glass_d)
        t.rect(u0 + 0.018, v0 + 0.018, u1 - 0.018, v1 - 0.018, GLASS)
        t.rect(u0 + 0.018, v0 + 0.018, u1 - 0.018, v0 + 0.11, mix(GLASS, glass_l, 0.55))
        t.rect(u0 + 0.018, v1 - 0.07, u1 - 0.018, v1 - 0.018, glass_d)
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.1)
    t.rect(0.46, 0.0, 0.54, 1.0, trim_d)
    t.rect(0.0, 0.46, 1.0, 0.54, trim_d)
    t.rect(0.47, 0.0, 0.50, 1.0, trim_l)
    t.rect(0.0, 0.47, 1.0, 0.50, trim_l)
    t.line([(0.46, 0.0), (0.46, 1.0)], deep, 1.0)
    t.line([(0.54, 0.0), (0.54, 1.0)], deep, 1.0)
    t.line([(0.0, 0.46), (1.0, 0.46)], deep, 1.0)
    t.line([(0.0, 0.54), (1.0, 0.54)], deep, 1.0)
    t.rect(0.0, 0.90, 1.0, 1.0, trim_d)
    t.rect(0.0, 0.90, 1.0, 0.955, trim_l)
    t.rect(0.0, 0.90, 1.0, 0.922, trim)
    t.rect(0.0, 0.975, 1.0, 1.0, trim_d)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.2)

def paint_door(t, col, rng, handle_side="r"):
    # fixpass5: clean 3-band green door, crisp frame and panel borders; no hatch/wear.
    light = mix(DOOR_L, (170, 176, 120), 0.35)
    dark = mix(DOOR, (16, 20, 10), 0.40)
    deep = mix(DOOR, (10, 12, 6), 0.50)
    brass_l = mix(BRASS, (255, 240, 180), 0.40)
    brass_d = mix(BRASS, (70, 52, 18), 0.45)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.33, mix(col, light, 0.28))
    t.rect(0.0, 0.33, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(col, dark, 0.35))
    # outer stile and rail frame
    t.rect(0.0, 0.0, 0.07, 1.0, mix(col, dark, 0.30))
    t.rect(0.93, 0.0, 1.0, 1.0, mix(col, dark, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, dark, 0.35))
    t.rect(0.0, 0.94, 1.0, 1.0, mix(col, dark, 0.35))
    t.rect(0.0, 0.48, 1.0, 0.52, mix(col, dark, 0.30))
    for (u0, v0, u1, v1) in ((0.07, 0.06, 0.93, 0.06), (0.07, 0.94, 0.93, 0.94),
                             (0.07, 0.48, 0.93, 0.48), (0.07, 0.52, 0.93, 0.52),
                             (0.07, 0.0, 0.07, 1.0), (0.93, 0.0, 0.93, 1.0),
                             (0.0, 0.06, 1.0, 0.06), (0.0, 0.94, 1.0, 0.94)):
        t.line([(u0, v0), (u1, v1)], deep, 1.1)
    # two blank raised panels (#6E7048 outlines), no lettering
    for (u0, v0, u1, v1) in ((0.13, 0.10, 0.87, 0.44), (0.13, 0.56, 0.87, 0.90)):
        t.rect(u0, v0, u1, v1, mix(col, DOOR_L, 0.30))
        t.rect(u0, v0, u1, v0 + 0.05, mix(DOOR_L, light, 0.30))
        t.rect(u0, v1 - 0.05, u1, v1, mix(col, dark, 0.28))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.3)
        t.line([(u0 + 0.012, v0 + 0.012), (u1 - 0.012, v0 + 0.012)], mix(DOOR_L, light, 0.45), 0.5)
    # handle paint outline (no ellipse), side matches the 3D handle bar
    if handle_side == "r":
        hu0, hu1 = 0.80, 0.88
    else:
        hu0, hu1 = 0.12, 0.20
    t.rect(hu0, 0.44, hu1, 0.56, brass_d)
    t.rect(hu0 + 0.01, 0.45, hu1 - 0.01, 0.55, BRASS)
    t.rect(hu0 + 0.01, 0.45, hu1 - 0.01, 0.48, brass_l)
    t.line([(hu0, 0.44), (hu1, 0.44), (hu1, 0.56), (hu0, 0.56), (hu0, 0.44)], deep, 1.0)
    # kick plate at the bottom
    t.rect(0.07, 0.90, 0.93, 0.94, mix(SEAM, col, 0.35))
    t.rect(0.07, 0.90, 0.93, 0.912, mix(SEAM, (200, 208, 214), 0.35))
    t.line([(0.07, 0.90), (0.93, 0.90)], deep, 0.9)


def paint_step(t, col, rng):
    # fixpass5: clean 3-band stone step, crisp tread nosing, riser joint and block joints.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.50)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.35))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(dark, col, 0.20))
    # 0.03 m tread nosing band at the top, crisp joint
    t.rect(0.0, 0.0, 1.0, 0.09, mix(col, light, 0.48))
    t.rect(0.0, 0.09, 1.0, 0.12, deep)
    t.line([(0.0, 0.12), (1.0, 0.12)], hi, 0.6)
    # riser relief band at the bottom
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.30))
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.2)
    # crisp block joints across the tread/riser face
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.12), (u, 0.86)], deep, 1.1)
    t.line([(0.5, 0.12), (0.5, 0.86)], mix(col, deep, 0.35), 0.6)


def paint_lantern(t, col, rng):
    # fixpass5: clean dark frame with two inset warm lens panes, 3 value bands; no hatch/wear.
    frame = BARS
    frame_l = mix(SEAM, (200, 208, 214), 0.30)
    frame_d = mix(BARS, (14, 10, 8), 0.40)
    lens_l = mix(col, (255, 236, 170), 0.45)
    lens_d = mix(col, (120, 70, 16), 0.40)
    # outer frame field
    t.fill(mix(frame, frame_d, 0.20))
    # warm lens field with 3 clean value bands (paint only, no emission)
    t.rect(0.0, 0.16, 1.0, 0.34, lens_l)
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 0.84, lens_d)
    # top and bottom frame bands
    t.rect(0.0, 0.0, 1.0, 0.16, frame_d)
    t.rect(0.0, 0.84, 1.0, 1.0, frame_d)
    t.rect(0.0, 0.0, 1.0, 0.03, frame_l)
    # side frame bands
    t.rect(0.0, 0.0, 0.12, 1.0, frame)
    t.rect(0.88, 0.0, 1.0, 1.0, frame)
    # crisp center mullion (samples on the 3D frame bars)
    t.rect(0.42, 0.0, 0.58, 1.0, frame)
    t.rect(0.40, 0.0, 0.42, 1.0, frame_d)
    t.rect(0.58, 0.0, 0.60, 1.0, frame_d)
    # crisp pane borders
    for (u0, u1) in ((0.12, 0.40), (0.60, 0.88)):
        t.line([(u0, 0.16), (u1, 0.16)], frame_d, 1.0)
        t.line([(u0, 0.84), (u1, 0.84)], frame_d, 1.0)
        t.line([(u0, 0.16), (u0, 0.84)], frame_d, 1.0)
        t.line([(u1, 0.16), (u1, 0.84)], frame_d, 1.0)
    t.line([(0.0, 0.16), (1.0, 0.16)], frame_l, 0.5)


def paint_plaque(t, col, rng):
    # fixpass5: clean 3-band blank stone plaque with crisp raised border; no lettering, no hatch/wear.
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.50)
    # 3 clean value bands on the stone field
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.35))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(dark, col, 0.20))
    # crisp stone border frame (#A8946F edge)
    b = mix(col, SAND, 0.45)
    t.rect(0.0, 0.0, 1.0, 0.12, b)
    t.rect(0.0, 0.88, 1.0, 1.0, b)
    t.rect(0.0, 0.0, 0.07, 1.0, b)
    t.rect(0.93, 0.0, 1.0, 1.0, b)
    t.rect(0.0, 0.0, 1.0, 0.03, hi)
    t.rect(0.0, 0.0, 0.02, 1.0, hi)
    t.line([(0.07, 0.12), (0.93, 0.12), (0.93, 0.88), (0.07, 0.88), (0.07, 0.12)], deep, 1.3)
    t.line([(0.0, 0.12), (1.0, 0.12)], deep, 1.0)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.0)
    t.line([(0.07, 0.0), (0.07, 1.0)], deep, 1.0)
    t.line([(0.93, 0.0), (0.93, 1.0)], deep, 1.0)
    t.line([(0.07, 0.13), (0.93, 0.13)], hi, 0.5)
    # blank plaque face: no lettering, no '$' sign, no logo


def paint_column(t, col, rng):
    # fixpass6: clean 3-band stone column, crisp courses, square base plinth and capital bands; no hatch/moss/cracks.
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.50)
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.32))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(col, dark, 0.30))
    # shaft courses between capital (top 8.5%) and plinth (bottom 13%)
    rows = 6
    v_top, v_bot = 0.085, 0.87
    for k in range(rows + 1):
        v = v_top + (v_bot - v_top) * k / rows
        t.line([(0.0, v), (1.0, v)], deep, 1.3)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], hi, 0.6)
    for k in range(rows):
        v0 = v_top + (v_bot - v_top) * k / rows
        v1 = v_top + (v_bot - v_top) * (k + 1) / rows
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 3):
            u = (j + off) / 3.0
            if 0.03 < u < 0.97:
                t.line([(u, v0), (u, v1)], deep, 1.0)
    # square capital band at top
    t.rect(0.0, 0.0, 1.0, 0.085, mix(col, light, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.022, hi)
    t.rect(0.0, 0.072, 1.0, 0.085, deep)
    t.line([(0.0, 0.085), (1.0, 0.085)], deep, 1.4)
    # square base plinth at bottom (y 0.15..0.55 -> v 0.87..1.0)
    t.rect(0.0, 0.87, 1.0, 1.0, mix(col, dark, 0.28))
    t.rect(0.0, 0.87, 1.0, 0.89, mix(col, light, 0.20))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.line([(0.0, 0.87), (1.0, 0.87)], deep, 1.5)

def paint_bush(t, col, rng):
    # fixpass6: clean 3-band faceted bush: crisp angular leaves only; no blobs, smears, hatch or wear.
    light = mix(MOSS_L, (196, 216, 132), 0.42)
    dark = mix(MOSS_D, (44, 60, 30), 0.45)
    deep = mix(MOSS_D, (30, 42, 22), 0.35)
    mid = col
    mid_l = mix(mid, MOSS_L, 0.45)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.34, mix(mid, MOSS_L, 0.28))
    t.rect(0.0, 0.34, 1.0, 0.66, mid)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)

    def leaf(cu, cv, ru, rv, c, ang=0.0):
        pts = []
        for k in range(7):
            a = 2.0 * math.pi * k / 6.0 + ang
            rr = 1.0 if k % 2 == 0 else 0.58
            pts.append((cu + ru * rr * math.cos(a), cv + rv * rr * math.sin(a)))
        t.poly(pts, c)
        t.poly([(cu, cv),
                (cu + ru * 0.78 * math.cos(ang + 0.35), cv + rv * 0.78 * math.sin(ang + 0.35)),
                (cu + ru * 0.25 * math.cos(ang - 0.5), cv + rv * 0.25 * math.sin(ang - 0.5))],
               mix(c, light, 0.45))

    # fixed layered faceted leaf layout, no random speckle or ellipses
    for layer, rr in ((0, 0.062), (1, 0.055), (2, 0.048)):
        for row in range(5):
            for col_i in range(5):
                cu = 0.10 + col_i * 0.20 + (0.05 if row % 2 else 0.0)
                cv = 0.10 + row * 0.19
                if cu > 0.96 or cv > 0.94:
                    continue
                ang = ((row + col_i + layer) % 3) * 0.6 - 0.6
                if layer == 0:
                    cc = dark if (row + col_i) % 2 == 0 else mix(mid, dark, 0.55)
                elif layer == 1:
                    cc = mid if (row + col_i) % 2 == 0 else mid_l
                else:
                    cc = light if (row + col_i) % 2 == 0 else mid_l
                leaf(cu, cv, rr, rr * 0.86, cc, ang)
    # crisp ground shadow strip at the bottom
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.4)
D = {
    "Ground_Slab": paint_lot, "Body": paint_limestone, "Roof": paint_roof,
    "Foundation": paint_foundation, "Canopy": paint_canopy, "Entry_Surround": paint_entry,
    "Chimney_L": paint_chimney, "Chimney_R": paint_chimney,
    "Win_Front_L": paint_window, "Win_Front_R": paint_window, "Win_Side": paint_window,
    "Win_Back": paint_win_back,
    "Door": lambda t, c, r: paint_door(t, c, r, "r"),
    "Back_Door": lambda t, c, r: paint_door(t, c, r, "l"),
    "Step_1": paint_step, "Step_2": paint_step, "Step_3": paint_step, "Back_Step": paint_step,
    "Lantern_L": paint_lantern, "Lantern_R": paint_lantern,
    "Plaque": paint_plaque,
    "Canopy_Column_1": paint_column, "Canopy_Column_2": paint_column,
    "Bush_L": paint_bush, "Bush_R": paint_bush,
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
    rng = random.Random(0xBA4C7A11)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 25, len(rects)
    for name in sorted(rects):
        paint_tile(name, rects[name], rng)
    # fixpass4: paint luma floor 44 on the PIL convert("L") (ITU-R 601) formula
    # L = 0.299 R + 0.587 G + 0.114 B, so PIL L min and Rec.709 both stay >= 44
    px = IMG.load()
    for yy in range(IMG.height):
        for xx in range(IMG.width):
            r0, g0, b0 = px[xx, yy]
            lum601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
            lum709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
            lum = lum601 if lum601 < lum709 else lum709
            if lum < 45.0:
                add = int(math.ceil(45.0 - lum))
                px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
    IMG.save(OUT, optimize=True)
    print("ATLAS_DONE", OUT, IMG.size, "tiles", len(rects), "max_y", max(r[3] for r in rects.values()))


if __name__ == "__main__":
    main()
