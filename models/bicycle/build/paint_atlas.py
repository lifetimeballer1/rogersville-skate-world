"""Hand-painted 1024 px atlas for bicycle (system Python + PIL).

51 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark; muted warm Telltale palette from the spec hexes.
"""
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(HERE, "bicycle-paint.png")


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
            import math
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
    t.fill(jit(base, rng, 4))
    # broad brush strokes in the base
    for _ in range(5):
        c = jit(mix(base, light if rng.random() < 0.5 else dark, 0.25), rng, 6)
        u = rng.uniform(0.0, 0.7)
        v = rng.uniform(0.05, 0.9)
        t.line([(u, v), (u + rng.uniform(0.2, 0.45), v + rng.uniform(-0.08, 0.08))], c, 3.2)
    # light band top-left (hard edge, slight jitter)
    j = rng.uniform(-0.04, 0.04)
    t.poly([(0, 0), (light_frac + j, 0), (0.10 + j, 0.30), (0, 0.52)], light)
    t.hatch(0.03, 0.04, light_frac * 0.7, 0.22, mix(light, (255, 255, 255), 0.25), 3, 0.14, -0.5, 1.6)
    # dark band bottom-right
    t.poly([(1, 1), (dark_frac, 1), (0.52, 0.62), (1, 0.40)], dark)
    t.hatch(0.55, 0.62, 0.97, 0.96, sh(dark, 0.72), hatch_n, 0.16, -0.75, 1.5)
    t.hatch(0.58, 0.66, 0.95, 0.95, mix(dark, light, 0.30), max(2, hatch_n // 2), 0.12, -0.6, 1.2)


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    kind = p[6]
    prm = p[7]
    style = prm.get("style", "metal")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    light = mix(col, (255, 246, 226), 0.34)
    dark = mix(col, (26, 20, 16), 0.42)
    deep = mix(col, (22, 16, 12), 0.62)
    rust = H("#8E3E22")
    rust_d = H("#6B2D19")
    mud = H("#6A5A42")
    cream = H("#E8DFC8")

    if style in ("frame", "frame_d", "fender"):
        bands(t, col, light, dark, rng, 7)
        # faded paint scratches to primer / metal
        for _ in range(4):
            u, v = rng.uniform(0.1, 0.8), rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.08, 0.2), v + rng.uniform(-0.06, 0.06))],
                   mix(H("#B9C2B8"), col, 0.25), 1.8)
        t.blobs(rust, 2, 0.1, 0.55, 0.9, 0.92, 0.035)
        t.blobs(rust_d, 1, 0.1, 0.6, 0.9, 0.92, 0.02)
        t.wear(light, 4, 2.2)
        if style == "fender":
            # mud splatter low + rim wear
            t.blobs(mud, 7, 0.05, 0.62, 0.95, 0.97, 0.05)
            t.blobs(sh(mud, 0.7), 4, 0.05, 0.7, 0.95, 0.97, 0.03)
            t.line([(0.02, 0.12), (0.98, 0.12)], light, 2.0)
    elif style in ("metal", "metal_d", "hub", "axle"):
        bands(t, col, light, dark, rng, 6)
        # brushed streaks
        for _ in range(7):
            v = rng.uniform(0.08, 0.92)
            t.line([(rng.uniform(0.05, 0.3), v), (rng.uniform(0.6, 0.95), v + rng.uniform(-0.03, 0.03))],
                   jit(mix(col, light, 0.45), rng, 8), 1.6)
        t.blobs(rust, 2, 0.1, 0.5, 0.9, 0.92, 0.04)
        t.wear(light, 3, 2.0)
        if style == "hub":
            t.ell(0.5, 0.5, 0.16, 0.16, deep)
            t.ell(0.5, 0.5, 0.08, 0.08, light)
        if style == "axle":
            t.rect(0.0, 0.0, 0.14, 1.0, light)
            t.rect(0.86, 0.0, 1.0, 1.0, dark)
    elif style == "grip":
        bands(t, col, light, dark, rng, 5)
        for i in range(7):
            u = 0.06 + i * 0.13
            t.line([(u, 0.04), (u + 0.07, 0.96)], deep, 2.4)
            t.line([(u + 0.035, 0.04), (u + 0.105, 0.96)], light, 1.4)
        t.wear(light, 3, 2.0)
    elif style == "saddle":
        bands(t, col, light, dark, rng, 8)
        # stitched border + worn top
        for i in range(14):
            u = 0.06 + i * 0.065
            t.line([(u, 0.08), (u + 0.03, 0.08)], cream, 1.6)
            t.line([(u, 0.92), (u + 0.03, 0.92)], cream, 1.6)
        t.ell(0.42, 0.38, 0.20, 0.14, mix(col, light, 0.45))
        t.hatch(0.2, 0.25, 0.65, 0.5, dark, 5, 0.12, -0.4, 1.4)
        t.blobs(deep, 3, 0.1, 0.6, 0.9, 0.9, 0.04)
        t.wear(light, 4, 2.0)
    elif style == "bell":
        bands(t, col, light, dark, rng, 4)
        t.ell(0.38, 0.34, 0.16, 0.14, mix(col, (255, 255, 255), 0.55))
        t.ell(0.5, 0.5, 0.34, 0.34, None) if False else None
        t.line([(0.08, 0.86), (0.92, 0.86)], deep, 2.6)
        t.wear(light, 2, 1.8)
    elif style == "badge":
        bands(t, col, light, dark, rng, 4)
        t.line([(0.10, 0.10), (0.90, 0.10), (0.90, 0.90), (0.10, 0.90), (0.10, 0.10)], deep, 2.4)
        t.ell(0.5, 0.46, 0.20, 0.20, H("#5C6B58"))
        t.ell(0.5, 0.46, 0.11, 0.11, cream)
        t.poly([(0.36, 0.70), (0.5, 0.58), (0.64, 0.70), (0.58, 0.76), (0.5, 0.68), (0.42, 0.76)], H("#C05A32"))
        t.wear(light, 3, 1.8)
    elif style == "chainring":
        bands(t, col, light, dark, rng, 8)
        # teeth notches around the rim
        import math
        for i in range(24):
            a = 2 * math.pi * i / 24.0
            u, v = 0.5 + 0.44 * math.cos(a), 0.5 + 0.44 * math.sin(a)
            t.ell(u, v, 0.035, 0.035, deep if i % 2 == 0 else light)
        t.ell(0.5, 0.5, 0.20, 0.20, deep)
        t.ell(0.5, 0.5, 0.12, 0.12, light)
        t.ell(0.5, 0.5, 0.05, 0.05, deep)
        for i in range(5):
            a = 2 * math.pi * i / 5.0 + 0.3
            t.line([(0.5 + 0.16 * math.cos(a), 0.5 + 0.16 * math.sin(a)),
                    (0.5 + 0.34 * math.cos(a), 0.5 + 0.34 * math.sin(a))], dark, 2.2)
        t.blobs(rust, 2, 0.2, 0.2, 0.8, 0.8, 0.04)
    elif style == "chain":
        bands(t, col, mix(col, light, 0.5), sh(col, 0.6), rng, 5)
        for i in range(8):
            u = 0.04 + i * 0.12
            t.rect(u, 0.30, u + 0.06, 0.70, mix(col, light, 0.55))
            t.rect(u + 0.02, 0.42, u + 0.04, 0.58, deep)
        t.blobs(rust, 3, 0.05, 0.2, 0.95, 0.8, 0.035)
    elif style in ("basket", "basket_rib"):
        bands(t, col, light, dark, rng, 6)
        # wire grid: light wires with dark shadow line
        n = 6 if style == "basket" else 4
        for i in range(1, n):
            u = i / float(n)
            t.line([(u, 0.02), (u, 0.98)], mix(col, light, 0.62), 2.4)
            t.line([(u + 0.025, 0.02), (u + 0.025, 0.98)], deep, 1.6)
        for j in range(1, n):
            v = j / float(n)
            t.line([(0.02, v), (0.98, v)], mix(col, light, 0.55), 2.4)
            t.line([(0.02, v + 0.03), (0.98, v + 0.03)], deep, 1.6)
        t.blobs(rust, 4, 0.05, 0.1, 0.95, 0.9, 0.035)
        t.wear(light, 3, 1.8)
    elif style == "tyre":
        # top half (v 0..0.5) = tread, bottom half (v 0.5..1) = sidewall with painted spokes
        t.rect(0.0, 0.0, 1.0, 0.5, H("#2E2E2E"))
        for i in range(16):
            u = i / 16.0
            t.rect(u + 0.01, 0.06, u + 0.05, 0.44, H("#3E3E3A") if i % 2 == 0 else H("#232321"))
            t.rect(u + 0.015, 0.10, u + 0.04, 0.40, H("#4A4A44") if i % 2 == 0 else H("#1B1B19"))
        t.rect(0.0, 0.0, 1.0, 0.06, H("#3A3A36"))
        t.rect(0.0, 0.44, 1.0, 0.5, H("#1B1B19"))
        for _ in range(8):
            t.ell(rng.uniform(0.05, 0.95), rng.uniform(0.1, 0.4), 0.03, 0.03, mud)
        # sidewall
        t.rect(0.0, 0.5, 1.0, 1.0, col)
        t.rect(0.0, 0.5, 1.0, 0.58, light)
        t.rect(0.0, 0.90, 1.0, 1.0, dark)
        for i in range(20):
            u = (i + 0.5) / 20.0
            c = H("#3A3A36") if i % 2 == 0 else H("#E8DFC8")
            t.line([(u, 0.56), (u, 0.94)], c, 2.2)
        for i in range(20):
            u = (i + 0.5) / 20.0
            t.ell(u, 0.60, 0.012, 0.03, H("#6B6F6A"))
        t.blobs(mud, 6, 0.05, 0.72, 0.95, 0.98, 0.04)
        t.blobs(rust, 2, 0.05, 0.6, 0.95, 0.9, 0.025)
    elif style == "reflector":
        bands(t, col, light, dark, rng, 5)
        for i in range(5):
            v = 0.16 + i * 0.17
            t.line([(0.08, v), (0.92, v)], deep, 2.2)
            t.line([(0.08, v + 0.05), (0.92, v + 0.05)], mix(col, light, 0.55), 1.6)
        t.wear(light, 2, 1.8)
    elif style == "bottle":
        bands(t, col, light, dark, rng, 5)
        t.rect(0.0, 0.34, 1.0, 0.62, cream)
        t.rect(0.0, 0.34, 1.0, 0.38, mix(cream, col, 0.4))
        t.rect(0.0, 0.58, 1.0, 0.62, mix(cream, col, 0.5))
        t.line([(0.12, 0.48), (0.88, 0.48)], H("#5C6B58"), 2.2)
        t.rect(0.0, 0.0, 1.0, 0.10, dark)
        t.blobs(mud, 3, 0.1, 0.7, 0.9, 0.95, 0.04)
    elif style == "pedal":
        bands(t, col, mix(col, light, 0.6), sh(col, 0.55), rng, 5)
        for i in range(6):
            v = 0.12 + i * 0.14
            t.line([(0.06, v), (0.94, v)], mix(col, light, 0.55), 2.0)
            t.line([(0.06, v + 0.04), (0.94, v + 0.04)], sh(col, 0.5), 1.6)
        t.blobs(rust, 2, 0.1, 0.2, 0.9, 0.8, 0.03)
    else:
        bands(t, col, light, dark, rng, 5)
        t.wear(light, 3, 2.0)
    # tile border shadow so tiles read as separate swatches
    dr.rectangle([t.x0, t.y0, t.x1 - 1, t.y1 - 1], outline=sh(col, 0.55), width=1)


def main():
    global IMG
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), H("#4A443C"))
    dr = ImageDraw.Draw(IMG)
    # background brush texture
    rng0 = random.Random(7)
    for _ in range(260):
        x, y = rng0.randint(0, 1023), rng0.randint(0, 1023)
        c = jit(H("#4A443C"), rng0, 10)
        dr.line([(x, y), (x + rng0.randint(-40, 40), y + rng0.randint(-14, 14))], fill=c, width=rng0.randint(2, 5))
    rects = L.tile_rects()
    for i, p in enumerate(L.PARTS):
        paint_tile(p[0], rects[p[0]], random.Random(1000 + i * 37))
    IMG.save(OUT, "PNG", optimize=True)
    print("ATLAS", OUT, IMG.size, os.path.getsize(OUT), "bytes, tiles", len(rects),
          "max_y", max(v[3] for v in rects.values()))


if __name__ == "__main__":
    main()
