"""Fix pass 3 for sports-complex-the-diamond (branch model/sports-complex-the-diamond).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/sports-complex-the-diamond/apply3.py

1. Replaces part-extent box UVs with a per-face fit: every face is projected
   by its dominant normal, measured by its own world extents, and mapped into
   its painted tile with ONE scale factor (uniform mm/px in u and v) centred
   in the tile, clamped to the tile. Anisotropy becomes ~1x on every planar
   face instead of 200-316x.
2. Moves Outfield_Post_1..4 from z 19.5 to z 19.66 (z 19.56..19.76) so they
   sit on the rear face of Outfield_Fence_Main (z 19.44..19.56) with no
   overlap (was 0.0624 m3 each).
3. Moves Bleacher_Post_1..4 from x +-5.90 to x +-6.07 (x 6.00..6.14) so
   they sit outside the step blocks (x +-6.00) and clear of Bleacher_Step_4
   (was 0.0196 m3 total).
Layout gen_prism uses pos for the horizontal axes, so the meshes move with
the layout and the build AABB check matches. Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "sports-complex-the-diamond", "build",
                        "build_sports_complex_the_diamond.py")
LAYOUT_PY = os.path.join("models", "sports-complex-the-diamond", "build", "layout.py")
UV_MARKER = "# fixpass3-sports-complex-the-diamond-per-face-uv"
GEO_MARKER = "# fixpass3-sports-complex-the-diamond-clear-posts"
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
        # per-face UV: world face extents into the tile at one uniform mm/px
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
elif OLD_UV.replace("\n", "\r\n") in text or OLD_UV in text:
    text = text.replace(crlf(OLD_UV, text), crlf(NEW_UV, text), 1)
    text = add_marker(text, UV_MARKER)
    write(BUILD_PY, text)
    print("patched:", BUILD_PY)
    CHANGED.append(BUILD_PY)
else:
    raise SystemExit("ERROR: UV anchor not found in %s" % BUILD_PY)

LAYOUT_PAIRS = [
    ('    ("Bleacher_Post_1", "Paint", (0.14, 2.7, 0.14), (-5.9, 1.95, -12.7), "#56606A", 40, "prism",\n',
     '    ("Bleacher_Post_1", "Paint", (0.14, 2.7, 0.14), (-6.07, 1.95, -12.7), "#56606A", 40, "prism",\n'),
    ('    ("Bleacher_Post_2", "Paint", (0.14, 2.7, 0.14), (5.9, 1.95, -12.7), "#56606A", 40, "prism",\n',
     '    ("Bleacher_Post_2", "Paint", (0.14, 2.7, 0.14), (6.07, 1.95, -12.7), "#56606A", 40, "prism",\n'),
    ('    ("Bleacher_Post_3", "Paint", (0.14, 2.7, 0.14), (-5.9, 1.95, -15.7), "#56606A", 40, "prism",\n',
     '    ("Bleacher_Post_3", "Paint", (0.14, 2.7, 0.14), (-6.07, 1.95, -15.7), "#56606A", 40, "prism",\n'),
    ('    ("Bleacher_Post_4", "Paint", (0.14, 2.7, 0.14), (5.9, 1.95, -15.7), "#56606A", 40, "prism",\n',
     '    ("Bleacher_Post_4", "Paint", (0.14, 2.7, 0.14), (6.07, 1.95, -15.7), "#56606A", 40, "prism",\n'),
    ('    ("Outfield_Post_1", "Paint", (0.2, 2.9, 0.2), (-18.9, 1.65, 19.5), "#56606A", 44, "prism",\n',
     '    ("Outfield_Post_1", "Paint", (0.2, 2.9, 0.2), (-18.9, 1.65, 19.66), "#56606A", 44, "prism",\n'),
    ('    ("Outfield_Post_2", "Paint", (0.2, 2.9, 0.2), (-9.5, 1.65, 19.5), "#56606A", 44, "prism",\n',
     '    ("Outfield_Post_2", "Paint", (0.2, 2.9, 0.2), (-9.5, 1.65, 19.66), "#56606A", 44, "prism",\n'),
    ('    ("Outfield_Post_3", "Paint", (0.2, 2.9, 0.2), (9.5, 1.65, 19.5), "#56606A", 44, "prism",\n',
     '    ("Outfield_Post_3", "Paint", (0.2, 2.9, 0.2), (9.5, 1.65, 19.66), "#56606A", 44, "prism",\n'),
    ('    ("Outfield_Post_4", "Paint", (0.2, 2.9, 0.2), (18.9, 1.65, 19.5), "#56606A", 44, "prism",\n',
     '    ("Outfield_Post_4", "Paint", (0.2, 2.9, 0.2), (18.9, 1.65, 19.66), "#56606A", 44, "prism",\n'),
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
