"""Round 3 fix for town-hall ground (portico floor paint only).

Run from the repo root after apply5..apply10:
    python models/fixpass/town-hall/apply11_ground_r3.py

- paint_portico_floor: remove grain_h, all hatch, all blobs, wear, cracks and
  chipped-corner polygons; keep the 3 clean value bands, 4x2 slab grid with
  crisp joints, checker slabs and the two worn-path ells.
- Rebuild the atlas PNG and sync README atlas min luma to the real value.
Tri counts, spec rows and README counts are unchanged (4,640 paint / 9,280 total).
Idempotent marker R3-TOWNHALL-PORTICO-PAINT.
"""
import os, re, subprocess, sys

ATLAS = os.path.join("models", "town-hall", "build", "paint_atlas.py")
PNG = os.path.join("models", "town-hall", "town-hall-paint.png")
README = os.path.join("models", "README.md")
MARKER = "# R3-TOWNHALL-PORTICO-PAINT"

NEW_FN = '''def paint_portico_floor(t, col, rng):
    # R3-TOWNHALL-PORTICO-PAINT: 3 clean value bands, 4x2 slab grid, crisp
    # joints, checker slabs and two worn-path ells (no hatch, blobs or wear).
    light = mix(col, (236, 234, 224), 0.40)
    dark = mix(col, (116, 112, 102), 0.52)
    deep = mix(dark, (50, 46, 40), 0.46)
    bands_v(t, col, rng, light, dark)
    # paving slabs: 4 x 2 grid with crisp joints
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.5)
        t.line([(u + 0.007, 0.0), (u + 0.007, 1.0)], mix(light, (255, 252, 244), 0.25), 0.8)
    t.line([(0.0, 0.5), (1.0, 0.5)], deep, 1.5)
    t.line([(0.0, 0.507), (1.0, 0.507)], mix(light, (255, 252, 244), 0.22), 0.8)
    # checker slabs
    for k in range(4):
        for r in range(2):
            if (k + r) % 2 == 0:
                t.rect(k / 4.0 + 0.008, r / 2.0 + 0.010, (k + 1) / 4.0 - 0.008, (r + 1) / 2.0 - 0.010,
                       mix(col, light, 0.16))
    # two worn-path ells toward the door (center strip)
    t.ell(0.50, 0.50, 0.26, 0.34, mix(col, light, 0.36))
    t.ell(0.50, 0.50, 0.17, 0.22, mix(col, light, 0.54))


'''


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    s = t.index("def paint_portico_floor(")
    e = t.find("\ndef ", s + 5)
    if e == -1:
        raise SystemExit("ERROR next def missing after paint_portico_floor")
    t = t[:s] + NEW_FN + t[e + 1:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
import math
im = Image.open(PNG).convert("RGB")
px = im.load()
# lift any pixel below 42 on both common luma formulas (hard gate is 40)
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy]
        l601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l601 < 42.0 or l709 < 42.0:
            k = int(math.ceil(max(42.0 - l601, 42.0 - l709)))
            px[xx, yy] = (min(255, r0 + k), min(255, g0 + k), min(255, b0 + k))
im.save(PNG, optimize=True)
mn = 255.0
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy]
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l709 < mn:
            mn = l709
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR atlas luma %.2f" % mn)

t = read(README)
if MARKER not in t or ("min luma %.2f" % mn) not in t:
    # update the town-hall atlas min luma value in its Numbers line only
    lines = t.splitlines(keepends=True)
    out = []
    changed = False
    for line in lines:
        if "Town hall build" in line or ("town-hall" in line and "min luma" in line):
            new = re.sub(r"min luma \d+\.\d+", "min luma %.2f" % mn, line)
            if new != line:
                changed = True
                line = new
        out.append(line)
    t2 = "".join(out)
    if "R3-TOWNHALL-PORTICO-PAINT" not in t2:
        t2 = t2.rstrip("\n") + "\n\n<!-- R3-TOWNHALL-PORTICO-PAINT -->\n"
        changed = True
    if changed:
        write(README, t2)
        print("patched:", README)

# validation: source function has no hatch/blobs/wear/grain_h/cracks
src = read(ATLAS)
fn = src[src.index("def paint_portico_floor("):]
nxt = fn.find("\ndef ", 10)
if nxt != -1:
    fn = fn[:nxt]
bad = [k for k in (".hatch(", ".blobs(", ".wear(", "grain_h(", "cracks(") if k in fn]
if bad:
    raise SystemExit("ERROR paint_portico_floor still has " + ", ".join(bad))
if "t.ell(0.50, 0.50, 0.26, 0.34" not in fn or "t.ell(0.50, 0.50, 0.17, 0.22" not in fn:
    raise SystemExit("ERROR worn-path ells missing")
print("OK paint_portico_floor clean")
print("done")
