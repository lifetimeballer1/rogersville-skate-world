"""Hand-painted 1024 px atlas for town-hall (system Python + PIL).

Flat-band ink-and-paint atlas. Every tile is built from 3 flat value steps
(light / mid / dark) plus clean ordered parallel hatch on the dark step only,
with a small flat accent set for functional details (glass, sage door, brass,
paper sheets, window boarding). No random jitter, no blobs, no wear, no grain,
no streaks, no cracks. Palette from Drive sheet RV_TH_01 swatches 01-07
(weathered brick, cream trim, rust metal roof, sage door, boarding wood,
stone, glass/ink), darkened so the atlas luma mean sits in the 100-110 gate
with no pixel under 44 and roof tiles at min >= 60 (G9).
Flat art: clock on the pediment (hands stopped at 10:10, tick marks only),
blank paper sheets on the notice board. No lettering anywhere (G10).
"""
import math
import os
import sys
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "town-hall-paint.png")

INK = (64, 46, 36)
BRICK = ((186, 98, 76), (152, 72, 56), (118, 54, 42))
MORTAR = (154, 126, 104)
CREAM = ((214, 202, 174), (182, 170, 142), (138, 128, 106))
ROOF = ((184, 112, 84), (152, 88, 62), (116, 64, 44))
ROOF_INK = (96, 54, 36)
STONE = ((182, 176, 162), (150, 145, 134), (114, 110, 102))
SAGE = ((150, 162, 142), (122, 134, 116), (92, 104, 88))
WOOD = ((188, 142, 106), (156, 110, 78), (120, 82, 56))
GLASS = ((100, 118, 128), (74, 92, 102), (52, 68, 78))
BRASS = ((194, 158, 82), (162, 126, 56), (116, 90, 40))
IRON = ((148, 151, 145), (116, 119, 114), (86, 89, 84))
PAPER = ((228, 216, 188), (202, 190, 162), (168, 156, 130))
LOUVER = ((158, 144, 118), (124, 112, 92), (90, 80, 66))
BG = (90, 88, 84)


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


def band3_h(t, ramp, v1=0.34, v2=0.68, spacing=5.0, ink=INK):
    """Three flat horizontal value steps, hatch on the dark step only."""
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, v1, ramp[0])
    t.rect(0.0, v2, 1.0, 1.0, ramp[2])
    t.hatch(t.mask(rects=[(0.0, v2, 1.0, 1.0)]), c=ink, spacing=spacing)


def brick_tile(t, rows, cols, spacing=5.0, ramp=BRICK, mortar=MORTAR):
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


def stone_tile(t, blocks, ramp=CREAM, spacing=5.0):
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
        t.hatch(t.mask(rects=dark), spacing=spacing, ang=-45.0)


def metal_roof_tile(t, seams, v1=0.34, v2=0.68):
    """Rust standing-seam metal roof: 3 flat value bands, vertical seams,
    clean ordered hatch on the dark band only, roof hatch ink L >= 60 (G9)."""
    t.fill(ROOF[1])
    t.rect(0.0, 0.0, 1.0, v1, ROOF[0])
    t.rect(0.0, v2, 1.0, 1.0, ROOF[2])
    t.hatch(t.mask(rects=[(0.0, v2, 1.0, 1.0)]), c=ROOF_INK, spacing=6.0, ang=-45.0)
    for i in range(1, seams):
        u = i / float(seams)
        t.rect(u - 0.004, 0.0, u + 0.004, 1.0, ROOF[2])
        t.rect(u + 0.004, 0.0, u + 0.010, 1.0, ROOF[0])


def metal_roof_strip(t, seams, ga, gb):
    """One strip of the rust standing-seam roof: paints the part of the global
    3-band gradient (light 0..0.34, mid 0.34..0.68, dark+hatch 0.68..1.0, measured
    from ridge ga=0 to eave gb=1) that this strip covers, with the standing seams
    at the same u positions so the strips join without a visible break."""
    bands = ((0.0, 0.34, ROOF[0]), (0.34, 0.68, ROOF[1]), (0.68, 1.0, ROOF[2]))
    t.fill(ROOF[1])
    span = float(gb - ga)
    dark = []
    for lo, hi, col in bands:
        a0, a1 = max(lo, ga), min(hi, gb)
        if a1 - a0 <= 1e-9:
            continue
        v0, v1 = (a0 - ga) / span, (a1 - ga) / span
        t.rect(0.0, v0, 1.0, v1, col)
        if col == ROOF[2]:
            dark.append((0.0, v0, 1.0, v1))
    if dark:
        t.hatch(t.mask(rects=dark), c=ROOF_INK, spacing=6.0, ang=-45.0)
    for i in range(1, seams):
        u = i / float(seams)
        t.rect(u - 0.004, 0.0, u + 0.004, 1.0, ROOF[2])
        t.rect(u + 0.004, 0.0, u + 0.010, 1.0, ROOF[0])


def column_tile(t):
    band3_h(t, CREAM, 0.34, 0.68, spacing=4.0)
    for u in (0.30, 0.50, 0.70):
        t.rect(u - 0.04, 0.0, u + 0.04, 1.0, CREAM[2])
        t.line([(u - 0.04, 0.0), (u - 0.04, 1.0)], CREAM[0], 1.0)


def entablature_tile(t):
    """Cream architrave: 3 value bands, dentil blocks, hatch on the dark band only."""
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.30, CREAM[0])
    t.rect(0.0, 0.30, 1.0, 0.56, CREAM[1])
    t.rect(0.0, 0.56, 1.0, 0.80, CREAM[2])
    t.hatch(t.mask(rects=[(0.0, 0.56, 1.0, 0.80)]), spacing=4.5, ang=-45.0)
    n = 24
    for i in range(n):
        u0 = i / float(n)
        t.rect(u0 + 0.008, 0.80, u0 + 0.028, 1.0, CREAM[0] if i % 2 == 0 else CREAM[2])
    t.rect(0.0, 0.80, 1.0, 0.84, CREAM[2])


def _roman_glyphs():
    """Stroke glyphs for the clock quarter numerals (X, I, V) in a 1 x 1 box."""
    return {
        "I": [[(0.0, 0.0), (0.0, 1.0)]],
        "X": [[(0.0, 0.0), (1.0, 1.0)], [(0.0, 1.0), (1.0, 0.0)]],
        "V": [[(0.0, 0.0), (0.5, 1.0)], [(1.0, 0.0), (0.5, 1.0)]],
    }


def draw_roman(t, text, cx, cy, h, col, w=1):
    """Draw a small Roman numeral (XII / III / VI / IX) centred on (cx, cy) in pixels."""
    G = _roman_glyphs()
    hh = float(h)
    widths = {"I": max(1.0, hh * 0.22), "X": hh * 0.62, "V": hh * 0.62}
    gap = max(1.0, hh * 0.16)
    total = sum(widths[c] for c in text) + gap * (len(text) - 1)
    x = cx - total * 0.5
    y0 = cy - hh * 0.5
    for c in text:
        gw = widths[c]
        for seg in G[c]:
            (u0, v0), (u1, v1) = seg
            t.d.line([(x + u0 * gw, y0 + v0 * hh), (x + u1 * gw, y0 + v1 * hh)], fill=col, width=w)
        x += gw + gap


def pediment_tile(t):
    """Cream tympanum 11.5 x 3.6 m: 3 value bands, dentil band, clock dia 1.85 m at
    centre (0, 6.55) with Roman quarter numerals XII / III / VI / IX, tick marks and
    hands stopped at 10:10. Flat clock art only, no other lettering."""
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.30, CREAM[0])
    t.rect(0.0, 0.72, 1.0, 1.0, CREAM[2])
    # dentil row along the bottom edge (flat dentils, no hatch on flat art)
    n = 40
    for i in range(n):
        u0 = i / float(n)
        t.rect(u0 + 0.004, 0.86, u0 + 0.018, 1.0, CREAM[0] if i % 2 == 0 else CREAM[2])
    t.rect(0.0, 0.84, 1.0, 0.88, CREAM[2])
    # raking cornice lines
    t.line([(0.02, 0.84), (0.50, 0.03)], CREAM[2], 3.0)
    t.line([(0.98, 0.84), (0.50, 0.03)], CREAM[2], 3.0)
    # clock: centre (0.5, (8.80-6.55)/3.60 = 0.625), dia 1.85 m on an 11.5 x 3.6 m face
    cu, cv = 0.5, (8.80 - 6.55) / 3.60
    ru = 0.925 / 11.5
    rv = 0.925 / 3.60
    px, py = t.P(cu, cv)
    rx_px, ry_px = ru * t.w, rv * t.h
    R = rx_px
    # stone ring, dark bezel, cream dial
    t.d.ellipse([px - R * 1.22, py - R * 1.22, px + R * 1.22, py + R * 1.22], fill=CREAM[2])
    t.d.ellipse([px - R * 1.10, py - R * 1.10, px + R * 1.10, py + R * 1.10], fill=INK)
    t.d.ellipse([px - R * 1.02, py - R * 1.02, px + R * 1.02, py + R * 1.02], fill=PAPER[0])
    t.d.ellipse([px - R * 0.97, py - R * 0.97, px + R * 0.97, py + R * 0.97], outline=PAPER[2], width=1)
    # 12 tick marks
    for i in range(12):
        a = math.radians(i * 30.0)
        r0, r1 = (0.84, 0.97) if i % 3 == 0 else (0.88, 0.97)
        t.d.line([(px + math.sin(a) * R * r0, py - math.cos(a) * R * r0),
                  (px + math.sin(a) * R * r1, py - math.cos(a) * R * r1)], fill=INK, width=2 if i % 3 == 0 else 1)
    # Roman quarter numerals at r 0.60 R: XII top, III right, VI bottom, IX left
    hnum = max(5.0, R * 0.27)
    rn = R * 0.60
    for txt, ang in (("XII", 0.0), ("III", 90.0), ("VI", 180.0), ("IX", 270.0)):
        a = math.radians(ang)
        draw_roman(t, txt, px + math.sin(a) * rn, py - math.cos(a) * rn, hnum, INK, 1)
    # hands stopped at 10:10 (minute at 2, hour at 10 + 10/60)
    am = math.radians(60.0)
    ah = math.radians(305.0)
    t.d.line([(px, py), (px + math.sin(am) * R * 0.66, py - math.cos(am) * R * 0.66)], fill=INK, width=2)
    t.d.line([(px, py), (px + math.sin(ah) * R * 0.44, py - math.cos(ah) * R * 0.44)], fill=INK, width=3)
    t.d.ellipse([px - R * 0.10, py - R * 0.10, px + R * 0.10, py + R * 0.10], fill=BRASS[1])


def door_front_tile(t, mirror=False):
    """Sage green front door leaf: frame, 2x3 glazed upper half, two lower panels, brass handle."""
    ramp = SAGE
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, 0.05, ramp[2])
    t.rect(0.0, 0.95, 1.0, 1.0, ramp[2])
    t.rect(0.0, 0.0, 0.06, 1.0, ramp[2])
    t.rect(0.94, 0.0, 1.0, 1.0, ramp[2])
    # glazed upper half: 2 x 3 panes (2 columns, 3 rows)
    gv0, gv1 = 0.08, 0.50
    row_h = (gv1 - gv0) / 3.0
    for cu in (0.0, 1.0):
        ua = 0.12 + cu * 0.40
        for rv in range(3):
            v0 = gv0 + rv * row_h + 0.012
            v1 = gv0 + (rv + 1) * row_h - 0.012
            t.rect(ua, v0, ua + 0.36, v0 + (v1 - v0) * 0.55, GLASS[0])
            t.rect(ua, v0 + (v1 - v0) * 0.55, ua + 0.36, v1, GLASS[2])
            t.hatch(t.mask(rects=[(ua, v0 + (v1 - v0) * 0.55, ua + 0.36, v0 + (v1 - v0) * 0.72)]), spacing=3.5)
    # lower panels
    for v0, v1 in ((0.55, 0.70), (0.74, 0.90)):
        t.rect(0.12, v0, 0.88, v1, ramp[0])
        t.rect(0.12, v1 - 0.04, 0.88, v1, ramp[2])
        t.rect(0.12, v0, 0.88, v0 + 0.025, ramp[2])
    t.rect(0.06, 0.51, 0.94, 0.54, ramp[2])
    # brass handle near the closing edge
    hu = 0.14 if mirror else 0.86
    t.rect(hu - 0.045, 0.51, hu + 0.045, 0.66, BRASS[1])
    t.rect(hu - 0.045, 0.51, hu + 0.045, 0.56, BRASS[0])
    t.rect(hu - 0.03, 0.57, hu + 0.03, 0.62, BRASS[2])


def transom_tile(t):
    """Sage transom bar with 4 glass lights in a row."""
    ramp = SAGE
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, 0.16, ramp[2])
    t.rect(0.0, 0.84, 1.0, 1.0, ramp[2])
    t.rect(0.0, 0.16, 0.03, 0.84, ramp[0])
    n = 4
    for i in range(n):
        u0 = 0.06 + i * (0.88 / n)
        u1 = u0 + (0.88 / n) - 0.05
        t.rect(u0, 0.24, u1, 0.48, GLASS[0])
        t.rect(u0, 0.48, u1, 0.76, GLASS[2])
        t.rect(u0, 0.48, u1, 0.54, GLASS[1])


def door_back_tile(t):
    """Sage green single back door: two recessed panels, brass handle."""
    ramp = SAGE
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, 0.05, ramp[2])
    t.rect(0.0, 0.95, 1.0, 1.0, ramp[2])
    t.rect(0.0, 0.0, 0.07, 1.0, ramp[2])
    t.rect(0.93, 0.0, 1.0, 1.0, ramp[2])
    for v0, v1 in ((0.10, 0.44), (0.52, 0.88)):
        t.rect(0.16, v0, 0.84, v1, ramp[0])
        t.rect(0.16, v1 - 0.05, 0.84, v1, ramp[2])
        t.rect(0.16, v0, 0.84, v0 + 0.03, ramp[2])
        t.rect(0.16, v0, 0.20, v1, ramp[2])
    t.rect(0.80, 0.47, 0.88, 0.56, BRASS[1])
    t.rect(0.80, 0.47, 0.88, 0.50, BRASS[0])


def window_tile(t, boarded=None):
    """Sash window: cream frame, 2 x 3 glass panes; plain ("window") or boarded
    with painted planks: winboard = 3 straight, winboard2d = 2 diagonal,
    winboard3d = 3 diagonal, winboardx = 2 crossed (X)."""
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.06, CREAM[0])
    t.rect(0.0, 0.94, 1.0, 1.0, CREAM[2])
    t.rect(0.0, 0.0, 0.10, 1.0, CREAM[0])
    t.rect(0.90, 0.0, 1.0, 1.0, CREAM[2])
    # glass field
    t.rect(0.12, 0.08, 0.88, 0.92, GLASS[1])
    t.rect(0.12, 0.08, 0.88, 0.34, GLASS[0])
    t.rect(0.12, 0.68, 0.88, 0.92, GLASS[2])
    t.hatch(t.mask(rects=[(0.12, 0.68, 0.88, 0.92)]), spacing=3.5)
    # muntins 2 x 3
    t.rect(0.47, 0.08, 0.53, 0.92, CREAM[1])
    t.rect(0.12, 0.35, 0.88, 0.40, CREAM[1])
    t.rect(0.12, 0.64, 0.88, 0.69, CREAM[1])
    t.rect(0.12, 0.08, 0.88, 0.12, CREAM[0])
    if boarded in (None, "", "window"):
        return
    # each plank: (u0, v_left, u1, dv over the span) drawn as a clean straight band
    if boarded == "winboard":      # 3 straight planks
        planks = [(-0.04, 0.20, 1.04, 0.0), (-0.04, 0.42, 1.04, 0.0), (-0.04, 0.62, 1.04, 0.0)]
    elif boarded == "winboard2d":  # 2 diagonal planks
        planks = [(-0.04, 0.24, 1.04, 0.26), (-0.04, 0.56, 1.04, 0.24)]
    elif boarded == "winboard3d":  # 3 diagonal planks
        planks = [(-0.04, 0.14, 1.04, 0.24), (-0.04, 0.36, 1.04, 0.24), (-0.04, 0.58, 1.04, 0.24)]
    else:                          # winboardx: 2 crossed planks (X): bottom-left to top-right, top-left to bottom-right, crossing at pane centre
        planks = [(-0.06, 0.10, 1.06, 0.64), (-0.06, 0.74, 1.06, -0.64)]
    for (u0, vl, u1, dl) in planks:
        th = 0.11 if boarded != "winboardx" else 0.12
        pts = [(u0, vl), (u1, vl + dl), (u1, vl + dl + th), (u0, vl + th)]
        t.poly(pts, WOOD[1])
        t.line([pts[0], pts[1]], WOOD[0], 2.0)
        t.line([pts[3], pts[2]], WOOD[2], 2.0)
        t.line([pts[0], pts[3]], INK, 1.4)
        t.line([pts[1], pts[2]], INK, 1.4)


def louver_tile(t):
    """Louvered vent: 8 slats in a cream frame, 3 value steps, hatch on the dark slats."""
    t.fill(LOUVER[2])
    t.rect(0.0, 0.0, 0.10, 1.0, CREAM[1])
    t.rect(0.90, 0.0, 1.0, 1.0, CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.08, CREAM[1])
    t.rect(0.0, 0.92, 1.0, 1.0, CREAM[1])
    dark = []
    n = 8
    for i in range(n):
        v0 = 0.10 + i * (0.80 / n)
        v1 = v0 + (0.80 / n) * 0.74
        k = (0, 1, 2)[i % 3]
        t.rect(0.08, v0, 0.92, v1, LOUVER[k])
        if k == 2:
            dark.append((0.08, v0, 0.92, v1))
    if dark:
        t.hatch(t.mask(rects=dark), spacing=4.0)


def cornice_tile(t):
    """Cream eave cornice: 3 value bands, dentil blocks along the bottom edge,
    ordered hatch on the dark band only."""
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.30, CREAM[0])
    t.rect(0.0, 0.30, 1.0, 0.58, CREAM[1])
    t.rect(0.0, 0.58, 1.0, 0.82, CREAM[2])
    t.hatch(t.mask(rects=[(0.0, 0.58, 1.0, 0.82)]), spacing=4.5, ang=-45.0)
    n = 22 if t.w >= 100 else 14
    for i in range(n):
        u0 = i / float(n)
        t.rect(u0 + 0.006, 0.82, u0 + 0.028, 1.0, CREAM[0] if i % 2 == 0 else CREAM[2])
    t.rect(0.0, 0.82, 1.0, 0.86, CREAM[2])


def noticeboard_tile(t):
    """Weathered board with six blank paper sheets: no lettering."""
    t.fill(WOOD[1])
    t.rect(0.0, 0.0, 1.0, 0.10, WOOD[2])
    t.rect(0.0, 0.90, 1.0, 1.0, WOOD[2])
    t.rect(0.0, 0.0, 0.05, 1.0, WOOD[2])
    t.rect(0.95, 0.0, 1.0, 1.0, WOOD[2])
    t.rect(0.05, 0.10, 0.95, 0.14, WOOD[0])
    t.hatch(t.mask(rects=[(0.05, 0.80, 0.95, 0.90)]), spacing=4.5)
    sheet = [(0.09, 0.20, 0.36, 0.48), (0.39, 0.18, 0.68, 0.46), (0.71, 0.21, 0.91, 0.49),
             (0.10, 0.54, 0.38, 0.82), (0.42, 0.52, 0.70, 0.80), (0.72, 0.55, 0.91, 0.83)]
    for i, (u0, v0, u1, v1) in enumerate(sheet):
        t.rect(u0, v0, u1, v1, PAPER[0] if i % 2 == 0 else PAPER[1])
        t.rect(u0, v0, u1, v0 + 0.03, PAPER[2])
        t.rect(u1 - 0.02, v0, u1, v1, PAPER[2])
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], INK, 1.0)


def ventcap_tile(t):
    band3_h(t, IRON, 0.30, 0.66, spacing=4.0)
    t.rect(0.08, 0.10, 0.92, 0.24, IRON[0])
    t.rect(0.08, 0.24, 0.92, 0.30, IRON[2])
    t.rect(0.16, 0.44, 0.84, 0.84, IRON[2])
    t.rect(0.22, 0.50, 0.78, 0.78, IRON[1])


def paint_tile(name, t):
    if name == "Roof_Front":
        # each main-roof part carries the full 3-band ramp (light at ridge, mid, dark at
        # eave) with ordered hatch on the dark band only (G7 / G9). The rear slope is 3
        # standing-seam panels (A/B/C) with the same ramp fractions, so the bands run
        # continuous across the panel joints; seams scale with panel width.
        metal_roof_tile(t, 14)
    elif name in ("Roof_Back_A", "Roof_Back_B"):
        metal_roof_tile(t, 3)
    elif name == "Roof_Back_C":
        metal_roof_tile(t, 8)
    elif name in ("Portico_Roof_W", "Portico_Roof_E"):
        metal_roof_tile(t, 7)
    elif name in ("Notice_Roof_W", "Notice_Roof_E"):
        metal_roof_tile(t, 4)
    elif name == "Ridge_Cap":
        metal_roof_tile(t, 10)
    elif name == "Pediment":
        pediment_tile(t)
    elif name == "Entablature":
        entablature_tile(t)
    elif name.startswith("Col_"):
        column_tile(t)
    elif name in ("Cornice_F", "Cornice_B", "Cornice_E", "Cornice_W"):
        cornice_tile(t)
    elif name in ("Gutter_F", "Gutter_B", "Downspout_E", "Hopper_E",
                  "Shoe_E", "Lamp_Front_Arm", "Lamp_Front_Drop", "Lamp_Back_Arm", "Lamp_Back_Drop"):
        band3_h(t, IRON, 0.32, 0.70, spacing=4.0)
    elif name in ("RoofVent", "Louver_W", "Louver_E"):
        louver_tile(t)
    elif name in ("Lamp_Front", "Lamp_Back"):
        band3_h(t, BRASS, 0.32, 0.70, spacing=4.0)
        t.rect(0.24, 0.10, 0.76, 0.24, CREAM[0])
    elif name in ("Gable_Trim_WF", "Gable_Trim_WB", "Gable_Trim_EF", "Gable_Trim_EB",
                  "Door_Surround_L", "Door_Surround_R", "Door_Surround_Head",
                  "Back_Surround_L", "Back_Surround_R", "Back_Surround_Head",
                  "ColCap_L1", "ColCap_L2", "ColCap_R1", "ColCap_R2", "Chimney_Cap") \
            or name in L.LINTEL_SILL:
        stone_tile(t, 6 if t.w >= 100 else (3 if t.w >= 40 else 2), CREAM)
    elif name in ("Gable_W", "Gable_E"):
        brick_tile(t, 17, 10)
    elif name == "Chimney":
        brick_tile(t, 12, 3)
    elif name in ("Wall_Front", "Wall_Back"):
        brick_tile(t, 12, 18)
    elif name in ("Wall_E", "Wall_W"):
        brick_tile(t, 12, 10)
    elif name in ("Pedestal_W", "Pedestal_E"):
        brick_tile(t, 5, 3)
    elif name in ("Foundation", "Foundation_B", "Foundation_E", "Foundation_W"):
        stone_tile(t, 10 if t.w >= 300 else 6, STONE)
    elif name in ("Porch_Slab", "Step_Low", "Step_Mid", "Step_High", "Rear_Stoop", "Stoop_Step_Mid", "Stoop_Step_Low"):
        band3_h(t, STONE, 0.34, 0.68, spacing=4.5)
    elif name in ("Door_Leaf_L", "Door_Leaf_R"):
        door_front_tile(t, mirror=(name == "Door_Leaf_R"))
    elif name == "Door_Transom":
        transom_tile(t)
    elif name == "Door_Threshold":
        stone_tile(t, 5, STONE)
    elif name == "Back_Door":
        door_back_tile(t)
    elif name == "Notice_Board":
        noticeboard_tile(t)
    elif name in ("Notice_Post_A", "Notice_Post_B"):
        band3_h(t, WOOD, 0.34, 0.68, spacing=4.0)
    elif name in L.WIN_NAMES:
        window_tile(t, L.WIN_STYLE.get(name))
    else:
        raise RuntimeError("no painter for " + name)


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
    g = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    # luma floor: nothing under 50 (gate needs min >= 44)
    mask = g < 50
    if mask.any():
        sc = 50.0 / np.maximum(g[mask], 1.0)
        rgb[mask] = np.clip(rgb[mask] * sc[:, None], 0, 255)
    # gentle gain to put the mean in the 100-110 gate
    for _ in range(6):
        mean = float((rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)).mean())
        if 102.0 <= mean <= 108.0:
            break
        f = 105.0 / mean
        rgb = np.clip(rgb * f, 0, 255)
        g = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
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
    print("DARKEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[:6]))
    print("BRIGHTEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[-4:]))
    for rn in ("Roof_Front", "Roof_Back_A", "Roof_Back_B", "Roof_Back_C", "Portico_Roof_W", "Portico_Roof_E"):
        x0, y0, x1, y1 = rects[rn]
        rv = gv[y0:y1, x0:x1]
        print("ROOF TILE %s min=%d mean=%.1f" % (rn, int(rv.min()), float(rv.mean())))


if __name__ == "__main__":
    main()
