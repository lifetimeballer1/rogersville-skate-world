"""GROUND AND PAD region fix round 2 for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply12_ground_r2.py

Critic FAIL fixes (round 2, score 6):
- Camp_Tarp_Ground pad field and gate apron top was y 0.10, coplanar with the
  ground top (z-fight, not raised). In layout.py EXTRAS set the pad field
  (-5.8..5.8, -5..5) and gate apron (-1.5..1.5, -5.9..-5.0) to y 0.10..0.12
  and the 4 edge curbs to y 0.00..0.12; grow the Camp_Tarp_Ground AABB to
  y 0..0.12 (size y 0.12, pos y 0.06) so the raised field is the pad top.
- Paint tile is clean already; no tile change.
- No tri count change (stays 3988 paint / 3988 ink / 7976 total).
Idempotent. New file, never edits apply8_ground.py.
"""
import os
import subprocess
import sys

BASE = os.path.join("models", "survivor-camp")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_survivor_camp.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "survivor-camp.md")
README = os.path.join("models", "README.md")
COORD = "COORDINATION.md"
MARKER = "# GROUND-PASS-12-survivor-camp"

OLD_EXTRAS = (
    '    "Camp_Tarp_Ground": [\n'
    "        (-7.00, 7.00, 0.00, 0.10, -6.00, -5.90),   # front edge curb\n"
    "        (-7.00, 7.00, 0.00, 0.10, 5.90, 6.00),     # back edge curb\n"
    "        (-7.00, -6.90, 0.00, 0.10, -5.90, 5.90),   # left edge curb\n"
    "        (6.90, 7.00, 0.00, 0.10, -5.90, 5.90),     # right edge curb\n"
    "        (-5.80, 5.80, 0.04, 0.10, -5.00, 5.00),    # dirt tarp pad field\n"
    "        (-1.50, 1.50, 0.04, 0.10, -5.90, -5.00),   # gate apron\n"
    "    ],\n"
)
NEW_EXTRAS = (
    '    "Camp_Tarp_Ground": [\n'
    "        (-7.00, 7.00, 0.00, 0.12, -6.00, -5.90),   # front edge curb\n"
    "        (-7.00, 7.00, 0.00, 0.12, 5.90, 6.00),     # back edge curb\n"
    "        (-7.00, -6.90, 0.00, 0.12, -5.90, 5.90),   # left edge curb\n"
    "        (6.90, 7.00, 0.00, 0.12, -5.90, 5.90),     # right edge curb\n"
    "        (-5.80, 5.80, 0.10, 0.12, -5.00, 5.00),    # dirt tarp pad field (top y 0.12)\n"
    "        (-1.50, 1.50, 0.10, 0.12, -5.90, -5.00),   # gate apron (top y 0.12)\n"
    "    ],\n"
)
OLD_PART = '    ("Camp_Tarp_Ground", "Paint", (14.0, 0.1, 12.0), (0.0, 0.05, 0.0), "#8C7A64", 192, "prism",\n'
NEW_PART = '    ("Camp_Tarp_Ground", "Paint", (14.0, 0.12, 12.0), (0.0, 0.06, 0.0), "#8C7A64", 192, "prism",\n'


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
    t = replace_once(t, OLD_EXTRAS, NEW_EXTRAS)
    t = replace_once(t, OLD_PART, NEW_PART)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# --------------------------------------------------------------- build script marker
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- spec
t = read(SPEC)
if "GROUND-PASS-12-survivor-camp" in t:
    print("skip (already fixed):", SPEC)
else:
    old_row = "| Camp_Tarp_Ground | packed dirt pad, edge curbs, tarp field, gate apron | 14 × 0.1 × 12 | 0, 0.05, 0 | #8C7A64 + #6A5A4A | 192 | hull |"
    new_row = "| Camp_Tarp_Ground | packed dirt pad, edge curbs, raised tarp field / apron (top y 0.12) | 14 × 0.12 × 12 | 0, 0.06, 0 | #8C7A64 + #6A5A4A | 192 | hull |"
    if t.count(old_row) != 1:
        raise SystemExit("ERROR spec anchor %d" % t.count(old_row))
    t = t.replace(old_row, new_row, 1)
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-12-survivor-camp -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "GROUND-PASS-12-survivor-camp" in t:
    print("skip (already fixed):", README)
else:
    note = ("- **Region polish GROUND and pad round 2 (GROUND-PASS-12-survivor-camp):** Camp_Tarp_Ground edge curbs raised to y 0.00..0.12, pad field and gate apron raised to y 0.10..0.12 (no longer coplanar with the ground top), part AABB y 0..0.12 (size 14 × 0.12 × 12, pos y 0.06); tri counts unchanged at 3,988 paint / 3,988 ink / 7,976 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "ground-pass-12-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish GROUND round 2 (critic FAIL 6): Camp_Tarp_Ground curbs y 0..0.12, "
            "pad field + gate apron y 0.10..0.12, part AABB y 0..0.12; tri counts unchanged 3988 paint / "
            "3988 ink / 7976 total (branch model/survivor-camp). <!-- ground-pass-12-survivor-camp-coord -->\n")
    t = t.rstrip("\r\n") + crlf("\n" + line, t)
    write(COORD, t)
    print("patched:", COORD)

# --------------------------------------------------------------- verify
for f in (LAYOUT, BUILD, ATLAS, PRECHECK):
    r = subprocess.run([sys.executable, "-m", "py_compile", f], cwd=os.getcwd())
    if r.returncode != 0:
        raise SystemExit("ERROR py_compile %s" % f)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck failed")
print("done")
