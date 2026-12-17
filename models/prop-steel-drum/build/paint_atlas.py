"""Hand-painted 1024 px atlas for prop-steel-drum (system Python + PIL).

11 tiles: body 384 px, lid 256 px, label plate 192 px, rims and hoops 128 px,
bung cap and handles 96 px. Every tile gets 3 hard value bands, hatching and
edge wear. Palette from the spec: wet asphalt #3A4448 drum body, steel
#56606A rims/lid/handles, #6B6F6A hoops, #2E2E2C bung cap, #8A9B8B blank
label plate, rust #A6512A / #B15E3A paint. Box UVs: side faces map u across
the projection and v top (0) to bottom (1); caps map u = x, v = z.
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
                   "prop-steel-drum-paint.png")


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

    def ring(self, cu, cv, r, w_px, c):
        x, y = self.P(cu, cv)
        rx, ry = r * self.w, r * self.w
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=c, width=max(1, int(round(w_px * self.k))))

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




def lift_luma(img, floor=40):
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

RUST = (166, 81, 42)
RUST_L = (177, 94, 58)
RUST_D = (110, 53, 32)


def paint_body(t, col, rng):
    """Drum body: blue-grey shell, cylinder shading, hoop shadows, rust drips."""
    light = mix(col, (196, 214, 216), 0.42)
    dark = mix(col, (14, 20, 24), 0.50)
    deep = mix(col, (10, 14, 18), 0.68)
    t.fill(jit(col, rng, 5))
    # 3 hard value bands stacked along v (top light, base mid, bottom dark)
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], mix(col, light, 0.35))
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # cylinder form: vertical light band left of centre, deep shade at both edges and right
    t.poly([(0.33, 0), (0.45, 0), (0.47, 1), (0.35, 1)], light)
    t.poly([(0.72, 0), (1, 0), (1, 1), (0.70, 1)], deep)
    t.poly([(0, 0), (0.07, 0), (0.07, 1), (0, 1)], mix(col, deep, 0.62))
    t.poly([(0.94, 0), (1, 0), (1, 1), (0.94, 1)], deep)
    # body streaks
    for _ in range(12):
        u = rng.uniform(0.06, 0.95)
        v0 = rng.uniform(0.0, 0.62)
        ln = rng.uniform(0.18, 0.45)
        c = mix(col, light if rng.random() < 0.4 else dark, rng.uniform(0.2, 0.45))
        t.line([(u, v0), (u + rng.uniform(-0.02, 0.02), v0 + ln)], c, rng.uniform(1.0, 2.2))
    # hoop contact shadows below each hoop + light lip above (v = (0.82 - y) / 0.80)
    for yy in (0.25, 0.42, 0.59):
        vc = (0.82 - yy) / 0.80
        t.rect(0.0, vc + 0.030, 1.0, vc + 0.062, mix(col, dark, 0.58))
        t.rect(0.0, vc - 0.045, 1.0, vc - 0.028, mix(col, light, 0.40))
        for _ in range(6):
            u = rng.uniform(0.08, 0.92)
            t.line([(u, vc + 0.030), (u + rng.uniform(-0.015, 0.015), vc + rng.uniform(0.09, 0.26))],
                   RUST if rng.random() < 0.6 else RUST_D, rng.uniform(1.4, 2.8))
    # rust creeping from the top rim and pooling at the foot
    for _ in range(6):
        u = rng.uniform(0.08, 0.92)
        t.line([(u, 0.03), (u + rng.uniform(-0.02, 0.02), rng.uniform(0.12, 0.30))],
               RUST_L if rng.random() < 0.4 else RUST, rng.uniform(1.6, 3.0))
    t.blobs(RUST, 7, 0.08, 0.82, 0.92, 0.96, 0.040)
    t.blobs(RUST_D, 5, 0.10, 0.86, 0.90, 0.97, 0.028)
    # dents: dark crescent + light lip
    for (du, dv, r) in ((0.24, 0.42, 0.045), (0.63, 0.62, 0.055), (0.78, 0.22, 0.040)):
        t.ring(du, dv, r, 2.4, deep)
        t.ring(du - 0.010, dv - 0.012, r, 1.3, mix(col, light, 0.45))
    # scratches in the light band
    for _ in range(5):
        u = rng.uniform(0.34, 0.44)
        v = rng.uniform(0.12, 0.82)
        t.line([(u, v), (u + rng.uniform(0.04, 0.09), v + rng.uniform(-0.05, 0.05))],
               mix(light, (255, 255, 255), 0.35), 1.2)
    # hatching: light band, dark right band, mid cross
    t.hatch(0.34, 0.08, 0.46, 0.92, mix(light, (255, 255, 255), 0.20), 7, 0.10, -0.8, 1.2)
    t.hatch(0.72, 0.05, 0.98, 0.94, sh(deep, 0.75), 10, 0.12, -0.7, 1.3)
    t.hatch(0.50, 0.12, 0.68, 0.88, sh(col, 0.82), 4, 0.10, 0.75, 1.0)
    t.wear(mix(col, light, 0.45), 5, 1.8)
    t.rect(0.0, 0.0, 1.0, 0.018, mix(col, light, 0.55))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)


def paint_band(t, col, rng, rust_amt=0.5):
    """Rim / hoop band: value bands along u, rolled lip top and bottom, rust drips."""
    light = mix(col, (210, 224, 226), 0.42)
    dark = mix(col, (16, 20, 24), 0.50)
    deep = mix(col, (10, 14, 18), 0.68)
    t.fill(jit(col, rng, 5))
    t.poly([(0, 0), (0.30, 0), (0.34, 1), (0, 1)], light)
    t.poly([(0.66, 0), (1, 0), (1, 1), (0.62, 1)], dark)
    t.poly([(0.82, 0), (1, 0), (1, 1), (0.80, 1)], deep)
    # rolled lip: bright top edge, dark bottom edge
    t.rect(0.0, 0.0, 1.0, 0.14, mix(col, light, 0.50))
    t.rect(0.0, 0.86, 1.0, 1.0, deep)
    t.line([(0.0, 0.14), (1.0, 0.14)], mix(col, light, 0.20), 1.2)
    t.line([(0.0, 0.86), (1.0, 0.86)], dark, 1.4)
    t.hatch(0.05, 0.16, 0.28, 0.84, mix(light, (255, 255, 255), 0.20), 5, 0.10, -0.6, 1.2)
    t.hatch(0.68, 0.16, 0.98, 0.84, sh(deep, 0.75), 7, 0.11, -0.7, 1.3)
    for _ in range(int(4 + 8 * rust_amt)):
        u = rng.uniform(0.08, 0.92)
        v = rng.uniform(0.55, 0.95)
        t.line([(u, v), (u + rng.uniform(-0.02, 0.02), v - rng.uniform(0.15, 0.45))],
               RUST if rng.random() < 0.6 else RUST_D, rng.uniform(1.4, 2.6))
    t.blobs(mix(RUST, col, 0.35), 4 + int(3 * rust_amt), 0.08, 0.60, 0.92, 0.96, 0.035)
    t.wear(mix(col, light, 0.45), 3, 1.5)


def paint_lid(t, col, rng):
    """Lid top view: rolled rim ring, recessed centre, dents, rust at the seam."""
    light = mix(col, (212, 226, 228), 0.42)
    dark = mix(col, (16, 20, 24), 0.50)
    deep = mix(col, (10, 14, 18), 0.68)
    t.fill(jit(col, rng, 5))
    # 3 hard value bands across v: light top, base mid, dark bottom
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    # rolled outer rim ring + inner pressed ring
    t.ring(0.50, 0.50, 0.455, 2.6, deep)
    t.ring(0.50, 0.50, 0.435, 1.6, mix(col, light, 0.45))
    t.ring(0.50, 0.50, 0.335, 2.2, mix(col, deep, 0.55))
    t.ring(0.50, 0.50, 0.325, 1.4, mix(col, light, 0.35))
    # centre recess: slightly darker disc + light lip
    t.ell(0.50, 0.50, 0.30, 0.30, mix(col, dark, 0.25))
    t.ring(0.50, 0.50, 0.30, 1.8, mix(col, light, 0.25))
    # dents: dark crescent + light lip
    for (du, dv, r) in ((0.36, 0.34, 0.085), (0.64, 0.60, 0.10), (0.58, 0.36, 0.065), (0.38, 0.66, 0.07)):
        t.ring(du, dv, r, 2.4, deep)
        t.ring(du - 0.015, dv - 0.018, r, 1.3, mix(col, light, 0.42))
    # hatching: light wedge, dark wedge, rim ring, mid cross
    t.hatch(0.08, 0.05, 0.92, 0.24, mix(light, (255, 255, 255), 0.20), 5, 0.11, -0.5, 1.2)
    t.hatch(0.08, 0.74, 0.92, 0.95, sh(dark, 0.72), 8, 0.12, -0.7, 1.3)
    t.hatch(0.14, 0.40, 0.86, 0.60, sh(col, 0.82), 3, 0.09, 0.75, 1.0)
    t.hatch(0.10, 0.16, 0.28, 0.36, sh(deep, 0.8), 4, 0.10, -0.6, 1.2)
    # rust creeping in from the rim and seam blobs
    t.blobs(mix(RUST, col, 0.35), 8, 0.10, 0.12, 0.90, 0.90, 0.032)
    for _ in range(6):
        ang = rng.uniform(0.0, 2 * math.pi)
        u = 0.5 + 0.44 * math.cos(ang)
        v = 0.5 + 0.44 * math.sin(ang)
        t.ell(u, v, 0.030, 0.022, RUST_D)
        t.ell(u - 0.006, v - 0.006, 0.012, 0.010, RUST_L)
    t.wear(mix(col, light, 0.45), 4, 1.6)


def paint_bung(t, col, rng):
    """Bung cap top view: dark oct cap, recessed socket, blank square drive slot."""
    light = mix(col, (170, 176, 170), 0.42)
    dark = mix(col, (32, 32, 30), 0.50)
    deep = (34, 34, 32)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.28), (0, 0.34)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    t.ring(0.50, 0.50, 0.335, 2.4, deep)
    t.ring(0.50, 0.50, 0.31, 1.4, mix(col, light, 0.5))
    t.ell(0.50, 0.50, 0.21, 0.21, mix(col, deep, 0.5))
    t.rect(0.40, 0.44, 0.60, 0.56, deep)
    t.line([(0.40, 0.44), (0.60, 0.44)], mix(col, light, 0.35), 1.2)
    t.hatch(0.06, 0.06, 0.94, 0.26, mix(light, (255, 255, 255), 0.20), 4, 0.10, -0.6, 1.2)
    t.hatch(0.06, 0.72, 0.94, 0.94, sh(dark, 0.75), 5, 0.10, -0.7, 1.2)
    t.blobs(mix(RUST, col, 0.3), 3, 0.12, 0.62, 0.88, 0.92, 0.04)
    t.wear(mix(col, light, 0.4), 3, 1.4)


def paint_label(t, col, rng):
    """Blank label plate: sage plate, pale blank label with blank bars, rivets, rust."""
    light = mix(col, (236, 238, 222), 0.45)
    dark = mix(col, (46, 58, 54), 0.45)
    deep = mix(col, (28, 36, 34), 0.66)
    paper = mix(col, (232, 224, 200), 0.55)
    paper_d = mix(col, (176, 170, 148), 0.45)
    steel = H("#56606A")
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (1, 0), (1, 0.26), (0, 0.32)], light)
    t.poly([(0, 0.68), (1, 0.62), (1, 1), (0, 1)], dark)
    t.frame(0.05, 0.05, 0.95, 0.95, deep, 2.2)
    t.frame(0.08, 0.08, 0.92, 0.92, mix(col, light, 0.35), 1.2)
    # pale blank label with blank border and blank bars (no characters)
    t.rect(0.16, 0.16, 0.84, 0.84, paper)
    t.frame(0.16, 0.16, 0.84, 0.84, paper_d, 1.8)
    t.frame(0.21, 0.21, 0.79, 0.79, mix(paper_d, deep, 0.35), 1.4)
    t.rect(0.28, 0.30, 0.72, 0.38, mix(paper, paper_d, 0.55))
    t.rect(0.28, 0.46, 0.58, 0.52, mix(paper, paper_d, 0.55))
    t.rect(0.28, 0.60, 0.66, 0.70, mix(paper, paper_d, 0.70))
    # wear breaks the label: scratches, rust drips from the top edge, dirt at the foot
    t.blobs(mix(paper, col, 0.55), 5, 0.18, 0.18, 0.82, 0.82, 0.028)
    t.hatch(0.20, 0.22, 0.80, 0.52, mix(paper, (255, 248, 226), 0.35), 5, 0.10, -0.5, 1.2)
    t.hatch(0.10, 0.72, 0.90, 0.92, sh(dark, 0.72), 6, 0.10, -0.7, 1.3)
    for uu in (0.26, 0.48, 0.72):
        t.line([(uu, 0.06), (uu + rng.uniform(-0.02, 0.02), 0.26)],
               RUST if rng.random() < 0.5 else RUST_D, 2.0)
    t.blobs(mix(RUST, col, 0.3), 4, 0.10, 0.78, 0.90, 0.94, 0.03)
    for (cu, cv) in ((0.11, 0.11), (0.89, 0.11), (0.11, 0.89), (0.89, 0.89)):
        t.ell(cu, cv, 0.036, 0.050, deep)
        t.ell(cu, cv, 0.024, 0.034, mix(steel, light, 0.45))
        t.ell(cu - 0.006, cv - 0.008, 0.010, 0.014, mix(steel, (255, 255, 255), 0.5))
    t.wear(mix(col, light, 0.45), 3, 1.6)


def paint_handle(t, col, rng):
    """Lid handle strap: value bands along u, bright top lip, riveted tabs at the ends."""
    light = mix(col, (214, 226, 228), 0.42)
    dark = mix(col, (16, 20, 24), 0.50)
    deep = mix(col, (10, 14, 18), 0.68)
    cream = (205, 212, 208)
    t.fill(jit(col, rng, 4))
    t.poly([(0, 0), (0.30, 0), (0.34, 1), (0, 1)], light)
    t.poly([(0.66, 0), (1, 0), (1, 1), (0.62, 1)], dark)
    t.rect(0.0, 0.0, 1.0, 0.16, mix(col, light, 0.48))
    t.rect(0.0, 0.84, 1.0, 1.0, deep)
    t.line([(0.0, 0.16), (1.0, 0.16)], mix(col, light, 0.25), 1.2)
    t.line([(0.0, 0.84), (1.0, 0.84)], dark, 1.3)
    for uu in (0.10, 0.90):
        t.rect(uu - 0.055, 0.20, uu + 0.055, 0.80, mix(col, light, 0.24))
        t.frame(uu - 0.055, 0.20, uu + 0.055, 0.80, deep, 1.6)
        t.ell(uu, 0.50, 0.028, 0.10, deep)
        t.ell(uu - 0.006, 0.48, 0.014, 0.05, cream)
    t.hatch(0.18, 0.24, 0.46, 0.78, mix(light, (255, 255, 255), 0.20), 4, 0.10, -0.6, 1.2)
    t.hatch(0.68, 0.20, 0.82, 0.80, sh(deep, 0.75), 4, 0.10, -0.7, 1.2)
    t.blobs(mix(RUST, col, 0.32), 4, 0.22, 0.70, 0.80, 0.90, 0.035)
    t.wear(mix(col, light, 0.45), 3, 1.4)


def paint_tile(name, rect, rng):
    col = H(L.PART_BY_NAME[name][4])
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    t.vb = L.UV_BAND[name]
    if name == "Drum_Body":
        paint_body(t, col, rng)
    elif name == "Lid":
        paint_lid(t, col, rng)
    elif name == "Bung_Cap":
        paint_bung(t, col, rng)
    elif name == "Label_Plate":
        paint_label(t, col, rng)
    elif name.startswith("Lid_Handle"):
        paint_handle(t, col, rng)
    else:
        paint_band(t, col, rng, 0.6 if name.startswith("Hoop") else 0.4)


def main():
    global IMG
    rng = random.Random(0xD2A3)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (58, 68, 72))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 11, len(rects)
    for p in L.PARTS:
        paint_tile(p[0], rects[p[0]], random.Random(rng.randrange(1 << 30)))
    for _p in L.PARTS:
        _fb = L.UV_BAND[_p[0]]
        if _fb < 0.999:
            _filler(IMG, rects[_p[0]], _fb, H(_p[4]), _p[0])
    _lifted = lift_luma(IMG, 40)
    _px = IMG.load()
    _minl = min(0.299 * _px[_x, _y][0] + 0.587 * _px[_x, _y][1] + 0.114 * _px[_x, _y][2]
                for _x in range(L.ATLAS) for _y in range(L.ATLAS))
    print("LUMA_FLOOR lifted", _lifted, "min luma", round(_minl, 2))
    assert _minl >= 36.0, _minl

    IMG.save(OUT, "PNG")
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles")


if __name__ == "__main__":
    main()
