"""Pure-Python geometry for the sedan rebuild (spec coords, front = -Z)."""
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
    """Sloped slab in the y-z plane, extruded along x; front z rakes back with y.
    Optional xlo_b/xhi_b/xlo_t/xhi_t lean the slab inward (cabin tumblehome)."""
    cx, cy, cz = pos
    sx, sy, sz = size
    y0, y1 = p["y0"], p["y1"]
    zb, zt = p["zf_bottom"], p["zf_top"]
    th = p["thick"]
    if "xlo_b" in p:
        x0b, x1b = p["xlo_b"], p["xhi_b"]
        x0t, x1t = p["xlo_t"], p["xhi_t"]
    else:
        hx = sx * 0.5
        x0b = x0t = cx - hx
        x1b = x1t = cx + hx
    verts = [
        (x0b, y0, zb), (x1b, y0, zb),
        (x1t, y1, zt), (x0t, y1, zt),
        (x0b, y0, zb + th), (x1b, y0, zb + th),
        (x1t, y1, zt + th), (x0t, y1, zt + th),
    ]
    faces = [
        (0, 1, 2, 3), (4, 7, 6, 5),
        (0, 4, 5, 1), (3, 2, 6, 7),
        (0, 3, 7, 4), (1, 5, 6, 2),
    ]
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
    # annulus end caps only (no fan across the wheel opening)
    k = n_arc
    for i in range(k - 1):
        o0, o1 = i, i + 1
        i0, i1 = k + (k - 2 - i), k + (k - 1 - i)
        faces.append((o0, i1, i0, o1))
        faces.append((n + o0, n + o1, n + i0, n + i1))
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


def gen_slantx(p, pos, size):
    """Side-window slab in the x plane; front and rear edges can rake with y.
    Outer face can lean in from bottom (x0/x1) to top (x0t/x1t), tumblehome."""
    x0, x1 = p["x0"], p["x1"]
    x0t, x1t = p.get("x0t", x0), p.get("x1t", x1)
    y0, y1 = p["y0"], p["y1"]
    zfb, zft = p["zfb"], p["zft"]
    zr = p.get("z_rear")
    zrb = p.get("zrb", zr)
    zrt = p.get("zrt", zr)
    verts = [(x0, y0, zfb), (x0t, y1, zft), (x0t, y1, zrt), (x0, y0, zrb),
             (x1, y0, zfb), (x1t, y1, zft), (x1t, y1, zrt), (x1, y0, zrb)]
    faces = [
        (3, 2, 1, 0), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    return verts, faces


def _area2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def earclip(poly):
    """Triangulate a simple CCW polygon in the (z, y) plane (ear clipping)."""
    n = len(poly)
    idx = list(range(n))
    tris = []
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        m = len(idx)
        found = False
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if _area2(a, b, c) <= 1e-12:
                continue
            ok = True
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                q = poly[j]
                d1 = _area2(a, b, q)
                d2 = _area2(b, c, q)
                d3 = _area2(c, a, q)
                if d1 >= -1e-12 and d2 >= -1e-12 and d3 >= -1e-12:
                    ok = False
                    break
            if ok:
                tris.append((i0, i1, i2))
                idx.pop(k)
                found = True
                break
        if not found:
            raise RuntimeError("earclip failed")
    tris.append(tuple(idx))
    return tris


def gen_sidebody(p, pos, size):
    """Body slab: 2D silhouette in (z, y) with round wheel-arch cutouts, extruded along x."""
    cx = pos[0]
    hx = size[0] * 0.5
    y0, y1 = p["y0"], p["y1"]
    z0, z1 = p["z0"], p["z1"]
    n_arc = p["n_arc"]
    poly = [(z0, y0)]
    for (cz, cy, r) in sorted(p["arches"]):
        beta = math.asin(max(-1.0, min(1.0, (cy - y0) / r)))
        u_left = math.pi + beta
        u_right = -beta
        for i in range(n_arc):
            u = u_left + (u_right - u_left) * i / (n_arc - 1)
            poly.append((cz + r * math.cos(u), cy + r * math.sin(u)))
    poly.extend([(z1, y0), (z1, y1), (z0, y1)])
    tris = earclip(poly)
    m = len(poly)
    verts = [(cx - hx, y, z) for (z, y) in poly] + [(cx + hx, y, z) for (z, y) in poly]
    faces = []
    for (i, j, k) in tris:
        faces.append((i, j, k))
        faces.append((m + i, m + k, m + j))
    for i in range(m):
        j = (i + 1) % m
        faces.append((i, m + i, m + j, j))
    return verts, faces


def build_geom(p):
    kind = p[6]
    pos, size = p[3], p[2]
    if kind == "prism":
        return gen_prism(p[7], pos, size)
    if kind == "slantx":
        return gen_slantx(p[7], pos, size)
    if kind == "sidebody":
        return gen_sidebody(p[7], pos, size)
    if kind == "arch":
        return gen_arch(p[7], pos, size)
    if kind == "rake":
        return gen_rake(p[7], pos, size)
    if kind == "tyre":
        return gen_tyre(p[7], pos, size)
    if kind == "rim":
        return gen_rim(p[7], pos, size)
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
