"""WALLS AND TRIM region fix round 3 for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply13_walls_r3.py

Critic FAIL fixes (round 3, score 6):
- Geometry is fixed (walls trimmed, boards 15-20 mm proud).
- Clean dirty tiles: paint_trader_post (Trader_Post_L/R) and paint_counter
  (Trader_Counter). Remove hatch, blobs and wear; keep 3 value bands, crisp
  seams and fasteners.
- No tri count change (stays 3988 paint / 3988 ink / 7976 total).
Idempotent. New file, never edits apply11_walls_r2.py.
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
MARKER = "# WALLS-PASS-13-survivor-camp"

NEW_POST = '''def paint_trader_post(t, col, rng):
    # WALLS-PASS-13: 3 clean value bands, crisp seams and fasteners.
    light = mix(col, (206, 170, 132), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    st_l = mix(STEEL, (226, 234, 240), 0.42)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(4):
        u = 0.18 + k * 0.21
        t.line([(u, 0.04), (u + 0.02, 0.96)], mix(col, deep, 0.30), 1.2)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(col, light, 0.26))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.5)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(col, dark, 0.40))
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.5)
    t.rect(0.0, 0.0, 0.07, 1.0, mix(col, dark, 0.30))
    t.rect(0.93, 0.0, 1.0, 1.0, mix(col, dark, 0.38))
    for vv in (0.22, 0.50, 0.78):
        nail(t, 0.5, vv, deep, st_l, 0.018, 0.024)


'''

NEW_COUNTER = '''def paint_counter(t, col, rng):
    # WALLS-PASS-13: 3 clean value bands, crisp board seams and fasteners.
    light = mix(col, (238, 208, 170), 0.40)
    dark = mix(col, WOOD, 0.62)
    deep = mix(WOOD, (18, 12, 8), 0.46)
    st_l = mix(STEEL, (226, 234, 240), 0.42)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    nb = 8
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.06), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.008, 0.06), (u + 0.008, 1.0)], mix(col, light, 0.30), 0.9)
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        if k % 2 == 0:
            t.rect(u0 + 0.008, 0.08, u1 - 0.008, 0.97, mix(col, light, 0.14))
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.rect(0.0, 0.06, 1.0, 0.11, mix(col, light, 0.30))
    t.rect(0.0, 0.11, 1.0, 0.17, mix(dark, deep, 0.30))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.7)
    t.line([(0.0, 0.17), (1.0, 0.17)], deep, 1.7)
    t.rect(0.0, 0.62, 1.0, 0.66, mix(dark, deep, 0.30))
    t.line([(0.0, 0.62), (1.0, 0.62)], deep, 1.4)
    t.rect(0.0, 0.86, 1.0, 1.0, mix(col, dark, 0.42))
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.6)
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    for k in range(1, nb, 1):
        u = k / float(nb)
        nail(t, u - 0.02, 0.08, deep, st_l, 0.010, 0.016)
        nail(t, u - 0.02, 0.84, deep, st_l, 0.010, 0.016)


'''

t = open(ATLAS, encoding="utf-8", newline="").read()
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_trader_post", NEW_POST), ("paint_counter", NEW_COUNTER)):
        s = t.index("def " + fname + "(")
        e = t.find("\ndef ", s + 5)
        if e == -1:
            raise SystemExit("ERROR next def missing after " + fname)
        t = t[:s] + newfn + t[e + 1:]
    t = MARKER + "\n" + t
    open(ATLAS, "w", encoding="utf-8", newline="").write(t)
    print("patched:", ATLAS)

t = open(SPEC, encoding="utf-8", newline="").read()
if "WALLS-PASS-13-survivor-camp" not in t:
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-13-survivor-camp -->\n"
    open(SPEC, "w", encoding="utf-8", newline="").write(t)
    print("patched:", SPEC)

t = open(README, encoding="utf-8", newline="").read()
if "WALLS-PASS-13-survivor-camp" not in t:
    note = ("- **Region polish WALLS and trim round 3 (WALLS-PASS-13-survivor-camp):** "
            "paint_trader_post (Trader_Post_L/R) and paint_counter (Trader_Counter) cleaned: "
            "hatch, blobs and wear removed; 3 value bands, crisp seams and fasteners kept; "
            "tri counts unchanged at 3,988 paint / 3,988 ink / 7,976 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    open(README, "w", encoding="utf-8", newline="").write(t)
    print("patched:", README)

t = open(COORD, encoding="utf-8", newline="").read()
if "walls-pass-13-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish WALLS round 3 (critic FAIL 6): clean paint_trader_post and "
            "paint_counter (no hatch/blobs/wear); tri counts unchanged 3988 paint / 3988 ink / 7976 total "
            "(branch model/survivor-camp). <!-- walls-pass-13-survivor-camp-coord -->\n")
    t = t.rstrip("\r\n") + "\n" + line
    open(COORD, "w", encoding="utf-8", newline="").write(t)
    print("patched:", COORD)

r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
for f in (LAYOUT, BUILD, ATLAS, PRECHECK):
    r = subprocess.run([sys.executable, "-m", "py_compile", f], cwd=os.getcwd())
    if r.returncode != 0:
        raise SystemExit("ERROR py_compile %s" % f)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck failed")
print("done")
