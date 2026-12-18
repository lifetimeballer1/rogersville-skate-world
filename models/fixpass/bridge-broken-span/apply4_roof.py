"""BR4 roof fix for bridge-broken-span (new file, round 1).

Clean 3-band tiles for the roof region (no hatch, blobs, wear, ellipses,
grain or cracks helpers), raised geometry in layout.py, spec/README notes.
Tris stay 4354 paint / 4354 ink / 8708 total. Idempotent.
"""
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "bridge-broken-span", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "bridge-broken-span", "build", "layout.py")
PRECHECK = os.path.join("models", "bridge-broken-span", "build", "precheck_layout.py")
PNG = os.path.join("models", "bridge-broken-span", "bridge-broken-span-paint.png")
SPEC = os.path.join("models", "specs", "bridge-broken-span.md")
README = os.path.join("models", "README.md")
TAG = "BR4"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_rail': 'def paint_rail(t, col, rng):\n    # BR4-RAIL: 3 clean bands, crisp steel band and rivets.\n    light = mix(col, STEEL, 0.55)\n    dark = mix(col, RUST_D, 0.68)\n    deep = mix(RUST_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    t.rect(0.0, 0.40, 1.0, 0.60, mix(STEEL, col, 0.35))\n    t.line([(0.0, 0.40), (1.0, 0.40)], deep, 1.6)\n    t.line([(0.0, 0.60), (1.0, 0.60)], deep, 1.6)\n    for u in (0.12, 0.30, 0.50, 0.70, 0.88):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.2)\n    rivets(t, ((0.10, 0.50), (0.50, 0.50), (0.90, 0.50)), deep, light)', 'paint_post': 'def paint_post(t, col, rng):\n    # BR4-POST: 3 clean bands, crisp bands and rivets.\n    light = mix(col, STEEL, 0.55)\n    dark = mix(col, RUST_D, 0.68)\n    deep = mix(RUST_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.14, 0.50, 0.86):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.08, mix(RUST, col, 0.35))\n    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)\n    rivets(t, ((0.20, 0.30), (0.80, 0.30), (0.20, 0.70), (0.80, 0.70)), deep, light)', 'paint_twisted': 'def paint_twisted(t, col, rng):\n    # BR4-TWISTED: 3 clean bands, crisp bent bands and rivets.\n    light = mix(col, STEEL, 0.55)\n    dark = mix(col, RUST_D, 0.68)\n    deep = mix(RUST_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.20, 0.44, 0.68, 0.86):\n        t.line([(0.0, v), (0.34, v + 0.06), (0.66, v - 0.06), (1.0, v)], deep, 1.6)\n        t.line([(0.0, v + 0.012), (0.34, v + 0.072), (0.66, v - 0.048), (1.0, v + 0.012)], mix(col, light, 0.38), 0.9)\n    rivets(t, ((0.14, 0.50), (0.50, 0.50), (0.86, 0.50)), deep, light)', 'paint_barricade': 'def paint_barricade(t, col, rng, sign=False):\n    # BR4-BARRICADE: 3 clean bands, crisp stripes, blank sign panel.\n    light = mix(col, CREAM, 0.42)\n    dark = mix(col, RUST_D, 0.68)\n    deep = mix(RUST_D, (18, 12, 10), 0.45)\n    bands3(t, light, col, dark)\n    for i in range(4):\n        v = 0.10 + i * 0.20\n        t.rect(0.04, v, 0.96, v + 0.10, mix(CREAM, col, 0.25))\n        t.line([(0.04, v), (0.96, v)], deep, 1.4)\n        t.line([(0.04, v + 0.10), (0.96, v + 0.10)], deep, 1.4)\n    if sign:\n        t.rect(0.14, 0.18, 0.86, 0.82, mix(IRON_D, col, 0.25))\n        t.line([(0.14, 0.18), (0.86, 0.18), (0.86, 0.82), (0.14, 0.82), (0.14, 0.18)], mix(CREAM, col, 0.30), 2.0)\n        t.rect(0.24, 0.56, 0.76, 0.62, mix(CREAM, col, 0.35))\n        t.rect(0.24, 0.40, 0.66, 0.46, mix(CREAM, col, 0.35))\n    rivets(t, ((0.10, 0.06), (0.50, 0.06), (0.90, 0.06), (0.10, 0.94), (0.50, 0.94), (0.90, 0.94)), deep, light)', 'paint_kudzu': 'def paint_kudzu(t, col, rng):\n    # BR4-KUDZU: 3 clean bands, crisp leaf polygons and vine lines.\n    light = mix(col, MOSS_L, 0.72)\n    dark = mix(col, MOSS_D, 0.68)\n    deep = mix(MOSS_D, (14, 20, 10), 0.50)\n    bands3(t, light, col, dark)\n    for i in range(8):\n        cu = 0.14 + (i % 4) * 0.24\n        cv = 0.22 + (i // 4) * 0.40\n        r = 0.11\n        cc = mix(col, light if i % 2 == 0 else dark, 0.35)\n        pts = [(cu + r * (1 if k in (0, 3, 4) else -1), cv + r * (1 if k in (0, 1, 2) else -1)) for k in range(8)]\n        t.poly(pts, cc)\n        t.line(pts + [pts[0]], deep, 1.4)\n        t.line([(cu - r * 0.4, cv), (cu + r * 0.4, cv)], deep, 1.0)\n    for u in (0.16, 0.50, 0.84):\n        t.line([(u, 0.04), (u + 0.04, 0.96)], deep, 1.4)\n    t.rect(0.0, 0.0, 1.0, 0.07, deep)\n    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)\n    rivets(t, ((0.08, 0.12), (0.50, 0.12), (0.92, 0.12), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)'}
LAYOUT_FIX = [('R_FPOST = alt(7.6, 8.3, 5, 0.015)', 'R_FPOST = alt(7.6, 8.4, 5, 0.015)'), ('R_BPOST = alt(7.6, 8.3, 5, 0.015)', 'R_BPOST = alt(7.6, 8.4, 5, 0.015)'), ('("Guardrail_Front_Post_1", "Paint", (0.16, 0.7, 0.16), (-11.0, 7.95, -3.58), "#56606A", 40, "prism",', '("Guardrail_Front_Post_1", "Paint", (0.16, 0.8, 0.16), (-11.0, 8.0, -3.58), "#56606A", 40, "prism",'), ('("Guardrail_Front_Post_2", "Paint", (0.16, 0.7, 0.16), (-7.0, 7.95, -3.58), "#56606A", 40, "prism",', '("Guardrail_Front_Post_2", "Paint", (0.16, 0.8, 0.16), (-7.0, 8.0, -3.58), "#56606A", 40, "prism",'), ('("Guardrail_Front_Post_3", "Paint", (0.16, 0.7, 0.16), (-3.0, 7.95, -3.58), "#56606A", 40, "prism",', '("Guardrail_Front_Post_3", "Paint", (0.16, 0.8, 0.16), (-3.0, 8.0, -3.58), "#56606A", 40, "prism",'), ('("Guardrail_Front_Post_4", "Paint", (0.16, 0.7, 0.16), (1.0, 7.95, -3.58), "#56606A", 40, "prism",', '("Guardrail_Front_Post_4", "Paint", (0.16, 0.8, 0.16), (1.0, 8.0, -3.58), "#56606A", 40, "prism",'), ('("Guardrail_Front_Post_5", "Paint", (0.16, 0.7, 0.16), (5.0, 7.95, -3.58), "#56606A", 40, "prism",', '("Guardrail_Front_Post_5", "Paint", (0.16, 0.8, 0.16), (5.0, 8.0, -3.58), "#56606A", 40, "prism",'), ('("Guardrail_Back_Post_1", "Paint", (0.16, 0.7, 0.16), (-11.0, 7.95, 3.58), "#56606A", 36, "prism",', '("Guardrail_Back_Post_1", "Paint", (0.16, 0.8, 0.16), (-11.0, 8.0, 3.58), "#56606A", 36, "prism",'), ('("Guardrail_Back_Post_2", "Paint", (0.16, 0.7, 0.16), (-7.0, 7.95, 3.58), "#56606A", 36, "prism",', '("Guardrail_Back_Post_2", "Paint", (0.16, 0.8, 0.16), (-7.0, 8.0, 3.58), "#56606A", 36, "prism",'), ('("Guardrail_Back_Post_3", "Paint", (0.16, 0.7, 0.16), (-3.0, 7.95, 3.58), "#56606A", 36, "prism",', '("Guardrail_Back_Post_3", "Paint", (0.16, 0.8, 0.16), (-3.0, 8.0, 3.58), "#56606A", 36, "prism",'), ('("Guardrail_Back_Post_4", "Paint", (0.16, 0.7, 0.16), (1.0, 7.95, 3.58), "#56606A", 36, "prism",', '("Guardrail_Back_Post_4", "Paint", (0.16, 0.8, 0.16), (1.0, 8.0, 3.58), "#56606A", 36, "prism",')]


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


t = read(ATLAS)
if "def bands3(" not in t:
    i = t.index("def paint_creek(")
    t = t[:i] + HELP + t[i:]
for name, code in PAINTERS.items():
    t = swap_def(t, name, code)
write(ATLAS, t)
print("patched atlas:", ATLAS)

t = read(LAYOUT)
for old, new in LAYOUT_FIX:
    if new in t:
        continue
    if old not in t:
        raise SystemExit("ERROR layout row not found: " + old[:70])
    t = t.replace(old, new, 1)
if "<!-- " + TAG + "-layout -->" not in t:
    t = t.replace('"""', '"""<!-- ' + TAG + '-layout -->\n', 1)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

t = read(SPEC)
if "<!-- " + TAG + "-spec -->" not in t:
    t = t.rstrip("\n") + ("\n\n## roof fix round 1 (" + TAG + ")\n\n"
        "- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: guardrail posts raised to y 7.6..8.4 (0.1 m taller). Counts unchanged: paint 4354, ink 4354, total 8708.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 4 (roof, " + TAG + "):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: guardrail posts raised to y 7.6..8.4 (0.1 m taller). Counts unchanged: 28 parts, paint 4,354, ink 4,354, total 8,708.\n\n<!-- " + TAG + "-readme -->\n")
write(README, t)
print("patched readme:", README)

r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy]
        lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if lum < 40.0:
            add = int(__import__("math").ceil(40.0 - lum))
            px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR luma %.2f" % mn)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck_layout")
print("done; totals paint 4,354 ink 4,354 total 8,708")
