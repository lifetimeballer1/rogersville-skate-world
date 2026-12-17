"""Hand-painted 1024 px atlas for tool-rope-coiled (system Python + PIL).

7 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark. Palette from the spec hexes: rope #B59E78 / #A58E68, centre
wrap #8B7452, tie band #6B4630, frayed tip #D6C3A3.
Torus / rope tiles: u = along the rope, v = around the tube (0.5 = top, 0 = bottom).
Box tiles: the whole tile shows on the faces (tie band strap).
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/tool-rope-coiled/build/ writes ../tool-rope-coiled-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "tool-rope-coiled-paint.png")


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
    """3 hard value bands stacked top to bottom for a box tile: light v 0..lo, base mid, dark hi..1."""
    t.fill(jit(col, rng, 4))
    for _ in range(6):
        c = jit(mix(col, light if rng.random() < 0.5 else dark, 0.22), rng, 6)
        u = rng.uniform(0.0, 0.5)
        v = rng.uniform(0.10, 0.90)
        t.line([(u, v), (u + rng.uniform(0.25, 0.5), v + rng.uniform(-0.03, 0.03))], c, 3.0)
    j = rng.uniform(-0.02, 0.02)
    t.poly([(0, 0.0), (1, 0.0), (1, lo - j), (0, lo + j)], light)
    t.poly([(0, hi + j), (1, hi - j), (1, 1.0), (0, 1.0)], dark)
    t.poly([(0, lo * 0.45), (1, lo * 0.45), (1, lo * 0.62), (0, lo * 0.62)],
           mix(light, (255, 246, 226), 0.28))
    t.hatch(0.03, 0.04, 0.97, lo - 0.04, mix(light, (255, 255, 255), 0.26), hatch_n, 0.12, -0.5, 1.5)
    t.hatch(0.03, 0.06, 0.97, lo - 0.06, mix(light, (255, 255, 255), 0.18),
            max(2, hatch_n // 2), 0.14, 0.5, 1.3)
    t.hatch(0.03, hi + 0.05, 0.97, 0.97, sh(dark, 0.70), hatch_n, 0.12, -0.7, 1.4)
    t.hatch(0.03, hi + 0.09, 0.97, 0.95, mix(dark, light, 0.30), max(2, hatch_n // 2), 0.10, -0.5, 1.1)


def wline(t, u0, du, c, w):
    """line from (u0, 0) to (u0 + du, 1), wrapping horizontally at u = 1."""
    if u0 + du <= 1.0:
        t.line([(u0, 0.0), (u0 + du, 1.0)], c, w)
    else:
        frac = (1.0 - u0) / du
        t.line([(u0, 0.0), (1.0, frac)], c, w)
        t.line([(0.0, frac), (u0 + du - 1.0, 1.0)], c, w)


def rope_base(t, col, rng, deep, hatch_n=5, nstr=10):
    """3 value bands around the tube (light v 0.30..0.60 = lit top, base mid, dark bottom)
    plus twisted fiber strands running diagonally around the rope."""
    light = mix(col, (245, 230, 200), 0.40)
    dark = mix(col, (30, 22, 16), 0.45)
    t.fill(jit(col, rng, 4))
    for _ in range(6):
        c = jit(mix(col, light if rng.random() < 0.5 else dark, 0.22), rng, 6)
        v = rng.uniform(0.16, 0.84)
        u = rng.uniform(0.0, 0.5)
        t.line([(u, v), (u + rng.uniform(0.25, 0.5), v + rng.uniform(-0.04, 0.04))], c, 3.0)
    j = rng.uniform(-0.02, 0.02)
    t.poly([(0, 0.30 + j), (1, 0.30 - j), (1, 0.60 - j), (0, 0.60 + j)], light)
    t.poly([(0, 0.52), (1, 0.52), (1, 0.60), (0, 0.60)], mix(light, (255, 246, 226), 0.30))
    t.poly([(0, 0.86), (1, 0.88), (1, 1.0), (0, 1.0)], dark)
    t.poly([(0, 0.0), (1, 0.0), (1, 0.12), (0, 0.14)], dark)
    t.hatch(0.03, 0.32, 0.97, 0.58, mix(light, (255, 255, 255), 0.25), hatch_n, 0.12, -0.5, 1.5)
    t.hatch(0.03, 0.88, 0.97, 0.99, sh(dark, 0.72), hatch_n + 1, 0.12, -0.7, 1.4)
    t.hatch(0.03, 0.01, 0.97, 0.12, sh(dark, 0.72), 3, 0.12, -0.7, 1.4)
    for k in range(nstr):
        u0 = k / float(nstr)
        wline(t, u0, 0.33, mix(col, deep, 0.55), 2.2)
        wline(t, u0 + 0.035, 0.33, mix(col, light, 0.62), 1.2)
        wline(t, u0 + 0.012, 0.33, mix(col, deep, 0.35), 1.0)
    return light, dark


PAINT_STYLE = {
    "Loop_Big_A": "loop_a", "Loop_Big_B": "loop_b", "Loop_Big_C": "loop_c",
    "Wrap_Mid": "wrap", "Tie_Band": "tie", "Loose_End": "loose", "Fray_Tip": "fray",
}


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    style = PAINT_STYLE.get(name, "loop_a")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    deep = mix(col, (22, 16, 12), 0.62)
    pale = (250, 238, 210)
    cream = H("#D6C3A3")
    whip = H("#6B4630")

    if style == "loop_a":
        light, dark = rope_base(t, col, rng, deep, 5)
        # unique mark A: pale scraped patch at the front (u 0.70..0.78) + frayed fiber ticks
        t.blobs(mix(col, (240, 226, 196), 0.55), 5, 0.70, 0.34, 0.78, 0.58, 0.04)
        for k in range(4):
            uu = 0.71 + k * 0.02
            t.line([(uu, 0.40), (uu + 0.012, 0.30)], mix(col, (250, 240, 214), 0.6), 1.2)
        # dirt near the tie band (u 1.0 / 0.0)
        t.blobs(mix(col, deep, 0.55), 5, 0.0, 0.36, 0.05, 0.62, 0.04)
        t.blobs(mix(col, deep, 0.55), 4, 0.94, 0.36, 1.0, 0.62, 0.04)
        # pale worn strands
        t.blobs(mix(col, (240, 226, 196), 0.45), 4, 0.24, 0.38, 0.34, 0.54, 0.04)
        for _ in range(4):
            u = rng.uniform(0.10, 0.90)
            v = rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.05, 0.10), v + rng.uniform(-0.03, 0.03))],
                   mix(light, (255, 255, 255), 0.3), 1.3)
        t.wear(mix(col, (240, 226, 196), 0.5), 4, 1.6)
    elif style == "loop_b":
        light, dark = rope_base(t, col, rng, deep, 5)
        # unique mark B: whipping / twine wrap band at u 0.33..0.37 (dark band + ridges)
        t.rect(0.330, 0.0, 0.372, 1.0, mix(col, deep, 0.50))
        for k in range(5):
            uu = 0.334 + k * 0.008
            t.line([(uu, 0.0), (uu, 1.0)], mix(col, deep, 0.72), 1.4)
        t.line([(0.330, 0.0), (0.330, 1.0)], mix(col, light, 0.55), 1.3)
        t.line([(0.372, 0.0), (0.372, 1.0)], mix(col, light, 0.40), 1.3)
        # dirt smudges + scuffs
        t.blobs(mix(col, deep, 0.50), 5, 0.52, 0.36, 0.62, 0.62, 0.045)
        t.blobs(mix(col, light, 0.55), 4, 0.68, 0.40, 0.80, 0.56, 0.035)
        for _ in range(4):
            u = rng.uniform(0.08, 0.90)
            v = rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.05, 0.10), v + rng.uniform(-0.03, 0.03))],
                   mix(light, (255, 255, 255), 0.3), 1.3)
        t.wear(light, 4, 1.6)
    elif style == "loop_c":
        light, dark = rope_base(t, col, rng, deep, 5)
        # unique mark C: sun-bleached top streaks + a kink / overlap patch at u 0.18
        t.blobs(mix(col, pale, 0.55), 6, 0.36, 0.44, 0.60, 0.56, 0.035)
        t.ell(0.18, 0.50, 0.045, 0.08, mix(col, deep, 0.55))
        t.ring(0.18, 0.50, 0.085, 2.2, mix(col, pale, 0.50))
        t.ell(0.17, 0.47, 0.022, 0.04, mix(col, light, 0.65))
        t.line([(0.20, 0.44), (0.235, 0.58)], mix(col, deep, 0.52), 1.6)
        for _ in range(4):
            u = rng.uniform(0.28, 0.90)
            v = rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.05, 0.10), v + rng.uniform(-0.03, 0.03))],
                   mix(light, (255, 255, 255), 0.3), 1.3)
        t.wear(mix(col, pale, 0.5), 4, 1.6)
    elif style == "wrap":
        light, dark = rope_base(t, col, rng, deep, 4)
        # denser twist (more, finer strands) for the centre wrap
        for k in range(10):
            u0 = (k + 0.5) / 10.0
            wline(t, u0, 0.33, mix(col, deep, 0.45), 1.6)
            wline(t, u0 + 0.02, 0.33, mix(col, light, 0.55), 1.0)
        # unique mark: cross band at u 0.455..0.545 (where the centre wrap laps the coil)
        t.rect(0.455, 0.0, 0.545, 1.0, mix(col, deep, 0.22))
        t.line([(0.455, 0.0), (0.455, 1.0)], mix(col, deep, 0.60), 2.2)
        t.line([(0.475, 0.0), (0.475, 1.0)], mix(col, light, 0.50), 1.2)
        t.line([(0.545, 0.0), (0.545, 1.0)], mix(col, deep, 0.60), 2.2)
        t.blobs(mix(col, light, 0.50), 4, 0.10, 0.40, 0.34, 0.56, 0.035)
        t.wear(light, 4, 1.6)
    elif style == "loose":
        light, dark = rope_base(t, col, rng, deep, 5)
        # unique mark: dark twine ring near the coil end (u 0.255..0.295)
        t.rect(0.255, 0.0, 0.295, 1.0, mix(col, deep, 0.45))
        t.line([(0.255, 0.0), (0.255, 1.0)], mix(col, deep, 0.65), 1.8)
        t.line([(0.295, 0.0), (0.295, 1.0)], mix(col, deep, 0.65), 1.8)
        t.line([(0.275, 0.0), (0.275, 1.0)], mix(col, light, 0.45), 1.4)
        # dirt near the fray end + top glare streak + scuffs
        t.blobs(mix(col, deep, 0.50), 5, 0.84, 0.36, 0.98, 0.62, 0.04)
        t.blobs(mix(col, pale, 0.50), 5, 0.34, 0.45, 0.76, 0.55, 0.035)
        for _ in range(4):
            u = rng.uniform(0.32, 0.80)
            v = rng.uniform(0.20, 0.80)
            t.line([(u, v), (u + rng.uniform(0.04, 0.09), v + rng.uniform(-0.03, 0.03))],
                   mix(light, (255, 255, 255), 0.3), 1.3)
        t.wear(light, 4, 1.6)
    elif style == "fray":
        # pale frayed rope tip: 3 bands, binding whipping at u 0..0.11, splayed fibers
        hi = mix(col, (255, 246, 226), 0.45)
        lo = mix(col, (70, 52, 36), 0.42)
        vbands(t, col, rng, hi, lo, 5, 0.28, 0.70)
        t.rect(0.0, 0.0, 0.11, 1.0, whip)
        for k in range(4):
            uu = 0.02 + k * 0.026
            t.line([(uu, 0.0), (uu, 1.0)], mix(whip, (22, 16, 12), 0.55), 1.6)
            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(whip, (200, 170, 130), 0.45), 1.1)
        t.line([(0.11, 0.0), (0.11, 1.0)], mix(whip, (22, 16, 12), 0.60), 2.0)
        # splayed fibers: light and dark strokes fanning along u
        for k in range(22):
            v0 = 0.06 + k * 0.04
            u_end = 0.80 + rng.uniform(0.0, 0.18)
            dv = rng.uniform(-0.05, 0.05)
            c = mix(col, (255, 248, 232), 0.55) if k % 2 else mix(col, (90, 68, 46), 0.50)
            t.line([(0.125, v0), (u_end, v0 + dv)], c, 1.6 if k % 2 else 1.3)
        # wispy bright tips at the free end
        for k in range(7):
            v0 = 0.18 + k * 0.10
            t.line([(0.86, v0), (0.99, v0 + rng.uniform(-0.05, 0.05))],
                   mix(col, (255, 252, 240), 0.7), 1.5)
        t.blobs(mix(col, (90, 68, 46), 0.45), 4, 0.20, 0.15, 0.80, 0.85, 0.025)
        t.wear(hi, 4, 1.6)
    elif style == "tie":
        # tie band strap (box tile: whole tile on the faces)
        hi = mix(col, (170, 130, 95), 0.55)
        lo = mix(col, (22, 16, 12), 0.48)
        vbands(t, col, rng, hi, lo, 5, 0.27, 0.70)
        # leather grain hatch
        t.hatch(0.06, 0.08, 0.94, 0.92, mix(col, hi, 0.45), 12, 0.07, -0.6, 1.0, 0.2)
        t.hatch(0.06, 0.08, 0.94, 0.92, mix(col, lo, 0.50), 10, 0.06, 0.6, 1.0, 0.2)
        # stitched strap edges: two dashed stitch rows
        for uu in (0.10, 0.90):
            for k in range(9):
                v = 0.06 + k * 0.105
                t.line([(uu, v), (uu, v + 0.055)], mix(col, (235, 210, 170), 0.60), 1.6)
            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(col, lo, 0.55), 1.0)
        # 3 punched holes along the centre (unique mark)
        for uu in (0.36, 0.50, 0.64):
            t.ell(uu, 0.50, 0.045, 0.06, lo)
            t.ring(uu, 0.50, 0.07, 1.8, mix(col, hi, 0.55))
            t.ell(uu - 0.012, 0.47, 0.014, 0.02, mix(col, hi, 0.75))
        # crease across the middle + worn leather scuffs at the top and bottom edges
        t.line([(0.16, 0.50), (0.86, 0.50)], mix(col, hi, 0.50), 1.3)
        t.blobs(mix(col, hi, 0.60), 5, 0.14, 0.03, 0.96, 0.14, 0.03)
        t.blobs(mix(col, hi, 0.55), 5, 0.14, 0.86, 0.96, 0.97, 0.03)
        for _ in range(4):
            u = rng.uniform(0.15, 0.85)
            v = rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.05, 0.10), v + rng.uniform(-0.03, 0.03))],
                   mix(col, hi, 0.55), 1.3)
        t.wear(mix(col, hi, 0.5), 4, 1.6)
    else:
        rope_base(t, col, rng, deep, 5)
        t.wear(mix(col, cream, 0.5), 3, 2.0)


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
