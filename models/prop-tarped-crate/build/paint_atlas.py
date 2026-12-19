"""# fixpass3-prop-tarped-crate-clean-atlas
Hand-painted 1024 px atlas for prop-tarped-crate (system Python + PIL).

Fix pass 3 (judge FAIL): clean flat paint on all 15 rectangular face-band
tiles (height = round(width * UV_BAND), 2 px pad, NO filler). No hatch marks,
wear, scratches, mud blobs, fibre dashes or round nail blobs. Palette from the
spec: tarp sage/olive #6E7048 and #5A5E3C, rope #B59E78, crate weathered wood
#8C7A64 and battens #6B4630; blank parts only, no readable text.
Luma: lift on the real PIL convert("L") value (floor 45.5); asserted PIL >=
44.5 and Rec.709 >= 44 on the saved PNG.
UV: box parts fit the face band v 0..UV_BAND; build assign_uv divides v by
UV_BAND so the band fills the rectangular tile.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "prop-tarped-crate-paint.png")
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


def tarp_tones(col):
    return (mix(col, (206, 204, 150), 0.45), mix(col, (36, 40, 24), 0.48), mix(col, (24, 28, 16), 0.66))


def rope_tones(col):
    return (mix(col, (255, 240, 210), 0.46), mix(col, (70, 54, 36), 0.48), mix(col, (46, 34, 22), 0.66))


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

    def frame(self, u0, v0, u1, v1, c, width=2):
        x0, y0 = self.px(u0, v0)
        x1, y1 = self.px(u1, v1)
        self.d.rectangle([x0, y0, max(x0, x1 - 1), max(y0, y1 - 1)], outline=c, width=max(1, int(width)))

    def square_px(self, cu, cv, rpx, c):
        x, y = self.px(cu, cv)
        x0 = max(self.x0, x - rpx); x1 = min(self.x1 - 1, x + rpx)
        y0 = max(self.y0, y - rpx); y1 = min(self.y1 - 1, y + rpx)
        self.d.rectangle([x0, y0, x1, y1], fill=c)

    def dot_px(self, cu, cv, rpx, c):
        x, y = self.px(cu, cv)
        self.d.ellipse([x - rpx, y - rpx, x + rpx, y + rpx], fill=c)

    def bands_v(self, col, light, dark):
        self.fill(col)
        self.rect(0.0, 0.0, 1.0, 0.30, light)
        self.rect(0.0, 0.68, 1.0, 1.0, dark)

    def bands_u(self, col, light, dark):
        self.fill(col)
        self.rect(0.0, 0.0, 0.30, 1.0, light)
        self.rect(0.68, 0.0, 1.0, 1.0, dark)


def seg(t, u0, v0, u1, v1, c, w=1):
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
    t.line(u0 + t0 * du, v0 + t0 * dv, u0 + t1 * du, v0 + t1 * dv, c, w)


def paint_wood(t, col):
    """Crate body: 3 crisp plank bands, 2 clean plank seams, 6 square nail heads, one blank panel."""
    light, dark, deep = wood_tones(col)
    panel = mix(col, (222, 208, 180), 0.58)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 1.0 / 3.0, light)
    t.rect(0.0, 2.0 / 3.0, 1.0, 1.0, dark)
    t.line(0.0, 1.0 / 3.0, 1.0, 1.0 / 3.0, deep, 3)
    t.line(0.0, 2.0 / 3.0, 1.0, 2.0 / 3.0, deep, 3)
    # one blank panel (no text) with a crisp double frame
    t.rect(0.58, 0.10, 0.88, 0.27, panel)
    t.frame(0.58, 0.10, 0.88, 0.27, deep, 3)
    t.frame(0.61, 0.13, 0.85, 0.24, mix(panel, col, 0.55), 1)
    # crisp square nail heads (max 6, no round blobs)
    for cu in (0.06, 0.94):
        for cv in (0.12, 0.50, 0.88):
            t.square_px(cu, cv, 2, deep)


def paint_batten(t, col):
    """Corner batten: 3 clean bands along u, 2 crisp end lines, 2 crisp nail dots."""
    light, dark, deep = wood_tones(col)
    t.bands_u(col, light, dark)
    t.line(0.06, 0.0, 0.06, 1.0, deep, 2)
    t.line(0.94, 0.0, 0.94, 1.0, deep, 2)
    for cu in (0.30, 0.70):
        t.dot_px(cu, 0.50, 2, deep)


def paint_tarp_top(t, col):
    """Tarp top: 3 hard bands along v, 3 crisp fold lines on the sag rings, one crisp seam box."""
    light, dark, deep = tarp_tones(col)
    t.bands_v(col, light, dark)
    for u in (0.1473, 0.50, 0.8527):  # sag rings at x -0.34, 0, +0.34 in u = (x + 0.482) / 0.964
        t.line(u, 0.0, u, 1.0, deep, 3)
        t.line(u + 0.018, 0.0, u + 0.018, 1.0, mix(col, light, 0.45), 1)
    # one crisp seam box (no stitches, no patch noise)
    t.rect(0.56, 0.72, 0.80, 0.90, mix(col, light, 0.20))
    t.frame(0.56, 0.72, 0.80, 0.90, deep, 3)
    t.frame(0.60, 0.76, 0.76, 0.86, mix(col, deep, 0.35), 1)


def paint_tarp_ridge(t, col):
    """Ridge fold: 3 clean bands along v, 1 crisp top crest line, 2 crisp end pinch lines."""
    light, dark, deep = tarp_tones(col)
    t.bands_v(col, light, dark)
    t.line(0.04, 0.50, 0.96, 0.50, deep, 4)
    t.line(0.07, 0.0, 0.07, 1.0, deep, 2)
    t.line(0.93, 0.0, 0.93, 1.0, deep, 2)


def paint_drape(t, col, folds, hem=True, ticks=7):
    """Drape: 3 clean bands along v, crisp fold lines on the fold rings, crisp hem line + stitch ticks."""
    light, dark, deep = tarp_tones(col)
    thread = mix(col, (196, 190, 140), 0.55)
    t.bands_v(col, light, dark)
    for u in folds:
        t.line(u, 0.0, u, 1.0, deep, 3)
        t.line(u + 0.016, 0.0, u + 0.016, 1.0, mix(col, light, 0.40), 1)
    if hem:
        hy = 0.90
        t.line(0.0, hy, 1.0, hy, deep, 3)
        for k in range(ticks):
            uu = (k + 0.5) / ticks
            t.line(uu, hy - 0.040, uu, hy + 0.040, thread, 2)


def paint_flap(t, col):
    """Front flap: 3 clean bands, crisp hem/edge stitches, 2 rivets max."""
    light, dark, deep = tarp_tones(col)
    thread = mix(col, (196, 190, 140), 0.55)
    t.bands_v(col, light, dark)
    hy = 0.88
    t.line(0.0, hy, 1.0, hy, deep, 3)
    for k in range(7):
        uu = (k + 0.5) / 7.0
        t.line(uu, hy - 0.070, uu, hy + 0.050, thread, 2)
    t.line(0.06, 0.0, 0.06, hy, deep, 1)
    t.line(0.94, 0.0, 0.94, hy, deep, 1)
    for cu in (0.22, 0.78):
        t.dot_px(cu, 0.20, 3, deep)


def paint_hem(t, col):
    """Hem band: 3 clean bands along u, crisp edge stitch lines with 8 ticks, 2 rivets max."""
    light, dark, deep = tarp_tones(col)
    thread = mix(col, (196, 190, 140), 0.55)
    t.bands_u(col, light, dark)
    t.line(0.0, 0.22, 1.0, 0.22, deep, 1)
    t.line(0.0, 0.78, 1.0, 0.78, deep, 1)
    for k in range(8):
        uu = (k + 0.5) / 8.0
        t.line(uu, 0.22, uu, 0.78, thread, 1)
    for cu in (0.18, 0.82):
        t.dot_px(cu, 0.50, 2, deep)


def paint_rope(t, col):
    """Tie rope: 3 clean bands along u, 4 crisp twisted-strand lines."""
    light, dark, deep = rope_tones(col)
    t.bands_u(col, light, dark)
    for k in range(4):
        u0 = 0.05 + k * 0.26
        seg(t, u0, 1.0, u0 + 0.16, 0.0, deep, 1)


def pil_min(img):
    return img.convert("L").getextrema()[0]


def rec709_min(img):
    px = img.convert("RGB").load()
    w, h = img.size
    mn = 255.0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]
            v = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if v < mn:
                mn = v
    return mn


def lift_luma(img, floor=LUMA_FLOOR, rec_floor=REC709_FLOOR):
    """Lift pixels using the real PIL convert("L") value (Rec.601 weights,
    PIL rounding) and the Rec.709 luma so both reach the floors. RGB offset
    keeps hue and raises luma."""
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
    if name == "Crate_Body":
        paint_wood(t, col)
    elif name.startswith("Crate_Batten"):
        paint_batten(t, col)
    elif name == "Tarp_Top":
        paint_tarp_top(t, col)
    elif name == "Tarp_Ridge":
        paint_tarp_ridge(t, col)
    elif name == "Tarp_Flap_F":
        paint_flap(t, col)
    elif name == "Tarp_Hem_F":
        paint_hem(t, col)
    elif name.startswith("Rope_Cross"):
        paint_rope(t, col)
    elif name in ("Tarp_Front", "Tarp_Back"):
        paint_drape(t, col, (0.12, 0.25, 0.75, 0.88), hem=True, ticks=7)
    else:
        paint_drape(t, col, (0.125, 0.275, 0.725, 0.875), hem=True, ticks=7)


def main():
    global IMG
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (110, 112, 72))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 15, len(rects)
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
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "PIL_saved_min", sp,
          "Rec709_saved_min", round(sr, 2))


if __name__ == "__main__":
    main()
