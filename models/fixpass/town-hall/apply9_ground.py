"""GROUND and PAD pass for town-hall (branch model/town-hall).

Run after apply5..apply8 from the repo root:
    python models/fixpass/town-hall/apply9_ground.py

GROUND/PAD only (Foundation part/tile):
- Raised stone edge band around pad (16 mm proud), foundation skirt shadow band,
  two front walkway slabs beside the portico steps, two crisp paving joint
  strips, a drain grate and a utility cover (simple raised boxes).
- Repaint Foundation tile with 3 clean value bands, crisp joints and small
  speck marks (no hatch, blobs, wear).
- Sync all tri counts 4472 -> 4640 and finalize/spec/README asserts.
Idempotent marker GROUND-PASS-9-town-hall.
"""
import ast, importlib.util, math, os, subprocess, sys

LAYOUT = os.path.join("models", "town-hall", "build", "layout.py")
BUILD = os.path.join("models", "town-hall", "build", "build_town_hall.py")
ATLAS = os.path.join("models", "town-hall", "build", "paint_atlas.py")
SPEC = os.path.join("models", "specs", "town-hall.md")
README = os.path.join("models", "README.md")
PRECHECK = os.path.join("models", "town-hall", "build", "precheck_layout.py")
PNG = os.path.join("models", "town-hall", "town-hall-paint.png")
MARKER = "# GROUND-PASS-9-town-hall"
NEW_T = 4640
OLD_T = 4472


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


# layout: Foundation row
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    old = ('    ("Foundation", "Paint", (19.6, 0.6, 11.6), (0.0, 0.3, 0.0), "#8C7A64", 120, "prism",\n')
    new = ('    ("Foundation", "Paint", (19.72, 0.6, 12.84), (0.0, 0.3, -0.56), "#8C7A64", 288, "prism",\n')
    old = crlf(old, t); new = crlf(new, t)
    if t.count(old) != 1:
        raise SystemExit("ERROR layout Foundation anchor count %d" % t.count(old))
    t = t.replace(old, new, 1)
    t = t.replace(str(OLD_T), str(NEW_T))
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# build: ground extras helper + Foundation base special-case + call
HELPER = '''

# GROUND-PASS-9-town-hall: pad edge band, skirt line, front walkway, joints,
# drain grate and utility cover as simple raised boxes on Foundation.
def _ground_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="x", prof="rect", c=0.0, cap="flat", rings=[(x0, 0.0), (x1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _ground_extras(name):
    if name != "Foundation":
        return [], []
    boxes = [
        # stone edge band around the pad
        (-9.86, 9.86, 0.0, 0.07, -5.86, -5.74),
        (-9.86, 9.86, 0.0, 0.07, 5.74, 5.86),
        (-9.86, -9.74, 0.0, 0.07, -5.74, 5.74),
        (9.74, 9.86, 0.0, 0.07, -5.74, 5.74),
        # foundation skirt shadow line
        (-9.82, 9.82, 0.46, 0.54, -5.82, -5.74),
        (-9.82, 9.82, 0.46, 0.54, 5.74, 5.82),
        (-9.82, -9.74, 0.46, 0.54, -5.74, 5.74),
        (9.74, 9.82, 0.46, 0.54, -5.74, 5.74),
        # front walkway slabs flanking the portico steps
        (-5.6, -2.3, 0.0, 0.08, -6.98, -5.86),
        (2.3, 5.6, 0.0, 0.08, -6.98, -5.86),
        # crisp paving joint strips
        (-5.5, -2.4, 0.08, 0.095, -6.42, -6.36),
        (2.4, 5.5, 0.08, 0.095, -6.42, -6.36),
        # drain grate and utility cover
        (3.1, 3.7, 0.08, 0.11, -6.82, -6.54),
        (-4.3, -3.7, 0.08, 0.11, -6.26, -5.98),
    ]
    vs, fs = [], []
    for b in boxes:
        v, f = _ground_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''

t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    if "def _wall_extras(" not in t:
        raise SystemExit("ERROR: run apply5..apply8 before apply9")
    anchor = "def build_geom(p):\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR build_geom def missing")
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
    old_else = "        else:\n            vs, fs = gen_prism(prm, pos, size)\n"
    new_else = '''        elif name == "Foundation":
            vs, fs = gen_prism(prm, (pos[0], 0.3, pos[2]), (19.6, 0.6, 11.6))
        else:
            vs, fs = gen_prism(prm, pos, size)
'''
    if crlf(old_else, t) not in t:
        raise SystemExit("ERROR build else anchor missing")
    t = t.replace(crlf(old_else, t), crlf(new_else, t), 1)
    old_tail = '''        ev, ef = _wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    new_tail = '''        ev, ef = _wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = _ground_extras(name)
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

# paint: Foundation tile clean 3-band ground with crisp joints and speck marks
NEW_FOUND = '''def paint_foundation(t, col, rng):
    # GROUND-PASS-9: 3 clean value bands, crisp slab joints, small specks.
    light = mix(col, (212, 200, 184), 0.44)
    mid = mix(col, (156, 142, 124), 0.22)
    dark = mix(col, CONC_D, 0.56)
    deep = mix(CONC_D, (34, 28, 24), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.30, 1.0, 0.64, mid)
    t.rect(0.0, 0.64, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.07, light)
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.7)
    for k in range(1, 4):
        v = k / 4.0
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
    for k in range(8):
        u = k / 8.0
        t.line([(u, 0.07), (u, 1.0)], deep, 1.5)
        t.line([(u + 0.006, 0.07), (u + 0.006, 0.72)], mix(light, (255, 255, 250), 0.22), 1.0)
    for (su, sv) in ((0.08, 0.16), (0.22, 0.42), (0.37, 0.26), (0.51, 0.56),
                     (0.64, 0.20), (0.73, 0.48), (0.86, 0.34), (0.15, 0.78),
                     (0.44, 0.84), (0.68, 0.74), (0.90, 0.88), (0.30, 0.62)):
        t.rect(su, sv, su + 0.018, sv + 0.018, deep if int(su * 100) % 2 else mix(dark, deep, 0.4))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    s = t.index("def paint_foundation(")
    e = t.find("\ndef ", s + 5)
    if e == -1:
        t = t[:s] + NEW_FOUND
    else:
        t = t[:s] + NEW_FOUND + t[e + 1:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# spec row + budget
t = read(SPEC)
if "GROUND-PASS-9-town-hall" not in t:
    sp = [
        ("| Foundation | concrete block base | 19.6 × 0.6 × 11.6 | 0, 0.3, 0 | #8C7A64 + #6A5A4A damp band | 120 | hull |",
         "| Foundation | concrete pad base with stone edge band, skirt line, front walkway, joints, drain grate and utility cover | 19.72 × 0.6 × 12.84 | 0, 0.3, -0.56 | #8C7A64 + #6A5A4A damp band | 288 | hull |"),
        ("paint tris 4472 / cap 6000; ink tris 4472; total 8944 / cap 20000",
         "paint tris 4640 / cap 6000; ink tris 4640; total 9280 / cap 20000"),
    ]
    for old, new in sp:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-9-town-hall -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# README counts
t = read(README)
if "GROUND-PASS-9-town-hall" not in t:
    reps = [
        ("paint 4,472 tris (cap 6,000), ink 4,472 tris, total 8,944",
         "paint 4,640 tris (cap 6,000), ink 4,640 tris, total 9,280"),
        ("`source_tris=4472`", "`source_tris=4640`"),
        ("summing 4,472", "summing 4,640"),
        ("src 2,446 verts / 4,472 tris", "src 2,558 verts / 4,640 tris"),
    ]
    for old, new in reps:
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-9-town-hall -->\n"
    write(README, t)
    print("patched:", README)

# precheck: include ground geometry helpers
t = read(PRECHECK)
if "GROUND-PASS-9-town-hall" not in t:
    old_need = '         "_dw_box", "_doorwin_extras", "_wall_box", "_wall_extras", "build_geom")'
    new_need = '         "_dw_box", "_doorwin_extras", "_wall_box", "_wall_extras", "_ground_box", "_ground_extras", "build_geom")'
    old_need = crlf(old_need, t); new_need = crlf(new_need, t)
    if t.count(old_need) != 1:
        raise SystemExit("ERROR precheck need anchor")
    t = t.replace(old_need, new_need, 1)
    t = MARKER + "\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# atlas rebuild + luma floor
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

# validate geometry / AABB / tris
spec_l = importlib.util.spec_from_file_location("town_hall_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
need = ("profile_pts", "centroid", "gen_prism", "_roof_box", "_roof_extras",
        "_dw_box", "_doorwin_extras", "_wall_box", "_wall_extras",
        "_ground_box", "_ground_extras", "build_geom")
mod = ast.Module(body=[fn[k] for k in need], type_ignores=[])
ns = {"math": math}
exec(compile(mod, BUILD, "exec"), ns)
p = L.PART_BY_NAME["Foundation"]
size, pos = p[2], p[3]
allv, allf = ns["build_geom"](p)
got = sum(len(f) - 2 for f in allf)
if got != p[5]:
    raise SystemExit("ERROR Foundation tris %d != %d" % (got, p[5]))
for k in range(3):
    lo = min(v[k] for v in allv); hi = max(v[k] for v in allv)
    wlo = pos[k] - size[k] * 0.5; whi = pos[k] + size[k] * 0.5
    if abs(lo - wlo) > 1e-6 or abs(hi - whi) > 1e-6:
        raise SystemExit("ERROR Foundation axis %d AABB %.5f..%.5f != %.5f..%.5f"
                         % (k, lo, hi, wlo, whi))
verts = 0; total = 0
for pp in L.PARTS:
    vs, fs = ns["build_geom"](pp)
    verts += len(vs); total += sum(len(f) - 2 for f in fs)
print("OK Foundation tris", got, "total paint tris", total, "src verts", verts)
if total != NEW_T:
    raise SystemExit("ERROR total paint tris %d != %d" % (total, NEW_T))
print("done")
