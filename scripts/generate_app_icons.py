"""App icons for the installable web build: icon-192.png, icon-512.png, apple-touch-icon.png.

The same mark as the inline SVG favicon in index.html: an amber wheel ring, a
dark hub and an amber hub dot on the page background. Standard library only
(zlib + struct, no Pillow), so the Pages workflow can generate the icons with
nothing installed, and deterministic: re-running writes identical bytes.

Usage:
    python scripts/generate_app_icons.py [OUT_DIR]

OUT_DIR defaults to the repo root; the three files are gitignored there and the
Pages workflow generates them into _site.
"""
from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BG = (16, 23, 25)        # #101719, the page background
AMBER = (255, 190, 70)   # #ffbe46, the accent
DARK = (18, 24, 34)      # #121822, the hub

SIZES = (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180))


def _png(width: int, height: int, rows: list[bytes]) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

    raw = b"".join(b"\x00" + row for row in rows)  # filter 0 (none) per row
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def _mix(dst, src, a: float):
    return tuple(int(round(d + (s - d) * a)) for d, s in zip(dst, src))


def _cov(radius: float, dist: float) -> float:
    """One-pixel anti-aliased coverage of a disc edge."""
    return max(0.0, min(1.0, radius - dist + 0.5))


def icon_rows(size: int) -> list[bytes]:
    """The wheel mark scaled to `size`. Same proportions as the favicon SVG on
    its 32-unit box: ring r 13, hub r 7, dot r 3."""
    c = (size - 1) / 2.0
    unit = size / 32.0
    r_ring, r_hub, r_dot = 13.0 * unit, 7.0 * unit, 3.0 * unit
    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            d = ((x - c) ** 2 + (y - c) ** 2) ** 0.5
            col = _mix(BG, AMBER, _cov(r_ring, d))
            col = _mix(col, DARK, _cov(r_hub, d))
            col = _mix(col, AMBER, _cov(r_dot, d))
            row.extend(col)
        rows.append(bytes(row))
    return rows


def write_icons(out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name, size in SIZES:
        path = out_dir / name
        path.write_bytes(_png(size, size, icon_rows(size)))
        written.append(path)
    return written


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    if not out_dir.is_absolute():
        out_dir = (ROOT / out_dir).resolve()
    for path in write_icons(out_dir):
        print("wrote", path, path.stat().st_size)


if __name__ == "__main__":
    main()
