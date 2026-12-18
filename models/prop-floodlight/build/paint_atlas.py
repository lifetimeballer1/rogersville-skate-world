"""Hand-painted 1024 px atlas for prop-floodlight (system Python + PIL).

Fix pass 3: clean atlas, no hatching/blobs/wear. 21 rectangular face-band tiles
(one per part, width TILE_PX, height = width * UV_BAND, 2 px pad, no filler).
Every tile has 3 hard value bands and crisp seams/detail. Palette from the spec
hexes (lifted for the dark parts): wet asphalt #4C5A60 (base, gussets, collar,
cap, yokes, visors), steel #56606A (bolts, lower mast, conduit box), upper mast
#7F8580, weathered wood #8C7A64 with two crisp rust #A6512A patches on the lamp
cases, cable #4B4D4B, warm lens #F5D9A0 paint only (not emissive). Wrapped
tiles (masts, collar, cable): u along the axis 0..1, v around the section once.
Box tiles: fit band with v normalized by layout.UV_BAND, so the main face fills
the tile. Luma floor 46.0, PIL convert("L") min >= 44 (target 46) on every atlas pixel.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "prop-floodlight-paint.png")

CREAM = (255, 246, 226)
RUST = (166, 81, 42)


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def sh(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


class T:
    def __init__(self, dr, rect):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = float(self.x1 - self.x0)
        self.h = float(self.y1 - self.y0)
        self.k = self.w / 100.0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=1.4):
        px = []
        for u, v in pts:
            x = min(max(self.x0 + u * self.w, self.x0), self.x1 - 1)
            y = min(max(self.y0 + v * self.h, self.y0), self.y1 - 1)
            px.append((x, y))
        self.d.line(px, fill=c, width=max(1, int(round(w * self.k))))

    def rect(self, u0, v0, u1, v1, c):
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def frame(self, u0, v0, u1, v1, c, w=1.6):
        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], c, w)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.h, x + ru * self.w, y + rv * self.h], fill=c)

    def ring(self, cu, cv, r, w_px, c):
        x, y = self.P(cu, cv)
        rx, ry = r * self.w, r * self.h
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=c, width=max(1, int(round(w_px * self.k))))


def lift_luma(img, floor=44.5):
    """Hard gate: every atlas pixel has luma >= floor. Lifts dark pixels by an
    equal RGB offset so hue is kept and luma rises by that offset."""
    px = img.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < floor:
                k = int(math.ceil(floor - lum))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def tones(ch):
    return ch, mix(ch, CREAM, 0.36), mix(ch, (26, 20, 16), 0.38), mix(ch, (22, 16, 12), 0.62)


def box_bands(t, col):
    base, light, dark, deep = tones(col)
    t.fill(base)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.line([(0.0, 0.30), (1.0, 0.30)], deep, 1.6)
    t.line([(0.0, 0.70), (1.0, 0.70)], deep, 1.6)
    return base, light, dark, deep


def cyl_bands(t, col, light_t=0.42):
    base = col
    light = mix(col, CREAM, light_t)
    dark = mix(col, (26, 20, 16), 0.38)
    deep = mix(col, (22, 16, 12), 0.62)
    t.fill(base)
    t.rect(0.0, 0.36, 1.0, 0.64, light)
    t.rect(0.0, 0.0, 1.0, 0.14, dark)
    t.rect(0.0, 0.86, 1.0, 1.0, dark)
    t.line([(0.0, 0.14), (1.0, 0.14)], deep, 1.4)
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.4)
    return base, light, dark, deep


def bolt(t, u, v, r, light, deep, steel):
    t.ell(u, v, r, r, deep)
    t.ell(u, v, r * 0.74, r * 0.74, light)
    t.ell(u, v, r * 0.36, r * 0.36, steel)


def paint_tile(name, rect):
    p = L.PART_BY_NAME[name]
    col = H(p[4])
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect)
    cream = H("#E8DFC8")
    sage = H("#8A9B8B")
    steel = H("#6F7C88")
    rust = RUST

    if name == "Base_Plate":
        base, light, dark, deep = box_bands(t, col)
        t.frame(0.03, 0.03, 0.97, 0.97, deep, 2.4)
        t.frame(0.065, 0.065, 0.935, 0.935, mix(col, light, 0.45), 1.2)
        for (cu, cv) in ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)):
            t.ell(cu, cv, 0.066, 0.066, deep)
            t.ell(cu, cv, 0.046, 0.046, steel)
            t.ring(cu, cv, 0.038, 2.0, mix(steel, light, 0.55))
            t.ell(cu - 0.010, cv - 0.010, 0.012, 0.012, mix(cream, col, 0.35))
    elif name.startswith("Base_Bolt"):
        base, light, dark, deep = box_bands(t, col)
        t.frame(0.08, 0.08, 0.92, 0.92, deep, 2.2)
        t.ell(0.50, 0.50, 0.30, 0.30, mix(col, light, 0.38))
        t.ring(0.50, 0.50, 0.28, 2.2, deep)
        t.ring(0.50, 0.50, 0.17, 1.6, mix(col, light, 0.62))
        t.ell(0.50, 0.50, 0.085, 0.085, deep)
        t.ell(0.44, 0.44, 0.035, 0.035, mix(cream, col, 0.25))
    elif name.startswith("Gusset"):
        base, light, dark, deep = box_bands(t, col)
        for u in (0.30, 0.50, 0.70):
            t.line([(u, 0.04), (u, 0.96)], deep, 2.2)
            t.line([(u + 0.032, 0.04), (u + 0.032, 0.96)], mix(col, light, 0.42), 1.2)
        for v in (0.12, 0.26, 0.40, 0.54, 0.68, 0.82):
            t.ell(0.10, v, 0.030, 0.026, deep)
            t.ell(0.10, v - 0.006, 0.016, 0.014, mix(col, cream, 0.55))
            t.ell(0.90, v, 0.030, 0.026, deep)
            t.ell(0.90, v - 0.006, 0.016, 0.014, mix(col, cream, 0.55))
    elif name == "Mast_Lower":
        base, light, dark, deep = cyl_bands(t, col, 0.36)
        for uu, ww in ((0.03, 2.2), (0.50, 1.8), (0.965, 2.4)):
            t.line([(uu, 0.0), (uu, 1.0)], deep, ww)
            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(col, light, 0.42), 1.2)
        t.frame(0.18, 0.40, 0.30, 0.60, deep, 1.8)
        t.rect(0.192, 0.422, 0.288, 0.578, mix(col, light, 0.26))
        t.ring(0.24, 0.50, 0.022, 1.6, deep)
        t.ell(0.24, 0.50, 0.010, 0.010, mix(col, light, 0.55))
        for uu in (0.11, 0.27, 0.43, 0.59, 0.75, 0.91):
            t.ell(uu, 0.28, 0.016, 0.028, mix(col, light, 0.45))
            t.ell(uu, 0.72, 0.016, 0.028, deep)
    elif name == "Mast_Upper":
        base, light, dark, deep = cyl_bands(t, col, 0.44)
        for uu in (0.04, 0.30, 0.62, 0.96):
            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.0)
            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(col, cream, 0.36), 1.2)
        for uu in (0.20, 0.52, 0.82):
            t.rect(uu, 0.42, uu + 0.050, 0.58, dark)
            t.rect(uu + 0.008, 0.44, uu + 0.020, 0.56, mix(col, light, 0.34))
            t.ring(uu + 0.034, 0.50, 0.020, 1.6, deep)
            t.ell(uu + 0.034, 0.50, 0.009, 0.009, mix(col, light, 0.55))
    elif name == "Mast_Collar":
        base, light, dark, deep = cyl_bands(t, col, 0.38)
        for uu in (0.16, 0.80):
            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.4)
            t.line([(uu + 0.035, 0.0), (uu + 0.035, 1.0)], mix(col, light, 0.46), 1.4)
        t.rect(0.04, 0.20, 0.96, 0.24, mix(col, light, 0.45))
        t.rect(0.04, 0.76, 0.96, 0.80, mix(col, light, 0.45))
        for vv in (0.22, 0.50, 0.78):
            t.ring(0.48, vv, 0.030, 1.8, deep)
            t.ell(0.48, vv, 0.016, 0.016, mix(col, light, 0.52))
    elif name == "Mast_Cap":
        base, light, dark, deep = box_bands(t, col)
        t.poly([(0.0, 0.0), (1.0, 0.0), (0.78, 0.30), (0.22, 0.30)], mix(col, light, 0.50))
        t.rect(0.0, 0.30, 1.0, 0.38, deep)
        t.line([(0.22, 0.30), (0.0, 0.0)], mix(col, light, 0.62), 1.6)
        t.line([(0.78, 0.30), (1.0, 0.0)], mix(col, light, 0.62), 1.6)
        t.line([(0.0, 0.38), (1.0, 0.38)], mix(col, light, 0.38), 1.2)
    elif name == "Yoke_Bar":
        base, light, dark, deep = box_bands(t, col)
        for uu in (0.05, 0.90):
            t.rect(uu, 0.0, uu + 0.05, 1.0, deep)
            t.line([(uu + 0.05, 0.0), (uu + 0.05, 1.0)], mix(col, light, 0.42), 1.4)
            t.line([(uu + 0.012, 0.0), (uu + 0.012, 1.0)], mix(col, light, 0.28), 1.0)
        for uu in (0.28, 0.68):
            t.ell(uu, 0.50, 0.028, 0.16, deep)
            t.ell(uu, 0.50, 0.018, 0.11, mix(col, cream, 0.45))
    elif name == "Yoke_Neck":
        base, light, dark, deep = box_bands(t, col)
        t.rect(0.0, 0.10, 1.0, 0.18, deep)
        t.rect(0.0, 0.82, 1.0, 0.90, deep)
        t.rect(0.0, 0.18, 1.0, 0.22, mix(col, light, 0.42))
        t.rect(0.0, 0.78, 1.0, 0.82, mix(col, light, 0.42))
        for vv in (0.34, 0.50, 0.66):
            bolt(t, 0.28, vv, 0.055, mix(col, light, 0.38), deep, steel)
            bolt(t, 0.72, vv, 0.055, mix(col, light, 0.38), deep, steel)
    elif name.startswith("Lamp_Case"):
        base, light, dark, deep = box_bands(t, col)
        t.frame(0.05, 0.06, 0.95, 0.94, deep, 2.4)
        t.frame(0.09, 0.10, 0.91, 0.90, mix(col, light, 0.36), 1.2)
        for k in range(4):
            vv = 0.15 + k * 0.075
            t.rect(0.18, vv, 0.82, vv + 0.038, deep)
            t.rect(0.18, vv + 0.038, 0.82, vv + 0.050, mix(col, light, 0.34))
        t.rect(0.16, 0.78, 0.34, 0.86, rust)
        t.rect(0.66, 0.78, 0.84, 0.86, rust)
        t.line([(0.16, 0.86), (0.34, 0.86)], mix(rust, (60, 30, 16), 0.55), 1.4)
        t.line([(0.66, 0.86), (0.84, 0.86)], mix(rust, (60, 30, 16), 0.55), 1.4)
        for (cu, cv) in ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)):
            t.ell(cu, cv, 0.032, 0.046, deep)
            t.ell(cu, cv, 0.020, 0.030, mix(steel, light, 0.30))
            t.ell(cu - 0.006, cv - 0.008, 0.008, 0.012, mix(cream, col, 0.35))
    elif name.startswith("Lamp_Lens"):
        warm_hi = mix(col, (252, 240, 214), 0.45)
        warm_mid = mix(col, (178, 146, 104), 0.26)
        warm_lo = mix(col, (104, 78, 54), 0.46)
        deep = mix(col, (56, 40, 28), 0.70)
        t.fill(warm_mid)
        t.rect(0.0, 0.0, 1.0, 0.26, warm_hi)
        t.rect(0.0, 0.26, 1.0, 0.72, warm_mid)
        t.rect(0.0, 0.72, 1.0, 1.0, warm_lo)
        t.frame(0.06, 0.08, 0.94, 0.92, deep, 2.6)
        t.frame(0.10, 0.13, 0.90, 0.87, mix(warm_lo, warm_hi, 0.35), 1.4)
        t.line([(0.22, 0.34), (0.42, 0.22)], mix(warm_hi, (255, 250, 236), 0.55), 2.2)
        t.line([(0.26, 0.40), (0.38, 0.32)], mix(warm_hi, (255, 250, 236), 0.45), 1.5)
    elif name.startswith("Lamp_Visor"):
        base, light, dark, deep = box_bands(t, col)
        t.rect(0.0, 0.0, 1.0, 0.08, light)
        t.rect(0.0, 0.62, 1.0, 0.72, mix(col, sage, 0.38))
        t.rect(0.0, 0.92, 1.0, 1.0, deep)
        t.line([(0.0, 0.92), (1.0, 0.92)], mix(col, light, 0.50), 1.6)
        t.rect(0.0, 0.0, 0.06, 1.0, deep)
        t.line([(0.06, 0.0), (0.06, 1.0)], mix(col, light, 0.40), 1.4)
    elif name == "Cable":
        base, light, dark, deep = cyl_bands(t, col, 0.40)
        for uu in (0.05, 0.34, 0.66, 0.95):
            t.line([(uu, 0.0), (uu, 1.0)], deep, 2.2)
            t.line([(uu + 0.014, 0.0), (uu + 0.014, 1.0)], mix(col, light, 0.46), 1.2)
    elif name == "Conduit_Box":
        base, light, dark, deep = box_bands(t, col)
        t.frame(0.08, 0.10, 0.92, 0.90, deep, 2.4)
        t.rect(0.13, 0.17, 0.87, 0.83, mix(col, light, 0.22))
        t.frame(0.13, 0.17, 0.87, 0.83, mix(col, deep, 0.35), 1.2)
        for vv in (0.26, 0.74):
            t.rect(0.04, vv - 0.07, 0.12, vv + 0.07, mix(col, light, 0.38))
            t.line([(0.08, vv - 0.07), (0.08, vv + 0.07)], deep, 1.4)
        for (cu, cv) in ((0.20, 0.25), (0.80, 0.25), (0.20, 0.75), (0.80, 0.75)):
            bolt(t, cu, cv, 0.045, mix(col, light, 0.42), deep, steel)
        t.rect(0.42, 0.40, 0.58, 0.60, mix(col, light, 0.16))
        t.frame(0.42, 0.40, 0.58, 0.60, deep, 1.4)
    else:
        base, light, dark, deep = box_bands(t, col)
        t.frame(0.06, 0.06, 0.94, 0.94, deep, 2.0)


def main():
    global IMG
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (72, 82, 88))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 21, len(rects)
    for p in L.PARTS:
        paint_tile(p[0], rects[p[0]])
    lifted = lift_luma(IMG, 46.0)
    pil_min = IMG.convert("L").getextrema()[0]
    px = IMG.load()
    minl = min(0.299 * px[x, y][0] + 0.587 * px[x, y][1] + 0.114 * px[x, y][2]
               for x in range(L.ATLAS) for y in range(L.ATLAS))
    print("LUMA_FLOOR lifted", lifted, "PIL min", pil_min, "Rec601 min", round(minl, 2))
    assert pil_min >= 44, pil_min
    assert minl >= 44.0, minl
    IMG.save(OUT, "PNG")
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "max_y",
          max(v[3] for v in rects.values()), "tile_area",
          sum((v[2] - v[0]) * (v[3] - v[1]) for v in rects.values()))


if __name__ == "__main__":
    main()
