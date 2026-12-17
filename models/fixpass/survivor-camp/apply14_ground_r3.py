"""GROUND AND PAD region fix round 3 for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply14_ground_r3.py

Critic FAIL fixes (round 3, score 6):
- Pad/apron raised top 0.12 above ground 0.10 is fixed.
- Clean dirty tiles: paint_tower_platform (Tower_Platform), paint_fire_ring
  (Campfire_Ring), paint_fire_logs (Campfire_Logs), paint_stash (Stash_Crate).
  Remove hatch, blobs and wear; keep 3 value bands, seams and fasteners.
- No tri count change (stays 3988 paint / 3988 ink / 7976 total).
Idempotent. New file, never edits apply12_ground_r2.py.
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
MARKER = "# GROUND-PASS-14-survivor-camp"

NEW_PLATFORM = '''def paint_tower_platform(t, col, rng):
    # GROUND-PASS-14: 3 clean value bands, crisp deck seams and fasteners.
    light = mix(col, (226, 196, 160), 0.40)
    dark = mix(col, WOOD, 0.62)
    deep = mix(WOOD, (18, 12, 8), 0.46)
    st_l = mix(STEEL, (226, 234, 240), 0.42)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    nb = 9
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.30), 0.9)
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        t.rect(u0 + 0.008, 0.03, u1 - 0.008, 0.97, mix(col, light if k % 2 else dark, 0.14))
        vj = 0.50
        t.line([(u0, vj), (u1, vj)], deep, 1.4)
        nail(t, u0 + 0.030, vj - 0.03, deep, st_l)
        nail(t, u0 + 0.030, vj + 0.03, deep, st_l)
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)
    t.line([(0.0, 0.035), (1.0, 0.035)], deep, 1.5)
    t.line([(0.0, 0.965), (1.0, 0.965)], deep, 1.5)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, st_l)


'''

NEW_RING = '''def paint_fire_ring(t, col, rng):
    # GROUND-PASS-14: 3 clean value bands, crisp stone ring, no hatch/blobs/wear.
    light = mix(col, (206, 200, 188), 0.42)
    dark = mix(col, SLATE, 0.58)
    deep = mix(SLATE, (18, 20, 24), 0.46)
    ash = mix(SLATE, (22, 22, 22), 0.55)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    t.ell(0.5, 0.5, 0.30, 0.30, mix(dark, SLATE, 0.30))
    t.ell(0.5, 0.5, 0.24, 0.24, ash)
    t.ell(0.47, 0.46, 0.13, 0.11, mix(ash, col, 0.30))
    nst = 9
    for k in range(nst):
        a = 2.0 * math.pi * k / nst + 0.25
        cu = 0.5 + 0.365 * math.cos(a)
        cv = 0.5 + 0.365 * math.sin(a)
        ru = 0.092
        rv = 0.080
        t.ell(cu + 0.010, cv + 0.012, ru + 0.014, rv + 0.014, deep)
        sc = mix(col, light if k % 2 == 0 else dark, 0.22)
        t.ell(cu, cv, ru, rv, sc)
        t.ell(cu - ru * 0.20, cv - rv * 0.28, ru * 0.62, rv * 0.50, mix(sc, light, 0.48))
        t.ell(cu + ru * 0.25, cv + rv * 0.30, ru * 0.55, rv * 0.42, mix(sc, dark, 0.45))
        t.ell(cu + ru * 0.10, cv + rv * 0.52, ru * 0.70, rv * 0.28, mix(dark, ash, 0.35))
        t.ell(cu - ru * 0.32, cv - rv * 0.10, ru * 0.22, rv * 0.20, mix(dark, deep, 0.35))


'''

NEW_LOGS = '''def paint_fire_logs(t, col, rng):
    # GROUND-PASS-14: 3 clean value bands, crisp crossed logs, no hatch/blobs/wear.
    light = mix(col, (122, 92, 66), 0.42)
    dark = mix(col, (14, 14, 14), 0.48)
    deep = mix(CHAR, (10, 10, 10), 0.50)
    ash_l = mix(CHAR, STEEL, 0.45)
    ash_d = mix(CHAR, (16, 16, 16), 0.40)
    end_o = mix(col, light, 0.30)
    end_i = mix(light, (190, 150, 104), 0.40)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for (u0, v0, u1, v1, wdt) in ((0.12, 0.62, 0.86, 0.36, 0.11), (0.16, 0.30, 0.84, 0.70, 0.10),
                                 (0.30, 0.76, 0.72, 0.24, 0.09)):
        du, dv = u1 - u0, v1 - v0
        ln = math.hypot(du, dv)
        nu, nv = -dv / ln * wdt, du / ln * wdt
        t.poly([(u0 + nu, v0 + nv), (u1 + nu, v1 + nv), (u1 - nu, v1 - nv), (u0 - nu, v0 - nv)], col)
        t.poly([(u0, v0), (u1, v1), (u1 - nu, v1 - nv), (u0 - nu, v0 - nv)], mix(col, light, 0.22))
        t.poly([(u0 + nu, v0 + nv), (u1 + nu, v1 + nv), (u1, v1), (u0, v0)], dark)
        t.line([(u0 + nu, v0 + nv), (u1 + nu, v1 + nv)], deep, 1.6)
        t.line([(u0 - nu, v0 - nv), (u1 - nu, v1 - nv)], deep, 1.6)
        t.ell(u0, v0, wdt * 0.55, wdt * 0.55 * 0.9, end_o)
        t.ring(u0, v0, wdt * 0.55, wdt * 0.55 * 0.9, deep, 1.5, 16)
        t.ring(u0, v0, wdt * 0.30, wdt * 0.28, end_i, 1.4, 14)
        t.ell(u0, v0, wdt * 0.12, wdt * 0.11, col)
        t.ell(u1, v1, wdt * 0.42, wdt * 0.40, deep)
    for (cu, cv, ru, rv) in ((0.22, 0.90, 0.10, 0.035), (0.50, 0.92, 0.12, 0.030),
                             (0.78, 0.90, 0.10, 0.035), (0.36, 0.86, 0.08, 0.028),
                             (0.64, 0.86, 0.08, 0.028)):
        t.ell(cu, cv, ru, rv, ash_l)
        t.ell(cu, cv + 0.010, ru * 0.70, rv * 0.55, ash_d)
    for (u, v) in ((0.40, 0.46), (0.58, 0.54), (0.50, 0.40), (0.46, 0.60)):
        t.ell(u, v, 0.012, 0.010, mix(RUST, (236, 120, 50), 0.35))


'''

NEW_STASH = '''def paint_stash(t, col, rng):
    # GROUND-PASS-14: 3 clean value bands, crisp crate seams, brackets, tarp patch.
    light = mix(col, (206, 170, 132), 0.40)
    dark = mix(col, (24, 16, 12), 0.46)
    deep = mix(dark, (8, 6, 4), 0.42)
    st = SLATE
    st_l = mix(STEEL, (226, 234, 240), 0.42)
    st_d = mix(SLATE, (18, 22, 26), 0.46)
    tp = OLIVE
    tp_l = mix(OLIVE, OLIVE_L, 0.50)
    tp_d = mix(OLIVE, OLIVE_D, 0.60)
    tp_deep = mix(OLIVE_D, (14, 16, 10), 0.48)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    nb = 6
    for k in range(1, nb):
        u = k / float(nb)
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.30), 0.9)
    for k in range(nb):
        u0 = k / float(nb)
        u1 = (k + 1) / float(nb)
        if k % 2 == 1:
            t.rect(u0 + 0.008, 0.03, u1 - 0.008, 0.97, mix(col, light, 0.14))
    for (u0, u1) in ((0.14, 0.22), (0.78, 0.86)):
        t.rect(u0, 0.08, u1, 0.96, st)
        t.rect(u0, 0.08, u0 + (u1 - u0) * 0.34, 0.96, mix(st, (204, 218, 228), 0.40))
        t.rect(u1 - (u1 - u0) * 0.22, 0.08, u1, 0.96, st_d)
        t.line([(u0, 0.08), (u0, 0.96)], deep, 1.6)
        t.line([(u1, 0.08), (u1, 0.96)], deep, 1.6)
        t.line([(u0, 0.08), (u1, 0.08)], deep, 1.6)
        t.line([(u0, 0.96), (u1, 0.96)], deep, 1.6)
        for vv in (0.20, 0.42, 0.66, 0.88):
            nail(t, (u0 + u1) * 0.5, vv, deep, st_l, 0.012, 0.018)
    for (u0, v0, u1, v1) in ((0.02, 0.02, 0.13, 0.13), (0.87, 0.02, 0.98, 0.13),
                             (0.02, 0.87, 0.13, 0.98), (0.87, 0.87, 0.98, 0.98)):
        t.rect(u0, v0, u1, v1, st)
        t.rect(u0, v0, u1, v0 + (v1 - v0) * 0.30, mix(st, (204, 218, 228), 0.40))
        t.line([(u0, v0), (u1, v0)], deep, 1.5)
        t.line([(u0, v1), (u1, v1)], deep, 1.5)
        t.line([(u0, v0), (u0, v1)], deep, 1.5)
        t.line([(u1, v0), (u1, v1)], deep, 1.5)
        nail(t, (u0 + u1) * 0.5, (v0 + v1) * 0.5, deep, st_l, 0.012, 0.018)
    t.rect(0.40, 0.42, 0.60, 0.56, st)
    t.rect(0.40, 0.42, 0.60, 0.462, mix(st, (204, 218, 228), 0.40))
    t.rect(0.40, 0.52, 0.60, 0.56, st_d)
    t.line([(0.40, 0.42), (0.60, 0.42)], deep, 1.6)
    t.line([(0.40, 0.56), (0.60, 0.56)], deep, 1.6)
    t.ell(0.50, 0.49, 0.024, 0.034, deep)
    t.ell(0.494, 0.482, 0.010, 0.015, st_l)
    t.rect(0.02, 0.02, 0.46, 0.34, tp)
    t.rect(0.02, 0.02, 0.46, 0.115, tp_l)
    t.rect(0.02, 0.27, 0.46, 0.34, tp_d)
    t.poly([(0.36, 0.34), (0.46, 0.34), (0.46, 0.40), (0.40, 0.34)], tp)
    t.poly([(0.18, 0.02), (0.26, 0.02), (0.30, 0.34), (0.22, 0.34)], tp_d)
    t.poly([(0.30, 0.02), (0.34, 0.02), (0.40, 0.34), (0.36, 0.34)], tp_l)
    t.line([(0.02, 0.02), (0.46, 0.02)], tp_deep, 1.7)
    t.line([(0.02, 0.34), (0.46, 0.34)], tp_deep, 1.7)
    t.line([(0.02, 0.02), (0.02, 0.34)], tp_deep, 1.7)
    t.line([(0.46, 0.02), (0.46, 0.34)], tp_deep, 1.7)
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.rect(0.0, 0.965, 1.0, 1.0, deep)


'''

t = open(ATLAS, encoding="utf-8", newline="").read()
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_tower_platform", NEW_PLATFORM),
                         ("paint_fire_ring", NEW_RING),
                         ("paint_fire_logs", NEW_LOGS),
                         ("paint_stash", NEW_STASH)):
        s = t.index("def " + fname + "(")
        if fname == "paint_stash":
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
if "GROUND-PASS-14-survivor-camp" not in t:
    t = t.rstrip("\n") + "\n\n<!-- GROUND-PASS-14-survivor-camp -->\n"
    open(SPEC, "w", encoding="utf-8", newline="").write(t)
    print("patched:", SPEC)

t = open(README, encoding="utf-8", newline="").read()
if "GROUND-PASS-14-survivor-camp" not in t:
    note = ("- **Region polish GROUND and pad round 3 (GROUND-PASS-14-survivor-camp):** "
            "paint_tower_platform, paint_fire_ring, paint_fire_logs and paint_stash cleaned: "
            "hatch, blobs and wear removed; 3 value bands, seams and fasteners kept; "
            "tri counts unchanged at 3,988 paint / 3,988 ink / 7,976 total.\n\n")
    marker_line = "<!-- fixpass1-survivor-camp-readme -->"
    if marker_line not in t:
        raise SystemExit("ERROR README marker missing")
    t = t.replace(marker_line, note + marker_line, 1)
    open(README, "w", encoding="utf-8", newline="").write(t)
    print("patched:", README)

t = open(COORD, encoding="utf-8", newline="").read()
if "ground-pass-14-survivor-camp-coord" not in t:
    line = ("- survivor-camp region polish GROUND round 3 (critic FAIL 6): clean paint_tower_platform, "
            "paint_fire_ring, paint_fire_logs and paint_stash (no hatch/blobs/wear); tri counts unchanged "
            "3988 paint / 3988 ink / 7976 total (branch model/survivor-camp). "
            "<!-- ground-pass-14-survivor-camp-coord -->\n")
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
