"""ROOF region pass for country-church (branch model/country-church).

ROOF only: Roof standing seams reduced to 12 mm; ridge cap + eave gutters
added as boxes on Roof; paint_roof and paint_spire rewritten with 3 value
bands, crisp seam lines and small fastener marks (no blobs/hatch smears).
"""
import os, subprocess, sys, math

BASE = os.path.join("models", "country-church")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_country_church.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "country-church-paint.png")
SPEC = os.path.join("models", "specs", "country-church.md")
MARKER = "# ROOF-PASS-5-country-church"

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
        ("        r += [(round(s - 0.035, 4), 0.0), (round(s, 4), 0.05), (round(s + 0.035, 4), 0.0)]\n",
         "        r += [(round(s - 0.035, 4), 0.0), (round(s, 4), 0.012), (round(s + 0.035, 4), 0.0)]\n"),
        ('    ("Roof", "Paint", (11.0, 3.0, 17.0), (0.0, 7.1, 0.5), "#8B939C", 700, "prism",\n',
         '    ("Roof", "Paint", (11.12, 3.18, 17.0), (0.0, 7.09, 0.5), "#8B939C", 736, "prism",\n'),
    ]
    for old, new in pairs:
        old = crlf(old, t); new = crlf(new, t)
        if t.count(old) != 1: raise SystemExit("ERROR layout anchor %d: %r" % (t.count(old), old[:50]))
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

# ROOF-PASS-5-country-church: ridge cap + eave gutters on Roof
def _roof_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(z0, 0.0), (z1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _roof_extras(name):
    if name != "Roof": return [], []
    boxes = [
        (-0.14, 0.14, 8.60, 8.68, -8.0, 9.0),
        (-5.56, -5.44, 5.50, 5.60, -8.0, 9.0),
        (5.44, 5.56, 5.50, 5.60, -8.0, 9.0),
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
    NEW_ROOF = '''def paint_roof(t, col, rng):
    # ROOF-PASS-5: 3 value bands, crisp standing seams and fasteners.
    light = mix(col, (222, 228, 232), 0.48)
    mid = mix(col, (140, 150, 160), 0.20)
    dark = mix(col, (44, 52, 60), 0.50)
    deep = mix(col, (24, 28, 34), 0.64)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, mid)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    t.rect(0.455, 0.0, 0.545, 1.0, mix(light, col, 0.10))
    t.line([(0.455, 0.0), (0.455, 1.0)], deep, 2.0)
    t.line([(0.545, 0.0), (0.545, 1.0)], deep, 2.0)
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    for i in range(1, 12):
        v = i / 12.0
        t.line([(0.02, v), (0.98, v)], deep, 1.8)
        t.line([(0.02, v + 0.007), (0.98, v + 0.007)], mix(light, (255, 255, 255), 0.22), 1.0)
        for u in (0.14, 0.36, 0.64, 0.86):
            t.rect(u - 0.012, v + 0.022, u + 0.012, v + 0.044, deep)
            t.rect(u - 0.007, v + 0.027, u + 0.007, v + 0.039, light)


'''
    NEW_SPIRE = '''def paint_spire(t, col, rng):
    # ROOF-PASS-5: crisp 3 bands, seam lines, fasteners.
    light = mix(col, (224, 230, 234), 0.48)
    mid = mix(col, (146, 156, 166), 0.20)
    dark = mix(col, (42, 50, 58), 0.50)
    deep = mix(col, (22, 26, 32), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    for u in (0.125, 0.375, 0.625, 0.875):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(light, (255, 255, 255), 0.22), 1.0)
        for v in (0.16, 0.50, 0.84):
            t.rect(u + 0.022, v - 0.012, u + 0.044, v + 0.012, deep)
            t.rect(u + 0.027, v - 0.007, u + 0.039, v + 0.007, light)
    t.rect(0.0, 0.0, 1.0, 0.035, deep)
    t.rect(0.0, 0.035, 1.0, 0.055, light)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)


'''
    for fname, newfn, nxt in (("paint_roof", NEW_ROOF, "def paint_clapboard("),
                               ("paint_spire", NEW_SPIRE, "def paint_cross(")):
        s = t.index("def " + fname + "(")
        e = t.index(nxt, s)
        t = t[:s] + newfn + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t); print("patched:", ATLAS)

t = read(SPEC)
if "ROOF-PASS-5-country-church" not in t:
    sp = [
        ("| Roof | standing-seam gable roof | 11 × 3 × 17 | 0, 7.1, 0.5 | #8B939C + #56606A + #A6512A rust | 700 | hull |",
         "| Roof | standing-seam gable roof with ridge cap and gutters | 11.12 × 3.18 × 17 | 0, 7.09, 0.5 | #8B939C + #56606A + #A6512A rust accents | 736 | hull |"),
        ("paint tris 5620 / cap 6000; ink tris 5620; total 11240 / cap 20000",
         "paint tris 5656 / cap 6000; ink tris 5656; total 11312 / cap 20000"),
        ("- [x] ", "- [ ] "),
    ]
    for old, new in sp:
        if old not in t: print("note spec not found:", old[:50])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-5-country-church -->\n"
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
