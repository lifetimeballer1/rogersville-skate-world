from rogersville_world.road_mesh import (
    build_bridge_mesh,
    build_tier1_road_mesh,
    build_tier2_road_mesh,
)


def _face_normal_z(verts, face):
    p0, p1, p2 = verts[face[0]], verts[face[1]], verts[face[2]]
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]
    vx, vy = p2[0] - p0[0], p2[1] - p0[1]
    return ux * vy - uy * vx


def test_road_surface_normals_point_upward():
    pts = [(0.0, 0.0, 0.0), (20.0, 0.0, 0.2), (40.0, 5.0, 0.4)]
    m1 = build_tier1_road_mesh(pts, road_width=8.0, sidewalk_width=3.0, curb_height=0.15)
    m2 = build_tier2_road_mesh(pts, road_width=7.0)
    assert len(m1.faces) > 0 and len(m2.faces) > 0
    for face, mat_idx in zip(m1.faces, m1.mat_indices):
        if mat_idx == 0:
            assert _face_normal_z(m1.verts, face) > 0.0
    for face, mat_idx in zip(m2.faces, m2.mat_indices):
        if mat_idx == 0:
            assert _face_normal_z(m2.verts, face) > 0.0


def test_road_uvs_valid():
    pts = [(0.0, 0.0, 0.0), (30.0, 0.0, 0.0)]
    m1 = build_tier1_road_mesh(pts, road_width=8.0)
    assert len(m1.uvs) == len(m1.faces)
    for face_uvs in m1.uvs:
        assert len(face_uvs) == 4
        for u, v in face_uvs:
            assert 0.0 <= u <= 1.0 and 0.0 <= v <= 1.0


def test_bridge_deck_clearance_over_water():
    pts = [(0.0, 0.0, 3.0), (30.0, 0.0, 3.0), (60.0, 0.0, 3.0)]
    mb = build_bridge_mesh(pts, deck_width=8.5, rail_height=0.9)
    zs = [v[2] for v in mb.verts]
    assert max(zs) >= 3.85
    assert min(zs) < 3.0
