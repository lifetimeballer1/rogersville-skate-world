"""DOORS AND WINDOWS region pass for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply6_doors_windows.py

DOORS and WINDOWS only:
- Gate_Leaf: base plank prism trimmed 30 mm in z; raised full-depth frame
  stiles, top rail (lintel), bottom rail (sill) and latch plate box (5 boxes
  = +60 tris, 240 total) so the plank leaf reads recessed inside the frame.
  15 mm plank seams (ring inset 0.015).
- Tower_Cabin: base prism trimmed 30 mm on x/z; 4 corner boards, recessed
  front window casing (sill, lintel, jambs) and -x side door casing (jambs,
  lintel, threshold): 12 boxes = +144 tris, 404 total. 25 mm slat bands.
- Clean tiles for both: 3 flat value bands, crisp seam lines, small fastener
  marks; no hatch/blob/wear/grain/cracks.
- Tri counts updated everywhere to 3340 paint / 3340 ink / 6680 total.
Idempotent.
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
MARKER = "# DOORS-PASS-6-survivor-camp"
OLD_TOTAL = 3136
NEW_TOTAL = 3340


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
    t = replace_once(
        t,
        "SHRINK = {}\n",
        'SHRINK = {"Gate_Leaf": (0.0, 0.0, 0.03), "Tower_Cabin": (0.06, 0.0, 0.06)}\n')
    t = replace_once(
        t,
        '    "Tower_Roof": [\n',
        '    "Gate_Leaf": [\n'
        "        (-1.40, -1.30, 0.10, 1.80, -5.87, -5.73),  # left frame stile\n"
        "        (1.30, 1.40, 0.10, 1.80, -5.87, -5.73),    # right frame stile\n"
        "        (-1.30, 1.30, 1.70, 1.80, -5.87, -5.84),   # lintel / top rail\n"
        "        (-1.30, 1.30, 0.10, 0.20, -5.87, -5.84),   # sill / bottom rail\n"
        "        (0.55, 0.75, 0.86, 1.04, -5.87, -5.84),    # latch plate\n"
        "    ],\n"
        '    "Tower_Cabin": [\n'
        "        (3.70, 3.79, 4.35, 5.75, 2.90, 2.99),   # corner board\n"
        "        (5.81, 5.90, 4.35, 5.75, 2.90, 2.99),   # corner board\n"
        "        (3.70, 3.79, 4.35, 5.75, 5.01, 5.10),   # corner board\n"
        "        (5.81, 5.90, 4.35, 5.75, 5.01, 5.10),   # corner board\n"
        "        (4.10, 5.50, 4.55, 4.62, 2.90, 2.97),   # window sill\n"
        "        (4.10, 5.50, 5.18, 5.25, 2.90, 2.97),   # window lintel\n"
        "        (4.15, 4.25, 4.62, 5.18, 2.90, 2.95),   # window jamb L\n"
        "        (5.35, 5.45, 4.62, 5.18, 2.90, 2.95),   # window jamb R\n"
        "        (3.70, 3.75, 4.35, 5.10, 3.75, 3.83),   # door jamb L\n"
        "        (3.70, 3.75, 4.35, 5.10, 4.27, 4.35),   # door jamb R\n"
        "        (3.70, 3.75, 5.04, 5.10, 3.75, 4.35),   # door lintel\n"
        "        (3.70, 3.78, 4.35, 4.41, 3.75, 4.35),   # door threshold / sill\n"
        "    ],\n"
        '    "Tower_Roof": [\n')
    pairs = [
        ("R_GATE_LEAF = [(round(-1.4 + 2.8 * i / 22.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(23)]\n",
         "R_GATE_LEAF = [(round(-1.4 + 2.8 * i / 22.0, 5), 0.0 if i % 2 == 0 else 0.015) for i in range(23)]\n"),
        ("R_TOWER_CABIN = [(round(4.35 + 1.4 * i / 32.0, 5), 0.0 if i % 2 == 0 else 0.06) for i in range(33)]\n",
         "R_TOWER_CABIN = [(round(4.35 + 1.4 * i / 32.0, 5), 0.0 if i % 2 == 0 else 0.025) for i in range(33)]\n"),
        ('    ("Gate_Leaf", "Paint", (2.8, 1.7, 0.14), (0.0, 0.95, -5.8), "#6A5040", 180, "prism",\n',
         '    ("Gate_Leaf", "Paint", (2.8, 1.7, 0.14), (0.0, 0.95, -5.8), "#6A5040", 240, "prism",\n'),
        ('    ("Tower_Cabin", "Paint", (2.2, 1.4, 2.2), (4.8, 5.05, 4.0), "#6A5040", 260, "prism",\n',
         '    ("Tower_Cabin", "Paint", (2.2, 1.4, 2.2), (4.8, 5.05, 4.0), "#6A5040", 404, "prism",\n'),
        ("All 26 parts hull, 0 detail; building class ink 0.030 m; 3136 paint tris.\n",
         "All 26 parts hull, 0 detail; building class ink 0.030 m; 3340 paint tris.\n"),
        ("  Stash_Crate 90 (pent fan k=9). Total 3136 (3064 + 36 roof ridge/gutter boxes\n"
         "  + 36 canopy lip/batten boxes).\n",
         "  Stash_Crate 90 (pent fan k=9). Total 3340 (3064 + 72 roof boxes\n"
         "  + 60 Gate_Leaf frame boxes + 144 Tower_Cabin corner/casing boxes).\n"),
        ("    # --------------- SurvivorCamp_Paint (26 parts, 3136 tris; all hull) ---------------\n",
         "    # --------------- SurvivorCamp_Paint (26 parts, 3340 tris; all hull) ---------------\n"),
        ("    assert len(PARTS) == 26 and tot == 3136 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 26 and tot == 3340 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 3136\n",
         "    assert HULL_TRIS == 3340\n"),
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
        ("# 26 parts (26 hull, 0 detail), 3136 paint + 3136 ink tris, 2 draws,\n",
         "# 26 parts (26 hull, 0 detail), 3340 paint + 3340 ink tris, 2 draws,\n"),
        ("        assert src_tris == 3136, src_tris\n",
         "        assert src_tris == 3340, src_tris\n"),
        ('        root["source_tris"] = 3136\n',
         '        root["source_tris"] = 3340\n'),
        ("        assert paint_tris == 3136, paint_tris\n",
         "        assert paint_tris == 3340, paint_tris\n"),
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
    NEW_LEAF = '''def paint_gate_leaf(t, col, rng):
    # DOORS-PASS-6: 3 flat value bands, crisp plank seams + frame lines, fasteners.
    light = mix(col, (206, 170, 132), 0.42)
    mid = mix(col, (120, 92, 72), 0.18)
    dark = mix(col, (44, 32, 24), 0.40)
    deep = mix(col, (24, 18, 14), 0.58)
    st = mix(STEEL, (120, 130, 138), 0.35)
    st_l = mix(STEEL, (224, 232, 238), 0.42)
    st_d = mix(STEEL, SLATE, 0.50)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    nb = 7
    for k in range(nb + 1):
        u = k / float(nb)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.9)
        if k < nb:
            t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.34), 1.0)
    t.poly([(0.08, 0.82), (0.15, 0.88), (0.92, 0.20), (0.85, 0.14)], mix(WOOD_L, col, 0.25))
    t.poly([(0.08, 0.82), (0.15, 0.88), (0.54, 0.51), (0.47, 0.45)], mix(WOOD_L, col, 0.08))
    t.line([(0.08, 0.82), (0.85, 0.14)], deep, 1.7)
    t.line([(0.15, 0.88), (0.92, 0.20)], deep, 1.7)
    su0, sv0, su1, sv1 = 0.58, 0.50, 0.94, 0.88
    t.rect(su0, sv0, su1, sv1, st)
    t.rect(su0, sv0, su1, sv0 + (sv1 - sv0) * 0.30, mix(st, (226, 234, 240), 0.40))
    t.rect(su0, sv1 - (sv1 - sv0) * 0.24, su1, sv1, st_d)
    for k in range(1, 6):
        uu = su0 + (su1 - su0) * k / 6.0
        t.line([(uu, sv0), (uu, sv1)], st_d, 1.3)
        t.line([(uu + 0.008, sv0), (uu + 0.008, sv1)], st_l, 0.9)
    for vv in (0.20, 0.74):
        t.rect(0.0, vv, 0.15, vv + 0.07, st_d)
        t.rect(0.0, vv, 0.15, vv + 0.022, st_l)
        t.line([(0.15, vv), (0.15, vv + 0.07)], deep, 1.5)
        t.rect(0.045, vv + 0.022, 0.075, vv + 0.048, deep)
        t.rect(0.105, vv + 0.022, 0.135, vv + 0.048, deep)
    t.rect(0.84, 0.44, 0.93, 0.56, st_d)
    t.rect(0.84, 0.44, 0.93, 0.468, st_l)
    t.rect(0.870, 0.485, 0.900, 0.520, deep)
    t.rect(0.0, 0.0, 1.0, 0.085, light)
    t.line([(0.0, 0.085), (1.0, 0.085)], deep, 1.8)
    t.rect(0.0, 0.925, 1.0, 1.0, dark)
    t.line([(0.0, 0.925), (1.0, 0.925)], deep, 1.8)
    t.rect(0.0, 0.0, 0.075, 1.0, mix(col, dark, 0.30))
    t.line([(0.075, 0.0), (0.075, 1.0)], deep, 1.6)
    t.rect(0.925, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.925, 0.0), (0.925, 1.0)], deep, 1.6)
    for v in (0.14, 0.42, 0.70, 0.88):
        for u in (0.045, 0.955):
            t.rect(u - 0.012, v - 0.014, u + 0.012, v + 0.014, deep)
            t.rect(u - 0.006, v - 0.007, u + 0.006, v + 0.007, st_l)


'''
    NEW_CABIN = '''def paint_tower_cabin(t, col, rng):
    # DOORS-PASS-6: 3 flat value bands, crisp slat/board seams, tarp patch, fasteners.
    light = mix(col, (208, 172, 134), 0.42)
    mid = mix(col, (120, 92, 72), 0.18)
    dark = mix(col, (44, 32, 24), 0.40)
    deep = mix(col, (24, 18, 14), 0.58)
    tp = SAND
    tp_l = mix(SAND, (240, 224, 192), 0.42)
    tp_d = mix(SAND, SAND_D, 0.55)
    tp_deep = mix(SAND_D, (48, 38, 28), 0.55)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    nb = 6
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.30), 1.0)
    for r in range(1, 4):
        v = r / 4.0
        t.rect(0.0, v - 0.045, 1.0, v - 0.030, deep)
        t.rect(0.0, v - 0.030, 1.0, v + 0.020, mix(col, dark, 0.35))
        t.line([(0.0, v + 0.020), (1.0, v + 0.020)], deep, 1.6)
        t.line([(0.0, v - 0.030), (1.0, v - 0.030)], mix(col, light, 0.40), 1.0)
    u0, v0, u1, v1 = 0.56, 0.06, 0.92, 0.40
    t.rect(u0, v0, u1, v1, tp)
    h = v1 - v0
    t.rect(u0, v0, u1, v0 + h * 0.30, tp_l)
    t.rect(u0, v1 - h * 0.24, u1, v1, tp_d)
    t.line([(u0, v0), (u1, v0)], tp_deep, 1.6)
    t.line([(u0, v1), (u1, v1)], tp_deep, 1.6)
    t.line([(u0, v0), (u0, v1)], tp_deep, 1.6)
    t.line([(u1, v0), (u1, v1)], tp_deep, 1.6)
    for (cu, cv) in ((u0 + 0.03, v0 + 0.035), (u1 - 0.03, v0 + 0.035),
                     (u0 + 0.03, v1 - 0.035), (u1 - 0.03, v1 - 0.035)):
        t.rect(cu - 0.012, cv - 0.016, cu + 0.012, cv + 0.016, tp_deep)
        t.rect(cu - 0.006, cv - 0.008, cu + 0.006, cv + 0.008, tp_l)
    t.rect(0.0, 0.0, 0.065, 1.0, mix(col, dark, 0.30))
    t.line([(0.065, 0.0), (0.065, 1.0)], deep, 1.6)
    t.rect(0.935, 0.0, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.935, 0.0), (0.935, 1.0)], deep, 1.6)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, dark)
    for vv in (0.14, 0.38, 0.62, 0.86):
        for uu in (0.032, 0.968):
            t.rect(uu - 0.014, vv - 0.018, uu + 0.014, vv + 0.018, deep)
            t.rect(uu - 0.007, vv - 0.009, uu + 0.007, vv + 0.009, mix(STEEL, (226, 234, 240), 0.42))


'''
    s = t.index("def paint_gate_leaf(")
    e = t.index("def paint_crossbar(", s)
    t = t[:s] + NEW_LEAF + t[e:]
    s = t.index("def paint_tower_cabin(")
    e = t.index("def paint_tower_roof(", s)
    t = t[:s] + NEW_CABIN + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "DOORS-PASS-6-survivor-camp" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Gate_Leaf | plank + tin gate leaf | 2.8 × 1.7 × 0.14 | 0, 0.95, -5.8 | #6A5040 + #7E8890 + #A6512A | 180 | hull |",
         "| Gate_Leaf | recessed plank gate door, raised frame stiles/rails, latch plate | 2.8 × 1.7 × 0.14 | 0, 0.95, -5.8 | #6A5040 + #7E8890 + #A6512A | 240 | hull |"),
        ("| Tower_Cabin | open lookout box with rail gaps | 2.2 × 1.4 × 2.2 | 4.8, 5.05, 4 | #6A5040 + #B59E78 tarp | 260 | hull |",
         "| Tower_Cabin | lookout cabin, corner boards, recessed window + door casings | 2.2 × 1.4 × 2.2 | 4.8, 5.05, 4 | #6A5040 + #B59E78 tarp | 404 | hull |"),
        ("- [ ] Budget: paint tris 3136 / cap 6000; ink tris 3136; total 6272 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 3340 / cap 6000; ink tris 3340; total 6680 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-6-survivor-camp -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "DOORS-PASS-6-survivor-camp" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 3,136 tris (cap 6,000), ink 3,136 tris, total 6,272 (cap 20,000)"
    new_n = "paint 3,340 tris (cap 6,000), ink 3,340 tris, total 6,680 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish DOORS and windows (DOORS-PASS-6-survivor-camp):** Gate_Leaf recessed 30 mm inside a raised frame (stiles, lintel, sill, latch plate; 240 tris, 15 mm plank seams); Tower_Cabin trimmed 30 mm with 4 corner boards, recessed front window casing (sill, lintel, jambs) and side door casing (jambs, lintel, threshold; 404 tris); both tiles repainted clean (3 flat value bands, crisp seams, fasteners; no hatch/blob/wear); tri counts 3,340 paint / 3,340 ink / 6,680 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "doors-pass-6-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish DOORS and windows: Gate_Leaf raised frame stiles/lintel/sill/latch (240 tris), "
            "Tower_Cabin corner boards + recessed window and door casings (404 tris), clean 3-band tiles, "
            "tri asserts/spec/README updated to 3340 paint / 3340 ink / 6680 total (branch model/survivor-camp). "
            "<!-- doors-pass-6-survivor-camp-coord -->\n")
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
