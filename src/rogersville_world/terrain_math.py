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


# DEM lakebed raise zones: SV shows land+woods where the sampler dips to
# -32..-36, below the -32.1 water plane, at (Z1) Jimmy Sims/McLean
# south+east and (Z2) north of US-72W. Stage-1 terrain verts and the
# embankment-fallback tree bases in those zones key off raised_ground_z
# so shore woods sit on land instead of levitating over the plane.
RAISE_ZONES = ((0.0, 1550.0, -3480.0, -3260.0),
               (-680.0, 80.0, -1660.0, -1380.0))  # (xmin, xmax, ymin, ymax)
# Z1 xmin extended 780 -> 0 (2026-12-12): the McLean diagonal leg west of
# x780 runs over lakebed below the -32.1 water plane, which showed through
# as a winding grey-blue water strip along the road (critic R21/R22).
RAISE_TARGET_Z = -31.15  # ~0.95 m above the -32.1 lake plane
RAISE_BORDER_M = 25.0    # smoothstep ramp inside zone borders
RAISE_ROAD_INNER_M = 12.0  # road-corridor floor applies within this of a centreline
RAISE_ROAD_OUTER_M = 20.0  # full raise at/beyond this distance
RAISE_DITCH_Z = -31.9  # corridor floor: above the -32.1 plane, below any graded
# deck (roads here are graded >= water_z+0.35 = -31.75), so the DEM lake-bed
# moat that used to show a water sheet along these roads is filled with ditch.
RAISE_SWALE_FLOOR_Z = -31.7  # stage-1 terrain floor within RAISE_SWALE_BAND_M of
# a graded centreline in a raise zone: 0.4 m above the -32.1 plane. The -31.9
# ditch floor left only 0.2 m clearance and showed as pale streaks on the
# McLean south lawn where coarse cells interpolate down to it.
RAISE_SWALE_BAND_M = 35.0


def _smoothstep01(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def in_raise_zone(x: float, y: float) -> bool:
    return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in RAISE_ZONES)


def raised_ground_z(x: float, y: float, z: float, road_dist: float = math.inf) -> float:
    """z raised toward RAISE_TARGET_Z inside RAISE_ZONES (never lowered).

    Factor = zone-border smoothstep (0 at the border, 1 at >=25 m inside)
    times a road-corridor target that bottoms out at RAISE_DITCH_Z (12 m and
    closer to a centreline) and reaches RAISE_TARGET_Z at >=20 m, so the road
    corridor becomes ditch rather than a lake-bed hole. Never lowers a vertex.
    road_dist is the caller's distance to the nearest road centreline
    (inf = no road near).
    """
    border = 0.0
    for x0, x1, y0, y1 in RAISE_ZONES:
        if x0 <= x <= x1 and y0 <= y <= y1:
            edge = min(x - x0, x1 - x, y - y0, y1 - y)
            border = max(border, _smoothstep01(edge / RAISE_BORDER_M))
    if border <= 0.0:
        return z
    road = _smoothstep01((road_dist - RAISE_ROAD_INNER_M)
                         / (RAISE_ROAD_OUTER_M - RAISE_ROAD_INNER_M))
    target = RAISE_DITCH_Z + (RAISE_TARGET_Z - RAISE_DITCH_Z) * road
    return max(z, z + (target - z) * border)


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


BRIDGE_HALF_LEN_M = 18.0  # deck/lift extent either side of a water crossing


def _bridge_mask(
    pts: list[tuple[float, float]],
    orig_map: list[int],
    bridge_spans: Iterable[tuple[int, int]],
    bridge_crossings: Iterable[tuple[float, float]],
) -> list[bool]:
    """Per-resampled-point bridge mask.

    With real crossing points, only points within BRIDGE_HALF_LEN_M (arc
    length) of a crossing count as bridge — an OSM segment can be 100 m+
    long, and lifting its whole length built a 136 m causeway wall at a
    Turner Lindsey driveway. Without crossings (tagged bridges), the span
    ranges apply as before.
    """
    n = len(pts)
    mask = [False] * n
    crossings = list(bridge_crossings)
    if crossings:
        arc = [0.0] * n
        for i in range(1, n):
            arc[i] = arc[i - 1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        for cx, cy in crossings:
            # arc position of the crossing's projection onto the polyline
            best_arc, best_d, best_i = 0.0, 1e18, 0
            for i in range(n - 1):
                ax, ay = pts[i]
                bx, by = pts[i + 1]
                dx, dy = bx - ax, by - ay
                l2 = dx * dx + dy * dy
                t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((cx - ax) * dx + (cy - ay) * dy) / l2))
                d = math.hypot(cx - (ax + dx * t), cy - (ay + dy * t))
                if d < best_d:
                    best_d, best_arc = d, arc[i] + t * math.sqrt(l2)
                    best_i = i if t < 0.5 else i + 1
            for i in range(n):
                if abs(arc[i] - best_arc) <= BRIDGE_HALF_LEN_M:
                    mask[i] = True
            # Always include the nearest sample's neighbours so short decks
            # between 25 m samples still read as bridges, not speed bumps.
            for j in (best_i - 1, best_i, best_i + 1):
                if 0 <= j < n:
                    mask[j] = True
        return mask
    for i0, i1 in bridge_spans:
        s = orig_map[max(0, min(len(orig_map) - 1, i0))]
        e = orig_map[max(0, min(len(orig_map) - 1, i1))]
        for idx in range(min(s, e), max(s, e) + 1):
            if idx < n:
                mask[idx] = True
    return mask


def smooth_road_profile(
    points_xy: list[tuple[float, float]],
    sampler: ElevationSampler,
    water_z: float | None = None,
    bridge_spans: Iterable[tuple[int, int]] = (),
    min_road_z: float | None = None,
    max_dem_deviation: float | None = None,
    bridge_crossings: Iterable[tuple[float, float]] = (),
    max_seg_len: float = 25.0,
    smooth_passes: int = 14,
) -> list[tuple[float, float, float]]:
    """Build a smoothly graded 3D road centerline, lifting bridge spans over water.

    min_road_z keeps the carriageway at or above a floor (e.g. just above the
    lake surface) so roads along the shore read as causeways instead of
    disappearing under the water plane. Bridge spans are exempt (they are
    already lifted above the water).

    max_dem_deviation clamps the smoothed profile to within that many metres
    of the natural DEM (bridge spans exempt), so the road hugs the existing
    ground and driveway tie-ins instead of floating on smoothing overshoot.

    bridge_crossings confines lifts to ±18 m of the real water crossings;
    there the floor is local ground + 1.2 m (and at least water_z + 1.0).
    """
    if len(points_xy) < 2:
        return [(x, y, sampler.sample(x, y)) for x, y in points_xy]

    pts, orig_map = _resample_polyline(points_xy, max_seg_len=max_seg_len)
    n = len(pts)
    crossings = list(bridge_crossings)
    bridge_mask = _bridge_mask(pts, orig_map, bridge_spans, crossings)

    raw_zs = [sampler.sample(x, y) for x, y in pts]
    zs = list(raw_zs)
    # Per-point bridge floors: crossings get a local floor, tagged spans the
    # old absolute water floor.
    floors: list[float | None] = [None] * n
    if crossings:
        for i in range(n):
            if bridge_mask[i]:
                f = raw_zs[i] + 1.2
                if water_z is not None:
                    f = max(f, water_z + 1.0)
                floors[i] = f
    elif water_z is not None:
        for i in range(n):
            if bridge_mask[i]:
                floors[i] = water_z + 2.5
    for i in range(n):
        if floors[i] is not None:
            zs[i] = max(zs[i], floors[i])
    if min_road_z is not None:
        for i in range(n):
            if not bridge_mask[i]:
                zs[i] = max(zs[i], min_road_z)

    # Multi-pass weighted smoothing so vertical grade jumps stay gentle for skating
    for _ in range(smooth_passes):
        nxt = list(zs)
        for i in range(1, n - 1):
            nxt[i] = 0.25 * zs[i - 1] + 0.5 * zs[i] + 0.25 * zs[i + 1]
            if floors[i] is not None:
                nxt[i] = max(nxt[i], floors[i])
            elif min_road_z is not None and not bridge_mask[i]:
                nxt[i] = max(nxt[i], min_road_z)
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

    if max_dem_deviation is not None:
        for i in range(n):
            if bridge_mask[i]:
                continue
            raw = sampler.sample(pts[i][0], pts[i][1])
            zs[i] = max(raw - max_dem_deviation, min(raw + max_dem_deviation, zs[i]))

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


_FINE_STEP_M = 6.0        # sub-cell size near roads (GLB size pass; audit-guarded)
_CLEARANCE_M = 0.10       # minimum pavement-to-terrain vertical clearance
_CLEARANCE_BAND_M = 2.5   # lateral band where terrain is forced below the road
_BLEND_BAND_M = 14.0      # outer band where the cut blends back to natural ground
# R24: rural/ditch roads (ditch_off > 0 in the graded tuple) blend over a
# wider band so the cut bank reads as a gentle grassy swale, not a steep
# V trench (jimmysims/mcleanmid/leemid foregrounds). The audit mirror
# passes the same ditch_off marker, so it exercises this scoped profile.
_RURAL_BLEND_BAND_M = 26.0
# R29 #1: rural (ditch_off) shoulder is a continuous gentle slope, not a
# carved ditch: road_z-0.10 at the paved edge (audit clearance) falling to
# road_z-0.18 at the corridor/skirt edge (3.1 m past the paved edge: 0.6 m
# ribbon shoulder + 2.5 m skirt flare), then blending to natural ground
# over the full rural band. No V kink, no flat ditch floor (the old
# +-1.05 m cosine carve to -0.45 read as a blue-grey trench in every
# rural view; GLB/audit-proved channel facets at the 6 m fine step).
_RURAL_SHOULDER_DROP_M = 0.18
_RURAL_SLOPE_M = 3.1
_SUBDIV_BAND_M = 8.0      # cells closer than this to the pavement edge get refined


def _point_seg_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 <= 1e-12:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + dx * t), py - (ay + dy * t))


def _seg_seg_dist(
    ax: float, ay: float, bx: float, by: float,
    cx: float, cy: float, dx: float, dy: float,
) -> float:
    def _cross(px, py, qx, qy, rx, ry):
        return (rx - px) * (qy - py) - (ry - py) * (qx - px)

    d1 = _cross(ax, ay, bx, by, cx, cy)
    d2 = _cross(ax, ay, bx, by, dx, dy)
    d3 = _cross(cx, cy, dx, dy, ax, ay)
    d4 = _cross(cx, cy, dx, dy, bx, by)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)):
        return 0.0
    return min(
        _point_seg_dist(ax, ay, cx, cy, dx, dy),
        _point_seg_dist(bx, by, cx, cy, dx, dy),
        _point_seg_dist(cx, cy, ax, ay, bx, by),
        _point_seg_dist(dx, dy, ax, ay, bx, by),
    )


def _seg_rect_dist(
    ax: float, ay: float, bx: float, by: float,
    x0: float, x1: float, y0: float, y1: float,
) -> float:
    if (x0 <= ax <= x1 and y0 <= ay <= y1) or (x0 <= bx <= x1 and y0 <= by <= y1):
        return 0.0
    return min(
        _seg_seg_dist(ax, ay, bx, by, x0, y0, x1, y0),
        _seg_seg_dist(ax, ay, bx, by, x1, y0, x1, y1),
        _seg_seg_dist(ax, ay, bx, by, x1, y1, x0, y1),
        _seg_seg_dist(ax, ay, bx, by, x0, y1, x0, y0),
    )


def _grade_vertex(
    x: float,
    y: float,
    z: float,
    nearby: Iterable[tuple[tuple[float, float, float], tuple[float, float, float], float, bool]],
) -> float:
    """Grade z against the local road surface, blending back to natural terrain.

    Terrain is only ever *cut* down to just below the road, never filled up
    to it: raising the ground shelf-high along the corridor buries driveways
    and makes the road look perched above its surroundings. Where the road
    sits above the natural ground, the ribbon's skirt bridges the gap.
    Uses the minimum road z among all segments within the clearance band so
    junctions, grades, and bridge decks stay uncovered.
    """
    best_d, best_rz, best_hw, best_cut = 1e9, z, 0.0, False
    best_ditch_off = 0.0
    ceiling = None
    for a, b, hw, cut_only, *rest in nearby:
        d, rz = _point_to_seg_2d(x, y, a, b)
        if d - hw < best_d - best_hw:
            best_d, best_rz, best_hw, best_cut = d, rz, hw, cut_only
            best_ditch_off = rest[0] if rest else 0.0
        if d <= hw + _CLEARANCE_BAND_M:
            if rest and rest[0]:
                # Rural shoulder slope (see _RURAL_SHOULDER_DROP_M): ditch_off
                # is road_hw + 1.15 in every caller, so the paved-edge
                # distance is d - (ditch_off - 1.15).
                edge_d = d - (rest[0] - 1.15)
                drop = _CLEARANCE_M + (_RURAL_SHOULDER_DROP_M - _CLEARANCE_M) \
                    * _smoothstep01(edge_d / _RURAL_SLOPE_M)
                cand = rz - drop
            else:
                cand = rz - _CLEARANCE_M
            ceiling = cand if ceiling is None else min(ceiling, cand)
    if ceiling is not None:
        z_out = min(z, ceiling)
    else:
        clearance_band = best_hw + _CLEARANCE_BAND_M
        blend_band = best_hw + (_RURAL_BLEND_BAND_M if best_ditch_off else _BLEND_BAND_M)
        if best_d < blend_band:
            alpha = (best_d - clearance_band) / (blend_band - clearance_band)
            alpha = max(0.0, min(1.0, alpha))
            smooth_alpha = alpha * alpha * (3.0 - 2.0 * alpha)
            target_drop = _RURAL_SHOULDER_DROP_M if best_ditch_off else _CLEARANCE_M
            target = min(z, best_rz - target_drop)
            z_out = target + (z - target) * smooth_alpha
        else:
            z_out = z
    return z_out


def extend_polyline_ends(
    pts_xyz: list[tuple[float, float, float]],
    rect: tuple[float, float, float, float],
    ext: float = 20.0,
) -> list[tuple[float, float, float]]:
    """Extend ends lying on a clip-rect boundary straight outward.

    Roads clipped at the focus-rect edge stop mid-length; grading their last
    metres needs the corridor to continue past the terrain edge so boundary
    triangles stay below the pavement.
    """
    xmin, xmax, ymin, ymax = rect

    def _on_edge(p: tuple[float, float, float]) -> bool:
        return (abs(p[0] - xmin) < 0.05 or abs(p[0] - xmax) < 0.05
                or abs(p[1] - ymin) < 0.05 or abs(p[1] - ymax) < 0.05)

    out = list(pts_xyz)
    if len(out) >= 2 and _on_edge(out[0]):
        dx, dy = out[0][0] - out[1][0], out[0][1] - out[1][1]
        ln = math.hypot(dx, dy) or 1.0
        out.insert(0, (out[0][0] + dx / ln * ext, out[0][1] + dy / ln * ext, out[0][2]))
    if len(out) >= 2 and _on_edge(out[-1]):
        dx, dy = out[-1][0] - out[-2][0], out[-1][1] - out[-2][1]
        ln = math.hypot(dx, dy) or 1.0
        out.append((out[-1][0] + dx / ln * ext, out[-1][1] + dy / ln * ext, out[-1][2]))
    return out


def bridge_mask_for_profile(
    points_xy: list[tuple[float, float]],
    n_points: int,
    bridge_spans: Iterable[tuple[int, int]],
    bridge_crossings: Iterable[tuple[float, float]] = (),
    max_seg_len: float = 25.0,
) -> list[bool]:
    """Per-resampled-point mask of bridge spans (for grading/skirt logic)."""
    pts, orig_map = _resample_polyline(points_xy, max_seg_len=max_seg_len)
    return _bridge_mask(pts, orig_map, bridge_spans, bridge_crossings)[:n_points] + \
        [False] * max(0, n_points - len(pts))


def span_index_ranges(
    points_xy: list[tuple[float, float]],
    n_points: int,
    bridge_spans: Iterable[tuple[int, int]],
    bridge_crossings: Iterable[tuple[float, float]] = (),
    max_seg_len: float = 25.0,
) -> list[tuple[int, int]]:
    """Inclusive resampled index ranges for each bridge span (deck placement)."""
    mask = bridge_mask_for_profile(points_xy, n_points, bridge_spans, bridge_crossings, max_seg_len)
    ranges: list[tuple[int, int]] = []
    start = None
    for i, m in enumerate(mask):
        if m and start is None:
            start = i
        elif not m and start is not None:
            ranges.append((start, i - 1))
            start = None
    if start is not None:
        ranges.append((start, len(mask) - 1))
    return ranges


def split_grading_by_bridge(
    points_xy: list[tuple[float, float]],
    pts_xyz: list[tuple[float, float, float]],
    bridge_spans: Iterable[tuple[int, int]],
    bridge_crossings: Iterable[tuple[float, float]] = (),
    max_seg_len: float = 25.0,
) -> tuple[list[list[tuple[float, float, float]]], list[list[tuple[float, float, float]]]]:
    """Split a graded profile into (outside-span runs, inside-span runs).

    Outside runs get normal cut/fill earthwork. Inside runs (under a deck)
    are cut-only: the ground is never filled up to the bridge, but a bank
    that rises above the deck is still cut down.
    """
    spans = list(bridge_spans)
    crossings = list(bridge_crossings)
    if not spans and not crossings:
        return [pts_xyz], []
    mask = bridge_mask_for_profile(points_xy, len(pts_xyz), spans, crossings, max_seg_len)

    def _runs(cut: bool) -> list[list[tuple[float, float, float]]]:
        # Classify by segment pairs so every point is covered: a pair with
        # either end inside a span is cut-only, a pair fully outside is fill.
        runs: list[list[tuple[float, float, float]]] = []
        run: list[tuple[float, float, float]] = []
        for i in range(len(pts_xyz) - 1):
            ok = (mask[i] or mask[i + 1]) if cut else (not mask[i] and not mask[i + 1])
            if ok:
                if not run:
                    run = [pts_xyz[i], pts_xyz[i + 1]]
                else:
                    run.append(pts_xyz[i + 1])
            else:
                if len(run) >= 2:
                    runs.append(run)
                run = []
        if len(run) >= 2:
            runs.append(run)
        return runs

    return _runs(False), _runs(True)


def split_grading_outside_bridge(
    points_xy: list[tuple[float, float]],
    pts_xyz: list[tuple[float, float, float]],
    bridge_spans: Iterable[tuple[int, int]],
) -> list[list[tuple[float, float, float]]]:
    """Split a graded profile into runs outside bridge spans (see above)."""
    return split_grading_by_bridge(points_xy, pts_xyz, bridge_spans)[0]


class GroundGrader:
    """Evaluate the final graded ground height at any point.

    Shares the exact rules used by build_adaptive_terrain_grid, so road
    skirts and audits can ask where the ground will actually end up.
    """

    CELL = 200.0

    def __init__(self, graded_roads: Iterable[tuple]) -> None:
        self.segs: list[tuple[tuple[float, float, float], tuple[float, float, float], float, bool]] = []
        self.buckets: dict[tuple[int, int], list[int]] = {}
        for entry in graded_roads:
            road_pts, width = entry[0], entry[1]
            cut_only = bool(entry[2]) if len(entry) > 2 else False
            ditch_off = float(entry[3]) if len(entry) > 3 else 0.0
            half_w = width * 0.5
            for a, b in zip(road_pts, road_pts[1:]):
                idx = len(self.segs)
                self.segs.append((a, b, half_w, cut_only, ditch_off))
                min_cx = int(math.floor((min(a[0], b[0]) - half_w - 20.0) / self.CELL))
                max_cx = int(math.floor((max(a[0], b[0]) + half_w + 20.0) / self.CELL))
                min_cy = int(math.floor((min(a[1], b[1]) - half_w - 20.0) / self.CELL))
                max_cy = int(math.floor((max(a[1], b[1]) + half_w + 20.0) / self.CELL))
                for cx in range(min_cx, max_cx + 1):
                    for cy in range(min_cy, max_cy + 1):
                        self.buckets.setdefault((cx, cy), []).append(idx)

    def nearby(self, x: float, y: float) -> list[int]:
        return self.buckets.get(
            (int(math.floor(x / self.CELL)), int(math.floor(y / self.CELL))), []
        )

    def ground_z(self, x: float, y: float, sampler: ElevationSampler) -> float:
        z = sampler.sample(x, y)
        ids = self.nearby(x, y)
        if ids:
            z = _grade_vertex(x, y, z, (self.segs[i] for i in ids))
        return z


def compute_skirt_drops(
    pts3d: list[tuple[float, float, float]],
    skirt_offset: float,
    grader: GroundGrader,
    sampler: ElevationSampler,
    fixed_drop: float,
    cap: float = 9.0,
) -> list[tuple[float, float]]:
    """Per-point, per-side skirt depths.

    Returns [(neg_lat_drop, pos_lat_drop), ...] where neg/pos are the
    -right/+right sides (road_mesh lat -skirt/+skirt). Each side's bottom
    sits at min(road_z, final ground at the skirt offset on THAT side)
    minus the 0.85 m bury margin, floored at fixed_drop and capped: a
    single symmetric drop keyed to the higher (cut) side leaves the
    downhill skirt floating over natural ground on cross-slopes (Jimmy
    Sims Trail skirt_gap failures in scripts/audit_road_terrain.py).

    Neighbor-max pass (±2 samples, per side): the skirt edge is a straight
    line between adjacent profile points, so a ground peak/void near either
    endpoint must be covered by both — otherwise terrain pokes through or
    the skirt hangs over the skirt edge between samples. Deeper bury is
    invisible (below grade).
    """
    n = len(pts3d)
    drops: list[tuple[float, float]] = []
    for i, (px, py, pz) in enumerate(pts3d):
        i0, i1 = max(0, i - 1), min(n - 1, i + 1)
        dx, dy = pts3d[i1][0] - pts3d[i0][0], pts3d[i1][1] - pts3d[i0][1]
        ln = math.hypot(dx, dy) or 1.0
        rx, ry = dy / ln, -dx / ln
        sides = []
        for s in (-1.0, 1.0):
            ground = grader.ground_z(px + rx * skirt_offset * s,
                                      py + ry * skirt_offset * s, sampler)
            sides.append(min(cap, max(fixed_drop, pz - min(pz, ground) + 0.85)))
        drops.append((sides[0], sides[1]))
    return [
        (max(drops[k][0] for k in range(max(0, i - 2), min(n, i + 3))),
         max(drops[k][1] for k in range(max(0, i - 2), min(n, i + 3))))
        for i in range(n)
    ]


def build_adaptive_terrain_grid(
    radius_m: float,
    sampler: ElevationSampler,
    graded_roads: list[tuple],
    bounds: tuple[float, float, float, float] | None = None,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, ...]]]:
    """Generate the adaptive terrain mesh graded under every road corridor.

    Cells within _SUBDIV_BAND_M of a road are refined to _FINE_STEP_M so the
    triangles between vertices can never interpolate up through the pavement;
    corridor vertices are forced below the road surface and blended back to
    the natural DEM. Mixed-resolution neighbours are stitched by pinning the
    finer edge vertices onto the coarser edge line, so the surface stays
    watertight without T-junction cracks.

    With bounds=(xmin, xmax, ymin, ymax) the mesh covers exactly that
    rectangle at 24 m core / 80 m outside steps; without bounds it keeps the
    legacy centered-square behavior at 35 m / 110 m.
    """
    if bounds is not None:
        xmin, xmax, ymin, ymax = bounds
        # Uniform 24 m over the whole focus rect: the coarse border saved
        # little (43k vs 36k verts) and mixing cell sizes produced adjacent
        # cells with different subdivision counts, whose stitched edges
        # ignored roads crossing the shared edge.
        xs = _build_axis_coords(xmin, xmax, xmin, xmax, 32.0, 32.0)
        ys = _build_axis_coords(ymin, ymax, ymin, ymax, 32.0, 32.0)
    else:
        fine_step = 35.0 if radius_m > 2000.0 else 25.0
        coarse_step = 110.0 if radius_m > 2000.0 else 40.0
        xs = _build_axis_coords(-radius_m, radius_m, -450.0, 3450.0, fine_step, coarse_step)
        ys = _build_axis_coords(-radius_m, radius_m, -3050.0, 1750.0, fine_step, coarse_step)

    grader = GroundGrader(graded_roads)
    cell_size = GroundGrader.CELL
    segs = grader.segs
    buckets = grader.buckets

    nx, ny = len(xs), len(ys)

    # Per-cell resolution: refine any cell that comes within the subdivision
    # band of a road so pavement-crossing triangles are made of graded
    # vertices only.
    ks: dict[tuple[int, int], int] = {}
    for r in range(ny - 1):
        y0, y1 = ys[r], ys[r + 1]
        for c in range(nx - 1):
            x0, x1 = xs[c], xs[c + 1]
            bx0 = int(math.floor((x0 - 30.0) / cell_size))
            bx1 = int(math.floor((x1 + 30.0) / cell_size))
            by0 = int(math.floor((y0 - 30.0) / cell_size))
            by1 = int(math.floor((y1 + 30.0) / cell_size))
            cand: set[int] = set()
            for bx in range(bx0, bx1 + 1):
                for by in range(by0, by1 + 1):
                    cand.update(buckets.get((bx, by), ()))
            k = 1
            for si in cand:
                a, b, hw, _cut, *_rest = segs[si]
                if _seg_rect_dist(a[0], a[1], b[0], b[1], x0, x1, y0, y1) - hw < _SUBDIV_BAND_M:
                    k = max(1, int(math.ceil(max(x1 - x0, y1 - y0) / _FINE_STEP_M)))
                    break
            ks[(r, c)] = k

    pos_index: dict[tuple[float, float], int] = {}
    verts: list[tuple[float, float, float]] = []

    def _vertex(x: float, y: float) -> int:
        key = (round(x, 3), round(y, 3))
        vi = pos_index.get(key)
        if vi is not None:
            return vi
        vi = len(verts)
        pos_index[key] = vi
        z = sampler.sample(x, y)
        nearby_ids = buckets.get((int(math.floor(x / cell_size)), int(math.floor(y / cell_size))))
        if nearby_ids:
            z = _grade_vertex(x, y, z, (segs[si] for si in nearby_ids))
        verts.append((x, y, z))
        return vi

    faces: list[tuple[int, ...]] = []
    for r in range(ny - 1):
        y0, y1 = ys[r], ys[r + 1]
        for c in range(nx - 1):
            x0, x1 = xs[c], xs[c + 1]
            k = ks[(r, c)]
            if k == 1:
                faces.append((_vertex(x0, y0), _vertex(x1, y0), _vertex(x1, y1), _vertex(x0, y1)))
                continue
            lattice = [
                [_vertex(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * j / k) for i in range(k + 1)]
                for j in range(k + 1)
            ]
            for j in range(k):
                for i in range(k):
                    faces.append((lattice[j][i], lattice[j][i + 1], lattice[j + 1][i + 1], lattice[j + 1][i]))

    # T-junction stitching: where a refined cell borders a coarser one, pin
    # every intermediate edge vertex (both sides) onto the shared straight
    # edge so the surface stays watertight without cracks.
    def _stitch(r0: int, c0: int, r1: int, c1: int) -> None:
        ka, kb = ks[(r0, c0)], ks[(r1, c1)]
        if ka == kb:
            return
        if r0 == r1:  # horizontal neighbours share x = xs[c0 + 1]
            xe = xs[c0 + 1]
            pa, pb = (xe, ys[r0]), (xe, ys[r0 + 1])
        else:  # vertical neighbours share y = ys[r0 + 1]
            ye = ys[r0 + 1]
            pa, pb = (xs[c0], ye), (xs[c0 + 1], ye)
        ia = pos_index.get((round(pa[0], 3), round(pa[1], 3)))
        ib = pos_index.get((round(pb[0], 3), round(pb[1], 3)))
        if ia is None or ib is None:
            return
        za, zb = verts[ia][2], verts[ib][2]
        for k in {ka, kb}:
            for t_i in range(1, k):
                t = t_i / k
                key = (round(pa[0] + (pb[0] - pa[0]) * t, 3), round(pa[1] + (pb[1] - pa[1]) * t, 3))
                vi = pos_index.get(key)
                if vi is not None:
                    vx, vy, _ = verts[vi]
                    verts[vi] = (vx, vy, za + (zb - za) * t)

    for r in range(ny - 1):
        for c in range(nx - 1):
            if c + 1 < nx - 1:
                _stitch(r, c, r, c + 1)
            if r + 1 < ny - 1:
                _stitch(r, c, r + 1, c)

    return verts, faces
