"""Hand-painted 1024 px atlas for fire-station (system Python + PIL).

Flat-band ink-and-paint atlas. Every tile is built from 3 flat value steps
(light / mid / dark) plus clean ordered parallel hatch on the dark step only,
and a small set of flat accent colours for functional details (glass, sign
lettering, brass, bay digits). No random jitter, no dots, no leaf blobs, no
scratches, no streaks. Palette from Drive sheet 06, darkened so the whole
atlas luma mean sits in the 100-110 gate with no pixel under 44.
Lettering only from the sheet's own sign art: FIRE STATION No. 2, bay digits
1 and 2. The emblem is a red Maltese cross with a round brass medallion on a
cream plaque (no text).
"""
import math
import os
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "fire-station-paint.png")
FONT_BOLD = "C:/Windows/Fonts/georgiab.ttf"
FONT_SERIF = "C:/Windows/Fonts/georgia.ttf"

# flat band ramps (light, mid, dark) -- darkened for the 100-110 atlas mean
INK = (64, 46, 36)
BRICK = ((184, 96, 76), (156, 72, 56), (122, 54, 42))
MORTAR = (154, 126, 104)
CREAM = ((172, 160, 134), (142, 130, 106), (108, 98, 80))
CONC = ((148, 146, 138), (120, 118, 110), (92, 91, 85))
SLATE = ((154, 161, 167), (128, 135, 141), (102, 109, 115))
SLATE_INK = (88, 94, 100)   # roof-tile hatch ink, L ~ 92 >= 60 (G9)
GREY = ((132, 136, 130), (104, 108, 103), (78, 82, 78))
INT_DARK = ((96, 82, 71), (74, 63, 55), (56, 49, 43))
STEEL = ((148, 151, 145), (116, 119, 114), (86, 89, 84))
BRASS = ((194, 158, 82), (162, 126, 56), (116, 90, 40))
TRUCK = ((188, 102, 82), (160, 74, 60), (122, 52, 42))
GLASS = ((106, 120, 130), (78, 92, 102), (56, 67, 75))
DOOR = ((150, 162, 142), (122, 134, 116), (92, 104, 88))
INTERIOR = ((144, 126, 108), (116, 100, 86), (86, 72, 62))
RED = ((202, 102, 84), (170, 68, 54), (132, 50, 40))
MAIL = ((126, 128, 130), (98, 100, 102), (72, 74, 76))
TANK = ((158, 155, 146), (130, 127, 118), (100, 97, 90))
SLAT = ((158, 144, 118), (124, 112, 92), (90, 80, 66))
BG = (90, 88, 84)


class T:
    """One tile on its own canvas; u,v are 0..1 in tile space, v down."""

    def __init__(self, rng, w, h):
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

    def ring(self, cu, cv, ru, rv, c, w=1.5, n=28):
        pts = [(cu + ru * math.cos(2 * math.pi * i / n), cv + rv * math.sin(2 * math.pi * i / n))
               for i in range(n + 1)]
        self.line(pts, c, w)

    def disc(self, cu, cv, ru, rv, c):
        x, y = self.P(cu, cv)
        self.d.ellipse([x - ru * self.w, y - rv * self.h, x + ru * self.w, y + rv * self.h], fill=c)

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


def snap(t, palette):
    import numpy as np
    arr = np.asarray(t.img, dtype=np.int16)
    pal = np.array(palette, dtype=np.int16)
    d = ((arr[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(-1)
    out = pal[d.argmin(-1)].astype("uint8")
    t.img = Image.fromarray(out, "RGB")
    t.d = ImageDraw.Draw(t.img)


def band3_h(t, ramp, v1=0.34, v2=0.68, spacing=5.0):
    """Three flat horizontal value steps, hatch on the dark step only."""
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, v1, ramp[0])
    t.rect(0.0, v2, 1.0, 1.0, ramp[2])
    t.hatch(t.mask(rects=[(0.0, v2, 1.0, 1.0)]), spacing=spacing)


def brick_tile(t, rows, cols, ramp=BRICK, mortar=MORTAR, spacing=5.0):
    t.fill(mortar)
    seq = (0, 1, 2, 1, 0)
    dark = []
    kh = 1.0 / rows
    kw = 1.0 / cols
    for r in range(rows):
        v0 = r * kh + 0.004
        v1 = (r + 1) * kh - 0.004
        off = (0.5 if r % 2 else 0.0) * kw
        for cidx in range(-1, cols + 1):
            u0 = cidx * kw + off + 0.004
            u1 = (cidx + 1) * kw + off - 0.004
            u0c, u1c = max(0.0, u0), min(1.0, u1)
            if u1c - u0c < 0.006:
                continue
            k = seq[(r * 3 + cidx * 2) % 5]
            t.rect(u0c, v0, u1c, v1, ramp[k])
            if k == 2:
                dark.append((u0c, v0, u1c, v1))
    if dark:
        t.hatch(t.mask(rects=dark), spacing=spacing, ang=-45.0)


def stone_tile(t, blocks, ramp=CREAM):
    t.fill(ramp[1])
    dark = []
    seq = (0, 1, 2, 1)
    for i in range(blocks):
        u0, u1 = i / float(blocks), (i + 1) / float(blocks)
        k = seq[i % 4]
        t.rect(u0 + 0.003, 0.0, u1 - 0.003, 1.0, ramp[k])
        t.line([(u1 - 0.003, 0.0), (u1 - 0.003, 1.0)], ramp[2], 1.5)
        if k == 2:
            dark.append((u0 + 0.003, 0.0, u1 - 0.003, 1.0))
    if dark:
        t.hatch(t.mask(rects=dark), spacing=5.0)


def concrete_tile(t, ramp=CONC, joints=2):
    t.fill(ramp[1])
    dark = []
    seq = (0, 1, 2, 1)
    seg = 1.0 / max(1, joints + 1)
    for i in range(joints + 1):
        v0, v1 = i * seg, (i + 1) * seg
        k = seq[i % 4]
        t.rect(0.0, v0, 1.0, v1 - 0.006, ramp[k])
        if k == 2:
            dark.append((0.0, v0, 1.0, v1 - 0.006))
        if i:
            t.line([(0.0, v0), (1.0, v0)], ramp[2], 1.5)
    if dark:
        t.hatch(t.mask(rects=dark), spacing=5.5, ang=-45.0)


def slate_tile(t, seams, rows, ramp=SLATE, spacing=5.0, ink=SLATE_INK):
    t.fill(ramp[1])
    dark = []
    seq = (0, 1, 2, 1, 0)
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        off = 0.5 if r % 2 else 0.0
        for i in range(-1, seams + 1):
            u0 = (i + off) / seams
            u1 = (i + 1 + off) / seams
            u0c, u1c = max(0.0, u0), min(1.0, u1)
            if u1c - u0c < 0.01:
                continue
            k = seq[(r * 3 + i * 2) % 5]
            t.rect(u0c + 0.002, v0 + 0.012, u1c - 0.002, v1 - 0.012, ramp[k])
            if k == 2:
                dark.append((u0c + 0.002, v0 + 0.012, u1c - 0.002, v1 - 0.012))
        if r:
            t.line([(0.0, v0), (1.0, v0)], ramp[2], 1.6)
    for i in range(1, seams):
        t.line([(i / float(seams), 0.0), (i / float(seams), 1.0)], ramp[2], 1.6)
    if dark:
        t.hatch(t.mask(rects=dark), c=ink, spacing=spacing, ang=-45.0)


def window_tile(t, ramp=GLASS):
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.08, CREAM[0])
    t.rect(0.0, 0.08, 1.0, 0.14, CREAM[2])
    t.rect(0.0, 0.86, 1.0, 1.0, CREAM[0])
    t.rect(0.0, 0.93, 1.0, 1.0, CREAM[2])
    t.rect(0.15, 0.17, 0.85, 0.85, ramp[1])
    t.rect(0.15, 0.17, 0.85, 0.42, ramp[0])
    t.rect(0.15, 0.64, 0.85, 0.85, ramp[2])
    t.hatch(t.mask(rects=[(0.15, 0.64, 0.85, 0.85)]), spacing=4.5)
    t.rect(0.47, 0.17, 0.53, 0.85, CREAM[1])
    t.rect(0.15, 0.48, 0.85, 0.54, CREAM[1])
    t.line([(0.47, 0.17), (0.47, 0.85)], CREAM[0], 1.0)


def door_tile(t, ramp=DOOR, side=False, window=True):
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, 0.10, CREAM[1])
    t.rect(0.06, 0.10, 0.94, 0.96, ramp[2])
    t.rect(0.10, 0.13, 0.90, 0.94, ramp[1])
    t.poly([(0.10, 0.13), (0.50, 0.13), (0.28, 0.94), (0.10, 0.94)], ramp[0])
    dark = [(0.50, 0.13), (0.90, 0.13), (0.90, 0.94), (0.62, 0.94)]
    t.poly(dark, ramp[2])
    if window:
        t.rect(0.22, 0.18, 0.78, 0.46, GLASS[1])
        t.rect(0.22, 0.38, 0.78, 0.46, GLASS[2])
        t.hatch(t.mask(rects=[(0.22, 0.38, 0.78, 0.46)]), spacing=4.0)
        t.rect(0.48, 0.18, 0.52, 0.46, CREAM[1])
    t.rect(0.22, 0.54, 0.78, 0.68, ramp[0])
    t.rect(0.22, 0.68, 0.78, 0.84, ramp[2])
    t.rect(0.14, 0.86, 0.86, 0.92, ramp[2])
    t.rect(0.70, 0.48, 0.77, 0.54, BRASS[1])
    t.hatch(t.mask(polys=[dark]), spacing=5.0)


def baydoor_tile(t):
    t.fill(CREAM[2])
    cols, rows = 5, 5
    dark = []
    glow = []
    for r in range(rows):
        for c in range(cols):
            u0 = 0.03 + c * 0.19
            u1 = u0 + 0.175
            v0 = 0.03 + r * 0.19
            v1 = v0 + 0.172
            if r == 2:
                t.rect(u0, v0, u1, v1, GLASS[1])
                t.rect(u0, v0, u1, v0 + 0.055, GLASS[0])
                t.rect(u0, v1 - 0.05, u1, v1, GLASS[2])
                glow.append((u0, v1 - 0.05, u1, v1))
                continue
            k = (0, 1, 2, 1, 0)[(r * 3 + c * 2) % 5]
            t.rect(u0, v0, u1, v1, CREAM[k])
            if k == 2:
                dark.append((u0, v0, u1, v1))
    if dark:
        t.hatch(t.mask(rects=dark), spacing=4.5)
    if glow:
        t.hatch(t.mask(rects=glow), spacing=4.0)
    try:
        f1 = ImageFont.truetype(FONT_BOLD, max(8, int(t.h * 0.17)))
    except Exception:
        f1 = ImageFont.load_default()
    for r in (1, 3):
        cx = (0.03 + 2 * 0.19 + 0.0875) * t.w
        cy = (0.03 + r * 0.19 + 0.086) * t.h
        t.d.text((cx, cy), "1", font=f1, fill=INK, anchor="mm")
    snap(t, [CREAM[0], CREAM[1], CREAM[2], GLASS[0], GLASS[1], GLASS[2], INK])


def rolldoor_tile(t):
    """Raised bay 2 roll-up door: 2 rows of 5 cream panels, curved bottom edge, "2" in the lower row."""
    t.fill(CREAM[2])
    dark = []
    cols = 5
    for r in range(2):
        v0 = 0.04 + r * 0.38
        v1 = v0 + 0.34
        for c in range(cols):
            u0 = 0.02 + c * 0.192
            u1 = u0 + 0.176
            k = (0, 1, 2, 1, 0)[(r * 3 + c * 2) % 5]
            t.rect(u0, v0, u1, v1, CREAM[k])
            if k == 2:
                dark.append((u0, v0, u1, v1))
        t.line([(0.0, v1 + 0.008), (1.0, v1 + 0.008)], CREAM[2], 1.6)
    # curved bottom edge of the roll-up door: arc dips down in the middle
    arc = [(u / 32.0, 0.78 + 0.18 * math.sin(math.pi * u / 32.0)) for u in range(33)]
    t.poly(arc + [(1.0, 1.0), (0.0, 1.0)], CREAM[2])
    t.line(arc, INK, 1.6)
    if dark:
        t.hatch(t.mask(rects=dark), spacing=4.5)
    try:
        f2 = ImageFont.truetype(FONT_BOLD, max(10, int(t.h * 0.40)))
    except Exception:
        f2 = ImageFont.load_default()
    t.d.text((t.w * 0.5, t.h * 0.60), "2", font=f2, fill=CREAM[0], anchor="mm",
             stroke_width=1, stroke_fill=INK)
    snap(t, [CREAM[0], CREAM[1], CREAM[2], INK])


def sign_tile(t):
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.30, CREAM[0])
    t.rect(0.0, 0.70, 1.0, 1.0, CREAM[2])
    t.hatch(t.mask(rects=[(0.0, 0.70, 1.0, 1.0)]), spacing=5.0, ang=-45.0)
    for (u0, v0, u1, v1) in ((0.006, 0.08, 0.994, 0.08), (0.006, 0.90, 0.994, 0.90),
                             (0.006, 0.08, 0.006, 0.90), (0.994, 0.08, 0.994, 0.90)):
        t.line([(u0, v0), (u1, v1)], INK, 1.5)

    def fit(text, maxw, maxfs, bold):
        fs = maxfs
        path = FONT_BOLD if bold else FONT_SERIF
        while fs > 8:
            f = ImageFont.truetype(path, fs)
            if t.d.textlength(text, font=f) <= maxw:
                return f
            fs -= 1
        return ImageFont.load_default()
    ty = t.h * 0.50
    f_main = fit("FIRE STATION", 0.70 * t.w, int(t.h * 0.58), False)
    f_no = fit("No. 2", 0.17 * t.w, int(t.h * 0.48), True)
    t.d.text((t.w * 0.06, ty), "FIRE STATION", font=f_main, fill=INK, anchor="lm")
    t.d.text((t.w * 0.955, ty), "No. 2", font=f_no, fill=RED[2], anchor="rm")
    snap(t, [CREAM[0], CREAM[1], CREAM[2], INK, RED[2]])


def emblem_tile(t):
    """Cream plaque, red Maltese cross (4 broad flared arms with V notches) and a
    round brass medallion in the middle."""
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.22, CREAM[0])
    t.rect(0.0, 0.82, 1.0, 1.0, CREAM[2])
    t.hatch(t.mask(rects=[(0.0, 0.82, 1.0, 1.0)]), spacing=4.5)
    W, H = float(t.w), float(t.h)
    cx, cy = W * 0.5, H * 0.5
    R = H * 0.43
    r0, w0 = H * 0.05, H * 0.06
    r1, w1, notch = R, H * 0.19, H * 0.065
    for ang in (0, 90, 180, 270):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        loc = [(r0, -w0), (r1, -w1), (r1 - notch, 0.0), (r1, w1), (r0, w0)]
        pts = [((cx + ca * r - sa * w) / W, (cy + sa * r + ca * w) / H) for r, w in loc]
        t.poly(pts, RED[1])
        t.line(pts + [pts[0]], INK, 1.0)
    rpx = H * 0.165
    ru, rv = rpx / W, rpx / H
    t.disc(0.5, 0.5, ru, rv, BRASS[0])
    t.ring(0.5, 0.5, ru, rv, INK, 1.2)
    t.disc(0.5, 0.5, ru * 0.72, rv * 0.72, BRASS[1])
    t.disc(0.5, 0.5, ru * 0.34, rv * 0.34, RED[2])


def glass_tile(t):
    """Flat glass pane tile: 3 glass tones plus a dark sill band."""
    t.fill(GLASS[1])
    t.rect(0.0, 0.0, 1.0, 0.28, GLASS[0])
    t.rect(0.0, 0.70, 1.0, 1.0, GLASS[2])
    t.hatch(t.mask(rects=[(0.0, 0.70, 1.0, 1.0)]), spacing=4.5)
    t.rect(0.46, 0.0, 0.54, 1.0, CREAM[2])
    t.rect(0.0, 0.40, 1.0, 0.46, CREAM[2])


def step_tile(t):
    """Concrete step / pad: mid band on top, dark band below, hatch on the dark band only."""
    t.fill(CONC[1])
    t.rect(0.0, 0.50, 1.0, 1.0, CONC[2])
    t.hatch(t.mask(rects=[(0.0, 0.50, 1.0, 1.0)]), spacing=4.5, ang=-45.0)


def redbox_tile(t):
    band3_h(t, RED, 0.30, 0.72, spacing=4.5)
    t.rect(0.10, 0.14, 0.90, 0.86, INK)
    t.rect(0.14, 0.18, 0.86, 0.82, RED[1])
    t.rect(0.14, 0.18, 0.86, 0.34, RED[0])
    t.disc(0.5, 0.46, 0.15, 0.15, CREAM[0])
    t.ring(0.5, 0.46, 0.15, 0.15, INK, 1.2)
    t.rect(0.42, 0.62, 0.58, 0.76, BRASS[1])


def louver_tile(t):
    t.fill(SLAT[2])
    t.rect(0.0, 0.0, 0.08, 1.0, CREAM[1])
    t.rect(0.92, 0.0, 1.0, 1.0, CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.08, CREAM[1])
    t.rect(0.0, 0.92, 1.0, 1.0, CREAM[1])
    dark = []
    n = 6
    for i in range(n):
        v0 = 0.10 + i * (0.80 / n)
        v1 = v0 + (0.80 / n) * 0.72
        k = (0, 1, 2)[i % 3]
        t.rect(0.08, v0, 0.92, v1, SLAT[k])
        if k == 2:
            dark.append((0.08, v0, 0.92, v1))
    if dark:
        t.hatch(t.mask(rects=dark), spacing=4.0)


def truck_tile(t):
    t.fill(TRUCK[1])
    t.rect(0.0, 0.0, 1.0, 0.32, TRUCK[0])
    t.rect(0.0, 0.70, 1.0, 1.0, TRUCK[2])
    t.hatch(t.mask(rects=[(0.0, 0.70, 1.0, 1.0)]), spacing=5.0)
    t.rect(0.14, 0.10, 0.86, 0.30, GLASS[1])
    t.rect(0.14, 0.10, 0.86, 0.16, GLASS[0])
    t.rect(0.48, 0.10, 0.52, 0.30, TRUCK[2])
    t.rect(0.0, 0.36, 1.0, 0.42, CREAM[1])
    t.rect(0.28, 0.48, 0.72, 0.68, STEEL[2])
    t.rect(0.0, 0.84, 1.0, 1.0, STEEL[1])
    t.rect(0.0, 0.94, 1.0, 1.0, STEEL[2])


def drum_tile(t):
    t.fill(TANK[1])
    t.rect(0.0, 0.0, 1.0, 0.30, TANK[0])
    t.rect(0.0, 0.62, 1.0, 1.0, TANK[2])
    t.hatch(t.mask(rects=[(0.0, 0.62, 1.0, 1.0)]), spacing=5.0)
    for v in (0.0, 0.44, 0.88, 1.0):
        vv = min(max(v, 0.0), 0.96)
        t.rect(0.0, vv, 1.0, min(1.0, vv + 0.045), STEEL[2])
    t.line([(0.5, 0.0), (0.5, 1.0)], STEEL[2], 1.4)


def tank_tile(t):
    t.fill(TANK[1])
    t.rect(0.0, 0.0, 1.0, 0.32, TANK[0])
    t.rect(0.0, 0.66, 1.0, 1.0, TANK[2])
    t.hatch(t.mask(rects=[(0.0, 0.66, 1.0, 1.0)]), spacing=5.0)
    for u0 in (0.20, 0.72):
        t.rect(u0, 0.0, u0 + 0.06, 1.0, STEEL[2])
    t.rect(0.0, 0.46, 1.0, 0.50, STEEL[2])


def generator_tile(t):
    band3_h(t, STEEL, 0.30, 0.70, spacing=5.0)
    t.rect(0.10, 0.08, 0.62, 0.26, STEEL[2])
    t.rect(0.14, 0.12, 0.58, 0.16, STEEL[0])
    t.rect(0.14, 0.19, 0.58, 0.23, STEEL[0])
    t.disc(0.80, 0.17, 0.10, 0.10, CREAM[0])
    t.ring(0.80, 0.17, 0.10, 0.10, STEEL[2], 1.4)
    t.rect(0.10, 0.40, 0.56, 0.82, STEEL[2])
    t.rect(0.14, 0.44, 0.52, 0.78, STEEL[1])
    t.rect(0.64, 0.40, 0.90, 0.82, STEEL[2])
    t.rect(0.67, 0.44, 0.87, 0.78, STEEL[1])


def elecbox_tile(t):
    band3_h(t, STEEL, 0.30, 0.70, spacing=5.0)
    t.rect(0.10, 0.12, 0.90, 0.88, STEEL[2])
    t.rect(0.15, 0.17, 0.85, 0.83, STEEL[1])
    t.rect(0.15, 0.17, 0.85, 0.30, STEEL[0])
    t.rect(0.45, 0.45, 0.55, 0.55, STEEL[2])


def mailbox_tile(t):
    band3_h(t, MAIL, 0.30, 0.70, spacing=5.0)
    t.rect(0.14, 0.18, 0.86, 0.30, MAIL[2])
    t.rect(0.20, 0.60, 0.80, 0.66, MAIL[0])
    t.rect(0.24, 0.74, 0.76, 0.80, CREAM[1])


def interior_tile(t, ramp=INT_DARK):
    t.fill(ramp[2])
    rows, cols = 12, 6
    seq = (0, 1, 2, 1, 0)
    dark = []
    for r in range(rows):
        v0, v1 = r / float(rows), (r + 1) / float(rows)
        off = 0.5 / cols if r % 2 else 0.0
        for c in range(-1, cols + 1):
            u0, u1 = (c + off) / cols, (c + 1 + off) / cols
            u0c, u1c = max(0.0, u0 + 0.004), min(1.0, u1 - 0.004)
            if u1c - u0c < 0.01:
                continue
            k = seq[(r * 3 + c * 2) % 5]
            t.rect(u0c, v0 + 0.004, u1c, v1 - 0.004, ramp[k])
            if k == 2:
                dark.append((u0c, v0 + 0.004, u1c, v1 - 0.004))
    if dark:
        t.hatch(t.mask(rects=dark), spacing=5.0)


def door_grey_tile(t):
    """Plain grey door leaf (no glazing, no green)."""
    ramp = GREY
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, 0.10, CREAM[1])
    t.rect(0.06, 0.10, 0.94, 0.96, ramp[2])
    t.rect(0.10, 0.13, 0.90, 0.94, ramp[1])
    t.poly([(0.10, 0.13), (0.50, 0.13), (0.28, 0.94), (0.10, 0.94)], ramp[0])
    dark = [(0.50, 0.13), (0.90, 0.13), (0.90, 0.94), (0.62, 0.94)]
    t.poly(dark, ramp[2])
    t.rect(0.22, 0.24, 0.78, 0.74, ramp[0])
    t.rect(0.22, 0.50, 0.78, 0.74, ramp[2])
    t.line([(0.22, 0.50), (0.78, 0.50)], INK, 1.4)
    t.line([(0.22, 0.74), (0.78, 0.74)], INK, 1.4)
    t.rect(0.14, 0.84, 0.86, 0.90, ramp[2])
    t.hatch(t.mask(polys=[dark]), spacing=5.0)


def hose_rack_tile(t, ramp=((88, 76, 66), (66, 57, 50), (48, 42, 37))):
    """Dark bay recess wall tile with a painted hose rack and red hose coil."""
    t.fill(ramp[1])
    rows, cols = 6, 4
    seq = (0, 1, 2, 1, 0)
    dark = []
    for r in range(rows):
        v0, v1 = r / float(rows), (r + 1) / float(rows)
        off = 0.5 / cols if r % 2 else 0.0
        for c in range(-1, cols + 1):
            u0, u1 = (c + off) / cols, (c + 1 + off) / cols
            u0c, u1c = max(0.0, u0 + 0.004), min(1.0, u1 - 0.004)
            if u1c - u0c < 0.01:
                continue
            k = seq[(r * 3 + c * 2) % 5]
            t.rect(u0c, v0 + 0.004, u1c, v1 - 0.004, ramp[k])
            if k == 2:
                dark.append((u0c, v0 + 0.004, u1c, v1 - 0.004))
    if dark:
        t.hatch(t.mask(rects=dark), spacing=5.0)
    # rack: two steel brackets and a red coiled hose
    t.rect(0.16, 0.16, 0.20, 0.84, STEEL[2])
    t.rect(0.80, 0.16, 0.84, 0.84, STEEL[2])
    t.rect(0.16, 0.38, 0.84, 0.42, STEEL[2])
    for rr, c in ((0.20, RED[2]), (0.145, RED[2]), (0.09, RED[2])):
        t.ring(0.5, 0.60, rr * 0.9, rr * 1.35, c, 3.0, n=36)
    t.rect(0.46, 0.18, 0.54, 0.32, STEEL[2])


def paint_tile(name, t):
    if name in ("Roof_Flat", "Roof_Wing_A", "Roof_Wing_B"):
        slate_tile(t, 8 if name == "Roof_Flat" else 4, 5 if name == "Roof_Flat" else 3)
    elif name == "Tower_Roof":
        slate_tile(t, 4, 4)
    elif name in ("Cornice_F", "Cornice_B", "Cornice_W", "Cornice_E", "Tower_Band", "Coping_F",
                  "Coping_B", "Coping_W", "Coping_E", "Lintel_Bay1", "Lintel_Bay2",
                  "Pier_SW_Coping", "Centre_Parapet_Coping", "Right_Step_Coping", "Pier_SE_Coping"):
        stone_tile(t, 6 if t.w >= 100 else (3 if t.w >= 48 else 2))
    elif name in ("Parapet_F", "Parapet_B", "Parapet_W", "Parapet_E",
                  "Pier_SW_Brick", "Centre_Parapet_Brick", "Right_Step_Brick", "Pier_SE_Brick"):
        brick_tile(t, 2, max(3, int(round(t.w / 16.0))))
    elif name == "Tower_Shaft":
        brick_tile(t, 28, 8, spacing=6.0)
    elif name in ("Wall_E", "Wall_W", "Wall_Back", "Front_Bay1_Header", "Front_Bay2_Header"):
        brick_tile(t, 22 if name.startswith("Wall") else 8, 14 if name.startswith("Wall") else 12)
    elif name.startswith("Front_Pier_") or name == "Front_Corner_Pier":
        brick_tile(t, max(6, int(round(t.h / 8.0))), 4 if t.w >= 40 else 2)
    elif name == "Bay1_Door":
        baydoor_tile(t)
    elif name == "Bay2_RollDoor":
        rolldoor_tile(t)
    elif name == "Bay2_Wall_A":
        hose_rack_tile(t)
    elif name in ("Bay2_Wall_B", "Bay2_Back", "Bay2_Ceiling"):
        interior_tile(t)
    elif name == "Truck_Body":
        truck_tile(t)
    elif name in ("Ped_Door_A", "Ped_Door_B"):
        door_tile(t, DOOR)
    elif name == "Side_Door_E2":
        door_grey_tile(t)
    elif name.startswith("Side_Door_") or name in ("Back_Door", "Rear_Door_W"):
        door_tile(t, DOOR, side=True)
    elif name == "Tower_Hatch":
        door_tile(t, DOOR, window=False)
    elif name.startswith("Win_") or name.startswith("Back_Win_"):
        window_tile(t)
    elif name in ("Lamp_Front", "Lamp_E", "Lamp_E2"):
        band3_h(t, BRASS, 0.30, 0.68, spacing=4.5)
        t.rect(0.26, 0.12, 0.74, 0.36, CREAM[0])
    elif name == "Tower_Finial_Ball":
        band3_h(t, BRASS, 0.34, 0.68, spacing=4.0)
    elif name == "Alarm_Box":
        redbox_tile(t)
    elif name == "Mailbox_Black":
        mailbox_tile(t)
    elif name in ("Electric_Box", "Junction_Box"):
        elecbox_tile(t)
    elif name == "Sign_Board":
        sign_tile(t)
    elif name == "Emblem_Board":
        emblem_tile(t)
    elif name == "Foundation":
        concrete_tile(t, joints=2)
    elif name in ("Step_E1", "Step_E2", "Step_E1b_Low", "Step_E2b_Low", "Step_Ped_1", "Step_Ped_2",
                  "Step_Rear_W", "Step_Back", "Pad_Gen"):
        step_tile(t)
    elif name == "Generator":
        generator_tile(t)
    elif name == "Tank":
        tank_tile(t)
    elif name == "Tower_Drum":
        drum_tile(t)
    elif name in ("Tower_Vent", "Tower_Vent_F", "Louver_E", "Low_Vent_W"):
        louver_tile(t)
    elif name == "Win_Front_Up":
        glass_tile(t)
    elif name == "Win_Front_Up_Board":
        stone_tile(t, 3)
    elif name in L.LINTEL_SILL or name in ("Lintel_Bay1", "Lintel_Bay2"):
        stone_tile(t, 3 if t.w >= 48 else 2)
    elif name in ("Tower_Rail_F", "Tower_Rail_B", "Tower_Rail_W", "Tower_Rail_E",
                  "Tower_MidRail_F", "Tower_MidRail_B", "Tower_MidRail_W", "Tower_MidRail_E",
                  "Tower_Post_1", "Tower_Post_2", "Tower_Post_3", "Tower_Post_4",
                  "Tower_Post_5", "Tower_Post_6", "Tower_Post_7", "Tower_Post_8",
                  "Tower_RoofPost_1", "Tower_RoofPost_2", "Tower_RoofPost_3", "Tower_RoofPost_4",
                  "Tower_Deck", "Tower_Hoop_1", "Tower_Hoop_2", "Tower_Hoop_3",
                  "Tower_Finial_Rod", "Saddle_1", "Saddle_2", "Tank_Cap", "Lamp_Front_Arm",
                  "Lamp_E_Arm", "Lamp_E2_Arm", "Front_Lamp_1", "Front_Lamp_2",
                  "Downspout_E1", "Downspout_E2", "Hopper_E1", "Hopper_E2", "Conduit_F",
                  "Downspout_E1_Shoe", "Downspout_E2_Shoe"):
        band3_h(t, STEEL, 0.32, 0.70)
    else:
        raise RuntimeError("no painter for " + name)


def main():
    import numpy as np
    rects = L.tile_rects()
    atlas = Image.new("RGB", (L.ATLAS, L.ATLAS), BG)
    worst = []
    for p in L.PARTS:
        name = p[0]
        x0, y0, x1, y1 = rects[name]
        t = T(None, x1 - x0, y1 - y0)
        paint_tile(name, t)
        atlas.paste(t.img, (x0, y0))
        arr = np.asarray(t.img, dtype=np.uint32)
        key = (arr[..., 0] << 16) | (arr[..., 1] << 8) | arr[..., 2]
        vals, cnt = np.unique(key, return_counts=True)
        top = float(np.sort(cnt)[-6:].sum()) / float(key.size)
        worst.append((len(vals), top, name))
    # luma floor: nothing under 50 (gate needs min >= 44)
    g = np.asarray(atlas.convert("L"), dtype=np.float32)
    rgb = np.asarray(atlas, dtype=np.float32).copy()
    mask = g < 50
    if mask.any():
        sc = 50.0 / np.maximum(g[mask], 1.0)
        rgb[mask] = np.clip(rgb[mask] * sc[:, None], 0, 255)
    atlas = Image.fromarray(rgb.astype("uint8"), "RGB")
    atlas.save(OUT)
    gv = np.asarray(atlas.convert("L"), dtype=np.float32)
    print("ATLAS %s %dx%d minL=%d maxL=%d meanL=%.2f" % (
        OUT, atlas.size[0], atlas.size[1], int(gv.min()), int(gv.max()), float(gv.mean())))
    tiles = sorted((float(gv[y0:y1, x0:x1].mean()), n) for n, (x0, y0, x1, y1) in rects.items())
    print("DARKEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[:5]))
    print("BRIGHTEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[-5:]))
    worst.sort(reverse=True)
    print("MAX distinct RGB per tile:", [(n, d, round(s * 100, 1)) for d, s, n in worst[:5]])
    worst.sort(key=lambda z: z[1])
    print("LOWEST top-6 share:", [(n, d, round(s * 100, 1)) for d, s, n in worst[:5]])


if __name__ == "__main__":
    main()
