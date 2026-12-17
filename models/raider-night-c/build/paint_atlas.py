"""Paint the raider-night-c 1024 px atlas (hand-painted ink-and-paint tiles).

Run: python models/raider-night-c-build/paint_atlas.py
Writes raider-night-c-paint.png next to this file. Each part gets its own tile
painted on a sub-image and pasted at L.TILES, so nothing bleeds between tiles.
Every tile/face region gets 3 hard value bands + hatching, plus the palette
marks from models/specs/raider-night-c.md (balaclava eye slit, knee patch, wool
mitts, tan field jacket with olive pockets and cuffs, hood folds, mask stripe,
olive pack, wood rifle stock and fore-end, dark receiver, steel barrel, scope).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(HERE, "raider-night-c-paint.png")
WHITE = (255, 255, 255)


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[k] + (b[k] - a[k]) * t)) for k in range(3))


INK = H("2A1C14")
PAL = dict(
    charcoal=H("2E2E2C"), balaclava=H("3B3F3D"), slit=H("B5805A"),
    asphalt=H("3A4448"), olive=H("6E7048"), boot=H("2E2E2E"), sole=H("1E2A32"),
    mask=H("E8DFC8"), rust=H("B15E3A"), wood=H("8C7A64"),
    collar=H("2A343A"), flap=H("56583A"), roll=H("B59E78"), buckle=H("56606A"),
    jacket=H("8C7A64"), hem=H("7A6A56"), gunwood=H("6B4630"), receiver=H("3B3F3D"),
    steel=H("56606A"),
    flash=H("5A5E3C"), flash_head=H("4A4E32"), lens=H("D6C3A3"),
)

BASE = {
    "Head": PAL["balaclava"], "Neck": PAL["charcoal"], "Torso": PAL["charcoal"],
    "Trousers_Waist": PAL["asphalt"], "Thigh_L": PAL["asphalt"], "Thigh_R": PAL["asphalt"],
    "Shin_L": PAL["asphalt"], "Shin_R": PAL["asphalt"],
    "Boot_L": PAL["boot"], "Boot_R": PAL["boot"],
    "Mits_L": PAL["olive"], "Mits_R": PAL["olive"],
    "Jacket_Body": PAL["jacket"], "Jacket_Hem": PAL["hem"],
    "Jacket_Sleeve_Upper_L": PAL["jacket"], "Jacket_Sleeve_Upper_R": PAL["jacket"],
    "Jacket_Sleeve_Fore_L": PAL["jacket"], "Jacket_Sleeve_Fore_R": PAL["jacket"],
    "Hood_Crown": PAL["charcoal"], "Hood_Collar": PAL["collar"],
    "Mask_Face": PAL["mask"], "Mask_Strap_L": PAL["charcoal"], "Mask_Strap_R": PAL["charcoal"],
    "Pack_Body": PAL["olive"],
    "Pack_Straps_L": PAL["charcoal"], "Pack_Straps_R": PAL["charcoal"],
    "R_Butt_Stock": PAL["gunwood"], "R_Stock_Wrist": PAL["gunwood"], "R_Receiver": PAL["receiver"],
    "R_Fore_End": PAL["gunwood"], "R_Barrel": PAL["steel"], "R_Muzzle": PAL["charcoal"],
    "R_Magazine": PAL["charcoal"], "R_Scope": PAL["charcoal"],
}


def clamp01(v):
    return 0.0 if v < 0.0 else 1.0 if v > 1.0 else v


class Reg:
    """Region painter: coordinates are 0..1 inside the region rect (v=0 top)."""

    def __init__(self, dr, rect, k):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = [float(v) for v in rect]
        self.w = max(1.0, self.x1 - self.x0)
        self.h = max(1.0, self.y1 - self.y0)
        self.k = k

    def P(self, u, v):
        return (self.x0 + clamp01(u) * self.w, self.y0 + clamp01(v) * self.h)

    def fill(self, col):
        self.d.rectangle([self.x0, self.y0, self.x1, self.y1], fill=col)

    def rect(self, u0, v0, u1, v1, col):
        xa, ya = self.P(min(u0, u1), min(v0, v1))
        xb, yb = self.P(max(u0, u1), max(v0, v1))
        self.d.rectangle([xa, ya, xb, yb], fill=col)

    def line(self, pts, col, width=1):
        self.d.line([self.P(u, v) for u, v in pts], fill=col,
                    width=max(1, int(round(width * self.k))), joint="curve")

    def ell(self, cu, cv, ru, rv, col):
        xa, ya = self.P(cu - ru, cv - rv)
        xb, yb = self.P(cu + ru, cv + rv)
        if xb - xa < 1.0 or yb - ya < 1.0:
            return
        self.d.ellipse([xa, ya, xb, yb], fill=col)

    def outline(self, u0, v0, u1, v1, col, width=1):
        self.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], col, width)

    def hatch(self, col, spacing=4.0, direction=1, width=1, box=(0.0, 0.0, 1.0, 1.0)):
        bu0, bv0, bu1, bv1 = box
        px0, py0 = self.P(min(bu0, bu1), min(bv0, bv1))
        px1, py1 = self.P(max(bu0, bu1), max(bv0, bv1))
        if px1 - px0 < 1.0 or py1 - py0 < 1.0:
            return
        sp = max(2.0, spacing)
        wd = max(1, int(round(width * self.k)))
        if direction >= 0:
            c = px0 + py0 + sp * 0.5
            cmax = px1 + py1
            while c < cmax:
                xa = max(px0, c - py1)
                xb = min(px1, c - py0)
                if xb - xa > 0.6:
                    self.d.line([(xa, c - xa), (xb, c - xb)], fill=col, width=wd)
                c += sp
        else:
            c = px0 - py1 + sp * 0.5
            cmax = px1 - py0
            while c < cmax:
                xa = max(px0, c + py0)
                xb = min(px1, c + py1)
                if xb - xa > 0.6:
                    self.d.line([(xa, xa - c), (xb, xb - c)], fill=col, width=wd)
                c += sp


def bands(r, base, light=0.16, dark=0.30, cuts=(0.34, 0.68)):
    r.fill(base)
    r.rect(0.0, 0.0, 1.0, cuts[0], mix(base, WHITE, light))
    r.rect(0.0, cuts[1], 1.0, 1.0, mix(base, INK, dark))


def hatch_over(r, base, dense=1.0, box=(0.0, 0.0, 1.0, 1.0)):
    w_px = r.w * (box[2] - box[0])
    h_px = r.h * (box[3] - box[1])
    sp = max(2.2, min(w_px, h_px) / (9.0 * dense))
    r.hatch(mix(base, INK, 0.42), spacing=sp, direction=1, width=1, box=box)
    r.hatch(mix(base, WHITE, 0.32), spacing=sp * 1.8, direction=-1, width=1, box=box)


def head_region(r, key):
    base = PAL["balaclava"]
    slit = PAL["slit"]
    bands(r, base, light=0.14, dark=0.28)
    sp = max(2.0, min(r.w, r.h) / 18.0)
    r.hatch(mix(base, WHITE, 0.24), spacing=sp, direction=1, width=1)
    r.hatch(mix(base, INK, 0.36), spacing=sp * 1.4, direction=-1, width=1)
    if key == "front":
        r.rect(0.17, 0.42, 0.83, 0.50, mix(slit, INK, 0.18))
        r.rect(0.19, 0.435, 0.81, 0.485, slit)
        r.rect(0.19, 0.435, 0.81, 0.448, mix(slit, WHITE, 0.18))
        for cu in (0.36, 0.64):
            r.ell(cu, 0.462, 0.075, 0.032, mix(PAL["charcoal"], INK, 0.35))
            r.ell(cu, 0.458, 0.045, 0.020, PAL["charcoal"])
        r.line([(0.22, 0.385), (0.46, 0.40)], mix(base, INK, 0.55), 2)
        r.line([(0.78, 0.385), (0.54, 0.40)], mix(base, INK, 0.55), 2)
        r.line([(0.50, 0.40), (0.50, 0.51)], mix(base, INK, 0.50), 2)
        r.line([(0.21, 0.36), (0.21, 0.98)], mix(base, WHITE, 0.16), 1)
        r.line([(0.79, 0.36), (0.79, 0.98)], mix(base, WHITE, 0.16), 1)
        r.rect(0.0, 0.94, 1.0, 1.0, mix(base, INK, 0.35))
    else:
        r.rect(0.0, 0.86, 1.0, 1.0, mix(base, INK, 0.32))


def charcoal_knit_region(r, key, base):
    bands(r, base, light=0.16, dark=0.30)
    sp = max(2.0, min(r.w, r.h) / 15.0)
    r.hatch(mix(base, WHITE, 0.22), spacing=sp, direction=1, width=1)
    r.hatch(mix(base, INK, 0.40), spacing=sp * 1.5, direction=-1, width=1)


def torso_region(r, key):
    base = PAL["charcoal"]
    bands(r, base, light=0.16, dark=0.30)
    if key == "front":
        r.rect(0.46, 0.0, 0.54, 0.98, mix(base, INK, 0.42))
        for v in (0.18, 0.42, 0.66, 0.88):
            r.ell(0.56, v, 0.026, 0.016, mix(base, WHITE, 0.20))
        r.line([(0.10, 0.10), (0.34, 0.14), (0.10, 0.30)], mix(base, WHITE, 0.14), 1)
        r.line([(0.90, 0.10), (0.66, 0.14), (0.90, 0.30)], mix(base, WHITE, 0.14), 1)
        r.ell(0.50, 0.94, 0.32, 0.10, mix(base, INK, 0.30))
    elif key == "back":
        r.line([(0.50, 0.0), (0.50, 1.0)], mix(base, INK, 0.42), 2)
    hatch_over(r, base, dense=0.8)


def waist_region(r, key):
    base = PAL["asphalt"]
    bands(r, base, light=0.16, dark=0.30)
    if key == "front":
        r.rect(0.0, 0.0, 1.0, 0.14, mix(base, INK, 0.36))
        r.line([(0.50, 0.14), (0.50, 0.44)], mix(base, INK, 0.42), 1)
        r.outline(0.08, 0.22, 0.30, 0.34, mix(base, INK, 0.40), 1)
        r.outline(0.70, 0.22, 0.92, 0.34, mix(base, INK, 0.40), 1)
        r.ell(0.30, 0.78, 0.18, 0.09, mix(base, INK, 0.22))
        r.ell(0.72, 0.70, 0.14, 0.07, mix(base, WHITE, 0.14))
    else:
        r.rect(0.0, 0.0, 1.0, 0.14, mix(base, INK, 0.28))
        r.outline(0.20, 0.30, 0.46, 0.62, mix(base, INK, 0.36), 1)
        r.outline(0.54, 0.30, 0.80, 0.62, mix(base, INK, 0.36), 1)
    hatch_over(r, base, dense=0.8)


def thigh_region(r, key):
    base = PAL["asphalt"]
    bands(r, base, light=0.16, dark=0.30)
    r.line([(0.15, 0.04), (0.21, 0.46), (0.13, 0.90)], mix(base, INK, 0.32), 1)
    r.line([(0.85, 0.04), (0.79, 0.46), (0.87, 0.90)], mix(base, INK, 0.32), 1)
    if key == "front":
        r.outline(0.14, 0.08, 0.86, 0.44, mix(base, INK, 0.38), 1)
        r.rect(0.14, 0.22, 0.86, 0.27, mix(base, WHITE, 0.14))
        r.ell(0.62, 0.74, 0.22, 0.10, mix(base, INK, 0.22))
        r.ell(0.30, 0.84, 0.14, 0.06, mix(PAL["wood"], base, 0.45))
    else:
        r.ell(0.50, 0.18, 0.28, 0.08, mix(base, INK, 0.26))
    hatch_over(r, base, dense=0.8)


def shin_region(r, key):
    base = PAL["asphalt"]
    bands(r, base, light=0.16, dark=0.30)
    if key == "front":
        r.rect(0.13, 0.04, 0.87, 0.34, mix(PAL["olive"], INK, 0.35))
        r.rect(0.15, 0.055, 0.85, 0.325, PAL["olive"])
        r.rect(0.15, 0.055, 0.85, 0.12, mix(PAL["olive"], WHITE, 0.18))
        r.rect(0.15, 0.26, 0.85, 0.325, mix(PAL["olive"], INK, 0.28))
        for u in (0.22, 0.38, 0.54, 0.70, 0.86):
            r.rect(u, 0.045, u + 0.05, 0.07, mix(PAL["wood"], PAL["olive"], 0.35))
            r.rect(u, 0.31, u + 0.05, 0.335, mix(PAL["wood"], PAL["olive"], 0.35))
        r.line([(0.30, 0.40), (0.42, 0.62), (0.34, 0.86)], mix(base, INK, 0.32), 1)
        r.line([(0.66, 0.42), (0.58, 0.64), (0.70, 0.84)], mix(base, INK, 0.32), 1)
        r.ell(0.28, 0.90, 0.14, 0.06, mix(PAL["wood"], base, 0.45))
    else:
        r.rect(0.0, 0.86, 1.0, 1.0, mix(base, INK, 0.30))
        r.ell(0.50, 0.12, 0.28, 0.07, mix(base, INK, 0.24))
    hatch_over(r, base, dense=0.8)


def boot_region(r, key, base):
    sole = PAL["sole"]
    r.fill(base)
    r.rect(0.0, 0.0, 1.0, 0.24, mix(base, WHITE, 0.18))
    r.rect(0.0, 0.24, 1.0, 0.44, base)
    r.rect(0.0, 0.44, 1.0, 0.70, mix(base, INK, 0.28))
    r.rect(0.0, 0.70, 1.0, 0.74, mix(sole, WHITE, 0.24))
    r.rect(0.0, 0.74, 1.0, 1.0, sole)
    r.rect(0.0, 0.86, 1.0, 1.0, mix(sole, INK, 0.36))
    for u in (0.08, 0.26, 0.44, 0.62, 0.80):
        r.rect(u, 0.88, u + 0.07, 0.98, mix(sole, WHITE, 0.18))
    if key == "front":
        for v in (0.14, 0.27, 0.40, 0.53):
            r.rect(0.30, v, 0.70, v + 0.045, mix(base, INK, 0.52))
            r.ell(0.23, v + 0.022, 0.065, 0.028, mix(base, WHITE, 0.36))
            r.ell(0.77, v + 0.022, 0.065, 0.028, mix(base, WHITE, 0.36))
        r.line([(0.23, 0.14), (0.77, 0.58)], mix(base, WHITE, 0.30), 1)
        r.ell(0.50, 0.66, 0.24, 0.04, mix(base, INK, 0.45))
    elif key == "top":
        r.rect(0.0, 0.0, 1.0, 0.20, mix(base, WHITE, 0.14))
        r.line([(0.10, 0.42), (0.90, 0.42)], mix(base, INK, 0.38), 1)
    else:
        r.ell(0.50, 0.66, 0.30, 0.06, mix(base, INK, 0.35))
    sp = max(2.2, min(r.w, r.h * 0.55) / 8.0)
    r.hatch(mix(base, INK, 0.42), spacing=sp, direction=1, width=1, box=(0.0, 0.0, 1.0, 0.70))
    r.hatch(mix(base, WHITE, 0.30), spacing=sp * 1.8, direction=-1, width=1, box=(0.0, 0.0, 1.0, 0.70))


def mitts_region(r, key, base):
    bands(r, base, light=0.18, dark=0.28)
    r.rect(0.0, 0.0, 1.0, 0.14, mix(base, INK, 0.34))
    sp = max(2.0, min(r.w, r.h) / 15.0)
    r.hatch(mix(base, WHITE, 0.26), spacing=sp, direction=1, width=1)
    r.hatch(mix(base, INK, 0.38), spacing=sp * 1.5, direction=-1, width=1)
    if key == "front":
        r.outline(0.10, 0.20, 0.62, 0.92, mix(base, INK, 0.38), 1)
        r.ell(0.76, 0.56, 0.14, 0.22, mix(base, WHITE, 0.14))
        r.ell(0.80, 0.52, 0.10, 0.15, mix(base, INK, 0.24))
        for v in (0.32, 0.52, 0.72):
            r.line([(0.20, v), (0.54, v + 0.02)], mix(base, INK, 0.40), 1)


def jacket_body_region(r, key, base):
    pocket = PAL["olive"]
    bands(r, base, light=0.16, dark=0.30)
    if key == "front":
        r.rect(0.46, 0.0, 0.54, 1.0, mix(base, INK, 0.34))
        r.line([(0.46, 0.0), (0.46, 1.0)], mix(base, WHITE, 0.26), 2)
        r.line([(0.54, 0.0), (0.54, 1.0)], mix(base, WHITE, 0.20), 1)
        for v in (0.20, 0.36, 0.64, 0.80):
            r.ell(0.58, v, 0.028, 0.016, mix(PAL["gunwood"], INK, 0.42))
        for u0, u1 in ((0.10, 0.38), (0.62, 0.90)):
            r.rect(u0, 0.56, u1, 0.82, mix(pocket, INK, 0.32))
            r.rect(u0 + 0.02, 0.59, u1 - 0.02, 0.80, pocket)
            r.rect(u0 + 0.02, 0.72, u1 - 0.02, 0.80, mix(pocket, WHITE, 0.20))
            r.rect(u0, 0.72, u1, 0.76, mix(pocket, INK, 0.42))
            r.ell((u0 + u1) / 2, 0.70, 0.022, 0.020, mix(base, WHITE, 0.35))
        r.rect(0.0, 0.93, 1.0, 1.0, mix(base, INK, 0.32))
    elif key == "back":
        r.line([(0.50, 0.0), (0.50, 1.0)], mix(base, INK, 0.40), 2)
        r.rect(0.0, 0.72, 1.0, 0.76, mix(base, INK, 0.34))
        r.rect(0.10, 0.20, 0.90, 0.25, mix(pocket, INK, 0.20))
        r.rect(0.0, 0.92, 1.0, 1.0, mix(base, INK, 0.34))
        r.ell(0.34, 0.46, 0.14, 0.06, mix(base, WHITE, 0.14))
    else:
        r.rect(0.0, 0.92, 1.0, 1.0, mix(base, INK, 0.32))
        r.line([(0.50, 0.06), (0.50, 0.88)], mix(base, INK, 0.34), 1)
        r.rect(0.24, 0.40, 0.76, 0.46, mix(pocket, INK, 0.15))
    for u in (0.18, 0.36, 0.70, 0.86):
        r.line([(u, 0.10), (u + 0.05, 0.34)], mix(base, WHITE, 0.15), 1)
    hatch_over(r, base)


def jacket_hem_region(r, key, base):
    pocket = PAL["olive"]
    bands(r, base, light=0.16, dark=0.30)
    r.line([(0.0, 0.30), (0.5, 0.38), (1.0, 0.30)], mix(base, WHITE, 0.18), 2)
    r.line([(0.0, 0.74), (0.5, 0.68), (1.0, 0.74)], mix(base, INK, 0.42), 2)
    for u in (0.12, 0.32, 0.52, 0.72, 0.92):
        r.rect(u, 0.44, u + 0.05, 0.50, mix(pocket, INK, 0.25))
    r.rect(0.0, 0.86, 1.0, 1.0, mix(base, INK, 0.34))
    hatch_over(r, base)


def sleeve_upper_region(r, key, base):
    bands(r, base, light=0.16, dark=0.30)
    r.rect(0.0, 0.0, 1.0, 0.08, mix(base, WHITE, 0.20))
    r.rect(0.0, 0.86, 1.0, 1.0, mix(base, INK, 0.32))
    r.line([(0.26, 0.10), (0.34, 0.48), (0.24, 0.84)], mix(base, INK, 0.30), 1)
    r.line([(0.74, 0.10), (0.66, 0.48), (0.76, 0.84)], mix(base, INK, 0.30), 1)
    hatch_over(r, base)


def sleeve_fore_region(r, key, base):
    cuff = PAL["olive"]
    bands(r, base, light=0.16, dark=0.30, cuts=(0.26, 0.52))
    r.rect(0.0, 0.80, 1.0, 1.0, cuff)
    r.rect(0.0, 0.80, 1.0, 0.835, mix(base, INK, 0.42))
    r.rect(0.0, 0.93, 1.0, 1.0, mix(cuff, INK, 0.34))
    for u in (0.18, 0.34, 0.50, 0.66, 0.82):
        r.line([(u, 0.84), (u, 0.93)], mix(cuff, WHITE, 0.20), 1)
    r.line([(0.28, 0.08), (0.36, 0.44), (0.26, 0.78)], mix(base, INK, 0.32), 1)
    hatch_over(r, base, box=(0.0, 0.0, 1.0, 0.80))


def hood_crown_region(r, key, base):
    bands(r, base, light=0.16, dark=0.32)
    r.line([(0.50, 0.02), (0.44, 0.46), (0.50, 0.96)], mix(base, WHITE, 0.16), 1)
    if key == "front":
        r.ell(0.50, 0.92, 0.40, 0.18, mix(base, INK, 0.55))
        r.line([(0.18, 0.80), (0.30, 0.94), (0.50, 0.98), (0.70, 0.94), (0.82, 0.80)],
               mix(base, WHITE, 0.24), 2)
        r.line([(0.24, 0.14), (0.30, 0.52), (0.22, 0.82)], mix(base, INK, 0.34), 1)
        r.line([(0.76, 0.14), (0.70, 0.52), (0.78, 0.82)], mix(base, INK, 0.34), 1)
        r.rect(0.0, 0.0, 1.0, 0.10, mix(base, WHITE, 0.16))
    elif key == "back":
        r.ell(0.52, 0.50, 0.30, 0.22, mix(base, WHITE, 0.14))
        r.line([(0.30, 0.12), (0.38, 0.48), (0.30, 0.86)], mix(base, INK, 0.34), 1)
    else:
        r.line([(0.24, 0.10), (0.32, 0.50), (0.22, 0.86)], mix(base, INK, 0.34), 1)
    hatch_over(r, base)


def hood_collar_region(r, key, base):
    bands(r, base, light=0.18, dark=0.30)
    r.line([(0.0, 0.24), (0.5, 0.34), (1.0, 0.24)], mix(base, WHITE, 0.20), 2)
    r.line([(0.0, 0.74), (0.5, 0.66), (1.0, 0.74)], mix(base, INK, 0.42), 2)
    for u in (0.14, 0.38, 0.62, 0.86):
        r.rect(u, 0.44, u + 0.06, 0.50, mix(PAL["wood"], base, 0.40))
    hatch_over(r, base)


def mask_region(r, key, base):
    bands(r, base, light=0.05, dark=0.20, cuts=(0.30, 0.62))
    rust = PAL["rust"]
    stitch = PAL["wood"]
    r.rect(0.0, 0.40, 1.0, 0.58, rust)
    r.rect(0.0, 0.40, 1.0, 0.43, mix(rust, INK, 0.35))
    r.rect(0.0, 0.55, 1.0, 0.58, mix(rust, INK, 0.35))
    r.rect(0.0, 0.44, 1.0, 0.47, mix(rust, WHITE, 0.20))
    if key == "front":
        for u in (0.08, 0.24, 0.40, 0.56, 0.72, 0.88):
            r.rect(u, 0.10, u + 0.07, 0.13, stitch)
            r.rect(u, 0.86, u + 0.07, 0.89, stitch)
            r.rect(u, 0.33, u + 0.05, 0.36, stitch)
            r.rect(u, 0.62, u + 0.05, 0.65, stitch)
        r.line([(0.14, 0.16), (0.26, 0.30)], mix(base, INK, 0.30), 1)
        r.line([(0.86, 0.16), (0.74, 0.30)], mix(base, INK, 0.30), 1)
        r.line([(0.14, 0.82), (0.26, 0.66)], mix(base, INK, 0.30), 1)
        r.line([(0.86, 0.82), (0.74, 0.66)], mix(base, INK, 0.30), 1)
        r.ell(0.50, 0.74, 0.16, 0.04, mix(base, INK, 0.18))
    else:
        r.rect(0.0, 0.40, 1.0, 0.58, mix(rust, INK, 0.20))
        r.rect(0.0, 0.33, 1.0, 0.36, stitch)
        r.rect(0.0, 0.62, 1.0, 0.65, stitch)
    sp = max(2.2, min(r.w, r.h) / 11.0)
    r.hatch(mix(base, INK, 0.30), spacing=sp, direction=1, width=1)


def strap_region(r, key, base):
    bands(r, base, light=0.18, dark=0.30)
    r.rect(0.0, 0.0, 0.07, 1.0, mix(base, INK, 0.40))
    r.rect(0.93, 0.0, 1.0, 1.0, mix(base, INK, 0.40))
    for u in (0.24, 0.40, 0.56, 0.72):
        r.rect(u, 0.18, u + 0.09, 0.24, mix(PAL["wood"], base, 0.30))
        r.rect(u, 0.76, u + 0.09, 0.82, mix(PAL["wood"], base, 0.30))
    hatch_over(r, base, dense=0.7)


def pack_body_region(r, key, base):
    bands(r, base, light=0.18, dark=0.28)
    if key == "front":
        for u in (0.22, 0.78):
            r.rect(u - 0.05, 0.0, u + 0.05, 1.0, mix(base, INK, 0.36))
            r.rect(u - 0.02, 0.0, u + 0.02, 1.0, mix(base, WHITE, 0.12))
        r.rect(0.0, 0.0, 1.0, 0.10, mix(base, INK, 0.30))
        r.rect(0.0, 0.90, 1.0, 1.0, mix(base, INK, 0.34))
    elif key == "back":
        r.rect(0.0, 0.0, 1.0, 0.16, mix(base, INK, 0.36))
        r.outline(0.12, 0.26, 0.88, 0.62, mix(base, INK, 0.46), 2)
        r.outline(0.16, 0.30, 0.84, 0.58, mix(base, WHITE, 0.16), 1)
        for v in (0.70, 0.78, 0.86):
            r.rect(0.18, v, 0.82, v + 0.035, mix(base, INK, 0.34))
        r.rect(0.0, 0.94, 1.0, 1.0, mix(base, INK, 0.38))
    else:
        r.rect(0.0, 0.86, 1.0, 1.0, mix(base, INK, 0.30))
        r.rect(0.0, 0.0, 1.0, 0.12, mix(base, INK, 0.34))
        r.outline(0.20, 0.26, 0.80, 0.66, mix(base, INK, 0.38), 1)
    hatch_over(r, base)


def rifle_wood_region(r, key, base, pad=False):
    bands(r, base, light=0.16, dark=0.30)
    if pad and key in ("back", "bottom"):
        r.rect(0.0, 0.0, 1.0, 1.0, mix(base, INK, 0.55))
        for v in (0.20, 0.40, 0.60, 0.80):
            r.rect(0.10, v, 0.90, v + 0.05, mix(base, WHITE, 0.16))
        r.rect(0.0, 0.0, 0.07, 1.0, mix(base, INK, 0.40))
        r.rect(0.93, 0.0, 1.0, 1.0, mix(base, INK, 0.40))
    else:
        for v in (0.16, 0.32, 0.50, 0.68, 0.84):
            r.line([(0.02, v), (0.50, v + 0.03), (0.98, v - 0.02)], mix(base, INK, 0.34), 1)
        if key in ("right", "left"):
            r.rect(0.10, 0.20, 0.90, 0.27, mix(base, WHITE, 0.16))
            r.rect(0.10, 0.74, 0.90, 0.80, mix(base, INK, 0.42))
            r.ell(0.62, 0.48, 0.14, 0.07, mix(base, INK, 0.26))
        elif key == "front":
            r.line([(0.20, 0.12), (0.20, 0.88), (0.80, 0.88), (0.80, 0.12)], mix(base, WHITE, 0.18), 1)
    sp = max(2.0, min(r.w, r.h) / 11.0)
    r.hatch(mix(base, INK, 0.40), spacing=sp, direction=1, width=1)
    r.hatch(mix(base, WHITE, 0.24), spacing=sp * 1.8, direction=-1, width=1)


def receiver_region(r, key, base):
    steel = PAL["buckle"]
    bands(r, base, light=0.20, dark=0.32)
    if key in ("right", "left"):
        # ejection port and bolt handle; no text, serials or marks
        r.outline(0.24, 0.28, 0.58, 0.50, mix(base, INK, 0.55), 2)
        r.rect(0.27, 0.31, 0.55, 0.47, mix(base, INK, 0.60))
        r.rect(0.27, 0.44, 0.55, 0.47, mix(steel, WHITE, 0.20))
        r.ell(0.74, 0.40, 0.075, 0.085, mix(steel, INK, 0.30))
        r.ell(0.74, 0.40, 0.050, 0.058, mix(steel, WHITE, 0.25))
        r.rect(0.18, 0.70, 0.82, 0.75, mix(base, WHITE, 0.18))
        r.rect(0.18, 0.82, 0.82, 0.87, mix(base, INK, 0.40))
    elif key == "top":
        for k in range(1, 7):
            r.rect(k / 7.0 - 0.015, 0.25, k / 7.0 + 0.015, 0.75, mix(base, INK, 0.42))
        r.rect(0.0, 0.0, 1.0, 0.18, mix(base, WHITE, 0.14))
    else:
        r.rect(0.0, 0.0, 1.0, 0.16, mix(base, INK, 0.36))
    sp = max(2.0, min(r.w, r.h) / 12.0)
    r.hatch(mix(base, WHITE, 0.22), spacing=sp, direction=1, width=1)
    r.hatch(mix(base, INK, 0.40), spacing=sp * 1.6, direction=-1, width=1)


def barrel_region(r, key, base):
    bands(r, base, light=0.22, dark=0.30)
    if key in ("front", "back"):
        r.ell(0.50, 0.50, 0.42, 0.42, mix(base, INK, 0.34))
        r.ell(0.50, 0.50, 0.28, 0.28, mix(base, INK, 0.58))
    else:
        for v in (0.15, 0.38, 0.62, 0.85):
            r.rect(0.0, v, 1.0, v + 0.035, mix(base, INK, 0.38))
        r.rect(0.0, 0.04, 0.22, 0.96, mix(base, WHITE, 0.22))
    sp = max(2.0, min(r.w, r.h) / 11.0)
    r.hatch(mix(base, INK, 0.36), spacing=sp, direction=1, width=1)


def muzzle_region(r, key, base):
    bands(r, base, light=0.18, dark=0.32)
    if key == "front":
        r.ell(0.50, 0.50, 0.42, 0.42, mix(base, INK, 0.50))
        r.ell(0.50, 0.50, 0.30, 0.30, mix(base, INK, 0.80))
        r.ell(0.50, 0.50, 0.16, 0.16, (54, 42, 34))
        r.ell(0.40, 0.62, 0.08, 0.05, mix(base, WHITE, 0.28))
    else:
        r.rect(0.0, 0.36, 1.0, 0.44, mix(base, WHITE, 0.18))
        r.rect(0.0, 0.60, 1.0, 0.68, mix(base, INK, 0.42))
    sp = max(2.0, min(r.w, r.h) / 11.0)
    r.hatch(mix(base, INK, 0.44), spacing=sp, direction=1, width=1)


def magazine_region(r, key, base):
    bands(r, base, light=0.18, dark=0.32)
    for u in (0.24, 0.50, 0.76):
        r.rect(u - 0.04, 0.14, u + 0.04, 0.74, mix(base, INK, 0.36))
        r.rect(u - 0.04, 0.14, u - 0.01, 0.74, mix(base, WHITE, 0.16))
    r.rect(0.0, 0.76, 1.0, 0.88, mix(base, WHITE, 0.14))
    r.rect(0.0, 0.88, 1.0, 1.0, mix(base, INK, 0.40))
    sp = max(2.0, min(r.w, r.h) / 11.0)
    r.hatch(mix(base, INK, 0.42), spacing=sp, direction=1, width=1)


def scope_region(r, key, base):
    steel = PAL["steel"]
    glass = PAL["collar"]
    bands(r, base, light=0.22, dark=0.32)
    if key == "front":
        r.ell(0.50, 0.50, 0.44, 0.44, mix(base, INK, 0.40))
        r.ell(0.50, 0.50, 0.32, 0.32, mix(steel, glass, 0.35))
        r.ell(0.50, 0.50, 0.24, 0.24, mix(glass, WHITE, 0.18))
        r.ell(0.40, 0.60, 0.09, 0.06, mix(glass, WHITE, 0.55))
        r.ell(0.50, 0.50, 0.05, 0.05, mix(base, INK, 0.60))
        return
    if key == "back":
        r.ell(0.50, 0.50, 0.42, 0.42, mix(base, INK, 0.45))
        r.ell(0.50, 0.50, 0.28, 0.28, mix(steel, INK, 0.30))
        r.ell(0.42, 0.58, 0.08, 0.05, mix(base, WHITE, 0.26))
        return
    if key == "top":
        r.rect(0.38, 0.30, 0.62, 0.70, mix(base, INK, 0.46))
        r.rect(0.40, 0.34, 0.50, 0.66, mix(base, WHITE, 0.20))
        r.rect(0.54, 0.34, 0.60, 0.66, mix(base, INK, 0.55))
    else:
        for v in (0.18, 0.48, 0.78):
            r.rect(0.0, v, 1.0, v + 0.05, mix(base, INK, 0.38))
        r.rect(0.0, 0.06, 1.0, 0.14, mix(base, WHITE, 0.20))
    sp = max(2.0, min(r.w, r.h) / 12.0)
    r.hatch(mix(base, INK, 0.40), spacing=sp, direction=1, width=1)
    r.hatch(mix(base, WHITE, 0.22), spacing=sp * 1.8, direction=-1, width=1)


def paint_region(name, key, r, base):
    if name == "Head":
        head_region(r, key)
    elif name == "Neck":
        charcoal_knit_region(r, key, base)
    elif name == "Torso":
        torso_region(r, key)
    elif name == "Trousers_Waist":
        waist_region(r, key)
    elif name.startswith("Thigh"):
        thigh_region(r, key)
    elif name.startswith("Shin"):
        shin_region(r, key)
    elif name.startswith("Boot"):
        boot_region(r, key, base)
    elif name.startswith("Mits"):
        mitts_region(r, key, base)
    elif name == "Jacket_Body":
        jacket_body_region(r, key, base)
    elif name == "Jacket_Hem":
        jacket_hem_region(r, key, base)
    elif name.startswith("Jacket_Sleeve_Upper"):
        sleeve_upper_region(r, key, base)
    elif name.startswith("Jacket_Sleeve_Fore"):
        sleeve_fore_region(r, key, base)
    elif name == "Hood_Crown":
        hood_crown_region(r, key, base)
    elif name == "Hood_Collar":
        hood_collar_region(r, key, base)
    elif name == "Mask_Face":
        mask_region(r, key, base)
    elif name.startswith("Mask_Strap"):
        strap_region(r, key, base)
    elif name == "Pack_Body":
        pack_body_region(r, key, base)
    elif name.startswith("Pack_Straps"):
        strap_region(r, key, base)
    elif name == "R_Butt_Stock":
        rifle_wood_region(r, key, base, pad=True)
    elif name in ("R_Stock_Wrist", "R_Fore_End"):
        rifle_wood_region(r, key, base)
    elif name == "R_Receiver":
        receiver_region(r, key, base)
    elif name == "R_Barrel":
        barrel_region(r, key, base)
    elif name == "R_Muzzle":
        muzzle_region(r, key, base)
    elif name == "R_Magazine":
        magazine_region(r, key, base)
    elif name == "R_Scope":
        scope_region(r, key, base)
    else:
        bands(r, base)
        hatch_over(r, base)



def lift_luma(img, floor=40):
    """Hard gate: every atlas pixel has Rec.601 luma >= floor."""
    px = img.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < floor:
                k = int(__import__("math").ceil(floor - lum))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def paint_tile(name, base):
    s = L.PART_BY_NAME[name][6]
    tile = Image.new("RGB", (s, s), mix(base, INK, 0.55))
    dr = ImageDraw.Draw(tile)
    k = max(1.0, s / 128.0)
    for key, (u0, v0, u1, v1) in L.PRESETS["default"].items():
        rect = (u0 * s, v0 * s, u1 * s, v1 * s)
        paint_region(name, key, Reg(dr, rect, k), base)
    return tile


def main():
    canvas = Image.new("RGB", (L.ATLAS, L.ATLAS), INK)
    for p in L.PARTS:
        name = p[0]
        tx, ty, s = L.TILES[name]
        tile = paint_tile(name, BASE[name])
        canvas.paste(tile, (tx, ty))
        assert 0 <= tx and tx + s <= L.ATLAS and 0 <= ty and ty + s <= L.ATLAS, name
    lifted = lift_luma(canvas, 40)
    px = canvas.load()
    minl = min(0.299 * px[x, y][0] + 0.587 * px[x, y][1] + 0.114 * px[x, y][2]
               for x in range(L.ATLAS) for y in range(L.ATLAS))
    print("LUMA_FLOOR lifted %d min luma %.2f" % (lifted, minl))
    assert minl >= 40.0, minl
    canvas.save(OUT, "PNG")
    print("ATLAS %s %d bytes, %d tiles, used height %d" % (
        OUT, os.path.getsize(OUT), len(L.PARTS), L.ATLAS_USED_H))


if __name__ == "__main__":
    main()
