"""Write-ahead roof pass for beacon-tower (branch model/beacon-tower).

Run from the repo root:
    python models/fixpass/beacon-tower/apply5_roof.py

ROOF only: Tarp_Canopy and Top_Light.
- Tarp_Canopy: 2 raised edge hems and 4 raised seam strips (15 mm, 12 mm),
  clean tarp paint with 3 value bands, crisp panel seams, blank patches,
  grommets and fold lines (no hatch, blobs or wear).
- Top_Light: clean beacon lamp paint with 3 value bands, crisp frame bars,
  amber lens panes (no hatch or wear).
- Sync all tri counts 3412 -> 3484, spec rows and README counts.
Idempotent marker ROOF-PASS-5-beacon-tower.
"""
import ast, importlib.util, math, os, subprocess, sys

LAYOUT = os.path.join("models", "beacon-tower", "build", "layout.py")
BUILD = os.path.join("models", "beacon-tower", "build", "build_beacon_tower.py")
ATLAS = os.path.join("models", "beacon-tower", "build", "paint_atlas.py")
PRECHECK = os.path.join("models", "beacon-tower", "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "beacon-tower.md")
README = os.path.join("models", "README.md")
PNG = os.path.join("models", "beacon-tower", "beacon-tower-paint.png")
MARKER = "# ROOF-PASS-5-beacon-tower"
OLD_T = 3412
NEW_T = 3484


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


# ---------------- layout: Tarp row + extras helper + totals ----------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    old_row = '''    ("Tarp_Canopy", "Paint", (2.0, 0.1, 1.8), (-0.25, 4.25, 0.6), "#6E7048", 180, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_TARP)),
'''
    new_row = '''    ("Tarp_Canopy", "Paint", (2.0, 0.115, 1.8), (-0.25, 4.2575, 0.6), "#6E7048", 252, "prism",
     dict(axis="x", prof="pent", c=0.0, cap="fan", rings=R_TARP)),
'''
    if crlf(old_row, t) not in t:
        raise SystemExit("ERROR layout Tarp row anchor missing")
    t = t.replace(crlf(old_row, t), crlf(new_row, t), 1)
    HELPER = '''

# ROOF-PASS-5-beacon-tower: raised tarp hems and seam strips on Tarp_Canopy.
def roof_extras(name):
    if name != "Tarp_Canopy":
        return [], []
    boxes = [
        (-1.25, -1.19, 4.30, 4.315, -0.30, 1.50),   # left hem
        (0.69, 0.75, 4.30, 4.315, -0.30, 1.50),     # right hem
        (-0.85, -0.79, 4.30, 4.312, -0.26, 1.46),   # seam 1
        (-0.35, -0.29, 4.30, 4.312, -0.26, 1.46),   # seam 2
        (0.15, 0.21, 4.30, 4.312, -0.26, 1.46),     # seam 3
        (0.55, 0.61, 4.30, 4.312, -0.26, 1.46),     # seam 4
    ]
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        p = dict(axis="x", prof="rect", c=0.0, cap="flat",
                 rings=[(x0, 0.0), (x1, 0.0)])
        v, f = gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                         (x1 - x0, y1 - y0, z1 - z0))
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
    t = t.replace("6824", "6968")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: Tarp base special-case + extras call ----------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old_base = '''    if kind == "prism":
        return L.gen_prism(prm, pos, size)
'''
    new_base = '''    if kind == "prism":
        if name == "Tarp_Canopy":
            vs, fs = L.gen_prism(prm, (pos[0], 4.25, pos[2]), (2.0, 0.1, 1.8))
        else:
            vs, fs = L.gen_prism(prm, pos, size)
        ev, ef = L.roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    if crlf(old_base, t) not in t:
        raise SystemExit("ERROR build base anchor missing")
    t = t.replace(crlf(old_base, t), crlf(new_base, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------- precheck: use build_geom (roof extras) ----------------
t = read(PRECHECK)
if MARKER in t:
    print("skip (already fixed):", PRECHECK)
else:
    old_geom = '''def geom(p):
    if p[6] == "tilt":
        return L.gen_tilt(p[7], p[3], p[2])
    return L.gen_prism(p[7], p[3], p[2])
'''
    new_geom = '''# ROOF-PASS-5-beacon-tower: use real build_geom (roof extras) via AST.
import ast as _ast
_BP = os.path.join(HERE, "build_beacon_tower.py")
_src = open(_BP, "r", encoding="utf-8").read()
_fn = {n.name: n for n in _ast.parse(_src).body if isinstance(n, _ast.FunctionDef)}
_ns = {"L": L}
exec(compile(_ast.Module(body=[_fn["build_geom"]], type_ignores=[]), _BP, "exec"), _ns)


def geom(p):
    return _ns["build_geom"](p)
'''
    if crlf(old_geom, t) not in t:
        raise SystemExit("ERROR precheck geom anchor missing")
    t = t.replace(crlf(old_geom, t), crlf(new_geom, t), 1)
    t = MARKER + "\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# ---------------- paint: clean tarp and top light ---------------------------
NEW_TARP = '''def paint_tarp(t, col, rng):
    # ROOF-PASS-5: 3 clean value bands, crisp seams, patches, folds, grommets.
    light = mix(col, (176, 178, 120), 0.42)
    dark = mix(col, (30, 34, 20), 0.45)
    deep = mix(col, (12, 14, 8), 0.55)
    patch = SAND
    patch_d = mix(SAND, (50, 40, 24), 0.45)
    grom = SEAM
    grom_l = mix(SEAM, (200, 208, 214), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.72, col)
    t.rect(0.0, 0.72, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.04, deep)
    # crisp panel seams and hems
    for u in (0.20, 0.40, 0.60, 0.80):
        t.rect(u - 0.008, 0.04, u + 0.008, 0.96, deep)
        t.rect(u + 0.008, 0.04, u + 0.018, 0.96, mix(light, (255, 255, 255), 0.25))
    t.rect(0.0, 0.04, 0.035, 0.96, deep)
    t.rect(0.035, 0.04, 0.045, 0.96, mix(light, (255, 250, 235), 0.22))
    t.rect(0.965, 0.04, 1.0, 0.96, deep)
    t.rect(0.955, 0.04, 0.965, 0.96, mix(light, (255, 250, 235), 0.22))
    # blank patches with stitched edges
    for (u0, v0, u1, v1) in ((0.10, 0.14, 0.34, 0.36), (0.54, 0.10, 0.78, 0.30),
                             (0.36, 0.52, 0.62, 0.80), (0.70, 0.58, 0.92, 0.84)):
        t.rect(u0 - 0.012, v0 - 0.012, u1 + 0.012, v1 + 0.012, deep)
        t.rect(u0, v0, u1, v1, patch)
        t.rect(u0, v0, u1, v0 + (v1 - v0) * 0.28, mix(patch, (255, 246, 220), 0.35))
        t.rect(u0, v0 + (v1 - v0) * 0.72, u1, v1, mix(patch, patch_d, 0.45))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], patch_d, 1.6)
        for k in range(4):
            uu = u0 + (u1 - u0) * (k + 0.5) / 4.0
            t.line([(uu, v0 - 0.018), (uu, v0 - 0.004)], deep, 1.2)
            t.line([(uu, v1 + 0.004), (uu, v1 + 0.018)], deep, 1.2)
    # a few crisp fold lines
    for (u, v, du, dv) in ((0.08, 0.48, 0.14, 0.06), (0.42, 0.40, 0.10, -0.07),
                           (0.62, 0.42, 0.12, 0.05), (0.18, 0.88, 0.16, -0.04),
                           (0.82, 0.88, 0.10, 0.04)):
        t.line([(u, v), (u + du, v + dv)], mix(col, dark, 0.40), 1.8)
    # steel grommets along the edges
    for u in (0.06, 0.28, 0.50, 0.72, 0.94):
        for v in (0.05, 0.95):
            t.ell(u, v, 0.040, 0.028, deep)
            t.ell(u, v, 0.032, 0.022, grom)
            t.ell(u - 0.008, v - 0.006, 0.016, 0.010, grom_l)
            t.ell(u, v, 0.012, 0.008, deep)
    for v in (0.28, 0.50, 0.72):
        for u in (0.04, 0.96):
            t.ell(u, v, 0.028, 0.040, deep)
            t.ell(u, v, 0.022, 0.032, grom)
            t.ell(u - 0.006, v - 0.008, 0.010, 0.016, grom_l)
            t.ell(u, v, 0.008, 0.012, deep)


'''

NEW_TOP = '''def paint_top_light(t, col, rng):
    # ROOF-PASS-5: 3 clean value bands, crisp frame bars, amber lens panes.
    frame = DARK
    frame_l = mix(SEAM, (200, 208, 214), 0.30)
    frame_d = mix(DARK, (14, 10, 8), 0.45)
    lens_l = mix(col, (255, 240, 180), 0.50)
    lens_d = mix(col, (120, 76, 18), 0.40)
    t.fill(frame)
    t.rect(0.0, 0.0, 1.0, 0.10, frame_l)
    t.rect(0.0, 0.10, 1.0, 0.55, frame)
    t.rect(0.0, 0.55, 1.0, 0.88, frame_d)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(frame, frame_d, 0.45))
    # amber lens panes (warm paint only, no emission): 2 x 2 clean grid
    for (u0, v0, u1, v1) in ((0.14, 0.14, 0.46, 0.48), (0.54, 0.14, 0.86, 0.48),
                             (0.14, 0.56, 0.46, 0.90), (0.54, 0.56, 0.86, 0.90)):
        t.rect(u0, v0, u1, v1, lens_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, col)
        t.rect(u0 + 0.04, v0 + 0.04, u1 - 0.04, v0 + (v1 - v0) * 0.55, lens_l)
        t.rect(u0 + 0.06, v0 + 0.06, u1 - 0.06, v0 + (v1 - v0) * 0.28, mix(CREAM, (255, 250, 235), 0.40))
        t.rect(u0 + 0.03, v1 - 0.06, u1 - 0.03, v1 - 0.03, lens_d)
    # crisp frame bars and dark cap band
    t.rect(0.0, 0.10, 1.0, 0.125, mix(frame, frame_l, 0.35))
    t.rect(0.0, 0.0, 0.10, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.90, 0.0, 1.0, 1.0, mix(frame, frame_d, 0.20))
    t.rect(0.46, 0.0, 0.54, 1.0, mix(frame, frame_d, 0.15))
    t.rect(0.0, 0.48, 1.0, 0.56, mix(frame, frame_d, 0.15))
    t.rect(0.10, 0.10, 0.13, 0.90, frame_l)
    t.rect(0.87, 0.10, 0.90, 0.90, mix(frame_l, frame, 0.40))
    for (fu, fv) in ((0.05, 0.05), (0.05, 0.50), (0.05, 0.95), (0.95, 0.05),
                     (0.95, 0.50), (0.95, 0.95)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, frame_l)


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn, nextname in (("paint_tarp", NEW_TARP, "paint_arm"),
                                   ("paint_top_light", NEW_TOP, "paint_dish")):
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
if "ROOF-PASS-5-beacon-tower" not in t:
    reps = [
        ("| Tarp_Canopy | patched tarp sunshade on deck rail | 2 × 0.1 × 1.8 | -0.25, 4.25, 0.6 | #6E7048 + #A8946F patches + #56606A grommets | 180 | hull |",
         "| Tarp_Canopy | patched tarp sunshade on deck rail with raised hems and seams | 2 × 0.115 × 1.8 | -0.25, 4.2575, 0.6 | #6E7048 + #A8946F patches + #56606A grommets | 252 | hull |"),
        ("paint tris 3412 / cap 6000; ink tris 3412; total 6824 / cap 20000",
         "paint tris 3484 / cap 6000; ink tris 3484; total 6968 / cap 20000"),
        ("Tarp_Canopy x -1.25..0.75, y 4.20..4.30, z -0.3..1.5",
         "Tarp_Canopy x -1.25..0.75, y 4.20..4.315, z -0.3..1.5"),
        ("tarp y 4.20..4.30 overlaps", "tarp y 4.20..4.315 overlaps"),
        ("tarp 0.10 m", "tarp 0.115 m"),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-5-beacon-tower -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README counts ---------------------------------------------
t = read(README)
if "ROOF-PASS-5-beacon-tower" not in t:
    reps = [
        ("paint 3,412 tris (spec budget 3,412, every row exact; cap 6,000), ink 3,412 tris, total 6,824 (cap 20,000)",
         "paint 3,484 tris (spec budget 3,484, every row exact; cap 6,000), ink 3,484 tris, total 6,968 (cap 20,000)"),
        ("`source_tris=3412`", "`source_tris=3484`"),
        ("summing 3,412", "summing 3,484"),
        ("src 1,800 verts / 3,412 tris", "src 1,848 verts / 3,484 tris"),
        ("Tarp_Canopy x -1.25..0.75, y 4.20..4.30, z -0.3..1.5",
         "Tarp_Canopy x -1.25..0.75, y 4.20..4.315, z -0.3..1.5"),
        ("tarp at 0.10 m", "tarp at 0.115 m"),
        ("Tarp_Canopy pent fan k=18 = 180", "Tarp_Canopy pent fan k=18 = 180 + 6 raised seam/hem boxes = 252"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-5-beacon-tower -->\n"
    write(README, t)
    print("patched:", README)

# ---------------- atlas rebuild + luma check --------------------------------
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

# ---------------- validate geometry / AABB / tris ---------------------------
spec_l = importlib.util.spec_from_file_location("beacon_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
mod = ast.Module(body=[fn["build_geom"]], type_ignores=[])
ns = {"L": L}
exec(compile(mod, BUILD, "exec"), ns)
p = L.PART_BY_NAME["Tarp_Canopy"]
size, pos = p[2], p[3]
allv, allf = ns["build_geom"](p)
got = sum(len(f) - 2 for f in allf)
if got != p[5]:
    raise SystemExit("ERROR tarp tris %d != %d" % (got, p[5]))
for k in range(3):
    lo = min(v[k] for v in allv); hi = max(v[k] for v in allv)
    wlo = pos[k] - size[k] * 0.5; whi = pos[k] + size[k] * 0.5
    if abs(lo - wlo) > 1e-6 or abs(hi - whi) > 1e-6:
        raise SystemExit("ERROR tarp axis %d AABB %.5f..%.5f != %.5f..%.5f"
                         % (k, lo, hi, wlo, whi))
verts = 0; total = 0
for pp in L.PARTS:
    vs, fs = ns["build_geom"](pp)
    verts += len(vs); total += sum(len(f) - 2 for f in fs)
print("OK Tarp_Canopy tris", got, "total paint tris", total, "src verts", verts)
if total != NEW_T:
    raise SystemExit("ERROR total paint tris %d != %d" % (total, NEW_T))
print("done")
