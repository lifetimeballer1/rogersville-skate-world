"""Hand-painted 1024 px atlas for prop-steel-drum (system Python + PIL).

Fix pass 2 (judge FAIL): clean paint, no hatching, wear, scratches, dent rings,
rust streaks or blobs. 11 rectangular face-band tiles (width TILE_PX, height
round(width * UV_BAND), 2 px pad), no filler. Palette from the spec: wet
asphalt #3A4448 body, steel #56606A rims/lid/handles, #6B6F6A hoops, #2E2E2C
bung cap, #8A9B8B blank label plate, rust #A6512A / #B15E3A crisp patches only.
Luma floor: PIL convert("L") min >= 44.5 (asserted on the saved image pixels).
UV: cyl parts u around the section once, v along axis top-down; box parts fit
the face band v 0..UV_BAND and build assign_uv divides v by UV_BAND.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.join(os.path.abspath(os.path.join(HERE, "..")) if os.path.basename(HERE) == "build" else HERE,
                   "prop-steel-drum-paint.png")
LUMA_FLOOR = 45.5
ASSERT_FLOOR = 44.5


def H(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix(a, b, t):
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def tones(col):
    light = mix(col, (220, 232, 234), 0.45)
    dark = mix(col, (28, 34, 38), 0.45)
    deep = mix(col, (24, 28, 32), 0.55)
    return light, dark, deep


class T:
    def __init__(self, dr, rect):
        self.d = dr
        self.x0, self.y0, self.x1, self.y1 = rect
        self.w = self.x1 - self.x0
        self.h = self.y1 - self.y0

    def px(self, u, v):
        x = self.x0 + int(round(u * self.w))
        y = self.y0 + int(round(v * self.h))
        return (min(max(x, self.x0), self.x1 - 1), min(max(y, self.y0), self.y1 - 1))

    def fill(self, c):
        self.d.rectangle([self.x0, self.y0, self.x1 - 1, self.y1 - 1], fill=c)

    def rect(self, u0, v0, u1, v1, c):
        x0, y0 = self.px(u0, v0)
        x1, y1 = self.px(u1, v1)
        if x1 <= x0:
            x1 = min(self.x1 - 1, x0 + 1)
        if y1 <= y0:
            y1 = min(self.y1 - 1, y0 + 1)
        self.d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=c)

    def line(self, u0, v0, u1, v1, c, width=2):
        self.d.line([self.px(u0, v0), self.px(u1, v1)], fill=c, width=max(1, int(width)))

    def frame(self, u0, v0, u1, v1, c, width=2):
        x0, y0 = self.px(u0, v0)
        x1, y1 = self.px(u1, v1)
        self.d.rectangle([x0, y0, x1 - 1, y1 - 1], outline=c, width=max(1, int(width)))

    def dot(self, cu, cv, ru, rv, c):
        x, y = self.px(cu, cv)
        rx = max(1.0, ru * self.w)
        ry = max(1.0, rv * self.h)
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=c)

    def ring(self, cu, cv, r, c, width=3):
        x, y = self.px(cu, cv)
        rx = r * self.w
        ry = r * self.h
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=c, width=max(1, int(width)))


RUST = (166, 81, 42)
RUST_L = (177, 94, 58)


def paint_body(t, col):
    """Drum body: 3 hard value bands, 2 clean vertical shade strips, 2 crisp rust patches."""
    light, dark, deep = tones(col)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.68, col)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.38, 0.30, 0.48, 0.68, mix(light, (255, 255, 255), 0.12))
    t.rect(0.88, 0.30, 1.0, 0.68, deep)
    t.rect(0.0, 0.0, 1.0, 0.025, mix(light, (255, 255, 255), 0.12))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.rect(0.10, 0.74, 0.22, 0.88, RUST)
    t.rect(0.64, 0.42, 0.76, 0.54, RUST_L)


def paint_band(t, col):
    """Rim / hoop: 3 clean vertical bands, crisp rolled-lip lines top and bottom."""
    light, dark, deep = tones(col)
    t.fill(col)
    t.rect(0.0, 0.0, 0.30, 1.0, light)
    t.rect(0.30, 0.0, 0.66, 1.0, col)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.12, mix(light, (255, 255, 255), 0.12))
    t.rect(0.0, 0.88, 1.0, 1.0, deep)
    t.line(0.0, 0.18, 1.0, 0.18, deep, 2)
    t.line(0.0, 0.82, 1.0, 0.82, mix(light, (255, 255, 255), 0.12), 2)


def paint_lid(t, col):
    """Lid top: 3 clean bands, one crisp rim line, 2 crisp dark seat circles."""
    light, dark, deep = tones(col)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.68, col)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.ring(0.50, 0.50, 0.455, deep, 5)
    t.dot(0.35, 0.41, 0.085, 0.085, deep)
    t.dot(0.65, 0.60, 0.10, 0.10, deep)


def paint_bung(t, col):
    """Bung cap top: 3 clean bands and 1 crisp ring."""
    light, dark, deep = tones(col)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.68, col)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.ring(0.50, 0.50, 0.33, deep, 4)


def paint_label(t, col):
    """Blank label plate: 3 bands, crisp frame, pale blank panel with 3 blank bars, 4 rivet dots."""
    light, dark, deep = tones(col)
    paper = mix(col, (232, 224, 200), 0.62)
    paper_d = mix(col, (170, 166, 148), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.28, light)
    t.rect(0.0, 0.28, 1.0, 0.68, col)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.frame(0.05, 0.05, 0.95, 0.95, deep, 4)
    t.frame(0.09, 0.09, 0.91, 0.91, mix(light, (255, 255, 255), 0.2), 2)
    t.rect(0.16, 0.16, 0.84, 0.84, paper)
    t.frame(0.16, 0.16, 0.84, 0.84, paper_d, 3)
    t.rect(0.28, 0.30, 0.72, 0.38, mix(paper, paper_d, 0.75))
    t.rect(0.28, 0.46, 0.58, 0.53, mix(paper, paper_d, 0.75))
    t.rect(0.28, 0.61, 0.66, 0.70, mix(paper, paper_d, 0.85))
    for (cu, cv) in ((0.12, 0.12), (0.88, 0.12), (0.12, 0.88), (0.88, 0.88)):
        t.dot(cu, cv, 0.026, 0.026, deep)
        t.dot(cu, cv, 0.013, 0.013, mix(light, (255, 255, 255), 0.35))


def paint_handle(t, col):
    """Lid handle strap: 3 clean bands, strap edge lines, 2 rivet dots."""
    light, dark, deep = tones(col)
    t.fill(col)
    t.rect(0.0, 0.0, 0.30, 1.0, light)
    t.rect(0.30, 0.0, 0.70, 1.0, col)
    t.rect(0.70, 0.0, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.13, mix(light, (255, 255, 255), 0.15))
    t.rect(0.0, 0.87, 1.0, 1.0, deep)
    t.line(0.0, 0.19, 1.0, 0.19, deep, 1)
    t.line(0.0, 0.81, 1.0, 0.81, mix(light, (255, 255, 255), 0.15), 1)
    t.line(0.06, 0.13, 0.06, 0.87, deep, 1)
    t.line(0.94, 0.13, 0.94, 0.87, deep, 1)
    for cu in (0.13, 0.87):
        t.dot(cu, 0.50, 0.024, 0.10, deep)
        t.dot(cu, 0.50, 0.012, 0.05, mix(light, (255, 255, 255), 0.3))


def pil_min(img):
    """Real PIL convert("L") minimum (Rec.601 weights, PIL rounding)."""
    return img.convert("L").getextrema()[0]


def lift_luma(img, floor=LUMA_FLOOR):
    """Lift pixels until the real PIL convert("L") min is >= floor. Uses the
    measured PIL grey value per pass (not a guessed formula), RGB offset keeps
    hue and raises luma."""
    w, h = img.size
    counted = [[False] * w for _ in range(h)]
    px = img.load()
    n = 0
    for _ in range(12):
        g = img.convert("L")
        if g.getextrema()[0] >= floor:
            break
        gp = g.load()
        for y in range(h):
            for x in range(w):
                lv = gp[x, y]
                if lv < floor:
                    k = int(math.ceil(floor - lv))
                    r, gc, b = px[x, y][:3]
                    px[x, y] = (min(255, r + k), min(255, gc + k), min(255, b + k))
                    if not counted[y][x]:
                        counted[y][x] = True
                        n += 1
    return n


def paint_tile(name, rect):
    col = H(L.PART_BY_NAME[name][4])
    dr = ImageDraw.Draw(IMG)
    t = T(dr, rect)
    if name == "Drum_Body":
        paint_body(t, col)
    elif name == "Lid":
        paint_lid(t, col)
    elif name == "Bung_Cap":
        paint_bung(t, col)
    elif name == "Label_Plate":
        paint_label(t, col)
    elif name.startswith("Lid_Handle"):
        paint_handle(t, col)
    else:
        paint_band(t, col)


def main():
    global IMG
    IMG = Image.new("RGB", (L.ATLAS, L.ATLAS), (58, 68, 72))
    rects = L.tile_rects()
    assert len(rects) == len(L.PARTS) == 11, len(rects)
    for p in L.PARTS:
        paint_tile(p[0], rects[p[0]])
    lifted = lift_luma(IMG, LUMA_FLOOR)
    pmin = pil_min(IMG)
    print("LUMA_FLOOR lifted", lifted, "PIL L min", pmin, "max", IMG.convert("L").getextrema()[1])
    assert pmin >= ASSERT_FLOOR, pmin
    assert pmin >= 44, pmin
    IMG.save(OUT, "PNG")
    # re-measure the saved PNG with PIL convert("L")
    saved = Image.open(OUT).convert("L").getextrema()
    assert saved[0] >= ASSERT_FLOOR and saved[0] >= 44, saved
    print("ATLAS_DONE", OUT, IMG.size, len(rects), "tiles", "PIL_saved_min", saved[0], "max", saved[1])


if __name__ == "__main__":
    main()
