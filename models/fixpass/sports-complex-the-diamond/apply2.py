"""Fix pass 2 for sports-complex-the-diamond (branch model/sports-complex-the-diamond).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/sports-complex-the-diamond/apply2.py

Reverts the pass-1 "UV aspect-fit per face" block in assign_uv and restores
the original box-UV code (the aspect-fit multiplied part-extent box UVs by
face width/max and made UV anisotropy worse). Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "sports-complex-the-diamond", "build",
                        "build_sports_complex_the_diamond.py")
MARKER = "# fixpass2-sports-complex-the-diamond-revert-uv"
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
NEW = '''    for poly in me.polygons:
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

text = read(BUILD_PY)
if MARKER in text:
    print("skip (already fixed):", BUILD_PY)
elif OLD.replace("\n", "\r\n") in text or OLD in text:
    text = text.replace(crlf(OLD, text), crlf(NEW, text), 1)
    # keep the original box-UV block exactly once and drop the pass-1 helper lines
    if text.startswith('"""'):
        text = text.replace('"""', '"""' + MARKER + "\n", 1)
    else:
        text = MARKER + "\n" + text
    write(BUILD_PY, text)
    print("patched:", BUILD_PY)
    CHANGED.append(BUILD_PY)
else:
    raise SystemExit("ERROR: aspect-fit UV anchor not found in %s" % BUILD_PY)

if CHANGED:
    print("reverted aspect-fit UV to original box-UV assignment")
print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
