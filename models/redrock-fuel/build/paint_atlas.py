"""Hand-painted 1024 px atlas for redrock-fuel (system Python + PIL).

Flat-band ink-and-paint atlas. Every tile is built from 3 flat value steps
(light / mid / dark) plus clean ordered parallel hatch on the dark step only,
with a small flat accent set for functional details (glass panes, lamps, sign
emblems, hazard bands, red rock stone). No random jitter, no blobs, no rust
streaks, no wear, no grain, no cracks, no oil stains.
Palette from Drive master sheet `roger-fuel-station-redrock-ref-sheet.webp`
(cream stucco #E8DCC3, red rock stone #A65A3E, charcoal metal roof #4A4E4A,
canopy paint #F0E6D0, rust trim #B85C38, pump concrete #C9C2B4, weathered
metal #8A6A52, rust #B85C38, sage #7A8B6F, charcoal #3E4240, faded red
#A6533A), tuned so the atlas luma mean sits in the 100-110 gate with no pixel
under 44 and roof tiles at min >= 60 (G9).
No lettering or digits on any tile (G10): blank sign plates, blank dial, blank
price rows, blank storefront sign board.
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
BG = (94, 92, 88)
CREAM = ((228, 218, 198), (196, 186, 168), (154, 146, 132))
ROOF = ((176, 174, 166), (134, 136, 130), (98, 102, 98))
ROOF_INK = (90, 82, 68)
STONE = ((190, 116, 86), (156, 90, 64), (116, 66, 48))
STONEC = ((168, 168, 160), (134, 136, 130), (100, 102, 98))  # concrete blocks (plinth cap)
STEEL = ((176, 180, 182), (140, 144, 148), (104, 108, 112))
SAGE = ((146, 158, 134), (112, 126, 104), (80, 92, 76))
CHAR = ((134, 138, 134), (102, 106, 102), (74, 78, 76))
RUST = ((198, 120, 82), (160, 92, 60), (118, 68, 44))
CONC = ((208, 202, 188), (178, 172, 160), (138, 134, 124))
GLASSW = ((176, 152, 118), (138, 116, 88), (96, 80, 62))   # dim warm interior behind glass
AMBER3 = ((228, 192, 128), (192, 156, 96), (146, 112, 66))
DARK = ((84, 88, 86), (66, 70, 68), (52, 56, 54))
STOCK = ((176, 142, 104), (120, 134, 108), (168, 110, 84), (204, 186, 152), (150, 122, 90))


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
        """Clean ordered parallel lines, clipped to the region mask."""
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
    """Three flat horizontal value steps, hatch on the dark step only."""
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, v1, ramp[0])
    t.rect(0.0, v2, 1.0, 1.0, ramp[2])
    t.hatch(t.mask(rects=[(0.0, v2, 1.0, 1.0)]), c=ink, spacing=spacing or hs(t))


def band3_v(t, ramp, u1=0.34, u2=0.68, spacing=None, ink=INK):
    """Three flat vertical value steps, hatch on the dark step only."""
    t.fill(ramp[1])
    t.rect(0.0, 0.0, u1, 1.0, ramp[0])
    t.rect(u2, 0.0, 1.0, 1.0, ramp[2])
    t.hatch(t.mask(rects=[(u2, 0.0, 1.0, 1.0)]), c=ink, spacing=spacing or hs(t))


# ---------------- roof / structure ----------------
def roof_tile(t, seams):
    """Charcoal metal roof: 3 flat bands, standing seams, ordered hatch on the
    dark band only, roof hatch ink L >= 60 (G9); tile mean >= 95."""
    t.fill(ROOF[1])
    t.rect(0.0, 0.0, 1.0, 34.0 / 112.0, ROOF[0])
    t.rect(0.0, 68.0 / 112.0, 1.0, 1.0, ROOF[2])
    t.hatch(t.mask(rects=[(0.0, 68.0 / 112.0, 1.0, 1.0)]), c=ROOF_INK, spacing=6.0, ang=-45.0)
    for i in range(1, seams):
        u = i / float(seams)
        t.rect(u - 0.005, 0.0, u + 0.005, 1.0, ROOF[2])
        t.rect(u + 0.005, 0.0, u + 0.012, 1.0, ROOF[0])


def fascia_tile(t):
    """Canopy fascia: cream field, rust-red top and bottom trim stripes,
    3 value bands + hatch on the dark band; blank (no lettering)."""
    band3_h(t, CREAM, 0.30, 0.66, spacing=hs(t, 6.0))
    t.rect(0.0, 0.0, 1.0, 0.15, RUST[0])
    t.rect(0.0, 0.15, 1.0, 0.21, RUST[2])
    t.rect(0.0, 0.90, 1.0, 1.0, RUST[2])
    t.rect(0.0, 0.84, 1.0, 0.90, RUST[1])


def steel_tile(t):
    band3_h(t, STEEL, 0.34, 0.68, spacing=hs(t))
    t.rect(0.42, 0.0, 0.46, 1.0, STEEL[2])
    t.rect(0.46, 0.0, 0.50, 1.0, STEEL[0])


def stucco_tile(t):
    """Cream stucco store walls: 3 value bands, flat score lines, hatch on the
    dark band only."""
    band3_h(t, CREAM, 0.30, 0.64, spacing=hs(t))
    for i in range(1, 6):
        v = i / 6.0
        t.rect(0.0, v - 0.012, 1.0, v, CREAM[2])
        t.rect(0.0, v, 1.0, v + 0.010, CREAM[0])


def stone_tile(t, blocks):
    """Red rock stone plinth blocks: 3 flat tones, straight joints, ordered
    hatch on the dark blocks only."""
    t.fill(STONE[1])
    dark = []
    seq = (0, 1, 2, 1, 0, 2, 1)
    for i in range(blocks):
        u0, u1 = i / float(blocks), (i + 1) / float(blocks)
        k = seq[i % len(seq)]
        t.rect(u0 + 0.004, 0.0, u1 - 0.004, 0.86, STONE[k])
        if k == 2:
            dark.append((u0 + 0.004, 0.0, u1 - 0.004, 0.86))
        t.line([(u1 - 0.004, 0.0), (u1 - 0.004, 0.86)], STONE[2], 1.5)
    t.rect(0.0, 0.86, 1.0, 1.0, STONEC[1])
    t.rect(0.0, 0.86, 1.0, 0.90, STONEC[0])
    t.rect(0.0, 0.96, 1.0, 1.0, STONEC[2])
    if dark:
        t.hatch(t.mask(rects=dark), spacing=hs(t), ang=-45.0)


def apron_tile(t):
    """Concrete apron slab: 3 value bands, straight expansion joints in a grid,
    ordered hatch on the dark band only, no cracks / weeds / oil."""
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
    band3_h(t, AMBER3, 0.30, 0.62, spacing=hs(t, 4.0), ink=(118, 90, 54))
    t.rect(0.00, 0.00, 1.0, 0.16, DARK[2])
    t.rect(0.00, 0.84, 1.0, 1.0, DARK[2])


def bollard_tile(t):
    """Faded red bollard: 3 bands + hatch, cream reflective band near the top."""
    band3_h(t, RUST, 0.34, 0.68, spacing=hs(t, 5.0))
    t.rect(0.0, 0.16, 1.0, 0.30, CREAM[0])
    t.rect(0.0, 0.28, 1.0, 0.30, CREAM[2])


def island_tile(t):
    """Concrete pump island with faded hazard curb bands at both ends."""
    band3_h(t, CONC, 0.34, 0.68, spacing=hs(t, 5.0))
    for u0, u1 in ((0.0, 0.10), (0.90, 1.0)):
        t.rect(u0, 0.0, u1, 1.0, RUST[1])
        for j in range(3):
            a = u0 + (u1 - u0) * (0.12 + j * 0.30)
            t.rect(a, 0.0, a + (u1 - u0) * 0.14, 1.0, RUST[2])


# ---------------- storefront ----------------
def door_front_tile(t):
    """Glazed double store door: dark steel frame, two leaves, each with a
    lower kick panel and a tall dim warm glass pane, push bars."""
    t.fill(CHAR[1])
    t.rect(0.0, 0.0, 1.0, 0.05, CHAR[2])
    t.rect(0.0, 0.95, 1.0, 1.0, CHAR[2])
    t.rect(0.475, 0.0, 0.525, 1.0, CHAR[2])          # meeting stile
    for cart in (0.0, 1.0):
        u0, u1 = 0.07 + cart * 0.46, 0.45 + cart * 0.46
        # tall glass pane, dim warm interior seen through the shop
        t.rect(u0, 0.08, u1, 0.56, GLASSW[1])
        t.rect(u0, 0.08, u1, 0.26, GLASSW[0])
        t.rect(u0, 0.44, u1, 0.56, GLASSW[2])
        t.hatch(t.mask(rects=[(u0, 0.46, u1, 0.56)]), spacing=4.0, ang=-45.0)
        # shelf silhouette in the glass (flat stock blocks)
        t.rect(u0 + 0.03, 0.30, u1 - 0.03, 0.33, CHAR[2])
        t.rect(u0 + 0.03, 0.20, u0 + 0.14, 0.30, STOCK[1])
        t.rect(u0 + 0.17, 0.22, u0 + 0.28, 0.30, STOCK[2])
        t.rect(u0 + 0.31, 0.19, u1 - 0.03, 0.30, STOCK[3])
        # lower kick panel
        t.rect(u0, 0.62, u1, 0.90, CHAR[0])
        t.rect(u0, 0.86, u1, 0.90, CHAR[2])
        t.rect(u0, 0.62, u1, 0.65, CHAR[2])
        # push bar
        t.rect(u0 + 0.04, 0.60, u1 - 0.04, 0.64, STEEL[0])
        t.rect(u0 + 0.04, 0.64, u1 - 0.04, 0.655, STEEL[2])


def shopwin_tile(t):
    """Shop display window: dark frame, 4 panes by 3 mullions, dim warm
    interior with 3 shelf rows of flat stock blocks (no lettering)."""
    t.fill(CHAR[2])
    t.rect(0.05, 0.07, 0.95, 0.88, GLASSW[1])
    t.rect(0.05, 0.07, 0.95, 0.34, GLASSW[0])
    t.rect(0.05, 0.62, 0.95, 0.88, GLASSW[2])
    t.hatch(t.mask(rects=[(0.05, 64.0 / 72.0, 0.95, 0.88)]), spacing=4.0, ang=-45.0)
    for i in range(3):
        u = 0.29 + i * 0.202
        t.rect(u, 0.07, u + 0.016, 0.88, CHAR[2])
        t.rect(u + 0.016, 0.07, u + 0.024, 0.88, CHAR[0])
    # interior shelves: 3 rows, flat stock blocks (muted palette)
    for r, v in enumerate((0.30, 0.47, 0.64)):
        t.rect(0.06, v, 0.94, v + 0.022, CHAR[1])
        for c in range(10):
            u0 = 0.075 + c * 0.086
            k = (c * 3 + r) % len(STOCK)
            t.rect(u0, v - 0.075, u0 + 0.062, v, STOCK[k])
            t.rect(u0, v - 0.075, u0 + 0.062, v - 0.058, GLASSW[0])


def sashwin_tile(t):
    """Side sash window: dark frame, 2 x 2 panes, dim interior."""
    t.fill(CHAR[1])
    t.rect(0.06, 0.06, 0.94, 0.94, GLASSW[1])
    t.rect(0.06, 0.06, 0.94, 0.40, GLASSW[0])
    t.rect(0.06, 0.66, 0.94, 0.94, GLASSW[2])
    t.hatch(t.mask(rects=[(0.06, 42.0 / 56.0, 0.94, 0.94)]), spacing=4.0, ang=-45.0)
    t.rect(0.475, 0.06, 0.525, 0.94, CHAR[2])
    t.rect(0.455, 0.475, 0.545, 0.525, CHAR[2])


def vent_tile(t):
    """Steel wall vent / AC box: 3 bands, frame, 6 louvre slats, hatch on the
    dark band only."""
    band3_h(t, STEEL, 0.34, 0.68, spacing=hs(t, 4.0))
    t.rect(0.0, 0.0, 1.0, 0.10, STEEL[2])
    t.rect(0.0, 0.90, 1.0, 1.0, STEEL[2])
    t.rect(0.0, 0.0, 0.10, 1.0, STEEL[2])
    t.rect(0.90, 0.0, 1.0, 1.0, STEEL[2])
    for i in range(6):
        v = 0.16 + i * 0.125
        t.rect(0.14, v, 0.86, v + 0.05, STEEL[0])
        t.rect(0.14, v + 0.05, 0.86, v + 0.085, STEEL[2])


def signblank_tile(t):
    """Blank storefront sign board: charcoal board, cream border, rust stripes,
    NO lettering (G10)."""
    t.fill(CHAR[1])
    t.rect(0.0, 0.0, 1.0, 0.16, CHAR[0])
    t.rect(0.0, 0.82, 1.0, 1.0, CHAR[2])
    t.hatch(t.mask(rects=[(0.0, 0.82, 1.0, 1.0)]), spacing=4.0, ang=-45.0)
    t.rect(0.005, 0.08, 0.995, 0.14, CREAM[0])
    t.rect(0.005, 0.86, 0.995, 0.92, CREAM[1])
    t.rect(0.02, 0.34, 0.08, 0.38, RUST[0])
    t.rect(0.92, 0.34, 0.98, 0.38, RUST[0])


def trim_tile(t):
    band3_h(t, RUST, 0.34, 0.68, spacing=hs(t, 5.0))


def conc_tile(t):
    band3_h(t, CONC, 0.34, 0.68, spacing=hs(t, 5.0))


def dark_tile(t):
    band3_h(t, CHAR, 0.34, 0.68, spacing=hs(t, 4.0))


# ---------------- pumps, pylon, dumpster ----------------
def pump_tile(t):
    """Fuel pump face (v=0 top): charcoal head with small red rock emblem,
    blank dark dial with cream border (no digits), cream body with rust band
    and charcoal base, 3 bands + ordered hatch on dark regions."""
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.22, CHAR[1])            # head
    t.rect(0.0, 0.0, 1.0, 0.06, CHAR[0])
    t.hatch(t.mask(rects=[(0.0, 0.15, 1.0, 0.22)]), spacing=3.0, ang=-45.0)
    t.poly([(0.10, 0.13), (0.30, 0.13), (0.22, 0.04), (0.18, 0.08), (0.10, 0.13)], RUST[0])
    # blank dial
    t.rect(0.06, 0.25, 0.94, 0.47, CREAM[0])
    t.rect(0.10, 0.28, 0.90, 0.44, DARK[2])
    t.rect(0.10, 0.28, 0.90, 0.31, DARK[1])
    t.rect(0.10, 0.40, 0.90, 0.44, DARK[0])
    # body bands
    t.rect(0.0, 0.50, 1.0, 0.60, CREAM[0])
    t.rect(0.0, 0.60, 1.0, 0.66, RUST[1])
    t.rect(0.0, 0.66, 1.0, 0.69, RUST[2])
    t.rect(0.0, 0.70, 1.0, 0.88, CREAM[2])
    t.hatch(t.mask(rects=[(0.0, 0.76, 1.0, 0.88)]), spacing=3.5, ang=-45.0)
    t.rect(0.0, 0.88, 1.0, 1.0, CHAR[1])
    t.rect(0.0, 0.94, 1.0, 1.0, CHAR[2])
    t.rect(0.0, 0.50, 0.05, 0.88, CREAM[2])
    t.rect(0.95, 0.50, 1.0, 0.88, CREAM[2])


def signpanel_tile(t):
    """Blank price sign panel: cream plate, rust border, red rock mountain
    emblem, NO lettering (G10)."""
    band3_h(t, CREAM, 0.32, 0.66, spacing=hs(t, 5.0))
    t.rect(0.0, 0.0, 1.0, 0.05, RUST[1])
    t.rect(0.0, 0.95, 1.0, 1.0, RUST[2])
    t.rect(0.0, 0.0, 0.04, 1.0, RUST[1])
    t.rect(0.96, 0.0, 1.0, 1.0, RUST[2])
    # red rock mountain emblem: 3 peaks closing on the bottom frame line
    pk = [(0.16, 0.84), (0.36, 0.30), (0.44, 0.52), (0.54, 0.16), (0.66, 0.50), (0.72, 0.38), (0.86, 0.84)]
    t.poly(pk, RUST[1])
    t.poly([(0.16, 0.84), (0.36, 0.30), (0.44, 0.52), (0.40, 0.84)], RUST[0])
    t.poly([(0.54, 0.16), (0.60, 0.44), (0.54, 0.56), (0.47, 0.42)], RUST[2])
    t.line([(0.54, 0.16), (0.54, 0.84)], RUST[2], 1.2)
    t.rect(0.10, 0.84, 0.90, 0.88, RUST[2])


def signpricemid_tile(t):
    """Price board: charcoal with two blank cream price rows and rust rules,
    NO digits (G10)."""
    t.fill(CHAR[1])
    t.rect(0.0, 0.0, 1.0, 0.08, CHAR[0])
    t.rect(0.0, 0.92, 1.0, 1.0, CHAR[2])
    t.hatch(t.mask(rects=[(0.0, 0.86, 1.0, 1.0)]), spacing=4.0, ang=-45.0)
    for v0, v1 in ((0.14, 0.42), (0.50, 0.78)):
        t.rect(0.08, v0, 0.92, v1, CREAM[1])
        t.rect(0.08, v0, 0.92, v0 + 0.05, CREAM[0])
        t.rect(0.08, v1 - 0.04, 0.92, v1, CREAM[2])
        t.line([(0.08, v0), (0.92, v0), (0.92, v1), (0.08, v1), (0.08, v0)], RUST[1], 2.0)


def dumpster_tile(t):
    """Green steel dumpster side: 3 bands, vertical ribs, lid shadow band,
    ordered hatch on the dark band only (no lettering)."""
    band3_h(t, SAGE, 0.30, 0.66, spacing=hs(t, 6.0))
    for i in range(1, 6):
        u = i / 6.0
        t.rect(u - 0.012, 0.0, u, 1.0, SAGE[2])
        t.rect(u, 0.0, u + 0.016, 1.0, SAGE[0])
    t.rect(0.0, 0.0, 1.0, 0.10, SAGE[2])
    t.rect(0.0, 0.88, 1.0, 1.0, CHAR[1])


def paint_tile(name, t):
    style = L.PART_BY_NAME[name][7]["style"]
    if style == "roof":
        roof_tile(t, 10 if t.w >= 256 else 8)
    elif style == "fascia":
        fascia_tile(t)
    elif style == "steel":
        steel_tile(t)
    elif style == "stucco":
        stucco_tile(t)
    elif style == "stone":
        stone_tile(t, 7)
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
    elif style == "sashwin":
        sashwin_tile(t)
    elif style == "vent":
        vent_tile(t)
    elif style == "signblank":
        signblank_tile(t)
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
    elif style == "signpricemid":
        signpricemid_tile(t)
    elif style == "dumpster":
        dumpster_tile(t)
    elif style == "step":
        band3_h(t, CONC, 0.34, 0.68, spacing=hs(t, 4.0))
        t.rect(0.0, 0.0, 1.0, 0.18, CONC[2])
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
    for _ in range(8):
        mean = float((rgb @ w).mean())
        if 102.0 <= mean <= 108.0:
            break
        f = 105.0 / mean
        rgb = np.clip(rgb * f, 0, 255)
        g = rgb @ w
        mask = g < 50
        if mask.any():
            sc = 50.0 / np.maximum(g[mask], 1.0)
            rgb[mask] = np.clip(rgb[mask] * sc[:, None], 0, 255)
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


if __name__ == "__main__":
    main()
