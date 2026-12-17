"""GROUND and PAD region pass for farmhouse (branch model/farmhouse).

GROUND + PAD only: Porch_Deck front edge board (12 tris), Porch_Steps side
apron pads (24 tris) and Foundation front water-table band (12 tris). Porch
deck and step tiles rewritten with 3 clean value bands, crisp board seams
and fastener marks. Updates every tri-count assert and spec/README rows.
Idempotent.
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

OLD_P, OLD_T = "4,168", "8,336"
NEW_P, NEW_T = "4,216", "8,432"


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
t = rep(t, '    ("Foundation", "Paint", (13.0, 0.6, 8.9), (0.0, 0.3, 1.05), "#8C7A64", 200, "prism",',
        '    ("Foundation", "Paint", (13.0, 0.6, 9.02), (0.0, 0.3, 0.99), "#8C7A64", 212, "prism",',
        "Foundation row", LAYOUT)
t = rep(t, '    ("Porch_Deck", "Paint", (13.0, 0.3, 1.5), (0.0, 0.15, -4.15), "#907060", 160, "prism",',
        '    ("Porch_Deck", "Paint", (13.0, 0.3, 1.56), (0.0, 0.15, -4.18), "#907060", 172, "prism",',
        "Porch_Deck row", LAYOUT)
t = rep(t, '    ("Porch_Steps", "Paint", (2.4, 0.15, 0.6), (0.8, 0.075, -5.2), "#907060", 28, "prism",',
        '    ("Porch_Steps", "Paint", (3.4, 0.15, 0.6), (0.8, 0.075, -5.2), "#907060", 52, "prism",',
        "Porch_Steps row", LAYOUT)
t = rep(t, "  Foundation 200 (rect fan k=25), House_Body 996",
        "  Foundation 212 (rect fan k=25 + band box), House_Body 996", "layout doc foundation", LAYOUT, optional=True)
t = rep(t, "  Porch_Deck 160 (rect fan k=20), Porch_Roof 284",
        "  Porch_Deck 172 (rect fan k=20 + edge box), Porch_Roof 284", "layout doc deck", LAYOUT, optional=True)
t = rep(t, "k=8), Porch_Steps 28 (rect flat k=4), Door 160 (rect fan k=20),",
        "k=8), Porch_Steps 52 (rect flat k=4 + 2 apron boxes), Door 160 (rect fan k=20),",
        "layout doc steps", LAYOUT, optional=True)
t = t.replace("Total 4168 = spec budget.", "Total 4216 = spec budget.")
t = rep(t, "assert len(PARTS) == 20 and tot == 4168 and len(HULL_PARTS) == 20 and not DETAIL_PARTS",
        "assert len(PARTS) == 20 and tot == 4216 and len(HULL_PARTS) == 20 and not DETAIL_PARTS",
        "layout total assert", LAYOUT)
t = rep(t, "    assert HULL_TRIS == 4168", "    assert HULL_TRIS == 4216", "layout hull tris", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, "# 20 parts (20 hull, 0 detail), 4168 paint + 4168 ink tris, 2 draws,",
        "# 20 parts (20 hull, 0 detail), 4216 paint + 4216 ink tris, 2 draws,",
        "build header", BUILD)
GROUND_FUNCS = '''# FARMHOUSE-GROUND-8: foundation band, deck edge board, step apron pads
def _ground_extras(name):
    if name == "Foundation":
        return _box_list([
            (-6.50, 6.50, 0.50, 0.60, -3.52, -3.40),
        ])
    if name == "Porch_Deck":
        return _box_list([
            (-6.50, 6.50, 0.20, 0.30, -4.96, -4.86),
        ])
    if name == "Porch_Steps":
        return _box_list([
            (-0.90, -0.40, 0.00, 0.05, -5.50, -4.90),
            (2.00, 2.50, 0.00, 0.05, -5.50, -4.90),
        ])
    return [], []


def _region_extras(name):
    vs, fs = [], []
    for fn in (_roof_extras, _doors_extras, _walls_extras, _ground_extras):
        ev, ef = fn(name)
        if ev:
            off = len(vs)
            vs.extend(ev)
            fs.extend([tuple(off + i for i in face) for face in ef])
    return vs, fs
'''
t = rep(t, '''def _region_extras(name):
    vs, fs = [], []
    for fn in (_roof_extras, _doors_extras, _walls_extras):
        ev, ef = fn(name)
        if ev:
            off = len(vs)
            vs.extend(ev)
            fs.extend([tuple(off + i for i in face) for face in ef])
    return vs, fs
''', GROUND_FUNCS, "_region_extras", BUILD)
t = rep(t, "assert src_tris == 4168, src_tris", "assert src_tris == 4216, src_tris", "src_tris assert", BUILD)
t = rep(t, 'root["source_tris"] = 4168', 'root["source_tris"] = 4216', "source_tris prop", BUILD)
t = rep(t, "assert paint_tris == 4168, paint_tris", "assert paint_tris == 4216, paint_tris", "paint_tris assert", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas
t = read(ATLAS)
NEW_DECK = '''def paint_porch_deck(t, col, rng):
    # FW8-DECK: 3 clean bands, crisp deck-board seams, nail marks.
    light = mix(col, (238, 208, 170), 0.42)
    mid = mix(col, WOOD_L, 0.14)
    dark = mix(col, WOOD, 0.56)
    deep = mix(WOOD, (20, 14, 10), 0.34)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    nb = 14
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(light, (255, 250, 235), 0.25), 1.0)
    for k in range(nb):
        u0 = k / float(nb)
        for vv in (0.16, 0.84):
            t.rect(u0 + 0.014, vv - 0.014, u0 + 0.042, vv + 0.014, deep)
            t.rect(u0 + 0.021, vv - 0.006, u0 + 0.035, vv + 0.006, mix(TIN, (232, 238, 244), 0.42))
    t.rect(0.0, 0.0, 1.0, 0.045, light)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(dark, deep, 0.40))
    t.line([(0.0, 0.045), (1.0, 0.045)], deep, 1.6)
    t.line([(0.0, 0.93), (1.0, 0.93)], deep, 1.6)
    # worn path toward the door: crisp nested strips
    t.rect(0.43, 0.18, 0.69, 0.86, mix(mid, light, 0.34))
    t.rect(0.48, 0.28, 0.64, 0.76, mix(mid, light, 0.50))


'''
NEW_STEPS = '''def paint_steps(t, col, rng):
    # FW8-STEPS: 3 clean bands, crisp tread seams, fasteners.
    light = mix(col, (238, 208, 170), 0.42)
    mid = mix(col, WOOD_L, 0.14)
    dark = mix(col, WOOD, 0.56)
    deep = mix(WOOD, (20, 14, 10), 0.34)
    t.rect(0.0, 0.0, 1.0, 0.50, light)
    t.rect(0.0, 0.50, 1.0, 1.0, mid)
    t.rect(0.0, 0.86, 1.0, 1.0, dark)
    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 2.0)
    t.line([(0.0, 0.515), (1.0, 0.515)], mix(light, (255, 250, 235), 0.25), 1.0)
    t.rect(0.0, 0.0, 1.0, 0.11, light)
    t.line([(0.0, 0.11), (1.0, 0.11)], deep, 1.6)
    t.line([(0.0, 0.56), (1.0, 0.56)], deep, 1.6)
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.36))
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.6)
    for u in (0.12, 0.88):
        for vv in (0.28, 0.72):
            t.rect(u - 0.022, vv - 0.020, u + 0.022, vv + 0.020, deep)
            t.rect(u - 0.010, vv - 0.009, u + 0.010, vv + 0.009, mix(TIN, (232, 238, 244), 0.42))
    t.rect(0.26, 0.24, 0.70, 0.46, mix(mid, light, 0.30))
    t.rect(0.30, 0.60, 0.66, 0.78, mix(mid, light, 0.24))


'''
t = replace_func(t, "paint_porch_deck", "def paint_porch_roof(", NEW_DECK, "# FW8-DECK:")
t = replace_func(t, "paint_steps", "def paint_door(", NEW_STEPS, "# FW8-STEPS:")
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| Farmhouse_Foundation | stone and concrete base | 13 × 0.6 × 11 | 0, 0.3, 0 | #8C7A64 + #6A5A4A | 200 | hull |",
        "| Farmhouse_Foundation | stone and concrete base + front water-table band | 13 × 0.6 × 9.02 | 0, 0.3, 0.99 | #8C7A64 3 bands + #6A5A4A | 212 | hull |",
        "Foundation spec row", SPEC)
t = rep(t, "| Farmhouse_Porch_Deck | timber porch deck | 13 × 0.3 × 1.5 | 0, 0.15, -4.15 | #907060 + #6A5040 | 160 | hull |",
        "| Farmhouse_Porch_Deck | timber porch deck with raised front edge board | 13 × 0.3 × 1.56 | 0, 0.15, -4.18 | #907060 3 bands + #6A5040 | 172 | hull |",
        "Porch_Deck spec row", SPEC)
t = rep(t, "| Farmhouse_Porch_Steps | timber step | 2.4 × 0.15 × 0.6 | 0.8, 0.075, -5.2 | #907060 | 28 | hull |",
        "| Farmhouse_Porch_Steps | timber step + side apron pads | 3.4 × 0.15 × 0.6 | 0.8, 0.075, -5.2 | #907060 3 bands | 52 | hull |",
        "Porch_Steps spec row", SPEC)
t = t.replace("paint tris 4168 / cap 6000; ink tris 4168; total 8336 / cap 20000",
              "paint tris 4216 / cap 6000; ink tris 4216; total 8432 / cap 20000")
if "FARMHOUSE-GROUND-8" not in t:
    t = t.rstrip("\n") + ("\n\n## Ground and pad pass (pass 8)\n\n"
        "- Foundation gets a front water-table band (212 tris), Porch_Deck a raised front edge board (172 tris), Porch_Steps side apron pads (52 tris). Porch deck and step tiles use 3 clean value bands, crisp board seams and fastener marks.\n\n<!-- FARMHOUSE-GROUND-8 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

if os.path.exists(README):
    t = read(README)
    t = t.replace(OLD_P, NEW_P).replace(OLD_T, NEW_T).replace("4168", "4216")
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
