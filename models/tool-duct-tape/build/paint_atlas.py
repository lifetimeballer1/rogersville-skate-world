"""Hand-painted 1024 px atlas for tool-duct-tape (system Python + PIL).

6 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark. Palette from the spec hexes: tape #7C8480 with #A2AAA4 wear
edges, top lip / tape edge #8A928E, cardboard core #B59E78, base rim #6E7672,
torn edge #B4B2A6.
Upright label tiles (cyl): u = around the roll (0 = front, peel side), v = down
the height (0 = top, 1 = bottom).
Box tiles: the whole tile shows on the caps; u = along z (0 = front), v = across.
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/tool-duct-tape/build/ writes ../tool-duct-tape-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "tool-duct-tape-paint.png")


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


def vbands(t, col, rng, light, dark, hatch_n=6, lo=0.28, hi=0.70):
    """3 hard value bands stacked top to bottom for an upright label tile:
    light band v 0..lo, base mid band lo..hi, dark band hi..1."""
    t.fill(jit(col, rng, 4))
    for _ in range(6):
        c = jit(mix(col, light if rng.random() < 0.5 else dark, 0.22), rng, 6)
        u = rng.uniform(0.0, 0.5)
        v = rng.uniform(0.10, 0.90)
        t.line([(u, v), (u + rng.uniform(0.25, 0.5), v + rng.uniform(-0.03, 0.03))], c, 3.0)
    j = rng.uniform(-0.02, 0.02)
    t.poly([(0, 0.0), (1, 0.0), (1, lo - j), (0, lo + j)], light)
    t.poly([(0, hi + j), (1, hi - j), (1, 1.0), (0, 1.0)], dark)
    # brighter ridge inside the light band
    t.poly([(0, lo * 0.45), (1, lo * 0.45), (1, lo * 0.62), (0, lo * 0.62)],
           mix(light, (255, 246, 226), 0.28))
    t.hatch(0.03, 0.04, 0.97, lo - 0.04, mix(light, (255, 255, 255), 0.26), hatch_n, 0.12, -0.5, 1.5)
    t.hatch(0.03, 0.06, 0.97, lo - 0.06, mix(light, (255, 255, 255), 0.18),
            max(2, hatch_n // 2), 0.14, 0.5, 1.3)
    t.hatch(0.03, hi + 0.05, 0.97, 0.97, sh(dark, 0.70), hatch_n, 0.12, -0.7, 1.4)
    t.hatch(0.03, hi + 0.09, 0.97, 0.95, mix(dark, light, 0.30), max(2, hatch_n // 2), 0.10, -0.5, 1.1)


PAINT_STYLE = {
    "Roll_Outer": "roll", "Roll_Top": "topview", "Core": "core",
    "Roll_Base_Ring": "basering", "Tape_Edge": "edge", "Peel_Tab": "tab",
}


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    style = PAINT_STYLE.get(name, "roll")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    deep = mix(col, (22, 16, 12), 0.62)
    wear = H("#A2AAA4")
    torn = H("#B4B2A6")
    bright = H("#C8C2B4")
    core = H("#B59E78")
    steel = H("#8C949C")

    if style == "roll":
        # Roll_Outer label wrap: u around (0 = front peel side), v 0 top .. 1 bottom
        lo = mix(col, deep, 0.42)
        light = mix(col, wear, 0.50)
        vbands(t, col, rng, light, lo, 6, 0.27, 0.71)
        # tape layer lines around the roll + step jogs (overlapping wraps)
        layers = [0.16, 0.33, 0.50, 0.67, 0.84]
        for i, vv in enumerate(layers):
            t.line([(0.0, vv), (1.0, vv + (0.012 if i % 2 else -0.008))], mix(col, deep, 0.58), 2.0)
            t.line([(0.0, vv - 0.022), (1.0, vv - 0.024)], mix(col, wear, 0.58), 1.2)
        for (uu, va, vb) in ((0.22, 0.17, 0.33), (0.61, 0.51, 0.67), (0.88, 0.68, 0.84)):
            t.line([(uu, va), (uu, vb)], mix(col, deep, 0.58), 2.2)
            t.line([(uu + 0.014, va + 0.02), (uu + 0.014, vb - 0.02)], mix(col, wear, 0.58), 1.3)
        # cloth weave crosshatch on the mid band
        t.hatch(0.07, 0.36, 0.96, 0.47, mix(col, deep, 0.42), 16, 0.06, 0.25, 1.0, 0.12)
        t.hatch(0.07, 0.55, 0.96, 0.65, mix(col, deep, 0.42), 16, 0.06, -0.25, 1.0, 0.12)
        t.hatch(0.07, 0.39, 0.96, 0.61, mix(col, bright, 0.45), 10, 0.07, 0.0, 1.0, 0.15)
        # edge wear #A2AAA4 along top and bottom edges
        t.blobs(wear, 11, 0.02, 0.0, 0.98, 0.065, 0.032)
        t.blobs(wear, 11, 0.02, 0.935, 0.98, 1.0, 0.032)
        t.blobs(mix(col, wear, 0.62), 6, 0.12, 0.32, 0.92, 0.68, 0.03)
        # torn tape end at the front (u 0, where the peel tab comes off): ragged cream strip
        pts = [(0.0, 0.0)] + [(0.045 + (0.020 if k % 2 else 0.0), 0.04 + k * 0.088) for k in range(12)] + [(0.0, 1.0)]
        t.poly(pts, torn)
        t.line([(0.072, 0.0), (0.072, 1.0)], mix(col, deep, 0.58), 2.0)
        for k in range(6):
            t.line([(0.012, 0.08 + k * 0.16), (0.05, 0.10 + k * 0.16)], mix(torn, deep, 0.35), 1.2)
        # dirt smudges + scratches
        t.blobs(mix(col, deep, 0.55), 5, 0.18, 0.74, 0.86, 0.92, 0.04)
        for _ in range(6):
            u = rng.uniform(0.12, 0.92)
            v = rng.uniform(0.10, 0.90)
            t.line([(u, v), (u + rng.uniform(0.06, 0.14), v + rng.uniform(-0.025, 0.025))],
                   mix(wear, bright, 0.4), 1.4)
        t.wear(mix(wear, bright, 0.3), 5, 1.7)
    elif style == "topview":
        # Roll_Top box tile: the whole tile shows on the top cap; u = x, v = z (0 = front)
        base = col
        hi = mix(base, wear, 0.65)
        lo = mix(base, deep, 0.42)
        t.fill(jit(base, rng, 4))
        # 3 value bands across the tile: light front, mid, dark back
        t.poly([(0, 0.0), (1, 0.0), (1, 0.30), (0, 0.27)], hi)
        t.poly([(0, 0.70), (1, 0.72), (1, 1.0), (0, 1.0)], lo)
        t.hatch(0.04, 0.04, 0.96, 0.24, mix(hi, (255, 255, 255), 0.30), 6, 0.10, -0.5, 1.4)
        t.hatch(0.04, 0.76, 0.96, 0.96, sh(lo, 0.72), 7, 0.10, -0.7, 1.4)
        t.hatch(0.08, 0.38, 0.92, 0.62, mix(base, deep, 0.42), 6, 0.10, -0.6, 1.3)
        # spiral tape rings: dark grooves + light ridges
        for rr in (0.46, 0.395, 0.33, 0.265, 0.20, 0.15):
            t.ring(0.50, 0.50, rr, 2.4, mix(base, deep, 0.62))
            t.ring(0.50, 0.50, rr - 0.02, 1.4, mix(base, hi, 0.60))
        # cardboard core ring + dark centre hole (the core is painted on the top lip)
        t.ell(0.50, 0.50, 0.138, 0.138, mix(core, deep, 0.40))
        t.ell(0.50, 0.50, 0.124, 0.124, core)
        t.ell(0.50, 0.50, 0.086, 0.086, mix(deep, (60, 40, 24), 0.5))
        t.ring(0.50, 0.50, 0.124, 1.6, mix(core, deep, 0.55))
        t.ring(0.50, 0.50, 0.086, 1.8, mix(core, deep, 0.60))

        def pol(r, deg):
            a = math.radians(deg)
            return (0.50 + r * math.cos(a), 0.50 + r * math.sin(a))

        # torn tape end wedge at the front rim (angles -112..-68 deg, unique mark)
        pts = [pol(0.46, -112), pol(0.46, -68), pol(0.40, -74), pol(0.385, -84),
               pol(0.405, -93), pol(0.37, -101), pol(0.39, -108)]
        t.poly(pts, torn)
        for deg in (-104, -95, -86, -77):
            t.line([pol(0.385, deg), pol(0.445, deg + 3)], mix(torn, deep, 0.40), 1.2)
        t.line([pol(0.462, -114), pol(0.462, -66)], mix(base, deep, 0.62), 2.2)
        # worn rim blobs along the outer circle
        for deg in range(-160, 181, 22):
            if rng.random() < 0.72:
                pu, pv = pol(0.452, deg + rng.uniform(-6, 6))
                rr = rng.uniform(0.016, 0.03)
                t.ell(pu, pv, rr, rr, wear)
        # scratches + weave dashes on the spiral face
        for _ in range(5):
            ru = rng.uniform(0.18, 0.82)
            rv = rng.uniform(0.18, 0.82)
            t.line([(ru, rv), (ru + rng.uniform(0.05, 0.10), rv + rng.uniform(-0.03, 0.03))],
                   mix(base, bright, 0.5), 1.3)
        t.wear(mix(wear, bright, 0.3), 4, 1.6)
    elif style == "core":
        # Core box tile: cardboard #B59E78 with 3 bands, corrugated wrap and a spiral seam
        hi = mix(col, (245, 230, 200), 0.45)
        lo = mix(col, deep, 0.42)
        vbands(t, col, rng, hi, lo, 5, 0.28, 0.70)
        # corrugated spiral wraps: dark and light dashes across the mid
        t.hatch(0.05, 0.34, 0.95, 0.66, mix(col, deep, 0.50), 11, 0.14, 0.12, 1.2, 0.10)
        t.hatch(0.05, 0.36, 0.95, 0.62, mix(col, hi, 0.55), 9, 0.12, 0.12, 1.1, 0.10)
        # spiral seam (unique mark): diagonal scarf join line
        t.line([(0.12, 1.0), (0.88, 0.0)], mix(col, deep, 0.62), 2.0)
        t.line([(0.14, 1.0), (0.90, 0.0)], mix(col, hi, 0.50), 1.2)
        # inner dark hole hint + worn top end
        t.ring(0.50, 0.50, 0.20, 2.0, mix(col, deep, 0.55))
        t.ell(0.50, 0.50, 0.135, 0.135, mix(deep, (50, 34, 22), 0.5))
        t.blobs(mix(col, hi, 0.5), 5, 0.04, 0.04, 0.96, 0.20, 0.03)
        t.wear(mix(col, hi, 0.4), 4, 1.6)
    elif style == "basering":
        # Roll_Base_Ring label wrap: dark base rim #6E7672; v 0 top edge .. 1 ground
        hi = mix(col, steel, 0.55)
        vbands(t, col, rng, mix(col, steel, 0.40), sh(col, 0.55), 5, 0.26, 0.66)
        # dirt smudges low + worn top lip dashes
        t.blobs(mix(col, deep, 0.55), 7, 0.05, 0.60, 0.95, 0.95, 0.05)
        for k in range(8):
            u = 0.04 + k * 0.12 + rng.uniform(-0.02, 0.02)
            t.line([(u, 0.045), (u + rng.uniform(0.04, 0.08), 0.045)], wear, 1.9)
        t.hatch(0.05, 0.10, 0.95, 0.30, mix(col, deep, 0.45), 8, 0.10, -0.5, 1.2)
        for _ in range(5):
            u = rng.uniform(0.08, 0.90)
            v = rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.05, 0.12), v + rng.uniform(-0.03, 0.03))],
                   mix(hi, bright, 0.3), 1.3)
        t.wear(mix(hi, bright, 0.3), 4, 1.6)
    elif style == "edge":
        # Tape_Edge label wrap: silver-grey rim #8A928E, woven cloth, worn bright edges
        hi = mix(col, wear, 0.65)
        vbands(t, col, rng, mix(col, wear, 0.45), mix(col, deep, 0.45), 5, 0.26, 0.70)
        t.hatch(0.05, 0.10, 0.97, 0.90, mix(col, deep, 0.45), 26, 0.05, 0.35, 1.0, 0.15)
        t.hatch(0.05, 0.10, 0.97, 0.90, mix(col, hi, 0.55), 22, 0.05, -0.35, 1.0, 0.15)
        # worn bright edges top and bottom (#A2AAA4)
        t.blobs(wear, 10, 0.05, 0.0, 0.98, 0.075, 0.03)
        t.blobs(wear, 10, 0.05, 0.925, 0.98, 1.0, 0.03)
        # torn end strip at u 0 (the tape end that lifts to the peel tab)
        t.rect(0.0, 0.0, 0.048, 1.0, torn)
        t.line([(0.048, 0.0), (0.048, 1.0)], mix(col, deep, 0.58), 2.0)
        for k in range(5):
            t.line([(0.008, 0.10 + k * 0.18), (0.042, 0.12 + k * 0.18)], mix(torn, deep, 0.35), 1.2)
        t.wear(mix(wear, bright, 0.3), 4, 1.6)
    elif style == "tab":
        # Peel_Tab box tile: u along z (0 = torn free end, 1 = into the roll), v across (0 top .. 1 bottom)
        hi = mix(col, wear, 0.65)
        vbands(t, col, rng, mix(col, wear, 0.42), mix(col, deep, 0.45), 5, 0.28, 0.68)
        t.hatch(0.14, 0.32, 0.96, 0.66, mix(col, deep, 0.42), 12, 0.07, 0.15, 1.0, 0.12)
        t.hatch(0.14, 0.32, 0.96, 0.66, mix(col, hi, 0.55), 10, 0.07, -0.15, 1.0, 0.12)
        # torn free edge at u 0 (ragged cream strip, unique mark)
        pts = [(0.0, 0.0)] + [(0.085 + (0.036 if k % 2 else 0.0), k / 8.0) for k in range(9)] + [(0.0, 1.0)]
        t.poly(pts, torn)
        for k in range(4):
            t.line([(0.02, 0.14 + k * 0.24), (0.09, 0.17 + k * 0.24)], mix(torn, deep, 0.35), 1.2)
        t.line([(0.128, 0.0), (0.128, 1.0)], mix(col, deep, 0.50), 1.6)
        # sticky underside hint along the roll edge + worn edges
        t.rect(0.90, 0.0, 1.0, 1.0, mix(col, deep, 0.30))
        t.blobs(wear, 5, 0.15, 0.0, 0.95, 0.10, 0.035)
        t.blobs(wear, 5, 0.15, 0.90, 0.95, 1.0, 0.035)
        for _ in range(4):
            u = rng.uniform(0.16, 0.88)
            v = rng.uniform(0.12, 0.88)
            t.line([(u, v), (u + rng.uniform(0.05, 0.10), v + rng.uniform(-0.03, 0.03))],
                   mix(col, bright, 0.5), 1.3)
        t.wear(mix(wear, bright, 0.3), 4, 1.6)
    else:
        vbands(t, col, rng, mix(col, wear, 0.45), mix(col, deep, 0.45), 5)
        t.wear(light_mix(col, wear), 3, 2.0)


def light_mix(col, wear):
    return mix(col, wear, 0.6)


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
