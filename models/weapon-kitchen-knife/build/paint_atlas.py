"""Hand-painted 1024 px atlas for weapon-kitchen-knife (system Python + PIL).

8 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark; muted Telltale palette from the spec hexes (stained steel
blade with a bright sharpened edge, steel heel and bolster, black polymer
handle and cap, steel rivets). Cylindrical tiles: u = along the part, v =
around the section (v 0.5 = top, 0/1 = bottom seam). Blade tile: u = across
the blade (0 = cutting edge, 1 = spine), v = along the blade (0 = tip).
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/weapon-kitchen-knife/build/ writes ../weapon-kitchen-knife-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "weapon-kitchen-knife-paint.png")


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
            u = rng.choice([0.04, 0.96, rng.uniform(0.05, 0.95)])
            v = rng.uniform(0.05, 0.95) if u in (0.04, 0.96) else rng.choice([0.05, 0.95])
            ln = rng.uniform(0.08, 0.22)
            self.line([(u, v), (u + rng.uniform(-0.05, 0.05), v + ln * rng.choice([-1, 1]))], c, w)

    def blobs(self, c, n, u0=0.05, v0=0.05, u1=0.95, v1=0.95, r=0.05):
        rng = self.rng
        for _ in range(n):
            self.ell(rng.uniform(u0, u1), rng.uniform(v0, v1), rng.uniform(r * 0.5, r * 1.4),
                     rng.uniform(r * 0.5, r * 1.4), c)


def bands(t, base, light, dark, rng, hatch_n=6, light_frac=0.42, dark_frac=0.46):
    """Diagonal 3 value bands for a flat tile."""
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


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    style = p[7].get("style", "handle")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    light = mix(col, (255, 246, 226), 0.34)
    dark = mix(col, (26, 20, 16), 0.42)
    deep = mix(col, (22, 16, 12), 0.62)
    rust = H("#8E3E22")
    rustp = H("#A6512A")
    core = H("#6E3320")
    stain = H("#6E3320")
    stain_d = H("#5A2A18")
    steel = H("#56606A")
    bright = H("#C8C2B4")
    cream = H("#C8B48A")

    if style == "blade":
        # u = across the blade (0 = cutting edge, 1 = spine), v = along the blade (0 = tip)
        bands(t, col, light, dark, rng, 8)
        # bright sharpened edge (u 0..0.16)
        t.rect(0.0, 0.0, 0.16, 1.0, mix(col, cream, 0.55))
        t.rect(0.0, 0.0, 0.05, 1.0, mix(col, cream, 0.82))
        t.line([(0.16, 0.0), (0.16, 1.0)], deep, 2.2)
        t.hatch(0.02, 0.06, 0.15, 0.94, mix(col, cream, 0.9), 7, 0.07, -0.7, 1.2)
        # edge nick (unique mark)
        t.poly([(0.0, 0.28), (0.07, 0.32), (0.0, 0.36)], deep)
        t.poly([(0.0, 0.30), (0.04, 0.32), (0.0, 0.34)], mix(col, cream, 0.9))
        # stain paint patches
        t.blobs(stain, 8, 0.2, 0.06, 0.95, 0.94, 0.07)
        t.blobs(stain_d, 5, 0.22, 0.1, 0.92, 0.9, 0.04)
        t.hatch(0.2, 0.1, 0.95, 0.9, sh(stain, 0.7), 8, 0.10, -0.7, 1.3)
        # scratches along the blade
        for _ in range(8):
            u = rng.uniform(0.18, 0.9)
            v = rng.uniform(0.05, 0.8)
            t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + rng.uniform(0.08, 0.18))],
                   mix(col, cream, 0.7), 1.3)
        # stamped diamond mark
        t.poly([(0.55, 0.44), (0.61, 0.5), (0.55, 0.56), (0.49, 0.5)], deep)
        t.poly([(0.55, 0.47), (0.58, 0.5), (0.55, 0.53), (0.52, 0.5)], mix(col, light, 0.5))
        t.wear(light, 3, 1.8)
    elif style == "handle":
        cyl_bands(t, col, mix(col, (140, 140, 132), 0.42), sh(col, 0.55), rng, 6)
        # polymer grip texture: fine diagonal lines across the tile
        t.hatch(0.02, 0.02, 0.98, 0.98, mix(col, (106, 106, 100), 0.40), 42, 0.07, -0.8, 1.0, 0.12)
        # worn patches
        t.blobs(mix(col, (150, 150, 142), 0.45), 5, 0.08, 0.12, 0.92, 0.88, 0.04)
        t.blobs(mix(col, (150, 150, 142), 0.25), 4, 0.1, 0.15, 0.9, 0.85, 0.03)
        # end bands
        t.rect(0.04, 0.0, 0.08, 1.0, mix(col, (140, 140, 132), 0.35))
        t.rect(0.92, 0.0, 0.96, 1.0, mix(col, (140, 140, 132), 0.35))
        t.wear(mix(col, (150, 150, 142), 0.5), 4, 1.8)
    elif style == "heel":
        cyl_bands(t, col, light, dark, rng, 4)
        t.blobs(stain, 5, 0.08, 0.1, 0.92, 0.9, 0.06)
        t.blobs(stain_d, 3, 0.1, 0.15, 0.9, 0.85, 0.035)
        t.hatch(0.1, 0.15, 0.9, 0.85, sh(stain, 0.7), 5, 0.10, -0.7, 1.3)
        t.poly([(0.5, 0.42), (0.56, 0.5), (0.5, 0.58), (0.44, 0.5)], deep)
        t.poly([(0.5, 0.46), (0.53, 0.5), (0.5, 0.54), (0.47, 0.5)], mix(col, light, 0.5))
        for _ in range(4):
            v = rng.uniform(0.15, 0.85)
            u = rng.uniform(0.05, 0.75)
            t.line([(u, v), (u + rng.uniform(0.06, 0.16), v + rng.uniform(-0.02, 0.02))],
                   mix(col, cream, 0.7), 1.3)
        t.wear(light, 3, 1.8)
    elif style == "bolster":
        cyl_bands(t, col, mix(col, cream, 0.40), sh(col, 0.55), rng, 4)
        # bright front face (u 0.84..1.0)
        t.rect(0.84, 0.0, 1.0, 1.0, mix(col, cream, 0.50))
        t.rect(0.93, 0.0, 1.0, 1.0, mix(col, cream, 0.78))
        t.line([(0.84, 0.0), (0.84, 1.0)], deep, 2.0)
        t.hatch(0.86, 0.1, 0.99, 0.9, mix(col, cream, 0.85), 4, 0.08, -0.7, 1.2)
        t.blobs(rust, 4, 0.0, 0.15, 0.14, 0.85, 0.045)
        t.blobs(core, 2, 0.02, 0.2, 0.12, 0.8, 0.03)
        for _ in range(4):
            v = rng.uniform(0.15, 0.85)
            u = rng.uniform(0.05, 0.75)
            t.line([(u, v), (u + rng.uniform(0.06, 0.16), v + rng.uniform(-0.02, 0.02))],
                   mix(col, cream, 0.7), 1.3)
        t.wear(light, 3, 1.8)
    elif style == "cap":
        cyl_bands(t, col, mix(col, (140, 140, 132), 0.42), sh(col, 0.55), rng, 4)
        t.hatch(0.02, 0.02, 0.98, 0.98, mix(col, (106, 106, 100), 0.40), 16, 0.07, -0.8, 1.0, 0.12)
        # dark butt end ring (u 0.86..1.0)
        t.rect(0.86, 0.0, 1.0, 1.0, mix(col, deep, 0.45))
        t.line([(0.86, 0.0), (0.86, 1.0)], deep, 2.0)
        t.rect(0.86, 0.0, 0.89, 1.0, mix(col, (140, 140, 132), 0.35))
        t.blobs(mix(col, (150, 150, 142), 0.4), 3, 0.0, 0.15, 0.06, 0.85, 0.04)
        t.wear(mix(col, (150, 150, 142), 0.5), 3, 1.8)
    elif style == "rivet":
        t.fill(jit(col, rng, 4))
        # rivet head: dark rim, steel dome, bright highlight
        t.ell(0.5, 0.5, 0.44, 0.44, deep)
        t.ell(0.5, 0.5, 0.36, 0.36, mix(col, light, 0.45))
        t.ell(0.5, 0.5, 0.20, 0.20, light)
        t.ell(0.44, 0.44, 0.07, 0.07, mix(light, (255, 255, 255), 0.4))
        t.hatch(0.02, 0.02, 0.98, 0.98, mix(col, dark, 0.5), 4, 0.08, -0.7, 1.2)
        t.blobs(stain, 2, 0.1, 0.1, 0.9, 0.9, 0.05)
        if name == "Rivet_2":
            t.line([(0.15, 0.85), (0.35, 0.65)], deep, 1.6)
        elif name == "Rivet_3":
            t.line([(0.85, 0.15), (0.65, 0.35)], deep, 1.6)
        else:
            t.ell(0.82, 0.82, 0.05, 0.05, deep)
        t.wear(light, 2, 1.6)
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
