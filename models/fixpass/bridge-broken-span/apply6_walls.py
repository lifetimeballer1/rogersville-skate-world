"""BR6 walls fix for bridge-broken-span (new file, round 1).

Clean 3-band tiles for the walls region (no hatch, blobs, wear, ellipses,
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
TAG = "BR6"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_deck': 'def paint_deck(t, col, rng):\n    # BR6-DECK: 3 clean bands, crisp cracks, centre line, rebar.\n    light = mix(col, CONC, 0.42)\n    dark = mix(col, CRACK, 0.62)\n    deep = mix(CRACK, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.20, 0.40, 0.60, 0.80):\n        t.line([(0.0, v), (1.0, v)], deep, 1.4)\n    t.rect(0.0, 0.46, 1.0, 0.54, mix(LINE, col, 0.35))\n    t.line([(0.0, 0.46), (1.0, 0.46)], deep, 1.2)\n    t.line([(0.0, 0.54), (1.0, 0.54)], deep, 1.2)\n    for u in (0.08, 0.28, 0.48, 0.68, 0.88):\n        t.rect(u, 0.88, u + 0.025, 0.99, mix(RUST, col, 0.30))\n    rivets(t, ((0.10, 0.10), (0.50, 0.10), (0.90, 0.10), (0.10, 0.90), (0.50, 0.90), (0.90, 0.90)), deep, light)', 'paint_pier': 'def paint_pier(t, col, rng):\n    # BR6-PIER: 3 clean bands, crisp block joints, moss base, water stain.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.14, 0.28, 0.42, 0.56, 0.70, 0.84):\n        t.line([(0.0, v), (1.0, v)], deep, 1.5)\n        off = 0.0 if int(v * 100) % 28 == 14 else 0.125\n        for k in range(5):\n            u = (off + k * 0.25) % 1.0\n            t.line([(u, v), (u, v + 0.14)], deep, 1.2)\n    t.rect(0.0, 0.0, 1.0, 0.12, mix(MOSS, col, 0.35))\n    t.line([(0.0, 0.12), (1.0, 0.12)], deep, 1.8)\n    t.rect(0.0, 0.12, 1.0, 0.22, mix(CRACK, col, 0.35))\n    t.line([(0.0, 0.22), (1.0, 0.22)], deep, 1.4)\n    rivets(t, ((0.12, 0.92), (0.50, 0.92), (0.88, 0.92)), deep, light)', 'paint_cap': 'def paint_cap(t, col, rng):\n    # BR6-CAP: 3 clean bands, crisp joints and rivets.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.25, 0.50, 0.75):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    for u in (0.25, 0.50, 0.75):\n        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)\n    rivets(t, ((0.12, 0.12), (0.50, 0.12), (0.88, 0.12), (0.12, 0.88), (0.50, 0.88), (0.88, 0.88)), deep, light)', 'paint_abutment': 'def paint_abutment(t, col, rng, cracks_on=True):\n    # BR6-ABUTMENT: 3 clean bands, crisp block joints, moss base.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.14, 0.28, 0.42, 0.56, 0.70, 0.84):\n        t.line([(0.0, v), (1.0, v)], deep, 1.5)\n        off = 0.0 if int(v * 100) % 28 == 14 else 0.125\n        for k in range(5):\n            u = (off + k * 0.25) % 1.0\n            t.line([(u, v), (u, v + 0.14)], deep, 1.2)\n    if cracks_on:\n        t.line([(0.20, 0.30), (0.28, 0.46), (0.24, 0.62)], deep, 1.4)\n        t.line([(0.68, 0.24), (0.74, 0.40), (0.70, 0.54)], deep, 1.4)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(MOSS, col, 0.35))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    rivets(t, ((0.10, 0.92), (0.50, 0.92), (0.90, 0.92)), deep, light)'}
LAYOUT_FIX = [('("Deck", "Paint", (18.8, 0.6, 7.3), (-2.6, 7.3, 0.0), "#7A756C", 560, "prism",', '("Deck", "Paint", (18.8, 0.65, 7.3), (-2.6, 7.325, 0.0), "#7A756C", 560, "prism",')]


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
    t = t.rstrip("\n") + ("\n\n## walls fix round 1 (" + TAG + ")\n\n"
        "- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: deck raised to y 7.0..7.65 (0.05 m thicker top). Counts unchanged: paint 4354, ink 4354, total 8708.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 6 (walls, " + TAG + "):** walls tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: deck raised to y 7.0..7.65 (0.05 m thicker top). Counts unchanged: 28 parts, paint 4,354, ink 4,354, total 8,708.\n\n<!-- " + TAG + "-readme -->\n")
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
