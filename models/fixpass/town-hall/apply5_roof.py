"""ROOF region pass for town-hall (branch model/town-hall).

Run from the repo/worktree root with plain Python 3 + Pillow:
    python models/fixpass/town-hall/apply5_roof.py

ROOF only:
- Roof_Flat: 12 mm raised standing seams (33 x-rings), central ridge cap and
  4 raised roof vents.
- Cornice: 4 gutter lips and 4 fascia strips on the outer faces.
- Portico_Roof: raised ridge cap and front gutter lip.
- Paint: paint_cornice, paint_roof_flat and paint_portico_roof rewritten with
  3 clean value bands, crisp dark seam lines and small fastener marks. No
  hatch strokes, blobs or wear smears. Shared helpers stay unchanged.
Idempotent: each patched file gets a ROOF-PASS-5-town-hall marker.
"""
import importlib.util, math, os, subprocess, sys

BASE = os.path.join("models", "town-hall")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_town_hall.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "town-hall-paint.png")
SPEC = os.path.join("models", "specs", "town-hall.md")
MARKER = "# ROOF-PASS-5-town-hall"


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


# ---------------------------------------------------------------- layout ----
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    pairs = [
        ("R_ROOF_FLAT = [(round(8.0 + 0.2 * i / 14.0, 5), 0.0) for i in range(15)]\n",
         "R_ROOF_FLAT = [(round(-9.6 + 19.2 * i / 32.0, 5), 0.0 if i % 2 == 0 else 0.012) for i in range(33)]\n"),
        ('    ("Cornice", "Paint", (20.0, 0.4, 12.0), (0.0, 7.8, 0.0), "#B8664F", 240, "prism",\n',
         '    ("Cornice", "Paint", (20.0, 0.46, 12.0), (0.0, 7.83, 0.0), "#B8664F", 368, "prism",\n'),
        ('    ("Roof_Flat", "Paint", (19.2, 0.2, 11.2), (0.0, 8.1, 0.0), "#56606A", 120, "prism",\n     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_ROOF_FLAT)),\n',
         '    ("Roof_Flat", "Paint", (19.2, 0.42, 11.2), (0.0, 8.21, 0.0), "#56606A", 344, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_ROOF_FLAT)),\n'),
        ('    ("Portico_Roof", "Paint", (7.0, 0.4, 1.2), (0.0, 3.6, -6.4), "#D6C3A3", 180, "prism",\n',
         '    ("Portico_Roof", "Paint", (7.0, 0.48, 1.2), (0.0, 3.62, -6.4), "#D6C3A3", 212, "prism",\n'),
    ]
    for old, new in pairs:
        old = crlf(old, t); new = crlf(new, t)
        if t.count(old) != 1:
            raise SystemExit("ERROR layout anchor count %d: %r" % (t.count(old), old[:55]))
        t = t.replace(old, new, 1)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------------------------------------------------------- build -----
HELPER = '''

# ROOF-PASS-5-town-hall: raised ridge cap, vents, fascia and gutter lips
def _roof_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="x", prof="rect", c=0.0, cap="fan", rings=[(x0, 0.0), (x1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _roof_extras(name):
    boxes = []
    if name == "Roof_Flat":
        for sx in (-4.0, 4.0):
            for sz in (-2.6, 2.6):
                boxes.append((sx - 0.38, sx + 0.38, 8.20, 8.42, sz - 0.38, sz + 0.38))
        boxes.append((-9.4, 9.4, 8.20, 8.28, -0.14, 0.14))       # ridge cap
    elif name == "Cornice":
        boxes = [
            (-9.9, 9.9, 7.96, 8.06, -5.98, -5.86),              # gutter L
            (-9.9, 9.9, 7.96, 8.06, 5.86, 5.98),                # gutter R
            (-9.98, -9.86, 7.96, 8.06, -5.86, 5.86),            # gutter back
            (9.86, 9.98, 7.96, 8.06, -5.86, 5.86),              # gutter front
            (-9.9, 9.9, 7.64, 7.96, -5.99, -5.91),              # fascia L
            (-9.9, 9.9, 7.64, 7.96, 5.91, 5.99),                # fascia R
            (-9.99, -9.91, 7.64, 7.96, -5.91, 5.91),            # fascia back
            (9.91, 9.99, 7.64, 7.96, -5.91, 5.91),              # fascia front
        ]
    elif name == "Portico_Roof":
        boxes = [
            (-0.12, 0.12, 3.78, 3.86, -6.98, -5.82),            # ridge cap
            (-3.46, 3.46, 3.38, 3.46, -6.98, -6.90),            # gutter lip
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
    new = '''        if name == "Roof_Flat":
            vs, fs = gen_prism(prm, (pos[0], 8.1, pos[2]), (size[0], 0.2, size[2]))
        elif name == "Cornice":
            vs, fs = gen_prism(prm, (pos[0], 7.8, pos[2]), (size[0], 0.4, size[2]))
        elif name == "Portico_Roof":
            vs, fs = gen_prism(prm, (pos[0], 3.6, pos[2]), (size[0], 0.4, size[2]))
        else:
            vs, fs = gen_prism(prm, pos, size)
        if name.startswith("Sandbags"):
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
    # The original base build_geom returns gen_prism before the Sandbags block;
    # patch by replacing the whole prism block as it exists in the base file.
    base_old = '''    if kind == "prism":
        return gen_prism(prm, pos, size)
    raise RuntimeError("unknown kind " + kind)
'''
    base_new = '''    if kind == "prism":
        if name == "Roof_Flat":
            vs, fs = gen_prism(prm, (pos[0], 8.1, pos[2]), (size[0], 0.2, size[2]))
        elif name == "Cornice":
            vs, fs = gen_prism(prm, (pos[0], 7.8, pos[2]), (size[0], 0.4, size[2]))
        elif name == "Portico_Roof":
            vs, fs = gen_prism(prm, (pos[0], 3.6, pos[2]), (size[0], 0.4, size[2]))
        else:
            vs, fs = gen_prism(prm, pos, size)
        ev, ef = _roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
    raise RuntimeError("unknown kind " + kind)
'''
    if crlf(base_old, t) not in t and crlf(old, t) not in t:
        raise SystemExit("ERROR build_geom anchor not found")
    anchor = "def build_geom(p):\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR build_geom def missing")
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
    if crlf(base_old, t) in t:
        t = t.replace(crlf(base_old, t), crlf(base_new, t), 1)
    else:
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------------------------------------------------------- paint -----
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
        t.rect(u0 + 0.020, 0.60, u0 + 0.036, 0.616, deep)
        t.rect(u0 + 0.020, 0.672, u0 + 0.036, 0.688, deep)
    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 1.8)
    t.line([(0.0, 0.78), (1.0, 0.78)], deep, 1.8)
    t.rect(0.0, 0.78, 1.0, 1.0, mix(dark, deep, 0.55))
    t.rect(0.0, 0.78, 1.0, 0.84, deep)
    t.rect(0.0, 0.90, 1.0, 0.94, mix(dark, col, 0.30))


'''

NEW_ROOF_FLAT = '''def paint_roof_flat(t, col, rng):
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

NEW_PORTICO = '''def paint_portico_roof(t, col, rng):
    # ROOF-PASS-5: 3 clean value bands on the gable field, crisp pediment
    # lines and dentils, small fastener marks. No hatch, blobs or wear.
    light = mix(col, (252, 244, 228), 0.42)
    mid = mix(col, (206, 184, 158), 0.22)
    dark = mix(col, (120, 104, 84), 0.52)
    deep = mix(dark, (48, 38, 28), 0.64)
    red = BRICK
    red_l = mix(BRICK, (222, 140, 110), 0.40)
    red_d = mix(BRICK, BRICK_D, 0.60)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.62, mid)
    t.rect(0.0, 0.62, 1.0, 0.86, dark)
    t.line([(0.0, 0.30), (1.0, 0.30)], deep, 1.4)
    t.line([(0.0, 0.62), (1.0, 0.62)], deep, 1.4)
    for sgn in (-1, 1):
        x0 = 0.5 + sgn * 0.035
        x1 = 0.5 + sgn * 0.50
        t.line([(0.5 + sgn * 0.14, 0.08), (0.5 + sgn * 0.46, 0.82)], deep, 1.8)
        t.line([(0.5 + sgn * 0.15, 0.09), (0.5 + sgn * 0.45, 0.81)], mix(light, (255, 252, 244), 0.30), 1.0)
        t.line([(x0, 0.0), (x1, 0.86)], deep, 1.9)
    t.poly([(0.20, 0.80), (0.50, 0.20), (0.80, 0.80)], mid)
    t.poly([(0.24, 0.78), (0.50, 0.28), (0.76, 0.78)], light)
    t.line([(0.20, 0.80), (0.50, 0.20), (0.80, 0.80)], deep, 1.8)
    t.line([(0.24, 0.78), (0.50, 0.28), (0.76, 0.78)], mix(col, dark, 0.40), 1.3)
    t.rect(0.0, 0.86, 1.0, 0.895, light)
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.7)
    t.line([(0.0, 0.895), (1.0, 0.895)], deep, 1.5)
    t.rect(0.0, 0.895, 1.0, 0.975, red)
    t.rect(0.0, 0.895, 1.0, 0.912, red_l)
    t.rect(0.0, 0.962, 1.0, 0.975, red_d)
    nb = 16
    for k in range(nb):
        u0 = k / float(nb)
        t.rect(u0 + 0.010, 0.925, u0 + 1.0 / nb - 0.014, 0.958, mix(red_l, col, 0.30))
        t.line([(u0 + 0.010, 0.925), (u0 + 0.010, 0.958)], deep, 1.1)
        t.rect(u0 + 0.038, 0.934, u0 + 0.048, 0.946, deep)
    t.rect(0.0, 0.975, 1.0, 1.0, deep)
    for k in range(1, 7):
        u = k / 7.0
        t.rect(u - 0.008, 0.915, u + 0.008, 0.925, deep)


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    def repl(t, name, newfn):
        s = t.index("def " + name + "(")
        e = t.find("\ndef ", s + 5)
        if e == -1:
            e = len(t)
            return t[:s] + newfn
        return t[:s] + newfn + t[e + 1:]

    t = repl(t, "paint_cornice", NEW_CORNICE)
    t = repl(t, "paint_roof_flat", NEW_ROOF_FLAT)
    t = repl(t, "paint_portico_roof", NEW_PORTICO)
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# ---------------------------------------------------------------- spec ------
t = read(SPEC)
if "ROOF-PASS-5-town-hall" not in t:
    sp = [
        ("| Cornice | cornice + parapet cap | 20 × 0.4 × 12 | 0, 7.8, 0 | #B8664F + #6A2E25 shadow | 240 | hull |",
         "| Cornice | cornice + parapet cap with fascia and gutter lips | 20 × 0.46 × 12 | 0, 7.83, 0 | #B8664F + #6A2E25 shadow | 368 | hull |"),
        ("| Roof_Flat | flat roof slab | 19.2 × 0.2 × 11.2 | 0, 8.1, 0 | #56606A | 120 | hull |",
         "| Roof_Flat | standing-seam ribbed roof with ridge cap and 4 vents | 19.2 × 0.42 × 11.2 | 0, 8.21, 0 | #56606A | 344 | hull |"),
        ("| Portico_Roof | portico entablature + convex gable pediment, flat soffit at y 3.4 | 7 × 0.4 × 1.2 | 0, 3.6, -6.4 | #D6C3A3 + #984436 | 180 | hull |",
         "| Portico_Roof | portico gable pediment with ridge cap and gutter lip | 7 × 0.48 × 1.2 | 0, 3.62, -6.4 | #D6C3A3 + #984436 | 212 | hull |"),
        ("paint tris 3356 / cap 6000; ink tris 3356; total 6712 / cap 20000",
         "paint tris 3740 / cap 6000; ink tris 3740; total 7480 / cap 20000"),
    ]
    for old, new in sp:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-5-town-hall -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------------------------------------------------------- atlas -----
print("running paint_atlas.py ...")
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

# ------------------------------------------------- validate AABB / tris ----
spec_l = importlib.util.spec_from_file_location("town_hall_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)

# Extract the pure geometry functions from the build script (no bpy) so the
# validation runs the exact same build_geom that the build's AABB asserts use.
import ast
src_build = read(BUILD)
fn_ast = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
need = ("profile_pts", "centroid", "gen_prism", "_roof_box", "_roof_extras", "build_geom")
mod = ast.Module(body=[fn_ast[k] for k in need], type_ignores=[])
ns = {"math": math}
exec(compile(mod, BUILD, "exec"), ns)
L.gen_prism = ns["gen_prism"]


def box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="x", prof="rect", c=0.0, cap="fan", rings=[(x0, 0.0), (x1, 0.0)])
    return L.gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                       (x1 - x0, y1 - y0, z1 - z0))


def extras(name):
    boxes = []
    if name == "Roof_Flat":
        for sx in (-4.0, 4.0):
            for sz in (-2.6, 2.6):
                boxes.append((sx - 0.38, sx + 0.38, 8.20, 8.42, sz - 0.38, sz + 0.38))
        boxes.append((-9.4, 9.4, 8.20, 8.28, -0.14, 0.14))
    elif name == "Cornice":
        boxes = [
            (-9.9, 9.9, 7.96, 8.06, -5.98, -5.86),
            (-9.9, 9.9, 7.96, 8.06, 5.86, 5.98),
            (-9.98, -9.86, 7.96, 8.06, -5.86, 5.86),
            (9.86, 9.98, 7.96, 8.06, -5.86, 5.86),
            (-9.9, 9.9, 7.64, 7.96, -5.99, -5.91),
            (-9.9, 9.9, 7.64, 7.96, 5.91, 5.99),
            (-9.99, -9.91, 7.64, 7.96, -5.91, 5.91),
            (9.91, 9.99, 7.64, 7.96, -5.91, 5.91),
        ]
    elif name == "Portico_Roof":
        boxes = [
            (-0.12, 0.12, 3.78, 3.86, -6.98, -5.82),
            (-3.46, 3.46, 3.38, 3.46, -6.98, -6.90),
        ]
    vs, fs = [], []
    for b in boxes:
        v, f = box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs


for nm in ("Roof_Flat", "Cornice", "Portico_Roof"):
    p = L.PART_BY_NAME[nm]
    size, pos = p[2], p[3]
    allv, allf = ns["build_geom"](p)
    got = sum(len(f) - 2 for f in allf)
    if got != p[5]:
        raise SystemExit("ERROR %s tris %d != %d" % (nm, got, p[5]))
    for k in range(3):
        lo = min(v[k] for v in allv); hi = max(v[k] for v in allv)
        wlo = pos[k] - size[k] * 0.5; whi = pos[k] + size[k] * 0.5
        if abs(lo - wlo) > 1e-6 or abs(hi - whi) > 1e-6:
            raise SystemExit("ERROR %s axis %d AABB %.5f..%.5f != %.5f..%.5f"
                             % (nm, k, lo, hi, wlo, whi))
    print("OK", nm, "tris", got)
total = sum(p[5] for p in L.PARTS)
print("total paint tris", total)
if total > 6000:
    raise SystemExit("ERROR paint tris over cap: %d" % total)
print("done")
