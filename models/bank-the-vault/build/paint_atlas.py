"""Paint the bank-the-vault roof-stage 1024 atlas (system Python + PIL/numpy).

Bar for painted tiles: 3 flat value bands light/mid/dark, ordered 45 deg hatch
on the dark band only (roof metal hatch L >= 60), flat-art small tiles (stone
cap, iron pot) 3 tones and no hatch. Clean straight geometry only, no dirt
helpers or random noise. Run:  python paint_atlas.py
"""
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

OUT = os.path.normpath(os.path.join(HERE, "..", "bank-the-vault-paint.png"))
BG = (95, 92, 85)  # muted field, L ~ 92


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def fill(tile, col):
    tile[:, :] = col


def hline(t, x0, x1, y, col, w=1):
    t[y:y + w, x0:x1] = col


def vline(t, x, y0, y1, col, w=1):
    t[y0:y1, x:x + w] = col


def rect(t, x0, y0, x1, y1, col):
    t[y0:y1, x0:x1] = col


def hatch(t, x0, y0, x1, y1, col, pitch=8, lw=2, region=None):
    """Ordered 45 deg hatch clipped to the box [x0,x1) x [y0,y1)."""
    h, w, _ = t.shape
    ys, xs = np.mgrid[0:h, 0:w]
    m = (xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1)
    if region is not None:
        m &= region
    m &= ((xs + ys) % pitch) < lw
    t[m] = col


def bands_v(t, cols):
    """Three vertical flat bands light/mid/dark; returns dark band bounds."""
    w = t.shape[1]
    a = w // 3
    b = (2 * w) // 3
    t[:, :a] = cols[0]
    t[:, a:b] = cols[1]
    t[:, b:] = cols[2]
    return b, w


def p_roof(t):
    light, mid, dark, hat = hx("96A096"), hx("77867A"), hx("5B6B5F"), hx("414C43")
    line = hx("4E5C51")
    b, w = bands_v(t, (light, mid, dark))
    for x in (0, 85, 171):
        vline(t, x, 0, t.shape[0], line, 2)
    hatch(t, b, 0, w, t.shape[0], hat, pitch=8, lw=2)
    # trim the hatch off the boundary line
    vline(t, 171, 0, t.shape[0], line, 2)


def p_canopy(t):
    light, mid, dark, hat = hx("96A096"), hx("77867A"), hx("5B6B5F"), hx("414C43")
    line = hx("4E5C51")
    h, w = t.shape[0], t.shape[1]
    a = h // 3
    t[:a, :] = light
    t[a:2 * a, :] = mid
    t[2 * a:, :] = dark
    for y in (0, a, 2 * a):
        hline(t, 0, w, y, line, 2)
    hatch(t, 0, 2 * a, w, h, hat, pitch=8, lw=2)
    hline(t, 0, w, 2 * a, line, 2)
    for k in range(1, 8):
        vline(t, k * w // 8, 0, h, line, 2)


def p_roof_trim(t):
    light, mid, dark, hat = hx("7C8A7C"), hx("647165"), hx("4C584E"), hx("3E4A41")
    line = hx("3B463E")
    b, w = bands_v(t, (light, mid, dark))
    for x in (0, 42, 85):
        vline(t, x, 0, t.shape[0], line, 2)
    hatch(t, b, 0, w, t.shape[0], hat, pitch=8, lw=2)
    vline(t, 171, 0, t.shape[0], line, 2)


def p_brick(t):
    cols = (hx("C08163"), hx("A6644A"), hx("864E3A"))
    hat = hx("5A3A2C")
    mortar = hx("6C5648")
    b, w = bands_v(t, cols)
    h = t.shape[0]
    for y in range(0, h, 8):
        hline(t, 0, w, y, mortar, 1)
    for r, y in enumerate(range(0, h, 8)):
        off = 0 if r % 2 == 0 else 8
        for x in range(off, w, 16):
            vline(t, x, y, min(h, y + 8), mortar, 1)
    hatch(t, b, 0, w, h, hat, pitch=8, lw=2)
    # keep mortar readable on the dark band
    for y in range(0, h, 8):
        hline(t, 0, w, y, mortar, 1)


def p_timber(t):
    cols = (hx("B98A66"), hx("9A6B4C"), hx("7A5240"))
    hat = hx("553A2E")
    grain = hx("6B4A39")
    b, w = bands_v(t, cols)
    h = t.shape[0]
    for y in (10, 22, 34, 47, 61, 73, 86, 99, 112, 121):
        hline(t, 0, w, y, grain, 1)
    for x in (0, 42, 85):
        vline(t, x, 0, h, hx("4E3628"), 2)
    hatch(t, b, 0, w, h, hat, pitch=8, lw=2)


def p_body(t):
    tones = (hx("E9DFC9"), hx("D3C7AE"), hx("B4A78C"))
    hat = hx("6E6553")
    joint = hx("8C826D")
    h, w = t.shape[0], t.shape[1]
    fill(t, tones[1])
    ch, bw = 16, 32
    order = [0, 1, 0, 2, 1, 0, 1, 2, 0, 1, 0, 1, 2, 1, 0, 2]
    for r, y in enumerate(range(0, h, ch)):
        off = 0 if r % 2 == 0 else bw // 2
        for x in range(-off, w, bw):
            x0, x1 = max(0, x), min(w, x + bw)
            tone = order[((x + off) // bw + r * 5) % len(order)]
            rect(t, x0, y, min(w, x + bw), y + ch, tones[tone])
            if tone == 2:
                hatch(t, x0, y, min(w, x + bw), y + ch, hat, pitch=8, lw=2)
    for y in range(0, h, ch):
        hline(t, 0, w, y, joint, 1)
    for r, y in enumerate(range(0, h, ch)):
        off = 0 if r % 2 == 0 else bw // 2
        for x in range(-off, w, bw):
            if 0 <= x < w:
                vline(t, x, y, y + ch, joint, 1)


def p_column(t):
    tones = (hx("DFD4BC"), hx("C8BCA2"), hx("AA9E84"))
    hat = hx("6A6252")
    joint = hx("7E7461")
    h, w = t.shape[0], t.shape[1]
    ch, bw = 32, 64
    order = [0, 2, 1, 2, 0, 1]
    for r, y in enumerate(range(0, h, ch)):
        off = 0 if r % 2 == 0 else bw // 2
        for x in range(-off, w, bw):
            x0, x1 = max(0, x), min(w, x + bw)
            tone = order[(r + (x + off) // bw) % len(order)]
            rect(t, x0, y, x1, min(h, y + ch), tones[tone])
            if tone == 2:
                hatch(t, x0, y, x1, min(h, y + ch), hat, pitch=8, lw=2)
    for y in range(0, h, ch):
        hline(t, 0, w, y, joint, 2)
    for r, y in enumerate(range(0, h, ch)):
        off = 0 if r % 2 == 0 else bw // 2
        for x in range(-off, w, bw):
            if 0 <= x < w:
                vline(t, x, y, min(h, y + ch), joint, 2)


def p_foundation(t):
    tones = (hx("B8B0A0"), hx("9A9282"), hx("7C7566"))
    hat = hx("5C564B")
    joint = hx("625C50")
    h, w = t.shape[0], t.shape[1]
    ch, bw = 64, 64
    for r, y in enumerate(range(0, h, ch)):
        off = 0 if r % 2 == 0 else bw // 2
        for x in range(-off, w, bw):
            x0, x1 = max(0, x), min(w, x + bw)
            tone = (r * 2 + (x + off) // bw) % 3
            rect(t, x0, y, x1, min(h, y + ch), tones[tone])
            if tone == 2:
                hatch(t, x0, y, x1, min(h, y + ch), hat, pitch=8, lw=2)
    for y in range(0, h, ch):
        hline(t, 0, w, y, joint, 3)
    for r, y in enumerate(range(0, h, ch)):
        off = 0 if r % 2 == 0 else bw // 2
        for x in range(-off, w, bw):
            if 0 <= x < w:
                vline(t, x, y, min(h, y + ch), joint, 3)


def p_slab(t):
    cols = (hx("C6C0B0"), hx("AAA494"), hx("8E897B"))
    hat = hx("655F54")
    joint = hx("7A7468")
    b, w = bands_v(t, cols)
    h = t.shape[0]
    for c in range(1, 6):
        vline(t, c * w // 6, 0, h, joint, 3)
    for r in range(1, 4):
        hline(t, 0, w, r * h // 4, joint, 3)
    hatch(t, b, 0, w, h, hat, pitch=10, lw=2)
    for c in range(1, 6):
        vline(t, c * w // 6, 0, h, joint, 3)
    for r in range(1, 4):
        hline(t, 0, w, r * h // 4, joint, 3)


def p_flat(t, cols):
    bands_v(t, cols)


def paint_tile(name):
    x0, y0, x1, y1 = L.TILES[name]
    t = np.zeros((y1 - y0, x1 - x0, 3), dtype=np.uint8)
    fn = {
        "Roof": p_roof, "Canopy": p_canopy, "Roof_Trim": p_roof_trim,
        "Brick": p_brick, "Timber": p_timber, "Body": p_body,
        "Column": p_column, "Foundation": p_foundation, "Slab": p_slab,
        "Stone_Cap": lambda a: p_flat(a, (hx("E5DAC3"), hx("CFC3A9"), hx("B0A489"))),
        "Iron": lambda a: p_flat(a, (hx("6C6A62"), hx("55534C"), hx("3E3C36"))),
    }[name]
    fn(t)
    return t


def lum(rgb):
    a = np.asarray(rgb, dtype=float)
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def main():
    img = np.zeros((L.ATLAS, L.ATLAS, 3), dtype=np.uint8)
    img[:, :] = BG
    for name, (x0, y0, x1, y1) in L.TILES.items():
        img[y0:y1, x0:x1] = paint_tile(name)
    Image.fromarray(img, "RGB").save(OUT)
    print("wrote", OUT, img.shape)
    g = lum(img)
    print("atlas L min %.1f mean %.2f" % (g.min(), g.mean()))
    for name, (x0, y0, x1, y1) in L.TILES.items():
        t = lum(img[y0:y1, x0:x1])
        print("  %-11s %3dx%-3d L min %5.1f mean %6.2f max %5.1f" % (name, x1 - x0, y1 - y0, t.min(), t.mean(), t.max()))


if __name__ == "__main__":
    main()
