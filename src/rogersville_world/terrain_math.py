"""Adaptive terrain grid, elevation interpolation, and non-clipping road grading."""

from __future__ import annotations

import math
from typing import Iterable


class ElevationSampler:
    """Bilinear terrain elevation sampler over a regular lat/lon-aligned meter grid."""

    def __init__(self, elev_dict: dict) -> None:
        self.grid_min_m = float(elev_dict["grid_min_m"])
        self.grid_max_m = float(elev_dict["grid_max_m"])
        self.step_m = float(elev_dict["step_m"])
        self.rows = int(elev_dict["rows"])
        self.cols = int(elev_dict["cols"])
        self.heights = elev_dict["heights_m"]

    def sample(self, x: float, y: float) -> float:
        fx = (x - self.grid_min_m) / self.step_m
        fy = (y - self.grid_min_m) / self.step_m
        fx = max(0.0, min(self.cols - 1.000001, fx))
        fy = max(0.0, min(self.rows - 1.000001, fy))
        c0 = int(math.floor(fx))
        r0 = int(math.floor(fy))
        c1 = min(self.cols - 1, c0 + 1)
        r1 = min(self.rows - 1, r0 + 1)
        tx = fx - c0
        ty = fy - r0
        h00 = self.heights[r0][c0]
        h10 = self.heights[r0][c1]
        h01 = self.heights[r1][c0]
        h11 = self.heights[r1][c1]
        h0 = h00 + (h10 - h00) * tx
        h1 = h01 + (h11 - h01) * tx
        return h0 + (h1 - h0) * ty


def _resample_polyline(
    points_xy: list[tuple[float, float]],
    max_seg_len: float = 25.0,
) -> tuple[list[tuple[float, float]], list[int]]:
    """Subdivide long segments and return (resampled_pts, orig_idx_to_new_idx)."""
    if not points_xy:
        return [], []
    out: list[tuple[float, float]] = [points_xy[0]]
    orig_map: list[int] = [0]
    for p0, p1 in zip(points_xy, points_xy[1:]):
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(1, int(math.ceil(dist / max_seg_len)))
        for k in range(1, n + 1):
            t = k / n
            out.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))
        orig_map.append(len(out) - 1)
    return out, orig_map


def smooth_road_profile(
    points_xy: list[tuple[float, float]],
    sampler: ElevationSampler,
    water_z: float | None = None,
    bridge_spans: Iterable[tuple[int, int]] = (),
) -> list[tuple[float, float, float]]:
    """Build a smoothly graded 3D road centerline, lifting bridge spans over water."""
    if len(points_xy) < 2:
        return [(x, y, sampler.sample(x, y)) for x, y in points_xy]

    pts, orig_map = _resample_polyline(points_xy, max_seg_len=25.0)
    n = len(pts)
    bridge_mask = [False] * n
    for i0, i1 in bridge_spans:
        s = orig_map[max(0, min(len(orig_map) - 1, i0))]
        e = orig_map[max(0, min(len(orig_map) - 1, i1))]
        for idx in range(min(s, e), max(s, e) + 1):
            bridge_mask[idx] = True

    zs = [sampler.sample(x, y) for x, y in pts]
    min_bridge_z = (water_z + 2.5) if water_z is not None else None
    if min_bridge_z is not None:
        for i in range(n):
            if bridge_mask[i]:
                zs[i] = max(zs[i], min_bridge_z)

    # Multi-pass weighted smoothing so vertical grade jumps stay gentle for skating
    for _ in range(14):
        nxt = list(zs)
        for i in range(1, n - 1):
            nxt[i] = 0.25 * zs[i - 1] + 0.5 * zs[i] + 0.25 * zs[i + 1]
            if min_bridge_z is not None and bridge_mask[i]:
                nxt[i] = max(nxt[i], min_bridge_z)
        zs = nxt

    # Grade-jump limiter: index-weighted smoothing over non-uniform samples
    # (dense OSM nodes at bends) can leave a one-point pit/kink whose grade
    # jump spikes over a few meters — a launch bump for a skater. Pull only
    # violating interior points toward the neighbor-to-neighbor line; bridge
    # points (and their immediate neighbors) are never moved.
    for _ in range(40):
        moved = False
        for i in range(1, n - 1):
            if bridge_mask[i] or bridge_mask[i - 1] or bridge_mask[i + 1]:
                continue
            d_prev = math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
            d_next = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            if d_prev < 1e-6 or d_next < 1e-6:
                continue
            g_prev = (zs[i] - zs[i - 1]) / d_prev
            g_next = (zs[i + 1] - zs[i]) / d_next
            if abs(g_next - g_prev) > 0.04:
                target = zs[i - 1] + (zs[i + 1] - zs[i - 1]) * (d_prev / (d_prev + d_next))
                zs[i] += (target - zs[i]) * 0.5
                moved = True
        if not moved:
            break

    return [(pts[i][0], pts[i][1], zs[i]) for i in range(n)]


def _build_axis_coords(
    lo: float,
    hi: float,
    dense_min: float,
    dense_max: float,
    fine_step: float = 35.0,
    coarse_step: float = 110.0,
) -> list[float]:
    """Generate adaptive 1D grid coordinates between lo and hi (fine in core)."""
    coords: list[float] = []
    pos = lo
    while pos < hi - 1e-3:
        coords.append(pos)
        step = fine_step if dense_min <= pos <= dense_max else coarse_step
        pos = min(hi, pos + step)
    coords.append(hi)
    return coords


def _point_to_seg_2d(
    px: float,
    py: float,
    a: tuple[float, float, float],
    b: tuple[float, float, float],
) -> tuple[float, float]:
    """Return (distance_2d, interpolated_z) from (px, py) to 3D segment (a, b)."""
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    l2 = dx * dx + dy * dy
    if l2 <= 1e-9:
        return math.hypot(px - a[0], py - a[1]), a[2]
    t = ((px - a[0]) * dx + (py - a[1]) * dy) / l2
    t = max(0.0, min(1.0, t))
    cx = a[0] + dx * t
    cy = a[1] + dy * t
    cz = a[2] + (b[2] - a[2]) * t
    return math.hypot(px - cx, py - cy), cz


def build_adaptive_terrain_grid(
    radius_m: float,
    sampler: ElevationSampler,
    graded_roads: list[tuple[list[tuple[float, float, float]], float]],
    bounds: tuple[float, float, float, float] | None = None,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int, int]]]:
    """Generate adaptive terrain mesh and grade vertices beneath all road corridors.

    With bounds=(xmin, xmax, ymin, ymax) the mesh covers exactly that
    rectangle at finer steps (24 m core / 80 m outside) — used for the
    focused city-limits + Turner Lindsey extent. Without bounds it keeps
    the legacy centered-square behavior at 35 m / 110 m.
    """
    if bounds is not None:
        xmin, xmax, ymin, ymax = bounds
        xs = _build_axis_coords(xmin, xmax, -450.0, 3450.0, 24.0, 80.0)
        ys = _build_axis_coords(ymin, ymax, -3050.0, 1750.0, 24.0, 80.0)
    else:
        fine_step = 35.0 if radius_m > 2000.0 else 25.0
        coarse_step = 110.0 if radius_m > 2000.0 else 40.0
        xs = _build_axis_coords(-radius_m, radius_m, -450.0, 3450.0, fine_step, coarse_step)
        ys = _build_axis_coords(-radius_m, radius_m, -3050.0, 1750.0, fine_step, coarse_step)

    cell_size = 200.0
    buckets: dict[tuple[int, int], list[tuple[tuple[float, float, float], tuple[float, float, float], float]]] = {}
    for road_pts, width in graded_roads:
        half_w = width * 0.5
        for a, b in zip(road_pts, road_pts[1:]):
            min_cx = int(math.floor((min(a[0], b[0]) - half_w - 20.0) / cell_size))
            max_cx = int(math.floor((max(a[0], b[0]) + half_w + 20.0) / cell_size))
            min_cy = int(math.floor((min(a[1], b[1]) - half_w - 20.0) / cell_size))
            max_cy = int(math.floor((max(a[1], b[1]) + half_w + 20.0) / cell_size))
            seg = (a, b, half_w)
            for cx in range(min_cx, max_cx + 1):
                for cy in range(min_cy, max_cy + 1):
                    buckets.setdefault((cx, cy), []).append(seg)

    verts: list[tuple[float, float, float]] = []
    for y in ys:
        cy = int(math.floor(y / cell_size))
        for x in xs:
            z = sampler.sample(x, y)
            cx = int(math.floor(x / cell_size))
            segs = buckets.get((cx, cy))
            if segs:
                best_d = 1e9
                best_road_z = z
                best_half_w = 0.0
                for a, b, hw in segs:
                    d, rz = _point_to_seg_2d(x, y, a, b)
                    margin = d - hw
                    if margin < best_d - best_half_w:
                        best_d = d
                        best_road_z = rz
                        best_half_w = hw
                clearance_band = best_half_w + 3.5
                blend_band = best_half_w + 18.0
                if best_d <= clearance_band:
                    z = min(z, best_road_z - 0.08)
                elif best_d < blend_band:
                    alpha = (best_d - clearance_band) / (blend_band - clearance_band)
                    smooth_alpha = alpha * alpha * (3.0 - 2.0 * alpha)
                    target = min(z, best_road_z - 0.08)
                    z = target + (z - target) * smooth_alpha
            verts.append((x, y, z))

    nx = len(xs)
    ny = len(ys)
    faces: list[tuple[int, int, int, int]] = []
    for r in range(ny - 1):
        row0 = r * nx
        row1 = (r + 1) * nx
        for c in range(nx - 1):
            faces.append((row0 + c, row0 + c + 1, row1 + c + 1, row1 + c))

    return verts, faces
