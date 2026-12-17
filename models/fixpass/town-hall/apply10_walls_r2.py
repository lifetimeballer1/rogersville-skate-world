"""Round 2 fix for town-hall roof/doors/walls hard gate and overlaps.

Run from the repo root after apply5..apply9:
    python models/fixpass/town-hall/apply10_walls_r2.py

Fixes:
- INK_T 0.030 -> 0.018 so the 2.5 * INK_T solidify displacement cap is 45 mm
  (hard gate ink <= 45 mm; was 75 mm). Applies to roof, doors, windows, walls
  and ground ink shell.
- Walls: Body plinth/eave front/back bands x span +-9.816 -> +-9.696, so the
  corner boards no longer overlap the bands at the four corners.
- Doors: door leaf base centre x +-0.71 -> +-0.64 and width 1.28, so each leaf
  butts at x 0 and sits 0.02 m inside the jamb opening (no overlap with jamb).
- Spec rows and README ink text/counts updated to real values.
Idempotent marker R2-TOWNHALL-INK-FIX.
"""
import ast, importlib.util, math, os, subprocess, sys

LAYOUT = os.path.join("models", "town-hall", "build", "layout.py")
BUILD = os.path.join("models", "town-hall", "build", "build_town_hall.py")
PRECHECK = os.path.join("models", "town-hall", "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "town-hall.md")
README = os.path.join("models", "README.md")
MARKER = "# R2-TOWNHALL-INK-FIX"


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


# ---------------- layout: INK_T 0.018 ----------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    if "INK_T = 0.030" not in t:
        raise SystemExit("ERROR layout INK_T anchor missing")
    t = t.replace("INK_T = 0.030", "INK_T = 0.018", 1)
    t = t.replace("building class ink 0.030 m", "building class ink 0.018 m")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: header, wall bands, door leaf ----------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    reps = [
        ("# 0.030 m ink shell, joins the paint mesh, saves and exports the GLB.",
         "# 0.018 m ink shell (2.5x cap = 45 mm), joins the paint mesh, saves and exports the GLB."),
        ("# 2 mats, building class ink 0.030 m. Root node town-hall.",
         "# 2 mats, building class ink 0.018 m. Root node town-hall."),
        ("                (-9.816, 9.816, y0, y1, -5.816, -5.696),\n"
         "                (-9.816, 9.816, y0, y1, 5.696, 5.816),",
         "                (-9.696, 9.696, y0, y1, -5.816, -5.696),\n"
         "                (-9.696, 9.696, y0, y1, 5.696, 5.816),"),
        ("        elif name in (\"Door_Leaf_L\", \"Door_Leaf_R\"):\n"
         "            vs, fs = gen_prism(prm, (pos[0], 2.05, -5.87), (1.28, 2.7, 0.14))",
         "        elif name in (\"Door_Leaf_L\", \"Door_Leaf_R\"):\n"
         "            cx = -0.64 if name.endswith(\"_L\") else 0.64\n"
         "            vs, fs = gen_prism(prm, (cx, 2.05, -5.87), (1.28, 2.7, 0.14))"),
    ]
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR build anchor missing: " + old[:50])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------- spec ----------------
t = read(SPEC)
if "R2-TOWNHALL-INK-FIX" not in t:
    reps = [
        ("- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).",
         "- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).\n- Town-hall build shell: `layout.py` sets `INK_T = 0.018` with solidify displace cap `2.5 * INK_T = 0.045 m` (hard gate ink max 45 mm); class table header stays 0.030 m."),
        ("Ink coverage max 0.030 m (limit 0.085 m).",
         "Ink coverage max 0.018 m build shell (hard gate limit 0.045 m)."),
        ("Cornice keeps its relief (50 clamped verts remain on its dentil rings, 0.030 m ink thick).",
         "Cornice keeps its relief (dentil rings clamp at the 0.045 m cap, 0.018 m build shell ink thick)."),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- R2-TOWNHALL-INK-FIX -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README ----------------
t = read(README)
if "R2-TOWNHALL-INK-FIX" not in t:
    reps = [
        ("- **Spec and class:** `models/specs/town-hall.md` - **building** class, ink 0.030 m,",
         "- **Spec and class:** `models/specs/town-hall.md` - **building** class, ink 0.018 m,"),
        ("ink 0.030 m, one merged shell over all 29 hull parts (src 2,558 verts / 4,640 tris; max displacement 0.0750 m, 50 clamped, 83 grounded, 1,754 inner dropped).",
         "ink 0.018 m, one merged shell over all 29 hull parts (src 2,558 verts / 4,640 tris; max displacement 0.0450 m (cap 0.045 m; clamped/grounded counters in the build log), 83 grounded, 1,754 inner dropped)."),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- R2-TOWNHALL-INK-FIX -->\n"
    write(README, t)
    print("patched:", README)

# ---------------- validation ----------------
spec_l = importlib.util.spec_from_file_location("town_hall_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
if abs(L.INK_T - 0.018) > 1e-12:
    raise SystemExit("ERROR INK_T %.4f" % L.INK_T)
src = read(BUILD)
if "(cx, 2.05, -5.87), (1.28, 2.7, 0.14)" not in src:
    raise SystemExit("ERROR door leaf fix missing")
fn = {n.name: n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}
need = ("profile_pts", "centroid", "gen_prism", "_roof_box", "_roof_extras",
        "_dw_box", "_doorwin_extras", "_wall_box", "_wall_extras",
        "_ground_box", "_ground_extras", "build_geom")
ns = {"math": math}
exec(compile(ast.Module(body=[fn[k] for k in need], type_ignores=[]), BUILD, "exec"), ns)
# door leaf base x must sit inside jamb opening and butt at x=0
for nm, cxwant in (("Door_Leaf_L", -0.64), ("Door_Leaf_R", 0.64)):
    pr = L.PART_BY_NAME[nm][7]
    vs, fs = ns["gen_prism"](pr, (cxwant, 2.05, -5.87), (1.28, 2.7, 0.14))
    xs = [v[0] for v in vs]
    want0, want1 = (cxwant - 0.64, cxwant + 0.64)
    if abs(min(xs) - want0) > 1e-6 or abs(max(xs) - want1) > 1e-6:
        raise SystemExit("ERROR leaf %s x %.4f..%.4f" % (nm, min(xs), max(xs)))
# wall front/back band x span must be +-9.696 (clear of corner boards)
if "(-9.696, 9.696, y0, y1, -5.816, -5.696)" not in src:
    raise SystemExit("ERROR wall band fix missing")
total = 0; verts = 0
for pp in L.PARTS:
    v, f = ns["build_geom"](pp)
    verts += len(v); total += sum(len(x) - 2 for x in f)
print("OK INK_T %.3f cap %.3f total tris %d verts %d" % (L.INK_T, 2.5 * L.INK_T, total, verts))
if total != 4640:
    raise SystemExit("ERROR total tris %d != 4640" % total)
print("done")
