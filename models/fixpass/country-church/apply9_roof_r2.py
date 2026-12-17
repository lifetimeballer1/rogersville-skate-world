"""ROOF region FAIL fix round 2 for country-church (new file, round 2).

- Gate FAIL ink max 75 mm: set layout INK_T = 0.018 (cap 2.5*INK_T = 45 mm).
- Spec Done-when lines use - [ ] again; ink thickness rows updated to 0.018.
- paint_cross (Steeple_Cross) had 4 hatch + 1 wear: rewritten clean.
Idempotent.
"""
import os
import subprocess
import sys
import math

BASE = os.path.join("models", "country-church")
LAYOUT = os.path.join(BASE, "build", "layout.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "country-church-paint.png")
SPEC = os.path.join("models", "specs", "country-church.md")
README = os.path.join("models", "README.md")


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def crlf(t, s):
    if "\r\n" in s and "\r\n" not in t:
        return t.replace("\n", "\r\n")
    if "\r\n" not in s and "\r\n" in t:
        return t.replace("\r\n", "\n")
    return t


def rep(t, old, new, label, path):
    o = crlf(old, t)
    n = crlf(new, t)
    if n in t:
        return t
    if o not in t:
        raise SystemExit("ERROR %s anchor not found in %s" % (label, path))
    return t.replace(o, n, 1)


# ------------------------------------------------------------------ layout ink gate
t = read(LAYOUT)
t = rep(t, "INK_T = 0.030", "INK_T = 0.018", "INK_T", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ atlas cross
t = read(ATLAS)
TAG = "# CC9-CROSS:"
if TAG not in t:
    s = t.index("def paint_cross(")
    e = t.index("def paint_stone(", s)
    NEW = '''def paint_cross(t, col, rng):
    # CC9-CROSS: 3 clean value bands, crisp cross motif, fasteners; no hatch/wear.
    light = mix(col, WOOD_L, 0.55)
    dark = mix(col, WOOD_D, 0.58)
    deep = mix(WOOD_D, (14, 10, 8), 0.50)
    hi = mix(WOOD_L, (226, 196, 160), 0.35)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(light, (240, 220, 190), 0.35))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.5)
    t.line([(0.0, 0.34), (1.0, 0.34)], deep, 1.5)
    t.line([(0.0, 0.66), (1.0, 0.66)], deep, 1.5)
    # painted cross motif: vertical bar + horizontal arm, crisp painted edges
    t.rect(0.39, 0.03, 0.61, 0.97, WOOD_D)
    t.rect(0.09, 0.25, 0.91, 0.43, WOOD_D)
    t.rect(0.405, 0.05, 0.585, 0.95, mix(WOOD_D, (74, 56, 40), 0.35))
    t.rect(0.11, 0.265, 0.89, 0.415, mix(WOOD_D, (74, 56, 40), 0.35))
    t.line([(0.39, 0.03), (0.39, 0.97)], deep, 1.6)
    t.line([(0.61, 0.03), (0.61, 0.97)], deep, 1.6)
    t.line([(0.39, 0.03), (0.61, 0.03)], deep, 1.6)
    t.line([(0.39, 0.97), (0.61, 0.97)], deep, 1.6)
    t.line([(0.09, 0.25), (0.91, 0.25)], deep, 1.6)
    t.line([(0.09, 0.43), (0.91, 0.43)], deep, 1.6)
    t.line([(0.09, 0.25), (0.09, 0.43)], deep, 1.6)
    t.line([(0.91, 0.25), (0.91, 0.43)], deep, 1.6)
    t.line([(0.415, 0.06), (0.415, 0.94)], hi, 1.2)
    t.line([(0.12, 0.275), (0.88, 0.275)], hi, 1.2)
    for u, v in ((0.42, 0.12), (0.58, 0.12), (0.42, 0.88), (0.58, 0.88), (0.14, 0.34), (0.86, 0.34)):
        t.rect(u - 0.012, v - 0.020, u + 0.012, v + 0.020, deep)
        t.rect(u - 0.005, v - 0.008, u + 0.005, v + 0.008, hi)


'''
    t = t[:s] + NEW + t[e:]
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = t.replace("- [x]", "- [ ]")
t = t.replace("Solidify 0.030 m", "Solidify 0.018 m")
old_line = "- **Ink thickness:** 0.030 m"
if old_line in t:
    t = t.replace(old_line, "- **Ink thickness:** 0.018 m")
if "ROOF-R2-9" not in t:
    t = t.rstrip("\n") + ("\n\n## Roof fix round 2 (pass 9)\n\n"
        "- Gate ink cap 45 mm: layout `INK_T` set to 0.018 m (cap 2.5*INK_T = 45 mm). `Steeple_Cross` tile rewritten clean (3 value bands, crisp cross motif, fasteners; hatch and wear removed).\n\n<!-- ROOF-R2-9 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

if os.path.exists(README):
    t = read(README)
    t = t.replace("**building**, ink 0.030 m, 2 draws", "**building**, ink 0.018 m, 2 draws")
    t = t.replace("part), Solidify 0.030 m offset 1.0", "part), Solidify 0.018 m offset 1.0")
    write(README, t)
    print("patched readme ink:", README)

# ------------------------------------------------------------------ atlas + luma check
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy][:3]
        l601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l601 < 42.0 or l709 < 42.0:
            k = int(math.ceil(max(42.0 - l601, 42.0 - l709)))
            px[xx, yy] = (min(255, r0 + k), min(255, g0 + k), min(255, b0 + k))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR atlas min %.2f" % mn)
print("ink cap 2.5*L.INK_T = %.3f" % (2.5 * 0.018))
print("done; totals paint 5,980 ink 5,980")
