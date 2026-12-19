# raider-night-b-clean-paint-luma-48
"""Paint the raider-night-b 1024 px atlas (clean hand-painted ink-and-paint tiles).

Run: python models/raider-night-b/build/paint_atlas.py
Writes models/raider-night-b/raider-night-b-paint.png. Each of the 33 parts has
one square tile: a 2x2 quadrant layout for front/back/left/right plus a bottom
strip for the top/bottom cap faces. Paint: 3 hard value bands plus crisp seams,
stitches, fasteners, laces and wrap lines. No hatching, wear blobs, smears,
cracks, scratches, random ellipses or lettering. Every pixel is lifted to the
luma floor and the saved PNG is checked with PIL and Rec.709 per tile.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "raider-night-b-paint.png")


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[k] + (b[k] - a[k]) * t)) for k in range(3))


def lighten(a, k):
    return tuple(min(255, int(round(c + k))) for c in a)


def darken(a, k):
    return tuple(max(0, int(round(c - k))) for c in a)


# Ink line and canvas background are mid-dark (not near-black). The luma floor
# lift keeps the whole saved atlas above the PIL / Rec.709 checks.
INK = H("4A3B30")
BG = H("4C4238")
# Palette follows Drive Ref roger-night-raid-ref-sheet.webp section 08:
# cream #E8DFC8, ink night #1E2A32, sage fog #8A9B8B, rust #B15E3A,
# weathered wood #8C7A64, wet asphalt #3A4448, floodlight warm #F5D9A0.
# Dark cloth values are lifted for the luma floor (like raider-night).
PAL = dict(
    ink_night=H("1E2A32"), charcoal=H("55554E"), balaclava=H("555A54"),
    beanie=H("575D52"), scarf=H("70766B"), mask=H("4E5650"),
    asphalt=H("505A5E"), olive=H("6E7048"), sage=H("8A9B8B"),
    sage_dark=H("6E786C"), boot=H("4C4844"), sole=H("3E4A54"),
    cream=H("E8DFC8"), rust=H("B15E3A"), wood=H("8C7A64"),
    leather=H("7A6650"), canvas=H("D6C3A3"), steel=H("8B939C"),
    slit=H("6B675B"), flash=H("5F6348"), flash_head=H("52563C"),
    lens=H("F5D9A0"), collar=H("4C5450"),
    skin=H("B5805A"), brow=H("4A3628"), eye=H("352A22"),
)

# Finish pass: lift the top band value on the dark cloth parts so the figure
# reads at 390x844 in night mode (about +8-10 luma on the v 0..0.30 band).
TOP_LIFT = {
    "Jacket_Body": 10, "Hood_Crown": 10, "Hood_Collar": 10,
    "Thigh_L": 10, "Thigh_R": 10, "Shin_L": 10, "Shin_R": 10,
    "Trousers_Waist": 10, "Pack_Body": 8,
}
_TOP_BOOST = 0

BASE = {
    "Head": PAL["balaclava"], "Neck": PAL["charcoal"], "Torso": PAL["charcoal"],
    "Trousers_Waist": PAL["asphalt"], "Thigh_L": PAL["asphalt"], "Thigh_R": PAL["asphalt"],
    "Shin_L": PAL["asphalt"], "Shin_R": PAL["asphalt"],
    "Boot_L": PAL["boot"], "Boot_R": PAL["boot"],
    "Mits_L": PAL["sage_dark"], "Mits_R": PAL["sage_dark"],
    "Jacket_Body": PAL["charcoal"], "Jacket_Hem": PAL["collar"],
    "Jacket_Sleeve_Upper_L": PAL["charcoal"], "Jacket_Sleeve_Upper_R": PAL["charcoal"],
    "Jacket_Sleeve_Fore_L": PAL["charcoal"], "Jacket_Sleeve_Fore_R": PAL["charcoal"],
    "Hood_Crown": PAL["beanie"], "Hood_Collar": PAL["scarf"],
    "Mask_Face": PAL["mask"], "Mask_Strap_L": PAL["charcoal"], "Mask_Strap_R": PAL["charcoal"],
    "Pack_Body": PAL["sage"], "Pack_Flap": PAL["sage_dark"], "Pack_Roll": PAL["canvas"],
    "Pack_Straps_L": PAL["leather"], "Pack_Straps_R": PAL["leather"],
    "Strap_Buckle_1": PAL["steel"], "Strap_Buckle_2": PAL["steel"],
    "Flash_Body": PAL["flash"], "Flash_Head": PAL["flash_head"], "Flash_Lens": PAL["lens"],
}

DARK_PARTS = set(p[0] for p in L.PARTS)


class Reg:
    """Region painter: coordinates are 0..1 inside the region rect (v=0 top)."""

    def __init__(self, dr, rect, k):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = [float(v) for v in rect]
        self.w = max(1.0, self.x1 - self.x0)
        self.h = max(1.0, self.y1 - self.y0)
        self.k = k

    def P(self, u, v):
        u = 0.0 if u < 0.0 else 1.0 if u > 1.0 else u
        v = 0.0 if v < 0.0 else 1.0 if v > 1.0 else v
        return (self.x0 + u * self.w, self.y0 + v * self.h)

    def W(self, width):
        return max(1, int(round(width * self.k)))

    def fill(self, col):
        self.d.rectangle([self.x0, self.y0, self.x1, self.y1], fill=col)

    def rect(self, u0, v0, u1, v1, col, width=None):
        xa, ya = self.P(min(u0, u1), min(v0, v1))
        xb, yb = self.P(max(u0, u1), max(v0, v1))
        if xb - xa < 0.5 or yb - ya < 0.5:
            return
        if width is None:
            self.d.rectangle([xa, ya, xb, yb], fill=col)
        else:
            self.d.rectangle([xa, ya, xb, yb], outline=col, width=self.W(width))

    def line(self, pts, col, width=1.0):
        if len(pts) < 2:
            return
        self.d.line([self.P(u, v) for u, v in pts], fill=col, width=self.W(width), joint="curve")

    def outline(self, u0, v0, u1, v1, col, width=1.0):
        self.rect(u0, v0, u1, v1, col, width)


def bands(r, base):
    """3 hard value bands with crisp boundaries and crisp edge lines."""
    hi = lighten(base, 20 + _TOP_BOOST)
    lo = darken(base, 16)
    r.fill(base)
    r.rect(0.0, 0.0, 1.0, 0.30, hi)
    r.rect(0.0, 0.68, 1.0, 1.0, lo)
    r.line([(0.0, 0.30), (1.0, 0.30)], darken(base, 28), 1.0)
    r.line([(0.0, 0.68), (1.0, 0.68)], darken(base, 28), 1.0)
    edge_lines(r, base)


def edge_lines(r, base):
    c = darken(base, 34)
    r.line([(0.0, 0.0), (1.0, 0.0)], c, 1.0)
    r.line([(0.0, 1.0), (1.0, 1.0)], c, 1.5)
    r.line([(0.0, 0.0), (0.0, 1.0)], c, 1.0)
    r.line([(1.0, 0.0), (1.0, 1.0)], c, 1.0)


def seam_v(r, u, base, width=1.5):
    r.line([(u, 0.04), (u, 0.96)], darken(base, 30), width)


def seam_h(r, v, base, width=1.0):
    r.line([(0.03, v), (0.97, v)], darken(base, 30), width)


def fastener(r, u, v, base, s=0.055):
    steel = PAL["steel"]
    r.rect(u - s, v - s, u + s, v + s, mix(steel, base, 0.20))
    r.rect(u - s * 0.55, v - s * 0.55, u + s * 0.55, v + s * 0.55, steel)
    r.line([(u - s * 0.55, v), (u + s * 0.55, v)], darken(steel, 30), 1.0)
    r.line([(u, v - s * 0.55), (u, v + s * 0.55)], darken(steel, 30), 1.0)


def cloth_button(r, u, v, base, s=0.045):
    """Dark cloth toggle/button: no steel on cloth parts."""
    r.rect(u - s, v - s, u + s, v + s, darken(base, 30))
    r.outline(u - s, v - s, u + s, v + s, darken(base, 44), 1.0)


def stitch_row(r, v, base, n=6, u0=0.12, u1=0.88, tick=0.025):
    col = darken(base, 36)
    for i in range(n):
        u = u0 + (u1 - u0) * i / max(1, n - 1)
        r.line([(u, v - tick), (u, v + tick)], col, 1.2)


def stitch_col(r, u, base, n=6, v0=0.12, v1=0.88, tick=0.025):
    col = darken(base, 36)
    for i in range(n):
        v = v0 + (v1 - v0) * i / max(1, n - 1)
        r.line([(u - tick, v), (u + tick, v)], col, 1.2)


def lace_blocks(r, base, n=4, v0=0.12, v1=0.62):
    col = darken(base, 34)
    eye = darken(base, 26)
    for i in range(n):
        v = v0 + (v1 - v0) * i / max(1, n - 1)
        r.rect(0.34, v, 0.66, v + 0.035, col)
        r.rect(0.24, v - 0.012, 0.31, v + 0.047, eye)
        r.rect(0.69, v - 0.012, 0.76, v + 0.047, eye)


def sides_clean(r, base, fold=0.50):
    seam_v(r, 0.50, base, 1.2)
    seam_h(r, fold, base, 1.0)


def paint_region(name, key, r, base):
    global _TOP_BOOST
    _TOP_BOOST = TOP_LIFT.get(name, 0)
    # ---------------------------------------------------------------- Body --
    if name == "Head":
        bands(r, base)
        if key == "front":
            # warm tan brow/eye skin above the mask: dark brow + two clear eye slots
            r.rect(0.16, 0.26, 0.84, 0.48, PAL["skin"])
            r.line([(0.16, 0.26), (0.84, 0.26)], darken(base, 30), 1.0)
            r.line([(0.16, 0.48), (0.84, 0.48)], darken(base, 30), 1.0)
            r.rect(0.19, 0.285, 0.81, 0.335, PAL["brow"])
            r.rect(0.25, 0.365, 0.45, 0.445, PAL["eye"])
            r.rect(0.55, 0.365, 0.75, 0.445, PAL["eye"])
            r.line([(0.08, 0.72), (0.92, 0.72)], darken(base, 26), 1.5)
        elif key == "back":
            seam_v(r, 0.50, base, 1.5)
            seam_h(r, 0.62, base, 1.0)
        elif key in ("left", "right"):
            sides_clean(r, base)
        return
    if name == "Neck":
        bands(r, base)
        seam_h(r, 0.50, base, 1.0)
        return
    if name == "Torso":
        bands(r, base)
        if key == "front":
            seam_v(r, 0.50, base, 2.0)
            seam_h(r, 0.84, base, 1.2)
            cloth_button(r, 0.34, 0.24, base)
            cloth_button(r, 0.66, 0.24, base)
            seam_h(r, 0.50, base, 1.0)
        elif key == "back":
            seam_v(r, 0.50, base, 1.5)
            seam_h(r, 0.84, base, 1.2)
        else:
            sides_clean(r, base, 0.52)
        return
    if name == "Trousers_Waist":
        bands(r, base)
        if key in ("front", "back"):
            seam_h(r, 0.46, base, 1.5)
            if key == "front":
                r.rect(0.0, 0.08, 1.0, 0.22, darken(base, 18))
                r.line([(0.0, 0.22), (1.0, 0.22)], darken(base, 32), 1.2)
                r.rect(0.44, 0.10, 0.56, 0.20, darken(base, 24))
                r.outline(0.44, 0.10, 0.56, 0.20, darken(base, 40), 1.0)
                r.outline(0.12, 0.54, 0.40, 0.84, darken(base, 30), 1.2)
                stitch_row(r, 0.54, base, 3, 0.16, 0.36)
        else:
            sides_clean(r, base)
        return
    if name.startswith("Thigh_"):
        bands(r, base)
        seam_h(r, 0.14, base, 1.2)
        seam_h(r, 0.86, base, 1.2)
        if key == "front":
            r.outline(0.22, 0.24, 0.78, 0.52, darken(base, 30), 1.2)
            seam_h(r, 0.26, base, 1.0)
            stitch_row(r, 0.52, base, 4, 0.26, 0.74)
            cloth_button(r, 0.80, 0.68, base, 0.04)
        elif key in ("left", "right"):
            sides_clean(r, base)
        return
    if name.startswith("Shin_"):
        bands(r, base)
        seam_h(r, 0.14, base, 1.2)
        seam_h(r, 0.88, base, 1.2)
        if key == "front":
            # crisp sage knee patch (no random ellipses)
            r.rect(0.22, 0.18, 0.78, 0.40, darken(PAL["sage_dark"], 14))
            r.rect(0.25, 0.21, 0.75, 0.37, PAL["sage_dark"])
            r.outline(0.22, 0.18, 0.78, 0.40, darken(base, 32), 1.2)
            stitch_row(r, 0.40, base, 4, 0.26, 0.74)
            seam_h(r, 0.66, base, 1.2)
        elif key in ("left", "right"):
            sides_clean(r, base)
        return
    if name.startswith("Boot_"):
        sole = PAL["sole"]
        bands(r, base)
        r.rect(0.0, 0.78, 1.0, 1.0, sole)
        r.line([(0.0, 0.78), (1.0, 0.78)], darken(sole, 30), 1.5)
        if key == "front":
            seam_h(r, 0.18, base, 1.2)
            seam_h(r, 0.34, base, 1.0)
            lace_blocks(r, base, 4, 0.22, 0.68)
        elif key == "back":
            seam_v(r, 0.50, base, 1.5)
            seam_h(r, 0.30, base, 1.0)
        elif key in ("left", "right"):
            sides_clean(r, base)
        return
    if name.startswith("Mits_"):
        cuff = PAL["sage_dark"]
        bands(r, base)
        r.rect(0.0, 0.0, 1.0, 0.24, cuff)
        r.line([(0.0, 0.24), (1.0, 0.24)], darken(base, 34), 1.5)
        if key == "front":
            seam_v(r, 0.50, base, 1.2)
            r.rect(0.40, 0.48, 0.60, 0.62, darken(base, 26))
            r.outline(0.40, 0.48, 0.60, 0.62, darken(base, 40), 1.0)
        else:
            seam_h(r, 0.60, base, 1.0)
        return

    # -------------------------------------------------------------- Jacket --
    if name == "Jacket_Body":
        bands(r, base)
        if key == "front":
            # open front shows the sage/olive underlayer; crisp lapel edges
            r.rect(0.38, 0.04, 0.62, 0.96, PAL["sage_dark"])
            r.line([(0.38, 0.04), (0.38, 0.96)], darken(base, 38), 2.0)
            r.line([(0.62, 0.04), (0.62, 0.96)], darken(base, 38), 2.0)
            seam_v(r, 0.50, PAL["sage_dark"], 1.2)
            for v in (0.20, 0.40, 0.60, 0.80):
                r.rect(0.43, v, 0.57, v + 0.035, darken(PAL["sage_dark"], 28))
            for v in (0.28, 0.62):
                cloth_button(r, 0.28, v, base, 0.042)
                cloth_button(r, 0.72, v, base, 0.042)
            seam_h(r, 0.88, base, 1.4)
        elif key == "back":
            seam_v(r, 0.50, base, 1.5)
            seam_h(r, 0.22, base, 1.2)
            seam_h(r, 0.82, base, 1.2)
            cloth_button(r, 0.34, 0.34, base, 0.038)
            cloth_button(r, 0.66, 0.34, base, 0.038)
        else:
            sides_clean(r, base)
        stitch_row(r, 0.96, base, 5, 0.14, 0.86, 0.02)
        return
    if name == "Jacket_Hem":
        bands(r, base)
        seam_h(r, 0.26, base, 1.4)
        seam_h(r, 0.74, base, 1.4)
        if key == "front":
            seam_v(r, 0.50, base, 1.5)
            cloth_button(r, 0.28, 0.50, base, 0.045)
            cloth_button(r, 0.72, 0.50, base, 0.045)
        elif key == "back":
            seam_v(r, 0.50, base, 1.2)
        return
    if name.startswith("Jacket_Sleeve_Upper"):
        bands(r, base)
        seam_h(r, 0.16, base, 1.4)
        seam_h(r, 0.86, base, 1.2)
        if key == "front":
            seam_v(r, 0.50, base, 1.2)
            cloth_button(r, 0.50, 0.46, base, 0.045)
        elif key in ("left", "right"):
            sides_clean(r, base)
        stitch_row(r, 0.84, base, 4, 0.20, 0.80)
        return
    if name.startswith("Jacket_Sleeve_Fore"):
        cuff = PAL["asphalt"]
        bands(r, base)
        r.rect(0.0, 0.68, 1.0, 0.96, cuff)
        r.line([(0.0, 0.68), (1.0, 0.68)], darken(cuff, 32), 1.5)
        r.line([(0.0, 0.96), (1.0, 0.96)], darken(cuff, 32), 1.5)
        if key == "front":
            seam_v(r, 0.50, base, 1.2)
            cloth_button(r, 0.50, 0.40, base, 0.045)
        elif key in ("left", "right"):
            sides_clean(r, base)
        stitch_row(r, 0.66, base, 4, 0.20, 0.80)
        return

    # ----------------------------------------------------------- Gear_Head --
    if name == "Hood_Crown":
        # knit beanie: 3 value bands (no horizontal seam lines -> no plaid grid),
        # 6 narrow knit ribs, one cuff line at v ~0.78, cuff band; no V stroke
        hi = lighten(base, 20 + _TOP_BOOST)
        lo = darken(base, 16)
        r.fill(base)
        r.rect(0.0, 0.0, 1.0, 0.30, hi)
        r.rect(0.0, 0.68, 1.0, 1.0, lo)
        for u in (0.10, 0.26, 0.42, 0.58, 0.74, 0.90):
            r.line([(u, 0.04), (u, 0.76)], darken(base, 24), 1.6)
        r.rect(0.0, 0.78, 1.0, 0.97, darken(base, 14))
        r.line([(0.0, 0.78), (1.0, 0.78)], darken(base, 34), 1.8)
        edge_lines(r, base)
        return
    if name == "Hood_Collar":
        # grey-olive scarf wrap: 3 bands, crisp wrap lines, small knot block
        bands(r, base)
        seam_h(r, 0.32, base, 1.5)
        seam_h(r, 0.64, base, 1.5)
        seam_v(r, 0.28, base, 1.2)
        seam_v(r, 0.72, base, 1.2)
        if key == "front":
            r.rect(0.42, 0.40, 0.58, 0.60, darken(base, 16))
            r.outline(0.42, 0.40, 0.58, 0.60, darken(base, 36), 1.2)
            stitch_row(r, 0.36, base, 4, 0.16, 0.36)
            stitch_row(r, 0.36, base, 4, 0.64, 0.84)
        return
    if name in ("Mask_Face", "Mask_Nose", "Mask_Strap_L", "Mask_Strap_R"):
        bands(r, base)
        if name == "Mask_Face":
            if key == "front":
                r.line([(0.04, 0.44), (0.96, 0.44)], darken(base, 32), 1.4)
                r.line([(0.04, 0.62), (0.96, 0.62)], darken(base, 32), 1.0)
                stitch_row(r, 0.30, base, 5, 0.14, 0.86)
                # one fold seam near the top + 3 dark-thread ticks (no steel studs)
                r.line([(0.10, 0.20), (0.90, 0.20)], darken(base, 26), 1.2)
                for u in (0.38, 0.50, 0.62):
                    r.line([(u, 0.68), (u, 0.76)], darken(base, 34), 1.3)
            elif key in ("left", "right"):
                sides_clean(r, base)
            else:
                seam_h(r, 0.50, base, 1.0)
        elif name == "Mask_Nose":
            r.line([(0.04, 0.40), (0.96, 0.40)], darken(base, 32), 1.2)
            r.line([(0.04, 0.60), (0.96, 0.60)], darken(base, 32), 1.2)
            stitch_row(r, 0.26, base, 4, 0.16, 0.84)
            if key == "front":
                cloth_button(r, 0.50, 0.84, base, 0.04)
        else:
            # mask straps: crisp stitch rows only (no steel stud)
            stitch_row(r, 0.30, base, 5, 0.16, 0.84)
            stitch_row(r, 0.70, base, 5, 0.16, 0.84)
            edge_lines(r, base)
        edge_lines(r, base)
        return

    # ------------------------------------------------------------ Gear_Pack --
    if name == "Pack_Body":
        bands(r, base)
        if key in ("back", "front"):
            # crisp pack pocket and flap seam; no pale square sticker
            r.outline(0.18, 0.24, 0.82, 0.72, darken(base, 34), 1.6)
            seam_h(r, 0.24, base, 1.2)
            seam_v(r, 0.30, base, 1.2)
            seam_v(r, 0.70, base, 1.2)
            stitch_row(r, 0.72, base, 6, 0.22, 0.78)
            stitch_row(r, 0.18, base, 6, 0.22, 0.78)
        elif key in ("left", "right"):
            sides_clean(r, base)
            seam_h(r, 0.62, base, 1.2)
        return
    if name == "Pack_Flap":
        bands(r, base)
        seam_h(r, 0.74, base, 1.5)
        seam_h(r, 0.18, base, 1.0)
        if key in ("front", "back"):
            stitch_row(r, 0.64, base, 6, 0.14, 0.86)
            fastener(r, 0.26, 0.48, base, 0.045)
            fastener(r, 0.74, 0.48, base, 0.045)
        elif key in ("left", "right"):
            sides_clean(r, base)
        return
    if name == "Pack_Roll":
        bands(r, base)
        if key in ("front", "back", "left", "right", "top", "bottom"):
            # two crisp leather tie straps with square steel buckles
            for u0, u1 in ((0.18, 0.26), (0.74, 0.82)):
                r.rect(u0, 0.0, u1, 1.0, PAL["leather"])
                r.line([(u0, 0.0), (u0, 1.0)], darken(PAL["leather"], 32), 1.2)
                r.line([(u1, 0.0), (u1, 1.0)], darken(PAL["leather"], 32), 1.2)
            r.rect(0.34, 0.44, 0.66, 0.58, mix(PAL["steel"], base, 0.20))
            r.rect(0.40, 0.47, 0.60, 0.55, PAL["steel"])
            r.outline(0.34, 0.44, 0.66, 0.58, darken(base, 34), 1.2)
        return
    if name.startswith("Pack_Straps"):
        bands(r, base)
        edge_lines(r, base)
        seam_v(r, 0.26, base, 1.2)
        seam_v(r, 0.74, base, 1.2)
        stitch_row(r, 0.26, base, 4, 0.18, 0.82)
        stitch_row(r, 0.74, base, 4, 0.18, 0.82)
        return
    if name.startswith("Strap_Buckle"):
        bands(r, base)
        r.outline(0.18, 0.18, 0.82, 0.82, darken(base, 34), 1.4)
        r.rect(0.34, 0.42, 0.66, 0.58, mix(PAL["steel"], base, 0.35))
        r.line([(0.50, 0.18), (0.50, 0.82)], darken(base, 32), 1.0)
        return
    if name == "Flash_Body":
        bands(r, base)
        # two crisp grip rings and a square switch; no hatch
        for v0, v1 in ((0.14, 0.22), (0.28, 0.36)):
            r.rect(0.0, v0, 1.0, v1, darken(base, 22))
            r.line([(0.0, v0), (1.0, v0)], darken(base, 34), 1.2)
            r.line([(0.0, v1), (1.0, v1)], darken(base, 34), 1.2)
        if key == "front":
            r.rect(0.40, 0.52, 0.60, 0.66, mix(PAL["steel"], base, 0.20))
            r.outline(0.40, 0.52, 0.60, 0.66, darken(base, 34), 1.2)
        return
    if name == "Flash_Head":
        bands(r, base)
        r.rect(0.0, 0.68, 1.0, 0.82, darken(base, 18))
        r.line([(0.0, 0.68), (1.0, 0.68)], darken(base, 34), 1.4)
        r.line([(0.0, 0.82), (1.0, 0.82)], lighten(base, 16), 1.2)
        if key in ("left", "right", "top", "bottom"):
            sides_clean(r, base, 0.50)
        return
    if name == "Flash_Lens":
        # warm matte floodlight lens; no emission, no random ellipses
        bands(r, base)
        r.rect(0.30, 0.30, 0.70, 0.70, lighten(base, 8))
        r.outline(0.30, 0.30, 0.70, 0.70, darken(base, 26), 1.2)
        return

    # fallback
    bands(r, base)


def paint_tile(name, base):
    s = L.PART_BY_NAME[name][6]
    tile = Image.new("RGB", (s, s), mix(base, BG, 0.30))
    dr = ImageDraw.Draw(tile)
    k = max(1.0, s / 128.0)
    for key, (u0, v0, u1, v1) in L.PRESETS["default"].items():
        rect = (u0 * s, v0 * s, u1 * s, v1 * s)
        paint_region(name, key, Reg(dr, rect, k), base)
    return tile


def lift_luma(img, floor=48.5):
    px = img.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]
            l601 = 0.299 * r + 0.587 * g + 0.114 * b
            l709 = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if l601 < floor or l709 < floor:
                k = int(math.ceil(max(floor - l601, floor - l709)))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


def luma_stats(img):
    rgb = img.convert("RGB")
    pil_min = rgb.convert("L").getextrema()[0]
    px = rgb.load()
    w, h = rgb.size
    rec_min = 255.0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            v = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if v < rec_min:
                rec_min = v
    return pil_min, rec_min


def check_saved(path):
    im = Image.open(path).convert("RGB")
    assert im.size == (L.ATLAS, L.ATLAS), im.size
    pil_min, rec_min = luma_stats(im)
    assert pil_min >= 44.5, ("PIL luma min", pil_min)
    assert rec_min >= 44.0, ("Rec.709 luma min", rec_min)
    worst = (255.0, 255.0, "")
    dark_min = 255.0
    for p in L.PARTS:
        name = p[0]
        tx, ty, s = L.TILES[name]
        tile = im.crop((tx, ty, tx + s, ty + s))
        tp, tr = luma_stats(tile)
        assert tp >= 44.5, ("tile PIL luma min", name, tp)
        assert tr >= 44.0, ("tile Rec.709 luma min", name, tr)
        if name in DARK_PARTS:
            assert tp >= 48.0, ("dark tile PIL luma min", name, tp)
            dark_min = min(dark_min, tp)
        if tp < worst[0]:
            worst = (tp, tr, name)
    return pil_min, rec_min, worst, dark_min


def main():
    canvas = Image.new("RGB", (L.ATLAS, L.ATLAS), BG)
    for p in L.PARTS:
        name = p[0]
        tx, ty, s = L.TILES[name]
        tile = paint_tile(name, BASE[name])
        canvas.paste(tile, (tx, ty))
        assert 0 <= tx and tx + s <= L.ATLAS and 0 <= ty and ty + s <= L.ATLAS, name
    lifted = lift_luma(canvas, 48.5)
    canvas.save(OUT, "PNG")
    pil_min, rec_min, worst, dark_min = check_saved(OUT)
    print("ATLAS %s %d bytes, %d tiles, used height %d, luma-lifted px %d" % (
        OUT, os.path.getsize(OUT), len(L.PARTS), L.ATLAS_USED_H, lifted))
    print("LUMA saved PNG PIL min %d, Rec.709 min %.2f, worst tile %s %.2f/%.2f, dark parts PIL min %d" % (
        pil_min, rec_min, worst[2], worst[0], worst[1], dark_min))
    print("ATLAS_DONE", OUT)


if __name__ == "__main__":
    main()
