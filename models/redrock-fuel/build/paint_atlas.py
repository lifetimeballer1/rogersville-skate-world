"""Hand-painted 1024 px atlas for redrock-fuel (system Python + PIL).

Flat-band ink-and-paint atlas. Every material tile is built from 3 flat value
steps (light / mid / dark) plus clean ordered parallel hatch on the dark step
only, with a small flat accent set for functional details (glass panes, lamps,
sign emblems, hazard bands, brick). Flat-art glass tiles (door leaves, front
display windows, east/west/back windows) are 3 tones with stock blocks and NO
hatch (audit M27, RF-15). No random jitter, no blobs, no rust streaks, no
wear, no grain, no cracks, no oil stains.
No lettering or digits on any tile (G10): blank sign plates, blank dial, blank
price rows, wordmark/poster/ICE/plaque art left to the owner paint lane.
Q9 allow-list: the mountain emblem is painted only on the pylon brand board
and the pump header; the pylon OPEN board tile is blank (no emblem, no dark
band; word OPEN only is left to the owner paint lane, RF-33).
P1-2 shadow-side lift: clapboard, door/window glass, brick wainscot, step and
door-frame tiles are painted at the top of the atlas band so the front and
east walls (away from the Noon sun) read clearly under the game light.
"""
import math
import os
import sys
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "redrock-fuel-paint.png")

INK = (58, 48, 40)
BG = (50, 50, 50)   # padding at the L>=44 floor, frees mean budget for shadow-side tiles
CREAM = ((228, 218, 198), (196, 186, 168), (154, 146, 132))
ROOF = ((168, 166, 158), (128, 130, 124), (94, 98, 94))
ROOF_INK = (96, 88, 74)
BRICK = ((206, 128, 92), (168, 98, 70), (122, 70, 50))
STEEL = ((176, 180, 182), (140, 144, 148), (104, 108, 112))
CHAR = ((134, 138, 134), (102, 106, 102), (74, 78, 76))
RUST = ((206, 126, 86), (164, 94, 62), (120, 70, 46))
CONC = ((208, 202, 188), (178, 172, 160), (138, 134, 124))
YELLOW = ((240, 210, 104), (208, 176, 74), (152, 126, 54))
GLASSW = ((182, 160, 126), (140, 120, 92), (100, 84, 66))   # dim warm interior behind glass
AMBER3 = ((232, 198, 136), (196, 160, 100), (148, 116, 70))
DARK = ((84, 88, 86), (66, 70, 68), (52, 56, 54))
STOCK = ((176, 142, 104), (120, 134, 108), (168, 110, 84), (204, 186, 152), (150, 122, 90))
# Shadow-side lift palettes (P1-2): front and east walls face away from the
# Noon sun; these keep the same hue families but sit at the top of the band.
CLAP = ((252, 246, 232), (236, 228, 212), (206, 198, 182))
BRICK_L = ((252, 198, 162), (232, 160, 124), (190, 116, 86))
FRAME = ((192, 196, 192), (158, 162, 158), (122, 126, 124))
GLASSW_L = ((255, 238, 210), (230, 208, 176), (188, 166, 138))
STOCK_L = ((252, 226, 194), (216, 230, 206), (244, 206, 182), (255, 246, 228), (236, 214, 188))
CONC_L = ((250, 246, 236), (230, 224, 212), (198, 192, 180))
# P1 pass 3 (W4): final palettes written AFTER mean normalization, so the 3 fill
# bands never clip. L: CLAP_FINAL 255 / 247 / 236 (8 and 11 apart). The light
# field 0..0.64 keeps the pass-2 white zone, the mid 0.64..0.84 band is
# brighter than the old dark band, and the dark 0.84..1 band keeps the exact
# pass-2 dark colour (245,236,216): no tile pixel is darker than pass 2;
# CONC_FINAL 251 / 240 / 225 (11 and 15 apart); ink 59.
INK_FINAL = (69, 57, 47)
CLAP_FINAL = ((255, 255, 255), (252, 246, 240), (245, 236, 216))
CONC_FINAL = ((255, 251, 242), (248, 239, 222), (234, 224, 206))


class T:
    """One tile on its own canvas; u,v are 0..1 in tile space, v down."""

    def __init__(self, w, h):
        self.w = int(w)
        self.h = int(h)
        self.img = Image.new("RGB", (self.w, self.h), BG)
        self.d = ImageDraw.Draw(self.img)

    def P(self, u, v):
        return (u * self.w, v * self.h)

    def _px(self, u0, v0, u1, v1):
        x0, y0 = self.P(u0, v0)
        x1, y1 = self.P(u1, v1)
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        return [x0, y0, max(x0, x1 - 1), max(y0, y1 - 1)]

    def fill(self, c):
        self.d.rectangle([0, 0, self.w - 1, self.h - 1], fill=c)

    def rect(self, u0, v0, u1, v1, c):
        self.d.rectangle(self._px(u0, v0, u1, v1), fill=c)

    def poly(self, pts, c):
        self.d.polygon([self.P(u, v) for u, v in pts], fill=c)

    def line(self, pts, c, w=1.5):
        px = [self.P(min(max(u, 0.0), 1.0), min(max(v, 0.0), 1.0)) for u, v in pts]
        self.d.line(px, fill=c, width=max(1, int(round(w))))

    def mask(self, rects=None, polys=None):
        m = Image.new("L", (self.w, self.h), 0)
        md = ImageDraw.Draw(m)
        for r in rects or []:
            md.rectangle(self._px(*r), fill=255)
        for pts in polys or []:
            md.polygon([self.P(u, v) for u, v in pts], fill=255)
        return m

    def hatch(self, region, c=INK, spacing=5.0, ang=-45.0, w=1.0):
        lines = Image.new("L", (self.w, self.h), 0)
        ld = ImageDraw.Draw(lines)
        a = math.radians(ang)
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -math.sin(a), math.cos(a)
        diag = int(math.ceil(math.hypot(self.w, self.h))) + 6
        step = max(2, int(round(spacing)))
        for k in range(-diag, diag + 1, step):
            cx = self.w * 0.5 + nx * k
            cy = self.h * 0.5 + ny * k
            ld.line([(cx - dx * diag, cy - dy * diag), (cx + dx * diag, cy + dy * diag)],
                    fill=255, width=max(1, int(round(w))))
        self.img.paste(c, mask=ImageChops.multiply(lines, region))
        self.d = ImageDraw.Draw(self.img)


def hs(t, div=8.0):
    return max(2.5, min(t.w, t.h) / div)


def band3_h(t, ramp, v1=0.34, v2=0.68, spacing=None, ink=INK):
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, v1, ramp[0])
    t.rect(0.0, v2, 1.0, 1.0, ramp[2])
    t.hatch(t.mask(rects=[(0.0, v2, 1.0, 1.0)]), c=ink, spacing=spacing or hs(t))


# ---------------- roof / structure ----------------
def roof_tile(t, seams=8):
    """Grey standing-seam metal roof: 3 flat bands, upright standing seams,
    ordered hatch on the dark band only, roof ink L >= 60 (G9); mean >= 95."""
    t.fill(ROOF[1])
    t.rect(0.0, 0.0, 1.0, 34.0 / 112.0, ROOF[0])
    t.rect(0.0, 68.0 / 112.0, 1.0, 1.0, ROOF[2])
    t.hatch(t.mask(rects=[(0.0, 68.0 / 112.0, 1.0, 1.0)]), c=ROOF_INK, spacing=6.0, ang=-45.0)
    for i in range(seams):
        u = (i + 0.5) / float(seams)
        t.rect(u - 0.016, 0.0, u - 0.006, 1.0, ROOF[2])
        t.rect(u - 0.006, 0.0, u + 0.008, 1.0, ROOF[0])
        t.rect(u + 0.008, 0.0, u + 0.016, 1.0, ROOF[2])


def fascia_tile(t):
    """Canopy fascia: cream band, rust-red top and bottom trim stripes,
    3 value bands + hatch on the dark band; blank (owner paint lane)."""
    band3_h(t, CREAM, 0.30, 0.66, spacing=hs(t, 6.0))
    t.rect(0.0, 0.0, 1.0, 0.12, RUST[0])
    t.rect(0.0, 0.12, 1.0, 0.16, RUST[2])
    t.rect(0.0, 0.84, 1.0, 0.88, RUST[1])
    t.rect(0.0, 0.88, 1.0, 1.0, RUST[2])


def steel_tile(t):
    band3_h(t, STEEL, 0.34, 0.68, spacing=hs(t))
    t.rect(0.42, 0.0, 0.46, 1.0, STEEL[2])
    t.rect(0.46, 0.0, 0.50, 1.0, STEEL[0])


def clapboard_tile(t, ramp=None, ink=None, v1=0.30, v2=0.64):
    """Cream painted clapboard: 3 value bands, horizontal lap lines, ordered
    hatch on the dark band only. Lifted ramp CLAP (shadow-side wall, P1-2); the
    shipped tile is repainted after normalization with CLAP_FINAL (P1 pass 3,
    W4) so the light / mid / dark bands stay distinct (>= 8 L apart). The final
    tile uses v1 0.64 / v2 0.84: the light field 0..0.64 keeps the pass-2 white
    zone, the mid 0.64..0.84 band is brighter than the old dark band, and the
    dark 0.84..1 band keeps the exact pass-2 dark colour (245,236,216), so no
    tile pixel is darker than the pass-2 tile and the night east-wall
    readability of pass 2 is kept."""
    r = ramp or CLAP
    band3_h(t, r, v1, v2, spacing=hs(t), ink=ink or INK)
    n = 7
    for i in range(n):
        v = (i + 0.82) / float(n)
        t.rect(0.0, v, 1.0, v + 0.025, r[2])
        t.rect(0.0, v + 0.025, 1.0, v + 0.050, r[0])


def brick_tile(t):
    """Red brick wainscot: 3 value bands, staggered brick courses, dark stone
    cap band at the top, ordered hatch on the dark blocks only."""
    band3_h(t, BRICK_L, 0.34, 0.68, spacing=hs(t, 7.0))
    rows = 4
    for r in range(rows):
        v0 = 0.10 + r * 0.225
        t.rect(0.0, v0, 1.0, v0 + 0.022, BRICK_L[2])
        off = 0.0 if r % 2 == 0 else 0.125
        for c in range(4):
            u = off + c * 0.25
            t.rect(min(u, 0.99), v0, min(u + 0.022, 1.0), min(v0 + 0.225, 1.0), BRICK_L[2])
    t.rect(0.0, 0.0, 1.0, 0.09, CONC_L[1])
    t.rect(0.0, 0.0, 1.0, 0.03, CONC_L[0])
    t.rect(0.0, 0.07, 1.0, 0.09, CONC_L[2])


def column_tile(t):
    """Column: cream upper shaft (3 cream bands with trim lines), dark band
    with ordered hatch, brick-red lower third."""
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.20, CREAM[0])
    t.rect(0.0, 0.20, 1.0, 0.40, CREAM[1])
    t.rect(0.0, 0.40, 1.0, 0.60, CREAM[2])
    t.hatch(t.mask(rects=[(0.0, 0.40, 1.0, 0.60)]), spacing=hs(t, 6.0))
    t.rect(0.0, 0.60, 1.0, 0.68, CHAR[2])
    t.rect(0.0, 0.64, 1.0, 0.66, CHAR[1])
    t.rect(0.0, 0.68, 1.0, 0.86, RUST[1])
    t.rect(0.0, 0.86, 1.0, 1.0, RUST[2])


def plinth_tile(t):
    band3_h(t, RUST, 0.30, 0.66, spacing=hs(t, 5.0))
    t.rect(0.0, 0.0, 1.0, 0.10, RUST[2])


def apron_tile(t):
    """Concrete apron slab: 3 value bands, straight expansion joints, ordered
    hatch on the dark band only, no cracks / weeds / oil."""
    band3_h(t, CONC, 0.30, 0.66, spacing=hs(t, 4.0))
    for i in (1, 2, 3):
        v = i / 4.0
        t.rect(0.0, v - 0.010, 1.0, v, CONC[2])
        t.rect(0.0, v, 1.0, v + 0.008, CONC[0])
    for i in (1, 2, 3):
        u = i / 4.0
        t.rect(u - 0.008, 0.0, u, 1.0, CONC[2])
        t.rect(u, 0.0, u + 0.008, 1.0, CONC[0])


# ---------------- accents ----------------
def emblem_tile(t):
    band3_h(t, RUST, 0.34, 0.68, spacing=hs(t, 5.0))


def lamp_tile(t):
    band3_h(t, AMBER3, 0.34, 0.66, spacing=hs(t, 4.0), ink=(122, 94, 58))
    t.rect(0.00, 0.00, 1.0, 0.16, DARK[2])
    t.rect(0.00, 0.84, 1.0, 1.0, DARK[2])


def bollard_tile(t):
    """Safety-yellow bollard: 3 bands + hatch, dark base ring."""
    band3_h(t, YELLOW, 0.34, 0.68, spacing=hs(t, 5.0))
    t.rect(0.0, 0.86, 1.0, 1.0, DARK[2])
    t.rect(0.0, 0.80, 1.0, 0.86, DARK[0])


def island_tile(t):
    """Concrete pump island with a safety yellow/black hazard stripe band."""
    band3_h(t, CONC, 0.30, 0.66, spacing=hs(t, 5.0))
    v0, v1 = 0.56, 0.80
    t.rect(0.0, v0, 1.0, v1, (238, 200, 74))
    for i in range(-2, 9):
        u = i / 8.0
        t.poly([(u, v1), (u + 0.0625, v1), (u + 0.0625 + 0.14, v0), (u + 0.14, v0)], (44, 42, 36))


# ---------------- storefront flat art (NO hatch) ----------------
def door_front_tile(t):
    """Glazed door leaf: dark steel frame border, mid-rail at 0.95 m (v 0.64),
    tall dim warm glass pane with 3 tones + stock blocks, kick panel. No hatch."""
    t.fill(FRAME[1])
    t.rect(0.0, 0.0, 1.0, 0.06, FRAME[0])
    t.rect(0.0, 0.94, 1.0, 1.0, FRAME[2])
    t.rect(0.0, 0.0, 0.07, 1.0, FRAME[2])
    t.rect(0.93, 0.0, 1.0, 1.0, FRAME[2])
    # tall glass pane: 3 flat tones, flat stock blocks behind the glass
    t.rect(0.10, 0.09, 0.90, 0.58, GLASSW_L[1])
    t.rect(0.10, 0.09, 0.90, 0.24, GLASSW_L[0])
    t.rect(0.10, 0.44, 0.90, 0.58, GLASSW_L[2])
    t.rect(0.13, 0.34, 0.87, 0.365, FRAME[2])
    t.rect(0.16, 0.24, 0.32, 0.34, STOCK_L[0])
    t.rect(0.36, 0.26, 0.54, 0.34, STOCK_L[1])
    t.rect(0.58, 0.23, 0.84, 0.34, STOCK_L[3])
    # geometric mid-rail at 0.95 m
    t.rect(0.07, 0.61, 0.93, 0.67, FRAME[2])
    t.rect(0.07, 0.61, 0.93, 0.63, FRAME[0])
    # kick panel
    t.rect(0.10, 0.72, 0.90, 0.92, FRAME[0])
    t.rect(0.10, 0.88, 0.90, 0.92, FRAME[2])
    t.rect(0.10, 0.72, 0.90, 0.75, FRAME[2])


def shopwin_tile(t):
    """Front display window: dark steel frame, 3 vertical mullions (4 panes),
    dim warm interior, 3 flat glass tones + stock blocks. NO hatch."""
    t.fill(FRAME[2])
    t.rect(0.04, 0.05, 0.96, 0.95, GLASSW_L[1])
    t.rect(0.04, 0.05, 0.96, 0.32, GLASSW_L[0])
    t.rect(0.04, 0.62, 0.96, 0.95, GLASSW_L[2])
    for i in range(3):
        u = 0.27 + i * 0.19
        t.rect(u, 0.05, u + 0.022, 0.95, FRAME[2])
        t.rect(u + 0.022, 0.05, u + 0.034, 0.95, FRAME[0])
    for r, v in enumerate((0.24, 0.42, 0.60)):
        t.rect(0.05, v, 0.95, v + 0.022, FRAME[1])
        for c in range(9):
            u0 = 0.065 + c * 0.098
            k = (c * 3 + r) % len(STOCK_L)
            t.rect(u0, v - 0.075, u0 + 0.074, v, STOCK_L[k])
            t.rect(u0, v - 0.075, u0 + 0.074, v - 0.058, GLASSW_L[0])


def bigwin_tile(t):
    """East large window: black frame, 2 vertical mullions = 3 panes, dim
    warm shelf interior, 3 flat tones. NO hatch."""
    t.fill(FRAME[2])
    t.rect(0.05, 0.06, 0.95, 0.94, GLASSW_L[1])
    t.rect(0.05, 0.06, 0.95, 0.32, GLASSW_L[0])
    t.rect(0.05, 0.64, 0.95, 0.94, GLASSW_L[2])
    for u in (0.35, 0.65):
        t.rect(u - 0.012, 0.06, u + 0.012, 0.94, FRAME[2])
    for r, v in enumerate((0.34, 0.58)):
        t.rect(0.07, v, 0.93, v + 0.03, FRAME[1])
        for c in range(4):
            u0 = 0.09 + c * 0.21
            k = (c * 2 + r) % len(STOCK_L)
            t.rect(u0, v - 0.11, u0 + 0.16, v, STOCK_L[k])
            t.rect(u0, v - 0.11, u0 + 0.16, v - 0.085, GLASSW_L[0])


def sashwin_tile(t):
    """Small high window: cream casing, black frame, 2x2 panes, 3 glass tones.
    NO hatch."""
    t.fill(CLAP[1])
    t.rect(0.0, 0.0, 1.0, 0.12, CLAP[0])
    t.rect(0.0, 0.88, 1.0, 1.0, CLAP[2])
    t.rect(0.14, 0.14, 0.86, 0.86, FRAME[1])
    t.rect(0.22, 0.22, 0.50, 0.50, GLASSW_L[1])
    t.rect(0.54, 0.22, 0.78, 0.50, GLASSW_L[2])
    t.rect(0.22, 0.54, 0.50, 0.78, GLASSW_L[0])
    t.rect(0.54, 0.54, 0.78, 0.78, GLASSW_L[1])


def backwin_tile(t):
    """Back window incl. cream casing and sill: black frame, 2 x 3 panes,
    3 dark glass tones. NO hatch."""
    t.fill(CLAP[1])
    t.rect(0.0, 0.0, 1.0, 0.08, CLAP[0])
    t.rect(0.0, 0.86, 1.0, 0.94, CLAP[2])
    t.rect(0.0, 0.94, 1.0, 1.0, CLAP[0])
    t.rect(0.10, 0.10, 0.90, 0.88, FRAME[1])
    for r in range(3):
        for c in range(2):
            u0 = 0.16 + c * 0.37
            v0 = 0.15 + r * 0.235
            t.rect(u0, v0, u0 + 0.31, v0 + 0.195, GLASSW_L[1] if (r + c) % 2 == 0 else GLASSW_L[2])
    t.rect(0.16, 0.15, 0.47, 0.26, GLASSW_L[0])


def step_tile(t, ramp=None, ink=None):
    """Entry concrete step: 3 value bands, dark nosing band at the top, hatch
    on the dark band only. Repainted after normalization with CONC_FINAL."""
    r = ramp or CONC_L
    band3_h(t, r, 0.34, 0.68, spacing=hs(t, 4.0), ink=ink or INK)
    t.rect(0.0, 0.0, 1.0, 0.18, r[2])


def trim_tile(t):
    band3_h(t, RUST, 0.34, 0.68, spacing=hs(t, 5.0))


def conc_tile(t):
    band3_h(t, CONC, 0.34, 0.68, spacing=hs(t, 5.0))


def dark_tile(t):
    band3_h(t, CHAR, 0.34, 0.68, spacing=hs(t, 4.0))


# ---------------- pumps, pylon ----------------
def pump_tile(t):
    """Fuel pump: red/orange header cap (v 0..0.16), cream body with 3 value
    bands, blank dark dial with cream border (no digits), colour grade blocks,
    red band at the lower third, charcoal base. 3 bands + hatch on dark."""
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.16, RUST[1])            # header cap
    t.rect(0.0, 0.0, 1.0, 0.05, RUST[0])
    t.rect(0.0, 0.13, 1.0, 0.16, RUST[2])
    t.poly([(0.10, 0.12), (0.26, 0.12), (0.19, 0.035), (0.15, 0.07), (0.10, 0.12)], CREAM[0])
    # blank dial panel
    t.rect(0.06, 0.20, 0.94, 0.44, CREAM[0])
    t.rect(0.10, 0.23, 0.90, 0.41, DARK[2])
    t.rect(0.10, 0.23, 0.90, 0.27, DARK[1])
    t.rect(0.10, 0.37, 0.90, 0.41, DARK[0])
    # colour grade blocks (abstract, no digits)
    for i, c in enumerate(((210, 70, 54), (232, 190, 74), (96, 150, 92))):
        t.rect(0.12 + i * 0.27, 0.46, 0.30 + i * 0.27, 0.515, c)
    # cream body bands
    t.rect(0.0, 0.54, 1.0, 0.62, CREAM[0])
    t.rect(0.0, 0.62, 1.0, 0.68, CREAM[1])
    t.rect(0.0, 0.68, 1.0, 0.74, RUST[1])
    t.rect(0.0, 0.71, 1.0, 0.74, RUST[2])
    t.rect(0.0, 0.74, 1.0, 0.88, CREAM[2])
    t.hatch(t.mask(rects=[(0.0, 0.78, 1.0, 0.88)]), spacing=3.5, ang=-45.0)
    t.rect(0.0, 0.88, 1.0, 1.0, CHAR[1])
    t.rect(0.0, 0.94, 1.0, 1.0, CHAR[2])
    t.rect(0.0, 0.54, 0.04, 0.88, CREAM[2])
    t.rect(0.96, 0.54, 1.0, 0.88, CREAM[2])


def signpanel_tile(t):
    """Pylon brand board: cream plate, rust border, mountain emblem (Q9
    allow-list: emblem allowed on the pylon brand board only); no lettering
    (owner paint lane, G10 clean)."""
    band3_h(t, CREAM, 0.32, 0.66, spacing=hs(t, 5.0))
    t.rect(0.0, 0.0, 1.0, 0.05, RUST[1])
    t.rect(0.0, 0.95, 1.0, 1.0, RUST[2])
    t.rect(0.0, 0.0, 0.04, 1.0, RUST[1])
    t.rect(0.96, 0.0, 1.0, 1.0, RUST[2])
    pk = [(0.16, 0.82), (0.36, 0.28), (0.44, 0.50), (0.54, 0.15), (0.66, 0.48), (0.72, 0.36), (0.86, 0.82)]
    t.poly(pk, RUST[1])
    t.poly([(0.16, 0.82), (0.36, 0.28), (0.44, 0.50), (0.40, 0.82)], RUST[0])
    t.poly([(0.54, 0.15), (0.60, 0.42), (0.54, 0.54), (0.47, 0.40)], RUST[2])
    t.line([(0.54, 0.15), (0.54, 0.82)], RUST[2], 1.2)
    t.rect(0.10, 0.82, 0.90, 0.86, RUST[2])


def signopen_tile(t):
    """Pylon OPEN board: blank cream plate with thin rust border only.
    Q9 / RF-33: word OPEN only; no mountain emblem, no dark band, otherwise
    blank (word left to the owner paint lane)."""
    band3_h(t, CREAM, 0.34, 0.68, spacing=hs(t, 5.0))
    t.rect(0.0, 0.0, 1.0, 0.05, RUST[1])
    t.rect(0.0, 0.95, 1.0, 1.0, RUST[2])
    t.rect(0.0, 0.0, 0.04, 1.0, RUST[1])
    t.rect(0.96, 0.0, 1.0, 1.0, RUST[2])


def signpricemid_tile(t):
    """Price board: charcoal with two blank cream price rows (no digits)."""
    t.fill(CHAR[1])
    t.rect(0.0, 0.0, 1.0, 0.08, CHAR[0])
    t.rect(0.0, 0.92, 1.0, 1.0, CHAR[2])
    t.hatch(t.mask(rects=[(0.0, 0.86, 1.0, 1.0)]), spacing=4.0, ang=-45.0)
    for v0, v1 in ((0.14, 0.42), (0.50, 0.78)):
        t.rect(0.08, v0, 0.92, v1, CREAM[1])
        t.rect(0.08, v0, 0.92, v0 + 0.05, CREAM[0])
        t.rect(0.08, v1 - 0.04, 0.92, v1, CREAM[2])
        t.line([(0.08, v0), (0.92, v0), (0.92, v1), (0.08, v1), (0.08, v0)], RUST[1], 2.0)


def paint_tile(name, t):
    style = L.PART_BY_NAME[name][7]["style"]
    if style == "roof":
        roof_tile(t, 10 if t.w >= 160 else 8)
    elif style == "fascia":
        fascia_tile(t)
    elif style == "steel":
        steel_tile(t)
    elif style == "clapboard":
        clapboard_tile(t)
    elif style == "brick":
        brick_tile(t)
    elif style == "column":
        column_tile(t)
    elif style == "plinth":
        plinth_tile(t)
    elif style == "apron":
        apron_tile(t)
    elif style == "emblem":
        emblem_tile(t)
    elif style == "lampglass":
        lamp_tile(t)
    elif style == "bollard":
        bollard_tile(t)
    elif style == "island":
        island_tile(t)
    elif style == "doorfront":
        door_front_tile(t)
    elif style == "shopwin":
        shopwin_tile(t)
    elif style == "bigwin":
        bigwin_tile(t)
    elif style == "sashwin":
        sashwin_tile(t)
    elif style == "backwin":
        backwin_tile(t)
    elif style == "trim":
        trim_tile(t)
    elif style == "conc":
        conc_tile(t)
    elif style == "dark":
        dark_tile(t)
    elif style == "pump":
        pump_tile(t)
    elif style == "signpanel":
        signpanel_tile(t)
    elif style == "signopen":
        signopen_tile(t)
    elif style == "signpricemid":
        signpricemid_tile(t)
    elif style == "doorframe":
        band3_h(t, FRAME, 0.34, 0.68, spacing=hs(t))
    elif style == "step":
        step_tile(t)
    else:
        raise RuntimeError("no painter for %s (%s)" % (name, style))


def main():
    import numpy as np
    rects = L.tile_rects()
    atlas = Image.new("RGB", (L.ATLAS, L.ATLAS), BG)
    for p in L.PARTS:
        name = p[0]
        x0, y0, x1, y1 = rects[name]
        t = T(x1 - x0, y1 - y0)
        paint_tile(name, t)
        atlas.paste(t.img, (x0, y0))
    rgb = np.asarray(atlas, dtype=np.float32).copy()
    w = np.array([0.299, 0.587, 0.114], dtype=np.float32)
    g = rgb @ w
    mask = g < 50
    if mask.any():
        sc = 50.0 / np.maximum(g[mask], 1.0)
        rgb[mask] = np.clip(rgb[mask] * sc[:, None], 0, 255)
    for _ in range(12):
        mean = float((rgb @ w).mean())
        if 108.0 <= mean <= 109.6:
            break
        f = 109.0 / mean
        rgb = np.clip(rgb * f, 0, 255)
        g = rgb @ w
        mask = g < 50
        if mask.any():
            sc = 50.0 / np.maximum(g[mask], 1.0)
            rgb[mask] = np.clip(rgb[mask] * sc[:, None], 0, 255)
    # P1 pass 3 (W4): root cause of the 2-tone Store_Body tile: the shadow-side
    # lift put CLAP light/mid above 255 after the mean-normalization gain, so
    # both clipped to white and only the dark band survived. Repaint the two
    # clipped tiles AFTER normalization with final ramps, so the 3 fill bands
    # (>= 8 L apart) are exact and do not clip.
    for _nm, _ramp, _fn in (("Store_Body", CLAP_FINAL, clapboard_tile),
                            ("Store_Door_Threshold", CONC_FINAL, step_tile)):
        _x0, _y0, _x1, _y1 = rects[_nm]
        _t = T(_x1 - _x0, _y1 - _y0)
        if _nm == "Store_Body":
            clapboard_tile(_t, ramp=_ramp, ink=INK_FINAL, v1=0.64, v2=0.84)
        else:
            step_tile(_t, ramp=_ramp, ink=INK_FINAL)
        rgb[_y0:_y1, _x0:_x1] = np.asarray(_t.img, dtype=np.float32)
    atlas = Image.fromarray(rgb.astype("uint8"), "RGB")
    atlas.save(OUT, optimize=True)
    gv = np.asarray(atlas.convert("L"), dtype=np.float32)
    print("ATLAS %s %dx%d %d B minL=%d maxL=%d meanL=%.2f" % (
        os.path.basename(OUT), atlas.size[0], atlas.size[1], os.path.getsize(OUT),
        int(gv.min()), int(gv.max()), float(gv.mean())))
    under = int((gv < 44).sum())
    print("PIL L min=%d px<44=%d mean=%.2f" % (int(gv.min()), under, float(gv.mean())))
    tiles = sorted((float(gv[y0:y1, x0:x1].mean()), n) for n, (x0, y0, x1, y1) in rects.items())
    print("DARKEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[:8]))
    print("BRIGHTEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[-5:]))
    for rn in ("Canopy_Roof", "Store_Roof"):
        x0, y0, x1, y1 = rects[rn]
        rv = gv[y0:y1, x0:x1]
        print("ROOF TILE %s min=%d mean=%.1f max=%d" % (rn, int(rv.min()), float(rv.mean()), int(rv.max())))
    for rn in ("Store_Body", "Store_Door_Threshold"):
        x0, y0, x1, y1 = rects[rn]
        rv = gv[y0:y1, x0:x1]
        fill = rv[rv >= 70.0]
        vals, cnt = np.unique(fill.astype(int), return_counts=True)
        top = sorted(((int(k), int(v)) for v, k in zip(vals, cnt)), reverse=True)[:4]
        print("FILL TONES %s %dx%d: %s" % (rn, x1 - x0, y1 - y0, ", ".join("L %d = %d px" % (v, k) for k, v in top)))


if __name__ == "__main__":
    main()
