"""Fix pass 2 for workbench-crafting (branch model/workbench-crafting).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/workbench-crafting/apply2.py

Raises the atlas luma floor in paint_atlas.py from 40 to 41 (min luma was
39.03..39.69). Regenerates the atlas and checks min luma >= 40. Idempotent.
"""
import os
import subprocess
import sys

ATLAS_PY = os.path.join("models", "workbench-crafting", "build", "paint_atlas.py")
PNG = os.path.join("models", "workbench-crafting", "workbench-crafting-paint.png")
MARKER = "# fixpass2-workbench-crafting-luma-floor-41"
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


PAIRS = [
    ("def lift_luma(img, floor=40):\n", "def lift_luma(img, floor=41):\n"),
    ("    _lifted = lift_luma(IMG, 40)\n", "    _lifted = lift_luma(IMG, 41)\n"),
]

text = read(ATLAS_PY)
if MARKER in text:
    print("skip (already fixed):", ATLAS_PY)
else:
    for old, new in PAIRS:
        old = crlf(old, text); new = crlf(new, text)
        n = text.count(old)
        if n != 1:
            raise SystemExit("ERROR: anchor count %d in %s: %r" % (n, ATLAS_PY, old[:60]))
        text = text.replace(old, new, 1)
    if text.startswith('"""'):
        text = text.replace('"""', '"""' + MARKER + "\n", 1)
    else:
        text = MARKER + "\n" + text
    write(ATLAS_PY, text)
    print("patched:", ATLAS_PY)
    CHANGED.append(ATLAS_PY)

print("running paint_atlas.py ...")
r = subprocess.run([sys.executable, ATLAS_PY], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR: paint_atlas.py failed with exit %d" % r.returncode)

from PIL import Image
im = Image.open(PNG).convert("RGB")
mn = 255.0
bad = 0
for r0, g0, b0 in im.getdata():
    lum = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
    if lum < mn:
        mn = lum
    if lum < 40.0:
        bad += 1
print("atlas luma min %.2f, pixels < 40: %d" % (mn, bad))
if bad:
    raise SystemExit("ERROR: atlas still has %d pixels under luma 40" % bad)
print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
