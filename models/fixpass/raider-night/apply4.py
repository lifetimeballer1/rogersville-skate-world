"""Fix pass 4 for raider-night (branch model/raider-night).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/raider-night/apply4.py

Fix pass 4 replaces the hatched/blob atlas with clean 3-band/crisp-line paint,
lifts the saved-PNG luma floor (PIL >= 44.5, Rec.709 >= 44, dark >= 48; actual
min 49/48.86), removes the stale build PNG, adds precheck_layout.py and fixes
Walk/Point ground contact in the live build. Painted mat_raider-night keeps the
style guide value: Blender Specular IOR Level 0.10 (= GLB specularFactor 0.2).
The source files in this commit already carry the fix; this script is
idempotent: it checks the fixpass4 marker, regenerates the atlas, runs the
precheck and re-checks the saved PNG.
"""
import os
import subprocess
import sys

ATLAS_PY = os.path.join("models", "raider-night", "build", "paint_atlas.py")
BUILD_PY = os.path.join("models", "raider-night", "build", "build_raider_night.py")
PRECHECK_PY = os.path.join("models", "raider-night", "build", "precheck_layout.py")
PNG = os.path.join("models", "raider-night", "raider-night-paint.png")
STALE_PNG = os.path.join("models", "raider-night", "build", "raider-night-paint.png")
MARKER = "# fixpass4-raider-night-clean-paint-luma-48"


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


if MARKER not in read(ATLAS_PY):
    raise SystemExit("ERROR: %s is missing the %s marker; apply the fix pass 4 source files first"
                     % (ATLAS_PY, MARKER))
if 'b.inputs["Specular IOR Level"].default_value = 0.10' not in read(BUILD_PY):
    raise SystemExit("ERROR: painted Specular IOR Level must be 0.10 (GLB factor 0.2) in %s" % BUILD_PY)
print("skip (already fixed):", ATLAS_PY)
for path in (ATLAS_PY, PRECHECK_PY):
    if not os.path.exists(path):
        raise SystemExit("ERROR: missing %s" % path)
if os.path.exists(STALE_PNG):
    raise SystemExit("ERROR: stale build PNG still present: %s" % STALE_PNG)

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
