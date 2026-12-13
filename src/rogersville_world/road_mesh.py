"""Pure-Python skateable road, curb, sidewalk, shoulder, and bridge mesh builders."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from rogersville_world.trim_atlas import get_uv_rect


@dataclass
class MeshBuffer:
    """Indexed quad/polygon mesh buffer ready for Blender or tests."""

    verts: list[tuple[float, float, float]] = field(default_factory=list)
    faces: list[tuple[int, ...]] = field(default_factory=list)
    uvs: list[list[tuple[float, float]]] = field(default_factory=list)
    mat_indices: list[int] = field(default_factory=list)


def _compute_miter_rights(
    points_xyz: list[tuple[float, float, float]],
) -> list[tuple[float, float]]:
    """Compute horizontal right-hand miter vectors at each polyline vertex."""
    n = len(points_xyz)
    tangents: list[tuple[float, float]] = []
    for i in range(n - 1):
        dx = points_xyz[i + 1][0] - points_xyz[i][0]
        dy = points_xyz[i + 1][1] - points_xyz[i][1]
        length = math.hypot(dx, dy)
        if length <= 1e-9:
            tangents.append((1.0, 0.0))
        else:
            tangents.append((dx / length, dy / length))

    rights: list[tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            tx, ty = tangents[0]
            rights.append((ty, -tx))
        elif i == n - 1:
            tx, ty = tangents[-1]
            rights.append((ty, -tx))
        else:
            t0x, t0y = tangents[i - 1]
            t1x, t1y = tangents[i]
            r0x, r0y = t0y, -t0x
            r1x, r1y = t1y, -t1x
            mx, my = r0x + r1x, r0y + r1y
            mlen = math.hypot(mx, my)
            if mlen <= 1e-6:
                rights.append((r1x, r1y))
            else:
                mx /= mlen
                my /= mlen
                dot = mx * r1x + my * r1y
                scale = 1.0 / max(0.5, dot)
                rights.append((mx * scale, my * scale))
    return rights


def _side_drops(skirt_drop, i: int) -> tuple[float, float]:
    """(neg_lat, pos_lat) skirt drops at point i: float = symmetric,
    list[float] = symmetric per-point, list[(neg, pos)] = per-side."""
    d = skirt_drop[i] if isinstance(skirt_drop, (list, tuple)) else skirt_drop
    if isinstance(d, (list, tuple)):
        return float(d[0]), float(d[1])
    return float(d), float(d)


def _extrude_profile(
    points_xyz: list[tuple[float, float, float]],
    profile_builder,
) -> MeshBuffer:
    """Extrude a left-to-right cross-section profile along points_xyz.

    profile_builder(i, n) returns list of (lateral_offset_m, dz_m) and
    strip_tiles: list of (tile_id, mat_index) for each pair (j, j+1).
    """
    buf = MeshBuffer()
    if len(points_xyz) < 2:
        return buf

    rights = _compute_miter_rights(points_xyz)
    n = len(points_xyz)
    rings: list[list[int]] = []
    sample_strip_meta: list[tuple[str, str, int]] = []

    for i, (px, py, pz) in enumerate(points_xyz):
        rx, ry = rights[i]
        offsets, strip_meta = profile_builder(i, n)
        if i == 0:
            sample_strip_meta = strip_meta
        ring: list[int] = []
        for lat, dz in offsets:
            ring.append(len(buf.verts))
            buf.verts.append((px + rx * lat, py + ry * lat, pz + dz))
        rings.append(ring)

    k = len(rings[0])
    for i in range(n - 1):
        r0 = rings[i]
        r1 = rings[i + 1]
        for j in range(k - 1):
            atlas_name, tile_id, mat_idx = sample_strip_meta[j]
            u0, v0, u1, v1 = get_uv_rect(atlas_name, tile_id)
            buf.faces.append((r0[j], r0[j + 1], r1[j + 1], r1[j]))
            buf.uvs.append([(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
            buf.mat_indices.append(mat_idx)
    return buf


def build_tier1_road_mesh(
    points_xyz: list[tuple[float, float, float]],
    road_width: float,
    sidewalk_width: float = 3.0,
    curb_height: float = 0.15,
    skirt_drop: float | list[float] | list[tuple[float, float]] = 0.60,
    center_tile: str | None = None,
) -> MeshBuffer:
    """Build Tier 1 road with asphalt markings, 0.15m curbs (curb-cut ends), and sidewalks."""
    hw = road_width * 0.5
    sw = hw + sidewalk_width
    skirt = sw + 1.2
    road_tile = center_tile or ("asphalt_double_yellow" if road_width >= 11.0 else "asphalt_dashed_yellow" if road_width >= 8.5 else "asphalt_plain")

    # Skirt strips take mat 7 (flat solid grass, no texture): their UVs are
    # trim_roads rects, and sampling any other atlas at those UVs reads as a
    # grey/blue-grey band (critic R25 #1, GLB-proved wrong-atlas sampling).
    strip_meta = [
        ("trim_roads", "curb_concrete", 7),       # left skirt -> left sidewalk outer
        ("trim_roads", "sidewalk_concrete", 0),   # left sidewalk
        ("trim_roads", "curb_concrete", 0),       # left curb face
        ("trim_roads", road_tile, 0),             # carriageway (mat_index 0)
        ("trim_roads", "curb_concrete", 0),       # right curb face
        ("trim_roads", "sidewalk_concrete", 0),   # right sidewalk
        ("trim_roads", "curb_concrete", 7),       # right sidewalk outer -> right skirt
    ]

    def _profile(i: int, n: int):
        # Taper curbs down at road endpoints to form natural curb-cut intersection ramps
        ch = 0.02 if (i == 0 or i == n - 1) else curb_height
        drop_neg, drop_pos = _side_drops(skirt_drop, i)
        offsets = [
            (-skirt, -drop_neg),
            (-sw, ch),
            (-hw - 0.12, ch),
            (-hw, 0.0),
            (hw, 0.0),
            (hw + 0.12, ch),
            (sw, ch),
            (skirt, -drop_pos),
        ]
        return offsets, strip_meta

    return _extrude_profile(points_xyz, _profile)


def build_tier2_road_mesh(
    points_xyz: list[tuple[float, float, float]],
    road_width: float,
    shoulder_width: float = 1.5,
    skirt_drop: float | list[float] | list[tuple[float, float]] = 0.8,
    center_tile: str | None = None,
    shoulder_tile: str = "curb_concrete",
    ditch: bool = False,
) -> MeshBuffer:
    """Build smooth skateable Tier 2 outer road ribbon with graded shoulders and skirt.

    center_tile/shoulder_tile override the default dashed-yellow centerline and
    concrete shoulders (e.g. rural roads: double-yellow solid + asphalt edge).
    skirt_drop may be a per-point depth list, or per-point (neg, pos) side
    tuples from compute_skirt_drops, so each skirt reaches its own side's
    graded ground on embankments, cross-slopes and at junctions.
    """
    hw = road_width * 0.5
    shw = hw + shoulder_width
    # R28 #5: ditch (rural) roads get a sloped grass apron — outer
    # bottom verts 2.5 m out from the shoulder edge at the computed
    # skirt drop (mat 7), replacing the near-vertical lip face that
    # read as a concrete channel wall. Non-ditch tier2 (paths etc.)
    # keeps the 1.5 m flare.
    skirt = shw + (2.5 if ditch else 1.5)
    road_tile = center_tile or ("asphalt_double_yellow" if road_width >= 10.0 else "asphalt_dashed_yellow")

    if ditch:
        # Rural roadside ditch: shoulder -> ditch slope -> bottom -> lip.
        # R25 #1: skirt + ditch strips take mat 7 (flat solid grass, no
        # texture sampling). Mat 5 (Mat_Terrain) sampled at these
        # trim_roads shoulder-tile UV rects read blue-grey (GLB-proved:
        # exported Mat_Terrain image is the colormap palette, not grass).
        strip_meta = ([("trim_roads", shoulder_tile, 7)] * 3
                      + [("trim_roads", shoulder_tile, 0),
                         ("trim_roads", road_tile, 0),
                         ("trim_roads", shoulder_tile, 0)]
                      + [("trim_roads", shoulder_tile, 7)] * 3)
    else:
        strip_meta = [
            ("trim_roads", shoulder_tile, 7),   # left skirt (flat grass, R25 #1)
            ("trim_roads", shoulder_tile, 0),   # left shoulder
            ("trim_roads", road_tile, 0),         # carriageway (mat_index 0)
            ("trim_roads", shoulder_tile, 0),   # right shoulder
            ("trim_roads", shoulder_tile, 7),   # right skirt (flat grass, R25 #1)
        ]

    def _profile(i: int, n: int):
        drop_neg, drop_pos = _side_drops(skirt_drop, i)
        if ditch:
            # R29 #1: shallow wide swale, monotonic slope to -0.16 at
            # shw+2.2 (terrain shoulder sits just below at -0.18, see
            # terrain_math) — replaces the -0.34 V-bottom ditch vertex
            # that read as a paved trench channel in every rural view.
            offsets = [
                (-skirt, -drop_neg),
                (-shw - 2.2, -0.16),
                (-shw - 0.9, -0.12),
                (-shw, -0.04),
                (-hw, 0.0),
                (hw, 0.0),
                (shw, -0.04),
                (shw + 0.9, -0.12),
                (shw + 2.2, -0.16),
                (skirt, -drop_pos),
            ]
        else:
            offsets = [
                (-skirt, -drop_neg),
                (-shw, -0.04),
                (-hw, 0.0),
                (hw, 0.0),
                (shw, -0.04),
                (skirt, -drop_pos),
            ]
        return offsets, strip_meta

    return _extrude_profile(points_xyz, _profile)


def build_bridge_mesh(
    points_xyz: list[tuple[float, float, float]],
    deck_width: float,
    rail_height: float = 0.9,
) -> MeshBuffer:
    """Build a skateable bridge deck with solid soffit and side barriers/guardrails."""
    hw = deck_width * 0.5
    bw = hw + 0.45
    road_tile = "asphalt_double_yellow" if deck_width >= 10.0 else "asphalt_dashed_yellow"

    strip_meta = [
        ("trim_arch", "concrete_wall", 1),   # left outer soffit -> barrier outer top
        ("trim_arch", "concrete_wall", 1),   # left barrier top
        ("trim_arch", "concrete_wall", 1),   # left barrier inner face
        ("trim_roads", road_tile, 0),        # deck carriageway
        ("trim_arch", "concrete_wall", 1),   # right barrier inner face
        ("trim_arch", "concrete_wall", 1),   # right barrier top
        ("trim_arch", "concrete_wall", 1),   # right barrier outer top -> soffit
    ]

    def _profile(i: int, n: int):
        offsets = [
            (-bw, -0.75),
            (-bw, rail_height),
            (-hw - 0.15, rail_height),
            (-hw, 0.0),
            (hw, 0.0),
            (hw + 0.15, rail_height),
            (bw, rail_height),
            (bw, -0.75),
        ]
        return offsets, strip_meta

    return _extrude_profile(points_xyz, _profile)
