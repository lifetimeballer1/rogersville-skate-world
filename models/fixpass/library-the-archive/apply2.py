"""Fix pass 2 for library-the-archive (branch model/library-the-archive).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/library-the-archive/apply2.py

1. Remaps UVs per face from face extents into the tile with equal px/m on
   both axes (fixes UV anisotropy up to 133.5x on ground slab/ramp/foundation).
2. Moves Landing in layout.py from z -4.55 to z -4.75 (z -5.075..-4.425) so
   it is clear of Foundation (front z -4.40; was 0.120 m3 overlap and shared
   coplanar top face). meshes move with pos z. Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "library-the-archive", "build",
                        "build_library_the_archive.py")
LAYOUT_PY = os.path.join("models", "library-the-archive", "build", "layout.py")
UV_MARKER = "# fixpass2-library-the-archive-per-face-uv"
LAND_MARKER = "# fixpass2-library-the-archive-move-landing"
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
        # face-extent UV: fit each face into its tile with equal px/m on both axes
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

OLD_LAND = '    ("Landing", "Paint", (3.8, 0.18, 0.65), (0.0, 0.53, -4.55), "#B4B2A6", 60, "prism",\n'
NEW_LAND = '    ("Landing", "Paint", (3.8, 0.18, 0.65), (0.0, 0.53, -4.75), "#B4B2A6", 60, "prism",\n'
text = read(LAYOUT_PY)
if LAND_MARKER in text:
    print("skip (already fixed):", LAYOUT_PY)
elif OLD_LAND.replace("\n", "\r\n") in text or OLD_LAND in text:
    text = text.replace(crlf(OLD_LAND, text), crlf(NEW_LAND, text), 1)
    text = add_marker(text, LAND_MARKER)
    write(LAYOUT_PY, text)
    print("patched:", LAYOUT_PY)
    CHANGED.append(LAYOUT_PY)
else:
    raise SystemExit("ERROR: Landing anchor not found in %s" % LAYOUT_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
