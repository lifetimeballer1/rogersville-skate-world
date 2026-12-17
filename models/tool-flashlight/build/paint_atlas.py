"""Hand-painted 1024 px atlas for tool-flashlight (system Python + PIL).

7 tiles, one per part. Every tile has 3 hard value bands, hatching, edge wear
and a unique mark; olive rubber / dark polymer / grey rubber palette from the
spec hexes (#4A4E32, #5A5E3C, #2E2E2C, #6B6F6A, warm lens #D6C3A3 - paint only,
not emissive). Cylindrical tiles: u = along the part (0 = -Z front end, 1 =
+Z tail end), v = around the section (v 0.5 = top, 0/1 = bottom seam).
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

# Repo layout: <repo>/models/tool-flashlight/build/ writes ../tool-flashlight-paint.png
OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "tool-flashlight-paint.png")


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
    "Head": "head", "Lens": "lens", "Bezel": "bezel", "Body": "body",
    "Grip_Ring": "grip", "Tail_Cap": "tailcap", "Tail_Switch": "switch",
}


def paint_tile(name, rect, rng):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    style = PAINT_STYLE.get(name, "polymer")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect, rng)
    light = mix(col, (255, 246, 226), 0.34)
    dark = mix(col, (26, 20, 16), 0.42)
    deep = mix(col, (22, 16, 12), 0.62)
    cream = H("#C8B48A")
    grey = H("#6B6F6A")
    bright = H("#C8C2B4")
    rust = H("#8E3E22")
    olive = H("#5A5E3C")

    if style == "head":
        # u 0 = lens end (z -0.075), u 1 = bezel end (z -0.035)
        cyl_bands(t, col, mix(col, cream, 0.38), sh(col, 0.55), rng, 6)
        # bright olive worn ring around the middle
        t.blobs(mix(col, light, 0.35), 5, 0.30, 0.38, 0.70, 0.62, 0.05)
        # dark front rim at the lens end
        t.rect(0.0, 0.0, 0.05, 1.0, mix(col, deep, 0.45))
        t.line([(0.05, 0.0), (0.05, 1.0)], deep, 1.6)
        # two groove lines (ribbed head)
        for uu in (0.24, 0.74):
            t.line([(uu, 0.0), (uu, 1.0)], deep, 1.6)
            t.line([(uu + 0.02, 0.0), (uu + 0.02, 1.0)], mix(col, light, 0.40), 1.2)
        # stamped diamond mark (unique)
        t.poly([(0.48, 0.44), (0.51, 0.50), (0.48, 0.56), (0.45, 0.50)], deep)
        t.poly([(0.48, 0.465), (0.495, 0.50), (0.48, 0.535), (0.465, 0.50)], mix(col, cream, 0.45))
        for _ in range(5):
            u = rng.uniform(0.10, 0.82)
            v = rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.04, 0.10), v + rng.uniform(-0.02, 0.02))],
                   mix(col, cream, 0.45) if rng.random() < 0.5 else mix(col, deep, 0.5), 1.4)
        t.wear(mix(col, light, 0.4), 4, 1.8)
    elif style == "lens":
        # warm painted lens (not emissive): 3 warm value bands + rim ring + glint, no white
        warm_hi = mix(col, (250, 236, 208), 0.45)
        warm_mid = mix(col, (150, 120, 86), 0.22)
        warm_lo = mix(col, (84, 60, 42), 0.50)
        warm_deep = mix(col, (60, 42, 28), 0.66)
        t.fill(jit(warm_mid, rng, 4))
        # 3 value bands (top light, mid base, bottom dark) in warm tones
        t.rect(0.0, 0.0, 1.0, 0.34, warm_mid)
        t.poly([(0, 0.34), (1, 0.34), (1, 0.62), (0, 0.58)], warm_hi)
        t.rect(0.0, 0.78, 1.0, 1.0, warm_lo)
        t.rect(0.0, 0.62, 1.0, 0.78, mix(warm_hi, warm_mid, 0.5))
        # hatching in the light and dark bands
        t.hatch(0.06, 0.37, 0.94, 0.60, mix(warm_hi, (255, 246, 226), 0.35), 5, 0.12, -0.5, 1.4)
        t.hatch(0.04, 0.80, 0.96, 0.98, warm_deep, 7, 0.12, -0.7, 1.4)
        t.hatch(0.04, 0.02, 0.96, 0.14, warm_deep, 4, 0.12, -0.7, 1.4)
        # lens rim ring + inner ring (unique mark: concentric warm rings)
        t.ring(0.50, 0.50, 0.40, 3.0, warm_deep)
        t.ring(0.50, 0.50, 0.34, 1.6, mix(warm_lo, warm_deep, 0.5))
        t.ring(0.50, 0.50, 0.20, 1.4, mix(warm_mid, warm_lo, 0.6))
        # warm glint arc (upper-left), paint only
        t.line([(0.32, 0.36), (0.40, 0.30), (0.50, 0.28)], mix(warm_hi, (255, 244, 220), 0.45), 2.0)
        t.line([(0.36, 0.40), (0.44, 0.34)], mix(warm_hi, (255, 244, 220), 0.35), 1.4)
        # soft brown specks on the glass
        t.blobs(mix(warm_lo, (110, 80, 54), 0.4), 5, 0.2, 0.2, 0.8, 0.8, 0.03)
        t.hatch(0.28, 0.68, 0.72, 0.76, warm_deep, 4, 0.08, -0.4, 1.2)
    elif style == "bezel":
        # u 0 = z -0.068 (front), u 1 = z -0.018 (rear)
        cyl_bands(t, col, mix(col, grey, 0.50), sh(col, 0.50), rng, 4)
        # ribbed bezel: dark grooves + light ridges
        for k in range(5):
            uu = 0.16 + k * 0.17
            t.line([(uu, 0.0), (uu, 1.0)], sh(col, 0.42), 2.2)
            t.line([(uu + 0.035, 0.0), (uu + 0.035, 1.0)], mix(col, grey, 0.60), 1.3)
        # worn grey edges at both ends
        t.blobs(grey, 5, 0.0, 0.12, 0.07, 0.88, 0.035)
        t.blobs(grey, 4, 0.93, 0.12, 1.0, 0.88, 0.035)
        for _ in range(4):
            u = rng.uniform(0.10, 0.85)
            v = rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.04, 0.10), v + rng.uniform(-0.02, 0.02))], mix(grey, bright, 0.4), 1.3)
        t.wear(mix(grey, (150, 150, 142), 0.5), 4, 1.8)
    elif style == "body":
        # u 0 = z -0.045 (front), u 1 = z 0.065 (tail)
        cyl_bands(t, col, mix(col, cream, 0.40), sh(col, 0.55), rng, 6)
        # fine grip hatching over the top face mid-body
        t.hatch(0.16, 0.40, 0.60, 0.62, mix(col, deep, 0.45), 12, 0.08, 0.7, 1.1, 0.1)
        t.hatch(0.16, 0.40, 0.60, 0.62, mix(col, deep, 0.45), 12, 0.08, -0.7, 1.1, 0.1)
        # dark front band where the bezel meets the body
        t.rect(0.0, 0.0, 0.05, 1.0, mix(col, deep, 0.40))
        t.line([(0.05, 0.0), (0.05, 1.0)], deep, 1.6)
        # worn bright paint patch
        t.blobs(mix(col, light, 0.40), 5, 0.66, 0.38, 0.90, 0.62, 0.05)
        # stamped diamond mark (unique)
        t.poly([(0.80, 0.44), (0.83, 0.50), (0.80, 0.56), (0.77, 0.50)], deep)
        t.poly([(0.80, 0.465), (0.815, 0.50), (0.80, 0.535), (0.785, 0.50)], mix(col, cream, 0.45))
        for _ in range(5):
            u = rng.uniform(0.08, 0.60)
            v = rng.uniform(0.15, 0.85)
            t.line([(u, v), (u + rng.uniform(0.04, 0.10), v + rng.uniform(-0.02, 0.02))],
                   mix(col, cream, 0.45) if rng.random() < 0.5 else mix(col, deep, 0.5), 1.4)
        t.wear(mix(col, light, 0.4), 4, 1.8)
    elif style == "grip":
        # u 0 = z 0.005, u 1 = z 0.035 (rubber grip ring, ribbed around the circumference)
        cyl_bands(t, col, mix(col, grey, 0.50), sh(col, 0.50), rng, 6)
        for k in range(7):
            uu = 0.08 + k * 0.14
            t.line([(uu, 0.0), (uu, 1.0)], sh(col, 0.42), 2.4)
            t.line([(uu + 0.04, 0.0), (uu + 0.04, 1.0)], mix(col, grey, 0.62), 1.4)
        # worn grey rubber edges at both ends
        t.blobs(grey, 5, 0.0, 0.12, 0.06, 0.88, 0.035)
        t.blobs(grey, 4, 0.94, 0.12, 1.0, 0.88, 0.035)
        t.wear(mix(grey, (150, 150, 142), 0.5), 4, 1.8)
    elif style == "tailcap":
        # u 0 = z 0.055, u 1 = z 0.075 (tail cap, ribbed)
        cyl_bands(t, col, mix(col, grey, 0.50), sh(col, 0.50), rng, 4)
        for k in range(4):
            uu = 0.14 + k * 0.19
            t.line([(uu, 0.0), (uu, 1.0)], sh(col, 0.42), 2.2)
            t.line([(uu + 0.045, 0.0), (uu + 0.045, 1.0)], mix(col, grey, 0.62), 1.3)
        # bright worn tail rim (unique mark)
        t.rect(0.93, 0.0, 1.0, 1.0, mix(col, grey, 0.45))
        t.line([(0.93, 0.0), (0.93, 1.0)], deep, 1.6)
        t.blobs(grey, 4, 0.0, 0.12, 0.06, 0.88, 0.035)
        # lanyard dot
        t.ell(0.50, 0.50, 0.05, 0.07, deep)
        t.ell(0.50, 0.46, 0.025, 0.035, mix(grey, bright, 0.35))
        t.wear(mix(grey, (150, 150, 142), 0.5), 3, 1.6)
    elif style == "switch":
        # u 0 = z 0.055 (base), u 1 = z 0.075 (free end) - grey rubber switch button
        cyl_bands(t, col, mix(col, bright, 0.50), sh(col, 0.50), rng, 4)
        # crosshatch grip knurl (unique mark)
        t.hatch(0.16, 0.20, 0.84, 0.80, mix(col, bright, 0.45), 10, 0.09, 0.75, 1.1, 0.08)
        t.hatch(0.16, 0.20, 0.84, 0.80, sh(col, 0.50), 10, 0.09, -0.75, 1.1, 0.08)
        # dark base band at the tail cap, bright free end
        t.rect(0.0, 0.0, 0.12, 1.0, sh(col, 0.55))
        t.line([(0.12, 0.0), (0.12, 1.0)], deep, 1.5)
        t.rect(0.88, 0.0, 1.0, 1.0, mix(col, bright, 0.35))
        t.line([(0.88, 0.0), (0.88, 1.0)], deep, 1.5)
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
