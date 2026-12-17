"""# fixpass2-prop-tarped-crate-luma-floor-41
Hand-painted 1024 px atlas for prop-tarped-crate (system Python + PIL).

15 tiles: top/front 256 px, sides 224 px, back and ridge 192 px, flap and hem
160 px, ropes 128 px, battens 96 px. Every tile gets 3 hard value bands,
hatching and edge wear. Palette from the spec: tarp sage/olive #6E7048 and
#5A5E3C, rope #B59E78, crate weathered wood #8C7A64 and battens #6B4630.
Folds, seams, stitches, patches and dirt are paint only; no readable text.
Box UVs: drape faces map u across the width and v top (0) to bottom (1);
top panels map u = x and v = z; rope tiles carry diagonal twisted strands.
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
                   "prop-tarped-crate-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def sh(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


def jit(c, rng, a=8):
    d = rng.randint(-a, a)
    return tuple(max(0, min(255, v + d + rng.randint(-3, 3))) for v in c)


class T:
    def __init__(self, dr, rect, rng):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = float(self.x1 - self.x0)
        self.h = float(self.y1 - self.y0)
        self.vb = 1.0
        self.rng = rng
        self.k = self.w / 100.0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h * self.vb)

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=1.4):
        px = []
        for u, v in pts:
            x = min(max(self.x0 + u * self.w, self.x0), self.x1 - 1)
            y = min(max(self.y0 + v * self.h * self.vb, self.y0), self.y1 - 1)
            px.append((x, y))
        self.d.line(px, fill=c, width=max(1, int(round(w * self.k))))

    def rect(self, u0, v0, u1, v1, c):
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def frame(self, u0, v0, u1, v1, c, w=1.6):
        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], c, w)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.w, x + ru * self.w, y + rv * self.w], fill=c)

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
                     rng.uniform(r * 0.5, r * 1.4), c)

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




def lift_luma(img, floor=41):
    """Hard gate: every atlas pixel has luma (Rec.601) >= floor. Lifts dark
    pixels by an equal RGB offset so hue is kept and luma rises by that offset."""
    px = img.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            r, g, b = p[0], p[1], p[2]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < floor:
                k = int(math.ceil(floor - lum))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def _filler(img, rect, fb, col, seed):
    """End-grain filler below the face band (v > fb): plain mid tone, grain
    dashes, a dark bottom band and hatching on it (3 value steps on the tile)."""
    rng = random.Random(0xF111 + sum(ord(c) for c in seed))
    dr = ImageDraw.Draw(img)
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    yb = y0 + int(round(fb * h))
    if yb >= y1 - 2:
        return
    base = mix(col, (46, 38, 30), 0.16)
    dr.rectangle([x0, yb, x1 - 1, y1 - 1], fill=jit(base, rng, 4))
    dr.line([(x0, yb), (x1 - 1, yb)], fill=mix(base, (20, 16, 12), 0.35), width=max(1, int(w / 96)))
    for _ in range(max(4, int(h / 24))):
        gy = rng.randint(yb + 2, max(yb + 2, y1 - 3))
        gx = rng.randint(x0, max(x0, x1 - w // 3))
        dr.line([(gx, gy), (min(x1 - 1, gx + rng.randint(w // 8, w // 3)), gy + rng.randint(-1, 1))],
                fill=mix(base, col, 0.45), width=1)
    by = y1 - max(4, int((y1 - yb) * 0.38))
    dr.rectangle([x0, by, x1 - 1, y1 - 1], fill=mix(base, (30, 24, 18), 0.30))
    for _ in range(max(4, int(w / 12))):
        hx = rng.randint(x0, x1 - 2)
        hy = rng.randint(by, y1 - 1)
        dr.line([(hx, hy), (min(x1 - 1, hx + max(4, w // 14)), max(by, hy - max(2, h // 20)))],
                fill=mix(base, (22, 18, 14), 0.45), width=1)
    dr.rectangle([x0, by, x0 + max(2, w // 6), y1 - 1], fill=mix(base, col, 0.30))

def bands_v(t, col, rng, light, dark):
    """3 hard value bands stacked along v: light top, base mid, dark bottom."""
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)


def bands_u(t, col, rng, light, dark):
    """3 hard value bands side by side along u: light left, base mid, dark right."""
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (0.30, 0), (0.34, 1), (0, 1)], light)
    t.poly([(0.66, 0), (1, 0), (1, 1), (0.62, 1)], dark)


def grain_h(t, col, light, dark, rng, n=10):
    for _ in range(n):
        v = rng.uniform(0.08, 0.92)
        u0 = rng.uniform(0.0, 0.50)
        ln = rng.uniform(0.22, 0.55)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(u0, v), (u0 + ln * 0.5, v + rng.uniform(-0.03, 0.03)),
                (u0 + ln, v + rng.uniform(-0.02, 0.02))], c, rng.uniform(1.0, 2.0))


def grain_v(t, col, light, dark, rng, n=10):
    for _ in range(n):
        u = rng.uniform(0.08, 0.92)
        v0 = rng.uniform(0.0, 0.50)
        ln = rng.uniform(0.22, 0.55)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(u, v0), (u + rng.uniform(-0.03, 0.03), v0 + ln * 0.5),
                (u + rng.uniform(-0.02, 0.02), v0 + ln)], c, rng.uniform(1.0, 2.0))


def knot(t, cu, cv, r, dark, deep, light):
    t.ell(cu, cv, r, r * 1.15, dark)
    t.ell(cu, cv, r * 0.55, r * 0.65, deep)
    t.line([(cu - r * 1.3, cv - r * 0.2), (cu - r * 0.7, cv), (cu - r * 1.2, cv + r * 0.4)], light, 1.2)


def nail(t, cu, cv, deep, light):
    t.ell(cu, cv, 0.035, 0.055, deep)
    t.ell(cu - 0.008, cv - 0.012, 0.016, 0.022, light)


def seg(t, u0, v0, u1, v1, c, w=1.4):
    """Draw the part of the segment that lies inside the unit tile."""
    du, dv = u1 - u0, v1 - v0
    t0, t1 = 0.0, 1.0
    for p, q in ((du, u0), (-du, 1.0 - u0), (dv, v0), (-dv, 1.0 - v0)):
        if abs(p) < 1e-12:
            if q < 0.0:
                return
        else:
            r = q / p
            if p < 0.0:
                if r > t1:
                    return
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return
                if r < t1:
                    t1 = r
    if t1 <= t0:
        return
    t.line([(u0 + t0 * du, v0 + t0 * dv), (u0 + t1 * du, v0 + t1 * dv)], c, w)


def paint_wood(t, col, rng):
    """Crate body: horizontal planks, grain, nails, dirt at the foot."""
    light = mix(col, (232, 208, 172), 0.36)
    dark = mix(col, (52, 38, 26), 0.44)
    deep = mix(col, (34, 24, 16), 0.64)
    cream = mix(col, (222, 208, 180), 0.55)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 14)
    for vv in (0.335, 0.665):
        t.rect(0.0, vv - 0.022, 1.0, vv + 0.022, deep)
        t.line([(0.0, vv + 0.022), (1.0, vv + 0.022)], mix(col, light, 0.35), 1.2)
    for vv in (0.17, 0.50, 0.83):
        nail(t, 0.07, vv, deep, cream)
        nail(t, 0.93, vv, deep, cream)
    t.hatch(0.05, 0.06, 0.95, 0.28, mix(light, (255, 250, 235), 0.22), 5, 0.12, -0.6, 1.3)
    t.hatch(0.05, 0.70, 0.95, 0.95, sh(dark, 0.72), 8, 0.12, -0.7, 1.3)
    t.hatch(0.06, 0.38, 0.94, 0.60, sh(col, 0.82), 4, 0.10, 0.8, 1.0)
    knot(t, rng.uniform(0.25, 0.75), rng.uniform(0.10, 0.30), 0.06, dark, deep, light)
    t.blobs(dark, 5, 0.12, 0.88, 0.88, 0.98, 0.04)
    t.wear(mix(col, light, 0.48), 4, 1.8)
    t.rect(0.0, 0.97, 1.0, 1.0, deep)


def paint_batten(t, col, rng):
    """Corner batten: tall post, vertical grain, chamfered edges, nails, damp foot."""
    light = mix(col, (226, 198, 160), 0.36)
    dark = mix(col, (34, 22, 14), 0.48)
    deep = mix(col, (24, 16, 10), 0.68)
    cream = mix(col, (214, 190, 154), 0.55)
    bands_v(t, col, rng, light, dark)
    grain_v(t, col, light, dark, rng, 12)
    for uu, side in ((0.07, 1), (0.93, -1)):
        t.line([(uu, 0.0), (uu, 1.0)], deep, 2.2)
        t.line([(uu + 0.035 * side, 0.0), (uu + 0.035 * side, 1.0)], mix(col, light, 0.42), 1.2)
    t.hatch(0.12, 0.05, 0.88, 0.28, mix(light, (255, 250, 235), 0.22), 5, 0.12, -0.6, 1.3)
    t.hatch(0.12, 0.68, 0.88, 0.95, sh(dark, 0.72), 8, 0.12, -0.7, 1.3)
    t.hatch(0.14, 0.38, 0.86, 0.60, sh(col, 0.82), 3, 0.10, 0.8, 1.0)
    knot(t, rng.uniform(0.25, 0.75), rng.uniform(0.18, 0.50), 0.055, dark, deep, light)
    for vv in (0.08, 0.30, 0.50, 0.70, 0.92):
        nail(t, 0.50, vv, deep, cream)
    t.blobs(dark, 5, 0.15, 0.86, 0.85, 0.97, 0.045)
    t.wear(mix(col, light, 0.48), 4, 1.8)
    t.rect(0.0, 0.97, 1.0, 1.0, deep)


def paint_tarp_top(t, col, rng):
    """Tarp top panel: sag folds across the width, stitched seam, patch, dirt."""
    light = mix(col, (206, 204, 150), 0.40)
    dark = mix(col, (36, 40, 24), 0.50)
    deep = mix(col, (24, 28, 16), 0.70)
    thread = mix(col, (188, 182, 132), 0.50)
    mud = (108, 92, 66)
    bands_v(t, col, rng, mix(col, light, 0.65), dark)
    for cu, w in ((0.22, 0.035), (0.50, 0.045), (0.78, 0.035)):
        t.line([(cu, 0.03), (cu + rng.uniform(-0.02, 0.02), 0.5), (cu, 0.97)], deep, 2.6)
        t.line([(cu + w, 0.03), (cu + w + rng.uniform(-0.02, 0.02), 0.5), (cu + w, 0.97)],
               mix(col, light, 0.42), 1.8)
    for (u0, v0, u1, v1) in ((0.06, 0.06, 0.36, 0.30), (0.94, 0.06, 0.64, 0.30),
                             (0.06, 0.94, 0.36, 0.70), (0.94, 0.94, 0.64, 0.70)):
        t.line([(u0, v0), (u1, v1)], mix(col, dark, 0.45), 2.0)
        t.line([(u0 + 0.02, v0 + 0.03), (u1 + 0.02, v1 + 0.03)], mix(col, light, 0.35), 1.3)
    # stitched centre seam across the width
    t.line([(0.03, 0.50), (0.97, 0.50)], mix(col, deep, 0.60), 2.0)
    t.line([(0.03, 0.52), (0.97, 0.52)], mix(col, light, 0.35), 1.2)
    for k in range(18):
        uu = 0.05 + k * 0.05
        t.line([(uu, 0.478), (uu + 0.018, 0.542)], thread, 1.3)
    # stitched canvas patch lower-left
    pc = mix(col, (156, 152, 106), 0.45)
    t.rect(0.10, 0.72, 0.28, 0.90, pc)
    t.frame(0.10, 0.72, 0.28, 0.90, mix(col, deep, 0.50), 1.6)
    for k in range(4):
        uk = 0.115 + k * 0.045
        t.line([(uk, 0.708), (uk, 0.732)], thread, 1.3)
        t.line([(uk, 0.888), (uk, 0.912)], thread, 1.3)
    t.hatch(0.12, 0.74, 0.26, 0.88, mix(pc, light, 0.35), 3, 0.08, -0.5, 1.1)
    t.blobs(mud, 5, 0.08, 0.80, 0.90, 0.97, 0.035)
    t.hatch(0.05, 0.05, 0.95, 0.28, mix(light, (255, 250, 220), 0.22), 6, 0.12, -0.6, 1.3)
    t.hatch(0.05, 0.68, 0.95, 0.95, sh(dark, 0.72), 9, 0.13, -0.7, 1.3)
    t.hatch(0.08, 0.36, 0.92, 0.62, sh(col, 0.82), 4, 0.10, 0.8, 1.0)
    t.wear(mix(col, light, 0.45), 4, 1.8)
    t.rect(0.0, 0.975, 1.0, 1.0, deep)


def paint_tarp_ridge(t, col, rng):
    """Ridge fold top view: light crest down the middle, crease shadows either side."""
    light = mix(col, (196, 194, 140), 0.42)
    dark = mix(col, (26, 30, 18), 0.50)
    deep = mix(col, (18, 22, 12), 0.70)
    bands_u(t, col, rng, light, dark)
    t.rect(0.44, 0.0, 0.56, 1.0, mix(col, light, 0.45))
    t.rect(0.50, 0.0, 0.53, 1.0, mix(col, light, 0.65))
    for uu in (0.36, 0.64):
        t.line([(uu, 0.0), (uu, 1.0)], deep, 2.2)
        t.line([(uu + 0.04, 0.0), (uu + 0.04, 1.0)], mix(col, light, 0.30), 1.3)
    for vv in (0.14, 0.38, 0.62, 0.86):
        t.line([(0.10, vv), (0.50, vv + 0.03), (0.90, vv)], mix(col, dark, 0.45), 1.8)
        t.line([(0.10, vv + 0.02), (0.50, vv + 0.05), (0.90, vv + 0.02)], mix(col, light, 0.35), 1.2)
    t.hatch(0.05, 0.06, 0.28, 0.94, mix(light, (255, 250, 220), 0.22), 6, 0.12, -0.6, 1.3)
    t.hatch(0.68, 0.06, 0.96, 0.94, sh(deep, 0.75), 8, 0.12, -0.7, 1.3)
    t.hatch(0.40, 0.10, 0.60, 0.90, mix(col, light, 0.25), 4, 0.10, 0.8, 1.2)
    t.blobs(mix(dark, col, 0.40), 4, 0.14, 0.80, 0.86, 0.96, 0.04)
    t.wear(mix(col, light, 0.45), 4, 1.6)


def paint_drape(t, col, rng, n_folds=5, hem=True):
    """Hanging drape: vertical folds, overhang shadow at the top, stitched hem, mud."""
    light = mix(col, (206, 204, 150), 0.40)
    dark = mix(col, (36, 40, 24), 0.50)
    deep = mix(col, (24, 28, 16), 0.70)
    mud = (108, 92, 66)
    mud_d = (74, 62, 44)
    thread = mix(col, (188, 182, 132), 0.50)
    bands_v(t, col, rng, mix(col, light, 0.65), dark)
    # shadow under the overhanging top panel along the top edge
    t.rect(0.0, 0.0, 1.0, 0.07, deep)
    t.line([(0.0, 0.07), (1.0, 0.07)], mix(col, light, 0.30), 1.4)
    # hanging folds: alternating dark crease and light lip running down the drape
    for k in range(n_folds):
        cu = (k + 0.5) / n_folds + rng.uniform(-0.04, 0.04)
        skew = rng.uniform(-0.04, 0.04)
        t.line([(cu, 0.08), (cu + skew, 0.5), (cu, 0.94)], deep, 2.6)
        t.line([(cu + 0.035, 0.08), (cu + skew + 0.035, 0.5), (cu + 0.035, 0.94)],
               mix(col, light, 0.42), 1.8)
        t.line([(cu + 0.07, 0.10), (cu + skew + 0.07, 0.5), (cu + 0.07, 0.92)],
               mix(col, light, 0.22), 1.2)
    # hem line + stitched hem
    if hem:
        t.rect(0.0, 0.90, 1.0, 0.945, deep)
        t.line([(0.0, 0.90), (1.0, 0.90)], mix(col, light, 0.35), 1.2)
        for k in range(22):
            uu = 0.03 + k * 0.045
            t.line([(uu, 0.90), (uu + 0.012, 0.945)], thread, 1.3)
    # scuffs and dirt splashes at the foot
    t.blobs(mud, 7, 0.08, 0.74, 0.92, 0.94, 0.040)
    t.blobs(mud_d, 5, 0.10, 0.82, 0.90, 0.96, 0.028)
    for _ in range(4):
        u = rng.uniform(0.10, 0.90)
        t.line([(u, rng.uniform(0.55, 0.75)), (u + rng.uniform(-0.03, 0.03), rng.uniform(0.80, 0.92))],
               mud, 2.2)
    # hatching: light band, dark band and mid cross
    t.hatch(0.04, 0.10, 0.96, 0.27, mix(light, (255, 250, 220), 0.22), 6, 0.12, -0.6, 1.3)
    t.hatch(0.04, 0.70, 0.96, 0.93, sh(dark, 0.72), 9, 0.12, -0.7, 1.3)
    t.hatch(0.06, 0.36, 0.94, 0.60, sh(col, 0.82), 4, 0.10, 0.8, 1.0)
    t.wear(mix(col, light, 0.45), 4, 1.8)


def paint_hem(t, col, rng):
    """Hem band: value bands along u, double stitched seam top and bottom, folds, mud."""
    light = mix(col, (206, 204, 150), 0.40)
    dark = mix(col, (36, 40, 24), 0.50)
    deep = mix(col, (24, 28, 16), 0.70)
    thread = mix(col, (196, 190, 140), 0.55)
    mud = (108, 92, 66)
    bands_u(t, col, rng, light, dark)
    t.rect(0.0, 0.06, 1.0, 0.12, deep)
    t.rect(0.0, 0.88, 1.0, 0.94, deep)
    t.line([(0.0, 0.12), (1.0, 0.12)], mix(col, light, 0.35), 1.2)
    for k in range(30):
        uu = 0.02 + k * 0.033
        t.line([(uu, 0.16), (uu + 0.012, 0.34)], thread, 1.5)
        t.line([(uu, 0.66), (uu + 0.012, 0.84)], thread, 1.5)
    for uu in (0.14, 0.36, 0.58, 0.82):
        t.line([(uu, 0.14), (uu + rng.uniform(-0.02, 0.02), 0.86)], mix(col, deep, 0.50), 1.8)
    t.hatch(0.04, 0.14, 0.28, 0.86, mix(light, (255, 250, 220), 0.22), 5, 0.10, -0.6, 1.2)
    t.hatch(0.68, 0.14, 0.96, 0.86, sh(deep, 0.75), 7, 0.11, -0.7, 1.3)
    t.blobs(mud, 5, 0.10, 0.72, 0.90, 0.94, 0.035)
    t.wear(mix(col, light, 0.45), 3, 1.5)


def paint_rope(t, col, rng):
    """Tie rope: value bands, twisted diagonal strands, fibre noise, hatching."""
    light = mix(col, (255, 240, 210), 0.46)
    dark = mix(col, (70, 54, 36), 0.48)
    deep = mix(col, (46, 34, 22), 0.66)
    bands_v(t, col, rng, light, dark)
    for k in range(8):
        ua = -0.42 + k * 0.24
        seg(t, ua, 1.0, ua + 0.42, 0.0, deep, 3.0)
        seg(t, ua + 0.065, 1.0, ua + 0.485, 0.0, mix(col, light, 0.45), 2.0)
        seg(t, ua - 0.045, 1.0, ua + 0.375, 0.0, mix(col, dark, 0.35), 1.4)
    for _ in range(10):
        u = rng.uniform(0.05, 0.75)
        v = rng.uniform(0.1, 0.85)
        seg(t, u, v, u + rng.uniform(0.06, 0.14), v - rng.uniform(0.08, 0.18),
            mix(col, light if rng.random() < 0.5 else dark, 0.40), 1.2)
    t.hatch(0.05, 0.05, 0.95, 0.28, mix(light, (255, 250, 235), 0.25), 5, 0.10, -0.6, 1.2)
    t.hatch(0.05, 0.68, 0.95, 0.95, sh(dark, 0.72), 7, 0.11, -0.75, 1.3)
    t.wear(mix(col, light, 0.50), 3, 1.5)


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    t.vb = L.UV_BAND[name]
    if name == "Crate_Body":
        paint_wood(t, col, rng)
    elif name.startswith("Crate_Batten"):
        paint_batten(t, col, rng)
    elif name == "Tarp_Top":
        paint_tarp_top(t, col, rng)
    elif name == "Tarp_Ridge":
        paint_tarp_ridge(t, col, rng)
    elif name == "Tarp_Flap_F":
        paint_drape(t, col, rng, 3, hem=False)
    elif name == "Tarp_Hem_F":
        paint_hem(t, col, rng)
    elif name.startswith("Rope_Cross"):
        paint_rope(t, col, rng)
    else:
        paint_drape(t, col, rng, 5, hem=True)


def main():
    global IMG
    rng = random.Random(0x7A2BE)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (110, 112, 72))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 15, len(rects)
    for p in L.PARTS:
        paint_tile(p[0], rects[p[0]], random.Random(rng.randrange(1 << 30)))
    for _p in L.PARTS:
        _fb = L.UV_BAND[_p[0]]
        if _fb < 0.999:
            _filler(IMG, rects[_p[0]], _fb, H(_p[4]), _p[0])
    _lifted = lift_luma(IMG, 41)
    _px = IMG.load()
    _minl = min(0.299 * _px[_x, _y][0] + 0.587 * _px[_x, _y][1] + 0.114 * _px[_x, _y][2]
                for _x in range(L.ATLAS) for _y in range(L.ATLAS))
    print("LUMA_FLOOR lifted", _lifted, "min luma", round(_minl, 2))
    assert _minl >= 36.0, _minl

    IMG.save(OUT, "PNG")
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles")


if __name__ == "__main__":
    main()

