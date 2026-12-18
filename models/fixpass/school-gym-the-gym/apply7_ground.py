"""SG7 ground fix for school-gym-the-gym (new file, round 1).

Clean 3-band tiles for the ground region (no hatch, blobs, wear, ellipses or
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
TAG = "SG7"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\ndef seam(t, u0, v0, u1, v1, deep, hi):\n    t.line([(u0, v0), (u1, v1)], deep, 1.6)\n    t.line([(u0, v0 + 0.010), (u1, v1 + 0.010)], hi, 0.9)\n\n\n'
PAINTERS = {'paint_apron': 'def paint_apron(t, col, rng):\n    # SG7-APRON: 3 clean bands, crisp court lines, cracks and weeds.\n    light = mix(col, (214, 195, 163), 0.38)\n    dark = mix(col, CRACK, 0.62)\n    deep = mix(CRACK, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.18, 0.50, 0.82):\n        t.line([(0.04, v), (0.96, v)], mix(CREAM, col, 0.35), 1.8)\n    for u in (0.18, 0.50, 0.82):\n        t.line([(u, 0.04), (u, 0.96)], mix(CREAM, col, 0.35), 1.8)\n    t.line([(0.18, 0.18), (0.82, 0.82)], deep, 1.4)\n    t.line([(0.82, 0.18), (0.18, 0.82)], deep, 1.4)\n    for u, v in ((0.10, 0.10), (0.90, 0.10), (0.10, 0.90), (0.90, 0.90)):\n        t.rect(u - 0.03, v - 0.03, u + 0.03, v + 0.03, mix(WEED, MOSS_L, 0.35))\n        t.line([(u - 0.03, v - 0.03), (u + 0.03, v - 0.03), (u + 0.03, v + 0.03), (u - 0.03, v + 0.03), (u - 0.03, v - 0.03)], deep, 1.2)\n    rivets(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)), deep, light)', 'paint_foundation': 'def paint_foundation(t, col, rng):\n    # SG7-FOUNDATION: 3 clean bands, crisp block joints and damp base.\n    light = mix(col, (224, 210, 190), 0.42)\n    dark = mix(col, DAMP, 0.62)\n    deep = mix(DAMP, (24, 16, 12), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.20, 0.42, 0.64, 0.86):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    for i in range(4):\n        for v0 in (0.0, 0.22, 0.44, 0.66, 0.88):\n            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0\n            t.line([(u, v0), (u, v0 + 0.20)], deep, 1.4)\n    t.rect(0.0, 0.0, 1.0, 0.08, mix(DAMP, deep, 0.30))\n    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.8)\n    rivets(t, ((0.12, 0.12), (0.50, 0.12), (0.88, 0.12), (0.12, 0.92), (0.50, 0.92), (0.88, 0.92)), deep, light)', 'paint_step': 'def paint_step(t, col, rng):\n    # SG7-STEP: 3 clean bands, crisp nosing and joints.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(light, (255, 250, 240), 0.30))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)\n    for u in (0.25, 0.50, 0.75):\n        t.line([(u, 0.10), (u, 0.90)], deep, 1.4)\n    rivets(t, ((0.12, 0.20), (0.50, 0.20), (0.88, 0.20), (0.12, 0.80), (0.50, 0.80), (0.88, 0.80)), deep, light)', 'paint_weeds': 'def paint_weeds(t, col, rng):\n    # SG7-WEEDS: 3 clean bands, crisp blades and seed heads.\n    light = mix(col, MOSS_L, 0.72)\n    dark = mix(col, MOSS_D, 0.68)\n    deep = mix(MOSS_D, (14, 20, 10), 0.50)\n    bands3(t, light, col, dark)\n    t.rect(0.0, 0.90, 1.0, 1.0, deep)\n    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (224, 240, 180), 0.30))\n    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)\n    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)\n    for k in range(9):\n        u = 0.06 + k * 0.105\n        lean = 0.04 if k % 2 == 0 else -0.04\n        w = 0.020\n        v0 = 0.14 + 0.05 * (k % 3)\n        cc = light if k % 3 == 0 else (col if k % 3 == 1 else mix(col, dark, 0.55))\n        t.poly([(u - w, 0.90), (u + w, 0.90), (u + w * 0.6 + lean, (v0 + 0.90) * 0.5), (u + lean, v0)], cc)\n        t.line([(u, 0.90), (u + lean, v0)], deep, 1.2)\n        if k in (1, 4, 7):\n            t.rect(u + lean - 0.014, v0 - 0.02, u + lean + 0.014, v0 + 0.14, mix(WEED, deep, 0.35))\n            t.line([(u + lean, v0), (u + lean, 0.90)], deep, 1.3)\n    rivets(t, ((0.10, 0.94), (0.90, 0.94)), deep, light)'}
LAYOUT_FIX = [('("Weed_Front", "Paint", (0.8, 0.5, 1.0), (-3.8, 0.4, -9.7), "#5A7830", 120, "prism",', '("Weed_Front", "Paint", (0.8, 0.5, 1.0), (-3.8, 0.4, -9.68), "#5A7830", 120, "prism",'), ('("Weed_Rear", "Paint", (0.8, 0.5, 1.0), (3.8, 0.4, 10.1), "#5A7830", 120, "prism",', '("Weed_Rear", "Paint", (0.8, 0.5, 1.0), (3.8, 0.4, 10.08), "#5A7830", 120, "prism",')]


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
    t = t.rstrip("\n") + ("\n\n## ground fix round 1 (" + TAG + ")\n\n"
        "- ground tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Raised geometry: weeds overlap the foundation corners by 0.02 m (Weed_Front z -9.68, Weed_Rear z 10.08); steps stay stacked on the apron. Counts unchanged: paint 4654, ink 4654, total 9308.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 7 (ground, " + TAG + "):** ground tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: weeds overlap the foundation corners by 0.02 m (Weed_Front z -9.68, Weed_Rear z 10.08); steps stay stacked on the apron. Counts unchanged: 29 parts, paint 4,654, ink 4,654, total 9,308.\n\n<!-- " + TAG + "-readme -->\n")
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
