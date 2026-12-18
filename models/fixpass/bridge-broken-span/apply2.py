"""Fix pass 2 for bridge-broken-span (branch model/bridge-broken-span).

Run from the repo worktree root with plain Python 3:
    python models/fixpass/bridge-broken-span/apply2.py

1. Reverts the pass-1 "UV aspect-fit per face" block in assign_uv and
   restores the original box-UV code.
2. Raises Twisted_Guardrail in layout.py so its bottom (y 7.6) sits on the
   Deck top surface (y 7.6) instead of sinking into the deck (was y 6.9..7.3).
   gen_prism uses pos y for the profile axis, so the mesh moves with it and
   the build AABB check matches. Idempotent.
"""
import os

BUILD_PY = os.path.join("models", "bridge-broken-span", "build",
                        "build_bridge_broken_span.py")
LAYOUT_PY = os.path.join("models", "bridge-broken-span", "build", "layout.py")
UV_MARKER = "# fixpass2-bridge-broken-span-revert-uv"
RAIL_MARKER = "# fixpass2-bridge-broken-span-raise-guardrail"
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

# ---------------------------------------------------------------- build script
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

# ---------------------------------------------------------------- layout.py
OLD_RAIL = '    ("Twisted_Guardrail", "Paint", (3.0, 0.4, 0.9), (5.3, 7.1, 3.4), "#A6512A", 150, "prism",\n'
NEW_RAIL = '    ("Twisted_Guardrail", "Paint", (3.0, 0.4, 0.9), (5.3, 7.8, 3.4), "#A6512A", 150, "prism",\n'
text = read(LAYOUT_PY)
if RAIL_MARKER in text:
    print("skip (already fixed):", LAYOUT_PY)
elif OLD_RAIL.replace("\n", "\r\n") in text or OLD_RAIL in text:
    text = text.replace(crlf(OLD_RAIL, text), crlf(NEW_RAIL, text), 1)
    text = add_marker(text, RAIL_MARKER)
    write(LAYOUT_PY, text)
    print("patched:", LAYOUT_PY)
    CHANGED.append(LAYOUT_PY)
else:
    raise SystemExit("ERROR: Twisted_Guardrail anchor not found in %s" % LAYOUT_PY)

print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
