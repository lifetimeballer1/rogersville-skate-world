"""WALLS and TRIM region pass for country-church (branch model/country-church).

WALLS + TRIM only: Nave_Body gets 12 mm sawtooth clapboard lap geometry in its
rings (zero extra tris) plus 4 raised corner boards and a split raised sill
band around the door opening (6 boxes = 72 tris). Nave, cinder-block piers,
clapboard (steeple base) and sign tiles rewritten with 3 clean value bands,
crisp seam/joint lines and small fastener marks. Updates every tri-count
assert and spec/README rows. Idempotent.
"""
import os
import re
import subprocess
import sys
import math

BASE = os.path.join("models", "country-church")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_country_church.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "country-church-paint.png")
SPEC = os.path.join("models", "specs", "country-church.md")
README = os.path.join("models", "README.md")

OLD_P, OLD_T = "5,872", "11,744"
NEW_P, NEW_T = "5,944", "11,888"


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def crlf(t, s):
    if "\r\n" in s and "\r\n" not in t:
        return t.replace("\n", "\r\n")
    if "\r\n" not in s and "\r\n" in t:
        return t.replace("\r\n", "\n")
    return t


def rep(t, old, new, label, path, optional=False):
    o = crlf(old, t)
    n = crlf(new, t)
    if n in t:
        return t
    if o not in t:
        if optional or label == "optional":
            return t
        raise SystemExit("ERROR %s anchor not found in %s" % (label, path))
    return t.replace(o, n, 1)


def replace_func(t, name, nxt, new_code, tag):
    if tag in t:
        return t
    s = t.index("def " + name + "(")
    e = t.index(nxt, s)
    return t[:s] + new_code + t[e:]


# ------------------------------------------------------------------ layout
t = read(LAYOUT)
t = rep(t, "R_NAVE = [(round(0.6 + 5.0 * i / 99.0, 5), 0.0) for i in range(100)]",
        "R_NAVE = [(round(0.6 + 5.0 * i / 99.0, 5), 0.012 if i % 2 else 0.0) for i in range(100)]",
        "R_NAVE lap geometry", LAYOUT)
t = rep(t, '    ("Nave_Body", "Paint", (10.0, 5.0, 16.24), (0.0, 3.1, 0.38), "#D6C3A3", 848, "prism",',
        '    ("Nave_Body", "Paint", (10.16, 5.0, 16.32), (0.0, 3.1, 0.42), "#D6C3A3", 920, "prism",',
        "Nave_Body row", LAYOUT)
t = rep(t, "Nave_Body 848 (rect fan k=100 + 4 door-frame boxes)",
        "Nave_Body 920 (rect fan k=100, 12 mm laps + 4 door-frame + 6 corner/band boxes)",
        "layout doc nave", LAYOUT, optional=True)
t = t.replace("Total 5872 = spec budget exactly.", "Total 5944 = spec budget exactly.")
t = rep(t, "assert len(PARTS) == 28 and tot == 5872 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "assert len(PARTS) == 28 and tot == 5944 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "layout total assert", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, "# 28 parts (28 hull, 0 detail), 5872 paint + 5872 ink tris, 2 draws, 2 mats,",
        "# 28 parts (28 hull, 0 detail), 5944 paint + 5944 ink tris, 2 draws, 2 mats,",
        "build header", BUILD)
WALL_FUNCS = '''# WALLS-PASS-7-country-church: corner boards + raised sill band on Nave_Body
def _walls_extras(name):
    if name == "Nave_Body":
        return _box_list([
            (-5.08, -4.92, 0.60, 5.60, -7.58, -7.50),
            (4.92, 5.08, 0.60, 5.60, -7.58, -7.50),
            (-5.08, -4.92, 0.60, 5.60, 8.50, 8.58),
            (4.92, 5.08, 0.60, 5.60, 8.50, 8.58),
            (-5.08, -1.28, 0.60, 0.72, -7.62, -7.50),
            (1.28, 5.08, 0.60, 0.72, -7.62, -7.50),
        ])
    return [], []


def _region_extras(name):
    vs, fs = [], []
    for fn in (_roof_extras, _doors_extras, _walls_extras):
        ev, ef = fn(name)
        if ev:
            off = len(vs)
            vs.extend(ev)
            fs.extend([tuple(off + i for i in face) for face in ef])
    return vs, fs
'''
t = rep(t, '''def _region_extras(name):
    if name == "Roof":
        return _roof_extras(name)
    ev, ef = _doors_extras(name)
    if ev:
        return ev, ef
    return [], []
''', WALL_FUNCS, "_region_extras", BUILD)
t = rep(t, "assert src_tris == 5872, src_tris", "assert src_tris == 5944, src_tris", "src_tris assert", BUILD)
t = rep(t, 'root["source_tris"] = 5872', 'root["source_tris"] = 5944', "source_tris prop", BUILD)
t = rep(t, "assert paint_tris == 5872, paint_tris", "assert paint_tris == 5944, paint_tris", "paint_tris assert", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas
t = read(ATLAS)
NEW_BASE = '''def paint_base_piers(t, col, rng):
    # WP7-PIERS: 3 clean value bands, crisp cinder-block joints/fasteners.
    mortar = H("#6A5A4A")
    light = mix(col, (222, 210, 190), 0.38)
    mid = col
    dark = mix(col, mortar, 0.58)
    deep = mix(mortar, (36, 30, 26), 0.35)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 1.0, 0.30, light)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    rows = 8
    cols = 3
    for r in range(rows):
        v0 = r / float(rows)
        v1 = (r + 1) / float(rows)
        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)
        sh_c = light if r % 2 == 0 else mid
        if r % 3 == 1:
            sh_c = mix(mid, dark, 0.35)
        for k in range(cols):
            u0 = (k / float(cols) + (0.5 / cols if r % 2 else 0.0)) % 1.0
            u1 = min(1.0, u0 + 1.0 / cols - 0.012)
            if u0 < 0.995:
                t.rect(u0 + 0.006, v0 + 0.014, u1, v1 - 0.012,
                       sh_c if (k + r) % 2 == 0 else mix(sh_c, dark, 0.22))
        for k in range(cols):
            uj = (k / float(cols) + (0.5 / cols if r % 2 else 0.0)) % 1.0
            t.line([(uj, v0), (uj, v1)], deep, 1.6)
    t.rect(0.0, 0.0, 1.0, 0.035, light)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)
    t.line([(0.0, 0.035), (1.0, 0.035)], deep, 1.8)
    t.line([(0.0, 0.955), (1.0, 0.955)], deep, 1.8)
    for r in range(1, rows, 2):
        vv = r / float(rows) + 0.045
        for k in (0.08, 0.42, 0.75):
            t.rect(k - 0.012, vv - 0.012, k + 0.012, vv + 0.012, deep)


'''
NEW_NAVE = '''def paint_nave(t, col, rng):
    # WP7-NAVE: 3 clean value bands, crisp clapboard laps, corner boards, fasteners.
    light = mix(col, (252, 246, 232), 0.42)
    mid = mix(col, PEEL, 0.14)
    dark = mix(PEEL, col, 0.30)
    deep = mix(PEEL, WOOD, 0.55)
    under = H("#8B6B4A")
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for i in range(1, 50):
        v = i / 50.0
        t.line([(0.0, v), (1.0, v)], mix(PEEL, under, 0.45), 1.6)
        t.line([(0.0, v - 0.008), (1.0, v - 0.008)], mix(light, (255, 252, 244), 0.25), 1.0)
    t.rect(0.0, 0.0, 0.026, 1.0, mix(col, PEEL, 0.45))
    t.rect(0.974, 0.0, 1.0, 1.0, mix(col, PEEL, 0.55))
    t.line([(0.026, 0.0), (0.026, 1.0)], deep, 1.8)
    t.line([(0.974, 0.0), (0.974, 1.0)], deep, 1.8)
    for r in range(1, 25):
        v = r / 25.0
        for u in (0.10, 0.30, 0.50, 0.70, 0.90):
            t.rect(u - 0.010, v + 0.012, u + 0.010, v + 0.026, deep)
            t.rect(u - 0.005, v + 0.016, u + 0.005, v + 0.022, light)
    for (cu, cv, ru, rv) in ((0.18, 0.72, 0.030, 0.018), (0.52, 0.44, 0.024, 0.016),
                             (0.76, 0.24, 0.028, 0.014), (0.40, 0.84, 0.020, 0.012)):
        t.rect(cu, cv, cu + ru, cv + rv, PEEL)
        t.rect(cu + ru * 0.25, cv + rv * 0.25, cu + ru * 0.70, cv + rv * 0.70, under)


'''
NEW_CLAP = '''def paint_clapboard(t, col, rng, laps=16):
    # WP7-CLAP: 3 clean value bands, crisp laps, corner boards, fastener marks.
    light = mix(col, (252, 246, 232), 0.42)
    mid = mix(col, PEEL, 0.14)
    dark = mix(PEEL, col, 0.30)
    deep = mix(PEEL, WOOD, 0.55)
    under = H("#8B6B4A")
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for i in range(1, laps):
        v = i / float(laps)
        t.line([(0.0, v), (1.0, v)], mix(PEEL, under, 0.45), 1.8)
        t.line([(0.0, v - 0.012), (1.0, v - 0.012)], mix(light, (255, 252, 244), 0.25), 1.0)
    t.rect(0.0, 0.0, 0.05, 1.0, mix(col, PEEL, 0.45))
    t.rect(0.95, 0.0, 1.0, 1.0, mix(col, PEEL, 0.58))
    t.line([(0.05, 0.0), (0.05, 1.0)], deep, 1.8)
    t.line([(0.95, 0.0), (0.95, 1.0)], deep, 1.8)
    t.rect(0.0, 0.0, 1.0, 0.045, light)
    t.rect(0.0, 0.955, 1.0, 1.0, mix(dark, deep, 0.35))
    for r in range(1, laps):
        v = r / float(laps)
        for u in (0.16, 0.50, 0.84):
            t.rect(u - 0.012, v + 0.014, u + 0.012, v + 0.032, deep)
            t.rect(u - 0.005, v + 0.019, u + 0.005, v + 0.027, light)


'''
NEW_SIGN_BOARD = '''def paint_sign_board(t, col, rng):
    # WP7-SIGN-BOARD: 3 clean bands, blank face, crisp frame, fasteners.
    light = mix(col, WOOD_L, 0.50)
    mid = mix(col, WOOD_L, 0.16)
    dark = mix(col, WOOD_D, 0.55)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    c_light = mix(CREAM, (254, 248, 234), 0.40)
    c_dark = mix(PEEL, CREAM, 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, dark)
    t.rect(0.065, 0.11, 0.935, 0.89, CREAM)
    t.rect(0.065, 0.11, 0.935, 0.28, c_light)
    t.rect(0.065, 0.70, 0.935, 0.89, c_dark)
    for vv in (0.28, 0.70):
        t.line([(0.065, vv), (0.935, vv)], mix(c_dark, PEEL, 0.30), 1.4)
    t.line([(0.065, 0.11), (0.935, 0.11)], deep, 2.0)
    t.line([(0.065, 0.89), (0.935, 0.89)], deep, 2.0)
    t.line([(0.065, 0.11), (0.065, 0.89)], deep, 2.0)
    t.line([(0.935, 0.11), (0.935, 0.89)], deep, 2.0)
    for (nu, nv) in ((0.032, 0.07), (0.968, 0.07), (0.032, 0.93), (0.968, 0.93)):
        t.rect(nu - 0.014, nv - 0.016, nu + 0.014, nv + 0.016, deep)
        t.rect(nu - 0.006, nv - 0.007, nu + 0.006, nv + 0.007, mix(light, (226, 196, 160), 0.35))


'''
NEW_SIGN_POST = '''def paint_sign_post(t, col, rng):
    # WP7-SIGN-POST: 3 clean bands, crisp edges, fastener marks.
    light = mix(col, WOOD_L, 0.50)
    mid = mix(col, WOOD_L, 0.16)
    dark = mix(col, WOOD_D, 0.58)
    deep = mix(WOOD_D, (22, 18, 14), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.06, light)
    t.rect(0.0, 0.94, 1.0, 1.0, deep)
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    for vv in (0.22, 0.50, 0.78):
        t.rect(0.44, vv - 0.022, 0.56, vv + 0.022, deep)
        t.rect(0.485, vv - 0.008, 0.515, vv + 0.008, mix(light, (226, 196, 160), 0.35))


'''
t = replace_func(t, "paint_base_piers", "def paint_nave(", NEW_BASE, "# WP7-PIERS:")
t = replace_func(t, "paint_nave", "def paint_roof(", NEW_NAVE, "# WP7-NAVE:")
t = replace_func(t, "paint_clapboard", "def paint_belfry(", NEW_CLAP, "# WP7-CLAP:")
t = replace_func(t, "paint_sign_board", "def paint_sign_post(", NEW_SIGN_BOARD, "# WP7-SIGN-BOARD:")
t = replace_func(t, "paint_sign_post", "def paint_kudzu(", NEW_SIGN_POST, "# WP7-SIGN-POST:")
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| CountryChurch_Nave_Body | white clapboard box + raised door frame, header and lintel cap | 10 × 5 × 16.24 | 0, 3.1, 0.38 | #D6C3A3 3 bands + #A8946F trim | 848 | hull |",
        "| CountryChurch_Nave_Body | white clapboard box with 12 mm lap geometry, corner boards, sill band + raised door frame | 10.16 × 5 × 16.32 | 0, 3.1, 0.42 | #D6C3A3 3 bands + #A8946F trim | 920 | hull |",
        "Nave_Body spec row", SPEC)
t = t.replace("paint tris 5872 / cap 6000; ink tris 5872; total 11744 / cap 20000",
              "paint tris 5944 / cap 6000; ink tris 5944; total 11888 / cap 20000")
if "WALLS-PASS-7-country-church" not in t:
    t = t.rstrip("\n") + ("\n\n## Walls and trim pass (pass 7)\n\n"
        "- `CountryChurch_Nave_Body` carries 12 mm sawtooth clapboard lap geometry in its profile rings, 4 raised corner boards and a split raised sill band (920 tris). Nave, piers, clapboard and sign tiles use 3 clean value bands, crisp seam/joint lines and fastener marks.\n\n<!-- WALLS-PASS-7-country-church -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

# ------------------------------------------------------------------ README
if os.path.exists(README):
    t = read(README)
    t = re.sub(r"(\| `country-church` \| )%s \| %s \| %s \|" % (OLD_P, OLD_P, OLD_T),
               lambda m: m.group(1) + "%s | %s | %s |" % (NEW_P, NEW_P, NEW_T), t)
    t = t.replace("| %s | %s | %s | 28/28 | 0 | 0 | 2 | 1024 |" % (OLD_P, OLD_P, OLD_T),
                  "| %s | %s | %s | 28/28 | 0 | 0 | 2 | 1024 |" % (NEW_P, NEW_P, NEW_T))
    t = t.replace("%s paint tris" % OLD_P, "%s paint tris" % NEW_P)
    t = t.replace("%s ink tris" % OLD_P, "%s ink tris" % NEW_P)
    t = t.replace("Total %s = spec budget exactly" % OLD_P, "Total %s = spec budget exactly" % NEW_P)
    write(README, t)
    print("patched readme totals:", README)

# ------------------------------------------------------------------ atlas run + luma floor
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
print("done; totals paint %s ink %s" % (NEW_P, NEW_P))
