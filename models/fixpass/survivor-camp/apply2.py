"""Fix pass 2 for survivor-camp (branch model/survivor-camp).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/survivor-camp/apply2.py

Remaps UVs per face from the face extents into the part tile with equal
pixels per metre on both axes (aspect-true, centred in the tile), so the
box-UV anisotropy (up to 40x on walls/gate/posts) drops to 1x on every
planar face. Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "survivor-camp", "build", "build_survivor_camp.py")
MARKER = "# fixpass2-survivor-camp-per-face-uv"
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


OLD = '''    for poly in me.polygons:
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
NEW = '''    for poly in me.polygons:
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
if MARKER in text:
    print("skip (already fixed):", BUILD_PY)
elif OLD.replace("\n", "\r\n") in text or OLD in text:
    text = text.replace(crlf(OLD, text), crlf(NEW, text), 1)
    if text.startswith('"""'):
        text = text.replace('"""', '"""' + MARKER + "\n", 1)
    else:
        text = MARKER + "\n" + text
    write(BUILD_PY, text)
    print("patched:", BUILD_PY)
    CHANGED.append(BUILD_PY)
else:
    raise SystemExit("ERROR: UV anchor not found in %s" % BUILD_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
