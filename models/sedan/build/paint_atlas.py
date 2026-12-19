"""Clean hand-painted 1024 px atlas for sedan (system Python + PIL).

One square tile per part (63 tiles), 3 hard horizontal value bands plus crisp
seams, hardware marks and clean rust chips only. No diagonal wedges, no
per-tile ink frames, no hatching, blobs, smears, cracks, lettering or
near-black pixels. Palette from Drive sheet 02 SEDAN, inside the new-set luma
band.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "sedan-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def shade(c, f):
    return tuple(max(48, min(230, int(round(v * f)))) for v in c)


PAL = dict(
    sage=H(L.SAGE), steel=H(L.STEEL), trim=H(L.TRIM), rubber=H(L.RUBBER),
    glass=H(L.GLASS), ochre=H(L.OCHRE), brick=H(L.BRICK), grille=H(L.GRILLE),
    plate=H(L.PLATE),
    # sage: #8A9C84 / #9FB098 / #6E7F6A (tile mean 124-134)
    sage_lt=H("97A78F"), sage_dk=H("64745E"),
    steel_lt=H("A5A8A0"), steel_dk=H("5A5E5C"), dust=H("8A7A64"),
    trim_lt=H("8A8174"), trim_dk=H("524B43"),
    rubber_lt=H("7A756C"), rubber_dk=H("4A4640"),
    glass_lt=H("A6B1AA"), glass_dk=H("5F6E6E"),
    ochre_lt=H("D0A65C"), ochre_dk=H("866530"),
    brick_lt=H("AD5E4C"), brick_dk=H("6A332A"),
    grille_lt=H("837D72"), grille_dk=H("55504A"),
    plate_lt=H("D8CEB6"), plate_dk=H("A0957E"),
    rust=H("9A5636"), rust_dk=H("703A26"), rust_lt=H("B86E48"),
    mirror_glass=H("9FA8A4"), mirror_lt=H("B4BDB8"), mirror_dk=H("7C8884"),
    ink=H("3B3028"), bg=H("5E574E"),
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

    def bands(self, base, light, dark, tall=False):
        """Three flat horizontal bands with crisp 2 px edges (no diagonal)."""
        self.rect(0, 0, 1, 1, base)
        lh = 0.26 if tall else 0.16
        d0 = 0.52 if tall else 0.56
        self.rect(0, 0, 1, lh, light)
        self.rect(0, d0, 1, 1, dark)
        self.d.line([self.P(0, lh), self.P(1, lh)], fill=shade(light, 0.90), width=2)
        self.d.line([self.P(0, d0), self.P(1, d0)], fill=shade(dark, 1.08), width=2)

    def chip(self, u0, v0, u1, v1):
        """Hard-edged rust chip: light upper facet, dark lower bevel."""
        self.poly([(u0, v0), (u1, v0), (u1 - 0.014, v1), (u0 + 0.008, v1)], PAL["rust"])
        vm = v0 + (v1 - v0) * 0.40
        self.poly([(u0, v0), (u1, v0), (u1 - 0.006, vm), (u0 + 0.004, vm)], PAL["rust_lt"])
        self.line([(u0 + 0.008, v1), (u1 - 0.014, v1)], PAL["rust_dk"], 0.022)


def paint_tile(name, rect):
    p = L.PART_BY_NAME[name]
    style = p[7].get("style", "body")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect)
    sb, sl, sd = PAL["sage"], PAL["sage_lt"], PAL["sage_dk"]
    stb, stl, std = PAL["steel"], PAL["steel_lt"], PAL["steel_dk"]
    tb, tl, td = PAL["trim"], PAL["trim_lt"], PAL["trim_dk"]
    rb, rl, rd = PAL["rubber"], PAL["rubber_lt"], PAL["rubber_dk"]
    ink = PAL["ink"]

    if style == "body":
        # 4-door lower body: two crisp door seams, crease, rust at rocker/sill
        t.bands(sb, sl, sd)
        t.rect(0.26, 0.03, 0.30, 0.97, sd)
        t.rect(0.302, 0.03, 0.318, 0.97, sl)
        t.rect(0.58, 0.03, 0.62, 0.97, sd)
        t.rect(0.622, 0.03, 0.638, 0.97, sl)
        t.rect(0.0, 0.405, 1.0, 0.43, sd)
        t.rect(0.0, 0.43, 1.0, 0.446, sl)
        t.chip(0.06, 0.86, 0.18, 0.96)
        t.chip(0.36, 0.88, 0.46, 0.97)
        t.chip(0.70, 0.86, 0.82, 0.96)
        t.chip(0.88, 0.90, 0.96, 0.97)
    elif style == "belt":
        # cabin beltline with a thin bright window-sill trim strip
        t.bands(sb, sl, sd, tall=True)
        t.rect(0.0, 0.06, 1.0, 0.12, stl)
        t.rect(0.0, 0.12, 1.0, 0.15, std)
        t.chip(0.12, 0.86, 0.22, 0.95)
        t.chip(0.74, 0.88, 0.84, 0.96)
    elif style == "hood":
        t.bands(sb, sl, sd)
        # rust on the hood front edge (top of tile), 2 clean chips
        t.chip(0.10, 0.03, 0.24, 0.12)
        t.chip(0.66, 0.04, 0.78, 0.11)
    elif style == "trunk":
        t.bands(sb, sl, sd)
        # rust chips along the trunk rear/lower edge
        t.chip(0.08, 0.86, 0.20, 0.96)
        t.chip(0.66, 0.88, 0.80, 0.96)
    elif style in ("roof", "pillar"):
        t.bands(sb, sl, sd)
    elif style == "fascia":
        t.bands(sb, sl, sd, tall=True)
        t.chip(0.08, 0.88, 0.18, 0.96)
        t.chip(0.74, 0.87, 0.84, 0.95)
    elif style == "fender":
        t.bands(sb, sl, sd)
        # 3 separate chips on the arch lip (bottom edge), no full-width rust band
        t.chip(0.08, 0.82, 0.20, 0.94)
        t.chip(0.44, 0.86, 0.58, 0.96)
        t.chip(0.76, 0.84, 0.90, 0.95)
    elif style == "cowl":
        t.bands(tb, tl, td)
        # vent slots
        t.rect(0.08, 0.42, 0.92, 0.47, td)
        t.rect(0.08, 0.56, 0.92, 0.61, tl)
    elif style == "grille":
        t.bands(PAL["grille"], PAL["grille_lt"], PAL["grille_dk"])
        # dark horizontal slots + steel centre emblem
        for v in (0.18, 0.42, 0.66):
            t.rect(0.05, v, 0.95, v + 0.13, PAL["grille_dk"])
            t.rect(0.05, v + 0.13, 0.95, v + 0.16, PAL["grille_lt"])
        t.rect(0.455, 0.28, 0.545, 0.72, stb)
        t.rect(0.455, 0.28, 0.545, 0.34, stl)
        t.rect(0.492, 0.32, 0.508, 0.70, std)
    elif style == "grille_bar":
        t.bands(PAL["steel"], stl, std)
    elif style == "headlight":
        # yellowed lens, pale reflector band, no stripes
        t.rect(0, 0, 1, 1, PAL["plate"])
        t.rect(0, 0, 1, 0.16, PAL["plate_lt"])
        t.rect(0, 0.30, 1, 0.62, PAL["plate_lt"])
        t.rect(0, 0.76, 1, 1, PAL["plate_dk"])
    elif style == "turn":
        t.bands(PAL["ochre"], PAL["ochre_lt"], PAL["ochre_dk"])
        t.rect(0.10, 0.38, 0.90, 0.50, PAL["ochre_lt"])
    elif style == "tail_light":
        # muted red brick upper 2/3, ochre lower 1/3, dark divider
        t.rect(0, 0, 1, 1, PAL["brick"])
        t.rect(0, 0, 1, 0.14, PAL["brick_lt"])
        t.rect(0, 0.48, 1, 0.62, PAL["brick_dk"])
        t.rect(0, 0.62, 1, 0.725, td)
        t.rect(0, 0.725, 1, 1.0, PAL["ochre"])
        t.rect(0, 0.725, 1, 0.80, PAL["ochre_lt"])
        t.rect(0, 0.90, 1, 1.0, PAL["ochre_dk"])
    elif style in ("glass", "glass_rear", "glass_side"):
        t.bands(PAL["glass"], PAL["glass_lt"], PAL["glass_dk"])
        # one crisp horizontal reflection bar
        t.rect(0.04, 0.32, 0.96, 0.40, PAL["glass_lt"])
        t.rect(0.04, 0.52, 0.96, 0.56, PAL["glass_dk"])
    elif style == "bumper":
        t.bands(stb, stl, std)
        t.rect(0.04, 0.28, 0.96, 0.34, std)
        t.rect(0.04, 0.34, 0.96, 0.38, stl)
        t.rect(0.04, 0.66, 0.96, 0.72, std)
        t.rect(0.04, 0.72, 0.96, 0.76, stl)
    elif style in ("latch", "handle", "mirror_arm"):
        t.bands(stb, stl, std)
        t.rect(0.10, 0.42, 0.90, 0.54, stl)
        t.rect(0.10, 0.54, 0.90, 0.58, std)
    elif style == "plate":
        t.bands(PAL["plate"], PAL["plate_lt"], PAL["plate_dk"])
        t.d.rectangle([t.P(0.025, 0.025), t.P(0.975, 0.975)], outline=PAL["plate_dk"], width=2)
        t.ell(0.15, 0.20, 0.022, PAL["plate_dk"])
        t.ell(0.85, 0.80, 0.022, PAL["plate_dk"])
    elif style == "mirror":
        t.rect(0, 0, 1, 1, tb)
        t.rect(0, 0, 1, 0.14, tl)
        t.rect(0, 0.86, 1, 1, td)
        t.rect(0.12, 0.16, 0.88, 0.84, PAL["mirror_glass"])
        t.rect(0.12, 0.26, 0.88, 0.38, PAL["mirror_lt"])
        t.rect(0.12, 0.68, 0.88, 0.84, PAL["mirror_dk"])
    elif style in ("side_trim", "belt_trim"):
        t.bands(tb, tl, td)
        t.rect(0.04, 0.44, 0.96, 0.50, td)
        t.rect(0.04, 0.58, 0.96, 0.62, tl)
    elif style == "rear_trim":
        t.bands(tb, tl, td)
        t.rect(0.08, 0.42, 0.92, 0.58, PAL["brick"])
        t.rect(0.08, 0.42, 0.92, 0.46, PAL["brick_lt"])
    elif style == "exhaust":
        t.bands(tb, tl, td)
        t.rect(0.06, 0.34, 0.94, 0.40, td)
        t.rect(0.06, 0.64, 0.94, 0.68, tl)
    elif style == "axle":
        t.bands(tb, tl, td)
        t.rect(0.06, 0.34, 0.94, 0.40, td)
        t.rect(0.06, 0.64, 0.94, 0.68, tl)
    elif style == "tyre":
        # top half (v 0..0.5) = tread strip; bottom half (v 0.5..1) = sidewall
        t.rect(0, 0, 1, 0.5, rb)
        t.rect(0, 0, 1, 0.10, rl)
        t.rect(0, 0.40, 1, 0.5, rd)
        for i in range(12):
            u = i / 12.0
            c = rl if i % 2 == 0 else rd
            t.rect(u + 0.015, 0.14, u + 0.060, 0.38, c)
        t.line([(0, 0.12), (1, 0.12)], rd, 0.02)
        t.line([(0, 0.40), (1, 0.40)], rd, 0.025)
        t.rect(0, 0.50, 1, 0.60, rl)
        t.rect(0, 0.60, 1, 0.86, rb)
        t.rect(0, 0.86, 1, 0.90, rl)
        t.rect(0, 0.90, 1, 0.97, PAL["ink"])
        t.rect(0, 0.97, 1, 1.0, rd)
        t.line([(0, 0.60), (1, 0.60)], rd, 0.03)
    elif style == "rim":
        # top half (v 0..0.5) = rim barrel; bottom half (v 0.5..1) = radial cap
        t.rect(0, 0, 1, 0.5, stb)
        t.rect(0, 0.0, 1, 0.16, std)
        t.rect(0, 0.20, 1, 0.34, PAL["dust"])
        t.rect(0, 0.36, 1, 0.5, stl)
        t.rect(0, 0.5, 1, 1.0, stb)
        t.rect(0, 0.55, 1, 0.68, stl)
        t.rect(0, 0.68, 1, 0.80, PAL["dust"])
        t.rect(0, 0.80, 1, 0.90, stb)
        for i in range(5):
            u = (i + 0.5) / 5.0
            t.rect(u - 0.045, 0.80, u + 0.045, 0.94, stl)
        t.rect(0, 0.94, 1, 1.0, ink)
        t.rect(0.44, 0.58, 0.56, 0.66, std)
    else:
        t.bands(sb, sl, sd)


IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), PAL["bg"])
for _p in L.PARTS:
    _name = _p[0]
    _tx, _ty, _s = L.TILES[_name]
    paint_tile(_name, (_tx, _ty, _tx + _s, _ty + _s))
IMG.save(OUT, optimize=True)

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
