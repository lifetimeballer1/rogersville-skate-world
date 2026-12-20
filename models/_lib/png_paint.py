"""Stdlib PNG writer + ink-and-paint atlas painter for the character cast.

No Pillow required. Atlases are sRGB, one image per character, tiles laid
out on a regular grid so Blender UVs can address them by tile index.
"""
from __future__ import annotations

import math
import struct
import zlib


def _chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def write_png(path: str, width: int, height: int, rgba: bytes) -> None:
    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(rgba[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(
        b"IDAT", zlib.compress(bytes(raw), 9)
    ) + _chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def clamp8(v: float) -> int:
    return 0 if v < 0 else 255 if v > 255 else int(v)


class Canvas:
    def __init__(self, w: int, h: int, fill=(214, 195, 163, 255)):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 4)
        r, g, b, a = fill if len(fill) == 4 else (*fill, 255)
        for i in range(0, len(self.px), 4):
            self.px[i:i + 4] = bytes((r, g, b, a))

    def put(self, x: int, y: int, rgb, a: int = 255) -> None:
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 4
        self.px[i] = rgb[0]
        self.px[i + 1] = rgb[1]
        self.px[i + 2] = rgb[2]
        self.px[i + 3] = a

    def get(self, x: int, y: int):
        i = (y * self.w + x) * 4
        return self.px[i], self.px[i + 1], self.px[i + 2]

    def fill_rect(self, x0, y0, x1, y1, rgb) -> None:
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.put(x, y, rgb)

    def rect(self, x0, y0, x1, y1, rgb, t=1) -> None:
        for i in range(t):
            self.fill_rect(x0 + i, y0 + i, x1 - i, y0 + i + 1, rgb)
            self.fill_rect(x0 + i, y1 - i - 1, x1 - i, y1 - i, rgb)
            self.fill_rect(x0 + i, y0 + i, x0 + i + 1, y1 - i, rgb)
            self.fill_rect(x1 - i - 1, y0 + i, x1 - i, y1 - i, rgb)

    def line(self, x0, y0, x1, y1, rgb, t=1) -> None:
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for oy in range(-t + 1, t):
                for ox in range(-t + 1, t):
                    self.put(x0 + ox, y0 + oy, rgb)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, rgb) -> None:
        cx, cy, r = int(cx), int(cy), int(r)
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r2:
                    self.put(x, y, rgb)

    def hatch(self, x0, y0, x1, y1, rgb, step=5, t=1) -> None:
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        for k in range(x0 - (y1 - y0), x1, step):
            self.line(k, y0, k + (y1 - y0), y1, rgb, t)

    def save(self, path: str) -> None:
        write_png(path, self.w, self.h, bytes(self.px))


INK = hex_rgb("2A1C14")
CREAM = hex_rgb("E8DFC8")
BONE = hex_rgb("D6C3A3")
RUST = hex_rgb("C05A32")
SAGE = hex_rgb("7A8565")
DENIM = hex_rgb("5B6B7A")
CHAR = hex_rgb("2E2E2C")
SKIN = hex_rgb("C99A72")
SKIN_D = hex_rgb("8B5A44")
HAIR = hex_rgb("3B2E24")
LEATHER = hex_rgb("6B4630")
MAROON = hex_rgb("6A2D3A")
OLIVE = hex_rgb("6E7048")
HIVIS = hex_rgb("C9AA56")
RED = hex_rgb("A33A32")


def _band(base, k):
    return tuple(clamp8(c * k) for c in base)


def paint_tile(cv: Canvas, x0, y0, size, base, kind="plain", accent=None, ink=INK):
    light = _band(base, 1.08)
    mid = base
    dark = _band(base, 0.62)
    cv.fill_rect(x0, y0, x0 + size, y0 + size, mid)
    # Soft cloth variation only. Hard 3-step bands used to read as stripes
    # once each part was unwrapped into its tile; Col vertex colours do the
    # graphic-novel lighting instead.
    cv.fill_rect(x0, y0, x0 + size, y0 + max(3, size // 14), light)
    cv.rect(x0, y0, x0 + size, y0 + size, ink, t=max(1, size // 64))
    acc = accent or RUST
    if kind == "face":
        paint_face(cv, x0, y0, size, base, acc)
    elif kind == "jacket":
        cv.fill_rect(x0 + size // 8, y0 + size // 5, x0 + size // 3, y0 + size // 3, acc)
        cv.fill_rect(x0 + 2 * size // 3, y0 + size // 5, x0 + 7 * size // 8, y0 + size // 3, acc)
        cv.line(x0 + size // 2, y0 + 4, x0 + size // 2, y0 + size - 4, ink, 1)
        cv.rect(x0 + size // 8, y0 + size // 2, x0 + size // 3, y0 + 2 * size // 3, ink, 1)
    elif kind == "flannel":
        step = max(6, size // 8)
        for i in range(x0, x0 + size, step):
            cv.line(i, y0, i, y0 + size, acc, 1)
        for j in range(y0, y0 + size, step):
            cv.line(x0, j, x0 + size, j, acc, 1)
    elif kind == "denim":
        cv.line(x0 + size // 2, y0 + 4, x0 + size // 2, y0 + size - 4, ink, 1)
        cv.rect(x0 + size // 6, y0 + size // 3, x0 + size // 2, y0 + size // 2, acc, 1)
        cv.hatch(x0 + 4, y0 + 4, x0 + size - 4, y0 + size // 3, ink, step=7)
    elif kind == "pack":
        cv.rect(x0 + size // 6, y0 + size // 3, x0 + 5 * size // 6, y0 + 2 * size // 3, ink, 1)
        cv.fill_rect(x0 + size // 4, y0 + size // 8, x0 + 3 * size // 4, y0 + size // 4, acc)
    elif kind == "cap":
        cv.fill_rect(x0 + size // 5, y0 + size // 3, x0 + 4 * size // 5, y0 + 2 * size // 3, acc)
        cv.disc(x0 + size // 2, y0 + size // 2, size // 10, light)
    elif kind == "shoe":
        cv.fill_rect(x0 + 4, y0 + 2 * size // 3, x0 + size - 4, y0 + size - 4, CHAR)
        cv.fill_rect(x0 + size // 5, y0 + size // 4, x0 + 4 * size // 5, y0 + size // 2, acc)
    elif kind == "brand":
        paint_brand(cv, x0, y0, size)
    elif kind == "seal":
        paint_seal(cv, x0, y0, size, acc)
    elif kind == "hivis":
        cv.fill_rect(x0 + 4, y0 + size // 3, x0 + size - 4, y0 + size // 3 + size // 8, acc)
        cv.fill_rect(x0 + 4, y0 + 2 * size // 3, x0 + size - 4, y0 + 2 * size // 3 + size // 10, CHAR)
    elif kind == "knit":
        for j in range(y0 + 4, y0 + size - 4, max(4, size // 18)):
            cv.line(x0 + 4, j, x0 + size - 4, j, dark, 1)
    elif kind == "hair":
        cv.hatch(x0 + 3, y0 + 3, x0 + size - 3, y0 + size - 3, ink, step=max(3, size // 20))
    elif kind == "apron":
        cv.rect(x0 + size // 6, y0 + size // 8, x0 + 5 * size // 6, y0 + 7 * size // 8, ink, 1)
        cv.fill_rect(x0 + size // 3, y0 + size // 2, x0 + 2 * size // 3, y0 + 3 * size // 4, acc)


def paint_face(cv: Canvas, x0, y0, size, skin, accent):
    """Readable graphic-novel face: brow, eyes, nose, mouth, jaw shade."""
    cv.fill_rect(x0, y0, x0 + size, y0 + size, skin)
    shade = _band(skin, 0.82)
    jaw = _band(skin, 0.70)
    cv.fill_rect(x0, y0 + int(size * 0.62), x0 + size, y0 + size, shade)
    cv.fill_rect(x0, y0 + int(size * 0.82), x0 + size, y0 + size, jaw)
    # hairline shadow
    cv.fill_rect(x0, y0, x0 + size, y0 + max(2, size // 10), _band(skin, 0.88))
    brow_y = y0 + int(size * 0.30)
    eye_y = y0 + int(size * 0.42)
    for ex, tilt in ((x0 + int(size * 0.32), -1), (x0 + int(size * 0.68), 1)):
        cv.line(ex - size // 7, brow_y + tilt, ex + size // 7, brow_y - tilt, INK, max(2, size // 36))
        cv.disc(ex, eye_y, max(4, size // 11), hex_rgb("F4EFE4"))
        cv.disc(ex, eye_y, max(2, size // 18), CHAR)
        cv.disc(ex - size // 40, eye_y - size // 40, max(1, size // 48), hex_rgb("F4EFE4"))
        cv.line(ex - size // 8, eye_y - size // 10, ex + size // 8, eye_y - size // 11, INK, max(1, size // 48))
    # nose
    nx = x0 + size // 2
    cv.line(nx, y0 + int(size * 0.46), nx, y0 + int(size * 0.60), SKIN_D, max(2, size // 48))
    cv.line(nx - size // 16, y0 + int(size * 0.60), nx + size // 16, y0 + int(size * 0.60), SKIN_D, max(1, size // 56))
    # mouth
    my = y0 + int(size * 0.74)
    cv.line(x0 + int(size * 0.34), my, x0 + int(size * 0.66), my, hex_rgb("6A3A32"), max(2, size // 42))
    cv.line(x0 + int(size * 0.38), my + size // 28, x0 + int(size * 0.62), my + size // 28, SKIN_D, max(1, size // 64))
    cv.hatch(x0 + 4, y0 + int(size * 0.55), x0 + size // 5, y0 + int(size * 0.78), SKIN_D, step=5)
    cv.hatch(x0 + 4 * size // 5, y0 + int(size * 0.55), x0 + size - 4, y0 + int(size * 0.78), SKIN_D, step=5)
    cv.rect(x0, y0, x0 + size, y0 + size, INK, 1)


def paint_brand(cv: Canvas, x0, y0, size):
    """Bull horns, points down — Eli's secret brand."""
    cv.fill_rect(x0, y0, x0 + size, y0 + size, hex_rgb("C99A72"))
    cx, cy = x0 + size // 2, y0 + size // 2
    # two downward horns, thick enough to read on a phone
    t = max(3, size // 16)
    cv.line(cx - size // 5, cy - size // 6, cx - size // 3, cy + size // 4, INK, t)
    cv.line(cx + size // 5, cy - size // 6, cx + size // 3, cy + size // 4, INK, t)
    cv.line(cx - size // 5, cy - size // 6, cx + size // 5, cy - size // 6, INK, max(2, t - 1))
    cv.line(cx - size // 3, cy + size // 4, cx - size // 5, cy + size // 3, RUST, max(2, size // 28))
    cv.line(cx + size // 3, cy + size // 4, cx + size // 5, cy + size // 3, RUST, max(2, size // 28))
    cv.rect(x0, y0, x0 + size, y0 + size, INK, 1)


def paint_seal(cv: Canvas, x0, y0, size, accent):
    cv.fill_rect(x0, y0, x0 + size, y0 + size, hex_rgb("3A332C"))
    cx, cy = x0 + size // 2, y0 + size // 2
    r = size // 3
    for a in range(0, 360, 8):
        rad = math.radians(a)
        cv.put(int(cx + r * math.cos(rad)), int(cy + r * math.sin(rad)), accent)
        cv.put(int(cx + (r - 1) * math.cos(rad)), int(cy + (r - 1) * math.sin(rad)), accent)
    cv.line(cx - r // 2, cy, cx + r // 2, cy, accent, 1)
    cv.line(cx, cy - r // 2, cx, cy + r // 2, accent, 1)
    cv.rect(x0, y0, x0 + size, y0 + size, INK, 1)


# Tile index map used by UVs.
TILES = {
    "skin": 0, "hair": 1, "shirt": 2, "jacket": 3, "pants": 4, "shoe": 5,
    "accent": 6, "pack": 7, "cap": 8, "glove": 9, "brand": 10, "extra": 11,
    "face": 12, "metal": 13, "knit": 14, "seal": 15,
}


def paint_atlas(path: str, spec: dict) -> int:
    size = int(spec.get("atlas", 1024))
    grid = 4
    tile = size // grid
    cv = Canvas(size, size, (*BONE, 255))
    pal = spec["palette"]
    kinds = spec.get("tiles", {})
    order = [
        "skin", "hair", "shirt", "jacket", "pants", "shoe",
        "accent", "pack", "cap", "glove", "brand", "extra",
        "face", "metal", "knit", "seal",
    ]
    for i, name in enumerate(order):
        tx, ty = (i % grid) * tile, (i // grid) * tile
        color = hex_rgb(pal.get(name, pal.get("shirt", "#D6C3A3")))
        kind = kinds.get(name, "plain")
        if name == "face":
            kind = "face"
            color = hex_rgb(pal.get("skin", "#C99A72"))
        if name == "brand":
            kind = "brand"
        if name == "seal":
            kind = "seal"
        accent = hex_rgb(pal.get("accent", pal.get("rust", "#C05A32")))
        paint_tile(cv, tx, ty, tile, color, kind=kind, accent=accent)
    cv.save(path)
    return size


def tile_uv(tile_name: str, u: float, v: float, grid: int = 4) -> tuple[float, float]:
    idx = TILES[tile_name]
    tx, ty = idx % grid, idx // grid
    pad = 0.04
    uu = (tx + pad + u * (1.0 - 2 * pad)) / grid
    vv = (ty + pad + v * (1.0 - 2 * pad)) / grid
    # Blender V is bottom-up; PNG is top-down. Flip so painted tiles match.
    return uu, 1.0 - vv
