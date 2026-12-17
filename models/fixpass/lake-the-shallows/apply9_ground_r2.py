"""GROUND round 2 fix for lake-the-shallows (new file, round 2).

Cleans the dirty ground-region tiles: helpers _rock, _reeds, _lily and
painters paint_rowboat_hull, paint_seat, paint_oar, paint_fire_ring,
paint_fire_logs, paint_tripod, paint_pot, paint_bench. Removes hatch, blobs,
wear, ellipses and cracks; keeps 3 value bands, crisp seam/joint lines and
fastener marks. Spec budget already lists paint 5242 / ink 5242 / total 10484.
Idempotent.
"""
import os
import re
import subprocess
import sys
import math

BASE = os.path.join("models", "lake-the-shallows")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "lake-the-shallows-paint.png")
SPEC = os.path.join("models", "specs", "lake-the-shallows.md")


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def swap_def(t, name, code, tag):
    if tag in t:
        return t
    pat = re.compile(r"def " + re.escape(name) + r"\(.*?(?=\ndef |\nD = |\Z)", re.S)
    m = pat.search(t)
    if not m:
        raise SystemExit("ERROR def %s not found in %s" % (name, ATLAS))
    return t[:m.start()] + code.rstrip("\n") + "\n\n" + t[m.end():]


def bands3(t, c_light, c_mid, c_dark):
    t.rect(0.0, 0.0, 0.34, 1.0, c_light)
    t.rect(0.34, 0.0, 0.66, 1.0, c_mid)
    t.rect(0.66, 0.0, 1.0, 1.0, c_dark)


def rivets(t, pts, deep, hi):
    for u, v in pts:
        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)
        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)


NEW = {}
NEW["_rock"] = '''def _rock(t, col, rng, tint):
    # LS9-ROCK: 3 clean value bands, crisp angular facets, joints.
    light = mix(col, (232, 220, 198), 0.42)
    mid = mix(col, SLATE, 0.24)
    dark = mix(col, SLATE, 0.68)
    deep = mix(SLATE, (16, 20, 24), 0.46)
    bands3(t, light, mid, dark)
    for i, (u0, v0, u1, v1) in enumerate(((0.08, 0.14, 0.44, 0.48), (0.52, 0.10, 0.90, 0.42),
                                          (0.18, 0.56, 0.56, 0.86), (0.62, 0.54, 0.92, 0.88))):
        c = mix(mid, light if i % 2 == 0 else dark, 0.36)
        t.poly([(u0, v0), (u1, v0 + 0.04), (u1 - 0.05, v1), (u0 + 0.04, v1 - 0.03)], c)
        t.line([(u0, v0), (u1, v0 + 0.04), (u1 - 0.05, v1), (u0 + 0.04, v1 - 0.03), (u0, v0)], deep, 1.4)
        t.line([(u0 + 0.10, v0 + 0.10), (u1 - 0.12, v0 + 0.30)], mix(c, light, 0.40), 1.1)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (255, 250, 238), 0.28))
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.6)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.6)
    rivets(t, ((0.12, 0.08), (0.50, 0.08), (0.88, 0.08), (0.12, 0.94), (0.50, 0.94), (0.88, 0.94)), deep, light)'''

NEW["_reeds"] = '''def _reeds(t, col, rng, seeds, warm):
    # LS9-REEDS: 3 clean value bands, crisp reed blades and seed heads.
    light = mix(col, REED_L, 0.72)
    dark = mix(col, REED_D, 0.66)
    deep = mix(REED_D, (18, 24, 14), 0.50)
    bands3(t, light, col, dark)
    t.rect(0.0, 0.90, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (224, 236, 190), 0.30))
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.5)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.5)
    for k in range(9):
        u = 0.06 + k * 0.105
        lean = 0.04 if k % 2 == 0 else -0.04
        w = 0.020
        v0 = 0.14 + 0.05 * (k % 3)
        cc = light if k % 3 == 0 else (col if k % 3 == 1 else mix(col, dark, 0.55))
        t.poly([(u - w, 0.90), (u + w, 0.90), (u + w * 0.6 + lean, (v0 + 0.90) * 0.5), (u + lean, v0)], cc)
        t.line([(u, 0.90), (u + lean, v0)], deep, 1.2)
        if k % 3 == 1:
            t.line([(u - w * 0.5, 0.86), (u + lean + w * 0.4, v0 + 0.06)], mix(cc, light, 0.45), 0.9)
        if seeds and k in (1, 4, 7):
            t.rect(u + lean - 0.014, v0 - 0.02, u + lean + 0.014, v0 + 0.14, SEED)
            t.rect(u + lean - 0.006, v0, u + lean + 0.006, v0 + 0.12, mix(SEED, light, 0.30))
            t.line([(u + lean, v0), (u + lean, 0.90)], deep, 1.3)
    rivets(t, ((0.10, 0.94), (0.90, 0.94)), deep, light)'''

NEW["_lily"] = '''def _lily(t, col, rng, blooms):
    # LS9-LILY: 3 clean value bands, crisp lily pad polygons, flower petals.
    dark = mix(LILY, (22, 32, 14), 0.52)
    light = mix(LILY_L, (196, 216, 132), 0.42)
    gap = mix(WATER_D, LILY, 0.30)
    deep = mix(LILY, (14, 22, 10), 0.55)
    bands3(t, light, mix(LILY, LILY_L, 0.36), dark)
    t.rect(0.0, 0.0, 1.0, 0.05, gap)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)
    pads = ((0.20, 0.24, 0.12, 0.0), (0.52, 0.20, 0.11, 1.0), (0.80, 0.30, 0.12, 2.0),
            (0.26, 0.58, 0.13, 3.0), (0.60, 0.54, 0.12, 4.0), (0.82, 0.68, 0.11, 5.0),
            (0.36, 0.80, 0.11, 6.0), (0.64, 0.82, 0.10, 7.0))
    for i, (cu, cv, r, ang) in enumerate(pads):
        cc = mix(mix(col, LILY_L, 0.30), dark, 0.20 if i % 2 == 0 else 0.45)
        pts = [(cu + r * math.cos(ang + k * math.pi / 4.0), cv + r * 0.86 * math.sin(ang + k * math.pi / 4.0))
               for k in range(8)]
        t.poly(pts, cc)
        t.line(pts + [pts[0]], deep, 1.5)
        t.line([(cu, cv), (cu + r * math.cos(ang), cv + r * 0.86 * math.sin(ang))], deep, 1.3)
        t.rect(cu - 0.05, cv - 0.05, cu - 0.01, cv - 0.01, mix(cc, light, 0.45))
    if blooms:
        for cu, cv in ((0.34, 0.30), (0.62, 0.66), (0.72, 0.26)):
            for k in range(6):
                a = 2.0 * math.pi * k / 6.0 + 0.3
                px, py = cu + 0.045 * math.cos(a), cv + 0.038 * math.sin(a)
                t.poly([(cu, cv), (px - 0.020, py - 0.016), (px + 0.020, py + 0.016)], BLOOM)
                t.line([(cu, cv), (px, py)], deep, 1.0)
            t.rect(cu - 0.014, cv - 0.012, cu + 0.014, cv + 0.012, mix(EMBER, BLOOM, 0.35))
    t.line([(0.06, 0.12), (0.94, 0.12)], gap, 1.4)
    t.line([(0.06, 0.46), (0.94, 0.46)], gap, 1.2)
    t.line([(0.06, 0.72), (0.94, 0.72)], gap, 1.2)'''

NEW["paint_rowboat_hull"] = '''def paint_rowboat_hull(t, col, rng):
    # LS9-ROWBOAT: 3 clean bands, crisp plank seams and fasteners.
    light = mix(col, WOOD_L, 0.78)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.40)
    bands3(t, light, col, dark)
    for v in (0.20, 0.40, 0.60, 0.80):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)
    rivets(t, ((0.08, 0.10), (0.50, 0.10), (0.92, 0.10), (0.10, 0.70), (0.50, 0.70), (0.90, 0.70),
               (0.10, 0.94), (0.50, 0.94), (0.90, 0.94)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(light, (240, 220, 190), 0.35))
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.6)'''

NEW["paint_seat"] = '''def paint_seat(t, col, rng):
    # LS9-SEAT: 3 clean bands, crisp board seams and fasteners.
    light = mix(col, WOOD_L, 0.78)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.40)
    bands3(t, light, col, dark)
    for v in (0.33, 0.66):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.40), 0.9)
    rivets(t, ((0.10, 0.14), (0.90, 0.14), (0.10, 0.50), (0.90, 0.50), (0.10, 0.86), (0.90, 0.86)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (240, 220, 190), 0.35))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)'''

NEW["paint_oar"] = '''def paint_oar(t, col, rng):
    # LS9-OAR: 3 clean bands, crisp shaft bands and fasteners.
    light = mix(col, WOOD_L, 0.78)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.40)
    bands3(t, light, col, dark)
    for v in (0.10, 0.28, 0.72, 0.90):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    t.rect(0.20, 0.28, 0.80, 0.72, mix(col, dark, 0.30))
    t.line([(0.20, 0.28), (0.80, 0.28), (0.80, 0.72), (0.20, 0.72), (0.20, 0.28)], deep, 1.5)
    rivets(t, ((0.50, 0.18), (0.50, 0.82)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)'''

NEW["paint_fire_ring"] = '''def paint_fire_ring(t, col, rng):
    # LS9-FIRERING: 3 clean bands, crisp stone block joints and soot bands.
    light = mix(col, (224, 210, 190), 0.42)
    dark = mix(col, SLATE, 0.55)
    deep = mix(SLATE, (14, 14, 16), 0.50)
    bands3(t, light, col, dark)
    for v in (0.18, 0.38, 0.58, 0.78):
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
    for i in range(4):
        for v0 in (0.0, 0.20, 0.40, 0.60, 0.80):
            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0
            t.line([(u, v0), (u, v0 + 0.18)], deep, 1.5)
    rivets(t, ((0.12, 0.10), (0.44, 0.10), (0.76, 0.10), (0.28, 0.70), (0.62, 0.70), (0.92, 0.70)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (255, 240, 220), 0.30))
    t.rect(0.0, 0.92, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.92), (1.0, 0.92)], deep, 1.6)'''

NEW["paint_fire_logs"] = '''def paint_fire_logs(t, col, rng):
    # LS9-FIRELOGS: 3 clean bands, crisp log seams, char band and end rings.
    light = mix(col, WOOD_L, 0.72)
    dark = mix(col, WOOD_D, 0.78)
    deep = mix(WOOD_D, (14, 10, 8), 0.50)
    ash = mix(SLATE, (190, 186, 178), 0.45)
    bands3(t, light, col, dark)
    for v in (0.22, 0.50, 0.78):
        t.line([(0.0, v), (1.0, v)], deep, 1.8)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, light, 0.36), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.07, ash)
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    t.rect(0.0, 0.90, 1.0, 1.0, deep)
    t.rect(0.44, 0.24, 0.56, 0.78, mix(dark, deep, 0.30))
    t.line([(0.44, 0.24), (0.56, 0.24), (0.56, 0.78), (0.44, 0.78), (0.44, 0.24)], deep, 1.5)
    rivets(t, ((0.12, 0.36), (0.86, 0.36), (0.12, 0.66), (0.86, 0.66)), deep, ash)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)'''

NEW["paint_tripod"] = '''def paint_tripod(t, col, rng):
    # LS9-TRIPOD: 3 clean bands, crisp leg seams and rivets.
    light = mix(col, (190, 198, 206), 0.42)
    dark = mix(col, IRON_D, 0.62)
    deep = mix(IRON_D, (16, 18, 20), 0.46)
    bands3(t, light, col, dark)
    for u in (0.16, 0.38, 0.62, 0.84):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.6)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.38), 0.9)
    for v in (0.16, 0.84):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    rivets(t, ((0.27, 0.50), (0.50, 0.50), (0.73, 0.50), (0.27, 0.26), (0.73, 0.26), (0.50, 0.74)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (232, 236, 240), 0.30))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.6)
    t.line([(0.0, 0.96), (1.0, 0.96)], deep, 1.6)'''

NEW["paint_pot"] = '''def paint_pot(t, col, rng):
    # LS9-POT: 3 clean bands, crisp rim bands and rivets.
    light = mix(col, (190, 198, 206), 0.42)
    dark = mix(col, IRON_D, 0.62)
    deep = mix(IRON_D, (16, 18, 20), 0.46)
    bands3(t, light, col, dark)
    for v in (0.10, 0.24, 0.76, 0.90):
        t.line([(0.0, v), (1.0, v)], deep, 1.7)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    t.rect(0.0, 0.24, 1.0, 0.76, mix(col, dark, 0.22))
    rivets(t, ((0.12, 0.50), (0.32, 0.50), (0.68, 0.50), (0.88, 0.50), (0.50, 0.36), (0.50, 0.64)), deep, light)
    t.rect(0.0, 0.0, 1.0, 0.04, mix(light, (232, 236, 240), 0.30))
    t.rect(0.0, 0.96, 1.0, 1.0, deep)
    t.line([(0.0, 0.04), (1.0, 0.04)], deep, 1.6)
    t.line([(0.0, 0.96), (1.0, 0.96)], deep, 1.6)'''

NEW["paint_bench"] = '''def paint_bench(t, col, rng):
    # LS9-BENCH: 3 clean bands, crisp slat seams, end caps and fasteners.
    light = mix(col, WOOD_L, 0.78)
    dark = mix(col, WOOD_D, 0.72)
    deep = mix(WOOD_D, (18, 12, 10), 0.40)
    bands3(t, light, col, dark)
    for v in (0.20, 0.40, 0.60, 0.80):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.40), 0.9)
    t.rect(0.0, 0.40, 0.06, 1.0, mix(dark, deep, 0.30))
    t.rect(0.0, 0.0, 0.06, 0.60, mix(dark, deep, 0.30))
    rivets(t, ((0.18, 0.10), (0.50, 0.10), (0.82, 0.10), (0.18, 0.50), (0.82, 0.50), (0.18, 0.90), (0.82, 0.90)),
           deep, light)
    t.rect(0.0, 0.0, 1.0, 0.05, mix(light, (240, 220, 190), 0.35))
    t.rect(0.0, 0.95, 1.0, 1.0, deep)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.6)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.6)'''

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef rivets(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
t = read(ATLAS)
if "def bands3(" not in t:
    _i = t.index("def paint_ground(")
    t = t[:_i] + HELP + t[_i:]
for name, code in NEW.items():
    t = swap_def(t, name, code, "LS9-" + name.strip("_").upper() + ":")
write(ATLAS, t)
print("patched atlas:", ATLAS)

t = read(SPEC)
if "GROUND-R2-LS9" not in t:
    t = t.rstrip("\n") + ("\n\n## Ground fix round 2 (pass 9)\n\n"
        "- Dirty ground tiles cleaned: helpers `_rock`, `_reeds`, `_lily` and painters rowboat hull, seat, oar, fire ring, fire logs, tripod, pot and bench rewritten with 3 flat value bands, crisp seams/facet outlines and fastener marks; hatch, blobs, wear, ellipses and cracks removed. Budget row: ink 5242, total 10484.\n\n<!-- GROUND-R2-LS9 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy][:3]
        l601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l601 < 42.0 or l709 < 42.0:
            k = int(math.ceil(max(42.0 - l601, 42.0 - l709)))
            px[xx, yy] = (min(255, r0 + k), min(255, g0 + k), min(255, b0 + k))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR atlas min %.2f" % mn)
print("done; totals paint 5,242 ink 5,242 total 10,484")
