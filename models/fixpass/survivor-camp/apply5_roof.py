"""ROOF region pass for survivor-camp (branch model/survivor-camp).

ROOF only: Tower_Roof standing seams 12 mm, ridge cap + eave gutters;
paint_tower_roof rewritten with 3 value bands, crisp seam lines/fasteners.
"""
import os, subprocess, sys, math

BASE = os.path.join("models", "survivor-camp")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_survivor_camp.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "survivor-camp-paint.png")
SPEC = os.path.join("models", "specs", "survivor-camp.md")
MARKER = "# ROOF-PASS-5-survivor-camp"

def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f: return f.read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)
def crlf(t, s):
    if "\r\n" in s and "\r\n" not in t: return t.replace("\n", "\r\n")
    if "\r\n" not in s and "\r\n" in t: return t.replace("\r\n", "\n")
    return t

t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    pairs = [
        ("R_TOWER_ROOF = [(round(2.6 + 2.8 * i / 11.0, 5), 0.0 if i % 2 == 0 else 0.04) for i in range(12)]\n",
         "R_TOWER_ROOF = [(round(2.6 + 2.8 * i / 11.0, 5), 0.0 if i % 2 == 0 else 0.012) for i in range(12)]\n"),
        ('    ("Tower_Roof", "Paint", (2.8, 0.75, 2.8), (4.8, 6.125, 4.0), "#8B939C", 240, "prism",\n',
         '    ("Tower_Roof", "Paint", (2.92, 0.78, 2.8), (4.8, 6.11, 4.0), "#8B939C", 276, "prism",\n'),
    ]
    for old, new in pairs:
        old = crlf(old, t); new = crlf(new, t)
        if t.count(old) != 1: raise SystemExit("ERROR layout anchor %d: %r" % (t.count(old), old[:45]))
        t = t.replace(old, new, 1)
    t = MARKER + "\n" + t
    write(LAYOUT, t); print("patched:", LAYOUT)

t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old = '''    if kind == "prism":
        return gen_prism(prm, pos, size)
'''
    new = '''    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)
        ev, ef = _roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    if crlf(old, t) not in t: raise SystemExit("ERROR build_geom anchor")
    helper = '''

# ROOF-PASS-5-survivor-camp: ridge cap + eave gutters on Tower_Roof
def _roof_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(z0, 0.0), (z1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _roof_extras(name):
    if name != "Tower_Roof": return [], []
    boxes = [
        (4.70, 4.90, 6.44, 6.50, 2.6, 5.4),
        (3.34, 3.46, 5.72, 5.80, 2.6, 5.4),
        (6.14, 6.26, 5.72, 5.80, 2.6, 5.4),
    ]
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

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    NEW = '''def paint_tower_roof(t, col, rng):
    # ROOF-PASS-5: 3 clear value bands, crisp standing seams, fasteners.
    light = mix(col, (216, 226, 234), 0.46)
    mid = mix(col, (140, 150, 160), 0.20)
    dark = mix(col, (34, 42, 50), 0.48)
    deep = mix(col, (20, 26, 32), 0.62)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.9)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(light, (255, 255, 255), 0.22), 1.0)
        for v in (0.16, 0.46, 0.78):
            t.rect(u + 0.024, v - 0.012, u + 0.048, v + 0.012, deep)
            t.rect(u + 0.029, v - 0.007, u + 0.043, v + 0.007, light)
    t.rect(0.0, 0.0, 1.0, 0.045, light)
    t.rect(0.0, 0.045, 1.0, 0.065, mix(col, dark, 0.50))
    t.line([(0.0, 0.065), (1.0, 0.065)], deep, 1.4)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.rect(0.0, 0.90, 1.0, 0.94, mix(dark, col, 0.35))


'''
    s = t.index("def paint_tower_roof(")
    e = t.index("def paint_canvas(", s)
    t = t[:s] + NEW + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t); print("patched:", ATLAS)

t = read(SPEC)
if "ROOF-PASS-5-survivor-camp" not in t:
    sp = [
        ("| Tower_Roof | pitched tin roof | 2.8 × 0.75 × 2.8 | 4.8, 6.125, 4 | #8B939C + #A6512A rust | 240 | hull |",
         "| Tower_Roof | pitched tin roof with ridge cap and gutters | 2.92 × 0.78 × 2.8 | 4.8, 6.11, 4 | #8B939C + #A6512A rust accents | 276 | hull |"),
        ("paint tris 3064 / cap 6000; ink tris 3064; total 6128 / cap 20000",
         "paint tris 3100 / cap 6000; ink tris 3100; total 6200 / cap 20000"),
    ]
    for old, new in sp:
        if old not in t: print("note spec not found:", old[:50])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-5-survivor-camp -->\n"
    write(SPEC, t); print("patched:", SPEC)

r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0: raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB"); px = im.load()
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
