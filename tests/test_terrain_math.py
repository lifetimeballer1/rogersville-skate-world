from rogersville_world.terrain_math import (
    ElevationSampler,
    build_adaptive_terrain_grid,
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
