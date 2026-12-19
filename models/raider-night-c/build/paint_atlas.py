# raider-night-c-clean-paint-luma-49
"""Paint the raider-night-c 1024 px atlas (clean hand-painted ink-and-paint tiles).

Run: python models/raider-night-c/build/paint_atlas.py
Writes models/raider-night-c/raider-night-c-paint.png. Each of the 33 parts has
one square tile: a 2x2 quadrant layout for front/back/left/right plus top and
bottom strips at v 0.93-0.99. Paint: 3 hard value bands plus crisp seams,
stitches, button/fastener marks and hardware details. No hatching, wear blobs,
smears, cracks, scratches, random ellipses, filler or lettering. Every pixel is
lifted to the luma floor and the saved PNG is checked with PIL and Rec.709.
Colors follow Drive Ref roger-night-raid-ref-sheet.webp section 06 Raider C -
Rifle and palette section 08, lifted for the night read.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "raider-night-c-paint.png")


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
# Palette section 08 source hexes: cream house #E8DFC8, ink night #1E2A32,
# sage fog #8A9B8B, rust #B15E3A, weathered wood #8C7A64, wet asphalt #3A4448,
# floodlight warm #F5D9A0. Cloth values below are lifted variants for luma.
PAL = dict(
    # Raider C sheet: dark cap, dark cloth mask, bunched hood, slate-blue
    # jacket, olive/grey-green pack with leather bottom, brown boots.
    cap=H("43545B"), jacket=H("48606D"), hem=H("3E525C"), hood=H("405661"),
    mask=H("405661"), shirt=H("46545C"), glove=H("46545C"),
    asphalt=H("55636A"), sage_dark=H("6E786C"), pack=H("758776"),
    leather=H("7A6650"), boot=H("6B5A48"), sole=H("E2D0AA"),
    steel=H("B9C0C8"), gunmetal=H("526069"), scope=H("48545C"),
    wood=H("7A5A3E"), lens=H("6C8CA0"),
    skin=H("C9936B"), brow=H("4A3628"), eye=H("352A22"), hair=H("4E4236"),
)

# Lift the top band value on the dark cloth parts so the front-left 390x844
# night shot has a bright readable figure (about +8-10 luma on v 0..0.30).
TOP_LIFT = {
    "Jacket_Body": 16, "Jacket_Hem": 16, "Hood_Crown": 16, "Hood_Collar": 16,
    "Thigh_L": 16, "Thigh_R": 16, "Shin_L": 16, "Shin_R": 16,
    "Trousers_Waist": 16, "Pack_Body": 12, "Head": 8,
    "Jacket_Sleeve_Upper_L": 24, "Jacket_Sleeve_Upper_R": 24,
    "Jacket_Sleeve_Fore_L": 24, "Jacket_Sleeve_Fore_R": 24,
    "Mits_L": 18, "Mits_R": 18, "Boot_L": 24, "Boot_R": 24,
}
_TOP_BOOST = 0

BASE = {
    "Head": PAL["hair"], "Neck": PAL["hood"], "Torso": PAL["shirt"],
    "Trousers_Waist": PAL["asphalt"], "Thigh_L": PAL["asphalt"], "Thigh_R": PAL["asphalt"],
    "Shin_L": PAL["asphalt"], "Shin_R": PAL["asphalt"],
    "Boot_L": PAL["boot"], "Boot_R": PAL["boot"],
    "Mits_L": PAL["skin"], "Mits_R": PAL["skin"],
    "Jacket_Body": PAL["jacket"], "Jacket_Hem": PAL["hem"],
    "Jacket_Sleeve_Upper_L": PAL["jacket"], "Jacket_Sleeve_Upper_R": PAL["jacket"],
    "Jacket_Sleeve_Fore_L": PAL["jacket"], "Jacket_Sleeve_Fore_R": PAL["jacket"],
    "Hood_Crown": PAL["cap"], "Hood_Collar": PAL["hood"],
    "Mask_Face": PAL["mask"], "Mask_Strap_L": PAL["mask"], "Mask_Strap_R": PAL["mask"],
    "Pack_Body": PAL["pack"], "Pack_Straps_L": PAL["leather"], "Pack_Straps_R": PAL["leather"],
    "Strap_Buckle_1": PAL["steel"], "Strap_Buckle_2": PAL["steel"],
    "R_Butt_Stock": PAL["wood"], "R_Receiver": PAL["gunmetal"], "R_Scope": PAL["scope"],
    "R_Barrel": PAL["steel"], "R_Scope_Lens": PAL["lens"],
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


def flap_buckle(r, u, v, base, s=0.06):
    """Pack flap buckle with a dark frame and a small steel bar."""
    frame = darken(base, 42)
    r.rect(u - s, v - s, u + s, v + s, frame)
    r.outline(u - s, v - s, u + s, v + s, darken(base, 54), 1.2)
    r.rect(u - s * 0.58, v - s * 0.58, u + s * 0.58, v + s * 0.58, mix(PAL["steel"], base, 0.35))
    r.line([(u - s * 0.58, v), (u + s * 0.58, v)], darken(base, 50), 1.1)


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
            # warm tan skin band around the eyes under the cap brim, dark brow
            # and two clear dark eye slots above the cloth mask
            r.rect(0.16, 0.36, 0.84, 0.56, PAL["skin"])
            r.line([(0.16, 0.36), (0.84, 0.36)], darken(base, 30), 1.0)
            r.line([(0.16, 0.56), (0.84, 0.56)], darken(base, 30), 1.0)
            r.rect(0.19, 0.375, 0.81, 0.420, PAL["brow"])
            r.rect(0.25, 0.445, 0.45, 0.525, PAL["eye"])
            r.rect(0.55, 0.445, 0.75, 0.525, PAL["eye"])
            r.line([(0.08, 0.70), (0.92, 0.70)], darken(base, 26), 1.5)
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
        elif key in ("left", "right"):
            sides_clean(r, base)
        return
    if name.startswith("Shin_"):
        bands(r, base)
        seam_h(r, 0.14, base, 1.2)
        seam_h(r, 0.88, base, 1.2)
        if key == "front":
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
        cuff = lighten(PAL["hood"], _TOP_BOOST)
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
            # open front over dark shirt; zip placket, 2 pocket outlines and
            # dark cloth buttons (no steel on cloth)
            r.rect(0.42, 0.04, 0.58, 0.96, PAL["shirt"])
            r.line([(0.42, 0.04), (0.42, 0.96)], darken(base, 38), 2.0)
            r.line([(0.58, 0.04), (0.58, 0.96)], darken(base, 38), 2.0)
            seam_v(r, 0.50, PAL["shirt"], 1.2)
            for v in (0.20, 0.42, 0.64, 0.84):
                r.rect(0.46, v, 0.54, v + 0.035, darken(PAL["shirt"], 28))
            for u0, u1 in ((0.10, 0.36), (0.64, 0.90)):
                r.outline(u0, 0.56, u1, 0.82, darken(base, 32), 1.2)
                seam_h(r, 0.62, base, 1.0)
            seam_h(r, 0.90, base, 1.4)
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
        cuff = PAL["hood"]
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

    # ----------------------------------------------------------- Gear_Hood --
    if name == "Hood_Crown":
        # baseball cap: 3 value bands (no horizontal mid seams -> no plaid
        # grid), 3 panel seams at u 0.25 / 0.50 / 0.75, one brim/cuff band
        # line at v ~0.78; the brim underside (bottom strip) is plain, no ticks
        lo = darken(base, 16)
        if key == "bottom":
            r.fill(lo)
            return
        hi = lighten(base, 20 + _TOP_BOOST)
        r.fill(base)
        r.rect(0.0, 0.0, 1.0, 0.30, hi)
        r.rect(0.0, 0.68, 1.0, 1.0, lo)
        for u in (0.25, 0.50, 0.75):
            r.line([(u, 0.04), (u, 0.76)], darken(base, 24), 1.6)
        r.rect(0.0, 0.78, 1.0, 0.97, darken(base, 14))
        r.line([(0.0, 0.78), (1.0, 0.78)], darken(base, 34), 1.8)
        edge_lines(r, base)
        return
    if name == "Hood_Collar":
        # bunched hood around the neck: 3 bands, crisp fold lines, small knot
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
    if name == "Mask_Face":
        bands(r, base)
        if key == "front":
            r.line([(0.04, 0.44), (0.96, 0.44)], darken(base, 32), 1.4)
            r.line([(0.04, 0.62), (0.96, 0.62)], darken(base, 32), 1.0)
            stitch_row(r, 0.30, base, 5, 0.14, 0.86)
            r.line([(0.10, 0.20), (0.90, 0.20)], darken(base, 26), 1.2)
            for u in (0.38, 0.50, 0.62):
                r.line([(u, 0.68), (u, 0.76)], darken(base, 34), 1.3)
        elif key in ("left", "right"):
            sides_clean(r, base)
        else:
            seam_h(r, 0.50, base, 1.0)
        edge_lines(r, base)
        return
    if name.startswith("Mask_Strap"):
        bands(r, base)
        if key not in ("front", "back"):
            stitch_row(r, 0.30, base, 5, 0.16, 0.84)
            stitch_row(r, 0.70, base, 5, 0.16, 0.84)
        edge_lines(r, base)
        return

    # ------------------------------------------------------------ Gear_Pack --
    if name == "Pack_Body":
        leather = PAL["leather"]
        bands(r, base)
        if key in ("back", "front"):
            # crisp leather bottom band, pocket outline, no seam grid and
            # 2 dark-framed flap buckles (real hardware; no steel on cloth)
            r.rect(0.0, 0.76, 1.0, 1.0, leather)
            r.line([(0.0, 0.76), (1.0, 0.76)], darken(leather, 32), 1.6)
            r.outline(0.18, 0.24, 0.82, 0.70, darken(base, 34), 1.6)
            stitch_row(r, 0.70, base, 6, 0.22, 0.78)
            stitch_row(r, 0.18, base, 6, 0.22, 0.78)
            flap_buckle(r, 0.28, 0.34, base)
            flap_buckle(r, 0.72, 0.34, base)
        elif key in ("left", "right"):
            r.rect(0.0, 0.76, 1.0, 1.0, leather)
            r.line([(0.0, 0.76), (1.0, 0.76)], darken(leather, 32), 1.5)
            sides_clean(r, base)
            seam_h(r, 0.50, base, 1.2)
            r.outline(0.22, 0.26, 0.78, 0.66, darken(base, 32), 1.2)
        else:
            edge_lines(r, base)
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

    # ----------------------------------------------------------- Gear_Rifle --
    if name == "R_Butt_Stock":
        # dark rubber butt pad on the butt end (bottom strip + lower band)
        if key == "bottom":
            r.fill(darken(base, 30))
            r.outline(0.10, 0.10, 0.90, 0.90, darken(base, 44), 1.2)
            return
        bands(r, base)
        r.rect(0.0, 0.86, 1.0, 1.0, darken(base, 30))
        r.line([(0.0, 0.86), (1.0, 0.86)], darken(base, 40), 1.4)
        seam_h(r, 0.36, base, 1.2)
        seam_h(r, 0.62, base, 1.2)
        if key in ("left", "right"):
            r.outline(0.20, 0.24, 0.80, 0.76, darken(base, 30), 1.2)
        elif key == "front":
            seam_v(r, 0.50, base, 1.4)
        return
    if name == "R_Receiver":
        bands(r, base)
        if key in ("right", "left"):
            # ejection port and bolt handle: crisp hardware marks, no text
            r.outline(0.24, 0.28, 0.56, 0.50, darken(base, 44), 1.4)
            r.rect(0.27, 0.31, 0.53, 0.47, darken(base, 52))
            r.rect(0.27, 0.44, 0.53, 0.47, mix(PAL["steel"], base, 0.25))
            r.rect(0.66, 0.34, 0.80, 0.48, mix(PAL["steel"], base, 0.35))
            r.outline(0.66, 0.34, 0.80, 0.48, darken(base, 42), 1.2)
            r.rect(0.18, 0.72, 0.82, 0.77, mix(base, PAL["steel"], 0.35))
            r.rect(0.18, 0.82, 0.82, 0.87, darken(base, 34))
        elif key == "front":
            r.rect(0.35, 0.40, 0.65, 0.60, darken(base, 36))
            r.outline(0.35, 0.40, 0.65, 0.60, darken(base, 44), 1.2)
        else:
            seam_h(r, 0.50, base, 1.2)
        return
    if name == "R_Scope":
        bands(r, base)
        for v0, v1 in ((0.16, 0.24), (0.72, 0.80)):
            r.rect(0.0, v0, 1.0, v1, mix(PAL["steel"], base, 0.35))
            r.line([(0.0, v0), (1.0, v0)], darken(base, 34), 1.2)
            r.line([(0.0, v1), (1.0, v1)], darken(base, 34), 1.2)
        if key == "front":
            r.rect(0.36, 0.36, 0.64, 0.64, darken(base, 30))
            r.outline(0.36, 0.36, 0.64, 0.64, darken(base, 42), 1.2)
        elif key == "back":
            seam_v(r, 0.50, base, 1.2)
        return
    if name == "R_Barrel":
        bands(r, base)
        for v0, v1 in ((0.14, 0.20), (0.54, 0.60)):
            r.rect(0.0, v0, 1.0, v1, darken(base, 22))
            r.line([(0.0, v0), (1.0, v0)], darken(base, 34), 1.2)
            r.line([(0.0, v1), (1.0, v1)], darken(base, 34), 1.2)
        if key in ("top", "bottom"):
            r.rect(0.30, 0.30, 0.70, 0.70, darken(base, 46))
            r.outline(0.30, 0.30, 0.70, 0.70, darken(base, 56), 1.4)
        elif key in ("left", "right"):
            sides_clean(r, base, 0.50)
        return
    if name == "R_Scope_Lens":
        # matte cool glass disc (no emission, no random ellipses)
        bands(r, base)
        r.rect(0.28, 0.28, 0.72, 0.72, lighten(base, 18))
        r.outline(0.28, 0.28, 0.72, 0.72, darken(base, 34), 1.4)
        r.rect(0.40, 0.40, 0.60, 0.60, lighten(base, 34))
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
        assert tp >= 49.0, ("tile PIL luma min", name, tp)
        assert tr >= 48.56, ("tile Rec.709 luma min", name, tr)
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
