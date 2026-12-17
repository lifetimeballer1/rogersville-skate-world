"""Assert/count sync for town-hall after roof (apply5) and doors (apply6).

Run after apply5_roof.py and apply6_doors.py from the repo root:
    python models/fixpass/town-hall/apply7_asserts.py

New real counts: paint 4232 tris, ink 4232 tris, total 8464 tris (all 29 hull,
0 detail). Updates build_town_hall.py finalize asserts + root extras, layout
asserts/comments, spec budget row/ticks, README counts, and makes the build
sync models/manifest.json town-hall bytes after GLB export. Idempotent marker.
"""
import json, os, sys

BUILD = os.path.join("models", "town-hall", "build", "build_town_hall.py")
LAYOUT = os.path.join("models", "town-hall", "build", "layout.py")
SPEC = os.path.join("models", "specs", "town-hall.md")
PRECHECK = os.path.join("models", "town-hall", "build", "precheck_layout.py")
README = os.path.join("models", "README.md")
MANIFEST = os.path.join("models", "manifest.json")
GLB = os.path.join("models", "town-hall", "town-hall.glb")
MARKER = "# ASSERTS-PASS-7-town-hall"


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


# 1) build script: all tri expectations 3356 -> 4232, plus manifest byte sync
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    if "assert src_tris == 3356" not in t or "assert paint_tris == 3356" not in t:
        raise SystemExit("ERROR build tri anchors missing")
    t = t.replace("3356", "4232")
    old = "    assert _glb_bytes < 1536 * 1024, _glb_bytes\n    log(\"BUILD_DONE\")\n"
    new = '''    assert _glb_bytes < 1536 * 1024, _glb_bytes
    _man_path = os.path.join(os.path.dirname(HERE), "..", "manifest.json")
    try:
        with open(_man_path, "r", encoding="utf-8") as _mf:
            _man = json.load(_mf)
        for _ent in _man.get("models", []):
            if _ent.get("id") == "town-hall":
                _ent["bytes"] = _glb_bytes
        with open(_man_path, "w", encoding="utf-8") as _mf:
            json.dump(_man, _mf, indent=2)
            _mf.write("\\n")
        log("MANIFEST town-hall bytes", _glb_bytes)
    except Exception as _exc:
        log("MANIFEST sync skipped:", _exc)
    log("BUILD_DONE")
'''
    if crlf(old, t) not in t:
        raise SystemExit("ERROR build export anchor missing")
    t = t.replace(crlf(old, t), crlf(new, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# 2) layout script: static tri comments and main asserts 3356 -> 4232
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    t = t.replace("3356", "4232")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# 3) spec: budget row 4232 / 8464; keep rows updated by apply5/6; clean ticks
t = read(SPEC)
if "ASSERTS-PASS-7-town-hall" not in t:
    t = t.replace("paint tris 3356 / cap 6000; ink tris 3356; total 6712 / cap 20000",
                  "paint tris 4232 / cap 6000; ink tris 4232; total 8464 / cap 20000")
    t = t.replace("paint tris 4232 / cap 6000; ink tris 4232; total 8464 / cap 20000",
                  "paint tris 4232 / cap 6000; ink tris 4232; total 8464 / cap 20000")
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- ASSERTS-PASS-7-town-hall -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# 4) precheck_layout.py must use the patched build_geom (extras included)
t = read(PRECHECK)
if "ASSERTS-PASS-7-town-hall" not in t:
    old_imp = "import layout as L\n"
    new_imp = '''import ast
import layout as L
_bp = os.path.join(HERE, "build_town_hall.py")
_bfn = {n.name: n for n in ast.parse(open(_bp, encoding="utf-8").read()).body
        if isinstance(n, ast.FunctionDef)}
_need = ("profile_pts", "centroid", "gen_prism", "_roof_box", "_roof_extras",
         "_dw_box", "_doorwin_extras", "build_geom")
_bmod = ast.Module(body=[_bfn[k] for k in _need], type_ignores=[])
_ns = {"math": math}
exec(compile(_bmod, _bp, "exec"), _ns)


def build_part_geom(p):
    return _ns["build_geom"](p)
'''
    if crlf(old_imp, t) not in t:
        raise SystemExit("ERROR precheck import anchor missing")
    t = t.replace(crlf(old_imp, t), crlf(new_imp, t), 1)
    t = t.replace("    vs, fs = gen_prism(prm, pos, size)", "    vs, fs = build_part_geom(p)")
    t = t.replace("gen_prism(p[7], p[3], p[2])[0]", "build_part_geom(p)[0]")
    t = MARKER + "\n" + t
    write(PRECHECK, t)
    print("patched:", PRECHECK)

# 5) README numbers (counts only; byte size is synced by the build)
t = read(README)
if "ASSERTS-PASS-7-town-hall" not in t:
    reps = [
        ("paint 3,356 tris (cap 6,000), ink 3,356 tris, total 6,712",
         "paint 4,232 tris (cap 6,000), ink 4,232 tris, total 8,464"),
        ("`source_tris=3356`", "`source_tris=4232`"),
        ("summing 3,356", "summing 4,232"),
        ("src 1,736 verts / 3,356 tris", "src 2,286 verts / 4,232 tris"),
    ]
    for old, new in reps:
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- ASSERTS-PASS-7-town-hall -->\n"
    write(README, t)
    print("patched:", README)

# 6) manifest: sync town-hall bytes to the current GLB if it exists
if os.path.exists(MANIFEST):
    with open(MANIFEST, "r", encoding="utf-8") as f:
        man = json.load(f)
    changed = False
    for ent in man.get("models", []):
        if ent.get("id") == "town-hall" and os.path.exists(GLB):
            actual = os.path.getsize(GLB)
            if ent.get("bytes") != actual:
                ent["bytes"] = actual
                changed = True
    if changed:
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump(man, f, indent=2)
            f.write("\n")
        print("synced manifest bytes:", os.path.getsize(GLB))
    else:
        print("manifest bytes already current")
print("done")
