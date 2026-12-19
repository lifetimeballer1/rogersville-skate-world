"""# fixpass3-garden-plot-clean-atlas
Hand-painted 1024 px atlas for garden-plot (system Python + PIL).

26 rectangular face-band tiles (width = TILE_PX, height = round(width x
UV_BAND), stakes fixed 64 x 24, 2 px pad). No filler, no hatching, no wear,
no blob fields: every tile is 3 hard value bands plus crisp lines, square
marks and angular leaves/fruit. Palette from the spec: raised-bed timber
#6A5040 with #43332A joints and #907060 light, corner posts #43332A with
#56606A steel brackets, tilled soil #5C4A3A with #43332A furrows and #6A5040
ridges, stakes #B98854 with #907060, tomato foliage #5A7830 / #7C9648 /
#384820 with #A6512A fruit, greens #5A7830 / #7C9648 / #8C8F63, herbs
#6E7048 / #8C8F63 / #384820, watering can #6E7048 / #4E5434 with #A6512A
rust patch. No readable text. Box UVs: u along the long face axis, v across
the face band; build_garden_plot.py normalises v by UV_BAND so the face band
fills the rectangular tile.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "garden-plot-paint.png")

BG = (112, 98, 80)
CAN_PARTS = [p[0] for p in L.PARTS if p[0].startswith("Watering_Can_")]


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
        self.k = min(self.w, self.h) / 100.0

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
        self.d.line(px, fill=c, width=max(1, int(round(w * max(0.6, self.k)))))

    def rect(self, u0, v0, u1, v1, c):
        xa, ya = self.P(min(u0, u1), min(v0, v1))
        xb, yb = self.P(max(u0, u1), max(v0, v1))
        xa = min(max(xa, self.x0), self.x1 - 1)
        ya = min(max(ya, self.y0), self.y1 - 1)
        xb = min(max(xb, self.x0), self.x1 - 1)
        yb = min(max(yb, self.y0), self.y1 - 1)
        self.d.rectangle([xa, ya, xb, yb], fill=c)

    def ell(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.h, x + ru * self.w, y + rv * self.h], fill=c)


def bands_v(t, col, light, dark):
    """3 hard value bands stacked along v: light top, base mid, dark bottom."""
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)


def paint_board(t, col):
    """Raised-bed board: 3 hard bands, 2 crisp plank joint lines, crisp edge
    lines, square nails in 2 pairs, at most 1 crisp moss edge band."""
    light = mix(col, H("#907060"), 0.55)
    dark = mix(col, H("#43332A"), 0.55)
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    moss = H("#6E7048")
    bands_v(t, col, light, dark)
    # 2 crisp plank joint lines along u
    for vv in (0.34, 0.67):
        t.rect(0.0, vv - 0.014, 1.0, vv + 0.014, deep)
        t.rect(0.0, vv + 0.014, 1.0, vv + 0.032, mix(col, light, 0.35))
    # crisp edge lines
    t.rect(0.0, 0.0, 1.0, 0.035, mix(col, light, 0.55))
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.018, 1.0, deep)
    t.rect(0.982, 0.0, 1.0, 1.0, deep)
    # square nails in 2 pairs (4 nails)
    for (uu, vv) in ((0.12, 0.18), (0.88, 0.18), (0.12, 0.82), (0.88, 0.82)):
        t.rect(uu - 0.018, vv - 0.018, uu + 0.018, vv + 0.018, deep)
        t.rect(uu - 0.008, vv - 0.008, uu + 0.008, vv + 0.008, mix(col, (206, 190, 166), 0.50))
    # at most 1 crisp moss edge band along the bottom
    t.rect(0.0, 0.90, 1.0, 0.965, moss)
    t.rect(0.0, 0.90, 1.0, 0.915, mix(moss, light, 0.35))


def paint_post(t, col):
    """Corner post (u = height, v = width): 3 hard bands, crisp bevel lines,
    steel bracket band with 2 crisp square bolts, 1 joint line, 2-3 crisp
    chips, 1 crisp moss base band."""
    light = mix(col, (158, 128, 96), 0.38)
    dark = mix(col, (16, 12, 10), 0.50)
    deep = mix(col, (12, 9, 7), 0.70)
    steel = H("#56606A")
    steel_l = mix(steel, (214, 220, 224), 0.45)
    steel_d = mix(steel, (22, 28, 34), 0.55)
    moss = H("#6E7048")
    t.fill(col)
    t.rect(0.0, 0.0, 0.30, 1.0, light)
    t.rect(0.70, 0.0, 1.0, 1.0, dark)
    # crisp bevel lines
    t.rect(0.0, 0.0, 1.0, 0.05, mix(col, light, 0.45))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.025, 1.0, deep)
    t.rect(0.975, 0.0, 1.0, 1.0, mix(col, light, 0.45))
    # 1 joint line
    t.rect(0.49, 0.0, 0.51, 1.0, deep)
    # crisp steel bracket band near the top
    t.rect(0.72, 0.0, 0.92, 1.0, steel)
    t.rect(0.72, 0.0, 0.745, 1.0, steel_l)
    t.rect(0.895, 0.0, 0.92, 1.0, steel_d)
    t.rect(0.72, 0.0, 0.92, 0.05, steel_l)
    t.rect(0.72, 0.95, 0.92, 1.0, steel_d)
    # 2 crisp square bolts
    for vv in (0.30, 0.70):
        t.rect(0.795, vv - 0.055, 0.845, vv + 0.055, steel_d)
        t.rect(0.805, vv - 0.035, 0.835, vv + 0.035, steel_l)
    # 3 crisp chips
    for (uu, vv, cc) in ((0.18, 0.10, light), (0.58, 0.90, deep), (0.40, 0.50, light)):
        t.rect(uu - 0.025, vv - 0.05, uu + 0.025, vv + 0.05, cc)
    # 1 crisp moss base band
    t.rect(0.0, 0.0, 0.08, 1.0, moss)
    t.rect(0.0, 0.0, 0.08, 0.10, mix(moss, light, 0.35))


def paint_soil(t, col):
    """Tilled soil: 3 hard bands, 4 crisp straight furrow lines, 4 crisp
    square pebble marks, 1 crisp crack max."""
    light = mix(col, H("#6A5040"), 0.50)
    light2 = mix(light, (160, 132, 100), 0.40)
    furrow = H("#43332A")
    deep = mix(H("#43332A"), (14, 10, 8), 0.45)
    peb = (124, 118, 106)
    peb_l = (166, 158, 142)
    bands_v(t, col, mix(col, light, 0.75), mix(col, furrow, 0.70))
    # 4 crisp straight furrow lines along u
    for vv in (0.20, 0.40, 0.60, 0.80):
        t.rect(0.0, vv - 0.018, 1.0, vv + 0.018, furrow)
        t.rect(0.0, vv + 0.018, 1.0, vv + 0.040, mix(col, light2, 0.55))
    # 4 crisp square pebble marks
    for (uu, vv) in ((0.14, 0.30), (0.38, 0.70), (0.62, 0.50), (0.86, 0.30)):
        t.rect(uu - 0.018, vv - 0.035, uu + 0.018, vv + 0.035, peb)
        t.rect(uu - 0.010, vv - 0.020, uu + 0.006, vv + 0.010, peb_l)
    # 1 crisp crack max
    t.line([(0.30, 0.10), (0.34, 0.28), (0.31, 0.46), (0.36, 0.64), (0.33, 0.90)], deep, 2.0)
    # crisp rim edge lines
    t.rect(0.0, 0.0, 1.0, 0.03, deep)
    t.rect(0.0, 0.97, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.015, 1.0, deep)
    t.rect(0.985, 0.0, 1.0, 1.0, deep)


def paint_stake(t, col):
    """Plant stake (u = height, v = width): 3 hard bands plus 1 crisp node
    line and 1 crisp soil line."""
    light = mix(col, (238, 216, 172), 0.45)
    dark = mix(col, H("#907060"), 0.55)
    deep = mix(col, (44, 30, 18), 0.62)
    t.fill(col)
    t.rect(0.0, 0.0, 0.30, 1.0, mix(col, light, 0.65))
    t.rect(0.70, 0.0, 1.0, 1.0, mix(col, dark, 0.62))
    # crisp edge lines across v
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.50))
    t.rect(0.0, 0.90, 1.0, 1.0, deep)
    # 1 crisp node line
    t.rect(0.34, 0.0, 0.37, 1.0, mix(col, dark, 0.55))
    # 1 crisp soil line
    t.rect(0.78, 0.0, 0.82, 1.0, deep)


def paint_tomato(t, col):
    """Staked tomato foliage mass: 3 hard bands, crisp facet lines, 5 crisp
    angular leaves, 3 flat 2-tone tomato fruit with crisp calyx marks."""
    light = H("#7C9648")
    pale = mix(light, (196, 204, 128), 0.45)
    deep = H("#384820")
    fruit = H("#A6512A")
    fruit_d = mix(fruit, (66, 28, 16), 0.55)
    bands_v(t, col, mix(col, light, 0.62), mix(col, deep, 0.70))
    # crisp facet lines
    for uu in (0.25, 0.50, 0.75):
        t.line([(uu, 0.0), (uu, 1.0)], mix(col, deep, 0.55), 1.6)
    for vv in (0.33, 0.66):
        t.line([(0.0, vv), (1.0, vv)], mix(col, light, 0.45), 1.4)
    # 5 crisp angular leaves (two-tone polygons, no daubs)
    leaves = [
        [(0.10, 0.18), (0.22, 0.10), (0.26, 0.24), (0.16, 0.30)],
        [(0.38, 0.12), (0.52, 0.08), (0.48, 0.24), (0.36, 0.26)],
        [(0.64, 0.16), (0.80, 0.10), (0.78, 0.26), (0.66, 0.30)],
        [(0.18, 0.58), (0.34, 0.52), (0.30, 0.70), (0.16, 0.72)],
        [(0.58, 0.62), (0.74, 0.56), (0.72, 0.74), (0.58, 0.78)],
    ]
    for i, pts in enumerate(leaves):
        t.poly(pts, light if i % 2 == 0 else pale)
        t.line([pts[0], pts[2]], mix(col, deep, 0.55), 1.4)
    # 3 flat 2-tone tomato fruit with crisp calyx marks
    for (cu, cv, r) in ((0.28, 0.44, 0.085), (0.72, 0.42, 0.080), (0.50, 0.82, 0.075)):
        t.ell(cu, cv, r, r, fruit_d)
        t.ell(cu - r * 0.15, cv - r * 0.15, r * 0.82, r * 0.82, fruit)
        # crisp calyx mark at the top of the fruit
        t.line([(cu - r * 0.55, cv - r * 0.95), (cu, cv - r * 0.55), (cu + r * 0.55, cv - r * 0.95)], deep, 1.8)
        t.line([(cu, cv - r * 0.55), (cu, cv - r * 1.15)], deep, 1.8)
    # crisp edge lines
    t.rect(0.0, 0.0, 1.0, 0.03, mix(col, light, 0.40))
    t.rect(0.0, 0.97, 1.0, 1.0, deep)


def paint_row(t, col, light, pale, deep, leaves):
    """Greens / herbs column: 3 hard bands, crisp row/facet lines, 5 crisp
    angular leaves (no daubs, veins, twigs or hatch)."""
    bands_v(t, col, mix(col, light, 0.62), mix(col, deep, 0.72))
    # crisp row/facet lines
    for vv in (0.30, 0.55, 0.78):
        t.line([(0.0, vv), (1.0, vv)], mix(col, deep, 0.50), 1.6)
    for uu in (0.20, 0.50, 0.80):
        t.line([(uu, 0.0), (uu, 1.0)], mix(col, light, 0.45), 1.4)
    # 5 crisp angular leaves
    for i, pts in enumerate(leaves):
        t.poly(pts, light if i % 2 == 0 else pale)
        t.line([pts[0], pts[2]], mix(col, deep, 0.55), 1.4)
    # crisp edge lines
    t.rect(0.0, 0.0, 1.0, 0.03, mix(col, light, 0.40))
    t.rect(0.0, 0.97, 1.0, 1.0, deep)


def paint_greens(t, col):
    light = H("#7C9648")
    pale = H("#8C8F63")
    deep = mix(col, (24, 36, 18), 0.60)
    leaves = [
        [(0.08, 0.20), (0.20, 0.10), (0.26, 0.26), (0.14, 0.34)],
        [(0.34, 0.16), (0.48, 0.08), (0.46, 0.26), (0.32, 0.30)],
        [(0.60, 0.18), (0.76, 0.10), (0.74, 0.28), (0.60, 0.32)],
        [(0.20, 0.60), (0.36, 0.52), (0.32, 0.72), (0.18, 0.76)],
        [(0.62, 0.62), (0.78, 0.54), (0.76, 0.74), (0.62, 0.80)],
    ]
    paint_row(t, col, light, pale, deep, leaves)


def paint_herbs(t, col):
    light = H("#8C8F63")
    deep = H("#384820")
    pale = mix(light, (204, 204, 152), 0.45)
    leaves = [
        [(0.08, 0.22), (0.20, 0.12), (0.26, 0.28), (0.14, 0.36)],
        [(0.34, 0.18), (0.48, 0.10), (0.46, 0.28), (0.32, 0.32)],
        [(0.60, 0.20), (0.76, 0.12), (0.74, 0.30), (0.60, 0.34)],
        [(0.20, 0.62), (0.36, 0.54), (0.32, 0.74), (0.18, 0.78)],
        [(0.62, 0.64), (0.78, 0.56), (0.76, 0.76), (0.62, 0.82)],
    ]
    paint_row(t, col, light, pale, deep, leaves)


def paint_can(t, col):
    """Sage metal watering can body (u = height, v = width): 3 hard bands,
    crisp vertical rib lines, crisp top/bottom rim lines, at most 1 crisp
    rust patch."""
    dark = H("#4E5434")
    light = mix(col, (206, 212, 164), 0.42)
    deep = mix(dark, (18, 24, 14), 0.55)
    rust = H("#A6512A")
    rust_l = H("#B15E3A")
    rust_d = H("#6E3520")
    bands_v(t, col, mix(col, light, 0.62), mix(col, dark, 0.82))
    # crisp vertical rib lines (along height u at constant v)
    for vv in (0.15, 0.32, 0.50, 0.68, 0.85):
        t.rect(0.06, vv - 0.012, 0.94, vv + 0.012, mix(col, deep, 0.55))
        t.rect(0.06, vv + 0.012, 0.94, vv + 0.028, mix(col, light, 0.40))
    # crisp top/bottom rim lines (along v at constant u)
    t.rect(0.0, 0.0, 0.06, 1.0, mix(col, light, 0.50))
    t.rect(0.06, 0.0, 0.085, 1.0, deep)
    t.rect(0.94, 0.0, 0.96, 1.0, deep)
    t.rect(0.96, 0.0, 1.0, 1.0, mix(col, light, 0.50))
    # at most 1 crisp rust patch near the bottom
    t.poly([(0.12, 0.62), (0.28, 0.58), (0.30, 0.78), (0.16, 0.84), (0.10, 0.74)], rust)
    t.poly([(0.14, 0.64), (0.24, 0.62), (0.25, 0.74), (0.17, 0.78)], rust_l)
    t.line([(0.12, 0.62), (0.10, 0.74), (0.16, 0.84), (0.30, 0.78)], rust_d, 1.6)


def paint_metal(t, col):
    """Small sage metal part: 3 hard bands plus crisp edge lines and 1 crisp
    seam line (no hatch, rust blobs or wear)."""
    dark = H("#4E5434")
    light = mix(col, (206, 212, 164), 0.42)
    deep = mix(dark, (18, 24, 14), 0.55)
    bands_v(t, col, mix(col, light, 0.62), mix(col, dark, 0.82))
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.50))
    t.rect(0.0, 0.92, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.03, 1.0, deep)
    t.rect(0.97, 0.0, 1.0, 1.0, mix(col, light, 0.50))
    t.rect(0.0, 0.48, 1.0, 0.52, mix(col, deep, 0.50))


def paint_rose(t, col):
    """Rose (spout head): 3 bands, crisp edge lines and 3 crisp square holes."""
    paint_metal(t, col)
    deep = mix(H("#4E5434"), (18, 24, 14), 0.55)
    for (uu, vv) in ((0.32, 0.32), (0.50, 0.50), (0.68, 0.68)):
        t.rect(uu - 0.045, vv - 0.045, uu + 0.045, vv + 0.045, deep)


def paint_tile(name, rect):
    col = H(L.PART_BY_NAME[name][4])
    t = T(ImageDraw.Draw(IMG), rect)
    if name.startswith("Frame"):
        paint_board(t, col)
    elif name.startswith("Corner"):
        paint_post(t, col)
    elif name == "Soil":
        paint_soil(t, col)
    elif name.startswith("Stake"):
        paint_stake(t, col)
    elif name == "Tomato_Plant_1" or name == "Tomato_Plant_2":
        paint_tomato(t, col)
    elif name == "Greens_Row":
        paint_greens(t, col)
    elif name == "Herbs_Row":
        paint_herbs(t, col)
    elif name == "Watering_Can_Body":
        paint_can(t, col)
    elif name == "Watering_Can_Rose":
        paint_rose(t, col)
    elif name.startswith("Watering_Can_"):
        paint_metal(t, col)
    else:
        raise RuntimeError("no painter for " + name)


def luma601(r, g, b):
    return 0.299 * r + 0.587 * g + 0.114 * b


def luma709(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def lift_rect(img, rect, floor):
    """Lift every pixel in rect by an equal RGB offset until both Rec.601
    (PIL convert('L')) and Rec.709 luma are >= floor."""
    px = img.load()
    x0, y0, x1, y1 = rect
    n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b = px[x, y][:3]
            need = max(floor - luma601(r, g, b), floor - luma709(r, g, b))
            if need > 0:
                k = int(math.ceil(need))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def check_saved(path, rects):
    """Saved-PNG asserts: PIL convert('L') min >= 44.5 and Rec.709 min >= 44.0
    globally and per tile; can tiles PIL min >= 48.0."""
    im = Image.open(path).convert("RGB")
    assert im.size == (L.ATLAS, L.ATLAS), im.size
    pil_min = im.convert("L").getextrema()[0]
    px = im.load()
    rec_min = 255.0
    for y in range(L.ATLAS):
        for x in range(L.ATLAS):
            r, g, b = px[x, y]
            v = luma709(r, g, b)
            if v < rec_min:
                rec_min = v
    assert pil_min >= 44.5, ("saved PNG PIL luma min", pil_min)
    assert rec_min >= 44.0, ("saved PNG Rec.709 luma min", rec_min)
    worst = (255.0, 255.0, "")
    for name, rect in rects.items():
        tile = im.crop(rect)
        tp = tile.convert("L").getextrema()[0]
        tpx = tile.load()
        tr = 255.0
        for y in range(tile.size[1]):
            for x in range(tile.size[0]):
                r, g, b = tpx[x, y]
                v = luma709(r, g, b)
                if v < tr:
                    tr = v
        assert tp >= 44.5, ("tile PIL luma min", name, tp)
        assert tr >= 44.0, ("tile Rec.709 luma min", name, tr)
        if name in CAN_PARTS:
            assert tp >= 48.0, ("can tile PIL luma min", name, tp)
        if tp < worst[0]:
            worst = (tp, tr, name)
    return pil_min, rec_min, worst


def main():
    global IMG
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), BG)
    rects = L.tile_rects()
    assert len(rects) == 26, len(rects)
    for name in sorted(rects):
        paint_tile(name, rects[name])
    # global lift to 46.5 on both luma formulas; can tiles to 49.0
    n = lift_rect(IMG, (0, 0, L.ATLAS, L.ATLAS), 46.5)
    for name in CAN_PARTS:
        n += lift_rect(IMG, rects[name], 49.0)
    IMG.save(OUT, optimize=True)
    pil_min, rec_min, worst = check_saved(OUT, rects)
    print("LUMA_FLOOR lifted", n, "PIL min", pil_min, "Rec.709 min", round(rec_min, 2),
          "worst tile", worst[2], round(worst[0], 2), round(worst[1], 2))
    print("ATLAS_DONE", OUT, IMG.size, "tiles", len(rects),
          "max_y", max(r[3] for r in rects.values()))


if __name__ == "__main__":
    main()
