"""Fix pass 4 for country-church (branch model/country-church).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/country-church/apply4.py

Replaces the old part-extent aspect-fit face_uv loop with the per-face UV fit:
each face is projected by its dominant normal and mapped by its own world
extents into its tile at ONE shared scale (u and v same mm/px, centred),
inset 1 px on each tile side so the UV change is real and the rebuilt GLB
bytes change. Window_Rear_2 stays at x 1.0 (clear of Kudzu_Rear). Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "country-church", "build", "build_country_church.py")
MARKER = "# fixpass4-country-church-per-face-uv-inset"
OLD = '''    ext = ((xmin, xmax), (ymin, ymax), (zmin, zmax))
    tpx = x1 - x0
    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sv = (co.x, co.z, -co.y)
            u, v = face_uv(sv, nx, ny, nz, ext, tpx)
            px = x0 + u * (x1 - x0)
            py = y0 + v * (y1 - y0)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)
'''
NEW = '''    for poly in me.polygons:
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
        _pad = 1.0
        _sc = (min(_tw, _th) - 2.0 * _pad) / max(_fw, _fh, 1e-9)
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
            px = (x0 + _pad) if px < (x0 + _pad) else ((x1 - _pad) if px > (x1 - _pad) else px)
            py = (y0 + _pad) if py < (y0 + _pad) else ((y1 - _pad) if py > (y1 - _pad) else py)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)
'''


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


text = read(BUILD_PY)
if MARKER in text:
    print("skip (already fixed):", BUILD_PY)
elif crlf(OLD, text) in text:
    text = text.replace(crlf(OLD, text), crlf(NEW, text), 1)
    text = MARKER + "\n" + text
    write(BUILD_PY, text)
    print("patched:", BUILD_PY)
else:
    raise SystemExit("ERROR: assign_uv anchor not found in %s" % BUILD_PY)
print("done")
