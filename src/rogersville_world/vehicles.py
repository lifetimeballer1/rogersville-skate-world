"""Procedural archetype vehicles (sedan / crew-cab pickup / SUV).

Built from manufacturer overall dimensions (Camry-class sedan 4.9 m,
F-150-class crew pickup 5.9 m, Tahoe-class SUV 5.2 m) as extruded side
profiles — recognizable silhouettes instead of toy blobs. Local frame:
+X = front, Y = width, Z = up, origin at ground center under the body.
Pure MeshBuffer geometry (no bpy), so it is unit-testable headlessly.

Material indices are caller-supplied: mats = (body, glass, tire, dark,
chrome) slot indices into the stage's material list.
"""

from __future__ import annotations

import math

from rogersville_world.road_mesh import MeshBuffer
from rogersville_world.skate_kit import _add_box


def _face(buf: MeshBuffer, idxs: tuple[int, ...], mat_idx: int) -> None:
    buf.faces.append(idxs)
    buf.uvs.append([(0.0, 0.0)] * len(idxs))
    buf.mat_indices.append(mat_idx)


def _extrude_profile(body: MeshBuffer, profile: list[tuple[float, float]],
                     widths: list[float], mat_idx: int) -> None:
    """Extrude a closed XZ side profile across Y with per-point half-widths.

    Profile points must wind counter-clockwise in the XZ plane (positive
    signed area); side caps face -Y (first ring) and +Y (second ring).
    """
    n = len(profile)
    base = len(body.verts)
    for side in (-1.0, 1.0):
        for (x, z), w in zip(profile, widths):
            body.verts.append((x, side * w, z))
    # Perimeter surface quads (front/top/rear/bottom wrap).
    for i in range(n):
        j = (i + 1) % n
        if widths[i] == widths[j] and profile[i][1] == profile[j][1] == profile[0][1]:
            pass
        _face(body, (base + i, base + n + i, base + n + j, base + j), mat_idx)
    # Side caps (fan around each ring centroid).
    for ring_off, flip in ((0, True), (n, False)):
        cx = sum(profile[k][0] for k in range(n)) / n
        cz = sum(profile[k][1] for k in range(n)) / n
        sy = -widths[0] if ring_off == 0 else widths[0]
        ci = len(body.verts)
        body.verts.append((cx, sy, cz))
        for i in range(n):
            j = (i + 1) % n
            if flip:
                _face(body, (ci, base + ring_off + j, base + ring_off + i), mat_idx)
            else:
                _face(body, (ci, base + ring_off + i, base + ring_off + j), mat_idx)


def _wheel(body: MeshBuffer, cx: float, cy: float, cz: float,
           radius: float, width: float, mat_tire: int, mat_hub: int) -> None:
    """Cylinder wheel (axis Y): tire tread, dark annulus, chrome hub disc."""
    seg = 14
    base = len(body.verts)
    for side in (-1.0, 1.0):
        for k in range(seg):
            a = 2 * math.pi * k / seg
            body.verts.append((cx + radius * math.cos(a), cy + side * width / 2,
                               cz + radius * math.sin(a)))
    for k in range(seg):
        j = (k + 1) % seg
        _face(body, (base + k, base + seg + k, base + seg + j, base + j), mat_tire)
    # Caps: tire annulus (outer ring -> 0.52r ring) + chrome hub fan.
    for ring_off, flip in ((0, True), (seg, False)):
        sy = cy - width / 2 if ring_off == 0 else cy + width / 2
        inner_base = len(body.verts)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            body.verts.append((cx + 0.52 * radius * math.cos(a), sy,
                               cz + 0.52 * radius * math.sin(a)))
        ci = len(body.verts)
        body.verts.append((cx, sy, cz))
        for k in range(seg):
            j = (k + 1) % seg
            if flip:
                _face(body, (base + ring_off + k, base + ring_off + j,
                             inner_base + j, inner_base + k), mat_tire)
                _face(body, (ci, inner_base + j, inner_base + k), mat_hub)
            else:
                _face(body, (base + ring_off + k, inner_base + k,
                             inner_base + j, base + ring_off + j), mat_tire)
                _face(body, (ci, inner_base + k, inner_base + j), mat_hub)


def _wheels(body: MeshBuffer, xs: tuple[float, float], track_y: float,
            radius: float, width: float, mats) -> None:
    for wx in xs:
        for wy in (-track_y, track_y):
            # Dark tire + small chrome hub disc (full-face discs read as whitewalls).
            _wheel(body, wx, wy, radius, radius, width, mats[2], mats[4])


def _details(body: MeshBuffer, length: float, width: float, mats) -> None:
    """Bumpers, grille, head/taillights shared by all archetypes."""
    hl = length / 2
    _add_box(body, hl - 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20,
             "trim_arch", "concrete_wall", mats[3])
    _add_box(body, -hl + 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20,
             "trim_arch", "concrete_wall", mats[3])
    _add_box(body, hl + 0.03, 0.0, 0.58, 0.06, width * 0.45, 0.20,
             "trim_arch", "concrete_wall", mats[3])
    for sy in (-1, 1):
        _add_box(body, hl + 0.02, sy * width * 0.30, 0.60, 0.06, width * 0.24, 0.15,
                 "trim_arch", "concrete_wall", mats[4])
        _add_box(body, -hl - 0.02, sy * width * 0.30, 0.62, 0.06, width * 0.24, 0.14,
                 "trim_arch", "concrete_wall", mats[3])


def build_sedan(mats: tuple[int, int, int, int, int]) -> MeshBuffer:
    """Camry-class sedan: 4.9 x 1.85 x 1.44 m."""
    body = MeshBuffer()
    lower = [(2.45, 0.22), (2.47, 0.52), (2.30, 0.68), (1.30, 0.78),
             (-1.60, 0.76), (-2.30, 0.68), (-2.47, 0.52), (-2.45, 0.22),
             (-2.30, 0.18), (-1.86, 0.18), (-1.74, 0.46), (-1.50, 0.58),
             (-1.26, 0.46), (-1.14, 0.18), (1.14, 0.18), (1.26, 0.46),
             (1.50, 0.58), (1.74, 0.46), (1.86, 0.18), (2.30, 0.18)]
    widths = [0.84, 0.92, 0.90, 0.88, 0.88, 0.90, 0.92, 0.84] + [0.80] * 12
    _extrude_profile(body, lower, widths, mats[0])
    cabin = [(1.35, 0.78), (0.95, 1.22), (0.45, 1.42), (-0.45, 1.38),
             (-0.88, 1.12), (-1.15, 0.76)]
    _extrude_profile(body, cabin, [0.80, 0.70, 0.66, 0.66, 0.70, 0.80], mats[1])
    for _px in (-0.45, 0.45):  # body-color B-pillars break up the glass slab
        for _sy in (-1, 1):
            _add_box(body, _px, _sy * 0.70, 1.02, 0.09, 0.07, 0.60,
                     "trim_arch", "concrete_wall", mats[0])
    _add_box(body, 0.0, 0.0, 1.40, 1.05, 1.30, 0.07, "trim_arch", "concrete_wall", mats[0])
    for _sy in (-1, 1):  # side mirrors
        _add_box(body, 0.98, _sy * 0.84, 1.08, 0.08, 0.12, 0.12,
                 "trim_arch", "concrete_wall", mats[0])
    _wheels(body, (1.50, -1.50), 0.80, 0.33, 0.24, mats)
    _details(body, 4.9, 1.85, mats)
    return body


def build_pickup(mats: tuple[int, int, int, int, int]) -> MeshBuffer:
    """Crew-cab pickup: 5.9 x 2.02 x 1.90 m, open bed behind the cab."""
    body = MeshBuffer()
    lower = [(2.97, 0.38), (2.90, 0.75), (2.35, 0.92), (1.55, 1.02),
             (-0.60, 1.05), (-2.80, 1.02), (-2.97, 0.85), (-2.95, 0.30),
             (-2.80, 0.24), (-2.32, 0.24), (-2.18, 0.52), (-1.85, 0.62),
             (-1.52, 0.52), (-1.38, 0.24), (1.38, 0.24), (1.52, 0.52),
             (1.85, 0.62), (2.18, 0.52), (2.32, 0.24), (2.80, 0.24)]
    widths = [0.94, 1.0, 1.01, 1.0, 1.0, 1.0, 1.0, 0.94] + [0.90] * 12
    _extrude_profile(body, lower, widths, mats[0])
    cab = [(2.25, 1.02), (2.05, 1.55), (1.85, 1.85), (0.75, 1.82),
           (0.35, 1.55), (0.15, 1.02)]
    _extrude_profile(body, cab, [0.92, 0.84, 0.80, 0.80, 0.84, 0.92], mats[1])
    for _px in (0.95, 1.70):
        for _sy in (-1, 1):
            _add_box(body, _px, _sy * 0.84, 1.38, 0.10, 0.07, 0.78,
                     "trim_arch", "concrete_wall", mats[0])
    _add_box(body, 1.30, 0.0, 1.83, 1.15, 1.58, 0.07, "trim_arch", "concrete_wall", mats[0])
    for _sy in (-1, 1):
        _add_box(body, 2.02, _sy * 0.94, 1.48, 0.08, 0.12, 0.13,
                 "trim_arch", "concrete_wall", mats[0])
    # Open bed: dark floor + body-color walls/tailgate behind the cab.
    _add_box(body, -1.42, 0.0, 1.03, 2.85, 1.62, 0.06, "trim_roads", "asphalt_plain", mats[3])
    for sy in (-1, 1):
        _add_box(body, -1.42, sy * 0.93, 1.20, 2.95, 0.09, 0.40,
                 "trim_arch", "concrete_wall", mats[0])
    _add_box(body, -2.92, 0.0, 1.20, 0.09, 1.86, 0.40, "trim_arch", "concrete_wall", mats[0])
    _wheels(body, (1.85, -1.85), 0.86, 0.40, 0.28, mats)
    _details(body, 5.9, 2.02, mats)
    return body


def build_suv(mats: tuple[int, int, int, int, int]) -> MeshBuffer:
    """Full-size SUV: 5.2 x 2.05 x 1.90 m, long glasshouse."""
    body = MeshBuffer()
    lower = [(2.60, 0.32), (2.58, 0.62), (2.30, 0.95), (1.60, 1.10),
             (-2.45, 1.08), (-2.62, 0.95), (-2.60, 0.25), (-2.40, 0.20),
             (-2.15, 0.20), (-2.02, 0.46), (-1.70, 0.56), (-1.38, 0.46),
             (-1.25, 0.20), (1.25, 0.20), (1.38, 0.46), (1.70, 0.56),
             (2.02, 0.46), (2.15, 0.20), (2.40, 0.20)]
    widths = [0.95, 1.02, 1.0, 0.99, 0.99, 1.02, 0.95] + [0.90] * 12
    _extrude_profile(body, lower, widths, mats[0])
    glass = [(2.35, 1.10), (2.05, 1.45), (1.55, 1.82), (-1.95, 1.80),
             (-2.30, 1.62), (-2.35, 1.08)]
    _extrude_profile(body, glass, [0.92, 0.84, 0.82, 0.82, 0.86, 0.92], mats[1])
    for _px in (-1.20, 0.20, 1.50):
        for _sy in (-1, 1):
            _add_box(body, _px, _sy * 0.84, 1.42, 0.10, 0.07, 0.72,
                     "trim_arch", "concrete_wall", mats[0])
    _add_box(body, -0.20, 0.0, 1.81, 3.60, 1.62, 0.07, "trim_arch", "concrete_wall", mats[0])
    for _sy in (-1, 1):
        _add_box(body, 1.98, _sy * 0.94, 1.45, 0.08, 0.12, 0.13,
                 "trim_arch", "concrete_wall", mats[0])
    _wheels(body, (1.70, -1.70), 0.88, 0.38, 0.27, mats)
    _details(body, 5.2, 2.05, mats)
    return body


_BUILDERS = {"sedan": build_sedan, "pickup": build_pickup, "suv": build_suv}


def build_vehicle(kind: str, mats: tuple[int, int, int, int, int]) -> MeshBuffer:
    """Build one archetype vehicle buffer. mats=(body, glass, tire, dark, chrome)."""
    if kind not in _BUILDERS:
        raise ValueError(f"unknown vehicle kind {kind!r}")
    return _BUILDERS[kind](mats)
