"""ROOF region fix round 2 for beacon-tower (branch model/beacon-tower).

Run from the repo worktree root:
    python models/fixpass/beacon-tower/apply9_roof_r2.py

Critic FAIL fixes (round 2, score 6):
- Tarp hems/seams real; paint_tarp clean.
- Clean dirty top-prop tiles (remove all t.hatch and t.wear, keep 3 value
  bands, seams, fasteners): paint_mast (Mast), paint_dish (Dish), paint_yagi
  (Yagi_Boom, Yagi_Elem_1..3), paint_arm (Floodlight_Arm), paint_head
  (Floodlight_Head), paint_solar (Solar_Panel), paint_flag (Flag).
- No tri count change (stays 4108 paint / 4108 ink / 8216 total).
Idempotent. New file, never edits apply5_roof.py.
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
MARKER = "# ROOF-PASS-9-beacon-tower"

NEW_MAST = '''def paint_mast(t, col, rng):
    # ROOF-PASS-9: 3 clean value bands, crisp grain lines, steel bands, bolts.
    light = mix(col, (176, 124, 92), 0.42)
    dark = mix(col, (32, 20, 14), 0.50)
    deep = mix(MASTC, (16, 10, 6), 0.60)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(5):
        u = 0.16 + k * 0.17
        t.line([(u, 0.04), (u + 0.02, 0.96)], mix(dark, deep, 0.30), 1.2)
    for v in (0.08, 0.26, 0.46, 0.66, 0.88):
        t.rect(0.0, v - 0.030, 1.0, v + 0.030, mix(SEAM, deep, 0.35))
        t.rect(0.0, v - 0.030, 1.0, v - 0.012, mix(SEAM, (200, 208, 214), 0.35))
        t.rect(0.0, v + 0.016, 1.0, v + 0.030, mix(SEAM, (16, 18, 22), 0.40))
        for u in (0.24, 0.50, 0.76):
            t.ell(u, v, 0.045, 0.014, mix(SEAM, (220, 226, 232), 0.45))


'''

NEW_DISH = '''def paint_dish(t, col, rng):
    # ROOF-PASS-9: 3 clean value bands, crisp dish arcs, mount and bolts.
    light = mix(col, (255, 252, 244), 0.45)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    mount = SEAM
    mount_l = mix(SEAM, (200, 208, 214), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    cx, cy = 0.06, 0.50
    for i in range(4):
        pu = 0.30 + i * 0.19
        t.line([(pu, 0.06), (cx + pu * 0.86, 0.26), (cx + pu, 0.50), (cx + pu * 0.86, 0.74), (pu, 0.94)],
               mix(dark, deep, 0.35), 2.2)
        t.line([(pu + 0.018, 0.08), (cx + pu * 0.88, 0.28), (cx + pu + 0.018, 0.50),
                (cx + pu * 0.88, 0.72), (pu + 0.018, 0.92)], mix(col, light, 0.45), 1.0)
    t.ell(0.34, 0.50, 0.10, 0.07, mix(col, light, 0.35))
    t.ell(0.32, 0.47, 0.045, 0.030, light)
    t.rect(0.84, 0.0, 1.0, 1.0, mix(mount, deep, 0.25))
    t.rect(0.84, 0.0, 1.0, 1.0, mount)
    t.rect(0.86, 0.0, 0.90, 1.0, mount_l)
    t.rect(0.96, 0.0, 1.0, 1.0, mix(mount, (16, 18, 22), 0.40))
    t.line([(0.84, 0.0), (0.84, 1.0)], deep, 2.0)
    for v in (0.20, 0.50, 0.80):
        t.ell(0.93, v, 0.030, 0.030, mix(mount, (220, 226, 232), 0.45))
        t.ell(0.93, v, 0.014, 0.014, mount_l)


'''

NEW_YAGI = '''def paint_yagi(t, col, rng):
    # ROOF-PASS-9: 3 clean value bands, crisp tube seams and fasteners.
    light = mix(col, (226, 230, 234), 0.42)
    dark = mix(col, SEAM, 0.60)
    deep = mix(SEAM, (18, 22, 28), 0.50)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    long_axis = (t.w >= t.h)
    if long_axis:
        t.rect(0.0, 0.0, 1.0, 0.12, mix(col, light, 0.40))
        t.rect(0.0, 0.12, 1.0, 0.16, deep)
        t.rect(0.0, 0.84, 1.0, 1.0, mix(dark, deep, 0.35))
        for k in range(1, 6):
            u = k / 6.0
            t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
            t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.40), 0.9)
    else:
        t.rect(0.0, 0.0, 0.12, 1.0, mix(col, light, 0.40))
        t.rect(0.12, 0.0, 0.16, 1.0, deep)
        t.rect(0.84, 0.0, 1.0, 1.0, mix(dark, deep, 0.35))
        for k in range(1, 4):
            v = k / 4.0
            t.line([(0.0, v), (1.0, v)], deep, 1.6)
            t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(SEAM, (200, 208, 214), 0.35))


'''

NEW_ARM = '''def paint_arm(t, col, rng):
    # ROOF-PASS-9: 3 clean value bands, crisp bracket plates and bolts.
    light = mix(col, STEEL_L, 0.55)
    dark = mix(col, (18, 22, 28), 0.50)
    deep = mix(col, (10, 12, 16), 0.60)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.14, mix(col, light, 0.40))
    t.rect(0.0, 0.14, 1.0, 0.18, deep)
    t.rect(0.0, 0.84, 1.0, 1.0, mix(dark, deep, 0.35))
    for u0 in (0.0, 0.42, 0.84):
        t.rect(u0, 0.0, u0 + 0.16, 1.0, mix(col, dark, 0.30))
        t.rect(u0, 0.0, u0 + 0.16, 0.04, light)
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.8)
        t.line([(u0 + 0.16, 0.0), (u0 + 0.16, 1.0)], deep, 1.8)
        t.ell(u0 + 0.08, 0.50, 0.022, 0.10, mix(col, (220, 226, 232), 0.40))
        t.ell(u0 + 0.08, 0.50, 0.010, 0.05, deep)


'''

NEW_HEAD = '''def paint_head(t, col, rng):
    # ROOF-PASS-9: 3 clean value bands, crisp housing, lens panes and bolts.
    light = mix(col, STEEL_L, 0.60)
    dark = mix(col, (18, 22, 28), 0.50)
    deep = mix(col, (10, 12, 16), 0.60)
    lens = LAMP
    lens_l = mix(LAMP, (255, 244, 190), 0.50)
    lens_d = mix(LAMP, (120, 66, 14), 0.40)
    refl = CREAM
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(col, light, 0.45))
    t.rect(0.0, 0.08, 1.0, 0.11, deep)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.35))
    lx0, lx1, ly0, ly1 = 0.14, 0.86, 0.18, 0.82
    t.rect(lx0 - 0.035, ly0 - 0.035, lx1 + 0.035, ly1 + 0.035, deep)
    t.rect(lx0 - 0.022, ly0 - 0.022, lx1 + 0.022, ly1 + 0.022, refl)
    t.rect(lx0 - 0.022, ly0 - 0.022, lx1 + 0.022, ly0 + 0.02, mix(CREAM, (255, 250, 235), 0.40))
    t.rect(lx0 - 0.022, ly1 - 0.02, lx1 + 0.022, ly1 + 0.022, mix(CREAM, SAND, 0.45))
    for (u0, v0, u1, v1) in ((lx0, ly0, 0.47, 0.47), (0.53, ly0, lx1, 0.47),
                             (lx0, 0.53, 0.47, ly1), (0.53, 0.53, lx1, ly1)):
        t.rect(u0, v0, u1, v1, lens_d)
        t.rect(u0 + 0.02, v0 + 0.02, u1 - 0.02, v1 - 0.02, lens)
        t.rect(u0 + 0.04, v0 + 0.04, u1 - 0.04, v0 + (v1 - v0) * 0.55, lens_l)
        t.rect(u0 + 0.06, v0 + 0.06, u1 - 0.06, v0 + (v1 - v0) * 0.28, mix(CREAM, (255, 255, 240), 0.50))
    t.rect(0.47, ly0, 0.53, ly1, mix(col, dark, 0.45))
    t.rect(lx0, 0.47, lx1, 0.53, mix(col, dark, 0.45))
    for k in range(4):
        v = 0.035 + k * 0.012
        t.line([(0.10, v), (0.40, v)], deep, 1.6)
        t.line([(0.60, v), (0.90, v)], deep, 1.6)
    for (u, v) in ((0.06, 0.08), (0.94, 0.08), (0.06, 0.92), (0.94, 0.92)):
        t.ell(u, v, 0.028, 0.028, mix(col, (220, 226, 232), 0.45))
        t.ell(u, v, 0.013, 0.013, deep)


'''

NEW_SOLAR = '''def paint_solar(t, col, rng):
    # ROOF-PASS-9: 3 clean value bands, crisp cell grid, frame and bolts.
    frame = STEEL_L
    frame_l = mix(STEEL_L, (226, 230, 234), 0.42)
    frame_d = mix(SEAM, (18, 22, 28), 0.45)
    cell = col
    cell_l = mix(col, (140, 160, 178), 0.40)
    cell_d = mix(col, (16, 22, 30), 0.40)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, cell_l)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, cell_d)
    fb = 0.055
    t.rect(0.0, 0.0, 1.0, fb, frame)
    t.rect(0.0, 1.0 - fb, 1.0, 1.0, mix(frame, frame_d, 0.35))
    t.rect(0.0, 0.0, fb, 1.0, frame)
    t.rect(1.0 - fb, 0.0, 1.0, 1.0, mix(frame, frame_d, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.018, frame_l)
    t.rect(0.0, 0.0, 0.018, 1.0, frame_l)
    t.line([(0.0, fb), (1.0, fb)], frame_d, 2.0)
    t.line([(0.0, 1.0 - fb), (1.0, 1.0 - fb)], frame_d, 2.0)
    t.line([(fb, 0.0), (fb, 1.0)], frame_d, 2.0)
    t.line([(1.0 - fb, 0.0), (1.0 - fb, 1.0)], frame_d, 2.0)
    cu0, cv0, cu1, cv1 = 0.085, 0.085, 0.915, 0.915
    nc, nr = 4, 7
    for r in range(nr):
        for c in range(nc):
            u0 = cu0 + (cu1 - cu0) * c / nc; u1 = cu0 + (cu1 - cu0) * (c + 1) / nc
            v0 = cv0 + (cv1 - cv0) * r / nr; v1 = cv0 + (cv1 - cv0) * (r + 1) / nr
            gap = 0.010
            cc = mix(cell, cell_l, 0.20) if (r + c) % 3 else mix(cell, cell_d, 0.25)
            t.rect(u0 + gap, v0 + gap, u1 - gap, v1 - gap, cc)
            t.rect(u0 + gap, v0 + gap, u1 - gap, v0 + gap + (v1 - v0 - 2 * gap) * 0.20,
                   mix(cell_l, col, 0.30))
            t.line([(u0 + gap + 0.02, v1 - gap - 0.03), (u1 - gap - 0.02, v0 + gap + 0.04)], cell_d, 1.0)
    t.poly([(0.10, 0.52), (0.52, 0.10), (0.66, 0.10), (0.10, 0.66)], mix(col, (200, 214, 226), 0.30))
    t.poly([(0.16, 0.52), (0.52, 0.16), (0.58, 0.16), (0.16, 0.58)], mix(col, (226, 236, 244), 0.42))
    for (u, v) in ((0.03, 0.03), (0.97, 0.03), (0.03, 0.97), (0.97, 0.97),
                   (0.03, 0.50), (0.97, 0.50), (0.50, 0.03), (0.50, 0.97)):
        t.ell(u, v, 0.020, 0.016, mix(SEAM, (226, 232, 238), 0.45))


'''

NEW_FLAG = '''def paint_flag(t, col, rng):
    # ROOF-PASS-9: 3 clean value bands, crisp stripes, hoist edge, grommets.
    light = mix(col, (240, 150, 110), 0.42)
    dark = mix(col, (70, 26, 14), 0.55)
    deep = mix(col, (30, 12, 8), 0.60)
    stripe = BRASS
    stripe_l = mix(BRASS, (255, 244, 196), 0.40)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(5):
        v0 = 0.16 + k * 0.14
        if k % 2 == 0:
            t.rect(0.06, v0, 0.94, v0 + 0.09, stripe)
            t.rect(0.06, v0, 0.94, v0 + 0.025, stripe_l)
            t.rect(0.06, v0 + 0.07, 0.94, v0 + 0.09, mix(stripe, dark, 0.40))
    t.rect(0.0, 0.0, 0.07, 1.0, mix(col, dark, 0.35))
    t.rect(0.0, 0.0, 0.02, 1.0, light)
    t.line([(0.07, 0.0), (0.07, 1.0)], deep, 1.8)
    for k in range(8):
        v = 0.08 + k * 0.12
        ln = 0.05 if k % 2 == 0 else 0.08
        t.poly([(0.94, v), (0.94 - ln, v + 0.045), (0.94, v + 0.10)], mix(col, dark, 0.35))
    for (fu, fv) in ((0.04, 0.06), (0.04, 0.50), (0.04, 0.94), (0.94, 0.06), (0.94, 0.94)):
        t.ell(fu, fv, 0.020, 0.020, deep)
        t.ell(fu - 0.006, fv - 0.006, 0.010, 0.010, stripe_l)


'''

t = open(ATLAS, encoding="utf-8", newline="").read()
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_mast", NEW_MAST), ("paint_dish", NEW_DISH),
                         ("paint_yagi", NEW_YAGI), ("paint_arm", NEW_ARM),
                         ("paint_head", NEW_HEAD), ("paint_solar", NEW_SOLAR),
                         ("paint_flag", NEW_FLAG)):
        s = t.index("def " + fname + "(")
        if fname == "paint_flag":
            e = t.find("\n\nD = {", s + 5)
            if e == -1:
                raise SystemExit("ERROR D dict missing after " + fname)
            t = t[:s] + newfn + t[e + 2:]
        else:
            e = t.find("\ndef ", s + 5)
            if e == -1:
                raise SystemExit("ERROR next def missing after " + fname)
            t = t[:s] + newfn + t[e + 1:]
    t = MARKER + "\n" + t
    open(ATLAS, "w", encoding="utf-8", newline="").write(t)
    print("patched:", ATLAS)

t = open(SPEC, encoding="utf-8", newline="").read()
if "ROOF-PASS-9-beacon-tower" not in t:
    t = t.rstrip("\n") + "\n\n<!-- ROOF-PASS-9-beacon-tower -->\n"
    open(SPEC, "w", encoding="utf-8", newline="").write(t)
    print("patched:", SPEC)

t = open(README, encoding="utf-8", newline="").read()
if "ROOF-PASS-9-beacon-tower" not in t:
    note = ("- **Region polish ROOF round 2 (ROOF-PASS-9-beacon-tower):** "
            "paint_mast, paint_dish, paint_yagi, paint_arm, paint_head, paint_solar and paint_flag "
            "cleaned: all hatch and wear removed; 3 value bands, seams and fasteners kept; "
            "tri counts unchanged at 4,108 paint / 4,108 ink / 8,216 total.\n\n")
    marker_line = "<!-- fixpass1-beacon-tower-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    open(README, "w", encoding="utf-8", newline="").write(t)
    print("patched:", README)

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
