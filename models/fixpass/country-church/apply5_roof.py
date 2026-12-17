"""ROOF region pass for country-church (branch model/country-church).

ROOF only: Roof standing seams 12 mm, ridge cap + eave gutters + fascia drop
(real geometry on Roof); paint_roof, paint_spire and paint_belfry rewritten
with 3 clean value bands, crisp seam lines and small fastener marks.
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

OLD_P, OLD_T = "5,620", "11,240"
NEW_P, NEW_T = "5,656", "11,312"
TAG = "# ROOF-PASS-5-country-church"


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


def rep(t, old, new, label, path):
    o = crlf(old, t)
    n = crlf(new, t)
    if n in t:
        return t
    if o not in t:
        if label == "optional":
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
t = rep(t, "r += [(round(s - 0.035, 4), 0.0), (round(s, 4), 0.05), (round(s + 0.035, 4), 0.0)]",
        "r += [(round(s - 0.035, 4), 0.0), (round(s, 4), 0.012), (round(s + 0.035, 4), 0.0)]",
        "roof seam 12mm", LAYOUT)
t = rep(t, '    ("Roof", "Paint", (11.0, 3.0, 17.0), (0.0, 7.1, 0.5), "#8B939C", 700, "prism",',
        '    ("Roof", "Paint", (11.12, 3.18, 17.0), (0.0, 7.09, 0.5), "#8B939C", 736, "prism",',
        "roof row", LAYOUT)
t = t.replace("5620 paint tris", "5656 paint tris").replace("Total 5620 = spec budget exactly.",
                                                           "Total 5656 = spec budget exactly.")
t = rep(t, "assert len(PARTS) == 28 and tot == 5620 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "assert len(PARTS) == 28 and tot == 5656 and len(HULL_PARTS) == 28 and not DETAIL_PARTS",
        "layout total assert", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, "# 28 parts (28 hull, 0 detail), 5620 paint + 5620 ink tris, 2 draws, 2 mats,",
        "# 28 parts (28 hull, 0 detail), 5656 paint + 5656 ink tris, 2 draws, 2 mats,",
        "build header", BUILD)
t = rep(t, '''    if kind == "prism":
        return gen_prism(prm, pos, size)
''', '''    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)
        ev, ef = _region_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
''', "build_geom extras", BUILD)
helper = '''

# ROOF-PASS-5-country-church: ridge cap + eave gutters on Roof
def _region_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(z0, 0.0), (z1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _roof_extras(name):
    if name != "Roof":
        return [], []
    boxes = [
        (-0.14, 0.14, 8.60, 8.68, -8.0, 9.0),
        (-5.56, -5.44, 5.50, 5.60, -8.0, 9.0),
        (5.44, 5.56, 5.50, 5.60, -8.0, 9.0),
    ]
    vs, fs = [], []
    for b in boxes:
        v, f = _region_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs


def _region_extras(name):
    if name == "Roof":
        return _roof_extras(name)
    return [], []


def _sync_docs(glb_bytes):
    """Keep manifest bytes and README table bytes/SHA/KB in step with the GLB."""
    import hashlib as _hl
    sha = _hl.sha256(open(GLB, "rb").read()).hexdigest()
    mp = os.path.join(REPO, "models", "manifest.json")
    if os.path.exists(mp):
        mt = open(mp, "r", encoding="utf-8", newline="").read()
        pat = r'("id": "country-church",\\r?\\n\\s*"file": "country-church/country-church\\.glb",\\r?\\n\\s*"bytes": )\\d+'
        mn = re.sub(pat, lambda m: m.group(1) + str(glb_bytes), mt, count=1)
        if mn != mt:
            open(mp, "w", encoding="utf-8", newline="").write(mn)
            log("DOCS manifest bytes -> %d" % glb_bytes)
    rp = os.path.join(REPO, "models", "README.md")
    if os.path.exists(rp):
        rt = open(rp, "r", encoding="utf-8", newline="").read()
        kb = glb_bytes // 1024
        sc = "{:,}".format(glb_bytes)
        r1 = re.sub(r"(\\| `country-church` \\| [^\\n]*?\\| 1024 \\| )\\d+ KB( \\|)",
                    lambda m: m.group(1) + str(kb) + " KB" + m.group(2), rt, count=1)
        r2 = re.sub(r"(\\| [\\d,]+ \\| [\\d,]+ \\| [\\d,]+ \\| 28/28 \\| 0 \\| 0 \\| 2 \\| 1024 \\| )"
                    r"[\\d,]+ B \\([\\d,]+ KB\\) \\| `[0-9a-f]{64}` \\|",
                    lambda m: m.group(1) + sc + " B (%d KB) | `%s` |" % (kb, sha), r1, count=1)
        if r2 != rt:
            open(rp, "w", encoding="utf-8", newline="").write(r2)
            log("DOCS README bytes/SHA/KB synced")

'''
if "def _region_box(x0, x1, y0, y1, z0, z1):" not in t:
    anchor = "def build_geom(p):\n"
    t = t.replace(crlf(anchor, t), crlf(helper + "\n" + anchor, t), 1)
if "def _sync_docs(glb_bytes):" in t and "_sync_docs(_glb_bytes)" not in t:
    t = rep(t, '    assert _glb_bytes < 1536 * 1024, _glb_bytes',
            '    _sync_docs(_glb_bytes)\n    assert _glb_bytes < 1536 * 1024, _glb_bytes',
            "sync_docs call", BUILD)
if "import re" not in t.split("def ")[0]:
    t = rep(t, "import os\nimport shutil", "import os\nimport re\nimport shutil", "import re", BUILD)
t = rep(t, "assert src_tris == 5620, src_tris", "assert src_tris == 5656, src_tris", "src_tris assert", BUILD)
t = rep(t, 'root["source_tris"] = 5620', 'root["source_tris"] = 5656', "source_tris prop", BUILD)
t = rep(t, "assert paint_tris == 5620, paint_tris", "assert paint_tris == 5656, paint_tris", "paint_tris assert", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas
t = read(ATLAS)
NEW_ROOF = '''def paint_roof(t, col, rng):
    # RP5-ROOF: 3 clean value bands, crisp standing seams and fasteners.
    light = mix(col, (222, 228, 232), 0.48)
    mid = mix(col, (140, 150, 160), 0.20)
    dark = mix(col, (44, 52, 60), 0.50)
    deep = mix(col, (24, 28, 34), 0.64)
    t.rect(0.0, 0.0, 0.34, 1.0, light)
    t.rect(0.34, 0.0, 0.66, 1.0, mid)
    t.rect(0.66, 0.0, 1.0, 1.0, dark)
    t.rect(0.455, 0.0, 0.545, 1.0, mix(light, col, 0.10))
    t.line([(0.455, 0.0), (0.455, 1.0)], deep, 2.0)
    t.line([(0.545, 0.0), (0.545, 1.0)], deep, 2.0)
    t.rect(0.0, 0.0, 0.035, 1.0, deep)
    t.rect(0.965, 0.0, 1.0, 1.0, deep)
    for i in range(1, 12):
        v = i / 12.0
        t.line([(0.02, v), (0.98, v)], deep, 1.8)
        t.line([(0.02, v + 0.007), (0.98, v + 0.007)], mix(light, (255, 255, 255), 0.22), 1.0)
        for u in (0.14, 0.36, 0.64, 0.86):
            t.rect(u - 0.012, v + 0.022, u + 0.012, v + 0.044, deep)
            t.rect(u - 0.007, v + 0.027, u + 0.007, v + 0.039, light)


'''
NEW_BELFRY = '''def paint_belfry(t, col, rng):
    # RP5-BELFRY: 3 clean value bands, crisp louver slats and fasteners.
    light = mix(col, (252, 246, 232), 0.42)
    mid = mix(col, PEEL, 0.16)
    dark = mix(col, PEEL, 0.42)
    deep = mix(WOOD_D, (26, 22, 18), 0.30)
    t.rect(0.0, 0.0, 1.0, 1.0, mid)
    t.rect(0.0, 0.0, 0.14, 1.0, light)
    t.rect(0.86, 0.0, 1.0, 1.0, dark)
    t.line([(0.14, 0.0), (0.14, 1.0)], deep, 2.0)
    t.line([(0.86, 0.0), (0.86, 1.0)], deep, 2.0)
    t.rect(0.20, 0.10, 0.80, 0.90, deep)
    for k in range(8):
        v0 = 0.13 + k * 0.090
        v1 = v0 + 0.056
        t.rect(0.215, v0, 0.785, v1, mix(WOOD, col, 0.35))
        t.rect(0.215, v0, 0.785, v0 + 0.016, light)
        t.rect(0.215, v1 - 0.012, 0.785, v1, dark)
        t.rect(0.235, v0 + 0.024, 0.258, v0 + 0.042, deep)
        t.rect(0.742, v0 + 0.024, 0.765, v0 + 0.042, deep)
    t.line([(0.20, 0.10), (0.20, 0.90)], deep, 2.0)
    t.line([(0.80, 0.10), (0.80, 0.90)], deep, 2.0)
    t.line([(0.20, 0.10), (0.80, 0.10)], deep, 2.0)
    t.line([(0.20, 0.90), (0.80, 0.90)], light, 1.5)
    t.rect(0.0, 0.0, 1.0, 0.05, light)
    t.rect(0.0, 0.95, 1.0, 1.0, dark)
    t.line([(0.0, 0.05), (1.0, 0.05)], deep, 1.8)
    t.line([(0.0, 0.95), (1.0, 0.95)], deep, 1.8)


'''
NEW_SPIRE = '''def paint_spire(t, col, rng):
    # RP5-SPIRE: crisp 3 bands, raised rib lines, fasteners.
    light = mix(col, (224, 230, 234), 0.48)
    mid = mix(col, (146, 156, 166), 0.20)
    dark = mix(col, (42, 50, 58), 0.50)
    deep = mix(col, (22, 26, 32), 0.64)
    t.rect(0.0, 0.0, 1.0, 0.34, light)
    t.rect(0.0, 0.34, 1.0, 0.68, mid)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    for u in (0.125, 0.375, 0.625, 0.875):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.8)
        t.line([(u + 0.012, 0.0), (u + 0.012, 1.0)], mix(light, (255, 255, 255), 0.22), 1.0)
        for v in (0.16, 0.50, 0.84):
            t.rect(u + 0.022, v - 0.012, u + 0.044, v + 0.012, deep)
            t.rect(u + 0.027, v - 0.007, u + 0.039, v + 0.007, light)
    t.rect(0.0, 0.0, 1.0, 0.035, deep)
    t.rect(0.0, 0.035, 1.0, 0.055, light)
    t.rect(0.0, 0.955, 1.0, 1.0, deep)


'''
t = replace_func(t, "paint_roof", "def paint_clapboard(", NEW_ROOF, "# RP5-ROOF:")
t = replace_func(t, "paint_belfry", "def paint_spire(", NEW_BELFRY, "# RP5-BELFRY:")
t = replace_func(t, "paint_spire", "def paint_cross(", NEW_SPIRE, "# RP5-SPIRE:")
write(ATLAS, t)
print("patched atlas:", ATLAS)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| CountryChurch_Roof | steep gable roof prism + convex 10-gon gable ends, flat soffit y 5.6 | 11 × 3 × 17 | 0, 7.1, 0.5 | #8B939C + #A6512A rust streaks | 700 | hull |",
        "| CountryChurch_Roof | steep gable roof prism with 12 mm raised standing seams, 10-gon gable ends, ridge cap and eave gutters | 11.12 × 3.18 × 17 | 0, 7.09, 0.5 | #8B939C 3 bands + #A6512A rust accents | 736 | hull |",
        "roof spec row", SPEC)
t = rep(t, "| CountryChurch_Steeple_Belfry | closed louvered belfry tower (painted slats, no bell) | 2.6 × 1.4 × 2.6 | 0, 9.9, -6.4 | #D6C3A3 + #43332A louver shadow | 240 | hull |",
        "| CountryChurch_Steeple_Belfry | closed louvered belfry tower (clean 3-band slats, no bell) | 2.6 × 1.4 × 2.6 | 0, 9.9, -6.4 | #D6C3A3 + #43332A louver shadow | 240 | hull |",
        "optional", SPEC)
t = t.replace("paint tris 5620 / cap 6000; ink tris 5620; total 11240 / cap 20000",
              "paint tris 5656 / cap 6000; ink tris 5656; total 11312 / cap 20000")
if "ROOF-PASS-5-country-church" not in t:
    t = t.rstrip("\n") + ("\n\n## Roof pass (pass 5)\n\n"
        "- Roof seams are 12 mm raised geometry; ridge cap and both eave gutters are real boxes on `CountryChurch_Roof` (11.12 x 3.18 x 17 m, 736 tris). Roof/spire/belfry tiles use 3 clean value bands, crisp seam lines and fastener marks (no hatch, blobs or wear smears).\n\n<!-- ROOF-PASS-5-country-church -->\n")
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
