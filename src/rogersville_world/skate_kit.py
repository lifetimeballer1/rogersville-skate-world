"""Parametric skate-flow prop kit and low-poly Tier 2 building/canopy archetypes."""

from __future__ import annotations

from rogersville_world.road_mesh import MeshBuffer
from rogersville_world.trim_atlas import get_uv_rect


def _add_box(
    buf: MeshBuffer,
    cx: float,
    cy: float,
    z0: float,
    sx: float,
    sy: float,
    sz: float,
    atlas_name: str,
    tile_id: str,
    mat_idx: int,
) -> None:
    hx, hy = sx * 0.5, sy * 0.5
    z1 = z0 + sz
    base = len(buf.verts)
    buf.verts.extend(
        [
            (cx - hx, cy - hy, z0),
            (cx + hx, cy - hy, z0),
            (cx + hx, cy + hy, z0),
            (cx - hx, cy + hy, z0),
            (cx - hx, cy - hy, z1),
            (cx + hx, cy - hy, z1),
            (cx + hx, cy + hy, z1),
            (cx - hx, cy + hy, z1),
        ]
    )
    u0, v0, u1, v1 = get_uv_rect(atlas_name, tile_id)
    quad_uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    box_faces = [
        (0, 3, 2, 1),  # bottom
        (4, 5, 6, 7),  # top
        (0, 1, 5, 4),  # front -y
        (1, 2, 6, 5),  # right +x
        (2, 3, 7, 6),  # back +y
        (3, 0, 4, 7),  # left -x
    ]
    for f in box_faces:
        buf.faces.append(tuple(base + idx for idx in f))
        buf.uvs.append(quad_uv)
        buf.mat_indices.append(mat_idx)


def _add_gable_roof(
    buf: MeshBuffer,
    cx: float,
    cy: float,
    z_eave: float,
    sx: float,
    sy: float,
    ridge_h: float,
    atlas_name: str,
    tile_id: str,
    mat_idx: int,
    gable_mat_idx: int | None = None,
    gable_tile_id: str | None = None,
) -> None:
    hx, hy = sx * 0.5, sy * 0.5
    base = len(buf.verts)
    buf.verts.extend(
        [
            (cx - hx, cy - hy, z_eave),
            (cx + hx, cy - hy, z_eave),
            (cx + hx, cy + hy, z_eave),
            (cx - hx, cy + hy, z_eave),
            (cx - hx, cy, z_eave + ridge_h),
            (cx + hx, cy, z_eave + ridge_h),
        ]
    )
    u0, v0, u1, v1 = get_uv_rect(atlas_name, tile_id)
    quad_uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    # Gable end walls are wall material, not roof: give them their own tile
    # UVs (roof-tile UVs made siding gables sample the dark shingle tile).
    gu0, gv0, gu1, gv1 = get_uv_rect(atlas_name, gable_tile_id or tile_id)
    tri_uv = [(gu0, gv0), (gu1, gv0), ((gu0 + gu1) * 0.5, gv1)]
    buf.faces.append((base + 0, base + 1, base + 5, base + 4))
    buf.uvs.append(quad_uv)
    buf.mat_indices.append(mat_idx)
    buf.faces.append((base + 2, base + 3, base + 4, base + 5))
    buf.uvs.append(quad_uv)
    buf.mat_indices.append(mat_idx)
    _gable_mat = mat_idx if gable_mat_idx is None else gable_mat_idx
    buf.faces.append((base + 3, base + 0, base + 4))
    buf.uvs.append(tri_uv)
    buf.mat_indices.append(_gable_mat)
    buf.faces.append((base + 1, base + 2, base + 5))
    buf.uvs.append(tri_uv)
    buf.mat_indices.append(_gable_mat)


def build_skate_handrail(
    length: float = 4.0,
    height: float = 0.75,
    slope_dz: float = 0.0,
) -> MeshBuffer:
    """Build a grindable steel handrail with 2 support posts."""
    buf = MeshBuffer()
    hx = length * 0.5
    r = 0.035
    z0_top = height
    z1_top = height + slope_dz
    base = len(buf.verts)
    buf.verts.extend(
        [
            (-hx, -r, z0_top - 2 * r), (hx, -r, z1_top - 2 * r),
            (hx, r, z1_top - 2 * r), (-hx, r, z0_top - 2 * r),
            (-hx, -r, z0_top), (hx, -r, z1_top),
            (hx, r, z1_top), (-hx, r, z0_top),
        ]
    )
    u0, v0, u1, v1 = get_uv_rect("trim_arch", "concrete_wall")
    quad_uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        buf.faces.append(tuple(base + i for i in f))
        buf.uvs.append(quad_uv)
        buf.mat_indices.append(3)

    _add_box(buf, -hx + 0.25, 0.0, 0.0, 0.06, 0.06, z0_top - r, "trim_arch", "concrete_wall", 3)
    _add_box(buf, hx - 0.25, 0.0, 0.0, 0.06, 0.06, z1_top - r, "trim_arch", "concrete_wall", 3)
    return buf


def build_skate_ledge(
    length: float = 4.0,
    width: float = 0.8,
    height: float = 0.45,
) -> MeshBuffer:
    """Build a concrete skate ledge with metal coping strip."""
    buf = MeshBuffer()
    _add_box(buf, 0.0, 0.0, 0.0, length, width, height - 0.02, "trim_arch", "concrete_wall", 1)
    _add_box(buf, 0.0, 0.0, height - 0.02, length + 0.02, width + 0.02, 0.02, "trim_arch", "roof_metal", 3)
    return buf


def build_stair_set(
    width: float = 3.0,
    step_count: int = 6,
    step_run: float = 0.40,
    step_rise: float = 0.16,
) -> MeshBuffer:
    """Build a skateable concrete stair set ascending along +X."""
    buf = MeshBuffer()
    for i in range(step_count):
        h = (i + 1) * step_rise
        cx = (i - (step_count - 1) * 0.5) * step_run
        _add_box(buf, cx, 0.0, 0.0, step_run, width, h, "trim_roads", "sidewalk_concrete", 0)
    return buf


def build_parking_block() -> MeshBuffer:
    """Build a concrete parking stop block."""
    buf = MeshBuffer()
    _add_box(buf, 0.0, 0.0, 0.0, 1.8, 0.18, 0.14, "trim_roads", "curb_concrete", 0)
    return buf


def build_bench() -> MeshBuffer:
    """Build a skateable wooden/metal park or downtown bench (0.45m seat)."""
    buf = MeshBuffer()
    _add_box(buf, -0.7, 0.0, 0.0, 0.08, 0.45, 0.41, "trim_arch", "concrete_wall", 3)
    _add_box(buf, 0.7, 0.0, 0.0, 0.08, 0.45, 0.41, "trim_arch", "concrete_wall", 3)
    _add_box(buf, 0.0, 0.0, 0.41, 1.8, 0.50, 0.04, "trim_arch", "wood_deck", 1)
    _add_box(buf, 0.0, 0.23, 0.45, 1.8, 0.05, 0.36, "trim_arch", "wood_deck", 1)
    return buf


def build_picnic_table() -> MeshBuffer:
    """Build a skateable park picnic table."""
    buf = MeshBuffer()
    _add_box(buf, 0.0, 0.0, 0.70, 2.0, 0.85, 0.05, "trim_arch", "wood_deck", 1)
    _add_box(buf, 0.0, -0.68, 0.41, 2.0, 0.28, 0.04, "trim_arch", "wood_deck", 1)
    _add_box(buf, 0.0, 0.68, 0.41, 2.0, 0.28, 0.04, "trim_arch", "wood_deck", 1)
    _add_box(buf, -0.75, 0.0, 0.0, 0.08, 1.45, 0.41, "trim_arch", "wood_deck", 1)
    _add_box(buf, 0.75, 0.0, 0.0, 0.08, 1.45, 0.41, "trim_arch", "wood_deck", 1)
    return buf


def build_light_pole(height: float = 6.5) -> MeshBuffer:
    """Build a low-poly street light pole."""
    buf = MeshBuffer()
    _add_box(buf, 0.0, 0.0, 0.0, 0.24, 0.24, 0.45, "trim_arch", "concrete_wall", 1)
    _add_box(buf, 0.0, 0.0, 0.45, 0.14, 0.14, height - 0.45, "trim_arch", "concrete_wall", 3)
    _add_box(buf, 0.45, 0.0, height - 0.12, 1.0, 0.22, 0.12, "trim_arch", "roof_metal", 3)
    return buf


def build_tier2_archetypes() -> dict[str, MeshBuffer]:
    """Return 7 lightweight (<=160 verts) reusable Tier 2 building and forest archetypes."""
    archetypes: dict[str, MeshBuffer] = {}

    # 1. Ranch house
    b = MeshBuffer()
    _add_box(b, 0.0, 0.0, 0.0, 14.0, 9.0, 3.2, "trim_arch", "window_residential", 1)
    _add_gable_roof(b, 0.0, 0.0, 3.2, 14.6, 9.6, 2.0, "trim_arch", "roof_shingle", 1)
    _add_box(b, 0.0, -5.2, 0.0, 4.5, 1.6, 0.3, "trim_arch", "concrete_wall", 1)
    archetypes["ranch_house"] = b

    # 2. Farmhouse (2-story)
    b = MeshBuffer()
    _add_box(b, 0.0, 0.0, 0.0, 12.0, 9.5, 6.0, "trim_arch", "siding_white", 1)
    _add_gable_roof(b, 0.0, 0.0, 6.0, 12.6, 10.1, 2.5, "trim_arch", "roof_metal", 1)
    _add_box(b, 0.0, -5.5, 0.0, 10.0, 2.0, 0.35, "trim_arch", "wood_deck", 1)
    archetypes["farmhouse"] = b

    # 3. Metal barn
    b = MeshBuffer()
    _add_box(b, 0.0, 0.0, 0.0, 18.0, 12.0, 4.8, "trim_arch", "siding_gray", 1)
    _add_gable_roof(b, 0.0, 0.0, 4.8, 18.6, 12.6, 3.0, "trim_arch", "roof_metal", 1)
    archetypes["metal_barn"] = b

    # 4. Commercial box
    b = MeshBuffer()
    _add_box(b, 0.0, 0.0, 0.0, 16.0, 12.0, 4.4, "trim_arch", "window_storefront", 1)
    _add_box(b, 0.0, 0.0, 4.4, 16.4, 12.4, 0.5, "trim_arch", "brick_red", 1)
    _add_box(b, 0.0, -6.7, 3.0, 15.6, 1.4, 0.25, "trim_arch", "roof_metal", 1)
    archetypes["commercial_box"] = b

    # 5. Church / civic hall
    b = MeshBuffer()
    _add_box(b, 0.0, 0.0, 0.0, 15.0, 22.0, 5.2, "trim_arch", "brick_tan", 1)
    _add_gable_roof(b, 0.0, 0.0, 5.2, 15.6, 22.6, 3.4, "trim_arch", "roof_shingle", 1)
    _add_box(b, 0.0, -8.5, 8.2, 2.0, 2.0, 5.0, "trim_arch", "siding_white", 1)
    archetypes["church_hall"] = b

    # 6. Lakeside cabin
    b = MeshBuffer()
    _add_box(b, 0.0, 0.0, 0.0, 10.0, 8.0, 3.2, "trim_arch", "wood_deck", 1)
    _add_gable_roof(b, 0.0, 0.0, 3.2, 10.6, 8.6, 2.1, "trim_arch", "roof_metal", 1)
    _add_box(b, 0.0, -5.1, 0.0, 9.5, 2.2, 0.4, "trim_arch", "wood_deck", 1)
    archetypes["lakeside_cabin"] = b

    # 7. Forest canopy mass (merged low-poly woodland strip for distant forests)
    b = MeshBuffer()
    _add_box(b, 0.0, 0.0, 0.0, 55.0, 32.0, 8.5, "trim_arch", "roof_shingle", 4)
    _add_gable_roof(b, -12.0, 0.0, 8.5, 30.0, 30.0, 5.0, "trim_arch", "roof_shingle", 4)
    _add_gable_roof(b, 14.0, 2.0, 8.5, 26.0, 26.0, 4.5, "trim_arch", "roof_shingle", 4)
    archetypes["canopy_patch"] = b

    return archetypes


# AF-005: Kenney City Kit Suburban picks (thumbnail-verified), under
# assets/imported/kenney_suburban/extracted/Models/GLB format/. Each GLB is a
# single mesh with one colormap material (no walls/roof material split), so
# they keep their own texture/materials and join a pool as separate merged
# meshes — see build_stage_tier2_instances in blender_scene.py. Values are
# (archetype-pool key, target width in metres); u is a steep-gable cottage
# whose 10 m footprint matches lakeside_cabin (10x8), the rest are ranch.
KENNEY_TIER2_PICKS: dict[str, tuple[str, float]] = {
    "n": ("ranch_house", 12.0),
    "g": ("ranch_house", 12.0),
    "a": ("ranch_house", 12.0),
    "m": ("ranch_house", 12.0),
    "h": ("ranch_house", 12.0),
    "u": ("lakeside_cabin", 10.0),
}
