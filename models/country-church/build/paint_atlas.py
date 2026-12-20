"""Hand-painted 1024 px atlas for country-church (system Python + PIL).

Flat-band ink-and-paint atlas. Every tile is built from 3 flat value steps
(light / mid / dark) plus clean ordered parallel hatch on the dark step only,
with a small flat accent set for functional details (stained glass panes,
blue-grey door, brass handles, blank notice sheet, window boarding). No
random jitter, no blobs, no wear, no grain, no streaks, no cracks.
Palette from Drive master sheet `roger-church-variants-ref-sheet.webp`
(white clapboard, cream trim, grey-blue standing-seam metal roof, blue-grey
door, boarding wood, stone, sage kudzu, stained glass), darkened so the atlas
luma mean sits in the 100-110 gate with no pixel under 44 and roof tiles at
min >= 60 (G9).
Flat art: blank paper sheet on the notice board, no lettering anywhere (G10).
"""
import math
import os
import sys
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "country-church-paint.png")

INK = (62, 48, 38)
CLAP = ((214, 206, 184), (180, 172, 152), (136, 130, 114))
TRIM = ((198, 190, 168), (164, 156, 138), (122, 116, 102))
ROOF = ((160, 163, 158), (124, 129, 126), (92, 97, 96))
ROOF_INK = (88, 72, 58)
RUST = ((176, 108, 80), (140, 84, 62), (104, 62, 46))
BLUE = ((150, 172, 184), (116, 140, 156), (84, 106, 122))
WOOD = ((176, 138, 102), (142, 108, 78), (106, 80, 56))
STONE = ((182, 176, 162), (150, 145, 134), (114, 110, 102))
KUDZU = ((150, 162, 118), (114, 127, 88), (78, 91, 62))
GLASS = ((128, 146, 140), (94, 116, 116), (66, 88, 94))
AMBER = ((184, 150, 94), (156, 122, 72))
RED = ((166, 102, 84), (138, 80, 66))
LOUVER = ((150, 138, 114), (118, 108, 90), (86, 78, 64))
BRASS = ((194, 158, 82), (162, 126, 56), (116, 90, 40))
IRON = ((152, 154, 148), (120, 122, 116), (88, 90, 86))
PAPER = ((228, 216, 188), (202, 190, 162), (168, 156, 130))
BG = (92, 90, 86)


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


def clapboard_tile(t, laps, ramp=CLAP, spacing=6.0):
    """White clapboard: 3 value bands + horizontal lap lines + weather edge,
    ordered hatch on the dark band only."""
    band3_h(t, ramp, 0.34, 0.68, spacing=spacing)
    for i in range(1, laps):
        v = i / float(laps)
        t.rect(0.0, v - 0.035, 1.0, v, ramp[2])
        t.rect(0.0, v, 1.0, v + 0.030, ramp[0])


def gable_tile(t, laps=10):
    clapboard_tile(t, laps, CLAP, spacing=5.0)


def metal_roof_tile(t, seams):
    """Grey standing-seam metal roof: 3 flat value bands, vertical seams,
    clean ordered hatch on the dark band only, roof hatch ink L >= 60 (G9)."""
    t.fill(ROOF[1])
    t.rect(0.0, 0.0, 1.0, 0.34, ROOF[0])
    t.rect(0.0, 0.68, 1.0, 1.0, ROOF[2])
    t.hatch(t.mask(rects=[(0.0, 0.68, 1.0, 1.0)]), c=ROOF_INK, spacing=6.0, ang=-45.0)
    for i in range(1, seams):
        u = i / float(seams)
        t.rect(u - 0.004, 0.0, u + 0.004, 1.0, ROOF[2])
        t.rect(u + 0.004, 0.0, u + 0.010, 1.0, ROOF[0])


def trim_tile(t):
    band3_h(t, TRIM, 0.32, 0.68, spacing=5.0)


def stone_tile(t, blocks, ramp=STONE, spacing=5.0):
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


def belfry_tile(t):
    """White clapboard belfry face with one pointed-arch louvered opening."""
    clapboard_tile(t, 5, CLAP, spacing=4.5)
    arch = [(0.34, 0.86), (0.66, 0.86), (0.66, 0.50), (0.50, 0.14), (0.34, 0.50)]
    t.poly([(0.30, 0.90), (0.70, 0.90), (0.70, 0.50), (0.50, 0.08), (0.30, 0.50)], TRIM[0])
    t.poly(arch, LOUVER[2])
    for i in range(6):
        v0 = 0.24 + i * 0.105
        t.line([(0.36, v0), (0.64, v0)], LOUVER[0], 1.6)
        t.line([(0.36, v0 + 0.04), (0.64, v0 + 0.04)], LOUVER[1], 1.2)
    t.line([(0.34, 0.86), (0.34, 0.50), (0.50, 0.14), (0.66, 0.50), (0.66, 0.86)], TRIM[2], 1.5)


def smalllouver_tile(t):
    """Small gable attic louver: 8 slats in a white frame."""
    t.fill(TRIM[1])
    t.rect(0.0, 0.0, 1.0, 0.10, TRIM[0])
    t.rect(0.0, 0.90, 1.0, 1.0, TRIM[2])
    t.rect(0.0, 0.0, 0.14, 1.0, TRIM[0])
    t.rect(0.86, 0.0, 1.0, 1.0, TRIM[2])
    t.rect(0.20, 0.16, 0.80, 0.84, LOUVER[2])
    t.hatch(t.mask(rects=[(0.20, 0.16, 0.80, 0.84)]), spacing=4.0, ang=-45.0)
    for i in range(1, 6):
        v = 0.16 + i * (0.68 / 6.0)
        t.rect(0.18, v - 0.03, 0.82, v, LOUVER[0])


def door_front_tile(t, mirror=False):
    """Blue-grey front door leaf: frame, 2x3 glazed upper panes, lower wood
    panel with moulding, brass handle near the meeting edge."""
    ramp = BLUE
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, 0.05, ramp[2])
    t.rect(0.0, 0.95, 1.0, 1.0, ramp[2])
    t.rect(0.0, 0.0, 0.06, 1.0, ramp[2])
    t.rect(0.94, 0.0, 1.0, 1.0, ramp[2])
    # glazed upper half: 2 x 3 panes
    gv0, gv1 = 0.08, 0.50
    row_h = (gv1 - gv0) / 3.0
    for cu in (0.0, 1.0):
        ua = 0.12 + cu * 0.40
        for rv in range(3):
            v0 = gv0 + rv * row_h + 0.012
            v1 = gv0 + (rv + 1) * row_h - 0.012
            t.rect(ua, v0, ua + 0.36, v0 + (v1 - v0) * 0.55, GLASS[0])
            t.rect(ua, v0 + (v1 - v0) * 0.55, ua + 0.36, v1, GLASS[2])
            t.hatch(t.mask(rects=[(ua, v0 + (v1 - v0) * 0.55, ua + 0.36, v0 + (v1 - v0) * 0.72)]),
                    spacing=3.5)
    # lower panels
    for v0, v1 in ((0.55, 0.70), (0.74, 0.90)):
        t.rect(0.12, v0, 0.88, v1, ramp[0])
        t.rect(0.12, v1 - 0.04, 0.88, v1, ramp[2])
        t.rect(0.12, v0, 0.88, v0 + 0.025, ramp[2])
    t.rect(0.06, 0.51, 0.94, 0.54, ramp[2])
    # brass handle near the closing edge
    hu = 0.14 if mirror else 0.86
    t.rect(hu - 0.05, 0.50, hu + 0.05, 0.67, BRASS[1])
    t.rect(hu - 0.05, 0.50, hu + 0.05, 0.55, BRASS[0])
    t.rect(hu - 0.03, 0.58, hu + 0.03, 0.63, BRASS[2])


def window_tile(t, boarded=None):
    """Pointed-arch stained-glass window: white frame, muted stained-glass
    diamond lattice with amber/red accents and a central cross motif (from the
    interior sheet, seen through the opening); boarded variants carry rough
    planks over the glass."""
    arch_in = [(0.18, 0.86), (0.82, 0.86), (0.82, 0.47), (0.50, 0.10), (0.18, 0.47)]
    t.fill(TRIM[1])
    t.rect(0.0, 0.0, 0.05, 1.0, TRIM[0])
    t.rect(0.95, 0.0, 1.0, 1.0, TRIM[2])
    t.rect(0.0, 0.94, 1.0, 1.0, TRIM[2])
    t.poly([(0.12, 0.94), (0.88, 0.94), (0.88, 0.45), (0.50, 0.02), (0.12, 0.45)], TRIM[0])
    t.poly(arch_in, GLASS[1])
    # stained-glass diamond lattice inside the arch
    field = t.mask(polys=[arch_in])
    diag = Image.new("RGB", (t.w, t.h), GLASS[1])
    dd = ImageDraw.Draw(diag)
    step = max(5, int(round(min(t.w, t.h) / 9.0)))
    for k in range(-t.h, t.w + t.h, step * 2):
        dd.line([(k, 0), (k + t.h, t.h)], fill=GLASS[0], width=1)
        dd.line([(k + t.h, 0), (k, t.h)], fill=GLASS[2], width=1)
    t.img.paste(diag, (0, 0), field)
    # accent panes (amber / red) at fixed lattice cells
    for pts, col in (
        ([(0.40, 0.30), (0.50, 0.36), (0.50, 0.48), (0.40, 0.42)], AMBER[0]),
        ([(0.60, 0.30), (0.50, 0.36), (0.50, 0.48), (0.60, 0.42)], RED[0]),
        ([(0.30, 0.62), (0.42, 0.68), (0.42, 0.80), (0.30, 0.74)], AMBER[1]),
        ([(0.70, 0.62), (0.58, 0.68), (0.58, 0.80), (0.70, 0.74)], RED[1]),
    ):
        t.poly(pts, col)
    # white mullion and muntins
    t.rect(0.47, 0.20, 0.53, 0.90, TRIM[1])
    t.rect(0.20, 0.34, 0.80, 0.38, TRIM[1])
    t.rect(0.20, 0.62, 0.80, 0.66, TRIM[1])
    t.line([(0.18, 0.86), (0.18, 0.47), (0.50, 0.10), (0.82, 0.47), (0.82, 0.86)], TRIM[2], 1.6)
    t.line([(0.18, 0.86), (0.82, 0.86)], TRIM[2], 1.6)
    # cross motif in the upper pane (from the interior sheet)
    t.rect(0.475, 0.40, 0.525, 0.56, AMBER[0])
    t.rect(0.43, 0.44, 0.57, 0.48, AMBER[0])
    if boarded in (None, "", "glass"):
        return
    if boarded == "winboard":      # 5 rough horizontal planks across the arch
        planks = [(-0.04, 0.16, 1.04, 0.02), (-0.04, 0.31, 1.04, -0.03), (-0.04, 0.46, 1.04, 0.02),
                  (-0.04, 0.61, 1.04, -0.02), (-0.04, 0.76, 1.04, 0.01)]
        th = 0.12
    else:                          # winboard2d: 3 diagonal planks
        planks = [(-0.04, 0.18, 1.04, 0.22), (-0.04, 0.42, 1.04, 0.22), (-0.04, 0.66, 1.04, 0.20)]
        th = 0.12
    for (u0, vl, u1, dl) in planks:
        pts = [(u0, vl), (u1, vl + dl), (u1, vl + dl + th), (u0, vl + th)]
        t.poly(pts, WOOD[1])
        t.line([pts[0], pts[1]], WOOD[0], 2.0)
        t.line([pts[3], pts[2]], WOOD[2], 2.0)
        t.line([pts[0], pts[3]], INK, 1.4)
        t.line([pts[1], pts[2]], INK, 1.4)


def noticeboard_tile(t):
    """Wooden notice board with one blank paper sheet: no lettering."""
    t.fill(WOOD[1])
    t.rect(0.0, 0.0, 1.0, 0.10, WOOD[2])
    t.rect(0.0, 0.90, 1.0, 1.0, WOOD[2])
    t.rect(0.0, 0.0, 0.05, 1.0, WOOD[2])
    t.rect(0.95, 0.0, 1.0, 1.0, WOOD[2])
    t.rect(0.05, 0.10, 0.95, 0.16, WOOD[0])
    t.hatch(t.mask(rects=[(0.05, 0.82, 0.95, 0.92)]), spacing=4.5)
    u0, v0, u1, v1 = 0.26, 0.22, 0.74, 0.78
    t.rect(u0, v0, u1, v1, PAPER[0])
    t.rect(u0, v0, u1, v0 + 0.05, PAPER[1])
    t.rect(u1 - 0.03, v0, u1, v1, PAPER[2])
    t.rect(u0, v1 - 0.03, u1, v1, PAPER[2])
    t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], INK, 1.2)


def paint_tile(name, t):
    if name in ("Roof_L", "Roof_R"):
        metal_roof_tile(t, 13)
    elif name in ("Sign_Roof_F", "Sign_Roof_B"):
        metal_roof_tile(t, 4)
    elif name == "Ridge_Cap":
        metal_roof_tile(t, 10)
    elif name in ("Gable_F", "Gable_B"):
        gable_tile(t)
    elif name in ("Eave_Fascia_L", "Eave_Fascia_R", "Steeple_Skirt",
                  "Door_Surround_L", "Door_Surround_R", "Door_Surround_Head",
                  "Gable_Trim_FL", "Gable_Trim_FR", "Gable_Trim_BL", "Gable_Trim_BR"):
        trim_tile(t)
    elif name == "Steeple_Base":
        clapboard_tile(t, 8, CLAP, spacing=4.5)
    elif name == "Steeple_Belfry":
        belfry_tile(t)
    elif name == "Steeple_Spire":
        metal_roof_tile(t, 6)
    elif name in ("Steeple_Cross_V", "Steeple_Cross_H"):
        band3_h(t, IRON, 0.32, 0.68, spacing=4.0)
    elif name == "Gable_Louver_F":
        smalllouver_tile(t)
    elif name in ("Step_Landing", "Step_Upper", "Step_Lower", "Door_Threshold"):
        band3_h(t, STONE, 0.34, 0.68, spacing=4.5)
    elif name in ("Door_Leaf_L", "Door_Leaf_R"):
        door_front_tile(t, mirror=(name == "Door_Leaf_R"))
    elif name in ("Wall_Front", "Wall_Back", "Wall_L", "Wall_R"):
        clapboard_tile(t, 14, CLAP, spacing=5.0)
    elif name.startswith("Foundation_"):
        stone_tile(t, 8, STONE)
    elif name in ("Sign_Post_A", "Sign_Post_B"):
        band3_h(t, WOOD, 0.34, 0.68, spacing=4.0)
    elif name == "Sign_Board":
        noticeboard_tile(t)
    elif name in ("Kudzu_Front", "Kudzu_Rear"):
        band3_h(t, KUDZU, 0.32, 0.68, spacing=5.0)
    elif name in L.WIN_NAMES:
        window_tile(t, L.WIN_STYLE.get(name))
    elif name in L.SILL_NAMES:
        band3_h(t, STONE, 0.34, 0.68, spacing=4.5)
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
    mask = g < 50
    if mask.any():
        sc = 50.0 / np.maximum(g[mask], 1.0)
        rgb[mask] = np.clip(rgb[mask] * sc[:, None], 0, 255)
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
    print("DARKEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[:8]))
    print("BRIGHTEST tiles:", ", ".join("%s %.0f" % (n, m) for m, n in tiles[-4:]))
    for rn in ("Roof_L", "Roof_R", "Steeple_Spire", "Sign_Roof_F", "Sign_Roof_B", "Ridge_Cap"):
        x0, y0, x1, y1 = rects[rn]
        rv = gv[y0:y1, x0:x1]
        print("ROOF TILE %s min=%d mean=%.1f" % (rn, int(rv.min()), float(rv.mean())))


if __name__ == "__main__":
    main()
