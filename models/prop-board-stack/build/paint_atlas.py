"""# fixpass3-prop-board-stack-clean-atlas
Hand-painted 1024 px atlas for prop-board-stack (system Python + PIL).

Fix pass 3 (judge FAIL): clean flat paint on all 15 rectangular face-band
tiles (width TILE_PX, height = round(width * UV_BAND), 2 px pad, NO filler;
rims use a fixed 24 px strip height). No hatching, wear, scratch/grain dashes,
knot blobs, mud blobs, dent arcs or random rust streaks. Palette from the spec:
weathered wood #8C7A64 / #6B4630 planks, dark timber #43332A bearers, steel-grey
corrugated sheets #7E8890 / #8C949C / #8E969E / #9AA2AA with rust #A6512A /
#B15E3A paint. Corrugation, rust and nail heads are paint only; no readable
text. Box UVs: planks map u along the length and v across the width; sheet
faces map u along the width and v = height. Build assign_uv divides v by
UV_BAND so the face band fills the rectangular tile.

Luma: lift on the real PIL convert("L") value (floor 45.5) and Rec.709
(floor 45.0); asserts PIL >= 44.5 and Rec.709 >= 44 on the saved PNG.
Bearer_A/B and Shim_A/B use a raised base colour and are lifted to PIL >= 48.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "prop-board-stack-paint.png")
LUMA_FLOOR = 45.5
REC709_FLOOR = 45.0
PIL_ASSERT = 44.5
REC_ASSERT = 44.0
DARK_TILE_FLOOR = 48.5
DARK_TILE_PIL = 48
DARK_TILES = ("Bearer_A", "Bearer_B", "Shim_A", "Shim_B")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def wood_tones(col):
    return (mix(col, (232, 208, 172), 0.42), mix(col, (52, 38, 26), 0.42), mix(col, (34, 24, 16), 0.62))


def steel_tones(col):
    return (mix(col, (226, 234, 238), 0.44), mix(col, (30, 38, 44), 0.50), mix(col, (18, 24, 28), 0.68))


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


def paint_sheet(t, col):
    """Corrugated sheet: 3 hard bands, 14 crisp rib stripes, top/bottom fold lines,
    3 crisp square nail heads, 2 crisp rust patches."""
    light, dark, deep = steel_tones(col)
    rust = H("#A6512A")
    rust_l = H("#B15E3A")
    rust_d = H("#6E3520")
    bl, bm, bd = mix(col, light, 0.70), mix(col, dark, 0.22), mix(col, dark, 0.80)
    t.fill(bm)
    t.rect(0.0, 0.0, 1.0, 0.31, bl)
    t.rect(0.0, 0.65, 1.0, 1.0, bd)
    # 14 crisp rib stripes (12..16 allowed), 3 tone steps per band
    for k in range(14):
        uc = (k + 0.5) / 14.0
        for (v0, v1, bc, lc, dc) in (
                (0.0, 0.31, bl, mix(bl, (255, 255, 255), 0.45), mix(bl, deep, 0.34)),
                (0.31, 0.65, bm, mix(bm, light, 0.42), mix(bm, deep, 0.46)),
                (0.65, 1.0, bd, mix(bd, light, 0.34), mix(bd, deep, 0.55))):
            t.rect(uc - 0.018, v0, uc - 0.007, v1, dc)
            t.rect(uc - 0.007, v0, uc + 0.008, v1, lc)
            t.rect(uc + 0.008, v0, uc + 0.018, v1, mix(bc, dc, 0.60))
    # crisp top and bottom fold lines
    t.rect(0.0, 0.0, 1.0, 0.035, deep)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.line(0.0, 0.035, 1.0, 0.035, mix(col, light, 0.45), 1)
    t.line(0.0, 0.965, 1.0, 0.965, mix(col, light, 0.35), 1)
    # 3 crisp square nail heads along the top edge (no round blobs, no streaks)
    for uu in (0.12, 0.50, 0.88):
        t.square_px(uu, 0.11, 3, deep)
        t.square_px(uu - 0.004, 0.10, 1, mix(col, light, 0.55))
    # at most 2 crisp rust patches (clean rectangles, no blobs)
    t.rect(0.10, 0.80, 0.26, 0.93, rust)
    t.frame(0.10, 0.80, 0.26, 0.93, rust_d, 1)
    t.rect(0.62, 0.76, 0.80, 0.90, rust_l)
    t.frame(0.62, 0.76, 0.80, 0.90, rust_d, 1)


def paint_plank(t, col, loose=False):
    """Plank: 3 hard bands, crisp edge lines, 2 crisp bearer nail pairs (4 square
    nails). Loose board: 2 crisp edge lines, 2 square nail heads, 1 crisp mud edge band."""
    light, dark, deep = wood_tones(col)
    mud = (108, 92, 66)
    t.bands_v(col, light, dark)
    if loose:
        # 2 crisp long edge lines
        t.line(0.0, 0.04, 1.0, 0.04, deep, 2)
        t.line(0.0, 0.96, 1.0, 0.96, deep, 2)
        # 1 crisp mud edge band along the ground edge (v 0 = z -0.30)
        t.rect(0.0, 0.0, 1.0, 0.12, mud)
        t.line(0.0, 0.12, 1.0, 0.12, mix(mud, deep, 0.45), 1)
        # 2 crisp square nail heads
        for (uu, vv) in ((0.12, 0.30), (0.88, 0.62)):
            t.square_px(uu, vv, 2, deep)
            t.square_px(uu - 0.004, vv - 0.004, 1, mix(col, light, 0.55))
    else:
        # crisp edge lines: both ends and both long edges
        t.line(0.025, 0.0, 0.025, 1.0, deep, 2)
        t.line(0.975, 0.0, 0.975, 1.0, deep, 2)
        t.line(0.0, 0.03, 1.0, 0.03, deep, 1)
        t.line(0.0, 0.97, 1.0, 0.97, deep, 1)
        # 2 crisp bearer nail pairs over the bearers (x ±0.5 -> u 0.1875 / 0.8125)
        for uu in (0.1875, 0.8125):
            for vv in (0.26, 0.74):
                t.square_px(uu, vv, 2, deep)
                t.square_px(uu - 0.004, vv - 0.004, 1, mix(col, light, 0.55))


def paint_beam(t, col):
    """Bearer: raised base, 3 hard bands along u, crisp end lines, 1 crisp nail pair."""
    base = mix(col, (150, 120, 92), 0.38)
    light = mix(base, (190, 160, 128), 0.40)
    dark = mix(base, (40, 30, 22), 0.45)
    deep = mix(base, (26, 18, 12), 0.62)
    t.bands_u(base, light, dark)
    t.line(0.06, 0.0, 0.06, 1.0, deep, 2)
    t.line(0.94, 0.0, 0.94, 1.0, deep, 2)
    # 1 crisp nail pair (2 square nail heads)
    for vv in (0.35, 0.65):
        t.square_px(0.50, vv, 2, deep)
        t.square_px(0.496, vv - 0.004, 1, mix(base, light, 0.55))


def paint_rim(t, col):
    """Folded rim strip: 3 hard bands along u, crisp top lip and bottom line,
    clean vertical corrugation bars (no rust, no hatch, no wear)."""
    light, dark, deep = steel_tones(col)
    t.bands_u(col, light, dark)
    t.rect(0.0, 0.0, 1.0, 0.18, mix(col, light, 0.50))
    t.line(0.0, 0.18, 1.0, 0.18, mix(col, light, 0.25), 1)
    t.rect(0.0, 0.84, 1.0, 1.0, deep)
    t.line(0.0, 0.84, 1.0, 0.84, deep, 1)
    for k in range(14):
        uu = (k + 0.5) / 14.0
        t.line(uu, 0.20, uu, 0.82, mix(col, deep, 0.45), 1)
        t.line(uu + 0.02, 0.20, uu + 0.02, 0.82, mix(col, light, 0.40), 1)


def paint_shim(t, col):
    """Stack shim: raised base, 3 hard bands across v, 2 crisp end lines, 1 nail dot."""
    base = mix(col, (226, 198, 160), 0.30)
    light = mix(base, (240, 220, 190), 0.36)
    dark = mix(base, (60, 44, 30), 0.42)
    deep = mix(base, (38, 28, 18), 0.60)
    t.bands_v(base, light, dark)
    t.line(0.04, 0.0, 0.04, 1.0, deep, 2)
    t.line(0.96, 0.0, 0.96, 1.0, deep, 2)
    t.dot_px(0.50, 0.50, 2, deep)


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


def lift_luma(img, floor=LUMA_FLOOR, rec_floor=REC709_FLOOR, rect=None):
    """Lift pixels using the real PIL convert("L") value (Rec.601 weights, PIL
    rounding) and the Rec.709 luma so both reach the floors. RGB offset keeps
    hue and raises luma."""
    if rect is None:
        x0, y0, x1, y1 = 0, 0, img.size[0], img.size[1]
    else:
        x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    counted = [[False] * w for _ in range(h)]
    px = img.load()
    n = 0
    for _ in range(16):
        g = img.convert("L")
        gp = g.load()
        any_lift = False
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, gc, b = px[x, y][:3]
                pl = gp[x, y]
                r7 = 0.2126 * r + 0.7152 * gc + 0.0722 * b
                if pl < floor or r7 < rec_floor:
                    k = int(math.ceil(max(floor - pl, rec_floor - r7)))
                    if k < 1:
                        k = 1
                    px[x, y] = (min(255, r + k), min(255, gc + k), min(255, b + k))
                    any_lift = True
                    if not counted[y - y0][x - x0]:
                        counted[y - y0][x - x0] = True
                        n += 1
        if not any_lift:
            break
    return n


def paint_tile(name, rect):
    col = H(L.PART_BY_NAME[name][4])
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect)
    if name.startswith("Plank"):
        paint_plank(t, col)
    elif name == "Loose_Board":
        paint_plank(t, col, loose=True)
    elif name.startswith("Bearer"):
        paint_beam(t, col)
    elif name.startswith("Sheet_Rim"):
        paint_rim(t, col)
    elif name.startswith("Sheet"):
        paint_sheet(t, col)
    elif name.startswith("Shim"):
        paint_shim(t, col)
    else:
        raise RuntimeError("no painter for " + name)


def main():
    global IMG
    # mid-tone background fills the unused atlas area (no empty background)
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (112, 98, 80))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 15, len(rects)
    for p in L.PARTS:
        paint_tile(p[0], rects[p[0]])
    lifted = lift_luma(IMG, LUMA_FLOOR, REC709_FLOOR)
    dark_lifted = 0
    for n in DARK_TILES:
        dark_lifted += lift_luma(IMG, DARK_TILE_FLOOR, DARK_TILE_FLOOR - 0.5, rects[n])
        tm = pil_min(IMG, rects[n])
        assert tm >= DARK_TILE_PIL, (n, tm)
    pmin = pil_min(IMG)
    r7min = rec709_min(IMG)
    print("LUMA_FLOOR lifted", lifted, "dark tiles lifted", dark_lifted,
          "PIL L min", pmin, "max", IMG.convert("L").getextrema()[1],
          "Rec709 min", round(r7min, 2))
    for n in DARK_TILES:
        print("  tile", n, "PIL min", pil_min(IMG, rects[n]),
              "Rec709 min", round(rec709_min(IMG, rects[n]), 2))
    assert pmin >= PIL_ASSERT and pmin >= 44, pmin
    assert r7min >= REC_ASSERT and r7min >= 44.0, r7min
    IMG.save(OUT, "PNG")
    saved = Image.open(OUT).convert("RGB")
    sp = saved.convert("L").getextrema()[0]
    sr = rec709_min(saved)
    assert sp >= PIL_ASSERT and sp >= 44, sp
    assert sr >= REC_ASSERT and sr >= 44.0, sr
    for n in DARK_TILES:
        st = pil_min(saved, rects[n])
        assert st >= DARK_TILE_PIL, (n, st)
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "PIL_saved_min", sp,
          "Rec709_saved_min", round(sr, 2))


if __name__ == "__main__":
    main()
