#!/usr/bin/env python3
"""Stitch cast preview PNGs into contact sheets without Pillow."""
from __future__ import annotations

import os
import struct
import sys
import zlib

OUT = os.environ.get("CAST_RENDER_DIR", "/opt/cursor/artifacts")


def read_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos = 8
    w = h = None
    raw = b""
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if tag == b"IHDR":
            w, h, bit, ctype = struct.unpack(">IIBB", chunk[:10])
            assert bit == 8 and ctype in (2, 6)
            n = 3 if ctype == 2 else 4
        elif tag == b"IDAT":
            raw += chunk
        elif tag == b"IEND":
            break
    rows = zlib.decompress(raw)
    stride = w * n
    px = bytearray(w * h * 3)
    i = 0
    prev = bytearray(stride)
    for y in range(h):
        filt = rows[i]
        i += 1
        row = bytearray(rows[i:i + stride])
        i += stride
        if filt == 1:
            for x in range(stride):
                left = row[x - n] if x >= n else 0
                row[x] = (row[x] + left) & 255
        elif filt == 2:
            for x in range(stride):
                row[x] = (row[x] + prev[x]) & 255
        elif filt == 3:
            for x in range(stride):
                left = row[x - n] if x >= n else 0
                row[x] = (row[x] + ((left + prev[x]) // 2)) & 255
        elif filt == 4:
            for x in range(stride):
                a = row[x - n] if x >= n else 0
                b = prev[x]
                c = prev[x - n] if x >= n else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                row[x] = (row[x] + pr) & 255
        elif filt != 0:
            raise RuntimeError(f"unsupported PNG filter {filt} in {path}")
        for x in range(w):
            o = (y * w + x) * 3
            s = x * n
            px[o:o + 3] = row[s:s + 3]
        prev = row
    return w, h, px


def write_png(path, w, h, rgb):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw.extend(rgb[y * stride:(y + 1) * stride])
    def chunk(tag, payload):
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    open(path, "wb").write(png)


def blit(dst, dw, dh, src, sw, sh, x0, y0):
    for y in range(sh):
        dy = y0 + y
        if dy < 0 or dy >= dh:
            continue
        for x in range(sw):
            dx = x0 + x
            if dx < 0 or dx >= dw:
                continue
            si = (y * sw + x) * 3
            di = (dy * dw + dx) * 3
            dst[di:di + 3] = src[si:si + 3]


def sheet(paths, cols, dest, bg=(133, 133, 133)):
    images = [read_png(p) for p in paths]
    tw, th = images[0][0], images[0][1]
    rows = (len(images) + cols - 1) // cols
    pad = 12
    dw = cols * tw + (cols + 1) * pad
    dh = rows * th + (rows + 1) * pad
    canvas = bytearray(dw * dh * 3)
    for i in range(0, len(canvas), 3):
        canvas[i:i + 3] = bytes(bg)
    for i, (w, h, px) in enumerate(images):
        r, c = divmod(i, cols)
        blit(canvas, dw, dh, px, w, h, pad + c * (tw + pad), pad + r * (th + pad))
    write_png(dest, dw, dh, canvas)
    print("WROTE", dest, dw, dh)


def main():
    riders = ["rider-a-slate", "rider-b-flannel", "rider-c-hoodie", "rider-d-workwear", "rider-e-summer"]
    raiders = ["raider-night", "raider-night-b", "raider-night-c"]
    npcs = [
        "npc-nathan", "npc-della", "npc-may-doss", "npc-curtis-hale", "npc-leon-ward", "npc-hunter",
        "npc-sam", "npc-red-hollis", "npc-shepherd", "npc-tollman", "npc-vernon-pike",
    ]
    def paths(ids, view):
        return [os.path.join(OUT, f"{i}_{view}.png") for i in ids]
    sheet(paths(riders, "front"), 5, os.path.join(OUT, "cast_riders_front.png"))
    sheet(paths(riders, "threequarter"), 5, os.path.join(OUT, "cast_riders_threequarter.png"))
    sheet(paths(raiders, "front"), 3, os.path.join(OUT, "cast_raiders_front.png"))
    sheet(paths(raiders, "threequarter"), 3, os.path.join(OUT, "cast_raiders_threequarter.png"))
    sheet(paths(npcs, "front"), 6, os.path.join(OUT, "cast_npcs_front.png"))
    sheet(paths(npcs, "threequarter"), 6, os.path.join(OUT, "cast_npcs_threequarter.png"))
    eli = [
        os.path.join(OUT, "rider-a-slate_front.png"),
        os.path.join(OUT, "rider-a-slate_back.png"),
        os.path.join(OUT, "rider-a-slate_threequarter.png"),
    ]
    sheet(eli, 3, os.path.join(OUT, "cast_eli_front_back_brand.png"))


if __name__ == "__main__":
    main()
