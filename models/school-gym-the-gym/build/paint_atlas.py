"""Clean 1024 px atlas for school-gym-the-gym (system Python + PIL + numpy).

Roof region (first pass):
- Roof, Roof_Seams, Roof_Ridge_Vent: sage-grey standing-seam metal, 3 flat
  value bands, clean ordered hatch on the dark band only, crisp seam lines.
  Roof tile PIL L min >= 60 and mean >= 95 (G9).
- Roof_Coping_Front / _Back: cream stone, 3 flat bands, ordered hatch, joints.
- Gable_Vent / Gable_Vent_Back: cream frame with crisp dark louver slats.
- Every tile is flat 3-tone art. No jitter, blobs, rust streaks, cracks, wear,
  ellipses, grain or wavy hatch.
- Flat-art glass tiles (windows, doors glass) keep 3 tones and no hatch.
- One 1024 sRGB PNG, byte-identical to the GLB image. PIL L min >= 50 and
  mean 100-110 at the end.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")), "school-gym-the-gym-paint.png")

INK = (74, 62, 52)
SHADOW_INK = (88, 98, 92)          # roof-side dark seam, L >= 60
BG = (56, 56, 56)

CREAM = ((250, 242, 224), (232, 220, 196), (194, 178, 150))
ROOF = ((194, 200, 188), (164, 172, 162), (128, 136, 128))
ROOF_INK = (96, 104, 96)           # sage-grey hatch, L about 99 (G9 roof hatch >= 60)
SEAM_HI = (216, 220, 208)
SEAM_DK = (104, 112, 104)
BRICK = ((218, 146, 116), (178, 96, 70), (124, 66, 50))
STONE = ((232, 224, 206), (206, 194, 170), (160, 146, 124))
DOOR = ((156, 168, 134), (120, 134, 102), (82, 96, 70))
GLASS = ((132, 148, 160), (92, 110, 126), (58, 74, 90))
STEP = ((238, 234, 222), (204, 200, 186), (160, 156, 146))
APRON = ((190, 186, 174), (160, 156, 146), (124, 120, 112))
WEED = ((142, 162, 104), (112, 134, 82), (76, 96, 58))
LANTERN = ((246, 226, 172), (218, 190, 128), (168, 140, 88))
BRASS = ((220, 190, 110), (182, 152, 82), (130, 106, 58))
IRON = ((110, 92, 78), (84, 68, 58), (58, 46, 40))
SLAT = ((96, 82, 68), (72, 60, 50), (48, 40, 34))
COURT = (206, 192, 164)


class T:
    def __init__(self, w, h):
        self.w, self.h = int(w), int(h)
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

    def mask(self, rects):
        m = Image.new("L", (self.w, self.h), 0)
        md = ImageDraw.Draw(m)
        for r in rects:
            md.rectangle(self._px(*r), fill=255)
        return m

    def hatch(self, rects, c=INK, spacing=None, ang=-45.0, w=1.2):
        region = self.mask(rects)
        lines = Image.new("L", (self.w, self.h), 0)
        ld = ImageDraw.Draw(lines)
        a = math.radians(ang)
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -math.sin(a), math.cos(a)
        diag = int(math.ceil(math.hypot(self.w, self.h))) + 6
        step = max(3, int(round(spacing or max(4.0, min(self.w, self.h) / 14.0))))
        for k in range(-diag, diag + 1, step):
            cx = self.w * 0.5 + nx * k
            cy = self.h * 0.5 + ny * k
            ld.line([(cx - dx * diag, cy - dy * diag), (cx + dx * diag, cy + dy * diag)],
                    fill=255, width=max(1, int(round(w))))
        self.img.paste(c, mask=ImageChops.multiply(lines, region))
        self.d = ImageDraw.Draw(self.img)


def band3(t, ramp, v1=0.32, v2=0.66, hatch=True, ink=INK, spacing=None):
    t.fill(ramp[1])
    t.rect(0.0, 0.0, 1.0, v1, ramp[0])
    t.rect(0.0, v2, 1.0, 1.0, ramp[2])
    if hatch:
        t.hatch([(0.0, v2, 1.0, 1.0)], c=ink, spacing=spacing)


def roof_tile(t):
    # Standing seams are raised geometry (17 strips); the tile stays clean
    # 3-band sage metal with ordered hatch on the dark band only.
    t.fill(ROOF[1])
    t.rect(0.0, 0.0, 1.0, 34.0 / 112.0, ROOF[0])
    t.rect(0.0, 68.0 / 112.0, 1.0, 1.0, ROOF[2])
    t.hatch([(0.0, 68.0 / 112.0, 1.0, 1.0)], c=ROOF_INK, spacing=6.0, ang=-45.0)


def roof_trim(t):
    band3(t, ROOF, 0.32, 0.66, True, ROOF_INK, spacing=7.0)
    t.rect(0.0, 0.0, 0.06, 1.0, SEAM_HI)
    t.rect(0.06, 0.0, 0.09, 1.0, SEAM_DK)


def ridge_vent(t):
    # SG-05/SG-11: top cap metal 3 bands + ordered hatch on dark band only;
    # lower part is a dark louver bank with 7 crisp horizontal slats.
    t.fill(ROOF[1])
    t.rect(0.0, 0.0, 1.0, 0.11, ROOF[0])
    t.rect(0.0, 0.11, 1.0, 0.19, ROOF[1])
    t.rect(0.0, 0.19, 1.0, 0.34, ROOF[2])
    t.hatch([(0.0, 0.19, 1.0, 0.34)], c=ROOF_INK, spacing=6.0)
    t.rect(0.0, 0.36, 1.0, 1.0, SLAT[1])
    t.line([(0.0, 0.36), (1.0, 0.36)], SLAT[2], 2.0)
    n = 7
    bh = 0.60 / float(n)
    for i in range(n):
        v0 = 0.38 + i * bh
        t.rect(0.02, v0, 0.98, v0 + bh * 0.64, SLAT[2])
        t.rect(0.02, v0 + bh * 0.64, 0.98, v0 + bh * 0.82, SLAT[0])
        t.rect(0.02, v0 + bh * 0.82, 0.98, v0 + bh, ROOF[2])


def coping(t):
    band3(t, CREAM, 0.32, 0.66, True, INK, spacing=8.0)
    for u in (0.25, 0.50, 0.75):
        t.line([(u, 0.0), (u, 1.0)], CREAM[2], 2.0)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], CREAM[0], 1.0)


def brick(t, courses=24, bricks=20):
    # Bond runs across Body + gable walls (global UV). The wall uses the tile
    # light/mid bands only (v 0..0.66); the dark band keeps its ordered hatch.
    band3(t, BRICK, 0.32, 0.66, True, INK, spacing=8.0)
    deep = (110, 62, 48)
    for i in range(1, courses):
        v = i / float(courses)
        t.line([(0.0, v), (1.0, v)], deep, 1.5)
    for i in range(courses):
        v0 = i / float(courses)
        v1 = (i + 1) / float(courses)
        off = 0.0 if i % 2 == 0 else 0.5 / float(bricks)
        for k in range(bricks):
            u = (off + k / float(bricks)) % 1.0
            t.line([(u, v0), (u, v1)], deep, 1.2)


def stone_trim(t):
    band3(t, CREAM, 0.32, 0.66, True, INK, spacing=8.0)
    deep = (146, 132, 110)
    for v in (0.32, 0.66):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    for u in (0.34, 0.68):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)


def foundation(t):
    band3(t, STONE, 0.32, 0.66, True, INK, spacing=8.0)
    deep = (122, 110, 92)
    for v in (0.22, 0.44, 0.66, 0.88):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    for i in range(4):
        for v0 in (0.0, 0.22, 0.44, 0.66, 0.88):
            u = (i * 0.25 + (0.125 if int(round(v0 * 100)) % 44 else 0.0)) % 1.0
            t.line([(u, v0), (u, min(1.0, v0 + 0.22))], deep, 1.4)


def pediment(t):
    band3(t, CREAM, 0.32, 0.66, True, INK, spacing=8.0)
    t.rect(0.0, 0.0, 1.0, 0.08, CREAM[2])
    t.line([(0.0, 0.08), (1.0, 0.08)], CREAM[2], 1.8)


def step(t):
    band3(t, STEP, 0.32, 0.66, True, INK, spacing=8.0)
    deep = (132, 128, 118)
    t.rect(0.0, 0.0, 1.0, 0.09, STEP[2])
    t.line([(0.0, 0.09), (1.0, 0.09)], deep, 1.8)
    for u in (0.25, 0.50, 0.75):
        t.line([(u, 0.09), (u, 1.0)], deep, 1.4)


def apron(t):
    band3(t, APRON, 0.32, 0.66, True, INK, spacing=9.0)
    for v in (0.25, 0.50, 0.75):
        t.line([(0.05, v), (0.95, v)], COURT, 2.0)
    for u in (0.25, 0.50, 0.75):
        t.line([(u, 0.05), (u, 0.95)], COURT, 2.0)


def window_art(t, cols=2, rows=4):
    # Cream stone arch frame + sill (3 bands + ordered hatch) with flat 3-tone
    # glass panes (no hatch on glass), crisp mullions.
    band3(t, CREAM, 0.32, 0.66, True, INK, spacing=8.0)
    deep = (52, 42, 36)
    gx0, gx1 = 0.17, 0.83
    gy0, gy1 = 0.20, 0.85
    t.rect(gx0, gy0, gx1, gy1, GLASS[1])
    cw = (gx1 - gx0) / float(cols)
    rh = (gy1 - gy0) / float(rows)
    for r in range(rows):
        for c in range(cols):
            u0 = gx0 + c * cw + 0.012
            u1 = gx0 + (c + 1) * cw - 0.012
            v0 = gy0 + r * rh + 0.012
            v1 = gy0 + (r + 1) * rh - 0.012
            t.rect(u0, v0, u1, v1, GLASS[1])
            t.rect(u0, v0, u1, v0 + (v1 - v0) * 0.34, GLASS[0])
            t.rect(u0, v1 - (v1 - v0) * 0.22, u1, v1, GLASS[2])
            t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.4)
    # outer frame line and cream sill
    t.line([(gx0 - 0.04, gy0 - 0.04), (gx1 + 0.04, gy0 - 0.04), (gx1 + 0.04, gy1 + 0.04), (gx0 - 0.04, gy1 + 0.04), (gx0 - 0.04, gy0 - 0.04)], deep, 1.8)
    t.rect(0.06, 0.88, 0.94, 0.97, CREAM[0])
    t.line([(0.06, 0.88), (0.94, 0.88), (0.94, 0.97), (0.06, 0.97), (0.06, 0.88)], CREAM[2], 1.5)


def window(t):
    window_art(t, 2, 4)


def small_window(t):
    window_art(t, 2, 2)


def door(t, handle="r", glass=True):
    # Sheet detail: green leaf, upper 2 x 3 glass panes, lower 2 panels, brass pull.
    band3(t, DOOR, 0.30, 0.66, True, INK, spacing=8.0)
    deep = (62, 74, 54)
    t.rect(0.07, 0.04, 0.93, 0.96, DOOR[1])
    t.line([(0.07, 0.04), (0.93, 0.04), (0.93, 0.96), (0.07, 0.96), (0.07, 0.04)], deep, 2.0)
    # upper glass grid: 2 columns x 3 rows
    for r in range(3):
        for c in range(2):
            u0 = 0.13 + c * 0.38
            u1 = u0 + 0.36
            v0 = 0.10 + r * 0.175
            v1 = v0 + 0.155
            if glass:
                t.rect(u0, v0, u1, v1, GLASS[1])
                t.rect(u0, v0, u1, v0 + 0.05, GLASS[0])
                t.rect(u0, v1 - 0.04, u1, v1, GLASS[2])
            else:
                t.rect(u0, v0, u1, v1, DOOR[2])
            t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.4)
    # lower panels: 2 columns
    for c in range(2):
        u0 = 0.13 + c * 0.38
        u1 = u0 + 0.36
        v0, v1 = 0.67, 0.92
        t.rect(u0, v0, u1, v1, DOOR[0] if c == 0 else DOOR[1])
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.6)
    hu = 0.80 if handle == "r" else 0.20
    t.rect(hu - 0.025, 0.48, hu + 0.025, 0.62, BRASS[1])
    t.rect(hu - 0.020, 0.49, hu + 0.020, 0.61, BRASS[0])
    t.line([(hu - 0.025, 0.48), (hu + 0.025, 0.48), (hu + 0.025, 0.62), (hu - 0.025, 0.62), (hu - 0.025, 0.48)], IRON[2], 1.2)


def lantern(t):
    # Gooseneck wall lantern: iron 3-band + ordered hatch, flat warm lens.
    band3(t, IRON, 0.32, 0.66, True, INK, spacing=8.0)
    deep = (38, 30, 26)
    # wall plate (top left)
    t.rect(0.12, 0.12, 0.24, 0.42, IRON[2])
    t.rect(0.14, 0.14, 0.22, 0.40, IRON[0])
    # curved gooseneck arm (crisp flat segments)
    t.line([(0.20, 0.24), (0.34, 0.16), (0.50, 0.14), (0.64, 0.20), (0.72, 0.32)], IRON[2], 4.0)
    t.line([(0.20, 0.23), (0.34, 0.15), (0.50, 0.13), (0.64, 0.19), (0.72, 0.31)], IRON[0], 1.6)
    # bell shade
    t.poly([(0.50, 0.32), (0.84, 0.32), (0.94, 0.46), (0.40, 0.46)], IRON[2])
    t.poly([(0.52, 0.33), (0.78, 0.33), (0.86, 0.44), (0.48, 0.44)], IRON[0])
    t.line([(0.40, 0.46), (0.94, 0.46)], deep, 2.0)
    # warm lens (no emission)
    t.rect(0.48, 0.48, 0.86, 0.84, LANTERN[1])
    t.rect(0.54, 0.54, 0.80, 0.78, LANTERN[0])
    t.line([(0.48, 0.48), (0.86, 0.48), (0.86, 0.84), (0.48, 0.84), (0.48, 0.48)], deep, 2.0)
    t.line([(0.67, 0.48), (0.67, 0.84)], deep, 1.2)


def tablet(t):
    band3(t, CREAM, 0.32, 0.66, True, INK, spacing=8.0)
    t.rect(0.06, 0.08, 0.94, 0.92, CREAM[1])
    t.line([(0.06, 0.08), (0.94, 0.08), (0.94, 0.92), (0.06, 0.92), (0.06, 0.08)], CREAM[2], 1.8)
    t.rect(0.16, 0.58, 0.84, 0.64, CREAM[0])
    t.rect(0.16, 0.40, 0.70, 0.46, CREAM[0])


def back_window(t):
    small_window(t)


def vent(t):
    # SG-06: flat-art cream stone frame with 7 dark horizontal louver slats.
    # 3 cream tones, crisp dark slats, no hatch on flat art.
    t.fill(CREAM[1])
    t.rect(0.0, 0.0, 1.0, 0.20, CREAM[0])
    t.rect(0.0, 0.20, 1.0, 0.34, CREAM[1])
    t.rect(0.0, 0.80, 1.0, 1.0, CREAM[2])
    t.rect(0.09, 0.10, 0.91, 0.90, CREAM[2])
    t.rect(0.11, 0.12, 0.89, 0.88, CREAM[0])
    t.rect(0.16, 0.17, 0.84, 0.83, SLAT[1])
    n = 7
    bh = 0.60 / float(n)
    for i in range(n):
        v0 = 0.19 + i * bh
        t.rect(0.18, v0, 0.82, v0 + bh * 0.62, SLAT[2])
        t.rect(0.18, v0 + bh * 0.62, 0.82, v0 + bh * 0.82, SLAT[0])
        t.rect(0.18, v0 + bh * 0.82, 0.82, v0 + bh, CREAM[2])
    t.line([(0.09, 0.10), (0.91, 0.10), (0.91, 0.90), (0.09, 0.90), (0.09, 0.10)], CREAM[2], 2.0)
    t.line([(0.16, 0.17), (0.84, 0.17), (0.84, 0.83), (0.16, 0.83), (0.16, 0.17)], SLAT[2], 1.6)


def weeds(t):
    t.fill(WEED[1])
    t.rect(0.0, 0.0, 1.0, 0.32, WEED[0])
    t.rect(0.0, 0.66, 1.0, 1.0, WEED[2])
    deep = (54, 70, 42)
    for k in range(8):
        u = 0.08 + k * 0.12
        lean = 0.035 if k % 2 == 0 else -0.035
        c = WEED[0] if k % 3 == 0 else (WEED[1] if k % 3 == 1 else WEED[2])
        t.poly([(u - 0.018, 1.0), (u + 0.018, 1.0), (u + lean, 0.18 + 0.05 * (k % 3))], c)
        t.line([(u, 1.0), (u + lean, 0.18 + 0.05 * (k % 3))], deep, 1.4)


def paint_tile(name, t):
    if name == "Roof":
        roof_tile(t)
    elif name in ("Roof_Seams",):
        roof_trim(t)
    elif name in ("Roof_Coping_Front", "Roof_Coping_Back", "Roof_Eave_Cornice_L", "Roof_Eave_Cornice_R"):
        coping(t)
    elif name == "Roof_Ridge_Vent":
        ridge_vent(t)
    elif name in ("Gable_Vent", "Gable_Vent_Back"):
        vent(t)
    elif name in ("Ground_Slab",):
        apron(t)
    elif name in ("Body", "Gable_Wall_Front", "Gable_Wall_Back"):
        brick(t)
    elif name == "Foundation":
        foundation(t)
    elif name in ("Door_Surround", "Back_Door_Surround"):
        stone_trim(t)
    elif name.startswith("Step_"):
        step(t)
    elif name.startswith("Win_PosX_") or name.startswith("Win_NegX_"):
        window(t)
    elif name in ("Small_Window_L", "Small_Window_R"):
        small_window(t)
    elif name == "Back_Window":
        back_window(t)
    elif name == "Door_Leaf_L":
        door(t, "r", True)
    elif name == "Door_Leaf_R":
        door(t, "l", True)
    elif name == "Back_Door":
        door(t, "l", False)
    elif name.startswith("Door_Lantern_") or name == "Back_Lantern":
        lantern(t)
    elif name.startswith("Weed_"):
        weeds(t)
    else:
        raise RuntimeError("no painter for " + name)


def normalize(atlas, target=106.0):
    rgb = np.asarray(atlas, dtype=np.float32).copy()
    w = np.array([0.299, 0.587, 0.114], dtype=np.float32)
    for _ in range(10):
        g = rgb @ w
        mean = float(g.mean())
        if target - 0.8 <= mean <= target + 0.8:
            break
        f = target / max(mean, 1e-6)
        rgb = np.clip(rgb * f, 0, 255)
        g = rgb @ w
        mask = g < 50.0
        if mask.any():
            sc = 50.0 / np.maximum(g[mask], 1.0)
            rgb[mask] = np.clip(rgb[mask] * sc[:, None], 0, 255)
    return Image.fromarray(rgb.astype("uint8"), "RGB")


def main():
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 41, (len(rects), len(L.PARTS))
    atlas = Image.new("RGB", (L.ATLAS, L.ATLAS), BG)
    for name, (x0, y0, x1, y1) in rects.items():
        t = T(x1 - x0, y1 - y0)
        paint_tile(name, t)
        atlas.paste(t.img, (x0, y0))
    atlas = normalize(atlas, 106.0)
    rgb = np.asarray(atlas, dtype=np.float32).copy()
    # Repaint the roof tile AFTER normalization so its fixed ramp/hatch is exact.
    x0, y0, x1, y1 = rects["Roof"]
    rt = T(x1 - x0, y1 - y0)
    roof_tile(rt)
    rgb[y0:y1, x0:x1] = np.asarray(rt.img, dtype=np.float32)
    atlas = Image.fromarray(rgb.astype("uint8"), "RGB")
    # True RGB PNG (no palette quantization) keeps the exact 3-band palettes.
    # Current build stays under the 756,568 B GLB budget.
    atlas.save(OUT, optimize=True)
    gv = np.asarray(atlas.convert("L"), dtype=np.float32)
    under = int((gv < 44).sum())
    print("ATLAS", OUT, atlas.size, os.path.getsize(OUT), "B", "colors", len(atlas.getcolors(1000000)))
    print("PIL L min=%d px<44=%d px<50=%d mean=%.2f" % (int(gv.min()), under, int((gv < 50).sum()), float(gv.mean())))
    tiles = sorted((float(gv[y0:y1, x0:x1].mean()), n) for n, (x0, y0, x1, y1) in rects.items())
    print("DARKEST tiles:", ", ".join("%s %.1f" % (n, m) for m, n in tiles[:8]))
    for rn in ("Roof",):
        x0, y0, x1, y1 = rects[rn]
        rv = gv[y0:y1, x0:x1]
        print("ROOF TILE %s %dx%d min=%d mean=%.2f max=%d" % (rn, x1 - x0, y1 - y0, int(rv.min()), float(rv.mean()), int(rv.max())))


if __name__ == "__main__":
    main()
