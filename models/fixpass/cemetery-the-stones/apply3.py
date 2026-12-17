"""Fix pass 3 for cemetery-the-stones (branch model/cemetery-the-stones).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/cemetery-the-stones/apply3.py

1. Per-face UV fit: each face is projected by its dominant normal and mapped
   by its own world extents into its tile at ONE shared scale (u and v same
   mm/px, centred, clamped).
2. Moves Bush_Gate from z -10.0 to z -9.70 (z -10.40..-9.00) so it sits
   behind Fence_Front_L (z -10.50..-10.40) with no overlap (was 0.198 m3).
3. Moves the fence posts onto the inner face of their panel so they touch
   without overlapping: Fence_Post_1..4 z -10.45 -> -10.33, Fence_Post_5
   x -13.9 -> -13.78, Fence_Post_6 x 13.9 -> 13.78, Fence_Post_7/8
   z 10.75 -> 10.63 (was 0.0196 m3 each).
Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "cemetery-the-stones", "build",
                        "build_cemetery_the_stones.py")
LAYOUT_PY = os.path.join("models", "cemetery-the-stones", "build", "layout.py")
UV_MARKER = "# fixpass3-cemetery-the-stones-per-face-uv"
GEO_MARKER = "# fixpass3-cemetery-the-stones-clear-overlaps"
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


def add_marker(text, marker):
    if text.startswith('"""'):
        return text.replace('"""', '"""' + marker + "\n", 1)
    return marker + "\n" + text


OLD_UV = '''    for poly in me.polygons:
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
NEW_UV = '''    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        _xs = [vs[me.loops[li].vertex_index].co.x for li in poly.loop_indices]
        _ys = [vs[me.loops[li].vertex_index].co.z for li in poly.loop_indices]
        _zs = [-vs[me.loops[li].vertex_index].co.y for li in poly.loop_indices]
        _xlo = min(_xs); _xhi = max(_xs)
        _ylo = min(_ys); _yhi = max(_ys)
        _zlo = min(_zs); _zhi = max(_zs)
        if abs(nx) >= abs(ny) and abs(nx) >= abs(nz):
            _fw = _zhi - _zlo; _fh = _yhi - _ylo
        elif abs(ny) >= abs(nz):
            _fw = _xhi - _xlo; _fh = _zhi - _zlo
        else:
            _fw = _xhi - _xlo; _fh = _yhi - _ylo
        _tw = x1 - x0; _th = y1 - y0
        _sc = min(_tw, _th) / max(_fw, _fh, 1e-9)
        _ox = x0 + 0.5 * (_tw - _fw * _sc)
        _oy = y0 + 0.5 * (_th - _fh * _sc)
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx_, sy_, sz_ = co.x, co.z, -co.y
            if abs(nx) >= abs(ny) and abs(nx) >= abs(nz):
                _p = sz_ - _zlo; _q = _yhi - sy_
            elif abs(ny) >= abs(nz):
                _p = sx_ - _xlo; _q = sz_ - _zlo
            else:
                _p = sx_ - _xlo; _q = _yhi - sy_
            px = _ox + _p * _sc
            py = _oy + _q * _sc
            px = x0 if px < x0 else (x1 if px > x1 else px)
            py = y0 if py < y0 else (y1 if py > y1 else py)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)
'''

text = read(BUILD_PY)
if UV_MARKER in text:
    print("skip (already fixed):", BUILD_PY)
elif crlf(OLD_UV, text) in text:
    text = text.replace(crlf(OLD_UV, text), crlf(NEW_UV, text), 1)
    text = add_marker(text, UV_MARKER)
    write(BUILD_PY, text)
    print("patched:", BUILD_PY)
    CHANGED.append(BUILD_PY)
else:
    raise SystemExit("ERROR: UV anchor not found in %s" % BUILD_PY)

LAYOUT_PAIRS = [
    ('    ("Fence_Post_1", "Paint", (0.14, 1.7, 0.14), (-12.0, 1.05, -10.45), "#43332A", 40, "prism",\n',
     '    ("Fence_Post_1", "Paint", (0.14, 1.7, 0.14), (-12.0, 1.05, -10.33), "#43332A", 40, "prism",\n'),
    ('    ("Fence_Post_2", "Paint", (0.14, 1.7, 0.14), (-6.5, 1.05, -10.45), "#43332A", 40, "prism",\n',
     '    ("Fence_Post_2", "Paint", (0.14, 1.7, 0.14), (-6.5, 1.05, -10.33), "#43332A", 40, "prism",\n'),
    ('    ("Fence_Post_3", "Paint", (0.14, 1.7, 0.14), (6.5, 1.05, -10.45), "#43332A", 40, "prism",\n',
     '    ("Fence_Post_3", "Paint", (0.14, 1.7, 0.14), (6.5, 1.05, -10.33), "#43332A", 40, "prism",\n'),
    ('    ("Fence_Post_4", "Paint", (0.14, 1.7, 0.14), (12.0, 1.05, -10.45), "#43332A", 40, "prism",\n',
     '    ("Fence_Post_4", "Paint", (0.14, 1.7, 0.14), (12.0, 1.05, -10.33), "#43332A", 40, "prism",\n'),
    ('    ("Fence_Post_5", "Paint", (0.14, 1.7, 0.14), (-13.9, 1.05, -5.0), "#43332A", 40, "prism",\n',
     '    ("Fence_Post_5", "Paint", (0.14, 1.7, 0.14), (-13.78, 1.05, -5.0), "#43332A", 40, "prism",\n'),
    ('    ("Fence_Post_6", "Paint", (0.14, 1.7, 0.14), (13.9, 1.05, 5.0), "#43332A", 40, "prism",\n',
     '    ("Fence_Post_6", "Paint", (0.14, 1.7, 0.14), (13.78, 1.05, 5.0), "#43332A", 40, "prism",\n'),
    ('    ("Fence_Post_7", "Paint", (0.14, 1.7, 0.14), (-9.0, 1.05, 10.75), "#43332A", 40, "prism",\n',
     '    ("Fence_Post_7", "Paint", (0.14, 1.7, 0.14), (-9.0, 1.05, 10.63), "#43332A", 40, "prism",\n'),
    ('    ("Fence_Post_8", "Paint", (0.14, 1.7, 0.14), (9.0, 1.05, 10.75), "#43332A", 40, "prism",\n',
     '    ("Fence_Post_8", "Paint", (0.14, 1.7, 0.14), (9.0, 1.05, 10.63), "#43332A", 40, "prism",\n'),
    ('    ("Bush_Gate", "Paint", (2.2, 0.9, 1.4), (-9.5, 0.65, -10.0), "#5A7830", 160, "prism",\n',
     '    ("Bush_Gate", "Paint", (2.2, 0.9, 1.4), (-9.5, 0.65, -9.7), "#5A7830", 160, "prism",\n'),
]
text = read(LAYOUT_PY)
if GEO_MARKER in text:
    print("skip (already fixed):", LAYOUT_PY)
else:
    for old, new in LAYOUT_PAIRS:
        old = crlf(old, text); new = crlf(new, text)
        n = text.count(old)
        if n != 1:
            raise SystemExit("ERROR: layout anchor count %d in %s: %r" % (n, LAYOUT_PY, old[:70]))
        text = text.replace(old, new, 1)
    text = add_marker(text, GEO_MARKER)
    write(LAYOUT_PY, text)
    print("patched:", LAYOUT_PY)
    CHANGED.append(LAYOUT_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
