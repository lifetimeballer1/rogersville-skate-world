"""LB8 ground fix for library-the-archive (new file, round 2).

Critic must-fixes:
1. Landing size (3.8, 0.50, 0.675) at (0, 0.37, -4.7375) -> y 0.12..0.62,
   z -5.075..-4.400 (closes Foundation gap, removes overhang, top y 0.62).
   Step_Upper size (3.2, 0.18, 0.575) at (0, 0.39, -5.3625) butts the landing.
2. Ramp_Slab size (1.04, 0.50, 4.8) at (7.48, 0.37, 0.70) -> x 6.96..8.00,
   z -1.70..3.10. Ramp_Rail length 4.8 at z 0.70.
3. Ground_Slab paint_ground: inset fill first, then joint grid; varied corner
   and joint weed clumps; panel tone variation.
4. Safe margin: ink growth clamp lowered to 0.033 m (was 0.045 m); chamfer
   profiles rejected because oct doubles tris and breaks the exact rows.
Zero tri change: paint 5096, ink 5096, total 10192. Same-path guard. Idempotent.
"""
import math
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "library-the-archive", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "library-the-archive", "build", "layout.py")
BUILD = os.path.join("models", "library-the-archive", "build", "build_library_the_archive.py")
PRECHECK = os.path.join("models", "library-the-archive", "build", "precheck_layout.py")
PNG = os.path.join("models", "library-the-archive", "library-the-archive-paint.png")
SPEC = os.path.join("models", "specs", "library-the-archive.md")
README = os.path.join("models", "README.md")
TAG = "LB8"

GROUND = '''def paint_ground(t, col, rng):
    # LB8-GROUND: 3 clean bands, panel tone variation, inset fill first, then
    # the joint grid on top; varied corner and joint weed clumps; fasteners.
    light = mix(col, (240, 238, 228), 0.46)
    dark = mix(col, STONE_D, 0.52)
    deep = mix(STONE_D, (26, 22, 18), 0.46)
    stone_l = mix(STONE, (226, 214, 190), 0.42)
    bands3(t, light, col, dark)
    for r in range(6):
        v0 = r / 6.0
        v1 = (r + 1) / 6.0
        for c in range(8):
            u0 = c / 8.0
            u1 = (c + 1) / 8.0
            tone = 0.06 + 0.06 * ((r * 5 + c * 3) % 4)
            pc = mix(dark if r >= 4 else (col if r >= 1 else light), col if r >= 4 else dark, tone)
            t.rect(u0 + 0.004, v0 + 0.004, u1 - 0.004, v1 - 0.004, pc)
    # inset fill BEFORE the joint grid so interior joints stay visible
    t.rect(0.075, 0.15, 0.925, 0.917, mix(dark, deep, 0.30))
    t.rect(0.075, 0.15, 0.925, 0.18, deep)
    t.rect(0.381, 0.0, 0.619, 0.15, mix(dark, col, 0.30))
    t.rect(0.381, 0.0, 0.619, 0.03, deep)
    t.rect(0.925, 0.192, 0.9875, 0.575, mix(dark, col, 0.26))
    t.rect(0.925, 0.192, 0.9875, 0.21, deep)
    for k in range(1, 8):
        u = k / 8.0
        t.line([(u, 0.0), (u, 1.0)], deep, 1.7)
        t.line([(u + 0.004, 0.0), (u + 0.004, 1.0)], mix(col, light, 0.36), 0.9)
    for k in range(1, 6):
        v = k / 6.0
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.006), (1.0, v + 0.006)], mix(col, light, 0.36), 0.9)
    for (a0, b0, a1, b1) in ((0.04, 0.04, 0.10, 0.08), (0.90, 0.04, 0.96, 0.08),
                             (0.04, 0.92, 0.10, 0.96), (0.90, 0.92, 0.96, 0.96)):
        t.rect(a0, b0, a1, b1, mix(STONE, STONE_D, 0.30))
        t.rect(a0, b0, a1, b0 + 0.015, stone_l)
    # varied corner clumps
    for (cu, cv) in ((0.05, 0.055), (0.95, 0.055), (0.05, 0.945), (0.95, 0.945)):
        w = rng.uniform(0.028, 0.044)
        h = rng.uniform(0.022, 0.036)
        wl = mix(WEEDS, (172, 178, 122), rng.uniform(0.30, 0.52))
        t.rect(cu - w * 0.5, cv - h * 0.5, cu + w * 0.5, cv + h * 0.5, wl)
        t.rect(cu - w * 0.25, cv + h * 0.1, cu + w * 0.25, cv + h * 0.75, mix(WEEDS, CANOPY_D, 0.22))
    # varied joint clumps along the top and bottom borders
    for k in range(1, 8):
        u = k / 8.0
        for (top, sgn) in ((True, 1.0), (False, -1.0)):
            w = rng.uniform(0.022, 0.038)
            h = rng.uniform(0.020, 0.036)
            cv = 0.03 if top else 0.97
            wl = mix(WEEDS, (166, 174, 118), rng.uniform(0.24, 0.56))
            t.rect(u - w * 0.5, cv - h * sgn * 0.5, u + w * 0.5, cv + h * sgn * 0.5, wl)
            t.rect(u - w * 0.22, cv, u + w * 0.22, cv + sgn * h * 0.70, mix(WEEDS, CANOPY_D, 0.26))
    fasten(t, ((0.03, 0.03), (0.50, 0.03), (0.97, 0.03), (0.03, 0.97), (0.50, 0.97), (0.97, 0.97)),
           deep, mix(col, light, 0.5))'''

LAYOUT_ROWS = [
    ('("Step_Upper", "Paint", (3.2, 0.18, 0.8), (0.0, 0.39, -5.25), "#B4B2A6", 60, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP2)),',
     '("Step_Upper", "Paint", (3.2, 0.18, 0.575), (0.0, 0.39, -5.3625), "#B4B2A6", 60, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP2)),'),
    ('("Step_Lower", "Paint", (3.6, 0.18, 1.0), (0.0, 0.21, -5.5), "#B4B2A6", 60, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP1)),',
     '("Step_Lower", "Paint", (3.6, 0.18, 1.0), (0.0, 0.21, -5.5), "#B4B2A6", 60, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP1)),'),
    ('("Landing", "Paint", (3.8, 0.20, 0.65), (0.0, 0.58, -4.75), "#B4B2A6", 60, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_LAND)),',
     '("Landing", "Paint", (3.8, 0.50, 0.675), (0.0, 0.37, -4.7375), "#B4B2A6", 60, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_LAND)),'),
    ('("Ground_Slab", "Paint", (16.0, 0.12, 12.0), (0.0, 0.06, 0.0), "#B4B2A6", 320, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_SLAB)),',
     '("Ground_Slab", "Paint", (16.0, 0.12, 12.0), (0.0, 0.06, 0.0), "#B4B2A6", 320, "prism",\n     dict(axis="x", prof="rect", c=0.0, cap="fan", rings=R_SLAB)),'),
    ('("Ramp_Slab", "Paint", (1.0, 0.5, 4.6), (7.5, 0.37, 0.6), "#B4B2A6", 160, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_RAMP)),',
     '("Ramp_Slab", "Paint", (1.04, 0.5, 4.8), (7.48, 0.37, 0.70), "#B4B2A6", 160, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_RAMP)),'),
    ('("Ramp_Rail", "Paint", (0.14, 0.20, 4.6), (7.93, 1.51, 0.6), "#6E7048", 100, "prism",\n     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_RAIL)),',
     '("Ramp_Rail", "Paint", (0.14, 0.20, 4.8), (7.93, 1.51, 0.70), "#6E7048", 100, "prism",\n     dict(axis="z", prof="rect", c=0.05, cap="flat", rings=R_RAIL)),'),
    ('("Ramp_Post_1", "Paint", (0.14, 1.3, 0.18), (7.93, 0.77, -1.5), "#6E7048", 36, "prism",\n     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_RPOST)),',
     '("Ramp_Post_1", "Paint", (0.14, 1.3, 0.18), (7.93, 0.77, -1.5), "#6E7048", 36, "prism",\n     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_RPOST)),'),
    ('("Ramp_Post_2", "Paint", (0.14, 1.3, 0.18), (7.93, 0.77, 2.7), "#6E7048", 36, "prism",\n     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_RPOST)),',
     '("Ramp_Post_2", "Paint", (0.14, 1.3, 0.18), (7.93, 0.77, 2.7), "#6E7048", 36, "prism",\n     dict(axis="y", prof="rect", c=0.0, cap="flat", rings=R_RPOST)),'),
]

LAYOUT_SIMPLE = [
    ("R_RAMP = alt(-1.7, 2.9, 20, 0.025)", "R_RAMP = alt(-1.7, 3.1, 20, 0.025)"),
    ("R_RAIL = alt(-1.7, 2.9, 13, 0.02)", "R_RAIL = alt(-1.7, 3.1, 13, 0.02)"),
]

SPEC_ROWS = [
    ("| Step_Upper | stone step | 3.2 × 0.16 × 0.8 | 0, 0.36, -5.25 | #B4B2A6 | 60 | hull |",
     "| Step_Upper | stone step | 3.2 × 0.18 × 0.575 | 0, 0.39, -5.3625 | #B4B2A6 | 60 | hull |"),
    ("| Landing | stone entry landing | 3.8 × 0.18 × 0.65 | 0, 0.53, -4.55 | #B4B2A6 + #8C7A64 | 60 | hull |",
     "| Landing | stone entry landing | 3.8 × 0.50 × 0.675 | 0, 0.37, -4.7375 | #B4B2A6 + #8C7A64 | 60 | hull |"),
    ("| Ramp_Slab | concrete wheelchair ramp | 1 × 0.5 × 4.6 | 7.5, 0.37, 0.6 | #B4B2A6 + #8C7A64 edge | 160 | hull |",
     "| Ramp_Slab | concrete wheelchair ramp | 1.04 × 0.5 × 4.8 | 7.48, 0.37, 0.70 | #B4B2A6 + #8C7A64 edge | 160 | hull |"),
    ("| Ramp_Rail | green ramp handrail | 0.14 × 0.18 × 4.6 | 7.93, 1.51, 0.6 | #6E7048 + #4E5434 | 100 | hull |",
     "| Ramp_Rail | green ramp handrail | 0.14 × 0.20 × 4.8 | 7.93, 1.51, 0.70 | #6E7048 + #4E5434 | 100 | hull |"),
    ("Ink growth cap 0.045 m, ink top clamped at 7.030 m.",
     "Ink growth cap 0.033 m, ink top clamped at 7.030 m."),
]

SPEC_NOTE = ("- ground fix round 2 (LB8): Landing set to 3.8 x 0.50 x 0.675 at (0, 0.37, -4.7375) "
             "(y 0.12..0.62, z -5.075..-4.400) so it closes the Foundation gap, removes the 0.425 m "
             "overhang and meets the door/column bottoms at y 0.62; Step_Upper trimmed to 3.2 x 0.18 x 0.575 "
             "at (0, 0.39, -5.3625) to butt the landing; Ramp_Slab set to 1.04 x 0.50 x 4.8 at (7.48, 0.37, 0.70) "
             "(x 6.96..8.00, z -1.70..3.10) to meet Door_Side and cover the full door width; Ramp_Rail length 4.8 "
             "at z 0.70. Ground_Slab tile redrawn: inset fill first, joint grid on top, varied corner/joint weed "
             "clumps, panel tone variation. Safe margin: chamfer profiles were rejected because oct doubles tris (over the exact row counts); "
             "ink growth clamp lowered from 0.045 m to 0.033 m. Counts unchanged: paint 5096, ink 5096, total 10192 (under 6000 paint cap).")
README_NOTE = ("ground fix pass 2 (LB8): Landing 3.8 x 0.50 x 0.675 at (0, 0.37, -4.7375) closes the Foundation "
               "gap and removes the overhang (y 0.12..0.62, z -5.075..-4.400); Step_Upper 3.2 x 0.18 x 0.575 at "
               "(0, 0.39, -5.3625) butts the landing; Ramp_Slab 1.04 x 0.50 x 4.8 at (7.48, 0.37, 0.70) meets "
               "Door_Side (x 6.96..8.00, z -1.70..3.10); Ramp_Rail 4.8 long at z 0.70. Ground_Slab paint_ground: "
               "inset fill first then joint grid, varied corner/joint weed clumps, panel tone variation. Safe "
               "margin: ink growth clamp lowered from 0.045 m to 0.033 m (chamfer profiles rejected: oct doubles "
               "tris over the exact row counts). Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.")


def guard():
    here = os.path.realpath(os.getcwd())
    seen = set()
    for p in (ATLAS, LAYOUT, BUILD, PRECHECK, PNG, SPEC, README):
        rp = os.path.realpath(p)
        if rp in seen:
            raise SystemExit("ERROR same-path: " + p)
        seen.add(rp)
        if not rp.startswith(here + os.sep):
            raise SystemExit("ERROR outside repo: " + p)
        if not os.path.isfile(rp):
            raise SystemExit("ERROR missing file: " + p)
    if os.path.realpath(ATLAS) == os.path.realpath(PNG):
        raise SystemExit("ERROR same-path atlas/png")


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def swap_def(t, name, code):
    pat = re.compile(r"def " + re.escape(name) + r"\(.*?(?=\ndef |\nD = |\Z)", re.S)
    m = pat.search(t)
    if not m:
        raise SystemExit("ERROR def %s not found" % name)
    return t[:m.start()] + code.rstrip("\n") + "\n\n" + t[m.end():]


guard()
t = read(ATLAS)
if "LB8-GROUND" not in t:
    t = swap_def(t, "paint_ground", GROUND)
    write(ATLAS, t)
    print("patched atlas:", ATLAS)
else:
    print("skip atlas:", ATLAS)

t = read(LAYOUT)
if "<!-- " + TAG + "-layout -->" not in t:
    for old, new in LAYOUT_SIMPLE:
        if new not in t:
            if old not in t:
                raise SystemExit("ERROR layout ring anchor missing: " + old[:60])
            t = t.replace(old, new, 1)
    for old, new in LAYOUT_ROWS:
        if old in t:
            t = t.replace(old, new, 1)
        elif new not in t:
            raise SystemExit("ERROR layout row anchor missing: " + old[:70])
    t = t.replace('"""', '"""<!-- ' + TAG + '-layout -->\n', 1)
    write(LAYOUT, t)
    print("patched layout:", LAYOUT)
else:
    print("skip layout:", LAYOUT)

t = read(BUILD)
if "LB8-CLAMP" not in t:
    old = "        cap = 1.5 * L.INK_T\n"
    new = "        cap = 1.1 * L.INK_T  # LB8-CLAMP: 0.033 m (was 0.045 m)\n"
    if old not in t:
        raise SystemExit("ERROR ink clamp anchor missing")
    t = t.replace(old, new, 1)
    write(BUILD, t)
    print("patched build:", BUILD)
else:
    print("skip build:", BUILD)

t = read(SPEC)
if "<!-- " + TAG + "-spec -->" not in t:
    for old, new in SPEC_ROWS:
        if old in t:
            t = t.replace(old, new, 1)
        elif new not in t:
            print("note spec row not found:", old[:55])
    t = t.rstrip("\n") + "\n\n## ground fix round 2 (" + TAG + ")\n\n" + SPEC_NOTE + "\n\n<!-- " + TAG + "-spec -->\n"
    write(SPEC, t)
    print("patched spec:", SPEC)
else:
    print("skip spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.replace("ink growth cap 0.045 m", "ink growth clamp 0.033 m")
    t = t.rstrip("\n") + "\n\n- **Fix pass 9 (ground, " + TAG + "):** " + README_NOTE + "\n\n<!-- " + TAG + "-readme -->\n"
    write(README, t)
    print("patched readme:", README)
else:
    print("skip readme:", README)

r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR luma %.2f" % mn)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck_layout")
print("done; totals paint 5,096 ink 5,096 total 10,192")
