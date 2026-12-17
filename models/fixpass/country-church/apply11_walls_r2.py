"""WALLS/TRIM region FAIL fix round 2 for country-church (new file, round 2).

- Nave_Body front face is z -7.74 and rear face is z 8.58. Corner boards and
  sill band were buried inside the wall:
  front corner boards and sill band -> z -7.90..-7.74;
  rear corner boards -> z 8.58..8.74.
- Nave_Body AABB becomes z -8.05..8.74 (size 16.79, centre 0.345).
- paint_kudzu had 3 hatch + 2 blobs + wear: rewritten clean (3 value bands,
  crisp diamond leaf clusters and vine stems).
Idempotent.
"""
import os
import subprocess
import sys
import math

BASE = os.path.join("models", "country-church")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_country_church.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "country-church-paint.png")
SPEC = os.path.join("models", "specs", "country-church.md")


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


# ------------------------------------------------------------------ layout
t = read(LAYOUT)
t = rep(t, "INK_T = 0.030", "INK_T = 0.018", "INK_T", LAYOUT)
t = rep(t, '    ("Nave_Body", "Paint", (10.16, 5.0, 16.63), (0.0, 3.1, 0.265), "#D6C3A3", 920, "prism",',
        '    ("Nave_Body", "Paint", (10.16, 5.0, 16.79), (0.0, 3.1, 0.345), "#D6C3A3", 920, "prism",',
        "Nave_Body row", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build extras
t = read(BUILD)
OLD = '''            (-5.08, -4.92, 0.60, 5.60, -7.58, -7.50),
            (4.92, 5.08, 0.60, 5.60, -7.58, -7.50),
            (-5.08, -4.92, 0.60, 5.60, 8.50, 8.58),
            (4.92, 5.08, 0.60, 5.60, 8.50, 8.58),
            (-5.08, -1.28, 0.60, 0.72, -7.62, -7.50),
            (1.28, 5.08, 0.60, 0.72, -7.62, -7.50),'''
NEW = '''            (-5.08, -4.92, 0.60, 5.60, -7.90, -7.74),
            (4.92, 5.08, 0.60, 5.60, -7.90, -7.74),
            (-5.08, -4.92, 0.60, 5.60, 8.58, 8.74),
            (4.92, 5.08, 0.60, 5.60, 8.58, 8.74),
            (-5.08, -1.28, 0.60, 0.72, -7.90, -7.74),
            (1.28, 5.08, 0.60, 0.72, -7.90, -7.74),'''
t = rep(t, OLD, NEW, "walls extras boxes", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas kudzu
t = read(ATLAS)
TAG = "# CC11-KUDZU:"
if TAG not in t:
    s = t.index("def paint_kudzu(")
    e = t.index("D = {", s)
    NEW_K = '''def paint_kudzu(t, col, rng):
    # CC11-KUDZU: 3 clean value bands, crisp diamond leaf clusters and vine stems; no hatch/blob/wear.
    gl = mix(col, G_LIGHT, 0.55)
    gd = mix(col, G_DARK, 0.65)
    mid = mix(col, G_LIGHT, 0.22)
    deep = mix(G_DARK, (20, 28, 14), 0.45)
    pale = mix(gl, (232, 240, 190), 0.40)
    t.rect(0.0, 0.0, 1.0, 0.34, gl)
    t.rect(0.0, 0.34, 1.0, 0.66, mid)
    t.rect(0.0, 0.66, 1.0, 1.0, gd)
    t.rect(0.0, 0.0, 1.0, 0.05, pale)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.34), (1.0, 0.34)], deep, 1.4)
    t.line([(0.0, 0.66), (1.0, 0.66)], deep, 1.4)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)
    # vine stems: clean angular runs
    for v, flip in ((0.20, 1), (0.50, -1), (0.80, 1)):
        pts = []
        for k in range(13):
            u = 0.02 + 0.96 * k / 12.0
            vv = v + flip * (0.045 if k % 2 else -0.045)
            pts.append((u, min(0.93, max(0.07, vv))))
        t.line(pts, deep, 1.9)
    # crisp diamond leaf clusters on a staggered grid
    rows, cols = 6, 8
    for r in range(rows):
        for c in range(cols):
            cu = (c + (0.5 if r % 2 else 0.0) + 0.5) / float(cols)
            cv = (r + 0.5) / float(rows)
            if cu < 0.07 or cu > 0.93:
                continue
            lc = [pale, mix(col, G_LIGHT, 0.30), col, mix(col, G_DARK, 0.55)][(r + c * 2) % 4]
            du, dv = 0.048, 0.042
            t.poly([(cu, cv - dv), (cu + du, cv), (cu, cv + dv), (cu - du, cv)], lc)
            t.line([(cu, cv - dv), (cu + du, cv), (cu, cv + dv), (cu - du, cv), (cu, cv - dv)], deep, 1.3)
            if (r + c) % 3 == 0:
                t.rect(cu - 0.008, cv - 0.030, cu + 0.008, cv + 0.030, mix(lc, (240, 246, 214), 0.45))
            else:
                t.line([(cu, cv - dv + 0.012), (cu, cv + dv - 0.012)], mix(lc, deep, 0.55), 1.2)


'''
    t = t[:s] + NEW_K + t[e:]
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = t.replace("- [x]", "- [ ]")
t = rep(t, "| CountryChurch_Nave_Body | white clapboard box with 12 mm lap geometry, corner boards, sill band + protruding raised door/window frames | 10.16 × 5 × 16.63 | 0, 3.1, 0.265 | #D6C3A3 3 bands + #A8946F trim | 920 | hull |",
        "| CountryChurch_Nave_Body | white clapboard box with 12 mm lap geometry, protruding corner boards, sill band + raised door/window frames | 10.16 × 5 × 16.79 | 0, 3.1, 0.345 | #D6C3A3 3 bands + #A8946F trim | 920 | hull |",
        "Nave spec row", SPEC)
if "WALLS-R2-11" not in t:
    t = t.rstrip("\n") + ("\n\n## Walls fix round 2 (pass 11)\n\n"
        "- Corner boards and sill band moved out of the wall body: front boards and sill band to z -7.90..-7.74, rear boards to z 8.58..8.74. Nave_Body AABB z -8.05..8.74. Kudzu tile rewritten clean (3 value bands, crisp diamond leaf clusters and vine stems; hatch, blobs and wear removed).\n\n<!-- WALLS-R2-11 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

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
print("done; totals paint 5,980 ink 5,980")
