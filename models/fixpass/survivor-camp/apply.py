"""Fix pass 1 for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/survivor-camp/apply.py

Quick fixes: atlas luma floor 40, ground parts seated on the pad top (y 0.1),
ink growth cap 0.045 m and top clamp 6.530 m, manifest bytes + README/spec/COORDINATION.
Idempotent.
"""
import os
import re
import subprocess
import sys

ROOT = os.getcwd()
ATLAS_PY = os.path.join("models", "survivor-camp", "build", "paint_atlas.py")
BUILD_PY = os.path.join("models", "survivor-camp", "build", "build_survivor_camp.py")
LAYOUT_PY = os.path.join("models", "survivor-camp", "build", "layout.py")
PNG = os.path.join("models", "survivor-camp", "survivor-camp-paint.png")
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
patch(ATLAS_PY, "# fixpass1-survivor-camp-atlas", [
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

# --------------------------------------------------------------- layout.py (seat on pad top y 0.1)
LAYOUT_PAIRS = [
    ('("Wall_Back", "Paint", WALL_BACK_SIZE, (0.0, 0.9, 5.8),', '("Wall_Back", "Paint", WALL_BACK_SIZE, (0.0, 1.0, 5.8),'),
    ('("Wall_L", "Paint", WALL_SIDE_SIZE, (-6.8, 0.9, 0.0),', '("Wall_L", "Paint", WALL_SIDE_SIZE, (-6.8, 1.0, 0.0),'),
    ('("Wall_R", "Paint", WALL_SIDE_SIZE, (6.8, 0.9, 0.0),', '("Wall_R", "Paint", WALL_SIDE_SIZE, (6.8, 1.0, 0.0),'),
    ('("Wall_Front_L", "Paint", WALL_FRONT_SIZE, (-4.2, 0.9, -5.8),', '("Wall_Front_L", "Paint", WALL_FRONT_SIZE, (-4.2, 1.0, -5.8),'),
    ('("Wall_Front_R", "Paint", WALL_FRONT_SIZE, (4.2, 0.9, -5.8),', '("Wall_Front_R", "Paint", WALL_FRONT_SIZE, (4.2, 1.0, -5.8),'),
    ('("Gate_Post_L", "Paint", GATE_POST_SIZE, (-1.6, 1.1, -5.8),', '("Gate_Post_L", "Paint", GATE_POST_SIZE, (-1.6, 1.2, -5.8),'),
    ('("Gate_Post_R", "Paint", GATE_POST_SIZE, (1.6, 1.1, -5.8),', '("Gate_Post_R", "Paint", GATE_POST_SIZE, (1.6, 1.2, -5.8),'),
    ('("Gate_Crossbar", "Paint", (3.2, 0.2, 0.3), (0.0, 2.1, -5.8),', '("Gate_Crossbar", "Paint", (3.2, 0.2, 0.3), (0.0, 2.2, -5.8),'),
    ('("Tent_A", "Paint", (2.6, 1.8, 3.2), (-4.0, 0.9, 2.0),', '("Tent_A", "Paint", (2.6, 1.8, 3.2), (-4.0, 1.0, 2.0),'),
    ('("Tent_B", "Paint", (2.4, 1.6, 2.8), (-3.8, 0.8, -2.4),', '("Tent_B", "Paint", (2.4, 1.6, 2.8), (-3.8, 0.9, -2.4),'),
    ('("Trader_Counter", "Paint", (2.6, 0.9, 1.0), (0.0, 0.45, 1.0),', '("Trader_Counter", "Paint", (2.6, 0.9, 1.0), (0.0, 0.55, 1.0),'),
    ('("Trader_Canopy", "Paint", (3.0, 0.15, 1.4), (0.0, 2.05, 1.0),', '("Trader_Canopy", "Paint", (3.0, 0.15, 1.4), (0.0, 2.15, 1.0),'),
    ('("Trader_Post_L", "Paint", TRADER_POST_SIZE, (-1.3, 0.988, 0.4),', '("Trader_Post_L", "Paint", TRADER_POST_SIZE, (-1.3, 1.088, 0.4),'),
    ('("Trader_Post_R", "Paint", TRADER_POST_SIZE, (1.3, 0.988, 0.4),', '("Trader_Post_R", "Paint", TRADER_POST_SIZE, (1.3, 1.088, 0.4),'),
    ('("Campfire_Ring", "Paint", (1.2, 0.4, 1.2), (-0.8, 0.2, -2.0),', '("Campfire_Ring", "Paint", (1.2, 0.4, 1.2), (-0.8, 0.3, -2.0),'),
    ('("Campfire_Logs", "Paint", (0.8, 0.3, 0.8), (-0.8, 0.45, -2.0),', '("Campfire_Logs", "Paint", (0.8, 0.3, 0.8), (-0.8, 0.55, -2.0),'),
    ('("Stash_Crate", "Paint", (1.0, 0.8, 0.8), (2.4, 0.4, -4.4),', '("Stash_Crate", "Paint", (1.0, 0.8, 0.8), (2.4, 0.5, -4.4),'),
]
patch(LAYOUT_PY, "# fixpass1-survivor-camp-layout", LAYOUT_PAIRS)

# --------------------------------------------------------------- build script: axis-y parts follow pos y
# gen_prism for axis "y" used ring t directly as y, so moving pos y did not move the mesh
# and the AABB assert failed. Shift ring t by (pos y - ring centre); 0 for unmoved parts.
patch(BUILD_PY, "# fixpass1-survivor-camp-yoff", [
    ("            verts.append((cx + u, t, cz + v))\n",
     "            verts.append((cx + u, t + (cy - 0.5 * (rings[0][0] + rings[-1][0])), cz + v))\n"),
])

# --------------------------------------------------------------- build script
DOCS_EXPORT = '''    assert _glb_bytes < 1536 * 1024, _glb_bytes
    import re as _re
    _mp = os.path.join(REPO, "models", "manifest.json")
    with open(_mp, "r", encoding="utf-8", newline="") as _fh:
        _mt = _fh.read()
    _mt2, _mn = _re.subn(r'("id": "survivor-camp",\\s*"file": "survivor-camp/survivor-camp\\.glb",\\s*"bytes": )\\d+',
                         lambda m: m.group(1) + str(_glb_bytes), _mt, count=1)
    if _mn == 1:
        with open(_mp, "w", encoding="utf-8", newline="") as _fh:
            _fh.write(_mt2)
        log("MANIFEST survivor-camp bytes", _glb_bytes)
    _rp = os.path.join(REPO, "models", "README.md")
    with open(_rp, "r", encoding="utf-8", newline="") as _fh:
        _rt = _fh.read()
    _rt2 = _re.sub(r"GLB [\\d,]+ B \\([\\d.]+ KB\\)",
                   lambda m: "GLB %s B (%.1f KB)" % (format(_glb_bytes, ","), _glb_bytes / 1024.0), _rt, count=1)
    if _rt2 != _rt:
        with open(_rp, "w", encoding="utf-8", newline="") as _fh:
            _fh.write(_rt2)
        log("README survivor-camp GLB bytes", _glb_bytes)
    log("BUILD_DONE")'''
patch(BUILD_PY, "# fixpass1-survivor-camp-build", [
    ("        cap = 2.5 * L.INK_T\n", "        cap = 1.5 * L.INK_T\n"),
    ("            if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "                ime.vertices[src_verts + i].co.z = 0.0\n"
     "                grounded += 1\n",
     "            if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "                ime.vertices[src_verts + i].co.z = 0.0\n"
     "                grounded += 1\n"
     "            if ime.vertices[src_verts + i].co.z > 6.530:\n"
     "                ime.vertices[src_verts + i].co.z = 6.530\n"),
    ('    assert _glb_bytes < 1536 * 1024, _glb_bytes\n    log("BUILD_DONE")\n', DOCS_EXPORT + "\n"),
])

# --------------------------------------------------------------- docs
README_OLD = "### Survivor camp build (`survivor-camp`)\n"
README_NEW = ("### Survivor camp build (`survivor-camp`)\n"
              "\n"
              "- **Fix pass 1:** atlas luma floor 40 (no pixel below 40); ground parts seated on the pad top y 0.1 (walls, gate posts, crossbar, tents, counter, canopy, stall posts, campfire ring/logs, stash crate); ink growth cap 0.045 m and ink top clamped at 6.530 m; manifest bytes and README/spec rows updated.\n")
patch("models/README.md", "fixpass1-survivor-camp-readme", [(README_OLD, README_NEW)])

SPEC_PAIRS = [
    ("| Wall_Back | scrap wall, corrugated + planks | 14 × 1.8 × 0.35 | 0, 0.9, 5.8 |", "| Wall_Back | scrap wall, corrugated + planks | 14 × 1.8 × 0.35 | 0, 1.0, 5.8 |"),
    ("| Wall_L | scrap wall, corrugated + planks | 0.35 × 1.8 × 11.6 | -6.8, 0.9, 0 |", "| Wall_L | scrap wall, corrugated + planks | 0.35 × 1.8 × 11.6 | -6.8, 1.0, 0 |"),
    ("| Wall_R | scrap wall, corrugated + planks | 0.35 × 1.8 × 11.6 | 6.8, 0.9, 0 |", "| Wall_R | scrap wall, corrugated + planks | 0.35 × 1.8 × 11.6 | 6.8, 1.0, 0 |"),
    ("| Wall_Front_L | scrap wall, corrugated + planks | 5.4 × 1.8 × 0.35 | -4.2, 0.9, -5.8 |", "| Wall_Front_L | scrap wall, corrugated + planks | 5.4 × 1.8 × 0.35 | -4.2, 1.0, -5.8 |"),
    ("| Wall_Front_R | scrap wall, corrugated + planks | 5.4 × 1.8 × 0.35 | 4.2, 0.9, -5.8 |", "| Wall_Front_R | scrap wall, corrugated + planks | 5.4 × 1.8 × 0.35 | 4.2, 1.0, -5.8 |"),
    ("| Gate_Post_L | gate post | 0.4 × 2.2 × 0.4 | -1.6, 1.1, -5.8 |", "| Gate_Post_L | gate post | 0.4 × 2.2 × 0.4 | -1.6, 1.2, -5.8 |"),
    ("| Gate_Post_R | gate post | 0.4 × 2.2 × 0.4 | 1.6, 1.1, -5.8 |", "| Gate_Post_R | gate post | 0.4 × 2.2 × 0.4 | 1.6, 1.2, -5.8 |"),
    ("| Gate_Crossbar | timber crossbar | 3.2 × 0.2 × 0.3 | 0, 2.1, -5.8 |", "| Gate_Crossbar | timber crossbar | 3.2 × 0.2 × 0.3 | 0, 2.2, -5.8 |"),
    ("| Tent_A | A-frame ridge tent, olive canvas | 2.6 × 1.8 × 3.2 | -4, 0.9, 2 |", "| Tent_A | A-frame ridge tent, olive canvas | 2.6 × 1.8 × 3.2 | -4, 1.0, 2 |"),
    ("| Tent_B | A-frame ridge tent, canvas | 2.4 × 1.6 × 2.8 | -3.8, 0.8, -2.4 |", "| Tent_B | A-frame ridge tent, canvas | 2.4 × 1.6 × 2.8 | -3.8, 0.9, -2.4 |"),
    ("| Trader_Counter | timber stall counter | 2.6 × 0.9 × 1 | 0, 0.45, 1 |", "| Trader_Counter | timber stall counter | 2.6 × 0.9 × 1 | 0, 0.55, 1 |"),
    ("| Trader_Canopy | tarp stall canopy | 3 × 0.15 × 1.4 | 0, 2.05, 1 |", "| Trader_Canopy | tarp stall canopy | 3 × 0.15 × 1.4 | 0, 2.15, 1 |"),
    ("| Trader_Post_L | stall post | 0.12 × 1.975 × 0.12 | -1.3, 0.988, 0.4 |", "| Trader_Post_L | stall post | 0.12 × 1.975 × 0.12 | -1.3, 1.088, 0.4 |"),
    ("| Trader_Post_R | stall post | 0.12 × 1.975 × 0.12 | 1.3, 0.988, 0.4 |", "| Trader_Post_R | stall post | 0.12 × 1.975 × 0.12 | 1.3, 1.088, 0.4 |"),
    ("| Campfire_Ring | stone fire ring, no flame | 1.2 × 0.4 × 1.2 | -0.8, 0.2, -2 |", "| Campfire_Ring | stone fire ring, no flame | 1.2 × 0.4 × 1.2 | -0.8, 0.3, -2 |"),
    ("| Campfire_Logs | charred logs and ash | 0.8 × 0.3 × 0.8 | -0.8, 0.45, -2 |", "| Campfire_Logs | charred logs and ash | 0.8 × 0.3 × 0.8 | -0.8, 0.55, -2 |"),
    ("| Stash_Crate | scrap stash crate, lid closed | 1 × 0.8 × 0.8 | 2.4, 0.4, -4.4 |", "| Stash_Crate | scrap stash crate, lid closed | 1 × 0.8 × 0.8 | 2.4, 0.5, -4.4 |"),
    ("- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).",
     "- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75))."),
    ("- Painted material `mat_survivor-camp`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.030 m (limit 0.085 m).",
     "- Painted material `mat_survivor-camp`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 6.530 m."),
]
patch("models/specs/survivor-camp.md", "fixpass1-survivor-camp-spec", SPEC_PAIRS)

text = read("COORDINATION.md")
LINE = "- survivor-camp fix pass 1: atlas luma floor 40, ground parts seated on pad top y 0.1 (walls/gate/tents/counter/canopy/posts/campfire/stash), ink growth cap 0.045 m and top clamp 6.530 m, README/spec/manifest updated (branch model/survivor-camp)."
if "fixpass1-survivor-camp-coord" not in text:
    text = text.rstrip("\r\n") + crlf("\n" + LINE + " <!-- fixpass1-survivor-camp-coord -->\n", text)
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
