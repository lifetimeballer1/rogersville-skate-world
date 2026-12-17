"""ROOF pass for redrock-fuel (branch model/redrock-fuel).

Run from the repo worktree root:
    python models/fixpass/redrock-fuel/apply4_roof.py

ROOF only: Canopy gets 4 raised under-deck cross beams, Canopy_Fascia gets 4
raised corner trim pilasters, Canopy_Cap gets 4 raised edge trim strips,
Kiosk_Roof gets a raised ridge cap. Clean paint for canopy, fascia, canopy cap
and kiosk roof tiles (3 value bands, crisp seams, fasteners; no hatch, blobs
or wear).
Sync all tri counts 4472 -> 4628, spec rows and README counts.
Idempotent marker ROOF-PASS-4-redrock-fuel.
"""
import ast, importlib.util, math, os, subprocess, sys

BASE = os.path.join("models", "redrock-fuel")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_redrock_fuel.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "redrock-fuel.md")
README = os.path.join("models", "README.md")
PNG = os.path.join(BASE, "redrock-fuel-paint.png")
MARKER = "# ROOF-PASS-4-redrock-fuel"
OLD_T = 4472
NEW_T = 4628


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


# ---------------- layout: rows + roof_extras helper + totals ----------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    reps = [
        ('    ("Canopy", "Paint", (18.0, 0.1, 11.0), (0.0, 4.8, 0.0), "#7E8890", 220, "prism",',
         '    ("Canopy", "Paint", (18.0, 0.14, 11.0), (0.0, 4.78, 0.0), "#7E8890", 268, "prism",'),
        ('    ("Canopy_Fascia", "Paint", (18.4, 0.65, 11.4), (0.0, 5.175, 0.0), "#984436", 300, "prism",',
         '    ("Canopy_Fascia", "Paint", (18.4, 0.70, 11.4), (0.0, 5.20, 0.0), "#984436", 348, "prism",'),
        ('    ("Canopy_Cap", "Paint", (18.2, 0.1, 11.2), (0.0, 5.55, 0.0), "#6A6E72", 80, "prism",',
         '    ("Canopy_Cap", "Paint", (18.24, 0.1, 11.24), (0.0, 5.55, 0.0), "#6A6E72", 128, "prism",'),
        ('    ("Kiosk_Roof", "Paint", (5.6, 0.5, 4.6), (9.0, 3.25, 0.0), "#8B939C", 260, "prism",',
         '    ("Kiosk_Roof", "Paint", (5.6, 0.54, 4.6), (9.0, 3.27, 0.0), "#8B939C", 272, "prism",'),
    ]
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout row anchor missing: " + old[:50])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    HELPER = '''

# ROOF-PASS-4-redrock-fuel: under-deck beams, fascia pilasters, cap trim, ridge cap.
def roof_extras(name):
    boxes = []
    if name == "Canopy":
        for cx in (-6.0, -2.0, 2.0, 6.0):
            boxes.append((cx - 0.10, cx + 0.10, 4.71, 4.75, -5.5, 5.5))
    elif name == "Canopy_Fascia":
        for sx in (-1, 1):
            for sz in (-1, 1):
                x0 = 9.08 if sx > 0 else -9.20
                x1 = 9.20 if sx > 0 else -9.08
                z0 = 5.58 if sz > 0 else -5.70
                z1 = 5.70 if sz > 0 else -5.58
                boxes.append((x0, x1, 4.85, 5.55, z0, z1))
    elif name == "Canopy_Cap":
        boxes = [
            (-9.12, 9.12, 5.50, 5.60, -5.62, -5.60),
            (-9.12, 9.12, 5.50, 5.60, 5.60, 5.62),
            (-9.12, -9.10, 5.50, 5.60, -5.60, 5.60),
            (9.10, 9.12, 5.50, 5.60, -5.60, 5.60),
        ]
    elif name == "Kiosk_Roof":
        boxes = [(6.2, 11.8, 3.50, 3.54, -0.06, 0.06)]
    if not boxes:
        return [], []
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''
    anchor = "DETAIL_PARTS = []\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR layout DETAIL_PARTS anchor missing")
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
    t = t.replace(str(OLD_T), str(NEW_T))
    t = t.replace("8944", "9256")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: base special-cases + roof extras ----------------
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
    new_geom = '''def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        if name == "Canopy":
            vs, fs = gen_prism(prm, (pos[0], 4.80, pos[2]), (18.0, 0.1, 11.0))
        elif name == "Canopy_Fascia":
            vs, fs = gen_prism(prm, (pos[0], 5.175, pos[2]), (18.4, 0.65, 11.4))
        elif name == "Canopy_Cap":
            vs, fs = gen_prism(prm, pos, (18.2, 0.1, 11.2))
        elif name == "Kiosk_Roof":
            vs, fs = gen_prism(prm, (pos[0], 3.25, pos[2]), (5.6, 0.5, 4.6))
        else:
            vs, fs = gen_prism(prm, pos, size)
        ev, ef = L.roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
    raise RuntimeError("unknown kind " + kind)
'''
    if crlf(old_geom, t) not in t:
        raise SystemExit("ERROR build_geom anchor missing")
    t = t.replace(crlf(old_geom, t), crlf(new_geom, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------- precheck: use build_geom (base + roof extras) -------------
t = read(PRECHECK)
if MARKER in t:
    print("skip (already fixed):", PRECHECK)
else:
    old_loop = "bad = 0\nfor p in L.PARTS:\n    name, grp, size, pos, col, tris, kind, prm = p\n    vs, fs = gen_prism(prm, pos, size)"
    new_loop = '''import ast as _ast
_build_src = open(os.path.join(HERE, "build_redrock_fuel.py"), encoding="utf-8").read()
_fns = {n.name: n for n in _ast.parse(_build_src).body if isinstance(n, _ast.FunctionDef)}
_ns = {"L": L, "math": math}
for _fn in ("profile_pts", "centroid", "gen_prism", "build_geom"):
    exec(compile(_ast.Module(body=[_fns[_fn]], type_ignores=[]), "build_redrock_fuel.py", "exec"), _ns)

def geom(p):
    return _ns["build_geom"](p)

bad = 0
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = geom(p)'''
    if crlf(old_loop, t) not in t:
        raise SystemExit("ERROR precheck loop anchor missing")
    t = t.replace(crlf(old_loop, t), crlf(new_loop, t), 1)
    t = t.replace("gen_prism(p[7], p[3], p[2])[0]", "geom(p)[0]")
    t = MARKER + "\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# ---------------- paint: clean canopy, fascia, canopy cap, roof -------------
NEW_CANOPY = '''def paint_canopy(t, col, rng):
    # ROOF-PASS-4: 3 clean value bands, crisp deck seams and fasteners.
    light = mix(col, (214, 222, 228), 0.42)
    dark = mix(col, (52, 60, 68), 0.42)
    deep = mix(col, (34, 40, 46), 0.55)
    st_l = mix(col, light, 0.55)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(1, 9):
        u = k / 9.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.35), 1.3)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], st_l, 0.9)
    for v in (0.33, 0.66):
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.30), 1.4)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], st_l, 0.9)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94),
                     (0.50, 0.06), (0.50, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, st_l)


'''

NEW_FASCIA = '''def paint_fascia(t, col, rng):
    # ROOF-PASS-4: 3 clean value bands, crisp trim, ribs, seams and fasteners.
    light = mix(col, BRICK_L, 0.62)
    dark = mix(col, BRICK_D, 0.62)
    deep = mix(BRICK_D, (36, 14, 10), 0.50)
    primer = mix(BRICK_L, (232, 212, 190), 0.42)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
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
    for (fu, fv) in ((0.05, 0.05), (0.95, 0.05), (0.05, 0.95), (0.95, 0.95),
                     (0.30, 0.05), (0.70, 0.05), (0.30, 0.95), (0.70, 0.95)):
        t.rect(fu - 0.010, fv - 0.012, fu + 0.010, fv + 0.012, deep)
        t.rect(fu - 0.006, fv - 0.007, fu + 0.004, fv + 0.004, primer)


'''

NEW_CAP = '''def paint_canopy_cap(t, col, rng):
    # ROOF-PASS-4: 3 clean value bands, crisp cap seams and fasteners.
    light = mix(col, (196, 204, 212), 0.42)
    dark = mix(col, (42, 46, 50), 0.42)
    deep = mix(col, (26, 30, 34), 0.55)
    st_l = mix(col, light, 0.55)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(1, 10):
        u = k / 10.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.30), 1.2)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], st_l, 0.8)
    t.line([(0.0, 0.5), (1.0, 0.5)], mix(dark, deep, 0.30), 1.4)
    t.line([(0.0, 0.512), (1.0, 0.512)], st_l, 0.9)
    for (fu, fv) in ((0.05, 0.05), (0.95, 0.05), (0.05, 0.95), (0.95, 0.95),
                     (0.50, 0.05), (0.50, 0.95)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, st_l)


'''

NEW_ROOF = '''def paint_roof(t, col, rng):
    # ROOF-PASS-4: 3 clean value bands, crisp standing seams, charred edge.
    light = mix(col, (226, 232, 236), 0.45)
    dark = mix(col, (58, 66, 76), 0.42)
    deep = mix(col, (36, 42, 50), 0.50)
    st_l = mix(col, light, 0.55)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(1, 9):
        u = k / 9.0
        t.line([(u, 0.0), (u, 1.0)], mix(dark, deep, 0.30), 1.5)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], st_l, 0.9)
    t.poly([(0.80, 0.0), (1.0, 0.0), (1.0, 1.0), (0.86, 1.0), (0.90, 0.72), (0.83, 0.44), (0.87, 0.18)],
           SCORCH)
    t.poly([(0.0, 0.88), (0.62, 0.90), (0.86, 0.86), (1.0, 0.88), (1.0, 1.0), (0.0, 1.0)], SCORCH)
    t.rect(0.0, 0.0, 0.80, 0.035, mix(light, (255, 255, 250), 0.30))
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94),
                     (0.50, 0.06), (0.50, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, st_l)


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_canopy", NEW_CANOPY), ("paint_fascia", NEW_FASCIA),
                         ("paint_canopy_cap", NEW_CAP), ("paint_roof", NEW_ROOF)):
        s = t.index("def " + fname + "(")
        e = t.find("\ndef ", s + 5)
        if e == -1:
            raise SystemExit("ERROR next def missing after " + fname)
        t = t[:s] + newfn + t[e + 1:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# ---------------- spec rows + budget ----------------------------------------
t = read(SPEC)
if "ROOF-PASS-4-redrock-fuel" not in t:
    reps = [
        ("| RedrockFuel_Canopy | flat canopy soffit deck (under the fascia) | 18 × 0.1 × 11 | 0, 4.8, 0 | #7E8890 | 220 | hull |",
         "| RedrockFuel_Canopy | flat canopy soffit deck with 4 raised under-deck beams | 18 × 0.14 × 11 | 0, 4.78, 0 | #7E8890 | 268 | hull |"),
        ("| RedrockFuel_Canopy_Fascia | brick-red blank fascia (sits on the deck, cap on top) | 18.4 × 0.65 × 11.4 | 0, 5.175, 0 | #984436 + #6A2E25 + #B8664F | 300 | hull |",
         "| RedrockFuel_Canopy_Fascia | brick-red blank fascia with 4 raised corner pilasters | 18.4 × 0.70 × 11.4 | 0, 5.20, 0 | #984436 + #6A2E25 + #B8664F | 348 | hull |"),
        ("| RedrockFuel_Canopy_Cap | canopy cap slab | 18.2 × 0.1 × 11.2 | 0, 5.55, 0 | #6A6E72 | 80 | hull |",
         "| RedrockFuel_Canopy_Cap | canopy cap slab with 4 raised edge trim strips | 18.24 × 0.1 × 11.24 | 0, 5.55, 0 | #6A6E72 | 128 | hull |"),
        ("| RedrockFuel_Kiosk_Roof | solid convex gable roof, flat soffit on the wall top, charred edge | 5.6 × 0.5 × 4.6 | 9, 3.25, 0 | #8B939C + #2E2E2C char + #A6512A rust | 260 | hull |",
         "| RedrockFuel_Kiosk_Roof | solid convex gable roof with raised ridge cap, charred edge | 5.6 × 0.54 × 4.6 | 9, 3.27, 0 | #8B939C + #2E2E2C char + #A6512A rust | 272 | hull |"),
        ("paint tris 4472 / cap 6000; ink tris 4472; total 8944 / cap 20000",
         "paint tris 4628 / cap 6000; ink tris 4628; total 9256 / cap 20000"),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-4-redrock-fuel -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README counts ---------------------------------------------
t = read(README)
if "ROOF-PASS-4-redrock-fuel" not in t:
    reps = [
        ("28-part, 4,472-tri budget", "28-part, 4,628-tri budget"),
        ("| 4,472 | 4,472 | 8,944 | 28/28 | 0 | 0 | 2 | 1024 |",
         "| 4,628 | 4,628 | 9,256 | 28/28 | 0 | 0 | 2 | 1024 |"),
        ("`Canopy` 220 (flat soffit\n  deck 18 x 0.1 x 11 m, y 4.75..4.85)",
         "`Canopy` 268 (flat soffit\n  deck 18 x 0.14 x 11 m, y 4.71..4.85, 4 raised under-deck beams)"),
        ("`Canopy_Fascia` 300 (brick-red blank\n  fascia 18.4 x 0.65 x 11.4 m, y 4.85..5.50, raised trim bands + recessed\n  ribbed field)",
         "`Canopy_Fascia` 348 (brick-red blank\n  fascia 18.4 x 0.70 x 11.4 m, y 4.85..5.55, raised trim bands + recessed\n  ribbed field + 4 raised corner pilasters)"),
        ("`Canopy_Cap` 80 (18.2 x 0.1 x 11.2 m seated on the fascia top,\n  y 5.50..5.60)",
         "`Canopy_Cap` 128 (18.24 x 0.1 x 11.24 m seated on the fascia top,\n  y 5.50..5.60, 4 raised edge trim strips)"),
        ("`Kiosk_Roof`\n  260 (solid 5.6 x 0.5 x 4.6 m convex gable with flat soffit on the wall top\n  y 3.0 and 3 standing seams)",
         "`Kiosk_Roof`\n  272 (solid 5.6 x 0.54 x 4.6 m convex gable with flat soffit on the wall top\n  y 3.0, 3 standing seams and a raised ridge cap)"),
        ("Total 4,472 = spec budget exactly", "Total 4,628 = spec budget exactly"),
        ("2,292\n  source verts, 4,472 ink tris", "2,396\n  source verts, 4,628 ink tris"),
        ("4,472-tri budget (all 28 parts hull)", "4,628-tri budget (all 28 parts hull)"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-4-redrock-fuel -->\n"
    write(README, t)
    print("patched:", README)

# ---------------- atlas rebuild + luma lift ---------------------------------
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy]
        l601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l601 < 42.0 or l709 < 42.0:
            k = int(math.ceil(max(42.0 - l601, 42.0 - l709)))
            px[xx, yy] = (min(255, r0 + k), min(255, g0 + k), min(255, b0 + k))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR atlas luma %.2f" % mn)

# ---------------- validate geometry / AABB / tris ---------------------------
spec_l = importlib.util.spec_from_file_location("redrock_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
mod = ast.Module(body=[fn["profile_pts"], fn["centroid"], fn["gen_prism"], fn["build_geom"]], type_ignores=[])
ns = {"L": L, "math": math}
exec(compile(mod, BUILD, "exec"), ns)
for nm in ("Canopy", "Canopy_Fascia", "Canopy_Cap", "Kiosk_Roof"):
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
verts = 0; total = 0
for pp in L.PARTS:
    vs, fs = ns["build_geom"](pp)
    verts += len(vs); total += sum(len(f) - 2 for f in fs)
print("OK total paint tris", total, "src verts", verts)
if total != NEW_T:
    raise SystemExit("ERROR total paint tris %d != %d" % (total, NEW_T))
print("done")
