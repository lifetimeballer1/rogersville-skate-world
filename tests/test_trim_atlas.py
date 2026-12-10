from pathlib import Path
from rogersville_world.trim_atlas import generate_all_trim_atlases, get_uv_rect


def test_total_atlas_bytes_under_1mb(tmp_path: Path):
    paths = generate_all_trim_atlases(tmp_path)
    assert set(paths.keys()) == {"trim_roads", "trim_arch", "trim_signs"}
    total_bytes = 0
    for p in paths.values():
        data = p.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        total_bytes += len(data)
    assert total_bytes < 1_000_000


def test_uv_rects_within_bounds_and_disjoint():
    road_tiles = [
        "asphalt_plain",
        "asphalt_dashed_yellow",
        "asphalt_double_yellow",
        "asphalt_white_edge",
        "crosswalk",
        "parking_stall",
        "sidewalk_concrete",
        "curb_concrete",
    ]
    rects = [get_uv_rect("trim_roads", tid) for tid in road_tiles]
    for u0, v0, u1, v1 in rects:
        assert 0.0 <= u0 < u1 <= 1.0
        assert 0.0 <= v0 < v1 <= 1.0
    for i, (au0, av0, au1, av1) in enumerate(rects):
        for bu0, bv0, bu1, bv1 in rects[i + 1 :]:
            separated = au1 <= bu0 or bu1 <= au0 or av1 <= bv0 or bv1 <= av0
            assert separated
