"""Fix pass 2 for farm-the-orchard (branch model/farm-the-orchard).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/farm-the-orchard/apply2.py

1. Remaps UVs per face from face extents into the tile with equal px/m on
   both axes (fixes UV anisotropy up to 80.1x on ground slab/fence/ladder).
2. Moves the whole tractor 0.5 m toward -Z (Tractor_Body rings shifted with
   its pos, wheels and seat pos shifted) so it is clear of Barn_Body
   (front z -1.5; tractor now ends at z -1.55; was 0.456 m3 overlap).
3. Moves Shed_Post_L/R from z -4.35 to z -4.47 (z -4.54..-4.40) so they
   stand in front of Shed_Body front face z -4.40 instead of buried inside.
Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "farm-the-orchard", "build",
                        "build_farm_the_orchard.py")
LAYOUT_PY = os.path.join("models", "farm-the-orchard", "build", "layout.py")
UV_MARKER = "# fixpass2-farm-the-orchard-per-face-uv"
GEO_MARKER = "# fixpass2-farm-the-orchard-move-tractor-posts"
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
    ('R_TBODY = alt(-3.7, -1.1, 29, 0.02)\n',
     'R_TBODY = alt(-4.2, -1.6, 29, 0.02)\n'),
    ('    ("Tractor_Body", "Paint", (1.4, 0.9, 2.6), (1.4, 1.25, -2.4), "#C97A3F", 230, "prism",\n',
     '    ("Tractor_Body", "Paint", (1.4, 0.9, 2.6), (1.4, 1.25, -2.9), "#C97A3F", 230, "prism",\n'),
    ('    ("Tractor_Wheel_RL", "Paint", (0.34, 1.1, 1.1), (0.62, 0.85, -1.6), "#2B2A28", 90, "prism",\n',
     '    ("Tractor_Wheel_RL", "Paint", (0.34, 1.1, 1.1), (0.62, 0.85, -2.1), "#2B2A28", 90, "prism",\n'),
    ('    ("Tractor_Wheel_RR", "Paint", (0.34, 1.1, 1.1), (2.18, 0.85, -1.6), "#2B2A28", 90, "prism",\n',
     '    ("Tractor_Wheel_RR", "Paint", (0.34, 1.1, 1.1), (2.18, 0.85, -2.1), "#2B2A28", 90, "prism",\n'),
    ('    ("Tractor_Wheel_FL", "Paint", (0.26, 0.8, 0.8), (0.72, 0.7, -3.2), "#2B2A28", 70, "prism",\n',
     '    ("Tractor_Wheel_FL", "Paint", (0.26, 0.8, 0.8), (0.72, 0.7, -3.7), "#2B2A28", 70, "prism",\n'),
    ('    ("Tractor_Wheel_FR", "Paint", (0.26, 0.8, 0.8), (2.08, 0.7, -3.2), "#2B2A28", 70, "prism",\n',
     '    ("Tractor_Wheel_FR", "Paint", (0.26, 0.8, 0.8), (2.08, 0.7, -3.7), "#2B2A28", 70, "prism",\n'),
    ('    ("Tractor_Seat", "Paint", (0.6, 0.5, 0.6), (1.4, 1.95, -1.9), "#43332A", 70, "prism",\n',
     '    ("Tractor_Seat", "Paint", (0.6, 0.5, 0.6), (1.4, 1.95, -2.4), "#43332A", 70, "prism",\n'),
    ('    ("Shed_Post_L", "Paint", (0.14, 2.6, 0.14), (5.7, 1.6, -4.35), "#6A5040", 40, "prism",\n',
     '    ("Shed_Post_L", "Paint", (0.14, 2.6, 0.14), (5.7, 1.6, -4.47), "#6A5040", 40, "prism",\n'),
    ('    ("Shed_Post_R", "Paint", (0.14, 2.6, 0.14), (10.3, 1.6, -4.35), "#6A5040", 40, "prism",\n',
     '    ("Shed_Post_R", "Paint", (0.14, 2.6, 0.14), (10.3, 1.6, -4.47), "#6A5040", 40, "prism",\n'),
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
