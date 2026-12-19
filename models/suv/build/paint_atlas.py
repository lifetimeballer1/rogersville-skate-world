"""Clean hand-painted 1024 px atlas for SUV (system Python + PIL).

One square tile per part (110 tiles), 3 hard horizontal value bands plus crisp
seams, hardware marks, primer/rust chips, cargo straps and jerry-can details.
No diagonal wedges, no per-tile ink frames, no hatching, blobs, smears, cracks,
lettering or near-black pixels. Palette from Drive sheet roger-suv-ref-sheet.jpg.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "suv-paint.png")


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
    sage=H(L.SAGE), sage_lt=H(L.SAGE_LT), sage_dk=H(L.SAGE_DK),
    steel=H(L.STEEL), steel_lt=H(L.STEEL_LT), steel_dk=H(L.STEEL_DK),
    trim=H(L.TRIM), trim_lt=H(L.TRIM_LT), trim_dk=H(L.TRIM_DK),
    rubber=H(L.RUBBER), rubber_lt=H(L.RUBBER_LT), rubber_dk=H(L.RUBBER_DK),
    glass=H(L.GLASS), glass_lt=H("A6B1AA"), glass_dk=H("5F6E6E"),
    brick=H(L.BRICK), brick_lt=H("AD5E4C"), brick_dk=H("6A332A"),
    ochre=H(L.OCHRE), ochre_lt=H("D0A65C"), ochre_dk=H("866530"),
    grille=H(L.GRILLE), grille_lt=H("837D72"), grille_dk=H("55504A"),
    plate=H(L.PLATE), plate_lt=H("D8CEB6"), plate_dk=H("A0957E"),
    cargo=H(L.CARGO), cargo_lt=H("A99B80"), cargo_dk=H("6B614E"),
    blue=H(L.BLUE), blue_lt=H("7B96A0"), blue_dk=H("455E69"),
    rust=H("9A5636"), rust_dk=H("703A26"), rust_lt=H("B86E48"),
    primer=H("8C8578"), primer_lt=H("A79F90"), primer_dk=H("6E685C"),
    mirror_glass=H("9FA8A4"), mirror_lt=H("B4BDB8"), mirror_dk=H("7C8884"),
    ink=H("3B3028"), bg=H("6B665C"),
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

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=0.025):
        self.d.line([self.P(u, v) for u, v in pts], fill=c, width=max(1, int(round(w * self.w))))

    def ell(self, cu, cv, ru, c):
        x, y = self.P(cu, cv)
        r = ru * self.w
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=c)

    def bands(self, base, light, dark, tall=False, lh=0.16, d0=0.56):
        """Three flat horizontal bands with crisp 2 px edges (no diagonal)."""
        self.rect(0, 0, 1, 1, base)
        lh = 0.26 if tall else lh
        d0 = 0.52 if tall else d0
        self.rect(0, 0, 1, lh, light)
        self.rect(0, d0, 1, 1, dark)
        self.d.line([self.P(0, lh), self.P(1, lh)], fill=shade(light, 0.90), width=2)
        self.d.line([self.P(0, d0), self.P(1, d0)], fill=shade(dark, 1.08), width=2)

    def chip(self, u0, v0, u1, v1, base=None, light=None, dark=None):
        """Hard-edged paint chip: light upper facet, dark lower bevel."""
        base = base or PAL["rust"]
        light = light or PAL["rust_lt"]
        dark = dark or PAL["rust_dk"]
        self.poly([(u0, v0), (u1, v0), (u1 - 0.014, v1), (u0 + 0.008, v1)], base)
        vm = v0 + (v1 - v0) * 0.40
        self.poly([(u0, v0), (u1, v0), (u1 - 0.006, vm), (u0 + 0.004, vm)], light)
        self.line([(u0 + 0.008, v1), (u1 - 0.014, v1)], dark, 0.022)

    def primer_chip(self, u0, v0, u1, v1):
        self.chip(u0, v0, u1, v1, PAL["primer"], PAL["primer_lt"], PAL["primer_dk"])
        # a smaller rust bloom inside the chipped primer
        if (u1 - u0) > 0.05 and (v1 - v0) > 0.04:
            self.chip(u0 + 0.012, v0 + 0.008, u1 - 0.01, v1 - 0.008)


def paint_tile(name, rect):
    p = L.PART_BY_NAME[name]
    style = p[7].get("style", "body")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect)
    ink = PAL["ink"]

    sage_b, sage_l, sage_d = PAL["sage"], PAL["sage_lt"], PAL["sage_dk"]
    steel_b, steel_l, steel_d = PAL["steel"], PAL["steel_lt"], PAL["steel_dk"]
    trim_b, trim_l, trim_d = PAL["trim"], PAL["trim_lt"], PAL["trim_dk"]
    rub_b, rub_l, rub_d = PAL["rubber"], PAL["rubber_lt"], PAL["rubber_dk"]

    if style == "body":
        t.bands(sage_b, sage_l, sage_d)
        # three visible vertical shut lines at u 0.27 / 0.434 / 0.689
        for u in (0.27, 0.434, 0.689):
            t.rect(u - 0.013, 0.03, u + 0.010, 0.97, sage_d)
            t.rect(u + 0.010, 0.03, u + 0.026, 0.97, sage_l)
        # body crease line at v 0.46
        t.rect(0.0, 0.445, 1.0, 0.47, sage_d)
        t.rect(0.0, 0.47, 1.0, 0.486, sage_l)
        # primer + rust chips along the sill / lower doors (hard-edged)
        t.primer_chip(0.06, 0.86, 0.15, 0.95)
        t.chip(0.18, 0.89, 0.26, 0.97)
        t.primer_chip(0.48, 0.88, 0.58, 0.97)
        t.chip(0.72, 0.86, 0.80, 0.94)
        t.primer_chip(0.86, 0.90, 0.93, 0.97)
    elif style == "hood":
        t.bands(sage_b, sage_l, sage_d)
        t.primer_chip(0.10, 0.04, 0.20, 0.14)
        t.chip(0.62, 0.05, 0.72, 0.13)
        t.chip(0.34, 0.80, 0.44, 0.90)
    elif style == "fascia":
        t.bands(sage_b, sage_l, sage_d, tall=True)
        t.primer_chip(0.06, 0.86, 0.16, 0.96)
        t.chip(0.76, 0.88, 0.86, 0.96)
    elif style == "roof":
        t.bands(sage_b, sage_l, sage_d)
    elif style == "pillar":
        # dark window surround, crisp against the sage body
        t.bands(rub_b, rub_l, rub_d)
        t.rect(0.0, 0.44, 1.0, 0.47, rub_d)
        t.rect(0.0, 0.47, 1.0, 0.485, rub_l)
    elif style == "tailgate":
        t.bands(sage_b, sage_l, sage_d, tall=True)
        t.primer_chip(0.08, 0.86, 0.18, 0.95)
        t.chip(0.66, 0.87, 0.78, 0.95)
        t.chip(0.40, 0.89, 0.48, 0.96)
    elif style == "grille_h":
        t.bands(PAL["grille"], PAL["grille_lt"], PAL["grille_dk"])
        # horizontal dark backing grooves between the raised trim slats
        for v in (0.14, 0.32, 0.50, 0.68, 0.86):
            t.rect(0.10, v - 0.035, 0.90, v + 0.035, PAL["grille_dk"])
            t.rect(0.10, v - 0.035, 0.90, v - 0.015, PAL["grille_lt"])
    elif style == "grille_slat":
        t.bands(trim_b, trim_l, trim_d)
        t.rect(0.0, 0.20, 1.0, 0.30, trim_l)
        t.rect(0.0, 0.68, 1.0, 0.78, trim_d)
    elif style == "headlight":
        # cream round-square lens in a dark bezel, amber outer corner strip
        t.rect(0, 0, 1, 1, steel_d)
        t.rect(0.10, 0.10, 0.90, 0.90, PAL["plate"])
        t.rect(0.10, 0.10, 0.90, 0.22, PAL["plate_lt"])
        t.rect(0.10, 0.62, 0.90, 0.74, PAL["plate_lt"])
        t.rect(0.10, 0.78, 0.90, 0.90, PAL["plate_dk"])
        if name.endswith("_L"):
            t.rect(0.10, 0.10, 0.24, 0.90, PAL["ochre"])
            t.rect(0.10, 0.10, 0.17, 0.90, PAL["ochre_lt"])
            t.rect(0.19, 0.10, 0.24, 0.90, PAL["ochre_dk"])
        else:
            t.rect(0.76, 0.10, 0.90, 0.90, PAL["ochre"])
            t.rect(0.83, 0.10, 0.90, 0.90, PAL["ochre_lt"])
            t.rect(0.76, 0.10, 0.81, 0.90, PAL["ochre_dk"])
    elif style == "turn":
        t.bands(PAL["ochre"], PAL["ochre_lt"], PAL["ochre_dk"])
        t.rect(0.12, 0.38, 0.88, 0.50, PAL["ochre_lt"])
    elif style == "bumper":
        t.bands(steel_b, steel_l, steel_d)
        t.rect(0.04, 0.28, 0.96, 0.34, steel_d)
        t.rect(0.04, 0.34, 0.96, 0.38, steel_l)
        t.rect(0.04, 0.66, 0.96, 0.72, steel_d)
        t.rect(0.04, 0.72, 0.96, 0.76, steel_l)
    elif style == "bullbar":
        t.bands(rub_b, rub_l, rub_d)
        t.rect(0.0, 0.18, 1.0, 0.26, steel_d)
        t.rect(0.0, 0.70, 1.0, 0.78, rub_d)
    elif style == "plate":
        t.bands(PAL["plate"], PAL["plate_lt"], PAL["plate_dk"])
        # 2 px frame and 2 corner bolt dots only; no lettering
        t.d.rectangle([t.P(0.025, 0.025), t.P(0.975, 0.975)], outline=PAL["plate_dk"], width=2)
        t.ell(0.15, 0.20, 0.022, PAL["plate_dk"])
        t.ell(0.85, 0.80, 0.022, PAL["plate_dk"])
    elif style == "tail_light":
        # tile v=0 is the top of the prism: amber upper lens, red lower lens
        t.rect(0, 0, 1, 1, PAL["brick"])
        t.rect(0, 0, 1, 0.28, PAL["ochre"])
        t.rect(0, 0, 1, 0.07, PAL["ochre_lt"])
        t.rect(0, 0.20, 1, 0.28, PAL["ochre_dk"])
        t.rect(0, 0.28, 1, 0.34, trim_d)
        t.rect(0, 0.34, 1, 0.375, trim_l)
        t.rect(0, 0.375, 1, 0.44, PAL["brick_lt"])
        t.rect(0, 0.44, 1, 1.0, PAL["brick"])
        t.rect(0, 0.84, 1, 1.0, PAL["brick_dk"])
    elif style in ("glass", "glass_side", "glass_rear"):
        t.bands(PAL["glass"], PAL["glass_lt"], PAL["glass_dk"])
        t.rect(0.04, 0.32, 0.96, 0.40, PAL["glass_lt"])
        t.rect(0.04, 0.52, 0.96, 0.56, PAL["glass_dk"])
    elif style in ("belt_trim", "door_seam"):
        t.bands(trim_b, trim_l, trim_d)
        t.rect(0.04, 0.44, 0.96, 0.50, trim_d)
        t.rect(0.04, 0.58, 0.96, 0.62, trim_l)
    elif style == "handle":
        t.bands(rub_b, rub_l, rub_d)
        t.rect(0.10, 0.42, 0.90, 0.54, rub_l)
        t.rect(0.10, 0.54, 0.90, 0.58, rub_d)
    elif style == "mirror":
        t.rect(0, 0, 1, 1, trim_b)
        t.rect(0, 0, 1, 0.14, trim_l)
        t.rect(0, 0.86, 1, 1, trim_d)
        t.rect(0.12, 0.16, 0.88, 0.84, PAL["mirror_glass"])
        t.rect(0.12, 0.26, 0.88, 0.38, PAL["mirror_lt"])
        t.rect(0.12, 0.68, 0.88, 0.84, PAL["mirror_dk"])
    elif style == "mirror_arm":
        t.bands(trim_b, trim_l, trim_d)
        t.rect(0.10, 0.42, 0.90, 0.54, trim_l)
        t.rect(0.10, 0.54, 0.90, 0.58, trim_d)
    elif style == "side_step":
        t.bands(rub_b, rub_l, rub_d)
        t.rect(0.02, 0.30, 0.98, 0.36, rub_d)
        t.rect(0.02, 0.36, 0.98, 0.42, rub_l)
        t.rect(0.02, 0.66, 0.98, 0.72, rub_d)
        t.rect(0.02, 0.72, 0.98, 0.78, rub_l)
    elif style == "arch_trim":
        t.bands(rub_b, rub_l, rub_d)
        t.rect(0.04, 0.34, 0.96, 0.40, rub_d)
        t.rect(0.04, 0.65, 0.96, 0.70, rub_l)
    elif style == "axle":
        t.bands(trim_b, trim_l, trim_d)
        t.rect(0.06, 0.34, 0.94, 0.40, trim_d)
        t.rect(0.06, 0.64, 0.94, 0.68, trim_l)
    elif style == "tow":
        t.bands(steel_b, steel_l, steel_d)
        t.rect(0.12, 0.38, 0.88, 0.50, steel_l)
    elif style == "mudflap":
        t.bands(rub_b, rub_l, rub_d)
        t.rect(0.06, 0.34, 0.94, 0.40, rub_d)
        t.rect(0.06, 0.64, 0.94, 0.68, rub_l)
    elif style == "rack":
        t.bands(rub_b, rub_l, rub_d)
        t.rect(0.0, 0.24, 1.0, 0.32, rub_l)
        t.rect(0.0, 0.68, 1.0, 0.76, rub_d)
    elif style == "cargo_bag":
        t.bands(PAL["cargo"], PAL["cargo_lt"], PAL["cargo_dk"], tall=True)
        # dark canvas straps and a small steel buckle; no lettering
        for u in (0.26, 0.74):
            t.rect(u - 0.055, 0.04, u + 0.055, 0.96, trim_d)
            t.rect(u - 0.055, 0.04, u - 0.025, 0.96, trim_l)
        t.rect(0.20, 0.46, 0.80, 0.54, trim_d)
        t.rect(0.42, 0.44, 0.58, 0.56, steel_b)
        t.rect(0.42, 0.44, 0.58, 0.48, steel_l)
    elif style == "jerrycan":
        t.bands(PAL["blue"], PAL["blue_lt"], PAL["blue_dk"], tall=True)
        # raised side panel, cap and handle marks; no lettering
        t.rect(0.12, 0.16, 0.88, 0.82, PAL["blue"])
        t.rect(0.12, 0.16, 0.88, 0.24, PAL["blue_lt"])
        t.rect(0.12, 0.74, 0.88, 0.82, PAL["blue_dk"])
        t.rect(0.36, 0.04, 0.64, 0.16, PAL["blue_lt"])
        t.rect(0.42, 0.06, 0.58, 0.14, PAL["blue_dk"])
        t.rect(0.06, 0.44, 0.94, 0.50, PAL["blue_lt"])
        t.rect(0.06, 0.50, 0.94, 0.54, PAL["blue_dk"])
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
        t.rect(0, 0.50, 1, 0.60, rub_l)
        t.rect(0, 0.60, 1, 0.84, rub_b)
        t.rect(0, 0.84, 1, 0.88, rub_l)
        t.rect(0, 0.88, 1, 0.95, ink)
        t.rect(0, 0.95, 1, 1.0, rub_d)
        t.line([(0, 0.60), (1, 0.60)], rub_d, 0.03)
    elif style == "rim":
        # top half (v 0..0.5) = rim barrel; bottom half (v 0.5..1) = radial cap
        # dull steel: dark dish + steel 5 spokes, small highlights only
        t.rect(0, 0, 1, 0.5, steel_d)
        t.rect(0, 0.0, 1, 0.14, steel_b)
        t.rect(0, 0.20, 1, 0.32, steel_b)
        t.rect(0, 0.40, 1, 0.5, steel_d)
        t.rect(0, 0.5, 1, 1.0, steel_d)
        t.rect(0, 0.86, 1, 0.94, steel_b)
        t.rect(0, 0.94, 1, 1.0, steel_d)
        # five radial steel spokes on the dark dish (u = angle, v = radius)
        for i in range(5):
            u = (i + 0.5) / 5.0
            t.rect(u - 0.06, 0.60, u + 0.06, 0.90, steel_b)
            t.rect(u - 0.06, 0.60, u - 0.02, 0.90, steel_l)
            t.rect(u + 0.03, 0.60, u + 0.06, 0.90, steel_d)
        t.rect(0, 0.50, 1, 0.62, steel_b)
        t.rect(0, 0.52, 1, 0.56, steel_l)
        t.rect(0, 0.58, 1, 0.62, steel_d)
    elif style == "spare_tyre":
        # top half = tread strip on the cylinder rim; bottom half = sidewall rings
        t.rect(0, 0, 1, 0.5, rub_b)
        t.rect(0, 0, 1, 0.12, rub_l)
        for i in range(12):
            u = i / 12.0
            t.rect(u + 0.015, 0.16, u + 0.060, 0.40, rub_l if i % 2 == 0 else rub_d)
        t.rect(0, 0.5, 1, 1.0, rub_b)
        t.rect(0, 0.76, 1, 0.86, rub_l)
        t.rect(0, 0.86, 1, 0.95, ink)
        t.rect(0, 0.95, 1, 1.0, rub_d)
        t.rect(0, 0.5, 1, 0.56, rub_d)
    elif style == "spare_rim":
        # top half = barrel; bottom half = real 5-spoke wheel face (u = angle,
        # v 0.5 = hub centre, v 1 = outer lip): dull steel dish, 5 radial spokes
        t.rect(0, 0, 1, 1, steel_d)
        t.rect(0, 0, 1, 0.12, steel_b)
        t.rect(0, 0.40, 1, 0.5, steel_b)
        t.rect(0, 0.5, 1, 0.64, steel_b)
        t.rect(0, 0.50, 1, 0.545, steel_l)
        t.rect(0, 0.60, 1, 0.64, steel_d)
        for i in range(5):
            u = (i + 0.5) / 5.0
            t.rect(u - 0.07, 0.62, u + 0.07, 0.92, steel_b)
            t.rect(u - 0.07, 0.62, u - 0.03, 0.92, steel_l)
            t.rect(u + 0.035, 0.62, u + 0.07, 0.92, steel_d)
        t.rect(0, 0.90, 1, 0.97, steel_b)
        t.rect(0, 0.97, 1, 1.0, steel_d)
    else:
        t.bands(sage_b, sage_l, sage_d)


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
