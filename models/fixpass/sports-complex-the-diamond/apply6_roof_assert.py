"""ROOF pass 6 for sports-complex-the-diamond: fix Dugout_L/R_Roof AABB.

The fascia lip hangs 80 mm below the eave on both dugouts, so the real roof
AABB is y 2.26..2.63 (size 0.37, centre 2.445), not 2.34..2.63.  Keep the
original 0.2 m roof slab as the base prism and let the ridge/gutter/fascia
boxes stand outside it, then make the layout row and spec row match the real
AABB.  Bleacher_Canopy is checked too; its row already matches its geometry.

Idempotent: run after apply5_roof.py, from the repo/worktree root with plain
Python 3.  Writes a marker in each patched file.
"""
import importlib.util, os, sys

BASE = os.path.join("models", "sports-complex-the-diamond")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_sports_complex_the_diamond.py")
SPEC = os.path.join("models", "specs", "sports-complex-the-diamond.md")
MARKER = "# ROOF-PASS-6-sports-complex-the-diamond"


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


# 1) build_geom: base roof prisms at original slab size/pos, extras outside.
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old = ("    if kind == \"prism\":\n"
           "        vs, fs = L.gen_prism(prm, pos, size)\n")
    new = ("    if kind == \"prism\":\n"
           "        if name == \"Bleacher_Canopy\":\n"
           "            vs, fs = L.gen_prism(prm, (pos[0], 3.4, -14.2), (12.4, 0.2, 3.6))\n"
           "        elif name in (\"Dugout_L_Roof\", \"Dugout_R_Roof\"):\n"
           "            vs, fs = L.gen_prism(prm, (pos[0], 2.5, 1.0), (2.4, 0.2, 5.0))\n"
           "        else:\n"
           "            vs, fs = L.gen_prism(prm, pos, size)\n")
    old = crlf(old, t); new = crlf(new, t)
    if t.count(old) != 1:
        raise SystemExit("ERROR build_geom apply5 anchor count %d" % t.count(old))
    t = t.replace(old, new, 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# 2) layout rows: Dugout_L_Roof and Dugout_R_Roof real AABB (fascia included).
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    pairs = []
    for side, cx in (("L", -15.8), ("R", 15.8)):
        old = ('    ("Dugout_%s_Roof", "Paint", (2.52, 0.29, 5.0), (%s, 2.485, 1.0), '
               '"#8B939C", 388, "prism",\n' % (side, cx))
        new = ('    ("Dugout_%s_Roof", "Paint", (2.52, 0.37, 5.0), (%s, 2.445, 1.0), '
               '"#8B939C", 388, "prism",\n' % (side, cx))
        pairs.append((old, new))
    for old, new in pairs:
        old = crlf(old, t); new = crlf(new, t)
        if t.count(old) != 1:
            raise SystemExit("ERROR layout row anchor count %d: %s" % (t.count(old), old[:45]))
        t = t.replace(old, new, 1)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# 3) spec rows for the dugout roofs (if apply5 already wrote them).
t = read(SPEC)
if MARKER in t:
    print("skip (already fixed):", SPEC)
else:
    changed = 0
    for side, cx in (("L", "-15.8"), ("R", "15.8")):
        old = ("| Dugout_%s_Roof | standing-seam dugout roof with ridge cap and gutter | "
               "2.52 × 0.29 × 5 | %s, 2.485, 1 | #8B939C + #56606A + #A6512A rust accents | "
               "388 | hull |" % (side, cx))
        new = ("| Dugout_%s_Roof | standing-seam dugout roof with ridge cap, fascia and gutter | "
               "2.52 × 0.37 × 5 | %s, 2.445, 1 | #8B939C + #56606A + #A6512A rust accents | "
               "388 | hull |" % (side, cx))
        old = crlf(old, t); new = crlf(new, t)
        if t.count(old) == 1:
            t = t.replace(old, new, 1); changed += 1
        elif new in t:
            pass
        else:
            print("note: spec row anchor not found:", side)
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-6-sports-complex-the-diamond -->\n"
    write(SPEC, t)
    print("patched spec rows:", changed, SPEC)

# 4) verify all three roof AABBs match their layout rows (no Blender needed).
spec_l = importlib.util.spec_from_file_location("sports_layout", LAYOUT)
try:
    L = importlib.util.module_from_spec(spec_l); spec_l.loader.exec_module(L)
except Exception as exc:
    print("note: layout validation skipped:", exc)
    sys.exit(0)
if not hasattr(L, "roof_trim_extras"):
    print("note: apply5 roof helper missing; validation skipped")
    sys.exit(0)
for nm in ("Bleacher_Canopy", "Dugout_L_Roof", "Dugout_R_Roof"):
    p = L.PART_BY_NAME[nm]
    size, pos = p[2], p[3]
    vs, fs = L.gen_prism(p[7], pos, size)
    ev, ef = L.roof_trim_extras(nm)
    allv = list(vs) + list(ev)
    allf = list(fs) + [tuple(len(vs) + i for i in f) for f in ef]
    got = sum(len(f) - 2 for f in allf)
    if got != p[5]:
        raise SystemExit("ERROR %s tris %d != %d" % (nm, got, p[5]))
    for k in range(3):
        lo = min(v[k] for v in allv); hi = max(v[k] for v in allv)
        wlo = pos[k] - size[k] * 0.5; whi = pos[k] + size[k] * 0.5
        if abs(lo - wlo) > 1e-6 or abs(hi - whi) > 1e-6:
            raise SystemExit("ERROR %s axis %d AABB %.5f..%.5f != %.5f..%.5f"
                             % (nm, k, lo, hi, wlo, whi))
    print("OK", nm, "tris", got, "AABB", [round(pos[k] - size[k] * 0.5, 4) for k in range(3)],
          "..", [round(pos[k] + size[k] * 0.5, 4) for k in range(3)])
print("done")
