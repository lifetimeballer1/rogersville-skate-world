"""DOORS AND WINDOWS region fix round 2 for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply10_doors_r2.py

Critic FAIL fixes (round 2, score 6):
- Tower_Cabin has casings but no leaf or glass. Add a recessed window pane
  box x 4.25..5.35, y 4.62..5.18 at z 2.92 (front 20 mm behind the casing
  front z 2.90, 10 mm proud of the body face z 2.93) and a recessed door leaf
  box z 3.83..4.27, y 4.41..5.04 at x 3.72 (front 20 mm behind the casing
  front x 3.70, 10 mm proud of the body face x 3.73): +2 boxes = +24 tris
  (Tower_Cabin 404 -> 428).
- Tri counts updated everywhere to 3988 paint / 3988 ink / 7976 total.
Gate_Leaf and the tiles stay as built in round 1.
Idempotent. New file, never edits apply6_doors_windows.py.
"""
import math
import os
import subprocess
import sys

BASE = os.path.join("models", "survivor-camp")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_survivor_camp.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
PNG = os.path.join(BASE, "survivor-camp-paint.png")
SPEC = os.path.join("models", "specs", "survivor-camp.md")
README = os.path.join("models", "README.md")
COORD = "COORDINATION.md"
MARKER = "# DOORS-PASS-10-survivor-camp"
OLD_TOTAL = 3964
NEW_TOTAL = 3988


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


def replace_once(t, old, new):
    old = crlf(old, t)
    new = crlf(new, t)
    if t.count(old) != 1:
        raise SystemExit("ERROR anchor count %d: %r" % (t.count(old), old[:70]))
    return t.replace(old, new, 1)


# --------------------------------------------------------------- layout.py
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    t = replace_once(
        t,
        "        (3.70, 3.78, 4.35, 4.41, 3.75, 4.35),   # door threshold / sill\n    ],\n",
        "        (3.70, 3.78, 4.35, 4.41, 3.75, 4.35),   # door threshold / sill\n"
        "        (4.25, 5.35, 4.62, 5.18, 2.92, 2.97),   # recessed window pane\n"
        "        (3.72, 3.76, 4.41, 5.04, 3.83, 4.27),   # recessed door leaf\n"
        "    ],\n")
    pairs = [
        ('    ("Tower_Cabin", "Paint", (2.2, 1.4, 2.2), (4.8, 5.05, 4.0), "#6A5040", 404, "prism",\n',
         '    ("Tower_Cabin", "Paint", (2.2, 1.4, 2.2), (4.8, 5.05, 4.0), "#6A5040", 428, "prism",\n'),
        ("All 26 parts hull, 0 detail; building class ink 0.030 m; 3964 paint tris.\n",
         "All 26 parts hull, 0 detail; building class ink 0.030 m; 3988 paint tris.\n"),
        ("  + 216 tent ridge cap / seam strip boxes).\n",
         "  + 216 tent ridge cap / seam strip boxes + 24 window pane / door leaf boxes).\n"),
        ("    # --------------- SurvivorCamp_Paint (26 parts, 3964 tris; all hull) ---------------\n",
         "    # --------------- SurvivorCamp_Paint (26 parts, 3988 tris; all hull) ---------------\n"),
        ("    assert len(PARTS) == 26 and tot == 3964 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n",
         "    assert len(PARTS) == 26 and tot == 3988 and len(HULL_PARTS) == 26 and not DETAIL_PARTS\n"),
        ("    assert HULL_TRIS == 3964\n",
         "    assert HULL_TRIS == 3988\n"),
    ]
    for old, new in pairs:
        t = replace_once(t, old, new)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# --------------------------------------------------------------- build script
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    pairs = [
        ("# 26 parts (26 hull, 0 detail), 3964 paint + 3964 ink tris, 2 draws,\n",
         "# 26 parts (26 hull, 0 detail), 3988 paint + 3988 ink tris, 2 draws,\n"),
        ("        assert src_tris == 3964, src_tris\n",
         "        assert src_tris == 3988, src_tris\n"),
        ('        root["source_tris"] = 3964\n',
         '        root["source_tris"] = 3988\n'),
        ("        assert paint_tris == 3964, paint_tris\n",
         "        assert paint_tris == 3988, paint_tris\n"),
    ]
    for old, new in pairs:
        t = replace_once(t, old, new)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "DOORS-PASS-10-survivor-camp" in t:
    print("skip (already fixed):", SPEC)
else:
    pairs = [
        ("| Tower_Cabin | lookout cabin, corner boards, recessed window + door casings | 2.2 × 1.4 × 2.2 | 4.8, 5.05, 4 | #6A5040 + #B59E78 tarp | 404 | hull |",
         "| Tower_Cabin | lookout cabin, corner boards, window casing + recessed pane, door casing + recessed leaf | 2.2 × 1.4 × 2.2 | 4.8, 5.05, 4 | #6A5040 + #B59E78 tarp | 428 | hull |"),
        ("- [ ] Budget: paint tris 3964 / cap 6000; ink tris 3964; total 7928 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB",
         "- [ ] Budget: paint tris 3988 / cap 6000; ink tris 3988; total 7976 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB"),
    ]
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit("ERROR spec anchor %d: %r" % (t.count(old), old[:60]))
        t = t.replace(old, new, 1)
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-10-survivor-camp -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "DOORS-PASS-10-survivor-camp" in t:
    print("skip (already fixed):", README)
else:
    old_n = "paint 3,964 tris (cap 6,000), ink 3,964 tris, total 7,928 (cap 20,000)"
    new_n = "paint 3,988 tris (cap 6,000), ink 3,988 tris, total 7,976 (cap 20,000)"
    if t.count(old_n) != 1:
        raise SystemExit("ERROR README numbers anchor %d" % t.count(old_n))
    t = t.replace(old_n, new_n, 1)
    note = ("- **Region polish DOORS and windows round 2 (DOORS-PASS-10-survivor-camp):** Tower_Cabin now has a recessed window pane (x 4.25..5.35, y 4.62..5.18, z 2.92..2.97) and a recessed door leaf (z 3.83..4.27, y 4.41..5.04, x 3.72..3.76) inside the casings (428 tris); tri counts 3,988 paint / 3,988 ink / 7,976 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "doors-pass-10-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish DOORS round 2 (critic FAIL 6): Tower_Cabin recessed window pane + "
            "recessed door leaf inside the casings (428 tris), tri asserts/spec/README updated to 3988 paint / "
            "3988 ink / 7976 total (branch model/survivor-camp). <!-- doors-pass-10-survivor-camp-coord -->\n")
    t = t.rstrip("\r\n") + crlf("\n" + line, t)
    write(COORD, t)
    print("patched:", COORD)

# --------------------------------------------------------------- verify (no atlas change)
for f in (LAYOUT, BUILD, ATLAS, PRECHECK):
    r = subprocess.run([sys.executable, "-m", "py_compile", f], cwd=os.getcwd())
    if r.returncode != 0:
        raise SystemExit("ERROR py_compile %s" % f)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck failed")
print("done")
