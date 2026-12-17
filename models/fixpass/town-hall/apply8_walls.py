"""WALLS and TRIM pass for town-hall (branch model/town-hall).

Run after apply5_roof.py, apply6_doors.py and apply7_asserts.py:
    python models/fixpass/town-hall/apply8_walls.py

WALLS/TRIM only:
- Body: 4 corner boards raised 16 mm, plinth/skirt band at base and fascia/eave
  band under the cornice (12 boxes, 16 mm proud; all inside new AABB).
- Col_L1/L2/R1/R2: raised square base and capital blocks.
- Repaint wall/trim tiles (Foundation, Body, Belt_Course, columns) with 3 clean
  value bands, crisp dark joints/seams and small fastener marks; no hatch,
  blobs or wear. Shared helpers untouched.
- Sync build/layout/spec/README tri counts (4232 -> 4472) and finalize asserts.
Idempotent marker WALLS-PASS-8-town-hall.
"""
import ast, importlib.util, math, os, subprocess, sys

LAYOUT = os.path.join("models", "town-hall", "build", "layout.py")
BUILD = os.path.join("models", "town-hall", "build", "build_town_hall.py")
ATLAS = os.path.join("models", "town-hall", "build", "paint_atlas.py")
SPEC = os.path.join("models", "specs", "town-hall.md")
README = os.path.join("models", "README.md")
PRECHECK = os.path.join("models", "town-hall", "build", "precheck_layout.py")
PNG = os.path.join("models", "town-hall", "town-hall-paint.png")
MARKER = "# WALLS-PASS-8-town-hall"
NEW_T = 4472
OLD_T = 4232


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


# layout: Body and column rows
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    pairs = [
        ("COL_SIZE = (0.28, 2.8, 0.28)\n", "COL_SIZE = (0.36, 2.8, 0.36)\n"),
        ('    ("Body", "Paint", (19.6, 7.0, 11.6), (0.0, 4.1, 0.0), "#984436", 480, "prism",\n',
         '    ("Body", "Paint", (19.632, 7.0, 11.632), (0.0, 4.1, 0.0), "#984436", 624, "prism",\n'),
    ]
    for side, cx in (("L1", -2.7), ("L2", -1.9), ("R1", 1.9), ("R2", 2.7)):
        old = '    ("Col_%s", "Paint", COL_SIZE, (%s, 2.0, -6.05), "#D6C3A3", 60, "prism",\n' % (side, cx)
        new = '    ("Col_%s", "Paint", COL_SIZE, (%s, 2.0, -6.05), "#D6C3A3", 84, "prism",\n' % (side, cx)
        pairs.append((old, new))
    for old, new in pairs:
        old = crlf(old, t); new = crlf(new, t)
        if t.count(old) != 1:
            raise SystemExit("ERROR layout anchor %d: %r" % (t.count(old), old[:55]))
        t = t.replace(old, new, 1)
    t = t.replace(str(OLD_T), str(NEW_T))
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# build: wall extras helper + column base prism special case + calls
HELPER = '''

# WALLS-PASS-8-town-hall: corner boards, plinth, eave fascia, column bases/caps
def _wall_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="x", prof="rect", c=0.0, cap="flat", rings=[(x0, 0.0), (x1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _wall_extras(name):
    boxes = []
    if name == "Body":
        for sx in (-1, 1):
            for sz in (-1, 1):
                xa, xb = sorted((sx * 9.696, sx * 9.816))
                za, zb = sorted((sz * 5.696, sz * 5.816))
                boxes.append((xa, xb, 0.60, 7.60, za, zb))          # corner board
        for y0, y1 in ((0.60, 0.76), (7.36, 7.60)):                  # plinth + eave band
            boxes += [
                (-9.816, 9.816, y0, y1, -5.816, -5.696),
                (-9.816, 9.816, y0, y1, 5.696, 5.816),
                (-9.816, -9.696, y0, y1, -5.696, 5.696),
                (9.696, 9.816, y0, y1, -5.696, 5.696),
            ]
    elif name in ("Col_L1", "Col_L2", "Col_R1", "Col_R2"):
        cx = {"Col_L1": -2.7, "Col_L2": -1.9, "Col_R1": 1.9, "Col_R2": 2.7}[name]
        boxes = [
            (cx - 0.18, cx + 0.18, 0.60, 0.76, -6.23, -5.87),       # base
            (cx - 0.18, cx + 0.18, 3.24, 3.40, -6.23, -5.87),       # capital
        ]
    vs, fs = [], []
    for b in boxes:
        v, f = _wall_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''

t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    if "def _doorwin_extras(" not in t:
        raise SystemExit("ERROR: run apply5, apply6 and apply7 before apply8")
    anchor = "def build_geom(p):\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR build_geom def missing")
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
    old_else = "        else:\n            vs, fs = gen_prism(prm, pos, size)\n"
    new_else = '''        elif name in ("Col_L1", "Col_L2", "Col_R1", "Col_R2"):
            vs, fs = gen_prism(prm, pos, (0.28, 2.8, 0.28))
        else:
            vs, fs = gen_prism(prm, pos, size)
'''
    if crlf(old_else, t) not in t:
        raise SystemExit("ERROR build else anchor missing")
    t = t.replace(crlf(old_else, t), crlf(new_else, t), 1)
    old_tail = '''        ev, ef = _doorwin_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    new_tail = '''        ev, ef = _doorwin_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = _wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    if crlf(old_tail, t) not in t:
        raise SystemExit("ERROR build extras tail anchor missing")
    t = t.replace(crlf(old_tail, t), crlf(new_tail, t), 1)
    t = t.replace(str(OLD_T), str(NEW_T))
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# paint: clean foundation, body, belt, columns
NEW_FOUND = '''def paint_foundation(t, col, rng):
    # WALLS-PASS-8: 3 clean value bands, crisp block joints, fasteners.
    light = mix(col, (212, 200, 184), 0.44)
    mid = mix(col, (156, 142, 124), 0.22)
    dark = mix(col, CONC_D, 0.56)
    deep = mix(CONC_D, (34, 28, 24), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)
    for k in range(1, 4):
        v = k / 4.0
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
    for k in range(8):
        u = k / 8.0
        t.line([(u, 0.06), (u, 1.0)], deep, 1.5)
        t.line([(u + 0.006, 0.06), (u + 0.006, 0.72)], mix(light, (255, 255, 250), 0.22), 1.0)
        for v in (0.18, 0.44, 0.84):
            t.rect(u + 0.022, v - 0.010, u + 0.040, v + 0.010, deep)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)


'''

NEW_BODY = '''def paint_body(t, col, rng):
    # WALLS-PASS-8: 3 clean brick value bands, crisp courses, fasteners.
    light = mix(col, (216, 148, 118), 0.44)
    mid = mix(col, (156, 76, 58), 0.22)
    dark = mix(col, BRICK_D, 0.56)
    deep = mix(BRICK_D, (46, 20, 14), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    for k in range(1, 16):
        v = k / 16.0
        t.line([(0.0, v), (1.0, v)], deep, 1.2)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(light, (255, 240, 224), 0.20), 0.8)
    for r in range(16):
        v0 = r / 16.0; v1 = (r + 1) / 16.0
        shift = 0.5 if r % 2 else 0.0
        for k in range(8):
            u = (k + shift) / 8.0
            if u > 1.0:
                continue
            t.line([(u, v0), (u, v1)], deep, 1.1)
        for k in range(4):
            u = (k + (0.5 if r % 2 else 0.0)) / 4.0
            if 0.0 < u < 1.0:
                t.rect(u - 0.010, v0 + 0.028, u + 0.010, v0 + 0.046, deep)
                t.rect(u - 0.006, v0 + 0.032, u + 0.006, v0 + 0.042, light)
    t.rect(0.0, 0.0, 1.0, 0.035, deep)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)


'''

NEW_BELT = '''def paint_belt(t, col, rng):
    # WALLS-PASS-8: 3 clean stone value bands, crisp joints, fasteners.
    light = mix(col, (250, 240, 218), 0.44)
    mid = mix(col, (190, 168, 138), 0.24)
    dark = mix(col, (122, 104, 80), 0.52)
    deep = mix(dark, (48, 38, 28), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.08, light)
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.7)
    t.rect(0.0, 0.86, 1.0, 1.0, dark)
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.7)
    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 1.4)
    for k in range(10):
        u = k / 10.0
        t.line([(u, 0.08), (u, 1.0)], deep, 1.4)
        t.line([(u + 0.007, 0.08), (u + 0.007, 0.86)], mix(light, (255, 255, 250), 0.22), 0.9)
        t.rect(u + 0.028, 0.64, u + 0.044, 0.674, deep)


'''

NEW_COLUMN = '''def paint_column(t, col, rng):
    # WALLS-PASS-8: 3 clean stone value bands, crisp flutes and base/cap bands.
    light = mix(col, (250, 242, 224), 0.44)
    mid = mix(col, (190, 170, 142), 0.24)
    dark = mix(col, (124, 106, 82), 0.52)
    deep = mix(dark, (48, 38, 28), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.08, light)
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.7)
    t.rect(0.0, 0.90, 1.0, 1.0, dark)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.7)
    for k in range(1, 6):
        u = k / 6.0
        t.line([(u, 0.08), (u, 0.90)], deep, 1.5)
        t.line([(u + 0.010, 0.08), (u + 0.010, 0.90)], mix(light, (255, 255, 250), 0.24), 1.0)
        for v in (0.18, 0.50, 0.80):
            t.rect(u + 0.024, v - 0.012, u + 0.046, v + 0.012, deep)
    t.rect(0.0, 0.08, 1.0, 0.12, deep)


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    def repl(t, name, newfn):
        s = t.index("def " + name + "(")
        e = t.find("\ndef ", s + 5)
        if e == -1:
            return t[:s] + newfn
        return t[:s] + newfn + t[e + 1:]

    t = repl(t, "paint_foundation", NEW_FOUND)
    t = repl(t, "paint_body", NEW_BODY)
    t = repl(t, "paint_belt", NEW_BELT)
    t = repl(t, "paint_column", NEW_COLUMN)
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# spec rows and budget
t = read(SPEC)
if "WALLS-PASS-8-town-hall" not in t:
    sp = [
        ("| Body | red-brick box, two storeys | 19.6 × 7 × 11.6 | 0, 4.1, 0 | #984436 + #6A2E25 brick courses | 480 | hull |",
         "| Body | red-brick box with corner boards, plinth and eave fascia trim | 19.632 × 7 × 11.632 | 0, 4.1, 0 | #984436 + #6A2E25 brick courses | 624 | hull |"),
    ]
    for side, cx in (("L1", "-2.7"), ("L2", "-1.9"), ("R1", "1.9"), ("R2", "2.7")):
        old = ("| Col_%s | column, 8-sided | 0.28 × 2.8 × 0.28 | %s, 2, -6.05 | #D6C3A3 | 60 | hull |"
               % (side, cx))
        new = ("| Col_%s | column, 8-sided, raised base and capital | 0.36 × 2.8 × 0.36 | %s, 2, -6.05 | #D6C3A3 | 84 | hull |"
               % (side, cx))
        sp.append((old, new))
    sp.append(("paint tris 4232 / cap 6000; ink tris 4232; total 8464 / cap 20000",
               "paint tris 4472 / cap 6000; ink tris 4472; total 8944 / cap 20000"))
    for old, new in sp:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-8-town-hall -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# README counts
t = read(README)
if "WALLS-PASS-8-town-hall" not in t:
    reps = [
        ("paint 4,232 tris (cap 6,000), ink 4,232 tris, total 8,464",
         "paint 4,472 tris (cap 6,000), ink 4,472 tris, total 8,944"),
        ("`source_tris=4232`", "`source_tris=4472`"),
        ("summing 4,232", "summing 4,472"),
        ("src 2,286 verts / 4,232 tris", "src 2,446 verts / 4,472 tris"),
    ]
    for old, new in reps:
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-8-town-hall -->\n"
    write(README, t)
    print("patched:", README)
# precheck: include wall geometry helpers in its build_geom extraction
t = read(PRECHECK)
if "WALLS-PASS-8-town-hall" not in t:
    old_need = '         "_dw_box", "_doorwin_extras", "build_geom")'
    new_need = '         "_dw_box", "_doorwin_extras", "_wall_box", "_wall_extras", "build_geom")'
    old_need = crlf(old_need, t); new_need = crlf(new_need, t)
    if t.count(old_need) != 1:
        raise SystemExit("ERROR precheck need anchor")
    t = t.replace(old_need, new_need, 1)
    t = MARKER + "\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# regenerate atlas and enforce luma floor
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

# validate geometry against AABB + tri rows (no Blender needed)
spec_l = importlib.util.spec_from_file_location("town_hall_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
need = ("profile_pts", "centroid", "gen_prism", "_roof_box", "_roof_extras",
        "_dw_box", "_doorwin_extras", "_wall_box", "_wall_extras", "build_geom")
mod = ast.Module(body=[fn[k] for k in need], type_ignores=[])
ns = {"math": math}
exec(compile(mod, BUILD, "exec"), ns)
for nm in ("Body", "Col_L1", "Col_L2", "Col_R1", "Col_R2"):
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
verts = 0; total = 0
for p in L.PARTS:
    vs, fs = ns["build_geom"](p)
    verts += len(vs); total += sum(len(f) - 2 for f in fs)
print("total paint tris", total, "src verts", verts)
if total != NEW_T:
    raise SystemExit("ERROR total paint tris %d != %d" % (total, NEW_T))
print("done")
