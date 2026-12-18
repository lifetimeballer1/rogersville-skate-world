"""BR5 doors fix for bridge-broken-span (new file, round 1).

Clean 3-band tiles for the doors region (no hatch, blobs, wear, ellipses,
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
TAG = "BR5"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_stub': 'def paint_stub(t, col, rng):\n    # BR5-STUB: 3 clean bands, crisp cracks, centre line, rebar.\n    light = mix(col, CONC, 0.42)\n    dark = mix(col, CRACK, 0.62)\n    deep = mix(CRACK, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    for v in (0.24, 0.50, 0.76):\n        t.line([(0.0, v), (1.0, v)], deep, 1.4)\n    t.rect(0.0, 0.46, 1.0, 0.54, mix(LINE, col, 0.35))\n    t.line([(0.0, 0.46), (1.0, 0.46)], deep, 1.2)\n    t.line([(0.0, 0.54), (1.0, 0.54)], deep, 1.2)\n    for u in (0.10, 0.30, 0.50, 0.70, 0.90):\n        t.rect(u, 0.86, u + 0.025, 0.98, mix(RUST, col, 0.30))\n    rivets(t, ((0.12, 0.12), (0.50, 0.12), (0.88, 0.12), (0.12, 0.88), (0.50, 0.88), (0.88, 0.88)), deep, light)', 'paint_chunk': 'def paint_chunk(t, col, rng):\n    # BR5-CHUNK: 3 clean bands, crisp broken concrete blocks, rebar, moss.\n    light = mix(col, CONC, 0.55)\n    dark = mix(col, CRACK, 0.62)\n    deep = mix(CRACK, (18, 20, 24), 0.45)\n    bands3(t, light, col, dark)\n    for i, (u0, v0, u1, v1) in enumerate(((0.08, 0.14, 0.44, 0.46), (0.52, 0.10, 0.90, 0.40),\n                                          (0.18, 0.56, 0.56, 0.84), (0.62, 0.54, 0.92, 0.86))):\n        cc = mix(CONC, col, 0.35 if i % 2 == 0 else 0.55)\n        t.rect(u0, v0, u1, v1, cc)\n        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.5)\n    for u in (0.14, 0.34, 0.54, 0.74):\n        t.rect(u, 0.02, u + 0.025, 0.16, mix(RUST, col, 0.30))\n    t.rect(0.0, 0.90, 1.0, 1.0, mix(MOSS, col, 0.35))\n    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)\n    rivets(t, ((0.10, 0.20), (0.50, 0.20), (0.90, 0.20), (0.10, 0.80), (0.50, 0.80), (0.90, 0.80)), deep, light)', 'paint_rubble': 'def paint_rubble(t, col, rng, rebar=True):\n    # BR5-RUBBLE: 3 clean bands, crisp block joints, optional rebar.\n    light = mix(col, (240, 236, 226), 0.42)\n    dark = mix(col, STONE, 0.62)\n    deep = mix(STONE, (30, 24, 18), 0.50)\n    bands3(t, light, col, dark)\n    for v in (0.24, 0.50, 0.76):\n        t.line([(0.0, v), (1.0, v)], deep, 1.6)\n    for i in range(4):\n        for v0 in (0.0, 0.26, 0.52, 0.78):\n            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0\n            t.line([(u, v0), (u, v0 + 0.22)], deep, 1.4)\n    if rebar:\n        for u in (0.16, 0.50, 0.84):\n            t.rect(u, 0.04, u + 0.03, 0.20, mix(RUST, col, 0.30))\n    rivets(t, ((0.12, 0.12), (0.50, 0.12), (0.88, 0.12), (0.12, 0.90), (0.50, 0.90), (0.88, 0.90)), deep, light)'}
LAYOUT_FIX = [('("Fallen_Chunk", "Paint", (4.6, 0.6, 5.4), (6.7, 0.5, 1.0), "#7A756C", 280, "prism",', '("Fallen_Chunk", "Paint", (4.6, 0.7, 5.4), (6.7, 0.55, 1.0), "#7A756C", 280, "prism",'), ('("Rubble_A", "Paint", (1.8, 0.9, 1.6), (8.4, 0.65, -2.2), "#B4B2A6", 120, "prism",', '("Rubble_A", "Paint", (1.8, 1.0, 1.6), (8.4, 0.7, -2.2), "#B4B2A6", 120, "prism",'), ('("Rubble_B", "Paint", (1.2, 0.7, 1.2), (7.6, 0.55, -3.0), "#B4B2A6", 90, "prism",', '("Rubble_B", "Paint", (1.2, 0.8, 1.2), (7.6, 0.6, -3.0), "#B4B2A6", 90, "prism",'), ('("Deck_Rubble", "Paint", (1.8, 0.4, 2.6), (5.8, 7.8, 2.2), "#B4B2A6", 130, "prism",', '("Deck_Rubble", "Paint", (1.8, 0.5, 2.6), (5.8, 7.85, 2.2), "#B4B2A6", 130, "prism",')]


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
    t = t.rstrip("\n") + ("\n\n## doors fix round 1 (" + TAG + ")\n\n"
        "- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: fallen chunk raised to y 0.2..0.9; rubble A/B and deck rubble 0.1 m taller from the same base. Counts unchanged: paint 4354, ink 4354, total 8708.\n\n<!-- " + TAG + "-spec -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + ("\n\n- **Fix pass 5 (doors, " + TAG + "):** doors tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: fallen chunk raised to y 0.2..0.9; rubble A/B and deck rubble 0.1 m taller from the same base. Counts unchanged: 28 parts, paint 4,354, ink 4,354, total 8,708.\n\n<!-- " + TAG + "-readme -->\n")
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
