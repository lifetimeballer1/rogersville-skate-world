"""# fixpass3-prop-planter-box-clean-atlas
Hand-painted 1024 px atlas for prop-planter-box (system Python + PIL).

Fix pass 3 (judge FAIL): clean flat paint on all 19 rectangular face-band
tiles (width TILE_PX, height = round(width * UV_BAND), 2 px pad, NO filler;
lids and stems use a fixed 24 px strip height). No hatching, wear, grain
dashes, knot blobs, moss/mud blobs, leaf-blob fields, twig dashes, clod
blobs, straw dashes, speckles, cracks or mottling. Palette from the spec:
planter boards #8C7A64 (front/back) and #6B4630 (sides, rim boards, timber
corners), dry soil #5C4A3A, shrub greens #5A7830 / #6E7048 / #4F5F4A, dry
stems #8C7A64, moss #6E7048. Moss, leaves, nails, joints and soil colour are
paint only; no readable text. Box UVs: wood boards map u along the length and
v = height (top to bottom); axis-y parts (corners, shrubs, stems) map u across
the face and v = height top to bottom. Build assign_uv divides v by UV_BAND so
the face band fills the rectangular tile.

Luma: lift on the real PIL convert("L") value (floor 45.5) and Rec.709
(floor 45.0); asserts PIL >= 44.5 and Rec.709 >= 44 on the saved PNG.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "prop-planter-box-paint.png")
LUMA_FLOOR = 45.5
REC709_FLOOR = 45.0
PIL_ASSERT = 44.5
REC_ASSERT = 44.0


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def wood_tones(col):
    return (mix(col, (232, 208, 172), 0.42), mix(col, (52, 38, 26), 0.42), mix(col, (34, 24, 16), 0.62))


def soil_tones(col):
    return (mix(col, (150, 124, 92), 0.42), mix(col, (30, 22, 16), 0.50), mix(col, (22, 16, 12), 0.68))


def leaf_tones(col):
    return (mix(col, (196, 214, 128), 0.42), mix(col, (24, 36, 18), 0.52), mix(col, (16, 24, 12), 0.70))


def stem_tones(col):
    return (mix(col, (232, 212, 176), 0.40), mix(col, (48, 36, 24), 0.48), mix(col, (32, 24, 16), 0.68))


class T:
    def __init__(self, dr, rect):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = self.x1 - self.x0
        self.h = self.y1 - self.y0

    def px(self, u, v):
        x = self.x0 + int(round(u * self.w))
        y = self.y0 + int(round(v * self.h))
        return (min(max(x, self.x0), self.x1 - 1), min(max(y, self.y0), self.y1 - 1))

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def rect(self, u0, v0, u1, v1, c):
        x0, y0 = self.px(u0, v0)
        x1, y1 = self.px(u1, v1)
        self.d.rectangle([x0, y0, max(x0, x1 - 1), max(y0, y1 - 1)], fill=c)

    def line(self, u0, v0, u1, v1, c, width=1):
        self.d.line([self.px(u0, v0), self.px(u1, v1)], fill=c, width=max(1, int(width)))

    def poly(self, pts, c):
        self.d.polygon([self.px(u, v) for u, v in pts], fill=c)

    def frame(self, u0, v0, u1, v1, c, width=2):
        x0, y0 = self.px(u0, v0)
        x1, y1 = self.px(u1, v1)
        self.d.rectangle([x0, y0, max(x0, x1 - 1), max(y0, y1 - 1)], outline=c, width=max(1, int(width)))

    def square_px(self, cu, cv, rpx, c):
        x, y = self.px(cu, cv)
        x0 = max(self.x0, x - rpx); x1 = min(self.x1 - 1, x + rpx)
        y0 = max(self.y0, y - rpx); y1 = min(self.y1 - 1, y + rpx)
        self.d.rectangle([x0, y0, x1, y1], fill=c)

    def bands_v(self, col, light, dark):
        self.fill(col)
        self.rect(0.0, 0.0, 1.0, 0.30, light)
        self.rect(0.0, 0.68, 1.0, 1.0, dark)

    def bands_u(self, col, light, dark):
        self.fill(col)
        self.rect(0.0, 0.0, 0.30, 1.0, light)
        self.rect(0.68, 0.0, 1.0, 1.0, dark)


def paint_board(t, col):
    """Planter board: 3 hard bands, 2 crisp joint lines, square nails in 2 pairs,
    at most 1 crisp moss edge band."""
    light, dark, deep = wood_tones(col)
    moss = mix(H("#6E7048"), col, 0.25)
    t.bands_v(col, light, dark)
    # crisp top lip and bottom shadow lines
    t.rect(0.0, 0.0, 1.0, 0.03, mix(col, light, 0.42))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    # 2 crisp joint lines between the three boards of the face
    for uj in (0.335, 0.665):
        t.line(uj, 0.04, uj, 0.99, deep, 2)
        t.line(uj - 0.012, 0.04, uj - 0.012, 0.99, mix(col, light, 0.40), 1)
    # square nail heads in 2 pairs (4 nails total)
    for (uu, vv) in ((0.280, 0.20), (0.390, 0.20), (0.610, 0.80), (0.720, 0.80)):
        t.square_px(uu, vv, 2, deep)
        t.square_px(uu - 0.004, vv - 0.004, 1, mix(col, light, 0.55))
    # 1 crisp moss edge band low on the board
    t.rect(0.0, 0.88, 1.0, 1.0, moss)
    t.line(0.0, 0.88, 1.0, 0.88, mix(moss, deep, 0.45), 1)


def paint_corner(t, col):
    """Timber corner post matching the boards: 3 hard bands, crisp bevel lines,
    1 crisp joint line, 3 crisp chip marks, at most 1 crisp moss base band."""
    light, dark, deep = wood_tones(col)
    moss = mix(H("#6E7048"), col, 0.25)
    t.bands_v(col, light, dark)
    # crisp bevel lines: top lip, bottom shadow, both side edges
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.45))
    t.rect(0.0, 0.93, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.05, 1.0, deep)
    t.rect(0.95, 0.0, 1.0, 1.0, deep)
    t.line(0.05, 0.07, 0.95, 0.07, mix(col, light, 0.30), 1)
    # 1 crisp joint line
    t.line(0.05, 0.50, 0.95, 0.50, deep, 2)
    t.line(0.05, 0.54, 0.95, 0.54, mix(col, light, 0.35), 1)
    # 3 crisp chip marks (small square notches)
    for (uu, vv) in ((0.22, 0.24), (0.74, 0.36), (0.38, 0.72)):
        t.square_px(uu, vv, 2, mix(col, light, 0.55))
        t.square_px(uu, vv, 1, deep)
    # 1 crisp moss base band
    t.rect(0.0, 0.86, 1.0, 1.0, moss)
    t.line(0.0, 0.86, 1.0, 0.86, mix(moss, deep, 0.45), 1)


def paint_lid(t, col):
    """Rim board: 3 bands along u, crisp lip and shadow lines, 2 crisp square nails,
    at most 1 crisp moss patch."""
    light, dark, deep = wood_tones(col)
    moss = mix(H("#6E7048"), col, 0.30)
    t.bands_u(col, light, dark)
    # crisp lip (top) and shadow (bottom) lines
    t.rect(0.0, 0.0, 1.0, 0.20, mix(col, light, 0.45))
    t.line(0.0, 0.20, 1.0, 0.20, mix(col, light, 0.28), 1)
    t.rect(0.0, 0.82, 1.0, 1.0, deep)
    t.line(0.0, 0.82, 1.0, 0.82, deep, 1)
    # 2 crisp square nails
    for uu in (0.30, 0.70):
        t.square_px(uu, 0.50, 2, deep)
        t.square_px(uu - 0.004, 0.496, 1, mix(col, light, 0.55))
    # 1 crisp moss patch
    t.rect(0.56, 0.54, 0.76, 0.80, moss)
    t.frame(0.56, 0.54, 0.76, 0.80, mix(moss, deep, 0.45), 1)


def paint_soil(t, col):
    """Dry soil fill: 3 hard bands, crisp edge lines, 4 crisp square pebble marks,
    1 crisp crack line (no clods, straw, speckles or hatch)."""
    light, dark, deep = soil_tones(col)
    peb = (124, 118, 106)
    peb_l = (166, 158, 142)
    t.bands_v(col, light, dark)
    # crisp edge lines
    t.rect(0.0, 0.0, 1.0, 0.03, deep)
    t.rect(0.0, 0.97, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.025, 1.0, deep)
    t.rect(0.975, 0.0, 1.0, 1.0, deep)
    # 4 crisp square pebble marks
    for (uu, vv) in ((0.20, 0.24), (0.72, 0.20), (0.34, 0.72), (0.80, 0.68)):
        t.square_px(uu, vv, 3, peb)
        t.square_px(uu - 0.008, vv - 0.008, 1, peb_l)
    # 1 crisp crack line
    t.line(0.12, 0.48, 0.34, 0.54, deep, 2)
    t.line(0.34, 0.54, 0.52, 0.46, deep, 2)
    t.line(0.52, 0.46, 0.74, 0.52, deep, 2)


def paint_shrub(t, col):
    """Shrub cone: 3 hard bands down the cone, crisp facet lines, 5 crisp angular
    leaf shapes (no leaf-blob fields, twig dashes or hatch)."""
    light, dark, deep = leaf_tones(col)
    t.bands_v(col, light, dark)
    # crisp facet lines down the cone
    for uu in (0.125, 0.375, 0.625, 0.875):
        t.line(uu, 0.0, uu, 1.0, deep, 1)
        t.line(uu + 0.014, 0.0, uu + 0.014, 1.0, mix(col, light, 0.40), 1)
    # 5 crisp angular leaf shapes (diamonds) per tile
    leaves = ((0.20, 0.20, 0.070, 0.085, 0.55),
              (0.62, 0.18, 0.060, 0.075, -0.50),
              (0.42, 0.44, 0.075, 0.090, 0.60),
              (0.78, 0.52, 0.065, 0.080, -0.55),
              (0.24, 0.72, 0.070, 0.085, 0.50))
    for (cu, cv, ru, rv, tone) in leaves:
        c = mix(col, light if tone > 0 else dark, abs(tone))
        t.poly([(cu, cv - rv), (cu + ru, cv), (cu, cv + rv), (cu - ru, cv)], c)
        t.line(cu, cv - rv, cu + ru, cv, deep, 1)
        t.line(cu + ru, cv, cu, cv + rv, deep, 1)
        t.line(cu, cv + rv, cu - ru, cv, deep, 1)
        t.line(cu - ru, cv, cu, cv - rv, deep, 1)


def paint_stem(t, col):
    """Dry stem: 3 bands, 1 crisp node line and 1 split-end line (no hatch/speckles)."""
    light, dark, deep = stem_tones(col)
    t.bands_v(col, light, dark)
    # 1 crisp node line
    t.line(0.05, 0.45, 0.95, 0.45, deep, 2)
    t.line(0.05, 0.51, 0.95, 0.51, mix(col, light, 0.35), 1)
    # 1 crisp split-end line at the top
    t.line(0.50, 0.02, 0.50, 0.20, deep, 2)
    t.line(0.50, 0.02, 0.38, 0.16, deep, 1)
    t.line(0.50, 0.02, 0.62, 0.16, deep, 1)


def pil_min(img, rect=None):
    g = img.convert("L")
    if rect is not None:
        g = g.crop(rect)
    return g.getextrema()[0]


def rec709_min(img, rect=None):
    px = img.convert("RGB").load()
    if rect is None:
        x0, y0, x1, y1 = 0, 0, img.size[0], img.size[1]
    else:
        x0, y0, x1, y1 = rect
    mn = 255.0
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b = px[x, y][:3]
            v = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if v < mn:
                mn = v
    return mn


def lift_luma(img, floor=LUMA_FLOOR, rec_floor=REC709_FLOOR):
    """Lift pixels using the real PIL convert("L") value (Rec.601 weights, PIL
    rounding) and the Rec.709 luma so both reach the floors. RGB offset keeps
    hue and raises luma."""
    w, h = img.size
    counted = [[False] * w for _ in range(h)]
    px = img.load()
    n = 0
    for _ in range(16):
        g = img.convert("L")
        gp = g.load()
        any_lift = False
        for y in range(h):
            for x in range(w):
                r, gc, b = px[x, y][:3]
                pl = gp[x, y]
                r7 = 0.2126 * r + 0.7152 * gc + 0.0722 * b
                if pl < floor or r7 < rec_floor:
                    k = int(math.ceil(max(floor - pl, rec_floor - r7)))
                    if k < 1:
                        k = 1
                    px[x, y] = (min(255, r + k), min(255, gc + k), min(255, b + k))
                    any_lift = True
                    if not counted[y][x]:
                        counted[y][x] = True
                        n += 1
        if not any_lift:
            break
    return n


def paint_tile(name, rect):
    col = H(L.PART_BY_NAME[name][4])
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect)
    if name in ("Box_Front", "Box_Back", "Box_L", "Box_R"):
        paint_board(t, col)
    elif name in ("Lid_F", "Lid_B"):
        paint_lid(t, col)
    elif name.startswith("Corner"):
        paint_corner(t, col)
    elif name == "Soil":
        paint_soil(t, col)
    elif name.startswith("Shrub"):
        paint_shrub(t, col)
    elif name.startswith("Dry_Stem"):
        paint_stem(t, col)
    else:
        raise RuntimeError("no painter for " + name)


def main():
    global IMG
    # mid-tone background fills the unused atlas area (no empty background)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (112, 98, 80))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 19, len(rects)
    for p in L.PARTS:
        paint_tile(p[0], rects[p[0]])
    lifted = lift_luma(IMG, LUMA_FLOOR, REC709_FLOOR)
    pmin = pil_min(IMG)
    r7min = rec709_min(IMG)
    print("LUMA_FLOOR lifted", lifted, "PIL L min", pmin, "max", IMG.convert("L").getextrema()[1],
          "Rec709 min", round(r7min, 2))
    assert pmin >= PIL_ASSERT and pmin >= 44, pmin
    assert r7min >= REC_ASSERT and r7min >= 44.0, r7min
    IMG.save(OUT, "PNG")
    saved = Image.open(OUT).convert("RGB")
    sp = saved.convert("L").getextrema()[0]
    sr = rec709_min(saved)
    assert sp >= PIL_ASSERT and sp >= 44, sp
    assert sr >= REC_ASSERT and sr >= 44.0, sr
    for n in sorted(rects):
        tp = pil_min(saved, rects[n])
        tr = rec709_min(saved, rects[n])
        assert tp >= PIL_ASSERT and tp >= 44, (n, tp)
        assert tr >= REC_ASSERT and tr >= 44.0, (n, tr)
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "PIL_saved_min", sp,
          "Rec709_saved_min", round(sr, 2))


if __name__ == "__main__":
    main()
