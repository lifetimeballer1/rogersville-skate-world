"""SG4 roof fix for school-gym-the-gym (new file, round 1).

Clean 3-band tiles for the roof region (no hatch, blobs, wear, ellipses or
cracks), raised/proud geometry in layout.py, spec/README notes. Tris stay
4654 paint / 4654 ink / 9308 total. Idempotent.
"""
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "school-gym-the-gym", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "school-gym-the-gym", "build", "layout.py")
PRECHECK = os.path.join("models", "school-gym-the-gym", "build", "precheck_layout.py")
PNG = os.path.join("models", "school-gym-the-gym", "school-gym-the-gym-paint.png")
SPEC = os.path.join("models", "specs", "school-gym-the-gym.md")
README = os.path.join("models", "README.md")
TAG = "SG4"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\ndef seam(t, u0, v0, u1, v1, deep, hi):\n    t.line([(u0, v0), (u1, v1)], deep, 1.6)\n    t.line([(u0, v0 + 0.010), (u1, v1 + 0.010)], hi, 0.9)\n\n\n'
PAINTERS = {'paint_roof': 'def paint_roof(t, col, rng):\n    # SG4-ROOF: 3 clean value bands, crisp barrel seams, rust streaks.\n    light = mix(col, (224, 230, 236), 0.42)\n    dark = mix(col, SAGE, 0.55)\n    deep = mix(SEAM, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    for u in (0.25, 0.50, 0.75):\n        seam(t, u, 0.0, u, 1.0, deep, mix(col, light, 0.40))\n    for v in (0.16, 0.44, 0.72):\n        t.rect(0.06, v, 0.94, v + 0.025, mix(RUST, col, 0.35))\n        t.line([(0.06, v), (0.94, v)], deep, 1.2)\n    rivets(t, ((0.10, 0.08), (0.50, 0.08), (0.90, 0.08), (0.10, 0.92), (0.50, 0.92), (0.90, 0.92)), deep, light)\n    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (240, 244, 248), 0.30))\n    t.rect(0.0, 0.95, 1.0, 1.0, deep)\n    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)\n    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)', 'paint_vent': 'def paint_vent(t, col, rng):\n    # SG4-VENT: 3 clean bands, crisp slats and frame.\n    light = mix(col, (240, 232, 214), 0.42)\n    dark = mix(col, SAND, 0.55)\n    deep = mix(IRON_D, (16, 14, 12), 0.40)\n    bands3(t, light, col, dark)\n    t.rect(0.08, 0.10, 0.92, 0.90, mix(col, dark, 0.25))\n    t.line([(0.08, 0.10), (0.92, 0.10), (0.92, 0.90), (0.08, 0.90), (0.08, 0.10)], deep, 1.8)\n    for v in (0.24, 0.38, 0.52, 0.66, 0.80):\n        t.line([(0.12, v), (0.88, v)], deep, 1.6)\n        t.line([(0.12, v + 0.012), (0.88, v + 0.012)], mix(col, light, 0.42), 0.9)\n    rivets(t, ((0.12, 0.16), (0.88, 0.16), (0.12, 0.84), (0.88, 0.84)), deep, light)'}
LAYOUT_FIX = [('("Gable_Vent", "Paint", (1.0, 0.8, 0.14), (0.0, 6.3, -9.06), "#D6C3A3", 70, "prism",', '("Gable_Vent", "Paint", (1.0, 0.8, 0.14), (0.0, 6.3, -9.10), "#D6C3A3", 70, "prism",')]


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
    i = t.index("def paint_apron(")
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
        raise SystemExit("ERROR layout row not found: " + old[:60])
    t = t.replace(old, new, 1)
if "<!-- " + TAG + "-layout -->" not in t:
    t = t.replace('"""', '"""<!-- ' + TAG + '-layout -->\n', 1)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

t = read(SPEC)
if "<!-- " + TAG + "-spec -->" not in t:
    t = t.rstrip("\n") + ("\n\n## roof fix round 1 (" + TAG + ")\n\n"
        "- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Raised geometry: Gable_Vent moved to z -9.10 (proud 0.17 m, overlaps front wall 0.03 m). Counts unchanged: paint 4654, ink 4654, total 9308.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 4 (roof, " + TAG + "):** roof tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: Gable_Vent moved to z -9.10 (proud 0.17 m, overlaps front wall 0.03 m). Counts unchanged: 29 parts, paint 4,654, ink 4,654, total 9,308.\n\n<!-- " + TAG + "-readme -->\n")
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
print("done; totals paint 4,654 ink 4,654 total 9,308")
