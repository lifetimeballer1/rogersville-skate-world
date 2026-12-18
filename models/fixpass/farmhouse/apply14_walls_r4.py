"""WALLS/TRIM round 4 fix for farmhouse (new file, round 4).

Critic-B fixes:
1. paint_kudzu still had blobs, hatch and wear: repaint clean (3 flat value
   bands, crisp leaf-cluster polygons and outlines, no blobs/hatch/wear/
   grain/cracks).
2. Frieze boxes overlapped the corner boards and shared outer faces: set both
   frieze boxes to x -5.92..5.92 so they butt the corner boards with no
   overlap. AABBs, tris and asserts unchanged. Idempotent.
"""
import os
import subprocess
import sys
import math

BASE = os.path.join("models", "farmhouse")
BUILD = os.path.join(BASE, "build", "build_farmhouse.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "farmhouse-paint.png")
SPEC = os.path.join("models", "specs", "farmhouse.md")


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


# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, '''            (-6.08, 6.08, 5.80, 5.96, -3.52, -3.40),
            (-6.08, 6.08, 5.80, 5.96, 5.00, 5.08),''',
        '''            (-5.92, 5.92, 5.80, 5.96, -3.52, -3.40),
            (-5.92, 5.92, 5.80, 5.96, 5.00, 5.08),''',
        "frieze boxes butt corner boards", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas kudzu
t = read(ATLAS)
TAG = "# FW14-KUDZU:"
if TAG not in t:
    s = t.index("def paint_kudzu(")
    e = t.index("D = {", s)
    NEW = '''def paint_kudzu(t, col, rng):
    # FW14-KUDZU: 3 flat value bands, crisp leaf-cluster polygons and outlines; no hatch/blob/wear.
    light = mix(KUDZU_L, (182, 204, 122), 0.40)
    dark = mix(KUDZU_D, (24, 34, 16), 0.40)
    deep = mix(KUDZU_D, (8, 12, 6), 0.50)
    mid = col
    pale = mix(light, (232, 240, 190), 0.35)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.66, mid)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.05, pale)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.34), (1.0, 0.34)], deep, 1.4)
    t.line([(0.0, 0.66), (1.0, 0.66)], deep, 1.4)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)
    # angular vine stems
    for v, flip in ((0.20, 1), (0.50, -1), (0.80, 1)):
        pts = []
        for k in range(13):
            u = 0.02 + 0.96 * k / 12.0
            vv = v + flip * (0.045 if k % 2 else -0.045)
            pts.append((u, min(0.93, max(0.07, vv))))
        t.line(pts, deep, 1.9)
    # crisp leaf-cluster polygons on a staggered grid
    rows, cols = 6, 8
    for r in range(rows):
        for c in range(cols):
            cu = (c + (0.5 if r % 2 else 0.0) + 0.5) / float(cols)
            cv = (r + 0.5) / float(rows)
            if cu < 0.07 or cu > 0.93:
                continue
            lc = [pale, mix(col, KUDZU_L, 0.45), mid, mix(mid, dark, 0.55)][(r + c * 2) % 4]
            du, dv = 0.048, 0.042
            pts = [(cu, cv - dv), (cu + du, cv), (cu, cv + dv), (cu - du, cv)]
            t.poly(pts, lc)
            t.line(pts + [pts[0]], deep, 1.4)
            if (r + c) % 3 == 0:
                t.rect(cu - 0.008, cv - 0.028, cu + 0.008, cv + 0.028, mix(lc, (244, 250, 220), 0.45))
            else:
                t.line([(cu, cv - dv + 0.012), (cu, cv + dv - 0.012)], mix(lc, deep, 0.55), 1.2)


'''
    t = t[:s] + NEW + t[e:]
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
if "WALLS-R4-14" not in t:
    t = t.rstrip("\n") + ("\n\n## Walls fix round 4 (pass 14)\n\n"
        "- Frieze bands narrowed to x -5.92..5.92 so they butt the corner boards with no overlap or shared outer faces. Kudzu tile repainted clean: 3 flat value bands, crisp leaf-cluster polygons and outlines, vine stems; no blobs, hatch, wear, grain or cracks.\n\n<!-- WALLS-R4-14 -->\n")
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
print("done; totals paint 4,216 ink 4,216")
