"""Pure-Python geometry for the town bicycle rebuild (spec coords, front = -Z).

Kinds:
  prism  axis-aligned chamfered/box prism (profiles rect/oct/rrect12/hex)
  tube   polyline tube (square/hex/oct cross-section) between 3D points
  ring   circular ring swept about the x axis (tyre, rim): profile = [(dx, r), ...]
  cylx   solid cylinder along x with polygon caps (hub, chainring, cog, BB shell)
  fender arc band about the x axis (mudguard): width, radial thickness, angle range
"""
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


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _mul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    l = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def tube_rings(pts, t, n):
    """Return rings (list of lists of 3D points) and faces for a polyline tube.

    t = width across flats; n = 4, 6 or 8 sides.
    """
    R = (t * 0.5) / math.cos(math.pi / n)
    k = len(pts)
    tangents = []
    for i in range(k):
        if i == 0:
            d = _sub(pts[1], pts[0])
        elif i == k - 1:
            d = _sub(pts[-1], pts[-2])
        else:
            d = _add(_norm(_sub(pts[i], pts[i - 1])), _norm(_sub(pts[i + 1], pts[i])))
        tangents.append(_norm(d))
    rings = []
    for i in range(k):
        d = tangents[i]
        ref = (0.0, 1.0, 0.0)
        if abs(_dot(d, ref)) > 0.92:
            ref = (1.0, 0.0, 0.0)
        u = _norm(_cross(d, ref))
        v = _norm(_cross(d, u))
        ring = []
        for j in range(n):
            a = 2.0 * math.pi * (j + 0.5) / n
            ring.append(_add(pts[i], _add(_mul(u, R * math.cos(a)), _mul(v, R * math.sin(a)))))
        rings.append(ring)
    return rings


def gen_tube(p):
    pts = [tuple(q) for q in p["pts"]]
    t = p["t"]
    n = p["n"]
    rings = tube_rings(pts, t, n)
    verts = []
    for ring in rings:
        verts.extend(ring)
    faces = []
    k = len(rings)
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            a = i * n + j
            b = i * n + j1
            c = (i + 1) * n + j1
            d = (i + 1) * n + j
            faces.append((a, b, c, d))
    last = (k - 1) * n
    if p.get("cap", "flat") == "flat" and n == 4:
        faces.append((0, 1, 2, 3))
        faces.append((last + 3, last + 2, last + 1, last))
    else:
        i0 = len(verts)
        verts.append(centroid(verts[0:n]))
        i1 = len(verts)
        verts.append(centroid(verts[last:last + n]))
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((i0, j1, j))
            faces.append((i1, last + j, last + j1))
    return verts, faces


def gen_ring(p):
    """Ring swept about the x axis. p: cx, cy, cz, r_profile [(dx, r)], seg."""
    cx, cy, cz = p["cx"], p["cy"], p["cz"]
    prof = p["r_profile"]
    seg = p["seg"]
    n = len(prof)
    verts = []
    for i in range(seg):
        ang = 2.0 * math.pi * i / seg
        ca, sa = math.cos(ang), math.sin(ang)
        for (dx, r) in prof:
            verts.append((cx + dx, cy + r * ca, cz + r * sa))
    faces = []
    for i in range(seg):
        i1 = (i + 1) % seg
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((i * n + j, i * n + j1, i1 * n + j1, i1 * n + j))
    return verts, faces


def gen_cylx(p):
    """Solid cylinder along x. p: cx, cy, cz, radius, half_len, n."""
    cx, cy, cz = p["cx"], p["cy"], p["cz"]
    r = p["radius"]
    hl = p["half_len"]
    n = p["n"]
    verts = []
    for x in (cx - hl, cx + hl):
        for i in range(n):
            a = 2.0 * math.pi * i / n
            verts.append((x, cy + r * math.cos(a), cz + r * math.sin(a)))
    faces = []
    for i in range(n):
        i1 = (i + 1) % n
        faces.append((i, i1, n + i1, n + i))
    c0 = len(verts)
    verts.append((cx - hl, cy, cz))
    c1 = len(verts)
    verts.append((cx + hl, cy, cz))
    for i in range(n):
        i1 = (i + 1) % n
        faces.append((c0, i1, i))
        faces.append((c1, n + i, n + i1))
    return verts, faces


def gen_fender(p):
    """Arc band about the x axis: 0 deg = up (+y), positive toward +z."""
    cy, cz = p["cy"], p["cz"]
    a0, a1 = math.radians(p["a0"]), math.radians(p["a1"])
    r_in, r_out = p["r_in"], p["r_out"]
    hw = p["width"] * 0.5
    seg = p["seg"]
    verts = []
    for k in range(seg + 1):
        th = a0 + (a1 - a0) * k / seg
        c, s = math.cos(th), math.sin(th)
        for (x, r) in ((-hw, r_in), (hw, r_in), (hw, r_out), (-hw, r_out)):
            verts.append((x, cy + r * c, cz + r * s))
    faces = []
    for k in range(seg):
        a = k * 4
        b = (k + 1) * 4
        for j in range(4):
            j1 = (j + 1) % 4
            faces.append((a + j, a + j1, b + j1, b + j))
    faces.append((0, 1, 2, 3))
    last = seg * 4
    faces.append((last + 3, last + 2, last + 1, last))
    return verts, faces


def build_geom(p):
    kind = p[6]
    prm = p[7]
    pos, size = p[3], p[2]
    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)
    elif kind == "tube":
        vs, fs = gen_tube(prm)
    elif kind == "ring":
        vs, fs = gen_ring(prm)
    elif kind == "cylx":
        vs, fs = gen_cylx(prm)
    elif kind == "fender":
        vs, fs = gen_fender(prm)
    else:
        raise RuntimeError("unknown kind " + kind)
    if kind != "ring" and signed_volume(vs, fs) < 0.0:
        fs = [tuple(reversed(f)) for f in fs]
    return vs, fs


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


def v_aabb(verts):
    return (min(v[0] for v in verts), max(v[0] for v in verts),
            min(v[1] for v in verts), max(v[1] for v in verts),
            min(v[2] for v in verts), max(v[2] for v in verts))
