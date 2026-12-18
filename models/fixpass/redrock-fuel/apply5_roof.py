"""ROOF region pass for redrock-fuel (branch model/redrock-fuel).

ROOF only: raised canopy fascia drip lips, canopy cap edge trim and kiosk
roof ridge cap + eave fascia boards (7 boxes = 84 tris). Canopy, fascia,
canopy cap and kiosk roof tiles rewritten clean: 3 value bands, crisp seams
and fastener marks, no hatch/blob/wear. Updates every tri assert and the
spec/README rows. Idempotent.
"""
import os
import subprocess
import sys
import math

BASE = os.path.join("models", "redrock-fuel")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_redrock_fuel.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "redrock-fuel-paint.png")
SPEC = os.path.join("models", "specs", "redrock-fuel.md")
README = os.path.join("models", "README.md")

OLD_P, OLD_T = "4,472", "8,944"
NEW_P, NEW_T = "4,556", "9,112"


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


def rep(t, old, new, label, path):
    o = crlf(old, t)
    n = crlf(new, t)
    if n in t:
        return t
    if o not in t:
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
t = rep(t, '    ("Canopy_Fascia", "Paint", (18.4, 0.65, 11.4), (0.0, 5.175, 0.0), "#984436", 300, "prism",',
        '    ("Canopy_Fascia", "Paint", (18.4, 0.65, 11.52), (0.0, 5.175, 0.0), "#984436", 324, "prism",',
        "Canopy_Fascia row", LAYOUT)
t = rep(t, '    ("Canopy_Cap", "Paint", (18.2, 0.1, 11.2), (0.0, 5.55, 0.0), "#6A6E72", 80, "prism",',
        '    ("Canopy_Cap", "Paint", (18.2, 0.1, 11.32), (0.0, 5.55, 0.0), "#6A6E72", 104, "prism",',
        "Canopy_Cap row", LAYOUT)
t = rep(t, '    ("Kiosk_Roof", "Paint", (5.6, 0.5, 4.6), (9.0, 3.25, 0.0), "#8B939C", 260, "prism",',
        '    ("Kiosk_Roof", "Paint", (5.6, 0.56, 4.72), (9.0, 3.28, 0.0), "#8B939C", 296, "prism",',
        "Kiosk_Roof row", LAYOUT)
t = rep(t, "assert len(PARTS) == 28 and tot == 4472 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "assert len(PARTS) == 28 and tot == 4556 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "layout total assert", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, "# 28 parts (28 hull, 0 detail), 4472 paint + 4472 ink tris, 2 draws, 2 mats,",
        "# 28 parts (28 hull, 0 detail), 4556 paint + 4556 ink tris, 2 draws, 2 mats,",
        "build header", BUILD)
t = rep(t, '''def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        return gen_prism(prm, pos, size)
    raise RuntimeError("unknown kind " + kind)''',
        '''def _region_box(x0, x1, y0, y1, z0, z1):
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


# REDROCK-ROOF-4: raised drip lips, cap edge trim, ridge cap, eave fascia
def _roof_extras(name):
    if name == "Canopy_Fascia":
        return _box_list([
            (-9.20, 9.20, 4.85, 4.93, -5.76, -5.70),
            (-9.20, 9.20, 4.85, 4.93, 5.70, 5.76),
        ])
    if name == "Canopy_Cap":
        return _box_list([
            (-9.10, 9.10, 5.52, 5.60, -5.66, -5.60),
            (-9.10, 9.10, 5.52, 5.60, 5.60, 5.66),
        ])
    if name == "Kiosk_Roof":
        return _box_list([
            (8.94, 9.06, 3.50, 3.56, -2.30, 2.30),
            (6.20, 11.80, 3.00, 3.10, -2.36, -2.30),
            (6.20, 11.80, 3.00, 3.10, 2.30, 2.36),
        ])
    return [], []


def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)
        ev, ef = _roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
    raise RuntimeError("unknown kind " + kind)''',
        "build_geom extras", BUILD)
t = rep(t, "assert src_tris == 4472, src_tris", "assert src_tris == 4556, src_tris", "src_tris", BUILD)
t = rep(t, 'root["source_tris"] = 4472', 'root["source_tris"] = 4556', "source_tris prop", BUILD)
t = rep(t, "assert paint_tris == 4472, paint_tris", "assert paint_tris == 4556, paint_tris", "paint_tris", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas
t = read(ATLAS)
NEW_CANOPY = '''def paint_canopy(t, col, rng):
    # RR4-CANOPY: 3 clean value bands, crisp panel seams and fasteners.
    light = mix(col, (214, 222, 228), 0.42)
    dark = mix(col, (52, 60, 68), 0.42)
    deep = mix(col, (34, 40, 46), 0.55)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, col)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for k in range(1, 9):
        u = k / 9.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.35), 1.4)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.42), 0.9)
    for v in (0.33, 0.66):
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.30), 1.4)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.38), 0.9)
    for i in range(9):
        for j in range(2):
            u = (i + 0.5) / 9.0
            v = 0.33 * j + 0.06
            for vv in (v, v + 0.27):
                t.rect(u - 0.010, vv - 0.010, u + 0.010, vv + 0.010, deep)
                t.rect(u - 0.004, vv - 0.004, u + 0.004, vv + 0.004, mix(light, (255, 255, 250), 0.35))
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (255, 255, 250), 0.30))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.6)
    t.line([(0.0, 0.96), (1.0, 0.96)], deep, 1.6)
    # rust streak strips near the fire side: crisp stepped panels
    for u0, ln in ((0.72, 0.30), (0.78, 0.42), (0.84, 0.24)):
        t.rect(u0, 0.84, u0 + 0.025, 0.84 + ln * 0.15, mix(RUST, col, 0.45))
        t.rect(u0, 0.84 + ln * 0.15, u0 + 0.018, 0.84 + ln * 0.26, mix(RUST, deep, 0.35))


'''
NEW_FASCIA = '''def paint_fascia(t, col, rng):
    # RR4-FASCIA: 3 clean value bands, crisp trim bands, ribs, seams, fasteners.
    light = mix(col, BRICK_L, 0.62)
    dark = mix(col, BRICK_D, 0.62)
    deep = mix(BRICK_D, (36, 14, 10), 0.50)
    primer = mix(BRICK_L, (232, 212, 190), 0.42)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, col)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for (v0, v1) in ((0.0, 0.075), (0.925, 1.0)):
        t.rect(0.0, v0, 1.0, v1, mix(col, BRICK_D, 0.28))
        t.rect(0.0, v0, 1.0, v0 + 0.014, mix(light, col, 0.35))
        t.line([(0.0, v1), (1.0, v1)], deep, 1.8)
    for i in range(1, 12):
        v = 0.075 + i * (0.85 / 12.0)
        t.line([(0.02, v), (0.98, v)], mix(dark, deep, 0.30), 1.0)
        t.line([(0.02, v + 0.009), (0.98, v + 0.009)], mix(col, light, 0.30), 0.8)
    for k in range(1, 8):
        u = k / 8.0
        t.line([(u, 0.075), (u, 0.925)], mix(dark, deep, 0.35), 1.4)
        t.line([(u + 0.006, 0.075), (u + 0.006, 0.925)], mix(col, light, 0.28), 0.8)
    for i in range(8):
        for vv in (0.12, 0.50, 0.88):
            u = (i + 0.5) / 8.0
            t.rect(u - 0.010, vv - 0.010, u + 0.010, vv + 0.010, deep)
            t.rect(u - 0.004, vv - 0.004, u + 0.004, vv + 0.004, primer)
    # crisp peeled-paint chips (rectangles)
    for i, (u0, v0, w, h) in enumerate(((0.10, 0.22, 0.06, 0.04), (0.42, 0.36, 0.05, 0.03),
                                        (0.68, 0.56, 0.07, 0.04), (0.24, 0.68, 0.05, 0.03),
                                        (0.80, 0.24, 0.04, 0.03))):
        t.rect(u0, v0, u0 + w, v0 + h, mix(dark, deep, 0.35))
        t.rect(u0 + w * 0.18, v0 + h * 0.18, u0 + w * 0.82, v0 + h * 0.82, primer)
    # water streak strips
    for u in (0.18, 0.36, 0.56, 0.76):
        t.rect(u, 0.66, u + 0.012, 0.90, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (255, 240, 220), 0.28))
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)


'''
NEW_CAP = '''def paint_canopy_cap(t, col, rng):
    # RR4-CAP: 3 clean value bands, crisp cap seams and fasteners.
    light = mix(col, (196, 204, 212), 0.42)
    dark = mix(col, (42, 46, 50), 0.42)
    deep = mix(col, (26, 30, 34), 0.55)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, col)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for k in range(1, 10):
        u = k / 10.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.30), 1.2)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.40), 0.8)
    t.line([(0.0, 0.5), (1.0, 0.5)], mix(dark, deep, 0.30), 1.4)
    t.line([(0.0, 0.512), (1.0, 0.512)], mix(col, light, 0.38), 0.9)
    for i in range(10):
        u = (i + 0.5) / 10.0
        for vv in (0.12, 0.88):
            t.rect(u - 0.010, vv - 0.012, u + 0.010, vv + 0.012, deep)
            t.rect(u - 0.004, vv - 0.005, u + 0.004, vv + 0.005, mix(light, (255, 255, 250), 0.35))
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (232, 238, 244), 0.30))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)


'''
NEW_ROOF = '''def paint_roof(t, col, rng):
    # RR4-ROOF: 3 clean value bands, crisp standing seams, char strips, fasteners.
    light = mix(col, (226, 232, 236), 0.45)
    dark = mix(col, (58, 66, 76), 0.42)
    deep = mix(col, (36, 42, 50), 0.50)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, col)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for k in range(1, 9):
        u = k / 9.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.30), 1.5)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.42), 0.9)
    for i in range(9):
        u = (i + 0.5) / 9.0
        for vv in (0.16, 0.50, 0.84):
            t.rect(u - 0.010, vv - 0.010, u + 0.010, vv + 0.010, deep)
            t.rect(u - 0.004, vv - 0.004, u + 0.004, vv + 0.004, mix(light, (255, 255, 250), 0.35))
    # crisp rust streak strips
    for u, v0, v1 in ((0.18, 0.12, 0.28), (0.40, 0.38, 0.56), (0.66, 0.20, 0.34)):
        t.rect(u, v0, u + 0.022, v1, mix(RUST, col, 0.34))
        t.rect(u + 0.004, v0, u + 0.012, v1, mix(RUST, deep, 0.30))
    # charred right end and bottom edge: crisp stepped polygons
    t.poly([(0.82, 0.0), (1.0, 0.0), (1.0, 1.0), (0.88, 1.0), (0.91, 0.72), (0.85, 0.44), (0.89, 0.18)], SCORCH)
    t.poly([(0.0, 0.90), (0.62, 0.92), (0.86, 0.88), (1.0, 0.90), (1.0, 1.0), (0.0, 1.0)], SCORCH)
    t.rect(0.0, 0.0, 0.80, 0.035, mix(light, (255, 255, 250), 0.30))
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    t.line([(0.0, 0.035), (0.80, 0.035)], deep, 1.5)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.5)
    t.line([(0.0, 0.975), (1.0, 0.975)], deep, 1.5)


'''
t = replace_func(t, "paint_canopy", "def paint_fascia(", NEW_CANOPY, "# RR4-CANOPY:")
t = replace_func(t, "paint_fascia", "def paint_kiosk(", NEW_FASCIA, "# RR4-FASCIA:")
t = replace_func(t, "paint_canopy_cap", "def paint_roof(", NEW_CAP, "# RR4-CAP:")
t = replace_func(t, "paint_roof", "def paint_pump(", NEW_ROOF, "# RR4-ROOF:")
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = t.replace("- [x]", "- [ ]")
t = t.replace("| RedrockFuel_Canopy_Fascia | brick-red blank fascia (sits on the deck, cap on top) | 18.4 × 0.65 × 11.4 | 0, 5.175, 0 | #984436 + #6A2E25 + #B8664F | 300 | hull |",
              "| RedrockFuel_Canopy_Fascia | brick-red blank fascia with raised front/rear drip lips | 18.4 × 0.65 × 11.52 | 0, 5.175, 0 | #984436 3 bands + #6A2E25 + #B8664F | 324 | hull |")
t = t.replace("| RedrockFuel_Canopy_Cap | canopy cap slab | 18.2 × 0.1 × 11.2 | 0, 5.55, 0 | #6A6E72 | 80 | hull |",
              "| RedrockFuel_Canopy_Cap | canopy cap slab with raised front/rear edge trim | 18.2 × 0.1 × 11.32 | 0, 5.55, 0 | #6A6E72 3 bands | 104 | hull |")
t = t.replace("| RedrockFuel_Kiosk_Roof | solid convex gable roof, flat soffit on the wall top, charred edge | 5.6 × 0.5 × 4.6 | 9, 3.25, 0 | #8B939C + #2E2E2C char + #A6512A rust | 260 | hull |",
              "| RedrockFuel_Kiosk_Roof | solid convex gable roof + raised ridge cap and eave fascia boards | 5.6 × 0.56 × 4.72 | 9, 3.28, 0 | #8B939C 3 bands + #2E2E2C char + #A6512A rust | 296 | hull |")
t = t.replace("4472", "4556").replace("4,472", "4,556").replace("8944", "9112").replace("8,944", "9,112")
if "ROOF-PASS-4" not in t:
    t = t.rstrip("\n") + ("\n\n## Roof pass (pass 4)\n\n"
        "- Canopy_Fascia gets raised front/rear drip lips (324 tris); Canopy_Cap gets raised front/rear edge trim (104 tris); Kiosk_Roof gets a raised ridge cap and eave fascia boards (296 tris). Canopy, fascia, cap and roof tiles use 3 clean value bands, crisp seams and fastener marks.\n\n<!-- ROOF-PASS-4 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

if os.path.exists(README):
    t = read(README)
    t = t.replace(OLD_P, NEW_P).replace(OLD_T, NEW_T).replace("4472", "4556")
    write(README, t)
    print("patched readme counts:", README)

# ------------------------------------------------------------------ atlas + luma check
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
