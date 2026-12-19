"""Pure-Python geometry for the pickup rebuild (spec coords, front = -Z)."""
import math


def centroid(pts):
    n = float(len(pts))
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def profile_pts(prof, hx, hy, c, inset):
    hx = hx - inset
    hy = hy - inset
    if hx <= 1e-6 or hy <= 1e-6:
        raise RuntimeError("profile collapsed %s inset %.4f" % (prof, inset))
    if prof == "rect":
        return [(hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
    if prof == "oct":
        cc = min(c, 0.45 * min(hx, hy))
        return [(hx - cc, -hy), (hx, -hy + cc), (hx, hy - cc), (hx - cc, hy),
                (-hx + cc, hy), (-hx, hy - cc), (-hx, -hy + cc), (-hx + cc, -hy)]
    if prof == "hex_top":
        cc = min(c, 0.45 * min(hx, hy))
        return [(hx, -hy), (hx, hy - cc), (hx - cc, hy), (-hx + cc, hy), (-hx, hy - cc), (-hx, -hy)]
    if prof == "rrect12":
        cc = min(c, 0.45 * min(hx, hy))
        k = 0.3 * cc
        return [(hx - cc, -hy), (hx - k, -hy + k), (hx, -hy + cc),
                (hx, hy - cc), (hx - k, hy - k), (hx - cc, hy),
                (-hx + cc, hy), (-hx + k, hy - k), (-hx, hy - cc),
                (-hx, -hy + cc), (-hx + k, -hy + k), (-hx + cc, -hy)]
    if prof == "hex":
        return [(hx, 0.0), (hx * 0.5, hy), (-hx * 0.5, hy), (-hx, 0.0), (-hx * 0.5, -hy), (hx * 0.5, -hy)]
    raise ValueError(prof)


def gen_prism(p, pos, size):
    axis = p["axis"]
    prof = p["prof"]
    c = p.get("c", 0.0)
    rings = p["rings"]
    cap = p["cap"]
    cx, cy, cz = pos
    sx, sy, sz = size
    if axis == "z":
        hx, hy = sx * 0.5, sy * 0.5
    elif axis == "x":
        hx, hy = sy * 0.5, sz * 0.5
    else:
        hx, hy = sx * 0.5, sz * 0.5
    verts = []
    n = 0
    for t, ins in rings:
        pts = profile_pts(prof, hx, hy, c, ins)
        n = len(pts)
        for (u, v) in pts:
            if axis == "z":
                verts.append((cx + u, cy + v, t))
            elif axis == "x":
                verts.append((t, cy + u, cz + v))
            else:
                verts.append((cx + u, t, cz + v))
    k = len(rings)
    faces = []
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            a, b = i * n + j, i * n + j1
            c2, d2 = (i + 1) * n + j1, (i + 1) * n + j
            if axis == "y":
                faces.append((a, d2, c2, b))
            else:
                faces.append((a, b, c2, d2))
    last = (k - 1) * n
    if cap == "fan":
        i0 = len(verts)
        verts.append(centroid(verts[0:n]))
        i1 = len(verts)
        verts.append(centroid(verts[last:last + n]))
        for j in range(n):
            j1 = (j + 1) % n
            if axis == "y":
                faces.append((i0, j, j1))
                faces.append((i1, last + j1, last + j))
            else:
                faces.append((i0, j1, j))
                faces.append((i1, last + j, last + j1))
    else:
        if axis == "y":
            faces.append(tuple(range(n)))
            faces.append(tuple(range(last + n - 1, last - 1, -1)))
        else:
            faces.append(tuple(range(n - 1, -1, -1)))
            faces.append(tuple(range(last, last + n)))
    return verts, faces


def gen_rake(p, pos, size):
    """Sloped slab in the y-z plane, extruded along x; front z rakes back with y."""
    cx, cy, cz = pos
    sx, sy, sz = size
    y0, y1 = p["y0"], p["y1"]
    zb, zt = p["zf_bottom"], p["zf_top"]
    th = p["thick"]
    hx = sx * 0.5
    verts = [
        (cx - hx, y0, zb), (cx + hx, y0, zb),
        (cx + hx, y1, zt), (cx - hx, y1, zt),
        (cx - hx, y0, zb + th), (cx + hx, y0, zb + th),
        (cx + hx, y1, zt + th), (cx - hx, y1, zt + th),
    ]
    faces = [
        (0, 1, 2, 3), (4, 7, 6, 5),
        (0, 4, 5, 1), (3, 2, 6, 7),
        (0, 3, 7, 4), (1, 5, 6, 2),
    ]
    return verts, faces


def gen_pane(p, pos, size):
    """Side glass pane: raked front edge, vertical rear edge, extruded along x.

    y0/y1 + zf_bottom/zf_top define the raked front edge (follows the A-pillar
    back face); zrear is the vertical rear edge. 6 faces x 4-tri fan = 24 tris.
    """
    cx, cy, cz = pos
    hx = size[0] * 0.5
    x0, x1 = cx - hx, cx + hx
    y0, y1 = p["y0"], p["y1"]
    zfb, zft, zr = p["zf_bottom"], p["zf_top"], p["zrear"]
    A0, B0, C0, D0 = (x0, y0, zfb), (x0, y1, zft), (x0, y1, zr), (x0, y0, zr)
    A1, B1, C1, D1 = (x1, y0, zfb), (x1, y1, zft), (x1, y1, zr), (x1, y0, zr)
    verts = [A0, B0, C0, D0, A1, B1, C1, D1]
    quads = [
        (0, 3, 2, 1),      # x0 face (-x)
        (4, 5, 6, 7),      # x1 face (+x)
        (0, 1, 5, 4),      # front face (raked)
        (3, 7, 6, 2),      # rear face (+z)
        (1, 2, 6, 5),      # top face (+y)
        (0, 4, 7, 3),      # bottom face (-y)
    ]
    faces = []
    for q in quads:
        pts = [verts[i] for i in q]
        ci = len(verts)
        verts.append(centroid(pts))
        for k in range(4):
            faces.append((ci, q[k], q[(k + 1) % 4]))
    return verts, faces


def gen_arch(p, pos, size):
    """Wheel arch half-annulus in the y-z plane, extruded along x."""
    cy, cz = p["cy"], p["cz"]
    ro, ri = p["r_o"], p["r_i"]
    n_arc = p["n_arc"]
    x0, x1 = p["x0"], p["x1"]
    outer = []
    inner = []
    for i in range(n_arc):
        th = math.pi * (n_arc - 1 - i) / (n_arc - 1)
        outer.append((cy + ro * math.sin(th), cz + ro * math.cos(th)))
    for i in range(n_arc):
        th = math.pi * i / (n_arc - 1)
        inner.append((cy + ri * math.sin(th), cz + ri * math.cos(th)))
    pts = outer + inner
    n = len(pts)
    verts = []
    for x in (x0, x1):
        for (u, v) in pts:
            verts.append((x, u, v))
    faces = []
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((j, j1, n + j1, n + j))
    i0 = len(verts)
    verts.append(centroid(verts[0:n]))
    i1 = len(verts)
    verts.append(centroid(verts[n:2 * n]))
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((i0, j1, j))
        faces.append((i1, n + j, n + j1))
    return verts, faces


def gen_tyre(p, pos, size):
    seg = p["seg"]
    r_out = p["r_out"]
    r_in = p["r_in"]
    side = p["side"]
    cx, cy, cz = pos
    hw = size[0] * 0.5
    x_out = cx + hw
    x_in = cx - hw
    verts = []
    for i in range(seg):
        ph = 2.0 * math.pi * i / seg
        c, s = math.cos(ph), math.sin(ph)
        verts.append((x_in, cy + r_in * c, cz + r_in * s))
        verts.append((x_in, cy + r_out * c, cz + r_out * s))
        verts.append((x_out, cy + r_out * c, cz + r_out * s))
        verts.append((x_out, cy + r_in * c, cz + r_in * s))
    faces = []
    for i in range(seg):
        i1 = (i + 1) % seg
        A, B, C, D = 4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3
        A1, B1, C1, D1 = 4 * i1, 4 * i1 + 1, 4 * i1 + 2, 4 * i1 + 3
        faces.append((B, B1, C1, C))
        faces.append((D, C, C1, D1))
        faces.append((A, A1, B1, B))
    cD = len(verts)
    verts.append((x_out, cy, cz))
    for i in range(seg):
        i1 = (i + 1) % seg
        faces.append((cD, 4 * i + 3, 4 * i1 + 3))
    if side < 0:
        verts = [(2.0 * cx - x, y, z) for (x, y, z) in verts]
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def gen_rim(p, pos, size):
    n = p["n"]
    r = p["r"]
    cx, cy, cz = pos
    side = p["side"]
    hw = size[0] * 0.5
    x_out = cx + side * hw
    x_in = cx - side * hw
    # (x, radius) rings from the outer face to the inner face
    rings = [
        (x_out, r * 0.76),
        (x_out - side * (hw * 0.5), r),
        (x_out - side * (hw * 1.5), r),
        (x_in, r * 0.90),
    ]
    verts = []
    for (x, rr) in rings:
        for j in range(n):
            ph = 2.0 * math.pi * j / n
            verts.append((x, cy + rr * math.cos(ph), cz + rr * math.sin(ph)))
    faces = []
    k = len(rings)
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((i * n + j, i * n + j1, (i + 1) * n + j1, (i + 1) * n + j))
    c0 = len(verts)
    verts.append((rings[0][0], cy, cz))
    c1 = len(verts)
    verts.append((rings[-1][0], cy, cz))
    last = (k - 1) * n
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((c0, j1, j))
        faces.append((c1, last + j, last + j1))
    if side < 0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def gen_disc_z(p, pos, size):
    """Solid cylinder/disc along z for the rear-mounted spare wheel."""
    seg = p["seg"]
    cx, cy, cz = pos
    rx, ry, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
    verts = []
    for z in (cz - hz, cz + hz):
        for i in range(seg):
            ph = 2.0 * math.pi * i / seg
            verts.append((cx + rx * math.cos(ph), cy + ry * math.sin(ph), z))
    faces = []
    for i in range(seg):
        i1 = (i + 1) % seg
        faces.append((i, i1, seg + i1, seg + i))
    c0 = len(verts)
    verts.append((cx, cy, cz - hz))
    c1 = len(verts)
    verts.append((cx, cy, cz + hz))
    for i in range(seg):
        i1 = (i + 1) % seg
        faces.append((c0, i1, i))
        faces.append((c1, seg + i, seg + i1))
    return verts, faces


def build_geom(p):
    kind = p[6]
    pos, size = p[3], p[2]
    if kind == "prism":
        return gen_prism(p[7], pos, size)
    if kind == "arch":
        return gen_arch(p[7], pos, size)
    if kind == "rake":
        return gen_rake(p[7], pos, size)
    if kind == "pane":
        return gen_pane(p[7], pos, size)
    if kind == "tyre":
        return gen_tyre(p[7], pos, size)
    if kind == "rim":
        return gen_rim(p[7], pos, size)
    if kind == "spare":
        return gen_disc_z(p[7], pos, size)
    raise RuntimeError("unknown kind " + kind)


def signed_volume(verts, faces):
    vol = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b = verts[f[i]]
            c = verts[f[i + 1]]
            vol += (a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return vol


def to_bl(v):
    """spec (x, y up, z front=-Z) -> Blender (x, -z, y)."""
    return (v[0], -v[2], v[1])


def tri_count(verts, faces):
    return sum(len(f) - 2 for f in faces)
