"""Fix pass 2 for school-gym-the-gym (branch model/school-gym-the-gym).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/school-gym-the-gym/apply2.py

1. Reverts the pass-1 "UV aspect-fit per face" block in assign_uv and
   restores the original box-UV code.
2. Moves Back_Door in layout.py from z 9.43 to z 9.68 (z 9.60..9.76) so it
   sits in front of the Foundation back plane (z 9.60) instead of burying
   its lower 0.5 m in the Foundation; its bottom y 0.15 stays on the
   Ground_Slab top. gen_prism uses pos z via _zoff, so the mesh moves with
   it and the build AABB check matches. Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "school-gym-the-gym", "build",
                        "build_school_gym_the_gym.py")
LAYOUT_PY = os.path.join("models", "school-gym-the-gym", "build", "layout.py")
UV_MARKER = "# fixpass2-school-gym-the-gym-revert-uv"
DOOR_MARKER = "# fixpass2-school-gym-the-gym-back-door"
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
NEW_UV = '''    for poly in me.polygons:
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
if UV_MARKER in text:
    print("skip (already fixed):", BUILD_PY)
elif OLD_UV.replace("\n", "\r\n") in text or OLD_UV in text:
    text = text.replace(crlf(OLD_UV, text), crlf(NEW_UV, text), 1)
    text = add_marker(text, UV_MARKER)
    write(BUILD_PY, text)
    print("patched:", BUILD_PY)
    CHANGED.append(BUILD_PY)
else:
    raise SystemExit("ERROR: aspect-fit UV anchor not found in %s" % BUILD_PY)

OLD_DOOR = '    ("Back_Door", "Paint", (1.1, 2.75, 0.16), (2.2, 1.525, 9.43), "#4E5434", 100, "prism",\n'
NEW_DOOR = '    ("Back_Door", "Paint", (1.1, 2.75, 0.16), (2.2, 1.525, 9.68), "#4E5434", 100, "prism",\n'
text = read(LAYOUT_PY)
if DOOR_MARKER in text:
    print("skip (already fixed):", LAYOUT_PY)
elif OLD_DOOR.replace("\n", "\r\n") in text or OLD_DOOR in text:
    text = text.replace(crlf(OLD_DOOR, text), crlf(NEW_DOOR, text), 1)
    text = add_marker(text, DOOR_MARKER)
    write(LAYOUT_PY, text)
    print("patched:", LAYOUT_PY)
    CHANGED.append(LAYOUT_PY)
else:
    raise SystemExit("ERROR: Back_Door anchor not found in %s" % LAYOUT_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
