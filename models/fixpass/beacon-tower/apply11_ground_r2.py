"""GROUND region fix round 2 for beacon-tower (branch model/beacon-tower).

Run from the repo worktree root:
    python models/fixpass/beacon-tower/apply11_ground_r2.py

Critic FAIL fixes (round 2, score 6):
- (1) Footing anchor plates y 0.25..0.28 flush with footing top 0.28 ->
  set y 0.28..0.32 (footing base raised to top 0.28).
- (2) Solar_Foot mount rails y 0.15..0.19 flush with foot top 0.19 ->
  set y 0.19..0.23 (foot base raised to top 0.19).
- (3) Fuel_Can skids y 0..0.04 z -1.63..-1.57 / -1.43..-1.37 inside can
  footprint -> move to z -1.69..-1.65 and -1.35..-1.31 (proud of can faces),
  x 1.13..1.57.
- No tri count change (stays 4108 paint / 4108 ink / 8216 total).
Idempotent. New file, never edits apply8_ground.py.
"""
import os
import subprocess
import sys

BASE = os.path.join("models", "beacon-tower")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_beacon_tower.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PRECHECK = os.path.join(BASE, "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "beacon-tower.md")
README = os.path.join("models", "README.md")
MARKER = "# GROUND-PASS-11-beacon-tower"

t = open(LAYOUT, encoding="utf-8", newline="").read()
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    # PARTS rows
    for nm, x, z in (("Footing_FL", -1.1, -1.1), ("Footing_FR", 1.1, -1.1),
                     ("Footing_BL", -1.1, 1.1), ("Footing_BR", 1.1, 1.1)):
        old = '("%s", "Paint", (0.6, 0.28, 0.6), (%.1f, 0.14, %.1f)' % (nm, x, z)
        new = '("%s", "Paint", (0.6, 0.32, 0.6), (%.1f, 0.16, %.1f)' % (nm, x, z)
        if old not in t:
            raise SystemExit("ERROR row missing: " + nm)
        t = t.replace(old, new)
    old = '("Solar_Foot", "Paint", (1.0, 0.19, 1.0), (-1.8, 0.095, 0.2)'
    new = '("Solar_Foot", "Paint", (1.0, 0.23, 1.0), (-1.8, 0.115, 0.2)'
    if old not in t:
        raise SystemExit("ERROR Solar_Foot row missing")
    t = t.replace(old, new)
    old = '("Fuel_Can", "Paint", (0.44, 0.55, 0.3), (1.35, 0.275, -1.5)'
    new = '("Fuel_Can", "Paint", (0.44, 0.55, 0.38), (1.35, 0.275, -1.5)'
    if old not in t:
        raise SystemExit("ERROR Fuel_Can row missing")
    t = t.replace(old, new)
    # ground_extras boxes
    old = '''                boxes.append((cx + dx - 0.04, cx + dx + 0.04, 0.25, 0.28,
                              cz + dz - 0.04, cz + dz + 0.04))'''
    new = '''                boxes.append((cx + dx - 0.04, cx + dx + 0.04, 0.28, 0.32,
                              cz + dz - 0.04, cz + dz + 0.04))'''
    if old not in t:
        raise SystemExit("ERROR footing plates block missing")
    t = t.replace(old, new)
    old = '''        boxes = [
            (-2.25, -1.35, 0.15, 0.19, -0.15, -0.05),
            (-2.25, -1.35, 0.15, 0.19, 0.45, 0.55),
        ]'''
    new = '''        boxes = [
            (-2.25, -1.35, 0.19, 0.23, -0.15, -0.05),
            (-2.25, -1.35, 0.19, 0.23, 0.45, 0.55),
        ]'''
    if old not in t:
        raise SystemExit("ERROR solar rails block missing")
    t = t.replace(old, new)
    old = '''        boxes = [
            (1.13, 1.57, 0.0, 0.04, -1.63, -1.57),
            (1.13, 1.57, 0.0, 0.04, -1.43, -1.37),
        ]'''
    new = '''        boxes = [
            (1.13, 1.57, 0.0, 0.04, -1.69, -1.65),
            (1.13, 1.57, 0.0, 0.04, -1.35, -1.31),
        ]'''
    if old not in t:
        raise SystemExit("ERROR fuel skids block missing")
    t = t.replace(old, new)
    t = MARKER + "\n" + t
    open(LAYOUT, "w", encoding="utf-8", newline="").write(t)
    print("patched:", LAYOUT)

# build_geom: raise footing and solar foot bases to the new tops
b = open(BUILD, encoding="utf-8", newline="").read()
if "GROUND-PASS-11-beacon-tower" not in b:
    old = '''        elif name in ("Footing_FL", "Footing_FR", "Footing_BL", "Footing_BR"):
            vs, fs = L.gen_prism(prm, (pos[0], 0.125, pos[2]), (0.6, 0.25, 0.6))
        elif name == "Solar_Foot":
            vs, fs = L.gen_prism(prm, (pos[0], 0.075, pos[2]), (1.0, 0.15, 1.0))'''
    new = '''        elif name in ("Footing_FL", "Footing_FR", "Footing_BL", "Footing_BR"):
            vs, fs = L.gen_prism(prm, (pos[0], 0.14, pos[2]), (0.6, 0.28, 0.6))
        elif name == "Solar_Foot":
            vs, fs = L.gen_prism(prm, (pos[0], 0.095, pos[2]), (1.0, 0.19, 1.0))'''
    if old not in b:
        raise SystemExit("ERROR footing/solar base block missing")
    b = b.replace(old, new)
    b = "GROUND-PASS-11-beacon-tower\n" + b
    open(BUILD, "w", encoding="utf-8", newline="").write(b)
    print("patched:", BUILD)

# spec rows
t = open(SPEC, encoding="utf-8", newline="").read()
if "GROUND-PASS-11-beacon-tower" not in t:
    t = t.replace("| 0.6 × 0.28 × 0.6 | -1.1, 0.14, -1.1 |", "| 0.6 × 0.32 × 0.6 | -1.1, 0.16, -1.1 |")
    t = t.replace("| 0.6 × 0.28 × 0.6 | 1.1, 0.14, -1.1 |", "| 0.6 × 0.32 × 0.6 | 1.1, 0.16, -1.1 |")
    t = t.replace("| 0.6 × 0.28 × 0.6 | -1.1, 0.14, 1.1 |", "| 0.6 × 0.32 × 0.6 | -1.1, 0.16, 1.1 |")
    t = t.replace("| 0.6 × 0.28 × 0.6 | 1.1, 0.14, 1.1 |", "| 0.6 × 0.32 × 0.6 | 1.1, 0.16, 1.1 |")
    t = t.replace("| 1 × 0.19 × 1 | -1.8, 0.095, 0.2 |", "| 1 × 0.23 × 1 | -1.8, 0.115, 0.2 |")
    t = t.replace("| 0.44 × 0.55 × 0.3 | 1.35, 0.275, -1.5 |", "| 0.44 × 0.55 × 0.38 | 1.35, 0.275, -1.5 |")
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-11-beacon-tower -->\n"
    open(SPEC, "w", encoding="utf-8", newline="").write(t)
    print("patched:", SPEC)

# README geometry notes
t = open(README, encoding="utf-8", newline="").read()
if "GROUND-PASS-11-beacon-tower" not in t:
    reps = [
        ("Footing_FL/FR/BL/BR x +-1.1+-0.3, y 0..0.28, z +-1.1+-0.3 on the ground",
         "Footing_FL/FR/BL/BR x +-1.1+-0.3, y 0..0.32, z +-1.1+-0.3 on the ground"),
        ("Leg_FL/FR/BL/BR x +-1.2+-0.15, y 0.25..3.05, z +-1.2+-0.15 on the footing tops",
         "Leg_FL/FR/BL/BR x +-1.2+-0.15, y 0.25..3.05, z +-1.2+-0.15 (overlap the footing tops y 0.28)"),
        ("Solar_Panel tilted slab AABB x -2.3..-1.3, y 0.15..1.75, z -0.9..1.3 (bottom corner line y 0.15 sits on the Solar_Foot top y 0.15, edge touches the back-left leg at x -1.31..-1.3); Solar_Foot x -2.3..-1.3, y 0..0.19, z -0.3..0.7 on the ground",
         "Solar_Panel tilted slab AABB x -2.3..-1.3, y 0.15..1.75, z -0.9..1.3 (bottom corner line y 0.15 embeds 0.04 into the Solar_Foot top y 0.19, edge touches the back-left leg at x -1.31..-1.3); Solar_Foot x -2.3..-1.3, y 0..0.23, z -0.3..0.7 on the ground"),
        ("Fuel_Can x 1.13..1.57, y 0..0.55, z -1.65..-1.35 (touches the generator at x 1.15)",
         "Fuel_Can x 1.13..1.57, y 0..0.55, z -1.69..-1.31 (skids proud of the can faces; touches the generator at x 1.15)"),
    ]
    for a, b in reps:
        if a not in t:
            raise SystemExit("ERROR README text missing: " + a[:50])
        t = t.replace(a, b)
    note = ("- **Region polish GROUND round 2 (GROUND-PASS-11-beacon-tower):** "
            "footing anchor plates moved to y 0.28..0.32 (footing base top 0.28); "
            "Solar_Foot mount rails moved to y 0.19..0.23 (foot base top 0.19); "
            "Fuel_Can skids moved proud to z -1.69..-1.65 and -1.35..-1.31, x 1.13..1.57; "
            "tri counts unchanged at 4,108 paint / 4,108 ink / 8,216 total.\n\n")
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
