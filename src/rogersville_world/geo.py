"""Metric projection, 5-mile radius clipping, tier classification, and bridge detection."""

from __future__ import annotations

import math
from typing import Iterable

RADIUS_5_MI_M = 8047.0

_METERS_PER_DEG_LAT = 110574.0
_METERS_PER_DEG_LON_AT_EQ = 111320.0

_TIER1_NAMED_HIGHWAYS = {
    "turner lindsey",
    "turner lane",
    "hannah",
    "rose street",
    "wheeler street",
    "bank street",
    "cedar street",
    "college street",
    "magnolia",
}


def latlon_to_meters(
    lat: float,
    lon: float,
    origin_lat: float,
    origin_lon: float,
) -> tuple[float, float]:
    """Project (lat, lon) to the SCENE frame, centred on (origin_lat, origin_lon).

    The scene frame is the legacy equirectangular projection the Blender world
    was built in (hand-entered hero coordinates are in this frame). It is NOT
    UTM: scripts/audit_geodesy.py measures its divergence from EPSG:26916 — up
    to 6.9 m along Turner Lindsey Rd, up to 76 m at the 5-mile fringe.

    Authoritative data (data/world/) uses :func:`utm_project` instead, in NAD83 /
    UTM 16N. Convert between the two frames only through :func:`scene_to_utm` and
    :func:`utm_to_scene`; do not mix frames in one calculation.
    """
    x = (lon - origin_lon) * _METERS_PER_DEG_LON_AT_EQ * math.cos(math.radians(origin_lat))
    y = (lat - origin_lat) * _METERS_PER_DEG_LAT
    return (x, y)


# --- NAD83 / UTM Zone 16N (EPSG:26916), GRS80 ellipsoid -------------------
_UTM_A = 6378137.0
_UTM_F = 1.0 / 298.257222101
_UTM_E2 = _UTM_F * (2.0 - _UTM_F)
_UTM_EP2 = _UTM_E2 / (1.0 - _UTM_E2)
_UTM_K0 = 0.9996
_UTM_LAM0 = math.radians(-87.0)


def utm16n(lat: float, lon: float) -> tuple[float, float]:
    """Forward Transverse Mercator: (lat, lon) deg -> UTM 16N (E, N) meters."""
    phi = math.radians(lat)
    lam = math.radians(lon)
    sinp, cosp, tanp = math.sin(phi), math.cos(phi), math.tan(phi)
    n_ = _UTM_A / math.sqrt(1.0 - _UTM_E2 * sinp * sinp)
    t_ = tanp * tanp
    c_ = _UTM_EP2 * cosp * cosp
    a_ = (lam - _UTM_LAM0) * cosp
    e2, e4, e6 = _UTM_E2, _UTM_E2 ** 2, _UTM_E2 ** 3
    m_arc = _UTM_A * (
        (1 - e2 / 4 - 3 * e4 / 64 - 5 * e6 / 256) * phi
        - (3 * e2 / 8 + 3 * e4 / 32 + 45 * e6 / 1024) * math.sin(2 * phi)
        + (15 * e4 / 256 + 45 * e6 / 1024) * math.sin(4 * phi)
        - (35 * e6 / 3072) * math.sin(6 * phi)
    )
    x = _UTM_K0 * n_ * (a_ + (1 - t_ + c_) * a_ ** 3 / 6
                        + (5 - 18 * t_ + t_ ** 2 + 72 * c_ - 58 * _UTM_EP2) * a_ ** 5 / 120) + 500000.0
    y = _UTM_K0 * (m_arc + n_ * tanp * (a_ ** 2 / 2
                                        + (5 - t_ + 9 * c_ + 4 * c_ ** 2) * a_ ** 4 / 24
                                        + (61 - 58 * t_ + t_ ** 2 + 600 * c_ - 330 * _UTM_EP2) * a_ ** 6 / 720))
    return (x, y)


def latlon_to_utm_meters(
    lat: float, lon: float, origin_lat: float, origin_lon: float
) -> tuple[float, float]:
    """Project (lat, lon) to UTM-relative meters about (origin_lat, origin_lon)."""
    e, n = utm16n(lat, lon)
    oe, on = utm16n(origin_lat, origin_lon)
    return (e - oe, n - on)


def utm_meters_to_latlon(
    x: float, y: float, origin_lat: float, origin_lon: float
) -> tuple[float, float]:
    """Inverse of latlon_to_utm_meters (Newton iteration on the forward series)."""
    oe, on = utm16n(origin_lat, origin_lon)
    tx, ty = oe + x, on + y
    lat, lon = origin_lat, origin_lon
    for _ in range(32):
        e, n = utm16n(lat, lon)
        de, dn = tx - e, ty - n
        if abs(de) < 1e-7 and abs(dn) < 1e-7:
            break
        # Local scale factors (meters per degree) from finite differences.
        eps = 1e-6
        e_lat, n_lat = utm16n(lat + eps, lon)
        e_lon, n_lon = utm16n(lat, lon + eps)
        dlat = (de * (e_lat - e) + dn * (n_lat - n)) / ((e_lat - e) ** 2 + (n_lat - n) ** 2) * eps
        dlon = (de * (e_lon - e) + dn * (n_lon - n)) / ((e_lon - e) ** 2 + (n_lon - n) ** 2) * eps
        lat += dlat
        lon += dlon
    return (lat, lon)


# --- the project frame: NAD83 / UTM zone 16N, 1 unit = 1 metre ------------
# data/world/ (roads, buildings, trees, overview) is written in this frame,
# relative to the project origin. The Blender scene is still in the legacy
# scene frame (hand-entered hero coordinates); convert only through
# scene_to_utm / utm_to_scene so no value is ever half-converted.
PROJECT_CRS = "EPSG:26916"
PROJECT_ORIGIN_LAT = 34.848307
PROJECT_ORIGIN_LON = -87.319506
PROJECT_ORIGIN_UTM = utm16n(PROJECT_ORIGIN_LAT, PROJECT_ORIGIN_LON)


def utm_project(lat: float, lon: float) -> tuple[float, float]:
    """(lat, lon) degrees -> project metres in the UTM frame (EPSG:26916)."""
    e, n = utm16n(lat, lon)
    return (e - PROJECT_ORIGIN_UTM[0], n - PROJECT_ORIGIN_UTM[1])


def utm_unproject(x: float, y: float) -> tuple[float, float]:
    """Project metres in the UTM frame -> (lat, lon) degrees."""
    return utm_meters_to_latlon(x, y, PROJECT_ORIGIN_LAT, PROJECT_ORIGIN_LON)


def legacy_meters_to_latlon(x: float, y: float) -> tuple[float, float]:
    """Exact inverse of latlon_to_meters (the scene frame): project metres -> lat/lon."""
    lat = PROJECT_ORIGIN_LAT + y / _METERS_PER_DEG_LAT
    lon = PROJECT_ORIGIN_LON + x / (
        _METERS_PER_DEG_LON_AT_EQ * math.cos(math.radians(PROJECT_ORIGIN_LAT))
    )
    return (lat, lon)


def scene_to_utm(x: float, y: float) -> tuple[float, float]:
    """Convert a scene-frame point to the UTM project frame (same place, true UTM)."""
    lat, lon = legacy_meters_to_latlon(x, y)
    return utm_project(lat, lon)


def utm_to_scene(x: float, y: float) -> tuple[float, float]:
    """Convert a UTM project-frame point to the scene frame."""
    lat, lon = utm_unproject(x, y)
    return latlon_to_meters(lat, lon, PROJECT_ORIGIN_LAT, PROJECT_ORIGIN_LON)


def _segment_circle_t_values(
    p0: tuple[float, float],
    p1: tuple[float, float],
    radius_m: float,
) -> list[float]:
    x0, y0 = p0
    dx = p1[0] - x0
    dy = p1[1] - y0
    a = dx * dx + dy * dy
    if a <= 1e-12:
        return []
    b = 2.0 * (x0 * dx + y0 * dy)
    c = x0 * x0 + y0 * y0 - radius_m * radius_m
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        return []
    sqrt_d = math.sqrt(disc)
    ts = [(-b - sqrt_d) / (2.0 * a), (-b + sqrt_d) / (2.0 * a)]
    return sorted(t for t in ts if 0.0 < t < 1.0)


def _lerp_pt(p0: tuple[float, float], p1: tuple[float, float], t: float) -> tuple[float, float]:
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)


def clip_polyline_to_radius(
    points: list[tuple[float, float]],
    radius_m: float = RADIUS_5_MI_M,
) -> list[list[tuple[float, float]]]:
    """Clip a 2D polyline to the circle of radius_m around (0, 0)."""
    if len(points) < 2:
        return []
    r2 = radius_m * radius_m + 1e-6
    pieces: list[list[tuple[float, float]]] = []
    current: list[tuple[float, float]] = []

    def _inside(pt: tuple[float, float]) -> bool:
        return (pt[0] * pt[0] + pt[1] * pt[1]) <= r2

    for p0, p1 in zip(points, points[1:]):
        ts = _segment_circle_t_values(p0, p1, radius_m)
        sub_pts = [p0] + [_lerp_pt(p0, p1, t) for t in ts] + [p1]
        for a, b in zip(sub_pts, sub_pts[1:]):
            mid = _lerp_pt(a, b, 0.5)
            if _inside(mid):
                if not current:
                    current = [a, b]
                else:
                    if math.hypot(current[-1][0] - a[0], current[-1][1] - a[1]) > 1e-4:
                        current.append(a)
                    current.append(b)
            else:
                if len(current) >= 2:
                    pieces.append(current)
                current = []

    if len(current) >= 2:
        pieces.append(current)
    return pieces


def clip_polyline_to_rect(
    points: list[tuple[float, float]],
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
) -> list[list[tuple[float, float]]]:
    """Clip a polyline to an axis-aligned rectangle (Liang-Barsky per segment).

    Returns the inside pieces in order; used for the focused map extent
    (city limits + Turner Lindsey corridor) instead of the 5-mile circle.
    """
    pieces: list[list[tuple[float, float]]] = []
    current: list[tuple[float, float]] = []

    def _flush() -> None:
        nonlocal current
        if len(current) >= 2:
            pieces.append(current)
        current = []

    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx, dy = x1 - x0, y1 - y0
        t0, t1 = 0.0, 1.0
        ok = True
        for p, q in ((-dx, x0 - xmin), (dx, xmax - x0), (-dy, y0 - ymin), (dy, ymax - y0)):
            if abs(p) < 1e-12:
                if q < 0:
                    ok = False
                    break
            else:
                r = q / p
                if p < 0:
                    if r > t1:
                        ok = False
                        break
                    t0 = max(t0, r)
                else:
                    if r < t0:
                        ok = False
                        break
                    t1 = min(t1, r)
        if not ok or t0 > t1:
            _flush()
            continue
        a = (x0 + dx * t0, y0 + dy * t0)
        b = (x0 + dx * t1, y0 + dy * t1)
        if current and math.hypot(current[-1][0] - a[0], current[-1][1] - a[1]) <= 1e-4:
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-9:
                current.append(b)
        else:
            _flush()
            current = [a, b] if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-9 else []
    _flush()
    return pieces


def _in_tier1_zone(x: float, y: float) -> bool:
    in_turner_corridor = -400.0 <= x <= 1400.0 and -2100.0 <= y <= 1700.0
    in_downtown_us72 = 600.0 <= x <= 3400.0 and -3000.0 <= y <= -1400.0
    return in_turner_corridor or in_downtown_us72


def is_rural_turner_lindsey(name: str, points_m: Iterable[tuple[float, float]]) -> bool:
    """True for Turner Lindsey Rd segments with a rural cross-section.

    Street View shows the road north of the downtown approach (avg y > -750 m)
    as a rural two-lane: no sidewalks/curbs, grass shoulders, double-yellow
    centerline. The southern approach keeps the Tier 1 urban section.
    """
    pts = list(points_m)
    if not pts or "turner lindsey" not in (name or "").lower():
        return False
    avg_y = sum(p[1] for p in pts) / len(pts)
    return avg_y > -750.0


def is_rural_road(
    name: str,
    points_m: Iterable[tuple[float, float]],
    highway: str = "",
) -> bool:
    """True for roads audited as rural cross-sections (no sidewalks/curbs).

    Turner Lindsey north of the downtown approach (see is_rural_turner_lindsey)
    plus Coleman Drive — satellite shows a narrow unmarked rural track
    (~4-5 m, no centerline) running north from the Turner Lindsey junction.
    Lauderdale County roads are rural outside the downtown rect.
    """
    pts = list(points_m) if points_m is not None else []
    if is_rural_turner_lindsey(name, pts):
        return True
    if "coleman" in (name or "").lower():
        return True
    if "lauderdale county" in (name or "").lower():
        return not any(600.0 <= x <= 3400.0 and -3000.0 <= y <= -1400.0 for x, y in pts)
    # Far-southwest rural through-roads (McLean Dr 7781266): unclassified /
    # residential pieces reaching south of the downtown rect (min_y < -3000)
    # whose centroid sits south of the Turner corridor and west of downtown,
    # outside both Tier1 zones, with most points outside the zones. The
    # any-point Tier1 rule otherwise sidewalks the whole piece because its
    # northern tip grazes the Turner corridor at US-72. Downtown Lee St
    # (centroid inside the downtown rect) is unaffected.
    if (highway or "").lower() in ("unclassified", "residential") and pts:
        ax = sum(p[0] for p in pts) / len(pts)
        ay = sum(p[1] for p in pts) / len(pts)
        if ay < -2100.0 and ax < 600.0 and not _in_tier1_zone(ax, ay):
            outside = sum(1 for p in pts if not _in_tier1_zone(p[0], p[1]))
            if min(p[1] for p in pts) < -3000.0 and outside > len(pts) / 2:
                return True
    return False


LEE_ST_WAY_ID = 7785033
# Rose St (idx14) / Bank St (idx51) junction vertices of Lee St way 7785033,
# python-measured vs rogersville_osm.json (legacy frame).
_LEE_MID_JUNCTIONS = ((738.6, -1660.4), (2518.9, -2559.8))


def split_lee_mid_rural(points_m, way_id):
    """Split a clipped Lee St piece at its Rose/Bank junction vertices.

    Returns (points, force_rural) sub-pieces: west of Rose urban, Rose->Bank
    rural legacy (1603,-2087): no
    sidewalks/curbs, grass verges), Bank eastward urban downtown. Any other
    way, or a piece not containing both junction vertices, returns unchanged
    with force_rural=False -- blast is this one way only. A majority-point
    tier rule was rejected: 12 network pieces flip effective branch and the
    clipped Lee piece itself (63/76 pts in-zone) would stay tier1.
    """
    pts = list(points_m)
    try:
        is_lee = int(way_id) == LEE_ST_WAY_ID
    except (TypeError, ValueError):
        is_lee = False
    if not is_lee or len(pts) < 3:
        return [(pts, False)]
    idx = []
    for jx, jy in _LEE_MID_JUNCTIONS:
        i = min(range(len(pts)),
                key=lambda k: math.hypot(pts[k][0] - jx, pts[k][1] - jy))
        if math.hypot(pts[i][0] - jx, pts[i][1] - jy) > 2.0:
            return [(pts, False)]
        idx.append(i)
    rose_i, bank_i = idx
    if not (0 < rose_i < bank_i < len(pts) - 1):
        return [(pts, False)]
    return [(pts[:rose_i + 1], False),
            (pts[rose_i:bank_i + 1], True),
            (pts[bank_i:], False)]


def classify_road_tier(
    name: str,
    highway: str,
    points_m: Iterable[tuple[float, float]],
) -> str:
    """Classify a road as 'tier1' (curbed/sidewalked core) or 'tier2' (outer 5-mile road)."""
    pts = list(points_m)
    if not pts:
        return "tier2"
    lname = (name or "").lower()
    if any(k in lname for k in _TIER1_NAMED_HIGHWAYS):
        if any(_in_tier1_zone(x, y) for x, y in pts):
            return "tier1"
    if highway in ("footway", "path", "cycleway", "track", "service"):
        if all(1800.0 <= x <= 3100.0 and -2800.0 <= y <= -1500.0 for x, y in pts):
            return "tier1"
        return "tier2"
    if any(_in_tier1_zone(x, y) for x, y in pts):
        return "tier1"
    return "tier2"


def road_width_for_highway(highway: str, tier: str) -> float:
    """Return carriageway width in meters."""
    hw = (highway or "").lower()
    if hw in ("trunk", "trunk_link", "motorway"):
        return 14.0 if tier == "tier1" else 12.0
    if hw in ("primary", "primary_link", "secondary", "secondary_link"):
        return 9.5 if tier == "tier1" else 8.0
    if hw in ("tertiary", "tertiary_link", "residential"):
        return 7.2 if tier == "tier1" else 6.2
    if hw in ("service", "track", "footway", "path"):
        return 4.5
    return 6.5 if tier == "tier1" else 5.8


def _segments_intersect(
    a0: tuple[float, float],
    a1: tuple[float, float],
    b0: tuple[float, float],
    b1: tuple[float, float],
) -> bool:
    def _ccw(p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float]) -> float:
        return (p3[1] - p1[1]) * (p2[0] - p1[0]) - (p2[1] - p1[1]) * (p3[0] - p1[0])

    if max(a0[0], a1[0]) < min(b0[0], b1[0]) or max(b0[0], b1[0]) < min(a0[0], a1[0]):
        return False
    if max(a0[1], a1[1]) < min(b0[1], b1[1]) or max(b0[1], b1[1]) < min(a0[1], a1[1]):
        return False
    d1 = _ccw(a0, a1, b0)
    d2 = _ccw(a0, a1, b1)
    d3 = _ccw(b0, b1, a0)
    d4 = _ccw(b0, b1, a1)
    return ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and (
        (d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)
    )


def _seg_intersection_point(a0, a1, b0, b1):
    x1, y1 = a0
    x2, y2 = a1
    x3, y3 = b0
    x4, y4 = b1
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-12:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / den
    if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0:
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    return None


def find_bridge_crossings(
    road_points_m: list[tuple[float, float]],
    water_features_m: list[list[tuple[float, float]]],
    is_bridge_tag: bool = False,
) -> list[tuple[float, float]]:
    """Return XY points where the road actually crosses water features.

    Tagged bridges return [] (the whole span is the bridge; callers fall back
    to span-based masking). Used to confine bridge lifts/decks to the real
    crossing instead of the whole (possibly 100 m+) OSM segment containing it.
    """
    if is_bridge_tag or len(road_points_m) < 2:
        return []
    water_boxes = []
    for w in water_features_m:
        if len(w) < 2:
            continue
        xs = [p[0] for p in w]
        ys = [p[1] for p in w]
        water_boxes.append((min(xs), max(xs), min(ys), max(ys), w))
    points: list[tuple[float, float]] = []
    for a0, a1 in zip(road_points_m, road_points_m[1:]):
        ax0, ax1 = min(a0[0], a1[0]), max(a0[0], a1[0])
        ay0, ay1 = min(a0[1], a1[1]), max(a0[1], a1[1])
        for wx0, wx1, wy0, wy1, wpts in water_boxes:
            if ax1 < wx0 or wx1 < ax0 or ay1 < wy0 or wy1 < ay0:
                continue
            for b0, b1 in zip(wpts, wpts[1:]):
                hit = _seg_intersection_point(a0, a1, b0, b1)
                if hit and all(math.hypot(hit[0] - p[0], hit[1] - p[1]) > 1.0 for p in points):
                    points.append(hit)
    return points


def find_bridge_segments(
    road_points_m: list[tuple[float, float]],
    water_features_m: list[list[tuple[float, float]]],
    is_bridge_tag: bool = False,
) -> list[tuple[int, int]]:
    """Return inclusive vertex index spans (i0, i1) where road crosses water or is tagged bridge."""
    if len(road_points_m) < 2:
        return []
    if is_bridge_tag:
        return [(0, len(road_points_m) - 1)]

    # Precompute bounding boxes for water polylines to keep checks fast
    water_boxes: list[tuple[float, float, float, float, list[tuple[float, float]]]] = []
    for w in water_features_m:
        if len(w) < 2:
            continue
        xs = [p[0] for p in w]
        ys = [p[1] for p in w]
        water_boxes.append((min(xs), max(xs), min(ys), max(ys), w))

    crossing_segs: list[int] = []
    for i in range(len(road_points_m) - 1):
        a0, a1 = road_points_m[i], road_points_m[i + 1]
        ax0, ax1 = min(a0[0], a1[0]), max(a0[0], a1[0])
        ay0, ay1 = min(a0[1], a1[1]), max(a0[1], a1[1])
        crossed = False
        for wx0, wx1, wy0, wy1, wpts in water_boxes:
            if ax1 < wx0 or wx1 < ax0 or ay1 < wy0 or wy1 < ay0:
                continue
            for b0, b1 in zip(wpts, wpts[1:]):
                if _segments_intersect(a0, a1, b0, b1):
                    crossed = True
                    break
            if crossed:
                break
        if crossed:
            crossing_segs.append(i)

    if not crossing_segs:
        return []

    spans: list[tuple[int, int]] = []
    start = crossing_segs[0]
    end = crossing_segs[0] + 1
    for seg_idx in crossing_segs[1:]:
        if seg_idx <= end:
            end = seg_idx + 1
        else:
            spans.append((start, end))
            start = seg_idx
            end = seg_idx + 1
    spans.append((start, end))
    return spans
