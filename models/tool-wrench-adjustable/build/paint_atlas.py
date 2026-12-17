"""Hand-painted 1024 px atlas for tool-wrench-adjustable (system Python + PIL).

7 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark; pitted steel / grey steel / dark steel palette from the spec
hexes (#8C949C, #6B6F6A, #56606A, #6E3320 pitting). Cylindrical tiles: u =
along the part (0 = -Z end for axis z, -X end for the adjust wheel), v =
around the section (v 0.5 = top, 0/1 = bottom seam; for axis x the top is at
v 0.75). On rect sections the flat top face is the v 0.375..0.625 band.
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/tool-wrench-adjustable/build/ writes ../tool-wrench-adjustable-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "tool-wrench-adjustable-paint.png")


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
    "Handle": "handle", "Handle_End": "end", "Head_Body": "head", "Head_Neck": "neck",
    "Jaw_Fixed": "jawfix", "Jaw_Slide": "jawslide", "Adjust_Wheel": "wheel",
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
    pit = H("#6E3320")
    pit_d = mix(pit, (20, 14, 10), 0.45)
    bright = H("#C8C2B4")
    steel_hi = H("#8C949C")
    grey = H("#6B6F6A")

    def streaks(n=10):
        for _ in range(n):
            v = rng.uniform(0.15, 0.85)
            u = rng.uniform(0.05, 0.75)
            t.line([(u, v), (u + rng.uniform(0.08, 0.20), v + rng.uniform(-0.02, 0.02))],
                   mix(col, bright, 0.6) if rng.random() < 0.6 else mix(col, deep, 0.5), 1.3)

    def pitting(n=6, u0=0.08, v0=0.12, u1=0.92, v1=0.88, r=0.04):
        rng2 = t.rng
        for _ in range(n):
            u = rng2.uniform(u0, u1)
            v = rng2.uniform(v0, v1)
            rr = rng2.uniform(r * 0.6, r * 1.3)
            t.ell(u, v, rr * 1.25, rr * 1.25, pit_d)
            t.ell(u, v, rr * 0.75, rr * 0.75, pit)
            t.ell(u - rr * 0.2, v - rr * 0.2, rr * 0.30, rr * 0.30, mix(pit, (120, 90, 60), 0.35))

    if style == "handle":
        # u 0 = head end (z -0.06), u 1 = handle end (z 0.10)
        cyl_bands(t, col, mix(col, bright, 0.50), sh(col, 0.50), rng, 8)
        streaks(14)
        pitting(8, 0.08, 0.14, 0.94, 0.86, 0.035)
        # dark shadow where the handle enters the head
        t.rect(0.0, 0.0, 0.06, 1.0, mix(col, deep, 0.40))
        t.line([(0.06, 0.0), (0.06, 1.0)], deep, 1.6)
        # bright hand-worn band mid handle
        t.blobs(mix(col, bright, 0.50), 5, 0.45, 0.38, 0.75, 0.62, 0.05)
        # stamped diamond mark (unique)
        t.poly([(0.22, 0.44), (0.25, 0.50), (0.22, 0.56), (0.19, 0.50)], deep)
        t.poly([(0.22, 0.465), (0.235, 0.50), (0.22, 0.535), (0.205, 0.50)], mix(col, bright, 0.55))
        t.wear(light, 4, 1.8)
    elif style == "end":
        # u 0 = z 0.06 (toward the handle), u 1 = z 0.10 (free end)
        cyl_bands(t, col, mix(col, bright, 0.50), sh(col, 0.50), rng, 4)
        # through-hole at the tile centre (seen on the caps) - unique mark
        t.ell(0.50, 0.50, 0.200, 0.200, mix(col, bright, 0.55))
        t.ell(0.50, 0.50, 0.155, 0.155, (16, 12, 10))
        t.ell(0.45, 0.45, 0.030, 0.030, mix((16, 12, 10), bright, 0.28))
        # dark collar at the handle end
        t.rect(0.0, 0.0, 0.05, 1.0, mix(col, deep, 0.35))
        t.line([(0.05, 0.0), (0.05, 1.0)], deep, 1.5)
        streaks(5)
        pitting(3, 0.10, 0.12, 0.90, 0.88, 0.03)
        t.wear(light, 4, 1.8)
    elif style == "head":
        # u 0 = z -0.08 (jaw end), u 1 = z -0.03 (neck end)
        cyl_bands(t, col, mix(col, bright, 0.50), sh(col, 0.50), rng, 6)
        # slide channel on the flat top face (v 0.44..0.56)
        t.rect(0.22, 0.445, 0.78, 0.555, sh(col, 0.38))
        t.line([(0.22, 0.445), (0.78, 0.445)], deep, 1.5)
        t.line([(0.22, 0.555), (0.78, 0.555)], deep, 1.5)
        # jaw scale ticks beside the channel
        for k in range(7):
            uu = 0.24 + k * 0.08
            t.line([(uu, 0.395), (uu, 0.440)], mix(col, bright, 0.65), 1.2)
        # pitting, scratches, bright worn front edge
        pitting(6, 0.06, 0.14, 0.92, 0.86, 0.04)
        streaks(5)
        t.rect(0.0, 0.0, 0.04, 1.0, mix(col, bright, 0.30))
        # stamped diamond mark (unique)
        t.poly([(0.86, 0.44), (0.89, 0.50), (0.86, 0.56), (0.83, 0.50)], deep)
        t.poly([(0.86, 0.465), (0.875, 0.50), (0.86, 0.535), (0.845, 0.50)], mix(col, bright, 0.55))
        t.wear(light, 3, 1.8)
    elif style == "neck":
        # u 0 = z -0.032 (head body side), u 1 = z -0.008 (handle side)
        cyl_bands(t, col, mix(col, bright, 0.50), sh(col, 0.50), rng, 4)
        pitting(5, 0.08, 0.14, 0.92, 0.86, 0.04)
        streaks(5)
        t.rect(0.0, 0.0, 0.06, 1.0, mix(col, deep, 0.30))
        t.rect(0.94, 0.0, 1.0, 1.0, mix(col, deep, 0.30))
        t.blobs(mix(col, bright, 0.55), 4, 0.25, 0.38, 0.75, 0.62, 0.04)
        t.wear(light, 3, 1.6)
    elif style in ("jawfix", "jawslide"):
        # u 0 = jaw tip (z min), u 1 = jaw root at the head body
        cyl_bands(t, col, mix(col, bright, 0.50), sh(col, 0.50), rng, 4)
        # serrated teeth on the inner face: +x face is v 0.125..0.375 for Jaw_Fixed,
        # -x face is v 0.625..0.875 for Jaw_Slide
        if style == "jawfix":
            v_in, v_out = 0.25, 0.31
        else:
            v_in, v_out = 0.75, 0.69
        for k in range(5):
            u0 = 0.12 + k * 0.12
            if style == "jawfix":
                t.poly([(u0, v_in - 0.055), (u0 + 0.05, v_in + 0.035), (u0, v_in + 0.055)], deep)
            else:
                t.poly([(u0, v_in + 0.055), (u0 + 0.05, v_in - 0.035), (u0, v_in - 0.055)], deep)
        # bright worn tip and root shadow
        t.rect(0.0, 0.0, 0.07, 1.0, mix(col, bright, 0.30))
        t.rect(0.93, 0.0, 1.0, 1.0, mix(col, deep, 0.30))
        pitting(3, 0.10, 0.12, 0.70, 0.88, 0.035)
        streaks(3)
        # stamped dot mark (unique per jaw)
        if style == "jawfix":
            t.ell(0.72, 0.50, 0.035, 0.05, deep)
            t.ell(0.72, 0.50, 0.018, 0.028, mix(col, bright, 0.5))
        else:
            t.poly([(0.72, 0.43), (0.75, 0.50), (0.72, 0.57), (0.69, 0.50)], deep)
            t.poly([(0.72, 0.455), (0.735, 0.50), (0.72, 0.545), (0.705, 0.50)], mix(col, bright, 0.5))
        t.wear(light, 3, 1.6)
    elif style == "wheel":
        # axis x: u 0 = outer side (x -0.027), u 1 = inner side (x -0.003)
        cyl_bands(t, col, mix(col, bright, 0.50), sh(col, 0.50), rng, 4)
        # knurled rim crosshatch (unique mark)
        t.hatch(0.14, 0.10, 0.86, 0.90, mix(col, bright, 0.45), 14, 0.10, 0.75, 1.1, 0.08)
        t.hatch(0.14, 0.10, 0.86, 0.90, sh(col, 0.50), 14, 0.10, -0.75, 1.1, 0.08)
        t.rect(0.0, 0.0, 0.10, 1.0, mix(col, bright, 0.30))
        t.rect(0.90, 0.0, 1.0, 1.0, mix(col, bright, 0.30))
        t.line([(0.10, 0.0), (0.10, 1.0)], deep, 1.4)
        t.line([(0.90, 0.0), (0.90, 1.0)], deep, 1.4)
        t.blobs(rust, 2, 0.15, 0.15, 0.85, 0.85, 0.035)
        t.wear(light, 3, 1.5)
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
