"""Hand-painted 1024 px atlas for weapon-hatchet (system Python + PIL).

7 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark; muted Telltale palette from the spec hexes (hickory handle,
dark leather grip wrap, grey steel eye, steel cheek, light steel blade with a
bright bevel edge, dark brown notched poll). Cylindrical tiles: u = along the
part, v = around the section (v 0.5 = top, 0/1 = bottom seam). Blade tile:
u = across the blade (0 = cheek side, 1 = cutting edge), v = along the edge.
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/weapon-hatchet/build/ writes ../weapon-hatchet-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "weapon-hatchet-paint.png")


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
    steel = H("#56606A")
    bright = H("#C8C2B4")
    cream = H("#C8B48A")
    wood = H("#B98854")

    if style == "handle":
        cyl_bands(t, col, light, dark, rng, 8)
        # hickory grain: wavy lines along the handle
        for _ in range(14):
            v0 = rng.uniform(0.08, 0.92)
            pts = [(0.0, v0)]
            for k in range(1, 6):
                pts.append((k * 0.2, v0 + rng.uniform(-0.025, 0.025)))
            c = mix(col, dark, 0.55) if rng.random() < 0.6 else mix(col, cream, 0.35)
            t.line(pts, c, rng.uniform(1.0, 1.8))
        # knots
        for (ku, kv) in ((0.22, 0.48), (0.80, 0.56)):
            t.ell(ku, kv, 0.022, 0.045, mix(col, dark, 0.7))
            t.ell(ku, kv, 0.014, 0.030, mix(col, deep, 0.5))
            t.ell(ku, kv, 0.006, 0.014, deep)
        # dirt and wear at the ends
        t.blobs(mix(col, deep, 0.5), 5, 0.0, 0.15, 0.06, 0.85, 0.035)
        t.blobs(mix(col, deep, 0.5), 5, 0.94, 0.15, 1.0, 0.85, 0.035)
        # burnt band (unique mark) at u 0.70..0.74
        band = mix(col, (42, 28, 20), 0.45)
        t.rect(0.70, 0.0, 0.74, 1.0, band)
        t.rect(0.70, 0.0, 0.71, 1.0, mix(band, (255, 246, 226), 0.25))
        t.rect(0.73, 0.0, 0.74, 1.0, sh(band, 0.6))
        t.blobs(col, 5, 0.695, 0.1, 0.745, 0.9, 0.03)
        t.wear(light, 4, 1.8)
    elif style == "grip":
        cyl_bands(t, col, mix(col, cream, 0.34), sh(col, 0.55), rng, 6)
        # leather wrap: diagonal overlapping strips with stitch dashes
        leather = mix(col, (176, 138, 98), 0.40)
        for k in range(8):
            u0 = 0.04 + k * 0.125
            t.line([(u0, 0.0), (u0 + 0.11, 1.0)], leather, 2.6)
            t.line([(u0 + 0.035, 0.0), (u0 + 0.145, 1.0)], sh(leather, 0.55), 1.4)
            for j in range(5):
                vv = 0.1 + j * 0.2
                t.line([(u0 + 0.02 + vv * 0.11, vv), (u0 + 0.05 + vv * 0.11, vv + 0.03)], mix(col, cream, 0.5), 1.2)
        # worn leather showing wood at the ends and in spots
        t.blobs(wood, 5, 0.0, 0.15, 0.07, 0.85, 0.035)
        t.blobs(wood, 5, 0.93, 0.15, 1.0, 0.85, 0.035)
        t.blobs(mix(col, (176, 138, 98), 0.45), 5, 0.1, 0.15, 0.9, 0.85, 0.04)
        t.blobs(core, 3, 0.12, 0.2, 0.88, 0.8, 0.025)
        t.wear(mix(col, (176, 138, 98), 0.5), 4, 1.8)
    elif style == "swell":
        cyl_bands(t, col, light, dark, rng, 4)
        for _ in range(6):
            v0 = rng.uniform(0.1, 0.9)
            t.line([(0.0, v0), (0.5, v0 + rng.uniform(-0.03, 0.03)), (1.0, v0 + rng.uniform(-0.02, 0.02))],
                   mix(col, dark, 0.55), 1.4)
        # butt end ring (u 0.86..1.0)
        t.rect(0.86, 0.0, 1.0, 1.0, mix(col, deep, 0.45))
        t.line([(0.86, 0.0), (0.86, 1.0)], deep, 2.0)
        t.rect(0.86, 0.0, 0.89, 1.0, mix(col, cream, 0.30))
        t.blobs(mix(col, deep, 0.5), 3, 0.0, 0.15, 0.06, 0.85, 0.04)
        t.wear(light, 3, 1.8)
    elif style == "eye":
        cyl_bands(t, col, mix(col, cream, 0.40), sh(col, 0.55), rng, 5)
        # eye slot with the handle end visible (top face)
        t.ell(0.5, 0.5, 0.22, 0.15, deep)
        t.ell(0.5, 0.5, 0.17, 0.11, mix(col, light, 0.35))
        t.ell(0.5, 0.5, 0.12, 0.075, wood)
        t.ell(0.47, 0.47, 0.05, 0.03, mix(wood, cream, 0.4))
        # rust and scratches
        t.blobs(rust, 5, 0.08, 0.1, 0.92, 0.9, 0.045)
        t.blobs(rustp, 3, 0.1, 0.15, 0.9, 0.85, 0.03)
        for _ in range(5):
            v = rng.uniform(0.15, 0.85)
            u = rng.uniform(0.05, 0.75)
            t.line([(u, v), (u + rng.uniform(0.06, 0.16), v + rng.uniform(-0.02, 0.02))],
                   mix(col, bright, 0.6), 1.3)
        t.wear(light, 3, 1.8)
    elif style == "cheek":
        cyl_bands(t, col, light, dark, rng, 5)
        t.blobs(rust, 4, 0.08, 0.1, 0.92, 0.9, 0.045)
        t.blobs(core, 2, 0.1, 0.15, 0.9, 0.85, 0.03)
        # stamped diamond mark
        t.poly([(0.5, 0.40), (0.56, 0.5), (0.5, 0.60), (0.44, 0.5)], deep)
        t.poly([(0.5, 0.44), (0.53, 0.5), (0.5, 0.56), (0.47, 0.5)], mix(col, light, 0.5))
        for _ in range(5):
            v = rng.uniform(0.15, 0.85)
            u = rng.uniform(0.05, 0.75)
            t.line([(u, v), (u + rng.uniform(0.06, 0.16), v + rng.uniform(-0.02, 0.02))],
                   mix(col, bright, 0.6), 1.3)
        t.wear(light, 3, 1.8)
    elif style == "blade":
        # u = across the blade (0 = cheek side, 1 = cutting edge), v = along the edge
        bands(t, col, mix(col, cream, 0.42), sh(col, 0.55), rng, 6)
        # bright bevel edge (u 0.78..1.0)
        t.rect(0.78, 0.0, 1.0, 1.0, mix(col, bright, 0.55))
        t.rect(0.90, 0.0, 1.0, 1.0, mix(col, bright, 0.82))
        t.line([(0.78, 0.0), (0.78, 1.0)], deep, 2.2)
        t.hatch(0.80, 0.08, 0.99, 0.92, mix(col, bright, 0.9), 6, 0.07, -0.7, 1.2)
        # nicks on the cutting edge (unique mark)
        for vv in (0.22, 0.52, 0.78):
            t.poly([(1.0, vv - 0.035), (0.93, vv), (1.0, vv + 0.035)], deep)
            t.poly([(1.0, vv - 0.02), (0.96, vv), (1.0, vv + 0.02)], mix(col, bright, 0.9))
        # rust creeping from the cheek side
        t.blobs(rust, 6, 0.0, 0.1, 0.18, 0.9, 0.05)
        t.blobs(rustp, 4, 0.02, 0.15, 0.16, 0.85, 0.035)
        t.blobs(core, 3, 0.03, 0.2, 0.15, 0.8, 0.03)
        # scratches along the edge
        for _ in range(7):
            u = rng.uniform(0.1, 0.75)
            v = rng.uniform(0.05, 0.8)
            t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v + rng.uniform(0.08, 0.18))],
                   mix(col, bright, 0.7), 1.3)
        # stamped mark
        t.poly([(0.42, 0.44), (0.48, 0.5), (0.42, 0.56), (0.36, 0.5)], deep)
        t.poly([(0.42, 0.47), (0.45, 0.5), (0.42, 0.53), (0.39, 0.5)], mix(col, light, 0.5))
        t.wear(light, 3, 1.8)
    elif style == "poll":
        cyl_bands(t, col, light, dark, rng, 5)
        # notch at the poll end (u 0.80..1.0)
        t.poly([(0.80, 0.42), (1.0, 0.5), (0.80, 0.58)], deep)
        t.poly([(0.84, 0.46), (0.96, 0.5), (0.84, 0.54)], mix(col, bright, 0.45))
        t.line([(0.80, 0.0), (0.80, 1.0)], deep, 1.8)
        t.blobs(rustp, 5, 0.06, 0.1, 0.76, 0.9, 0.045)
        t.blobs(rust, 4, 0.08, 0.15, 0.74, 0.85, 0.03)
        for _ in range(5):
            v = rng.uniform(0.15, 0.85)
            u = rng.uniform(0.05, 0.65)
            t.line([(u, v), (u + rng.uniform(0.06, 0.16), v + rng.uniform(-0.02, 0.02))],
                   mix(col, bright, 0.5), 1.3)
        t.wear(light, 3, 1.8)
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
