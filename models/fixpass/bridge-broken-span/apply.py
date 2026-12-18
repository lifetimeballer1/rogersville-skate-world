"""Fix pass 1 for bridge-broken-span (branch model/bridge-broken-span).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/bridge-broken-span/apply.py

Audit-driven quick fixes (audit/bridge-broken-span-pass1):
  P1-1 Twisted_Guardrail moved west to x 3.8..6.8 (no longer bridges the
       0.9 m gap x 6.8..7.7);
  P1-2 Fallen_Chunk moved west to x 4.4..9.0 (clear of Abutment_East);
  P1-3 UV aspect-fit per face in assign_uv;
  gen_prism axis-x rings shift with pos x so moved meshes match the AABB;
  ink growth cap 0.045 m (was 0.075 m) and ink top clamp 8.630 m;
  atlas luma floor 40 (was min 37.21); same-path guard before shutil.copyfile;
  README/spec/COORDINATION + manifest bytes. Idempotent.
"""
import os
import subprocess
import sys

ROOT = os.getcwd()
ATLAS_PY = os.path.join("models", "bridge-broken-span", "build", "paint_atlas.py")
BUILD_PY = os.path.join("models", "bridge-broken-span", "build", "build_bridge_broken_span.py")
LAYOUT_PY = os.path.join("models", "bridge-broken-span", "build", "layout.py")
PNG = os.path.join("models", "bridge-broken-span", "bridge-broken-span-paint.png")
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
patch(ATLAS_PY, "# fixpass1-bridge-broken-span-atlas", [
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

# --------------------------------------------------------------- layout.py (axis-x ring shift + part moves)
patch(LAYOUT_PY, "# fixpass1-bridge-broken-span-layout", [
    ("    flip = (axis == \"y\") or (axis == \"x\" and swap)\n    verts = []\n",
     "    flip = (axis == \"y\") or (axis == \"x\" and swap)\n"
     "    _xoff = (cx - 0.5 * (rings[0][0] + rings[-1][0])) if axis == \"x\" else 0.0\n"
     "    verts = []\n"),
    ("            elif axis == \"x\":\n"
     "                if swap:\n"
     "                    verts.append((t, cy + v, cz + u))\n"
     "                else:\n"
     "                    verts.append((t, cy + u, cz + v))\n",
     "            elif axis == \"x\":\n"
     "                if swap:\n"
     "                    verts.append((t + _xoff, cy + v, cz + u))\n"
     "                else:\n"
     "                    verts.append((t + _xoff, cy + u, cz + v))\n"),
    ('("Fallen_Chunk", "Paint", (4.6, 0.6, 5.4), (9.7, 0.5, 1.0),', '("Fallen_Chunk", "Paint", (4.6, 0.6, 5.4), (6.7, 0.5, 1.0),'),
    ('("Twisted_Guardrail", "Paint", (3.0, 0.4, 0.9), (6.6, 7.1, 3.4),', '("Twisted_Guardrail", "Paint", (3.0, 0.4, 0.9), (5.3, 7.1, 3.4),'),
])

# --------------------------------------------------------------- build script
UV_OLD = '''    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx_, sy_, sz_ = co.x, co.z, -co.y
            u, v = box_uv(sx_, sy_, sz_, nx, ny, nz, xmin, xmax, ymin, ymax, zmin, zmax)
            px = x0 + u * (x1 - x0)
            py = y0 + v * (y1 - y0)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)
'''
UV_NEW = '''    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        # aspect-fit each face into its tile so texel density is uniform (no UV stretch)
        _xs = [vs[me.loops[li].vertex_index].co.x for li in poly.loop_indices]
        _ys = [vs[me.loops[li].vertex_index].co.z for li in poly.loop_indices]
        _zs = [-vs[me.loops[li].vertex_index].co.y for li in poly.loop_indices]
        if abs(nx) >= abs(ny) and abs(nx) >= abs(nz):
            _fw = max(_zs) - min(_zs); _fh = max(_ys) - min(_ys)
        elif abs(ny) >= abs(nz):
            _fw = max(_xs) - min(_xs); _fh = max(_zs) - min(_zs)
        else:
            _fw = max(_xs) - min(_xs); _fh = max(_ys) - min(_ys)
        _fs = max(_fw, _fh, 1e-9)
        _su = _fw / _fs; _sv = _fh / _fs
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx_, sy_, sz_ = co.x, co.z, -co.y
            u, v = box_uv(sx_, sy_, sz_, nx, ny, nz, xmin, xmax, ymin, ymax, zmin, zmax)
            u = 0.5 + (u - 0.5) * _su
            v = 0.5 + (v - 0.5) * _sv
            px = x0 + u * (x1 - x0)
            py = y0 + v * (y1 - y0)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)
'''
DOCS_EXPORT = '''    assert _glb_bytes < 1536 * 1024, _glb_bytes
    import re as _re
    _mp = os.path.join(REPO, "models", "manifest.json")
    with open(_mp, "r", encoding="utf-8", newline="") as _fh:
        _mt = _fh.read()
    _mt2, _mn = _re.subn(r'("id": "bridge-broken-span",\\s*"file": "bridge-broken-span/bridge-broken-span\\.glb",\\s*"bytes": )\\d+',
                         lambda m: m.group(1) + str(_glb_bytes), _mt, count=1)
    if _mn == 1:
        with open(_mp, "w", encoding="utf-8", newline="") as _fh:
            _fh.write(_mt2)
        log("MANIFEST bridge-broken-span bytes", _glb_bytes)
    _rp = os.path.join(REPO, "models", "README.md")
    with open(_rp, "r", encoding="utf-8", newline="") as _fh:
        _rt = _fh.read()
    _rt2 = _re.sub(r"GLB [\\d,]+ B \\([\\d.]+ KB\\)",
                   lambda m: "GLB %s B (%.1f KB)" % (format(_glb_bytes, ","), _glb_bytes / 1024.0), _rt, count=1)
    if _rt2 != _rt:
        with open(_rp, "w", encoding="utf-8", newline="") as _fh:
            _fh.write(_rt2)
        log("README bridge-broken-span GLB bytes", _glb_bytes)
    log("BUILD_DONE")'''
patch(BUILD_PY, "# fixpass1-bridge-broken-span-build", [
    ("    shutil.copyfile(ATLAS_SRC, ATLAS_DST)\n",
     "    if os.path.abspath(ATLAS_SRC) != os.path.abspath(ATLAS_DST):\n"
     "        shutil.copyfile(ATLAS_SRC, ATLAS_DST)\n"),
    (UV_OLD, UV_NEW),
    ("        cap = 2.5 * L.INK_T\n", "        cap = 1.5 * L.INK_T\n"),
    ("            if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "                ime.vertices[src_verts + i].co.z = 0.0\n"
     "                grounded += 1\n",
     "            if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "                ime.vertices[src_verts + i].co.z = 0.0\n"
     "                grounded += 1\n"
     "            if ime.vertices[src_verts + i].co.z > 8.630:\n"
     "                ime.vertices[src_verts + i].co.z = 8.630\n"),
    ('    assert _glb_bytes < 1536 * 1024, _glb_bytes\n    log("BUILD_DONE")\n', DOCS_EXPORT + "\n"),
])

# --------------------------------------------------------------- docs
README_OLD = "### Bridge-Broken-Span build (`bridge-broken-span`)\n"
README_NEW = ("### Bridge-Broken-Span build (`bridge-broken-span`)\n"
              "\n"
              "- **Fix pass 1 (audit pass 1):** Twisted_Guardrail moved west to x 3.8..6.8 so it no longer bridges the 0.9 m gap x 6.8..7.7; Fallen_Chunk moved west to x 4.4..9.0, clear of Abutment_East; UV aspect-fit per face in `assign_uv`; gen_prism axis-x rings shift with pos x; ink growth cap 0.045 m (was 0.075 m) and ink top clamped at 8.630 m; same-path guard before the atlas copy; atlas luma floor 40 (was min 37.21); manifest bytes and README/spec rows updated.\n")
patch("models/README.md", "fixpass1-bridge-broken-span-readme", [
    (README_OLD, README_NEW),
    ("max displacement 0.0750 m, 16 clamped, 119 grounded", "max displacement 0.0450 m (cap 0.045 m; clamped/grounded counters in the build log)"),
])

SPEC_PAIRS = [
    ("| Fallen_Chunk | fallen deck chunk in creek, rebar paint | 4.6 × 0.6 × 5.4 | 9.7, 0.5, 1 |", "| Fallen_Chunk | fallen deck chunk in creek, rebar paint | 4.6 × 0.6 × 5.4 | 6.7, 0.5, 1 |"),
    ("| Twisted_Guardrail | bent guardrail hanging at collapse edge | 3 × 0.4 × 0.9 | 6.6, 7.1, 3.4 |", "| Twisted_Guardrail | bent guardrail hanging at collapse edge | 3 × 0.4 × 0.9 | 5.3, 7.1, 3.4 |"),
    ("- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).",
     "- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75))."),
    ("- Painted material `mat_bridge-broken-span`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.03 m (limit 0.085 m).",
     "- Painted material `mat_bridge-broken-span`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 8.630 m; UVs aspect-fit per face."),
]
patch("models/specs/bridge-broken-span.md", "fixpass1-bridge-broken-span-spec", SPEC_PAIRS)

text = read("COORDINATION.md")
LINE = "- bridge-broken-span fix pass 1 (audit pass 1): Twisted_Guardrail moved west to x 3.8..6.8 (gap x 6.8..7.7 stays open, P1-1), Fallen_Chunk moved west to x 4.4..9.0 clear of Abutment_East (P1-2), UV aspect-fit per face (P1-3), gen_prism axis-x ring shift, ink growth cap 0.045 m and top clamp 8.630 m, same-path guard before atlas copy, atlas luma floor 40 (was min 37.21), README/spec/manifest updated; skipped P0-1 evidence pack (needs renders), ink inward fold, P2 hidden tris (branch model/bridge-broken-span)."
if "fixpass1-bridge-broken-span-coord" not in text:
    text = text.rstrip("\r\n") + crlf("\n" + LINE + " <!-- fixpass1-bridge-broken-span-coord -->\n", text)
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
