# fixpass4-raider-night-clean-paint-luma-48
"""Paint the raider-night 1024 px atlas (clean hand-painted ink-and-paint tiles).

Run: python models/raider-night/build/paint_atlas.py
Writes models/raider-night/raider-night-paint.png. Each of the 46 parts has one
square tile: a 2x2 quadrant layout for front/back/left/right plus a bottom strip
for the top/bottom cap faces. Paint: 3 hard value bands plus crisp seams, folds,
stitches, fasteners and laces.
No hatching, wear blobs, scratches, smear marks or grain dashes. Every pixel
is lifted to the luma floor and the saved PNG is checked with PIL and Rec.709
per tile.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "raider-night-paint.png")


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


# Paint line ink and canvas background are mid-dark (not near-black): the floor
# lift then keeps the whole atlas above the PIL / Rec.709 luma checks.
INK = H("4A3B30")
BG = H("4C4238")
PAL = dict(
    charcoal=H("55554E"), balaclava=H("575B55"), slit=H("B5805A"),
    asphalt=H("505A5E"), olive=H("6E7048"), boot=H("4C4C4A"), sole=H("3E4A54"),
    mask=H("E8DFC8"), rust=H("B85E3A"), wood=H("8C7A64"), handle=H("94745C"),
    knob=H("8C6E50"), barrel=H("B0855A"), collar=H("434D54"), cream=H("E8DFC8"),
    sage=H("8A9A6B"), leather=H("6B4630"), steel=H("8B939C"), canvas=H("D6C3A3"),
)

BASE = {
    "Head": PAL["balaclava"], "Neck": PAL["charcoal"], "Torso": PAL["charcoal"],
    "Trousers_Waist": PAL["asphalt"], "Thigh_L": PAL["asphalt"], "Thigh_R": PAL["asphalt"],
    "Shin_L": PAL["asphalt"], "Shin_R": PAL["asphalt"],
    "Boot_L": PAL["boot"], "Boot_R": PAL["boot"],
    "Mits_L": PAL["olive"], "Mits_R": PAL["olive"],
    "Knee_Pad_L": PAL["olive"], "Knee_Pad_R": PAL["olive"],
    "Leg_Wrap_L": PAL["canvas"], "Leg_Wrap_R": PAL["canvas"],
    "Coat_Body": PAL["charcoal"], "Coat_Skirt_L": PAL["charcoal"], "Coat_Skirt_R": PAL["charcoal"],
    "Coat_Sleeve_Upper_L": PAL["charcoal"], "Coat_Sleeve_Upper_R": PAL["charcoal"],
    "Coat_Sleeve_Fore_L": PAL["charcoal"], "Coat_Sleeve_Fore_R": PAL["charcoal"],
    "Coat_Shoulder_L": PAL["charcoal"], "Coat_Shoulder_R": PAL["charcoal"],
    "Coat_Lapel_L": PAL["charcoal"], "Coat_Lapel_R": PAL["charcoal"],
    "Scarf_Wrap": PAL["rust"], "Scarf_Tail": PAL["rust"],
    "Pack_Body": PAL["sage"], "Pack_Roll": PAL["cream"],
    "Pack_Strap_L": PAL["leather"], "Pack_Strap_R": PAL["leather"],
    "Belt": PAL["leather"], "Hip_Pouch": PAL["leather"],
    "Hood_Crown": PAL["charcoal"], "Hood_Brim": PAL["charcoal"],
    "Hood_Collar": PAL["collar"],
    "Mask_Face": PAL["mask"], "Mask_Nose": PAL["mask"],
    "Mask_Strap_L": PAL["mask"], "Mask_Strap_R": PAL["mask"],
    "Bat_Handle": PAL["handle"], "Bat_Knob": PAL["knob"], "Bat_Taper": PAL["handle"],
    "Bat_Barrel": PAL["barrel"],
}

DARK_PARTS = {
    "Head", "Neck", "Torso", "Trousers_Waist", "Thigh_L", "Thigh_R", "Shin_L", "Shin_R",
    "Boot_L", "Boot_R", "Coat_Body", "Coat_Skirt_L", "Coat_Skirt_R",
    "Coat_Sleeve_Upper_L", "Coat_Sleeve_Upper_R", "Coat_Sleeve_Fore_L", "Coat_Sleeve_Fore_R",
    "Coat_Shoulder_L", "Coat_Shoulder_R", "Coat_Lapel_L", "Coat_Lapel_R",
    "Hood_Crown", "Hood_Brim", "Hood_Collar",
}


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

    def poly(self, pts, col):
        if len(pts) < 3:
            return
        self.d.polygon([self.P(u, v) for u, v in pts], fill=col)

    def ell(self, cu, cv, ru, rv, col):
        xa, ya = self.P(cu - ru, cv - rv)
        xb, yb = self.P(cu + ru, cv + rv)
        if xb - xa < 1.0 or yb - ya < 1.0:
            return
        self.d.ellipse([xa, ya, xb, yb], fill=col)

    def outline(self, u0, v0, u1, v1, col, width=1.0):
        self.rect(u0, v0, u1, v1, col, width)

    def dot(self, u, v, col, rad=0.015):
        self.ell(u, v, rad, rad, col)


def bands(r, base, key=None):
    """3 hard value bands with crisp boundaries and crisp edge lines."""
    hi = lighten(base, 20)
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
    for i in range(n):
        v = v0 + (v1 - v0) * i / max(1, n - 1)
        r.rect(0.34, v, 0.66, v + 0.035, col)
        r.rect(0.24, v - 0.012, 0.31, v + 0.047, PAL["steel"])
        r.rect(0.69, v - 0.012, 0.76, v + 0.047, PAL["steel"])


def paint_region(name, key, r, base):
    # ---------------------------------------------------------------- Body --
    if name == "Head":
        bands(r, base)
        if key == "front":
            # two narrow split skin eye slits; no visor panel, no white lenses
            r.rect(0.24, 0.35, 0.46, 0.44, darken(base, 36))
            r.rect(0.54, 0.35, 0.76, 0.44, darken(base, 36))
            r.rect(0.28, 0.37, 0.43, 0.42, PAL["slit"])
            r.rect(0.57, 0.37, 0.72, 0.42, PAL["slit"])
            r.line([(0.30, 0.395), (0.41, 0.395)], darken(PAL["slit"], 26), 1.0)
            r.line([(0.59, 0.395), (0.70, 0.395)], darken(PAL["slit"], 26), 1.0)
            r.line([(0.08, 0.72), (0.92, 0.72)], darken(base, 26), 1.5)
        elif key == "back":
            seam_v(r, 0.50, base, 1.5)
            seam_h(r, 0.64, base, 1.0)
        elif key in ("left", "right"):
            seam_v(r, 0.50, base, 1.2)
        return
    if name == "Neck":
        bands(r, base)
        return
    if name == "Torso":
        bands(r, base)
        if key == "front":
            seam_v(r, 0.50, base, 2.0)
            seam_h(r, 0.84, base, 1.2)
            fastener(r, 0.34, 0.24, base)
            fastener(r, 0.66, 0.24, base)
            seam_h(r, 0.50, base, 1.0)
        elif key == "back":
            seam_v(r, 0.50, base, 1.5)
            seam_h(r, 0.84, base, 1.2)
        else:
            seam_h(r, 0.52, base, 1.0)
        return
    if name == "Trousers_Waist":
        bands(r, base)
        if key in ("front", "back"):
            seam_h(r, 0.48, base, 1.5)
            if key == "front":
                lace_blocks(r, base, 2, 0.16, 0.36)
                fastener(r, 0.82, 0.24, base, 0.045)
        return
    if name.startswith("Thigh_"):
        bands(r, base)
        for k in ("front", "back", "left", "right", "top", "bottom"):
            if key == k:
                seam_h(r, 0.16, base, 1.2)
                seam_h(r, 0.84, base, 1.2)
                if key == "front":
                    lace_blocks(r, base, 3, 0.28, 0.68)
                    fastener(r, 0.80, 0.48, base, 0.045)
        return
    if name.startswith("Shin_"):
        bands(r, base)
        seam_h(r, 0.14, base, 1.2)
        seam_h(r, 0.88, base, 1.2)
        if key == "front":
            r.rect(0.20, 0.20, 0.80, 0.36, darken(PAL["olive"], 10))
            r.rect(0.22, 0.22, 0.78, 0.34, PAL["olive"])
            r.outline(0.20, 0.20, 0.80, 0.36, darken(base, 30), 1.0)
            lace_blocks(r, base, 3, 0.50, 0.78)
        return
    if name.startswith("Boot_"):
        sole = PAL["sole"]
        bands(r, base)
        # sole band + crisp tread squares
        r.rect(0.0, 0.78, 1.0, 1.0, sole)
        r.line([(0.0, 0.78), (1.0, 0.78)], darken(sole, 30), 1.5)
        for i in range(5):
            u = 0.08 + i * 0.18
            r.rect(u, 0.83, u + 0.09, 0.93, lighten(sole, 16))
        if key == "front":
            seam_h(r, 0.26, base, 1.2)
            lace_blocks(r, base, 4, 0.34, 0.68)
            r.line([(0.50, 0.28), (0.50, 0.70)], darken(base, 30), 1.2)
        elif key in ("left", "right"):
            r.rect(0.36, 0.06, 0.64, 0.72, lighten(base, 12))
            r.outline(0.36, 0.06, 0.64, 0.72, darken(base, 30), 1.2)
            seam_h(r, 0.70, base, 1.2)
        edge_lines(r, base)
        return
    if name.startswith("Mits_"):
        bands(r, base)
        # crisp cuff band
        r.rect(0.0, 0.0, 1.0, 0.18, darken(base, 14))
        r.line([(0.0, 0.18), (1.0, 0.18)], darken(base, 34), 1.5)
        seam_v(r, 0.50, base, 1.0)
        if key == "front":
            fastener(r, 0.50, 0.46, base, 0.06)
        return
    if name.startswith("Knee_Pad_"):
        bands(r, base)
        r.rect(0.0, 0.80, 1.0, 1.0, darken(base, 14))
        r.line([(0.0, 0.80), (1.0, 0.80)], darken(base, 34), 1.5)
        r.line([(0.0, 0.06), (1.0, 0.06)], darken(base, 30), 1.2)
        if key == "front":
            r.outline(0.18, 0.18, 0.82, 0.72, darken(base, 32), 1.2)
            r.rect(0.42, 0.40, 0.58, 0.54, darken(base, 22))
            r.rect(0.46, 0.43, 0.54, 0.51, PAL["steel"])
        return
    if name.startswith("Leg_Wrap_"):
        bands(r, base)
        # crisp wrap stripes, rim and square stud
        for i in range(4):
            v = 0.12 + i * 0.18
            r.line([(0.02, v), (0.98, v)], darken(base, 34), 1.4)
            r.line([(0.02, v + 0.06), (0.98, v + 0.06)], lighten(base, 10), 1.0)
        r.rect(0.0, 0.86, 1.0, 1.0, darken(base, 18))
        r.line([(0.0, 0.86), (1.0, 0.86)], darken(base, 34), 1.4)
        if key == "front":
            r.rect(0.44, 0.44, 0.56, 0.56, PAL["steel"])
            r.outline(0.44, 0.44, 0.56, 0.56, darken(base, 30), 1.0)
        return

    # ------------------------------------------------------------ Gear_Coat --
    if name == "Coat_Body":
        bands(r, base)
        if key == "front":
            # open front seam lines and crisp fasteners; no white patch
            r.poly([(0.42, 0.04), (0.58, 0.04), (0.54, 0.52), (0.50, 0.94), (0.46, 0.94)], darken(base, 28))
            r.line([(0.40, 0.04), (0.40, 0.94)], darken(base, 36), 1.6)
            r.line([(0.60, 0.04), (0.60, 0.94)], darken(base, 36), 1.6)
            seam_h(r, 0.92, base, 1.5)
            for v in (0.20, 0.36, 0.64, 0.80):
                fastener(r, 0.68, v, base, 0.045)
            r.outline(0.10, 0.58, 0.32, 0.72, darken(base, 34), 1.2)
            r.outline(0.68, 0.58, 0.90, 0.72, darken(base, 34), 1.2)
        elif key == "back":
            seam_v(r, 0.50, base, 1.8)
            seam_h(r, 0.90, base, 1.5)
            seam_h(r, 0.52, base, 1.0)
            fastener(r, 0.30, 0.24, base, 0.045)
            fastener(r, 0.70, 0.24, base, 0.045)
        else:
            seam_v(r, 0.50, base, 1.2)
            seam_h(r, 0.90, base, 1.5)
        return
    if name.startswith("Coat_Skirt_"):
        bands(r, base)
        seam_h(r, 0.12, base, 1.2)
        seam_h(r, 0.86, base, 1.8)
        if key in ("front", "back"):
            seam_v(r, 0.50, base, 1.2)
            fastener(r, 0.50, 0.30, base, 0.05)
        return
    if name.startswith("Coat_Sleeve_Upper_"):
        bands(r, base)
        seam_v(r, 0.26, base, 1.2)
        seam_v(r, 0.74, base, 1.2)
        seam_h(r, 0.88, base, 1.5)
        if key == "front":
            fastener(r, 0.50, 0.32, base, 0.05)
        return
    if name.startswith("Coat_Sleeve_Fore_"):
        bands(r, base)
        cuff = darken(PAL["asphalt"], 6)
        r.rect(0.0, 0.78, 1.0, 1.0, cuff)
        r.line([(0.0, 0.78), (1.0, 0.78)], darken(base, 36), 1.6)
        r.line([(0.0, 0.92), (1.0, 0.92)], darken(cuff, 30), 1.2)
        seam_v(r, 0.28, base, 1.2)
        if key == "front":
            fastener(r, 0.68, 0.56, base, 0.05)
        return
    if name.startswith("Coat_Shoulder_"):
        bands(r, base)
        seam_h(r, 0.32, base, 1.4)
        seam_h(r, 0.72, base, 1.2)
        if key in ("front", "back"):
            fastener(r, 0.28, 0.52, base, 0.055)
            fastener(r, 0.72, 0.52, base, 0.055)
        return
    if name.startswith("Coat_Lapel_"):
        bands(r, base)
        r.line([(0.50, 0.04), (0.50, 0.96)], darken(base, 36), 1.4)
        r.line([(0.08, 0.06), (0.92, 0.06)], darken(base, 34), 1.0)
        r.line([(0.08, 0.94), (0.92, 0.94)], darken(base, 34), 1.0)
        fastener(r, 0.50, 0.28, base, 0.06)
        fastener(r, 0.50, 0.72, base, 0.06)
        return
    if name == "Scarf_Wrap":
        bands(r, base)
        for i in range(4):
            v = 0.16 + i * 0.19
            r.line([(0.03, v), (0.97, v + 0.04)], darken(base, 34), 1.4)
        if key == "front":
            r.rect(0.36, 0.48, 0.64, 0.80, darken(base, 12))
            r.outline(0.36, 0.48, 0.64, 0.80, darken(base, 36), 1.6)
            r.line([(0.50, 0.48), (0.50, 0.80)], darken(base, 30), 1.0)
        return
    if name == "Scarf_Tail":
        bands(r, base)
        for i in range(4):
            v = 0.22 + i * 0.18
            r.line([(0.03, v), (0.97, v)], darken(base, 34), 1.4)
        r.rect(0.20, 0.04, 0.80, 0.20, darken(base, 12))
        r.outline(0.20, 0.04, 0.80, 0.20, darken(base, 36), 1.4)
        r.line([(0.0, 0.94), (1.0, 0.94)], darken(base, 34), 1.4)
        return
    if name == "Pack_Body":
        bands(r, base)
        # crisp flap, tie straps and square buckles; no pale square
        r.rect(0.08, 0.08, 0.92, 0.50, darken(base, 8))
        r.outline(0.08, 0.08, 0.92, 0.50, darken(base, 34), 1.6)
        r.line([(0.08, 0.32), (0.92, 0.32)], darken(base, 26), 1.2)
        for u in (0.28, 0.72):
            r.rect(u - 0.04, 0.06, u + 0.04, 0.92, PAL["leather"])
            r.rect(u - 0.06, 0.48, u + 0.06, 0.60, PAL["steel"])
            r.rect(u - 0.025, 0.51, u + 0.025, 0.57, mix(PAL["steel"], base, 0.35))
        stitch_row(r, 0.14, base, 6, 0.14, 0.86)
        return
    if name == "Pack_Roll":
        bands(r, base)
        for u in (0.30, 0.70):
            r.rect(u - 0.04, 0.04, u + 0.04, 0.96, PAL["leather"])
            r.rect(u - 0.06, 0.44, u + 0.06, 0.58, PAL["steel"])
            r.rect(u - 0.025, 0.47, u + 0.025, 0.55, mix(PAL["steel"], base, 0.35))
        if key in ("left", "right"):
            cu = 0.0 if key == "left" else 1.0
            for k, rr in enumerate((0.42, 0.28, 0.14)):
                xa, ya = r.P(max(0.0, cu - rr), 0.5 - rr)
                xb, yb = r.P(min(1.0, cu + rr), 0.5 + rr)
                if xb - xa >= 1:
                    r.d.arc([xa, ya, xb, yb], 0, 360, fill=darken(base, 32), width=r.W(1.4))
        return
    if name.startswith("Pack_Strap_"):
        bands(r, base)
        r.line([(0.20, 0.04), (0.20, 0.96)], darken(base, 34), 1.2)
        r.line([(0.80, 0.04), (0.80, 0.96)], darken(base, 34), 1.2)
        r.rect(0.32, 0.44, 0.68, 0.58, PAL["steel"])
        r.rect(0.40, 0.47, 0.60, 0.55, mix(PAL["steel"], base, 0.35))
        return
    if name == "Belt":
        bands(r, base)
        r.line([(0.03, 0.24), (0.97, 0.24)], darken(base, 34), 1.2)
        r.line([(0.03, 0.76), (0.97, 0.76)], darken(base, 34), 1.2)
        if key == "front":
            r.rect(0.40, 0.28, 0.60, 0.72, PAL["steel"])
            r.rect(0.45, 0.36, 0.55, 0.64, darken(base, 22))
            r.line([(0.50, 0.30), (0.50, 0.70)], PAL["steel"], 1.2)
        return
    if name == "Hip_Pouch":
        bands(r, base)
        r.line([(0.04, 0.44), (0.96, 0.44)], darken(base, 34), 1.5)
        if key == "front":
            r.outline(0.08, 0.08, 0.92, 0.92, darken(base, 34), 1.4)
            r.rect(0.40, 0.48, 0.60, 0.62, PAL["steel"])
            r.rect(0.46, 0.51, 0.54, 0.59, darken(base, 24))
        return

    # ------------------------------------------------------------ Gear_Head --
    if name == "Hood_Crown":
        bands(r, base)
        # crisp cloth folds only; no arch/horizon blob
        seam_v(r, 0.30, base, 1.3)
        seam_v(r, 0.50, base, 1.5)
        seam_v(r, 0.70, base, 1.3)
        if key == "back":
            seam_h(r, 0.42, base, 1.2)
        return
    if name == "Hood_Brim":
        bands(r, base)
        r.line([(0.04, 0.70), (0.50, 0.82), (0.96, 0.70)], darken(base, 36), 1.8)
        r.line([(0.04, 0.86), (0.50, 0.96), (0.96, 0.86)], lighten(base, 14), 1.2)
        return
    if name == "Hood_Collar":
        bands(r, base)
        seam_h(r, 0.34, base, 1.4)
        seam_h(r, 0.66, base, 1.4)
        seam_v(r, 0.30, base, 1.2)
        seam_v(r, 0.70, base, 1.2)
        return
    if name in ("Mask_Face", "Mask_Nose", "Mask_Strap_L", "Mask_Strap_R"):
        bands(r, base)
        rust = PAL["rust"]
        # cream bands plus rust stripe with crisp edges
        if name == "Mask_Nose":
            r.rect(0.0, 0.38, 1.0, 0.62, darken(rust, 22))
            r.rect(0.0, 0.42, 1.0, 0.58, rust)
            r.line([(0.0, 0.42), (1.0, 0.42)], darken(rust, 38), 1.2)
            r.line([(0.0, 0.58), (1.0, 0.58)], darken(rust, 38), 1.2)
            stitch_row(r, 0.24, base, 4, 0.16, 0.84)
            stitch_row(r, 0.78, base, 4, 0.16, 0.84)
            if key == "front":
                fastener(r, 0.50, 0.86, base, 0.055)
        else:
            r.rect(0.0, 0.40, 1.0, 0.62, darken(rust, 22))
            r.rect(0.0, 0.44, 1.0, 0.58, rust)
            r.line([(0.0, 0.44), (1.0, 0.44)], darken(rust, 38), 1.2)
            r.line([(0.0, 0.58), (1.0, 0.58)], darken(rust, 38), 1.2)
            stitch_row(r, 0.24, base, 6, 0.12, 0.88)
            stitch_row(r, 0.78, base, 6, 0.12, 0.88)
            if key == "front":
                if name == "Mask_Face":
                    edge_lines(r, base)
                    # two small top fasteners; lower corners are soft stitches
                    fastener(r, 0.14, 0.20, base, 0.038)
                    fastener(r, 0.86, 0.20, base, 0.038)
                    for u in (0.15, 0.85):
                        r.line([(u, 0.80), (u, 0.88)], darken(base, 28), 1.2)
                    # crisp breath slots under the stripe (no scratches)
                    for u in (0.36, 0.44, 0.52, 0.60, 0.68):
                        r.line([(u, 0.68), (u, 0.76)], darken(base, 38), 1.2)
                else:
                    fastener(r, 0.50, 0.22, base, 0.055)
        edge_lines(r, base)
        return

    # ------------------------------------------------------------- Gear_Bat --
    if name.startswith("Bat_"):
        bands(r, base)
        tape = PAL["charcoal"]
        # crisp wood grain lines
        for u in (0.26, 0.50, 0.74):
            r.line([(u, 0.04), (u - 0.02, 0.50), (u, 0.96)], darken(base, 34), 1.2)
        # tape band(s)
        if name == "Bat_Handle":
            for v0, v1 in ((0.16, 0.28), (0.72, 0.84)):
                r.rect(0.0, v0, 1.0, v1, tape)
                r.line([(0.0, v0), (1.0, v0)], darken(tape, 34), 1.2)
                r.line([(0.0, v1), (1.0, v1)], darken(tape, 34), 1.2)
        elif name == "Bat_Knob":
            r.rect(0.0, 0.44, 1.0, 0.58, tape)
            r.line([(0.0, 0.44), (1.0, 0.44)], darken(tape, 34), 1.2)
            r.line([(0.0, 0.58), (1.0, 0.58)], darken(tape, 34), 1.2)
        else:
            r.rect(0.0, 0.06, 1.0, 0.20, tape)
            r.line([(0.0, 0.06), (1.0, 0.06)], darken(tape, 34), 1.2)
            r.line([(0.0, 0.20), (1.0, 0.20)], darken(tape, 34), 1.2)
        # crisp end line
        r.line([(0.04, 0.94), (0.96, 0.94)], darken(base, 34), 1.4)
        edge_lines(r, base)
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
