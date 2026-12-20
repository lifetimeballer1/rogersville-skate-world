"""Hand-painted 1024 atlas helpers (system Python + PIL/numpy).

Rules for every tile: 3 flat value bands light/mid/dark, ordered 45 deg hatch on
the dark band only, crisp lines, no dirt/wear/blobs. Whole-atlas gates:
PIL L min >= 44, mean 100..110.
"""
import numpy as np
from PIL import Image

ATLAS = 1024
BG = (95, 92, 85)  # muted field, L ~ 92


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def rect(t, x0, y0, x1, y1, col):
    t[y0:y1, x0:x1] = col


def hline(t, x0, x1, y, col, w=1):
    t[y:y + w, x0:x1] = col


def vline(t, x, y0, y1, col, w=1):
    t[y0:y1, x:x + w] = col


def bands_h(t, cols):
    """Three horizontal flat bands light/mid/dark; returns dark band top row."""
    h = t.shape[0]
    a = h // 3
    b = (2 * h) // 3
    t[:a, :] = cols[0]
    t[a:b, :] = cols[1]
    t[b:, :] = cols[2]
    return b, h


def bands_v(t, cols):
    """Three vertical flat bands light/mid/dark; returns dark band left column."""
    w = t.shape[1]
    a = w // 3
    b = (2 * w) // 3
    t[:, :a] = cols[0]
    t[:, a:b] = cols[1]
    t[:, b:] = cols[2]
    return b, w


def hatch(t, x0, y0, x1, y1, col, pitch=8, lw=2):
    """Ordered 45 deg hatch clipped to the box [x0,x1) x [y0,y1)."""
    h, w, _ = t.shape
    ys, xs = np.mgrid[0:h, 0:w]
    m = (xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1) & (((xs + ys) % pitch) < lw)
    t[m] = col


def ring(t, cx, cy, r_out, r_in, col):
    h, w, _ = t.shape
    ys, xs = np.mgrid[0:h, 0:w]
    rr = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    t[(rr >= r_in) & (rr < r_out)] = col


def disc(t, cx, cy, r, col):
    h, w, _ = t.shape
    ys, xs = np.mgrid[0:h, 0:w]
    t[((xs - cx) ** 2 + (ys - cy) ** 2) < r * r] = col


def new_atlas(size=ATLAS, bg=BG):
    img = np.zeros((size, size, 3), dtype=np.uint8)
    img[:, :] = bg
    return img


def tile(img, rect_):
    x0, y0, x1, y1 = rect_
    t = np.zeros((y1 - y0, x1 - x0, 3), dtype=np.uint8)
    return t


def place(img, rect_, t):
    x0, y0, x1, y1 = rect_
    img[y0:y1, x0:x1] = t


def lum(rgb):
    a = np.asarray(rgb, dtype=float)
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def save(img, path):
    Image.fromarray(img, "RGB").save(path)


def stats(img, tiles=None):
    g = lum(img)
    out = {"min": round(float(g.min()), 1), "mean": round(float(g.mean()), 2),
           "max": round(float(g.max()), 1), "per_tile": {}}
    for name, (x0, y0, x1, y1) in (tiles or {}).items():
        t = g[y0:y1, x0:x1]
        out["per_tile"][name] = {"min": round(float(t.min()), 1), "mean": round(float(t.mean()), 2),
                                 "max": round(float(t.max()), 1)}
    return out
