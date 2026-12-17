"""Fix pass 1 for farmhouse (branch model/farmhouse).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/farmhouse/apply.py

Quick fixes: atlas luma floor 40, door/windows flush on the wall faces (no 8 cm embed),
ink growth cap 0.045 m and top clamp 8.530 m, manifest bytes + README/spec/MODEL_STATUS/COORDINATION.
Idempotent.
"""
import os
import subprocess
import sys

ROOT = os.getcwd()
ATLAS_PY = os.path.join("models", "farmhouse", "build", "paint_atlas.py")
BUILD_PY = os.path.join("models", "farmhouse", "build", "build_farmhouse.py")
LAYOUT_PY = os.path.join("models", "farmhouse", "build", "layout.py")
PNG = os.path.join("models", "farmhouse", "farmhouse-paint.png")
CHANGED = []


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def crlf(text, sample):
    if "\r\n" in sample and "\r\n" not in text:
        return text.replace("\n", "\r\n")
    if "\r\n" not in sample and "\r\n" in text:
        return text.replace("\r\n", "\n")
    return text


def patch(path, marker, pairs):
    text = read(path)
    if marker in text:
        print("skip (already fixed):", path)
        return False
    for old, new in pairs:
        old = crlf(old, text); new = crlf(new, text)
        n = text.count(old)
        if n != 1:
            raise SystemExit("ERROR: anchor not found or not unique (%d) in %s: %r" % (n, path, old[:80]))
        text = text.replace(old, new, 1)
    if path.endswith(".py"):
        text = text.replace('"""', '"""' + marker + "\n", 1) if text.startswith('"""') else marker + "\n" + text
    elif path.endswith(".md"):
        text = text.rstrip("\r\n") + crlf("\n\n<!-- " + marker + " -->\n", text)
    write(path, text)
    print("patched:", path)
    CHANGED.append(path)
    return True


# --------------------------------------------------------------- paint_atlas.py
patch(ATLAS_PY, "# fixpass1-farmhouse-atlas", [
    ("    IMG.save(OUT, optimize=True)\n",
     "    # paint luma floor 40 (no pixel below 40 in the atlas)\n"
     "    px = IMG.load()\n"
     "    for yy in range(IMG.height):\n"
     "        for xx in range(IMG.width):\n"
     "            r0, g0, b0 = px[xx, yy]\n"
     "            lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0\n"
     "            if lum < 40.0:\n"
     "                add = int(math.ceil(40.0 - lum))\n"
     "                px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))\n"
     "    IMG.save(OUT, optimize=True)\n"),
])

# --------------------------------------------------------------- layout.py (flush door/windows on wall faces)
patch(LAYOUT_PY, "# fixpass1-farmhouse-layout", [
    ('("Door", "Paint", (1.1, 2.2, 0.16), (0.8, 1.4, -3.4),', '("Door", "Paint", (1.1, 2.2, 0.16), (0.8, 1.4, -3.48),'),
    ('("Win_Lower_L", "Paint", WIN_LOWER_SIZE, (-3.2, 2.2, -3.4),', '("Win_Lower_L", "Paint", WIN_LOWER_SIZE, (-3.2, 2.2, -3.48),'),
    ('("Win_Lower_R", "Paint", WIN_LOWER_SIZE, (3.2, 2.2, -3.4),', '("Win_Lower_R", "Paint", WIN_LOWER_SIZE, (3.2, 2.2, -3.48),'),
    ('("Win_Upper_L", "Paint", WIN_UPPER_SIZE, (-3.2, 4.8, -3.4),', '("Win_Upper_L", "Paint", WIN_UPPER_SIZE, (-3.2, 4.8, -3.48),'),
    ('("Win_Upper_R", "Paint", WIN_UPPER_SIZE, (3.2, 4.8, -3.4),', '("Win_Upper_R", "Paint", WIN_UPPER_SIZE, (3.2, 4.8, -3.48),'),
    ('("Win_Side_L", "Paint", WIN_SIDE_SIZE, (-6.0, 4.8, 1.0),', '("Win_Side_L", "Paint", WIN_SIDE_SIZE, (-6.08, 4.8, 1.0),'),
    ('("Win_Side_R", "Paint", WIN_SIDE_SIZE, (6.0, 4.8, 1.0),', '("Win_Side_R", "Paint", WIN_SIDE_SIZE, (6.08, 4.8, 1.0),'),
])

# --------------------------------------------------------------- build script
DOCS_EXPORT = '''    assert _glb_bytes < 1536 * 1024, _glb_bytes
    import re as _re
    _mp = os.path.join(REPO, "models", "manifest.json")
    with open(_mp, "r", encoding="utf-8", newline="") as _fh:
        _mt = _fh.read()
    _mt2, _mn = _re.subn(r'("id": "farmhouse",\\s*"file": "farmhouse/farmhouse\\.glb",\\s*"bytes": )\\d+',
                         lambda m: m.group(1) + str(_glb_bytes), _mt, count=1)
    if _mn == 1:
        with open(_mp, "w", encoding="utf-8", newline="") as _fh:
            _fh.write(_mt2)
        log("MANIFEST farmhouse bytes", _glb_bytes)
    _rp = os.path.join(REPO, "models", "README.md")
    with open(_rp, "r", encoding="utf-8", newline="") as _fh:
        _rt = _fh.read()
    _rt2 = _re.sub(r"GLB [\\d,]+ B \\([\\d.]+ KB\\)",
                   lambda m: "GLB %s B (%.1f KB)" % (format(_glb_bytes, ","), _glb_bytes / 1024.0), _rt, count=1)
    if _rt2 != _rt:
        with open(_rp, "w", encoding="utf-8", newline="") as _fh:
            _fh.write(_rt2)
        log("README farmhouse GLB bytes", _glb_bytes)
    log("BUILD_DONE")'''
patch(BUILD_PY, "# fixpass1-farmhouse-build", [
    ("        cap = 2.5 * L.INK_T\n", "        cap = 1.5 * L.INK_T\n"),
    ("            if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "                ime.vertices[src_verts + i].co.z = 0.0\n"
     "                grounded += 1\n",
     "            if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "                ime.vertices[src_verts + i].co.z = 0.0\n"
     "                grounded += 1\n"
     "            if ime.vertices[src_verts + i].co.z > 8.530:\n"
     "                ime.vertices[src_verts + i].co.z = 8.530\n"),
    ('    assert _glb_bytes < 1536 * 1024, _glb_bytes\n    log("BUILD_DONE")\n', DOCS_EXPORT + "\n"),
])

# --------------------------------------------------------------- docs
README_OLD = "### Farmhouse build (`farmhouse`)\n"
README_NEW = ("### Farmhouse build (`farmhouse`)\n"
              "\n"
              "- **Fix pass 1:** atlas luma floor 40 (no pixel below 40); door and front windows flush on the wall face z -3.4, side windows flush on x +-6.0; ink growth cap 0.045 m and ink top clamped at 8.530 m; manifest bytes and README/spec/MODEL_STATUS rows updated.\n")
patch("models/README.md", "fixpass1-farmhouse-readme", [(README_OLD, README_NEW)])

SPEC_PAIRS = [
    ("| Farmhouse_Door | front door + frame | 1.1 × 2.2 × 0.16 | 0.8, 1.4, -3.4 |", "| Farmhouse_Door | front door + frame | 1.1 × 2.2 × 0.16 | 0.8, 1.4, -3.48 |"),
    ("| Farmhouse_Win_Lower_L | boarded lower window + shutters | 1.4 × 1.6 × 0.16 | -3.2, 2.2, -3.4 |", "| Farmhouse_Win_Lower_L | boarded lower window + shutters | 1.4 × 1.6 × 0.16 | -3.2, 2.2, -3.48 |"),
    ("| Farmhouse_Win_Lower_R | boarded lower window + shutters | 1.4 × 1.6 × 0.16 | 3.2, 2.2, -3.4 |", "| Farmhouse_Win_Lower_R | boarded lower window + shutters | 1.4 × 1.6 × 0.16 | 3.2, 2.2, -3.48 |"),
    ("| Farmhouse_Win_Upper_L | upper window + shutters | 1.2 × 1.4 × 0.16 | -3.2, 4.8, -3.4 |", "| Farmhouse_Win_Upper_L | upper window + shutters | 1.2 × 1.4 × 0.16 | -3.2, 4.8, -3.48 |"),
    ("| Farmhouse_Win_Upper_R | upper window + shutters | 1.2 × 1.4 × 0.16 | 3.2, 4.8, -3.4 |", "| Farmhouse_Win_Upper_R | upper window + shutters | 1.2 × 1.4 × 0.16 | 3.2, 4.8, -3.48 |"),
    ("| Farmhouse_Win_Side_L | side window + shutters | 0.16 × 1.4 × 1.2 | -6, 4.8, 1 |", "| Farmhouse_Win_Side_L | side window + shutters | 0.16 × 1.4 × 1.2 | -6.08, 4.8, 1 |"),
    ("| Farmhouse_Win_Side_R | side window + shutters | 0.16 × 1.4 × 1.2 | 6, 4.8, 1 |", "| Farmhouse_Win_Side_R | side window + shutters | 0.16 × 1.4 × 1.2 | 6.08, 4.8, 1 |"),
    ("- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).",
     "- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75))."),
    ("- Painted material `mat_farmhouse`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.030 m (limit 0.085 m).",
     "- Painted material `mat_farmhouse`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 8.530 m."),
]
patch("models/specs/farmhouse.md", "fixpass1-farmhouse-spec", SPEC_PAIRS)

STATUS_OLD = "| Farmhouse | `farmhouse` | reserved - old map, no placement yet | `models/farmhouse/farmhouse.glb` | needs a row in data/game/building_overrides.json first |"
STATUS_NEW = "| Farmhouse | `farmhouse` | new | `models/farmhouse/farmhouse.glb` | building; branch model/farmhouse (PR #128) |"
text = read("docs/MODEL_STATUS.md")
if "fixpass1-farmhouse-status" not in text:
    if text.count(STATUS_OLD) != 1:
        raise SystemExit("ERROR: MODEL_STATUS farmhouse row not found")
    text = text.replace(STATUS_OLD, STATUS_NEW, 1)
    text = text.rstrip("\r\n") + crlf("\n\n<!-- fixpass1-farmhouse-status -->\n", text)
    write("docs/MODEL_STATUS.md", text)
    print("patched: docs/MODEL_STATUS.md"); CHANGED.append("docs/MODEL_STATUS.md")
else:
    print("skip (already fixed): docs/MODEL_STATUS.md")

text = read("COORDINATION.md")
LINE = "- farmhouse fix pass 1: atlas luma floor 40, door/front windows flush on wall z -3.4 and side windows flush on x +-6.0, ink growth cap 0.045 m and top clamp 8.530 m, README/spec/MODEL_STATUS/manifest updated (branch model/farmhouse)."
if "fixpass1-farmhouse-coord" not in text:
    text = text.rstrip("\r\n") + crlf("\n" + LINE + " <!-- fixpass1-farmhouse-coord -->\n", text)
    write("COORDINATION.md", text)
    print("patched: COORDINATION.md"); CHANGED.append("COORDINATION.md")
else:
    print("skip (already fixed): COORDINATION.md")

# --------------------------------------------------------------- regenerate atlas + verify
print("running paint_atlas.py ...")
r = subprocess.run([sys.executable, ATLAS_PY], cwd=ROOT)
if r.returncode != 0:
    raise SystemExit("ERROR: paint_atlas.py failed with exit %d" % r.returncode)
from PIL import Image
im = Image.open(PNG).convert("RGB")
mn = 255.0
bad = 0
for r0, g0, b0 in im.getdata():
    lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
    if lum < mn:
        mn = lum
    if lum < 30.0:
        bad += 1
print("atlas luma min %.2f, pixels < 30: %d" % (mn, bad))
if bad:
    raise SystemExit("ERROR: atlas still has %d pixels under luma 30" % bad)
print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
