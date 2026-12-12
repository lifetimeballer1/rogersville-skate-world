from rogersville_world.terrain_math import (
    ElevationSampler,
    GroundGrader,
    build_adaptive_terrain_grid,
    compute_skirt_drops,
    in_raise_zone,
    raised_ground_z,
    smooth_road_profile,
)


def _hill_elev():
    rows, cols = 5, 5
    heights = [[5.0 if c == 2 else 0.0 for c in range(cols)] for _ in range(rows)]
    return {
        "grid_min_m": -1000.0,
        "grid_max_m": 1000.0,
        "step_m": 500.0,
        "rows": rows,
        "cols": cols,
        "heights_m": heights,
    }


class _CrossSlope:
    """Ground falling 0.1 m/m toward +y; road runs along x at y=0, z=0."""

    def sample(self, x, y):
        return -0.1 * y


def test_skirt_drops_are_per_side_on_cross_slope():
    # Right vector for +x tangent is (0,-1): pos side samples y=-5 (ground
    # +0.5, cut -> bottom capped at road z), neg side y=+5 (ground -0.5).
    pts = [(float(x), 0.0, 0.0) for x in range(-50, 51, 10)]
    drops = compute_skirt_drops(pts, 5.0, GroundGrader([]), _CrossSlope(), 0.8)
    neg, pos = drops[len(drops) // 2]
    assert pos == 0.85  # min(road_z, ground) - 0.85 embed, above fixed floor
    assert abs(neg - 1.35) < 1e-9  # reaches downhill ground -0.5, minus embed
    assert neg > pos


def test_terrain_never_clips_above_road_corridor():
    sampler = ElevationSampler(_hill_elev())
    road_xy = [(-800.0, 0.0), (-200.0, 0.0), (0.0, 0.0), (200.0, 0.0), (800.0, 0.0)]
    road_xyz = smooth_road_profile(road_xy, sampler)
    verts, faces = build_adaptive_terrain_grid(1000.0, sampler, [(road_xyz, 4.0)])
    assert len(faces) > 100
    for vx, vy, vz in verts:
        if abs(vy) <= 5.0 and -800.0 <= vx <= 800.0:
            # Interpolate exact road z at vx
            road_z = road_xyz[-1][2]
            for (x0, _, z0), (x1, _, z1) in zip(road_xyz, road_xyz[1:]):
                if x0 <= vx <= x1:
                    t = (vx - x0) / max(1e-9, x1 - x0)
                    road_z = z0 + (z1 - z0) * t
                    break
            assert vz <= road_z + 0.01


def test_smoothed_road_profile_max_grade_jump():
    sampler = ElevationSampler(_hill_elev())
    pts = [(float(x), 0.0) for x in range(-600, 601, 50)]
    road_xyz = smooth_road_profile(pts, sampler)
    grades = []
    for (x0, y0, z0), (x1, y1, z1) in zip(road_xyz, road_xyz[1:]):
        dx = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        grades.append((z1 - z0) / dx)
    for g0, g1 in zip(grades, grades[1:]):
        assert abs(g1 - g0) < 0.04


def test_grade_jump_limiter_handles_dense_nodes_over_ridge():
    # Non-uniform OSM-like nodes clustered at the ridge (x=0, elev 5 m):
    # index-weighted smoothing alone pits here (Turner Lindsey @ -259,-580
    # showed a 0.111 jump). The limiter must keep every jump < 0.045.
    sampler = ElevationSampler(_hill_elev())
    pts = [(-600.0, 0.0), (-200.0, 0.0), (-12.0, 0.0), (0.0, 0.0),
           (12.0, 0.0), (200.0, 0.0), (600.0, 0.0)]
    road_xyz = smooth_road_profile(pts, sampler)
    grades = []
    for (x0, y0, z0), (x1, y1, z1) in zip(road_xyz, road_xyz[1:]):
        dx = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        if dx > 1e-6:
            grades.append((z1 - z0) / dx)
    for g0, g1 in zip(grades, grades[1:]):
        assert abs(g1 - g0) < 0.045


def test_max_dem_deviation_clamps_profile_to_natural_ground():
    # Turner Lindsey fix: smoothing alone left the road up to ~1.5 m above the
    # natural ground (and the driveways built on it). The clamp must keep
    # every non-bridge point within tolerance of the raw DEM.
    sampler = ElevationSampler(_hill_elev())
    pts = [(float(x), 0.0) for x in range(-600, 601, 50)]
    road_xyz = smooth_road_profile(pts, sampler, max_dem_deviation=0.35)
    for x, y, z in road_xyz:
        assert abs(z - sampler.sample(x, y)) <= 0.35 + 1e-9


def test_raised_ground_z_profile_and_falloffs():
    # Z1 core lakebed far from roads: lifted to the -31.15 target.
    assert raised_ground_z(1150.0, -3370.0, -35.0, 50.0) == -31.15
    # High ground is never lowered; outside the zones nothing changes.
    assert raised_ground_z(1150.0, -3370.0, -20.0, 50.0) == -20.0
    assert raised_ground_z(0.0, 0.0, -35.0, 50.0) == -35.0
    # Zone border: 0 at the edge, full 25 m inside, smoothstep between.
    # (Z1 xmin moved 780 -> 0 for the McLean west leg; 780 is interior now.)
    assert raised_ground_z(0.0, -3370.0, -35.0, 50.0) == -35.0
    assert raised_ground_z(25.0, -3370.0, -35.0, 50.0) == -31.15
    assert raised_ground_z(12.5, -3370.0, -35.0, 50.0) == -35.0 + 3.85 * 0.5
    assert raised_ground_z(780.0, -3370.0, -35.0, 50.0) == -31.15
    # Road corridor: ditch floor RAISE_DITCH_Z within 12 m (never a lake-bed
    # hole), full raise at 20 m, half way at 16 m, never above the target.
    assert raised_ground_z(1150.0, -3370.0, -35.0, 12.0) == -31.9
    assert raised_ground_z(1150.0, -3370.0, -35.0, 0.0) == -31.9
    assert raised_ground_z(1150.0, -3370.0, -35.0, 20.0) == -31.15
    assert raised_ground_z(1150.0, -3370.0, -35.0, 16.0) == -31.525
    # Corridor never lowers ground that is already above the ditch floor.
    assert raised_ground_z(1150.0, -3370.0, -31.4, 5.0) == -31.4
    assert in_raise_zone(1150.0, -3370.0) and in_raise_zone(-300.0, -1500.0)
    assert not in_raise_zone(30.1, -1845.5)  # SWwest pano stays outside Z2


def test_fine_sampling_settings_still_track_dem():
    # Turner Lindsey perfection settings: 10 m stations, light smoothing.
    sampler = ElevationSampler(_hill_elev())
    pts = [(float(x), 0.0) for x in range(-600, 601, 50)]
    road_xyz = smooth_road_profile(pts, sampler, max_seg_len=10.0, smooth_passes=5,
                                   max_dem_deviation=0.20)
    assert len(road_xyz) > 100
    for x, y, z in road_xyz:
        assert abs(z - sampler.sample(x, y)) <= 0.20 + 1e-9
