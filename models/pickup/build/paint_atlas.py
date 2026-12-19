"""Clean hand-painted 1024 px atlas for pickup (system Python + PIL).

One square tile per part (84 tiles), 3 hard value bands plus crisp seams,
hardware marks and clean decals only. No hatching, blobs, smears, cracks,
lettering or near-black pixels. Palette from the two Drive pickup sheets.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "pickup-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def lift(c, k):
    return tuple(min(230, v + k) for v in c)


def shade(c, f):
    return tuple(max(48, min(230, int(round(v * f)))) for v in c)


PAL = dict(
    cream=H(L.CREAM), wood=H(L.WOOD), steel=H(L.STEEL), trim=H(L.TRIM),
    rubber=H(L.RUBBER), glass=H(L.GLASS), ochre=H(L.OCHRE), brick=H(L.BRICK),
    grille=H(L.GRILLE), plate=H(L.PLATE),
    # clean value variants
    cream_lt=H("E6D8BC"), cream_dk=H("A59576"),
    wood_lt=H("A78A66"), wood_dk=H("644E38"),
    steel_lt=H("A5A8A0"), steel_dk=H("5A5E5C"),
    trim_lt=H("686058"), trim_dk=H("3C3632"),
    rubber_lt=H("58524A"), rubber_dk=H("35322F"),
    glass_lt=H("92A1A8"), glass_dk=H("515E66"),
    ochre_lt=H("D0A65C"), ochre_dk=H("866530"),
    brick_lt=H("AD5E4C"), brick_dk=H("6A332A"),
    grille_lt=H("6C665C"), grille_dk=H("3C3833"),
    plate_lt=H("D8CEB6"), plate_dk=H("A0957E"),
    rust=H("9A5636"), rust_dk=H("703A26"), rust_lt=H("B86E48"),
    ink=H("3B3028"), bg=H("4A4138"),
)


class T:
    def __init__(self, dr, rect):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = self.x1 - self.x0
        self.h = self.y1 - self.y0

    def P(self, u, v):
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def rect(self, u0, v0, u1, v1, c):
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], fill=c)

    def frame(self, c, k=0.05):
        u0, v0, u1, v1 = k, k, 1 - k, 1 - k
        self.d.rectangle([self.P(u0, v0), self.P(u1, v1)], outline=c, width=max(1, int(round(self.w * 0.025))))

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=0.025):
        self.d.line([self.P(u, v) for u, v in pts], fill=c, width=max(1, int(round(w * self.w))))

    def ell(self, cu, cv, ru, c):
        x, y = self.P(cu, cv)
        r = ru * self.w
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=c)

    def bands(self, base, light, dark, sep=True):
        """Three hard value bands: base fill, light corner, dark corner."""
        self.rect(0, 0, 1, 1, base)
        self.poly([(0, 0), (0.44, 0), (0, 0.62)], light)
        self.poly([(1, 1), (0.46, 1), (1, 0.34)], dark)
        if sep:
            self.line([(0.44, 0), (0, 0.62)], shade(light, 0.88), 0.018)
            self.line([(1, 0.34), (0.46, 1)], shade(dark, 0.86), 0.018)


def paint_tile(name, rect):
    p = L.PART_BY_NAME[name]
    style = p[7].get("style", "body")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect)
    cream_b, cream_l, cream_d = PAL["cream"], PAL["cream_lt"], PAL["cream_dk"]
    wood_b, wood_l, wood_d = PAL["wood"], PAL["wood_lt"], PAL["wood_dk"]
    steel_b, steel_l, steel_d = PAL["steel"], PAL["steel_lt"], PAL["steel_dk"]
    trim_b, trim_l, trim_d = PAL["trim"], PAL["trim_lt"], PAL["trim_dk"]
    rub_b, rub_l, rub_d = PAL["rubber"], PAL["rubber_lt"], PAL["rubber_dk"]
    ink = PAL["ink"]

    if style in ("body",):
        t.bands(cream_b, cream_l, cream_d)
        # crisp door seams and one clean lower rust chip
        t.line([(0.32, 0.0), (0.32, 1.0)], cream_d, 0.03)
        t.line([(0.335, 0.0), (0.335, 1.0)], cream_l, 0.016)
        t.line([(0.68, 0.0), (0.68, 1.0)], cream_d, 0.03)
        t.line([(0.695, 0.0), (0.695, 1.0)], cream_l, 0.016)
        t.poly([(0.06, 0.80), (0.24, 0.78), (0.20, 0.93), (0.08, 0.94)], PAL["rust"])
        t.poly([(0.10, 0.84), (0.19, 0.83), (0.16, 0.90), (0.10, 0.90)], PAL["rust_dk"])
        t.frame(ink, 0.035)
    elif style in ("bed_side", "tailgate", "front_clip", "fascia", "cab_back", "roof", "pillar"):
        t.bands(cream_b, cream_l, cream_d)
        if style == "bed_side":
            t.line([(0.0, 0.28), (1.0, 0.28)], cream_d, 0.035)
            t.line([(0.0, 0.305), (1.0, 0.305)], cream_l, 0.018)
            t.poly([(0.66, 0.84), (0.88, 0.82), (0.80, 0.95), (0.68, 0.96)], PAL["rust"])
        elif style == "tailgate":
            t.line([(0.06, 0.30), (0.94, 0.30)], cream_d, 0.035)
            t.line([(0.06, 0.33), (0.94, 0.33)], cream_l, 0.018)
            t.line([(0.06, 0.68), (0.94, 0.68)], cream_d, 0.035)
            t.line([(0.06, 0.71), (0.94, 0.71)], cream_l, 0.018)
        elif style == "front_clip":
            t.line([(0.0, 0.34), (1.0, 0.34)], cream_d, 0.035)
            t.line([(0.0, 0.37), (1.0, 0.37)], cream_l, 0.018)
            t.poly([(0.08, 0.78), (0.30, 0.75), (0.25, 0.93), (0.10, 0.95)], PAL["rust"])
            t.poly([(0.13, 0.83), (0.24, 0.81), (0.20, 0.90), (0.13, 0.91)], PAL["rust_dk"])
        elif style == "fascia":
            t.line([(0.04, 0.30), (0.96, 0.30)], cream_d, 0.04)
            t.line([(0.04, 0.34), (0.96, 0.34)], cream_l, 0.02)
        elif style == "cab_back":
            t.line([(0.50, 0.08), (0.50, 0.92)], cream_d, 0.03)
            t.line([(0.52, 0.08), (0.52, 0.92)], cream_l, 0.016)
        elif style == "roof":
            t.line([(0.05, 0.36), (0.95, 0.36)], cream_d, 0.035)
            t.line([(0.05, 0.39), (0.95, 0.39)], cream_l, 0.018)
            t.line([(0.05, 0.66), (0.95, 0.66)], cream_d, 0.035)
            t.line([(0.05, 0.69), (0.95, 0.69)], cream_l, 0.018)
        t.frame(ink, 0.035)
    elif style in ("bed_floor", "bed_plank"):
        t.bands(wood_b, wood_l, wood_d)
        if style == "bed_floor":
            for i in range(1, 6):
                u = i / 6.0
                t.line([(u, 0.02), (u, 0.98)], wood_d, 0.034)
                t.line([(u + 0.018, 0.02), (u + 0.018, 0.98)], wood_l, 0.016)
        else:
            t.line([(0.5, 0.03), (0.5, 0.97)], wood_d, 0.03)
            t.line([(0.53, 0.03), (0.53, 0.97)], wood_l, 0.015)
        t.frame(ink, 0.04)
    elif style in ("bed_rail", "bed_post"):
        t.bands(wood_b, wood_l, wood_d)
        t.line([(0.06, 0.36), (0.94, 0.36)], wood_d, 0.03)
        t.line([(0.06, 0.40), (0.94, 0.40)], wood_l, 0.015)
        t.line([(0.06, 0.64), (0.94, 0.64)], wood_d, 0.03)
        t.frame(ink, 0.04)
    elif style == "hood":
        t.bands(cream_b, cream_l, cream_d)
        t.line([(0.5, 0.03), (0.5, 0.97)], cream_d, 0.04)
        t.line([(0.525, 0.03), (0.525, 0.97)], cream_l, 0.02)
        t.poly([(0.12, 0.06), (0.34, 0.05), (0.29, 0.20), (0.14, 0.19)], PAL["rust"])
        t.poly([(0.17, 0.10), (0.28, 0.09), (0.24, 0.16), (0.17, 0.16)], PAL["rust_dk"])
        t.frame(ink, 0.035)
    elif style == "hood_ridge":
        t.bands(cream_l, lift(cream_l, 8), cream_b)
        t.frame(ink, 0.05)
    elif style == "fender":
        t.bands(cream_b, cream_l, cream_d)
        # clean rust strip along the arch lip (tile bottom) + crisp inner line
        t.rect(0.0, 0.80, 1.0, 1.0, PAL["rust"])
        t.rect(0.0, 0.80, 1.0, 0.84, PAL["rust_lt"])
        t.line([(0.0, 0.80), (1.0, 0.80)], PAL["rust_dk"], 0.03)
        t.frame(ink, 0.035)
    elif style == "cowl":
        t.bands(trim_b, trim_l, trim_d)
        t.rect(0.08, 0.40, 0.92, 0.46, trim_d)
        t.rect(0.08, 0.54, 0.92, 0.60, trim_l)
        t.frame(ink, 0.04)
    elif style == "valance":
        t.bands(trim_b, trim_l, trim_d)
        t.rect(0.08, 0.30, 0.92, 0.36, trim_d)
        t.rect(0.08, 0.62, 0.92, 0.68, trim_l)
        t.frame(ink, 0.04)
    elif style == "grille":
        t.bands(PAL["grille"], PAL["grille_lt"], PAL["grille_dk"])
        for u in (0.20, 0.40, 0.60, 0.80):
            t.line([(u, 0.08), (u, 0.92)], PAL["grille_dk"], 0.055)
        t.line([(0.04, 0.18), (0.96, 0.18)], PAL["grille_lt"], 0.025)
        t.line([(0.04, 0.82), (0.96, 0.82)], PAL["grille_dk"], 0.03)
        t.frame(ink, 0.035)
    elif style == "grille_bar":
        t.bands(steel_b, steel_l, steel_d)
        t.frame(ink, 0.05)
    elif style == "headlight":
        t.bands(PAL["plate"], PAL["plate_lt"], PAL["plate_dk"])
        t.rect(0.10, 0.30, 0.90, 0.40, PAL["glass_lt"])
        t.rect(0.10, 0.52, 0.90, 0.62, PAL["glass_lt"])
        t.frame(ink, 0.07)
    elif style == "turn":
        t.bands(PAL["ochre"], PAL["ochre_lt"], PAL["ochre_dk"])
        t.rect(0.16, 0.30, 0.84, 0.42, PAL["ochre_lt"])
        t.rect(0.16, 0.54, 0.84, 0.66, PAL["ochre_lt"])
        t.frame(ink, 0.06)
    elif style == "tail_light":
        t.bands(PAL["brick"], PAL["brick_lt"], PAL["brick_dk"])
        t.rect(0.14, 0.26, 0.86, 0.38, PAL["brick_lt"])
        t.rect(0.14, 0.50, 0.86, 0.62, PAL["brick_lt"])
        t.rect(0.14, 0.72, 0.86, 0.82, PAL["plate"])
        t.frame(ink, 0.06)
    elif style in ("glass", "glass_rear", "glass_side"):
        t.bands(PAL["glass"], PAL["glass_lt"], PAL["glass_dk"], sep=False)
        # crisp reflection stripe, not a smear
        t.poly([(0.18, 0.0), (0.42, 0.0), (0.72, 1.0), (0.52, 1.0)], PAL["glass_lt"])
        t.line([(0.66, 0.02), (0.66, 0.98)], PAL["glass_dk"], 0.03)
        t.frame(ink, 0.055)
    elif style == "bumper":
        t.bands(steel_b, steel_l, steel_d)
        t.rect(0.04, 0.24, 0.96, 0.32, steel_d)
        t.rect(0.04, 0.68, 0.96, 0.76, steel_d)
        t.rect(0.04, 0.32, 0.96, 0.36, steel_l)
        t.frame(ink, 0.035)
    elif style in ("bumper_guard", "latch", "steel_band", "handle", "mirror_arm"):
        t.bands(steel_b, steel_l, steel_d)
        t.rect(0.12, 0.40, 0.88, 0.60, steel_l)
        t.rect(0.12, 0.56, 0.88, 0.60, steel_d)
        t.frame(ink, 0.05)
    elif style == "plate":
        t.bands(PAL["plate"], PAL["plate_lt"], PAL["plate_dk"])
        t.frame(ink, 0.06)
        for u in (0.20, 0.38, 0.56):
            t.rect(u, 0.40, u + 0.10, 0.60, PAL["trim_dk"])
        t.frame(ink, 0.11)
    elif style == "mirror":
        t.bands(trim_b, trim_l, trim_d)
        t.rect(0.12, 0.16, 0.88, 0.84, PAL["trim_dk"])
        t.rect(0.18, 0.22, 0.82, 0.78, PAL["glass"])
        t.poly([(0.22, 0.26), (0.46, 0.26), (0.34, 0.74), (0.22, 0.74)], PAL["glass_lt"])
        t.frame(ink, 0.05)
    elif style in ("cab_side", "side_trim", "belt_trim"):
        if style == "cab_side":
            t.bands(cream_b, cream_l, cream_d)
            t.line([(0.0, 0.56), (1.0, 0.56)], cream_d, 0.04)
            t.line([(0.0, 0.595), (1.0, 0.595)], cream_l, 0.02)
        else:
            t.bands(trim_b, trim_l, trim_d)
            t.line([(0.04, 0.36), (0.96, 0.36)], trim_d, 0.05)
            t.line([(0.04, 0.64), (0.96, 0.64)], trim_l, 0.04)
        t.frame(ink, 0.04)
    elif style in ("side_marker", "vent"):
        t.bands(PAL["ochre"] if style == "side_marker" else trim_b,
                PAL["ochre_lt"] if style == "side_marker" else trim_l,
                PAL["ochre_dk"] if style == "side_marker" else trim_d)
        t.rect(0.12, 0.34, 0.88, 0.44, PAL["ochre_lt"] if style == "side_marker" else trim_l)
        t.rect(0.12, 0.58, 0.88, 0.68, PAL["ochre_lt"] if style == "side_marker" else trim_l)
        t.frame(ink, 0.055)
    elif style in ("axle", "mudflap"):
        t.bands(rub_b if style == "mudflap" else trim_b,
                rub_l if style == "mudflap" else trim_l,
                rub_d if style == "mudflap" else trim_d)
        t.line([(0.06, 0.32), (0.94, 0.32)], rub_d if style == "mudflap" else trim_d, 0.05)
        t.line([(0.06, 0.66), (0.94, 0.66)], rub_l if style == "mudflap" else trim_l, 0.04)
        t.frame(ink, 0.04)
    elif style == "tyre":
        # top half (v 0..0.5) = tread strip; bottom half (v 0.5..1) = sidewall
        t.rect(0, 0, 1, 0.5, rub_b)
        t.rect(0, 0, 1, 0.10, rub_l)
        t.rect(0, 0.40, 1, 0.5, rub_d)
        for i in range(12):
            u = i / 12.0
            c = rub_l if i % 2 == 0 else rub_d
            t.rect(u + 0.015, 0.14, u + 0.060, 0.38, c)
        t.line([(0, 0.12), (1, 0.12)], rub_d, 0.02)
        t.line([(0, 0.40), (1, 0.40)], rub_d, 0.025)
        # sidewall: three clean rings with a dusty band
        t.rect(0, 0.50, 1, 0.60, rub_l)
        t.rect(0, 0.60, 1, 0.76, rub_b)
        t.rect(0, 0.76, 1, 1.0, rub_d)
        t.rect(0, 0.76, 1, 0.81, rub_l)
        t.line([(0, 0.60), (1, 0.60)], rub_d, 0.03)
    elif style == "rim":
        # top half (v 0..0.5) = rim edge; bottom half (v 0.55..1) = radial cap
        t.rect(0, 0, 1, 0.5, steel_b)
        t.rect(0, 0.0, 1, 0.16, steel_d)
        t.rect(0, 0.34, 1, 0.5, steel_l)
        t.rect(0, 0.5, 1, 1.0, steel_b)
        t.rect(0, 0.55, 1, 0.68, steel_l)     # hub cap
        t.rect(0, 0.68, 1, 0.76, steel_d)     # hub ring
        t.rect(0, 0.76, 1, 0.90, steel_b)     # rim face
        t.rect(0, 0.90, 1, 1.0, steel_d)      # outer lip shadow
        for i in range(5):
            u = (i + 0.5) / 5.0
            t.rect(u - 0.045, 0.72, u + 0.045, 0.93, steel_l)
        t.rect(0.44, 0.58, 0.56, 0.66, steel_d)
    else:
        t.bands(cream_b, cream_l, cream_d)
        t.frame(ink, 0.04)


IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), PAL["bg"])
for _p in L.PARTS:
    _name = _p[0]
    _tx, _ty, _s = L.TILES[_name]
    paint_tile(_name, (_tx, _ty, _tx + _s, _ty + _s))
IMG.save(OUT, optimize=True)

# report luma
px = IMG.load()
pil_min = 255
rec_min = 255.0
for y in range(L.ATLAS):
    for x in range(L.ATLAS):
        r, g, b = px[x, y]
        v = 0.2126 * r + 0.7152 * g + 0.0722 * b
        if v < rec_min:
            rec_min = v
        pv = 0.299 * r + 0.587 * g + 0.114 * b
        if pv < pil_min:
            pil_min = pv
print("ATLAS %s %d bytes %dx%d used_h=%d min_luma_pil=%.2f rec709=%.2f" % (
    OUT, os.path.getsize(OUT), L.ATLAS, L.ATLAS, L.ATLAS_USED_H, pil_min, rec_min))
