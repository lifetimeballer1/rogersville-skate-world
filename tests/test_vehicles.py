import math

from rogersville_world.vehicles import build_vehicle


def _face_normal(verts, face):
    (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = verts[face[0]], verts[face[1]], verts[face[2]]
    ux, uy, uz = x1 - x0, y1 - y0, z1 - z0
    vx, vy, vz = x2 - x0, y2 - y0, z2 - z0
    return (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)


def test_vehicle_kinds_build_within_dimensions():
    expect = {
        "sedan": (4.9, 1.85, 0.33),
        "pickup": (5.9, 2.02, 0.40),
        "suv": (5.2, 2.05, 0.38),
    }
    for kind, (length, width, _r) in expect.items():
        buf = build_vehicle(kind, (0, 1, 2, 3, 4))
        assert buf.faces and len(buf.uvs) == len(buf.faces)
        xs = [v[0] for v in buf.verts]
        ys = [v[1] for v in buf.verts]
        zs = [v[2] for v in buf.verts]
        assert abs((max(xs) - min(xs)) - length) <= 0.25, (kind, max(xs) - min(xs))
        assert abs((max(ys) - min(ys)) - width) <= 0.25, (kind, max(ys) - min(ys))
        assert min(zs) <= 0.05  # wheels sit (within one facet) on the ground plane
        assert max(zs) > 1.4


def test_extrusion_top_faces_point_up():
    buf = build_vehicle("sedan", (0, 1, 2, 3, 4))
    up = 0
    for f in buf.faces:
        if len(f) >= 3:
            n = _face_normal(buf.verts, f)
            if n[2] > 0.5 and abs(n[0]) < 0.2 and abs(n[1]) < 0.2:
                up += 1
    assert up >= 2  # roof/body top surfaces wound upward


def test_unknown_kind_rejected():
    try:
        build_vehicle("hovercraft", (0, 1, 2, 3, 4))
    except ValueError:
        return
    raise AssertionError("expected ValueError")
