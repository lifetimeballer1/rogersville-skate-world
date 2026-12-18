"""ROOF region fix round 2 for redrock-fuel (branch model/redrock-fuel).

Run from the repo worktree root after apply5_doors.py, apply6_walls.py and
apply7_ground.py:
    python models/fixpass/redrock-fuel/apply8_roof_r2.py

Critic FAIL fixes (round 2, score 6):
- (1) Canopy_Fascia drip lips y 4.85..4.93, z +-5.70..+-5.76 flush with fascia
  z +-5.76 -> set z +-5.76..+-5.82, y 4.87..4.97.
- (2) Canopy_Cap edge trim y 5.52..5.60, z +-5.60..+-5.66 flush with cap top
  5.60 and edge 5.66 -> set z +-5.66..+-5.72, y 5.54..5.60 (top capped at the
  global y 5.60 bound).
- (3) Kiosk_Roof ridge cap y 3.50..3.56 flush with ridge top 3.56 -> set
  y 3.54..3.62, x 8.92..9.08, z +-2.38; eave fascia y 3.00..3.10
  z +-2.30..+-2.36 buried/flush in roof z +-2.36 -> set z +-2.36..+-2.42.
- No tri count change (stays 5168 paint / 5168 ink / 10336 total).
Idempotent marker ROOF-PASS-8-redrock-fuel. New file, never edits apply5_roof.py.
"""
import os
import subprocess
import sys

BASE = os.path.join("models", "redrock-fuel")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_redrock_fuel.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "redrock-fuel.md")
README = os.path.join("models", "README.md")
MARKER = "# ROOF-PASS-8-redrock-fuel"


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


# ---------------- layout rows -------------------------------------------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    reps = [
        ('    ("Canopy_Fascia", "Paint", (18.4, 0.65, 11.52), (0.0, 5.175, 0.0), "#984436", 324, "prism",',
         '    ("Canopy_Fascia", "Paint", (18.4, 0.65, 11.64), (0.0, 5.175, 0.0), "#984436", 324, "prism",'),
        ('    ("Canopy_Cap", "Paint", (18.2, 0.1, 11.32), (0.0, 5.55, 0.0), "#6A6E72", 104, "prism",',
         '    ("Canopy_Cap", "Paint", (18.2, 0.1, 11.44), (0.0, 5.55, 0.0), "#6A6E72", 104, "prism",'),
        ('    ("Kiosk_Roof", "Paint", (5.6, 0.56, 4.72), (9.0, 3.28, 0.0), "#8B939C", 296, "prism",',
         '    ("Kiosk_Roof", "Paint", (5.6, 0.62, 4.84), (9.0, 3.31, 0.0), "#8B939C", 296, "prism",'),
    ]
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout row anchor missing: " + old[:50])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: roof extras + base special-cases --------------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old_extras = '''    if name == "Canopy_Fascia":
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
        ])'''
    new_extras = '''    if name == "Canopy_Fascia":
        return _box_list([
            (-9.20, 9.20, 4.87, 4.97, -5.82, -5.76),
            (-9.20, 9.20, 4.87, 4.97, 5.76, 5.82),
        ])
    if name == "Canopy_Cap":
        return _box_list([
            (-9.10, 9.10, 5.54, 5.60, -5.72, -5.66),
            (-9.10, 9.10, 5.54, 5.60, 5.66, 5.72),
        ])
    if name == "Kiosk_Roof":
        return _box_list([
            (8.92, 9.08, 3.54, 3.62, -2.38, 2.38),
            (6.20, 11.80, 3.00, 3.10, -2.42, -2.36),
            (6.20, 11.80, 3.00, 3.10, 2.36, 2.42),
        ])'''
    if crlf(old_extras, t) not in t:
        raise SystemExit("ERROR _roof_extras block missing")
    t = t.replace(crlf(old_extras, t), crlf(new_extras, t), 1)
    old_base = '''    if kind == "prism":
        if name == "Kiosk_DoorLeaf":'''
    new_base = '''    if kind == "prism":
        if name == "Canopy_Fascia":
            vs, fs = gen_prism(prm, (0.0, 5.175, 0.0), (18.4, 0.65, 11.52))
        elif name == "Canopy_Cap":
            vs, fs = gen_prism(prm, (0.0, 5.55, 0.0), (18.2, 0.1, 11.32))
        elif name == "Kiosk_Roof":
            vs, fs = gen_prism(prm, (9.0, 3.28, 0.0), (5.6, 0.56, 4.72))
        elif name == "Kiosk_DoorLeaf":'''
    if crlf(old_base, t) not in t:
        raise SystemExit("ERROR build_geom base anchor missing")
    t = t.replace(crlf(old_base, t), crlf(new_base, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------- spec rows ---------------------------------------------------
t = read(SPEC)
if "ROOF-PASS-8-redrock-fuel" not in t:
    reps = [
        ("| RedrockFuel_Canopy_Fascia | brick-red blank fascia with raised front/rear drip lips | 18.4 × 0.65 × 11.52 | 0, 5.175, 0 | #984436 3 bands + #6A2E25 + #B8664F | 324 | hull |",
         "| RedrockFuel_Canopy_Fascia | brick-red blank fascia with raised front/rear drip lips | 18.4 × 0.65 × 11.64 | 0, 5.175, 0 | #984436 3 bands + #6A2E25 + #B8664F | 324 | hull |"),
        ("| RedrockFuel_Canopy_Cap | canopy cap slab with raised front/rear edge trim | 18.2 × 0.1 × 11.32 | 0, 5.55, 0 | #6A6E72 3 bands | 104 | hull |",
         "| RedrockFuel_Canopy_Cap | canopy cap slab with raised front/rear edge trim | 18.2 × 0.1 × 11.44 | 0, 5.55, 0 | #6A6E72 3 bands | 104 | hull |"),
        ("| RedrockFuel_Kiosk_Roof | solid convex gable roof + raised ridge cap and eave fascia boards | 5.6 × 0.56 × 4.72 | 9, 3.28, 0 | #8B939C 3 bands + #2E2E2C char + #A6512A rust | 296 | hull |",
         "| RedrockFuel_Kiosk_Roof | solid convex gable roof + raised ridge cap and eave fascia boards | 5.6 × 0.62 × 4.84 | 9, 3.31, 0 | #8B939C 3 bands + #2E2E2C char + #A6512A rust | 296 | hull |"),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-8-redrock-fuel -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README roof parts + bounds ---------------------------------
t = read(README)
if "ROOF-PASS-8-redrock-fuel" not in t:
    reps = [
        ("`Canopy_Fascia` 300 (brick-red blank\n  fascia 18.4 x 0.65 x 11.4 m, y 4.85..5.50, raised trim bands + recessed\n  ribbed field), `Canopy_Cap` 80 (18.2 x 0.1 x 11.2 m seated on the fascia top,\n  y 5.50..5.60)",
         "`Canopy_Fascia` 324 (brick-red blank\n  fascia 18.4 x 0.65 x 11.64 m, y 4.85..5.50, raised trim bands + recessed\n  ribbed field + proud drip lips), `Canopy_Cap` 104 (18.2 x 0.1 x 11.44 m seated on the fascia top,\n  y 5.50..5.60, proud edge trim)"),
        ("`Kiosk_Roof`\n  260 (solid 5.6 x 0.5 x 4.6 m convex gable with flat soffit on the wall top\n  y 3.0 and 3 standing seams)",
         "`Kiosk_Roof`\n  296 (solid 5.6 x 0.62 x 4.84 m convex gable with flat soffit on the wall top\n  y 3.0, raised ridge cap and eave fascia boards)"),
        ("cap top y 5.6, kiosk\n  roof top 3.5, pylon sign top 4.8",
         "cap top y 5.6, kiosk\n  roof top 3.62, pylon sign top 4.8"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-8-redrock-fuel -->\n"
    write(README, t)
    print("patched:", README)

# ---------------- validate geometry / AABB / tris ----------------------------
import ast, importlib.util, math
spec_l = importlib.util.spec_from_file_location("redrock_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
mod = ast.Module(body=[fn["profile_pts"], fn["centroid"], fn["gen_prism"], fn["_region_box"], fn["_box_list"], fn["_roof_extras"], fn["build_geom"]], type_ignores=[])
ns = {"L": L, "math": math}
exec(compile(mod, BUILD, "exec"), ns)
for nm in ("Canopy_Fascia", "Canopy_Cap", "Kiosk_Roof"):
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
for f in (LAYOUT, BUILD, ATLAS, PRECHECK):
    r = subprocess.run([sys.executable, "-m", "py_compile", f], cwd=os.getcwd())
    if r.returncode != 0:
        raise SystemExit("ERROR py_compile %s" % f)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck failed")
print("done")
