"""Fix pass 3 for storage-units-the-lockers (branch model/storage-units-the-lockers).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/storage-units-the-lockers/apply3.py

Keeps the per-face UV fit (each face mapped by its own world extents into its
tile at one shared scale, u and v same mm/px) and hard-clamps each UV point
into the tile bounds. Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "storage-units-the-lockers", "build", "build_storage_units_the_lockers.py")
MARKER = "# fixpass3-storage-units-the-lockers-per-face-uv-clamp"
OLD = '''            px = _ox + _p * _sc
            py = _oy + _q * _sc
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)
'''
NEW = '''            px = _ox + _p * _sc
            py = _oy + _q * _sc
            px = x0 if px < x0 else (x1 if px > x1 else px)
            py = y0 if py < y0 else (y1 if py > y1 else py)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)
'''


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def crlf(text, sample):
    if "\r\n" in sample and "\r\n" not in text:
        return text.replace("\n", "\r\n")
    if "\r\n" not in sample and "\r\n" in text:
        return text.replace("\r\n", "\n")
    return text


text = read(BUILD_PY)
if MARKER in text:
    print("skip (already fixed):", BUILD_PY)
elif crlf(OLD, text) in text:
    text = text.replace(crlf(OLD, text), crlf(NEW, text), 1)
    text = MARKER + "\n" + text
    write(BUILD_PY, text)
    print("patched:", BUILD_PY)
else:
    raise SystemExit("ERROR: UV anchor not found in %s" % BUILD_PY)
print("done")
