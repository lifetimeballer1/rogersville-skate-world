"""DOORS and WINDOWS pass for sports-complex-the-diamond.

Run after apply5 from the repo root:
    python models/fixpass/sports-complex-the-diamond/apply6_doors.py

DOORS/GATES/WINDOWS only: the single door/gate part Outfield_Gate has double
recessed gate leaves (60 mm behind the frame face) inside a raised frame
(20 mm proud, 100 mm deep), an inset vision-glass panel with sill and lintel,
simple pull handle, lock and hinges. Repaint the gate tile with 3 clean value
bands, crisp seams and small fastener marks (no hatch, blobs or wear).
All tri asserts, spec rows and README counts synced to the real new values.
Idempotent marker DOORS-PASS-6-sports-complex-the-diamond.
"""
import ast, importlib.util, math, os, re, subprocess, sys

LAYOUT = os.path.join("models", "sports-complex-the-diamond", "build", "layout.py")
BUILD = os.path.join("models", "sports-complex-the-diamond", "build", "build_sports_complex_the_diamond.py")
ATLAS = os.path.join("models", "sports-complex-the-diamond", "build", "paint_atlas.py")
PRECHECK = os.path.join("models", "sports-complex-the-diamond", "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "sports-complex-the-diamond.md")
README = os.path.join("models", "README.md")
PNG = os.path.join("models", "sports-complex-the-diamond", "sports-complex-the-diamond-paint.png")
MARKER = "# DOORS-PASS-6-sports-complex-the-diamond"
OLD_T = 5822
NEW_T = 5990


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


# ---------------- layout: gate row + gate_extras helper + totals ----------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    old_row = '''    ("Outfield_Gate", "Paint", (3.0, 2.4, 0.12), (0.0, 1.4, 19.62), "#56606A", 150, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan1", rings=R_GATE)),
'''
    new_row = '''    ("Outfield_Gate", "Paint", (3.0, 2.4, 0.16), (0.0, 1.4, 19.64), "#56606A", 318, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="fan1", rings=R_GATE)),
'''
    if crlf(old_row, t) not in t:
        raise SystemExit("ERROR layout gate row anchor missing")
    t = t.replace(crlf(old_row, t), crlf(new_row, t), 1)
    HELPER = '''

# DOORS-PASS-6-sports-complex-the-diamond: raised frame, recessed double
# leaves, inset vision glass with sill/lintel, handle, lock and hinges.
def gate_extras(name):
    if name != "Outfield_Gate":
        return [], []
    boxes = [
        # outer raised frame (20 mm proud of old gate face; 100 mm deep)
        (-1.50, -1.38, 0.20, 2.60, 19.60, 19.70),
        (1.38, 1.50, 0.20, 2.60, 19.60, 19.70),
        (-1.38, 1.38, 2.48, 2.60, 19.60, 19.70),
        (-1.38, 1.38, 0.20, 0.32, 19.60, 19.70),
        # double leaf center meeting stile
        (-0.025, 0.025, 0.32, 2.48, 19.64, 19.685),
        # pull handle on right leaf
        (0.90, 1.06, 1.12, 1.46, 19.64, 19.665),
        (0.84, 1.12, 1.24, 1.31, 19.665, 19.72),
        # lock box
        (0.38, 0.50, 1.16, 1.32, 19.64, 19.68),
        # inset vision glass with sill, lintel and jambs
        (-0.55, 0.55, 1.68, 2.24, 19.64, 19.655),
        (-0.63, 0.63, 1.60, 1.68, 19.64, 19.665),
        (-0.63, 0.63, 2.24, 2.32, 19.64, 19.665),
        (-0.63, -0.55, 1.68, 2.24, 19.64, 19.665),
        (0.55, 0.63, 1.68, 2.24, 19.64, 19.665),
        # two hinges on the left leaf edge
        (-1.43, -1.35, 0.55, 0.72, 19.64, 19.68),
    ]
    vs, fs = [], []
    for b in boxes:
        v, f = _roof_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''
    anchor = "DETAIL_PARTS = []\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR layout DETAIL_PARTS anchor missing")
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
    t = t.replace("5226", str(NEW_T))
    t = t.replace(str(OLD_T), str(NEW_T))
    t = t.replace("10452", "11980")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: gate base special-case + extras call ----------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old_base = '''        elif name in ("Dugout_L_Roof", "Dugout_R_Roof"):
            vs, fs = L.gen_prism(prm, (pos[0], 2.5, 1.0), (2.4, 0.2, 5.0))
        else:
'''
    new_base = '''        elif name in ("Dugout_L_Roof", "Dugout_R_Roof"):
            vs, fs = L.gen_prism(prm, (pos[0], 2.5, 1.0), (2.4, 0.2, 5.0))
        elif name == "Outfield_Gate":
            vs, fs = L.gen_prism(prm, (0.0, 1.4, 19.60), (3.0, 2.4, 0.08))
        else:
'''
    if crlf(old_base, t) not in t:
        raise SystemExit("ERROR build base anchor missing")
    t = t.replace(crlf(old_base, t), crlf(new_base, t), 1)
    old_tail = '''        ev, ef = L.roof_trim_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    new_tail = '''        ev, ef = L.roof_trim_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = L.gate_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    if crlf(old_tail, t) not in t:
        raise SystemExit("ERROR build extras tail anchor missing")
    t = t.replace(crlf(old_tail, t), crlf(new_tail, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------- paint: clean gate tile -------------------------------------
NEW_GATE = '''def paint_gate(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp seams, small fastener marks.
    light = mix(col, (222, 228, 234), 0.40)
    mid = col
    dark = mix(col, (26, 32, 38), 0.42)
    deep = mix(dark, (12, 16, 20), 0.60)
    glass_l = mix((150, 176, 188), (230, 240, 244), 0.34)
    glass_d = mix((82, 104, 118), (150, 176, 188), 0.25)
    brass_l = mix(BRASS, (255, 240, 180), 0.45)
    brass_d = mix(BRASS, (70, 52, 18), 0.50)
    # three clean value bands
    t.rect(0.0, 0.0, 1.0, 0.10, light)
    t.rect(0.0, 0.10, 1.0, 0.36, mid)
    t.rect(0.0, 0.36, 1.0, 0.70, mix(mid, dark, 0.35))
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.05, deep)
    # raised frame seams: left/right posts, top/bottom rails
    for (u0, v0, u1, v1) in ((0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0),
                             (0.08, 0.0, 0.92, 0.085), (0.08, 0.915, 0.92, 1.0)):
        t.rect(u0, v0, u1, v1, mix(mid, light, 0.35))
        t.rect(u0, v0, u0 + 0.012, v1, mid)
        t.rect(u1 - 0.012, v0, u1, v1, dark)
    t.rect(0.08, 0.085, 0.92, 0.10, deep)
    t.rect(0.08, 0.90, 0.92, 0.915, deep)
    t.rect(0.07, 0.0, 0.085, 1.0, deep)
    t.rect(0.915, 0.0, 0.93, 1.0, deep)
    # double leaf seam and inset vision panel
    t.rect(0.488, 0.10, 0.512, 0.90, deep)
    t.rect(0.495, 0.10, 0.505, 0.90, mix(mid, light, 0.25))
    t.rect(0.275, 0.30, 0.725, 0.86, deep)
    t.rect(0.29, 0.315, 0.71, 0.845, mix(mid, dark, 0.55))
    t.rect(0.315, 0.36, 0.685, 0.79, glass_d)
    t.rect(0.315, 0.36, 0.685, 0.63, glass_l)
    t.rect(0.315, 0.36, 0.685, 0.385, mix(glass_l, (255, 255, 255), 0.55))
    t.line([(0.33, 0.76), (0.46, 0.40)], mix(glass_l, (255, 255, 255), 0.40), 2.0)
    # sill and lintel lines
    t.rect(0.25, 0.245, 0.75, 0.30, dark)
    t.rect(0.25, 0.245, 0.75, 0.258, light)
    t.rect(0.25, 0.86, 0.75, 0.915, dark)
    t.rect(0.25, 0.86, 0.75, 0.873, light)
    # pull handle, lock box and small fastener marks
    t.rect(0.70, 0.42, 0.73, 0.68, brass_d)
    t.rect(0.705, 0.43, 0.725, 0.67, brass_l)
    t.rect(0.63, 0.48, 0.68, 0.56, brass_d)
    t.rect(0.635, 0.485, 0.675, 0.555, BRASS)
    t.rect(0.645, 0.505, 0.655, 0.525, brass_d)
    for (fu, fv) in ((0.04, 0.16), (0.04, 0.50), (0.04, 0.84), (0.96, 0.16),
                     (0.96, 0.50), (0.96, 0.84), (0.30, 0.96), (0.70, 0.96),
                     (0.30, 0.04), (0.70, 0.04), (0.50, 0.16), (0.50, 0.84)):
        t.rect(fu - 0.009, fv - 0.009, fu + 0.009, fv + 0.009, deep)
        t.rect(fu - 0.006, fv - 0.006, fu + 0.003, fv + 0.003, light)


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    s = t.index("def paint_gate(")
    e = t.find("\ndef ", s + 5)
    if e == -1:
        t = t[:s] + NEW_GATE
    else:
        t = t[:s] + NEW_GATE + t[e + 1:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# ---------------- precheck: use build_geom (roof + gate extras) ----------------
t = read(PRECHECK)
if MARKER in t:
    print("skip (already fixed):", PRECHECK)
else:
    inject = '''

# DOORS-PASS-6: use the real build_geom (roof trim + gate extras) via AST.
import ast as _ast
_BP = os.path.join(HERE, "build_sports_complex_the_diamond.py")
_src = open(_BP, "r", encoding="utf-8").read()
_fn = {n.name: n for n in _ast.parse(_src).body if isinstance(n, _ast.FunctionDef)}
_ns = {"L": L}
exec(compile(_ast.Module(body=[_fn["build_geom"]], type_ignores=[]), _BP, "exec"), _ns)
build_geom = _ns["build_geom"]
'''
    anchor = "import layout as L\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR precheck import anchor missing")
    t = t.replace(crlf(anchor, t), crlf(anchor + inject, t), 1)
    t = t.replace("L.gen_prism(prm, pos, size)", "build_geom(p)")
    t = t.replace("L.gen_prism(p[7], p[3], p[2])[0]", "build_geom(p)[0]")
    t = MARKER + "\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# ---------------- spec rows + budget -----------------------------------------
t = read(SPEC)
if "DOORS-PASS-6-sports-complex-the-diamond" not in t:
    reps = [
        ("| Outfield_Gate | outfield gate panel, locked gate paint | 3 × 2.4 × 0.12 | 0, 1.4, 19.62 | #56606A + #8B939C + #C9AA56 lock paint | 150 | hull |",
         "| Outfield_Gate | outfield gate with double recessed leaves in raised frame, inset vision glass, sill, lintel, handle and lock | 3 × 2.4 × 0.16 | 0, 1.4, 19.64 | #56606A + #8B939C + #C9AA56 lock paint | 318 | hull |"),
        ("paint tris 5822 / cap 6000; ink tris 5822; total 11644 / cap 20000",
         "paint tris 5990 / cap 6000; ink tris 5990; total 11980 / cap 20000"),
        ("gate 0.12 m", "gate 0.16 m"),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-6-sports-complex-the-diamond -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README counts ----------------------------------------------
t = read(README)
if "DOORS-PASS-6-sports-complex-the-diamond" not in t:
    reps = [
        ("paint 5,226 tris (spec budget 5,226, every row exact; cap 6,000), ink 5,226 tris, total 10,452 (cap 20,000)",
         "paint 5,990 tris (spec budget 5,990, every row exact; cap 6,000), ink 5,990 tris, total 11,980 (cap 20,000)"),
        ("`source_tris=5226`", "`source_tris=5990`"),
        ("summing 5,226", "summing 5,990"),
        ("src 2,709 verts / 5,226 tris", "src 3,149 verts / 5,990 tris"),
        ("Outfield_Gate x -1.5..1.5, y 0.2..2.6, z 19.56..19.68 (back face z 19.56 touches the fence back face z 19.56)",
         "Outfield_Gate x -1.5..1.5, y 0.2..2.6, z 19.56..19.72 (back face z 19.56 touches the fence back face z 19.56; raised frame front z 19.70, recessed leaf face z 19.64, handle grip front z 19.72)"),
        ("Outfield_Gate rect fan1 k=19 = 150", "Outfield_Gate rect fan1 k=19 = 150 + 14 raised detail boxes = 318"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-6-sports-complex-the-diamond -->\n"
    write(README, t)
    print("patched:", README)

# ---------------- atlas rebuild + luma check ---------------------------------
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
mn = 255.0
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy]
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l709 < mn:
            mn = l709
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR atlas luma %.2f" % mn)

# ---------------- validate geometry / AABB / tris ----------------------------
spec_l = importlib.util.spec_from_file_location("sports_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
mod = ast.Module(body=[fn["build_geom"]], type_ignores=[])
ns = {"L": L}
exec(compile(mod, BUILD, "exec"), ns)
p = L.PART_BY_NAME["Outfield_Gate"]
size, pos = p[2], p[3]
allv, allf = ns["build_geom"](p)
got = sum(len(f) - 2 for f in allf)
if got != p[5]:
    raise SystemExit("ERROR gate tris %d != %d" % (got, p[5]))
for k in range(3):
    lo = min(v[k] for v in allv); hi = max(v[k] for v in allv)
    wlo = pos[k] - size[k] * 0.5; whi = pos[k] + size[k] * 0.5
    if abs(lo - wlo) > 1e-6 or abs(hi - whi) > 1e-6:
        raise SystemExit("ERROR gate axis %d AABB %.5f..%.5f != %.5f..%.5f"
                         % (k, lo, hi, wlo, whi))
verts = 0; total = 0
for pp in L.PARTS:
    vs, fs = ns["build_geom"](pp)
    verts += len(vs); total += sum(len(f) - 2 for f in fs)
print("OK Outfield_Gate tris", got, "total paint tris", total, "src verts", verts)
if total != NEW_T:
    raise SystemExit("ERROR total paint tris %d != %d" % (total, NEW_T))
print("done")
