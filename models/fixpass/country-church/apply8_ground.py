"""GROUND and PAD region pass for country-church (branch model/country-church).

GROUND + PAD only: concrete apron slab on Steps_Lower and raised stone nosing
lips on Steps_Upper and Steps_Landing (3 boxes = 36 tris); stone tile rewritten
with 3 clean value bands, crisp block joints and small dowel marks.
Updates every tri-count assert and spec/README rows. Idempotent.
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

OLD_P, OLD_T = "5,944", "11,888"
NEW_P, NEW_T = "5,980", "11,960"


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
t = rep(t, '    ("Steps_Lower", "Paint", (4.6, 0.2, 1.0), (0.0, 0.1, -10.5), "#B4B2A6", 36, "prism",',
        '    ("Steps_Lower", "Paint", (7.2, 0.2, 1.0), (0.0, 0.1, -10.5), "#B4B2A6", 48, "prism",',
        "Steps_Lower row", LAYOUT)
t = rep(t, '    ("Steps_Upper", "Paint", (4.2, 0.4, 1.0), (0.0, 0.2, -9.7), "#B4B2A6", 36, "prism",',
        '    ("Steps_Upper", "Paint", (4.2, 0.42, 1.02), (0.0, 0.21, -9.71), "#B4B2A6", 48, "prism",',
        "Steps_Upper row", LAYOUT)
t = rep(t, '    ("Steps_Landing", "Paint", (4.0, 0.6, 1.7), (0.0, 0.3, -8.35), "#B4B2A6", 48, "prism",',
        '    ("Steps_Landing", "Paint", (4.0, 0.62, 1.72), (0.0, 0.31, -8.36), "#B4B2A6", 60, "prism",',
        "Steps_Landing row", LAYOUT)
t = rep(t, "  Steps_Lower 36 (rect flat k=5),\n  Steps_Upper 36 (rect flat k=5), Steps_Landing 48 (rect fan k=6),",
        "  Steps_Lower 48 (rect flat k=5 + apron box),\n  Steps_Upper 48 (rect flat k=5 + nosing), Steps_Landing 60 (rect fan k=6 + nosing),",
        "layout doc steps", LAYOUT, optional=True)
t = t.replace("Total 5944 = spec budget exactly.", "Total 5980 = spec budget exactly.")
t = rep(t, "assert len(PARTS) == 28 and tot == 5944 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "assert len(PARTS) == 28 and tot == 5980 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "layout total assert", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, "# 28 parts (28 hull, 0 detail), 5944 paint + 5944 ink tris, 2 draws, 2 mats,",
        "# 28 parts (28 hull, 0 detail), 5980 paint + 5980 ink tris, 2 draws, 2 mats,",
        "build header", BUILD)
t = rep(t, '''def _region_extras(name):
    vs, fs = [], []
    for fn in (_roof_extras, _doors_extras, _walls_extras):''', '''# GROUND-PASS-8-country-church: concrete apron + stone step nosings
def _ground_extras(name):
    if name == "Steps_Lower":
        return _box_list([
            (-3.6, 3.6, 0.0, 0.05, -11.0, -10.6),
        ])
    if name == "Steps_Upper":
        return _box_list([
            (-2.05, 2.05, 0.36, 0.42, -10.22, -10.02),
        ])
    if name == "Steps_Landing":
        return _box_list([
            (-2.0, 2.0, 0.56, 0.62, -9.22, -9.02),
        ])
    return [], []


def _region_extras(name):
    vs, fs = [], []
    for fn in (_roof_extras, _doors_extras, _walls_extras, _ground_extras):''',
        "_region_extras ground", BUILD)
t = rep(t, "assert src_tris == 5944, src_tris", "assert src_tris == 5980, src_tris", "src_tris assert", BUILD)
t = rep(t, 'root["source_tris"] = 5944', 'root["source_tris"] = 5980', "source_tris prop", BUILD)
t = rep(t, "assert paint_tris == 5944, paint_tris", "assert paint_tris == 5980, paint_tris", "paint_tris assert", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas
t = read(ATLAS)
NEW_STONE = '''def paint_stone(t, col, rng, joints=4):
    # GP8-STONE: 3 clean value bands, crisp block joints, dowel marks.
    light = mix(col, (240, 236, 224), 0.45)
    mid = col
    dark = mix(col, (108, 92, 76), 0.45)
    deep = mix(col, (62, 54, 46), 0.55)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    for r in range(1, joints):
        v = r / float(joints)
        t.line([(0.0, v), (1.0, v)], mix(dark, deep, 0.45), 2.0)
        t.line([(0.0, v + 0.014), (1.0, v + 0.014)], mix(col, light, 0.40), 1.1)
    for r in range(joints):
        v0 = r / float(joints)
        v1 = (r + 1) / float(joints)
        uj = 0.30 if r % 2 == 0 else 0.70
        t.line([(uj, v0), (uj, v1)], mix(dark, deep, 0.40), 1.8)
        vc = light if r % 2 == 0 else mix(mid, light, 0.35)
        if r % 3 == 2:
            vc = mix(mid, dark, 0.25)
        if uj > 0.30:
            t.rect(0.01, v0 + 0.018, uj - 0.015, v1 - 0.018, vc)
        if uj < 0.72:
            t.rect(uj + 0.015, v0 + 0.018, 0.99, v1 - 0.018, mix(vc, mid, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, mix(dark, deep, 0.40))
    t.line([(0.0, 0.05), (1.0, 0.05)], mix(dark, deep, 0.45), 1.8)
    t.line([(0.0, 0.95), (1.0, 0.95)], mix(dark, deep, 0.45), 1.8)
    for r in range(joints):
        vv = r / float(joints) + 0.06
        for uu in (0.06, 0.94):
            t.rect(uu - 0.014, vv - 0.014, uu + 0.014, vv + 0.014, deep)
            t.rect(uu - 0.006, vv - 0.006, uu + 0.006, vv + 0.006, light)


'''
t = replace_func(t, "paint_stone", "def paint_door(", NEW_STONE, "# GP8-STONE:")
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| CountryChurch_Steps_Lower | stone step | 4.6 × 0.2 × 1 | 0, 0.1, -10.5 | #B4B2A6 | 36 | hull |",
        "| CountryChurch_Steps_Lower | stone step + concrete apron slab | 7.2 × 0.2 × 1 | 0, 0.1, -10.5 | #B4B2A6 3 bands | 48 | hull |",
        "Steps_Lower spec row", SPEC)
t = rep(t, "| CountryChurch_Steps_Upper | solid stone step block | 4.2 × 0.4 × 1 | 0, 0.2, -9.7 | #B4B2A6 | 36 | hull |",
        "| CountryChurch_Steps_Upper | solid stone step block + raised nosing | 4.2 × 0.42 × 1.02 | 0, 0.21, -9.71 | #B4B2A6 3 bands | 48 | hull |",
        "Steps_Upper spec row", SPEC)
t = rep(t, "| CountryChurch_Steps_Landing | solid stone landing block (riser to ground) | 4 × 0.6 × 1.7 | 0, 0.3, -8.35 | #B4B2A6 | 48 | hull |",
        "| CountryChurch_Steps_Landing | solid stone landing block (riser to ground) + raised nosing | 4 × 0.62 × 1.72 | 0, 0.31, -8.36 | #B4B2A6 3 bands | 60 | hull |",
        "Steps_Landing spec row", SPEC)
t = t.replace("paint tris 5944 / cap 6000; ink tris 5944; total 11888 / cap 20000",
              "paint tris 5980 / cap 6000; ink tris 5980; total 11960 / cap 20000")
if "GROUND-PASS-8-country-church" not in t:
    t = t.rstrip("\n") + ("\n\n## Ground and pad pass (pass 8)\n\n"
        "- `CountryChurch_Steps_Lower` gets a concrete apron slab, and `Steps_Upper` / `Steps_Landing` get raised stone nosings (48/48/60 tris). Stone tile uses 3 clean value bands, crisp block joints and dowel marks.\n\n<!-- GROUND-PASS-8-country-church -->\n")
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
