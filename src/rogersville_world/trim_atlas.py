"""Pure-Python compact PNG trim atlas generator (<1 MB total) and UV lookup."""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

_ATLAS_SIZES: dict[str, tuple[int, int]] = {
    "trim_roads": (512, 512),
    "trim_arch": (512, 512),
    "trim_signs": (256, 256),
}

# Tile pixel boxes (x0, y0_top, x1, y1_top)
_TILE_BOXES: dict[str, dict[str, tuple[int, int, int, int]]] = {
    "trim_roads": {
        "asphalt_plain": (0, 0, 512, 64),
        "asphalt_dashed_yellow": (0, 64, 512, 128),
        "asphalt_double_yellow": (0, 128, 512, 192),
        "asphalt_white_edge": (0, 192, 512, 256),
        "crosswalk": (0, 256, 512, 320),
        "parking_stall": (0, 320, 512, 384),
        "sidewalk_concrete": (0, 384, 512, 448),
        "curb_concrete": (0, 448, 512, 512),
    },
    "trim_arch": {
        "brick_red": (0, 0, 256, 102),
        "brick_tan": (256, 0, 512, 102),
        "siding_white": (0, 102, 256, 204),
        "siding_gray": (256, 102, 512, 204),
        "window_storefront": (0, 204, 256, 306),
        "window_residential": (256, 204, 512, 306),
        "roof_shingle": (0, 306, 256, 408),
        "roof_metal": (256, 306, 512, 408),
        "concrete_wall": (0, 408, 256, 512),
        "wood_deck": (256, 408, 512, 512),
    },
    "trim_signs": {
        "stop_sign": (0, 0, 128, 85),
        "us72_shield": (128, 0, 256, 85),
        "town_hall_sign": (0, 85, 128, 170),
        "church_sign": (128, 85, 256, 170),
        "school_sign": (0, 170, 128, 256),
        "speed_limit": (128, 170, 256, 256),
    },
}


def get_uv_rect(atlas_name: str, tile_id: str) -> tuple[float, float, float, float]:
    """Return normalized (u_min, v_min, u_max, v_max) with 2px inset padding."""
    w, h = _ATLAS_SIZES[atlas_name]
    x0, y0, x1, y1 = _TILE_BOXES[atlas_name][tile_id]
    pad = 2.0
    u_min = (x0 + pad) / w
    u_max = (x1 - pad) / w
    v_min = 1.0 - (y1 - pad) / h
    v_max = 1.0 - (y0 + pad) / h
    return (u_min, v_min, u_max, v_max)


class _Canvas:
    def __init__(self, width: int, height: int, fill: tuple[int, int, int, int] = (0, 0, 0, 255)) -> None:
        self.width = width
        self.height = height
        r, g, b, a = fill
        self.buf = bytearray([r, g, b, a] * (width * height))

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
        x0c = max(0, x0)
        y0c = max(0, y0)
        x1c = min(self.width, x1)
        y1c = min(self.height, y1)
        if x1c <= x0c or y1c <= y0c:
            return
        row_bytes = bytes(rgba) * (x1c - x0c)
        stride = self.width * 4
        for y in range(y0c, y1c):
            start = y * stride + x0c * 4
            self.buf[start : start + len(row_bytes)] = row_bytes

    def to_png_bytes(self) -> bytes:
        def _chunk(tag: bytes, payload: bytes) -> bytes:
            return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

        raw_rows = bytearray()
        stride = self.width * 4
        for y in range(self.height):
            raw_rows.append(0)  # Filter type 0 (None)
            start = y * stride
            raw_rows.extend(self.buf[start : start + stride])

        ihdr = struct.pack(">IIBBBBB", self.width, self.height, 8, 6, 0, 0, 0)
        idat = zlib.compress(bytes(raw_rows), level=9)
        return (
            b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", idat)
            + _chunk(b"IEND", b"")
        )


def _draw_trim_roads() -> bytes:
    c = _Canvas(512, 512, (110, 112, 116, 255))
    # Weathered light-grey asphalt (Street View rural roads are pale grey,
    # sun-bleached, not charcoal) with aggregate speckle + crack segments.
    asphalt = (112, 114, 118, 255)
    asphalt_dark = (88, 90, 95, 255)
    asphalt_light = (138, 140, 144, 255)
    crack = (94, 96, 100, 255)
    yellow = (201, 170, 86, 255)
    white = (232, 234, 236, 255)
    concrete = (182, 180, 174, 255)
    concrete_seam = (142, 140, 134, 255)
    curb = (160, 158, 152, 255)

    def _hash(n: int) -> int:
        return (n * 2654435761) & 0xFFFFFFFF

    # Asphalt aggregate + wear bands + cracks
    for band_y in range(0, 384, 64):
        c.fill_rect(0, band_y, 512, band_y + 64, asphalt)
        for sx in range(0, 512, 8):
            h = _hash(sx * 31 + band_y * 131)
            tone = asphalt_dark if h % 3 else asphalt_light
            c.fill_rect(sx, band_y + (h % 56), sx + 3, band_y + (h % 56) + 2, tone)
        for cx_ in range(24, 512, 97):
            h = _hash(cx_ * 17 + band_y)
            c.fill_rect(cx_, band_y + (h % 40), cx_ + 10 + (h % 14), band_y + (h % 40) + 1, crack)

    # asphalt_plain detail (tile y=0..64 ONLY; every write below is clipped
    # to that tile so other tiles/UV rects stay byte-identical): per-pixel
    # grit ±10%, a few darker elliptical stains, 2 jittered crack polylines.
    def _px(x: int, y: int) -> int:
        return (y * c.width + x) * 4

    def _scale_px(x: int, y: int, factor: float) -> None:
        i = _px(x, y)
        for ch in range(3):
            c.buf[i + ch] = max(0, min(255, round(c.buf[i + ch] * factor)))

    for yy in range(64):
        for xx in range(512):
            delta = (_hash((yy * 512 + xx) * 2654435761 ^ 0x9E3779B9) % 21) - 10
            if delta:
                _scale_px(xx, yy, 1 + delta / 100)
    for scx, scy, srx, sry in ((90, 20, 64, 13), (210, 44, 82, 16), (330, 16, 56, 11), (440, 38, 72, 14)):
        for yy in range(max(0, scy - sry), min(64, scy + sry + 1)):
            for xx in range(max(0, scx - srx), min(512, scx + srx + 1)):
                d2 = ((xx - scx) / srx) ** 2 + ((yy - scy) / sry) ** 2
                if d2 < 1:
                    _scale_px(xx, yy, 0.80 + 0.20 * d2 ** 0.5)
    for start_x, start_y, seed in ((16, 28, 1), (238, 46, 7)):
        x, y = start_x, start_y
        while x < 500:
            i = _px(x, y)
            c.buf[i : i + 3] = bytes((54, 56, 60))
            if _hash(x * 13 + seed) % 4 == 0 and y + 1 < 64:
                j = _px(x, y + 1)
                c.buf[j : j + 3] = bytes((54, 56, 60))
            x += 5 + (_hash(x * 7 + seed) % 5)
            y = max(2, min(61, y + ((_hash(x * 31 + seed) % 5) - 2)))

    # Dashed yellow center line (y=64..128), worn/faded
    for dx in range(16, 512, 64):
        c.fill_rect(dx, 93, dx + 32, 99, yellow)
        for gx in range(dx, dx + 32, 9):
            if _hash(gx) % 3 == 0:
                c.fill_rect(gx, 93, gx + 3, 99, asphalt)

    # Double yellow, NO white edges (rural roads: Turner Lindsey has none).
    # Continuous, thin (2px) and faded (SV round-3: bold saturated lines
    # read far heavier than the worn paint in Street View).
    _yellow_faded = (182, 163, 104, 255)
    c.fill_rect(0, 156, 512, 158, _yellow_faded)
    c.fill_rect(0, 163, 512, 165, _yellow_faded)

    # White edge stripes (y=192..256)
    c.fill_rect(0, 196, 512, 200, white)
    c.fill_rect(0, 248, 512, 252, white)

    # Crosswalk zebra bars (y=256..320)
    for dx in range(12, 512, 48):
        c.fill_rect(dx, 264, dx + 24, 312, white)

    # Parking stall lines (y=320..384)
    for dx in range(0, 512, 64):
        c.fill_rect(dx, 322, dx + 5, 382, white)
    c.fill_rect(0, 322, 512, 326, white)

    # Sidewalk concrete slabs (y=384..448)
    c.fill_rect(0, 384, 512, 448, concrete)
    for dx in range(0, 512, 64):
        c.fill_rect(dx, 384, dx + 2, 448, concrete_seam)

    # Curb concrete (y=448..512)
    c.fill_rect(0, 448, 512, 512, curb)
    c.fill_rect(0, 448, 512, 456, (196, 194, 188, 255))
    for dx in range(0, 512, 128):
        c.fill_rect(dx, 448, dx + 2, 512, concrete_seam)

    return c.to_png_bytes()


def _draw_brick_block(c: _Canvas, x0: int, y0: int, x1: int, y1: int, base: tuple[int, int, int, int], mortar: tuple[int, int, int, int]) -> None:
    c.fill_rect(x0, y0, x1, y1, base)
    for row, y in enumerate(range(y0, y1, 12)):
        c.fill_rect(x0, y, x1, y + 2, mortar)
        offset = 12 if (row % 2) else 0
        for x in range(x0 + offset, x1, 24):
            c.fill_rect(x, y, x + 2, min(y1, y + 12), mortar)


def _draw_trim_arch() -> bytes:
    c = _Canvas(512, 512, (200, 200, 200, 255))

    _draw_brick_block(c, 0, 0, 256, 102, (152, 68, 54, 255), (192, 184, 172, 255))
    _draw_brick_block(c, 256, 0, 512, 102, (194, 168, 132, 255), (162, 146, 122, 255))

    # Siding white & gray
    c.fill_rect(0, 102, 256, 204, (228, 226, 220, 255))
    for y in range(102, 204, 10):
        c.fill_rect(0, y, 256, y + 2, (196, 194, 188, 255))

    c.fill_rect(256, 102, 512, 204, (148, 156, 164, 255))
    for y in range(102, 204, 10):
        c.fill_rect(256, y, 512, y + 2, (120, 128, 136, 255))

    # Storefront windows (tan brick piers, dark reflective glass — SV)
    c.fill_rect(0, 204, 256, 306, (168, 140, 108, 255))
    for wx in range(16, 240, 56):
        c.fill_rect(wx, 218, wx + 44, 294, (28, 30, 34, 255))
        c.fill_rect(wx + 4, 222, wx + 40, 290, (40, 58, 72, 255))
        c.fill_rect(wx + 6, 226, wx + 18, 272, (86, 116, 140, 255))

    # Residential windows
    c.fill_rect(256, 204, 512, 306, (218, 214, 204, 255))
    for wx in range(276, 496, 60):
        c.fill_rect(wx, 222, wx + 40, 286, (242, 242, 240, 255))
        c.fill_rect(wx + 4, 226, wx + 20, 254, (64, 96, 124, 255))
        c.fill_rect(wx + 22, 226, wx + 36, 254, (64, 96, 124, 255))
        c.fill_rect(wx + 4, 258, wx + 20, 282, (64, 96, 124, 255))
        c.fill_rect(wx + 22, 258, wx + 36, 282, (64, 96, 124, 255))

    # Roofs
    c.fill_rect(0, 306, 256, 408, (68, 66, 68, 255))
    for y in range(306, 408, 12):
        c.fill_rect(0, y, 256, y + 2, (48, 46, 48, 255))

    c.fill_rect(256, 306, 512, 408, (112, 124, 132, 255))
    for x in range(256, 512, 16):
        c.fill_rect(x, 306, x + 3, 408, (88, 98, 106, 255))

    # Concrete wall & wood deck
    c.fill_rect(0, 408, 256, 512, (168, 166, 160, 255))
    for x in range(0, 256, 64):
        c.fill_rect(x, 408, x + 2, 512, (138, 136, 130, 255))

    c.fill_rect(256, 408, 512, 512, (142, 102, 66, 255))
    for y in range(408, 512, 12):
        c.fill_rect(256, y, 512, y + 2, (104, 72, 44, 255))

    return c.to_png_bytes()


def _draw_trim_signs() -> bytes:
    c = _Canvas(256, 256, (235, 235, 235, 255))
    # Stop sign (0,0..128,85)
    c.fill_rect(0, 0, 128, 85, (186, 28, 28, 255))
    c.fill_rect(8, 8, 120, 77, (240, 240, 240, 255))
    c.fill_rect(12, 12, 116, 73, (186, 28, 28, 255))
    c.fill_rect(26, 36, 102, 50, (240, 240, 240, 255))
    # US-72 shield (128,0..256,85)
    c.fill_rect(128, 0, 256, 85, (242, 242, 242, 255))
    c.fill_rect(136, 8, 248, 77, (28, 28, 32, 255))
    c.fill_rect(140, 12, 244, 73, (242, 242, 242, 255))
    c.fill_rect(152, 28, 232, 56, (28, 28, 32, 255))
    # Town hall sign (0,85..128,170)
    c.fill_rect(0, 85, 128, 170, (30, 56, 86, 255))
    c.fill_rect(6, 91, 122, 164, (222, 192, 108, 255))
    c.fill_rect(10, 95, 118, 160, (30, 56, 86, 255))
    # Church sign (128,85..256,170)
    c.fill_rect(128, 85, 256, 170, (242, 238, 228, 255))
    c.fill_rect(136, 93, 248, 162, (124, 42, 42, 255))
    c.fill_rect(142, 99, 242, 156, (242, 238, 228, 255))
    # School sign (0,170..128,256)
    c.fill_rect(0, 170, 128, 256, (32, 74, 48, 255))
    c.fill_rect(8, 178, 120, 248, (234, 198, 72, 255))
    c.fill_rect(12, 182, 116, 244, (32, 74, 48, 255))
    # Speed limit (128,170..256,256)
    c.fill_rect(128, 170, 256, 256, (242, 242, 242, 255))
    c.fill_rect(136, 178, 248, 248, (24, 24, 28, 255))
    c.fill_rect(140, 182, 244, 244, (242, 242, 242, 255))
    return c.to_png_bytes()


def generate_all_trim_atlases(output_dir: Path) -> dict[str, Path]:
    """Generate trim_roads.png, trim_arch.png, and trim_signs.png into output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "trim_roads": (output_dir / "trim_roads.png", _draw_trim_roads()),
        "trim_arch": (output_dir / "trim_arch.png", _draw_trim_arch()),
        "trim_signs": (output_dir / "trim_signs.png", _draw_trim_signs()),
    }
    result: dict[str, Path] = {}
    for key, (path, payload) in files.items():
        path.write_bytes(payload)
        result[key] = path
    return result


def generate_grass_texture(path: Path) -> Path:
    """Return the tileable ground-grass texture, generating a mosaic fallback.

    The real texture is produced by scripts/generate_grass_texture.py
    (multi-octave value noise, summer greens with dry patches). If it is
    missing, fall back to a deterministic cell mosaic so builds never break.
    """
    if path.exists() and path.stat().st_size > 10000:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    c = _Canvas(512, 512, (96, 122, 62, 255))
    palette = [(84, 110, 52, 255), (103, 127, 60, 255), (120, 132, 68, 255), (92, 116, 58, 255)]
    for cell in (128, 64, 32):
        for gy in range(0, 512, cell):
            for gx in range(0, 512, cell):
                h = (gx * 31 + gy * 17 + cell) & 0xFFFFFFFF
                if h % 5 in (0, 1):
                    c.fill_rect(gx, gy, gx + cell, gy + cell, palette[h % len(palette)])
    path.write_bytes(c.to_png_bytes())
    return path
