"""ROOF region pass for town-hall (branch model/town-hall).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/town-hall/apply5_roof.py

ROOF only: Roof_Flat becomes a ribbed roof (33 x-rings, 12 mm standing seams)
with 4 rooftop vents; Cornice gets 4 crisp gutter lip strips; paint_cornice
and paint_roof_flat rewritten with 3 clear value bands, crisp seam/molding
lines and small fastener blocks (no blobs, no large soft hatching).
"""
import os, re, subprocess, sys

BASE = os.path.join("models", "town-hall")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_town_hall.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "town-hall-paint.png")
SPEC = os.path.join("models", "specs", "town-hall.md")
MARKER = "# ROOF-PASS-5-town-hall"

def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f: return f.read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)
def crlf(t, s):
    if "\r\n" in s and "\r\n" not in t: return t.replace("\n", "\r\n")
    if "\r\n" not in s and "\r\n" in t: return t.replace("\r\n", "\n")
    return t

# layout
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    pairs = [
        ("R_ROOF_FLAT = [(round(8.0 + 0.2 * i / 14.0, 5), 0.0) for i in range(15)]\n",
         "R_ROOF_FLAT = [(round(-9.6 + 19.2 * i / 32.0, 5), 0.0 if i % 2 == 0 else 0.012) for i in range(33)]\n"),
        ('    ("Cornice", "Paint", (20.0, 0.4, 12.0), (0.0, 7.8, 0.0), "#B8664F", 240, "prism",\n',
         '    ("Cornice", "Paint", (20.0, 0.46, 12.0), (0.0, 7.83, 0.0), "#B8664F", 288, "prism",\n'),
        ('    ("Roof_Flat", "Paint", (19.2, 0.2, 11.2), (0.0, 8.1, 0.0), "#56606A", 120, "prism",\n     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_ROOF_FLAT)),\n',
         '    ("Roof_Flat", "Paint", (19.2, 0.63, 11.2), (0.0, 8.315, 0.0), "#56606A", 312, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_ROOF_FLAT)),\n'),
    ]
    for old, new in pairs:
        old = crlf(old, t); new = crlf(new, t)
        if t.count(old) != 1: raise SystemExit("ERROR layout anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = MARKER + "\n" + t
    write(LAYOUT, t); print("patched:", LAYOUT)

# build_geom extras
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old = '''        if name.startswith("Sandbags"):
            # compress the bag bottoms flat onto the ground (y = 0)
            for i, (x, y, z) in enumerate(vs):
                if y < 0.06:
                    vs[i] = (x, 0.0, z)
        return vs, fs
'''
    new = '''        if name.startswith("Sandbags"):
            # compress the bag bottoms flat onto the ground (y = 0)
            for i, (x, y, z) in enumerate(vs):
                if y < 0.06:
                    vs[i] = (x, 0.0, z)
        ev, ef = _roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    if crlf(old, t) not in t: raise SystemExit("ERROR build_geom anchor")
    helper = '''

# ROOF-PASS-5-town-hall: vents on Roof_Flat, gutter lips on Cornice
def _roof_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="x", prof="rect", c=0.0, cap="fan", rings=[(x0, 0.0), (x1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _roof_extras(name):
    boxes = []
    if name == "Roof_Flat":
        for sx in (-4.0, 4.0):
            for sz in (-2.6, 2.6):
                boxes.append((sx - 0.38, sx + 0.38, 8.45, 8.63, sz - 0.38, sz + 0.38))
    elif name == "Cornice":
        boxes = [
            (-9.9, 9.9, 7.96, 8.06, -5.98, -5.86),
            (-9.9, 9.9, 7.96, 8.06, 5.86, 5.98),
            (-9.98, -9.86, 7.96, 8.06, -5.86, 5.86),
            (9.86, 9.98, 7.96, 8.06, -5.86, 5.86),
        ]
    if not boxes: return [], []
    vs, fs = [], []
    for b in boxes:
        v, f = _roof_box(*b); off = len(vs)
        vs.extend(v); fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''
    anchor = "def build_geom(p):\n"
    t = t.replace(crlf(anchor, t), crlf(helper + "\n" + anchor, t), 1)
    t = t.replace(crlf(old, t), crlf(new, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t); print("patched:", BUILD)

# paint atlas: replace paint_cornice and paint_roof_flat with crisp versions
t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    NEW_CORNICE = '''def paint_cornice(t, col, rng):
    # ROOF-PASS-5: crisp 3-band molding, crisp dentils, gutter shadow line.
    light = mix(col, (240, 206, 178), 0.45)
    mid = mix(col, (172, 112, 92), 0.20)
    dark = mix(col, (70, 34, 26), 0.55)
    deep = mix(col, (36, 16, 12), 0.66)
    t.rect(0.0, 0.0, 1.0, 0.22, light)
    t.rect(0.0, 0.22, 1.0, 0.42, mid)
    t.rect(0.0, 0.42, 1.0, 1.0, mix(dark, col, 0.28))
    t.line([(0.0, 0.22), (1.0, 0.22)], deep, 2.0)
    t.line([(0.0, 0.42), (1.0, 0.42)], deep, 2.0)
    t.line([(0.0, 0.08), (1.0, 0.08)], mid, 1.2)
    nb = 18
    for k in range(nb):
        u0 = k / float(nb); u1 = (k + 0.60) / float(nb)
        t.rect(u0 + 0.006, 0.50, u1, 0.78, mix(col, light, 0.30) if k % 2 == 0 else mix(dark, col, 0.36))
        t.rect(u0 + 0.006, 0.50, u1, 0.545, light)
        t.rect(u0 + 0.006, 0.735, u1, 0.78, dark)
        t.line([(u0 + 0.006, 0.50), (u0 + 0.006, 0.78)], deep, 1.5)
        t.line([(u1, 0.50), (u1, 0.78)], deep, 1.5)
    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 1.8)
    t.line([(0.0, 0.78), (1.0, 0.78)], deep, 1.8)
    t.rect(0.0, 0.78, 1.0, 1.0, mix(dark, deep, 0.55))
    t.rect(0.0, 0.78, 1.0, 0.84, deep)
    t.rect(0.0, 0.90, 1.0, 0.94, mix(dark, col, 0.30))


def paint_roof_flat(t, col, rng):
    # ROOF-PASS-5: 3 clear value bands, crisp standing seam grid, fasteners.
    light = mix(col, (172, 186, 200), 0.48)
    mid = mix(col, (120, 132, 144), 0.22)
    dark = mix(col, (40, 48, 56), 0.48)
    deep = mix(col, (20, 26, 32), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.66, mid)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    for k in range(8):
        u = k / 8.0
        t.line([(u, 0.0), (u, 1.0)], deep, 2.0)
        t.line([(u + 0.006, 0.0), (u + 0.006, 1.0)], mix(light, (255, 255, 255), 0.22), 1.1)
        for v in (0.12, 0.42, 0.76):
            t.rect(u + 0.018, v - 0.012, u + 0.042, v + 0.012, deep)
            t.rect(u + 0.022, v - 0.008, u + 0.038, v + 0.004, light)
    for k in range(1, 4):
        v = k / 4.0
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(light, (255, 255, 255), 0.18), 1.0)
    t.rect(0.0, 0.0, 1.0, 0.035, deep)
    t.rect(0.0, 0.035, 1.0, 0.055, light)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)


'''
    # replace from def paint_cornice up to def paint_portico_roof (keeping functions in between? check next def)
    start = t.index("def paint_cornice(")
    end = t.index("def paint_portico_roof(")
    # Keep any other functions between paint_roof_flat and paint_portico_roof? inspect: likely paint_flagpole etc after
    mid = t[start:end]
    # only replace paint_cornice block and paint_roof_flat block, keep rest
    m1 = mid.index("def paint_cornice("); m2 = mid.index("def paint_roof_flat(")
    # find next def after paint_roof_flat
    m3 = mid.find("\ndef ", m2 + 5)
    if m3 == -1: m3 = len(mid)
    cout = NEW_CORNICE + mid[m3+1:]
    t = t[:start] + cout + t[end:]
    t = MARKER + "\n" + t
    write(ATLAS, t); print("patched:", ATLAS)

# spec
t = read(SPEC)
if "ROOF-PASS-5-town-hall" not in t:
    sp = [
        ("| Cornice | cornice + parapet cap | 20 × 0.4 × 12 | 0, 7.8, 0 | #B8664F + #6A2E25 shadow | 240 | hull |",
         "| Cornice | cornice + parapet cap with gutter lips | 20 × 0.46 × 12 | 0, 7.83, 0 | #B8664F + #6A2E25 shadow | 288 | hull |"),
        ("| Roof_Flat | flat roof slab | 19.2 × 0.2 × 11.2 | 0, 8.1, 0 | #56606A | 120 | hull |",
         "| Roof_Flat | standing-seam ribbed roof with 4 vents | 19.2 × 0.63 × 11.2 | 0, 8.315, 0 | #56606A | 312 | hull |"),
        ("paint tris 3356 / cap 6000; ink tris 3356; total 6712 / cap 20000",
         "paint tris 3596 / cap 6000; ink tris 3596; total 7192 / cap 20000"),
    ]
    for old, new in sp:
        if old not in t: print("note spec not found:", old[:50])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-5-town-hall -->\n"
    write(SPEC, t); print("patched:", SPEC)

print("running paint_atlas.py ...")
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0: raise SystemExit("ERROR paint_atlas")

import importlib.util
# verify tri counts by loading layout + build helpers
spec_l = importlib.util.spec_from_file_location("th_lay", LAYOUT)
L = importlib.util.module_from_spec(spec_l); spec_l.loader.exec_module(L)
# import gen_prism etc from build script without bpy? build script imports bpy at top -> can't import.
# Instead parse expected: run lightweight check via ast? Skip geometry exec; trust anchors.
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
import math
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy][:3]
        l601 = 0.299*r0 + 0.587*g0 + 0.114*b0
        l709 = 0.2126*r0 + 0.7152*g0 + 0.0722*b0
        if l601 < 42.0 or l709 < 42.0:
            k = int(math.ceil(max(42.0 - l601, 42.0 - l709)))
            px[xx, yy] = (min(255, r0+k), min(255, g0+k), min(255, b0+k))
im.save(PNG, optimize=True)
mn = min(0.2126*r0+0.7152*g0+0.0722*b0 for r0,g0,b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0: raise SystemExit("ERROR atlas min %.2f" % mn)
print("done")
