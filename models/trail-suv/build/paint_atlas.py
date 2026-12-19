"""Clean hand-painted 1024 px atlas for trail-suv (system Python + PIL).

One square tile per part (116 tiles), 3 hard horizontal value bands plus crisp
seams, hardware marks, primer/rust chips, cargo straps and jerry-can details.
No diagonal wedges, no per-tile ink frames, no hatching, blobs, smears, cracks,
lettering or near-black pixels. Palette from Drive sheet
roger-trail-suv-ref-sheet.jpg.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "trail-suv-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def shade(c, f):
    return tuple(max(48, min(230, int(round(v * f)))) for v in c)


PAL = dict(
    olive=H(L.OLIVE), olive_lt=H(L.OLIVE_LT), olive_dk=H(L.OLIVE_DK),
    cream=H(L.CREAM), cream_lt=H("D6CFB8"), cream_dk=H("A69E8A"),
    steel=H(L.STEEL), steel_lt=H(L.STEEL_LT), steel_dk=H(L.STEEL_DK),
    rimk=H(L.RIMK), rimk_lt=H("A6A28C"), rimk_dk=H("69664F"),
    trim=H(L.TRIM), trim_lt=H(L.TRIM_LT), trim_dk=H(L.TRIM_DK),
    rubber=H(L.RUBBER), rubber_lt=H(L.RUBBER_LT), rubber_dk=H(L.RUBBER_DK),
    glass=H(L.GLASS), glass_lt=H("A6B1AA"), glass_dk=H("5F6E6E"),
    brick=H(L.BRICK), brick_lt=H("AD5E4C"), brick_dk=H("6A332A"),
    ochre=H(L.OCHRE), ochre_lt=H("D0A65C"), ochre_dk=H("866530"),
    grille=H(L.GRILLE), grille_lt=H("837D72"), grille_dk=H("55504A"),
    plate=H(L.PLATE), plate_lt=H("D8CEB6"), plate_dk=H("A0957E"),
    redcan=H(L.REDCAN), redcan_lt=H("B96A52"), redcan_dk=H("7B3D2E"),
    cargo=H(L.CARGO), cargo_lt=H("887E6D"), cargo_dk=H("564F44"),
    rust=H("9A5636"), rust_dk=H("703A26"), rust_lt=H("B86E48"),
    primer=H("8C8578"), primer_lt=H("A79F90"), primer_dk=H("6E685C"),
    mirror_glass=H("9FA8A4"), mirror_lt=H("B4BDB8"), mirror_dk=H("7C8884"),
    ink=H("3B3028"), bg=H("66625A"),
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
        self.d.line([self.P(u, v) for u, v in pts], fill=c, width=max(1, int(round(w * min(self.w, self.h)))))

    def ell(self, cu, cv, ru, c, rv=None):
        x, y = self.P(cu, cv)
        rx = ru * self.w
        ry = (ru if rv is None else rv) * self.h
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=c)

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
        if (u1 - u0) > 0.06 and (v1 - v0) > 0.05:
            self.chip(u0 + 0.012, v0 + 0.008, u1 - 0.01, v1 - 0.008)


def paint_tile(name, rect):
    p = L.PART_BY_NAME[name]
    style = p[7].get("style", "body")
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect)
    ink = PAL["ink"]

    ol_b, ol_l, ol_d = PAL["olive"], PAL["olive_lt"], PAL["olive_dk"]
    st_b, st_l, st_d = PAL["steel"], PAL["steel_lt"], PAL["steel_dk"]
    tr_b, tr_l, tr_d = PAL["trim"], PAL["trim_lt"], PAL["trim_dk"]
    rb_b, rb_l, rb_d = PAL["rubber"], PAL["rubber_lt"], PAL["rubber_dk"]
    rk_b, rk_l, rk_d = PAL["rimk"], PAL["rimk_lt"], PAL["rimk_dk"]

    if style == "body":
        t.bands(ol_b, ol_l, ol_d)
        # three visible vertical shut lines at u 0.255 / 0.429 / 0.707
        for u in (0.255, 0.429, 0.707):
            t.rect(u - 0.013, 0.03, u + 0.010, 0.97, ol_d)
            t.rect(u + 0.010, 0.03, u + 0.026, 0.97, ol_l)
        # body crease at v 0.46
        t.rect(0.0, 0.445, 1.0, 0.47, ol_d)
        t.rect(0.0, 0.47, 1.0, 0.486, ol_l)
        # primer + rust chips along the sills / door bottoms
        t.primer_chip(0.05, 0.86, 0.14, 0.95)
        t.chip(0.17, 0.89, 0.25, 0.97)
        t.primer_chip(0.47, 0.88, 0.57, 0.97)
        t.chip(0.74, 0.86, 0.82, 0.94)
        t.primer_chip(0.87, 0.90, 0.94, 0.97)
        t.chip(0.31, 0.30, 0.37, 0.36)
    elif style == "hood":
        t.bands(ol_b, ol_l, ol_d)
        t.primer_chip(0.10, 0.05, 0.21, 0.15)
        t.chip(0.60, 0.06, 0.70, 0.14)
        t.chip(0.34, 0.80, 0.44, 0.90)
    elif style == "fascia":
        t.bands(ol_b, ol_l, ol_d, tall=True)
        t.primer_chip(0.05, 0.86, 0.15, 0.96)
        t.chip(0.78, 0.88, 0.88, 0.96)
    elif style == "wing":
        t.bands(ol_b, ol_l, ol_d)
        t.chip(0.62, 0.78, 0.74, 0.90)
        t.primer_chip(0.14, 0.80, 0.24, 0.90)
    elif style == "panel":
        t.bands(ol_b, ol_l, ol_d)
        t.rect(0.0, 0.445, 1.0, 0.47, ol_d)
        t.rect(0.0, 0.47, 1.0, 0.486, ol_l)
        t.primer_chip(0.10, 0.84, 0.20, 0.93)
        t.chip(0.62, 0.86, 0.72, 0.94)
    elif style == "roof":
        # worn cream hardtop with primer + rust patches (sheet roof wear)
        t.bands(PAL["cream"], PAL["cream_lt"], PAL["cream_dk"], tall=True)
        t.primer_chip(0.08, 0.08, 0.20, 0.17)
        t.chip(0.56, 0.06, 0.66, 0.14)
        t.chip(0.30, 0.62, 0.40, 0.70)
        t.primer_chip(0.74, 0.70, 0.84, 0.79)
        t.chip(0.48, 0.84, 0.56, 0.92)
    elif style == "cowl":
        t.bands(tr_b, tr_l, tr_d)
        t.rect(0.0, 0.44, 1.0, 0.47, tr_d)
    elif style == "pillar":
        t.bands(rb_b, rb_l, rb_d)
        t.rect(0.0, 0.44, 1.0, 0.47, rb_d)
        t.rect(0.0, 0.47, 1.0, 0.485, rb_l)
    elif style == "tailgate":
        t.bands(ol_b, ol_l, ol_d, tall=True)
        t.primer_chip(0.08, 0.86, 0.18, 0.95)
        t.chip(0.66, 0.87, 0.78, 0.95)
        t.chip(0.40, 0.89, 0.48, 0.96)
    elif style == "grille_h":
        t.bands(PAL["grille"], PAL["grille_lt"], PAL["grille_dk"])
        for v in (0.14, 0.31, 0.48, 0.65, 0.82):
            t.rect(0.08, v - 0.035, 0.92, v + 0.035, PAL["grille_dk"])
            t.rect(0.08, v - 0.035, 0.92, v - 0.015, PAL["grille_lt"])
    elif style == "grille_slat":
        t.bands(tr_b, tr_l, tr_d)
        t.rect(0.0, 0.20, 1.0, 0.30, tr_l)
        t.rect(0.0, 0.68, 1.0, 0.78, tr_d)
    elif style == "headlight":
        # dark rounded bezel, round cream lens, small amber indicator below
        t.bands(PAL["steel_dk"], PAL["trim"], PAL["trim_dk"])
        t.ell(0.50, 0.44, 0.34, PAL["trim_dk"])
        t.ell(0.50, 0.44, 0.29, PAL["plate"])
        t.ell(0.45, 0.37, 0.13, PAL["plate_lt"])
        t.ell(0.57, 0.52, 0.09, PAL["plate_dk"]) if False else None
        t.rect(0.34, 0.60, 0.66, 0.695, PAL["plate_dk"])
        t.rect(0.34, 0.60, 0.66, 0.64, PAL["plate"])
        t.ell(0.50, 0.84, 0.10, PAL["ochre_dk"])
        t.ell(0.50, 0.84, 0.075, PAL["ochre"])
        t.ell(0.47, 0.81, 0.03, PAL["ochre_lt"])
    elif style == "turn":
        t.bands(PAL["ochre"], PAL["ochre_lt"], PAL["ochre_dk"])
        t.rect(0.12, 0.38, 0.88, 0.50, PAL["ochre_lt"])
    elif style == "bumper":
        t.bands(st_b, st_l, st_d)
        t.rect(0.04, 0.28, 0.96, 0.34, st_d)
        t.rect(0.04, 0.34, 0.96, 0.38, st_l)
        t.rect(0.04, 0.66, 0.96, 0.72, st_d)
        t.rect(0.04, 0.72, 0.96, 0.76, st_l)
    elif style == "plate":
        t.bands(PAL["plate"], PAL["plate_lt"], PAL["plate_dk"])
        t.d.rectangle([t.P(0.025, 0.025), t.P(0.975, 0.975)], outline=PAL["plate_dk"], width=2)
        t.ell(0.15, 0.20, 0.022, PAL["plate_dk"])
        t.ell(0.85, 0.80, 0.022, PAL["plate_dk"])
    elif style == "tail_light":
        # tile v=0 is the top of the prism: amber upper lens, red lower lens
        t.rect(0, 0, 1, 1, PAL["brick"])
        t.rect(0, 0, 1, 0.30, PAL["ochre"])
        t.rect(0, 0, 1, 0.08, PAL["ochre_lt"])
        t.rect(0, 0.22, 1, 0.30, PAL["ochre_dk"])
        t.rect(0, 0.30, 1, 0.37, tr_d)
        t.rect(0, 0.37, 1, 0.40, tr_l)
        t.rect(0, 0.40, 1, 0.46, PAL["brick_lt"])
        t.rect(0, 0.46, 1, 1.0, PAL["brick"])
        t.rect(0, 0.84, 1, 1.0, PAL["brick_dk"])
    elif style in ("glass", "glass_side", "glass_rear"):
        t.bands(PAL["glass"], PAL["glass_lt"], PAL["glass_dk"])
        t.rect(0.04, 0.32, 0.96, 0.40, PAL["glass_lt"])
        t.rect(0.04, 0.52, 0.96, 0.56, PAL["glass_dk"])
    elif style in ("belt_trim", "door_seam"):
        t.bands(tr_b, tr_l, tr_d)
        t.rect(0.04, 0.44, 0.96, 0.50, tr_d)
        t.rect(0.04, 0.58, 0.96, 0.62, tr_l)
    elif style == "handle":
        t.bands(rb_b, rb_l, rb_d)
        t.rect(0.10, 0.42, 0.90, 0.54, rb_l)
        t.rect(0.10, 0.54, 0.90, 0.58, rb_d)
    elif style == "mirror":
        t.rect(0, 0, 1, 1, tr_b)
        t.rect(0, 0, 1, 0.14, tr_l)
        t.rect(0, 0.86, 1, 1, tr_d)
        t.rect(0.12, 0.16, 0.88, 0.84, PAL["mirror_glass"])
        t.rect(0.12, 0.26, 0.88, 0.38, PAL["mirror_lt"])
        t.rect(0.12, 0.68, 0.88, 0.84, PAL["mirror_dk"])
    elif style == "mirror_arm":
        t.bands(tr_b, tr_l, tr_d)
        t.rect(0.10, 0.42, 0.90, 0.54, tr_l)
        t.rect(0.10, 0.54, 0.90, 0.58, tr_d)
    elif style == "fuel_cap":
        t.bands(rb_b, rb_l, rb_d)
        t.ell(0.50, 0.50, 0.36, tr_d)
        t.ell(0.50, 0.50, 0.29, ol_b)
        t.ell(0.44, 0.42, 0.10, ol_l)
        t.rect(0.22, 0.48, 0.78, 0.52, tr_d)
    elif style == "snorkel":
        t.bands(rb_b, rb_l, rb_d)
        t.rect(0.0, 0.22, 1.0, 0.30, PAL["steel_dk"])
        t.rect(0.0, 0.22, 1.0, 0.25, PAL["steel"])
        t.rect(0.0, 0.70, 1.0, 0.78, st_d)
        t.rect(0.0, 0.70, 1.0, 0.73, st_b)
    elif style == "snorkel_head":
        t.bands(rb_b, rb_l, rb_d)
        t.rect(0.12, 0.32, 0.88, 0.60, rb_d)
        t.rect(0.12, 0.32, 0.88, 0.38, tr_d)
        t.rect(0.12, 0.70, 0.88, 0.78, rb_l)
    elif style == "arch_trim":
        t.bands(rb_b, rb_l, rb_d)
        t.rect(0.04, 0.34, 0.96, 0.40, rb_d)
        t.rect(0.04, 0.65, 0.96, 0.70, rb_l)
    elif style == "axle":
        t.bands(tr_b, tr_l, tr_d)
        t.rect(0.06, 0.34, 0.94, 0.40, tr_d)
        t.rect(0.06, 0.64, 0.94, 0.68, tr_l)
    elif style == "tow":
        t.bands(st_b, st_l, st_d)
        t.rect(0.12, 0.38, 0.88, 0.50, st_l)
    elif style == "mudflap":
        t.bands(rb_b, rb_l, rb_d)
        t.rect(0.06, 0.34, 0.94, 0.40, rb_d)
        t.rect(0.06, 0.64, 0.94, 0.68, rb_l)
    elif style == "rack":
        t.bands(rb_b, rb_l, rb_d)
        t.rect(0.0, 0.24, 1.0, 0.32, rb_l)
        t.rect(0.0, 0.68, 1.0, 0.76, rb_d)
    elif style == "cargo_roll":
        # dark canvas bedroll with two tan straps and small buckles
        t.bands(PAL["cargo"], PAL["cargo_lt"], PAL["cargo_dk"], tall=True)
        for u in (0.30, 0.70):
            t.rect(u - 0.05, 0.04, u + 0.05, 0.96, PAL["cargo_dk"])
            t.rect(u - 0.05, 0.04, u - 0.02, 0.96, PAL["cargo_lt"])
        t.rect(0.10, 0.46, 0.90, 0.50, PAL["cargo_lt"])
        t.rect(0.10, 0.50, 0.90, 0.54, PAL["cargo_dk"])
    elif style == "jerrycan":
        # upright rust-red can: raised side panel, cap, handle slot; no text
        t.bands(PAL["redcan"], PAL["redcan_lt"], PAL["redcan_dk"], tall=True)
        t.rect(0.14, 0.20, 0.86, 0.78, PAL["redcan"])
        t.rect(0.14, 0.20, 0.86, 0.27, PAL["redcan_lt"])
        t.rect(0.14, 0.71, 0.86, 0.78, PAL["redcan_dk"])
        t.rect(0.30, 0.04, 0.50, 0.14, PAL["redcan_lt"])
        t.rect(0.32, 0.06, 0.48, 0.12, PAL["redcan_dk"])
        t.rect(0.60, 0.06, 0.84, 0.13, PAL["redcan_dk"])
        t.rect(0.08, 0.44, 0.92, 0.48, PAL["redcan_lt"])
        t.rect(0.08, 0.48, 0.92, 0.52, PAL["redcan_dk"])
    elif style == "tyre":
        # top half (v 0..0.5) = tread strip; bottom half (v 0.5..1) = sidewall
        t.rect(0, 0, 1, 0.5, rb_b)
        t.rect(0, 0, 1, 0.10, rb_l)
        t.rect(0, 0.40, 1, 0.5, rb_d)
        for i in range(12):
            u = i / 12.0
            c = rb_l if i % 2 == 0 else rb_d
            t.rect(u + 0.015, 0.14, u + 0.060, 0.38, c)
        t.line([(0, 0.12), (1, 0.12)], rb_d, 0.02)
        t.line([(0, 0.40), (1, 0.40)], rb_d, 0.025)
        t.rect(0, 0.50, 1, 0.60, rb_l)
        t.rect(0, 0.60, 1, 0.84, rb_b)
        t.rect(0, 0.84, 1, 0.88, rb_l)
        t.rect(0, 0.88, 1, 0.95, ink)
        t.rect(0, 0.95, 1, 1.0, rb_d)
        t.line([(0, 0.60), (1, 0.60)], rb_d, 0.03)
    elif style == "rim":
        # top half = barrel; bottom half = khaki steel wheel face (u = angle,
        # v 0.5 hub centre .. 1 outer lip): 5 dark slots + dark hub, highlights
        t.rect(0, 0, 1, 0.5, rk_d)
        t.rect(0, 0.0, 1, 0.14, rk_b)
        t.rect(0, 0.20, 1, 0.32, rk_b)
        t.rect(0, 0.40, 1, 0.5, rk_d)
        t.rect(0, 0.5, 1, 1.0, rk_b)
        t.rect(0, 0.50, 1, 0.60, rk_d)
        t.rect(0, 0.50, 1, 0.535, rk_l)
        for i in range(5):
            u = (i + 0.5) / 5.0
            t.rect(u - 0.085, 0.66, u + 0.085, 0.84, tr_d)
            t.rect(u - 0.085, 0.66, u + 0.085, 0.695, st_b)
            t.rect(u - 0.085, 0.66, u - 0.055, 0.84, rk_l)
        t.rect(0, 0.88, 1, 0.94, rk_l)
        t.rect(0, 0.94, 1, 1.0, rk_d)
    elif style == "spare_tyre":
        t.rect(0, 0, 1, 0.5, rb_b)
        t.rect(0, 0, 1, 0.12, rb_l)
        for i in range(12):
            u = i / 12.0
            t.rect(u + 0.015, 0.16, u + 0.060, 0.40, rb_l if i % 2 == 0 else rb_d)
        t.rect(0, 0.5, 1, 1.0, rb_b)
        t.rect(0, 0.76, 1, 0.86, rb_l)
        t.rect(0, 0.86, 1, 0.95, ink)
        t.rect(0, 0.95, 1, 1.0, rb_d)
        t.rect(0, 0.5, 1, 0.56, rb_d)
    elif style == "spare_rim":
        # top half = barrel; bottom half = 5-slot khaki steel wheel face
        t.rect(0, 0, 1, 1, rk_d)
        t.rect(0, 0, 1, 0.12, rk_b)
        t.rect(0, 0.40, 1, 0.5, rk_b)
        t.rect(0, 0.5, 1, 1.0, rk_b)
        t.rect(0, 0.50, 1, 0.62, rk_d)
        t.rect(0, 0.50, 1, 0.545, rk_l)
        t.rect(0, 0.58, 1, 0.62, rk_d)
        for i in range(5):
            u = (i + 0.5) / 5.0
            t.rect(u - 0.09, 0.68, u + 0.09, 0.86, tr_d)
            t.rect(u - 0.09, 0.68, u + 0.09, 0.715, st_b)
            t.rect(u - 0.09, 0.68, u - 0.06, 0.86, rk_l)
        t.rect(0, 0.90, 1, 0.97, rk_l)
        t.rect(0, 0.97, 1, 1.0, rk_d)
    else:
        t.bands(ol_b, ol_l, ol_d)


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
