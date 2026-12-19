"""Paint the bicycle 1024 px atlas (one tile per part, 3 clean value bands + crisp marks).

Writes models/bicycle/bicycle-paint.png. Flat bands per tile, no lettering,
no diagonal wedges, no per-tile ink frames, no near-black pixels.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(REPO, "models", "bicycle", "bicycle-paint.png")
ATLAS = L.ATLAS
BG = (126, 122, 108)


def H(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, k):
    return tuple(int(round(c1[i] * (1 - k) + c2[i] * k)) for i in range(3))


# style -> (dark, base, light) hex
PAL = {
    "frame": ("5E6A55", "7E8A6E", "97A184"),
    "fork": ("5E6A55", "7E8A6E", "97A184"),
    "fender": ("5E6A55", "7E8A6E", "97A184"),
    "chainguard": ("5E6A55", "7E8A6E", "97A184"),
    "steel": ("6C7069", "8D9086", "A8ABA0"),
    "steel_dark": ("565A54", "6C7069", "858981"),
    "rack": ("565A54", "6C7069", "858981"),
    "stand": ("4F5350", "646861", "7C8078"),
    "spring": ("565A54", "6C7069", "8A8E85"),
    "basketwire": ("6C7069", "8D9086", "A8ABA0"),
    "chain": ("565A54", "6A6D65", "868981"),
    "chainring": ("6C7069", "8D9086", "A8ABA0"),
    "hub": ("6C7069", "8D9086", "A8ABA0"),
    "rim": ("6C7069", "8D9086", "A8ABA0"),
    "spoke": ("8D9086", "A8ABA0", "BDBFB4"),
    "crank": ("6C7069", "8D9086", "A8ABA0"),
    "pedal": ("4E4B44", "5E5C54", "7A786E"),
    "saddle": ("6E5339", "8B6C4C", "A98A66"),
    "grip": ("6E5339", "8B6C4C", "A98A66"),
    "load": ("B5A27E", "D8C7A4", "EADCC0"),
    "reflector": ("872F24", "B44A38", "D46A54"),
    "tyre": ("55524A", "D8C7A4", "EADCC0"),
}
RUST = H("A6593A")
RUST_DK = H("874630")
RUST_LT = H("BC7350")
PRIMER = H("8C8578")
CREAM = H("D8C7A4")
CREAM_DK = H("B5A27E")
CREAM_LT = H("EADCC0")
TREAD = H("4E4B44")
TREAD_LT = H("625E54")
RUBBER = H("7C7A70")
INK_BROWN = H("3B3028")


def bands(im, dark, base, light):
    w, h = im.size
    d = ImageDraw.Draw(im)
    h1 = int(round(h * 0.26))
    h2 = int(round(h * 0.74))
    d.rectangle([0, 0, w, h1 - 1], fill=light)
    d.rectangle([0, h1, w, h2 - 1], fill=base)
    d.rectangle([0, h2, w, h], fill=dark)
    return d


def chip(d, x, y, w, h, col):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=col)


def rust_chips(d, s, spots):
    for (fx, fy, fw, fh) in spots:
        chip(d, int(fx * s), int(fy * s), max(2, int(fw * s)), max(2, int(fh * s)), RUST)


def draw_tile(style, s):
    dark, base, light = (H(c) for c in PAL[style])
    im = Image.new("RGB", (s, s), base)
    d = bands(im, dark, base, light)

    if style in ("frame", "fork"):
        rust_chips(d, s, [(0.05, 0.80, 0.20, 0.10), (0.55, 0.88, 0.12, 0.06), (0.78, 0.10, 0.10, 0.07)])
        chip(d, int(0.30 * s), int(0.40 * s), max(2, int(0.06 * s)), max(1, int(0.05 * s)), PRIMER)
        chip(d, int(0.70 * s), int(0.50 * s), max(2, int(0.16 * s)), max(1, int(0.03 * s)), light)
        if style == "fork":
            rust_chips(d, s, [(0.02, 0.55, 0.14, 0.10), (0.84, 0.62, 0.12, 0.08)])
    elif style == "fender":
        d.rectangle([0, int(0.20 * s), s, int(0.20 * s) + max(2, s // 30)], fill=CREAM_LT)
        d.rectangle([0, int(0.24 * s), s, int(0.24 * s) + max(1, s // 48)], fill=dark)
        rust_chips(d, s, [(0.0, 0.80, 0.16, 0.12), (0.84, 0.84, 0.14, 0.08), (0.44, 0.06, 0.10, 0.06)])
        chip(d, int(0.62 * s), int(0.46 * s), max(2, int(0.12 * s)), max(1, int(0.03 * s)), light)
    elif style == "chainguard":
        d.rectangle([0, int(0.72 * s), s, int(0.78 * s)], fill=RUST_DK)
        rust_chips(d, s, [(0.04, 0.78, 0.30, 0.12), (0.66, 0.80, 0.22, 0.08), (0.10, 0.12, 0.12, 0.06)])
        chip(d, int(0.50 * s), int(0.44 * s), max(2, int(0.20 * s)), max(1, int(0.03 * s)), light)
        chip(d, int(0.20 * s), int(0.52 * s), max(2, int(0.08 * s)), max(1, int(0.025 * s)), PRIMER)
    elif style in ("steel", "basketwire", "crank"):
        chip(d, int(0.18 * s), int(0.44 * s), max(2, int(0.26 * s)), max(1, int(0.05 * s)), light)
        chip(d, int(0.60 * s), int(0.80 * s), max(2, int(0.16 * s)), max(1, int(0.06 * s)), dark)
        rust_chips(d, s, [(0.72, 0.10, 0.12, 0.08), (0.06, 0.86, 0.14, 0.06)])
    elif style in ("steel_dark", "rack", "stand"):
        chip(d, int(0.12 * s), int(0.46 * s), max(2, int(0.22 * s)), max(1, int(0.05 * s)), light)
        rust_chips(d, s, [(0.52, 0.10, 0.16, 0.09), (0.10, 0.82, 0.20, 0.10), (0.76, 0.62, 0.10, 0.08)])
        if style == "rack":
            for fx in (0.16, 0.84):
                cx = int(fx * s)
                r = max(1, s // 26)
                d.ellipse([cx - r, int(0.50 * s) - r, cx + r, int(0.50 * s) + r], fill=INK_BROWN)
    elif style == "spring":
        for fy in (0.18, 0.36, 0.54, 0.72, 0.88):
            d.rectangle([0, int(fy * s), s, int(fy * s) + max(1, s // 16)], fill=dark)
        chip(d, int(0.20 * s), int(0.10 * s), max(2, int(0.20 * s)), max(1, int(0.04 * s)), light)
    elif style == "chain":
        n = 6
        for k in range(n):
            x0 = int(k * s / n)
            x1 = int((k + 0.55) * s / n)
            chip(d, x0 + 1, int(0.30 * s), max(2, x1 - x0), max(2, int(0.12 * s)), dark)
            chip(d, x0 + 1, int(0.76 * s), max(2, x1 - x0), max(2, int(0.12 * s)), light)
    elif style in ("chainring", "hub"):
        # top half (v 0..0.5): barrel bands; bottom half (v 0.5..1): radial face
        w, h = im.size
        hm = h // 2
        d.rectangle([0, 0, w, int(h * 0.14) - 1], fill=light)
        d.rectangle([0, int(h * 0.14), w, int(h * 0.34) - 1], fill=base)
        d.rectangle([0, int(h * 0.34), w, hm], fill=dark)
        if style == "chainring":
            d.rectangle([0, hm, w, int(h * 0.60)], fill=dark)          # hub centre
            d.rectangle([0, int(h * 0.60), w, int(h * 0.78)], fill=base)
            d.rectangle([0, int(h * 0.78), w, int(h * 0.93)], fill=light)
            # teeth: alternating blocks on the outer rim (v 0.93..1.0)
            nb = 12
            for k in range(nb):
                x0 = int(k * s / nb)
                x1 = int((k + 0.5) * s / nb)
                if k % 2 == 0:
                    chip(d, x0, int(0.93 * s), max(2, x1 - x0), s - int(0.93 * s), dark)
            # 5 crank-arm slots on the light ring
            for k in range(5):
                cx = int((k + 0.5) * s / 5)
                r = max(1, s // 30)
                d.ellipse([cx - r, int(0.855 * s) - r, cx + r, int(0.855 * s) + r], fill=dark)
        else:
            d.rectangle([0, hm, w, int(h * 0.62)], fill=dark)          # hub face centre
            d.rectangle([0, int(h * 0.62), w, int(h * 0.74)], fill=base)
            d.rectangle([0, int(h * 0.74), w, int(h * 0.90)], fill=light)
            d.rectangle([0, int(h * 0.90), w, h], fill=dark)
            for fx in (0.2, 0.45, 0.7, 0.95):
                cx = int(fx * s)
                r = max(1, s // 24)
                d.ellipse([cx - r, int(0.82 * s) - r, cx + r, int(0.82 * s) + r], fill=dark)
    elif style == "rim":
        # v 0 outer face -> 0.25 +x side -> 0.5 inner -> 0.75 -x side -> 1 outer
        rows = [(0.00, 0.10, dark), (0.10, 0.34, light), (0.34, 0.46, base), (0.46, 0.56, dark),
                (0.56, 0.72, base), (0.72, 0.90, light), (0.90, 1.00, dark)]
        for (a, b, col) in rows:
            d.rectangle([0, int(a * s), s, int(b * s) - 1], fill=col)
        chip(d, int(0.20 * s), int(0.14 * s), max(2, int(0.08 * s)), max(2, int(0.06 * s)), CREAM)
        chip(d, int(0.70 * s), int(0.14 * s), max(2, int(0.08 * s)), max(2, int(0.06 * s)), CREAM)
        for fx in (0.10, 0.42, 0.78):
            chip(d, int(fx * s), int(0.50 * s), max(2, int(0.09 * s)), max(2, int(0.05 * s)), base)
    elif style == "spoke":
        chip(d, 0, int(0.42 * s), s, max(2, int(0.10 * s)), H("8D9086"))
        chip(d, 0, int(0.86 * s), s, max(2, int(0.10 * s)), H("8D9086"))
    elif style == "tyre":
        # v0 tread centre, 0.25 +x sidewall, 0.5 inner, 0.75 -x sidewall
        rows = [(0.00, 0.09, TREAD), (0.09, 0.18, TREAD_LT), (0.18, 0.36, CREAM), (0.36, 0.44, CREAM_DK),
                (0.44, 0.56, TREAD_LT), (0.56, 0.64, CREAM_DK), (0.64, 0.82, CREAM_LT),
                (0.82, 0.91, TREAD_LT), (0.91, 1.00, TREAD)]
        for (a, b, col) in rows:
            d.rectangle([0, int(a * s), s, int(b * s) - 1], fill=col)
        # tread lugs (front + rear of the tread band) and sidewall ribs
        nb = 8
        for k in range(nb):
            x0 = int(k * s / nb)
            w = max(2, int(0.6 * s / nb))
            if k % 2 == 0:
                chip(d, x0, 0, w, int(0.09 * s), TREAD_LT)
                chip(d, x0, int(0.91 * s), w, s - int(0.91 * s), TREAD_LT)
            else:
                chip(d, x0, int(0.02 * s), w, int(0.05 * s), H("45423C"))
                chip(d, x0, int(0.93 * s), w, int(0.05 * s), H("45423C"))
            # cream sidewall rib marks
            chip(d, x0, int(0.24 * s), max(1, w // 2), int(0.06 * s), CREAM_DK)
            chip(d, x0, int(0.70 * s), max(1, w // 2), int(0.06 * s), CREAM)
    elif style == "saddle":
        for k in range(6):
            x0 = int((0.08 + k * 0.15) * s)
            chip(d, x0, int(0.50 * s), max(2, int(0.08 * s)), max(2, int(0.035 * s)), light)
        chip(d, int(0.08 * s), int(0.80 * s), max(2, int(0.26 * s)), max(2, int(0.10 * s)), dark)
        chip(d, int(0.62 * s), int(0.14 * s), max(2, int(0.20 * s)), max(2, int(0.07 * s)), H("98795A"))
        for fx in (0.12, 0.88):
            cx = int(fx * s)
            r = max(1, s // 22)
            d.ellipse([cx - r, int(0.86 * s) - r, cx + r, int(0.86 * s) + r], fill=H("4E4A40"))
    elif style == "grip":
        nb = 5
        for k in range(nb):
            if k % 2 == 0:
                x0 = int(k * s / nb)
                chip(d, x0, 0, max(2, int(0.5 * s / nb)), s, dark)
            else:
                x0 = int(k * s / nb)
                chip(d, x0, int(0.26 * s), max(2, int(0.5 * s / nb)), int(0.48 * s), light)
        chip(d, int(0.10 * s), int(0.06 * s), max(2, int(0.30 * s)), max(2, int(0.08 * s)), RUST_LT)
    elif style == "load":
        chip(d, 0, int(0.36 * s), s, max(2, int(0.05 * s)), CREAM_DK)
        chip(d, 0, int(0.60 * s), s, max(2, int(0.04 * s)), CREAM_DK)
        chip(d, int(0.25 * s), 0, max(2, int(0.04 * s)), s, CREAM_LT)
        chip(d, int(0.72 * s), 0, max(2, int(0.04 * s)), s, CREAM_LT)
        chip(d, int(0.34 * s), int(0.72 * s), max(2, int(0.20 * s)), max(2, int(0.10 * s)), H("C6B48F"))
    elif style == "reflector":
        d.rectangle([int(0.18 * s), 0, int(0.34 * s), s], fill=H("D9836A"))
        d.rectangle([int(0.42 * s), 0, int(0.56 * s), s], fill=H("D46A54"))
        chip(d, int(0.70 * s), int(0.18 * s), max(2, int(0.16 * s)), max(2, int(0.10 * s)), dark)
        chip(d, int(0.06 * s), int(0.62 * s), max(2, int(0.10 * s)), max(2, int(0.10 * s)), H("9E3F30"))
    elif style == "pedal":
        nb = 5
        for k in range(nb):
            x0 = int(k * s / nb)
            w = max(2, int(0.55 * s / nb))
            if k % 2 == 0:
                chip(d, x0, int(0.06 * s), w, int(0.14 * s), dark)
                chip(d, x0, int(0.78 * s), w, int(0.14 * s), H("45443E"))
            else:
                chip(d, x0, int(0.46 * s), w, int(0.12 * s), light)
        chip(d, int(0.30 * s), int(0.24 * s), max(2, int(0.40 * s)), max(2, int(0.04 * s)), RUBBER)
    return im


def main():
    atlas = Image.new("RGB", (ATLAS, ATLAS), BG)
    for p in L.PARTS:
        name = p[0]
        style = p[7]["style"]
        tx, ty, s = L.TILES[name]
        tile = draw_tile(style, s)
        atlas.paste(tile, (tx, ty))
    atlas.save(OUT, optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes tiles=%d used_h=%d" % (len(L.TILES), L.ATLAS_USED_H))


if __name__ == "__main__":
    main()
