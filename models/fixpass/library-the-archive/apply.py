"""Fix pass 1 for library-the-archive (branch model/library-the-archive).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/library-the-archive/apply.py

Audit-driven quick fixes (audit/library-the-archive-pass1):
  P0-2 atlas luma floor 40 (Door_Lantern tile was min 26.2, 2,148 px < 30);
  P1-1 Bush_Rear moved out of Body/Foundation (rear corner, z 5.2..6.0);
  P1-4 AC_Unit moved out of Body/Foundation to the rear (z 5.2..6.0), Pediment moved
       forward off Body (z -5.2..-4.2), door leaves/transom/lantern flush on
       z -4.2, Ramp_Slab/Ramp_Rail/Ramp_Post_1/2 moved +0.2 m off Foundation;
  same-path guard before shutil.copyfile; ink growth cap 0.045 m and top clamp
  7.030 m; manifest bytes + README/spec/COORDINATION. Idempotent.
"""
import os
import subprocess
import sys

ROOT = os.getcwd()
ATLAS_PY = os.path.join("models", "library-the-archive", "build", "paint_atlas.py")
BUILD_PY = os.path.join("models", "library-the-archive", "build", "build_library_the_archive.py")
LAYOUT_PY = os.path.join("models", "library-the-archive", "build", "layout.py")
PNG = os.path.join("models", "library-the-archive", "library-the-archive-paint.png")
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
patch(ATLAS_PY, "# fixpass1-library-the-archive-atlas", [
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

# --------------------------------------------------------------- layout.py (audit P1-1 / P1-4 moves)
LAYOUT_PAIRS = [
    ('("Pediment", "Paint", (3.8, 0.35, 1.0), (0.0, 3.65, -4.35),', '("Pediment", "Paint", (3.8, 0.35, 1.0), (0.0, 3.65, -4.7),'),
    ('("Door_Leaf_L", "Paint", (0.95, 2.5, 0.16), (-0.5, 1.87, -4.26),', '("Door_Leaf_L", "Paint", (0.95, 2.5, 0.16), (-0.5, 1.87, -4.28),'),
    ('("Door_Leaf_R", "Paint", (0.95, 2.5, 0.16), (0.5, 1.87, -4.26),', '("Door_Leaf_R", "Paint", (0.95, 2.5, 0.16), (0.5, 1.87, -4.28),'),
    ('("Door_Transom", "Paint", (2.0, 0.32, 0.16), (0.0, 3.28, -4.26),', '("Door_Transom", "Paint", (2.0, 0.32, 0.16), (0.0, 3.28, -4.28),'),
    ('("Door_Lantern", "Paint", (0.18, 0.3, 0.16), (1.35, 2.3, -4.26),', '("Door_Lantern", "Paint", (0.18, 0.3, 0.16), (1.35, 2.3, -4.28),'),
    ('("Ramp_Slab", "Paint", (1.0, 0.5, 4.6), (7.3, 0.37, 0.6),', '("Ramp_Slab", "Paint", (1.0, 0.5, 4.6), (7.5, 0.37, 0.6),'),
    ('("Ramp_Rail", "Paint", (0.14, 0.18, 4.6), (7.73, 1.51, 0.6),', '("Ramp_Rail", "Paint", (0.14, 0.18, 4.6), (7.93, 1.51, 0.6),'),
    ('("Ramp_Post_1", "Paint", (0.14, 1.3, 0.14), (7.73, 0.77, -1.5),', '("Ramp_Post_1", "Paint", (0.14, 1.3, 0.14), (7.93, 0.77, -1.5),'),
    ('("Ramp_Post_2", "Paint", (0.14, 1.3, 0.14), (7.73, 0.77, 2.7),', '("Ramp_Post_2", "Paint", (0.14, 1.3, 0.14), (7.93, 0.77, 2.7),'),
    ('("AC_Unit", "Paint", (1.2, 0.9, 0.8), (-6.6, 0.57, 4.5),', '("AC_Unit", "Paint", (1.2, 0.9, 0.8), (-6.6, 0.57, 5.6),'),
    ('("Bush_Rear", "Paint", (2.0, 1.5, 1.6), (6.9, 0.87, 4.6),', '("Bush_Rear", "Paint", (1.0, 1.5, 0.8), (7.4, 0.87, 5.6),'),
]
patch(LAYOUT_PY, "# fixpass1-library-the-archive-layout", LAYOUT_PAIRS)

# --------------------------------------------------------------- build script
DOCS_EXPORT = '''    assert _glb_bytes < 1536 * 1024, _glb_bytes
    import re as _re
    _mp = os.path.join(REPO, "models", "manifest.json")
    with open(_mp, "r", encoding="utf-8", newline="") as _fh:
        _mt = _fh.read()
    _mt2, _mn = _re.subn(r'("id": "library-the-archive",\\s*"file": "library-the-archive/library-the-archive\\.glb",\\s*"bytes": )\\d+',
                         lambda m: m.group(1) + str(_glb_bytes), _mt, count=1)
    if _mn == 1:
        with open(_mp, "w", encoding="utf-8", newline="") as _fh:
            _fh.write(_mt2)
        log("MANIFEST library-the-archive bytes", _glb_bytes)
    _rp = os.path.join(REPO, "models", "README.md")
    with open(_rp, "r", encoding="utf-8", newline="") as _fh:
        _rt = _fh.read()
    _rt2 = _re.sub(r"GLB [\\d,]+ B \\([\\d.]+ KB\\)",
                   lambda m: "GLB %s B (%.1f KB)" % (format(_glb_bytes, ","), _glb_bytes / 1024.0), _rt, count=1)
    if _rt2 != _rt:
        with open(_rp, "w", encoding="utf-8", newline="") as _fh:
            _fh.write(_rt2)
        log("README library-the-archive GLB bytes", _glb_bytes)
    log("BUILD_DONE")'''
patch(BUILD_PY, "# fixpass1-library-the-archive-build", [
    ("    shutil.copyfile(ATLAS_SRC, ATLAS_DST)\n",
     "    if os.path.abspath(ATLAS_SRC) != os.path.abspath(ATLAS_DST):\n"
     "        shutil.copyfile(ATLAS_SRC, ATLAS_DST)\n"),
    ("        cap = 2.5 * L.INK_T\n", "        cap = 1.5 * L.INK_T\n"),
    ("            if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "                ime.vertices[src_verts + i].co.z = 0.0\n"
     "                grounded += 1\n",
     "            if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "                ime.vertices[src_verts + i].co.z = 0.0\n"
     "                grounded += 1\n"
     "            if ime.vertices[src_verts + i].co.z > 7.030:\n"
     "                ime.vertices[src_verts + i].co.z = 7.030\n"),
    ('    assert _glb_bytes < 1536 * 1024, _glb_bytes\n    log("BUILD_DONE")\n', DOCS_EXPORT + "\n"),
])

# --------------------------------------------------------------- docs
README_OLD = "### Library-The-Archive build (`library-the-archive`)\n"
README_NEW = ("### Library-The-Archive build (`library-the-archive`)\n"
              "\n"
              "- **Fix pass 1 (audit pass 1):** atlas luma floor 40 (Door_Lantern tile was min 26.2, 2,148 px < 30); same-path guard before the atlas copy; ink growth cap 0.045 m and ink top clamped at 7.030 m; Bush_Rear moved out of Body/Foundation to the rear corner (x 6.9..7.9, z 5.2..6.0); AC_Unit moved out of Body/Foundation to the rear (z 5.2..6.0); Pediment moved forward off Body (z -5.2..-4.2); door leaves/transom/lantern flush on z -4.2; Ramp_Slab/Ramp_Rail/Ramp_Post_1/2 moved +0.2 m off Foundation; manifest bytes and README/spec rows updated.\n")
patch("models/README.md", "fixpass1-library-the-archive-readme", [(README_OLD, README_NEW)])

SPEC_PAIRS = [
    ("| Pediment | stone entry pediment | 3.8 × 0.35 × 1 | 0, 3.65, -4.35 |", "| Pediment | stone entry pediment | 3.8 × 0.35 × 1 | 0, 3.65, -4.7 |"),
    ("| Door_Leaf_L | green double door leaf | 0.95 × 2.5 × 0.16 | -0.5, 1.87, -4.26 |", "| Door_Leaf_L | green double door leaf | 0.95 × 2.5 × 0.16 | -0.5, 1.87, -4.28 |"),
    ("| Door_Leaf_R | green double door leaf | 0.95 × 2.5 × 0.16 | 0.5, 1.87, -4.26 |", "| Door_Leaf_R | green double door leaf | 0.95 × 2.5 × 0.16 | 0.5, 1.87, -4.28 |"),
    ("| Door_Transom | glass transom over doors | 2 × 0.32 × 0.16 | 0, 3.28, -4.26 |", "| Door_Transom | glass transom over doors | 2 × 0.32 × 0.16 | 0, 3.28, -4.28 |"),
    ("| Door_Lantern | wall lantern by door | 0.18 × 0.3 × 0.16 | 1.35, 2.3, -4.26 |", "| Door_Lantern | wall lantern by door | 0.18 × 0.3 × 0.16 | 1.35, 2.3, -4.28 |"),
    ("| Ramp_Slab | concrete wheelchair ramp | 1 × 0.5 × 4.6 | 7.3, 0.37, 0.6 |", "| Ramp_Slab | concrete wheelchair ramp | 1 × 0.5 × 4.6 | 7.5, 0.37, 0.6 |"),
    ("| Ramp_Rail | green ramp handrail | 0.14 × 0.18 × 4.6 | 7.73, 1.51, 0.6 |", "| Ramp_Rail | green ramp handrail | 0.14 × 0.18 × 4.6 | 7.93, 1.51, 0.6 |"),
    ("| Ramp_Post_1 | ramp rail post | 0.14 × 1.3 × 0.14 | 7.73, 0.77, -1.5 |", "| Ramp_Post_1 | ramp rail post | 0.14 × 1.3 × 0.14 | 7.93, 0.77, -1.5 |"),
    ("| Ramp_Post_2 | ramp rail post | 0.14 × 1.3 × 0.14 | 7.73, 0.77, 2.7 |", "| Ramp_Post_2 | ramp rail post | 0.14 × 1.3 × 0.14 | 7.93, 0.77, 2.7 |"),
    ("| AC_Unit | concrete pad air-conditioner unit | 1.2 × 0.9 × 0.8 | -6.6, 0.57, 4.5 |", "| AC_Unit | concrete pad air-conditioner unit | 1.2 × 0.9 × 0.8 | -6.6, 0.57, 5.6 |"),
    ("| Bush_Rear | overgrown bush mass | 2 × 1.5 × 1.6 | 6.9, 0.87, 4.6 |", "| Bush_Rear | overgrown bush mass | 1 × 1.5 × 0.8 | 7.4, 0.87, 5.6 |"),
    ("- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).",
     "- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75))."),
    ("- Painted material `mat_library-the-archive`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.03 m (limit 0.085 m).",
     "- Painted material `mat_library-the-archive`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 7.030 m."),
]
patch("models/specs/library-the-archive.md", "fixpass1-library-the-archive-spec", SPEC_PAIRS)

text = read("COORDINATION.md")
LINE = "- library-the-archive fix pass 1 (audit pass 1): atlas luma floor 40 (Door_Lantern tile min 26.2 -> >=40), same-path guard before atlas copy, ink growth cap 0.045 m and top clamp 7.030 m, Bush_Rear moved out of Body/Foundation (x 6.9..7.9, z 5.2..6.0), AC_Unit moved out to the rear (z 5.2..6.0), Pediment moved forward off Body (z -5.2..-4.2), door leaves/transom/lantern flush on z -4.2, Ramp_Slab/Ramp_Rail/Ramp_Post_1/2 moved +0.2 m off Foundation, README/spec/manifest updated; skipped UV fit remap (Ground_Slab side faces), ink inward fold, Ramp_Post-in-Ramp_Slab, evidence pack (branch model/library-the-archive)."
if "fixpass1-library-the-archive-coord" not in text:
    text = text.rstrip("\r\n") + crlf("\n" + LINE + " <!-- fixpass1-library-the-archive-coord -->\n", text)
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
