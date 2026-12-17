"""Fix pass 2 for storage-units-the-lockers (branch model/storage-units-the-lockers).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/storage-units-the-lockers/apply2.py

1. Remaps UVs per face from face extents into the tile with equal px/m on
   both axes (fixes UV anisotropy up to 112.7x on apron/fascia/fence).
2. Lowers Fence_Panel_1, Fence_Panel_2 and Gate_Leaf in layout.py from
   y 0.96 to y 0.86 so their bottoms (y 0.16) sit on the Ground_Apron top
   (y 0.16) instead of floating 0.10 m. Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "storage-units-the-lockers", "build",
                        "build_storage_units_the_lockers.py")
LAYOUT_PY = os.path.join("models", "storage-units-the-lockers", "build", "layout.py")
UV_MARKER = "# fixpass2-storage-units-the-lockers-per-face-uv"
SEAT_MARKER = "# fixpass2-storage-units-the-lockers-seat-fence"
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

LAYOUT_PAIRS = [
    ('    ("Fence_Panel_1", "Paint", (0.07, 1.4, 2.1), (8.55, 0.96, -2.5), "#8B939C", 110, "prism",\n',
     '    ("Fence_Panel_1", "Paint", (0.07, 1.4, 2.1), (8.55, 0.86, -2.5), "#8B939C", 110, "prism",\n'),
    ('    ("Fence_Panel_2", "Paint", (0.07, 1.4, 2.1), (8.55, 0.96, -0.3), "#8B939C", 110, "prism",\n',
     '    ("Fence_Panel_2", "Paint", (0.07, 1.4, 2.1), (8.55, 0.86, -0.3), "#8B939C", 110, "prism",\n'),
    ('    ("Gate_Leaf", "Paint", (0.07, 1.4, 2.02), (8.55, 0.96, 1.87), "#8B939C", 140, "prism",\n',
     '    ("Gate_Leaf", "Paint", (0.07, 1.4, 2.02), (8.55, 0.86, 1.87), "#8B939C", 140, "prism",\n'),
]
text = read(LAYOUT_PY)
if SEAT_MARKER in text:
    print("skip (already fixed):", LAYOUT_PY)
else:
    for old, new in LAYOUT_PAIRS:
        old = crlf(old, text); new = crlf(new, text)
        n = text.count(old)
        if n != 1:
            raise SystemExit("ERROR: layout anchor count %d in %s: %r" % (n, LAYOUT_PY, old[:70]))
        text = text.replace(old, new, 1)
    text = add_marker(text, SEAT_MARKER)
    write(LAYOUT_PY, text)
    print("patched:", LAYOUT_PY)
    CHANGED.append(LAYOUT_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
