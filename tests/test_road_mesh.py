from rogersville_world.road_mesh import (
    build_bridge_mesh,
    build_tier1_road_mesh,
    build_tier2_road_mesh,
)
from rogersville_world.trim_atlas import get_uv_rect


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


def test_per_side_skirt_drops_reach_each_side():
    pts = [(0.0, 0.0, 10.0), (20.0, 0.0, 10.0)]
    mb = build_tier2_road_mesh(pts, road_width=7.0, skirt_drop=[(2.0, 5.0)] * 2)
    # ring = [-skirt, -shw, -hw, hw, shw, +skirt]; first/last verts are skirts
    assert mb.verts[0][2] == 8.0
    assert mb.verts[5][2] == 5.0
    mb1 = build_tier1_road_mesh(pts, road_width=8.0, skirt_drop=[(1.5, 3.5)] * 2)
    assert mb1.verts[0][2] == 8.5
    assert mb1.verts[7][2] == 6.5


def test_path_tier2_params_are_narrow_and_plain():
    # Dispatch params for highway=path: 1.8 m tread, 0.3 m plain shoulder.
    pts = [(0.0, 0.0, 0.0), (20.0, 0.0, 0.0)]
    mb = build_tier2_road_mesh(pts, road_width=1.8, shoulder_width=0.3,
                               center_tile="asphalt_plain", shoulder_tile="asphalt_plain")
    # skirt edge at hw + shoulder + 1.5 = 2.7 m each side (5.4 m corridor)
    assert max(abs(v[1]) for v in mb.verts) == 2.7
    plain = get_uv_rect("trim_roads", "asphalt_plain")
    for face_uvs in mb.uvs:
        assert face_uvs == [(plain[0], plain[1]), (plain[0], plain[3]),
                            (plain[2], plain[3]), (plain[2], plain[1])]


def test_bridge_deck_clearance_over_water():
    pts = [(0.0, 0.0, 3.0), (30.0, 0.0, 3.0), (60.0, 0.0, 3.0)]
    mb = build_bridge_mesh(pts, deck_width=8.5, rail_height=0.9)
    zs = [v[2] for v in mb.verts]
    assert max(zs) >= 3.85
    assert min(zs) < 3.0
