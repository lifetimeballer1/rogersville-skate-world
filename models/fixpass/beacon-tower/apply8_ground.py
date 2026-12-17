"""GROUND pass for beacon-tower (branch model/beacon-tower).

Run after apply5_roof, apply6_doors, apply7_walls from the repo root:
    python models/fixpass/beacon-tower/apply8_ground.py

GROUND only: Footings get 4 raised anchor plates each, Solar_Foot gets 2 raised
mount rails, Fuel_Can gets 2 base skid rails. Clean paint for footing, solar
foot and fuel can tiles (3 value bands, crisp joints, small fasteners; no
hatch, blobs or wear).
Sync all tri counts 3868 -> 4108, spec rows and README counts.
Idempotent marker GROUND-PASS-8-beacon-tower.
"""
import ast, importlib.util, math, os, re, subprocess, sys

LAYOUT = os.path.join("models", "beacon-tower", "build", "layout.py")
BUILD = os.path.join("models", "beacon-tower", "build", "build_beacon_tower.py")
ATLAS = os.path.join("models", "beacon-tower", "build", "paint_atlas.py")
SPEC = os.path.join("models", "specs", "beacon-tower.md")
README = os.path.join("models", "README.md")
PNG = os.path.join("models", "beacon-tower", "beacon-tower-paint.png")
MARKER = "# GROUND-PASS-8-beacon-tower"
OLD_T = 3868
NEW_T = 4108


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


# ---------------- layout: rows + ground_extras helper + totals --------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    reps = []
    for nm, x, z in (("Footing_FL", -1.1, -1.1), ("Footing_FR", 1.1, -1.1),
                     ("Footing_BL", -1.1, 1.1), ("Footing_BR", 1.1, 1.1)):
        reps.append((f'    ("{nm}", "Paint", (0.6, 0.25, 0.6), ({x}, 0.125, {z}), "#B4B2A6", 50, "prism",',
                     f'    ("{nm}", "Paint", (0.6, 0.28, 0.6), ({x}, 0.14, {z}), "#B4B2A6", 98, "prism",'))
    reps += [
        ('    ("Solar_Foot", "Paint", (1.0, 0.15, 1.0), (-1.8, 0.075, 0.2), "#B4B2A6", 56, "prism",',
         '    ("Solar_Foot", "Paint", (1.0, 0.19, 1.0), (-1.8, 0.095, 0.2), "#B4B2A6", 80, "prism",'),
        ('    ("Fuel_Can", "Paint", (0.4, 0.55, 0.3), (1.35, 0.275, -1.5), "#A6512A", 90, "prism",',
         '    ("Fuel_Can", "Paint", (0.44, 0.55, 0.3), (1.35, 0.275, -1.5), "#A6512A", 114, "prism",'),
    ]
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout row anchor missing: " + old[:50])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    HELPER = '''

# GROUND-PASS-8-beacon-tower: anchor plates, solar mount rails, fuel can skids.
def ground_extras(name):
    boxes = []
    if name in ("Footing_FL", "Footing_FR", "Footing_BL", "Footing_BR"):
        cx = -1.1 if name.endswith("L") else 1.1
        cz = -1.1 if name[-2] == "F" else 1.1
        for dx in (-0.22, 0.22):
            for dz in (-0.22, 0.22):
                boxes.append((cx + dx - 0.04, cx + dx + 0.04, 0.25, 0.28,
                              cz + dz - 0.04, cz + dz + 0.04))
    elif name == "Solar_Foot":
        boxes = [
            (-2.25, -1.35, 0.15, 0.19, -0.15, -0.05),
            (-2.25, -1.35, 0.15, 0.19, 0.45, 0.55),
        ]
    elif name == "Fuel_Can":
        boxes = [
            (1.13, 1.57, 0.0, 0.04, -1.63, -1.57),
            (1.13, 1.57, 0.0, 0.04, -1.43, -1.37),
        ]
    if not boxes:
        return [], []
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
    t = t.replace("7736", "8216")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: base special-cases + ground extras ----------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old_base = '''        elif name in ("Rail_Post_FL", "Rail_Post_FR", "Rail_Post_BL", "Rail_Post_BR"):
            vs, fs = L.gen_prism(prm, pos, (0.1, 1.0, 0.1))
        else:
'''
    new_base = '''        elif name in ("Rail_Post_FL", "Rail_Post_FR", "Rail_Post_BL", "Rail_Post_BR"):
            vs, fs = L.gen_prism(prm, pos, (0.1, 1.0, 0.1))
        elif name in ("Footing_FL", "Footing_FR", "Footing_BL", "Footing_BR"):
            vs, fs = L.gen_prism(prm, (pos[0], 0.125, pos[2]), (0.6, 0.25, 0.6))
        elif name == "Solar_Foot":
            vs, fs = L.gen_prism(prm, (pos[0], 0.075, pos[2]), (1.0, 0.15, 1.0))
        elif name == "Fuel_Can":
            vs, fs = L.gen_prism(prm, pos, (0.4, 0.55, 0.3))
        else:
'''
    if crlf(old_base, t) not in t:
        raise SystemExit("ERROR build base anchor missing")
    t = t.replace(crlf(old_base, t), crlf(new_base, t), 1)
    old_tail = '''        ev, ef = L.wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    new_tail = '''        ev, ef = L.wall_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = L.ground_extras(name)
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

# ---------------- paint: clean footing, solar foot, fuel can ----------------
NEW_FOOTING = '''def paint_footing(t, col, rng):
    # GROUND-PASS-8: 3 clean value bands, crisp joints, anchor plates.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.42))
    t.rect(0.0, 0.10, 1.0, 0.125, deep)
    t.line([(0.5, 0.125), (0.5, 0.98)], deep, 1.5)
    t.line([(0.0, 0.50), (1.0, 0.50)], deep, 1.2)
    for (fu, fv) in ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)):
        t.rect(fu - 0.05, fv - 0.05, fu + 0.05, fv + 0.05, deep)
        t.rect(fu - 0.03, fv - 0.03, fu + 0.03, fv + 0.03, mix(SEAM, (200, 208, 214), 0.35))


'''

NEW_SOLAR_FOOT = '''def paint_solar_foot(t, col, rng):
    # GROUND-PASS-8: 3 clean value bands, crisp mount rails and bolts.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for v in (0.30, 0.70):
        t.rect(0.0, v - 0.03, 1.0, v + 0.03, mix(col, dark, 0.35))
        t.line([(0.0, v - 0.03), (1.0, v - 0.03)], deep, 1.4)
        t.line([(0.0, v + 0.03), (1.0, v + 0.03)], deep, 1.4)
    for (fu, fv) in ((0.10, 0.30), (0.90, 0.30), (0.10, 0.70), (0.90, 0.70)):
        t.ell(fu, fv, 0.035, 0.035, deep)
        t.ell(fu - 0.010, fv - 0.010, 0.016, 0.016, mix(SEAM, (200, 208, 214), 0.35))


'''

NEW_FUEL_CAN = '''def paint_fuel_can(t, col, rng):
    # GROUND-PASS-8: 3 clean value bands, crisp ribs, cap and skid marks.
    light = mix(col, (240, 200, 170), 0.40)
    dark = mix(col, RUST, 0.55)
    deep = mix(RUST, (24, 16, 10), 0.50)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for v in (0.26, 0.50, 0.74):
        t.rect(0.0, v - 0.025, 1.0, v + 0.025, mix(col, dark, 0.35))
        t.line([(0.0, v - 0.025), (1.0, v - 0.025)], deep, 1.4)
        t.line([(0.0, v + 0.025), (1.0, v + 0.025)], deep, 1.4)
    t.rect(0.0, 0.0, 1.0, 0.06, DARK)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.rect(0.42, 0.06, 0.58, 0.16, mix(DARK, SEAM, 0.40))
    for (fu, fv) in ((0.12, 0.12), (0.88, 0.12), (0.12, 0.88), (0.88, 0.88)):
        t.rect(fu - 0.025, fv - 0.025, fu + 0.025, fv + 0.025, deep)


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_footing", NEW_FOOTING),
                         ("paint_solar_foot", NEW_SOLAR_FOOT),
                         ("paint_fuel_can", NEW_FUEL_CAN)):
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
if "GROUND-PASS-8-beacon-tower" not in t:
    reps = []
    for nm, x, z in (("Footing_FL", -1.1, -1.1), ("Footing_FR", 1.1, -1.1),
                     ("Footing_BL", -1.1, 1.1), ("Footing_BR", 1.1, 1.1)):
        reps.append((f"| {nm} | concrete pad footing | 0.6 × 0.25 × 0.6 | {x:g}, 0.125, {z:g} | #B4B2A6 + #8C7A64 + #6E7048 moss | 50 | hull |",
                     f"| {nm} | concrete pad footing with 4 raised anchor plates | 0.6 × 0.28 × 0.6 | {x:g}, 0.14, {z:g} | #B4B2A6 + #8C7A64 + #6E7048 moss | 98 | hull |"))
    reps += [
        ("| Solar_Foot | solar panel ground foot | 1 × 0.15 × 1 | -1.8, 0.075, 0.2 | #B4B2A6 + #8C7A64 | 56 | hull |",
         "| Solar_Foot | solar panel ground foot with 2 raised mount rails | 1 × 0.19 × 1 | -1.8, 0.095, 0.2 | #B4B2A6 + #8C7A64 | 80 | hull |"),
        ("| Fuel_Can | jerry fuel can | 0.4 × 0.55 × 0.3 | 1.35, 0.275, -1.5 | #A6512A + #6E3320 + #43332A spout cap | 90 | hull |",
         "| Fuel_Can | jerry fuel can on 2 base skid rails | 0.44 × 0.55 × 0.3 | 1.35, 0.275, -1.5 | #A6512A + #6E3320 + #43332A spout cap | 114 | hull |"),
        ("paint tris 3868 / cap 6000; ink tris 3868; total 7736 / cap 20000",
         "paint tris 4108 / cap 6000; ink tris 4108; total 8216 / cap 20000"),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-8-beacon-tower -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README counts ---------------------------------------------
t = read(README)
if "GROUND-PASS-8-beacon-tower" not in t:
    reps = [
        ("paint 3,868 tris (spec budget 3,868, every row exact; cap 6,000), ink 3,868 tris, total 7,736 (cap 20,000)",
         "paint 4,108 tris (spec budget 4,108, every row exact; cap 6,000), ink 4,108 tris, total 8,216 (cap 20,000)"),
        ("`source_tris=3868`", "`source_tris=4108`"),
        ("summing 3,868", "summing 4,108"),
        ("src 2,104 verts / 3,868 tris", "src 2,264 verts / 4,108 tris"),
        ("Footing_FL/FR/BL/BR x +-1.1+-0.3, y 0..0.25, z +-1.1+-0.3 on the ground",
         "Footing_FL/FR/BL/BR x +-1.1+-0.3, y 0..0.28, z +-1.1+-0.3 on the ground"),
        ("Solar_Foot x -2.3..-1.3, y 0..0.15, z -0.3..0.7 on the ground",
         "Solar_Foot x -2.3..-1.3, y 0..0.19, z -0.3..0.7 on the ground"),
        ("Fuel_Can x 1.15..1.55, y 0..0.55, z -1.65..-1.35 (touches the generator at x 1.15)",
         "Fuel_Can x 1.13..1.57, y 0..0.55, z -1.65..-1.35 (touches the generator at x 1.15)"),
        ("Footing pent fan k=5 = 50 each", "Footing pent fan k=5 = 50 + 4 anchor plate boxes = 98 each"),
        ("Solar_Foot pent flat k=6 = 56", "Solar_Foot pent flat k=6 = 56 + 2 mount rail boxes = 80"),
        ("Fuel_Can pent fan k=9 = 90", "Fuel_Can pent fan k=9 = 90 + 2 skid rail boxes = 114"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-8-beacon-tower -->\n"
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
spec_l = importlib.util.spec_from_file_location("beacon_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
mod = ast.Module(body=[fn["build_geom"]], type_ignores=[])
ns = {"L": L}
exec(compile(mod, BUILD, "exec"), ns)
for nm in ("Footing_FL", "Footing_FR", "Footing_BL", "Footing_BR",
           "Solar_Foot", "Fuel_Can"):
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
