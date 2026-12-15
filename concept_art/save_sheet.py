#!/usr/bin/env python3
"""Download a generated concept sheet and save it as a real RGB JPEG.

Usage:
    python3 concept_art/save_sheet.py "<url from generate_image>" <dest path>

The image service returns PNG bytes even when the URL ends in .jpg, so this
helper re-encodes to JPEG (quality 90, 3:2 kept) at the destination path.
Requires Pillow (installed for this session in /tmp/rsw_pylibs).
"""
import io
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.path.insert(0, "/tmp/rsw_pylibs")
    from PIL import Image


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    url, dest = sys.argv[1], Path(sys.argv[2])
    if not url.startswith("http"):
        print("need an http(s) url", file=sys.stderr)
        return 2
    if dest.suffix.lower() != ".jpg":
        print("destination must end in .jpg", file=sys.stderr)
        return 2
    dest.parent.mkdir(parents=True, exist_ok=True)
    # curl handles redirects and query strings; keep the response bytes in memory.
    res = subprocess.run(["curl", "-sS", "-L", url], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    if res.returncode != 0 or not res.stdout:
        print("download failed:", res.stderr.decode("utf-8", "replace")[:300], file=sys.stderr)
        return 1
    try:
        im = Image.open(io.BytesIO(res.stdout))
        im.load()
    except Exception as exc:
        print("not a readable image:", exc, file=sys.stderr)
        return 1
    orig = f"{im.format} {im.size[0]}x{im.size[1]} {im.mode}"
    rgb = im.convert("RGB")
    rgb.save(dest, "JPEG", quality=90, optimize=True)
    size = dest.stat().st_size
    print(f"saved {dest} from {orig} -> JPEG {rgb.size[0]}x{rgb.size[1]} {size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
