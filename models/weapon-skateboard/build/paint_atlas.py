"""Hand-painted 1024 px atlas for weapon-skateboard (system Python + PIL).

12 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark; muted Telltale palette from the spec hexes (faded sage deck
with rust-orange wing graphic, dark re-taped grip, steel trucks, scuffed cream
wheels).
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/weapon-skateboard/build/ writes ../weapon-skateboard-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "weapon-skateboard-paint.png")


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


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    style = p[7].get("style", "metal")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    light = mix(col, (255, 246, 226), 0.34)
    dark = mix(col, (26, 20, 16), 0.42)
    deep = mix(col, (22, 16, 12), 0.62)
    rust = H("#8E3E22")
    rust_d = H("#6B2D19")
    mud = H("#6A5A42")
    mud_d = H("#4E4130")
    chalk = mix(col, (232, 226, 208), 0.55)
    primer = H("#B9B4A4")
    maple = H("#C9A876")

    if style == "deck":
        # v 0..0.45 = top grip tape, v 0.45..0.55 = maple ply edge, v 0.55..1 = underside graphic
        grip = H("#2E2E2C")
        t.rect(0.0, 0.0, 1.0, 0.45, jit(grip, rng, 4))
        t.poly([(0, 0), (0.42, 0), (0.10, 0.30), (0, 0.45)], mix(grip, (120, 116, 108), 0.30))
        t.poly([(1, 0.45), (0.46, 0.45), (0.52, 0.28), (1, 0.18)], mix(grip, (10, 8, 6), 0.5))
        t.hatch(0.55, 0.28, 0.97, 0.43, H("#1B1B19"), 6, 0.14, -0.7, 1.4)
        for _ in range(46):
            t.ell(rng.uniform(0.03, 0.97), rng.uniform(0.03, 0.42), 0.006, 0.006,
                  H("#3E3E3A") if rng.random() < 0.5 else H("#232321"))
        # worn patches where the grip wore through to the sage paint
        t.blobs(mix(grip, H("#8A9A84"), 0.40), 3, 0.1, 0.08, 0.9, 0.38, 0.05)
        t.blobs(mix(grip, H("#8A9A84"), 0.22), 3, 0.1, 0.1, 0.9, 0.36, 0.035)
        # maple ply edge strip
        t.rect(0.0, 0.45, 1.0, 0.55, maple)
        t.rect(0.0, 0.45, 1.0, 0.468, mix(maple, (255, 246, 226), 0.4))
        t.rect(0.0, 0.532, 1.0, 0.55, sh(maple, 0.68))
        t.line([(0.0, 0.50), (1.0, 0.50)], H("#6B5236"), 1.6)
        for _ in range(10):
            u = rng.uniform(0.05, 0.9)
            t.line([(u, 0.472), (u + rng.uniform(0.03, 0.08), 0.472)], sh(maple, 0.68), 1.2)
        # underside: faded sage paint + rust-orange wing/tree graphic (no readable text)
        sage = H("#8A9A84")
        t.rect(0.0, 0.55, 1.0, 1.0, jit(sage, rng, 4))
        t.poly([(0, 0.55), (0.42, 0.55), (0.10, 0.80), (0, 0.95)], mix(sage, (255, 246, 226), 0.34))
        t.poly([(1, 1.0), (0.46, 1.0), (0.52, 0.80), (1, 0.62)], mix(sage, (26, 20, 16), 0.42))
        t.hatch(0.55, 0.80, 0.97, 0.98, H("#5C6B58"), 6, 0.14, -0.7, 1.4)
        g = H("#C05A32")
        gd = mix(g, sage, 0.35)
        t.poly([(0.5, 0.62), (0.30, 0.72), (0.14, 0.70), (0.26, 0.80), (0.42, 0.80), (0.5, 0.86)], g)
        t.poly([(0.5, 0.62), (0.70, 0.72), (0.86, 0.70), (0.74, 0.80), (0.58, 0.80), (0.5, 0.86)], g)
        t.poly([(0.5, 0.66), (0.5, 0.94), (0.46, 0.86), (0.5, 0.80), (0.54, 0.86)], gd)
        t.hatch(0.2, 0.68, 0.8, 0.9, gd, 5, 0.10, -0.5, 1.2)
        # chipped paint to maple/primer + mud at the rim
        t.blobs(maple, 4, 0.08, 0.58, 0.92, 0.96, 0.045)
        t.blobs(primer, 3, 0.1, 0.6, 0.9, 0.94, 0.03)
        t.blobs(mud, 4, 0.06, 0.9, 0.94, 0.99, 0.035)
        t.wear(mix(sage, (255, 246, 226), 0.34), 4, 2.0)
    elif style == "grip_patch":
        bands(t, col, mix(col, (120, 116, 108), 0.35), sh(col, 0.6), rng, 6)
        # re-taped edges: two duct-tape strips
        tape = H("#8C8C84")
        for v in (0.10, 0.82):
            t.rect(0.0, v, 1.0, v + 0.08, tape)
            t.rect(0.0, v, 1.0, v + 0.02, mix(tape, (255, 255, 255), 0.3))
            t.rect(0.0, v + 0.06, 1.0, v + 0.08, sh(tape, 0.65))
            for i in range(8):
                u = 0.06 + i * 0.12
                t.line([(u, v + 0.01), (u + 0.04, v + 0.07)], sh(tape, 0.75), 1.2)
        t.blobs(mix(col, (120, 116, 108), 0.4), 3, 0.1, 0.25, 0.9, 0.75, 0.05)
        t.wear(mix(col, (120, 116, 108), 0.5), 3, 1.8)
    elif style == "truck_base":
        bands(t, col, light, dark, rng, 6)
        # four bolt heads
        for (bu, bv) in ((0.24, 0.26), (0.76, 0.26), (0.24, 0.74), (0.76, 0.74)):
            t.ell(bu, bv, 0.09, 0.09, deep)
            t.ell(bu, bv, 0.06, 0.06, mix(col, light, 0.45))
            t.ell(bu - 0.015, bv - 0.015, 0.02, 0.02, light)
        t.blobs(rust, 3, 0.08, 0.1, 0.92, 0.9, 0.04)
        t.wear(light, 3, 1.8)
    elif style == "truck_hanger":
        bands(t, col, mix(col, light, 0.5), sh(col, 0.55), rng, 6)
        for _ in range(6):
            v = rng.uniform(0.1, 0.9)
            t.line([(rng.uniform(0.05, 0.3), v), (rng.uniform(0.6, 0.95), v + rng.uniform(-0.03, 0.03))],
                   mix(col, light, 0.45), 1.6)
        t.blobs(rust, 3, 0.08, 0.15, 0.92, 0.9, 0.045)
        t.wear(light, 3, 1.8)
    elif style == "truck_axle":
        bands(t, col, mix(col, light, 0.5), sh(col, 0.55), rng, 6)
        t.rect(0.0, 0.0, 0.10, 1.0, light)
        t.rect(0.90, 0.0, 1.0, 1.0, dark)
        t.line([(0.10, 0.0), (0.10, 1.0)], deep, 2.0)
        t.line([(0.90, 0.0), (0.90, 1.0)], deep, 2.0)
        t.blobs(rust, 3, 0.15, 0.15, 0.85, 0.9, 0.04)
        t.wear(light, 3, 1.8)
    elif style == "wheel":
        # v 0..0.5 = tread (u = angle, v = across width), v 0.5..1 = side face (v = radius)
        t.rect(0.0, 0.0, 1.0, 0.5, jit(col, rng, 4))
        t.poly([(0, 0), (0.42, 0), (0.10, 0.30), (0, 0.45)], light)
        t.poly([(1, 0.5), (0.46, 0.5), (0.52, 0.3), (1, 0.2)], dark)
        t.hatch(0.55, 0.3, 0.97, 0.47, sh(dark, 0.72), 5, 0.14, -0.7, 1.4)
        t.rect(0.0, 0.0, 1.0, 0.06, sh(col, 0.62))
        t.rect(0.0, 0.44, 1.0, 0.5, sh(col, 0.55))
        for _ in range(10):
            t.ell(rng.uniform(0.05, 0.95), rng.uniform(0.08, 0.42), 0.025, 0.02, mud)
        # side face: bearing band at the hub, cream urethane, dirt at the rim
        t.rect(0.0, 0.5, 1.0, 1.0, jit(col, rng, 4))
        t.rect(0.0, 0.5, 1.0, 0.61, H("#3B3F3D"))
        t.rect(0.0, 0.53, 1.0, 0.57, H("#6B6F6A"))
        t.rect(0.0, 0.61, 1.0, 0.66, light)
        t.rect(0.0, 0.90, 1.0, 1.0, dark)
        t.hatch(0.05, 0.68, 0.95, 0.88, sh(col, 0.72), 6, 0.12, -0.6, 1.4)
        t.blobs(mud, 6, 0.05, 0.72, 0.95, 0.98, 0.04)
        t.blobs(rust, 2, 0.1, 0.52, 0.9, 0.6, 0.025)
        t.wear(light, 3, 1.8)
    else:
        bands(t, col, light, dark, rng, 5)
        t.wear(light, 3, 2.0)
    dr.rectangle([t.x0, t.y0, t.x1 - 1, t.y1 - 1], outline=sh(col, 0.55), width=1)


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
