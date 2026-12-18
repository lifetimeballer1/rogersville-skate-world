"""ROOF region pass for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply5_roof.py

ROOF only:
- Tower_Roof: 12 mm standing seams (ring inset 0.012), ridge cap box, two eave
  gutter/fascia lip boxes; AABB y 5.72..6.50, x 3.34..6.26.
- Trader_Canopy: 12 mm sheet ribs (ring inset 0.012), front/back fascia lips,
  top ridge batten.
- Fresh clean roof tiles: 3 flat value bands, crisp dark seam lines, small
  fastener marks; no hatch strokes, blobs, wear smears or random streaks.
- Adds the shared SHRINK / EXTRAS mechanism (layout.py) + build_geom and
  precheck_layout support; updates every tri-count assert (3136 paint / ink).
Idempotent. Writes nothing outside models/survivor-camp, its spec and docs.
"""
import math
import os
import re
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
MARKER = "# ROOF-PASS-5-survivor-camp"
OLD_TOTAL = 3064
NEW_TOTAL = 3136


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
    pairs = [
        ("R_TOWER_ROOF = [(round(2.6 + 2.8 * i / 11.0, 5), 0.0 if i % 2 == 0 else 0.04) for i in range(12)]\n",
         "R_TOWER_ROOF = [(round(2.6 + 2.8 * i / 11.0, 5), 0.0 if i % 2 == 0 else 0.012) for i in range(12)]\n"),
        ("R_CANOPY = [(round(0.3 + 1.4 * i / 17.0, 5), 0.0 if i % 2 == 0 else 0.035) for i in range(18)]\n",
         "R_CANOPY = [(round(0.3 + 1.4 * i / 17.0, 5), 0.0 if i % 2 == 0 else 0.012) for i in range(18)]\n"),
        ('    ("Tower_Roof", "Paint", (2.8, 0.75, 2.8), (4.8, 6.125, 4.0), "#8B939C", 240, "prism",\n',
         '    ("Tower_Roof", "Paint", (2.92, 0.78, 2.8), (4.8, 6.11, 4.0), "#8B939C", 276, "prism",\n'),
        ('    ("Trader_Canopy", "Paint", (3.0, 0.15, 1.4), (0.0, 2.15, 1.0), "#B59E78", 140, "prism",\n',
         '    ("Trader_Canopy", "Paint", (3.0, 0.15, 1.4), (0.0, 2.15, 1.0), "#B59E78", 176, "prism",\n'),
        ("All 26 parts hull, 0 detail; building class ink 0.030 m; 3064 paint tris.\n",
         "All 26 parts hull, 0 detail; building class ink 0.030 m; 3136 paint tris.\n"),
        ("  Stash_Crate 90 (pent fan k=9). Total 3064 = spec budget.\n",
         "  Stash_Crate 90 (pent fan k=9). Total 3136 (3064 + 36 roof ridge/gutter boxes\n"
         "  + 36 canopy lip/batten boxes).\n"),
        ("    # --------------- SurvivorCamp_Paint (26 parts, 3064 tris; all hull) ---------------\n",
         "    # --------------- SurvivorCamp_Paint (26 parts, 3136 tris; all hull) ---------------\n"),
        ("    assert len(PARTS) == 26 and tot == 3064 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 26 and tot == 3136 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 3064\n",
         "    assert HULL_TRIS == 3136\n"),
        ("TILE_PX = {\n",
         "# region-polish extras (ROOF-PASS-5-survivor-camp): raised boxes inside each part AABB.\n"
         "# SHRINK trims the base prism symmetrically so raised trim can reach the AABB edge.\n"
         "SHRINK = {}\n"
         "EXTRAS = {\n"
         '    "Tower_Roof": [\n'
         "        (4.70, 4.90, 6.44, 6.50, 2.6, 5.4),   # ridge cap\n"
         "        (3.34, 3.46, 5.72, 5.80, 2.6, 5.4),   # left eave gutter lip / fascia\n"
         "        (6.14, 6.26, 5.72, 5.80, 2.6, 5.4),   # right eave gutter lip / fascia\n"
         "    ],\n"
         '    "Trader_Canopy": [\n'
         "        (-1.50, 1.50, 2.075, 2.125, 0.30, 0.36),  # front fascia / gutter lip\n"
         "        (-1.50, 1.50, 2.075, 2.125, 1.64, 1.70),  # back fascia lip\n"
         "        (-1.50, 1.50, 2.200, 2.225, 0.94, 1.06),  # ridge batten\n"
         "    ],\n"
         "}\n"
         "\n"
         "TILE_PX = {\n"),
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
    old_geom = '''def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        return gen_prism(prm, pos, size)
    raise RuntimeError("unknown kind " + kind)
'''
    new_geom = '''def _extra_box(b):
    # ROOF-PASS-5-survivor-camp: axis-z box in spec coords (x0,x1,y0,y1,z0,z1)
    x0, x1, y0, y1, z0, z1 = b
    bp = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(z0, 0.0), (z1, 0.0)])
    return gen_prism(bp, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        sh = L.SHRINK.get(name)
        if sh:
            size = (size[0] - sh[0], size[1] - sh[1], size[2] - sh[2])
        vs, fs = gen_prism(prm, pos, size)
        for b in L.EXTRAS.get(name, ()):
            bv, bf = _extra_box(b)
            off = len(vs)
            vs = list(vs) + list(bv)
            fs = list(fs) + [tuple(off + i for i in face) for face in bf]
        return vs, fs
    raise RuntimeError("unknown kind " + kind)
'''
    if crlf(old_geom, t) not in t:
        raise SystemExit("ERROR build_geom anchor")
    t = t.replace(crlf(old_geom, t), crlf(new_geom, t), 1)
    pairs = [
        ("# 26 parts (26 hull, 0 detail), 3064 paint + 3064 ink tris, 2 draws,\n",
         "# 26 parts (26 hull, 0 detail), 3136 paint + 3136 ink tris, 2 draws,\n"),
        ("        assert src_tris == 3064, src_tris\n",
         "        assert src_tris == 3136, src_tris\n"),
        ('        root["source_tris"] = 3064\n',
         '        root["source_tris"] = 3136\n'),
        ("        assert paint_tris == 3064, paint_tris\n",
         "        assert paint_tris == 3136, paint_tris\n"),
    ]
    for old, new in pairs:
        t = replace_once(t, old, new)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- precheck_layout.py
t = read(PRECHECK)
if MARKER in t:
    print("skip (already fixed):", PRECHECK)
else:
    old_head = '''bad = 0
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = gen_prism(prm, pos, size)
'''
    new_head = '''def build_geom(name, size, pos, prm):
    sh = getattr(L, "SHRINK", {}).get(name)
    if sh:
        size = (size[0] - sh[0], size[1] - sh[1], size[2] - sh[2])
    vs, fs = gen_prism(prm, pos, size)
    vs = list(vs); fs = list(fs)
    for b in getattr(L, "EXTRAS", {}).get(name, ()):
        bp = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(b[4], 0.0), (b[5], 0.0)])
        bpos = ((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, (b[4] + b[5]) * 0.5)
        bsz = (b[1] - b[0], b[3] - b[2], b[5] - b[4])
        bv, bf = gen_prism(bp, bpos, bsz)
        off = len(vs); vs.extend(bv)
        fs.extend([tuple(off + i for i in face) for face in bf])
    return vs, fs


bad = 0
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = build_geom(name, size, pos, prm)
'''
    if crlf(old_head, t) not in t:
        raise SystemExit("ERROR precheck loop anchor")
    t = t.replace(crlf(old_head, t), crlf(new_head, t), 1)
    old_b = ('allx = [x[0] for p in L.PARTS for x in gen_prism(p[7], p[3], p[2])[0]]\n'
             'ally = [x[1] for p in L.PARTS for x in gen_prism(p[7], p[3], p[2])[0]]\n'
             'allz = [x[2] for p in L.PARTS for x in gen_prism(p[7], p[3], p[2])[0]]\n')
    new_b = ('allx = [x[0] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]\n'
             'ally = [x[1] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]\n'
             'allz = [x[2] for p in L.PARTS for x in build_geom(p[0], p[2], p[3], p[7])[0]]\n')
    t = replace_once(t, old_b, new_b)
    t = MARKER + "\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# precheck mirror: axis-y rings follow pos y (same as build script fixpass1)
t = read(PRECHECK)
if "precheck-yoff-survivor-camp" not in t:
    t = replace_once(t, "                verts.append((cx + u, t, cz + v))\n",
                     "                verts.append((cx + u, t + (cy - 0.5 * (rings[0][0] + rings[-1][0])), cz + v))\n")
    t = "# precheck-yoff-survivor-camp\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# --------------------------------------------------------------- paint_atlas.py
t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    NEW_ROOF = '''def paint_tower_roof(t, col, rng):
    # ROOF-PASS-5: 3 flat value bands, crisp 12 mm seam lines, fasteners. No hatch/blob/wear.
    light = mix(col, (216, 226, 234), 0.46)
    mid = mix(col, (140, 150, 160), 0.20)
    dark = mix(col, (64, 74, 84), 0.45)
    deep = mix(col, (38, 46, 56), 0.60)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.04), (u, 0.96)], deep, 1.9)
        t.line([(u + 0.012, 0.04), (u + 0.012, 0.96)], mix(light, (255, 255, 255), 0.22), 1.0)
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
    t = t[:s] + NEW_ROOF + t[e:]

    NEW_CANOPY = '''def paint_canopy(t, col, rng):
    # ROOF-PASS-5: ribbed sheet canopy, 3 flat value bands, crisp ribs + fasteners.
    light = mix(col, (240, 224, 192), 0.42)
    mid = mix(col, SAND_D, 0.22)
    dark = mix(col, SAND_D, 0.58)
    deep = mix(col, (48, 38, 26), 0.66)
    pat = OLIVE
    pat_l = mix(OLIVE, OLIVE_L, 0.50)
    pat_d = mix(OLIVE, OLIVE_D, 0.60)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    for k in range(1, 8):
        v = k / 8.0
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(light, (255, 250, 236), 0.25), 1.0)
        for u in (0.10, 0.50, 0.90):
            t.rect(u - 0.012, v + 0.022, u + 0.012, v + 0.044, deep)
            t.rect(u - 0.006, v + 0.027, u + 0.006, v + 0.039, light)
    u0, v0, u1, v1 = 0.32, 0.26, 0.62, 0.74
    t.rect(u0 + 0.008, v0 + 0.010, u1 + 0.008, v1 + 0.010, deep)
    t.rect(u0, v0, u1, v1, pat)
    h = v1 - v0
    t.rect(u0, v0, u1, v0 + h * 0.28, pat_l)
    t.rect(u0, v1 - h * 0.22, u1, v1, pat_d)
    t.line([(u0, v0), (u1, v0)], deep, 1.6)
    t.line([(u0, v1), (u1, v1)], deep, 1.6)
    t.line([(u0, v0), (u0, v1)], deep, 1.6)
    t.line([(u1, v0), (u1, v1)], deep, 1.6)
    for (cu, cv) in ((u0 + 0.035, v0 + 0.04), (u1 - 0.035, v0 + 0.04),
                     (u0 + 0.035, v1 - 0.04), (u1 - 0.035, v1 - 0.04)):
        t.rect(cu - 0.012, cv - 0.016, cu + 0.012, cv + 0.016, deep)
        t.rect(cu - 0.006, cv - 0.008, cu + 0.006, cv + 0.008, pat_l)
    t.rect(0.0, 0.0, 1.0, 0.045, light)
    t.rect(0.0, 0.045, 1.0, 0.065, deep)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)
    for k in range(1, 6):
        u = k / 6.0
        for vv in (0.028, 0.975):
            t.rect(u - 0.016, vv - 0.014, u + 0.016, vv + 0.014, deep)
            t.rect(u - 0.008, vv - 0.007, u + 0.008, vv + 0.007, light)


'''
    s = t.index("def paint_canopy(")
    e = t.index("def paint_trader_post(", s)
    t = t[:s] + NEW_CANOPY + t[e:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "ROOF-PASS-5-survivor-camp" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Tower_Roof | pitched tin roof | 2.8 × 0.75 × 2.8 | 4.8, 6.125, 4 | #8B939C + #A6512A rust | 240 | hull |",
         "| Tower_Roof | pitched tin roof, 12 mm seams, ridge cap, gutter/fascia lips | 2.92 × 0.78 × 2.8 | 4.8, 6.11, 4 | #8B939C + clean bands | 276 | hull |"),
        ("| Trader_Canopy | tarp stall canopy | 3 × 0.15 × 1.4 | 0, 2.15, 1 | #B59E78 + #6E7048 patch | 140 | hull |",
         "| Trader_Canopy | ribbed sheet canopy, fascia lips, ridge batten | 3 × 0.15 × 1.4 | 0, 2.15, 1 | #B59E78 + #6E7048 patch | 176 | hull |"),
        ("- [ ] Budget: paint tris 3064 / cap 6000; ink tris 3064; total 6128 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 3136 / cap 6000; ink tris 3136; total 6272 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-5-survivor-camp -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "ROOF-PASS-5-survivor-camp" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 3,064 tris (cap 6,000), ink 3,064 tris, total 6,128 (cap 20,000)"
    new_n = "paint 3,136 tris (cap 6,000), ink 3,136 tris, total 6,272 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish ROOF (ROOF-PASS-5-survivor-camp):** Tower_Roof 12 mm standing seams + ridge cap + eave gutter/fascia lips (276 tris); Trader_Canopy 12 mm sheet ribs + front/back fascia lips + ridge batten (176 tris); both roof tiles repainted clean (3 flat value bands, crisp seam lines, fasteners; no hatch/blob/wear); tri counts updated to 3,136 paint / 3,136 ink / 6,272 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "roof-pass-5-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish ROOF: Tower_Roof 12 mm seams + ridge cap + eave gutter/fascia lips (276 tris), "
            "Trader_Canopy 12 mm sheet ribs + fascia lips + ridge batten (176 tris), clean 3-band roof tiles, "
            "tri asserts/spec/README updated to 3136 paint / 3136 ink / 6272 total (branch model/survivor-camp). "
            "<!-- roof-pass-5-survivor-camp-coord -->\n")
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
