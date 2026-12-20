"""Prism and convex-extrusion generators shared by layout.py / precheck / build (no bpy needed)."""
import math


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
    raise ValueError(prof)


def centroid(pts):
    n = float(len(pts))
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def gen_prism(p, pos, size):
    axis = p["axis"]; prof = p["prof"]; c = p.get("c", 0.0); rings = p["rings"]; cap = p["cap"]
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
    scales = p.get("scale")
    for ri, (t, ins) in enumerate(rings):
        fx, fy = scales[ri] if scales else (1.0, 1.0)
        pts = profile_pts(prof, hx * fx, hy * fy, c, ins)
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
        i0 = len(verts); verts.append(centroid(verts[0:n]))
        i1 = len(verts); verts.append(centroid(verts[last:last + n]))
        for j in range(n):
            j1 = (j + 1) % n
            if axis == "y":
                faces.append((i0, j, j1)); faces.append((i1, last + j1, last + j))
            else:
                faces.append((i0, j1, j)); faces.append((i1, last + j, last + j1))
    else:
        if axis == "y":
            faces.append(tuple(range(n)))
            faces.append(tuple(range(last + n - 1, last - 1, -1)))
        else:
            faces.append(tuple(range(n - 1, -1, -1)))
            faces.append(tuple(range(last, last + n)))
    return verts, faces


def tri_count(verts, faces):
    return sum(len(f) - 2 for f in faces)


def signed_volume(verts, faces):
    v = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b = verts[f[i]]; c = verts[f[i + 1]]
            v += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                  + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return v


def gen_extrude(pts2d, axis, t0, t1, seg=1):
    """Extrude a convex 2D profile along axis from t0 to t1 in seg slices.

    axis 'x': profile (z, y); axis 'y': profile (x, z); axis 'z': profile (x, y).
    Faces are auto-oriented so the signed volume is positive.
    """
    n = len(pts2d)
    ts = [round(t0 + (t1 - t0) * i / float(seg), 5) for i in range(seg + 1)]
    verts = []
    for t in ts:
        for (a, b) in pts2d:
            if axis == "x":
                verts.append((t, b, a))
            elif axis == "y":
                verts.append((a, t, b))
            else:
                verts.append((a, b, t))
    faces = []
    for i in range(seg):
        for j in range(n):
            j1 = (j + 1) % n
            a, b = i * n + j, i * n + j1
            c2, d2 = (i + 1) * n + j1, (i + 1) * n + j
            faces.append((a, b, c2, d2))
    last = seg * n
    faces.append(tuple(range(n)))
    faces.append(tuple(range(last + n - 1, last - 1, -1)))
    # Convex solid: orient every face outward by testing its Newell normal
    # against the vector from the solid centroid to the face centre. The two
    # caps are checked on their own, so an inward cap can never slip through
    # on a positive total volume (it made the pediment face render backlit).
    cen = centroid(verts)
    out = []
    for f in faces:
        nx = ny = nz = 0.0
        for i in range(len(f)):
            a = verts[f[i]]
            b = verts[f[(i + 1) % len(f)]]
            nx += (a[1] - b[1]) * (a[2] + b[2])
            ny += (a[2] - b[2]) * (a[0] + b[0])
            nz += (a[0] - b[0]) * (a[1] + b[1])
        fc = [sum(verts[i][k] for i in f) / len(f) for k in range(3)]
        if nx * (fc[0] - cen[0]) + ny * (fc[1] - cen[1]) + nz * (fc[2] - cen[2]) < 0.0:
            f = tuple(reversed(f))
        out.append(f)
    return verts, out


def bbox_of(verts):
    lo = [min(v[k] for v in verts) for k in range(3)]
    hi = [max(v[k] for v in verts) for k in range(3)]
    size = tuple(round(hi[k] - lo[k], 6) for k in range(3))
    pos = tuple(round((hi[k] + lo[k]) * 0.5, 6) for k in range(3))
    return pos, size
