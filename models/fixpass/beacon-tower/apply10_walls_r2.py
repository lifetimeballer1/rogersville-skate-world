"""WALLS region fix round 2 for beacon-tower (branch model/beacon-tower).

Run from the repo worktree root:
    python models/fixpass/beacon-tower/apply10_walls_r2.py

Critic FAIL fixes (round 2, score 6):
- (1) Leg base/cap collars +-0.13 (0.26 leg width, flush) -> +-0.15 (20 mm proud).
- (2) Brace rail band z -1.26..-1.14 equals brace depth -> front z -1.30..-1.24,
  back z 1.24..1.30, left x -1.30..-1.24, right x 1.24..1.30.
- (3) Deck fascia boxes y 3.05..3.15 z 1.40..1.42 inside deck -> y 3.07..3.17,
  z +-1.42..+-1.46 and x +-1.42..+-1.46.
- Post caps y 4.25..4.29 fine.
- No tri count change (stays 4108 paint / 4108 ink / 8216 total).
Idempotent. New file, never edits apply7_walls.py.
"""
import os
import re
import subprocess
import sys

BASE = os.path.join("models", "beacon-tower")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_beacon_tower.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "beacon-tower.md")
README = os.path.join("models", "README.md")
MARKER = "# WALLS-PASS-10-beacon-tower"

t = open(LAYOUT, encoding="utf-8", newline="").read()
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    # PARTS rows: leg width 0.26 -> 0.30 (collars +-0.15)
    t = t.replace('("Leg_FL", "Paint", (0.26, 2.8, 0.26), (-1.2, 1.65, -1.2)',
                  '("Leg_FL", "Paint", (0.30, 2.8, 0.30), (-1.2, 1.65, -1.2)')
    t = t.replace('("Leg_FR", "Paint", (0.26, 2.8, 0.26), (1.2, 1.65, -1.2)',
                  '("Leg_FR", "Paint", (0.30, 2.8, 0.30), (1.2, 1.65, -1.2)')
    t = t.replace('("Leg_BL", "Paint", (0.26, 2.8, 0.26), (-1.2, 1.65, 1.2)',
                  '("Leg_BL", "Paint", (0.30, 2.8, 0.30), (-1.2, 1.65, 1.2)')
    t = t.replace('("Leg_BR", "Paint", (0.26, 2.8, 0.26), (1.2, 1.65, 1.2)',
                  '("Leg_BR", "Paint", (0.30, 2.8, 0.30), (1.2, 1.65, 1.2)')
    # Brace rows: rail proud of base (AABB z/x 0.15, centre +-1.225)
    t = t.replace('("Brace_Front", "Paint", (2.3, 1.6, 0.12), (0.0, 1.6, -1.2)',
                  '("Brace_Front", "Paint", (2.3, 1.6, 0.15), (0.0, 1.6, -1.225)')
    t = t.replace('("Brace_Back", "Paint", (2.3, 1.6, 0.12), (0.0, 1.6, 1.2)',
                  '("Brace_Back", "Paint", (2.3, 1.6, 0.15), (0.0, 1.6, 1.225)')
    t = t.replace('("Brace_Left", "Paint", (0.12, 1.6, 2.3), (-1.2, 1.6, 0.0)',
                  '("Brace_Left", "Paint", (0.15, 1.6, 2.3), (-1.225, 1.6, 0.0)')
    t = t.replace('("Brace_Right", "Paint", (0.12, 1.6, 2.3), (1.2, 1.6, 0.0)',
                  '("Brace_Right", "Paint", (0.15, 1.6, 2.3), (1.225, 1.6, 0.0)')
    # Deck row: fascia proud to +-1.46
    t = t.replace('("Deck", "Paint", (2.84, 0.2, 2.84), (0.0, 3.15, 0.0)',
                  '("Deck", "Paint", (2.92, 0.2, 2.92), (0.0, 3.15, 0.0)')
    # wall_extras boxes
    t = t.replace('(cx - 0.13, cx + 0.13, 0.25, 0.35, cz - 0.13, cz + 0.13),   # base collar',
                  '(cx - 0.15, cx + 0.15, 0.25, 0.35, cz - 0.15, cz + 0.15),   # base collar')
    t = t.replace('(cx - 0.13, cx + 0.13, 2.95, 3.05, cz - 0.13, cz + 0.13),   # cap collar',
                  '(cx - 0.15, cx + 0.15, 2.95, 3.05, cz - 0.15, cz + 0.15),   # cap collar')
    t = t.replace('boxes = [(-1.15, 1.15, 1.52, 1.68, -1.26, -1.14)]',
                  'boxes = [(-1.15, 1.15, 1.52, 1.68, -1.30, -1.24)]')
    t = t.replace('boxes = [(-1.15, 1.15, 1.52, 1.68, 1.14, 1.26)]',
                  'boxes = [(-1.15, 1.15, 1.52, 1.68, 1.24, 1.30)]')
    t = t.replace('boxes = [(-1.26, -1.14, 1.52, 1.68, -1.15, 1.15)]',
                  'boxes = [(-1.30, -1.24, 1.52, 1.68, -1.15, 1.15)]')
    t = t.replace('boxes = [(1.14, 1.26, 1.52, 1.68, -1.15, 1.15)]',
                  'boxes = [(1.24, 1.30, 1.52, 1.68, -1.15, 1.15)]')
    old_deck = '''        boxes = [
            (-1.42, 1.42, 3.05, 3.15, -1.42, -1.40),   # front fascia
            (-1.42, 1.42, 3.05, 3.15, 1.40, 1.42),     # back fascia
            (-1.42, -1.40, 3.05, 3.15, -1.40, 1.40),   # left fascia
            (1.40, 1.42, 3.05, 3.15, -1.40, 1.40),     # right fascia
        ]'''
    new_deck = '''        boxes = [
            (-1.42, 1.42, 3.07, 3.17, -1.46, -1.42),   # front fascia
            (-1.42, 1.42, 3.07, 3.17, 1.42, 1.46),     # back fascia
            (-1.46, -1.42, 3.07, 3.17, -1.42, 1.42),   # left fascia
            (1.42, 1.46, 3.07, 3.17, -1.42, 1.42),     # right fascia
        ]'''
    if old_deck not in t:
        raise SystemExit("ERROR deck fascia block not found")
    t = t.replace(old_deck, new_deck)
    t = MARKER + "\n" + t
    open(LAYOUT, "w", encoding="utf-8", newline="").write(t)
    print("patched:", LAYOUT)

# build_geom: keep brace base at +-1.2 while the row AABB includes the proud rail
b = open(BUILD, encoding="utf-8", newline="").read()
if "WALLS-PASS-10-beacon-tower" not in b:
    old_fb = '''        elif name in ("Brace_Front", "Brace_Back"):
            vs, fs = L.gen_prism(prm, pos, (2.3, 1.6, 0.1))
        elif name in ("Brace_Left", "Brace_Right"):
            vs, fs = L.gen_prism(prm, pos, (0.1, 1.6, 2.3))'''
    new_fb = '''        elif name in ("Brace_Front", "Brace_Back"):
            vs, fs = L.gen_prism(prm, (pos[0], pos[1], -1.2 if pos[2] < 0 else 1.2), (2.3, 1.6, 0.1))
        elif name in ("Brace_Left", "Brace_Right"):
            vs, fs = L.gen_prism(prm, (-1.2 if pos[0] < 0 else 1.2, pos[1], pos[2]), (0.1, 1.6, 2.3))'''
    if old_fb not in b:
        raise SystemExit("ERROR brace base block not found")
    b = b.replace(old_fb, new_fb)
    b = MARKER + "\n" + b
    open(BUILD, "w", encoding="utf-8", newline="").write(b)
    print("patched:", BUILD)

# spec rows
t = open(SPEC, encoding="utf-8", newline="").read()
if "WALLS-PASS-10-beacon-tower" not in t:
    t = t.replace("| 0.26 × 2.8 × 0.26 |", "| 0.30 × 2.8 × 0.30 |")
    t = t.replace("| 2.3 × 1.6 × 0.12 | 0, 1.6, -1.2 |", "| 2.3 × 1.6 × 0.15 | 0, 1.6, -1.225 |")
    t = t.replace("| 2.3 × 1.6 × 0.12 | 0, 1.6, 1.2 |", "| 2.3 × 1.6 × 0.15 | 0, 1.6, 1.225 |")
    t = t.replace("| 0.12 × 1.6 × 2.3 | -1.2, 1.6, 0 |", "| 0.15 × 1.6 × 2.3 | -1.225, 1.6, 0 |")
    t = t.replace("| 0.12 × 1.6 × 2.3 | 1.2, 1.6, 0 |", "| 0.15 × 1.6 × 2.3 | 1.225, 1.6, 0 |")
    t = t.replace("| 2.84 × 0.2 × 2.84 | 0, 3.15, 0 |", "| 2.92 × 0.2 × 2.92 | 0, 3.15, 0 |")
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-10-beacon-tower -->\n"
    open(SPEC, "w", encoding="utf-8", newline="").write(t)
    print("patched:", SPEC)

# README geometry notes
t = open(README, encoding="utf-8", newline="").read()
if "WALLS-PASS-10-beacon-tower" not in t:
    reps = [
        ("Leg_FL/FR/BL/BR x +-1.2+-0.13, y 0.25..3.05, z +-1.2+-0.13 on the footing tops",
         "Leg_FL/FR/BL/BR x +-1.2+-0.15, y 0.25..3.05, z +-1.2+-0.15 on the footing tops"),
        ("Brace_Front/Back x -1.15..1.15, y 0.8..2.4, z -1.26..-1.14 / 1.14..1.26 and Brace_Left/Right x -1.26..-1.14 / 1.14..1.26, y 0.8..2.4, z -1.15..1.15",
         "Brace_Front/Back x -1.15..1.15, y 0.8..2.4, z -1.30..-1.15 / 1.15..1.30 and Brace_Left/Right x -1.30..-1.15 / 1.15..1.30, y 0.8..2.4, z -1.15..1.15"),
        ("Deck x -1.42..1.42, y 3.05..3.25, z -1.42..1.42 on the leg tops y 3.05",
         "Deck x -1.46..1.46, y 3.05..3.25, z -1.46..1.46 on the leg tops y 3.05"),
    ]
    for a, b in reps:
        if a not in t:
            raise SystemExit("ERROR README text missing: " + a[:40])
        t = t.replace(a, b)
    note = ("- **Region polish WALLS round 2 (WALLS-PASS-10-beacon-tower):** "
            "leg base/cap collars widened to +-0.15 (20 mm proud of the 0.26 leg); "
            "brace rails moved proud to front z -1.30..-1.24, back z 1.24..1.30, left x -1.30..-1.24, "
            "right x 1.24..1.30; deck fascia boxes moved to y 3.07..3.17, z +-1.42..+-1.46 and "
            "x +-1.42..+-1.46; tri counts unchanged at 4,108 paint / 4,108 ink / 8,216 total.\n\n")
    marker_line = "<!-- fixpass1-beacon-tower-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    open(README, "w", encoding="utf-8", newline="").write(t)
    print("patched:", README)

for f in (LAYOUT, BUILD, ATLAS, PRECHECK):
    r = subprocess.run([sys.executable, "-m", "py_compile", f], cwd=os.getcwd())
    if r.returncode != 0:
        raise SystemExit("ERROR py_compile %s" % f)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck failed")
print("done")
