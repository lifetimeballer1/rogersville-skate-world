"""WALLS AND TRIM region fix round 2 for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply11_walls_r2.py

Critic FAIL fixes (round 2, score 6):
- Corner boards share coplanar faces with the wall boxes at the ends and at
  top/bottom (x +-7.0 on Wall_Back, z +-5.80 on Wall_L/R, x -6.90/6.90/1.50
  on Wall_Front_L/R; y 0.10/1.90). Shrink the wall prisms in the end axis by
  0.04 and in height by 0.04 so the boards are 20 mm proud on all faces:
  - Wall_Back: rings x -6.96..6.96, SHRINK (0.0, 0.04, 0.04)
  - Wall_L/R: rings z -5.76..5.76, SHRINK (0.04, 0.04, 0.0)
  - Wall_Front_L: rings x -6.88..-1.52, SHRINK (0.0, 0.04, 0.04)
  - Wall_Front_R: rings x 1.52..6.88, SHRINK (0.0, 0.04, 0.04)
  Body y becomes 0.12..1.88, 20 mm inside the 0.10/1.90 boards and rails.
- No tri count change (stays 3988 paint / 3988 ink / 7976 total); the tiles
  stay as built in round 1.
Idempotent. New file, never edits apply7_walls_trim.py.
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
MARKER = "# WALLS-PASS-11-survivor-camp"

OLD_SHRINK = ('SHRINK = {"Gate_Leaf": (0.0, 0.0, 0.03), "Tower_Cabin": (0.06, 0.0, 0.06),\n'
              '          "Wall_Back": (0.0, 0.0, 0.04), "Wall_L": (0.04, 0.0, 0.0),\n'
              '          "Wall_R": (0.04, 0.0, 0.0), "Wall_Front_L": (0.0, 0.0, 0.04),\n'
              '          "Wall_Front_R": (0.0, 0.0, 0.04), "Camp_Tarp_Ground": (0.20, 0.0, 0.20)}\n')
NEW_SHRINK = ('SHRINK = {"Gate_Leaf": (0.0, 0.0, 0.03), "Tower_Cabin": (0.06, 0.0, 0.06),\n'
              '          "Wall_Back": (0.0, 0.04, 0.04), "Wall_L": (0.04, 0.04, 0.0),\n'
              '          "Wall_R": (0.04, 0.04, 0.0), "Wall_Front_L": (0.0, 0.04, 0.04),\n'
              '          "Wall_Front_R": (0.0, 0.04, 0.04), "Camp_Tarp_Ground": (0.20, 0.0, 0.20)}\n')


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
    t = replace_once(t, OLD_SHRINK, NEW_SHRINK)
    pairs = [
        ("R_WALL_BACK = [(round(-7.0 + 14.0 * i / 17.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(18)]\n",
         "R_WALL_BACK = [(round(-6.96 + 13.92 * i / 17.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(18)]\n"),
        ("R_WALL_SIDE = [(round(-5.8 + 11.6 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(20)]\n",
         "R_WALL_SIDE = [(round(-5.76 + 11.52 * i / 19.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(20)]\n"),
        ("R_WALL_FRONT_L = [(round(-6.9 + 5.4 * i / 8.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(9)]\n",
         "R_WALL_FRONT_L = [(round(-6.88 + 5.36 * i / 8.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(9)]\n"),
        ("R_WALL_FRONT_R = [(round(1.5 + 5.4 * i / 8.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(9)]\n",
         "R_WALL_FRONT_R = [(round(1.52 + 5.36 * i / 8.0, 5), 0.0 if i % 2 == 0 else 0.03) for i in range(9)]\n"),
    ]
    for old, new in pairs:
        t = replace_once(t, old, new)
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# --------------------------------------------------------------- build script (marker only, logic shared)
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# --------------------------------------------------------------- spec marker
t = read(SPEC)
if "WALLS-PASS-11-survivor-camp" in t:
    print("skip (already fixed):", SPEC)
else:
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-11-survivor-camp -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# --------------------------------------------------------------- README
t = read(README)
if "WALLS-PASS-11-survivor-camp" in t:
    print("skip (already fixed):", README)
else:
    note = ("- **Region polish WALLS and trim round 2 (WALLS-PASS-11-survivor-camp):** wall prisms trimmed 20 mm per side in the end axis and 20 mm top/bottom (rings and SHRINK updated) so corner boards, cap rails and base rails are 20 mm proud on all faces (no coplanar faces); tri counts unchanged at 3,988 paint / 3,988 ink / 7,976 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    write(README, t)
    print("patched:", README)

# --------------------------------------------------------------- COORDINATION
t = read(COORD)
if "walls-pass-11-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish WALLS round 2 (critic FAIL 6): wall prisms trimmed 20 mm in end axis and "
            "height so corner boards/rails are 20 mm proud on all faces (no coplanar faces); tri counts unchanged "
            "3988 paint / 3988 ink / 7976 total (branch model/survivor-camp). "
            "<!-- walls-pass-11-survivor-camp-coord -->\n")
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
