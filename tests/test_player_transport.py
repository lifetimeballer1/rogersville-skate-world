import pytest

from rogersville_world.player_transport import build_bicycle, build_rider, build_skateboard


def _extent(buf, axis):
    vals = [v[axis] for v in buf.verts]
    return max(vals) - min(vals)


def _assert_well_formed(buf, mat_count):
    assert buf.faces and len(buf.uvs) == len(buf.faces) == len(buf.mat_indices)
    n = len(buf.verts)
    for f in buf.faces:
        assert all(0 <= i < n for i in f)
    assert all(0 <= m < mat_count for m in buf.mat_indices)


def test_skateboard_dimensions_and_ground_contact():
    buf = build_skateboard((0, 1, 2, 3, 4))
    _assert_well_formed(buf, 5)
    assert abs(_extent(buf, 0) - 0.88) <= 0.05  # deck length
    assert abs(_extent(buf, 1) - 0.20) <= 0.06  # deck width
    assert min(v[2] for v in buf.verts) <= 0.01  # wheels touch the ground
    assert max(v[2] for v in buf.verts) < 0.2


def test_bicycle_dimensions_and_ground_contact():
    buf = build_bicycle((0, 1, 2, 3, 4))
    _assert_well_formed(buf, 5)
    assert abs(_extent(buf, 0) - 1.72) <= 0.1
    assert min(v[2] for v in buf.verts) <= 0.01
    assert 1.0 < max(v[2] for v in buf.verts) < 1.3


@pytest.mark.parametrize("pose", ["skate", "bike", "walk", "stand"])
def test_rider_builds_in_all_poses(pose):
    buf = build_rider(pose, (0, 1, 2, 3, 4))
    _assert_well_formed(buf, 5)
    assert 1.5 < max(v[2] for v in buf.verts) < 1.8


def test_walk_and_stand_are_the_same_on_foot_rider():
    walk = build_rider("walk", (0, 1, 2, 3, 4))
    stand = build_rider("stand", (0, 1, 2, 3, 4))
    assert walk.verts == stand.verts
    assert walk.faces == stand.faces
    # On foot the feet sit at ground height and the body is upright/symmetric.
    assert min(v[2] for v in walk.verts) >= 0.0
    xs = [v[0] for v in walk.verts]
    assert abs(min(xs) + max(xs)) <= 0.15


def test_unknown_rider_pose_rejected():
    with pytest.raises(ValueError):
        build_rider("flying", (0, 1, 2, 3, 4))
