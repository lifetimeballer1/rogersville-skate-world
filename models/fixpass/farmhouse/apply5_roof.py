"""ROOF region pass for farmhouse (branch model/farmhouse).

ROOF only: Roof ridge cap + both eave fascia lips (36 tris), Porch_Roof front
gutter + rear fascia lip (24 tris), Chimney cap lip (12 tris). Roof, porch roof
and chimney tiles rewritten with 3 clean value bands, crisp seams and fastener
marks. Updates every tri-count assert and spec/README rows. Idempotent.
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

OLD_P, OLD_T = "3,832", "7,664"
NEW_P, NEW_T = "3,904", "7,808"
TAG = "# FARMHOUSE-ROOF-5"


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
t = rep(t, '    ("Roof", "Paint", (13.0, 2.5, 9.4), (0.0, 7.25, 0.8), "#8B939C", 640, "prism",',
        '    ("Roof", "Paint", (13.0, 2.5, 9.4), (0.0, 7.25, 0.8), "#8B939C", 676, "prism",',
        "Roof row", LAYOUT)
t = rep(t, '    ("Chimney", "Paint", (0.9, 8.5, 0.9), (5.85, 4.25, 1.5), "#7A756C", 180, "prism",',
        '    ("Chimney", "Paint", (0.9, 8.5, 0.9), (5.85, 4.25, 1.5), "#7A756C", 192, "prism",',
        "Chimney row", LAYOUT)
t = rep(t, '    ("Porch_Roof", "Paint", (13.0, 0.2, 2.2), (0.0, 3.5, -4.3), "#8B939C", 260, "prism",',
        '    ("Porch_Roof", "Paint", (13.0, 0.2, 2.2), (0.0, 3.5, -4.3), "#8B939C", 284, "prism",',
        "Porch_Roof row", LAYOUT)
t = rep(t, "  Roof 640 (gable fan k=32), Chimney 180 (rect flat k=23),",
        "  Roof 676 (gable fan k=32 + 3 cap/fascia boxes), Chimney 192 (rect flat k=23 + cap box),",
        "layout doc roof", LAYOUT, optional=True)
t = rep(t, "  Porch_Deck 160 (rect fan k=20), Porch_Roof 260 (rect flat k=33),",
        "  Porch_Deck 160 (rect fan k=20), Porch_Roof 284 (rect flat k=33 + 2 lip boxes),",
        "layout doc porch roof", LAYOUT, optional=True)
t = t.replace("Total 3832 = spec budget.", "Total 3904 = spec budget.")
t = rep(t, "assert len(PARTS) == 20 and tot == 3832 and len(HULL_PARTS) == 20 and not DETAIL_PARTS",
        "assert len(PARTS) == 20 and tot == 3904 and len(HULL_PARTS) == 20 and not DETAIL_PARTS",
        "layout total assert", LAYOUT)
t = rep(t, "    assert HULL_TRIS == 3832", "    assert HULL_TRIS == 3904", "layout hull tris", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, "# 20 parts (20 hull, 0 detail), 3832 paint + 3832 ink tris, 2 draws,",
        "# 20 parts (20 hull, 0 detail), 3904 paint + 3904 ink tris, 2 draws,",
        "build header", BUILD)
t = rep(t, '''    if kind == "prism":
        return gen_prism(prm, pos, size)
''', '''    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)
        ev, ef = _region_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
''', "build_geom extras", BUILD)
HELPER = '''

# FARMHOUSE-ROOF-5: ridge cap, eave fascia lips, porch gutter/fascia, chimney cap
def _region_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(z0, 0.0), (z1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _box_list(boxes):
    vs, fs = [], []
    for b in boxes:
        v, f = _region_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs


def _roof_extras(name):
    if name == "Roof":
        return _box_list([
            (-0.16, 0.16, 8.36, 8.50, -3.90, 5.50),
            (-6.50, -6.38, 6.00, 6.12, -3.90, 5.50),
            (6.38, 6.50, 6.00, 6.12, -3.90, 5.50),
        ])
    if name == "Porch_Roof":
        return _box_list([
            (-6.50, 6.50, 3.40, 3.50, -5.40, -5.26),
            (-6.50, 6.50, 3.40, 3.50, -3.34, -3.20),
        ])
    if name == "Chimney":
        return _box_list([
            (5.44, 6.26, 8.42, 8.50, 1.09, 1.91),
        ])
    return [], []


def _region_extras(name):
    return _roof_extras(name)


'''
if "def _region_box(x0, x1, y0, y1, z0, z1):" not in t:
    anchor = "def build_geom(p):\n"
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
t = rep(t, "assert src_tris == 3832, src_tris", "assert src_tris == 3904, src_tris", "src_tris assert", BUILD)
t = rep(t, 'root["source_tris"] = 3832', 'root["source_tris"] = 3904', "source_tris prop", BUILD)
t = rep(t, "assert paint_tris == 3832, paint_tris", "assert paint_tris == 3904, paint_tris", "paint_tris assert", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas
t = read(ATLAS)
NEW_ROOF = '''def paint_roof(t, col, rng):
    # FARMHOUSE-ROOF-5: 3 clean value bands, crisp tin seams and fasteners.
    light = mix(col, (224, 232, 238), 0.44)
    mid = mix(col, (150, 160, 170), 0.18)
    dark = mix(col, SLATE, 0.55)
    deep = mix(SLATE, (26, 30, 36), 0.35)
    rust = RUST
    rust_d = RUST_D
    t.rect(0.0, 0.0, 1.0, 0.40, light)
    t.rect(0.0, 0.40, 1.0, 0.72, mid)
    t.rect(0.0, 0.72, 1.0, 1.0, dark)
    ns = 10
    for k in range(1, ns):
        u = k / float(ns)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.9)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(light, (255, 255, 255), 0.24), 1.0)
        for vv in (0.10, 0.30, 0.50, 0.70, 0.90):
            t.rect(u - 0.018, vv - 0.010, u - 0.002, vv + 0.010, deep)
            t.rect(u - 0.013, vv - 0.005, u - 0.007, vv + 0.005, light)
    for vv in (0.33, 0.66):
        t.line([(0.0, vv), (1.0, vv)], deep, 1.7)
        t.line([(0.0, vv + 0.010), (1.0, vv + 0.010)], mix(light, (255, 255, 255), 0.20), 1.0)
    # crisp rust eave band with 3 tones (no smears/blobs)
    t.rect(0.0, 0.80, 1.0, 0.92, mix(rust, col, 0.28))
    t.rect(0.0, 0.92, 1.0, 1.0, rust_d)
    t.line([(0.0, 0.80), (1.0, 0.80)], rust_d, 1.8)
    for k in range(1, ns):
        u = k / float(ns)
        t.rect(u - 0.018, 0.84, u + 0.018, 0.88, rust_d)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(col, light, 0.34))
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.8)
    t.rect(0.0, 0.0, 1.0, 0.018, deep)


'''
NEW_PORCH_ROOF = '''def paint_porch_roof(t, col, rng):
    # FARMHOUSE-ROOF-5: 3 clean bands, crisp rib seams, fasteners, rust bands.
    light = mix(col, (224, 232, 238), 0.44)
    mid = mix(col, (150, 160, 170), 0.18)
    dark = mix(col, SLATE, 0.55)
    deep = mix(SLATE, (26, 30, 36), 0.35)
    rust = RUST
    rust_d = RUST_D
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.66, mid)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    for k in range(1, 8):
        v = k / 8.0
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(light, (255, 255, 255), 0.22), 1.0)
    for k in range(1, 5):
        u = k / 5.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.5)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(light, (255, 255, 255), 0.20), 0.9)
        for vv in (0.06, 0.25, 0.50, 0.75):
            t.rect(u - 0.016, vv - 0.012, u - 0.002, vv + 0.012, deep)
            t.rect(u - 0.011, vv - 0.005, u - 0.005, vv + 0.005, light)
    t.rect(0.0, 0.0, 1.0, 0.12, mix(rust, col, 0.24))
    t.rect(0.0, 0.0, 1.0, 0.035, rust_d)
    t.line([(0.0, 0.12), (1.0, 0.12)], rust_d, 1.8)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.40))
    t.line([(0.0, 0.92), (1.0, 0.92)], deep, 1.8)


'''
NEW_CHIMNEY = '''def paint_chimney(t, col, rng):
    # FARMHOUSE-ROOF-5: 3 clean bands, crisp stone courses, cap and fasteners.
    light = mix(col, (212, 206, 194), 0.42)
    mid = col
    dark = mix(col, SLATE, 0.62)
    deep = mix(SLATE, (22, 26, 30), 0.34)
    moss = MOSS
    moss_l = mix(MOSS, (150, 170, 96), 0.42)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    rows = 8
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)
        off = 0.5 if r % 2 else 0.0
        for k in range(-1, 2):
            a = max(0.0, k * 0.5 + off + 0.015)
            b = min(1.0, (k + 1) * 0.5 + off - 0.015)
            if b - a < 0.05:
                continue
            sc = mix(mid, light if (r + k) % 2 == 0 else dark, 0.24)
            t.rect(a, v0 + 0.012, b, v1 - 0.012, sc)
            t.rect(a, v0 + 0.012, b, v0 + 0.012 + (v1 - v0) * 0.22, mix(sc, light, 0.34))
            t.rect(a, v1 - 0.012 - (v1 - v0) * 0.18, b, v1 - 0.012, mix(sc, dark, 0.34))
    t.rect(0.0, 0.0, 1.0, 0.07, light)
    t.rect(0.0, 0.0, 1.0, 0.028, mix(light, (255, 252, 244), 0.30))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 2.0)
    for nu in (0.14, 0.50, 0.86):
        t.rect(nu - 0.022, 0.030, nu + 0.022, 0.056, deep)
        t.rect(nu - 0.012, 0.037, nu + 0.012, 0.049, light)
    t.rect(0.0, 0.88, 1.0, 0.96, mix(moss, col, 0.30))
    t.rect(0.0, 0.96, 1.0, 1.0, mix(KUDZU_D, mid, 0.28))
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.6)


'''
t = replace_func(t, "paint_roof", "def paint_chimney(", NEW_ROOF, "# FARMHOUSE-ROOF-5: 3 clean value bands, crisp tin seams")
t = replace_func(t, "paint_chimney", "def paint_porch_deck(", NEW_CHIMNEY, "# FARMHOUSE-ROOF-5: 3 clean bands, crisp stone courses")
t = replace_func(t, "paint_porch_roof", "def paint_post(", NEW_PORCH_ROOF, "# FARMHOUSE-ROOF-5: 3 clean bands, crisp rib seams")
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| Farmhouse_Roof | steep tin gable roof prism | 13 × 2.5 × 9.4 | 0, 7.25, 0.8 | #8B939C + #A6512A rust streaks + #6E3320 | 640 | hull |",
        "| Farmhouse_Roof | steep tin gable roof prism with ridge cap and eave fascia lips | 13 × 2.5 × 9.4 | 0, 7.25, 0.8 | #8B939C 3 bands + #A6512A rust accents + #6E3320 | 676 | hull |",
        "Roof spec row", SPEC)
t = rep(t, "| Farmhouse_Chimney | stone chimney | 0.9 × 8.5 × 0.9 | 5.85, 4.25, 1.5 | #7A756C + #56606A + #5A7830 moss | 180 | hull |",
        "| Farmhouse_Chimney | stone chimney with raised cap lip | 0.9 × 8.5 × 0.9 | 5.85, 4.25, 1.5 | #7A756C 3 bands + #56606A + #5A7830 moss | 192 | hull |",
        "Chimney spec row", SPEC)
t = rep(t, "| Farmhouse_Porch_Roof | sagging tin porch roof | 13 × 0.2 × 2.2 | 0, 3.5, -4.3 | #8B939C + #A6512A rust | 260 | hull |",
        "| Farmhouse_Porch_Roof | tin porch roof with front gutter and rear fascia lip | 13 × 0.2 × 2.2 | 0, 3.5, -4.3 | #8B939C 3 bands + #A6512A rust | 284 | hull |",
        "Porch_Roof spec row", SPEC)
t = t.replace("paint tris 3832 / cap 6000; ink tris 3832; total 7664 / cap 20000",
              "paint tris 3904 / cap 6000; ink tris 3904; total 7808 / cap 20000")
if "FARMHOUSE-ROOF-5" not in t:
    t = t.rstrip("\n") + ("\n\n## Roof pass (pass 5)\n\n"
        "- Roof has a raised ridge cap and both eave fascia lips (676 tris); Porch_Roof has a front gutter and rear fascia lip (284 tris); Chimney has a raised cap lip (192 tris). Roof, porch roof and chimney tiles use 3 clean value bands, crisp seams and fastener marks.\n\n<!-- FARMHOUSE-ROOF-5 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

if os.path.exists(README):
    t = read(README)
    t = t.replace(OLD_P, NEW_P).replace(OLD_T, NEW_T).replace("3832", "3904")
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
