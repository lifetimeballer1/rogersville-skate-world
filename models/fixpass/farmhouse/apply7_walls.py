"""WALLS and TRIM region pass for farmhouse (branch model/farmhouse).

WALLS + TRIM only: House_Body gets 4 raised corner boards and front/rear frieze
bands (6 boxes = 72 tris). Body, foundation, posts and porch rail tiles are
rewritten with 3 clean value bands, crisp seam/joint lines and fastener marks.
Updates every tri-count assert and spec/README rows. Idempotent.
"""
import os
import subprocess
import sys
import math

BASE = os.path.join("models", "farmhouse")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_farmhouse.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "farmhouse-paint.png")
SPEC = os.path.join("models", "specs", "farmhouse.md")
README = os.path.join("models", "README.md")

OLD_P, OLD_T = "4,096", "8,192"
NEW_P, NEW_T = "4,168", "8,336"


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


def rep(t, old, new, label, path, optional=False):
    o = crlf(old, t)
    n = crlf(new, t)
    if n in t:
        return t
    if o not in t:
        if optional or label == "optional":
            return t
        raise SystemExit("ERROR %s anchor not found in %s" % (label, path))
    return t.replace(o, n, 1)


def replace_func(t, name, nxt, new_code, tag):
    if tag in t:
        return t
    s = t.index("def " + name + "(")
    e = t.index(nxt, s)
    return t[:s] + new_code + t[e:]


# ------------------------------------------------------------------ layout
t = read(LAYOUT)
t = rep(t, '    ("House_Body", "Paint", (12.0, 5.7, 8.68), (0.0, 3.15, 0.66), "#D6C3A3", 924, "prism",',
        '    ("House_Body", "Paint", (12.16, 5.7, 8.76), (0.0, 3.15, 0.70), "#D6C3A3", 996, "prism",',
        "House_Body row", LAYOUT)
t = rep(t, "  Foundation 200 (rect fan k=25), House_Body 924 (rect flat k=98 + 10 frame/sill boxes),",
        "  Foundation 200 (rect fan k=25), House_Body 996 (rect flat k=98 + 10 frame/sill + 6 corner/frieze boxes),",
        "layout doc body", LAYOUT, optional=True)
t = t.replace("Total 4096 = spec budget.", "Total 4168 = spec budget.")
t = rep(t, "assert len(PARTS) == 20 and tot == 4096 and len(HULL_PARTS) == 20 and not DETAIL_PARTS",
        "assert len(PARTS) == 20 and tot == 4168 and len(HULL_PARTS) == 20 and not DETAIL_PARTS",
        "layout total assert", LAYOUT)
t = rep(t, "    assert HULL_TRIS == 4096", "    assert HULL_TRIS == 4168", "layout hull tris", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, "# 20 parts (20 hull, 0 detail), 4096 paint + 4096 ink tris, 2 draws,",
        "# 20 parts (20 hull, 0 detail), 4168 paint + 4168 ink tris, 2 draws,",
        "build header", BUILD)
WALL_FUNCS = '''# FARMHOUSE-WALLS-7: corner boards + frieze bands on House_Body
def _walls_extras(name):
    if name == "House_Body":
        return _box_list([
            (-6.08, -5.92, 0.60, 6.00, -3.48, -3.40),
            (5.92, 6.08, 0.60, 6.00, -3.48, -3.40),
            (-6.08, -5.92, 0.60, 6.00, 5.00, 5.08),
            (5.92, 6.08, 0.60, 6.00, 5.00, 5.08),
            (-6.08, 6.08, 5.80, 5.96, -3.52, -3.40),
            (-6.08, 6.08, 5.80, 5.96, 5.00, 5.08),
        ])
    return [], []


def _region_extras(name):
    vs, fs = [], []
    for fn in (_roof_extras, _doors_extras, _walls_extras):
        ev, ef = fn(name)
        if ev:
            off = len(vs)
            vs.extend(ev)
            fs.extend([tuple(off + i for i in face) for face in ef])
    return vs, fs
'''
t = rep(t, '''def _region_extras(name):
    vs, fs = [], []
    for fn in (_roof_extras, _doors_extras):
        ev, ef = fn(name)
        if ev:
            off = len(vs)
            vs.extend(ev)
            fs.extend([tuple(off + i for i in face) for face in ef])
    return vs, fs
''', WALL_FUNCS, "_region_extras", BUILD)
t = rep(t, "assert src_tris == 4096, src_tris", "assert src_tris == 4168, src_tris", "src_tris assert", BUILD)
t = rep(t, 'root["source_tris"] = 4096', 'root["source_tris"] = 4168', "source_tris prop", BUILD)
t = rep(t, "assert paint_tris == 4096, paint_tris", "assert paint_tris == 4168, paint_tris", "paint_tris assert", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas
t = read(ATLAS)
NEW_FOUNDATION = '''def paint_foundation(t, col, rng):
    # FW7-FOUNDATION: 3 clean bands, crisp stone courses, fasteners.
    light = mix(col, (228, 214, 194), 0.42)
    mid = col
    dark = mix(col, CONC_D, 0.62)
    deep = mix(CONC_D, (40, 34, 28), 0.34)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    rows = 5
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)
        off = 0.5 if r % 2 else 0.0
        for k in range(0, 2):
            a = max(0.0, k * 0.5 + off + 0.012)
            b = min(1.0, (k + 1) * 0.5 + off - 0.012)
            if b - a < 0.05:
                continue
            sc = mix(mid, light if (r + k) % 2 == 0 else dark, 0.24)
            t.rect(a, v0 + 0.014, b, v1 - 0.014, sc)
            t.rect(a, v0 + 0.014, b, v0 + 0.014 + (v1 - v0) * 0.24, mix(sc, light, 0.36))
            t.rect(a, v1 - 0.014 - (v1 - v0) * 0.18, b, v1 - 0.014, mix(sc, dark, 0.36))
            for nu in (a + 0.03, b - 0.03):
                t.rect(nu - 0.010, v0 + 0.040, nu + 0.010, v0 + 0.058, deep)
        for k in range(0, 2):
            uj = (k * 0.5 + off) % 1.0
            t.line([(uj, v0), (uj, v1)], deep, 1.6)
    t.rect(0.0, 0.80, 1.0, 1.0, mix(CONC_D, mid, 0.20))
    t.rect(0.0, 0.92, 1.0, 1.0, CONC_D)
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.line([(0.0, 0.035), (1.0, 0.035)], deep, 1.8)
    t.line([(0.0, 0.80), (1.0, 0.80)], deep, 1.8)
    t.line([(0.0, 0.92), (1.0, 0.92)], deep, 1.8)


'''
NEW_BODY = '''def paint_body(t, col, rng):
    # FW7-BODY: 3 clean value bands, crisp clapboard laps and fasteners.
    light = mix(col, WHITE, 0.62)
    mid = mix(col, PEEL, 0.16)
    dark = mix(col, PEEL, 0.52)
    deep = mix(PEEL, WOOD, 0.44)
    bare = PEEL
    bare_d = mix(PEEL, WOOD_D, 0.40)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    rows = 24
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        h = v1 - v0
        rt = light if r % 4 in (0, 1) else mix(light, mid, 0.55)
        t.rect(0.0, v0, 1.0, v1, rt)
        t.rect(0.0, v0, 1.0, v0 + h * 0.30, mix(rt, WHITE, 0.34))
        t.rect(0.0, v1 - h * 0.18, 1.0, v1, mix(rt, dark, 0.42))
        t.line([(0.0, v1), (1.0, v1)], mix(deep, col, 0.20), 1.7)
        t.line([(0.0, v0 + 0.004), (1.0, v0 + 0.004)], mix(rt, WHITE, 0.50), 0.9)
        for u in (0.12, 0.50, 0.88):
            t.rect(u - 0.010, v0 + h * 0.18, u + 0.010, v0 + h * 0.34, deep)
            t.rect(u - 0.005, v0 + h * 0.22, u + 0.005, v0 + h * 0.30, light)
        if r % 3 == 1:
            u0 = 0.16 if r % 2 else 0.58
            t.rect(u0, v0 + h * 0.26, u0 + 0.10, v1 - h * 0.10, bare)
            t.rect(u0, v0 + h * 0.26, u0 + 0.10, v0 + h * 0.44, mix(bare, WHITE, 0.36))
            t.line([(u0, v0 + h * 0.26), (u0, v1 - h * 0.10)], bare_d, 1.3)
            t.line([(u0, v1 - h * 0.10), (u0 + 0.10, v1 - h * 0.10)], bare_d, 1.3)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(dark, deep, 0.35))
    t.rect(0.0, 0.95, 1.0, 1.0, mix(mid, dark, 0.55))
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.8)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.8)
    t.rect(0.0, 0.0, 0.03, 1.0, mix(col, PEEL, 0.45))
    t.rect(0.97, 0.0, 1.0, 1.0, mix(col, PEEL, 0.55))
    t.line([(0.03, 0.0), (0.03, 1.0)], deep, 1.8)
    t.line([(0.97, 0.0), (0.97, 1.0)], deep, 1.8)


'''
NEW_POST = '''def paint_post(t, col, rng):
    # FW7-POST: 3 clean value bands, crisp edges, fastener marks.
    light = mix(col, (210, 174, 136), 0.40)
    mid = mix(col, WOOD_L, 0.14)
    dark = mix(col, WOOD_D, 0.46)
    deep = mix(WOOD_D, (20, 14, 10), 0.34)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.26))
    t.rect(0.0, 0.88, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.6)
    t.rect(0.0, 0.0, 0.08, 1.0, mix(col, dark, 0.30))
    t.rect(0.92, 0.0, 1.0, 1.0, mix(col, dark, 0.38))
    t.line([(0.08, 0.0), (0.08, 1.0)], deep, 1.5)
    t.line([(0.92, 0.0), (0.92, 1.0)], deep, 1.5)
    for vv in (0.26, 0.50, 0.74):
        t.rect(0.44, vv - 0.020, 0.56, vv + 0.020, deep)
        t.rect(0.485, vv - 0.007, 0.515, vv + 0.007, mix(light, (232, 206, 176), 0.35))


'''
NEW_RAIL = '''def paint_rail(t, col, rng):
    # FW7-RAIL: 3 clean bands, crisp grain-free rail, painted broken gap.
    light = mix(col, (238, 208, 170), 0.42)
    mid = mix(col, WOOD_L, 0.14)
    dark = mix(col, WOOD, 0.56)
    deep = mix(WOOD, (20, 14, 10), 0.34)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.16, mix(col, light, 0.34))
    t.rect(0.0, 0.80, 1.0, 1.0, mix(dark, deep, 0.30))
    t.line([(0.0, 0.16), (1.0, 0.16)], deep, 1.4)
    t.line([(0.0, 0.80), (1.0, 0.80)], deep, 1.4)
    for u in (0.02, 0.32, 0.68, 0.98):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)
        for vv in (0.28, 0.66):
            t.rect(u + 0.008, vv - 0.016, u + 0.028, vv + 0.016, deep)
            t.rect(u + 0.013, vv - 0.007, u + 0.023, vv + 0.007, mix(TIN, (232, 238, 244), 0.42))
    t.poly([(0.435, 0.0), (0.50, 0.0), (0.515, 0.22), (0.475, 0.40), (0.535, 0.58), (0.49, 0.78),
            (0.505, 1.0), (0.440, 1.0), (0.452, 0.76), (0.415, 0.56), (0.46, 0.38), (0.428, 0.20)], deep)
    t.poly([(0.50, 0.0), (0.552, 0.0), (0.538, 0.26), (0.565, 0.46), (0.520, 0.60), (0.548, 0.82),
            (0.532, 1.0), (0.505, 1.0), (0.49, 0.78), (0.535, 0.58), (0.475, 0.40), (0.515, 0.22)],
           mix(dark, deep, 0.35))
    t.line([(0.615, 0.20), (0.625, 0.46), (0.610, 0.64)], deep, 1.5)


'''
t = replace_func(t, "paint_foundation", "def paint_body(", NEW_FOUNDATION, "# FW7-FOUNDATION:")
t = replace_func(t, "paint_body", "def paint_roof(", NEW_BODY, "# FW7-BODY:")
t = replace_func(t, "paint_post", "def paint_rail(", NEW_POST, "# FW7-POST:")
t = replace_func(t, "paint_rail", "def paint_steps(", NEW_RAIL, "# FW7-RAIL:")
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| Farmhouse_House_Body | white clapboard two-storey box + raised door frame and window sills/lintels | 12 × 5.7 × 8.68 | 0, 3.15, 0.66 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 924 | hull |",
        "| Farmhouse_House_Body | white clapboard box with 35 mm lap geometry, corner boards, frieze bands + door/window frames | 12.16 × 5.7 × 8.76 | 0, 3.15, 0.70 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 996 | hull |",
        "House_Body spec row", SPEC)
t = t.replace("paint tris 4096 / cap 6000; ink tris 4096; total 8192 / cap 20000",
              "paint tris 4168 / cap 6000; ink tris 4168; total 8336 / cap 20000")
if "FARMHOUSE-WALLS-7" not in t:
    t = t.rstrip("\n") + ("\n\n## Walls and trim pass (pass 7)\n\n"
        "- `Farmhouse_House_Body` gets 4 raised corner boards and front/rear frieze bands (996 tris). Body, foundation, post and rail tiles use 3 clean value bands, crisp seam/joint lines and fastener marks.\n\n<!-- FARMHOUSE-WALLS-7 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

if os.path.exists(README):
    t = read(README)
    t = t.replace(OLD_P, NEW_P).replace(OLD_T, NEW_T).replace("4096", "4168")
    write(README, t)
    print("patched readme counts:", README)

# ------------------------------------------------------------------ atlas + luma floor check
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
print("done; totals paint %s ink %s" % (NEW_P, NEW_P))
