"""ROOF region fix round 2 for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply9_roof_r2.py

Critic FAIL fixes (round 2, score 6):
- paint_canvas (Tent_A, Tent_B) still has 3 hatch, 5 blobs, 1 wear: rewrite
  it clean (3 flat value bands, crisp panel seams, hems, straight fold lines,
  crisp patch rectangles with stud marks; no hatch/blob/wear/soft noise).
- Add a raised ridge cap (0.08 x 0.03 m along z at the apex) and 4 raised
  8 mm seam strips per slope to Tent_A and Tent_B (9 boxes each = +108 tris
  per tent: Tent_A 300 -> 408, Tent_B 260 -> 368).
- Tri counts updated everywhere to 3964 paint / 3964 ink / 7928 total.
Tower_Roof and Trader_Canopy stay as built in round 1.
Idempotent. New file, never edits apply5_roof.py.
"""
import math
import os
import subprocess
import sys

BASE = os.path.join("models", "survivor-camp")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_survivor_camp.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
PNG = os.path.join(BASE, "survivor-camp-paint.png")
SPEC = os.path.join("models", "specs", "survivor-camp.md")
README = os.path.join("models", "README.md")
COORD = "COORDINATION.md"
MARKER = "# ROOF-PASS-9-survivor-camp"
OLD_TOTAL = 3748
NEW_TOTAL = 3964


def tent_extras(cx, cy, hx, hy, z0, z1):
    """Ridge cap + 4 seam strips per slope, all inside the tent AABB."""
    boxes = []
    ry = cy + hy
    rx = cx + 0.12 * hx
    sy = cy + 0.68 * hy
    sxl = cx - 0.60 * hx
    sxr = cx + 0.60 * hx
    boxes.append((round(cx - 0.04, 4), round(cx + 0.04, 4), round(ry - 0.03, 4), round(ry, 4), z0, z1))
    spans = [(0.10, 0.22), (0.32, 0.44), (0.54, 0.66), (0.76, 0.88)]
    for (t0, t1) in spans:
        # left slope: t=0 shoulder, t=1 ridge
        xa = sxl + (rx - sxl) * t0
        xb = sxl + (rx - sxl) * t1
        ya = sy + (ry - sy) * t0
        yb = sy + (ry - sy) * t1
        boxes.append((round(xa, 4), round(xb, 4), round(ya - 0.06, 4), round(yb + 0.008, 4), z0, z1))
        # right slope: t=0 ridge, t=1 shoulder
        xc = rx + (sxr - rx) * t0
        xd = rx + (sxr - rx) * t1
        yc = ry + (sy - ry) * t0
        yd = ry + (sy - ry) * t1
        boxes.append((round(xc, 4), round(xd, 4), round(yd - 0.06, 4), round(yc + 0.008, 4), z0, z1))
    return boxes


def boxes_src(name, boxes):
    out = ['    "%s": [\n' % name]
    for b in boxes:
        out.append("        (%.4f, %.4f, %.4f, %.4f, %.4f, %.4f),\n" % b)
    out.append("    ],\n")
    return "".join(out)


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


def replace_once(t, old, new):
    old = crlf(old, t)
    new = crlf(new, t)
    if t.count(old) != 1:
        raise SystemExit("ERROR anchor count %d: %r" % (t.count(old), old[:70]))
    return t.replace(old, new, 1)


# --------------------------------------------------------------- layout.py
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    tent_a = tent_extras(-4.0, 1.0, 1.3, 0.9, 0.4, 3.6)
    tent_b = tent_extras(-3.8, 0.9, 1.2, 0.8, -3.8, -1.0)
    src = boxes_src("Tent_A", tent_a) + boxes_src("Tent_B", tent_b)
    t = replace_once(t, '    "Gate_Leaf": [\n', src + '    "Gate_Leaf": [\n')
    pairs = [
        ('    ("Tent_A", "Paint", (2.6, 1.8, 3.2), (-4.0, 1.0, 2.0), "#6E7048", 300, "prism",\n',
         '    ("Tent_A", "Paint", (2.6, 1.8, 3.2), (-4.0, 1.0, 2.0), "#6E7048", 408, "prism",\n'),
        ('    ("Tent_B", "Paint", (2.4, 1.6, 2.8), (-3.8, 0.9, -2.4), "#B59E78", 260, "prism",\n',
         '    ("Tent_B", "Paint", (2.4, 1.6, 2.8), (-3.8, 0.9, -2.4), "#B59E78", 368, "prism",\n'),
        ("All 26 parts hull, 0 detail; building class ink 0.030 m; 3748 paint tris.\n",
         "All 26 parts hull, 0 detail; building class ink 0.030 m; 3964 paint tris.\n"),
        ("  + 336 perimeter wall boxes + 72 pad edge curb / tarp field / gate apron boxes).\n",
         "  + 336 perimeter wall boxes + 72 pad edge curb / tarp field / gate apron boxes\n"
         "  + 216 tent ridge cap / seam strip boxes).\n"),
        ("    # --------------- SurvivorCamp_Paint (26 parts, 3748 tris; all hull) ---------------\n",
         "    # --------------- SurvivorCamp_Paint (26 parts, 3964 tris; all hull) ---------------\n"),
        ("    assert len(PARTS) == 26 and tot == 3748 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 26 and tot == 3964 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 3748\n",
         "    assert HULL_TRIS == 3964\n"),
    ]
    for old, new in pairs:
        t = replace_once(t, old, new)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# --------------------------------------------------------------- build script
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    pairs = [
        ("# 26 parts (26 hull, 0 detail), 3748 paint + 3748 ink tris, 2 draws,\n",
         "# 26 parts (26 hull, 0 detail), 3964 paint + 3964 ink tris, 2 draws,\n"),
        ("        assert src_tris == 3748, src_tris\n",
         "        assert src_tris == 3964, src_tris\n"),
        ('        root["source_tris"] = 3748\n',
         '        root["source_tris"] = 3964\n'),
        ("        assert paint_tris == 3748, paint_tris\n",
         "        assert paint_tris == 3964, paint_tris\n"),
    ]
    for old, new in pairs:
        t = replace_once(t, old, new)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- paint_atlas.py
t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    NEW_CANVAS = '''def paint_canvas(t, col, rng, light, dark, deep, patch, patch_l, patch_d, seam, flap=False, patched=True):
    # ROOF-PASS-9: 3 flat value bands, crisp panel seams, hems, straight fold lines, patches.
    mid = mix(col, dark, 0.20)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    npan = 5
    for k in range(1, npan):
        u = k / float(npan)
        t.line([(u, 0.02), (u, 0.98)], seam, 1.7)
        t.line([(u + 0.010, 0.04), (u + 0.010, 0.96)], mix(col, light, 0.36), 1.0)
        for vv in (0.14, 0.44, 0.78):
            t.rect(u - 0.014, vv - 0.010, u + 0.014, vv + 0.010, deep)
            t.rect(u - 0.007, vv - 0.005, u + 0.007, vv + 0.005, light)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, light, 0.42))
    t.rect(0.0, 0.0, 1.0, 0.018, mix(light, (250, 244, 226), 0.32))
    t.line([(0.0, 0.06), (1.0, 0.06)], seam, 1.8)
    t.rect(0.0, 0.90, 1.0, 1.0, dark)
    t.line([(0.0, 0.90), (1.0, 0.90)], seam, 1.8)
    for k in range(4):
        v = 0.16 + k * 0.19
        t.rect(0.0, v, 1.0, v + 0.028, mix(col, dark, 0.38))
        t.line([(0.0, v), (1.0, v)], deep, 1.5)
        t.line([(0.0, v + 0.034), (1.0, v + 0.034)], mix(col, light, 0.34), 1.0)
    if patched:
        patches = [(0.08, 0.26, 0.30, 0.52), (0.64, 0.46, 0.88, 0.74)]
        for pi, (u0, v0, u1, v1) in enumerate(patches):
            pc = patch if pi == 0 else mix(patch, col, 0.35)
            pl = patch_l if pi == 0 else mix(patch_l, col, 0.35)
            pd = patch_d if pi == 0 else mix(patch_d, col, 0.35)
            t.rect(u0, v0, u1, v1, pc)
            h = v1 - v0
            t.rect(u0, v0, u1, v0 + h * 0.28, pl)
            t.rect(u0, v1 - h * 0.22, u1, v1, pd)
            t.line([(u0, v0), (u1, v0)], deep, 1.7)
            t.line([(u0, v1), (u1, v1)], deep, 1.7)
            t.line([(u0, v0), (u0, v1)], deep, 1.7)
            t.line([(u1, v0), (u1, v1)], deep, 1.7)
            for q in (0.25, 0.5, 0.75):
                cu = u0 + (u1 - u0) * q
                t.rect(cu - 0.010, v0 - 0.014, cu + 0.010, v0 + 0.008, deep)
                t.rect(cu - 0.010, v1 - 0.008, cu + 0.010, v1 + 0.014, deep)
    if flap:
        t.poly([(0.34, 0.98), (0.38, 0.70), (0.50, 0.60), (0.62, 0.70), (0.66, 0.98)], deep)
        t.poly([(0.37, 0.98), (0.405, 0.73), (0.50, 0.64), (0.595, 0.73), (0.63, 0.98)], seam)
        t.line([(0.34, 0.98), (0.38, 0.70), (0.50, 0.60), (0.62, 0.70), (0.66, 0.98)], deep, 1.8)
        t.line([(0.50, 0.62), (0.46, 0.86)], mix(col, dark, 0.35), 1.4)
        t.line([(0.50, 0.62), (0.57, 0.84)], mix(seam, deep, 0.30), 1.4)
    for k in range(1, 7):
        u = k / 7.0
        t.rect(u - 0.016, 0.926, u + 0.016, 0.966, deep)
        t.rect(u - 0.008, 0.936, u + 0.008, 0.956, mix(STEEL, (232, 238, 244), 0.42))


'''
    s = t.index("def paint_canvas(")
    e = t.index("def paint_tent_a(", s)
    t = t[:s] + NEW_CANVAS + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "ROOF-PASS-9-survivor-camp" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Tent_A | A-frame ridge tent, olive canvas | 2.6 × 1.8 × 3.2 | -4, 1.0, 2 | #6E7048 + #4E5434 + #8C8F63 | 300 | hull |",
         "| Tent_A | A-frame ridge tent, ridge cap, 4 seam strips per slope | 2.6 × 1.8 × 3.2 | -4, 1.0, 2 | #6E7048 + #4E5434 + #8C8F63 | 408 | hull |"),
        ("| Tent_B | A-frame ridge tent, canvas | 2.4 × 1.6 × 2.8 | -3.8, 0.9, -2.4 | #B59E78 + #7C6A4E + #D6C3A3 | 260 | hull |",
         "| Tent_B | A-frame ridge tent, ridge cap, 4 seam strips per slope | 2.4 × 1.6 × 2.8 | -3.8, 0.9, -2.4 | #B59E78 + #7C6A4E + #D6C3A3 | 368 | hull |"),
        ("- [ ] Budget: paint tris 3748 / cap 6000; ink tris 3748; total 7496 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 3964 / cap 6000; ink tris 3964; total 7928 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-9-survivor-camp -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "ROOF-PASS-9-survivor-camp" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 3,748 tris (cap 6,000), ink 3,748 tris, total 7,496 (cap 20,000)"
    new_n = "paint 3,964 tris (cap 6,000), ink 3,964 tris, total 7,928 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish ROOF round 2 (ROOF-PASS-9-survivor-camp):** paint_canvas for Tent_A/Tent_B repainted clean (no hatch/blobs/wear; 3 flat bands, crisp seams, hems, straight fold lines, crisp patches); raised ridge cap 0.08 x 0.03 m and 4 raised 8 mm seam strips per slope on both tents (Tent_A 408, Tent_B 368 tris); tri counts 3,964 paint / 3,964 ink / 7,928 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "roof-pass-9-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish ROOF round 2 (critic FAIL 6): paint_canvas clean (no hatch/blob/wear), "
            "Tent_A/Tent_B ridge cap + 4 seam strips per slope (408 / 368 tris), tri asserts/spec/README updated to "
            "3964 paint / 3964 ink / 7928 total (branch model/survivor-camp). "
            "<!-- roof-pass-9-survivor-camp-coord -->\n")
    t = t.rstrip("\r\n") + crlf("\n" + line, t)
    write(COORD, t)
    print("patched:", COORD)

# --------------------------------------------------------------- regenerate atlas + verify
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas failed %d" % r.returncode)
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
im = Image.open(PNG).convert("RGB")
lums = [0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata()]
mn = min(lums)
print("atlas luma min %.2f, pixels < 30: %d" % (mn, sum(1 for v in lums if v < 30.0)))
if mn < 40.0:
    raise SystemExit("ERROR atlas min %.2f" % mn)

for f in (LAYOUT, BUILD, ATLAS, PRECHECK):
    r = subprocess.run([sys.executable, "-m", "py_compile", f], cwd=os.getcwd())
    if r.returncode != 0:
        raise SystemExit("ERROR py_compile %s" % f)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck failed")
print("done")
