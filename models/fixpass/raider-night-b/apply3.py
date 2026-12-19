"""Fix pass 3 for raider-night-b (branch model/raider-night-b).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/raider-night-b/apply3.py

Raises the atlas luma floor to 42 (checked with both Rec.601 and Rec.709
luma) by adding lift_luma() to paint_atlas.py and applying it before save.
Regenerates raider-night-b-paint.png and checks min luma >= 40. Idempotent.
"""
import os
import shutil
import subprocess
import sys

ATLAS_PY = os.path.join("models", "raider-night-b", "build", "paint_atlas.py")
PNG = os.path.join("models", "raider-night-b", "raider-night-b-paint.png")
MARKER = "# fixpass3-raider-night-b-luma-floor-42"
CHANGED = []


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


HELPER = '''def lift_luma(img, floor=42):
    import math as _math
    px = img.load()
    w, h = img.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]
            l601 = 0.299 * r + 0.587 * g + 0.114 * b
            l709 = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if l601 < floor or l709 < floor:
                k = int(_math.ceil(max(floor - l601, floor - l709)))
                px[x, y] = (min(255, r + k), min(255, g + k), min(255, b + k))
                n += 1
    return n


'''
OLD_MAIN = "def main():\n"
OLD_SAVE = '    canvas.save(OUT, "PNG")\n'
NEW_SAVE = '    lift_luma(canvas, 42)\n    canvas.save(OUT, "PNG")\n'

text = read(ATLAS_PY)
if MARKER in text:
    print("skip (already fixed):", ATLAS_PY)
else:
    if crlf(OLD_MAIN, text) not in text:
        raise SystemExit("ERROR: main anchor not found in %s" % ATLAS_PY)
    text = text.replace(crlf(OLD_MAIN, text), crlf(HELPER + OLD_MAIN, text), 1)
    if crlf(OLD_SAVE, text) not in text:
        raise SystemExit("ERROR: save anchor not found in %s" % ATLAS_PY)
    text = text.replace(crlf(OLD_SAVE, text), crlf(NEW_SAVE, text), 1)
    text = MARKER + "\n" + text
    write(ATLAS_PY, text)
    print("patched:", ATLAS_PY)
    CHANGED.append(ATLAS_PY)

print("running paint_atlas.py ...")
r = subprocess.run([sys.executable, ATLAS_PY], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR: paint_atlas.py failed with exit %d" % r.returncode)
BUILD_PNG = os.path.join("models", "raider-night-b", "build", "raider-night-b-paint.png")
if os.path.abspath(BUILD_PNG) != os.path.abspath(PNG):
    shutil.copyfile(BUILD_PNG, PNG)

from PIL import Image
im = Image.open(PNG).convert("RGB")
m601 = m709 = 255.0
bad = 0
for r0, g0, b0 in im.getdata():
    l601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
    l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
    if l601 < m601:
        m601 = l601
    if l709 < m709:
        m709 = l709
    if l601 < 40.0 or l709 < 40.0:
        bad += 1
print("atlas luma min Rec601 %.2f, Rec709 %.2f, pixels < 40: %d" % (m601, m709, bad))
if bad:
    raise SystemExit("ERROR: atlas still has %d pixels under luma 40" % bad)
print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
