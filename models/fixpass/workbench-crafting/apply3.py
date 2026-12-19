"""Fix pass 3 for workbench-crafting (branch model/workbench-crafting).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/workbench-crafting/apply3.py

Fix pass 3 replaces the wavy/filler atlas with 35 clean rectangular face-band
tiles, lifts the saved-PNG luma floor, adds precheck_layout.py and follows the
ref sheet (lamp left, hanging apron back-right, taller skateboard, extra
pegboard tools). The source files in this commit already carry the fix; this
script is idempotent: it checks the fixpass3 marker, regenerates the atlas,
runs the precheck and re-checks the saved PNG luma.
"""
import os
import subprocess
import sys

ATLAS_PY = os.path.join("models", "workbench-crafting", "build", "paint_atlas.py")
PRECHECK_PY = os.path.join("models", "workbench-crafting", "build", "precheck_layout.py")
PNG = os.path.join("models", "workbench-crafting", "workbench-crafting-paint.png")
MARKER = "# fixpass3-workbench-crafting-clean-atlas"


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


text = read(ATLAS_PY)
if MARKER not in text:
    raise SystemExit("ERROR: %s is missing the %s marker; apply the fix pass 3 source files first"
                     % (ATLAS_PY, MARKER))
print("skip (already fixed):", ATLAS_PY)

for path in (ATLAS_PY, PRECHECK_PY):
    if not os.path.exists(path):
        raise SystemExit("ERROR: missing %s" % path)

print("running paint_atlas.py ...")
r = subprocess.run([sys.executable, ATLAS_PY], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR: paint_atlas.py failed with exit %d" % r.returncode)

print("running precheck_layout.py ...")
r = subprocess.run([sys.executable, PRECHECK_PY], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR: precheck_layout.py failed with exit %d" % r.returncode)

from PIL import Image
im = Image.open(PNG).convert("RGB")
pil_min = im.convert("L").getextrema()[0]
px = im.load()
rec_min = 255.0
for y in range(im.size[1]):
    for x in range(im.size[0]):
        r0, g0, b0 = px[x, y]
        lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if lum < rec_min:
            rec_min = lum
print("saved PNG luma: PIL min %d, Rec.709 min %.2f" % (pil_min, rec_min))
if pil_min < 44.5 or rec_min < 44.0:
    raise SystemExit("ERROR: saved PNG luma below floor")
print("done; changed files: (none; source already fixed)")
