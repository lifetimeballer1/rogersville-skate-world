"""ROOF region pass for sports-complex-the-diamond (branch model/sports-complex-the-diamond).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/sports-complex-the-diamond/apply5_roof.py

ROOF only:
- Bleacher_Canopy and both Dugout roofs get denser 12 mm standing seams
  (33 and 41 prism rings) instead of 25 mm ribs.
- Adds real ridge caps and eave fascia/gutter lips as boxes on those 3 roof
  parts (extras appended in build_geom via layout.roof_trim_extras).
- paint_corrugated rewritten: 3 crisp value bands, crisp dark seam lines,
  fastener marks, no soft hatch/noise smears or gradient patches.
Updates layout PARTS, spec rows and budget; regenerates the atlas and checks
luma min >= 40. Idempotent.
"""
import os
import subprocess
import sys

LAYOUT = os.path.join("models", "sports-complex-the-diamond", "build", "layout.py")
BUILD = os.path.join("models", "sports-complex-the-diamond", "build",
                     "build_sports_complex_the_diamond.py")
ATLAS = os.path.join("models", "sports-complex-the-diamond", "build", "paint_atlas.py")
PNG = os.path.join("models", "sports-complex-the-diamond", "sports-complex-the-diamond-paint.png")
SPEC = os.path.join("models", "specs", "sports-complex-the-diamond.md")
MARKER = "# ROOF-PASS-5-sports-complex-the-diamond"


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


LAYOUT_PAIRS = [
    ("R_BCANOPY = alt(-6.2, 6.2, 17, 0.025)\n",
     "R_BCANOPY = alt(-6.2, 6.2, 33, 0.012)\n"),
    ("R_DROOF = alt(-1.5, 3.5, 25, 0.025)\n",
     "R_DROOF = alt(-1.5, 3.5, 41, 0.012)\n"),
    ('                    ("BCANOPY", R_BCANOPY, 17), ("BPOST2", R_BPOST2, 5), ("DWALL", R_DWALL, 20),\n',
     '                    ("BCANOPY", R_BCANOPY, 33), ("BPOST2", R_BPOST2, 5), ("DWALL", R_DWALL, 20),\n'),
    ('                    ("DROOF", R_DROOF, 25), ("DPOST", R_DPOST, 5), ("DBENCH", R_DBENCH, 13),\n',
     '                    ("DROOF", R_DROOF, 41), ("DPOST", R_DPOST, 5), ("DBENCH", R_DBENCH, 13),\n'),
    ('    ("Bleacher_Canopy", "Paint", (12.4, 0.2, 3.6), (0.0, 3.4, -14.2), "#8B939C", 170, "prism",\n',
     '    ("Bleacher_Canopy", "Paint", (12.4, 0.33, 3.72), (0.0, 3.365, -14.2), "#8B939C", 390, "prism",\n'),
    ('    ("Dugout_L_Roof", "Paint", (2.4, 0.2, 5.0), (-15.8, 2.5, 1.0), "#8B939C", 200, "prism",\n',
     '    ("Dugout_L_Roof", "Paint", (2.52, 0.29, 5.0), (-15.8, 2.485, 1.0), "#8B939C", 388, "prism",\n'),
    ('    ("Dugout_R_Roof", "Paint", (2.4, 0.2, 5.0), (15.8, 2.5, 1.0), "#8B939C", 200, "prism",\n',
     '    ("Dugout_R_Roof", "Paint", (2.52, 0.29, 5.0), (15.8, 2.485, 1.0), "#8B939C", 388, "prism",\n'),
]
EXTRA_HELPER = '''

# ROOF-PASS-5-sports-complex-the-diamond: ridge caps + eave fascia/gutter lips
def _roof_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="x", prof="rect", c=0.0, cap="flat",
             rings=[(x0, 0.0), (x1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def roof_trim_extras(name):
    boxes = []
    if name == "Bleacher_Canopy":
        boxes = [
            (-6.2, 6.2, 3.50, 3.53, -14.32, -14.08),   # ridge cap
            (-6.2, 6.2, 3.30, 3.40, -16.06, -15.96),   # gutter L
            (-6.2, 6.2, 3.30, 3.40, -12.44, -12.34),   # gutter R
            (-6.2, 6.2, 3.20, 3.30, -16.04, -15.96),   # fascia L
            (-6.2, 6.2, 3.20, 3.30, -12.44, -12.36),   # fascia R
        ]
    elif name in ("Dugout_L_Roof", "Dugout_R_Roof"):
        cx = -15.8 if name == "Dugout_L_Roof" else 15.8
        boxes = [
            (cx - 0.12, cx + 0.12, 2.60, 2.63, -1.5, 3.5),       # ridge cap
            (cx - 1.26, cx - 1.18, 2.34, 2.44, -1.5, 3.5),       # gutter outer
            (cx + 1.18, cx + 1.26, 2.34, 2.44, -1.5, 3.5),       # gutter outer
            (cx - 1.24, cx - 1.18, 2.26, 2.34, -1.5, 3.5),       # fascia
            (cx + 1.18, cx + 1.24, 2.26, 2.34, -1.5, 3.5),       # fascia
        ]
    if not boxes:
        return [], []
    vs, fs = [], []
    for b in boxes:
        v, f = _roof_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    for old, new in LAYOUT_PAIRS:
        old = crlf(old, t); new = crlf(new, t)
        if t.count(old) != 1:
            raise SystemExit("ERROR: layout anchor count %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    anchor = "PART_BY_NAME = {p[0]: p for p in PARTS}\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR: PART_BY_NAME anchor missing")
    t = t.replace(crlf(anchor, t), crlf(anchor + EXTRA_HELPER, t), 1)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

BUILD_OLD = '''    if kind == "prism":
        return L.gen_prism(prm, pos, size)
'''
BUILD_NEW = '''    if kind == "prism":
        vs, fs = L.gen_prism(prm, pos, size)
        ev, ef = L.roof_trim_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    if crlf(BUILD_OLD, t) not in t:
        raise SystemExit("ERROR: build_geom anchor not found")
    t = t.replace(crlf(BUILD_OLD, t), crlf(BUILD_NEW, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

OLD_PAINT = '''def paint_corrugated(t, col, rng, ribs=14):
    light = mix(STEEL, (226, 230, 234), 0.40)
    dark = mix(IRON, (22, 26, 30), 0.35)
    t.fill(jit(col, rng, 4))
    for k in range(ribs):
        u0 = k / float(ribs); u1 = (k + 1) / float(ribs)
        c = mix(col, light, 0.42) if k % 2 == 0 else mix(col, dark, 0.30)
        t.rect(u0, 0.0, u1, 1.0, jit(c, rng, 3))
        t.line([(u0, 0.0), (u0, 1.0)], dark, 1.2)
        t.line([(u0 + 0.006, 0.0), (u0 + 0.006, 1.0)], mix(light, (255, 255, 255), 0.20), 0.8)
    t.poly([(0, 0), (1, 0), (1, 0.16), (0, 0.20)], mix(col, light, 0.30))
    t.poly([(0, 0.78), (1, 0.72), (1, 1), (0, 1)], mix(col, dark, 0.40))
    for _ in range(12):
        u = rng.uniform(0.04, 0.96); v = rng.uniform(0.05, 0.55); ln = rng.uniform(0.12, 0.34)
        t.line([(u, v), (u + rng.uniform(-0.015, 0.015), v + ln)],
               mix(RUST, col, rng.uniform(0.10, 0.40)), rng.uniform(1.6, 2.8))
        t.ell(u, v, 0.014, 0.020, mix(RUST, IRON, 0.25))
    t.hatch(0.03, 0.74, 0.97, 0.97, dark, 12, 0.09, -0.7, 1.25)
    t.hatch(0.03, 0.05, 0.97, 0.24, mix(light, (255, 255, 255), 0.20), 6, 0.08, -0.55, 1.05)
    t.wear(light, 4, 1.4)
'''
NEW_PAINT = '''def paint_corrugated(t, col, rng, ribs=14):
    # ROOF-PASS-5: crisp 3 value bands, standing seam lines and fastener marks.
    light = mix(col, (226, 230, 234), 0.50)
    mid = mix(col, (150, 156, 162), 0.18)
    dark = mix(col, (34, 40, 46), 0.48)
    edge = mix(col, (18, 22, 26), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    for k in range(ribs):
        u0 = k / float(ribs); u1 = (k + 1) / float(ribs)
        t.rect(u0, 0.0, u1, 0.34, mix(light, col, 0.12) if k % 2 else light)
        t.rect(u0, 0.34, u1, 0.68, mix(mid, col, 0.10) if k % 2 else mid)
        t.rect(u0, 0.68, u1, 1.0, mix(dark, col, 0.10) if k % 2 else dark)
        t.line([(u0, 0.0), (u0, 1.0)], edge, 1.6)
        t.line([(u0 + 0.007, 0.0), (u0 + 0.007, 1.0)], mix(light, (255, 255, 255), 0.25), 1.0)
        for v in (0.22, 0.56, 0.84):
            t.ell(u0 + 0.035, v, 0.010, 0.012, edge)
            t.ell(u0 + 0.035, v, 0.005, 0.006, light)
    # crisp ridge and eave edge bands
    t.rect(0.0, 0.0, 1.0, 0.035, edge)
    t.rect(0.0, 0.035, 1.0, 0.055, light)
    t.rect(0.0, 0.955, 1.0, 1.0, edge)
'''
t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    if crlf(OLD_PAINT, t) not in t:
        raise SystemExit("ERROR: paint_corrugated anchor not found")
    t = t.replace(crlf(OLD_PAINT, t), crlf(NEW_PAINT, t), 1)
    t = t.replace("    paint_corrugated(t, col, rng, ribs=10)", "    paint_corrugated(t, col, rng, ribs=20)")
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# spec rows + budget
t = read(SPEC)
if "ROOF-PASS-5-sports-complex-the-diamond" not in t:
    sp = [
        ("| Bleacher_Canopy | corrugated bleacher canopy roof | 12.4 × 0.2 × 3.6 | 0, 3.4, -14.2 | #8B939C + #56606A + #A6512A rust streaks | 170 | hull |",
         "| Bleacher_Canopy | standing-seam bleacher canopy roof with ridge cap and gutter | 12.4 × 0.33 × 3.72 | 0, 3.365, -14.2 | #8B939C + #56606A + #A6512A rust accents | 390 | hull |"),
        ("| Dugout_L_Roof | dugout flat roof | 2.4 × 0.2 × 5 | -15.8, 2.5, 1 | #8B939C + #56606A + #A6512A rust | 200 | hull |",
         "| Dugout_L_Roof | standing-seam dugout roof with ridge cap and gutter | 2.52 × 0.29 × 5 | -15.8, 2.485, 1 | #8B939C + #56606A + #A6512A rust accents | 388 | hull |"),
        ("| Dugout_R_Roof | dugout flat roof | 2.4 × 0.2 × 5 | 15.8, 2.5, 1 | #8B939C + #56606A + #A6512A rust | 200 | hull |",
         "| Dugout_R_Roof | standing-seam dugout roof with ridge cap and gutter | 2.52 × 0.29 × 5 | 15.8, 2.485, 1 | #8B939C + #56606A + #A6512A rust accents | 388 | hull |"),
        ("paint tris 5226 / cap 6000; ink tris 5226; total 10452 / cap 20000",
         "paint tris 5822 / cap 6000; ink tris 5822; total 11644 / cap 20000"),
    ]
    for old, new in sp:
        if old not in t:
            print("note: spec text not found:", old[:50])
            continue
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-5-sports-complex-the-diamond -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

print("running paint_atlas.py ...")
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR: paint_atlas.py failed")

# verify geometry tri counts without Blender
import importlib.util
spec_l = importlib.util.spec_from_file_location("lay_roof", LAYOUT)
L = importlib.util.module_from_spec(spec_l); spec_l.loader.exec_module(L)
for nm in ("Bleacher_Canopy", "Dugout_L_Roof", "Dugout_R_Roof"):
    p = L.PART_BY_NAME[nm]
    vs, fs = L.gen_prism(p[7], p[3], p[2])
    ev, ef = L.roof_trim_extras(nm)
    tris = sum(len(f) - 2 for f in fs) + sum(len(f) - 2 for f in ef)
    print(nm, "tris", tris, "expected", p[5])
    if tris != p[5]:
        raise SystemExit("ERROR: %s tris %d != %d" % (nm, tris, p[5]))
print("total paint tris", sum(p[5] for p in L.PARTS))

from PIL import Image
im = Image.open(PNG).convert("RGB")
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR: atlas min luma %.2f < 40" % mn)
print("done")
