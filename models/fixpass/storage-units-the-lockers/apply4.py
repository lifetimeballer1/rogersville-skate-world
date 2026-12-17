"""Fix pass 4 for storage-units-the-lockers (branch model/storage-units-the-lockers).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/storage-units-the-lockers/apply4.py

Root cause found: the pass-2 per-face UV fit IS live and reaches the GLB
(measured anisotropy median 1.02x, max 1.31x in the built GLB). Pass 3 only
added a clamp to the tile bounds, which was a no-op because the centred fit
already lies inside the tile, so the rebuilt GLB was byte-for-byte identical.

This pass makes a REAL UV change: every face fit is inset by 1 px on each
side of its painted tile (painted-pixel guard band), so UVs move and the
exported GLB bytes must change. Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "storage-units-the-lockers", "build", "build_storage_units_the_lockers.py")
MARKER = "# fixpass4-storage-units-the-lockers-uv-1px-inset"
OLD_SC = "        _sc = min(_tw, _th) / max(_fw, _fh, 1e-9)\n"
NEW_SC = ("        _pad = 1.0\n"
          "        _sc = (min(_tw, _th) - 2.0 * _pad) / max(_fw, _fh, 1e-9)\n")
OLD_CLAMP = '''            px = x0 if px < x0 else (x1 if px > x1 else px)
            py = y0 if py < y0 else (y1 if py > y1 else py)
'''
NEW_CLAMP = '''            px = (x0 + _pad) if px < (x0 + _pad) else ((x1 - _pad) if px > (x1 - _pad) else px)
            py = (y0 + _pad) if py < (y0 + _pad) else ((y1 - _pad) if py > (y1 - _pad) else py)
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
else:
    if crlf(OLD_SC, text) not in text:
        raise SystemExit("ERROR: _sc anchor not found in %s" % BUILD_PY)
    text = text.replace(crlf(OLD_SC, text), crlf(NEW_SC, text), 1)
    if crlf(OLD_CLAMP, text) not in text:
        raise SystemExit("ERROR: clamp anchor not found in %s" % BUILD_PY)
    text = text.replace(crlf(OLD_CLAMP, text), crlf(NEW_CLAMP, text), 1)
    text = MARKER + "\n" + text
    write(BUILD_PY, text)
    print("patched:", BUILD_PY)
print("done")
