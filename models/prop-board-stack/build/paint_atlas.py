"""# fixpass2-prop-board-stack-luma-floor-41
Hand-painted 1024 px atlas for prop-board-stack (system Python + PIL).

15 tiles: sheets 256 px, planks and loose board 192 px, bearers 128 px, rims
and shims 96 px. Every tile gets 3 hard value bands, hatching and edge wear.
Palette from the spec: weathered wood #8C7A64 / #6B4630 planks, dark timber
#43332A bearers, steel-grey corrugated sheets #7E8890 / #8C949C / #8E969E /
#9AA2AA with rust #A6512A / #B15E3A paint. Corrugation, rust, nail heads and
dirt are paint only; no readable text. Box UVs: planks map u along the length
and v across the width; sheet faces map u along the width and v = height.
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
                   "prop-board-stack-paint.png")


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


def grain_h(t, col, light, dark, rng, n=12):
    for _ in range(n):
        v = rng.uniform(0.08, 0.92)
        u0 = rng.uniform(0.0, 0.45)
        ln = rng.uniform(0.22, 0.50)
        c = mix(col, light if rng.random() < 0.45 else dark, rng.uniform(0.25, 0.55))
        t.line([(u0, v), (u0 + ln * 0.5, v + rng.uniform(-0.03, 0.03)),
                (u0 + ln, v + rng.uniform(-0.02, 0.02))], c, rng.uniform(1.0, 2.0))


def knot(t, cu, cv, r, dark, deep, light):
    t.ell(cu, cv, r * 1.2, r * 1.2, dark)
    t.ell(cu, cv, r * 0.55, r * 0.65, deep)
    t.line([(cu - r * 1.4, cv - r * 0.2), (cu - r * 0.7, cv), (cu - r * 1.2, cv + r * 0.4)], light, 1.2)


def nail(t, cu, cv, deep, light):
    t.ell(cu, cv, 0.020, 0.022, deep)
    t.ell(cu - 0.001, cv - 0.001, 0.009, 0.009, light)


def paint_plank(t, col, rng, loose=False):
    """Plank top view: grain along u, 3 bands across v, bearer nails, knots, wear."""
    light = mix(col, (232, 208, 172), 0.36)
    dark = mix(col, (52, 38, 26), 0.44)
    deep = mix(col, (34, 24, 16), 0.64)
    cream = mix(col, (222, 208, 180), 0.55)
    mud = (108, 92, 66)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 14)
    # end grain shadows + chamfer lips at both ends
    t.rect(0.0, 0.0, 0.022, 1.0, deep)
    t.rect(0.978, 0.0, 1.0, 1.0, deep)
    t.line([(0.022, 0.03), (0.022, 0.97)], mix(col, light, 0.38), 1.2)
    t.line([(0.978, 0.03), (0.978, 0.97)], mix(col, light, 0.38), 1.2)
    # long edge wear strips
    t.rect(0.0, 0.0, 1.0, 0.022, deep)
    t.rect(0.0, 0.978, 1.0, 1.0, deep)
    t.hatch(0.05, 0.05, 0.95, 0.28, mix(light, (255, 250, 235), 0.22), 6, 0.12, -0.5, 1.3)
    t.hatch(0.05, 0.68, 0.95, 0.95, sh(dark, 0.72), 9, 0.13, -0.7, 1.3)
    t.hatch(0.06, 0.36, 0.94, 0.62, sh(col, 0.82), 4, 0.10, 0.75, 1.0)
    if not loose:
        # nail pairs over the two bearers (x ±0.5 -> u 0.1875 / 0.8125)
        for uu in (0.1875, 0.8125):
            for vv in (0.26, 0.74):
                nail(t, uu, vv, deep, cream)
                t.ell(uu + 0.006, vv + 0.006, 0.014, 0.020, mix(dark, col, 0.30))
    else:
        # bent nails near the ends and mud along the ground edge (v 0 = z -0.30)
        for (uu, vv) in ((0.08, 0.30), (0.92, 0.62)):
            t.ell(uu, vv, 0.030, 0.045, deep)
            t.line([(uu, vv), (uu + rng.uniform(-0.02, 0.02), vv + 0.05)], mix(col, deep, 0.40), 2.0)
    if rng.random() < 0.75:
        knot(t, rng.uniform(0.16, 0.84), rng.uniform(0.30, 0.72), 0.055, dark, deep, light)
    for _ in range(3):
        u = rng.uniform(0.08, 0.80)
        v = rng.uniform(0.15, 0.85)
        t.line([(u, v), (u + rng.uniform(0.06, 0.14), v + rng.uniform(-0.05, 0.05))],
               mix(col, light if rng.random() < 0.5 else dark, 0.42), 1.6)
    if loose:
        t.blobs(mud, 6, 0.06, 0.06, 0.94, 0.26, 0.035)
        t.blobs(mix(mud, dark, 0.30), 4, 0.08, 0.70, 0.90, 0.94, 0.030)
    else:
        t.blobs(mix(mud, col, 0.50), 3, 0.10, 0.72, 0.90, 0.92, 0.030)
    t.wear(mix(col, light, 0.48), 4, 1.7)


def paint_beam(t, col, rng):
    """Bearer: dark timber beam, value bands along u, top lip, bottom shadow, chamfered ends."""
    light = mix(col, (150, 120, 92), 0.40)
    dark = mix(col, (18, 12, 8), 0.50)
    deep = mix(col, (14, 10, 6), 0.70)
    bands_u(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 9)
    t.rect(0.0, 0.0, 1.0, 0.14, mix(col, light, 0.42))
    t.rect(0.0, 0.86, 1.0, 1.0, deep)
    t.line([(0.0, 0.14), (1.0, 0.14)], mix(col, light, 0.25), 1.2)
    for uu, side in ((0.06, 1), (0.94, -1)):
        t.line([(uu, 0.0), (uu, 1.0)], deep, 2.2)
        t.line([(uu + 0.03 * side, 0.0), (uu + 0.03 * side, 1.0)], mix(col, light, 0.35), 1.2)
    t.hatch(0.10, 0.16, 0.30, 0.84, mix(light, (235, 214, 184), 0.22), 4, 0.10, -0.6, 1.2)
    t.hatch(0.66, 0.16, 0.92, 0.84, sh(deep, 0.75), 6, 0.11, -0.7, 1.3)
    t.blobs(mix(dark, col, 0.40), 4, 0.14, 0.62, 0.86, 0.94, 0.035)
    knot(t, rng.uniform(0.30, 0.70), rng.uniform(0.32, 0.68), 0.07, dark, deep, light)
    t.wear(mix(col, light, 0.42), 3, 1.5)


def paint_shim(t, col, rng):
    """Stack shim: small dark plank, value bands across v, grain along u, dirt."""
    light = mix(col, (226, 198, 160), 0.36)
    dark = mix(col, (34, 22, 14), 0.48)
    deep = mix(col, (24, 16, 10), 0.68)
    mud = (108, 92, 66)
    bands_v(t, col, rng, light, dark)
    grain_h(t, col, light, dark, rng, 9)
    t.rect(0.0, 0.0, 0.03, 1.0, deep)
    t.rect(0.97, 0.0, 1.0, 1.0, deep)
    t.line([(0.03, 0.04), (0.03, 0.96)], mix(col, light, 0.38), 1.2)
    t.hatch(0.06, 0.06, 0.94, 0.28, mix(light, (255, 250, 235), 0.22), 4, 0.10, -0.6, 1.2)
    t.hatch(0.06, 0.68, 0.94, 0.95, sh(dark, 0.72), 6, 0.11, -0.7, 1.3)
    t.hatch(0.08, 0.38, 0.92, 0.60, sh(col, 0.82), 3, 0.09, 0.8, 1.0)
    knot(t, rng.uniform(0.28, 0.72), rng.uniform(0.30, 0.70), 0.06, dark, deep, light)
    t.blobs(mix(mud, col, 0.45), 3, 0.10, 0.72, 0.90, 0.93, 0.035)
    t.wear(mix(col, light, 0.45), 3, 1.5)


def paint_sheet(t, col, rng):
    """Corrugated sheet face: 3 value bands across v, vertical rib stripes across u,
    folded edges, nail heads with rust streaks, rust creeping from the bottom, dents."""
    light = mix(col, (226, 234, 238), 0.44)
    dark = mix(col, (30, 38, 44), 0.50)
    deep = mix(col, (18, 24, 28), 0.68)
    rust = H("#A6512A")
    rust_l = H("#B15E3A")
    rust_d = H("#6E3520")
    bl, bm, bd = mix(col, light, 0.70), mix(col, dark, 0.22), mix(col, dark, 0.80)
    # 3 hard value bands across v: light top, base mid, dark bottom
    t.fill(jit(bm, rng, 5))
    t.rect(0.0, 0.0, 1.0, 0.31, bl)
    t.rect(0.0, 0.65, 1.0, 1.0, bd)
    # corrugation ridges (paint only): groove + crest highlight + far slope, per layer
    for k in range(20):
        uc = (k + 0.5) / 20.0
        for (v0, v1, bc, lc, dc) in (
                (0.0, 0.31, bl, mix(bl, (255, 255, 255), 0.45), mix(bl, deep, 0.34)),
                (0.31, 0.65, bm, mix(bm, light, 0.42), mix(bm, deep, 0.46)),
                (0.65, 1.0, bd, mix(bd, light, 0.34), mix(bd, deep, 0.55))):
            t.rect(uc - 0.017, v0, uc - 0.006, v1, dc)
            t.rect(uc - 0.006, v0, uc + 0.009, v1, lc)
            t.rect(uc + 0.009, v0, uc + 0.019, v1, mix(bc, dc, 0.60))
    # folded top and bottom edges
    t.rect(0.0, 0.0, 1.0, 0.032, deep)
    t.rect(0.0, 0.968, 1.0, 1.0, deep)
    t.line([(0.0, 0.032), (1.0, 0.032)], mix(col, light, 0.45), 1.2)
    # nail heads along the top edge + rust streaks running down
    for uu in (0.12, 0.50, 0.88):
        t.ell(uu, 0.11, 0.022, 0.030, deep)
        t.ell(uu - 0.005, 0.10, 0.010, 0.014, mix(col, light, 0.55))
        t.ell(uu, 0.12, 0.034, 0.046, mix(rust, col, 0.45))
        for _ in range(3):
            t.line([(uu + rng.uniform(-0.015, 0.015), 0.14),
                    (uu + rng.uniform(-0.05, 0.05), rng.uniform(0.30, 0.72))],
                   rust if rng.random() < 0.55 else rust_d, rng.uniform(1.8, 3.2))
    # rust creeping from the bottom edge and patches across the face
    t.blobs(rust, 9, 0.06, 0.74, 0.94, 0.95, 0.045)
    t.blobs(rust_d, 6, 0.08, 0.83, 0.92, 0.96, 0.032)
    t.blobs(rust_l, 4, 0.08, 0.80, 0.92, 0.94, 0.028)
    t.blobs(mix(rust, col, 0.45), 5, 0.08, 0.20, 0.92, 0.72, 0.035)
    # dents / bent ridges: dark arc with light lip
    for (du, dv) in ((0.28, 0.40), (0.68, 0.56), (0.44, 0.78)):
        t.ell(du, dv, 0.045, 0.050, mix(col, dark, 0.35))
        t.ell(du - 0.010, dv - 0.012, 0.030, 0.034, mix(col, light, 0.35))
        t.ell(du, dv, 0.022, 0.026, mix(col, dark, 0.45))
    # hatching: light top band, dark bottom band, mid cross
    t.hatch(0.04, 0.05, 0.96, 0.28, mix(light, (255, 255, 255), 0.22), 6, 0.12, -0.6, 1.3)
    t.hatch(0.04, 0.70, 0.96, 0.95, sh(deep, 0.75), 9, 0.13, -0.7, 1.3)
    t.hatch(0.06, 0.36, 0.94, 0.62, sh(col, 0.80), 4, 0.10, 0.8, 1.0)
    t.wear(mix(col, light, 0.48), 5, 1.8)


def paint_rim(t, col, rng):
    """Folded rim strip: value bands along u, bright top lip, dark bottom, corrugation ticks, rust."""
    light = mix(col, (232, 240, 244), 0.44)
    dark = mix(col, (34, 42, 48), 0.50)
    deep = mix(col, (20, 26, 30), 0.68)
    rust = H("#A6512A")
    rust_d = H("#6E3520")
    bands_u(t, col, rng, light, dark)
    t.rect(0.0, 0.0, 1.0, 0.16, mix(col, light, 0.50))
    t.rect(0.0, 0.84, 1.0, 1.0, deep)
    t.line([(0.0, 0.16), (1.0, 0.16)], mix(col, light, 0.25), 1.2)
    for k in range(20):
        uu = (k + 0.5) / 20.0
        t.line([(uu, 0.18), (uu, 0.82)], mix(col, deep, 0.45), 1.6)
        t.line([(uu + 0.02, 0.18), (uu + 0.02, 0.82)], mix(col, light, 0.40), 1.2)
    t.hatch(0.04, 0.20, 0.28, 0.80, mix(light, (255, 255, 255), 0.22), 4, 0.10, -0.6, 1.2)
    t.hatch(0.68, 0.20, 0.96, 0.80, sh(deep, 0.75), 6, 0.11, -0.7, 1.3)
    t.blobs(rust, 4, 0.10, 0.58, 0.90, 0.94, 0.040)
    t.blobs(rust_d, 3, 0.12, 0.70, 0.88, 0.95, 0.030)
    t.wear(mix(col, light, 0.48), 3, 1.5)


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect, rng)
    t.vb = L.UV_BAND[name]
    if name.startswith("Plank"):
        paint_plank(t, col, rng)
    elif name == "Loose_Board":
        paint_plank(t, col, rng, loose=True)
    elif name.startswith("Bearer"):
        paint_beam(t, col, rng)
    elif name.startswith("Sheet_Rim"):
        paint_rim(t, col, rng)
    elif name.startswith("Sheet"):
        paint_sheet(t, col, rng)
    elif name.startswith("Shim"):
        paint_shim(t, col, rng)
    else:
        raise RuntimeError("no painter for " + name)


def main():
    global IMG
    rng = random.Random(0xB0A4D)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (50, 44, 38))
    rects = L.tile_rects()
    assert len(rects) == 15, len(rects)
    for name in sorted(rects):
        paint_tile(name, rects[name], rng)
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

    IMG.save(OUT, optimize=True)
    print("ATLAS_DONE", OUT, IMG.size, "tiles", len(rects), "max_y", max(r[3] for r in rects.values()))


if __name__ == "__main__":
    main()

