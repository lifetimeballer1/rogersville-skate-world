"""Live Blender scene builder for the Rogersville, AL skateboard game world.

Evidence rule (2026-12-12): Street View and Google satellite are banned. Panoids
and "SV-verified" claims still written in the stage docstrings below are
HISTORICAL and VOID: they do not describe evidence. The stage code runs, but the
street-level appearance it encodes is class D and is being rebuilt from the
local's photos and NAIP (docs/PROVENANCE_GOOGLE.md). Geometry from OSM, Census
and USGS lidar is unaffected and remains evidence.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable

import bpy
import bmesh

from rogersville_world.geo import (
    RADIUS_5_MI_M,
    classify_road_tier,
    clip_polyline_to_radius,
    clip_polyline_to_rect,
    find_bridge_crossings,
    find_bridge_segments,
    is_rural_road,
    latlon_to_meters,
    road_width_for_highway,
    split_lee_mid_rural,
)
from rogersville_world.road_mesh import (
    MeshBuffer,
    _extrude_profile,
    build_bridge_mesh,
    build_tier1_road_mesh,
    build_tier2_road_mesh,
)
from rogersville_world.skate_kit import (
    _add_box,
    _add_gable_roof,
    build_bench,
    build_light_pole,
    build_parking_block,
    build_picnic_table,
    build_skate_handrail,
    build_skate_ledge,
    build_stair_set,
    build_tier2_archetypes,
    KENNEY_TIER2_PICKS,
)
from rogersville_world.terrain_math import (
    ElevationSampler,
    GroundGrader,
    RAISE_SWALE_BAND_M,
    RAISE_SWALE_FLOOR_Z,
    RAISE_ZONES,
    build_adaptive_terrain_grid,
    compute_skirt_drops,
    extend_polyline_ends,
    in_raise_zone,
    raised_ground_z,
    smooth_road_profile,
    span_index_ranges,
    split_grading_by_bridge,
)
from rogersville_world.trim_atlas import generate_all_trim_atlases, generate_grass_texture, get_uv_rect
from rogersville_world.vehicles import build_vehicle

COLLECTION_NAMES = [
    "00_Terrain_And_Water",
    "01_Road_Network",
    "02_Skate_Core_Landmarks",
    "03_Outer_5Mile_Instances",
    "04_Materials_And_Trim_Atlas",
]

# Master-prompt section 9 organization. Build stages write into the legacy
# collections above; organize_master_collections() remaps objects into these
# at the end of run_all (see docs/RECONSTRUCTION_CONFIDENCE.md for the
# merged-mesh limits: intersections/sidewalks/landmarks are not separable
# post-hoc and those collections stay empty until stages split buffers).
MASTER_COLLECTION_NAMES = [
    "01_TERRAIN",
    "02_MAIN_ROADS",
    "03_SECONDARY_ROADS",
    "04_INTERSECTIONS",
    "05_SIDEWALKS_AND_CURBS",
    "06_BUILDINGS",
    "07_LANDMARKS",
    "08_VEGETATION",
    "09_STREET_FURNITURE",
    "10_VEHICLES",
    "11_COLLISION_MESHES",
    "12_LIGHTING",
    "13_CAMERAS",
    "14_REFERENCE_DATA",
]
COLLISION_COLLECTION = "11_COLLISION_MESHES"
NOT_EXPORTED_COLLECTION = "glTF_not_exported"

# Focus extent (user directive 2026-12-10): Rogersville city limits + all of
# Turner Lindsey + connecting roads; everything else excluded.
FOCUS_RECT = (-700.0, 3900.0, -3500.0, 1900.0)  # xmin, xmax, ymin, ymax (project meters)
# Divided US-72 carriageways x -700..1117 (W pano (-310.6,-1678.7) west chain
# + east continuation to the merge at (1116.7,-2286.7), where lanes-5
# 562517728 begins): paired lanes=2 carriageways in OSM (no oneway tag in
# extract) with a grass median, so SV shows solid-yellow median edge +
# dashed-white lane divider + solid-white outer edge per carriageway — NO
# centre double-yellow. Centres ~22-26 m apart, tapering to 0 only at the
# merge node. Bridges 562517740/562517744 excluded (AF-071/072: decks get
# the low-curb guardrail profile, see US72_GUARDRAIL_DECK_IDS).
# Stage-1 uses asphalt_plain here: center_tile=None would fall back to the
# double-yellow width default in road_mesh (tier1 >=11m / tier2 >=10m).
DIVIDED_US72_W = frozenset({1540106924, 1540106921, 1543251863, 1540106923, 1540106919,
                            1540106927, 52254506, 562517730, 954403432, 954403433})
# Divided carriageway centrelines for the median-exclusion guard (bridge
# decks 562517740/562517744 included: the median continues across them and
# the r20 offenders sat in the bridge gap). North = NE carriageway.
US72_MEDIAN_NORTH_W = (1540106924, 562517740, 1540106921, 1543251863, 52254506, 954403432)
US72_MEDIAN_SOUTH_W = (1540106923, 562517744, 1540106919, 1540106927, 562517730, 954403433)
# AF-071/072: US-72 divided decks get a low-curb + guardrail profile here
# (build_bridge_mesh's 0.9 m solid concrete parapet read as grey walls in
# us72w yaw180/270); guardrail beam+posts are added on the decks by
# build_stage_us72tails_roads. Other bridges keep build_bridge_mesh.
US72_GUARDRAIL_DECK_IDS = frozenset({562517740, 562517744})


def _us72_median_chains(osm, lat0, lon0):
    by_id = {int(r["id"]): r for r in osm["roads"]}

    def _lines(wids):
        return [[latlon_to_meters(c[0], c[1], lat0, lon0) for c in by_id[w]["coords"]]
                for w in wids if w in by_id]

    return _lines(US72_MEDIAN_NORTH_W), _lines(US72_MEDIAN_SOUTH_W)


def _lines_dist(x, y, lines):
    best = 1e18
    for line in lines:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            dx, dy = bx - ax, by - ay
            l2 = dx * dx + dy * dy
            t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / l2))
            best = min(best, math.hypot(x - (ax + dx * t), y - (ay + dy * t)))
    return best


def _in_us72_median(x, y, chains):
    # Divided extent only (x -700..1117). Band = <13 m from BOTH centrelines:
    # centres are 21.6-26.0 m apart, paved edges at 9.3 m (tier1) / 6.8 m
    # (tier2) from centre, so <13 m both lands inside the paved-edge gap.
    # A strict <11 m band measures 0 offenders (hero poles are placed at
    # exactly 12 m offset; tier2 offender at 11.05/10.38 m) — hence 13 m.
    if not (-700.0 <= x <= 1117.0):
        return False
    north, south = chains
    return _lines_dist(x, y, north) < 13.0 and _lines_dist(x, y, south) < 13.0

# R22 pano keep-out (critic R22: cropped giant trunks/shrub blobs in pano
# foregrounds): no tree/bush placed within 12 m of any pano point.
_PANO_KEEPOUT = ((684.3, -834.5), (1603.0, -2087.0), (1039.0, -3290.0),
                (626.0, -3299.0), (-310.6, -1678.7), (3097.1, -2921.5),
                (2279.6, -3041.1))


def _near_pano(x, y, r=12.0):
    return any(math.hypot(x - px, y - py) < r for px, py in _PANO_KEEPOUT)


def _pano_in_footprint(cx, cy, sx, sy, ang, pad=12.0):
    """True if a pano point is inside the oriented footprint box or within
    pad m of its face (distance-to-rotated-box). R23 AF-058/059: the
    downtown pano sits 5-12 m from storage/garage box faces (frame-filling
    walls); python-verified no OSM box literally contains a pano point."""
    ca, sa = math.cos(ang), math.sin(ang)
    for px, py in _PANO_KEEPOUT:
        dx, dy = px - cx, py - cy
        lx, ly = dx * ca + dy * sa, -dx * sa + dy * ca
        ex = max(abs(lx) - sx / 2, 0.0)
        ey = max(abs(ly) - sy / 2, 0.0)
        if math.hypot(ex, ey) < pad:
            return True
    return False


def _add_crepe_tree(prefix, x, y, gz, col, trunk_mat, canopy_mat, flower_mat, flower_mat2=None, face_dir=None):
    """R30 #2/R31 #2: real crepe-myrtle form (replaces pink dome blobs):
    4 thin splayed trunks from one base, irregular multi-lobe dark-green
    canopy volume (6 offset lobes at varied heights), 32 small flattened
    pink flower clusters (two shades) proud of the upper AND flank
    surfaces. Returns the object count created. Materials are bpy materials."""
    from mathutils import Vector as _V
    _n = 0
    _base = _V((x, y, gz))
    for _i, (_dx, _dy) in enumerate(((-0.55, -0.25), (0.5, -0.4), (-0.15, 0.5), (0.6, 0.3))):
        _top = _V((x + _dx, y + _dy, gz + 2.7))
        _d = _top - _base
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8, radius=0.07, depth=_d.length,
            location=tuple((_base + _top) * 0.5))
        _o = bpy.context.active_object
        _o.name = f"{prefix}_Trunk_{_i}"
        _o.rotation_mode = "QUATERNION"
        _o.rotation_quaternion = _d.normalized().to_track_quat("Z", "Y")
        _o.data.materials.append(trunk_mat)
        for _c in list(_o.users_collection):
            _c.objects.unlink(_o)
        col.objects.link(_o)
        _n += 1
    # irregular multi-lobe volume (ox, oy, oz, r, scale_xy, scale_z): varied heights/radii, not one flat disc
    _lobes = ((0.0, 0.0, 3.5, 1.45, 1.25, 0.78), (-1.1, 0.5, 3.95, 1.05, 1.20, 0.80),
              (1.05, -0.4, 3.8, 1.0, 1.15, 0.75), (0.15, 0.75, 4.35, 0.85, 1.10, 0.80),
              (-0.7, -0.9, 3.75, 0.8, 1.10, 0.75), (0.9, 0.85, 4.05, 0.75, 1.05, 0.78))  # slice-9 A/B: 6 lobes vs slice-7's 4
    for _i, (_ox, _oy, _oz, _r, _sxy, _szz) in enumerate(_lobes):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=12, ring_count=8, radius=_r,
            location=(x + _ox, y + _oy, gz + _oz))
        _o = bpy.context.active_object
        _o.name = f"{prefix}_Canopy_{_i}"
        _o.scale = (_sxy, _sxy, _szz)
        _o.data.materials.append(canopy_mat)
        for _c in list(_o.users_collection):
            _c.objects.unlink(_o)
        col.objects.link(_o)
        _n += 1
    _fm2 = flower_mat2 or _make_solid_material("Mat_CrepeFlowerLight", (0.74, 0.24, 0.36, 1.0), 0.95)
    for _k in range(32):  # blossom proud on upper+flank of every lobe, two shades, varied radius
        _a = _k * 2.399963  # golden-angle spread
        if face_dir is not None and _k % 2 == 0:  # half the clusters biased to the road/pano-facing hemisphere
            _a = math.atan2(face_dir[1], face_dir[0]) + (((( _k * 41) % 10) / 10.0) - 0.5) * 3.0
        _cx, _cy, _cz, _cr, _sxy, _szz = _lobes[_k % 6]
        _phi = math.radians(-30.0 + 110.0 * (((_k * 29) % 10) / 10.0))  # elevation -30..80deg: ON the lobe surface incl. road-facing flank (slice-12; frac-of-height buried clusters inside the lobe)
        _el, _ch = math.sin(_phi), math.cos(_phi)
        _fr = (0.30 + 0.20 * (((_k * 53) % 10) / 10.0)) if (_k % 6) in (1, 2, 4, 5) else (0.17 + 0.17 * (((_k * 53) % 10) / 10.0))  # outer-lobe clusters r0.30-0.50 read at 25-40 m; inner/top r0.17-0.34
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=8, radius=_fr,
            location=(x + _cx + math.cos(_a) * _ch * _cr * _sxy * 1.03,
                      y + _cy + math.sin(_a) * _ch * _cr * _sxy * 1.03,
                      gz + _cz + _el * _cr * _szz * 1.03 + 0.02))
        _o = bpy.context.active_object
        _o.name = f"{prefix}_Flower_{_k}"
        _o.scale = (1.0, 1.0, 1.0)  # slice-7: fully round clusters (was flat pads, then 0.85)
        _o.data.materials.append(flower_mat if _k % 2 == 0 else _fm2)
        for _c in list(_o.users_collection):
            _c.objects.unlink(_o)
        col.objects.link(_o)
        _n += 1
    return _n

# Terrain/water rect (xmin, xmax, ymin, ymax): FOCUS +12 on W/S, extended
# E/N past FOCUS so the planted tail roads (Co.26 E to x~6033, Co.55 N to
# y~4442) have ground under them; FOCUS_RECT itself unchanged.
TERRAIN_RECT = (-712.0, 6100.0, -3512.0, 4500.0)


def _merge_buffers(buffers: Iterable[MeshBuffer]) -> MeshBuffer:
    merged = MeshBuffer()
    for buf in buffers:
        offset = len(merged.verts)
        merged.verts.extend(buf.verts)
        for f in buf.faces:
            merged.faces.append(tuple(offset + idx for idx in f))
        merged.uvs.extend(buf.uvs)
        merged.mat_indices.extend(buf.mat_indices)
    return merged


def _append_transformed(
    dst: MeshBuffer,
    src: MeshBuffer,
    location: tuple[float, float, float],
    rotation_z: float = 0.0,
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
) -> None:
    """Append src into dst applying object transform T * R * S (Blender object order)."""
    ca, sa = math.cos(rotation_z), math.sin(rotation_z)
    base = len(dst.verts)
    for vx, vy, vz in src.verts:
        x, y, z = vx * scale[0], vy * scale[1], vz * scale[2]
        dst.verts.append((location[0] + x * ca - y * sa, location[1] + x * sa + y * ca, location[2] + z))
    for f in src.faces:
        dst.faces.append(tuple(base + idx for idx in f))
    dst.uvs.extend(src.uvs)
    dst.mat_indices.extend(src.mat_indices)


def _get_or_create_collection(name: str, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        target_parent = parent if parent is not None else bpy.context.scene.collection
        target_parent.children.link(col)
    return col


def _link_object_exclusively(obj, target_col) -> None:
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    target_col.objects.link(obj)


# Camera/Sun live in master collections after organization; without them in
# this list the rebuild clear (which now scans master names) deletes the
# Camera, which no stage recreates.
# AF-005 tree/shrub templates: Quaternius names are placeholders filled by
# _upgrade_tree_templates(); proc_* are joined procedural variants built there.
PRESERVE_OBJECT_NAMES = (
    "dark_cypress", "dead_tree", "gothic_oak",
    "birch_1", "common_2", "common_3", "pine_2", "willow_1", "dead_snag",
    "bush_1", "bush_2", "proc_oak_a", "proc_pine_a", "proc_bush_a", "brush_wall",
    "Camera", "Rogersville_Sun",
)


def _clear_generated_collections() -> None:
    # Legacy build collections plus master collections: after
    # organize_master_collections() the previous build's objects live in the
    # master names, so a rebuild must clear those too or duplicates pile up.
    for cname in dict.fromkeys(COLLECTION_NAMES + MASTER_COLLECTION_NAMES):
        col = bpy.data.collections.get(cname)
        if col is None:
            continue
        for obj in list(col.objects):
            # Tree prototypes are source assets living in 04; never clear them,
            # otherwise a re-run of build_stage_terrain_and_roads deletes them.
            if obj.name in PRESERVE_OBJECT_NAMES:
                continue
            bpy.data.objects.remove(obj, do_unlink=True)
    for block in list(bpy.data.meshes):
        if block.users == 0:
            bpy.data.meshes.remove(block)


def ensure_collections() -> dict[str, object]:
    """Create the 5 world collections and set metric scene units."""
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    cols = {name: _get_or_create_collection(name) for name in COLLECTION_NAMES}

    # Remove default Cube if still untouched
    cube = bpy.data.objects.get("Cube")
    if cube is not None and cube.type == "MESH" and len(cube.data.vertices) == 8:
        bpy.data.objects.remove(cube, do_unlink=True)

    # Recreate the Camera if a previous organized rebuild cleared it (no
    # stage creates one; audit/render tooling resolves objects["Camera"]).
    if bpy.data.objects.get("Camera") is None:
        cam_data = bpy.data.cameras.new("Camera")
        cam_obj = bpy.data.objects.new("Camera", cam_data)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj

    # Preserve existing lightweight tree prototypes in 04_Materials_And_Trim_Atlas (hidden template)
    for tree_name in ("dark_cypress", "dead_tree", "gothic_oak",
                      "birch_1", "common_2", "common_3", "pine_2", "willow_1",
                      "dead_snag", "bush_1", "bush_2",
                      "proc_oak_a", "proc_pine_a", "proc_bush_a", "brush_wall"):
        t_obj = bpy.data.objects.get(tree_name)
        if t_obj is None and not tree_name.startswith("proc_"):
            # AF-005 Quaternius placeholder: _upgrade_tree_templates() fills it.
            # gothic_oak/dark_cypress/dead_tree used to be preserve-only, so a
            # full purge deleted them and every placement of those species
            # silently vanished (Lee north 139->83 etc). They are placeholders too.
            t_obj = bpy.data.objects.new(tree_name, bpy.data.meshes.new(tree_name))
            cols["04_Materials_And_Trim_Atlas"].objects.link(t_obj)
        if t_obj is not None:
            _link_object_exclusively(t_obj, cols["04_Materials_And_Trim_Atlas"])
            t_obj.hide_viewport = True
            t_obj.hide_render = True

    return cols


def _make_image_material(
    name: str, img_path: Path, roughness: float, specular: float = 0.25
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.extension = "REPEAT"
    img = bpy.data.images.load(str(img_path), check_existing=True)
    # check_existing matches by image NAME: a stale datablock from a reimported
    # atlas/blend can carry another file's path (Kenney colormap winning over
    # grass_ground on Mat_Terrain). Pin the path before reload so reload/pack
    # always read the requested file, never the stale datablock's.
    img.filepath_raw = str(img_path)
    img.reload()  # atlas PNGs are regenerated each build; never reuse stale packed copies
    img.pack()
    tex.image = img

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_solid_material(
    name: str,
    rgba: tuple[float, float, float, float],
    roughness: float,
    metallic: float = 0.0,
    specular: float | None = None,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    # Socket name verified against _make_image_material above (5.x naming);
    # only set when caller asks, so other solids keep the Blender default.
    if specular is not None and "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_tiled_material(name, atlas_name, tile_id, scale=4.0, roughness=0.8):
    """Image material sampling ONE atlas tile repeated `scale`x per face UV.

    Face UVs span the tile rect (0..1 of the tile); a per-fragment fract
    wrap (u' = u0 + fract((u-u0)*scale)*tile_w) re-tiles inside that rect,
    so brick courses shrink without sampling neighbouring tiles (static UV
    scaling and Mapping-node offsets patchwork — proven slices 2-3)."""
    mat = bpy.data.materials.get(name)
    if mat and mat.node_tree and any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes):
        return mat
    img = bpy.data.images.get(f"{atlas_name}.png") or next(
        (i for i in bpy.data.images if i.name.startswith(atlas_name)), None)
    if img is None:
        return _make_solid_material(name, (0.40, 0.20, 0.15, 1.0), roughness)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    u0, v0, u1, v1 = get_uv_rect(atlas_name, tile_id)
    tw, th = (u1 - u0), (v1 - v0)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["UV"], sep.inputs["Vector"])
    # per-fragment tile wrap: u' = u0 + fract((u-u0)*scale)*tw (same v) — stays inside the tile rect
    def _axis(sock, o0, twd):
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = o0
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = scale
        frc = nt.nodes.new("ShaderNodeMath"); frc.operation = "FRACT"
        mul2 = nt.nodes.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; mul2.inputs[1].default_value = twd
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"; add.inputs[1].default_value = o0
        nt.links.new(sock, sub.inputs[0]); nt.links.new(sub.outputs[0], mul.inputs[0])
        nt.links.new(mul.outputs[0], frc.inputs[0]); nt.links.new(frc.outputs[0], mul2.inputs[0])
        nt.links.new(mul2.outputs[0], add.inputs[0])
        return add.outputs[0]
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(_axis(sep.outputs["X"], u0, tw), comb.inputs["X"])
    nt.links.new(_axis(sep.outputs["Y"], v0, th), comb.inputs["Y"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.extension = "REPEAT"
    tex.image = img
    nt.links.new(comb.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_emissive_material(
    name: str,
    rgba: tuple[float, float, float, float],
    roughness: float,
    emission_strength: float,
) -> bpy.types.Material:
    """Solid Principled + emission (stained glass, fridge pane). Socket
    names guarded: 5.x uses Emission Color/Strength, older builds differ."""
    mat = _make_solid_material(name, rgba, roughness)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = rgba
    elif "Emission" in bsdf.inputs:
        bsdf.inputs["Emission"].default_value = rgba
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def create_trim_materials(atlas_dir: Path) -> list[bpy.types.Material]:
    """Create and pack export-safe Principled BSDF materials ordered by mat_index 0..7."""
    paths = generate_all_trim_atlases(atlas_dir)
    return [
        _make_image_material("Mat_Trim_Roads", paths["trim_roads"], roughness=0.86),
        _make_image_material("Mat_Trim_Arch", paths["trim_arch"], roughness=0.78),
        _make_image_material("Mat_Trim_Signs", paths["trim_signs"], roughness=0.45),
        _make_solid_material("Mat_Metal_Rail", (0.24, 0.26, 0.28, 1.0), roughness=0.28, metallic=0.85),
        _make_solid_material("Mat_Foliage_Canopy", (0.11, 0.24, 0.10, 1.0), roughness=0.92),
        # Mottled summer grass texture (tileable, world-XY UVs on the terrain
        # mesh) instead of a flat mint fill — Street View fields are patchy
        # yellow-green with dry areas.
        _make_image_material(
            "Mat_Terrain",
            generate_grass_texture(atlas_dir / "grass_ground.png"),
            roughness=0.95,
            specular=0.0,
        ),
        _make_solid_material("Mat_Water", (0.04, 0.18, 0.28, 1.0), roughness=0.08, metallic=0.05),
        # R25 #1: flat grass-green for road skirt/ditch strips (mat 7). No
        # texture: skirt UVs are trim_roads rects, which on any other atlas
        # sample wrong (blue-grey bands in critic R25).
        _make_solid_material("Mat_SkirtGrass", (0.15, 0.19, 0.07, 1.0), roughness=1.0, specular=0.0),
    ]


def _setup_sky_and_sun() -> None:
    """Blue-sky world + high summer sun (matches Street View lighting).

    Without this the scene renders under a flat grey world with the default
    light hidden from render, which washed every audit frame out. The sun
    sits south-west-ish and high; tree/house shadows fall short to the
    north-east, as in the Turner Lindsey panos.
    """
    scene = bpy.context.scene
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.18
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"  # Nishita in Blender 5.x
    sky.sun_elevation = 0.92
    sky.sun_rotation = 3.6
    sky.altitude = 300.0
    nt.links.new(sky.outputs[0], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun_obj = bpy.data.objects.get("Rogersville_Sun") or bpy.data.objects.get("Light")
    if sun_obj is None:
        sun_data = bpy.data.lights.new("Rogersville_Sun", "SUN")
        sun_obj = bpy.data.objects.new("Rogersville_Sun", sun_data)
        scene.collection.objects.link(sun_obj)
    sun_obj.name = "Rogersville_Sun"
    sun_obj.hide_render = False
    sun_obj.hide_viewport = False
    sun_obj.data.type = "SUN"
    sun_obj.data.energy = 3.0
    sun_obj.data.angle = 0.01
    sun_obj.rotation_euler = (0.95, 0.15, 0.65)
    sun_obj.location = (0.0, 0.0, 50.0)
    # Nishita sky luminance runs hot; pull exposure down so whites/greens
    # hold saturation like the Street View panos instead of blowing to mint.
    scene.view_settings.exposure = -0.25

    # NOTE: procedural cumulus blobs were tried twice (SV rounds 3-4) and
    # removed — faceted discs/blobs read worse than the clean Nishita
    # gradient sky, which is also the look behind the TL 8/10 verdict.


def _fix_imported_materials() -> int:
    """Repair FBX-imported materials (Quaternius trees): Alpha was imported
    as 0.0 with hashed blending, making every imported tree invisible in
    render and in the exported GLB. Also drop orphan Normal Map nodes
    (no image linked). Returns the number of materials fixed."""
    fixed = 0
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        changed = False
        for node in list(mat.node_tree.nodes):
            if node.type == "NORMAL_MAP" and not node.inputs["Color"].links:
                for link in list(mat.node_tree.links):
                    if link.to_node.type == "BSDF_PRINCIPLED" and link.to_socket.name == "Normal":
                        mat.node_tree.links.remove(link)
                mat.node_tree.nodes.remove(node)
                changed = True
            elif node.type == "BSDF_PRINCIPLED" and "Alpha" in node.inputs:
                if not node.inputs["Alpha"].links and node.inputs["Alpha"].default_value < 0.01:
                    node.inputs["Alpha"].default_value = 1.0
                    changed = True
        if changed:
            mat.blend_method = "OPAQUE"
            fixed += 1
        # Deepen imported foliage/wood solids: the FBX palette renders pale
        # sage/mauve under the sky; Street View trees are saturated summer
        # green with dark brown trunks. Idempotent absolute values.
        for node in mat.node_tree.nodes:
            if node.type != "BSDF_PRINCIPLED" or node.inputs["Base Color"].links:
                continue
            if mat.name.startswith("DarkGreen"):
                node.inputs["Base Color"].default_value = (0.028, 0.075, 0.02, 1.0)
            elif mat.name.startswith("Green"):
                node.inputs["Base Color"].default_value = (0.05, 0.12, 0.03, 1.0)
            elif mat.name.startswith("Wood"):
                node.inputs["Base Color"].default_value = (0.08, 0.045, 0.032, 1.0)
    return fixed


def _apply_lot_atlas_textures(project_root: Path) -> None:
    """Give hero-lot siding/metal-roof materials the trim_arch atlas texture.

    Lot faces are built with _add_box UVs pointing at atlas subrects
    (siding_white / roof_metal tiles), but their materials were flat solids,
    so houses rendered as blank white/grey blocks. Sampling the atlas makes
    siding courses and metal seams read at pano distance. Brown shingle and
    glass stay solid (the atlas shingle tile is grey, glass tile would
    squeeze four mini-windows into each window face). Idempotent: skips
    materials already image-driven.
    """
    atlas = project_root / "assets" / "textures" / "trim_arch.png"
    if not atlas.exists():
        return
    for mat_name, roughness in (("Mat_Lot_Siding", 0.85), ("Mat_Lot_RoofMetal", 0.55)):
        mat = bpy.data.materials.get(mat_name)
        if mat is None or not mat.node_tree:
            continue
        if any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes):
            continue
        img = bpy.data.images.load(str(atlas), check_existing=True)
        img.reload()
        img.pack()
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = roughness
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.extension = "REPEAT"
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])


def mesh_buffer_to_object(
    name: str,
    buf: MeshBuffer,
    materials: list[bpy.types.Material],
    collection,
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    rotation_z: float = 0.0,
) -> bpy.types.Object:
    """Create a Blender mesh object from a MeshBuffer and link to collection."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(buf.verts, [], buf.faces)
    for m in materials:
        mesh.materials.append(m)

    if buf.uvs and len(buf.uvs) == len(mesh.polygons):
        uv_layer = mesh.uv_layers.new(name="UVMap")
        for poly_idx, poly in enumerate(mesh.polygons):
            face_uvs = buf.uvs[poly_idx]
            poly.material_index = buf.mat_indices[poly_idx] if poly_idx < len(buf.mat_indices) else 0
            for k, loop_idx in enumerate(poly.loop_indices):
                uv_layer.data[loop_idx].uv = face_uvs[k % len(face_uvs)]
    elif buf.mat_indices:
        for poly_idx, poly in enumerate(mesh.polygons):
            poly.material_index = buf.mat_indices[poly_idx]

    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = (0.0, 0.0, rotation_z)
    collection.objects.link(obj)
    return obj


def _load_project_data(project_root: Path) -> tuple[dict, dict, ElevationSampler]:
    osm = json.loads((project_root / "data" / "rogersville_osm.json").read_text(encoding="utf-8"))
    elev = json.loads((project_root / "data" / "rogersville_elevation.json").read_text(encoding="utf-8"))
    return osm, elev, ElevationSampler(elev)


def _turner_lindsey_profile(osm: dict, sampler: ElevationSampler) -> list[tuple[float, float, float]]:
    """Turner Lindsey 3D profile with the same settings as the road stage."""
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    water_lines_m = []
    for w in osm["water"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in w["coords"]]
        for cp in clip_polyline_to_rect(pts, *FOCUS_RECT):
            water_lines_m.append(cp)
    out: list[tuple[float, float, float]] = []
    for r in osm["roads"]:
        if "turner lindsey" not in (r.get("name") or "").lower():
            continue
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        for cp in clip_polyline_to_rect(pts, *FOCUS_RECT):
            spans = find_bridge_segments(cp, water_lines_m, is_bridge_tag=bool(r.get("bridge")))
            crossings = find_bridge_crossings(cp, water_lines_m, is_bridge_tag=bool(r.get("bridge")))
            if spans or crossings:
                out += smooth_road_profile(cp, sampler, water_z=-32.1, bridge_spans=spans,
                                           bridge_crossings=crossings, max_dem_deviation=0.20,
                                           max_seg_len=10.0, smooth_passes=5)
            else:
                out += smooth_road_profile(cp, sampler, max_dem_deviation=0.20,
                                           max_seg_len=10.0, smooth_passes=5)
    return out


def _drive_base_z(mx_: float, my_: float, sampler: ElevationSampler,
                  tl_prof: list[tuple[float, float, float]], along: float = 0.0,
                  flush: bool = False) -> float:
    """Driveway chunk base height: natural ground, except the entrance
    apron which sits flush at Turner Lindsey road level. Later segments
    are capped at road level + a 10% entrance grade allowance so the ribbon
    climbs out of the cut gradually instead of stepping."""
    raw = sampler.sample(mx_, my_)
    if not tl_prof:
        return raw - 0.04
    best_d, best_z = 1e18, 0.0
    for px, py, pz in tl_prof:
        d = math.hypot(px - mx_, py - my_)
        if d < best_d:
            best_d, best_z = d, pz
    if best_d >= 25.0:
        return raw - 0.04
    if flush:
        if best_d >= 8.0:
            return raw - 0.04
        return best_z - 0.05
    limit = best_z + 0.02 + 0.10 * along
    return min(raw, limit) - 0.04


# Modeled Turner Lindsey driveway corridors (path, width). Mirrors the
# _drive_path calls in the lot stages below — keep in sync. Stage 1 grades
# and subdivides the terrain under these so ribbons sit on the mesh.
DRIVE_CORRIDORS: list[tuple[list[tuple[float, float]], float]] = [
    ([(103.5, -657.8), (110.0, -666.0), (114.0, -676.0)], 3.6),
    ([(21.2, -624.5), (16.0, -618.0), (14.0, -600.0), (15.0, -585.0)], 3.8),
    ([(96.4, -645.5), (95.0, -615.0), (94.0, -595.0), (97.0, -582.0)], 3.8),
    ([(223.6, -696.3), (220.0, -705.0), (216.0, -712.0)], 3.6),
    ([(328.7, -729.1), (338.0, -745.0), (340.0, -765.0), (335.0, -785.0), (325.0, -795.0)], 3.8),
    ([(325.0, -795.0), (323.0, -786.0), (322.0, -781.0)], 3.6),
    ([(362.9, -729.0), (368.0, -712.0), (366.0, -695.0)], 3.8),
    ([(687.6, -831.5), (688.0, -810.0), (688.0, -800.0)], 2.2),  # AF-051: narrowed with the tl_south drive (was 3.8)
    ([(688.0, -800.0), (692.0, -785.0), (694.0, -775.0)], 2.4),  # R31 #6: grading width follows the 1.8 m pale drive + skirts (was 3.6)
    ([(587.8, -799.5), (588.0, -780.0), (587.0, -770.0)], 3.8),
    ([(537.5, -793.8), (540.0, -810.0), (541.0, -825.0), (541.0, -832.0)], 3.8),
    ([(516.9, -787.3), (518.0, -810.0), (518.0, -830.0)], 3.6),
    ([(459.5, -769.5), (461.0, -800.0), (461.0, -825.0)], 3.8),
    ([(-24.0, -623.0), (-15.0, -638.0), (-2.0, -652.0), (12.0, -663.0), (18.0, -668.0)], 4.2),
    ([(12.0, -664.0), (2.0, -672.0), (-6.0, -679.0)], 3.8),
    ([(1114.8, -899.0), (1135.8, -917.6), (1160.3, -931.3)], 3.8),
    ([(1114.5, -885.2), (1147.1, -880.0), (1178.2, -868.9)], 3.6),
    ([(1076.0, -853.9), (1079.0, -835.6), (1076.1, -817.3)], 3.8),
    ([(1079.0, -835.6), (1066.0, -818.3), (1063.1, -782.6)], 3.4),
    ([(1023.8, -853.8), (1026.8, -836.8), (1023.9, -819.8)], 3.8),
    ([(876.4, -860.8), (872.7, -890.0), (875.1, -919.3)], 3.8),
    ([(810.1, -859.3), (806.6, -882.7), (809.0, -906.3)], 3.6),
    ([(808.1, -859.3), (807.6, -881.9)], 3.4),
    ([(780.7, -858.6), (780.0, -869.5)], 4.2),
    ([(758.3, -857.0), (753.4, -876.5), (754.4, -896.5)], 3.6),
    ([(367.8, -730.4), (379.1, -702.7), (384.7, -673.3)], 3.8),
    ([(-55.0, -605.1), (-46.6, -577.6), (-44.1, -548.9)], 4.2),
    ([(-5.2, 710.2), (17.7, 702.7), (41.7, 701.1)], 3.8),
    ([(0.5, 798.1), (21.2, 795.5), (41.9, 798.8)], 3.6),
    ([(-7.3, 855.1), (14.4, 860.3)], 3.4),
    ([(-46.2, 1205.6), (-60.5, 1205.3)], 3.6),
    ([(-60.5, 1205.3), (-68.1, 1210.7), (-89.9, 1207.5)], 3.2),
    ([(-46.8, 1238.6), (-60.6, 1237.9)], 3.6),
    ([(-53.8, 1514.5), (-70.2, 1513.9)], 3.6),
    ([(-54.1, 1537.9), (-67.8, 1540.9), (-81.5, 1537.8)], 3.4),
    ([(-54.3, 1560.4), (-74.8, 1560.2)], 3.4),
    ([(-44.6, 1586.1), (-37.9, 1603.7)], 3.8),
    ([(-37.9, 1603.7), (-27.3, 1609.6), (-15.3, 1636.2)], 3.4),
]


def _add_drive_ribbon(
    detail,
    path_pts: list[tuple[float, float]],
    width: float,
    first_w: float | None,
    sampler: ElevationSampler,
    tl_prof: list[tuple[float, float, float]],
    mat_idx: int,
    along_offset: float = 0.0,
    flush_all: bool = False,
) -> None:
    """Append a continuous driveway ribbon to a MeshBuffer.

    Stations every ~2 m along the path (plus the path vertices), top height
    from _drive_base_z sampled per edge so the surface hugs the ground, with
    0.55 m skirts down both sides. The entrance flare tapers from the capped
    first width to the normal width over the first 6 m.
    """
    if len(path_pts) < 2:
        return
    first_capped = min(first_w, width + 0.5) if first_w else width

    # Densify: stations with (along, seg_i, along_in_seg, x, y)
    stations: list[tuple[float, int, float, float, float]] = []
    cum = along_offset
    for seg_i, ((ax_, ay_), (bx_, by_)) in enumerate(zip(path_pts, path_pts[1:])):
        seg_len = math.hypot(bx_ - ax_, by_ - ay_)
        n = max(1, math.ceil(seg_len / 2.0))
        for k in range(n):
            t = k / n
            stations.append((cum + t * seg_len, seg_i, t * seg_len,
                             ax_ + (bx_ - ax_) * t, ay_ + (by_ - ay_) * t))
        cum += seg_len
    stations.append((cum, len(path_pts) - 2, math.hypot(path_pts[-1][0] - path_pts[-2][0],
                                                        path_pts[-1][1] - path_pts[-2][1]),
                     path_pts[-1][0], path_pts[-1][1]))

    u0, v0, u1, v1 = get_uv_rect("trim_roads", "sidewalk_concrete")
    rings: list[tuple[int, int, int, int]] = []
    for idx, (along, seg_i, along_seg, sx, sy) in enumerate(stations):
        i_prev = max(0, idx - 1)
        i_next = min(len(stations) - 1, idx + 1)
        dx = stations[i_next][3] - stations[i_prev][3]
        dy = stations[i_next][4] - stations[i_prev][4]
        ln = math.hypot(dx, dy) or 1.0
        rx, ry = dy / ln, -dx / ln  # right-hand direction of travel
        if seg_i == 0 and first_w:
            w_here = first_capped + (width - first_capped) * min(1.0, along_seg / 2.0)
        else:
            w_here = width
        hw = w_here / 2
        lx_, ly_ = sx + rx * hw, sy + ry * hw
        rx_, ry_ = sx - rx * hw, sy - ry * hw
        flush = flush_all or (seg_i == 0 and along_seg < 3.0)
        top_off = 0.03 if flush_all else (0.06 if flush else 0.16)  # MODEL-LOOP AF-414: flush drives hug the graded ground instead of floating 0.26 m proud
        top_l = _drive_base_z(lx_, ly_, sampler, tl_prof, along, flush=flush) + top_off
        top_r = _drive_base_z(rx_, ry_, sampler, tl_prof, along, flush=flush) + top_off
        lbx, lby = lx_ + rx * 0.3, ly_ + ry * 0.3
        rbx, rby = rx_ - rx * 0.3, ry_ - ry * 0.3

        def _skirt_bottom(bx_, by_, top_):
            gb = sampler.sample(bx_, by_)
            bd, bz = 1e18, 0.0
            for px, py, pz in tl_prof:
                dd = math.hypot(px - bx_, py - by_)
                if dd < bd:
                    bd, bz = dd, pz
            if bd < 11.0:
                gb = min(gb, bz - 0.1)
            # Clamp skirt depth: deep/wide skirts read as loose triangles at
            # drive entrances in pano views. 0.25-0.40 m band hugs the edge;
            # flush drives use a shallow 0.04-0.14 m band (no side walls).
            _sk_lo, _sk_hi = (0.04, 0.14) if flush_all else (0.25, 0.40)
            return max(top_ - _sk_hi, min(top_ - _sk_lo, gb - 0.15))

        base = len(detail.verts)
        detail.verts.extend([
            (lx_, ly_, top_l), (rx_, ry_, top_r),
            (lbx, lby, _skirt_bottom(lbx, lby, top_l)),
            (rbx, rby, _skirt_bottom(rbx, rby, top_r)),
        ])
        rings.append((base, base + 1, base + 2, base + 3))
    for (l0, r0, l0b, r0b), (l1, r1, l1b, r1b) in zip(rings, rings[1:]):
        detail.faces.append((l0, l1, r1, r0))
        detail.uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        detail.mat_indices.append(mat_idx)
        detail.faces.append((r0, r1, r1b, r0b))
        detail.uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        detail.mat_indices.append(mat_idx)
        detail.faces.append((l0, l0b, l1b, l1))
        detail.uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        detail.mat_indices.append(mat_idx)
    # End caps: close the ribbon ends. Without them the open transverse end
    # + skirt faces read as detached triangles head-on at entrances.
    if rings:
        l0, r0, l0b, r0b = rings[0]
        detail.faces.append((l0, r0, r0b, l0b))
        detail.uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        detail.mat_indices.append(mat_idx)
        l1, r1, l1b, r1b = rings[-1]
        detail.faces.append((l1, l1b, r1b, r1))
        detail.uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        detail.mat_indices.append(mat_idx)


def _tree_palette() -> dict:
    """Flat tree materials at the _fix_imported_materials palette values
    (FBX Wood/Green/DarkGreen after deepening), so procedural template
    bodies match the untouched FBX templates (birch/willow/dead)."""
    return {
        "bark": _make_solid_material("Mat_Tree_Bark", (0.08, 0.045, 0.032, 1.0), 0.95),
        "leaf_dark": _make_solid_material("Mat_Tree_LeafDark", (0.028, 0.075, 0.02, 1.0), 0.95),
        "leaf": _make_solid_material("Mat_Tree_Leaf", (0.05, 0.12, 0.03, 1.0), 0.95),
        "pine": _make_solid_material("Mat_Tree_Pine", (0.035, 0.085, 0.04, 1.0), 0.95),
    }


def _ttube(parts, name, p1, p2, r1, r2, mat, sides=7):
    """Tapered flat-shaded tube between two points (limb/trunk/stem)."""
    from mathutils import Vector as _V
    _a, _b = _V(p1), _V(p2)
    _d = _b - _a
    bpy.ops.mesh.primitive_cone_add(
        vertices=sides, radius1=r1, radius2=r2, depth=_d.length,
        location=tuple((_a + _b) * 0.5))
    _o = bpy.context.active_object
    _o.name = name
    _o.rotation_mode = "QUATERNION"
    _o.rotation_quaternion = _d.normalized().to_track_quat("Z", "Y")
    _o.data.materials.append(mat)
    for _p in _o.data.polygons:
        _p.use_smooth = False
    parts.append(_o)
    return _o


def _tblob(parts, name, center, radius, mat, rng, sz=0.7, sy=1.0, jitter=0.13):
    """Flattened jittered icosphere canopy blob (scale baked into verts)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius, location=center)  # slice-9 anti-blocky: subdiv 2 (was 1)
    _o = bpy.context.active_object
    _o.name = name
    for _v in _o.data.vertices:
        _k = 1.0 + rng.uniform(-jitter, jitter)
        _v.co = (_v.co.x * _k, _v.co.y * _k * sy, _v.co.z * _k * sz)
    _o.data.materials.append(mat)
    for _p in _o.data.polygons:
        _p.use_smooth = True  # slice-9 anti-blocky: smooth canopy normals (was flat-shaded gem facets)
    parts.append(_o)
    return _o


def _tcone(parts, name, center, radius, depth, mat, rng, tilt=0.08):
    """Flattened whorl disc: low cone with seeded radial jitter + droop tilt."""
    bpy.ops.mesh.primitive_cone_add(
        vertices=9, radius1=radius, radius2=radius * 0.30, depth=depth, location=center)
    _o = bpy.context.active_object
    _o.name = name
    _o.rotation_euler = (rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt),
                         rng.uniform(0.0, 3.14))
    for _v in _o.data.vertices:
        _k = 1.0 + rng.uniform(-0.09, 0.09)
        _v.co = (_v.co.x * _k, _v.co.y * _k, _v.co.z)
    _o.data.materials.append(mat)
    for _p in _o.data.polygons:
        _p.use_smooth = False
    parts.append(_o)
    return _o


def _proc_oak_parts(name, seed, height=4.49, spread=1.0):
    """Broadleaf oak at the FBX template scale (4.49 m; placements scale
    1.4-3.1x to 9-14 m): leaning tapered trunk, 4 limbs up-out into a
    5-blob flattened canopy, dark underside blob. Origin at ground."""
    import random as _random
    rng = _random.Random(seed)
    m = _tree_palette()
    parts: list = []
    _lean = (rng.uniform(-0.25, 0.35), rng.uniform(-0.2, 0.2))
    _pts = [(0.0, 0.0, -0.05),
            (_lean[0] * 0.4, _lean[1] * 0.4, height * 0.34),
            (_lean[0], _lean[1], height * 0.56)]
    for _i in range(2):
        _ttube(parts, f"{name}_Trunk{_i}", _pts[_i], _pts[_i + 1],
               (0.22, 0.16)[_i], (0.16, 0.11)[_i], m["bark"], sides=7)
    _top = _pts[2]
    _ends = []
    for _i in range(4):
        _az = _i * 1.62 + rng.uniform(-0.5, 0.5)
        _run = rng.uniform(1.05, 1.45) * spread
        _base = (_top[0] * rng.uniform(0.3, 0.8), _top[1] * rng.uniform(0.3, 0.8),
                 height * rng.uniform(0.38, 0.54))
        _end = (_base[0] + math.cos(_az) * _run, _base[1] + math.sin(_az) * _run,
                _base[2] + rng.uniform(0.35, 0.75))
        _ttube(parts, f"{name}_Limb{_i}", _base, _end, 0.065, 0.028, m["bark"], sides=6)
        _ends.append(_end)
    _tblob(parts, f"{name}_CanopyTop",
           (_top[0] + rng.uniform(-0.15, 0.15), _top[1] + rng.uniform(-0.15, 0.15),
            height - 0.72), 1.12 * spread, m["leaf"], rng, sz=0.72)
    _tblob(parts, f"{name}_CanopyMid",
           (_top[0] + rng.uniform(-0.3, 0.3), _top[1] + rng.uniform(-0.3, 0.3),
            height * 0.72), 0.95 * spread, m["leaf_dark"], rng, sz=0.68)
    for _i, _e in enumerate(_ends):
        _tblob(parts, f"{name}_Canopy{_i}",
               (_e[0] + rng.uniform(-0.1, 0.1), _e[1] + rng.uniform(-0.1, 0.1),
                _e[2] + rng.uniform(0.0, 0.22)),
               rng.uniform(0.9, 1.12) * spread, m["leaf"] if _i % 2 else m["leaf_dark"],
               rng, sz=rng.uniform(0.64, 0.78))
    _tblob(parts, f"{name}_CanopyUnder",
           (_top[0] + rng.uniform(-0.35, 0.35), _top[1] + rng.uniform(-0.35, 0.35),
            height * 0.58), 0.98 * spread, m["leaf_dark"], rng, sz=0.55)
    return parts


def _proc_pine_parts(name, seed, height=4.07, narrow=1.0):
    """Pine at the FBX template scale (4.07 m): straight tapered trunk,
    6 offset/tilted whorl discs (not a smooth cone stack), top spike."""
    import random as _random
    rng = _random.Random(seed)
    m = _tree_palette()
    parts: list = []
    _lean = rng.uniform(-0.12, 0.12)
    _ttube(parts, f"{name}_Trunk", (0.0, 0.0, -0.05), (_lean, 0.0, height * 0.97),
           0.15, 0.045, m["bark"], sides=7)
    for _i in range(6):
        _r = (1.28 - _i * 0.19) * narrow * rng.uniform(0.82, 1.18)
        _tcone(parts, f"{name}_Whorl{_i}",
               (_lean * (0.3 + _i * 0.14) + rng.uniform(-0.2, 0.2) * narrow,
                rng.uniform(-0.18, 0.18) * narrow, 1.42 + _i * 0.44),
               _r, 0.30, m["pine"], rng, tilt=0.10 + 0.02 * (5 - _i))
    _tcone(parts, f"{name}_Spike", (_lean, 0.0, height - 0.24), 0.13, 0.42,
           m["pine"], rng, tilt=0.03)
    return parts


def _proc_bush_parts(name, seed):
    """Understory clump at the FBX bush scale (~1.2 m tall, ~1.6 m wide,
    kept within 20%): 5 stems into 7 small two-tone blobs."""
    import random as _random
    rng = _random.Random(seed)
    m = _tree_palette()
    parts: list = []
    _centers = []
    for _i in range(8):
        _a = _i * 2.399963 + rng.uniform(-0.4, 0.4)  # golden-angle spread
        _rad = 0.52 * math.sqrt((_i + 0.5) / 8.0) * rng.uniform(0.7, 1.15) if _i else 0.0
        _centers.append((math.cos(_a) * _rad, math.sin(_a) * _rad,
                         rng.uniform(0.40, 0.72) if _i else 0.90))
    for _i, _c in enumerate(_centers):
        if _i < 5:
            _ttube(parts, f"{name}_Stem{_i}", (0.0, 0.0, -0.02),
                   (_c[0] * 0.8, _c[1] * 0.8, _c[2] - 0.15), 0.035, 0.02, m["bark"], sides=5)
        _tblob(parts, f"{name}_Blob{_i}", _c, rng.uniform(0.40, 0.54),
               m["leaf"] if _c[2] > 0.62 else m["leaf_dark"], rng,
               sz=rng.uniform(0.65, 0.8))
    return parts


def _proc_brush_wall_parts(name, seed):
    """NEW hedge segment, built at literal size (6 m along X, 1.2 m tall,
    ~1.2 m deep): stem row + 5 overlapping blobs. Not template-scaled;
    placement loops that consume it must scale 1.0."""
    import random as _random
    rng = _random.Random(seed)
    m = _tree_palette()
    parts: list = []
    for _i, _x in enumerate((-2.2, -1.1, 0.0, 1.1, 2.2)):
        _cx = _x + rng.uniform(-0.15, 0.15)
        _cy = rng.uniform(-0.18, 0.18)
        _r = rng.uniform(0.80, 0.92)
        _cz = 1.2 - _r * 0.72 + rng.uniform(-0.05, 0.08)
        _ttube(parts, f"{name}_Stem{_i}", (_cx, _cy, -0.02), (_cx, _cy, _cz - 0.35),
               0.04, 0.025, m["bark"], sides=5)
        _tblob(parts, f"{name}_Blob{_i}", (_cx, _cy, _cz), _r,
               m["leaf"] if _i % 2 else m["leaf_dark"], rng, sz=0.72, sy=0.72, jitter=0.08)
    for _i, _x in enumerate((-1.65, -0.55, 0.55, 1.65)):  # underside fill
        _tblob(parts, f"{name}_Fill{_i}",
               (_x + rng.uniform(-0.1, 0.1), rng.uniform(-0.22, 0.22), 0.42),
               rng.uniform(0.48, 0.56), m["leaf_dark"], rng, sz=0.7, sy=0.8, jitter=0.08)
    return parts


def _install_proc_template(tmpl, parts, mesh_name) -> None:
    """Join parts into one mesh (origin at world 0,0,0 = ground centre,
    matching the FBX/proc_* template convention) and assign to tmpl."""
    bpy.ops.object.select_all(action="DESELECT")
    for _p in parts:
        _p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    _joined = parts[0]
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR", center="MEDIAN")
    _joined.data.name = mesh_name
    tmpl.data = _joined.data
    bpy.data.objects.remove(_joined, do_unlink=True)


# Procedural replacements for the FBX bodies that read as lollipops/toy
# pines/domes (critic woods rounds). Template names/heights unchanged:
# placements scale these 0.8-3.8x, so bodies stay at FBX-normalized size.
# birch_1/willow_1/dead_* stay FBX (dead already brown branching, AF-041).
_PROC_TREE_TEMPLATES = {
    "gothic_oak": ("oak", 11, {"spread": 1.0}),
    "common_2": ("oak", 23, {"spread": 0.9}),
    "common_3": ("oak", 37, {"spread": 0.78}),
    "dark_cypress": ("pine", 5, {"narrow": 0.85}),
    "pine_2": ("pine", 17, {"narrow": 1.0}),
    "bush_1": ("bush", 7, {}),
    "bush_2": ("bush", 19, {}),
    "brush_wall": ("brush", 3, {}),
}


def _build_procedural_tree_templates(project_root: Path) -> None:
    """AF-005: joined procedural prototypes from tools/asset_variants_draft.py.

    Makers return an Empty root + child meshes; join the children into one
    mesh object (origin at ground centre) so later placements can use linked
    duplicates of the single proc_* template, like gothic_oak/dark_cypress.
    Idempotent: skips names that already exist (saved templates preserved).
    """
    import sys

    jobs = (("proc_oak_a", "make_tree_oak_variant", {"seed": 7, "height": 4.49}),
            ("proc_pine_a", "make_tree_pine_variant", {"seed": 3, "height": 4.07}),
            ("proc_bush_a", "make_bush_variant", {"seed": 5, "scale": 1.2}))
    if all(bpy.data.objects.get(name) is not None for name, _, _ in jobs):
        return
    tools_dir = str(project_root / "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    import asset_variants_draft as variants

    col04 = _get_or_create_collection("04_Materials_And_Trim_Atlas")
    for name, maker_name, kwargs in jobs:
        if bpy.data.objects.get(name) is not None:
            continue
        root = getattr(variants, maker_name)(col04, **kwargs)
        children = [c for c in root.children if c.type == "MESH"]
        if not children:
            bpy.data.objects.remove(root, do_unlink=True)
            continue
        for child in children:
            world = child.matrix_world.copy()
            child.parent = None
            child.matrix_world = world
        bpy.ops.object.select_all(action="DESELECT")
        for child in children:
            child.select_set(True)
        bpy.context.view_layer.objects.active = children[0]
        bpy.ops.object.join()
        joined = children[0]
        bpy.data.objects.remove(root, do_unlink=True)
        joined.name = name
        bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR", center="MEDIAN")
        _link_object_exclusively(joined, col04)
        joined.hide_viewport = True
        joined.hide_render = True


def _upgrade_tree_templates(project_root: Path) -> None:
    """Swap the primitive tree-template meshes for Quaternius CC0 geometry.

    Templates (gothic_oak/dark_cypress) are preserved scene objects that every
    lot/tier tree merge copies from, so replacing their mesh data upgrades
    all placed trees at once. Heights are normalized to the original
    template heights so existing placement scales still work. AF-005 adds
    birch/common/pine/willow/dead/bush templates on the same path (heights
    match their family originals; bushes are shrub-scale ~1.2 m).

    Oak/pine/bush bodies are now procedural (_PROC_TREE_TEMPLATES): the
    FBX canopies read as lollipops/toy pines/domes. Rebuilt every run
    (seeded, cheap) so a saved blend with old FBX templates upgrades too.
    birch/willow/dead stay FBX; dead_tree/dead_snag are already brown
    branching Wood (measured: single Wood slot, AF-041/042 forcing).
    """
    _proc_builders = {"oak": _proc_oak_parts, "pine": _proc_pine_parts,
                      "bush": _proc_bush_parts, "brush": _proc_brush_wall_parts}
    for _tname, (_kind, _seed, _kw) in _PROC_TREE_TEMPLATES.items():
        _tmpl = bpy.data.objects.get(_tname)
        if _tmpl is None:
            continue
        if _kind == "oak":  # slice-10: generic oak archetype replaces proc parts where adopted (fallback: proc)
            _arch_oak = _load_archetype_mesh(project_root, ARCHETYPE_FILES.get("oak") or "")
            if _arch_oak is not None:
                _amesh_o, _aw_o, _ad_o, _ah_o = _arch_oak
                _acopy_o = _amesh_o.copy()
                _ko = 4.49 / _ah_o if _ah_o > 0 else 1.0
                for _v in _acopy_o.vertices:
                    _v.co = (_v.co.x * _ko, _v.co.y * _ko, _v.co.z * _ko)
                _tmpl.data = _acopy_o
                continue
        _parts = _proc_builders[_kind](_tname, _seed, **_kw)
        _install_proc_template(_tmpl, _parts, f"ProcTree_{_tname}")
    mapping = {
        "birch_1": ("BirchTree_1.fbx", 4.5),
        "willow_1": ("Willow_1.fbx", 4.5),
        "dead_snag": ("CommonTree_Dead_1.fbx", 4.5),
        "dead_tree": ("CommonTree_Dead_2.fbx", 4.5),
    }
    for name, (fname, target_h) in mapping.items():
        tmpl = bpy.data.objects.get(name)
        if tmpl is None:
            continue
        if tmpl.data.name.startswith("Quaternius"):
            # Already upgraded in this session: just decimate if still dense.
            # Threshold above the post-decimation counts (728/492) so saved
            # templates are not re-decimated on every rebuild.
            if len(tmpl.data.vertices) > 1000:
                mesh_copy = tmpl.data.copy()
                tmp_obj = bpy.data.objects.new("TmpDecimate", mesh_copy)
                bpy.context.collection.objects.link(tmp_obj)
                try:
                    mod = tmp_obj.modifiers.new("Decimate", "DECIMATE")
                    mod.ratio = 0.5
                    bpy.context.view_layer.objects.active = tmp_obj
                    tmp_obj.select_set(True)
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                    tmpl.data = mesh_copy
                except Exception:
                    pass
                bpy.data.objects.remove(tmp_obj, do_unlink=True)
            continue
        fpath = project_root / "assets" / "imported" / fname
        if not fpath.exists():
            fpath = (project_root / "assets" / "imported" / "quaternius_nature"
                     / "extracted" / "FBX" / fname)
        if not fpath.exists():
            continue
        before = set(bpy.data.objects.keys())
        bpy.ops.import_scene.fbx(filepath=str(fpath))
        new_objs = [o for o in bpy.data.objects if o.name not in before and o.type == "MESH"]
        if not new_objs:
            continue
        src_obj = new_objs[0]
        h = src_obj.dimensions.z or 1.0
        k = target_h / h
        mesh = src_obj.data.copy()
        mesh.name = f"Quaternius_{fname}"
        for v in mesh.vertices:
            v.co = (v.co.x * k, v.co.y * k, v.co.z * k)
        # Decimate to ~35% so hundreds of merged instances stay light.
        tmp_obj = bpy.data.objects.new("TmpDecimate", mesh)
        bpy.context.collection.objects.link(tmp_obj)
        try:
            mod = tmp_obj.modifiers.new("Decimate", "DECIMATE")
            mod.ratio = 0.5
            bpy.context.view_layer.objects.active = tmp_obj
            tmp_obj.select_set(True)
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            pass
        bpy.data.objects.remove(tmp_obj, do_unlink=True)
        # Canopy reshape: Quaternius canopies are flat discs (mushroom read
        # at pano distance). Stretch upper verts taller and narrower so the
        # crown reads oval/full instead of a flat plate on bare branches.
        _zs = [v.co.z for v in mesh.vertices]
        if _zs:
            _zlo, _zhi = min(_zs), max(_zs)
            for v in mesh.vertices:
                if v.co.z > _zlo + 0.45 * (_zhi - _zlo):
                    v.co = (v.co.x * 0.94, v.co.y * 0.94,
                            _zlo + (v.co.z - _zlo) * 1.30)
        tmpl.data = mesh
        for o in new_objs:
            bpy.data.objects.remove(o, do_unlink=True)
    # AF-041/042: dead-tree templates render pale/white trunks. Their FBX
    # carries a single "Wood" material (CommonTree_Dead_1/2), but
    # _fix_imported_materials only recolors UNLINKED Wood Base Colors, so a
    # linked/vertex-coloured wood slot keeps its pale palette. Force the
    # same trunk brown _fix uses, by slot replacement on the dead
    # templates only (shared datablocks of live trees stay untouched).
    _trunk_brown = _make_solid_material("Mat_DeadTrunkBrown", (0.08, 0.045, 0.032, 1.0), 0.9)
    for _dead_name in ("dead_tree", "dead_snag"):
        _dt_obj = bpy.data.objects.get(_dead_name)
        if _dt_obj is None or _dt_obj.type != "MESH":
            continue
        for _mi, _mat in enumerate(list(_dt_obj.data.materials)):
            if _mat is not None and (_mat.name.startswith("Wood") or _mat.name.startswith("Material")):
                _dt_obj.data.materials[_mi] = _trunk_brown
    _build_procedural_tree_templates(project_root)


def _build_guardrail_bridge_mesh(points_xyz, deck_width: float) -> MeshBuffer:
    """build_bridge_mesh profile with the solid parapet dropped to a 0.22 m
    curb (AF-071/072, US-72 divided decks only): deck soffit/edges unchanged,
    see-through above the curb; the metal guardrail beam+posts on this deck
    are emitted by build_stage_us72tails_roads at the same parapet line.
    R31 #5: outer fascia face lowered 0.97 m (-0.75..+0.22, GLB-probed on
    Bridges_Network prim1 at decks 562517740/744) -> 0.35 m total face
    (-0.13..+0.22); curb above deck stays 0.22 m, guardrail beam continuous."""
    hw = deck_width * 0.5
    bw = hw + 0.45
    road_tile = "asphalt_double_yellow" if deck_width >= 10.0 else "asphalt_dashed_yellow"
    strip_meta = [
        ("trim_arch", "concrete_wall", 1),
        ("trim_arch", "concrete_wall", 1),
        ("trim_arch", "concrete_wall", 1),
        ("trim_roads", road_tile, 0),
        ("trim_arch", "concrete_wall", 1),
        ("trim_arch", "concrete_wall", 1),
        ("trim_arch", "concrete_wall", 1),
    ]

    def _profile(i: int, n: int):
        offsets = [
            (-bw, -0.13),
            (-bw, 0.22),
            (-hw - 0.15, 0.22),
            (-hw, 0.0),
            (hw, 0.0),
            (hw + 0.15, 0.22),
            (bw, 0.22),
            (bw, -0.13),
        ]
        return offsets, strip_meta

    return _extrude_profile(points_xyz, _profile)


def _append_litter_patch(buf: MeshBuffer, cx: float, cy: float, rng, mat_idx: int, zfn) -> None:
    """One irregular leaf-litter disc (8-gon fan, 2.0-3.5 m across) into buf.

    R29 #1b: replaces the continuous litter ribbons (flat brown apron
    bands in every rural view) with scattered patches; total area stays
    similar by count. zfn(x, y) drapes each vertex on the local ground
    (grader/sampler per stage, floors kept by the caller). Fan winding
    is CCW from above (+Z normals). R31 #4: radius shrunk (read as big
    flat slabs near panos); callers keep patches 15 m+ from panos.
    """
    r = rng.uniform(1.0, 1.75)
    rot = rng.uniform(0.0, 6.2832)
    base = len(buf.verts)
    buf.verts.append((cx, cy, zfn(cx, cy)))
    for k in range(8):
        a = rot + k * math.pi / 4.0
        rr = r * rng.uniform(0.85, 1.15)
        px, py = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        buf.verts.append((px, py, zfn(px, py)))
    for k in range(8):
        buf.faces.append((base, base + 1 + k, base + 1 + (k + 1) % 8))
        buf.uvs.append([(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)])
        buf.mat_indices.append(mat_idx)


def build_stage_terrain_and_roads(project_root: Path) -> dict[str, object]:
    """Build materials, adaptive graded terrain, water, Tier 1/2 roads, and bridges."""
    _clear_generated_collections()
    cols = ensure_collections()
    _setup_sky_and_sun()
    _upgrade_tree_templates(project_root)
    materials = create_trim_materials(project_root / "assets" / "textures")
    osm, _, sampler = _load_project_data(project_root)

    lat0 = osm["origin"]["lat"]
    lon0 = osm["origin"]["lon"]
    water_z = -32.1  # lake surface in new-DEM datum (was -33.0 @100 m DEM; +0.89 datum shift keeps the same shoreline)

    # Project water features for bridge crossing detection
    water_lines_m: list[list[tuple[float, float]]] = []
    for w in osm["water"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in w["coords"]]
        for cp in clip_polyline_to_rect(pts, *FOCUS_RECT):
            water_lines_m.append(cp)

    graded_roads_for_terrain: list[tuple] = []
    road_jobs: list[tuple] = []

    for r in osm["roads"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        # Lee St 7785033 only: split at Rose/Bank junction vertices so the
        # Rose->Bank stretch takes the rural branch (geo.split_lee_mid_rural;
        # SV mid-Lee shows no sidewalks/curbs). Mirrored in audit_road_terrain.
        _lee_pieces = []
        for _cp0 in clip_polyline_to_rect(pts, *FOCUS_RECT):
            _lee_pieces.extend(split_lee_mid_rural(_cp0, r.get("id", -1)))
        for cp, _force_rural in _lee_pieces:
            tier = classify_road_tier(r.get("name", ""), r.get("highway", ""), cp)
            width = road_width_for_highway(r.get("highway", ""), tier)
            # Audited cross-sections (top-view satellite checks): rural roads
            # (Turner Lindsey north 6.2 m double-yellow, Coleman Dr 4.8 m
            # unmarked track) get narrow ribbons with no sidewalks; town US-72
            # gets a wide highway ribbon with no sidewalks; other Tier 1
            # streets keep 1.5 m sidewalks. Frontage lines up from these edges.
            name_l = (r.get("name", "") or "").lower()
            hw_l = (r.get("highway", "") or "").lower()
            # AF-074: Comer St 7779309 classifies tier1 by the any-point rule
            # (1/7 pts in a tier1 zone, at the US-72 junction), so its tier1
            # ribbon laid concrete sidewalk plates both sides down the rural
            # south arm (us72e yaw180). Rural branch: grass/ditch, no walks.
            rural_rd = (_force_rural or is_rural_road(r.get("name", ""), cp, r.get("highway", ""))
                        or int(r.get("id", -1)) == 7779309)
            is_trunk = hw_l in ("trunk", "trunk_link", "motorway")
            is_path = hw_l == "path"
            if is_path:
                # Unsurfaced trail (e.g. Jimmy Sims): narrow plain tread,
                # not a 4.5 m dashed-yellow road in a curb corridor.
                width = 1.8
            elif rural_rd:
                width = 4.8 if "coleman" in name_l else 6.2
            elif is_trunk and tier == "tier1":
                width = 17.0
            spans = find_bridge_segments(cp, water_lines_m, is_bridge_tag=bool(r.get("bridge")))
            crossings = find_bridge_crossings(cp, water_lines_m, is_bridge_tag=bool(r.get("bridge")))
            # Turner Lindsey gets special care after a bad pass raised it above
            # the driveways: sample at 10 m, smooth lightly, and hug the
            # natural ground (±0.20 m) at its lots.
            is_turner_lindsey = "turner lindsey" in name_l
            prof_kw: dict = ({} if is_turner_lindsey else {"min_road_z": water_z + 0.35})
            prof_seg = 25.0
            if is_turner_lindsey:
                prof_kw["max_dem_deviation"] = 0.20
                prof_kw["max_seg_len"] = 10.0
                prof_kw["smooth_passes"] = 5
                prof_seg = 10.0
            if spans or crossings:
                pts3d = smooth_road_profile(cp, sampler, water_z=water_z, bridge_spans=spans,
                                            bridge_crossings=crossings, **prof_kw)
            else:
                pts3d = smooth_road_profile(cp, sampler, **prof_kw)
            # Flush-pavement lift (audit_road_terrain): Tier-1/trunk profiles
            # sampled from 25 m DEM points can sit within 3 cm of graded
            # terrain at blend edges. +8 cm trunk / +5 cm other Tier-1 puts
            # pavement decisively above the graded corridor; TL untouched
            # (already 0 failures, drives keyed to its profile).
            if not is_turner_lindsey:
                lift = 0.08 if (is_trunk and tier == "tier1") else 0.05
                pts3d = [(px_, py_, pz_ + lift) for px_, py_, pz_ in pts3d]

            graded_w = 3.6 if (rural_rd or is_trunk) else (6.0 if tier == "tier1" else 3.0)
            # Approaches get full cut/fill earthwork; span runs under a deck
            # are cut-only so the ground stays natural but banks can't bury it.
            outside_runs, span_runs = split_grading_by_bridge(cp, pts3d, spans, crossings, prof_seg)
            for graded_piece in outside_runs:
                # 4th elem: ditch center offset from centerline (rural only)
                graded_roads_for_terrain.append((extend_polyline_ends(graded_piece, FOCUS_RECT),
                                                 width + graded_w, False,
                                                 (width / 2 + 1.15) if rural_rd else 0.0))
            for graded_piece in span_runs:
                graded_roads_for_terrain.append((extend_polyline_ends(graded_piece, FOCUS_RECT), width + graded_w, True, 0.0))
            road_jobs.append((r, cp, pts3d, spans, crossings, prof_seg, tier, width, rural_rd, is_trunk))

    # Driveway corridors grade/subdivide the terrain under the TL drives so
    # the ribbons sit on the mesh instead of diving under 24 m triangles on
    # convex ground. Grade to the RIBBON base height (_drive_base_z: flush at
    # road level at the entrance, then road + 10% allowance), not raw DEM —
    # raw-graded terrain poked through ribbon entrances on banks, reading as
    # grass wedges splitting the concrete in pano views.
    tl_prof_drive = _turner_lindsey_profile(osm, sampler)

    def _grade_drive_corridor(corridor_pts, corridor_w, prof):
        dense: list[tuple[float, float, float]] = []
        cum_d = 0.0
        for (ax_, ay_), (bx_, by_) in zip(corridor_pts, corridor_pts[1:]):
            seg_len = math.hypot(bx_ - ax_, by_ - ay_)
            n_seg = max(1, math.ceil(seg_len / 2.0))
            for k in range(n_seg):
                t = k / n_seg
                px_, py_ = ax_ + (bx_ - ax_) * t, ay_ + (by_ - ay_) * t
                along_d = cum_d + t * seg_len
                gz_ = _drive_base_z(px_, py_, sampler, prof,
                                    along=along_d, flush=along_d < 3.0) - 0.10
                dense.append((px_, py_, gz_))
            cum_d += seg_len
        ex_, ey_ = corridor_pts[-1]
        dense.append((ex_, ey_, _drive_base_z(ex_, ey_, sampler, prof,
                                              along=cum_d, flush=False) - 0.10))
        graded_roads_for_terrain.append((dense, corridor_w))

    for corridor_pts, corridor_w in DRIVE_CORRIDORS:
        _grade_drive_corridor(corridor_pts, corridor_w, tl_prof_drive)
    # Downtown OSM service ways (48 pieces in this rect, DOWNTOWN_DETAIL_
    # AUDIT) get the same graded-corridor treatment so their mouths sit on
    # subdivided terrain instead of raw 24 m DEM triangles; stage-1 road
    # jobs above still build their ribbons. Authored DRIVE_CORRIDORS rows
    # win: a piece touching one within 10 m is skipped. _drive_base_z
    # falls back to raw DEM >25 m from the TL profile (all of downtown).
    _auth_drive_pts = [pt_ for _path, _w in DRIVE_CORRIDORS for pt_ in _path]
    for _r_svc in osm["roads"]:
        if (_r_svc.get("highway") or "").lower() != "service":
            continue
        _pts_svc = [latlon_to_meters(c_[0], c_[1], lat0, lon0) for c_ in _r_svc["coords"]]
        for _cp_svc in clip_polyline_to_rect(_pts_svc, 600.0, 2750.0, -2800.0, -800.0):
            if len(_cp_svc) < 2:
                continue
            if any(math.hypot(_x_svc - _ax_svc, _y_svc - _ay_svc) < 10.0
                   for _x_svc, _y_svc in _cp_svc for _ax_svc, _ay_svc in _auth_drive_pts):
                continue
            _tier_svc = classify_road_tier(_r_svc.get("name", ""), "service", _cp_svc)
            _w_svc = road_width_for_highway("service", _tier_svc)
            _grade_drive_corridor(_cp_svc, _w_svc, tl_prof_drive)

    # Terrain mesh
    t_verts, t_faces = build_adaptive_terrain_grid(RADIUS_5_MI_M, sampler, graded_roads_for_terrain, bounds=TERRAIN_RECT)
    # DEM lakebed raise (terrain_math.RAISE_ZONES): displace zone verts
    # toward -31.15 so SV land+woods (Z1 Jimmy/McLean, Z2 US-72W north) sit
    # on land, not under the -32.1 plane. Border+road-corridor falloffs in
    # raised_ground_z leave <=12 m-from-centreline verts (grading/skirts)
    # untouched; road distance uses graded centrelines local to the zones.
    _raise_segs = []
    for _rpts, *_rkw in graded_roads_for_terrain:
        for _ra, _rb in zip(_rpts, _rpts[1:]):
            if any(min(_ra[0], _rb[0]) < zx1 + 20.0 and max(_ra[0], _rb[0]) > zx0 - 20.0
                   and min(_ra[1], _rb[1]) < zy1 + 20.0 and max(_ra[1], _rb[1]) > zy0 - 20.0
                   for zx0, zx1, zy0, zy1 in RAISE_ZONES):
                _raise_segs.append((_ra, _rb))

    def _raise_road_dist(px_, py_):
        _bd = 1e18
        for _ra, _rb in _raise_segs:
            _dx, _dy = _rb[0] - _ra[0], _rb[1] - _ra[1]
            _l2 = _dx * _dx + _dy * _dy
            _t = 0.0 if _l2 < 1e-12 else max(0.0, min(1.0, ((px_ - _ra[0]) * _dx + (py_ - _ra[1]) * _dy) / _l2))
            _d = math.hypot(px_ - (_ra[0] + _dx * _t), py_ - (_ra[1] + _dy * _t))
            if _d < _bd:
                _bd = _d
        return _bd

    def _raised_terrain_vert(vx_, vy_, vz_):
        rd_ = _raise_road_dist(vx_, vy_)
        z_ = raised_ground_z(vx_, vy_, vz_, rd_)
        # Swale floor: within 35 m of a graded centreline, never below
        # RAISE_SWALE_FLOOR_Z (see terrain_math) — no in-zone corridor/swale
        # vertex dips toward the -32.1 plane as the -31.9 ditch floor did.
        return max(z_, RAISE_SWALE_FLOOR_Z) if rd_ < RAISE_SWALE_BAND_M else z_

    t_verts = [(vx_, vy_, _raised_terrain_vert(vx_, vy_, vz_))
               if in_raise_zone(vx_, vy_) else (vx_, vy_, vz_)
               for vx_, vy_, vz_ in t_verts]
    t_buf = MeshBuffer(verts=t_verts, faces=t_faces, mat_indices=[5] * len(t_faces))
    terrain_obj = mesh_buffer_to_object("Terrain_Rogersville_5Mi", t_buf, materials, cols["00_Terrain_And_Water"])
    # Weld duplicate verts from adaptive/per-face construction (seam/corridor
    # duplicates) so the exported grid shares verts; terrain UVs below are
    # a pure world-XY function of position, so merging by distance is safe.
    # Smooth normals keep the welded verts shared in GLB export (flat faces
    # force per-corner splits in the exporter and erase the weld gain).
    _bm = bmesh.new()
    _bm.from_mesh(terrain_obj.data)
    bmesh.ops.remove_doubles(_bm, verts=list(_bm.verts), dist=0.01)
    _bm.to_mesh(terrain_obj.data)
    _bm.free()
    terrain_obj.data.calc_loop_triangles()
    for _poly in terrain_obj.data.polygons:
        _poly.use_smooth = True
    terrain_obj.data.update()
    # World-XY UVs (one grass tile per 28 m: ~2.7 cm texels at 1024 px so
    # lawns mottle instead of reading flat; mipmaps handle distance aliasing)
    # for the Mat_Terrain texture.
    tmesh = terrain_obj.data
    if not tmesh.uv_layers:
        uv_layer = tmesh.uv_layers.new(name="UVMap")
        for loop in tmesh.loops:
            vco = tmesh.vertices[loop.vertex_index].co
            uv_layer.data[loop.index].uv = (vco.x / 28.0, vco.y / 28.0)

    # Water: OSM water polygons clipped to TERRAIN_RECT at water_z (same
    # material/object name as the old plane). The old full-rect plane showed
    # through every terrain dip below water_z (ditch floors, swales, creek
    # trenches) as blue channels; polygon water only floods inside mapped
    # shoreline. The Wheeler Lake relation outer arc is open (5.7 km gap SW
    # of the rect) with 4 self-crossings, all outside this rect; clipped to
    # TERRAIN_RECT it is a simple ring. Rings failing to tessellate are
    # skipped and counted.
    _fx0, _fx1, _fy0, _fy1 = TERRAIN_RECT

    def _clip_ring_to_rect(ring):
        out = list(ring)
        for axis, bound, keep_ge in ((0, _fx0, True), (0, _fx1, False),
                                     (1, _fy0, True), (1, _fy1, False)):
            clipped = []
            prev = out[-1] if out else None
            prev_in = prev is not None and (prev[axis] >= bound if keep_ge else prev[axis] <= bound)
            for cur in out:
                cur_in = cur[axis] >= bound if keep_ge else cur[axis] <= bound
                if cur_in != prev_in:
                    t = (bound - prev[axis]) / (cur[axis] - prev[axis])
                    clipped.append((prev[0] + (cur[0] - prev[0]) * t,
                                    prev[1] + (cur[1] - prev[1]) * t))
                if cur_in:
                    clipped.append(cur)
                prev, prev_in = cur, cur_in
            out = clipped
            if not out:
                break
        return out

    from mathutils import Vector as _WVec
    from mathutils.geometry import tessellate_polygon as _tessellate

    w_verts: list[tuple[float, float, float]] = []
    w_faces: list[tuple[int, ...]] = []
    _w_ok = _w_skip = 0
    _w_area = 0.0
    for _w in osm["water"]:
        if not _w.get("is_polygon"):
            continue
        _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _w["coords"]]
        if _pts and _pts[0] == _pts[-1]:
            _pts = _pts[:-1]
        if len(_pts) < 3 or (max(p[0] for p in _pts) < _fx0 or min(p[0] for p in _pts) > _fx1
                             or max(p[1] for p in _pts) < _fy0 or min(p[1] for p in _pts) > _fy1):
            continue
        _pts = _clip_ring_to_rect(_pts)
        _pts = [p for i, p in enumerate(_pts)
                if i == 0 or math.hypot(p[0] - _pts[i - 1][0], p[1] - _pts[i - 1][1]) > 1e-6]
        if len(_pts) > 1 and _pts[-1] == _pts[0]:
            _pts.pop()
        if len(_pts) < 3:
            continue
        _a2 = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(_pts, _pts[1:] + _pts[:1]))
        if _a2 < 0:  # CCW ring -> +Z normals, like the old plane
            _pts.reverse()
            _a2 = -_a2
        _base = len(w_verts)
        w_verts.extend((px_, py_, water_z) for px_, py_ in _pts)
        try:
            _tris = _tessellate([[_WVec((px_, py_, water_z)) for px_, py_ in _pts]])
        except Exception:
            _tris = []
        if not _tris:
            _w_skip += 1
            del w_verts[_base:]
            continue
        w_faces.extend(tuple(_base + int(i) for i in _tri) for _tri in _tris)
        _w_ok += 1
        _w_area += _a2 / 2.0
    print(f"[water] OSM polygons tessellated={_w_ok} skipped={_w_skip} "
          f"area={_w_area:.0f} m2 faces={len(w_faces)}")
    w_buf = MeshBuffer(verts=w_verts, faces=w_faces, mat_indices=[6] * len(w_faces))
    mesh_buffer_to_object("Water_Wheeler_Lake", w_buf, materials, cols["00_Terrain_And_Water"])

    # Road ribbons: skirt depth follows the final ground so road edges never
    # float above embankments or hang over junctions with lower roads.
    grader = GroundGrader(graded_roads_for_terrain)
    global _TERRAIN_GRADER, _TERRAIN_RAISE_ROAD_DIST
    _TERRAIN_GRADER, _TERRAIN_RAISE_ROAD_DIST = grader, _raise_road_dist

    def _seat_us72_deck(cp_, pts3d_, seg_len):
        """Re-seat a US-72 guardrail deck (R29 #1/#2, GLB+python proved).

        Bridge-floor pts3d (raw+1.2 / water+1.0) step at the joints:
        north deck 562517740 east end floored -29.52 vs adjacent tier1
        ribbon/plain -30.54 (1.02 m step at (-346,-1669)); south deck
        562517744 joints are flush (plain==floored at ends, sim) but its
        concrete soffit/curb faces stand ~5 m proud of the trench floor
        mid-span (raised grey slab, us72w_yaw180/270). Taper the deck
        profile into the plain smoothed profile (+0.08 tier1 lift) over
        the end 30% of its length; mid-deck keeps the floored profile
        (trench clearance over the -32.1 plane). Guardrail seating in
        build_stage_us72tails_roads reads the rebuilt deck via BVH.
        """
        plain = smooth_road_profile(cp_, sampler, min_road_z=water_z + 0.35,
                                    max_seg_len=seg_len)
        if len(plain) != len(pts3d_) or len(pts3d_) < 2:
            return pts3d_
        n_ = len(pts3d_)
        out = []
        for i_, (px_, py_, pz_) in enumerate(pts3d_):
            t_ = i_ / (n_ - 1)
            f_ = min(1.0, min(t_, 1.0 - t_) / 0.30)
            f_ = f_ * f_ * (3.0 - 2.0 * f_)
            z_plain = plain[i_][2] + 0.08
            out.append((px_, py_, z_plain + (pz_ - z_plain) * f_))
        return out

    tier1_buffers: list[MeshBuffer] = []
    tier2_buffers: list[MeshBuffer] = []
    bridge_buffers: list[MeshBuffer] = []
    for r, cp, pts3d, spans, crossings, prof_seg, tier, width, rural_rd, is_trunk in road_jobs:
        name_l = (r.get("name", "") or "").lower()
        is_turner_lindsey = "turner lindsey" in name_l
        is_path = (r.get("highway", "") or "").lower() == "path"
        if spans and r.get("bridge"):
            if int(r.get("id", -1)) in US72_GUARDRAIL_DECK_IDS:
                bridge_buffers.append(_build_guardrail_bridge_mesh(
                    _seat_us72_deck(cp, pts3d, prof_seg), deck_width=width + 1.0))
            else:
                bridge_buffers.append(build_bridge_mesh(pts3d, deck_width=width + 1.0))
        elif is_path:
            # Skirt offset = hw + shoulder (0.3) + skirt flare (1.5).
            drops = compute_skirt_drops(pts3d, width * 0.5 + 1.8, grader, sampler, 0.8)
            tier2_buffers.append(build_tier2_road_mesh(
                pts3d, road_width=width, shoulder_width=0.3,
                center_tile="asphalt_plain", shoulder_tile="asphalt_plain",
                skirt_drop=drops,
            ))
        elif tier == "tier1" and not rural_rd and not is_trunk:
            if int(r.get("id", -1)) in (7779309, 7778948):
                # AF-037: Comer (7779309) / Civitan (7778948) tier1 ends ran
                # to the shared junction vertex (3098.3,-2910.7), so their
                # +0.15 m sidewalk plates crossed the US-72 trunk ribbon at
                # a different profile z (stacked slabs, bl2_us72e_yaw270).
                # Cut each arm 10 m back along-path from the vertex (US-72
                # paved edge + shoulder); the trunk ribbon is the junction
                # surface.
                _jvx, _jvy = 3098.3, -2910.7
                for _at_start in (True, False):
                    _seq = pts3d if _at_start else pts3d[::-1]
                    if math.hypot(_seq[0][0] - _jvx, _seq[0][1] - _jvy) > 10.0:
                        continue
                    _acc = 0.0
                    _keep = None
                    for _i in range(len(_seq) - 1):
                        _a, _b = _seq[_i], _seq[_i + 1]
                        _seg_l = math.hypot(_b[0] - _a[0], _b[1] - _a[1])
                        if _acc + _seg_l >= 10.0:
                            _t = (10.0 - _acc) / _seg_l if _seg_l > 0 else 0.0
                            _cut = (_a[0] + (_b[0] - _a[0]) * _t,
                                    _a[1] + (_b[1] - _a[1]) * _t,
                                    _a[2] + (_b[2] - _a[2]) * _t)
                            _keep = [_cut] + list(_seq[_i + 1:])
                            break
                        _acc += _seg_l
                    if _keep is not None and len(_keep) >= 2:
                        pts3d = _keep if _at_start else _keep[::-1]
            drops = 1.0 if is_turner_lindsey else compute_skirt_drops(pts3d, width * 0.5 + 2.7, grader, sampler, 0.60)
            # AF-054/056: Co.91 (7783603, 9.5 m) would take the dashed-yellow
            # tile, which paints ~0.8 m-wide yellow rectangles at segment
            # scale; plain here, true-scale dashes added in downtown_props.
            tier1_buffers.append(build_tier1_road_mesh(pts3d, road_width=width, sidewalk_width=1.5,
                                                      skirt_drop=drops,
                                                      center_tile=("asphalt_plain" if int(r.get("id", -1)) in DIVIDED_US72_W
                                                                   or int(r.get("id", -1)) == 7783603
                                                                   else "asphalt_double_yellow" if "wheeler" in name_l else None)))
        elif rural_rd:
            # R28 #5: +3.1 = hw + 0.6 shoulder + 2.5 apron flare (road_mesh).
            drops = 1.2 if is_turner_lindsey else compute_skirt_drops(pts3d, width * 0.5 + 3.1, grader, sampler, 0.8)
            tier2_buffers.append(build_tier2_road_mesh(
                pts3d, road_width=width, shoulder_width=0.6,
                center_tile="asphalt_double_yellow" if "turner" in name_l else "asphalt_plain",
                shoulder_tile="asphalt_plain", skirt_drop=drops,
                ditch=True,
            ))
        elif is_trunk:
            drops = compute_skirt_drops(pts3d, width * 0.5 + 2.3, grader, sampler, 0.8)
            tier2_buffers.append(build_tier2_road_mesh(
                pts3d, road_width=width, shoulder_width=0.8,
                center_tile="asphalt_plain" if int(r.get("id", -1)) in DIVIDED_US72_W else "asphalt_double_yellow",
                shoulder_tile="asphalt_white_edge",
                skirt_drop=drops,
            ))
        else:
            drops = compute_skirt_drops(pts3d, width * 0.5 + 3.0, grader, sampler, 0.8)
            tier2_buffers.append(build_tier2_road_mesh(
                pts3d, road_width=width, skirt_drop=drops,
                center_tile="asphalt_plain" if int(r.get("id", -1)) in DIVIDED_US72_W else None))

        # Bridge-subspan decks, exactly over each span's resampled indices.
        # AF-012: skip the TLmids deck — way 7774667 (bridge=False) seg35
        # crosses unnamed stream 772960103 at (-259.4,-580.4), ~21 m west
        # of the TLmids pano (-235.8,-581.6 at vertex 35), so its deck put
        # concrete parapets centre-frame in bl_tlmids_yaw270 while
        # sv_tlmids_yaw270 shows open grass/ditch (culvert, no bridge).
        # Scoped to this way+pano; other crossings (incl. First Creek) keep decks.
        # Path decks are skipped entirely: the Jimmy Sims leaf ribbon lies
        # flush over its culverts (build_stage_jimmysims_roads), so a
        # parapet deck would read as a bridge where SV shows a leaf track.
        if spans and not r.get("bridge") and not is_path and (rural_rd or is_trunk or tier == "tier2"):
            for b0, b1 in span_index_ranges(cp, len(pts3d), spans, crossings, prof_seg):
                if b1 - b0 < 2:
                    continue
                if int(r.get("id", -1)) == 7774667:
                    _mx, _my = pts3d[(b0 + b1) // 2][:2]
                    if math.hypot(_mx + 235.8, _my + 581.6) < 40.0:
                        continue
                if int(r.get("id", -1)) in US72_GUARDRAIL_DECK_IDS:
                    bridge_buffers.append(_build_guardrail_bridge_mesh(
                        _seat_us72_deck(cp, pts3d, prof_seg)[b0:b1 + 1], deck_width=width + 0.8))
                else:
                    bridge_buffers.append(build_bridge_mesh(pts3d[b0:b1 + 1], deck_width=width + 0.8))

    # Road network merged batches
    if tier1_buffers:
        mesh_buffer_to_object("Roads_Tier1_Core", _merge_buffers(tier1_buffers), materials, cols["01_Road_Network"])
    if tier2_buffers:
        # Split Tier 2 into 4 chunks so each mesh remains nimble
        chunk_sz = max(1, (len(tier2_buffers) + 3) // 4)
        for ci in range(0, len(tier2_buffers), chunk_sz):
            mesh_buffer_to_object(
                f"Roads_Tier2_Batch_{ci // chunk_sz}",
                _merge_buffers(tier2_buffers[ci : ci + chunk_sz]),
                materials,
                cols["01_Road_Network"],
            )
    if bridge_buffers:
        mesh_buffer_to_object("Bridges_Network", _merge_buffers(bridge_buffers), materials, cols["01_Road_Network"])

    # Configure viewport clip_end so 16km world is easy to see
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.clip_end = 25000.0

    return {
        "terrain_verts": len(t_verts),
        "tier1_roads": len(tier1_buffers),
        "tier2_roads": len(tier2_buffers),
        "bridges": len(bridge_buffers),
    }


def _footprint_box_params(pts_m: list[tuple[float, float]]) -> tuple[float, float, float, float, float]:
    """Return (cx, cy, sx, sy, angle_rad) from an OSM polygon footprint."""
    uniq = pts_m[:-1] if len(pts_m) > 2 and pts_m[0] == pts_m[-1] else pts_m
    cx = sum(p[0] for p in uniq) / len(uniq)
    cy = sum(p[1] for p in uniq) / len(uniq)
    # Longest edge orientation
    best_len = -1.0
    best_ang = 0.0
    for a, b in zip(uniq, uniq[1:] + uniq[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dy * dy
        if l2 > best_len:
            best_len = l2
            best_ang = math.atan2(dy, dx)
    ca, sa = math.cos(-best_ang), math.sin(-best_ang)
    lxs = [(p[0] - cx) * ca - (p[1] - cy) * sa for p in uniq]
    lys = [(p[0] - cx) * sa + (p[1] - cy) * ca for p in uniq]
    sx = max(4.0, max(lxs) - min(lxs))
    sy = max(4.0, max(lys) - min(lys))
    # Recenter on rotated-bbox midpoint: vertex-average center is biased on
    # long/irregular footprints (Foodland was ~22 m east of its true box).
    _midx, _midy = (min(lxs) + max(lxs)) / 2, (min(lys) + max(lys)) / 2
    _ca2, _sa2 = math.cos(best_ang), math.sin(best_ang)
    cx, cy = cx + _midx * _ca2 - _midy * _sa2, cy + _midx * _sa2 + _midy * _ca2
    return cx, cy, sx, sy, best_ang


# MODEL-LOOP slice-6: downtown masses pulled to the Co91 sidewalk line in the
# builder (boss direction — skin approach abandoned after s5r1 scored 5).
# Gaps past the 6.25 m sidewalk outer edge, quantified 2026-12-14:
# 642668949 12.0, 642669183 11.5, 642669181 7.8, 642669189 24.4, 642669182 50.1.
PULL_TO_SIDEWALK_IDS = {642668949, 642669183, 642669181, 642669189, 642669182}


def _sidewalk_pull(cx, cy, sx, sy, ang, co91_pts):
    """(dx, dy, off): centre offset pulling a footprint so its road face sits
    6.55 m from the Co91 centreline (6.25 sidewalk outer edge + 0.3 embed).
    Face branch mirrors the downtown storefront loop's dominant-axis face."""
    if not co91_pts:
        return 0.0, 0.0, 0.0
    def _near(x_, y_):
        bd, bq = 1e18, None
        for a_, b_ in zip(co91_pts, co91_pts[1:]):
            dx_, dy_ = b_[0] - a_[0], b_[1] - a_[1]
            l2 = dx_ * dx_ + dy_ * dy_
            t = 0.0 if l2 <= 1e-12 else max(0.0, min(1.0, ((x_ - a_[0]) * dx_ + (y_ - a_[1]) * dy_) / l2))
            q = (a_[0] + dx_ * t, a_[1] + dy_ * t)
            d = math.hypot(x_ - q[0], y_ - q[1])
            if d < bd:
                bd, bq = d, q
        return bd, bq
    _bd, _bq = _near(cx, cy)
    if _bq is None:
        return 0.0, 0.0, 0.0
    ca, sa = math.cos(ang), math.sin(ang)
    rvx, rvy = _bq[0] - cx, _bq[1] - cy
    rlx, rly = rvx * ca + rvy * sa, -rvx * sa + rvy * ca
    if abs(rlx) * sy >= abs(rly) * sx:
        fs = 1 if rlx >= 0 else -1
        fx, fy = cx + fs * (sx / 2) * ca, cy + fs * (sx / 2) * sa
        nx, ny = fs * ca, fs * sa
    else:
        fs = 1 if rly >= 0 else -1
        fx, fy = cx - fs * (sy / 2) * sa, cy + fs * (sy / 2) * ca
        nx, ny = -fs * sa, fs * ca
    fd, _fq = _near(fx, fy)
    off = max(0.0, fd - 6.55)
    return nx * off, ny * off, off


_ROAD_EDGE_CACHE: dict[int, list] = {}


def _road_edge_dist(osm, x, y):
    """Distance from (x,y) to the nearest carriageway EDGE (centreline
    distance minus per-class half-width). Slice-7 guard: placed trees/props
    must sit >= 8 m from the edge (never on pavement/shoulder)."""
    key = id(osm)
    segs = _ROAD_EDGE_CACHE.get(key)
    if segs is None:
        segs = []
        lat0_, lon0_ = osm["origin"]["lat"], osm["origin"]["lon"]
        for _r in osm["roads"]:
            _pts = [latlon_to_meters(_c[0], _c[1], lat0_, lon0_) for _c in _r["coords"]]
            if len(_pts) < 2:
                continue
            _tier = classify_road_tier(_r.get("name", ""), _r.get("highway", ""), _pts)
            _hw = road_width_for_highway(_r.get("highway", ""), _tier) / 2
            segs.extend((_a, _b, _hw) for _a, _b in zip(_pts, _pts[1:]))
        _ROAD_EDGE_CACHE[key] = segs
    best = 1e18
    for (a, b, hw) in segs:
        dx, dy = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / l2))
        d = math.hypot(x - (a[0] + dx * t), y - (a[1] + dy * t)) - hw
        if d < best:
            best = d
    return best


# --- Generic archetype kit (slice-10, CC0 — see assets/archetypes/SOURCES.md) ---
# Category placement prefers archetype instances scaled to footprint;
# procedural builders remain the fallback wherever the archetype is absent
# or the footprint/aspect doesn't fit (caps in _place_archetype).
ARCHETYPE_FILES = {
    "house_a": "kenney_suburban/building-type-a.obj",
    "house_b": "kenney_suburban/building-type-b.obj",
    "house_c": "kenney_suburban/building-type-c.obj",
    "store_a": "kenney_commercial/building-a.obj",
    "store_b": "kenney_commercial/building-b.obj",
    "barn": "quaternius_medieval_stable.glb",
    "oak": "quaternius_simple_nature_tree2.glb",
    "church": None,  # rejected in scouting: no CC0 church silhouette in Kenney/Quaternius/Poly Haven packs
}
ARCHETYPE_STORES = False  # flipped only if the generic store wins its prove (slice-10)
ARCHETYPE_HOUSES = True  # else-branch houses (excl. pulled downtown ids — overlay alignment)
ARCHETYPE_BARN = False  # slice-10 prove: medieval Stable (blue timber) loses to procedural brick barn — rejected
_ARCHETYPE_CACHE: dict = {}


def _remap_kenney_roofs(mesh, code):
    """Colour-keyed roof remap on an imported Kenney mesh (slice-11):
    faces whose centre-UV colormap pixel is roof-green get a per-variant
    roof-tone material appended (tone cycles dark/light/brown by code hash).
    Shared by the archetype loader and the Tier2 Kenney pool loader."""
    _tones = [(0.16, 0.15, 0.14), (0.62, 0.60, 0.56), (0.30, 0.19, 0.12)]
    _rgb = _tones[ord(code[0]) % 3] if code else _tones[0]
    _img = None
    for _m in mesh.materials:
        if _m and _m.node_tree:
            for _n in _m.node_tree.nodes:
                if _n.type == "TEX_IMAGE" and _n.image:
                    _img = _n.image
    if _img is None or not mesh.uv_layers.active:
        return 0
    _rmat = _make_solid_material(f"Mat_ArchRoof_{code}", (*_rgb, 1.0), 0.9)
    _ridx = len(mesh.materials); mesh.materials.append(_rmat)
    _px = list(_img.pixels); _iw = max(1, _img.size[0]); _ih = max(1, _img.size[1])
    _uvl = mesh.uv_layers.active.data
    _nremap = 0
    for _poly in mesh.polygons:
        _us = [_uvl[li].uv.x for li in _poly.loop_indices]; _vs = [_uvl[li].uv.y for li in _poly.loop_indices]
        _eu = min(_iw - 1, max(0, int((sum(_us) / len(_us) % 1.0) * _iw)))
        _ev = min(_ih - 1, max(0, int((sum(_vs) / len(_vs) % 1.0) * _ih)))
        _io = (_ev * _iw + _eu) * 4
        _r, _g, _b = _px[_io], _px[_io + 1], _px[_io + 2]
        if _g > _r + 0.12 and _g > _b + 0.05:  # colormap roof green
            _poly.material_index = _ridx; _nremap += 1
    print(f"ARCHROOF code={code} remapped={_nremap}/{len(mesh.polygons)}")
    return _nremap


def _load_archetype_mesh(project_root, filename):
    """Import an archetype GLB/OBJ once: join to one mesh, bake transforms,
    normalize (plan centre at origin, base z=0), decimate to <=3000 tris.
    Returns (mesh, w, d, h) or None."""
    if filename in _ARCHETYPE_CACHE:
        return _ARCHETYPE_CACHE[filename]
    path = project_root / "assets" / "archetypes" / filename
    if not path.exists():
        _ARCHETYPE_CACHE[filename] = None
        return None
    before = set(bpy.data.objects.keys())
    if path.suffix.lower() in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        bpy.ops.wm.obj_import(filepath=str(path))
    new_objs = [o for o in bpy.data.objects if o.name not in before]
    meshes = [o for o in new_objs if o.type == "MESH"]
    if not meshes:
        for o in new_objs:
            bpy.data.objects.remove(o, do_unlink=True)
        _ARCHETYPE_CACHE[filename] = None
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    src = meshes[0]
    mesh = src.data.copy()
    mesh.transform(src.matrix_world)
    for o in new_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    if not mesh.vertices:
        _ARCHETYPE_CACHE[filename] = None
        return None
    xs = [v.co.x for v in mesh.vertices]; ys = [v.co.y for v in mesh.vertices]; zs = [v.co.z for v in mesh.vertices]
    cx0, cy0, zmin = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)
    for v in mesh.vertices:
        v.co = (v.co.x - cx0, v.co.y - cy0, v.co.z - zmin)
    if "building-type" in filename:  # slice-11/14: colour-keyed roof remap via shared helper
        _remap_kenney_roofs(mesh, filename.split("building-type-")[1][0])
    mesh.calc_loop_triangles()
    ntris = len(mesh.loop_triangles)
    if ntris > 3000:  # decimate to budget (import prep, documented)
        tmp_obj = bpy.data.objects.new("TmpDecimateArch", mesh)
        bpy.context.scene.collection.objects.link(tmp_obj)
        try:
            mod = tmp_obj.modifiers.new("Decimate", "DECIMATE")
            mod.ratio = max(0.05, 3000 / ntris)
            bpy.context.view_layer.objects.active = tmp_obj
            tmp_obj.select_set(True)
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            pass
        bpy.data.objects.remove(tmp_obj, do_unlink=True)
        mesh.calc_loop_triangles()
    w, d, h = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
    out = (mesh, w, d, h)
    _ARCHETYPE_CACHE[filename] = out
    return out


def _place_archetype(project_root, category, cx, cy, cz, sx, sy, ang, col, max_h=None):
    """Place a category archetype scaled to footprint (sx, sy) at (cx, cy, cz).

    Rejects (returns False -> procedural fallback) when the file is absent
    or the required per-axis scale is outside [0.5, 20] (Kenney OBJs are
    unit-scale ~1m, needing 10-17x; colormap flat-shading tolerates it) or
    the x/y scales differ by >35% (aspect stretch cap)."""
    fname = ARCHETYPE_FILES.get(category)
    if not fname:
        return False
    got = _load_archetype_mesh(project_root, fname)
    if got is None:
        return False
    mesh, w, d, h = got
    if w <= 0 or d <= 0:
        return False
    scx, scy = sx / w, sy / d
    if not (0.5 <= scx <= 20 and 0.5 <= scy <= 20):
        return False
    if abs(scx - scy) / max(scx, scy) > 0.35:
        return False
    if max_h is not None and h * (scx + scy) / 2 > max_h:  # scaled height cap (Kenney unit models balloon on big footprints)
        return False
    obj = bpy.data.objects.new(f"Archetype_{category}", mesh)
    col.objects.link(obj)
    obj.location = (cx, cy, cz)
    obj.rotation_euler = (0.0, 0.0, ang)
    obj.scale = (scx, scy, (scx + scy) / 2)
    return True


_TERRAIN_GRADER = None
_TERRAIN_RAISE_ROAD_DIST = None


def _footprint_base_z(sampler, cx, cy, sx, sy, ang, sink=0.15):
    """Min graded-ground height over footprint corners, minus sink.

    Stage-1 terrain is graded (GroundGrader) then lakebed-raised, so the
    raw DEM centre height floats downhill corners. Mirrors the tree-stage
    idiom: grader.ground_z, then raised_ground_z in raise zones (road_dist
    from the stashed stage-1 closure; inf when unavailable). Falls back to
    sampler corners before stage 1 has run (standalone stage tests).
    """
    ca, sa = math.cos(ang), math.sin(ang)
    zs = []
    for lx in (-sx / 2, sx / 2):
        for ly in (-sy / 2, sy / 2):
            x, y = cx + lx * ca - ly * sa, cy + lx * sa + ly * ca
            z = (_TERRAIN_GRADER.ground_z(x, y, sampler)
                 if _TERRAIN_GRADER is not None else sampler.sample(x, y))
            if in_raise_zone(x, y):
                rd = (_TERRAIN_RAISE_ROAD_DIST(x, y)
                      if _TERRAIN_RAISE_ROAD_DIST is not None else math.inf)
                z = raised_ground_z(x, y, z, rd)
            zs.append(z)
    return min(zs) - sink


def _gable_rise(sx: float, sy: float) -> float:
    # Single source for the Tier1 pitched-roof rise. Raising this cap is
    # not one-line: additive overlays hardcode the old rise +0.35 proud
    # (downtown 642669505/647450361/647456384/647456396 gables, RoseAdams
    # 647450297 dormers) and would be buried — sweep those sites first.
    return min(2.6, min(sx, sy) * 0.25)


def _add_chamfer_box(buf, cx, cy, cz, sx, sy, sz, atlas, tile, mat_idx, cham=0.12):
    """Box with vertical corners cut at 45deg (cz is the BASE, like _add_box).
    32 tris vs a plain box's 12 — hero buildings only (slice-9 anti-blocky)."""
    hx, hy = sx / 2, sy / 2
    c = min(float(cham), hx * 0.9, hy * 0.9)
    ring = [(hx, hy - c), (hx - c, hy), (-(hx - c), hy), (-hx, hy - c),
            (-hx, -(hy - c)), (-(hx - c), -hy), (hx - c, -hy), (hx, -(hy - c))]
    u0, v0, u1, v1 = get_uv_rect(atlas, tile)
    quad_uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    base = len(buf.verts)
    for (x, y) in ring:
        buf.verts.append((cx + x, cy + y, cz))
    for (x, y) in ring:
        buf.verts.append((cx + x, cy + y, cz + sz))
    for i in range(8):
        j = (i + 1) % 8
        buf.faces.append((base + i, base + j, base + 8 + j, base + 8 + i))
        buf.uvs.append(quad_uv); buf.mat_indices.append(mat_idx)
    ct = len(buf.verts); buf.verts.append((cx, cy, cz + sz))
    cb = len(buf.verts); buf.verts.append((cx, cy, cz))
    for i in range(8):
        j = (i + 1) % 8
        buf.faces.append((base + 8 + i, base + 8 + j, ct))
        buf.uvs.append([(u0, v0), (u1, v0), (0.5, 1.0)]); buf.mat_indices.append(mat_idx)
        buf.faces.append((base + j, base + i, cb))
        buf.uvs.append([(u0, v0), (u1, v0), (0.5, 1.0)]); buf.mat_indices.append(mat_idx)


def _box_rot_chamfer(dst, cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx, cham=0.12):
    """_box_rot equivalent with chamfered vertical corners (lot hero houses)."""
    tmp = MeshBuffer()
    _add_chamfer_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx, cham)
    _append_transformed(dst, tmp, (cx, cy, cz), rot_z)


def _add_oriented_building(
    buf: MeshBuffer,
    cx: float,
    cy: float,
    z0: float,
    sx: float,
    sy: float,
    wall_h: float,
    angle: float,
    wall_tile: str,
    roof_tile: str,
    pitched: bool = True,
    chamfer: float = 0.0,
) -> None:
    tmp = MeshBuffer()
    if chamfer > 0:
        _add_chamfer_box(tmp, 0.0, 0.0, 0.0, sx, sy, wall_h, "trim_arch", wall_tile, 1, chamfer)
    else:
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, wall_h, "trim_arch", wall_tile, 1)
    if pitched:
        _add_gable_roof(tmp, 0.0, 0.0, wall_h, sx + 0.4, sy + 0.4, _gable_rise(sx, sy), "trim_arch", roof_tile, 1,
                        gable_tile_id="siding_white" if wall_tile == "window_residential" else wall_tile)
    else:
        _add_box(tmp, 0.0, 0.0, wall_h, sx + 0.3, sy + 0.3, 0.45, "trim_arch", "concrete_wall", 1)

    ca, sa = math.cos(angle), math.sin(angle)
    base = len(buf.verts)
    for vx, vy, vz in tmp.verts:
        buf.verts.append((cx + vx * ca - vy * sa, cy + vx * sa + vy * ca, z0 + vz))
    for f in tmp.faces:
        buf.faces.append(tuple(base + idx for idx in f))
    buf.uvs.extend(tmp.uvs)
    buf.mat_indices.extend(tmp.mat_indices)


# --- Enterable interiors (prototype, geometry only) ---------------------
# _add_oriented_building builds a SOLID box, so nothing inside is ever
# visible. _add_oriented_building_open builds the same exterior massing
# as 4 thin walls (0.3 m) + the same roof, with the door face segmented
# (left/right/lintel) leaving a door_w x door_h gap at face centre, plus
# a proud door frame. Interior kits append local-space boxes into the
# caller's stage buffer (parentless merged meshes, same pattern as the
# rest of Tier1). Entry in the web game is NOT done here: building
# collision (pushOut rects) still blocks doorways -- that needs door
# gaps in the collision rects, out of scope for this round.


def _get_interior_materials(materials: list) -> dict[str, int]:
    """Append the shared interior palette to a stage materials list and
    return {name: mat_idx}. Idempotent material values (get-or-create by
    name in _make_solid_material); call once per materials list."""
    specs = [
        ("floor_wood", (0.42, 0.28, 0.15, 1.0), 0.8, None),
        ("pew_wood", (0.33, 0.21, 0.11, 1.0), 0.85, None),
        ("beam_dark", (0.22, 0.14, 0.08, 1.0), 0.9, None),
        ("altar_white", (0.86, 0.83, 0.76, 1.0), 0.7, None),
        ("runner_red", (0.48, 0.10, 0.10, 1.0), 0.95, None),
        ("cross_gold", (0.85, 0.62, 0.18, 1.0), 0.35, 0.35),
        ("glass_amber", (0.95, 0.55, 0.08, 1.0), 0.4, 0.8),
        ("glass_blue", (0.12, 0.28, 0.75, 1.0), 0.4, 0.8),
        ("tile_floor", (0.78, 0.75, 0.70, 1.0), 0.6, None),
        ("counter", (0.38, 0.40, 0.43, 1.0), 0.4, None),
        ("shelf", (0.28, 0.30, 0.33, 1.0), 0.6, None),
        ("prod_red", (0.65, 0.12, 0.10, 1.0), 0.7, None),
        ("prod_green", (0.15, 0.45, 0.15, 1.0), 0.7, None),
        ("prod_blue", (0.12, 0.25, 0.65, 1.0), 0.7, None),
        ("prod_gold", (0.85, 0.65, 0.15, 1.0), 0.7, None),
        ("fridge_dark", (0.07, 0.09, 0.11, 1.0), 0.3, None),
        ("fridge_glass", (0.55, 0.72, 0.78, 1.0), 0.15, 0.5),
        ("sign_dark", (0.10, 0.10, 0.12, 1.0), 0.6, None),
    ]
    out = {}
    for _nm, _col, _rough, _em in specs:
        _mat = (_make_emissive_material("Mat_Interior_" + _nm, _col, _rough, _em)
                if _em is not None else
                _make_solid_material("Mat_Interior_" + _nm, _col, _rough))
        out[_nm] = len(materials)
        materials.append(_mat)
    return out


def _add_oriented_building_open(
    buf: MeshBuffer,
    cx: float,
    cy: float,
    z0: float,
    sx: float,
    sy: float,
    wall_h: float,
    angle: float,
    wall_tile: str,
    roof_tile: str,
    pitched: bool = True,
    door_face: str = "ny",
    door_w: float = 1.2,
    door_h: float = 2.4,
    wall_mat_idx: int = 1,
) -> None:
    """_add_oriented_building massing as an enterable shell: 4 thin walls,
    door face (door_face: ny/py/nx/px local) segmented around a centred
    door_w x door_h gap + proud frame; roof identical to the solid
    variant. Local coords match _add_oriented_building (sx along x)."""
    tmp = MeshBuffer()
    t = 0.3
    _door_ax, _door_sgn = (("y", -1.0) if door_face == "ny" else
                           ("y", 1.0) if door_face == "py" else
                           ("x", -1.0) if door_face == "nx" else ("x", 1.0))
    for _ax, _sgn in (("y", -1.0), ("y", 1.0), ("x", -1.0), ("x", 1.0)):
        _len = sx if _ax == "y" else sy
        _off = _sgn * ((sy / 2 if _ax == "y" else sx / 2) - t / 2)
        if (_ax, _sgn) == (_door_ax, _door_sgn):
            _segs = ((-_len / 2, -door_w / 2, 0.0, wall_h),
                     (door_w / 2, _len / 2, 0.0, wall_h),
                     (-door_w / 2, door_w / 2, door_h, wall_h))
        else:
            _segs = ((-_len / 2, _len / 2, 0.0, wall_h),)
        for _a, _b, _za, _zb in _segs:
            if _b - _a <= 0.01 or _zb - _za <= 0.01:
                continue
            _cu, _lu = (_a + _b) / 2, _b - _a
            if _ax == "y":
                _add_box(tmp, _cu, _off, _za, _lu, t, _zb - _za, "trim_arch", wall_tile, wall_mat_idx)
            else:
                _add_box(tmp, _off, _cu, _za, t, _lu, _zb - _za, "trim_arch", wall_tile, wall_mat_idx)
    # Door frame: jambs + header proud of the door face (siding_white trim).
    _fd = _door_sgn * ((sy / 2 if _door_ax == "y" else sx / 2) - t / 2)
    for _u, _wu, _z, _hz in ((-door_w / 2 - 0.09, 0.18, 0.0, door_h),
                             (door_w / 2 + 0.09, 0.18, 0.0, door_h),
                             (0.0, door_w + 0.36, door_h, 0.18)):
        if _door_ax == "y":
            _add_box(tmp, _u, _fd, _z, _wu, t + 0.14, _hz, "trim_arch", "siding_white", 1)
        else:
            _add_box(tmp, _fd, _u, _z, t + 0.14, _wu, _hz, "trim_arch", "siding_white", 1)
    if pitched:
        _add_gable_roof(tmp, 0.0, 0.0, wall_h, sx + 0.4, sy + 0.4, _gable_rise(sx, sy), "trim_arch", roof_tile, 1,
                        gable_tile_id="siding_white" if wall_tile == "window_residential" else wall_tile)
    else:
        _add_box(tmp, 0.0, 0.0, wall_h, sx + 0.3, sy + 0.3, 0.45, "trim_arch", "concrete_wall", 1)
    _append_transformed(buf, tmp, (cx, cy, z0), angle)


def _build_church_interior(buf, cx, cy, z0, ang, sx, sy, wall_h, mats) -> int:
    """Church kit in local coords (door -y, altar +y, sx across, sy along):
    plank floor + red aisle runner, 7x2 pews (seat + backrest box each),
    altar platform/table, gold cross on the back wall, pulpit, amber/blue
    stained-glass panels on the side walls, 4 ceiling beams. Returns the
    box count. `mats` is from _get_interior_materials."""
    tmp = MeshBuffer()
    _n = [0]

    def B(x, y, z, bx, by, bz, m):
        _add_box(tmp, x, y, z, bx, by, bz, "trim_arch", "concrete_wall", mats[m])
        _n[0] += 1

    B(0.0, 0.0, 0.02, sx - 0.6, sy - 0.6, 0.1, "floor_wood")
    B(0.0, -0.5, 0.12, 1.6, sy - 5.0, 0.04, "runner_red")
    for _row in range(7):
        _py = -sy / 2 + 3.4 + _row * 1.55
        for _side in (-1.0, 1.0):
            _px = _side * (sx / 4 + 0.35)
            B(_px, _py, 0.12, sx * 0.31, 0.45, 0.42, "pew_wood")        # seat block
            B(_px, _py - 0.26, 0.12, sx * 0.31, 0.14, 0.95, "pew_wood")  # backrest (rear)
    B(0.0, sy / 2 - 1.7, 0.12, sx - 3.5, 2.6, 0.35, "altar_white")   # platform
    B(0.0, sy / 2 - 1.9, 0.47, 2.6, 0.9, 0.95, "altar_white")        # altar table
    B(0.0, sy / 2 - 0.42, wall_h * 0.42, 0.14, 0.1, wall_h * 0.4, "cross_gold")   # cross upright
    B(0.0, sy / 2 - 0.42, wall_h * 0.62, 1.0, 0.1, 0.14, "cross_gold")            # crossbar
    B(-(sx / 2 - 1.6), sy / 2 - 3.4, 0.12, 1.0, 1.0, 1.35, "floor_wood")          # pulpit
    B(-(sx / 2 - 1.6), sy / 2 - 3.4, 1.47, 1.25, 1.25, 0.12, "pew_wood")          # pulpit top
    B(-(sx / 2 - 0.36), 0.0, 1.5, 0.08, 2.4, 2.6, "glass_amber")     # stained glass L
    B(sx / 2 - 0.36, 0.0, 1.5, 0.08, 2.4, 2.6, "glass_blue")         # stained glass R
    for _fy in (-0.3, -0.1, 0.1, 0.3):
        B(0.0, _fy * sy, wall_h - 0.45, sx - 0.7, 0.28, 0.3, "beam_dark")
    _append_transformed(buf, tmp, (cx, cy, z0), ang)
    return _n[0]


def _build_shop_interior(buf, cx, cy, z0, ang, sx, sy, wall_h, door_face, mats) -> int:
    """Shop kit in canonical coords (door centred on -y face, u along the
    door face, v into the room) rotated onto door_face (ny/py/nx/px):
    tile floor, L counter, 3 back-wall shelf units with deterministic
    seeded product scatter, fridge with emissive glass front facing the
    door, hanging sign inside the doorway. Returns the box count."""
    import random as _random
    tmp = MeshBuffer()
    _n = [0]
    _csx, _csy = (sx, sy) if door_face in ("ny", "py") else (sy, sx)

    def B(u, v, z, su, sv, sz, m):
        if door_face == "ny":
            _lx, _ly, _sx2, _sy2 = u, v, su, sv
        elif door_face == "py":
            _lx, _ly, _sx2, _sy2 = -u, -v, su, sv
        elif door_face == "nx":
            _lx, _ly, _sx2, _sy2 = v, u, sv, su
        else:  # px
            _lx, _ly, _sx2, _sy2 = -v, u, sv, su
        _add_box(tmp, _lx, _ly, z, _sx2, _sy2, sz, "trim_arch", "concrete_wall", mats[m])
        _n[0] += 1

    B(0.0, 0.0, 0.02, _csx - 0.6, _csy - 0.6, 0.1, "tile_floor")
    # L counter: main run across + return toward the door at its left end.
    B(-_csx * 0.20, _csy * 0.16, 0.12, _csx * 0.52, 0.75, 1.02, "counter")
    B(-_csx * 0.20, _csy * 0.16, 1.14, _csx * 0.56, 0.85, 0.08, "altar_white")
    B(-_csx * 0.42, _csy * 0.02, 0.12, 0.75, _csy * 0.34, 1.02, "counter")
    B(-_csx * 0.42, _csy * 0.02, 1.14, 0.85, _csy * 0.37, 0.08, "altar_white")
    _prod = ("prod_red", "prod_green", "prod_blue", "prod_gold")
    for _i, _fx in enumerate((-0.3, 0.0, 0.3)):
        _su, _sv = _csx * 0.24, _csy / 2 - 0.55
        B(_fx * _csx, _sv, 0.12, _su, 0.5, 1.85, "shelf")
        _rng = _random.Random(11 + _i * 7)
        for _lv, _lz in enumerate((0.5, 1.1, 1.6)):
            B(_fx * _csx, _sv - 0.3, _lz, _su + 0.08, 0.14, 0.06, "counter")  # board
            for _k in range(3):
                _pu = (_fx - 0.08 + _k * 0.08) * _csx + _rng.uniform(-0.05, 0.05)
                B(_pu, _sv - 0.3, _lz + 0.06, 0.2, 0.16, 0.28,
                  _prod[_rng.randrange(4)])
    # Fridge near the door, glass front facing the door (-v canonical).
    B(_csx * 0.33, -_csy / 2 + 1.05, 0.12, 1.5, 0.85, 2.0, "fridge_dark")
    B(_csx * 0.33, -_csy / 2 + 0.59, 0.55, 1.2, 0.06, 1.35, "fridge_glass")
    # Hanging sign just inside the door (blank board; text is a game/UI job).
    B(0.0, -_csy / 2 + 0.85, 2.35, 1.7, 0.07, 0.55, "sign_dark")
    if wall_h > 3.2:
        for _rx in (-0.7, 0.7):
            B(_rx, -_csy / 2 + 0.85, 2.9, 0.05, 0.05, wall_h - 2.9, "counter")
    _append_transformed(buf, tmp, (cx, cy, z0), ang)
    return _n[0]


def _add_tier1_porch_chimney(
    buf: MeshBuffer,
    cx: float,
    cy: float,
    z0: float,
    eff_sx: float,
    eff_sy: float,
    wall_h: float,
    ang: float,
    bid: int,
    orig_sx: float,
    road_dist,
) -> tuple[bool, bool]:
    """Porch + chimney for Tier1 else-branch houses, in local footprint
    coords appended rotated by ang. Porch (orig_sx <= 18): floor slab,
    sloped shed roof, posts on the south long face (local -y faces south
    when cos(ang) >= 0, else +y), skipped when the porch front edge is
    <4 m from a road centreline (road_dist(x, y), None = far).
    Chimney (even bid): 0.5x0.5x1.2 brick box on the ridge, offset from
    centre, embedded 0.6 m into the roof. Returns (porch, chimney)."""
    porch = chimney = False
    ca, sa = math.cos(ang), math.sin(ang)
    if orig_sx <= 18.0:
        sgn = -1.0 if ca >= 0 else 1.0
        _ly = sgn * (eff_sy / 2 + 1.6)
        if road_dist is None or road_dist(cx - _ly * sa, cy + _ly * ca) >= 4.0:
            porch = True
            _pw = eff_sx * 0.6
            _py0 = eff_sy / 2
            tmp = MeshBuffer()
            _add_box(tmp, 0.0, _py0 + 0.8, 0.02, _pw, 1.6, 0.18, "trim_arch", "wood_deck", 1)
            _npost = 4 if _pw >= 8.0 else 3 if _pw >= 5.0 else 2
            for _pi in range(_npost):
                _plx = -_pw / 2 + 0.2 + _pi * (_pw - 0.4) / (_npost - 1)
                _add_box(tmp, _plx, _py0 + 1.45, 0.02, 0.16, 0.16, 2.5, "trim_arch", "siding_white", 1)
            # Shed-roof wedge (top slopes from wall 2.95 down to front 2.55).
            _hw, _y0, _y1, _t = _pw / 2 + 0.15, _py0 - 0.05, _py0 + 1.85, 0.12
            _zb, _zf = 2.95, 2.55
            _wb = len(tmp.verts)
            tmp.verts.extend([
                (-_hw, _y0, _zb), (_hw, _y0, _zb), (_hw, _y1, _zf), (-_hw, _y1, _zf),
                (-_hw, _y0, _zb - _t), (_hw, _y0, _zb - _t), (_hw, _y1, _zf - _t), (-_hw, _y1, _zf - _t),
            ])
            _u0, _v0, _u1, _v1 = get_uv_rect("trim_arch", "roof_shingle")
            _quv = [(_u0, _v0), (_u1, _v0), (_u1, _v1), (_u0, _v1)]
            for _f in ((0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (1, 0, 4, 5), (0, 3, 7, 4), (1, 5, 6, 2)):
                tmp.faces.append(tuple(_wb + _i for _i in _f))
                tmp.uvs.append(list(_quv))
                tmp.mat_indices.append(1)
            if sgn < 0:  # mirror canonical +y-outward porch to the -y face
                tmp.verts = [(x, -y, z) for x, y, z in tmp.verts]
                tmp.faces = [tuple(reversed(f)) for f in tmp.faces]
            _append_transformed(buf, tmp, (cx, cy, z0), ang)
    if bid % 2 == 0:
        chimney = True
        tmp = MeshBuffer()
        _lx = (1.0 if (bid // 2) % 2 == 0 else -1.0) * eff_sx * 0.25
        _add_box(tmp, _lx, 0.0, wall_h + _gable_rise(eff_sx, eff_sy) - 0.6,
                 0.5, 0.5, 1.2, "trim_arch", "brick_red", 1)
        _append_transformed(buf, tmp, (cx, cy, z0), ang)
    return porch, chimney


def build_stage_tier1_landmarks(project_root: Path) -> dict[str, int]:
    """Build detailed Tier 1 OSM footprints + skate-flow hero plazas and props."""
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _int_mats = _get_interior_materials(materials)  # enterable interiors (church + 1 shop)
    _church_brick = _make_tiled_material("Mat_ChurchBrickRed", "trim_arch", "brick_red", 4.0, 0.85)
    M_CHURCH_BRICK = len(materials); materials.append(_church_brick)  # MODEL-LOOP AF-398: brick repeat via shader tiling (not shared-atlas UV scaling)
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col_t1 = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("Tier1_Steeple"):
            bpy.data.objects.remove(obj, do_unlink=True)

    # 1. Batch Tier 1 OSM buildings (928 buildings -> single clean merged mesh!)
    t1_bldg_buf = MeshBuffer()
    t1_count = 0
    # Round-14: per-building Tier1 wall-height scale. Annex 647456324's east
    # face sits ~6 m from the Church pano (2702,-2331) and fills the yaw270
    # frame; 0.55x reads as the low single-story brick wing in SV.
    TIER1_HEIGHT_SCALE = {647456324: 0.55}
    us72_ids = {int(r["b"]["id"]) for r in _us72_frontage_records(osm)}
    # Road-centreline distance for the Tier1 porch guard: 50 m grid buckets
    # over all OSM road segs (segs registered every <=25 m along their
    # length, so a seg within 4 m of a query point lands in the 3x3 cells).
    _t1_road_segs: list = []
    _t1_road_grid: dict[tuple[int, int], list[int]] = {}
    for _rr in osm["roads"]:
        _rpts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _rr["coords"]]
        for _ra, _rb in zip(_rpts, _rpts[1:]):
            _ri = len(_t1_road_segs)
            _t1_road_segs.append((_ra, _rb))
            _rn = max(1, int(math.hypot(_rb[0] - _ra[0], _rb[1] - _ra[1]) // 25) + 1)
            for _rk in range(_rn + 1):
                _rt = _rk / _rn
                _rx, _ry = _ra[0] + (_rb[0] - _ra[0]) * _rt, _ra[1] + (_rb[1] - _ra[1]) * _rt
                _t1_road_grid.setdefault((int(_rx // 50), int(_ry // 50)), []).append(_ri)

    def _t1_road_dist(px_: float, py_: float) -> float:
        _bd, _seen = 1e18, set()
        for _gx in range(int(px_ // 50) - 1, int(px_ // 50) + 2):
            for _gy in range(int(py_ // 50) - 1, int(py_ // 50) + 2):
                for _ri in _t1_road_grid.get((_gx, _gy), ()):
                    if _ri in _seen:
                        continue
                    _seen.add(_ri)
                    (_ax, _ay), (_bx, _by) = _t1_road_segs[_ri]
                    _dx, _dy = _bx - _ax, _by - _ay
                    _l2 = _dx * _dx + _dy * _dy
                    _tt = 0.0 if _l2 < 1e-12 else max(0.0, min(1.0, ((px_ - _ax) * _dx + (py_ - _ay) * _dy) / _l2))
                    _bd = min(_bd, math.hypot(px_ - (_ax + _dx * _tt), py_ - (_ay + _dy * _tt)))
        return _bd
    _co91_pull = []
    for _rr91 in osm["roads"]:
        if int(_rr91.get("id", -1)) == 7783603:
            _co91_pull = [latlon_to_meters(_cc91p[0], _cc91p[1], lat0, lon0) for _cc91p in _rr91["coords"]]
            break
    for b in osm["buildings"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b["coords"]]
        if classify_road_tier("", "yes", pts) != "tier1":
            continue
        # US-72 frontage is hero-built in build_stage_us72_hero.
        if int(b["id"]) in us72_ids:
            continue
        cx, cy, sx, sy, ang = _footprint_box_params(pts)
        if _pano_in_footprint(cx, cy, sx, sy, ang):
            continue  # R23 AF-058: footprint face <12 m from a pano (downtown)
        if int(b["id"]) in PULL_TO_SIDEWALK_IDS:  # slice-6: pull mass to the sidewalk line (collision follows at GLB extraction)
            _pdx, _pdy, _poff = _sidewalk_pull(cx, cy, sx, sy, ang, _co91_pull)
            cx, cy = cx + _pdx, cy + _pdy
        # 1205 / 1295 / infill Turner Lindsey lot buildings are rebuilt
        # polygon-faithfully in build_stage_lot_1205 / _1295 / _infill_1205_1295;
        # skip them here so they are not doubled as boxes.
        if any(math.hypot(cx - lx, cy - ly) < 4.0
               for lx, ly in ((148.5, -707.7), (137.2, -695.7), (144.8, -775.8),
                              (13.1, -666.7), (-19.9, -664.7), (-12.4, -684.6),
                              (112.1, -683.8), (15.8, -569.1), (83.7, -574.8),
                              (217.1, -716.4), (322.7, -753.2), (316.5, -779.6), (361.0, -683.6),
                              (687.9, -791.9), (693.8, -766.8), (587.2, -761.7), (538.7, -830.2),
                              (534.1, -818.2), (518.0, -836.4), (460.6, -830.5),
                              (1168.2, -937.0), (1184.1, -867.4), (1076.1, -805.6), (1063.1, -777.5),
                              (1023.9, -809.9), (874.9, -926.9), (808.9, -912.9), (807.5, -887.4),
                              (779.1, -884.1), (753.9, -901.9), (386.5, -667.2), (-42.2, -538.9),
                              (51.8, 699.1), (47.5, 798.9), (18.7, 861.3), (-66.3, 1205.2),
                              (-94.9, 1207.5), (-67.4, 1237.6), (-77.7, 1513.7), (-87.1, 1537.8),
                              (-79.6, 1560.2), (-34.6, 1612.3), (-12.5, 1640.9),
                              (2318.0, -2553.0), (2332.7, -2529.4))):
            continue
        z0 = _footprint_base_z(sampler, cx, cy, sx, sy, ang)
        kind = (b.get("kind") or "yes").lower()
        levels = b.get("levels", 1)
        wall_h = max(3.3, levels * 3.5) * TIER1_HEIGHT_SCALE.get(int(b["id"]), 1.0)
        if kind in ("retail", "commercial", "industrial"):
            if ARCHETYPE_STORES and _place_archetype(project_root, ("store_a", "store_b")[int(b["id"]) % 2], cx, cy, z0, sx, sy, ang, col_t1):  # slice-10 gated on prove
                t1_count += 1
                continue
            _add_oriented_building(t1_bldg_buf, cx, cy, z0, sx, sy, wall_h, ang, "window_storefront", "roof_metal", pitched=False, chamfer=0.12 if int(b["id"]) in PULL_TO_SIDEWALK_IDS else 0.0)
        elif kind == "church":
            if int(b["id"]) == 642670833:
                # AF-034: OSM polygon is a 44x78 m church+hall mass whose
                # Tier1 box read as a long blank brick wall (the separate
                # tower sat 8 m behind its south face = detached slab).
                # Rebuild as a small nave at the polygon's west end
                # (centre shifted -26.8 m along local y + 8 m east, AF-099,
                # same angle), red brick; downtown_CV / US72TailsProps
                # overlays key off these dims and build the ridge-centre
                # steeple, so no Tier1 tower/spire here.
                # R31 #1: revert R30 #3 bearing compromise (shrunk the
                # church to a distant barn at us72e_yaw0) to the R29
                # winning config: nave 11x20, centre +8/+12 from the OSM
                # footprint centre (bearing ~37deg, scored 5 at yaw0).
                _ncx, _ncy = cx + 26.8 * math.sin(ang) - 11.0, cy - 26.8 * math.cos(ang) - 16.0  # MODEL-LOOP AF-399: sync Tier1/Downtown_CV/US72TailsProps — nave centre bearing ~38deg/61m (full nave+spire in yaw0 frame, fringe at yaw90)
                # Enterable prototype: open shell (door on local -y face,
                # altar at +y) + interior kit in the same buffer. The
                # Downtown_CV roof overlay sits above the eave and the
                # US72TailsProps west panel is segmented to match (below);
                # neither seals the doorway.
                _cw_h = max(4.8, wall_h)
                _add_oriented_building_open(t1_bldg_buf, _ncx, _ncy, z0, 11.0, 20.0, _cw_h, ang, "brick_red", "roof_shingle", pitched=True, door_face="ny", wall_mat_idx=M_CHURCH_BRICK)
                _build_church_interior(t1_bldg_buf, _ncx, _ncy, z0, ang, 11.0, 20.0, _cw_h, _int_mats)
                _tmp9w = MeshBuffer()  # slice-9: framed north-face windows (south face gets US72Tails panels+frames)
                for _wly9 in (-7.5, -2.5, 0.0, 2.5, 7.5):  # slice-12: taller panels aligned approx with interior stained-glass bay (centre ly=0)
                    _add_box(_tmp9w, -(11.0 / 2 + 0.06), _wly9, 1.3, 0.06, 1.8, 2.8, "trim_arch", "siding_white", 1)
                    _add_box(_tmp9w, -(11.0 / 2 + 0.10), _wly9, 1.3, 0.08, 1.6, 2.6, "trim_arch", "window_residential", 1)
                for _csx9, _csy9 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):  # slice-9 anti-blocky: corner trim strips catch light (open shell — chamfer would slit corners)
                    _add_box(_tmp9w, _csx9 * 5.5, _csy9 * 10.0, 0.0, 0.26, 0.26, _cw_h, "trim_arch", "brick_red", 1)
                _append_transformed(t1_bldg_buf, _tmp9w, (_ncx, _ncy, z0), ang)
                t1_count += 1
                continue
            if _place_archetype(project_root, "church", cx, cy, z0, sx, sy, ang, col_t1):  # slice-10: generic church if adopted (currently rejected — no CC0 candidate)
                t1_count += 1
                continue
            _add_oriented_building(t1_bldg_buf, cx, cy, z0, sx, sy, max(4.8, wall_h), ang, "brick_tan", "roof_shingle", pitched=True)
            # Steeple at the front (-y local) footprint edge: brick tower
            # box + white 4-sided spire cone (separate objects in col_t1).
            _tw_h = max(4.8, wall_h) + 3.2
            _tlx, _tly = sx * 0.32, -sy / 2
            _tca, _tsa = math.cos(ang), math.sin(ang)
            _twx = cx + _tlx * _tca - _tly * _tsa
            _twy = cy + _tlx * _tsa + _tly * _tca
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(_twx, _twy, z0 + _tw_h / 2))
            _tower = bpy.context.active_object
            _tower.name = f"Tier1_SteepleTower_{t1_count}"
            _tower.scale = (1.6, 1.6, _tw_h)
            _tower.rotation_euler = (0.0, 0.0, ang)
            _tower.data.materials.append(_make_solid_material("Mat_Tier1_SteepleBrick", (0.62, 0.50, 0.38, 1.0), 0.85))
            for _uc in list(_tower.users_collection):
                _uc.objects.unlink(_tower)
            col_t1.objects.link(_tower)
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.3, radius2=0.05, depth=4.4,
                                            location=(_twx, _twy, z0 + _tw_h + 2.2))
            _spire = bpy.context.active_object
            _spire.name = f"Tier1_Steeple_{t1_count}"
            _spire.rotation_euler = (0.0, 0.0, ang + math.pi / 4)
            _spire.data.materials.append(_make_solid_material("Mat_Tier1_SteepleWhite", (0.92, 0.92, 0.90, 1.0), 0.85))
            for _uc in list(_spire.users_collection):
                _uc.objects.unlink(_spire)
            col_t1.objects.link(_spire)
        elif kind == "roof":
            # Open sheds/canopies rendered as houses read wrong (e.g. mini
            # white house in Wheeler yaw270 lot): plain shed massing.
            _add_oriented_building(t1_bldg_buf, cx, cy, z0, sx, sy, wall_h, ang, "concrete_wall", "roof_metal", pitched=False)
        elif int(b["id"]) == 647456324:
            # NW school annex at Church x College: Tier1 box (126x52 m) SE
            # corner reaches the College-SW corridor (top-down diagnostic
            # bl_church_topdown); brick_red walls + metal roof per SV.
            _add_oriented_building(t1_bldg_buf, cx, cy, z0, sx, sy, wall_h, ang, "brick_red", "roof_metal", pitched=True)
        elif int(b["id"]) == 642668949:
            # Enterable shop prototype: closest kept frontage building to
            # the downtown pano (2279.6,-3041.1) in the R23 storefront
            # loop (<60 m, passes _pano_in_footprint). Kind=garages would
            # take the else-branch ranch rescale below, so the shell keeps
            # those 14.5x10 dims/hash tile, but as an open shell with the
            # door on the pano-facing local face + shop interior kit.
            # The downtown storefront overlay band (original-footprint
            # dims) is pre-existing and untouched -- its alignment with
            # this rescaled shell is a known mismatch, door included.
            _ssx9, _ssy9 = min(sx, 14.5), min(sy, 10.0)
            _stile9 = ("siding_white", "siding_gray", "brick_tan")[int(b["id"]) % 3]
            _ca9, _sa9 = math.cos(ang), math.sin(ang)
            _dx9, _dy9 = 2279.6 - cx, -3041.1 - cy
            _lx9, _ly9 = _dx9 * _ca9 + _dy9 * _sa9, -_dx9 * _sa9 + _dy9 * _ca9
            if abs(_lx9) / _ssx9 >= abs(_ly9) / _ssy9:
                _sdoor9 = "px" if _lx9 >= 0 else "nx"
            else:
                _sdoor9 = "py" if _ly9 >= 0 else "ny"
            _add_oriented_building_open(t1_bldg_buf, cx, cy, z0, _ssx9, _ssy9, wall_h, ang, _stile9, "roof_shingle", pitched=True, door_face=_sdoor9)
            _build_shop_interior(t1_bldg_buf, cx, cy, z0, ang, _ssx9, _ssy9, wall_h, _sdoor9, _int_mats)
            for _sgn9 in (1.0, -1.0):  # else-branch windows, minus any in the doorway
                for _lx9w in (-_ssx9 / 3.0, 0.0, _ssx9 / 3.0):
                    if (_sdoor9 == ("py" if _sgn9 > 0 else "ny")) and abs(_lx9w) < 1.0:
                        continue
                    _tmp9 = MeshBuffer()
                    _add_box(_tmp9, _lx9w, _sgn9 * (_ssy9 / 2 + 0.05), 1.15, 1.3, 0.08, 1.5,
                             "trim_arch", "window_residential", 1)
                    _wb9 = len(t1_bldg_buf.verts)
                    for _vx9, _vy9, _vz9 in _tmp9.verts:
                        t1_bldg_buf.verts.append((cx + _vx9 * _ca9 - _vy9 * _sa9,
                                                  cy + _vx9 * _sa9 + _vy9 * _ca9, z0 + _vz9))
                    for _f9 in _tmp9.faces:
                        t1_bldg_buf.faces.append(tuple(_wb9 + _i for _i in _f9))
                    t1_bldg_buf.uvs.extend(_tmp9.uvs)
                    t1_bldg_buf.mat_indices.extend(_tmp9.mat_indices)
            # Porch (helper) sits on the -y/+y face opposite the door here;
            # skip the helper if the door ever lands on the porch face.
            _porch9 = "ny" if _ca9 >= 0 else "py"
            if _sdoor9 != _porch9:
                _add_tier1_porch_chimney(t1_bldg_buf, cx, cy, z0, _ssx9, _ssy9, wall_h, ang,
                                         int(b["id"]), sx, _t1_road_dist)
            _tmp9c = MeshBuffer()  # slice-9 anti-blocky: corner trim strips on the open shop shell
            for _csx9, _csy9 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                _add_box(_tmp9c, _csx9 * _ssx9 / 2, _csy9 * _ssy9 / 2, 0.0, 0.24, 0.24, wall_h, "trim_arch", _stile9, 1)
            _append_transformed(t1_bldg_buf, _tmp9c, (cx, cy, z0), ang)
        else:
            # AF-036 rule (was id-tuple 642670938/964/934, all >15 so still
            # hit; 938 is US-72 hero-built and skipped above): oversize
            # houses read as long warehouse blocks at full footprint.
            # Rescale to <=14.5x10.0 ranch footprints. ALL else-branch
            # houses take the hashed wall tile (uncapped previously
            # stretched window_residential over the whole walls; the
            # gable follows the wall tile in _add_oriented_building) +
            # shingle pitched roof + window boxes on both long faces
            # (keeps windows visible under siding/brick tiles) + porch
            # (orig sx <= 18, road-guarded) / chimney (even id).
            _wsx, _wsy = (min(sx, 14.5), min(sy, 10.0)) if max(sx, sy) > 15 else (sx, sy)
            if int(b["id"]) not in PULL_TO_SIDEWALK_IDS:  # slice-10: generic archetype first (pulled downtown masses keep procedural + overlay alignment)
                _arch_cat = "barn" if (ARCHETYPE_BARN and kind == "barn") else (("house_a", "house_b", "house_c")[int(b["id"]) % 3] if ARCHETYPE_HOUSES else None)
                if _arch_cat and _place_archetype(project_root, _arch_cat, cx, cy, z0, _wsx, _wsy, ang, col_t1, max_h=9.0):
                    t1_count += 1
                    continue
            _wtile_t1 = ("siding_white", "siding_gray", "brick_tan")[int(b["id"]) % 3]
            _wtile_r = "roof_metal" if int(b["id"]) % 10 < 3 else "roof_shingle"  # MODEL-LOOP: hashed light-metal roofs break uniform dark slate
            _add_oriented_building(t1_bldg_buf, cx, cy, z0, _wsx, _wsy, wall_h, ang, _wtile_t1, _wtile_r, pitched=True, chamfer=0.12 if int(b["id"]) in PULL_TO_SIDEWALK_IDS else 0.0)  # slice-9 anti-blocky: hero chamfer on pulled masses only
            _wca, _wsa = math.cos(ang), math.sin(ang)
            for _sgn_w in (1.0, -1.0):
                for _lx_w in (-_wsx / 3.0, 0.0, _wsx / 3.0):
                    _tmp_w = MeshBuffer()
                    _add_box(_tmp_w, _lx_w, _sgn_w * (_wsy / 2 + 0.05), 1.15, 1.3, 0.08, 1.5,
                             "trim_arch", "window_residential", 1)
                    _wb0 = len(t1_bldg_buf.verts)
                    for _vx, _vy, _vz in _tmp_w.verts:
                        t1_bldg_buf.verts.append((cx + _vx * _wca - _vy * _wsa,
                                                  cy + _vx * _wsa + _vy * _wca, z0 + _vz))
                    for _f_w in _tmp_w.faces:
                        t1_bldg_buf.faces.append(tuple(_wb0 + _i for _i in _f_w))
                    t1_bldg_buf.uvs.extend(_tmp_w.uvs)
                    t1_bldg_buf.mat_indices.extend(_tmp_w.mat_indices)
            _add_tier1_porch_chimney(t1_bldg_buf, cx, cy, z0, _wsx, _wsy, wall_h, ang,
                                    int(b["id"]), sx, _t1_road_dist)
        t1_count += 1
    if t1_bldg_buf.faces:
        mesh_buffer_to_object("Tier1_Rogersville_Buildings", t1_bldg_buf, materials, col_t1)

    # 2. Create shared skate-prop meshes for Tier 1 instancing
    prop_meshes: dict[str, bpy.types.Mesh] = {}
    prop_builders = {
        "Prop_Handrail": build_skate_handrail(4.0, 0.75, 0.0),
        "Prop_SlopedRail": build_skate_handrail(2.8, 0.75, 0.96),
        "Prop_Ledge": build_skate_ledge(4.0, 0.8, 0.45),
        "Prop_StairSet": build_stair_set(3.2, 6, 0.40, 0.16),
        "Prop_ParkingBlock": build_parking_block(),
        "Prop_Bench": build_bench(),
        "Prop_PicnicTable": build_picnic_table(),
        "Prop_LightPole": build_light_pole(),
    }
    for pname, pbuf in prop_builders.items():
        pobj = mesh_buffer_to_object(pname + "_Template", pbuf, materials, cols["04_Materials_And_Trim_Atlas"])
        pobj.hide_viewport = True
        pobj.hide_render = True
        prop_meshes[pname] = pobj.data

    placed_props = 0

    def _place_prop(key: str, x: float, y: float, z: float, rot_z: float = 0.0) -> None:
        nonlocal placed_props
        obj = bpy.data.objects.new(f"{key}_{placed_props}", prop_meshes[key])
        obj.location = (x, y, z)
        obj.rotation_euler = (0.0, 0.0, rot_z)
        col_t1.objects.link(obj)
        placed_props += 1

    # 3. Hero Skate Plazas (concrete lots, fountain plaza, school courtyard, parks, US-72 lots)
    plaza_buf = MeshBuffer()

    def _add_plaza_pad(px: float, py: float, sx: float, sy: float, tile_id: str) -> float:
        pz = sampler.sample(px, py)
        _add_box(plaza_buf, px, py, pz - 0.10, sx, sy, 0.14, "trim_roads", tile_id, 0)
        return pz + 0.04

    # A) Town Hall area: NO invented plaza props (SV 360 shows grass,
    # brick sidewalk and a concrete FDC pad only — hero-built in
    # build_stage_wheeler_hero)._pad removed too (Tier-1 sidewalk covers it).

    # B) Rogersville Public Library (74 Bank St, ~2527, -2608)
    lib_z = _add_plaza_pad(2527.0, -2608.0, 34.0, 26.0, "parking_stall")
    _place_prop("Prop_StairSet", 2527.0, -2598.0, lib_z, 1.57)
    _place_prop("Prop_Handrail", 2520.0, -2598.0, lib_z, 0.0)
    for px in range(2514, 2542, 6):
        _place_prop("Prop_ParkingBlock", float(px), -2616.0, lib_z, 0.0)

    # C) Lauderdale County High School (201 Cedar St, ~2460, -2226)
    hs_z = _add_plaza_pad(2460.0, -2226.0, 80.0, 60.0, "sidewalk_concrete")
    for sx_off in (-20.0, 0.0, 20.0):
        _place_prop("Prop_StairSet", 2460.0 + sx_off, -2238.0, hs_z, 1.57)
        _place_prop("Prop_SlopedRail", 2461.6 + sx_off, -2238.0, hs_z, 1.57)
        _place_prop("Prop_Ledge", 2460.0 + sx_off, -2214.0, hs_z, 0.0)
    _place_prop("Prop_LightPole", 2425.0, -2250.0, hs_z, 0.0)
    _place_prop("Prop_LightPole", 2495.0, -2200.0, hs_z, 3.14)

    # D) 51 Turner Lindsey Rd (Rogersville UMC) & Turner Lindsey / Rose St corridor
    umc_z = _add_plaza_pad(1110.0, -1100.0, 46.0, 36.0, "parking_stall")
    # NOTE: append to plaza_buf (created below as Tier1_Skate_Plazas_And_Pads);
    # t1_bldg_buf was already converted to a mesh object above, so adding there would drop it.
    _add_oriented_building(plaza_buf, 1110.0, -1088.0, umc_z, 18.0, 26.0, 5.4, 0.0, "brick_tan", "roof_shingle", pitched=True)
    _place_prop("Prop_StairSet", 1110.0, -1104.0, umc_z, 1.57)
    _place_prop("Prop_SlopedRail", 1111.5, -1104.0, umc_z, 1.57)
    for px in range(1092, 1130, 6):
        _place_prop("Prop_ParkingBlock", float(px), -1114.0, umc_z, 0.0)
    _place_prop("Prop_Handrail", 1102.0, -1108.0, umc_z, 0.0)

    # E) US-72 Commercial Strip Parking Lots (Shell, McDonald's, Hardee's, Marathon)
    for cx, cy in [(2250.0, -2700.0), (2328.0, -2726.0), (2252.0, -2593.0), (2479.0, -2667.0)]:
        lot_z = _add_plaza_pad(cx, cy - 12.0, 28.0, 20.0, "parking_stall")
        _place_prop("Prop_Ledge", cx - 6.0, cy - 18.0, lot_z, 0.0)
        _place_prop("Prop_ParkingBlock", cx, cy - 8.0, lot_z, 0.0)
        _place_prop("Prop_ParkingBlock", cx + 6.0, cy - 8.0, lot_z, 0.0)

    # F) Heritage Park / Lovers Lane Park / Graceland Park
    for p in osm["parks"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in p["coords"]]
        cx, cy, sx, sy, _ = _footprint_box_params(pts)
        pk_z = _add_plaza_pad(cx, cy, min(40.0, sx * 0.5), min(40.0, sy * 0.5), "sidewalk_concrete")
        _place_prop("Prop_PicnicTable", cx - 4.0, cy, pk_z, 0.0)
        _place_prop("Prop_PicnicTable", cx + 4.0, cy, pk_z, 0.0)
        _place_prop("Prop_Bench", cx, cy + 6.0, pk_z, 0.0)
        _place_prop("Prop_Handrail", cx, cy - 6.0, pk_z, 0.0)

    mesh_buffer_to_object("Tier1_Skate_Plazas_And_Pads", plaza_buf, materials, col_t1)
    return {"tier1_buildings": t1_count, "skate_props_placed": placed_props}


def build_stage_tier2_instances(project_root: Path) -> dict[str, int]:
    """Instance Tier 2 buildings, roadside trees, and merged woodland canopy masses."""
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col_t2 = cols["03_Outer_5Mile_Instances"]

    def _source_mesh_buffer(t_obj, bake_world: bool = False) -> MeshBuffer:
        # bake_world: imported GLBs may carry axis conversion on the object,
        # so Kenney buffers need matrix_world baked in (native templates don't).
        src_mesh = t_obj.data
        mw = t_obj.matrix_world if bake_world else None
        buf = MeshBuffer(
            verts=[tuple(mw @ v.co) if mw else tuple(v.co) for v in src_mesh.vertices],
            faces=[tuple(p.vertices) for p in src_mesh.polygons],
            mat_indices=[p.material_index for p in src_mesh.polygons],
        )
        if src_mesh.uv_layers.active:
            uv_data = src_mesh.uv_layers.active.data
            buf.uvs = [[tuple(uv_data[li].uv) for li in p.loop_indices] for p in src_mesh.polygons]
        return buf

    # Build shared Tier 2 archetype buffers once (hidden templates kept in 04)
    archetype_buffers = build_tier2_archetypes()
    for aname, abuf in archetype_buffers.items():
        aobj = mesh_buffer_to_object(f"Arch_{aname}_Template", abuf, materials, cols["04_Materials_And_Trim_Atlas"])
        aobj.hide_viewport = True
        aobj.hide_render = True

    # AF-005 pools: kind -> [(merged_name, buffer, materials, base_sx, base_sy)].
    # Existing entries use the shared trim materials; Kenney entries (below)
    # keep their own colormap material/UVs, so each variant merges into its
    # own mesh (same pattern as the per-prototype trees in section 2).
    _T2_BASE_DIMS = {
        "ranch_house": (14.0, 9.0), "farmhouse": (12.0, 9.5),
        "metal_barn": (18.0, 12.0), "commercial_box": (16.0, 12.0),
        "church_hall": (15.0, 22.0), "lakeside_cabin": (10.0, 8.0),
    }
    t2_pools: dict[str, list[tuple]] = {
        name: [(name, buf, materials, *_T2_BASE_DIMS[name])]
        for name, buf in archetype_buffers.items() if name in _T2_BASE_DIMS
    }

    def _drop_imported(objs) -> None:
        for _o in objs:
            _mesh = _o.data if _o.type == "MESH" else None
            bpy.data.objects.remove(_o, do_unlink=True)
            if _mesh is not None and _mesh.users == 0:
                bpy.data.meshes.remove(_mesh)

    # AF-010 REOPENED: a Mix-node multiply does not survive glTF export
    # (exporter drops Blender-only nodes), so roofs exported saturated
    # emerald despite the node tint. Bake into the colormap pixels instead:
    # 70% toward luminance, then warm multiply; the exported GLB texture
    # then carries the muted color. All six Kenney picks share one 512x512
    # colormap.png datablock, so bake idempotently: a per-loader name set
    # plus a datablock custom prop (same-session reruns re-import the same
    # datablock) — never double-apply. No Mix node; Base Color keeps its
    # direct TEX_IMAGE link at the default (white) factor.
    _kenney_baked: set[str] = set()

    def _tint_kenney_material(mat) -> None:
        if mat is None or not mat.node_tree:
            return
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None or "Base Color" not in bsdf.inputs:
            return
        bc = bsdf.inputs["Base Color"]
        if not bc.links or bc.links[0].from_node.type != "TEX_IMAGE":
            return
        img = bc.links[0].from_node.image
        if img is None or img.name in _kenney_baked or "kenney_desat_baked" in img:
            return
        _kenney_baked.add(img.name)
        if img.size[0] == 0 or img.size[1] == 0:
            return
        px = list(img.pixels)
        for i in range(0, len(px) - 3, 4):
            r, g, b = px[i], px[i + 1], px[i + 2]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            px[i] = (lum * 0.7 + r * 0.3) * 0.92
            px[i + 1] = (lum * 0.7 + g * 0.3) * 0.88
            px[i + 2] = (lum * 0.7 + b * 0.3) * 0.80
        img.pixels.foreach_set(px)
        img["kenney_desat_baked"] = True
        try:
            img.pack()
        except Exception:
            pass

    _kenney_dir = project_root / "assets" / "imported" / "kenney_suburban" / "extracted" / "Models" / "GLB format"
    for _code, (_kind, _target_w) in KENNEY_TIER2_PICKS.items():
        _path = _kenney_dir / f"building-type-{_code}.glb"
        if not _path.exists():
            print(f"[tier2] Kenney building-type-{_code} missing ({_path}), skipped")
            continue
        _before = set(bpy.data.objects.keys())
        bpy.ops.import_scene.gltf(filepath=str(_path))
        bpy.context.view_layer.update()  # matrix_world valid for bake_world
        _new = [o for o in bpy.data.objects if o.name not in _before]
        _mesh_objs = [o for o in _new if o.type == "MESH" and o.data.vertices and o.data.materials]
        for _mo in _mesh_objs:  # slice-14: same roof remap as the archetype loader (Tier2 Kenney houses were still green-roofed)
            _remap_kenney_roofs(_mo.data, _code)
        _buf = MeshBuffer()
        _mats: list = []
        for _o in _mesh_objs:
            _b = _source_mesh_buffer(_o, bake_world=True)
            _off, _moff = len(_buf.verts), len(_mats)
            _buf.verts.extend(_b.verts)
            _buf.faces.extend(tuple(_off + i for i in f) for f in _b.faces)
            _buf.uvs.extend(_b.uvs)
            _buf.mat_indices.extend(_moff + m for m in _b.mat_indices)
            _mats.extend(list(_o.data.materials))
        for _m in _mats:  # AF-010 recolor (no-op without a texture link)
            _tint_kenney_material(_m)
        if not _buf.faces:
            print(f"[tier2] Kenney building-type-{_code}: no mesh imported, skipped")
            _drop_imported(_new)
            continue
        # Normalise to the box-archetype convention: centred on origin,
        # ground at z=0, uniform scale to the model's target width.
        _xs = [v[0] for v in _buf.verts]
        _ys = [v[1] for v in _buf.verts]
        _zs = [v[2] for v in _buf.verts]
        _w = max(_xs) - min(_xs)
        if _w < 1e-6:
            print(f"[tier2] Kenney building-type-{_code}: degenerate width, skipped")
            _drop_imported(_new)
            continue
        _s = _target_w / _w
        _cx, _cy, _z0 = (min(_xs) + max(_xs)) / 2, (min(_ys) + max(_ys)) / 2, min(_zs)
        # AF-010: ×0.92 uniform on the baked verts (target 12->11.04,
        # u 10->9.2) to sit lower; pool base dims below keep _target_w/_s,
        # so the OSM-footprint stretch preserves the shrink (not just height).
        _buf.verts = [((x - _cx) * _s * 0.92, (y - _cy) * _s * 0.92, (z - _z0) * _s * 0.92) for x, y, z in _buf.verts]
        t2_pools.setdefault(_kind, []).append(
            (f"kenney_{_code}", _buf, _mats, _target_w, (max(_ys) - min(_ys)) * _s)
        )
        _drop_imported(_new)  # buffers captured; keep only merged instances

    # 1. Tier 2 buildings across 5-mile radius, merged per archetype into single
    # meshes (same transforms/scales as the old per-building objects, but ~7 objects
    # instead of thousands of nodes for clean .glb/.fbx export)
    merged_buildings: dict[str, MeshBuffer] = {}
    merged_mats: dict[str, list] = {}
    b_instances = 0
    # Rural tails (docs/coverage/RURAL_TAILS_AUDIT.md): audited bare ways bypass
    # the FOCUS_RECT / odd-road-parity gates below, hard-clipped to TERRAIN_RECT
    # (terrain exists only there). Buildings: centroid <62 m of a tail centreline
    # (same frontage distance as _us72_frontage_records).
    _TAIL_WAYS = frozenset({7779012, 7784296, 7778697, 607799628, 1540085623, 96663508})
    _tail_lines = [[latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
                   for r in osm["roads"] if int(r["id"]) in _TAIL_WAYS]
    _t2_boxes: list[tuple[float, float, float, float, float]] = []  # placed tier2 footprints (tail-tree guard)
    tail_buildings = 0
    us72_ids_t2 = {int(r["b"]["id"]) for r in _us72_frontage_records(osm)}
    _co91_pull_t2 = []
    for _rr91 in osm["roads"]:
        if int(_rr91.get("id", -1)) == 7783603:
            _co91_pull_t2 = [latlon_to_meters(_cc91p[0], _cc91p[1], lat0, lon0) for _cc91p in _rr91["coords"]]
            break
    for b in osm["buildings"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b["coords"]]
        cx, cy, sx, sy, ang = _footprint_box_params(pts)
        _in_focus = FOCUS_RECT[0] <= cx <= FOCUS_RECT[1] and FOCUS_RECT[2] <= cy <= FOCUS_RECT[3]
        _is_tail_b = (not _in_focus and TERRAIN_RECT[0] <= cx <= TERRAIN_RECT[1]
                      and TERRAIN_RECT[2] <= cy <= TERRAIN_RECT[3]
                      and _lines_dist(cx, cy, _tail_lines) < 62.0)
        if not (_in_focus or _is_tail_b):
            continue
        # US-72 frontage is hero-built in build_stage_us72_hero.
        if int(b["id"]) in us72_ids_t2:
            continue
        if classify_road_tier("", "yes", pts) == "tier1":
            continue
        if _pano_in_footprint(cx, cy, sx, sy, ang):
            continue  # R23 AF-058/059: footprint face <12 m from a pano (downtown)
        if int(b["id"]) in PULL_TO_SIDEWALK_IDS:  # slice-13: Tier2 masses for the pulled downtown ids (181/182/183/189 are tier2-classified — Tier1 pull never reached them)
            _pdx, _pdy, _poff = _sidewalk_pull(cx, cy, sx, sy, ang, _co91_pull_t2)
            cx, cy = cx + _pdx, cy + _pdy
        kind = (b.get("kind") or "yes").lower()
        name_l = (b.get("name") or "").lower()
        if "church" in kind or "church" in name_l:
            key = "church_hall"
        elif "barn" in kind or "farm_auxiliary" in kind or (sx * sy > 800 and "retail" not in kind):
            key = "metal_barn"
        elif "retail" in kind or "commercial" in kind or "industrial" in kind:
            key = "commercial_box"
        elif cy < -3400.0:
            key = "lakeside_cabin"
        elif b.get("levels", 1) >= 2:
            key = "farmhouse"
        else:
            key = "ranch_house"

        z0 = _footprint_base_z(sampler, cx, cy, sx, sy, ang)
        if z0 < -32.5:
            continue
        # Rotate variants within the kind pool by building id (stable per
        # building); singleton pools (church/barn/...) always pick entry 0.
        _pool = t2_pools[key]
        _idx = int(b["id"]) % len(_pool)
        if int(b["id"]) in (649587209, 649587211):
            # Overlay-dependent: box ranch_house only (pool[0]), never Kenney.
            _pool = t2_pools["ranch_house"]; _idx = 0
        v_name, v_buf, v_mats, base_sx, base_sy = _pool[_idx]
        buf = merged_buildings.setdefault(v_name, MeshBuffer())
        merged_mats.setdefault(v_name, v_mats)
        # AF-074 rule (was id-tuple 642670931/963, still hit: areas <800
        # now ranch_house, max>15): oversize ranches stretch the archetype
        # to warehouse length; cap at 15x11 m. Overlay stages for the
        # forced ranch ids (649587209/211) mirror this cap.
        _csx_t2, _csy_t2 = (sx, sy) if int(b["id"]) in PULL_TO_SIDEWALK_IDS else ((min(sx, 15.0), min(sy, 11.0)) if (key == "ranch_house" and max(sx, sy) > 15) else (sx, sy))  # slice-13: pulled masses use full footprint so the Tier2 face coincides with the overlay face (ranch cap would inset it metres behind)
        _append_transformed(
            buf,
            v_buf,
            (cx, cy, z0),
            ang,
            (max(0.4, min(3.5, _csx_t2 / base_sx)), max(0.4, min(3.5, _csy_t2 / base_sy)), 1.0),
        )
        b_instances += 1
        _t2_boxes.append((cx, cy, sx, sy, ang))
        if _is_tail_b:
            tail_buildings += 1

    for arch_name, arch_buf in merged_buildings.items():
        if arch_buf.faces:
            mesh_buffer_to_object(f"Tier2_{arch_name}", arch_buf, merged_mats[arch_name], col_t2)

    # 2. Existing scene trees (dark_cypress, dead_tree, gothic_oak) along roads & parks,
    # merged per prototype tree into single meshes (preserving each tree's own materials/UVs)
    tree_sources: list[tuple[str, MeshBuffer, list]] = []
    for tree_name in ("gothic_oak", "dark_cypress", "dead_tree"):
        t_proto = bpy.data.objects.get(tree_name)
        if t_proto is not None and t_proto.type == "MESH":
            tree_sources.append((tree_name, _source_mesh_buffer(t_proto), list(t_proto.data.materials)))
    tree_instances = 0
    _t2_pine_swaps = 0  # R33 #4: roadside pine->gothic_oak swaps at the site below
    tail_trees = 0
    merged_trees: dict[str, MeshBuffer] = {}
    if tree_sources:
        seen_cells: set[tuple[int, int]] = set()
        _median_chains = _us72_median_chains(osm, lat0, lon0)

        def _tail_stations(pts, step=40.0):
            # Arc-length stations (tx, ty, off_x, off_y): ±14 m perpendicular
            # to the road, alternating side (existing verge offset magnitude).
            _cum = [0.0]
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                _cum.append(_cum[-1] + math.hypot(bx - ax, by - ay))
            _side, _d = 1.0, step / 2
            while _d < _cum[-1]:
                _i = next(i for i in range(len(pts) - 1) if _cum[i] <= _d <= _cum[i + 1])
                _sl = (_cum[_i + 1] - _cum[_i]) or 1.0
                _t = (_d - _cum[_i]) / _sl
                _ux = (pts[_i + 1][0] - pts[_i][0]) / _sl
                _uy = (pts[_i + 1][1] - pts[_i][1]) / _sl
                yield (pts[_i][0] + (pts[_i + 1][0] - pts[_i][0]) * _t,
                       pts[_i][1] + (pts[_i + 1][1] - pts[_i][1]) * _t,
                       -_uy * 14.0 * _side, _ux * 14.0 * _side)
                _side = -_side
                _d += step

        def _in_t2_footprint(x, y):
            for _bx, _by, _bsx, _bsy, _bang in _t2_boxes:
                _ca, _sa = math.cos(_bang), math.sin(_bang)
                _dx, _dy = x - _bx, y - _by
                if abs(_dx * _ca + _dy * _sa) <= _bsx / 2 and abs(-_dx * _sa + _dy * _ca) <= _bsy / 2:
                    return True
            return False

        for r_idx, r in enumerate(osm["roads"]):
            _is_tail = int(r["id"]) in _TAIL_WAYS
            if r_idx % 2 != 0 and not _is_tail:
                continue
            if _is_tail:
                _cands = [(pi, tx, ty, oxo, oyo) for pi, (tx, ty, oxo, oyo) in enumerate(
                    _tail_stations([latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]))]
            else:
                _cands = [(pi, *latlon_to_meters(c[0], c[1], lat0, lon0),
                           14.0 if pi % 2 == 0 else -14.0, 14.0 if r_idx % 4 == 0 else -14.0)
                          for pi, c in enumerate(r["coords"][::3])]
            for pt_idx, tx, ty, _offx, _offy in _cands:
                if not _is_tail and not (FOCUS_RECT[0] - 30.0 <= tx <= FOCUS_RECT[1] + 30.0 and FOCUS_RECT[2] - 30.0 <= ty <= FOCUS_RECT[3] + 30.0):
                    continue
                if not _is_tail:
                    # 75 m cell dedupe is a vertex-density artefact; arc-length
                    # stations are already spaced, so tails skip it.
                    cell = (int(tx // 75), int(ty // 75))
                    if cell in seen_cells:
                        continue
                    seen_cells.add(cell)
                # Offset slightly off-road onto roadside verge
                ox = tx + _offx
                oy = ty + _offy
                if _is_tail and not (TERRAIN_RECT[0] <= ox <= TERRAIN_RECT[1] and TERRAIN_RECT[2] <= oy <= TERRAIN_RECT[3]):
                    continue
                if math.hypot(ox - 3097.1, oy + 2921.5) < 20.0:
                    oy -= 18.0  # AF-035: junction-corner tree at (3112,-2925) stood on the US-72 pavement edge; set back into the yard (S)
                if _in_us72_median(ox, oy, _median_chains):
                    continue  # divided US-72 median (r20 bl_us72w_yaw270 defect)
                oz = sampler.sample(ox, oy)
                if oz < (-32.0 if _is_tail else -32.5):
                    continue
                if 1980.0 <= ox <= 2200.0 and -2850.0 <= oy <= -2620.0:
                    continue  # market sign sightline corridor (SV rounds)
                if math.hypot(ox - 2461.1, oy + 2942.0) < 40.0:
                    continue  # Spring pano foreground (round-14: merged Tier2
                    # cypress at ~(2470,-2956) dominated SV yaw180)
                if _near_pano(ox, oy, 15.0):
                    continue  # R23: pano foreground keep-out (AF-060/064)
                if _is_tail and _in_t2_footprint(ox, oy):
                    continue  # not inside a placed tier2 building footprint
                t_name, t_buf, _t_mats = tree_sources[(r_idx + pt_idx) % len(tree_sources)]
                if t_name == "dark_cypress" and math.hypot(ox + 235.8, oy + 581.6) < 30.0:
                    # AF-017: raycast-ID'd Trees_dark_cypress instance at
                    # (-245.5,-566.4) scale1.4, 18.0m from TL pano (way
                    # 7774667 pt12) = yaw0 foreground toy pine -> gothic_oak
                    # same coords/scale (broadleaf).
                    t_name, t_buf, _t_mats = tree_sources[0]
                if t_name == "dead_tree" and math.hypot(ox - 684.3, oy + 834.5) < 25.0:
                    # AF-053: tier2 dead_tree at ~(669,-840) stood leafless
                    # centre-left over the tl688 curved drive (SV: leafy oak);
                    # swap species at same spot/scale.
                    t_name, t_buf, _t_mats = tree_sources[0]
                if t_name in ("pine_2", "dark_cypress") and (
                        _near_pano(ox, oy, 60.0)
                        or math.hypot(_offx, _offy) < 35.0):
                    # R28 #10/#14/#16 + R30 #1: tiered toy pines crop huge in
                    # pano foregrounds (mcleanmid_yaw180, downtown_yaw180) —
                    # the tier2 source list here has no pine_2, so
                    # dark_cypress (PineTree_1) is the tiered form; broadleaf
                    # same spot. Radius 25 -> 60 m (R29: still failed 10+
                    # views). Swap is before _append_transformed below, so no
                    # pine_2/dark_cypress placement survives within 60 m.
                    # R33 #4 (critic R32: toy tiered pines at roadside in
                    # pano views): also swap when the road offset <35 m.
                    # Every placement here is a verge offset (tail stations
                    # 14 m perp, non-tail points hypot(14,14)=19.8 m), so
                    # dark_cypress never survives in this loop; pines are
                    # kept only >=35 m deep in forest (terrain stages).
                    _t2_pine_swaps += 1
                    t_name, t_buf, _t_mats = next(
                        (s for s in tree_sources if s[0] == "gothic_oak"),
                        tree_sources[0])
                sc = 1.4 + ((r_idx + pt_idx) % 4) * 0.25
                rot_z = ((r_idx * 37 + pt_idx * 53) % 360) * math.pi / 180.0
                _append_transformed(
                    merged_trees.setdefault(t_name, MeshBuffer()),
                    t_buf,
                    (ox, oy, oz),
                    rot_z,
                    (sc, sc, sc),
                )
                tree_instances += 1
                if _is_tail:
                    tail_trees += 1
                if tree_instances >= 900:
                    break
            if tree_instances >= 900:
                break
        tree_mats_by_name = {n: m for n, _b, m in tree_sources}
        for t_name, t_buf in merged_trees.items():
            if t_buf.faces:
                mesh_buffer_to_object(f"Trees_{t_name}", t_buf, tree_mats_by_name[t_name], col_t2)

    # 3. Woodland canopy patches along OSM woods & lakeside hills, merged into one mesh
    canopy_buf = MeshBuffer()
    canopy_instances = 0
    for w_idx, w in enumerate(osm.get("woods", [])):
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in w["coords"]]
        cx, cy, sx, sy, ang = _footprint_box_params(pts)
        if not (FOCUS_RECT[0] <= cx <= FOCUS_RECT[1] and FOCUS_RECT[2] <= cy <= FOCUS_RECT[3]):
            continue
        cz = sampler.sample(cx, cy) - 0.5
        if cz < -32.5:
            continue
        if 1980.0 <= cx <= 2200.0 and -2850.0 <= cy <= -2620.0:
            continue  # market sign sightline corridor (SV rounds)
        if _near_pano(cx, cy, 15.0):
            continue  # R23: pano keep-out (canopy centre)
        _csc = (max(0.6, min(4.0, sx / 55.0)), max(0.6, min(4.0, sy / 32.0)), 1.0)
        # R29 #6: the canopy_patch archetype is a literal 55x32x8.5 m box
        # (skate_kit) scaled up to 4x — GLB-proved flat green slab wall
        # (8.5 m vertical face at (-259,-1588), us72w yaw0 top-right /
        # yaw90 left). Skip patches whose scaled footprint reaches a
        # pano viewshed (half-diag + 120 m); sim: exactly 1 of 2 focus
        # patches affected (woods 808828446, centre 197 m from us72w pano).
        _half_diag = 0.5 * math.hypot(55.0 * _csc[0], 32.0 * _csc[1])
        if any(math.hypot(cx - _px, cy - _py) < _half_diag + 120.0
               for _px, _py in _PANO_KEEPOUT):
            continue
        _append_transformed(
            canopy_buf,
            archetype_buffers["canopy_patch"],
            (cx, cy, cz),
            ang,
            _csc,
        )
        canopy_instances += 1

    # Add extra lakeside hillside canopy masses around Joe Wheeler State Park / southern shore
    for hx in range(-4500, 6500, 900):
        for hy in (-4800.0, -3900.0, -5600.0):
            if not (FOCUS_RECT[0] <= hx <= FOCUS_RECT[1] and FOCUS_RECT[2] <= hy <= FOCUS_RECT[3]):
                continue
            hz = sampler.sample(float(hx), hy)
            if -32.0 < hz < -10.0:
                _append_transformed(
                    canopy_buf,
                    archetype_buffers["canopy_patch"],
                    (float(hx), hy, hz - 0.5),
                    (hx % 7) * 0.45,
                    (2.2, 2.0, 1.1),
                )
                canopy_instances += 1

    if canopy_buf.faces:
        mesh_buffer_to_object("Tier2_canopy_patch", canopy_buf, materials, col_t2)

    return {
        "tier2_buildings": b_instances,
        "tier2_pine_swaps": _t2_pine_swaps,
        "tree_instances": tree_instances,
        "canopy_patches": canopy_instances,
        "tail_buildings": tail_buildings,
        "tail_trees": tail_trees,
    }


def build_stage_lot_1205(project_root: Path) -> dict[str, int]:
    """Polygon-faithful detail pass for 1205 Turner Lindsey Rd (2026-12-10 revision).

    Dimensions/positions come from the OSM footprint polygons (traced outlines,
    data/raw/osm_rogersville_2026-12-12.osm) and the USGS lidar heights; the
    street-level appearance (roof, doors, porch, yard objects) is being rebuilt
    from the author's photos and NAIP, so the values below are class C/D and are
    listed in docs/PROVENANCE_GOOGLE.md until a photo confirms them:
    - Detached garage = west polygon (127.5..147.0, -704.3..-687.1), 16.4 x 13.2 m,
      long axis -15.9 deg, 2 white doors on the WNW gable end, grey metal roof,
      side door + windows on the south wall. White pickup parked west of the doors;
      big pine further west at ~(128, -682).
    - Main house = east polygon decomposed into main block (147.0, -712.3;
      9.3 x 11.5 m) + north wing (152.4, -701.7; 13.1 deep x 9.4 wide, long axis
      76.3 deg). Brown roofs, beige siding, entry door + shuttered windows on the
      north face, brick chimney on the wing ridge, shrubs in the front yard.
    - South outbuilding = polygon (134.0..152.6, -781.1..-766.4) barn box, with
      log piles in the yard north of it. These three footprints are excluded from
      the Tier 1 merged buildings mesh in build_stage_tier1_landmarks.
    Idempotent: Lot1205_* objects are removed and rebuilt each run.
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    lot_mats = [
        # NOTE: Principled base colors are linear; values below are linear-space
        # equivalents of the intended sRGB paint (siding beige, brown shingle,
        # grey metal, gravel) so they do not wash out under the sun/sky.
        _make_solid_material("Mat_Lot_Siding", (0.70, 0.68, 0.63, 1.0), 0.85),
        _make_solid_material("Mat_Lot_RoofBrown", (0.16, 0.07, 0.03, 1.0), 0.92),
        _make_solid_material("Mat_Lot_RoofMetal", (0.62, 0.60, 0.56, 1.0), 0.85, metallic=0.1),
        _make_solid_material("Mat_Lot_Gravel", (0.32, 0.30, 0.26, 1.0), 1.0),
        _make_solid_material("Mat_Lot_Glass", (0.015, 0.025, 0.04, 1.0), 0.35, metallic=0.0),
        _make_solid_material("Mat_Lot_DoorWhite", (0.85, 0.85, 0.83, 1.0), 0.55),
        _make_solid_material("Mat_Lot_Black", (0.02, 0.02, 0.02, 1.0), 0.6),
    ]
    materials = base_materials + lot_mats
    M_SIDING, M_RBROWN, M_RMETAL, M_GRAVEL, M_GLASS, M_WHITE, M_BLACK = range(7, 14)

    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]

    for obj in list(bpy.data.objects):
        if obj.name.startswith("Lot1205_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    detail = MeshBuffer()

    def _box_rot(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _box(cx, cy, sx, sy, sz, atlas, tile, mat_idx, base_off=-0.05):
        _add_box(detail, cx, cy, sampler.sample(cx, cy) + base_off, sx, sy, sz, atlas, tile, mat_idx)

    def _beam(p1, p2, thick, atlas, tile, mat_idx):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, math.hypot(dx, dy), thick, thick, atlas, tile, mat_idx)
        _append_transformed(
            detail, tmp,
            ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2 - thick / 2),
            math.atan2(dy, dx),
        )

    def _rp(cx, cy, ang, lx, ly):
        ca, sa = math.cos(ang), math.sin(ang)
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    def _gable(cx, cy, cz_eave, sx, sy, ridge_h, rot_z, mat_idx, gable_mat_idx=None):
        tmp = MeshBuffer()
        _rtile = "roof_metal" if mat_idx == M_RMETAL else "roof_shingle"  # MODEL-LOOP AF-414: metal mat is atlas-driven; shingle UVs made light roofs slate-dark
        _add_gable_roof(tmp, 0.0, 0.0, 0.0, sx, sy, ridge_h, "trim_arch", _rtile, mat_idx,
                        M_SIDING if gable_mat_idx is None else gable_mat_idx, gable_tile_id="siding_white")
        _append_transformed(detail, tmp, (cx, cy, cz_eave), rot_z)

    # --- Main house block: center (147.0, -712.3), 9.3 (E-W) x 11.5 (N-S), walls 3.0 m ---
    ax, ay = 147.0, -712.3
    az = _footprint_base_z(sampler, ax, ay, 9.3, 11.5, 0.0)
    _add_box(detail, ax, ay, az, 9.3, 11.5, 3.0, "trim_arch", "siding_white", M_SIDING)
    _gable(ax, ay, az + 3.0, 12.3, 10.1, 2.4, math.pi / 2, M_RBROWN)  # ridge N-S
    # North-face windows + shutters + entry door (north face y = -706.55)
    for wx in (143.9, 149.3):
        _add_box(detail, wx, -706.5, az + 1.05, 1.2, 0.14, 1.35, "trim_arch", "window_residential", M_GLASS)
        for shx_off in (-0.85, 0.85):
            _add_box(detail, wx + shx_off, -706.52, az + 1.05, 0.35, 0.1, 1.35, "trim_roads", "asphalt_plain", M_BLACK)
    _add_box(detail, 146.6, -706.5, az + 0.05, 1.05, 0.14, 2.15, "trim_roads", "asphalt_plain", M_BLACK)
    # West + south windows
    for wy in (-715.0, -709.8):
        _add_box(detail, 142.3, wy, az + 1.05, 0.14, 1.2, 1.35, "trim_arch", "window_residential", M_GLASS)
    for wx in (144.5, 149.5):
        _add_box(detail, wx, -718.1, az + 1.05, 1.2, 0.14, 1.35, "trim_arch", "window_residential", M_GLASS)
    # Entry porch: small roof slab on wood posts over the front door
    _add_box(detail, 146.6, -705.4, az + 2.5, 3.4, 2.2, 0.12, "trim_arch", "roof_shingle", M_RBROWN)
    for px_ in (145.2, 148.0):
        _add_box(detail, px_, -704.6, az, 0.16, 0.16, 2.5, "trim_arch", "wood_deck", 1)

    # --- North wing: center (152.4, -701.7), long axis 76.3 deg, 13.1 deep x 9.4 wide ---
    wx_c, wy_c = 152.4, -701.7
    hang = math.radians(76.3)
    wz = _footprint_base_z(sampler, wx_c, wy_c, 13.1, 9.4, hang)
    _box_rot_chamfer(detail, wx_c, wy_c, wz, 13.1, 9.4, 3.2, hang, "trim_arch", "siding_white", M_SIDING, 0.12)  # slice-9 anti-blocky hero chamfer
    _gable(wx_c, wy_c, wz + 3.2, 13.9, 10.2, 2.3, hang, M_RBROWN)
    # Wing east-face windows (local y = -4.7 side) + small gable-end window (north)
    for along in (-3.0, 3.0):
        fx, fy = _rp(wx_c, wy_c, hang, along, -4.76)
        _box_rot(fx, fy, wz + 1.1, 1.2, 0.14, 1.35, hang, "trim_arch", "window_residential", M_GLASS)
    # Wing road-facing long face (local y = +4.7 side, toward Turner Lindsey):
    # entry door + shuttered windows (Street View) — previously only the far
    # face had windows, so the house read as a blank white block from the road.
    for along in (-3.8, 3.8):
        fx, fy = _rp(wx_c, wy_c, hang, along, 4.76)
        _box_rot(fx, fy, wz + 1.1, 1.2, 0.14, 1.35, hang, "trim_arch", "window_residential", M_GLASS)
        for sh_off in (-0.85, 0.85):
            sx_, sy_ = _rp(wx_c, wy_c, hang, along + sh_off, 4.78)
            _box_rot(sx_, sy_, wz + 1.1, 0.35, 0.1, 1.35, hang, "trim_roads", "asphalt_plain", M_BLACK)
    dx_, dy_ = _rp(wx_c, wy_c, hang, 0.4, 4.76)
    _box_rot(dx_, dy_, wz + 0.05, 1.05, 0.14, 2.15, hang, "trim_roads", "asphalt_plain", M_BLACK)
    # Main block east face windows (seen from the east road pano)
    for wy in (-715.0, -709.8):
        _add_box(detail, 151.72, wy, az + 1.05, 0.14, 1.2, 1.35, "trim_arch", "window_residential", M_GLASS)
    gx_, gy_ = _rp(wx_c, wy_c, hang, 6.58, 0.0)
    _box_rot(gx_, gy_, wz + 1.6, 0.14, 1.0, 1.0, hang, "trim_arch", "window_residential", M_GLASS)
    # Wing south-east long face (local y = -4.7): porch with dark-red posts
    # (Street View east pano shows the porch on this side) + entry door.
    _pcx, _pcy = _rp(wx_c, wy_c, hang, -0.5, -5.75)
    _box_rot(_pcx, _pcy, wz + 2.55, 7.2, 2.1, 0.12, hang, "trim_arch", "roof_shingle", M_RBROWN)
    for along in (-3.8, -0.5, 2.8):
        qx, qy = _rp(wx_c, wy_c, hang, along, -6.55)
        _box_rot(qx, qy, wz, 0.17, 0.17, 2.55, hang, "trim_roads", "asphalt_plain", M_BLACK)
    dx2_, dy2_ = _rp(wx_c, wy_c, hang, -0.5, -4.76)
    _box_rot(dx2_, dy2_, wz + 0.05, 1.05, 0.14, 2.15, hang, "trim_roads", "asphalt_plain", M_BLACK)
    # Brick chimney on the wing ridge
    chx, chy = _rp(wx_c, wy_c, hang, 2.0, 0.0)
    _box_rot(chx, chy, wz + 4.4, 0.85, 0.85, 2.0, hang, "trim_arch", "brick_red", 1)

    # --- Detached garage: center (137.2, -695.7), 16.4 (ESE) x 13.2, axis -15.9 deg ---
    gx_c, gy_c = 137.2, -695.7
    gang = math.radians(-15.9)
    gz = _footprint_base_z(sampler, gx_c, gy_c, 16.4, 13.2, gang)
    _box_rot(gx_c, gy_c, gz, 16.4, 13.2, 3.4, gang, "trim_arch", "siding_white", M_SIDING)
    _gable(gx_c, gy_c, gz + 3.4, 17.0, 13.8, 2.2, gang, M_RMETAL)
    # Two white garage doors on the WNW gable end (local x = -8.2 face)
    for along in (-3.2, 3.2):
        fx, fy = _rp(gx_c, gy_c, gang, -8.26, along)
        _box_rot(fx, fy, gz + 0.05, 0.16, 2.8, 2.3, gang, "trim_arch", "siding_white", M_WHITE)
    # South long wall (local y = -6.6): windows + side door
    for along in (-4.5, 4.5):
        fx, fy = _rp(gx_c, gy_c, gang, along, -6.66)
        _box_rot(fx, fy, gz + 1.15, 1.2, 0.14, 1.2, gang, "trim_arch", "window_residential", M_GLASS)
    fx, fy = _rp(gx_c, gy_c, gang, 0.5, -6.66)
    _box_rot(fx, fy, gz + 0.05, 1.0, 0.14, 2.1, gang, "trim_roads", "asphalt_plain", M_BLACK)
    # North long wall: two windows (road-facing side)
    for along in (2.0, -3.5):
        fx, fy = _rp(gx_c, gy_c, gang, along, 6.66)
        _box_rot(fx, fy, gz + 1.15, 1.2, 0.14, 1.2, gang, "trim_arch", "window_residential", M_GLASS)
    # East gable end (local x = +8.2 face, toward the 1205 house): window + door
    fx, fy = _rp(gx_c, gy_c, gang, 8.26, 1.5)
    _box_rot(fx, fy, gz + 1.3, 0.16, 1.1, 1.1, gang, "trim_arch", "window_residential", M_GLASS)
    fx, fy = _rp(gx_c, gy_c, gang, 8.26, -3.0)
    _box_rot(fx, fy, gz + 0.05, 0.16, 1.0, 2.1, gang, "trim_roads", "asphalt_plain", M_BLACK)
    # Small shed west of the garage (Street View: light shed beyond the west end)
    _box_rot(121.0, -700.5, sampler.sample(121.0, -700.5) - 0.1, 5.0, 3.5, 2.4, gang,
             "trim_arch", "siding_white", M_SIDING)
    _box_rot(121.0, -700.5, sampler.sample(121.0, -700.5) + 2.3, 5.4, 3.9, 0.12, gang,
             "trim_arch", "roof_metal", M_RMETAL)

    # --- Gravel areas: east drive to wing/house front, west patch before garage doors ---
    for (segx, segy) in ((156.0, -676.0), (155.5, -683.0)):
        _box_rot(segx, segy, sampler.sample(segx, segy) - 0.68, 5.5, 8.0, 0.55, 0.1,
                 "trim_roads", "sidewalk_concrete", M_GRAVEL)
    _box_rot(155.2, -690.4, sampler.sample(155.2, -690.4) - 0.68, 11.0, 13.0, 0.55, hang,
             "trim_roads", "sidewalk_concrete", M_GRAVEL)
    _box_rot(125.0, -692.3, sampler.sample(125.0, -692.3) - 0.68, 9.0, 13.0, 0.55, gang,
             "trim_roads", "sidewalk_concrete", M_GRAVEL)
    # Dirt/gravel patch under the south-yard vehicles + neighbor drive strips
    _box_rot(166.0, -751.0, sampler.sample(166.0, -751.0) - 0.03, 14.0, 10.0, 0.10, 0.2,
             "trim_roads", "sidewalk_concrete", M_GRAVEL)
    # Neighbor drives extended to overlap the Turner Lindsey asphalt edge
    # (top-view audit: earlier segments stopped 4-6 m short of the pavement)
    for (segx, segy) in ((112.0, -674.0), (112.0, -667.0), (112.0, -661.0),
                         (216.0, -709.0), (215.0, -702.0), (215.0, -695.0)):
        _box(segx, segy, 4.0, 8.0, 0.12, "trim_roads", "sidewalk_concrete", M_GRAVEL, base_off=-0.04)

    # --- Mailbox (red flag) + trash bin at the east drive entrance ---
    _box(151.0, -674.0, 0.12, 0.12, 1.05, "trim_arch", "wood_deck", 1)
    _box(151.0, -674.0, 0.58, 0.28, 0.30, "trim_roads", "asphalt_plain", M_BLACK, base_off=1.0)
    _box(151.35, -674.0, 0.06, 0.22, 0.30, "trim_arch", "brick_red", 1, base_off=1.18)
    _box(158.0, -672.0, 0.60, 0.65, 1.05, "trim_arch", "concrete_wall", 1)
    _box(158.0, -672.0, 0.68, 0.73, 0.08, "trim_roads", "asphalt_plain", M_BLACK, base_off=1.03)

    # --- Utility poles + crossarms + overhead wires along Turner Lindsey Rd ---
    road_pts = []
    for r in osm["roads"]:
        if "turner lindsey" in (r.get("name") or "").lower():
            road_pts.extend(latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"])
    road_pts = sorted({(round(x), round(y)) for x, y in road_pts if -80 <= x <= 320 and -780 <= y <= -600})
    tl_prof_1205 = _turner_lindsey_profile(osm, sampler)
    poles: list[tuple[tuple[float, float, float], float]] = []
    for i, (rx, ry) in enumerate(road_pts):
        if poles and math.hypot(rx - poles[-1][0][0], ry - poles[-1][0][1]) < 30.0:
            continue
        j = min(i + 1, len(road_pts) - 1)
        k = max(i - 1, 0)
        dxr, dyr = road_pts[j][0] - road_pts[k][0], road_pts[j][1] - road_pts[k][1]
        ln = math.hypot(dxr, dyr) or 1.0
        heading = math.atan2(dyr, dxr)
        ox, oy = rx + (dyr / ln) * 5.0, ry - (dxr / ln) * 5.0
        _bp = min(tl_prof_1205, key=lambda p: (p[0] - ox) ** 2 + (p[1] - oy) ** 2)
        oz = min(sampler.sample(ox, oy), _bp[2] - 0.2)
        _box(ox, oy, 0.35, 0.35, 9.5, "trim_arch", "wood_deck", 1, base_off=oz - sampler.sample(ox, oy))
        _box_rot(ox, oy, oz + 8.8, 0.15, 2.4, 0.15, heading + math.pi / 2, "trim_arch", "wood_deck", 1)
        # Transformer can on the road-facing side (seen on the pole west of 1205)
        tx_, ty_ = ox - (dyr / ln) * 0.55, oy + (dxr / ln) * 0.55
        _box(tx_, ty_, 0.7, 0.7, 1.1, "trim_arch", "concrete_wall", 1, base_off=oz + 7.8 - sampler.sample(tx_, ty_))
        poles.append(((ox, oy, oz + 8.8), heading))
    for (p_a, h_a), (p_b, _h_b) in zip(poles, poles[1:]):
        for end_off in (-1.0, 1.0):
            ca = (p_a[0] - math.sin(h_a) * end_off, p_a[1] + math.cos(h_a) * end_off, p_a[2])
            cb = (p_b[0] - math.sin(h_a) * end_off, p_b[1] + math.cos(h_a) * end_off, p_b[2])
            _beam(ca, cb, 0.06, "trim_roads", "asphalt_plain", M_BLACK)

    # --- South outbuilding (barn polygon) + log piles in the yard north of it ---
    _add_oriented_building(detail, 143.3, -773.5, _footprint_base_z(sampler, 143.3, -773.5, 18.6, 12.0, math.radians(2.8)),
                           18.6, 12.0, 3.6, math.radians(2.8), "siding_gray", "roof_metal", pitched=True)
    for lvl in range(3):
        _box(148.0, -762.5, 5.5 - lvl * 0.7, 0.9, 0.35, "trim_arch", "wood_deck", 1, base_off=0.08 + lvl * 0.37)
        _box(142.0, -763.0, 4.0 - lvl * 0.5, 0.85, 0.35, "trim_arch", "wood_deck", 1, base_off=0.08 + lvl * 0.37)

    # --- Vehicles: white pickup west of garage doors; SUV + hatchback in SE yard ---
    def _car(cx, cy, rot):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.35, 4.4, 1.8, 0.6, "trim_arch", "siding_white", M_WHITE)
        _add_box(tmp, -0.2, 0.0, 0.95, 2.2, 1.6, 0.55, "trim_roads", "asphalt_plain", M_GLASS)
        for (wx_, wy_) in ((1.5, 0.85), (-1.5, 0.85), (1.5, -0.85), (-1.5, -0.85)):
            _add_box(tmp, wx_, wy_, 0.0, 0.7, 0.3, 0.7, "trim_roads", "asphalt_plain", M_BLACK)
        _append_transformed(detail, tmp, (cx, cy, sampler.sample(cx, cy)), rot)

    def _truck(cx, cy, rot):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.45, 5.4, 1.9, 0.55, "trim_arch", "siding_white", M_WHITE)
        _add_box(tmp, 1.5, 0.0, 1.0, 1.9, 1.8, 0.85, "trim_arch", "siding_white", M_WHITE)
        _add_box(tmp, 1.5, 0.0, 1.35, 1.7, 1.85, 0.5, "trim_roads", "asphalt_plain", M_GLASS)
        _add_box(tmp, -1.5, 0.0, 1.02, 2.4, 1.7, 0.06, "trim_roads", "asphalt_plain", M_BLACK)
        for (wx_, wy_) in ((1.8, 0.9), (-1.8, 0.9), (1.8, -0.9), (-1.8, -0.9)):
            _add_box(tmp, wx_, wy_, 0.0, 0.8, 0.35, 0.9, "trim_roads", "asphalt_plain", M_BLACK)
        _append_transformed(detail, tmp, (cx, cy, sampler.sample(cx, cy)), rot)

    _truck(123.0, -691.0, gang)
    _car(163.0, -748.0, 0.35)
    _car(171.0, -756.0, -0.15)

    mesh_buffer_to_object("Lot1205_Details", detail, materials, col)

    # --- Foundation shrubs (low-poly squashed spheres) ---
    shrub_mat = _make_solid_material("Mat_Lot_Shrub", (0.05, 0.12, 0.04, 1.0), 0.95)
    shrubs = [(146.0, -704.2, 1.0), (157.5, -705.5, 1.15), (124.0, -691.0, 0.85), (150.5, -719.8, 0.9)]
    for si, (shx, shy, sr) in enumerate(shrubs):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=7, radius=sr,
            location=(shx, shy, sampler.sample(shx, shy) + sr * 0.55),
        )
        sobj = bpy.context.active_object
        sobj.name = f"Lot1205_Shrub_{si}"
        sobj.scale = (1.0, 1.0, 0.72)
        sobj.data.materials.append(shrub_mat)
        for c in list(sobj.users_collection):
            c.objects.unlink(sobj)
        col.objects.link(sobj)

    # --- Yard trees merged per prototype (pine = tall cypress at ~(128, -682)) ---
    tree_jobs = [
        ("dark_cypress", 128.0, -682.0, 0.4, (1.9, 1.9, 3.2)),   # big pine west of garage
        ("dark_cypress", 224.0, -710.0, 1.2, (1.8, 1.8, 2.2)),   # east neighbor
        ("gothic_oak", 118.0, -694.0, 0.7, (2.0, 2.0, 2.0)),     # west oaks by the road
        ("gothic_oak", 123.0, -714.0, 2.1, (2.5, 2.5, 2.5)),
        ("gothic_oak", 112.0, -722.0, 4.0, (1.9, 1.9, 1.9)),
        ("gothic_oak", 129.0, -703.0, 1.5, (1.8, 1.8, 1.8)),     # SW corner of garage
        ("gothic_oak", 172.0, -700.0, 5.2, (1.6, 1.6, 1.6)),     # big oak east of house
        ("gothic_oak", 104.0, -690.0, 2.8, (2.2, 2.2, 2.2)),     # west neighbor
    ]
    # Linked duplicates sharing prototype mesh data (GLB dedups shared
    # meshes; merged copies repeated prototype verts per tree).
    placed_trees = 0
    for proto_name, tx, ty, rot_z, tscale in tree_jobs:
        if _road_edge_dist(osm, tx, ty) < 8.0:  # slice-7 road guard
            continue
        t_obj = bpy.data.objects.get(proto_name)
        if t_obj is None or t_obj.type != "MESH":
            continue
        placed_trees += 1
        dup = t_obj.copy()
        dup.name = f"Lot1205_Tree_{proto_name}_{placed_trees}"
        col.objects.link(dup)
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        dup.hide_viewport = False
        dup.hide_render = False

    # Tractor-tire stacks in the west field by the road (SV west pano yaw270).
    _tire_mat = _make_solid_material("Mat_Lot_TireOld", (0.03, 0.03, 0.035, 1.0), 0.95)
    for _ti, (_tx2, _ty2) in enumerate([(96.0, -668.0), (99.5, -664.0)]):
        for _tz in range(2):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.19,
                                             major_segments=12, minor_segments=7,
                                             location=(_tx2, _ty2, sampler.sample(_tx2, _ty2) + 0.22 + _tz * 0.36))
            _to = bpy.context.active_object
            _to.name = f"Lot1205_TireStack_{_ti}_{_tz}"
            _to.data.materials.append(_tire_mat)
            for _c in list(_to.users_collection):
                _c.objects.unlink(_to)
            col.objects.link(_to)

    return {
        "lot_detail_faces": len(detail.faces),
        "lot_trees": placed_trees,
        "utility_poles": len(poles),
        "lot_shrubs": len(shrubs),
    }

def build_stage_lot_1295(project_root: Path) -> dict[str, int]:
    """Polygon-faithful detail pass for 1295 Turner Lindsey Rd (first cluster).

    Pin 34.8422732, -87.3193551 -> meters (13.8, -667.2). Method per plan:
    OSM footprint polygons for size/orientation, satellite 19z for spacing/
    driveway/trees, Street View pano klWRNsILAXg32G7ka4hhuQ (on Turner Lindsey
    in front of the lot) for facades. Buildings (OSM polygons):
    - White house at the pin: (13.1, -666.7), 14.5 x 11.6 m, long axis -8.9 deg.
      Two-story height, brown roof ridge E-W, 2 front dormers, full-width
      north porch with white columns, shuttered windows.
    - Grey house west: bent polygon centroid (-19.9, -664.7), ~16 x 12.5 m,
      axis -8.9 deg. Brick walls, grey metal roof, 2 white front dormers,
      porch on the east half of the north face.
    - Long barn SW (labelled 1535 on satellite): (-12.4, -684.6), 18.5 x 9.5 m,
      long axis -60.3 deg, grey metal roof, big door on the NE long side.
    Concrete drive runs from Turner Lindsey south between the houses and pads
    along both fronts; white SUV + red pickup park on it (Street View).
    A post-and-rail fence lines the west field edge. These three footprints
    are excluded from the Tier 1 merged buildings in build_stage_tier1_landmarks.
    Idempotent: Lot1295_* objects are removed and rebuilt each run.
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    lot_mats = [
        _make_solid_material("Mat_Lot_Siding", (0.70, 0.68, 0.63, 1.0), 0.85),
        _make_solid_material("Mat_Lot_RoofBrown", (0.16, 0.07, 0.03, 1.0), 0.92),
        _make_solid_material("Mat_Lot_RoofMetal", (0.62, 0.60, 0.56, 1.0), 0.85, metallic=0.1),
        _make_solid_material("Mat_Lot_Gravel", (0.32, 0.30, 0.26, 1.0), 1.0),
        _make_solid_material("Mat_Lot_Glass", (0.015, 0.025, 0.04, 1.0), 0.35, metallic=0.0),
        _make_solid_material("Mat_Lot_DoorWhite", (0.85, 0.85, 0.83, 1.0), 0.55),
        _make_solid_material("Mat_Lot_Black", (0.02, 0.02, 0.02, 1.0), 0.6),
        _make_solid_material("Mat_Lot_Red", (0.35, 0.03, 0.02, 1.0), 0.4, metallic=0.2),
        _make_solid_material("Mat_Lot_Brick", (0.10, 0.03, 0.022, 1.0), 0.9),
    ]
    materials = base_materials + lot_mats
    M_SIDING, M_RBROWN, M_RMETAL, M_GRAVEL, M_GLASS, M_WHITE, M_BLACK, M_RED, M_BRICK = range(7, 16)

    _osm, _, sampler = _load_project_data(project_root)
    col = cols["02_Skate_Core_Landmarks"]

    for obj in list(bpy.data.objects):
        if obj.name.startswith("Lot1295_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    detail = MeshBuffer()

    def _box_rot(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _box(cx, cy, sx, sy, sz, atlas, tile, mat_idx, base_off=-0.05):
        _add_box(detail, cx, cy, sampler.sample(cx, cy) + base_off, sx, sy, sz, atlas, tile, mat_idx)

    def _beam(p1, p2, thick, atlas, tile, mat_idx):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, math.hypot(dx, dy), thick, thick, atlas, tile, mat_idx)
        _append_transformed(
            detail, tmp,
            ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2 - thick / 2),
            math.atan2(dy, dx),
        )

    def _rp(cx, cy, ang, lx, ly):
        ca, sa = math.cos(ang), math.sin(ang)
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    def _gable(cx, cy, cz_eave, sx, sy, ridge_h, rot_z, mat_idx, gable_mat_idx=None):
        tmp = MeshBuffer()
        _rtile = "roof_metal" if mat_idx == M_RMETAL else "roof_shingle"  # MODEL-LOOP AF-414: metal mat is atlas-driven; shingle UVs made light roofs slate-dark
        _add_gable_roof(tmp, 0.0, 0.0, 0.0, sx, sy, ridge_h, "trim_arch", _rtile, mat_idx,
                        M_SIDING if gable_mat_idx is None else gable_mat_idx, gable_tile_id="siding_white")
        _append_transformed(detail, tmp, (cx, cy, cz_eave), rot_z)

    def _dormer(bcx, bcy, bang, lx, ly, base_z, front_mat, roof_mat):
        dcx, dcy = _rp(bcx, bcy, bang, lx, ly)
        _box_rot(dcx, dcy, base_z, 1.7, 1.5, 1.7, bang, "trim_arch", "siding_white", front_mat)
        fx, fy = _rp(bcx, bcy, bang, lx, ly + 0.78)
        _box_rot(fx, fy, base_z + 0.35, 1.15, 0.12, 1.15, bang, "trim_arch", "window_residential", M_GLASS)
        _gable(dcx, dcy, base_z + 1.7, 2.0, 2.0, 0.7, bang + math.pi / 2, roof_mat)

    # --- White house at the pin: (13.1, -666.7), 14.5 x 11.6 m, axis -8.9 deg ---
    wx_c, wy_c = 13.1, -666.7
    wang = math.radians(-8.9)
    wz0 = _footprint_base_z(sampler, wx_c, wy_c, 14.5, 11.6, wang)
    _box_rot_chamfer(detail, wx_c, wy_c, wz0, 14.5, 11.6, 3.4, wang, "trim_arch", "siding_white", M_SIDING, 0.12)  # slice-9 anti-blocky hero chamfer
    _gable(wx_c, wy_c, wz0 + 3.4, 15.3, 12.4, 2.6, wang, M_RBROWN)
    _dormer(wx_c, wy_c, wang, -3.5, 3.6, wz0 + 3.9, M_SIDING, M_RBROWN)
    # Front cross-gable: two-story east section (Street View yaw205)
    _cgx, _cgy = _rp(wx_c, wy_c, wang, 3.8, 6.9)
    _box_rot(_cgx, _cgy, wz0, 5.5, 2.2, 4.6, wang, "trim_arch", "siding_white", M_SIDING)
    _gable(_cgx, _cgy, wz0 + 4.6, 2.9, 6.3, 1.4, wang + math.pi / 2, M_RBROWN)
    _gw_x, _gw_y = _rp(wx_c, wy_c, wang, 3.8, 8.06)
    _box_rot(_gw_x, _gw_y, wz0 + 3.9, 1.0, 0.12, 1.2, wang, "trim_arch", "window_residential", M_GLASS)
    _box_rot(_gw_x, _gw_y, wz0 + 1.15, 1.2, 0.12, 1.4, wang, "trim_arch", "window_residential", M_GLASS)
    # Full-width north porch: floor, roof slab, white columns, front steps
    pcx, pcy = _rp(wx_c, wy_c, wang, 0.0, 7.05)
    _box_rot(pcx, pcy, wz0 + 0.02, 14.9, 2.2, 0.18, wang, "trim_roads", "sidewalk_concrete", 0)
    _box_rot(pcx, pcy, wz0 + 2.95, 15.3, 3.1, 0.2, wang, "trim_arch", "roof_shingle", M_RBROWN)
    for clx in (-6.5, -3.25, 0.0, 3.25, 6.5):
        fx, fy = _rp(wx_c, wy_c, wang, clx, 7.8)
        _box_rot(fx, fy, wz0, 0.26, 0.26, 2.95, wang, "trim_arch", "siding_white", M_WHITE)
    for (_st_ly, _st_z) in ((8.15, 0.1), (8.65, -0.08)):
        _sx2, _sy2 = _rp(wx_c, wy_c, wang, 1.2, _st_ly)
        _box_rot(_sx2, _sy2, wz0 + _st_z, 1.6, 0.55, 0.18, wang, "trim_roads", "sidewalk_concrete", 0)
    # Front door + shuttered windows on the north face (local y = +5.8)
    fx, fy = _rp(wx_c, wy_c, wang, 1.2, 5.86)
    _box_rot(fx, fy, wz0 + 0.05, 1.05, 0.14, 2.15, wang, "trim_roads", "asphalt_plain", M_BLACK)
    for wlx in (-4.8, -1.8, 4.6):
        fx, fy = _rp(wx_c, wy_c, wang, wlx, 5.86)
        _box_rot(fx, fy, wz0 + 1.1, 1.25, 0.14, 1.4, wang, "trim_arch", "window_residential", M_GLASS)
        for sh_off in (-0.92, 0.92):
            sx_, sy_ = _rp(wx_c, wy_c, wang, wlx + sh_off, 5.84)
            _box_rot(sx_, sy_, wz0 + 1.1, 0.35, 0.1, 1.4, wang, "trim_roads", "asphalt_plain", M_BLACK)
    # West/east gable windows + south windows
    for glx in (-7.32, 7.32):
        fx, fy = _rp(wx_c, wy_c, wang, glx, 0.0)
        _box_rot(fx, fy, wz0 + 1.1, 0.14, 1.25, 1.4, wang, "trim_arch", "window_residential", M_GLASS)
    for wlx in (-3.0, 2.5):
        fx, fy = _rp(wx_c, wy_c, wang, wlx, -5.86)
        _box_rot(fx, fy, wz0 + 1.1, 1.25, 0.14, 1.4, wang, "trim_arch", "window_residential", M_GLASS)

    # --- Grey house west: center (-19.9, -664.7), ~16 x 12.5 m, axis -8.9 deg ---
    gx_c, gy_c = -19.9, -664.7
    gz0 = _footprint_base_z(sampler, gx_c, gy_c, 16.0, 12.5, wang)
    _box_rot(gx_c, gy_c, gz0, 16.0, 12.5, 3.2, wang, "trim_arch", "brick_red", M_BRICK)
    _gable(gx_c, gy_c, gz0 + 3.2, 16.8, 13.3, 2.4, wang, M_RMETAL)
    for dlx in (-3.5, 3.0):
        _dormer(gx_c, gy_c, wang, dlx, 3.4, gz0 + 3.7, M_SIDING, M_RMETAL)
    # Porch on the east half of the north face
    pcx, pcy = _rp(gx_c, gy_c, wang, 4.5, 7.0)
    _box_rot(pcx, pcy, gz0 + 0.02, 7.0, 2.0, 0.18, wang, "trim_roads", "sidewalk_concrete", 0)
    _box_rot(pcx, pcy, gz0 + 2.8, 7.4, 2.5, 0.12, wang, "trim_arch", "roof_metal", M_RMETAL)
    for clx in (1.5, 4.5, 7.5):
        fx, fy = _rp(gx_c, gy_c, wang, clx, 7.9)
        _box_rot(fx, fy, gz0, 0.24, 0.24, 2.8, wang, "trim_arch", "siding_white", M_WHITE)
    fx, fy = _rp(gx_c, gy_c, wang, 4.5, 6.32)
    _box_rot(fx, fy, gz0 + 0.05, 1.05, 0.14, 2.15, wang, "trim_roads", "asphalt_plain", M_BLACK)
    for wlx in (-4.5, -1.0):
        fx, fy = _rp(gx_c, gy_c, wang, wlx, 6.32)
        _box_rot(fx, fy, gz0 + 1.1, 1.25, 0.14, 1.4, wang, "trim_arch", "window_residential", M_GLASS)
        for sh_off in (-0.92, 0.92):
            sx_, sy_ = _rp(gx_c, gy_c, wang, wlx + sh_off, 6.3)
            _box_rot(sx_, sy_, gz0 + 1.1, 0.35, 0.1, 1.4, wang, "trim_roads", "asphalt_plain", M_BLACK)
    fx, fy = _rp(gx_c, gy_c, wang, 8.05, 0.0)
    _box_rot(fx, fy, gz0 + 1.1, 0.14, 1.25, 1.4, wang, "trim_arch", "window_residential", M_GLASS)
    # Brick chimney on the ridge, east portion
    chx, chy = _rp(gx_c, gy_c, wang, 5.0, 0.0)
    _box_rot(chx, chy, gz0 + 4.6, 0.85, 0.85, 2.0, wang, "trim_arch", "brick_red", M_BRICK)

    # --- Long barn SW: (-12.4, -684.6), 18.5 x 9.5 m, long axis -60.3 deg ---
    bx_c, by_c = -12.4, -684.6
    bang = math.radians(-60.3)
    bz0 = _footprint_base_z(sampler, bx_c, by_c, 18.5, 9.5, bang)
    _box_rot(bx_c, by_c, bz0, 18.5, 9.5, 3.8, bang, "trim_arch", "siding_white", M_SIDING)
    _gable(bx_c, by_c, bz0 + 3.8, 19.3, 10.3, 2.6, bang, M_RMETAL)
    fx, fy = _rp(bx_c, by_c, bang, 0.0, 4.81)
    _box_rot(fx, fy, bz0 + 0.1, 3.2, 0.14, 2.8, bang, "trim_roads", "asphalt_plain", M_BLACK)
    fx, fy = _rp(bx_c, by_c, bang, 0.0, 4.81)
    _box_rot(fx, fy, bz0 + 3.0, 1.2, 0.12, 1.0, bang, "trim_arch", "window_residential", M_GLASS)
    # 1535 house facade on the east long side (faces the shared drive):
    # windows flanking the big door, entry door + porch at the north portion,
    # windows on the west long side and the south gable end.
    for wlx in (-6.5, 6.0):
        fx, fy = _rp(bx_c, by_c, bang, wlx, 4.81)
        _box_rot(fx, fy, bz0 + 1.25, 1.25, 0.12, 1.35, bang, "trim_arch", "window_residential", M_GLASS)
    fx, fy = _rp(bx_c, by_c, bang, -6.5, 4.84)
    _box_rot(fx, fy, bz0 + 0.05, 1.0, 0.14, 2.1, bang, "trim_roads", "asphalt_plain", M_BLACK)
    px_, py_ = _rp(bx_c, by_c, bang, -6.5, 5.9)
    _box_rot(px_, py_, bz0 + 0.02, 2.6, 2.2, 0.16, bang, "trim_roads", "sidewalk_concrete", 0)
    _box_rot(px_, py_, bz0 + 2.55, 3.0, 2.6, 0.12, bang, "trim_arch", "roof_metal", M_RMETAL)
    for poff in (-1.1, 1.1):
        qx, qy = _rp(bx_c, by_c, bang, -6.5 + poff, 6.8)
        _box_rot(qx, qy, bz0, 0.16, 0.16, 2.55, bang, "trim_arch", "wood_deck", 1)
    for wlx in (-4.0, 3.0):
        fx, fy = _rp(bx_c, by_c, bang, wlx, -4.81)
        _box_rot(fx, fy, bz0 + 1.25, 1.25, 0.12, 1.35, bang, "trim_arch", "window_residential", M_GLASS)
    fx, fy = _rp(bx_c, by_c, bang, -9.31, 0.0)
    _box_rot(fx, fy, bz0 + 1.25, 0.12, 1.25, 1.35, bang, "trim_arch", "window_residential", M_GLASS)
    gx2, gy2 = _rp(bx_c, by_c, bang, 0.0, 7.5)
    _box_rot(gx2, gy2, sampler.sample(gx2, gy2) - 0.03, 8.0, 5.0, 0.1, bang,
             "trim_roads", "sidewalk_concrete", M_GRAVEL)

    # --- Concrete drive, traced path (NOT a guessed rectangle across the fronts) ---
    # Satellite/Street View: concrete only in the entrance drive and the pad in
    # front of the GREY house; the white house front is lawn to its porch.
    # (First pass ran a 42 m pad across both fronts like a sidewalk — wrong.
    # Second correction: the entrance is on the WEST at x~-14 by the Coleman
    # bend (satellite stem + flared apron in the west pano), not the east side.)
    drive_path = [(-24.0, -623.0), (-15.0, -638.0), (-2.0, -652.0), (12.0, -663.0), (18.0, -668.0)]
    tl_prof_1295 = _turner_lindsey_profile(_osm, sampler)
    _add_drive_ribbon(detail, drive_path, 4.2, 7.5, sampler, tl_prof_1295, M_GRAVEL)
    # Spur south from the drive to the 1535 house front pad (east side)
    spur_path = [(12.0, -664.0), (2.0, -672.0), (-6.0, -679.0)]
    _add_drive_ribbon(detail, spur_path, 3.8, None, sampler, tl_prof_1295, M_GRAVEL, along_offset=30.0)
    _pad_cx, _pad_cy = _rp(gx_c, gy_c, wang, 0.0, 7.3)
    _box_rot(_pad_cx, _pad_cy, sampler.sample(_pad_cx, _pad_cy) - 0.255, 19.0, 7.0, 0.55, wang,
             "trim_roads", "sidewalk_concrete", M_GRAVEL)
    # Concrete pad south-east of the white house (satellite vehicle pad)
    _box_rot(20.0, -670.0, sampler.sample(20.0, -670.0) - 0.68, 14.0, 10.0, 0.55, wang,
             "trim_roads", "sidewalk_concrete", M_GRAVEL)

    # --- Mailbox at the drive entrance (road edge, east side) ---
    _box(-28.0, -627.0, 0.12, 0.12, 1.05, "trim_arch", "wood_deck", 1)
    _box(-28.0, -627.0, 0.58, 0.28, 0.30, "trim_roads", "asphalt_plain", M_BLACK, base_off=1.0)
    _box(-27.65, -627.0, 0.06, 0.22, 0.30, "trim_arch", "brick_red", 1, base_off=1.18)

    # --- Post-and-rail fence along the west field edge ---
    fence_posts = []
    for fi in range(9):
        fx = -30.0 - fi * 4.0
        fy = -656.0 - fi * 4.5
        fz = sampler.sample(fx, fy)
        _add_box(detail, fx, fy, fz - 0.05, 0.16, 0.16, 1.15, "trim_arch", "wood_deck", 1)
        fence_posts.append((fx, fy, fz))
    for (p_a, p_b) in zip(fence_posts, fence_posts[1:]):
        for rail_h in (0.55, 1.0):
            _beam((p_a[0], p_a[1], p_a[2] + rail_h), (p_b[0], p_b[1], p_b[2] + rail_h),
                  0.09, "trim_arch", "wood_deck", 1)

    # --- Vehicles on the front pad: white SUV + red pickup (Street View) ---
    def _car(cx, cy, rot):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.35, 4.4, 1.8, 0.6, "trim_arch", "siding_white", M_WHITE)
        _add_box(tmp, -0.2, 0.0, 0.95, 2.2, 1.6, 0.55, "trim_roads", "asphalt_plain", M_GLASS)
        for (wx_, wy_) in ((1.5, 0.85), (-1.5, 0.85), (1.5, -0.85), (-1.5, -0.85)):
            _add_box(tmp, wx_, wy_, 0.0, 0.7, 0.3, 0.7, "trim_roads", "asphalt_plain", M_BLACK)
        _append_transformed(detail, tmp, (cx, cy, sampler.sample(cx, cy)), rot)

    def _truck(cx, cy, rot):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.45, 5.4, 1.9, 0.55, "trim_arch", "brick_red", M_RED)
        _add_box(tmp, 1.5, 0.0, 1.0, 1.9, 1.8, 0.85, "trim_arch", "brick_red", M_RED)
        _add_box(tmp, 1.5, 0.0, 1.35, 1.7, 1.85, 0.5, "trim_roads", "asphalt_plain", M_GLASS)
        _add_box(tmp, -1.5, 0.0, 1.02, 2.4, 1.7, 0.06, "trim_roads", "asphalt_plain", M_BLACK)
        for (wx_, wy_) in ((1.8, 0.9), (-1.8, 0.9), (1.8, -0.9), (-1.8, -0.9)):
            _add_box(tmp, wx_, wy_, 0.0, 0.8, 0.35, 0.9, "trim_roads", "asphalt_plain", M_BLACK)
        _append_transformed(detail, tmp, (cx, cy, sampler.sample(cx, cy)), rot)

    _car(-24.0, -661.0, wang)
    _truck(-13.0, -660.0, wang)

    # Farm pond west along Turner Lindsey (satellite): flat water ellipse
    # with a dropped rim skirt so the edges meet the graded terrain.
    pond_c = (-150.0, -642.0)
    pond_r = (19.0, 13.0)
    pond_rot = -0.35
    pond_z = max(
        sampler.sample(pond_c[0] + dx, pond_c[1] + dy)
        for dx, dy in ((19.0, 0.0), (-19.0, 0.0), (0.0, 13.0), (0.0, -13.0), (13.0, 9.0), (-13.0, -9.0))
    ) + 0.15
    _pond_base = len(detail.verts)
    detail.verts.append((pond_c[0], pond_c[1], pond_z))
    _ring_idx: list[int] = []
    _rim_idx: list[int] = []
    for _pi in range(20):
        _pa = 2 * math.pi * _pi / 20
        _lx, _ly = math.cos(_pa) * pond_r[0], math.sin(_pa) * pond_r[1]
        _ca, _sa = math.cos(pond_rot), math.sin(pond_rot)
        _wx = pond_c[0] + _lx * _ca - _ly * _sa
        _wy = pond_c[1] + _lx * _sa + _ly * _ca
        _ring_idx.append(len(detail.verts))
        detail.verts.append((_wx, _wy, pond_z))
        _rim_idx.append(len(detail.verts))
        detail.verts.append((_wx, _wy, pond_z - 1.2))
    for _pi in range(20):
        _pn = (_pi + 1) % 20
        detail.faces.append((_pond_base, _ring_idx[_pi], _ring_idx[_pn]))
        detail.uvs.append([(0.0, 0.0)] * 3)
        detail.mat_indices.append(6)
        detail.faces.append((_ring_idx[_pi], _rim_idx[_pi], _rim_idx[_pn], _ring_idx[_pn]))
        detail.uvs.append([(0.0, 0.0)] * 4)
        detail.mat_indices.append(6)

    mesh_buffer_to_object("Lot1295_Details", detail, materials, col)

    # --- Foundation shrubs along both house fronts ---
    shrub_mat = _make_solid_material("Mat_Lot_Shrub", (0.05, 0.12, 0.04, 1.0), 0.95)
    shrub_pts = []
    for lx_ in (-5.0, -2.0, 3.0, 6.0):
        shrub_pts.append(_rp(wx_c, wy_c, wang, lx_, 6.6))
    for lx_ in (-5.0, 0.0, 6.0):
        shrub_pts.append(_rp(gx_c, gy_c, wang, lx_, 6.9))
    for si, (shx, shy) in enumerate(shrub_pts):
        sr = 0.85 + (si % 3) * 0.12
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=7, radius=sr,
            location=(shx, shy, sampler.sample(shx, shy) + sr * 0.55),
        )
        sobj = bpy.context.active_object
        sobj.name = f"Lot1295_Shrub_{si}"
        sobj.scale = (1.0, 1.0, 0.72)
        sobj.data.materials.append(shrub_mat)
        for c in list(sobj.users_collection):
            c.objects.unlink(sobj)
        col.objects.link(sobj)

    # --- Yard trees merged per prototype (positions from pano triangulation) ---
    tree_jobs = [
        ("gothic_oak", 0.0, -670.0, 1.0, (2.2, 2.2, 2.2)),     # big oak between the houses
        ("gothic_oak", 25.0, -683.0, 2.2, (2.0, 2.0, 2.0)),    # SE of the white house
        ("gothic_oak", -34.0, -642.0, 0.5, (2.6, 2.6, 2.6)),   # big NW-corner oak (west panos)
        ("gothic_oak", -48.0, -692.0, 3.1, (2.2, 2.2, 2.2)),   # west treeline
        ("gothic_oak", -58.0, -668.0, 1.7, (2.6, 2.6, 2.6)),   # far west treeline
    ]
    # Linked duplicates sharing prototype mesh data (GLB dedups shared
    # meshes; merged copies repeated prototype verts per tree).
    placed_trees = 0
    for proto_name, tx, ty, rot_z, tscale in tree_jobs:
        if _road_edge_dist(_osm, tx, ty) < 8.0:  # slice-7 road guard
            continue
        t_obj = bpy.data.objects.get(proto_name)
        if t_obj is None or t_obj.type != "MESH":
            continue
        placed_trees += 1
        dup = t_obj.copy()
        dup.name = f"Lot1295_Tree_{proto_name}_{placed_trees}"
        col.objects.link(dup)
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        dup.hide_viewport = False
        dup.hide_render = False

    return {
        "lot_detail_faces": len(detail.faces),
        "lot_trees": placed_trees,
        "lot_shrubs": len(shrub_pts),
        "fence_posts": len(fence_posts),
    }

def build_stage_infill_1205_1295(project_root: Path) -> dict[str, int]:
    """Infill lots between 1205 and 1295 Turner Lindsey (2026-12-10).

    Only three OSM buildings sit between the hero lots in this stretch:
    - South house S1 (112.1, -683.8), 17.1 x 12.9 m, axis 154.8 deg: light
      siding, brown roof ridge WNW-ESE, chimney, TV antenna, shuttered front
      windows + porch (west pano 7nFaCwh3jU_s2Ld26S7G8Q yaw195), red tractor
      and garden plot in the front yard.
    - North house N1 (15.8, -569.1), 17.8 x 21.3 m, axis 85 deg: single-story
      BRICK ranch, light roof ridge E-W, concrete drive with flared apron from
      Turner Lindsey, white mailbox at the entrance, big pine west of the
      drive and oak east (pano yXRkOwIYkBWADA8_RVTiOA).
    - North house N2 (83.7, -574.8), 17.2 x 22.0 m, axis 85.8 deg: white
      house, grey roof ridge E-W, front projecting gable with arched window,
      white fence on the west side, dark pickup + white SUV parked east
      (panos 7nFaCwh3jU_s2Ld26S7G8Q yaw15, xqL1EIOaFqxyEBld3qyNGg yaw20).
    All three are excluded from Tier 1 massing (see build_stage_tier1_landmarks)
    and rebuilt here from their polygons. Idempotent via LotInfill_* prefix.
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    lot_mats = [
        _make_solid_material("Mat_Lot_Siding", (0.70, 0.68, 0.63, 1.0), 0.85),
        _make_solid_material("Mat_Lot_RoofBrown", (0.16, 0.07, 0.03, 1.0), 0.92),
        _make_solid_material("Mat_Lot_RoofMetal", (0.62, 0.60, 0.56, 1.0), 0.85, metallic=0.1),
        _make_solid_material("Mat_Lot_Gravel", (0.32, 0.30, 0.26, 1.0), 1.0),
        _make_solid_material("Mat_Lot_Glass", (0.015, 0.025, 0.04, 1.0), 0.35, metallic=0.0),
        _make_solid_material("Mat_Lot_DoorWhite", (0.85, 0.85, 0.83, 1.0), 0.55),
        _make_solid_material("Mat_Lot_Black", (0.02, 0.02, 0.02, 1.0), 0.6),
        _make_solid_material("Mat_Lot_Red", (0.35, 0.03, 0.02, 1.0), 0.4, metallic=0.2),
        _make_solid_material("Mat_Lot_Brick", (0.10, 0.03, 0.022, 1.0), 0.9),
        _make_solid_material("Mat_Lot_Soil", (0.08, 0.05, 0.03, 1.0), 1.0),
    ]
    materials = base_materials + lot_mats
    M_SIDING, M_RBROWN, M_RMETAL, M_GRAVEL, M_GLASS, M_WHITE, M_BLACK, M_RED, M_BRICK, M_SOIL = range(7, 17)

    _osm, _, sampler = _load_project_data(project_root)
    col = cols["02_Skate_Core_Landmarks"]

    for obj in list(bpy.data.objects):
        if obj.name.startswith("LotInfill_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    detail = MeshBuffer()

    def _box_rot(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _box(cx, cy, sx, sy, sz, atlas, tile, mat_idx, base_off=-0.05):
        _add_box(detail, cx, cy, sampler.sample(cx, cy) + base_off, sx, sy, sz, atlas, tile, mat_idx)

    def _beam(p1, p2, thick, atlas, tile, mat_idx):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, math.hypot(dx, dy), thick, thick, atlas, tile, mat_idx)
        _append_transformed(
            detail, tmp,
            ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2 - thick / 2),
            math.atan2(dy, dx),
        )

    def _rp(cx, cy, ang, lx, ly):
        ca, sa = math.cos(ang), math.sin(ang)
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    def _gable(cx, cy, cz_eave, sx, sy, ridge_h, rot_z, mat_idx, gable_mat_idx=None):
        tmp = MeshBuffer()
        _rtile = "roof_metal" if mat_idx == M_RMETAL else "roof_shingle"  # MODEL-LOOP AF-414: metal mat is atlas-driven; shingle UVs made light roofs slate-dark
        _add_gable_roof(tmp, 0.0, 0.0, 0.0, sx, sy, ridge_h, "trim_arch", _rtile, mat_idx,
                        M_SIDING if gable_mat_idx is None else gable_mat_idx, gable_tile_id="siding_white")
        _append_transformed(detail, tmp, (cx, cy, cz_eave), rot_z)

    def _win(cx, cy, cz, w, h, rot_z, shutters=False, shutter_mat=None):
        _box_rot(cx, cy, cz, w, 0.14, h, rot_z, "trim_arch", "window_residential", M_GLASS)
        if shutters:
            for off in (-(w / 2 + 0.28), w / 2 + 0.28):
                ca, sa = math.cos(rot_z), math.sin(rot_z)
                _box_rot(cx + ca * off, cy + sa * off, cz, 0.35, 0.1, h, rot_z,
                         "trim_roads", "asphalt_plain", M_BLACK if shutter_mat is None else shutter_mat)

    def _drive_path(path_pts, width=4.4, first_w=None):
        tl_prof = _turner_lindsey_profile(_osm, sampler)
        _add_drive_ribbon(detail, path_pts, width, first_w, sampler, tl_prof, M_GRAVEL)

    def _mailbox(mx, my, white=False):
        post_mat = M_WHITE if white else 1
        post_tile = "siding_white" if white else "wood_deck"
        _box(mx, my, 0.12, 0.12, 1.05, "trim_arch", post_tile, post_mat)
        _box(mx, my, 0.58, 0.28, 0.30, "trim_roads", "asphalt_plain", M_WHITE if white else M_BLACK, base_off=1.0)
        _box(mx + 0.35, my, 0.06, 0.22, 0.30, "trim_arch", "brick_red", 1, base_off=1.18)

    # --- S1 south house: (112.1, -683.8), 17.1 x 12.9 m, axis 154.8 deg ---
    s1x, s1y = 112.1, -683.8
    s1ang = math.radians(154.8)
    s1z = _footprint_base_z(sampler, s1x, s1y, 17.1, 12.9, s1ang)
    _box_rot(s1x, s1y, s1z, 17.1, 12.9, 3.3, s1ang, "trim_arch", "siding_white", M_SIDING)
    _gable(s1x, s1y, s1z + 3.3, 17.9, 13.7, 2.4, s1ang, M_RBROWN)
    # Front (road) face = local -y side (ly = -6.45): door west-center + porch,
    # shuttered windows; chimney + TV antenna on the ridge (lx = +4 / +2).
    fx, fy = _rp(s1x, s1y, s1ang, -2.0, -6.52)
    _box_rot(fx, fy, s1z + 0.05, 1.05, 0.14, 2.15, s1ang, "trim_roads", "asphalt_plain", M_BLACK)
    px_, py_ = _rp(s1x, s1y, s1ang, -2.0, -7.4)
    _box_rot(px_, py_, s1z + 0.02, 3.2, 1.9, 0.16, s1ang, "trim_roads", "sidewalk_concrete", 0)
    _box_rot(px_, py_, s1z + 2.6, 3.6, 2.3, 0.12, s1ang, "trim_arch", "roof_shingle", M_RBROWN)
    for poff in (-1.4, 1.4):
        qx, qy = _rp(s1x, s1y, s1ang, -2.0 + poff, -8.2)
        _box_rot(qx, qy, s1z, 0.16, 0.16, 2.6, s1ang, "trim_arch", "wood_deck", 1)
    for wlx in (-6.0, 3.5, 6.5):
        fx, fy = _rp(s1x, s1y, s1ang, wlx, -6.52)
        _win(fx, fy, s1z + 1.1, 1.25, 1.4, s1ang, shutters=True, shutter_mat=M_BRICK)
    for wlx in (-4.0, 1.0, 5.0):  # south/back face
        fx, fy = _rp(s1x, s1y, s1ang, wlx, 6.52)
        _win(fx, fy, s1z + 1.1, 1.25, 1.4, s1ang)
    chx, chy = _rp(s1x, s1y, s1ang, 4.0, 0.0)
    _box_rot(chx, chy, s1z + 4.6, 0.85, 0.85, 2.0, s1ang, "trim_arch", "brick_red", M_BRICK)
    atx, aty = _rp(s1x, s1y, s1ang, 2.0, 0.0)
    _box_rot(atx, aty, s1z + 5.6, 0.09, 0.09, 3.2, s1ang, "trim_roads", "asphalt_plain", M_BLACK)
    for bar_h, bar_w in ((2.6, 1.6), (2.1, 1.2)):
        _box_rot(atx, aty, s1z + 8.2 - bar_h + 2.6, bar_w, 0.06, 0.06, s1ang + 0.5,
                 "trim_roads", "asphalt_plain", M_BLACK)
    # Dirt drive from Turner Lindsey south edge to the front-east corner
    _drive_path([(103.5, -657.8), (110.0, -666.0), (114.0, -676.0)], width=3.6)
    _mailbox(101.4, -656.2)
    # Red tractor parked in the front yard west of the house (photo evidence)
    def _tractor(cx, cy, rot):
        tmp = MeshBuffer()
        _add_box(tmp, 0.9, 0.0, 0.75, 2.4, 1.05, 0.75, "trim_arch", "brick_red", M_RED)   # hood
        _add_box(tmp, -0.9, 0.0, 0.85, 1.5, 1.2, 0.8, "trim_roads", "asphalt_plain", M_BLACK)  # body/seat base
        _add_box(tmp, -1.3, 0.0, 1.65, 0.9, 1.1, 0.12, "trim_roads", "asphalt_plain", M_BLACK)  # seat top
        _add_box(tmp, 1.9, 0.35, 1.35, 0.14, 0.14, 1.3, "trim_roads", "asphalt_plain", M_BLACK)  # exhaust stack
        for (wx_, wy_) in ((-1.2, 0.72), (-1.2, -0.72)):
            _add_box(tmp, wx_, wy_, 0.0, 1.15, 0.3, 1.15, "trim_roads", "asphalt_plain", M_BLACK)
        for (wx_, wy_) in ((1.6, 0.55), (1.6, -0.55)):
            _add_box(tmp, wx_, wy_, 0.0, 0.65, 0.25, 0.65, "trim_roads", "asphalt_plain", M_BLACK)
        _append_transformed(detail, tmp, (cx, cy, sampler.sample(cx, cy)), rot)

    _tractor(88.0, -670.0, -0.35)
    # Garden plot NE of the house: soil patch, bush spheres, stake posts
    _box_rot(84.0, -666.0, sampler.sample(84.0, -666.0) - 0.02, 7.0, 4.0, 0.1, 0.25,
             "trim_roads", "asphalt_plain", M_SOIL)
    for (gx_, gy_) in ((82.5, -665.0), (84.5, -667.0), (86.0, -665.0)):
        _box(gx_, gy_, 0.08, 0.08, 1.1, "trim_arch", "wood_deck", 1)
    # Post-and-rail fence west of S1 yard (posts seen in pano foreground)
    fence1 = []
    for fi in range(7):
        fx_, fy_ = 93.0, -662.0 - fi * 5.0
        fz_ = sampler.sample(fx_, fy_)
        _add_box(detail, fx_, fy_, fz_ - 0.05, 0.16, 0.16, 1.15, "trim_arch", "wood_deck", 1)
        fence1.append((fx_, fy_, fz_))
    for (p_a, p_b) in zip(fence1, fence1[1:]):
        for rail_h in (0.55, 1.0):
            _beam((p_a[0], p_a[1], p_a[2] + rail_h), (p_b[0], p_b[1], p_b[2] + rail_h),
                  0.09, "trim_arch", "wood_deck", 1)

    # --- N1 north-west brick ranch: (15.8, -569.1), 17.8 deep x 21.3 wide, axis 85 deg ---
    n1x, n1y = 15.8, -569.1
    n1ang = math.radians(85.0)
    n1z = _footprint_base_z(sampler, n1x, n1y, 17.8, 21.3, n1ang)
    _box_rot(n1x, n1y, n1z, 17.8, 21.3, 3.0, n1ang, "trim_arch", "brick_red", M_BRICK)
    _gable(n1x, n1y, n1z + 3.0, 22.1, 18.6, 2.2, n1ang + math.pi / 2, M_RMETAL, gable_mat_idx=M_BRICK)
    # Front (south) face = local -x side (lx = -8.9): door + windows
    fx, fy = _rp(n1x, n1y, n1ang, -8.97, 2.0)
    _box_rot(fx, fy, n1z + 0.05, 0.14, 1.05, 2.15, n1ang, "trim_roads", "asphalt_plain", M_BLACK)
    for wly in (-7.0, -3.0, 6.0):
        fx, fy = _rp(n1x, n1y, n1ang, -8.97, wly)
        _box_rot(fx, fy, n1z + 1.1, 0.14, 1.35, 1.4, n1ang, "trim_arch", "window_residential", M_GLASS)
    for wly in (-5.0, 4.0):  # north/back face
        fx, fy = _rp(n1x, n1y, n1ang, 8.97, wly)
        _box_rot(fx, fy, n1z + 1.1, 0.14, 1.35, 1.4, n1ang, "trim_arch", "window_residential", M_GLASS)
    # Concrete drive: flared apron at Turner Lindsey, north then pad at the front
    _drive_path([(21.2, -624.5), (16.0, -618.0), (14.0, -600.0), (15.0, -585.0)], width=3.8, first_w=7.5)
    pcx, pcy = _rp(n1x, n1y, n1ang, -10.8, 0.0)
    _box_rot(pcx, pcy, sampler.sample(pcx, pcy) - 0.255, 4.0, 12.0, 0.55, n1ang,
             "trim_roads", "sidewalk_concrete", M_GRAVEL)
    _mailbox(20.0, -624.0, white=True)

    # --- N2 north-east white house: (83.7, -574.8), 17.2 deep x 22.0 wide, axis 85.8 deg ---
    n2x, n2y = 83.7, -574.8
    n2ang = math.radians(85.8)
    n2z = _footprint_base_z(sampler, n2x, n2y, 17.2, 22.0, n2ang)
    _box_rot(n2x, n2y, n2z, 17.2, 22.0, 3.2, n2ang, "trim_arch", "siding_white", M_SIDING)
    _gable(n2x, n2y, n2z + 3.2, 22.8, 18.0, 2.4, n2ang + math.pi / 2, M_RBROWN)
    # Front projecting gable (east portion of south face) with tall arched window
    fx, fy = _rp(n2x, n2y, n2ang, -9.6, 5.5)
    _box_rot(fx, fy, n2z, 2.0, 6.0, 3.6, n2ang, "trim_arch", "siding_white", M_SIDING)
    _gable(fx, fy, n2z + 3.6, 6.6, 2.6, 1.1, n2ang + math.pi / 2, M_RMETAL)
    awx, awy = _rp(n2x, n2y, n2ang, -10.65, 5.5)
    _box_rot(awx, awy, n2z + 1.15, 0.14, 1.25, 1.85, n2ang, "trim_arch", "window_residential", M_GLASS)
    # Front door + windows on the south face (lx = -8.6)
    fx, fy = _rp(n2x, n2y, n2ang, -8.67, -1.0)
    _box_rot(fx, fy, n2z + 0.05, 0.14, 1.05, 2.15, n2ang, "trim_roads", "asphalt_plain", M_BLACK)
    for wly in (-7.5, -4.0, 1.5):
        fx, fy = _rp(n2x, n2y, n2ang, -8.67, wly)
        _box_rot(fx, fy, n2z + 1.1, 0.14, 1.35, 1.4, n2ang, "trim_arch", "window_residential", M_GLASS)
    for wly in (-4.0, 3.0):  # north/back face
        fx, fy = _rp(n2x, n2y, n2ang, 8.67, wly)
        _box_rot(fx, fy, n2z + 1.1, 0.14, 1.35, 1.4, n2ang, "trim_arch", "window_residential", M_GLASS)
    # White vinyl fence west of the house + concrete drive from Turner Lindsey
    fence2 = []
    for fi in range(5):
        fx_, fy_ = 58.0 + fi * 4.0, -585.0 - fi * 0.5
        fz_ = sampler.sample(fx_, fy_)
        _add_box(detail, fx_, fy_, fz_ - 0.05, 0.14, 0.14, 1.1, "trim_arch", "siding_white", M_WHITE)
        fence2.append((fx_, fy_, fz_))
    for (p_a, p_b) in zip(fence2, fence2[1:]):
        _beam((p_a[0], p_a[1], p_a[2] + 0.95), (p_b[0], p_b[1], p_b[2] + 0.95),
              0.09, "trim_arch", "siding_white", M_WHITE)
    _drive_path([(96.4, -645.5), (95.0, -615.0), (94.0, -595.0), (97.0, -582.0)], width=3.8, first_w=7.0)
    _mailbox(93.0, -644.0)
    # Parked vehicles east side yard (dark pickup + white SUV, pano evidence)
    def _veh(cx, cy, rot, body_mat):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.4, 4.6, 1.85, 0.7, "trim_arch", "siding_white", body_mat)
        _add_box(tmp, -0.2, 0.0, 1.1, 2.3, 1.65, 0.6, "trim_roads", "asphalt_plain", M_GLASS)
        for (wx_, wy_) in ((1.55, 0.88), (-1.55, 0.88), (1.55, -0.88), (-1.55, -0.88)):
            _add_box(tmp, wx_, wy_, 0.0, 0.75, 0.3, 0.75, "trim_roads", "asphalt_plain", M_BLACK)
        _append_transformed(detail, tmp, (cx, cy, sampler.sample(cx, cy)), rot)

    _veh(97.0, -578.0, 0.3, M_WHITE)
    _veh(102.0, -570.0, -0.2, M_BLACK)

    mesh_buffer_to_object("LotInfill_Details", detail, materials, col)

    # --- Shrubs: S1 garden bushes, N1 oak-bed shrubs, foundation rows ---
    shrub_mat = _make_solid_material("Mat_Lot_Shrub", (0.05, 0.12, 0.04, 1.0), 0.95)
    shrub_pts = [(82.5, -665.0, 0.8), (84.5, -667.5, 1.0), (86.0, -665.0, 0.7),
                 (26.0, -618.0, 0.9), (29.0, -620.0, 0.7), (31.0, -617.0, 0.8)]
    for lx_ in (-5.0, 0.0, 5.0):
        shrub_pts.append((*_rp(n1x, n1y, n1ang, -10.0, lx_), 0.8))
    for lx_ in (-6.0, -2.0, 8.0):
        shrub_pts.append((*_rp(n2x, n2y, n2ang, -9.8, lx_), 0.85))
    for si, (shx, shy, sr) in enumerate(shrub_pts):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=7, radius=sr,
            location=(shx, shy, sampler.sample(shx, shy) + sr * 0.55),
        )
        sobj = bpy.context.active_object
        sobj.name = f"LotInfill_Shrub_{si}"
        sobj.scale = (1.0, 1.0, 0.72)
        sobj.data.materials.append(shrub_mat)
        for c in list(sobj.users_collection):
            c.objects.unlink(sobj)
        col.objects.link(sobj)

    # --- Trees merged per prototype (positions from panos/satellite) ---
    tree_jobs = [
        ("gothic_oak", 78.0, -690.0, 0.9, (2.4, 2.4, 2.4)),     # S1 big tree behind garden
        ("gothic_oak", 96.0, -698.0, 2.4, (2.2, 2.2, 2.2)),    # S1 SW corner
        ("gothic_oak", 92.0, -705.0, 4.1, (2.6, 2.6, 2.6)),    # S1 west treeline
        ("dark_cypress", 2.0, -616.0, 0.3, (1.8, 1.8, 3.0)),   # N1 tall pine west of drive
        ("gothic_oak", 28.0, -618.0, 1.8, (2.2, 2.2, 2.2)),    # N1 oak east of drive
        ("gothic_oak", 2.0, -548.0, 5.0, (2.4, 2.4, 2.4)),     # N1 behind house
        ("gothic_oak", 32.0, -552.0, 2.7, (2.2, 2.2, 2.2)),    # N1 behind house east
        ("dark_cypress", 38.0, -565.0, 1.1, (1.6, 1.6, 2.4)),  # N1 NE corner
        ("gothic_oak", 68.0, -552.0, 3.4, (2.4, 2.4, 2.4)),    # N2 behind house
        ("gothic_oak", 92.0, -550.0, 0.6, (2.6, 2.6, 2.6)),    # N2 behind house east
        ("dark_cypress", 108.0, -565.0, 2.9, (1.7, 1.7, 2.6)), # N2 NE corner pine
        ("gothic_oak", 104.0, -585.0, 4.4, (2.0, 2.0, 2.0)),   # N2 east yard
    ]
    # Linked duplicates sharing prototype mesh data (GLB dedups shared
    # meshes; merged copies repeated prototype verts per tree).
    placed_trees = 0
    for proto_name, tx, ty, rot_z, tscale in tree_jobs:
        if _road_edge_dist(_osm, tx, ty) < 8.0:  # slice-7 road guard
            continue
        t_obj = bpy.data.objects.get(proto_name)
        if t_obj is None or t_obj.type != "MESH":
            continue
        placed_trees += 1
        dup = t_obj.copy()
        dup.name = f"LotInfill_Tree_{proto_name}_{placed_trees}"
        col.objects.link(dup)
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        dup.hide_viewport = False
        dup.hide_render = False

    return {
        "infill_detail_faces": len(detail.faces),
        "infill_trees": placed_trees,
        "infill_shrubs": len(shrub_pts),
    }

def build_stage_tl_east_1205(project_root: Path) -> dict[str, int]:
    """First Turner Lindsey cluster east of 1205 (chainage ~800-950 m).

    Four OSM buildings front Turner Lindsey between the 1205 hero lot and the
    next houses east (inventory in data/notes.md, positions from OSM):
    - (217.1, -716.4) south side, 20.3 x 10.0 m, axis 169 deg: light siding,
      brown roof, shuttered front windows facing the road (NE face).
    - (322.7, -753.2) south side, 24.0 x 10.9 m, axis 172 deg: light siding,
      dark roof (satellite), with the U-shaped dirt drive looping its east
      side from Turner Lindsey (satellite 19z trace).
    - (316.5, -779.6) south side behind (323, -753), 13.4 x 10.6 m, axis -91 deg:
      light siding, brown roof, east-facing front toward the shared U-drive spur.
    - (361.0, -683.6) north side, 27.8 x 16.0 m, axis -14 deg: large white
      house (satellite label 1078), dark grey roof, south front facing the road.
    This stretch is heavily wooded: Street View panos along the road
    (6Hf6fSmlAo39zGjfmPDqRw at ~(276, -708)) show canopy, not facades, so
    facade detail follows the polygons + satellite roofs; trees are placed at
    satellite canopy positions (approx). All four footprints are excluded
    from Tier 1 massing. Idempotent via LotTlEast_* prefix.
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    lot_mats = [
        _make_solid_material("Mat_Lot_Siding", (0.70, 0.68, 0.63, 1.0), 0.85),
        _make_solid_material("Mat_Lot_RoofBrown", (0.16, 0.07, 0.03, 1.0), 0.92),
        _make_solid_material("Mat_Lot_RoofMetal", (0.62, 0.60, 0.56, 1.0), 0.85, metallic=0.1),
        _make_solid_material("Mat_Lot_Gravel", (0.32, 0.30, 0.26, 1.0), 1.0),
        _make_solid_material("Mat_Lot_Glass", (0.015, 0.025, 0.04, 1.0), 0.35, metallic=0.0),
        _make_solid_material("Mat_Lot_DoorWhite", (0.85, 0.85, 0.83, 1.0), 0.55),
        _make_solid_material("Mat_Lot_Black", (0.02, 0.02, 0.02, 1.0), 0.6),
        _make_solid_material("Mat_Lot_Red", (0.35, 0.03, 0.02, 1.0), 0.4, metallic=0.2),
        _make_solid_material("Mat_Lot_Brick", (0.10, 0.03, 0.022, 1.0), 0.9),
        _make_solid_material("Mat_Lot_Soil", (0.08, 0.05, 0.03, 1.0), 1.0),
    ]
    materials = base_materials + lot_mats
    M_SIDING, M_RBROWN, M_RMETAL, M_GRAVEL, M_GLASS, M_WHITE, M_BLACK, M_RED, M_BRICK, M_SOIL = range(7, 17)
    _make_solid_material("Mat_Lot_Dirt", (0.14, 0.12, 0.08, 1.0), 1.0)
    materials.append(bpy.data.materials["Mat_Lot_Dirt"])
    M_DIRT = len(materials) - 1

    _osm, _, sampler = _load_project_data(project_root)
    col = cols["02_Skate_Core_Landmarks"]

    for obj in list(bpy.data.objects):
        if obj.name.startswith("LotTlEast_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    detail = MeshBuffer()
    shrub_pts: list[tuple[float, float, float]] = []

    def _box_rot(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _box(cx, cy, sx, sy, sz, atlas, tile, mat_idx, base_off=-0.05):
        _add_box(detail, cx, cy, sampler.sample(cx, cy) + base_off, sx, sy, sz, atlas, tile, mat_idx)

    def _rp(cx, cy, ang, lx, ly):
        ca, sa = math.cos(ang), math.sin(ang)
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    def _gable(cx, cy, cz_eave, sx, sy, ridge_h, rot_z, mat_idx, gable_mat_idx=None):
        tmp = MeshBuffer()
        _rtile = "roof_metal" if mat_idx == M_RMETAL else "roof_shingle"  # MODEL-LOOP AF-414: metal mat is atlas-driven; shingle UVs made light roofs slate-dark
        _add_gable_roof(tmp, 0.0, 0.0, 0.0, sx, sy, ridge_h, "trim_arch", _rtile, mat_idx,
                        M_SIDING if gable_mat_idx is None else gable_mat_idx, gable_tile_id="siding_white")
        _append_transformed(detail, tmp, (cx, cy, cz_eave), rot_z)

    def _win(cx, cy, cz, w, h, rot_z, shutters=False, shutter_mat=None):
        _box_rot(cx, cy, cz, w, 0.14, h, rot_z, "trim_arch", "window_residential", M_GLASS)
        if shutters:
            for off in (-(w / 2 + 0.28), w / 2 + 0.28):
                ca, sa = math.cos(rot_z), math.sin(rot_z)
                _box_rot(cx + ca * off, cy + sa * off, cz, 0.35, 0.1, h, rot_z,
                         "trim_roads", "asphalt_plain", M_BLACK if shutter_mat is None else shutter_mat)

    def _drive_path(path_pts, width=4.2, first_w=None, mat_idx=None):
        tl_prof = _turner_lindsey_profile(_osm, sampler)
        _add_drive_ribbon(detail, path_pts, width, first_w, sampler, tl_prof,
                          M_GRAVEL if mat_idx is None else mat_idx)

    def _mailbox(mx, my):
        _box(mx, my, 0.12, 0.12, 1.05, "trim_arch", "wood_deck", 1)
        _box(mx, my, 0.58, 0.28, 0.30, "trim_roads", "asphalt_plain", M_BLACK, base_off=1.0)
        _box(mx + 0.35, my, 0.06, 0.22, 0.30, "trim_arch", "brick_red", 1, base_off=1.18)

    def _house(cx, cy, sx, sy, ang_deg, roof_mat, front_sign, door_lx, win_lxs,
               wall_h=3.1, chimney_lx=None, shrubs_at=()):
        ang = math.radians(ang_deg)
        cz = _footprint_base_z(sampler, cx, cy, sx, sy, ang)
        _arch_cat = ("house_a", "house_b", "house_c")[int(abs(cx * 3.7 + cy * 9.1)) % 3] if ARCHETYPE_HOUSES else None
        if _arch_cat and _place_archetype(project_root, _arch_cat, cx, cy, cz, sx, sy, ang, col, max_h=9.0):
            for slx in shrubs_at:
                shrub_pts.append((*_rp(cx, cy, ang, slx, front_sign * sy / 2 + front_sign * 1.1), 0.85))
            return cz
        _box_rot(cx, cy, cz, sx, sy, wall_h, ang, "trim_arch", "siding_white", M_SIDING)
        _gable(cx, cy, cz + wall_h, sx + 0.8, sy + 0.8, 2.3, ang, roof_mat)
        fly = front_sign * sy / 2
        fx, fy = _rp(cx, cy, ang, door_lx, fly + front_sign * 0.07)
        _box_rot(fx, fy, cz + 0.05, 1.05, 0.14, 2.15, ang, "trim_roads", "asphalt_plain", M_BLACK)
        for wlx in win_lxs:
            fx, fy = _rp(cx, cy, ang, wlx, fly + front_sign * 0.07)
            _win(fx, fy, cz + 1.1, 1.25, 1.4, ang, shutters=True)
        if chimney_lx is not None:
            chx, chy = _rp(cx, cy, ang, chimney_lx, 0.0)
            _box_rot(chx, chy, cz + wall_h + 1.1, 0.85, 0.85, 2.0, ang, "trim_arch", "brick_red", M_BRICK)
        for slx in shrubs_at:
            shrub_pts.append((*_rp(cx, cy, ang, slx, fly + front_sign * 1.1), 0.85))
        return cz

    # --- (217, -716) south house: front = local -y (NNE, road side) ---
    _house(217.1, -716.4, 20.3, 10.0, 169.0, M_RBROWN, -1, -2.0, (-6.0, 3.0, 6.5),
           chimney_lx=4.0, shrubs_at=(-4.0, 5.0))
    _drive_path([(223.6, -696.3), (220.0, -705.0), (216.0, -712.0)], width=3.6, first_w=6.5, mat_idx=M_DIRT)
    _mailbox(222.0, -697.0)

    # --- (323, -753) south house + U-drive loop on its east side ---
    _house(322.7, -753.2, 24.0, 10.9, 172.0, M_BLACK, -1, 4.0, (-7.0, -3.0, 0.0),
           shrubs_at=(-5.0, 1.0))
    _drive_path([(328.7, -729.1), (338.0, -745.0), (340.0, -765.0), (335.0, -785.0), (325.0, -795.0)],
                width=3.8, first_w=7.0, mat_idx=M_DIRT)
    _box_rot(318.0, -746.0, sampler.sample(318.0, -746.0) - 0.255, 10.0, 5.0, 0.55,
             math.radians(172.0), "trim_roads", "sidewalk_concrete", M_GRAVEL)
    _mailbox(326.6, -727.5)

    # --- (316, -780) house behind it: front = local +y (east, toward spur) ---
    _house(316.5, -779.6, 13.4, 10.6, -91.0, M_RBROWN, +1, -2.0, (-5.0, 3.0),
           shrubs_at=(-3.0, 2.0))
    _drive_path([(325.0, -795.0), (323.0, -786.0), (322.0, -781.0)], width=3.6, mat_idx=M_DIRT)

    # --- (361, -684) north house: front = local -y (south, road side) ---
    _house(361.0, -683.6, 27.8, 16.0, -14.0, M_RMETAL, -1, -6.0, (-10.0, -2.0, 5.0, 9.0),
           wall_h=3.3, chimney_lx=8.0, shrubs_at=(-8.0, 3.0))
    _drive_path([(362.9, -729.0), (368.0, -712.0), (366.0, -695.0)], width=3.8, first_w=7.0)
    _box_rot(359.0, -693.0, sampler.sample(359.0, -693.0) - 0.255, 16.0, 5.0, 0.55,
             math.radians(-14.0), "trim_roads", "sidewalk_concrete", M_GRAVEL)
    _mailbox(360.3, -729.1)

    mesh_buffer_to_object("LotTlEast_Details", detail, materials, col)

    # --- Foundation shrubs (spheres) ---
    shrub_mat = _make_solid_material("Mat_Lot_Shrub", (0.05, 0.12, 0.04, 1.0), 0.95)
    for si, (shx, shy, sr) in enumerate(shrub_pts):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=7, radius=sr,
            location=(shx, shy, sampler.sample(shx, shy) + sr * 0.55),
        )
        sobj = bpy.context.active_object
        sobj.name = f"LotTlEast_Shrub_{si}"
        sobj.scale = (1.0, 1.0, 0.72)
        sobj.data.materials.append(shrub_mat)
        for c in list(sobj.users_collection):
            c.objects.unlink(sobj)
        col.objects.link(sobj)

    # --- Woods trees around the four houses (satellite canopy, approx) ---
    tree_jobs = [
        ("gothic_oak", 205.0, -728.0, 0.7, (2.2, 2.2, 2.2)),
        ("gothic_oak", 232.0, -725.0, 2.9, (2.0, 2.0, 2.0)),
        ("dark_cypress", 228.0, -722.0, 1.4, (1.6, 1.6, 2.2)),
        ("gothic_oak", 305.0, -745.0, 4.2, (2.4, 2.4, 2.4)),
        ("gothic_oak", 342.0, -760.0, 1.9, (2.2, 2.2, 2.2)),
        ("gothic_oak", 315.0, -770.0, 5.3, (2.0, 2.0, 2.0)),
        ("gothic_oak", 305.0, -790.0, 2.6, (2.2, 2.2, 2.2)),
        ("gothic_oak", 348.0, -672.0, 3.8, (2.4, 2.4, 2.4)),
        ("gothic_oak", 378.0, -690.0, 0.9, (2.2, 2.2, 2.2)),
        ("gothic_oak", 355.0, -660.0, 2.2, (2.0, 2.0, 2.0)),
        ("dark_cypress", 370.0, -700.0, 4.7, (1.6, 1.6, 2.4)),
    ]
    # Linked duplicates sharing prototype mesh data (GLB dedups shared
    # meshes; merged copies repeated prototype verts per tree).
    placed_trees = 0
    for proto_name, tx, ty, rot_z, tscale in tree_jobs:
        if _road_edge_dist(_osm, tx, ty) < 8.0:  # slice-7 road guard
            continue
        t_obj = bpy.data.objects.get(proto_name)
        if t_obj is None or t_obj.type != "MESH":
            continue
        placed_trees += 1
        dup = t_obj.copy()
        dup.name = f"LotTlEast_Tree_{proto_name}_{placed_trees}"
        col.objects.link(dup)
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        dup.hide_viewport = False
        dup.hide_render = False

    return {
        "tleast_detail_faces": len(detail.faces),
        "tleast_trees": placed_trees,
        "tleast_shrubs": len(shrub_pts),
        "tleast_houses": 4,
    }

def build_stage_tl_detail_pass(project_root: Path) -> dict[str, int]:
    """Detail pass over every hero building fronting Turner Lindsey.

    Adds the small-evidence layer the lot stages lacked, computed from the
    same footprint/polygon data those stages used (no guessed positions):
    foundation skirts, eave gutters + downspouts, ridge caps, roof vents,
    AC condensers, electric meters + conduits, window sills, door steps,
    porch railings with balusters, firewood stacks; plus corridor-scale
    detail: ditch lines along Turner Lindsey, culvert boxes at every modeled
    driveway entrance, asphalt patch repairs, field color patches traced
    from satellite, and a stop sign at the Coleman Dr junction.
    Idempotent via LotDetail_* prefix (shrubs/trees keep their lot prefixes).
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    lot_mats = [
        _make_solid_material("Mat_Lot_Siding", (0.70, 0.68, 0.63, 1.0), 0.85),
        _make_solid_material("Mat_Lot_RoofBrown", (0.16, 0.07, 0.03, 1.0), 0.92),
        _make_solid_material("Mat_Lot_RoofMetal", (0.62, 0.60, 0.56, 1.0), 0.85, metallic=0.1),
        _make_solid_material("Mat_Lot_Gravel", (0.32, 0.30, 0.26, 1.0), 1.0),
        _make_solid_material("Mat_Lot_Glass", (0.015, 0.025, 0.04, 1.0), 0.35, metallic=0.0),
        _make_solid_material("Mat_Lot_DoorWhite", (0.85, 0.85, 0.83, 1.0), 0.55),
        _make_solid_material("Mat_Lot_Black", (0.02, 0.02, 0.02, 1.0), 0.6),
        _make_solid_material("Mat_Lot_Red", (0.35, 0.03, 0.02, 1.0), 0.4, metallic=0.2),
        _make_solid_material("Mat_Lot_Brick", (0.10, 0.03, 0.022, 1.0), 0.9),
        _make_solid_material("Mat_Lot_Soil", (0.08, 0.05, 0.03, 1.0), 1.0),
    ]
    materials = base_materials + lot_mats
    M_SIDING, M_RBROWN, M_RMETAL, M_GRAVEL, M_GLASS, M_WHITE, M_BLACK, M_RED, M_BRICK, M_SOIL = range(7, 17)

    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]

    for obj in list(bpy.data.objects):
        if obj.name.startswith("LotDetail_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    detail = MeshBuffer()

    def _box_rot(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _box(cx, cy, sx, sy, sz, atlas, tile, mat_idx, base_off=-0.05):
        _add_box(detail, cx, cy, sampler.sample(cx, cy) + base_off, sx, sy, sz, atlas, tile, mat_idx)

    def _beam(p1, p2, thick, atlas, tile, mat_idx):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, math.hypot(dx, dy), thick, thick, atlas, tile, mat_idx)
        _append_transformed(
            detail, tmp,
            ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2 - thick / 2),
            math.atan2(dy, dx),
        )

    def _rp(cx, cy, ang, lx, ly):
        ca, sa = math.cos(ang), math.sin(ang)
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # (cx, cy, sx, sy, ang_deg, wall_h, ridge_h, ridge_axis, front_axis, front_sign,
    #  door_along, win_alongs, found_tile, woodpile)
    HOUSES = [
        (147.0, -712.3, 9.3, 11.5, 0.0, 3.0, 2.4, "y", "y", +1, -0.4, (-3.1, 2.3), "brick_red", True),
        (152.4, -701.7, 13.1, 9.4, 76.3, 3.2, 2.3, "x", "y", -1, None, (-3.0, 3.0), "brick_red", False),
        (137.2, -695.7, 16.4, 13.2, -15.9, 3.4, 2.2, "x", "y", -1, 0.5, (-4.5, 4.5), "concrete_wall", False),
        (13.1, -666.7, 14.5, 11.6, -8.9, 3.4, 2.6, "x", "y", +1, 1.2, (-4.8, -1.8, 4.6), "brick_red", True),
        (-19.9, -664.7, 16.0, 12.5, -8.9, 3.2, 2.4, "x", "y", +1, 4.5, (-4.5, -1.0), "brick_red", True),
        (-12.4, -684.6, 18.5, 9.5, -60.3, 3.8, 2.6, "x", "y", +1, -6.5, (6.0,), "concrete_wall", True),
        (112.1, -683.8, 17.1, 12.9, 154.8, 3.3, 2.4, "x", "y", -1, -2.0, (-6.0, 3.5, 6.5), "brick_red", True),
        (15.8, -569.1, 17.8, 21.3, 85.0, 3.0, 2.2, "y", "x", -1, 2.0, (-7.0, -3.0, 6.0), "brick_red", True),
        (83.7, -574.8, 17.2, 22.0, 85.8, 3.2, 2.4, "y", "x", -1, -1.0, (-7.5, -4.0, 1.5), "brick_red", True),
        (217.1, -716.4, 20.3, 10.0, 169.0, 3.1, 2.3, "x", "y", -1, -2.0, (-6.0, 3.0, 6.5), "brick_red", True),
        (322.7, -753.2, 24.0, 10.9, 172.0, 3.1, 2.3, "x", "y", -1, 4.0, (-7.0, -3.0, 0.0), "brick_red", True),
        (316.5, -779.6, 13.4, 10.6, -91.0, 3.1, 2.3, "x", "y", +1, -2.0, (3.0,), "brick_red", True),
        (361.0, -683.6, 27.8, 16.0, -14.0, 3.3, 2.3, "x", "y", -1, -6.0, (-10.0, -2.0, 5.0, 9.0), "brick_red", True),
        (687.9, -791.9, 17.9, 14.2, -12.0, 3.2, 2.3, "x", "y", -1, None, (-6.5, 6.5), "brick_red", True),
        (693.8, -766.8, 9.9, 8.0, 78.0, 2.6, 1.8, "x", "y", -1, None, (), "concrete_wall", False),
        (587.2, -761.7, 30.3, 15.6, 163.0, 3.6, 2.6, "x", "y", +1, 0.0, (-10.0, -5.0, 5.0, 10.0), "brick_red", True),
        (538.7, -830.2, 8.4, 4.0, 82.0, 2.4, 1.6, "x", "y", -1, None, (), "concrete_wall", False),
        (534.1, -818.2, 21.2, 15.0, 78.0, 3.2, 2.4, "x", "x", +1, 0.0, (-4.5, 4.5), "brick_red", True),
        (518.0, -836.4, 15.6, 8.0, -100.0, 3.1, 2.3, "x", "x", -1, 0.0, (-2.0, 3.0), "brick_red", True),
        (460.6, -830.5, 15.2, 11.3, -96.0, 3.1, 2.3, "x", "x", -1, 0.0, (-3.0, 3.0), "brick_red", True),
        (1168.2, -937.0, 32.9, 16.5, 90.4, 3.2, 2.3, "x", "y", +1, 0.0, (-8.0, 8.0), "brick_red", True),
        (1184.1, -867.4, 18.4, 9.1, 1.4, 2.8, 2.0, "x", "x", -1, 0.0, (), "concrete_wall", False),
        (1076.1, -805.6, 27.0, 20.4, 178.6, 3.2, 2.4, "x", "y", +1, 0.0, (-8.0, 8.0), "brick_red", True),
        (1063.1, -777.5, 15.6, 7.2, -90.6, 2.4, 1.6, "x", "x", +1, 0.0, (), "concrete_wall", False),
        (1023.9, -809.9, 34.1, 16.8, -2.1, 3.2, 2.4, "x", "y", +1, -6.0, (-12.0, 0.0, 10.0), "brick_red", True),
        (874.9, -926.9, 35.4, 12.2, 178.9, 5.8, 2.6, "x", "y", -1, 0.0, (-12.0, -6.0, 6.0, 12.0), "brick_red", True),
        (808.9, -912.9, 13.3, 10.2, 179.9, 2.8, 2.0, "x", "y", -1, 0.0, (), "concrete_wall", False),
        (807.5, -887.4, 10.5, 8.0, 87.7, 2.4, 1.6, "x", "x", +1, 0.0, (), "concrete_wall", False),
        (779.1, -884.1, 25.0, 26.3, -93.8, 3.2, 2.4, "y", "x", -1, 0.0, (-8.0, 8.0), "brick_red", True),
        (753.9, -901.9, 10.2, 7.9, 179.4, 2.8, 2.0, "x", "y", -1, 0.0, (-2.0, 2.0), "brick_red", True),
        (386.5, -667.2, 15.8, 9.7, -104.3, 3.1, 2.2, "x", "x", +1, 0.0, (-2.5, 2.5), "brick_red", True),
        (-42.2, -538.9, 40.1, 17.4, -3.9, 3.4, 2.6, "x", "y", -1, 0.0, (-14.0, -7.0, 7.0, 14.0), "brick_red", True),
        (51.8, 699.1, 27.5, 17.5, -99.6, 3.2, 2.4, "x", "y", -1, 0.0, (-8.0, 8.0), "brick_red", True),
        (47.5, 798.9, 19.7, 8.3, 60.2, 3.0, 2.2, "x", "y", +1, 0.0, (-5.0, 5.0), "brick_red", True),
        (18.7, 861.3, 19.0, 5.8, 129.5, 2.6, 1.8, "x", "y", +1, -4.0, (0.0, 5.0), "concrete_wall", False),
        (-66.3, 1205.2, 13.3, 8.6, 168.8, 3.0, 2.2, "x", "x", -1, 0.0, (-2.0, 2.0), "brick_red", True),
        (-94.9, 1207.5, 9.7, 7.0, -112.3, 2.4, 1.6, "x", "x", -1, 0.0, (), "concrete_wall", False),
        (-67.4, 1237.6, 16.1, 10.7, 91.4, 3.1, 2.3, "x", "y", -1, 0.0, (-4.0, 4.0), "brick_red", True),
        (-77.7, 1513.7, 19.0, 12.0, 90.3, 3.1, 2.3, "x", "y", -1, 0.0, (-6.0, 6.0), "brick_red", True),
        (-87.1, 1537.8, 8.5, 8.2, 179.3, 2.4, 1.6, "x", "x", -1, 0.0, (), "concrete_wall", False),
        (-79.6, 1560.2, 7.2, 6.7, 118.0, 2.4, 1.6, "x", "x", -1, 0.0, (), "concrete_wall", False),
        (-34.6, 1612.3, 26.8, 15.4, 93.9, 3.2, 2.4, "x", "y", +1, 0.0, (-8.0, 8.0), "brick_red", True),
        (-12.5, 1640.9, 20.1, 7.9, 87.1, 2.6, 1.8, "x", "y", +1, -4.0, (2.0, 6.0), "concrete_wall", False),
    ]

    def _house_detail(cx, cy, sx, sy, ang_deg, wall_h, ridge_h, ridge_axis,
                      front_axis, front_sign, door_along, win_alongs, found_tile, woodpile):
        ang = math.radians(ang_deg)
        cz = _footprint_base_z(sampler, cx, cy, sx, sy, ang)
        top = cz + wall_h
        # Foundation skirt stem
        _box_rot(cx, cy, cz - 0.05, sx + 0.35, sy + 0.35, 0.6, ang, "trim_arch", found_tile, 1 if found_tile != "brick_red" else M_BRICK)
        # Gutters along both eaves + downspouts at front-eave corners
        if ridge_axis == "x":
            for sgn in (-1, 1):
                gx, gy = _rp(cx, cy, ang, 0.0, sgn * (sy / 2 + 0.16))
                _box_rot(gx, gy, top - 0.12, sx + 0.35, 0.18, 0.16, ang, "trim_arch", "siding_white", M_WHITE)
            if front_axis == "y":
                for sgnx in (-1, 1):
                    gx, gy = _rp(cx, cy, ang, sgnx * sx / 2, front_sign * (sy / 2 + 0.16))
                    _box_rot(gx, gy, cz, 0.14, 0.14, wall_h, ang, "trim_arch", "siding_white", M_WHITE)
            # Ridge cap
            _box_rot(cx, cy, top + ridge_h - 0.02, sx * 0.96, 0.34, 0.14, ang, "trim_roads", "asphalt_plain", M_BLACK)
            # Roof vent near ridge
            vx, vy = _rp(cx, cy, ang, sx * 0.22, 0.0)
            _box_rot(vx, vy, top + ridge_h - 0.35, 0.18, 0.18, 1.1, ang, "trim_arch", "siding_gray", 1)
        else:  # ridge along local y: eaves at lx = +-sx/2
            for sgn in (-1, 1):
                gx, gy = _rp(cx, cy, ang, sgn * (sx / 2 + 0.16), 0.0)
                _box_rot(gx, gy, top - 0.12, 0.18, sy + 0.35, 0.16, ang, "trim_arch", "siding_white", M_WHITE)
            if front_axis == "x":
                for sgny in (-1, 1):
                    gx, gy = _rp(cx, cy, ang, front_sign * (sx / 2 + 0.16), sgny * sy / 2)
                    _box_rot(gx, gy, cz, 0.14, 0.14, wall_h, ang, "trim_arch", "siding_white", M_WHITE)
            _box_rot(cx, cy, top + ridge_h - 0.02, 0.34, sy * 0.96, 0.14, ang, "trim_roads", "asphalt_plain", M_BLACK)
            vx, vy = _rp(cx, cy, ang, 0.0, sy * 0.22)
            _box_rot(vx, vy, top + ridge_h - 0.35, 0.18, 0.18, 1.1, ang, "trim_arch", "siding_gray", 1)
        # AC condenser at the +lx end wall + fan top
        ax_, ay_ = _rp(cx, cy, ang, sx / 2 + 0.85, 0.0)
        _box_rot(ax_, ay_, sampler.sample(ax_, ay_) - 0.05, 0.9, 1.1, 0.8, ang, "trim_arch", "concrete_wall", 1)
        _box_rot(ax_, ay_, sampler.sample(ax_, ay_) + 0.75, 0.7, 0.9, 0.08, ang, "trim_roads", "asphalt_plain", M_BLACK)
        # Firewood stack against the -lx end wall
        if woodpile:
            wx_, wy_ = _rp(cx, cy, ang, -(sx / 2 + 0.65), 0.0)
            wz_ = sampler.sample(wx_, wy_)
            for lvl in range(3):
                _box_rot(wx_, wy_, wz_ + 0.18 + lvl * 0.34, 0.85, 3.4 - lvl * 0.5, 0.32, ang,
                         "trim_arch", "wood_deck", 1)
        # Front-face details: sills, meter + conduit, door steps
        if door_along is None and not win_alongs:
            return
        if front_axis == "y":
            fly = front_sign * sy / 2
            for wlx in win_alongs:
                fx, fy = _rp(cx, cy, ang, wlx, fly + front_sign * 0.12)
                _box_rot(fx, fy, cz + 1.02, 1.45, 0.24, 0.09, ang, "trim_arch", "concrete_wall", 1)
                # White trim casing (4 strips) + mullion cross over the flat
                # glass: stages place 1.2x1.35 dark glass proud of the wall;
                # casing strips at the glass plane read as a framed window
                # at pano distance (strips only, never a plate over the glass).
                for _off, _dz, _sx, _sz in (
                    (0.0, 2.40, 1.44, 0.12), (0.0, 0.93, 1.44, 0.12),
                    (-0.66, 0.99, 0.12, 1.47), (0.66, 0.99, 0.12, 1.47),
                ):
                    tx, ty = _rp(cx, cy, ang, wlx + _off, fly + front_sign * 0.13)
                    _box_rot(tx, ty, cz + _dz, _sx, 0.06, _sz, ang, "trim_arch", "siding_white", M_WHITE)
                mx, my = _rp(cx, cy, ang, wlx, fly + front_sign * 0.15)
                _box_rot(mx, my, cz + 1.05, 0.07, 0.05, 1.35, ang, "trim_arch", "siding_white", M_WHITE)
                _box_rot(mx, my, cz + 1.68, 1.2, 0.05, 0.07, ang, "trim_arch", "siding_white", M_WHITE)
            if door_along is not None:
                fx, fy = _rp(cx, cy, ang, door_along + 0.85, fly + front_sign * 0.16)
                _box_rot(fx, fy, cz + 1.3, 0.45, 0.16, 0.65, ang, "trim_arch", "concrete_wall", 1)
                cx2, cy2 = _rp(cx, cy, ang, door_along + 0.55, fly + front_sign * 0.1)
                _box_rot(cx2, cy2, cz + 0.1, 0.08, 0.08, 1.9, ang, "trim_roads", "asphalt_plain", M_BLACK)
                sx2, sy2 = _rp(cx, cy, ang, door_along, fly + front_sign * 0.55)
                _box_rot(sx2, sy2, cz - 0.02, 1.7, 1.0, 0.3, ang, "trim_roads", "sidewalk_concrete", 0)
        else:  # front_axis x: face at lx = front_sign*sx/2, along = ly
            flx = front_sign * sx / 2
            for wly in win_alongs:
                fx, fy = _rp(cx, cy, ang, flx + front_sign * 0.12, wly)
                _box_rot(fx, fy, cz + 1.02, 0.24, 1.45, 0.09, ang, "trim_arch", "concrete_wall", 1)
                for _off, _dz, _sy, _sz in (
                    (0.0, 2.40, 1.44, 0.12), (0.0, 0.93, 1.44, 0.12),
                    (-0.66, 0.99, 0.12, 1.47), (0.66, 0.99, 0.12, 1.47),
                ):
                    tx, ty = _rp(cx, cy, ang, flx + front_sign * 0.13, wly + _off)
                    _box_rot(tx, ty, cz + _dz, 0.06, _sy, _sz, ang, "trim_arch", "siding_white", M_WHITE)
                mx, my = _rp(cx, cy, ang, flx + front_sign * 0.15, wly)
                _box_rot(mx, my, cz + 1.05, 0.05, 0.07, 1.35, ang, "trim_arch", "siding_white", M_WHITE)
                _box_rot(mx, my, cz + 1.68, 0.05, 1.2, 0.07, ang, "trim_arch", "siding_white", M_WHITE)
            if door_along is not None:
                fx, fy = _rp(cx, cy, ang, flx + front_sign * 0.16, door_along + 0.85)
                _box_rot(fx, fy, cz + 1.3, 0.16, 0.45, 0.65, ang, "trim_arch", "concrete_wall", 1)
                cx2, cy2 = _rp(cx, cy, ang, flx + front_sign * 0.1, door_along + 0.55)
                _box_rot(cx2, cy2, cz + 0.1, 0.08, 0.08, 1.9, ang, "trim_roads", "asphalt_plain", M_BLACK)
                sx2, sy2 = _rp(cx, cy, ang, flx + front_sign * 0.55, door_along)
                _box_rot(sx2, sy2, cz - 0.02, 1.0, 1.7, 0.3, ang, "trim_roads", "sidewalk_concrete", 0)

    for h in HOUSES:
        _house_detail(*h)

    # --- Porch railings (top/bottom rails + balusters, gap at each door) ---
    def _rail(cx, cy, ang_deg, lx1, lx2, ly, gap_lx, zbase):
        ang = math.radians(ang_deg)
        p1 = _rp(cx, cy, ang, lx1, ly)
        p2 = _rp(cx, cy, ang, lx2, ly)
        gp = _rp(cx, cy, ang, gap_lx, ly)
        _beam((p1[0], p1[1], zbase + 0.95), (p2[0], p2[1], zbase + 0.95), 0.12, "trim_arch", "wood_deck", 1)
        _beam((p1[0], p1[1], zbase + 0.15), (p2[0], p2[1], zbase + 0.15), 0.08, "trim_arch", "wood_deck", 1)
        dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        n = max(2, int(dist / 0.18))
        for k in range(1, n):
            t = k / n
            bx, by = p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t
            if math.hypot(bx - gp[0], by - gp[1]) < 0.75:
                continue
            _add_box(detail, bx, by, zbase, 0.06, 0.06, 0.9, "trim_arch", "wood_deck", 1)

    _rail(13.1, -666.7, -8.9, -7.3, 7.3, 8.0, 1.2, sampler.sample(13.1, -666.7) - 0.15 + 0.18)
    _rail(-19.9, -664.7, -8.9, 1.5, 7.5, 7.9, 4.5, sampler.sample(-19.9, -664.7) - 0.15 + 0.2)
    _rail(112.1, -683.8, 154.8, -3.4, -0.6, -8.2, -2.0, sampler.sample(112.1, -683.8) - 0.15 + 0.18)
    # 1205 main porch (axis-aligned world segment between its two posts)
    _beam((145.2, -704.6, sampler.sample(147.0, -712.3) + 0.9), (148.0, -704.6, sampler.sample(147.0, -712.3) + 0.9),
          0.12, "trim_arch", "wood_deck", 1)
    for bx in (145.6, 147.8):
        _add_box(detail, bx, -704.6, sampler.sample(147.0, -712.3) + 0.03, 0.06, 0.06, 0.85, "trim_arch", "wood_deck", 1)

    # --- Turner Lindsey ditch lines from the smoothed centerline profile ---
    tl_way = []
    for r in osm["roads"]:
        if "turner lindsey" in (r.get("name") or "").lower():
            tl_way = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
            break
    ditch_boxes = 0
    patch_boxes = 0
    for cp in clip_polyline_to_rect(tl_way, *FOCUS_RECT):
        p3 = smooth_road_profile(cp, sampler)
        for idx, (a, b) in enumerate(zip(p3, p3[1:])):
            mx_, my_ = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            seg_len = math.hypot(b[0] - a[0], b[1] - a[1]) + 1.0
            ang_seg = math.atan2(b[1] - a[1], b[0] - a[0])
            # Asphalt patch repair every ~7th sample, alternating lane offset
            if idx % 7 == 3:
                side = 1.3 if (idx // 7) % 2 == 0 else -1.3
                nx_, ny_ = -math.sin(ang_seg) * side, math.cos(ang_seg) * side
                _box_rot(mx_ + nx_, my_ + ny_, min(a[2], b[2]) + 0.03, 4.5, 1.9, 0.06, ang_seg,
                         "trim_roads", "asphalt_plain", M_BLACK)
                patch_boxes += 1
            for side in (-4.0, 4.0):
                nx_, ny_ = -math.sin(ang_seg) * side, math.cos(ang_seg) * side
                # TLmids pano guard: flat road-grade ditch boxes float over
                # the cut verge here and read as a black slab across
                # bl_tlmids_yaw180 - skip boxes centred within 40 m.
                if math.hypot(mx_ + nx_ + 235.8, my_ + ny_ + 581.6) < 40.0:
                    continue
                _box_rot(mx_ + nx_, my_ + ny_, min(a[2], b[2]) - 0.30, seg_len, 0.9, 0.1, ang_seg,
                         "trim_roads", "asphalt_plain", M_SOIL)
                ditch_boxes += 1

    # --- Culvert boxes at driveway entrances (crossing the ditch line) ---
    culverts = [
        (-24.0, -623.0, -1.03), (104.0, -656.0, -0.3), (17.0, -626.0, 1.45),
        (96.0, -647.0, 1.5), (224.0, -695.0, -0.4), (329.0, -728.0, -0.5),
        (362.0, -732.0, 1.55), (162.0, -674.0, 0.12), (112.0, -658.0, 0.0),
        (215.0, -692.0, -0.3),
    ]
    tl_prof_culvert = _turner_lindsey_profile(osm, sampler)
    for (ccx, ccy, crot) in culverts:
        _box_rot(ccx, ccy, _drive_base_z(ccx, ccy, sampler, tl_prof_culvert, flush=True) - 0.65, 6.5, 0.8, 0.5, crot,
                 "trim_arch", "concrete_wall", 1)

    # --- Fallow field color patches removed (2026-12-10 audit): rotated
    # rectangles read as hard-edged slabs from elevated views; the mottled
    # grass texture + streetscape conforming patches cover field breakup.

    # --- Stop sign for Coleman Dr traffic at the Turner Lindsey junction ---
    _box(114.0, -645.0, 0.09, 0.09, 2.6, "trim_roads", "asphalt_plain", M_BLACK, base_off=-0.05)
    _box_rot(114.0, -645.0, sampler.sample(114.0, -645.0) + 2.25, 0.78, 0.06, 0.78, 1.92,
             "trim_arch", "brick_red", M_RED)
    _box_rot(113.85, -644.6, sampler.sample(114.0, -645.0) + 2.25, 0.55, 0.065, 0.55, 1.92,
             "trim_arch", "siding_white", M_WHITE)

    mesh_buffer_to_object("LotDetail_Details", detail, materials, col)
    return {
        "detail_faces": len(detail.faces),
        "ditch_boxes": ditch_boxes,
        "patch_boxes": patch_boxes,
        "culverts": len(culverts),
        "detail_houses": len(HOUSES),
    }

def build_stage_tl_south_465_808(project_root: Path) -> dict[str, int]:
    """Turner Lindsey south cluster, chainage 465-808 m east of 1205.

    Seven OSM buildings (inventory sorted by chainage from the Lee St
    terminus). Street View panos 9b8jPcGynjUYI1xYdJi81Q (@ ~(688, -826)) and
    IznnAEbB5pMXEJ89Qx6YvQ (@ ~(525, -785)) plus satellite 18z:
    - A (687.9, -791.9) north, 17.9 x 14.2 m, axis -12 deg: white house with
      RED shutters, central front gable projection with steps, foundation
      shrubs, tall pines behind; B (693.8, -766.8) small white shed behind it.
    - C (587.2, -761.7) north, 30.3 x 15.6 m, axis 163 deg: large BRICK hall,
      dark roof, south front to the road, trees around.
    - D (538.7, -830.2) south, 8.4 x 4.0 m shed; E (534.1, -818.2) south,
      21.2 x 15.0 m, axis 78 deg: white house with full-width porch on its
      east (road) face; F (518.0, -836.4) south, 15.6 x 8.0 m, axis -100 deg;
      G (460.6, -830.5) south, 15.2 x 11.3 m, axis -96 deg.
    Drives traced from satellite/streetview entrances. (The former
    south-side wire fence was removed in R23, AF-076.) All seven footprints are
    excluded from Tier 1 massing. Idempotent via LotTlSouth_* prefix.
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    lot_mats = [
        _make_solid_material("Mat_Lot_Siding", (0.70, 0.68, 0.63, 1.0), 0.85),
        _make_solid_material("Mat_Lot_RoofBrown", (0.16, 0.07, 0.03, 1.0), 0.92),
        _make_solid_material("Mat_Lot_RoofMetal", (0.62, 0.60, 0.56, 1.0), 0.85, metallic=0.1),
        _make_solid_material("Mat_Lot_Gravel", (0.32, 0.30, 0.26, 1.0), 1.0),
        _make_solid_material("Mat_Lot_Glass", (0.015, 0.025, 0.04, 1.0), 0.35, metallic=0.0),
        _make_solid_material("Mat_Lot_DoorWhite", (0.85, 0.85, 0.83, 1.0), 0.55),
        _make_solid_material("Mat_Lot_Black", (0.02, 0.02, 0.02, 1.0), 0.6),
        _make_solid_material("Mat_Lot_Red", (0.35, 0.03, 0.02, 1.0), 0.4, metallic=0.2),
        _make_solid_material("Mat_Lot_Brick", (0.10, 0.03, 0.022, 1.0), 0.9),
        _make_solid_material("Mat_Lot_Soil", (0.08, 0.05, 0.03, 1.0), 1.0),
    ]
    materials = base_materials + lot_mats
    M_SIDING, M_RBROWN, M_RMETAL, M_GRAVEL, M_GLASS, M_WHITE, M_BLACK, M_RED, M_BRICK, M_SOIL = range(7, 17)
    _make_solid_material("Mat_Lot_Dirt", (0.14, 0.12, 0.08, 1.0), 1.0)
    materials.append(bpy.data.materials["Mat_Lot_Dirt"])
    M_DIRT = len(materials) - 1
    # R30 #5: pale gravel reusing the existing Mat_Downtown_Gravel datablock
    # (0.72,0.68,0.60; _make_solid_material is get-or-create by name, so this
    # is the same material the downtown stage uses, not a new colour).
    materials.append(_make_solid_material("Mat_Downtown_Gravel", (0.72, 0.68, 0.60, 1.0), 0.95))
    M_PALE = len(materials) - 1
    materials.append(_make_solid_material("Mat_Lot_GravelPale", (0.16, 0.145, 0.115, 1.0), 1.0))  # MODEL-LOOP AF-414: warm pale gravel tint (was bright white runway; 0.30 linear still washed out in r1 prove sun, settled 0.16)
    M_GRAVELPALE = len(materials) - 1

    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]

    for obj in list(bpy.data.objects):
        if obj.name.startswith("LotTlSouth_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    detail = MeshBuffer()
    shrub_pts: list[tuple[float, float, float]] = []

    def _box_rot(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _box(cx, cy, sx, sy, sz, atlas, tile, mat_idx, base_off=-0.05):
        _add_box(detail, cx, cy, sampler.sample(cx, cy) + base_off, sx, sy, sz, atlas, tile, mat_idx)

    def _beam(p1, p2, thick, atlas, tile, mat_idx):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, math.hypot(dx, dy), thick, thick, atlas, tile, mat_idx)
        _append_transformed(
            detail, tmp,
            ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2 - thick / 2),
            math.atan2(dy, dx),
        )

    def _rp(cx, cy, ang, lx, ly):
        ca, sa = math.cos(ang), math.sin(ang)
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    def _gable(cx, cy, cz_eave, sx, sy, ridge_h, rot_z, mat_idx, gable_mat_idx=None):
        tmp = MeshBuffer()
        _rtile = "roof_metal" if mat_idx == M_RMETAL else "roof_shingle"  # MODEL-LOOP AF-414: metal mat is atlas-driven; shingle UVs made light roofs slate-dark
        _add_gable_roof(tmp, 0.0, 0.0, 0.0, sx, sy, ridge_h, "trim_arch", _rtile, mat_idx,
                        M_SIDING if gable_mat_idx is None else gable_mat_idx, gable_tile_id="siding_white")
        _append_transformed(detail, tmp, (cx, cy, cz_eave), rot_z)

    def _win(cx, cy, cz, w, h, rot_z, axis="y", shutters=False, shutter_mat=None):
        sm = M_BLACK if shutter_mat is None else shutter_mat
        if axis == "y":
            _box_rot(cx, cy, cz, w, 0.14, h, rot_z, "trim_arch", "window_residential", M_GLASS)
            if shutters:
                for off in (-(w / 2 + 0.28), w / 2 + 0.28):
                    _box_rot(cx + math.cos(rot_z) * off, cy + math.sin(rot_z) * off, cz,
                             0.35, 0.1, h, rot_z, "trim_roads", "asphalt_plain", sm)
        else:
            _box_rot(cx, cy, cz, 0.14, w, h, rot_z, "trim_arch", "window_residential", M_GLASS)
            if shutters:
                for off in (-(w / 2 + 0.28), w / 2 + 0.28):
                    _box_rot(cx - math.sin(rot_z) * off, cy + math.cos(rot_z) * off, cz,
                             0.1, 0.35, h, rot_z, "trim_roads", "asphalt_plain", sm)

    def _drive_path(path_pts, width=4.2, first_w=None, mat_idx=None, flush_all=False):
        tl_prof = _turner_lindsey_profile(osm, sampler)
        _add_drive_ribbon(detail, path_pts, width, first_w, sampler, tl_prof,
                          M_GRAVEL if mat_idx is None else mat_idx, flush_all=flush_all)

    def _mailbox(mx, my, white_post=False, force=False):
        if not force and _near_pano(mx, my, 15.0):
            return  # R23 AF-063: A-house mailbox 4.7 m from tl688 pano (foreground)
        _box(mx, my, 0.12, 0.12, 1.05, "trim_arch", "siding_white" if white_post else "wood_deck",
             M_WHITE if white_post else 1)
        _box(mx, my, 0.58, 0.28, 0.30, "trim_roads", "asphalt_plain", M_BLACK, base_off=1.0)
        _box(mx + 0.35, my, 0.06, 0.22, 0.30, "trim_arch", "brick_red", 1, base_off=1.18)

    def _house(cx, cy, sx, sy, ang_deg, wall_tile, wall_mat, roof_mat, front_axis, front_sign,
               door_along, win_alongs, wall_h=3.1, ridge_axis="x", ridge_h=2.3,
               porch=False, shutter_mat=None, gable_mat=None, shrubs_at=()):
        ang = math.radians(ang_deg)
        if roof_mat == M_RBROWN and int(abs(cx * 3.7 + cy * 9.1)) % 10 < 3:
            roof_mat = M_RMETAL  # MODEL-LOOP: hashed light-grey roofs break uniform dark slate
        cz = _footprint_base_z(sampler, cx, cy, sx, sy, ang)
        _arch_cat = ("house_a", "house_b", "house_c")[int(abs(cx * 3.7 + cy * 9.1)) % 3] if ARCHETYPE_HOUSES else None
        if _arch_cat and not (abs(cx - 687.9) < 1.0 and abs(cy + 791.9) < 1.0) and _place_archetype(project_root, _arch_cat, cx, cy, cz, sx, sy, ang, col, max_h=9.0):
            # slice-11: archetype mass placed — keep porch + shrubs detail on its face, skip procedural body/door/windows
            if porch and front_axis == "y":
                _fly = front_sign * sy / 2
                _pcx, _pcy = _rp(cx, cy, ang, 0.0, _fly + front_sign * 1.0)
                _box_rot(_pcx, _pcy, cz + 0.02, sx * 0.92, 2.0, 0.16, ang, "trim_roads", "sidewalk_concrete", 0)
                _box_rot(_pcx, _pcy, cz + 2.6, sx * 0.96, 2.4, 0.12, ang, "trim_arch", "roof_metal" if roof_mat == M_RMETAL else "roof_shingle", roof_mat)
                for _clx in (-sx * 0.42, -sx * 0.14, sx * 0.14, sx * 0.42):
                    _qx, _qy = _rp(cx, cy, ang, _clx, _fly + front_sign * 1.85)
                    _box_rot(_qx, _qy, cz, 0.16, 0.16, 2.6, ang, "trim_arch", "siding_white", M_WHITE)
            elif porch:
                _flx = front_sign * sx / 2
                _pcx, _pcy = _rp(cx, cy, ang, _flx + front_sign * 1.0, 0.0)
                _box_rot(_pcx, _pcy, cz + 0.02, 2.0, sy * 0.92, 0.16, ang, "trim_roads", "sidewalk_concrete", 0)
                _box_rot(_pcx, _pcy, cz + 2.6, 2.4, sy * 0.96, 0.12, ang, "trim_arch", "roof_metal" if roof_mat == M_RMETAL else "roof_shingle", roof_mat)
                for _cly in (-sy * 0.42, -sy * 0.14, sy * 0.14, sy * 0.42):
                    _qx, _qy = _rp(cx, cy, ang, _flx + front_sign * 1.85, _cly)
                    _box_rot(_qx, _qy, cz, 0.16, 0.16, 2.6, ang, "trim_arch", "siding_white", M_WHITE)
            if front_axis == "y":
                _fly = front_sign * sy / 2
                for _slx in shrubs_at:
                    shrub_pts.append((*_rp(cx, cy, ang, _slx, _fly + front_sign * 1.1), 0.85))
            else:
                _flx = front_sign * sx / 2
                for _sly in shrubs_at:
                    shrub_pts.append((*_rp(cx, cy, ang, _flx + front_sign * 1.1, _sly), 0.85))
            return cz
        _box_rot(cx, cy, cz, sx, sy, wall_h, ang, "trim_arch", wall_tile, wall_mat)
        if ridge_axis == "x":
            _gable(cx, cy, cz + wall_h, sx + 0.8, sy + 0.8, ridge_h, ang, roof_mat, gable_mat_idx=gable_mat)
        else:
            _gable(cx, cy, cz + wall_h, sy + 0.8, sx + 0.8, ridge_h, ang + math.pi / 2, roof_mat, gable_mat_idx=gable_mat)
        if front_axis == "y":
            fly = front_sign * sy / 2
            if door_along is not None:
                fx, fy = _rp(cx, cy, ang, door_along, fly + front_sign * 0.07)
                _box_rot(fx, fy, cz + 0.05, 1.05, 0.14, 2.15, ang, "trim_roads", "asphalt_plain", M_BLACK)
            for wlx in win_alongs:
                fx, fy = _rp(cx, cy, ang, wlx, fly + front_sign * 0.07)
                _win(fx, fy, cz + 1.1, 1.25, 1.4, ang, axis="y", shutters=True, shutter_mat=shutter_mat)
            if porch:
                pcx, pcy = _rp(cx, cy, ang, 0.0, fly + front_sign * 1.0)
                _box_rot(pcx, pcy, cz + 0.02, sx * 0.92, 2.0, 0.16, ang, "trim_roads", "sidewalk_concrete", 0)
                _box_rot(pcx, pcy, cz + 2.6, sx * 0.96, 2.4, 0.12, ang, "trim_arch", "roof_metal" if roof_mat == M_RMETAL else "roof_shingle", roof_mat)
                for clx in (-sx * 0.42, -sx * 0.14, sx * 0.14, sx * 0.42):
                    qx, qy = _rp(cx, cy, ang, clx, fly + front_sign * 1.85)
                    _box_rot(qx, qy, cz, 0.16, 0.16, 2.6, ang, "trim_arch", "siding_white", M_WHITE)
            for slx in shrubs_at:
                shrub_pts.append((*_rp(cx, cy, ang, slx, fly + front_sign * 1.1), 0.85))
        else:  # front_axis x: face at lx = front_sign*sx/2, along = ly
            flx = front_sign * sx / 2
            if door_along is not None:
                fx, fy = _rp(cx, cy, ang, flx + front_sign * 0.07, door_along)
                _box_rot(fx, fy, cz + 0.05, 0.14, 1.05, 2.15, ang, "trim_roads", "asphalt_plain", M_BLACK)
            for wly in win_alongs:
                fx, fy = _rp(cx, cy, ang, flx + front_sign * 0.07, wly)
                _win(fx, fy, cz + 1.1, 1.25, 1.4, ang, axis="x", shutters=True, shutter_mat=shutter_mat)
            if porch:
                pcx, pcy = _rp(cx, cy, ang, flx + front_sign * 1.0, 0.0)
                _box_rot(pcx, pcy, cz + 0.02, 2.0, sy * 0.92, 0.16, ang, "trim_roads", "sidewalk_concrete", 0)
                _box_rot(pcx, pcy, cz + 2.6, 2.4, sy * 0.96, 0.12, ang, "trim_arch", "roof_metal" if roof_mat == M_RMETAL else "roof_shingle", roof_mat)
                for cly in (-sy * 0.42, -sy * 0.14, sy * 0.14, sy * 0.42):
                    qx, qy = _rp(cx, cy, ang, flx + front_sign * 1.85, cly)
                    _box_rot(qx, qy, cz, 0.16, 0.16, 2.6, ang, "trim_arch", "siding_white", M_WHITE)
            for sly in shrubs_at:
                shrub_pts.append((*_rp(cx, cy, ang, flx + front_sign * 1.1, sly), 0.85))
        return cz

    # --- A (687.9, -791.9) north white house with central front gable ---
    _house(687.9, -791.9, 17.9, 14.2, -12.0, "siding_white", M_SIDING, M_RMETAL, "y", -1,
           None, (-6.5, 6.5), wall_h=3.2, shrubs_at=(-6.0, -3.0, 0.5, 3.0, 6.0), shutter_mat=M_RED,
           porch=True)
    _acx, _acy = _rp(687.9, -791.9, math.radians(-12.0), 0.0, -8.0)
    _az = _footprint_base_z(sampler, _acx, _acy, 4.5, 1.8, math.radians(-12.0))
    _box_rot(_acx, _acy, _az, 4.5, 1.8, 3.2, math.radians(-12.0),
             "trim_arch", "siding_white", M_SIDING)
    _gable(_acx, _acy, _az + 3.2, 2.6, 5.3, 1.3,
           math.radians(-12.0) + math.pi / 2, M_RMETAL)
    _awx, _awy = _rp(687.9, -791.9, math.radians(-12.0), 0.0, -8.97)
    _box_rot(_awx, _awy, _az + 2.3, 1.1, 0.12, 1.3, math.radians(-12.0),
             "trim_arch", "window_residential", M_GLASS)
    _adx, _ady = _rp(687.9, -791.9, math.radians(-12.0), 0.0, -8.97)
    _box_rot(_adx, _ady, _az + 0.05, 1.05, 0.14, 2.15, math.radians(-12.0),
             "trim_roads", "asphalt_plain", M_BLACK)
    _stx, _sty = _rp(687.9, -791.9, math.radians(-12.0), 0.0, -9.45)
    _box_rot(_stx, _sty, _az - 0.02, 1.7, 1.0, 0.3, math.radians(-12.0),
             "trim_roads", "sidewalk_concrete", 0)
    _drive_path([(687.6, -831.5), (688.0, -810.0), (688.0, -800.0)], width=1.8, first_w=1.8, mat_idx=M_GRAVELPALE, flush_all=True)  # AF-051/R30 #5/R31 #6 + MODEL-LOOP AF-414: flush 1.8 m pale gravel hugging grade (was 0.26 m proud slab with 0.25-0.40 m skirt walls reading as a raised ramp)
    # AF-112: SV yaw90 left-foreground mailbox ~10 m NW of the tl688 pano
    # (python: road_dist 5.3 m verge, pano_dist 10.4 m; deliberate SV
    # foreground, force past the R23 keep-out that suppressed the old one).
    _mailbox(676.5, -827.6, white_post=True, force=True)
    # AF-112/113: SV foreground poles (deliberate, exempt from keep-out):
    # pair 22-25 m WNW (668/665,-820/-819, road_dist 9.9 m) + single pole
    # 12 m N (yaw90 left edge / yaw270 right edge in SV).
    def _pole688(_pxp, _pyp):
        _pgz688 = sampler.sample(_pxp, _pyp) - 0.1
        _box_rot(_pxp, _pyp, _pgz688, 0.32, 0.32, 9.5, 0.0, "trim_arch", "wood_deck", 1)
        _box_rot(_pxp, _pyp, _pgz688 + 8.9, 0.14, 2.4, 0.15, 0.0, "trim_arch", "wood_deck", 1)
        return (_pxp, _pyp, _pgz688 + 8.9)
    _pole688(668.0, -820.0)
    _pole688(665.0, -819.0)
    # R24: was (684.3,-822.5) = 12.0 m due N of the pano (bearing 0) — a
    # full-height shaft dead-centre in yaw0. Moved to (673,-828), 13.0 m
    # WNW (bearing -60.1 deg).
    # R28 #16: (673,-828) still cropped its top in yaw270 (13 m, top angle
    # ~36deg > lens18 vertical half ~32deg). Moved to (671,-817): 22.0 m
    # at bearing -37.2deg (python) — yaw0 left-of-centre in-frame, top
    # angle ~23deg not cropped, on the same north-verge pole line as the
    # (668/665) pair (road_dist 14.6 m). NOTE: brief said "684+13 NE" —
    # a +13 east pole (bearing +36deg) would sit right-of-centre in yaw0
    # and out of frame in yaw270; the west bearing satisfies both stated
    # view goals, so the sign was flipped (boss to confirm).
    # R30 #6: outward to 30.0 m at bearing -40deg (665,-811.5) — top no
    # longer cropped. NOTE: brief said "~30 m NE", but a NE pole
    # (703.5,-811.5, bearing +40) is rel 130deg in yaw270 = out of frame
    # (python-checked); NW at -40deg is the bearing that shows at
    # yaw270 right-distance per the brief's stated goal. Flip if NE was
    # intended literally. No wire: span to the (665,-819) pair pole is
    # ~8 m along the crossarm axis (collinear, degenerate).
    _pole688(665.0, -811.5)
    # R28 #9 (AF-248): SV yaw180 pole pair left foreground with wires —
    # both absent. Pair SSE of the pano at 24-28 m on the TL south side:
    # (700,-854) bearing 137deg/dist27 (yaw180 left edge), (686,-859)
    # bearing 169deg/dist26 (yaw180 left-of-centre); road_dist to TL
    # way 7774667 ~14/23 m (south verge/field edge along the ESE curve).
    _sp_a = _pole688(700.0, -854.0)
    _sp_b = _pole688(686.0, -859.0)
    for _woy in (-0.95, 0.95):  # sagging wires between the pair (TL pattern)
        _wa = (_sp_a[0], _sp_a[1] + _woy, _sp_a[2])
        _wb = (_sp_b[0], _sp_b[1] + _woy, _sp_b[2])
        _wm = ((_wa[0] + _wb[0]) / 2, (_wa[1] + _wb[1]) / 2,
               (_wa[2] + _wb[2]) / 2 - 0.7)
        _beam(_wa, _wm, 0.04, "trim_roads", "asphalt_plain", M_BLACK)
        _beam(_wm, _wb, 0.04, "trim_roads", "asphalt_plain", M_BLACK)

    # --- B shed behind A (693.8, -766.8): simple box, big south door ---
    _house(693.8, -766.8, 9.9, 8.0, 78.0, "siding_white", M_SIDING, M_RMETAL, "y", -1,
           0.0, (), wall_h=2.6, ridge_h=1.8, gable_mat=M_SIDING)
    _drive_path([(688.0, -800.0), (692.0, -785.0), (694.0, -775.0)], width=1.8, mat_idx=M_PALE)  # R31 #6: widest dark ribbon at the 688 frontage (GLB LotTlSouth_Details prim10 Mat_Lot_Dirt, 3.6 m faces at (688,-799..-791)) -> 1.8 m pale gravel, same as A-house

    # --- C (587.2, -761.7) north brick hall: front = local +y (SSW, road side) ---
    _house(587.2, -761.7, 30.3, 15.6, 163.0, "brick_red", M_BRICK, M_RMETAL, "y", +1,
           0.0, (-10.0, -5.0, 5.0, 10.0), wall_h=3.6, ridge_h=2.6, gable_mat=M_BRICK,
           shrubs_at=(-8.0, 8.0))
    _drive_path([(587.8, -799.5), (588.0, -780.0), (587.0, -770.0)], width=3.8, first_w=7.0, mat_idx=M_DIRT)
    _mailbox(590.0, -801.0)

    # --- D shed (538.7, -830.2) + E house behind it sharing the entrance ---
    _house(538.7, -830.2, 8.4, 4.0, 82.0, "siding_gray", 1, M_RMETAL, "y", -1,
           0.0, (), wall_h=2.4, ridge_h=1.6)
    _house(534.1, -818.2, 21.2, 15.0, 78.0, "siding_white", M_SIDING, M_RBROWN, "x", +1,
           0.0, (-4.5, 4.5), wall_h=3.2, porch=True, shrubs_at=(-4.5, 4.5))
    _drive_path([(537.5, -793.8), (540.0, -810.0), (541.0, -825.0), (541.0, -832.0)],
                width=3.8, first_w=7.0, mat_idx=0)
    _mailbox(535.4, -792.2, white_post=True)

    # --- F (518.0, -836.4) south house: front = local -x (north end) ---
    _house(518.0, -836.4, 15.6, 8.0, -100.0, "siding_white", M_SIDING, M_RBROWN, "x", -1,
           0.0, (-2.0, 3.0), shrubs_at=(-2.0, 2.0))
    _drive_path([(516.9, -787.3), (518.0, -810.0), (518.0, -830.0)], width=3.6, first_w=6.5, mat_idx=M_DIRT)
    _mailbox(514.8, -785.7)

    # --- G (460.6, -830.5) south house: front = local -x (north end) ---
    _house(460.6, -830.5, 15.2, 11.3, -96.0, "siding_white", M_SIDING, M_RBROWN, "x", -1,
           0.0, (-3.0, 3.0), shrubs_at=(-3.0, 3.0))
    _drive_path([(459.5, -769.5), (461.0, -800.0), (461.0, -825.0)], width=3.8, first_w=7.0, mat_idx=M_DIRT)
    _mailbox(458.0, -770.0)

    # R23 AF-076/077: south-side wire fence removed entirely (evidence shows
    # none along this stretch; the post-and-rail fence crossed tl688
    # yaw180/270). R23 AF-077/084: the two invented brick-red outbuilding
    # boxes NW of the 688 house (formerly at (642,-772)/(658,-758), no OSM
    # footprint) removed - they read as the red barn at tl688 yaw270 right
    # and as brick slabs either side of the A house at yaw0.

    mesh_buffer_to_object("LotTlSouth_Details", detail, materials, col)

    # --- Foundation shrubs (spheres) ---
    shrub_mat = _make_solid_material("Mat_Lot_Shrub", (0.05, 0.12, 0.04, 1.0), 0.95)
    for si, (shx, shy, sr) in enumerate(shrub_pts):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=7, radius=sr,
            location=(shx, shy, sampler.sample(shx, shy) + sr * 0.55),
        )
        sobj = bpy.context.active_object
        sobj.name = f"LotTlSouth_Shrub_{si}"
        sobj.scale = (1.0, 1.0, 0.72)
        sobj.data.materials.append(shrub_mat)
        for c in list(sobj.users_collection):
            c.objects.unlink(sobj)
        col.objects.link(sobj)

    # --- Trees at satellite/pano canopy positions (approx, woods lots) ---
    tree_jobs = [
        ("gothic_oak", 660.0, -814.0, 0.7, (2.0, 2.0, 2.0)),
        ("gothic_oak", 714.0, -794.0, 2.9, (1.7, 1.7, 1.7)),
        # AF-096: spike pines (dark_cypress/PineTree_1, z-scale ~4) behind
        # the 688 house swapped to leafy oaks at the same spots.
        ("gothic_oak", 665.0, -772.0, 0.4, (2.0, 2.0, 2.3)),
        ("common_2", 676.0, -760.0, 1.8, (1.9, 1.9, 2.2)),
        ("gothic_oak", 689.0, -756.0, 2.7, (2.1, 2.1, 2.4)),
        ("common_2", 701.0, -761.0, 0.9, (2.0, 2.0, 2.3)),
        ("gothic_oak", 713.0, -757.0, 2.2, (1.9, 1.9, 2.2)),
        ("common_2", 656.0, -766.0, 2.4, (1.9, 1.9, 2.2)),
        ("gothic_oak", 722.0, -764.0, 1.2, (2.0, 2.0, 2.3)),
        # AF-112/113: NE treeline row 60-120 m + 2 large east-field oaks
        # (python-verified >8 m from roads, >10 m from buildings).
        ("gothic_oak", 741.0, -777.0, 0.5, (2.1, 2.1, 2.3)),
        ("common_2", 772.0, -762.0, 1.9, (2.0, 2.0, 2.2)),
        ("gothic_oak", 803.0, -750.0, 3.1, (2.3, 2.3, 2.5)),
        ("common_2", 834.0, -739.0, 2.2, (2.0, 2.0, 2.2)),
        ("gothic_oak", 745.0, -872.0, 1.2, (2.2, 2.2, 2.4)),
        ("gothic_oak", 822.0, -880.0, 2.6, (2.2, 2.2, 2.4)),
        # R28 #9 (AF-248): SE treeline row 60-110 m SE of the pano
        # (python: dist/bearing from (684.3,-834.5) 71.6m/138deg,
        # 94.2m/129deg, 103m/131deg; TL road_dist >20 m) — yaw180
        # left-of-frame treeline behind the new south pole pair.
        ("gothic_oak", 732.0, -888.0, 1.4, (2.3, 2.3, 2.5)),
        ("common_2", 752.0, -900.0, 2.6, (2.5, 2.5, 2.6)),
        ("gothic_oak", 762.0, -902.0, 0.3, (2.1, 2.1, 2.3)),
        ("gothic_oak", 672.0, -748.0, 0.8, (2.2, 2.2, 2.6)),
        ("gothic_oak", 696.0, -746.0, 2.1, (2.0, 2.0, 2.4)),
        ("gothic_oak", 565.0, -750.0, 4.2, (2.4, 2.4, 2.4)),
        ("gothic_oak", 610.0, -755.0, 1.9, (2.2, 2.2, 2.2)),
        ("gothic_oak", 600.0, -780.0, 5.3, (2.0, 2.0, 2.0)),
        ("gothic_oak", 530.0, -845.0, 2.6, (2.2, 2.2, 2.2)),
        ("gothic_oak", 520.0, -805.0, 3.8, (2.0, 2.0, 2.0)),
        ("gothic_oak", 505.0, -850.0, 0.9, (2.2, 2.2, 2.0)),
        ("gothic_oak", 450.0, -845.0, 2.2, (2.4, 2.4, 2.4)),
        ("gothic_oak", 475.0, -820.0, 4.7, (2.0, 2.0, 2.0)),
        ("dark_cypress", 370.0, -700.0, 1.1, (1.6, 1.6, 2.4)),
    ]
    # Linked duplicates sharing prototype mesh data (GLB dedups shared
    # meshes; merged copies repeated prototype verts per tree).
    placed_trees = 0
    for proto_name, tx, ty, rot_z, tscale in tree_jobs:
        if _road_edge_dist(osm, tx, ty) < 8.0:  # slice-7 road guard
            continue
        t_obj = bpy.data.objects.get(proto_name)
        if t_obj is None or t_obj.type != "MESH":
            continue
        placed_trees += 1
        dup = t_obj.copy()
        dup.name = f"LotTlSouth_Tree_{proto_name}_{placed_trees}"
        col.objects.link(dup)
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        dup.hide_viewport = False
        dup.hide_render = False

    return {
        "tlsouth_detail_faces": len(detail.faces),
        "tlsouth_trees": placed_trees,
        "tlsouth_shrubs": len(shrub_pts),
        "tlsouth_houses": 7,
        "fence_posts": 0,  # R23 AF-076: wire fence removed
    }

def build_stage_tl_remaining(project_root: Path) -> dict[str, int]:
    """Remaining Turner Lindsey frontage: Lee St stretch (chainage 0-465),
    mid-road houses (788, 1228), and the north settlement (3021-3900).

    Recon: Street View panos VCqyug_pQ4rVYErmC5YfHQ (LeeW), AgF25Sz52cPEwk-xbB9LcA
    (LeeE), 7IUqW4KX8wrZZbWwX64pKw (mid), YHnZxlVt8fY629CnF4808Q and
    xJkJRLcRBUiW_ONmTZp4QQ (north) plus satellite drive traces. Highlights:
    brick ranch + open carport at (779, -884) with visible vehicle; white
    two-story farmhouse at (875, -927); white ranch + porch at (1076, -806);
    big 40 m complex at (-42, -539) with twin front gables; narrow mobile
    homes at (19, 861) and (-12, 1641). Drive entrances are centerline-
    projected to just outside the shoulder; all footprints are excluded from
    Tier 1 massing and entered in the detail pass. Idempotent via LotTlRem_*.
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    lot_mats = [
        _make_solid_material("Mat_Lot_Siding", (0.70, 0.68, 0.63, 1.0), 0.85),
        _make_solid_material("Mat_Lot_RoofBrown", (0.16, 0.07, 0.03, 1.0), 0.92),
        _make_solid_material("Mat_Lot_RoofMetal", (0.62, 0.60, 0.56, 1.0), 0.85, metallic=0.1),
        _make_solid_material("Mat_Lot_Gravel", (0.32, 0.30, 0.26, 1.0), 1.0),
        _make_solid_material("Mat_Lot_Glass", (0.015, 0.025, 0.04, 1.0), 0.35, metallic=0.0),
        _make_solid_material("Mat_Lot_DoorWhite", (0.85, 0.85, 0.83, 1.0), 0.55),
        _make_solid_material("Mat_Lot_Black", (0.02, 0.02, 0.02, 1.0), 0.6),
        _make_solid_material("Mat_Lot_Red", (0.35, 0.03, 0.02, 1.0), 0.4, metallic=0.2),
        _make_solid_material("Mat_Lot_Brick", (0.10, 0.03, 0.022, 1.0), 0.9),
        _make_solid_material("Mat_Lot_Soil", (0.08, 0.05, 0.03, 1.0), 1.0),
    ]
    materials = base_materials + lot_mats
    M_SIDING, M_RBROWN, M_RMETAL, M_GRAVEL, M_GLASS, M_WHITE, M_BLACK, M_RED, M_BRICK, M_SOIL = range(7, 17)

    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]

    for obj in list(bpy.data.objects):
        if obj.name.startswith("LotTlRem_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    detail = MeshBuffer()
    shrub_pts: list[tuple[float, float, float]] = []

    def _box_rot(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _box(cx, cy, sx, sy, sz, atlas, tile, mat_idx, base_off=-0.05):
        _add_box(detail, cx, cy, sampler.sample(cx, cy) + base_off, sx, sy, sz, atlas, tile, mat_idx)

    def _beam(p1, p2, thick, atlas, tile, mat_idx):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, math.hypot(dx, dy), thick, thick, atlas, tile, mat_idx)
        _append_transformed(
            detail, tmp,
            ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2 - thick / 2),
            math.atan2(dy, dx),
        )

    def _rp(cx, cy, ang, lx, ly):
        ca, sa = math.cos(ang), math.sin(ang)
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    def _gable(cx, cy, cz_eave, sx, sy, ridge_h, rot_z, mat_idx, gable_mat_idx=None):
        tmp = MeshBuffer()
        _rtile = "roof_metal" if mat_idx == M_RMETAL else "roof_shingle"  # MODEL-LOOP AF-414: metal mat is atlas-driven; shingle UVs made light roofs slate-dark
        _add_gable_roof(tmp, 0.0, 0.0, 0.0, sx, sy, ridge_h, "trim_arch", _rtile, mat_idx,
                        M_SIDING if gable_mat_idx is None else gable_mat_idx, gable_tile_id="siding_white")
        _append_transformed(detail, tmp, (cx, cy, cz_eave), rot_z)

    def _win(cx, cy, cz, w, h, rot_z, axis="y", shutters=False, shutter_mat=None):
        sm = M_BLACK if shutter_mat is None else shutter_mat
        if axis == "y":
            _box_rot(cx, cy, cz, w, 0.14, h, rot_z, "trim_arch", "window_residential", M_GLASS)
            if shutters:
                for off in (-(w / 2 + 0.28), w / 2 + 0.28):
                    _box_rot(cx + math.cos(rot_z) * off, cy + math.sin(rot_z) * off, cz,
                             0.35, 0.1, h, rot_z, "trim_roads", "asphalt_plain", sm)
        else:
            _box_rot(cx, cy, cz, 0.14, w, h, rot_z, "trim_arch", "window_residential", M_GLASS)
            if shutters:
                for off in (-(w / 2 + 0.28), w / 2 + 0.28):
                    _box_rot(cx - math.sin(rot_z) * off, cy + math.cos(rot_z) * off, cz,
                             0.1, 0.35, h, rot_z, "trim_roads", "asphalt_plain", sm)

    def _drive_path(path_pts, width=4.2, first_w=None, mat_idx=None, flush_all=False):
        tl_prof = _turner_lindsey_profile(osm, sampler)
        _add_drive_ribbon(detail, path_pts, width, first_w, sampler, tl_prof,
                          M_GRAVEL if mat_idx is None else mat_idx, flush_all=flush_all)

    def _mailbox(mx, my, white_post=False):
        if _near_pano(mx, my, 15.0):
            return  # R23: pano keep-out (none of this stage's mailboxes trigger)
        _box(mx, my, 0.12, 0.12, 1.05, "trim_arch", "siding_white" if white_post else "wood_deck",
             M_WHITE if white_post else 1)
        _box(mx, my, 0.58, 0.28, 0.30, "trim_roads", "asphalt_plain", M_BLACK, base_off=1.0)
        _box(mx + 0.35, my, 0.06, 0.22, 0.30, "trim_arch", "brick_red", 1, base_off=1.18)

    def _house(cx, cy, sx, sy, ang_deg, wall_tile, wall_mat, roof_mat, front_axis, front_sign,
               door_along, win_alongs, wall_h=3.1, ridge_axis="x", ridge_h=2.3,
               porch=False, shutter_mat=None, gable_mat=None, shrubs_at=()):
        ang = math.radians(ang_deg)
        if roof_mat == M_RBROWN and int(abs(cx * 3.7 + cy * 9.1)) % 10 < 3:
            roof_mat = M_RMETAL  # MODEL-LOOP: hashed light-grey roofs break uniform dark slate
        cz = _footprint_base_z(sampler, cx, cy, sx, sy, ang)
        _arch_cat = ("house_a", "house_b", "house_c")[int(abs(cx * 3.7 + cy * 9.1)) % 3] if ARCHETYPE_HOUSES else None
        if _arch_cat and not (abs(cx - 687.9) < 1.0 and abs(cy + 791.9) < 1.0) and _place_archetype(project_root, _arch_cat, cx, cy, cz, sx, sy, ang, col, max_h=9.0):
            # slice-11: archetype mass placed — keep porch + shrubs detail on its face, skip procedural body/door/windows
            if porch and front_axis == "y":
                _fly = front_sign * sy / 2
                _pcx, _pcy = _rp(cx, cy, ang, 0.0, _fly + front_sign * 1.0)
                _box_rot(_pcx, _pcy, cz + 0.02, sx * 0.92, 2.0, 0.16, ang, "trim_roads", "sidewalk_concrete", 0)
                _box_rot(_pcx, _pcy, cz + 2.6, sx * 0.96, 2.4, 0.12, ang, "trim_arch", "roof_metal" if roof_mat == M_RMETAL else "roof_shingle", roof_mat)
                for _clx in (-sx * 0.42, -sx * 0.14, sx * 0.14, sx * 0.42):
                    _qx, _qy = _rp(cx, cy, ang, _clx, _fly + front_sign * 1.85)
                    _box_rot(_qx, _qy, cz, 0.16, 0.16, 2.6, ang, "trim_arch", "siding_white", M_WHITE)
            elif porch:
                _flx = front_sign * sx / 2
                _pcx, _pcy = _rp(cx, cy, ang, _flx + front_sign * 1.0, 0.0)
                _box_rot(_pcx, _pcy, cz + 0.02, 2.0, sy * 0.92, 0.16, ang, "trim_roads", "sidewalk_concrete", 0)
                _box_rot(_pcx, _pcy, cz + 2.6, 2.4, sy * 0.96, 0.12, ang, "trim_arch", "roof_metal" if roof_mat == M_RMETAL else "roof_shingle", roof_mat)
                for _cly in (-sy * 0.42, -sy * 0.14, sy * 0.14, sy * 0.42):
                    _qx, _qy = _rp(cx, cy, ang, _flx + front_sign * 1.85, _cly)
                    _box_rot(_qx, _qy, cz, 0.16, 0.16, 2.6, ang, "trim_arch", "siding_white", M_WHITE)
            if front_axis == "y":
                _fly = front_sign * sy / 2
                for _slx in shrubs_at:
                    shrub_pts.append((*_rp(cx, cy, ang, _slx, _fly + front_sign * 1.1), 0.85))
            else:
                _flx = front_sign * sx / 2
                for _sly in shrubs_at:
                    shrub_pts.append((*_rp(cx, cy, ang, _flx + front_sign * 1.1, _sly), 0.85))
            return cz
        _box_rot(cx, cy, cz, sx, sy, wall_h, ang, "trim_arch", wall_tile, wall_mat)
        if ridge_axis == "x":
            _gable(cx, cy, cz + wall_h, sx + 0.8, sy + 0.8, ridge_h, ang, roof_mat, gable_mat_idx=gable_mat)
        else:
            _gable(cx, cy, cz + wall_h, sy + 0.8, sx + 0.8, ridge_h, ang + math.pi / 2, roof_mat, gable_mat_idx=gable_mat)
        if front_axis == "y":
            fly = front_sign * sy / 2
            if door_along is not None:
                fx, fy = _rp(cx, cy, ang, door_along, fly + front_sign * 0.07)
                _box_rot(fx, fy, cz + 0.05, 1.05, 0.14, 2.15, ang, "trim_roads", "asphalt_plain", M_BLACK)
            for wlx in win_alongs:
                fx, fy = _rp(cx, cy, ang, wlx, fly + front_sign * 0.07)
                _win(fx, fy, cz + 1.1, 1.25, 1.4, ang, axis="y", shutters=True, shutter_mat=shutter_mat)
            if porch:
                pcx, pcy = _rp(cx, cy, ang, 0.0, fly + front_sign * 1.0)
                _box_rot(pcx, pcy, cz + 0.02, sx * 0.92, 2.0, 0.16, ang, "trim_roads", "sidewalk_concrete", 0)
                _box_rot(pcx, pcy, cz + 2.6, sx * 0.96, 2.4, 0.12, ang, "trim_arch", "roof_metal" if roof_mat == M_RMETAL else "roof_shingle", roof_mat)
                for clx in (-sx * 0.42, -sx * 0.14, sx * 0.14, sx * 0.42):
                    qx, qy = _rp(cx, cy, ang, clx, fly + front_sign * 1.85)
                    _box_rot(qx, qy, cz, 0.16, 0.16, 2.6, ang, "trim_arch", "siding_white", M_WHITE)
            for slx in shrubs_at:
                shrub_pts.append((*_rp(cx, cy, ang, slx, fly + front_sign * 1.1), 0.85))
        else:  # front_axis x: face at lx = front_sign*sx/2, along = ly
            flx = front_sign * sx / 2
            if door_along is not None:
                fx, fy = _rp(cx, cy, ang, flx + front_sign * 0.07, door_along)
                _box_rot(fx, fy, cz + 0.05, 0.14, 1.05, 2.15, ang, "trim_roads", "asphalt_plain", M_BLACK)
            for wly in win_alongs:
                fx, fy = _rp(cx, cy, ang, flx + front_sign * 0.07, wly)
                _win(fx, fy, cz + 1.1, 1.25, 1.4, ang, axis="x", shutters=True, shutter_mat=shutter_mat)
            if porch:
                pcx, pcy = _rp(cx, cy, ang, flx + front_sign * 1.0, 0.0)
                _box_rot(pcx, pcy, cz + 0.02, 2.0, sy * 0.92, 0.16, ang, "trim_roads", "sidewalk_concrete", 0)
                _box_rot(pcx, pcy, cz + 2.6, 2.4, sy * 0.96, 0.12, ang, "trim_arch", "roof_metal" if roof_mat == M_RMETAL else "roof_shingle", roof_mat)
                for cly in (-sy * 0.42, -sy * 0.14, sy * 0.14, sy * 0.42):
                    qx, qy = _rp(cx, cy, ang, flx + front_sign * 1.85, cly)
                    _box_rot(qx, qy, cz, 0.16, 0.16, 2.6, ang, "trim_arch", "siding_white", M_WHITE)
            for sly in shrubs_at:
                shrub_pts.append((*_rp(cx, cy, ang, flx + front_sign * 1.1, sly), 0.85))
        return cz


    # --- Lee St terminus complex (1168.2, -937.0): long N-S block + south wing ---
    _house(1168.2, -937.0, 32.9, 16.5, 90.4, "siding_white", M_SIDING, M_RBROWN, "y", +1,
           0.0, (-8.0, 8.0), wall_h=3.2, shrubs_at=(-8.0, 8.0))
    _drive_path([(1114.8, -899.0), (1135.8, -917.6), (1160.3, -931.3)], width=3.8, first_w=7.0)
    _mailbox(1113.3, -899.0)

    # --- Terminus shed east (1184.1, -867.4) ---
    _house(1184.1, -867.4, 18.4, 9.1, 1.4, "siding_white", M_SIDING, M_RMETAL, "x", -1,
           0.0, (), wall_h=2.8, ridge_h=2.0, gable_mat=M_SIDING)
    _drive_path([(1114.5, -885.2), (1147.1, -880.0), (1178.2, -868.9)], width=3.6)

    # --- Lee-east white ranch (1076.1, -805.6): front south, porch (SV leeE_20) ---
    _house(1076.1, -805.6, 27.0, 20.4, 178.6, "siding_white", M_SIDING, M_RBROWN, "y", +1,
           0.0, (-8.0, 8.0), wall_h=3.2, porch=True, shrubs_at=(-8.0, 8.0))
    _drive_path([(1076.0, -853.9), (1079.0, -835.6), (1076.1, -817.3)], width=3.8, first_w=7.0)
    _mailbox(1073.5, -854.8)

    # --- Shed behind it (1063.1, -777.5): spur drive from the ranch drive ---
    _house(1063.1, -777.5, 15.6, 7.2, -90.6, "siding_gray", 1, M_RMETAL, "x", +1,
           0.0, (), wall_h=2.4, ridge_h=1.6)
    _drive_path([(1079.0, -835.6), (1066.0, -818.3), (1063.1, -782.6)], width=3.4)

    # --- Lee-east long ranch (1023.9, -809.9): front south, porch ---
    _house(1023.9, -809.9, 34.1, 16.8, -2.1, "siding_white", M_SIDING, M_RBROWN, "y", +1,
           -6.0, (-12.0, 0.0, 10.0), wall_h=3.2, porch=True, shrubs_at=(-10.0, 10.0))
    _drive_path([(1023.8, -853.8), (1026.8, -836.8), (1023.9, -819.8)], width=3.8, first_w=7.0)
    _mailbox(1021.3, -854.7)

    # --- White two-story farmhouse (874.9, -926.9): front north, upper window row ---
    _h874 = _house(874.9, -926.9, 35.4, 12.2, 178.9, "siding_white", M_SIDING, M_RBROWN, "y", -1,
                   0.0, (-12.0, -6.0, 6.0, 12.0), wall_h=5.8, ridge_h=2.6, shrubs_at=(-10.0, 10.0))
    for _wlx in (-12.0, -6.0, 6.0, 12.0):
        _fx, _fy = _rp(874.9, -926.9, math.radians(178.9), _wlx, -6.17)
        _win(_fx, _fy, _h874 + 3.6, 1.25, 1.4, math.radians(178.9), axis="y", shutters=True)
    _drive_path([(876.4, -860.8), (872.7, -890.0), (875.1, -919.3)], width=3.8, first_w=7.0)
    _mailbox(874.9, -859.3)

    # --- Barn/shed (808.9, -912.9) south, front north ---
    _house(808.9, -912.9, 13.3, 10.2, 179.9, "siding_gray", 1, M_RMETAL, "y", -1,
           0.0, (), wall_h=2.8, ridge_h=2.0)
    _drive_path([(810.1, -859.3), (806.6, -882.7), (809.0, -906.3)], width=3.6, first_w=6.5)

    # --- Small shed (807.5, -887.4), front north ---
    _house(807.5, -887.4, 10.5, 8.0, 87.7, "siding_white", M_SIDING, M_RMETAL, "x", +1,
           0.0, (), wall_h=2.4, ridge_h=1.6, gable_mat=M_SIDING)
    _drive_path([(808.1, -859.3), (807.6, -881.9)], width=3.4)

    # --- Brick ranch with carport (779.1, -884.1): front north, porch, west carport (SV leeW_215) ---
    # R23 AF-084: recoloured brick_red/M_BRICK -> siding_white/M_SIDING (it read
    # as the dark-red barn at tl688 yaw90 right; footprint/carport unchanged -
    # moving it east would collide with the (807.5,-887.4) shed cluster).
    _c779 = _house(779.1, -884.1, 25.0, 26.3, -93.8, "siding_white", M_SIDING, M_RMETAL, "x", -1,
                   0.0, (-8.0, 8.0), wall_h=3.2, ridge_axis="y", ridge_h=2.4, porch=True,
                   gable_mat=M_SIDING, shrubs_at=(-8.0, 8.0))
    _ccx, _ccy = _rp(779.1, -884.1, math.radians(-93.8), 0.0, -(26.3 / 2 + 2.6))
    _box_rot(_ccx, _ccy, _c779 + 0.02, 18.0, 5.2, 0.16, math.radians(-93.8), "trim_roads", "sidewalk_concrete", 0)
    _box_rot(_ccx, _ccy, _c779 + 2.55, 18.6, 5.6, 0.12, math.radians(-93.8), "trim_arch", "roof_shingle", M_RMETAL)
    for _clx in (-8.0, 8.0):
        _qx, _qy = _rp(779.1, -884.1, math.radians(-93.8), _clx, -(26.3 / 2 + 4.6))
        _box_rot(_qx, _qy, _c779, 0.16, 0.16, 2.55, math.radians(-93.8), "trim_arch", "siding_white", M_WHITE)
    _vcx, _vcy = _rp(779.1, -884.1, math.radians(-93.8), -3.0, -(26.3 / 2 + 2.6))
    # (parked sedan placed by build_stage_imported_assets)
    _drive_path([(780.7, -858.6), (780.0, -869.5)], width=4.2, first_w=6.0)
    _mailbox(779.2, -857.1)

    # --- Small house (753.9, -901.9), front north ---
    _house(753.9, -901.9, 10.2, 7.9, 179.4, "siding_white", M_SIDING, M_RBROWN, "y", -1,
           0.0, (-2.0, 2.0), wall_h=2.8, ridge_h=2.0, shrubs_at=(-2.0, 2.0))
    _drive_path([(758.3, -857.0), (753.4, -876.5), (754.4, -896.5)], width=3.6, first_w=6.5)
    _mailbox(756.8, -855.5)

    # --- Mid-road house (386.5, -667.2): front SW (satellite track from road bend) ---
    _house(386.5, -667.2, 15.8, 9.7, -104.3, "siding_white", M_SIDING, M_RBROWN, "x", +1,
           0.0, (-2.5, 2.5), wall_h=3.1, shrubs_at=(-2.5, 2.5))
    _drive_path([(367.8, -730.4), (379.1, -702.7), (384.7, -673.3)], width=3.8, first_w=7.0)
    _mailbox(366.8, -731.9)

    # --- Big complex (-42.2, -538.9): long E-W block, front south, two front gables ---
    _hbig = _house(-42.2, -538.9, 40.1, 17.4, -3.9, "siding_white", M_SIDING, M_RBROWN, "y", -1,
           0.0, (-14.0, -7.0, 7.0, 14.0), wall_h=3.4, ridge_h=2.6, shrubs_at=(-12.0, 12.0))
    for _glx in (-10.0, 10.0):
        _gx, _gy = _rp(-42.2, -538.9, math.radians(-3.9), _glx, -9.6)
        _box_rot(_gx, _gy, _hbig, 5.0, 2.0, 3.4, math.radians(-3.9),
                 "trim_arch", "siding_white", M_SIDING)
        _gable(_gx, _gy, _hbig + 3.4, 2.8, 5.8, 1.4,
               math.radians(-3.9) + math.pi / 2, M_RBROWN)
    _drive_path([(-55.0, -605.1), (-46.6, -577.6), (-44.1, -548.9)], width=4.2, first_w=7.0)
    _mailbox(-56.5, -606.6)

    # --- North settlement south group ---
    _house(51.8, 699.1, 27.5, 17.5, -99.6, "siding_white", M_SIDING, M_RBROWN, "y", -1,
           0.0, (-8.0, 8.0), wall_h=3.2, shrubs_at=(-8.0, 8.0))
    _drive_path([(-5.2, 710.2), (17.7, 702.7), (41.7, 701.1)], width=3.8, first_w=7.0)
    _mailbox(-6.7, 710.2)

    _house(47.5, 798.9, 19.7, 8.3, 60.2, "siding_white", M_SIDING, M_RBROWN, "y", +1,
           0.0, (-5.0, 5.0), wall_h=3.0, ridge_h=2.2, shrubs_at=(-5.0, 5.0))
    _drive_path([(0.5, 798.1), (21.2, 795.5), (41.9, 798.8)], width=3.6, first_w=6.5)
    _mailbox(-1.0, 798.1)

    _house(18.7, 861.3, 19.0, 5.8, 129.5, "siding_white", M_SIDING, M_RMETAL, "y", +1,
           -4.0, (0.0, 5.0), wall_h=2.6, ridge_h=1.8, gable_mat=M_SIDING)
    _drive_path([(-7.3, 855.1), (14.4, 860.3)], width=3.4)
    _mailbox(-8.8, 855.1)

    # --- North settlement middle group (1205 group) ---
    _house(-66.3, 1205.2, 13.3, 8.6, 168.8, "siding_white", M_SIDING, M_RBROWN, "x", -1,
           0.0, (-2.0, 2.0), wall_h=3.0, ridge_h=2.2, shrubs_at=(-2.0, 2.0))
    _drive_path([(-46.2, 1205.6), (-60.5, 1205.3)], width=3.6, first_w=6.5)
    _mailbox(-44.7, 1205.6)

    _house(-94.9, 1207.5, 9.7, 7.0, -112.3, "siding_white", M_SIDING, M_RMETAL, "x", -1,
           0.0, (), wall_h=2.4, ridge_h=1.6, gable_mat=M_SIDING)
    _drive_path([(-60.5, 1205.3), (-68.1, 1210.7), (-89.9, 1207.5)], width=3.2)

    _house(-67.4, 1237.6, 16.1, 10.7, 91.4, "siding_white", M_SIDING, M_RBROWN, "y", -1,
           0.0, (-4.0, 4.0), wall_h=3.1, shrubs_at=(-4.0, 4.0))
    _drive_path([(-46.8, 1238.6), (-60.6, 1237.9)], width=3.6, first_w=6.5)
    _mailbox(-45.3, 1238.6)

    # --- North settlement top group (1500s + terminus) ---
    _house(-77.7, 1513.7, 19.0, 12.0, 90.3, "siding_white", M_SIDING, M_RBROWN, "y", -1,
           0.0, (-6.0, 6.0), wall_h=3.1, shrubs_at=(-6.0, 6.0))
    _drive_path([(-53.8, 1514.5), (-70.2, 1513.9)], width=3.6, first_w=6.5)
    _mailbox(-52.3, 1514.5)

    _house(-87.1, 1537.8, 8.5, 8.2, 179.3, "siding_gray", 1, M_RMETAL, "x", -1,
           0.0, (), wall_h=2.4, ridge_h=1.6)
    _drive_path([(-54.1, 1537.9), (-67.8, 1540.9), (-81.5, 1537.8)], width=3.4)

    _house(-79.6, 1560.2, 7.2, 6.7, 118.0, "siding_gray", 1, M_RMETAL, "x", -1,
           0.0, (), wall_h=2.4, ridge_h=1.6)
    _drive_path([(-54.3, 1560.4), (-74.8, 1560.2)], width=3.4)

    _house(-34.6, 1612.3, 26.8, 15.4, 93.9, "siding_white", M_SIDING, M_RBROWN, "y", +1,
           0.0, (-8.0, 8.0), wall_h=3.2, shrubs_at=(-8.0, 8.0))
    _drive_path([(-44.6, 1586.1), (-37.9, 1603.7)], width=3.8, first_w=7.0)
    _mailbox(-46.1, 1586.1)

    _house(-12.5, 1640.9, 20.1, 7.9, 87.1, "siding_white", M_SIDING, M_RMETAL, "y", +1,
           -4.0, (2.0, 6.0), wall_h=2.6, ridge_h=1.8, gable_mat=M_SIDING)
    _drive_path([(-37.9, 1603.7), (-27.3, 1609.6), (-15.3, 1636.2)], width=3.4)


    mesh_buffer_to_object("LotTlRem_Details", detail, materials, col)

    # --- Foundation shrubs (spheres) ---
    shrub_mat = _make_solid_material("Mat_Lot_Shrub", (0.05, 0.12, 0.04, 1.0), 0.95)
    for si, (shx, shy, sr) in enumerate(shrub_pts):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=7, radius=sr,
            location=(shx, shy, sampler.sample(shx, shy) + sr * 0.55),
        )
        sobj = bpy.context.active_object
        sobj.name = f"LotTlRem_Shrub_{si}"
        sobj.scale = (1.0, 1.0, 0.72)
        sobj.data.materials.append(shrub_mat)
        for c in list(sobj.users_collection):
            c.objects.unlink(sobj)
        col.objects.link(sobj)

    # --- Trees at satellite/pano canopy positions (approx, woods lots) ---
    tree_jobs = [
        ("gothic_oak", 1155.0, -925.0, 0.7, (2.2, 2.2, 2.2)),
        ("gothic_oak", 1195.0, -885.0, 2.9, (2.0, 2.0, 2.0)),
        ("dark_cypress", 1095.0, -820.0, 1.4, (1.6, 1.6, 2.2)),
        ("gothic_oak", 1050.0, -790.0, 4.2, (2.2, 2.2, 2.2)),
        ("gothic_oak", 1010.0, -835.0, 1.9, (2.0, 2.0, 2.0)),
        ("gothic_oak", 860.0, -905.0, 5.3, (2.4, 2.4, 2.4)),
        ("gothic_oak", 825.0, -925.0, 2.6, (2.0, 2.0, 2.0)),
        ("gothic_oak", 820.0, -870.0, 3.8, (2.0, 2.0, 2.0)),
        ("gothic_oak", 765.0, -915.0, 0.9, (2.0, 2.0, 2.0)),
        ("gothic_oak", 740.0, -885.0, 2.2, (2.2, 2.2, 2.2)),
        ("gothic_oak", 405.0, -650.0, 4.7, (2.2, 2.2, 2.2)),
        ("dark_cypress", 370.0, -690.0, 1.1, (1.6, 1.6, 2.4)),
        ("gothic_oak", -15.0, -520.0, 2.4, (2.4, 2.4, 2.4)),
        ("gothic_oak", -70.0, -515.0, 4.1, (2.2, 2.2, 2.2)),
        ("dark_cypress", -60.0, -565.0, 1.7, (1.6, 1.6, 2.2)),
        ("gothic_oak", 65.0, 720.0, 0.5, (2.2, 2.2, 2.2)),
        ("gothic_oak", 35.0, 685.0, 2.8, (2.0, 2.0, 2.0)),
        ("dark_cypress", 60.0, 785.0, 1.2, (1.6, 1.6, 2.4)),
        ("gothic_oak", 30.0, 875.0, 3.9, (2.0, 2.0, 2.0)),
        ("gothic_oak", -55.0, 1225.0, 4.4, (2.2, 2.2, 2.2)),
        ("dark_cypress", -85.0, 1250.0, 1.5, (1.6, 1.6, 2.2)),
        ("gothic_oak", -90.0, 1525.0, 2.1, (2.0, 2.0, 2.0)),
        ("gothic_oak", -60.0, 1550.0, 4.8, (2.2, 2.2, 2.2)),
        ("gothic_oak", -50.0, 1625.0, 0.8, (2.2, 2.2, 2.2)),
        ("dark_cypress", -25.0, 1660.0, 2.6, (1.6, 1.6, 2.2)),
    ]
    # Linked duplicates sharing prototype mesh data (GLB dedups shared
    # meshes; merged copies repeated prototype verts per tree).
    placed_trees = 0
    for proto_name, tx, ty, rot_z, tscale in tree_jobs:
        if _road_edge_dist(osm, tx, ty) < 8.0:  # slice-7 road guard
            continue
        t_obj = bpy.data.objects.get(proto_name)
        if t_obj is None or t_obj.type != "MESH":
            continue
        placed_trees += 1
        dup = t_obj.copy()
        dup.name = f"LotTlRem_Tree_{proto_name}_{placed_trees}"
        col.objects.link(dup)
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        dup.hide_viewport = False
        dup.hide_render = False

    return {
        "tlrem_detail_faces": len(detail.faces),
        "tlrem_trees": placed_trees,
        "tlrem_shrubs": len(shrub_pts),
        "tlrem_houses": 23,
        }

def build_stage_tl_streetscape(project_root: Path) -> dict[str, int]:
    """Turner Lindsey streetscape template: pole line + wires, field fences,
    driveway culvert pipes, and junction street signs.

    Evidence: Street View panos show a continuous pole line with sagging
    wires on the right (NE) side, wire pasture fences along the open-field
    middle section, concrete culvert pipes at drive entrances (leeW pano),
    and junction signage. This stage is the reusable template for other
    roads. Idempotent via the LotStreetscape_* prefix.
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    lot_mats = [
        _make_solid_material("Mat_Lot_Black", (0.02, 0.02, 0.02, 1.0), 0.6),
        _make_solid_material("Mat_Lot_DarkGrey", (0.16, 0.16, 0.17, 1.0), 0.7),
        _make_solid_material("Mat_Lot_SignGreen", (0.02, 0.22, 0.08, 1.0), 0.5),
        _make_solid_material("Mat_Lot_Soil", (0.08, 0.05, 0.03, 1.0), 1.0),
        _make_solid_material("Mat_FieldTan", (0.48, 0.40, 0.26, 1.0), 1.0),
        _make_solid_material("Mat_FieldBrown", (0.30, 0.21, 0.13, 1.0), 1.0),
        _make_solid_material("Mat_FieldGreen", (0.22, 0.34, 0.16, 1.0), 1.0),
    ]
    materials = base_materials + lot_mats
    M_BLACK, M_DARK, M_SIGN, M_SOIL = range(7, 11)
    M_FTAN, M_FBROWN, M_FGREEN = 11, 12, 13

    osm, _, sampler = _load_project_data(project_root)
    col = cols["02_Skate_Core_Landmarks"]

    for obj in list(bpy.data.objects):
        if obj.name.startswith("LotStreetscape_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    detail = MeshBuffer()

    def _box_rot(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _beam(p1, p2, thick, atlas, tile, mat_idx):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, math.hypot(dx, dy), thick, thick, atlas, tile, mat_idx)
        _append_transformed(
            detail, tmp,
            ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2 - thick / 2),
            math.atan2(dy, dx),
        )

    tl_prof = _turner_lindsey_profile(osm, sampler)
    # Arc-length table over the TL profile
    arc = [0.0]
    for a, b in zip(tl_prof, tl_prof[1:]):
        arc.append(arc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def _at_arc(target: float):
        import bisect as _bisect

        i = max(0, min(len(arc) - 2, _bisect.bisect_right(arc, target) - 1))
        seg = arc[i + 1] - arc[i] or 1.0
        t = (target - arc[i]) / seg
        ax, ay, az = tl_prof[i]
        bx, by, bz = tl_prof[i + 1]
        return (ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t,
                bx - ax, by - ay)

    entrance_pts = [pt for path, _w in DRIVE_CORRIDORS for pt in path]

    def _near_entrance(x0: float, y0: float, dist: float) -> bool:
        return any(math.hypot(x0 - ex, y0 - ey) < dist for ex, ey in entrance_pts)

    # --- Pole line (right/NE side, every ~45 m) with sagging wires ---
    # Bases sit on the GRADED ground (road level -0.2), not raw DEM: the
    # corridor cut lowers terrain beside the road, and raw-height bases float.
    pole_tops: list[tuple[float, float, float]] = []
    s = 60.0
    while s < arc[-1] - 30.0:
        if 950.0 <= s <= 1250.0:  # covered by the older 1205 pole set
            s += 45.0
            continue
        px, py, pz, dx, dy = _at_arc(s)
        ln = math.hypot(dx, dy) or 1.0
        rx, ry = dy / ln, -dx / ln  # right of travel (terminus -> north)
        ox, oy = px + rx * 7.5, py + ry * 7.5
        # TLmids pano exclusion (SV tlmids pano at (-235.8,-581.6) shows NO
        # pole/fence close: a streetscape pole at ~6 m NNE filled yaw0);
        # skip poles within 60 m, the >70 m wire gap rule drops the wires.
        if math.hypot(ox + 235.8, oy + 581.6) < 60.0:
            s += 45.0
            continue
        if _near_pano(ox, oy, 15.0):
            s += 45.0  # R23 AF-063: pole at (676.5,-825.3), 12.1 m from tl688 pano
            continue
        if not _near_entrance(ox, oy, 10.0):
            gz = min(sampler.sample(ox, oy), pz - 0.2)
            _box_rot(ox, oy, gz, 0.34, 0.34, 9.0, math.atan2(dy, dx),
                     "trim_arch", "wood_deck", 1)
            _box_rot(ox, oy, gz + 8.6, 1.8, 0.12, 0.14, math.atan2(dy, dx) + math.pi / 2,
                     "trim_arch", "wood_deck", 1)
            pole_tops.append((ox, oy, gz + 8.8))
        s += 45.0
    for a, b in zip(pole_tops, pole_tops[1:]):
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 70.0:
            continue
        for wx, wy in ((0.0, 0.0),):
            mid = ((a[0] + b[0]) / 2 + wx, (a[1] + b[1]) / 2 + wy,
                   (a[2] + b[2]) / 2 - 0.9)
            _beam(a, mid, 0.035, "trim_roads", "asphalt_plain", M_BLACK)
            _beam(mid, b, 0.035, "trim_roads", "asphalt_plain", M_BLACK)

    # --- Wire pasture fences along the open-field middle section ---
    fence_posts_made = 0
    for side in (-8.0, 8.0):
        prev = None
        s = 1250.0
        while s < 2950.0:
            px, py, pz, dx, dy = _at_arc(s)
            ln = math.hypot(dx, dy) or 1.0
            rx, ry = dy / ln, -dx / ln
            ox, oy = px + rx * side, py + ry * side
            # TL bend exclusion (SV tlbend pano at (-485.8,-185.7) shows NO
            # fences at the bend): skip posts whose position is within 45 m
            # of the bend centre; prev reset stops rails spanning the gap.
            if math.hypot(ox + 486.0, oy + 186.0) < 45.0:
                prev = None
                s += 8.0
                continue
            # TLmids pano exclusion (same 60 m neighbourhood as the pole
            # line above; SV yaw0 shows no close fence rails in foreground).
            if math.hypot(ox + 235.8, oy + 581.6) < 60.0:
                prev = None
                s += 8.0
                continue
            if _near_entrance(ox, oy, 7.0):
                prev = None
                s += 8.0
                continue
            gz = sampler.sample(ox, oy)
            _box_rot(ox, oy, gz, 0.13, 0.13, 1.15, math.atan2(dy, dx),
                     "trim_arch", "wood_deck", 1)
            fence_posts_made += 1
            cur = (ox, oy, gz)
            if prev is not None and math.hypot(cur[0] - prev[0], cur[1] - prev[1]) < 16.0:
                for rail_h in (0.55, 1.0):
                    _beam((prev[0], prev[1], prev[2] + rail_h),
                          (cur[0], cur[1], cur[2] + rail_h),
                          0.045, "trim_roads", "asphalt_plain", M_BLACK)
            prev = cur
            s += 8.0

    # --- Field color patches along the open middle/north section ---
    # Terrain-conforming grids (10 m cells) so patches follow the ground
    # instead of floating slabs.
    _fu0, _fv0, _fu1, _fv1 = get_uv_rect("trim_roads", "sidewalk_concrete")
    for s_center, side_sign, along_len, across_len, fmat in [
        (1450.0, +1, 240.0, 150.0, M_FTAN),
        (1750.0, -1, 260.0, 140.0, M_FGREEN),
        (2050.0, +1, 240.0, 160.0, M_FBROWN),
        (2350.0, -1, 260.0, 150.0, M_FTAN),
        (2650.0, +1, 240.0, 140.0, M_FGREEN),
        (2850.0, -1, 180.0, 120.0, M_FBROWN),
    ]:
        px, py, pz, dx, dy = _at_arc(s_center)
        ln = math.hypot(dx, dy) or 1.0
        hx, hy = dx / ln, dy / ln
        rx, ry = hy, -hx
        off_c = side_sign * (8.0 + across_len / 2)
        n_along = max(2, int(along_len // 10))
        n_across = max(2, int(across_len // 10))
        grid_base = len(detail.verts)
        for ia in range(n_along + 1):
            for ib in range(n_across + 1):
                fx_ = (px + hx * (ia / n_along - 0.5) * along_len
                       + rx * (off_c + (ib / n_across - 0.5) * across_len))
                fy_ = (py + hy * (ia / n_along - 0.5) * along_len
                       + ry * (off_c + (ib / n_across - 0.5) * across_len))
                detail.verts.append((fx_, fy_, sampler.sample(fx_, fy_) + 0.05))
        stride = n_across + 1
        for ia in range(n_along):
            for ib in range(n_across):
                a_ = grid_base + ia * stride + ib
                # TLmids pano exclusion: the tan patch rendered as a flat
                # grey-white slab filling the north pasture in bl_tlmids_yaw0
                # (SV shows mottled green pasture). Raycast identification
                # (17:13 rebuild): band pixels hit Mat_FieldTan faces at
                # 58-125 m, so the guard must cover the whole patch reach
                # north of the pano (patch spans 8-158 m off the road) -
                # skip cells within 165 m. Terrain itself is green there.
                _fcx = sum(detail.verts[a_ + _o][0] for _o in (0, 1, stride, stride + 1)) / 4
                _fcy = sum(detail.verts[a_ + _o][1] for _o in (0, 1, stride, stride + 1)) / 4
                if math.hypot(_fcx + 235.8, _fcy + 581.6) < 165.0:
                    continue
                detail.faces.append((a_, a_ + 1, a_ + stride + 1, a_ + stride))
                detail.uvs.append([(_fu0, _fv0), (_fu1, _fv0), (_fu1, _fv1), (_fu0, _fv1)])
                detail.mat_indices.append(fmat)

    # --- Culvert pipes at drive entrances (dark pipe under the apron edge) ---
    pipe_mat = _make_solid_material("Mat_Lot_Culvert", (0.25, 0.25, 0.26, 1.0), 0.8)
    pipes = 0
    for path_pts, _w in DRIVE_CORRIDORS:
        if len(path_pts) < 2:
            continue
        (ax_, ay_), (bx_, by_) = path_pts[0], path_pts[1]
        seg_len = math.hypot(bx_ - ax_, by_ - ay_) or 1.0
        ux, uy = (bx_ - ax_) / seg_len, (by_ - ay_) / seg_len
        # pipe axis across the drive (perpendicular), centered 2 m into the drive.
        # Euler XYZ: Rx(90) maps +Z to -Y, then Rz(phi) must give (-uy, ux),
        # so phi = atan2(uy, ux) + pi (a +90 deg here left the axis ALONG the drive).
        # Seated on the drive base height (flush road level at entrances), top
        # just under the ribbon — raw-DEM seating poked through cut entrances.
        px_, py_ = ax_ + ux * 2.0, ay_ + uy * 2.0
        if _near_pano(px_, py_, 15.0):
            continue  # R23 AF-063: 688-drive culvert pipe 6.0 m from tl688 pano
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=12, radius=0.35, depth=5.2,
            location=(px_, py_, _drive_base_z(px_, py_, sampler, tl_prof, flush=True) - 0.34),
            rotation=(math.radians(90.0), 0.0, math.atan2(uy, ux) + math.pi),
        )
        pipe = bpy.context.active_object
        pipe.name = f"LotStreetscape_Pipe_{pipes}"
        pipe.data.materials.append(pipe_mat)
        for c in list(pipe.users_collection):
            c.objects.unlink(pipe)
        col.objects.link(pipe)
        pipes += 1

    # --- Street name signs at the Lee St and Coleman Dr junctions ---
    def _sign(sx, sy, ang1, ang2):
        gz = sampler.sample(sx, sy)
        _box_rot(sx, sy, gz, 0.08, 0.08, 2.8, 0.0, "trim_roads", "asphalt_plain", M_DARK)
        _box_rot(sx, sy, gz + 2.75, 1.5, 0.06, 0.32, ang1, "trim_roads", "asphalt_plain", M_SIGN)
        _box_rot(sx, sy, gz + 2.38, 1.5, 0.06, 0.32, ang2, "trim_roads", "asphalt_plain", M_SIGN)

    _sign(1102.0, -908.0, math.radians(78.0), math.radians(-12.0))   # Lee St terminus junction
    _sign(98.0, -648.0, math.radians(80.0), math.radians(-10.0))     # Coleman Dr junction (approx)

    mesh_buffer_to_object("LotStreetscape_Details", detail, materials, col)
    return {
        "street_poles": len(pole_tops),
        "street_fence_posts": fence_posts_made,
        "street_pipes": pipes,
    }


def build_stage_imported_assets(project_root: Path) -> dict[str, int]:
    """Place free CC0 assets (Kenney cars, Quaternius trees) from assets/imported/.

    Kenney Car Kit 3.1 (CC0, via OpenGameArt) GLB vehicles are built from
    separate body/wheel meshes around the origin: they are re-parented under
    a placement empty and scaled to real vehicle size (forward = local -Y).
    Quaternius Ultimate Nature Pack (CC0) FBX trees are single meshes,
    duplicated as linked copies at real-world heights. Idempotent via the
    Imp_* object prefix (previous placements are removed first).
    """
    cols = ensure_collections()
    col = cols["02_Skate_Core_Landmarks"]
    osm, _, sampler = _load_project_data(project_root)
    asset_dir = project_root / "assets" / "imported"

    # Remove previous placements (roots named Imp_*, plus their children).
    def _remove_imp(obj) -> None:
        for child in list(obj.children):
            _remove_imp(child)
        bpy.data.objects.remove(obj, do_unlink=True)

    for obj in list(bpy.data.objects):
        if obj.name.startswith("Imp_") and obj.parent is None:
            _remove_imp(obj)

    placed_cars = 0
    placed_trees = 0

    def _import_car(filename: str, tag: str, px: float, py: float, heading_xy: tuple[float, float],
                    scale_xyz: tuple[float, float, float], body_rgb: tuple[float, float, float],
                    z_off: float = 0.0) -> None:
        nonlocal placed_cars
        before = set(bpy.data.objects.keys())
        bpy.ops.import_scene.gltf(filepath=str(asset_dir / filename))
        new_objs = [o for o in bpy.data.objects if o.name not in before]
        root = bpy.data.objects.new(f"Imp_Car_{tag}", None)
        col.objects.link(root)
        # Recolor the body shell to an accurate solid color (Kenney defaults
        # are toy-bright, e.g. a pink truck); wheels keep their colormap.
        body_mat = bpy.data.materials.new(f"Mat_Imp_{tag}")
        body_mat.use_nodes = True
        bsdf = body_mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*body_rgb, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.45
        if "Coat Weight" in bsdf.inputs:  # clearcoat paint reads less toy-like
            bsdf.inputs["Coat Weight"].default_value = 0.6
            bsdf.inputs["Coat Roughness"].default_value = 0.25
        for o in new_objs:
            if o.type == "MESH" and o.name.lower().startswith("body"):
                o.data.materials.clear()
                o.data.materials.append(body_mat)
            elif o.type == "MESH" and o.name.lower().startswith("wheel"):
                # Kenney colormap texture does not survive re-import/purge
                # (wheels rendered magenta); use a solid tire material.
                o.data.materials.clear()
                o.data.materials.append(
                    _make_solid_material("Mat_Imp_Tire", (0.03, 0.03, 0.035, 1.0), 0.9)
                )
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()
        # Glasshouse + lights/bumpers derived from the body mesh itself:
        # Kenney bodies are a single solid-color shell, so cars read as toy
        # blobs. Upper cabin faces (above beltline, excluding the flat roof)
        # get a dark glass shell offset 12 mm proud; head/taillights and
        # bumpers are small boxes at the body extents (forward = local -Y).
        body_obj = next(
            (o for o in new_objs if o.type == "MESH" and o.name.lower().startswith("body")), None
        )
        if body_obj is not None:
            bm = body_obj.data
            xs_ = [v.co.x for v in bm.vertices]
            ys_ = [v.co.y for v in bm.vertices]
            zs_ = [v.co.z for v in bm.vertices]
            x_lo, x_hi = min(xs_), max(xs_)
            y_lo, y_hi = min(ys_), max(ys_)
            z_lo, z_hi = min(zs_), max(zs_)
            z_rng = max(z_hi - z_lo, 0.01)
            g_verts: list[tuple[float, float, float]] = []
            g_faces: list[tuple[int, ...]] = []
            for poly in bm.polygons:
                cz_ = poly.center.z
                if cz_ <= z_lo + 0.60 * z_rng:
                    continue
                if poly.normal.z > 0.7 and cz_ > z_lo + 0.88 * z_rng:
                    continue  # flat roof panel stays body color
                base_i = len(g_verts)
                for vi in poly.vertices:
                    v = bm.vertices[vi].co + poly.normal * 0.012
                    g_verts.append((v.x, v.y, v.z))
                g_faces.append(tuple(range(base_i, base_i + len(poly.vertices))))
            if g_faces:
                g_mesh = bpy.data.meshes.new(f"Imp_CarGlass_{tag}_Mesh")
                g_mesh.from_pydata(g_verts, [], g_faces)
                g_mesh.materials.append(
                    _make_solid_material("Mat_Imp_Glass", (0.04, 0.07, 0.11, 1.0), 0.15, metallic=0.1)
                )
                g_obj = bpy.data.objects.new(f"Imp_CarGlass_{tag}", g_mesh)
                col.objects.link(g_obj)
                g_obj.location = body_obj.location
                g_obj.rotation_euler = body_obj.rotation_euler
                g_obj.scale = body_obj.scale
                g_obj.parent = root
                g_obj.matrix_parent_inverse = body_obj.matrix_parent_inverse.copy()
            acc = MeshBuffer()
            z_mid = z_lo + 0.52 * z_rng
            # Lights/bumpers inset flush with the body extents (front face
            # ~1-3 cm local behind the extreme nose/tail plane): earlier
            # full-width blocks protruded past the sloped nose corners and
            # read as oversized slabs in close-ups.
            for sx_sign in (-1, 1):
                _add_box(acc, sx_sign * (x_hi * 0.58), y_lo + 0.035, z_mid - 0.06,
                         0.26, 0.05, 0.12, "trim_arch", "concrete_wall", 0)
                _add_box(acc, sx_sign * (x_hi * 0.58), y_hi - 0.035, z_mid - 0.06,
                         0.26, 0.05, 0.12, "trim_arch", "concrete_wall", 1)
            _add_box(acc, 0.0, y_lo + 0.04, z_lo + 0.22 * z_rng,
                     (x_hi - x_lo) * 0.84, 0.06, 0.18, "trim_arch", "concrete_wall", 2)
            _add_box(acc, 0.0, y_hi - 0.04, z_lo + 0.22 * z_rng,
                     (x_hi - x_lo) * 0.84, 0.06, 0.18, "trim_arch", "concrete_wall", 2)
            acc_mats = [
                _make_solid_material("Mat_Imp_Headlight", (0.72, 0.69, 0.5, 1.0), 0.35),
                _make_solid_material("Mat_Imp_Taillight", (0.4, 0.035, 0.035, 1.0), 0.4),
                _make_solid_material("Mat_Imp_Bumper", (0.05, 0.05, 0.06, 1.0), 0.6),
            ]
            acc_obj = mesh_buffer_to_object(f"Imp_CarDetail_{tag}", acc, acc_mats, col)
            acc_obj.location = body_obj.location
            acc_obj.rotation_euler = body_obj.rotation_euler
            acc_obj.scale = body_obj.scale
            acc_obj.parent = root
            acc_obj.matrix_parent_inverse = body_obj.matrix_parent_inverse.copy()
        hx, hy = heading_xy
        root.rotation_euler = (0.0, 0.0, math.atan2(hx, -hy))
        root.scale = scale_xyz
        root.location = (px, py, sampler.sample(px, py) + 0.02 + z_off)
        placed_cars += 1

    _imp_road_guard = [0]

    def _place_tree(filename: str, tag: str, px: float, py: float, scale: float, rot_z: float) -> None:
        nonlocal placed_trees
        if _road_edge_dist(osm, px, py) < 8.0:  # slice-7: >=8m from carriageway edge (offline count: 4 explicit offenders)
            _imp_road_guard[0] += 1
            return
        if filename.startswith("PineTree") and _near_pano(px, py, 60.0):
            filename = "CommonTree_1.fbx"  # R31 #3: imported pines bypassed the R7-B swap (Imp_Tree_SouthA2 58 m from tl688 pano, GLB-proved)
        before = set(bpy.data.objects.keys())
        bpy.ops.import_scene.fbx(filepath=str(asset_dir / filename))
        new_objs = [o for o in bpy.data.objects if o.name not in before]
        for o in new_objs:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            o.name = f"Imp_Tree_{tag}"
            # Canopy reshape (same as templates): taller/narrower crown
            # instead of the flat-disc mushroom silhouette.
            if o.type == "MESH" and o.data.vertices:
                _zs = [v.co.z for v in o.data.vertices]
                _zlo, _zhi = min(_zs), max(_zs)
                for v in o.data.vertices:
                    if v.co.z > _zlo + 0.45 * (_zhi - _zlo):
                        v.co = (v.co.x * 0.94, v.co.y * 0.94,
                                _zlo + (v.co.z - _zlo) * 1.30)
            o.scale = (scale, scale, scale)
            o.rotation_euler = (0.0, 0.0, rot_z)
            o.location = (px, py, sampler.sample(px, py) - 0.05)
        placed_trees += len(new_objs)

    # --- Cars (Kenney; forward local -Y, scaled to ~4.5 m) ---
    # Black/truck by the N1 brick ranch (Street View C: dark truck east of house).
    _import_car("truck.glb", "N1", 26.0, -578.0, (0.0, -1.0), (1.35, 1.6, 1.5), (0.03, 0.03, 0.035))
    # Sedan inside the 779 carport, facing west out of the carport.
    _a779 = math.radians(-93.8)
    _cx779 = 779.1 + (-3.0) * math.cos(_a779) - (-(26.3 / 2 + 2.6)) * math.sin(_a779)
    _cy779 = -884.1 + (-3.0) * math.sin(_a779) + (-(26.3 / 2 + 2.6)) * math.cos(_a779)
    _import_car("sedan.glb", "Carport779", _cx779, _cy779, (math.sin(_a779), -math.cos(_a779)),
                (1.35, 1.8, 1.55), (0.32, 0.34, 0.37))
    # White pickup west of the 1205 detached-garage doors (Street View close-up).
    _import_car("truck.glb", "Lot1205", 120.0, -698.0, (-1.0, 0.15), (1.35, 1.6, 1.5), (0.82, 0.83, 0.82))
    # White SUV in the 1205 south-east yard dirt patch (satellite vehicles).
    _import_car("suv.glb", "Lot1205SE", 167.0, -752.0, (0.85, -0.3), (1.35, 1.8, 1.55), (0.84, 0.84, 0.82))
    # White SUV in the shared 1295 drive, east of the white house (pano:
    # parked facing the road north). Red pickup on the grey-house front pad
    # east side (west pano / place photos show it there).
    _import_car("suv.glb", "Lot1295Wht", 22.0, -668.0, (0.15, 1.0), (1.35, 1.8, 1.55), (0.85, 0.85, 0.83),
                z_off=-0.2)  # on SE pad (pad top ≈ sampler-0.17 after Stage-1 lowering)
    _import_car("truck.glb", "Lot1295Red", 2.0, -652.0, (1.0, 0.2), (1.35, 1.6, 1.5), (0.26, 0.035, 0.03))
    # Truck by TL-south E shed D (visible in the E Street View background).
    _import_car("truck.glb", "SouthE", 547.0, -826.0, (0.1, -1.0), (1.35, 1.6, 1.5), (0.05, 0.05, 0.055))
    # SUV in front of the big complex (-42, -539).
    _import_car("suv-luxury.glb", "Big", -18.0, -556.0, (0.2, -1.0), (1.35, 1.8, 1.55), (0.12, 0.12, 0.13))

    # --- Trees (Quaternius; base heights ~2.5-2.7 -> scale to 11-14 m) ---
    _place_tree("PineTree_1.fbx", "SouthA1", 706.0, -762.0, 5.0, 0.7)
    _place_tree("PineTree_1.fbx", "SouthA2", 698.0, -778.0, 4.4, 2.9)
    _place_tree("PineTree_1.fbx", "Lot1295", 36.0, -596.0, 5.2, 1.4)
    _place_tree("PineTree_1.fbx", "North1", -62.0, 1222.0, 4.6, 0.3)
    _place_tree("PineTree_1.fbx", "North2", -68.0, 1548.0, 4.8, 2.2)
    _place_tree("CommonTree_1.fbx", "Lot1205", 132.0, -718.0, 4.6, 1.1)
    _place_tree("CommonTree_1.fbx", "SouthC", 614.0, -750.0, 4.4, 3.6)
    _place_tree("CommonTree_1.fbx", "Big", -68.0, -518.0, 4.8, 0.9)
    _place_tree("CommonTree_1.fbx", "North1b", 68.0, 718.0, 4.2, 2.4)
    _place_tree("CommonTree_1.fbx", "Lot1295W", -35.0, -660.0, 4.6, 0.5)
    _place_tree("CommonTree_1.fbx", "Lot1295E", 28.0, -642.0, 4.2, 2.1)
    _place_tree("BirchTree_1.fbx", "SouthCb", 560.0, -745.0, 4.4, 1.8)
    _place_tree("PineTree_1.fbx", "Lot1205b", 128.0, -715.0, 4.6, 2.7)
    # --- Street View tree-line infill (8/10 pass): hero lots read bare in
    # pano-matched renders because the generic canopy excludes hero
    # frontages and the imported pines alone were too sparse. Positions
    # from the panos: 1295 west field-edge tree line + tree row behind the
    # houses + big tree east of the grey house; 1205 west woods; brick
    # hall (525) tree surround.
    _place_tree("CommonTree_1.fbx", "Lot1295WL1", -78.0, -648.0, 4.6, 0.9)
    _place_tree("CommonTree_1.fbx", "Lot1295WL2", -94.0, -674.0, 5.0, 2.4)
    _place_tree("PineTree_1.fbx", "Lot1295WL3", -86.0, -702.0, 4.6, 1.6)
    _place_tree("CommonTree_1.fbx", "Lot1295Back1", -34.0, -714.0, 4.6, 2.8)
    _place_tree("CommonTree_1.fbx", "Lot1295Back2", 18.0, -722.0, 4.8, 0.4)
    _place_tree("PineTree_1.fbx", "Lot1295Back3", 68.0, -702.0, 4.5, 2.0)
    _place_tree("CommonTree_1.fbx", "Lot1295East", 88.0, -684.0, 4.6, 1.2)
    _place_tree("CommonTree_1.fbx", "Lot1295FrontE", 96.0, -658.0, 3.1, 2.6)
    _place_tree("CommonTree_1.fbx", "Lot1295WL4", -122.0, -658.0, 5.0, 1.8)
    _place_tree("PineTree_1.fbx", "Lot1295WL5", -144.0, -690.0, 4.6, 0.5)
    _place_tree("CommonTree_1.fbx", "Lot1295WL6", -116.0, -716.0, 4.8, 2.9)
    _place_tree("CommonTree_1.fbx", "Lot1205W1", 103.0, -702.0, 4.8, 2.2)
    _place_tree("PineTree_1.fbx", "Lot1205W2", 94.0, -718.0, 4.4, 0.8)
    _place_tree("CommonTree_1.fbx", "Lot1205Back", 142.0, -732.0, 4.6, 3.1)
    _place_tree("CommonTree_1.fbx", "SouthC2", 566.0, -776.0, 4.6, 1.9)
    _place_tree("CommonTree_1.fbx", "SouthC3", 602.0, -742.0, 4.2, 0.6)
    # --- Woods blocks from the satellite mosaic (audit_renders/sat_tl_z18):
    # dark forest polygons with no modeled canopy before this pass. Rects
    # avoid houses/drives/roads; seeded jitter, pond ellipse excluded.
    _rng_w = __import__("random").Random(20261210)
    _woods = [
        ("Central", 165.0, 285.0, -620.0, -320.0, 14),
        ("West", -185.0, -75.0, -740.0, -640.0, 8),
        ("South688", 540.0, 780.0, -1090.0, -925.0, 12),
        ("East", 810.0, 1030.0, -990.0, -800.0, 10),
        ("North", -60.0, 150.0, 80.0, 300.0, 8),
    ]
    for _wi, (_wname, _wx0, _wx1, _wy0, _wy1, _wn) in enumerate(_woods):
        _made = 0
        _guard = 0
        while _made < _wn and _guard < _wn * 4:
            _guard += 1
            _px = _rng_w.uniform(_wx0, _wx1)
            _py = _rng_w.uniform(_wy0, _wy1)
            if ((_px + 150.0) / 24.0) ** 2 + ((_py + 642.0) / 17.0) ** 2 < 1.0:
                continue  # farm pond west of 1295
            _kind = "PineTree_1.fbx" if (_made % 3 == 2) else "CommonTree_1.fbx"
            _place_tree(_kind, f"Woods{_wname}{_made}", _px, _py,
                        _rng_w.uniform(3.9, 5.4), _rng_w.uniform(0.0, 6.28))
            _made += 1

    # --- Trash bin pairs at entrances (Street View evidence at 1295 etc.) ---
    bin_mat = _make_solid_material("Mat_Imp_Bin", (0.16, 0.17, 0.18, 1.0), 0.8)
    bin_sites = [
        ("Lot1295", 22.2, -625.2, 0.4),
        ("S1", 103.2, -657.0, 0.4),
        ("N1", 22.2, -625.2, 0.4),
        ("TlEastD", 358.5, -729.8, -0.2),
        ("SouthA", 684.2, -828.2, 0.1),  # AF-050: was (683.2,-832.5), 2.3 m from tl688 pano; set back along drive
        ("SouthC", 588.2, -801.8, 0.0),
        ("SouthE", 533.6, -793.0, 0.2),
        ("North52", -8.5, 711.0, 1.5),
        ("Big", -58.3, -607.4, 0.3),
    ]
    # Lot1295 and N1 share the same entrance area; keep one pair there.
    bin_sites = [s for s in bin_sites if s[0] != "N1"]
    for tag, bx, by, brot in bin_sites:
        if _near_pano(bx, by, 15.0):
            continue  # R23 AF-063: SouthA bin pair 6.3 m from tl688 pano (grey boxes)
        for k, off in enumerate((-0.38, 0.38)):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(
                bx + math.cos(brot) * off, by + math.sin(brot) * off,
                sampler.sample(bx, by) + 0.53))
            bin_obj = bpy.context.active_object
            bin_obj.name = f"Imp_Bin_{tag}_{k}"
            bin_obj.scale = (0.55, 0.65, 1.05)
            bin_obj.rotation_euler = (0.0, 0.0, brot)
            bin_obj.data.materials.append(bin_mat)
            for c in list(bin_obj.users_collection):
                c.objects.unlink(bin_obj)
            col.objects.link(bin_obj)

    # Trees/cars are linked duplicates only where imported once per placement;
    # each _place_tree/_import_car above imports a fresh copy (few placements).
    return {"imp_cars": placed_cars, "imp_trees": placed_trees, "imp_trees_road_guard": _imp_road_guard[0]}


def purge_orphan_data() -> int:
    """Remove zero-user materials/images/meshes (e.g. leftover tree-asset materials).

    Loops because removing a material can orphan its packed image, and so on.
    Returns the number of data-blocks removed. Used data (users > 0) is kept.
    """
    removed = 0
    for _ in range(6):
        changed = False
        for coll in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
            for block in list(coll):
                if block.users == 0:
                    coll.remove(block)
                    removed += 1
                    changed = True
        if not changed:
            break
    return removed


def _us72_frontage_records(osm: dict) -> list[dict]:
    """OSM buildings fronting US-72 inside FOCUS_RECT (centroid < 62 m of any
    US-72 centerline segment, plus EXTRA_IDS setbacks verified against SV/
    satellite: Foodland strip, market): the US-72 hero-section inventory.
    Shared by the Tier-1/Tier-2 generic stages (exclusion) and
    build_stage_us72_hero. Returns footprint box params + nearest road point.
    """
    EXTRA_IDS = {642669329, 642668743, 642669187, 642669188, 642668740}
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    segs: list[tuple[tuple[float, float], tuple[float, float]]] = []
    for r in osm["roads"]:
        if "united states highway 72" not in (r.get("name") or "").lower():
            continue
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        segs.extend(zip(pts, pts[1:]))
    xmin, xmax, ymin, ymax = FOCUS_RECT
    records: list[dict] = []
    for b in osm["buildings"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b["coords"]]
        if len(pts) < 3:
            continue
        cx, cy, sx, sy, ang = _footprint_box_params(pts)
        if not (xmin <= cx <= xmax and ymin <= cy <= ymax):
            continue
        best_d, best_pt = 1e18, (cx, cy)
        for (ax, ay), (bx, by) in segs:
            dx, dy = bx - ax, by - ay
            l2 = dx * dx + dy * dy
            t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((cx - ax) * dx + (cy - ay) * dy) / l2))
            px, py = ax + t * dx, ay + t * dy
            d = math.hypot(cx - px, cy - py)
            if d < best_d:
                best_d, best_pt = d, (px, py)
        if best_d < 62.0 or int(b["id"]) in EXTRA_IDS:
            records.append({"b": b, "cx": cx, "cy": cy, "sx": sx, "sy": sy,
                            "ang": ang, "dist": best_d, "road_pt": best_pt})
    records.sort(key=lambda r: (r["cx"], r["cy"]))
    return records


def build_stage_us72_hero(project_root: Path) -> dict[str, int]:
    """US-72 frontage hero section (56 OSM buildings < 55 m of the centerline
    inside FOCUS_RECT): parametric detailed exteriors on measured OSM
    footprints — parapet/storefront/sign/HVAC for commercial, pitched houses
    for residential-kind, canopy sheds for roof-kind (incl. the Shell canopy
    footprint), motel balcony for Economy Inn, gas canopies + pumps for
    Shell/Marathon — each with a parking pad and drive apron to the US-72
    edge (17 m ribbon). Evidence: OSM footprints/kinds/names + satellite
    mosaic audit_renders/sat_us72_z18.png + Street View 360 sweep at 16060
    AL-2 (panoid wZEPcZNNGQpiySGHbagjJw, Sep 2026; matched renders
    audit_renders/bl16060_yaw*.png vs sv16060_yaw*.png) driving the
    material overrides, pole line, parked cars, lot lights and trees in
    this stage. Generic Tier-1/Tier-2 massing skips these footprints via
    _us72_frontage_records. Idempotent via LotUS72_* / Imp_*_US72 prefixes.
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    sign_mats = [
        _make_solid_material("Mat_US72_SignRed", (0.55, 0.04, 0.02, 1.0), 0.55),
        _make_solid_material("Mat_US72_SignBlue", (0.02, 0.05, 0.30, 1.0), 0.55),
        _make_solid_material("Mat_US72_SignWhite", (0.85, 0.85, 0.80, 1.0), 0.6),
        _make_solid_material("Mat_US72_SignGreen", (0.02, 0.25, 0.08, 1.0), 0.55),
        _make_solid_material("Mat_US72_SignYellow", (0.85, 0.65, 0.05, 1.0), 0.55),
    ]
    dark_mat = _make_solid_material("Mat_US72_Dark", (0.04, 0.04, 0.045, 1.0), 0.6)
    hvac_mat = _make_solid_material("Mat_US72_Hvac", (0.45, 0.46, 0.47, 1.0), 0.5, metallic=0.3)
    materials = base_materials + sign_mats + [dark_mat, hvac_mat]
    M_SIGN0 = 7
    M_DARK, M_HVAC = 12, 13
    # Archetype-vehicle shared materials + original business sign textures
    # (scripts/generate_sign_textures.py; no real brand names or looks).
    M_GLASS_CAR = len(materials)
    materials.append(_make_solid_material("Mat_US72CarGlass", (0.015, 0.025, 0.04, 1.0), 0.35))
    M_TIRE_CAR = len(materials)
    materials.append(_make_solid_material("Mat_Imp_Tire", (0.03, 0.03, 0.035, 1.0), 0.9))
    M_CHROME_CAR = len(materials)
    materials.append(_make_solid_material("Mat_US72_Chrome", (0.62, 0.64, 0.66, 1.0), 0.3, metallic=0.7))
    M_LINEU = len(materials)
    materials.append(_make_solid_material("Mat_US72_LineWhite", (0.88, 0.88, 0.85, 1.0), 0.9))
    M_AWNING = len(materials)
    materials.append(_make_solid_material("Mat_US72_AwningTan", (0.62, 0.52, 0.38, 1.0), 0.55, metallic=0.35))
    M_DUMP = len(materials)
    materials.append(_make_solid_material("Mat_US72_Dumpster", (0.10, 0.22, 0.14, 1.0), 0.7))
    M_YELLOW = len(materials)
    materials.append(_make_solid_material("Mat_US72_Bollard", (0.85, 0.62, 0.08, 1.0), 0.6))
    M_UNDER = len(materials)
    _under_mat = _make_solid_material("Mat_US72_CanopyUnder", (0.92, 0.92, 0.90, 1.0), 0.6)
    _bsdf_u = next(n for n in _under_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if "Emission Color" in _bsdf_u.inputs:
        _bsdf_u.inputs["Emission Color"].default_value = (1.0, 1.0, 0.98, 1.0)
        _bsdf_u.inputs["Emission Strength"].default_value = 0.9
    materials.append(_under_mat)
    SIGN_TEX: dict[str, int] = {}
    for _sn in ("grocery_market", "discount_store", "soda_panel", "auto_parts",
                "nails_salon", "insurance", "fuel_store", "fuel_fascia",
                "grill_pylon", "fuel_price", "bank_sign", "realty_sign"):
        _sp = project_root / "assets" / "textures" / "signs" / f"{_sn}.png"
        if _sp.exists():
            materials.append(_make_image_material(f"Mat_Sign_{_sn}", _sp, 0.55))
            SIGN_TEX[_sn] = len(materials) - 1

    osm, _, sampler = _load_project_data(project_root)
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("LotUS72_") or obj.name.startswith("Imp_Tree_US72"):
            bpy.data.objects.remove(obj, do_unlink=True)
    # Parked-car trees from a previous run hang under Imp_Car_US72* roots.
    _stale = []
    for obj in bpy.data.objects:
        _r = obj
        while _r.parent is not None:
            _r = _r.parent
        if _r.name.startswith("Imp_Car_US72"):
            _stale.append(obj)
    for obj in _stale:
        bpy.data.objects.remove(obj, do_unlink=True)

    detail = MeshBuffer()
    tl_prof = _turner_lindsey_profile(osm, sampler)
    records = _us72_frontage_records(osm)

    # OSM ids with bespoke treatment (see docstring).
    CANOPY_IDS = {642668745, 863998620}       # roof-kind open canopies (Shell + west shed)
    GAS_IDS = {642669445}                     # Marathon store (Shell store is kind=yes, by name)
    MOTEL_ID = 646104110                      # Economy Inn (2-story)
    GARAGE_DOOR_IDS = {642669442}             # Rogersville Tire
    # Materials are ESTIMATED (NAIP roof tones + OSM building tags) until a
    # photo settles them; the old Street-View readings are void:
    # north strip + the grocery are tan stucco; grey building SW is concrete
    # with a red stripe; the auto-parts store is grey metal; the market is
    # concrete with a dark fascia and a green sign.
    WALL_TILE_OVERRIDE = {
        642669329: "brick_tan", 646104306: "brick_tan", 646104341: "brick_tan",
        646104363: "brick_tan", 642668741: "concrete_wall",
        646104208: "concrete_wall", 642668743: "concrete_wall",
        642668746: "siding_white",  # Shell store: white walls (SV)
        642668791: "brick_tan",  # McDonald's: tan masonry (SV), not hash-red brick
        642670938: "brick_tan",  # R30 #8: us72e_yaw180 long white house (hero hash siding_white) -> brick/beige family
    }
    SIGN_COLOR_OVERRIDE = {642669329: 0, 642668743: 3}  # into sign_mats: red, green
    PARAPET_WHITE_IDS = {642669329, 646104306, 646104341, 646104363}  # SV: tall white parapet band
    WALL_H_OVERRIDE = {646104306: 4.6, 646104341: 5.2, 646104363: 4.3,
                       642669329: 5.6}  # stepped strip heights (SV)

    def _local_box(tmp, lx, ly, lz, sx, sy, sz, atlas, tile, mat_idx):
        _add_box(tmp, lx, ly, lz, sx, sy, sz, atlas, tile, mat_idx)

    built = 0
    for rec in records:
        b = rec["b"]
        bid = int(b["id"])
        kind = (b.get("kind") or "yes").lower()
        name_l = (b.get("name") or "").lower()
        cx, cy, sx, sy, ang = rec["cx"], rec["cy"], rec["sx"], rec["sy"], rec["ang"]
        ca, sa = math.cos(ang), math.sin(ang)
        # Road-facing side in local frame.
        rpx, rpy = rec["road_pt"]
        dvx, dvy = rpx - cx, rpy - cy
        dl = math.hypot(dvx, dvy) or 1.0
        fwx, fwy = dvx / dl, dvy / dl                    # world unit toward road
        flx = fwx * ca + fwy * sa                        # local components
        fly = -fwx * sa + fwy * ca
        # Front-face choice: score each axis by alignment with the road
        # direction weighted by squared relative face length. Dominant-axis
        # alone puts the Economy Inn balcony on its short north end (road is
        # diagonal NE); long-face alone puts Marathon's canopy on its long
        # west face (building perpendicular to US-72, short south end faces
        # the road). Squared length weight satisfies both.
        ax_score = abs(flx) * (sy / max(sx, sy)) ** 2   # ±x faces have length sy
        ay_score = abs(fly) * (sx / max(sx, sy)) ** 2   # ±y faces have length sx
        if ay_score >= ax_score:
            front_axis, front_sign = "y", (1 if fly >= 0 else -1)
        else:
            front_axis, front_sign = "x", (1 if flx >= 0 else -1)
        if bid == 642668791:
            # McDonald's: dominant-axis front (square footprint + diagonal
            # road made the length-weighted scorer pick a side wall).
            if abs(fly) >= abs(flx):
                front_axis, front_sign = "y", (1 if fly >= 0 else -1)
            else:
                front_axis, front_sign = "x", (1 if flx >= 0 else -1)
        if front_axis == "y":
            face_len, half_norm = sx, sy / 2
        else:
            face_len, half_norm = sy, sx / 2
        proj_half = abs(flx) * sx / 2 + abs(fly) * sy / 2
        yard = rec["dist"] - proj_half - 8.5             # centerline -> front yard to road edge
        pad_depth = max(3.0, min(34.0 if face_len > 60.0 else 28.0, yard - 1.0))
        pad_w = min(face_len + 8.0, 220.0) if face_len > 60.0 else min(face_len + 4.0, 36.0)
        cz = _footprint_base_z(sampler, cx, cy, sx, sy, ang)
        hsh = bid % 997

        is_canopy = bid in CANOPY_IDS or kind == "roof"
        is_motel = bid == MOTEL_ID
        is_gas = is_motel is False and (bid in GAS_IDS or "shell" in name_l or "marathon" in name_l)
        is_garages = kind == "garages"
        is_retail = kind == "retail" or is_gas or bid in GARAGE_DOOR_IDS or "minnow" in name_l
        is_residential = not (is_canopy or is_retail or is_garages or is_motel)
        if is_residential:
            # AF-100: full-frontage concrete pads on houses read as pavement
            # wedges in field corners (642670938's pad+apron filled us72e
            # yaw270). Houses get a small parking pad only.
            pad_depth = min(pad_depth, 10.0)
            pad_w = min(pad_w, 16.0)

        tmp = MeshBuffer()
        if is_canopy:
            # Open canopy shed: white slab + thin metal cap, yellow Shell
            # fascia boards on all sides, center columns + pump islands.
            _local_box(tmp, 0, 0, 4.35, sx + 1.2, sy + 1.2, 0.5, "trim_arch", "concrete_wall", 1)
            _local_box(tmp, 0, 0, 4.62, sx + 1.3, sy + 1.3, 0.14, "trim_arch", "roof_metal", 1)
            if bid == 642668745:
                # Bright underside panel (SV shade reads white, not slab-grey).
                _local_box(tmp, 0, 0, 4.06, sx + 1.0, sy + 1.0, 0.06, "trim_roads", "asphalt_plain", M_UNDER)
            sign_idx = M_SIGN0 + (2 if bid == 642668745 else hsh % 5)
            if bid == 642668745:
                def _tex_box(ccx, ccy, ccz, sx_, sy_, sz_, front, mat_idx):
                    hx, hy, hz = sx_ / 2, sy_ / 2, sz_ / 2
                    base = len(tmp.verts)
                    for (dx, dy, dz) in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz),
                                         (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz),
                                         (hx, hy, hz), (-hx, hy, hz)):
                        tmp.verts.append((ccx + dx, ccy + dy, ccz + dz))
                    fronts = {"+y": (2, 3, 7, 6), "-y": (0, 1, 5, 4),
                              "+x": (1, 2, 6, 5), "-x": (3, 0, 4, 7)}
                    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6),
                              (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
                        uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] \
                            if fronts.get(front) == f else [(0.0, 0.0)] * 4
                        tmp.faces.append(tuple(base + v for v in f))
                        tmp.uvs.append(uv)
                        tmp.mat_indices.append(mat_idx)
                if "fuel_fascia" in SIGN_TEX:
                    _fm = SIGN_TEX["fuel_fascia"]
                    _tex_box(0, sy / 2 + 0.66, 4.38, sx + 1.3, 0.14, 0.62, "+y", _fm)
                    _tex_box(0, -sy / 2 - 0.66, 4.38, sx + 1.3, 0.14, 0.62, "-y", _fm)
                    _tex_box(sx / 2 + 0.66, 0, 4.38, 0.14, sy + 1.3, 0.62, "+x", _fm)
                    _tex_box(-sx / 2 - 0.66, 0, 4.38, 0.14, sy + 1.3, 0.62, "-x", _fm)
                if "fuel_price" in SIGN_TEX:
                    # Tall price pylon at the road-side corner.
                    _pxx, _pyy = sx * 0.62, front_sign * (sy * 0.72)
                    _local_box(tmp, _pxx, _pyy, 0, 0.28, 0.28, 8.6, "trim_arch", "concrete_wall", 1)
                    _tex_box(_pxx, _pyy + front_sign * 0.35, 7.3, 3.6, 0.18, 3.2,
                             "+y" if front_sign > 0 else "-y", SIGN_TEX["fuel_price"])
            elif front_axis == "y":
                _local_box(tmp, 0, front_sign * (sy / 2 + 0.62), 4.35, sx + 1.3, 0.14, 0.62,
                           "trim_roads", "asphalt_plain", sign_idx)
            else:
                _local_box(tmp, front_sign * (sx / 2 + 0.62), 0, 4.35, 0.14, sy + 1.3, 0.62,
                           "trim_roads", "asphalt_plain", sign_idx)
            if bid == 642668745:
                # SV: two center columns on the pump island + white pumps,
                # recessed canopy lights on the white underside.
                for px_off in (-sx * 0.22, sx * 0.22):
                    _local_box(tmp, px_off, 0, 0, 0.45, 0.45, 4.35, "trim_arch", "concrete_wall", 1)
                    _local_box(tmp, px_off, 0, 0.0, 0.7, 2.6, 0.18, "trim_arch", "concrete_wall", 1)
                    for _py_off in (-0.62, 0.62):
                        _local_box(tmp, px_off, _py_off, 0.18, 0.55, 0.95, 1.25, "trim_roads", "asphalt_plain", M_YELLOW)
                        _local_box(tmp, px_off, _py_off, 1.43, 0.6, 1.0, 0.16, "trim_roads", "asphalt_plain", M_DARK)
                        _local_box(tmp, px_off, _py_off, 0.95, 0.59, 0.5, 0.35, "trim_roads", "asphalt_plain", M_DARK)
                _disc_i = 0
                for _lx in (-sx * 0.22, 0.0, sx * 0.22):
                    for _ly in (-sy * 0.28, sy * 0.28):
                        _wx = cx + _lx * ca - _ly * sa
                        _wy = cy + _lx * sa + _ly * ca
                        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.34, depth=0.07,
                                                            location=(_wx, _wy, cz + 3.97))
                        _disc = bpy.context.active_object
                        _disc.name = f"LotUS72_ShellDisc_{_disc_i}"
                        _disc.data.materials.append(_under_mat)
                        for _uc in list(_disc.users_collection):
                            _uc.objects.unlink(_disc)
                        col.objects.link(_disc)
                        _disc_i += 1
            else:
                for ix in (-sx / 2 + 1.2, sx / 2 - 1.2):
                    for iy in (-sy / 2 + 1.2, sy / 2 - 1.2):
                        _local_box(tmp, ix, iy, 0, 0.35, 0.35, 4.4, "trim_arch", "concrete_wall", 1)
                for px_off in (-sx * 0.25, sx * 0.25):
                    _local_box(tmp, px_off, 0, 0, 0.5, 1.6, 1.15, "trim_roads", "asphalt_plain", M_DARK)
        else:
            if is_motel:
                wall_h = 6.6
            elif is_retail:
                wall_h = max(4.2, min(6.0, 3.2 * int(b.get("levels") or 1) + 1.4))
            elif is_garages:
                wall_h = 3.4
            else:
                wall_h = 3.4
            if is_retail or is_motel:
                wall_tile = ("brick_red", "brick_tan", "concrete_wall")[hsh % 3]
            elif is_garages:
                wall_tile = "concrete_wall"
            else:
                wall_tile = ("siding_white", "siding_gray", "brick_tan")[hsh % 3]
            wall_h = WALL_H_OVERRIDE.get(bid, wall_h)
            wall_tile = WALL_TILE_OVERRIDE.get(bid, wall_tile)
            if is_residential and max(sx, sy) > 15:
                # AF-036 hero mirror (e.g. 642670938 25.6x10.3, Tier1-skipped
                # as US-72 frontage): cap to 14.5x10. front_axis stays from
                # uncapped scoring; face/half recomputed so _face_box, pad
                # and apron below align to the capped walls.
                sx, sy = min(sx, 14.5), min(sy, 10.0)
                if bid == 642670938:
                    sx, sy = min(sx, 12.0), min(sy, 9.0)  # R30 #8: SV length at us72e_yaw180 (was capped 14.5)
                face_len, half_norm = (sx, sy / 2) if front_axis == "y" else (sy, sx / 2)
            _local_box(tmp, 0, 0, -0.3, sx + 0.2, sy + 0.2, 0.55, "trim_arch", "concrete_wall", 1)
            _local_box(tmp, 0, 0, 0, sx, sy, wall_h, "trim_arch", wall_tile, 1)
            if is_residential or is_motel:
                _add_gable_roof(tmp, 0, 0, wall_h, sx + 0.7, sy + 0.7, 2.3,
                                "trim_arch", "roof_shingle", 1, gable_tile_id=wall_tile)
            else:
                _roof_tile = "concrete_wall" if bid in PARAPET_WHITE_IDS else "roof_metal"
                if bid in PARAPET_WHITE_IDS:
                    # Tall white fascia band wrapping the wall top (SV strip).
                    _local_box(tmp, 0, 0, wall_h - 1.35, sx + 0.06, sy + 0.06, 1.35,
                               "trim_arch", "concrete_wall", 1)
                _local_box(tmp, 0, 0, wall_h, sx + 0.35, sy + 0.35, 0.2, "trim_arch", _roof_tile, 1)
                # Parapet rim (tall white band on the SV-verified north strip).
                _rim_tile = "concrete_wall" if bid in PARAPET_WHITE_IDS else wall_tile
                _rim_h = (0.9 + (bid % 3) * 0.22) if bid in PARAPET_WHITE_IDS else 0.55
                _local_box(tmp, 0, sy / 2 + 0.08, wall_h, sx + 0.35, 0.18, _rim_h, "trim_arch", _rim_tile, 1)
                _local_box(tmp, 0, -sy / 2 - 0.08, wall_h, sx + 0.35, 0.18, _rim_h, "trim_arch", _rim_tile, 1)
                _local_box(tmp, sx / 2 + 0.08, 0, wall_h, 0.18, sy + 0.35, _rim_h, "trim_arch", _rim_tile, 1)
                _local_box(tmp, -sx / 2 - 0.08, 0, wall_h, 0.18, sy + 0.35, _rim_h, "trim_arch", _rim_tile, 1)
                # Rooftop HVAC units (deterministic per building).
                for hi in range(1 + hsh % 3):
                    hx = sx * 0.22 * ((hi % 2) * 2 - 1) + (hsh % 5 - 2) * 1.3
                    hy = sy * 0.2 * ((hi // 2) * 2 - 1) if hi >= 2 else sy * 0.18
                    _local_box(tmp, hx, hy, wall_h + 0.2, 1.8 + hsh % 2, 1.4, 0.85,
                               "trim_roads", "asphalt_plain", M_HVAC)
            # Front-face details.
            def _face_box(along, out, z, wdt, dep, hgt, atlas, tile, mat_idx):
                if front_axis == "y":
                    _local_box(tmp, along, front_sign * (sy / 2 + out), z, wdt, dep, hgt, atlas, tile, mat_idx)
                else:
                    _local_box(tmp, front_sign * (sx / 2 + out), along, z, dep, wdt, hgt, atlas, tile, mat_idx)

            def _textured_box(buf, ccx, ccy, ccz, sx_, sy_, sz_, front, mat_idx):
                """Axis-aligned box; the named front face (+x/-x/+y/-y) gets
                full 0..1 UVs (readable sign texture), other faces dummy UVs."""
                hx, hy, hz = sx_ / 2, sy_ / 2, sz_ / 2
                base = len(buf.verts)
                for (dx, dy, dz) in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz),
                                     (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz),
                                     (hx, hy, hz), (-hx, hy, hz)):
                    buf.verts.append((ccx + dx, ccy + dy, ccz + dz))
                fronts = {"+y": (2, 3, 7, 6), "-y": (0, 1, 5, 4),
                          "+x": (1, 2, 6, 5), "-x": (3, 0, 4, 7)}
                for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6),
                          (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
                    uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] \
                        if fronts.get(front) == f else [(0.0, 0.0)] * 4
                    buf.faces.append(tuple(base + v for v in f))
                    buf.uvs.append(uv)
                    buf.mat_indices.append(mat_idx)

            def _face_sign(along, out, z, wdt, hgt, mat_idx):
                """Textured sign board proud of the front face (like _face_box)."""
                if front_axis == "y":
                    _textured_box(tmp, along, front_sign * (sy / 2 + out), z + hgt / 2,
                                  wdt, 0.18, hgt, "+y" if front_sign > 0 else "-y", mat_idx)
                else:
                    _textured_box(tmp, front_sign * (sx / 2 + out), along, z + hgt / 2,
                                  0.18, wdt, hgt, "+x" if front_sign > 0 else "-x", mat_idx)

            if is_retail or is_motel:
                band_w = face_len * 0.72
                if bid != 642668741:  # SV: grey building road face is BLANK (red stripe only)
                    _face_box(0, 0.06, 0.3, band_w, 0.14, 2.6, "trim_arch", "window_storefront", 1)
                    # Mullions + entry door.
                    n_mull = max(2, int(band_w // 3.0))
                    for mi in range(n_mull + 1):
                        ma = -band_w / 2 + band_w * mi / n_mull
                        _face_box(ma, 0.10, 0.3, 0.14, 0.10, 2.6, "trim_arch", "concrete_wall", 1)
                    _face_box(band_w * 0.18, 0.11, 0.3, 1.2, 0.10, 2.3, "trim_roads", "asphalt_plain", M_DARK)
                if wall_h >= 4.0:
                    if bid == 642668743:
                        # Market (SV-verified): dark fascia + DG Market sign,
                        # tan awning strip, Coca-Cola panel at the west end.
                        _face_box(0, 0.10, 2.95, face_len * 0.98, 0.18, 1.5,
                                  "trim_roads", "asphalt_plain", M_DARK)
                        if "discount_store" in SIGN_TEX:
                            _face_sign(-face_len * 0.28, 0.16, 3.05, 22.0, 1.9, SIGN_TEX["discount_store"])
                        else:
                            _face_box(0, 0.16, 3.35, face_len * 0.42, 0.10, 0.7,
                                      "trim_roads", "asphalt_plain", M_SIGN0 + 3)
                        _face_box(0, 1.6, 2.92, face_len * 0.98, 3.2, 0.18,
                                  "trim_roads", "asphalt_plain", M_AWNING)
                        for _ap in (-0.4, -0.2, 0.0, 0.2, 0.4):
                            _face_box(face_len * _ap, 3.1, 0, 0.12, 0.12, 2.92,
                                      "trim_arch", "concrete_wall", 1)
                        if "soda_panel" in SIGN_TEX:
                            _face_sign(-face_len * 0.30, 0.24, 0.35, 12.0, 3.0, SIGN_TEX["soda_panel"])
                    elif bid == 642669329 and "grocery_market" in SIGN_TEX:
                        _face_sign(0, 0.10, 3.2, min(face_len * 0.4, 17.0), 1.3, SIGN_TEX["grocery_market"])
                        # Pilaster breaks across the 183 m mega-box south wall
                        # (reads as separate bays from west/downtown views).
                        for _pil in range(-2, 3):
                            _face_box(_pil * face_len * 0.18, 0.09, 0.3, 1.1, 0.16, wall_h - 0.6,
                                      "trim_arch", "concrete_wall", 1)
                    elif bid == 642668746 and "fuel_store" in SIGN_TEX:
                        _face_sign(0, 0.10, 3.15, face_len * 0.5, 0.85, SIGN_TEX["fuel_store"])
                        _face_box(0, 0.08, 3.55, face_len * 0.98, 0.08, 0.5,
                                  "trim_roads", "asphalt_plain", M_YELLOW)  # yellow band
                    elif bid == 646104341 and "insurance" in SIGN_TEX:
                        _face_sign(0, 0.10, 3.15, face_len * 0.55, 0.85, SIGN_TEX["insurance"])
                    elif bid == 646104306 and "nails_salon" in SIGN_TEX:
                        _face_sign(0, 0.10, 3.15, face_len * 0.55, 0.85, SIGN_TEX["nails_salon"])
                    else:
                        _sign_idx = M_SIGN0 + SIGN_COLOR_OVERRIDE.get(bid, hsh % 5)
                        _sign_w = 0.35 if bid == 642669329 else 0.8
                        _sign_h = 0.6 if bid == 642669329 else 0.85
                        _face_box(0, 0.10, 3.15, face_len * _sign_w, 0.16, _sign_h,
                                  "trim_roads", "asphalt_plain", _sign_idx)
                if bid == 642668741:
                    # Grey building with thin red stripe (SV south view).
                    _face_box(0, 0.08, 2.75, face_len * 0.98, 0.08, 0.35,
                              "trim_roads", "asphalt_plain", M_SIGN0 + 0)
                if bid == 646104208:
                    # Advance Auto: red trim stripe under the parapet (SV west).
                    _face_box(0, 0.08, 3.3, face_len * 0.98, 0.08, 0.4,
                              "trim_roads", "asphalt_plain", M_SIGN0 + 0)
                if bid == 642668791:
                    _face_box(0, 0.08, 3.3, face_len * 0.98, 0.08, 0.5,
                              "trim_roads", "asphalt_plain", M_SIGN0 + 0)  # red band
                if "mcdonald" in name_l and "grill_pylon" in SIGN_TEX:
                    # Original grill pylon at the lot front corner (burger
                    # silhouette, no chain arches).
                    # textured on BOTH faces (back reads black otherwise).
                    _face_box(face_len * -0.42, half_norm + 6.0, 0, 0.3, 0.3, 7.5,
                              "trim_arch", "concrete_wall", 1)
                    _face_sign(face_len * -0.42, half_norm + 6.0, 5.6, 4.2, 2.1, SIGN_TEX["grill_pylon"])
                    if front_axis == "y":
                        _textured_box(tmp, face_len * -0.42, front_sign * (half_norm + 6.0), 6.65,
                                      4.2, 0.18, 2.1, "-y" if front_sign > 0 else "+y",
                                      SIGN_TEX["grill_pylon"])
                    else:
                        _textured_box(tmp, front_sign * (half_norm + 6.0), face_len * -0.42, 6.65,
                                      0.18, 4.2, 2.1, "-x" if front_sign > 0 else "+x",
                                      SIGN_TEX["grill_pylon"])
                if is_gas and bid != 642668746:
                    # Forecourt canopy on columns + pump islands (Shell store
                    # excluded: its pumps live under canopy record 642668745).
                    can_dep = 7.0
                    _face_box(0, can_dep / 2 + 0.3, 4.5, face_len * 0.9, can_dep, 0.45,
                              "trim_arch", "roof_metal", 1)
                    for ca_off in (-face_len * 0.4, face_len * 0.4):
                        _face_box(ca_off, can_dep + 0.1, 0, 0.35, 0.35, 4.5,
                                  "trim_arch", "concrete_wall", 1)
                    for pa_off in (-face_len * 0.2, face_len * 0.2):
                        _face_box(pa_off, can_dep * 0.55, 0, 0.5, 1.8, 1.15,
                                  "trim_roads", "asphalt_plain", M_DARK)
                if is_motel:
                    # Exterior corridor/balcony along the road face.
                    _face_box(0, 0.9, 3.05, face_len * 0.96, 1.8, 0.18,
                              "trim_roads", "sidewalk_concrete", 0)
                    _face_box(0, 1.72, 3.2, face_len * 0.96, 0.08, 0.95,
                              "trim_roads", "asphalt_plain", M_DARK)
                    for da in range(-2, 3):
                        _face_box(da * face_len * 0.18, 0.10, 0.15, 1.0, 0.10, 2.1,
                                  "trim_roads", "asphalt_plain", M_DARK)
            elif is_garages or bid in GARAGE_DOOR_IDS:
                n_doors = 3 if bid in GARAGE_DOOR_IDS else 2
                for di in range(n_doors):
                    da = (di - (n_doors - 1) / 2) * min(3.4, face_len * 0.3)
                    _face_box(da, 0.06, 0.15, 2.6, 0.12, 2.4, "trim_arch", "concrete_wall", 1)
                _face_box(face_len * 0.32, 0.10, 0.15, 1.0, 0.10, 2.2,
                          "trim_roads", "asphalt_plain", M_DARK)
            else:  # residential-kind houses along US-72 west/east
                _face_box(-face_len * 0.22, 0.07, 0.35, 1.05, 0.12, 2.15,
                          "trim_roads", "asphalt_plain", M_DARK)
                for wa in (-face_len * 0.38, face_len * 0.05, face_len * 0.34):
                    _face_box(wa, 0.07, 1.15, 1.25, 0.12, 1.35, "trim_arch", "window_residential", 1)
                # Porch slab + flat porch roof on posts.
                _face_box(0, 1.0, 0.02, face_len * 0.8, 2.0, 0.16, "trim_roads", "sidewalk_concrete", 0)
                _face_box(0, 1.1, 2.55, face_len * 0.85, 2.2, 0.12, "trim_arch", "roof_shingle", 1)
                for pa_ in (-face_len * 0.36, face_len * 0.36):
                    _face_box(pa_, 1.95, 0, 0.16, 0.16, 2.55, "trim_arch", "concrete_wall", 1)

        # Parking pad: terrain-conforming grid (flat boxes bury on slopes —
        # SV round-2 showed pads sunk under grass with cars floating).
        pad_tile = "asphalt_plain"  # AF-100: residential concrete pads read as white slabs; all pads asphalt
        _fu0, _fv0, _fu1, _fv1 = get_uv_rect("trim_roads", pad_tile)
        if front_axis == "y":
            _lx0, _lx1 = -pad_w / 2, pad_w / 2
            _ly0, _ly1 = front_sign * (sy / 2), front_sign * (sy / 2 + pad_depth)
        else:
            _lx0, _lx1 = front_sign * (sx / 2), front_sign * (sx / 2 + pad_depth)
            _ly0, _ly1 = -pad_w / 2, pad_w / 2
        if is_canopy:
            # Forecourt pad continues under the open canopy (SV concrete).
            if front_axis == "y":
                _ly0 = front_sign * (-sy / 2 - 1.5)
            else:
                _lx0 = front_sign * (-sx / 2 - 1.5)
        _na = max(2, int(abs(_lx1 - _lx0) // 5))
        _nb = max(2, int(abs(_ly1 - _ly0) // 5))
        _grid = []
        for _ia in range(_na + 1):
            _row = []
            for _ib in range(_nb + 1):
                _lx = _lx0 + (_lx1 - _lx0) * _ia / _na
                _ly = _ly0 + (_ly1 - _ly0) * _ib / _nb
                _wx = cx + _lx * ca - _ly * sa
                _wy = cy + _lx * sa + _ly * ca
                _row.append((_wx, _wy, sampler.sample(_wx, _wy) + (0.22 if is_canopy else 0.07)))
            _grid.append(_row)
        _gbase = len(detail.verts)
        for _row in _grid:
            detail.verts.extend(_row)
        _stride = _nb + 1
        for _ia in range(_na):
            for _ib in range(_nb):
                _p00, _p10 = _grid[_ia][_ib], _grid[_ia + 1][_ib]
                _p11, _p01 = _grid[_ia + 1][_ib + 1], _grid[_ia][_ib + 1]
                _e1 = (_p10[0] - _p00[0], _p10[1] - _p00[1])
                _e2 = (_p11[0] - _p00[0], _p11[1] - _p00[1])
                _ai = _gbase + _ia * _stride + _ib
                if _e1[0] * _e2[1] - _e1[1] * _e2[0] >= 0:
                    detail.faces.append((_ai, _ai + _stride, _ai + _stride + 1, _ai + 1))
                else:
                    detail.faces.append((_ai, _ai + 1, _ai + _stride + 1, _ai + _stride))
                detail.uvs.append([(_fu0, _fv0), (_fu1, _fv0), (_fu1, _fv1), (_fu0, _fv1)])
                detail.mat_indices.append(0)
        _append_transformed(detail, tmp, (cx, cy, cz), ang)

        # Drive apron: road edge -> pad front edge (terrain-following ribbon;
        # TL profile is >25 m away everywhere on US-72, so _drive_base_z uses
        # its raw-ground fallback).
        road_edge = (rpx - fwx * 8.3, rpy - fwy * 8.3)
        if front_axis == "y":
            plx, ply = 0.0, front_sign * (sy / 2 + pad_depth)
        else:
            plx, ply = front_sign * (sx / 2 + pad_depth), 0.0
        pad_edge = (cx + plx * ca - ply * sa, cy + plx * sa + ply * ca)
        mid = ((road_edge[0] + pad_edge[0]) / 2, (road_edge[1] + pad_edge[1]) / 2)
        # AF-100: skip aprons whose road end lands within 18 m of a pano —
        # end-on drive ribbons fan across the frame (642670938 at us72e).
        # R28 #9: GLB probe (rogersville_skate_world.glb, LotUS72_Details
        # Mat_Trim_Roads faces x3070-3082, y-2929..-2960, z~-8.7) shows
        # 938's apron ribbon still built: its road_edge lands 21.7 m from
        # the us72e pano (3097.1,-2921.5), past the 18 m skip — the grey
        # slab fanning SW across us72e_yaw270's left foreground. Widen
        # the skip to 30 m (pad itself, 16x10 at ~28 m SW, stays).
        if not _near_pano(road_edge[0], road_edge[1], 30.0):
            _add_drive_ribbon(detail, [road_edge, mid, pad_edge], 5.0, 7.0, sampler, tl_prof, 0)
        built += 1

    # --- US-72 utility pole line (south side) + wires (SV 360-verified:
    # poles with 3 sagging wires dominate the south verge in every view) ---
    pole_buf = MeshBuffer()

    def _box_rot_d(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp2 = MeshBuffer()
        _add_box(tmp2, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(pole_buf, tmp2, (cx, cy, cz), rot_z)

    def _beam_d(p1, p2, thick, mat_idx):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        tmp2 = MeshBuffer()
        _add_box(tmp2, 0.0, 0.0, 0.0, math.hypot(dx, dy), thick, thick,
                 "trim_roads", "asphalt_plain", mat_idx)
        _append_transformed(pole_buf, tmp2,
                            ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2,
                             (p1[2] + p2[2]) / 2 - thick / 2), math.atan2(dy, dx))

    lat0_u, lon0_u = osm["origin"]["lat"], osm["origin"]["lon"]
    # Chain US-72 ways west->east by concatenating way geometries in order
    # (greedy nearest-neighbor chaining broke at a >120 m way gap and only
    # covered half the corridor in the SV round-1 build).
    _us72_ways = []
    for r in osm["roads"]:
        if "united states highway 72" in (r.get("name") or "").lower():
            _pts_w = [latlon_to_meters(c[0], c[1], lat0_u, lon0_u) for c in r["coords"]]
            if len(_pts_w) >= 2:
                _us72_ways.append((min(p[0] for p in _pts_w), _pts_w))
    _us72_ways.sort(key=lambda t: t[0])
    _ordered: list[tuple[float, float]] = []
    for _mx, _pts_w in _us72_ways:
        if _ordered and math.hypot(_pts_w[-1][0] - _ordered[-1][0],
                                    _pts_w[-1][1] - _ordered[-1][1]) < \
                math.hypot(_pts_w[0][0] - _ordered[-1][0], _pts_w[0][1] - _ordered[-1][1]):
            _pts_w = list(reversed(_pts_w))
        for _p in _pts_w:
            if not (FOCUS_RECT[0] - 80 <= _p[0] <= FOCUS_RECT[1] + 80):
                continue
            if not _ordered or math.hypot(_p[0] - _ordered[-1][0], _p[1] - _ordered[-1][1]) > 3.0:
                _ordered.append(_p)
    if _ordered and _ordered[0][0] > _ordered[-1][0]:
        _ordered.reverse()
    _arc = [0.0]
    for a, b in zip(_ordered, _ordered[1:]):
        _arc.append(_arc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def _at_us72_arc(t):
        import bisect as _bis
        i = max(0, min(len(_arc) - 2, _bis.bisect_right(_arc, t) - 1))
        seg = _arc[i + 1] - _arc[i] or 1.0
        tt = (t - _arc[i]) / seg
        ax, ay = _ordered[i]
        bx, by = _ordered[i + 1]
        return (ax + (bx - ax) * tt, ay + (by - ay) * tt, bx - ax, by - ay)

    pole_tops = []
    _median_chains_u = _us72_median_chains(osm, lat0_u, lon0_u)
    _s = 40.0
    while _s < _arc[-1] - 25.0:
        px_u, py_u, dx_u, dy_u = _at_us72_arc(_s)
        ln_u = math.hypot(dx_u, dy_u) or 1.0
        nx_u, ny_u = dy_u / ln_u, -dx_u / ln_u   # south of eastward travel
        ox_u, oy_u = px_u + nx_u * 12.0, py_u + ny_u * 12.0
        if _in_us72_median(ox_u, oy_u, _median_chains_u):
            _s += 48.0  # zigzag chain runs the north carriageway: 12 m south
            continue  # lands in the median gap (r20 bl_us72w_yaw270 pole)
        if math.hypot(ox_u - 3097.1, oy_u + 2921.5) < 20.0:
            _s += 48.0  # AF-035: this station lands ~6.5 m from the us72e pano (cropped huge, yaw90 right); skip it (the >85 m wire-gap rule drops the wires across the gap)
            continue
        if _near_pano(ox_u, oy_u, 15.0):
            _s += 48.0  # R23: pano keep-out for the pole line (AF-060/061)
            continue
        if not any(math.hypot(ox_u - r2["cx"], oy_u - r2["cy"]) < max(r2["sx"], r2["sy"]) / 2 + 2.5
                   for r2 in records):
            gz_u = sampler.sample(ox_u, oy_u) - 0.2
            rot_u = math.atan2(dy_u, dx_u)
            _box_rot_d(ox_u, oy_u, gz_u, 0.36, 0.36, 9.5, rot_u, "trim_arch", "wood_deck", 1)
            _box_rot_d(ox_u, oy_u, gz_u + 8.9, 2.4, 0.13, 0.15, rot_u + math.pi / 2,
                       "trim_arch", "wood_deck", 1)
            _box_rot_d(ox_u, oy_u, gz_u + 8.1, 1.6, 0.12, 0.13, rot_u + math.pi / 2,
                       "trim_arch", "wood_deck", 1)
            if len(pole_tops) % 5 == 0:
                _box_rot_d(ox_u + nx_u * 0.5, oy_u + ny_u * 0.5, gz_u + 7.2, 0.7, 0.7, 1.15,
                           rot_u, "trim_roads", "asphalt_plain", M_DARK)
            pole_tops.append(((ox_u, oy_u, gz_u + 9.35),
                              (ox_u + nx_u * 0.95, oy_u + ny_u * 0.95, gz_u + 9.05),
                              (ox_u - nx_u * 0.95, oy_u - ny_u * 0.95, gz_u + 9.05),
                              (ox_u + nx_u * 0.65, oy_u + ny_u * 0.65, gz_u + 8.2),
                              (ox_u - nx_u * 0.65, oy_u - ny_u * 0.65, gz_u + 8.2),
                              (ox_u + nx_u * 0.5, oy_u + ny_u * 0.5, gz_u + 9.5),
                              (ox_u - nx_u * 0.5, oy_u - ny_u * 0.5, gz_u + 9.5)))
        _s += 48.0
    # Manual pole just SE of the 16060 AL-2 pano (SV south view foreground
    # pole at ~15 m) — the 48 m arc spacing phase misses it.
    _mpx, _mpy = 2070.0, -2614.0
    _mgz = sampler.sample(_mpx, _mpy) - 0.2
    _box_rot_d(_mpx, _mpy, _mgz, 0.36, 0.36, 9.5, 0.0, "trim_arch", "wood_deck", 1)
    _box_rot_d(_mpx, _mpy, _mgz + 8.9, 0.13, 2.4, 0.15, 0.0, "trim_arch", "wood_deck", 1)
    _box_rot_d(_mpx, _mpy, _mgz + 8.1, 0.12, 1.6, 0.13, 0.0, "trim_arch", "wood_deck", 1)
    pole_tops.append(((_mpx, _mpy, _mgz + 9.35),
                      (_mpx, _mpy - 0.95, _mgz + 9.05), (_mpx, _mpy + 0.95, _mgz + 9.05),
                      (_mpx, _mpy - 0.65, _mgz + 8.2), (_mpx, _mpy + 0.65, _mgz + 8.2),
                      (_mpx, _mpy - 0.5, _mgz + 9.5), (_mpx, _mpy + 0.5, _mgz + 9.5)))
    pole_tops.sort(key=lambda t: t[0][0])
    for a3, b3 in zip(pole_tops, pole_tops[1:]):
        if math.hypot(b3[0][0] - a3[0][0], b3[0][1] - a3[0][1]) > 85.0:
            continue
        for _wi in range(7):
            _a, _b = a3[_wi], b3[_wi]
            _mid = ((_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2, (_a[2] + _b[2]) / 2 - 0.85)
            _beam_d(_a, _mid, 0.04, M_DARK)
            _beam_d(_mid, _b, 0.04, M_DARK)

    # --- Parking-lot light poles (SV: tall lot lights in strip/market lots) ---
    for (lx_u, ly_u, arm_dir) in [(2050.0, -2548.0, -1), (2190.0, -2548.0, -1),
                                  (2095.0, -2662.0, 1), (2180.0, -2662.0, 1),
                                  (2252.0, -2670.0, 1), (2470.0, -2692.0, -1)]:
        gz_l = sampler.sample(lx_u, ly_u)
        _box_rot_d(lx_u, ly_u, gz_l, 0.18, 0.18, 8.5, 0.0, "trim_roads", "asphalt_plain", M_DARK)
        _box_rot_d(lx_u, ly_u + arm_dir * 0.85, gz_l + 8.3, 0.12, 1.7, 0.12, 0.0,
                   "trim_roads", "asphalt_plain", M_DARK)
        _box_rot_d(lx_u, ly_u + arm_dir * 1.7, gz_l + 8.22, 0.75, 0.32, 0.16, 0.0,
                   "trim_roads", "asphalt_plain", M_DARK)

    # --- Traffic signals at Wheeler St junction (SV Shell views) ---
    _js = None
    _s2 = 0.0
    while _s2 < _arc[-1]:
        _pxj, _pyj, _dxj, _dyj = _at_us72_arc(_s2)
        if abs(_pxj - 2293.0) < 4.0:
            _js = (_pxj, _pyj, _dxj, _dyj)
            break
        _s2 += 4.0
    if _js is not None:
        _jx, _jy, _jdx, _jdy = _js
        _jln = math.hypot(_jdx, _jdy) or 1.0
        _jnx, _jny = _jdy / _jln, -_jdx / _jln  # south normal
        for _sgn_side, _along in ((1, 16.0), (-1, -16.0)):
            _spx = _jx + _jdx / _jln * _along + _jnx * _sgn_side * 11.0
            _spy = _jy + _jdy / _jln * _along + _jny * _sgn_side * 11.0
            _sgz = sampler.sample(_spx, _spy) - 0.2
            _box_rot_d(_spx, _spy, _sgz, 0.3, 0.3, 6.8, 0.0, "trim_roads", "asphalt_plain", M_DARK)
            _hx, _hy = _spx - _jnx * _sgn_side * 8.0, _spy - _jny * _sgn_side * 8.0
            _box_rot_d((_spx + _hx) / 2, (_spy + _hy) / 2, _sgz + 6.48,
                       math.hypot(_hx - _spx, _hy - _spy), 0.14, 0.14,
                       math.atan2(_hy - _spy, _hx - _spx), "trim_roads", "asphalt_plain", M_DARK)
            _box_rot_d(_hx, _hy, _sgz + 5.3, 0.6, 0.38, 1.4, math.atan2(_jdy, _jdx),
                       "trim_roads", "asphalt_plain", M_DARK)
            for _li, _lmat in enumerate((M_SIGN0 + 0, M_YELLOW, M_SIGN0 + 3)):
                _box_rot_d(_hx + _jnx * _sgn_side * 0.28, _hy + _jny * _sgn_side * 0.28,
                           _sgz + 5.42 + _li * 0.44, 0.27, 0.12, 0.3, math.atan2(_jdy, _jdx),
                           "trim_roads", "asphalt_plain", _lmat)

    # --- Sign pylons: Advance Auto (red, SV west view) + Foodland (white) ---
    for (px_s, py_s, sign_idx, sign_w) in [(2008.0, -2588.0, M_SIGN0 + 0, 5.2),
                                           (2058.0, -2558.0, M_SIGN0 + 2, 3.0)]:
        gz_s = sampler.sample(px_s, py_s)
        _box_rot_d(px_s, py_s, gz_s, 0.28, 0.28, 8.4, 0.0, "trim_arch", "concrete_wall", 1)
        if px_s == 2008.0 and "auto_parts" in SIGN_TEX:
            _textured_box(detail, px_s + 0.13, py_s, gz_s + 7.35, 0.22, sign_w, 1.7,
                          "+x", SIGN_TEX["auto_parts"])
            _textured_box(detail, px_s - 0.13, py_s, gz_s + 7.35, 0.22, sign_w, 1.7,
                          "-x", SIGN_TEX["auto_parts"])
        else:
            _box_rot_d(px_s, py_s, gz_s + 6.55, 0.22, sign_w, 1.7, 0.0,
                       "trim_roads", "asphalt_plain", sign_idx)

    # --- Route shield + speed limit signs (SV yaw110: 207/72 shields ahead) ---
    for (sx_s, sy_s, tile_s, bh) in [(2118.0, -2622.0, "us72_shield", 3.1),
                                     (2125.5, -2622.0, "speed_limit", 2.9),
                                     (2262.0, -2662.0, "us72_shield", 3.1),
                                     (2269.5, -2662.0, "speed_limit", 2.9)]:
        gz_s2 = sampler.sample(sx_s, sy_s)
        _box_rot_d(sx_s, sy_s, gz_s2, 0.08, 0.08, bh, 0.0, "trim_arch", "concrete_wall", 1)
        _box_rot_d(sx_s, sy_s, gz_s2 + bh - 0.58, 0.06, 1.15, 1.15, 0.0,
                   "trim_signs", tile_s, 2)

    # --- Parking stall paint (aligned with the car rows below) ---
    def _stall_lines(x0, x1, y0, y1, step):
        _n = int((x1 - x0) // step)
        for _k in range(_n + 1):
            _lx = x0 + _k * step
            _base = len(detail.verts)
            for _t in (0.0, 0.33, 0.66, 1.0):
                _yy = y0 + (y1 - y0) * _t
                detail.verts.append((_lx - 0.09, _yy, sampler.sample(_lx, _yy) + 0.10))
                detail.verts.append((_lx + 0.09, _yy, sampler.sample(_lx, _yy) + 0.10))
            for _i in range(3):
                _a = _base + _i * 2
                detail.faces.append((_a, _a + 1, _a + 3, _a + 2))
                detail.uvs.append([(0.0, 0.0)] * 4)
                detail.mat_indices.append(M_LINEU)

    _stall_lines(2066.0, 2126.0, -2568.0, -2546.0, 5.4)
    _stall_lines(2092.0, 2142.0, -2676.0, -2656.0, 5.4)

    # Turn-arrow pavement marking west of the pano (SV yaw270). Height from
    # the actual US-72 road profile (raw DEM can sit >1 m under the ribbon).
    _us72_prof = smooth_road_profile(_ordered, sampler, min_road_z=-32.1 + 0.35)

    def _road_z_at(_x, _y):
        _bd, _bz = 1e18, 0.0
        for _px3, _py3, _pz3 in _us72_prof:
            _d = math.hypot(_px3 - _x, _py3 - _y)
            if _d < _bd:
                _bd, _bz = _d, _pz3
        return _bz + 0.08 + 1.20

    _arrow_pts = [(2015.0, -2556.65), (2000.0, -2556.65), (2000.0, -2558.3),
                  (1992.0, -2557.1), (2000.0, -2554.1), (2000.0, -2555.75),
                  (2015.0, -2555.75)]
    _ab = len(detail.verts)
    for _ax, _ay in _arrow_pts:
        detail.verts.append((_ax, _ay, _road_z_at(_ax, _ay)))
    for _af in ((_ab, _ab + 6, _ab + 5, _ab + 1), (_ab + 1, _ab + 3, _ab + 2),
                (_ab + 1, _ab + 4, _ab + 3)):
        detail.faces.append(_af)
        detail.uvs.append([(0.0, 0.0)] * len(_af))
        detail.mat_indices.append(M_LINEU)

    # Lot props: dumpsters behind the market, yellow bollards at
    # storefronts, mailbox at the pano corner (SV yaw180 foreground).
    for (_dx, _dy) in [(2118.0, -2718.0), (2148.0, -2718.0)]:
        _gz = sampler.sample(_dx, _dy)
        _box_rot_d(_dx, _dy, _gz, 2.2, 1.1, 1.3, 0.0, "trim_roads", "asphalt_plain", M_DUMP)
        _box_rot_d(_dx, _dy, _gz + 1.3, 2.3, 1.15, 0.12, 0.0, "trim_roads", "asphalt_plain", M_DARK)
    for (_bx, _by) in [(2102.0, -2668.0), (2126.0, -2668.0), (2052.0, -2628.0)]:
        _box_rot_d(_bx, _by, sampler.sample(_bx, _by), 0.18, 0.18, 0.9, 0.0,
                   "trim_roads", "asphalt_plain", M_YELLOW)
    _mbx, _mby = 2090.0, -2608.0
    _mgz2 = sampler.sample(_mbx, _mby)
    _box_rot_d(_mbx, _mby, _mgz2, 0.09, 0.09, 1.0, 0.0, "trim_arch", "wood_deck", 1)
    _box_rot_d(_mbx, _mby, _mgz2 + 1.0, 0.55, 0.28, 0.28, 0.0,
               "trim_roads", "asphalt_plain", M_DARK)

    _lot_obj = mesh_buffer_to_object("LotUS72_Details", detail, materials, col)
    # Smooth-shade pad/apron faces (mat 0): flat 5 m grid facets read as
    # plank striping across the lots in close views.
    for _poly in _lot_obj.data.polygons:
        if _poly.material_index == 0:
            _poly.use_smooth = True
    if pole_buf.faces:
        _pole_obj = mesh_buffer_to_object("LotUS72_Poles", pole_buf, materials, col)
        _pole_obj.visible_shadow = False  # wire/pole shadows streaked the lots (critic)
    # --- Parked cars in the downtown lots (SV 360: lots are full) ---
    # Compact variant of build_stage_imported_assets._import_car: recolor +
    # glasshouse shell (lights/bumpers omitted at lot viewing distances).
    asset_dir_u = project_root / "assets" / "imported"
    car_count = 0

    car_buf = MeshBuffer()

    def _us72_car(filename, tag, px, py, heading_deg, rgb):
        """Parked car from the procedural archetype fleet (vehicles.py).

        Legacy Kenney filenames map to archetypes (sedan/truck/suv ->
        sedan/pickup/suv); same models are reused wherever the same
        vehicle type appears (user direction)."""
        nonlocal car_count
        kind = {"sedan.glb": "sedan", "truck.glb": "pickup", "suv.glb": "suv"}.get(filename, filename)
        body_idx = len(materials)
        materials.append(_make_solid_material(f"Mat_US72Car_{tag}", (*rgb, 1.0), 0.45))
        vbuf = build_vehicle(kind, (body_idx, M_GLASS_CAR, M_TIRE_CAR, M_DARK, M_CHROME_CAR))
        _append_transformed(car_buf, vbuf, (px, py, sampler.sample(px, py) + 0.09),
                            math.radians(90.0 - heading_deg))
        car_count += 1

    _CAR_COLORS = [(0.82, 0.82, 0.80), (0.30, 0.31, 0.33), (0.05, 0.05, 0.06),
                   (0.16, 0.03, 0.025), (0.02, 0.03, 0.07), (0.58, 0.59, 0.61)]
    _car_files = ["sedan.glb", "truck.glb", "suv.glb"]
    # Parked cars aligned to stall centers (5.4 m stalls; lines above).
    for _ci in range(11):
        _us72_car(_car_files[_ci % 3], f"Strip{_ci}", 2068.7 + 5.4 * _ci, -2556.0, 180.0,
                  _CAR_COLORS[_ci % 6])
    for _ci in range(6):
        _us72_car(_car_files[(_ci + 1) % 3], f"StripB{_ci}", 2071.4 + 5.4 * _ci, -2544.0, 0.0,
                  _CAR_COLORS[(_ci + 3) % 6])
    # Market lot (heading 0 = facing north to the road).
    for _ci in range(9):
        _us72_car(_car_files[_ci % 3], f"Market{_ci}", 2094.7 + 5.4 * _ci, -2666.0, 0.0,
                  _CAR_COLORS[(_ci + 2) % 6])
    _us72_car("sedan.glb", "Grey1", 2055.0, -2620.0, 0.0, (0.16, 0.03, 0.025))
    _us72_car("truck.glb", "Grey2", 2070.0, -2620.0, 180.0, (0.82, 0.82, 0.80))
    _us72_car("sedan.glb", "Motel1", 1892.0, -2548.0, 90.0, (0.62, 0.63, 0.65))
    _us72_car("truck.glb", "Motel2", 1892.0, -2572.0, 90.0, (0.10, 0.10, 0.12))
    _us72_car("suv.glb", "Motel3", 1892.0, -2596.0, 90.0, (0.82, 0.82, 0.80))
    _us72_car("sedan.glb", "Shell1", 2252.0, -2682.0, 90.0, (0.35, 0.36, 0.38))
    _us72_car("truck.glb", "Shell2", 2268.0, -2682.0, 270.0, (0.82, 0.82, 0.80))
    _us72_car("sedan.glb", "Marathon1", 2468.0, -2702.0, 180.0, (0.02, 0.03, 0.07))
    _us72_car("truck.glb", "Advance1", 1992.0, -2592.0, 0.0, (0.10, 0.10, 0.12))
    _us72_car("sedan.glb", "Advance2", 2005.0, -2592.0, 0.0, (0.58, 0.59, 0.61))
    _us72_car("sedan.glb", "Subway1", 2200.0, -2676.0, 0.0, (0.58, 0.59, 0.61))
    # In-lane traffic (SV rounds: pickups/SUVs driving the strip).
    _us72_car("truck.glb", "LaneE1", 2300.0, -2610.0, 90.0, (0.82, 0.82, 0.80))
    _us72_car("sedan.glb", "LaneW1", 2400.0, -2548.0, 270.0, (0.30, 0.31, 0.33))
    _us72_car("suv.glb", "LaneE2", 1950.0, -2605.0, 90.0, (0.05, 0.05, 0.06))

    if car_buf.faces:
        mesh_buffer_to_object("Imp_Car_US72_Fleet", car_buf, materials, col)

    # --- Downtown trees (SV: mature trees behind south row + north strip) ---
    tree_count = 0

    _us72_road_guard = [0]

    def _us72_tree(filename, tag, px, py, scale, rot_z):
        nonlocal tree_count
        if _road_edge_dist(osm, px, py) < 8.0:  # slice-7: >=8m from carriageway edge
            _us72_road_guard[0] += 1
            return
        if filename.startswith("PineTree") and _near_pano(px, py, 60.0):
            filename = "CommonTree_1.fbx"  # R31 #3: same missed source as _place_tree
        before = set(bpy.data.objects.keys())
        bpy.ops.import_scene.fbx(filepath=str(asset_dir_u / filename))
        new_objs = [o for o in bpy.data.objects if o.name not in before]
        for o in new_objs:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            o.name = f"Imp_Tree_US72{tag}"
            if o.type == "MESH" and o.data.vertices:
                _zs = [v.co.z for v in o.data.vertices]
                _zlo, _zhi = min(_zs), max(_zs)
                for v in o.data.vertices:
                    if v.co.z > _zlo + 0.45 * (_zhi - _zlo):
                        v.co = (v.co.x * 0.94, v.co.y * 0.94,
                                _zlo + (v.co.z - _zlo) * 1.30)
            o.scale = (scale, scale, scale)
            o.rotation_euler = (0.0, 0.0, rot_z)
            o.location = (px, py, sampler.sample(px, py) - 0.05)
        tree_count += len(new_objs)

    for _ti, (_tx, _ty) in enumerate([
            (2000.0, -2790.0), (2155.0, -2792.0), (2148.0, -2785.0), (2225.0, -2770.0),
            (1960.0, -2465.0), (2050.0, -2460.0), (2140.0, -2460.0), (2230.0, -2465.0),
            (2062.0, -2790.0), (2190.0, -2788.0), (2215.0, -2745.0), (2300.0, -2760.0),
            (350.0, -2140.0), (520.0, -2060.0), (3550.0, -2960.0), (3750.0, -3020.0),
            (2020.0, -2560.0), (1980.0, -2575.0)]):
        _us72_tree("BirchTree_1.fbx", f"T{_ti}",
                   _tx, _ty, 4.2 + (_ti % 4) * 0.35, _ti * 0.7)
    # Larger mature trees behind the north strip (SV yaw0: big canopies
    # tower over the strip roofline and fill the west end of the lot).
    _us72_tree("CommonTree_1.fbx", "TBigW", 1985.0, -2475.0, 6.2, 0.4)
    _us72_tree("CommonTree_1.fbx", "TBigM", 2120.0, -2470.0, 5.8, 1.9)
    _us72_tree("PineTree_1.fbx", "TBigE", 2260.0, -2475.0, 6.5, 3.3)
    # Large trees in the north lot frontage (SV yaw0: big canopies in front
    # of the strip's west/center bays, occluding the facade).
    _us72_tree("CommonTree_1.fbx", "TFrontW", 1985.0, -2545.0, 6.8, 2.2)
    # West foreground forest (SV yaw270: dense trees fill the left frame).
    _us72_tree("CommonTree_1.fbx", "TWest1", 1900.0, -2520.0, 7.0, 0.7)
    _us72_tree("CommonTree_1.fbx", "TWest2", 1928.0, -2562.0, 6.4, 2.4)
    _us72_tree("PineTree_1.fbx", "TWest3", 1892.0, -2605.0, 6.8, 4.1)
    _us72_tree("CommonTree_1.fbx", "TWest4", 1960.0, -2660.0, 6.2, 5.3)
    _us72_tree("CommonTree_1.fbx", "TWest5", 1995.0, -2545.0, 7.2, 1.2)
    _us72_tree("CommonTree_1.fbx", "TWest6", 1990.0, -2640.0, 7.0, 2.9)
    # East horizon cluster (breaks the empty skyline at the focus edge).
    _us72_tree("CommonTree_1.fbx", "TEast1", 3880.0, -2750.0, 7.0, 0.9)
    _us72_tree("BirchTree_1.fbx", "TEast2", 3920.0, -2900.0, 6.6, 2.7)
    _us72_tree("CommonTree_1.fbx", "TEast3", 3850.0, -3000.0, 7.2, 4.4)
    # Dense backdrop treelines (critic round: continuous mature canopy
    # behind the north strip and market row replaces isolated lot trees).
    for _bi in range(16):
        _us72_tree("CommonTree_1.fbx" if _bi % 3 else "PineTree_1.fbx", f"TBN{_bi}",
                   1930.0 + 22.0 * _bi, -2462.0, 5.6 + (_bi % 3) * 0.4, _bi * 1.1)
    for _bi, _txs in enumerate([1960.0, 1985.0, 2180.0, 2207.0, 2234.0, 2261.0, 2288.0, 2315.0]):
        _us72_tree("BirchTree_1.fbx", f"TBS{_bi}",
                   _txs, -2795.0, 5.6 + (_bi % 3) * 0.4, _bi * 0.9)

    return {"buildings": built, "records": len(records), "poles": len(pole_tops),
            "cars": car_count, "trees": tree_count, "trees_road_guard": _us72_road_guard[0]}


def build_stage_wheeler_hero(project_root: Path) -> dict[str, int]:
    """Wheeler St downtown hero spots: Rogersville Town Hall (red brick, hip
    roof, white fascia, west door) and the two-storey storefront strip (OSM
    642669449; massing from OSM + lidar, appearance from NAIP + photos), plus
    vintage lamp posts. Excluded from Tier-1 generic massing by centroid.
    Idempotent via LotWheeler_*.
    """
    cols = ensure_collections()
    base_materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    black_mat = _make_solid_material("Mat_Wheeler_Black", (0.045, 0.045, 0.05, 1.0), 0.7)
    maroon_mat = _make_solid_material("Mat_Wheeler_Maroon", (0.20, 0.035, 0.045, 1.0), 0.6)
    lamp_mat = _make_solid_material("Mat_Wheeler_LampGlass", (0.85, 0.82, 0.70, 1.0), 0.4)
    sign_mats = []
    SIGN_W: dict[str, int] = {}
    for _sn in ("realty_sign", "us_flag", "stop_sign", "bd_storefront"):
        _sp = project_root / "assets" / "textures" / "signs" / f"{_sn}.png"
        if _sp.exists():
            sign_mats.append(_make_image_material(f"Mat_Sign_{_sn}", _sp, 0.6))
            SIGN_W[_sn] = 10 + len(sign_mats) - 1
    materials = base_materials + [black_mat, maroon_mat, lamp_mat] + sign_mats
    M_BLACKW, M_MAROON, M_LAMP = 7, 8, 9
    M_BRICKTEX = len(materials)
    materials.append(_make_image_material(
        "Mat_Wheeler_Brick", project_root / "assets" / "textures" / "brick_red_tile.png", 0.9))

    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("LotWheeler_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()

    def _box_rot(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _textured_box(buf, ccx, ccy, ccz, sx_, sy_, sz_, front, mat_idx):
        hx, hy, hz = sx_ / 2, sy_ / 2, sz_ / 2
        base = len(buf.verts)
        for (dx, dy, dz) in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz),
                             (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz),
                             (hx, hy, hz), (-hx, hy, hz)):
            buf.verts.append((ccx + dx, ccy + dy, ccz + dz))
        fronts = {"+y": (2, 3, 7, 6), "-y": (0, 1, 5, 4),
                  "+x": (1, 2, 6, 5), "-x": (3, 0, 4, 7)}
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6),
                  (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
            uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] \
                if fronts.get(front) == f else [(0.0, 0.0)] * 4
            buf.faces.append(tuple(base + v for v in f))
            buf.uvs.append(uv)
            buf.mat_indices.append(mat_idx)

    def _hip_roof(buf, cz, sx, sy, h, mat_idx):
        ex, ey = sx / 2, sy / 2
        tx, ty = ex * 0.45, ey * 0.45
        base = len(buf.verts)
        for (vx, vy, vz) in ((-ex, -ey, 0), (ex, -ey, 0), (ex, ey, 0), (-ex, ey, 0),
                             (-tx, -ty, h), (tx, -ty, h), (tx, ty, h), (-tx, ty, h)):
            buf.verts.append((vx, vy, cz + vz))
        u0, v0, u1, v1 = get_uv_rect("trim_arch", "roof_shingle")
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            buf.faces.append(tuple(base + v for v in f))
            buf.uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            buf.mat_indices.append(mat_idx)
        buf.faces.append((base + 4, base + 5, base + 6, base + 7))
        buf.uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        buf.mat_indices.append(mat_idx)

    def _front_for(ang, sx, sy, fwx, fwy):
        ca, sa = math.cos(ang), math.sin(ang)
        flx = fwx * ca + fwy * sa
        fly = -fwx * sa + fwy * ca
        ax_s = abs(flx) * (sy / max(sx, sy)) ** 2
        ay_s = abs(fly) * (sx / max(sx, sy)) ** 2
        if ay_s >= ax_s:
            return "y", (1 if fly >= 0 else -1), (sx if ay_s >= ax_s else sy)
        return "x", (1 if flx >= 0 else -1), sy

    def _face_box_w(buf, sx_, sy_, axis, sign, along, out, z, wdt, dep, hgt, atlas, tile, mat_idx):
        if axis == "y":
            _add_box(buf, along, sign * (sy_ / 2 + out), z, wdt, dep, hgt, atlas, tile, mat_idx)
        else:
            _add_box(buf, sign * (sx_ / 2 + out), along, z, dep, wdt, hgt, atlas, tile, mat_idx)

    def _face_sign_w(buf, sx_, sy_, axis, sign, along, out, z, wdt, hgt, mat_idx):
        if axis == "y":
            _textured_box(buf, along, sign * (sy_ / 2 + out), z + hgt / 2,
                          wdt, 0.18, hgt, "+y" if sign > 0 else "-y", mat_idx)
        else:
            _textured_box(buf, sign * (sx_ / 2 + out), along, z + hgt / 2,
                          0.18, wdt, hgt, "+x" if sign > 0 else "-x", mat_idx)

    def _by_id(bid):
        return next(b for b in osm["buildings"] if int(b["id"]) == bid)

    # --- Rogersville Town Hall (454893077): brick, hip roof, white fascia ---
    _b = _by_id(454893077)
    _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
    cx, cy, sx, sy, ang = _footprint_box_params(_pts)
    # Rect box phantom NE corner (footprint is L-shaped) would occlude
    # BrickDriven's south-wall tiger board; shorten northward extent 3 m
    # (south edge unchanged) so the board clears the Town Hall massing.
    sx -= 3.0
    cx -= math.cos(ang) * 1.5
    cy -= math.sin(ang) * 1.5
    cz = _footprint_base_z(sampler, cx, cy, sx, sy, ang)
    tmp = MeshBuffer()
    _add_box(tmp, 0, 0, -0.3, sx + 0.2, sy + 0.2, 0.55, "trim_arch", "concrete_wall", 1)
    _f0 = len(tmp.faces)
    _add_box(tmp, 0, 0, 0, sx, sy, 4.3, "trim_arch", "brick_red", M_BRICKTEX)
    # Tileable brick texture: world-scale UVs (6 m x 3 m per repeat) give
    # ~0.35 m courses at any wall size (atlas rescale wrapped into
    # neighboring tiles — see SV round notes).
    for _fi in range(_f0, len(tmp.faces)):
        tmp.uvs[_fi] = [(tmp.verts[_vi][0] / 6.0, tmp.verts[_vi][2] / 3.0)
                        for _vi in tmp.faces[_fi]]
    _add_box(tmp, 0, 0, 3.8, sx + 0.08, sy + 0.08, 0.55, "trim_arch", "siding_white", 1)
    _hip_roof(tmp, 4.3, sx + 0.9, sy + 0.9, 4.0, 1)
    _axw, _sgw, _flen = _front_for(ang, sx, sy, -1.0, 0.0)  # west face to Wheeler St
    # Glass entrance (SV yaw180) + larger flanking windows.
    _face_box_w(tmp, sx, sy, _axw, _sgw, 0, 0.07, 0.25, 2.6, 0.12, 2.5,
                "trim_arch", "window_storefront", 1)
    for _wa in (-_flen * 0.32, _flen * 0.32):
        _face_box_w(tmp, sx, sy, _axw, _sgw, _wa, 0.07, 1.05, 1.4, 0.12, 1.4,
                    "trim_arch", "window_storefront", 1)
    _face_box_w(tmp, sx, sy, _axw, _sgw, -_flen * 0.12, 0.07, 0.05, 1.05, 0.12, 2.15,
                "trim_roads", "asphalt_plain", M_BLACKW)
    _axn, _sgn, _flenn = _front_for(ang, sx, sy, 0.0, 1.0)  # north face (SV yaw90 door)
    _face_box_w(tmp, sx, sy, _axn, _sgn, _flenn * 0.30, 0.07, 0.05, 1.05, 0.12, 2.15,
                "trim_roads", "asphalt_plain", M_BLACKW)
    _face_box_w(tmp, sx, sy, _axn, _sgn, -_flenn * 0.05, 0.07, 1.7, 0.7, 0.1, 0.45,
                "trim_roads", "asphalt_plain", M_MAROON)  # FDC sign
    _axs, _sgs, _flens = _front_for(ang, sx, sy, 0.0, -1.0)  # south face (SV yaw90)
    _face_box_w(tmp, sx, sy, _axs, _sgs, _flens * 0.30, 0.07, 0.05, 1.0, 0.12, 2.15,
                "trim_roads", "asphalt_plain", M_BLACKW)
    _axe, _sge, _flene = _front_for(ang, sx, sy, 1.0, 0.0)  # east-end door (SV yaw90)
    _face_box_w(tmp, sx, sy, _axe, _sge, _flene * 0.28, 0.07, 0.05, 1.05, 0.12, 2.15,
                "trim_roads", "asphalt_plain", M_BLACKW)
    for (_dxc, _dyc) in ((-sx / 2 + 0.12, -sy / 2 + 0.12), (sx / 2 - 0.12, -sy / 2 + 0.12),
                         (-sx / 2 + 0.12, sy / 2 - 0.12), (sx / 2 - 0.12, sy / 2 - 0.12)):
        _add_box(tmp, _dxc, _dyc, 0, 0.14, 0.14, 4.3, "trim_arch", "concrete_wall", 1)  # downspouts
    _append_transformed(detail, tmp, (cx, cy, cz), ang)
    # Concrete FDC pad + pipe NE of Town Hall by east door (SV yaw90).
    _box_rot(2339.0, -2550.0, sampler.sample(2339.0, -2550.0) - 0.04, 10.0, 6.0, 0.18, 0.0,
             "trim_roads", "sidewalk_concrete", 0)
    _box_rot(2336.0, -2548.0, sampler.sample(2336.0, -2548.0), 0.16, 0.16, 0.9, 0.0,
             "trim_roads", "asphalt_plain", M_BLACKW)

    # --- West unit of strip 642669449 (footprint measured from OSM + lidar;
    # street-level appearance estimated: dark walls, storefront/awning/sign on
    # the west wall facing Wheeler St; wall art unknown until a photo) ---
    _b = _by_id(642669449)
    _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
    cx, cy, sx, sy, ang = _footprint_box_params(_pts)
    # Vertex-average center is biased on this long strip (box shifted ~5 m
    # into Town Hall); recenter on the rotated bbox midpoint.
    _ca0, _sa0 = math.cos(-ang), math.sin(-ang)
    _lxs = [(p[0] - cx) * _ca0 - (p[1] - cy) * _sa0 for p in _pts]
    _lys = [(p[0] - cx) * _sa0 + (p[1] - cy) * _ca0 for p in _pts]
    _mlx, _mly = (min(_lxs) + max(_lxs)) / 2, (min(_lys) + max(_lys)) / 2
    _ca, _sa = math.cos(ang), math.sin(ang)
    cx, cy = cx + _mlx * _ca - _mly * _sa, cy + _mlx * _sa + _mly * _ca
    cz = _footprint_base_z(sampler, cx, cy, sx, sy, ang)
    _ca, _sa = math.cos(ang), math.sin(ang)
    _wunit = 18.0 if sy >= sx else min(18.0, sx * 0.5)
    if sy >= sx:  # long axis = local Y; west end sign from local-Y world dir
        _wsign = 1 if -_sa < 0 else -1
        # Polygon south edge at west end is y=-2536, not bbox min -2546 (SE
        # annex); depth 26 m shifted north (local-X * sign(sin(ang)) — this
        # footprint's ang is -90 deg, so local +X points SOUTH) avoids the
        # phantom south overhang that swallowed the tiger mural in Town Hall.
        _uc_local = (3.5 * _sa, _wsign * (sy / 2 - _wunit / 2))
        _udims = (26.0, _wunit)
    else:
        _wsign = 1 if _ca < 0 else -1
        _uc_local = (_wsign * (sx / 2 - _wunit / 2), 0.0)
        _udims = (_wunit, sy)
    _uwx = cx + _uc_local[0] * _ca - _uc_local[1] * _sa
    _uwy = cy + _uc_local[0] * _sa + _uc_local[1] * _ca
    ux, uy = _udims
    tmp = MeshBuffer()
    _add_box(tmp, 0, 0, -0.3, ux + 0.2, uy + 0.2, 0.55, "trim_roads", "asphalt_plain", M_BLACKW)
    _add_box(tmp, 0, 0, 0, ux, uy, 4.8, "trim_roads", "asphalt_plain", M_BLACKW)
    _add_box(tmp, 0, 0, 4.8, ux + 0.3, uy + 0.3, 0.5, "trim_roads", "asphalt_plain", M_BLACKW)
    _axw, _sgw, _flen = _front_for(ang, ux, uy, -1.0, 0.0)  # west front to Wheeler St
    # Along-axis south-end sign (local X world dir y-comp = _sa; local Y = _ca).
    _ssign = (-1 if _sa >= 0 else 1) if _axw == "y" else (-1 if _ca >= 0 else 1)
    _s_end = _ssign * _flen / 2
    _store_c = _s_end - _ssign * 4.5
    if "bd_storefront" in SIGN_W:
        _face_sign_w(tmp, ux, uy, _axw, _sgw, _store_c, 0.06, 0.3, 8.0, 2.6,
                     SIGN_W["bd_storefront"])
    else:
        _face_box_w(tmp, ux, uy, _axw, _sgw, _store_c, 0.06, 0.3, 8.0, 0.14, 2.6,
                    "trim_arch", "window_storefront", 1)
    for _aw_step in range(5):  # stepped-slope maroon awning (fine steps)
        _face_box_w(tmp, ux, uy, _axw, _sgw, _store_c, 0.32 + _aw_step * 0.32,
                    3.28 - _aw_step * 0.11, 8.4, 0.62, 0.15, "trim_roads", "asphalt_plain", M_MAROON)
    if "realty_sign" in SIGN_W:
        _face_sign_w(tmp, ux, uy, _axw, _sgw, _store_c, 0.12, 3.55, 8.0, 1.1,
                     SIGN_W["realty_sign"])
    # The wall panels that carried a copied mural and a school-mascot board are
    # left plain: no allowed source shows them, so they are marked unknown in
    # data/world/ and wait for a photo (docs/PROVENANCE_GOOGLE.md, U7).
    _append_transformed(detail, tmp, (_uwx, _uwy, cz), ang)

    # Generic east units of strip 449 (satellite roof sections, US-72 fronts).
    _rem = (sy - _wunit) if sy >= sx else (sx - _wunit)
    _uw_each = _rem / 3.0
    for _ui, (_utile, _uheight, _uroof) in enumerate((
            ("brick_tan", 4.4, "roof_metal"),
            ("concrete_wall", 4.9, "concrete_wall"),
            ("siding_gray", 4.4, "roof_metal"))):
        if sy >= sx:
            _lcx, _lcy = 3.5 * _sa, _wsign * (sy / 2 - _wunit - (_ui + 0.5) * _uw_each)
            _udx, _udy = 26.0, _uw_each
        else:
            _lcx, _lcy = _wsign * (sx / 2 - _wunit - (_ui + 0.5) * _uw_each), 0.0
            _udx, _udy = _uw_each, sy
        _uwx2 = cx + _lcx * _ca - _lcy * _sa
        _uwy2 = cy + _lcx * _sa + _lcy * _ca
        tmpu = MeshBuffer()
        _add_box(tmpu, 0, 0, -0.3, _udx + 0.2, _udy + 0.2, 0.55, "trim_arch", "concrete_wall", 1)
        _add_box(tmpu, 0, 0, 0, _udx, _udy, _uheight, "trim_arch", _utile, 1)
        _add_box(tmpu, 0, 0, _uheight, _udx + 0.3, _udy + 0.3, 0.35, "trim_arch", _uroof, 1)
        _axn2, _sgn2, _fln2 = _front_for(ang, _udx, _udy, 0.0, 1.0)  # US-72 front
        _face_box_w(tmpu, _udx, _udy, _axn2, _sgn2, 0, 0.06, 0.3, _fln2 * 0.7, 0.14, 2.6,
                    "trim_arch", "window_storefront", 1)
        _axs2, _sgs2, _fls2 = _front_for(ang, _udx, _udy, 0.0, -1.0)  # south windows
        for _wa2 in (-_fls2 * 0.25, _fls2 * 0.25):
            _face_box_w(tmpu, _udx, _udy, _axs2, _sgs2, _wa2, 0.07, 1.2, 1.4, 0.12, 1.4,
                        "trim_arch", "window_residential", 1)
        _append_transformed(detail, tmpu, (_uwx2, _uwy2, cz), ang)

    # Vintage lamp posts on Wheeler St sidewalks (SV yaw90/yaw0 foreground).
    for (_lx, _ly) in [(2300.0, -2548.0), (2287.0, -2505.0)]:
        _gz = sampler.sample(_lx, _ly)
        _box_rot(_lx, _ly, _gz, 0.12, 0.12, 3.2, 0.0, "trim_roads", "asphalt_plain", M_BLACKW)
        _box_rot(_lx, _ly, _gz + 3.2, 0.5, 0.5, 0.7, 0.0, "trim_roads", "asphalt_plain", M_LAMP)
        _box_rot(_lx, _ly, _gz + 3.9, 0.66, 0.66, 0.1, 0.0, "trim_roads", "asphalt_plain", M_BLACKW)
        _box_rot(_lx, _ly, _gz + 4.0, 0.16, 0.16, 0.22, 0.0, "trim_roads", "asphalt_plain", M_BLACKW)

    # Flagpoles on Town Hall west lawn (SV yaw180: three flags).
    for _fy in (-2558.0, -2562.0, -2566.0):
        _gz = sampler.sample(2301.0, _fy)
        _box_rot(2301.0, _fy, _gz, 0.09, 0.09, 9.0, 0.0, "trim_roads", "asphalt_plain", M_BLACKW)
        if "us_flag" in SIGN_W:
            # Drooping flag: 3 stepped segments both faces.
            for (_fx, _fz, _fw, _fh) in [(2301.32, 8.45, 0.65, 0.8), (2301.95, 8.18, 0.65, 0.64),
                                        (2302.5, 7.95, 0.55, 0.44)]:
                _textured_box(detail, _fx, _fy, _gz + _fz, _fw, 0.04, _fh, "-y", SIGN_W["us_flag"])
                _textured_box(detail, _fx, _fy, _gz + _fz, _fw, 0.04, _fh, "+y", SIGN_W["us_flag"])

    # STOP sign, Wheeler St at US-72 SE corner facing northbound (SV yaw0).
    _gz = sampler.sample(2300.5, -2518.0)
    _box_rot(2300.5, -2518.0, _gz, 0.08, 0.08, 2.6, 0.0, "trim_roads", "asphalt_plain", M_BLACKW)
    if "stop_sign" in SIGN_W:
        _textured_box(detail, 2300.5, -2518.15, _gz + 2.35, 1.0, 0.05, 1.0, "-y", SIGN_W["stop_sign"])

    # Utility poles + sagging wires along Wheeler west side (SV yaw0/180).
    _pole_tops_w = []
    _py = -2620.0
    while _py < -2470.0:
        _gz = sampler.sample(2284.0, _py)
        _box_rot(2284.0, _py, _gz, 0.22, 0.22, 8.5, 0.0, "trim_roads", "asphalt_plain", M_BLACKW)
        _box_rot(2284.0, _py, _gz + 7.9, 1.8, 0.16, 0.16, 0.0, "trim_roads", "asphalt_plain", M_BLACKW)
        _pole_tops_w.append((2284.0, _py, _gz + 7.9))
        _py += 34.0
    for _a, _b in zip(_pole_tops_w, _pole_tops_w[1:]):
        _mid = ((_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2, (_a[2] + _b[2]) / 2 - 0.8)
        for _p1, _p2 in ((_a, _mid), (_mid, _b)):
            _ln = math.hypot(_p2[0] - _p1[0], _p2[1] - _p1[1])
            _box_rot((_p1[0] + _p2[0]) / 2, (_p1[1] + _p2[1]) / 2, (_p1[2] + _p2[2]) / 2 - 0.03,
                     _ln, 0.05, 0.05, math.atan2(_p2[1] - _p1[1], _p2[0] - _p1[0]),
                     "trim_roads", "asphalt_plain", M_BLACKW)

    # Stone park wall along Wheeler west park edge (SV yaw0 left).
    _box_rot(2287.5, -2525.0, sampler.sample(2287.5, -2525.0) - 0.1, 0.5, 60.0, 1.0, 0.0,
             "trim_arch", "concrete_wall", 1)

    # Pink crepe-myrtles on the west vacant lot (SV yaw270).
    _pink_mat = _make_solid_material("Mat_Wheeler_Crepe", (0.45, 0.18, 0.28, 1.0), 0.9)
    for _mi, (_mx, _my) in enumerate([(2278.0, -2520.0), (2272.0, -2510.0), (2283.0, -2504.0),
                                     (2262.0, -2532.0), (2258.0, -2518.0), (2270.0, -2545.0)]):
        _gz = sampler.sample(_mx, _my)
        for (_tx, _ty) in [(0.0, 0.0), (0.55, 0.3), (-0.5, -0.35)]:
            _box_rot(_mx + _tx, _my + _ty, _gz, 0.14, 0.14, 2.0, 0.0,
                     "trim_roads", "asphalt_plain", M_BLACKW)
        for _si, (_ox, _oy, _oz, _or) in enumerate([(0.0, 0.0, 3.1, 1.9), (1.35, -0.8, 2.5, 1.25),
                                                    (-1.25, 0.85, 2.6, 1.3)]):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=_or,
                                                 location=(_mx + _ox, _my + _oy, _gz + _oz))
            _mo = bpy.context.active_object
            _mo.name = f"LotWheeler_Myrtle_{_mi}_{_si}"
            _mo.scale = (1.15, 1.15, 0.8)
            _mo.data.materials.append(_pink_mat)
            for _c in list(_mo.users_collection):
                _c.objects.unlink(_mo)
            col.objects.link(_mo)

    mesh_buffer_to_object("LotWheeler_Details", detail, materials, col)
    return {"buildings": 2}


def _link_collision_object(obj, col11, col_not_exported) -> None:
    """Collision objects live in 11_COLLISION_MESHES *and* glTF_not_exported.

    Direct glTF_not_exported membership excludes an object from the visual
    GLB in Blender's exporter (verified empirically 2026-12-11; nested-child
    and normal-collection membership do NOT exclude). hide_render keeps
    collision boxes out of renders while staying visible in the viewport.
    """
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col11.objects.link(obj)
    col_not_exported.objects.link(obj)
    obj.hide_render = True
    obj.display_type = "WIRE"  # viewport reads as proxy wireframe, not a 2nd building


def build_stage_downtown_props(project_root: Path) -> dict[str, int]:
    """Downtown side-street dressing from SV-360 loop (Lee St / College St):
    white picket fence + gazebo on Lee (SV lee yaw0), street trees along
    Lee/College frontages (merged imported prototypes, building-aware)."""
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("Downtown_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()

    def _box_rot2(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    # --- White picket fence along Lee St north side (SV lee yaw0) ---
    _fy = -2372.0
    _fx = 2140.0
    while _fx < 2212.0:
        _gz = sampler.sample(_fx, _fy)
        _box_rot2(_fx, _fy, _gz, 0.09, 0.03, 1.05, 0.0, "trim_arch", "siding_white", 1)
        _fx += 0.24
    for _fz in (0.35, 0.8):
        _box_rot2(2176.0, _fy + 0.04, sampler.sample(2176.0, _fy) + _fz, 72.0, 0.05, 0.12, 0.0,
                  "trim_arch", "siding_white", 1)

    # --- Gazebo behind the fence (SV lee yaw0 center) ---
    _gx, _gy = 2186.0, -2359.0
    _ggz = sampler.sample(_gx, _gy)
    _box_rot2(_gx, _gy, _ggz, 4.6, 4.6, 0.22, math.radians(22.5), "trim_arch", "wood_deck", 1)
    for _gi in range(6):
        _ga = math.radians(60 * _gi + 15)
        _px2, _py2 = _gx + 2.0 * math.cos(_ga), _gy + 2.0 * math.sin(_ga)
        _box_rot2(_px2, _py2, _ggz + 0.2, 0.14, 0.14, 2.5, 0.0, "trim_arch", "siding_white", 1)
        _ga2 = math.radians(60 * ((_gi + 1) % 6) + 15)
        _qx2, _qy2 = _gx + 2.0 * math.cos(_ga2), _gy + 2.0 * math.sin(_ga2)
        _mx2, _my2 = (_px2 + _qx2) / 2, (_py2 + _qy2) / 2
        _ln2 = math.hypot(_qx2 - _px2, _qy2 - _py2)
        _ang2 = math.atan2(_qy2 - _py2, _qx2 - _px2)
        _box_rot2(_mx2, _my2, _ggz + 1.35, _ln2, 0.06, 0.1, _ang2, "trim_arch", "siding_white", 1)
        _box_rot2(_mx2, _my2, _ggz + 0.75, _ln2, 0.05, 0.08, _ang2, "trim_arch", "siding_white", 1)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=3.1, radius2=0.22, depth=1.5,
                                    location=(_gx, _gy, _ggz + 3.35))
    _cone = bpy.context.active_object
    _cone.name = "Downtown_GazeboRoof"
    _cone.data.materials.append(_make_solid_material("Mat_Downtown_GazeboRoof", (0.09, 0.08, 0.08, 1.0), 0.9))
    for _c in list(_cone.users_collection):
        _c.objects.unlink(_cone)
    col.objects.link(_cone)

    # --- Bank x Lee + Church x College SV-loop dressing (SV panos
    # zr8-N94hFfbJxrga-P8nHQ / 0Mc8IX30U5IgnV1x8gRpcA): NW bank sign +
    # flagpole/lamp, NE bush wall + riprap, junction markings (stop bars,
    # ladder crosswalks, yield shark-teeth), NE playground fence/equipment,
    # NW annex covered walkway, College-SW riprap ditch, CHURCH ST blade,
    # SE porch-house porch + S gray-gable lean-to (additive detail only).
    _bc_black = _make_solid_material("Mat_Downtown_Black", (0.05, 0.05, 0.055, 1.0), 0.7)
    _bc_white = _make_solid_material("Mat_Downtown_PaintWhite", (0.93, 0.93, 0.91, 1.0), 0.55)
    _bc_amber = _make_solid_material("Mat_Downtown_Amber", (0.85, 0.52, 0.10, 1.0), 0.6)
    _bc_red = _make_solid_material("Mat_Downtown_PlayRed", (0.68, 0.14, 0.11, 1.0), 0.6)
    _bc_blue = _make_solid_material("Mat_Downtown_PlayBlue", (0.13, 0.28, 0.66, 1.0), 0.6)
    _bc_shrub = _make_solid_material("Mat_Downtown_Shrub", (0.05, 0.13, 0.045, 1.0), 0.95)
    _bc_roofbr = _make_solid_material("Mat_Downtown_RoofBrown", (0.30, 0.19, 0.12, 1.0), 0.8)
    _bc_roofdark = _make_solid_material("Mat_Downtown_RoofDark", (0.16, 0.15, 0.14, 1.0), 0.85)
    M_BC_BLACK = len(materials); materials.append(_bc_black)
    M_BC_WHITE = len(materials); materials.append(_bc_white)
    M_BC_AMBER = len(materials); materials.append(_bc_amber)
    M_BC_RED = len(materials); materials.append(_bc_red)
    M_BC_BLUE = len(materials); materials.append(_bc_blue)
    M_BC_ROOFBR = len(materials); materials.append(_bc_roofbr)
    M_BC_ROOFDARK = len(materials); materials.append(_bc_roofdark)
    _bc_sign_idx: dict[str, int] = {}
    for _sn in ("bank_sign", "street_sign_church", "street_sign_spring",
                "street_sign_townview", "sports_sign", "street_sign_lee",
                "cemetery_sign", "church_sign", "street_sign_co92"):
        _sp = project_root / "assets" / "textures" / "signs" / f"{_sn}.png"
        if _sp.exists():
            _bc_sign_idx[_sn] = len(materials)
            materials.append(_make_image_material(f"Mat_Sign_{_sn}", _sp, 0.55))
    _bc_flag_idx = None
    _bc_flag_mat = bpy.data.materials.get("Mat_Sign_us_flag")
    if _bc_flag_mat is not None:
        _bc_flag_idx = len(materials); materials.append(_bc_flag_mat)
    _bc_n = [0]

    def _bc_textured_box(ccx, ccy, ccz, sx_, sy_, sz_, front, mat_idx):
        hx, hy, hz = sx_ / 2, sy_ / 2, sz_ / 2
        base = len(detail.verts)
        for (dx, dy, dz) in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz),
                             (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz),
                             (hx, hy, hz), (-hx, hy, hz)):
            detail.verts.append((ccx + dx, ccy + dy, ccz + dz))
        fronts = {"+y": (2, 3, 7, 6), "-y": (0, 1, 5, 4),
                  "+x": (1, 2, 6, 5), "-x": (3, 0, 4, 7)}
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6),
                  (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
            uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] \
                if fronts.get(front) == f else [(0.0, 0.0)] * 4
            detail.faces.append(tuple(base + v for v in f))
            detail.uvs.append(uv)
            detail.mat_indices.append(mat_idx)

    # Bank x Lee junction geometry: Lee east arm dir from OSM junction pts.
    _JX, _JY = 2518.9, -2559.8
    _LEE_A = math.atan2(-23.6, 92.9)
    _EE = (math.cos(_LEE_A), math.sin(_LEE_A))
    _EP = (-_EE[1], _EE[0])  # north-side perpendicular

    def _bc_on_lee(s_, off_):
        return (_JX + _EE[0] * s_ + _EP[0] * off_, _JY + _EE[1] * s_ + _EP[1] * off_)

    # Road markings: ladder crosswalk stripes across both Lee arms.
    for _s_cross in (11.0, -11.0):
        for _off in (-2.4, -1.2, 0.0, 1.2, 2.4):
            _x, _y = _bc_on_lee(_s_cross, _off)
            _box_rot2(_x, _y, sampler.sample(_x, _y) + (0.56 if _s_cross > 0 else 0.36), 2.6, 0.55, 0.03, _LEE_A,
                      "trim_roads", "asphalt_plain", M_BC_WHITE)
            _bc_n[0] += 1
    # Stop bars: Bank arm (south) + Lee west arm.
    _box_rot2(2517.7, -2566.7, sampler.sample(2517.7, -2566.7) + 0.40, 6.0, 0.5, 0.03,
              math.radians(170), "trim_roads", "asphalt_plain", M_BC_WHITE)
    _x, _y = _bc_on_lee(-8.0, 0.0)
    _box_rot2(_x, _y, sampler.sample(_x, _y) + 0.38, 6.0, 0.5, 0.03, _LEE_A + math.pi / 2,
              "trim_roads", "asphalt_plain", M_BC_WHITE)
    _bc_n[0] += 2
    # Yield shark-teeth (flat 3-vert prisms) on Lee-E westbound approach.
    for _yi, _poff in enumerate((-1.6, 0.0, 1.6)):
        _x, _y = _bc_on_lee(17.0, 1.8 + _poff)
        bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=0.95, depth=0.06,
                                            location=(_x, _y, sampler.sample(_x, _y) + 0.60))
        _yo = bpy.context.active_object
        _yo.name = f"Downtown_BC_Yield_{_yi}"
        _yo.rotation_euler = (0.0, 0.0, math.radians(166))
        _yo.scale = (1.3, 0.75, 1.0)
        _yo.data.materials.append(_bc_white)
        for _c in list(_yo.users_collection):
            _c.objects.unlink(_yo)
        col.objects.link(_yo)
        _bc_n[0] += 1

    # NE bush wall (dark shrub spheres, 2 rows, round-2 rescale:
    # radius ~1.3 at 1.6 m step) + smaller riprap rocks at base.
    for _bi in range(34):
        _s_b = 12.0 + _bi * 1.6
        for _bj, (_boff, _bscale) in enumerate(((10.5, 1.0), (13.2, 0.85))):
            if _bj == 1 and _bi % 2:
                continue
            _x, _y = _bc_on_lee(_s_b, _boff)
            _r_b = (1.15 + ((_bi * 37) % 10) / 10 * 0.3) * _bscale
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=_r_b,
                                                 location=(_x, _y, sampler.sample(_x, _y) + _r_b * 0.72))
            _bo = bpy.context.active_object
            _bo.name = f"Downtown_BC_Shrub_{_bi}_{_bj}"
            _bo.scale = (1.15, 1.15, 0.8)
            _bo.data.materials.append(_bc_shrub)
            for _c in list(_bo.users_collection):
                _c.objects.unlink(_bo)
            col.objects.link(_bo)
            _bc_n[0] += 1
    for _ri in range(34):
        _x, _y = _bc_on_lee(11.0 + _ri * 1.6, 8.2)
        _box_rot2(_x, _y, sampler.sample(_x, _y) + 0.02, 0.35, 0.25, 0.18,
                  _LEE_A + ((_ri * 53) % 40 - 20) * 0.017, "trim_arch", "concrete_wall", 1)
        _bc_n[0] += 1

    # NW bank (OSM footprint south face y~-2538): green FIRST NATIONAL board
    # on the Lee-facing (south) facade, enlarged round-2 (12x1.5 m) plus a
    # matching east-facade board facing the Bank arm/pano (SV yaw0 shows the
    # sign cropped at the left edge). Flagpole + lamp moved SE into the
    # pano yaw0 frame (baseline: both sat ~49-52 deg off-axis, outside lens18).
    _gz = sampler.sample(2491.0, -2538.0)
    if "bank_sign" in _bc_sign_idx:
        _bc_textured_box(2493.0, -2538.6, _gz + 2.4, 12.0, 0.18, 2.2, "-y", _bc_sign_idx["bank_sign"])
        _bc_textured_box(2499.2, -2524.0, _gz + 2.4, 0.18, 14.0, 2.2, "+x", _bc_sign_idx["bank_sign"])
        _bc_n[0] += 2
    # Round-14: brown gable overlay over the NW bank Tier1 flat metal roof
    # (OSM 642669346 retail, pitched=False; SV yaw0 shows a brown roof).
    for _b in osm["buildings"]:
        if str(_b.get("id")) == "642669346":
            _pts_bk = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
            _bkx, _bky, _bksx, _bksy, _bkang = _footprint_box_params(_pts_bk)
            _bkz0 = _footprint_base_z(sampler, _bkx, _bky, _bksx, _bksy, _bkang)
            _tmp_bk = MeshBuffer()
            _add_gable_roof(_tmp_bk, 0.0, 0.0, 3.35, _bksx + 0.9, _bksy + 0.9,
                            min(2.6, min(_bksx, _bksy) * 0.25) + 0.35,
                            "trim_arch", "roof_shingle", M_BC_ROOFBR,
                            gable_mat_idx=M_BC_ROOFBR, gable_tile_id="roof_shingle")
            _append_transformed(detail, _tmp_bk, (_bkx, _bky, _bkz0), _bkang)
            _bc_n[0] += 1
            break
    _fx, _fy = 2510.0, -2548.0
    _fgz = sampler.sample(_fx, _fy)
    _box_rot2(_fx, _fy, _fgz, 0.09, 0.09, 9.0, 0.0, "trim_roads", "asphalt_plain", M_BC_BLACK)
    if _bc_flag_idx is not None:
        for (_dx, _dz, _fw, _fh) in ((0.32, 8.45, 0.65, 0.8), (0.95, 8.18, 0.65, 0.64),
                                     (1.5, 7.95, 0.55, 0.44)):
            _bc_textured_box(_fx + _dx, _fy, _fgz + _dz, _fw, 0.04, _fh, "-y", _bc_flag_idx)
            _bc_textured_box(_fx + _dx, _fy, _fgz + _dz, _fw, 0.04, _fh, "+y", _bc_flag_idx)
    _lx, _ly = 2514.0, -2551.0
    _lgz = sampler.sample(_lx, _ly)
    _box_rot2(_lx, _ly, _lgz, 0.12, 0.12, 3.2, 0.0, "trim_roads", "asphalt_plain", M_BC_BLACK)
    _box_rot2(_lx, _ly, _lgz + 3.2, 0.5, 0.5, 0.7, 0.0, "trim_roads", "asphalt_plain", M_BC_WHITE)
    _box_rot2(_lx, _ly, _lgz + 3.9, 0.66, 0.66, 0.1, 0.0, "trim_roads", "asphalt_plain", M_BC_BLACK)
    _bc_n[0] += 5
    # South tan-brick building: empty paved pad + dumpster (additive only).
    _box_rot2(2528.0, -2582.0, sampler.sample(2528.0, -2582.0) + 0.02, 24.0, 16.0, 0.08, 0.0,
              "trim_roads", "sidewalk_concrete", 0)
    _box_rot2(2536.0, -2580.0, sampler.sample(2536.0, -2580.0), 2.3, 1.15, 1.25, 0.2,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _bc_n[0] += 2
    # South sign cluster at Bank-arm SE corner (round-2): freestanding post
    # with LEE ST blade (faces N/S for Bank-arm traffic), stop sign below
    # (textured face south, plain grey back north toward the junction pano),
    # and a black lamp post beside it.
    _scx, _scy = 2532.0, -2580.0
    _scgz = sampler.sample(_scx, _scy)
    _box_rot2(_scx, _scy, _scgz, 0.09, 0.09, 3.1, 0.0, "trim_roads", "asphalt_plain", M_BC_BLACK)
    _bc_n[0] += 1
    if "street_sign_lee" in _bc_sign_idx:
        _bc_textured_box(_scx + 0.95, _scy, _scgz + 2.62, 2.2, 0.06, 0.45, "+y",
                         _bc_sign_idx["street_sign_lee"])
        _bc_textured_box(_scx + 0.95, _scy - 0.08, _scgz + 2.62, 2.2, 0.06, 0.45, "-y",
                         _bc_sign_idx["street_sign_lee"])
        _bc_n[0] += 2
    _stop_grey = _make_solid_material("Mat_Downtown_StopBack", (0.45, 0.46, 0.48, 1.0), 0.6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42, depth=0.07,
                                        location=(_scx, _scy, _scgz + 1.95))
    _sto = bpy.context.active_object
    _sto.name = "Downtown_BC_StopSign"
    _sto.rotation_euler = (math.pi / 2, 0.0, 0.0)
    _sto.data.materials.append(_stop_grey)
    _stop_sp = project_root / "assets" / "textures" / "signs" / "stop_sign.png"
    if _stop_sp.exists():
        _sto.data.materials.append(_make_image_material("Mat_Sign_stop_sign", _stop_sp, 0.55))
        for _spoly in _sto.data.polygons:
            if _spoly.normal.z > 0.9:  # local +z cap faces -y (south) after Rx90
                _spoly.material_index = 1
    for _c in list(_sto.users_collection):
        _c.objects.unlink(_sto)
    col.objects.link(_sto)
    _bc_n[0] += 1
    _slx, _sly = 2535.5, -2576.5
    _slgz = sampler.sample(_slx, _sly)
    _box_rot2(_slx, _sly, _slgz, 0.12, 0.12, 3.2, 0.0, "trim_roads", "asphalt_plain", M_BC_BLACK)
    _box_rot2(_slx, _sly, _slgz + 3.2, 0.5, 0.5, 0.7, 0.0, "trim_roads", "asphalt_plain", M_BC_WHITE)
    _box_rot2(_slx, _sly, _slgz + 3.9, 0.66, 0.66, 0.1, 0.0, "trim_roads", "asphalt_plain", M_BC_BLACK)
    _bc_n[0] += 3

    # --- Church x College ---
    # NE playground: chain-link style fence (posts + 2 rails) on the far
    # side of College-NE, 20x14 m rotated along the road.
    _PC = (2720.0, -2301.0)
    _PA = math.radians(36)
    _PU = (math.cos(_PA), math.sin(_PA))
    _PV = (-math.sin(_PA), math.cos(_PA))

    def _pg(lx_, ly_):
        return (_PC[0] + lx_ * _PU[0] + ly_ * _PV[0], _PC[1] + lx_ * _PU[1] + ly_ * _PV[1])

    _perim = []
    for _lx2 in range(-10, 11, 3):
        _perim.append((_lx2, -7)); _perim.append((_lx2, 7))
    for _ly2 in range(-6, 7, 3):
        _perim.append((-10, _ly2)); _perim.append((10, _ly2))
    for (_lx2, _ly2) in _perim:
        _x, _y = _pg(float(_lx2), float(_ly2))
        _box_rot2(_x, _y, sampler.sample(_x, _y), 0.09, 0.09, 1.1, _PA,
                  "trim_roads", "asphalt_plain", 3)
        _bc_n[0] += 1
    for (_lx2, _ly2, _ln2, _lr2) in ((0, -7, 20.0, _PA), (0, 7, 20.0, _PA),
                                    (-10, 0, 14.0, _PA + math.pi / 2), (10, 0, 14.0, _PA + math.pi / 2)):
        _x, _y = _pg(float(_lx2), float(_ly2))
        for _rz2 in (0.5, 1.0):
            _box_rot2(_x, _y, sampler.sample(_x, _y) + _rz2, _ln2, 0.05, 0.06, _lr2,
                      "trim_roads", "asphalt_plain", 3)
            _bc_n[0] += 1
    # Slide: platform (legs + deck, red) + sloped amber chute cube.
    _sx0, _sy0 = _pg(-5.0, -2.0)
    _sgz = sampler.sample(_sx0, _sy0)
    for (_ox2, _oy2) in ((-0.75, -0.75), (0.75, -0.75), (-0.75, 0.75), (0.75, 0.75)):
        _x, _y = _pg(-5.0 + _ox2, -2.0 + _oy2)
        _box_rot2(_x, _y, sampler.sample(_x, _y), 0.14, 0.14, 1.15, _PA,
                  "trim_roads", "asphalt_plain", M_BC_RED)
    _box_rot2(_sx0, _sy0, _sgz + 1.05, 1.9, 1.9, 0.16, _PA, "trim_roads", "asphalt_plain", M_BC_RED)
    _chx, _chy = _pg(-2.2, -2.0)
    bpy.ops.mesh.primitive_cube_add(location=(_chx, _chy, sampler.sample(_chx, _chy) + 0.62))
    _cho = bpy.context.active_object
    _cho.name = "Downtown_BC_Slide"
    _cho.scale = (1.9, 0.45, 0.08)
    _cho.rotation_mode = "ZYX"
    _cho.rotation_euler = (0.0, 0.35, _PA)
    _cho.data.materials.append(_bc_amber)
    for _c in list(_cho.users_collection):
        _c.objects.unlink(_cho)
    col.objects.link(_cho)
    _bc_n[0] += 6
    # Swings: top bar + 4 legs + 2 seats (red/blue frame boxes).
    for (_lx2, _ly2) in ((2.7, 2.0), (2.7, 3.0), (6.3, 2.0), (6.3, 3.0)):
        _x, _y = _pg(_lx2, _ly2)
        _box_rot2(_x, _y, sampler.sample(_x, _y), 0.12, 0.12, 2.3, _PA,
                  "trim_roads", "asphalt_plain", M_BC_BLUE)
    _x, _y = _pg(4.5, 2.5)
    _box_rot2(_x, _y, sampler.sample(_x, _y) + 2.3, 4.2, 0.12, 0.12, _PA,
              "trim_roads", "asphalt_plain", M_BC_RED)
    for _lx2 in (3.6, 5.4):
        _x, _y = _pg(_lx2, 2.5)
        _box_rot2(_x, _y, sampler.sample(_x, _y) + 0.55, 0.55, 0.2, 0.07, _PA,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
    _bc_n[0] += 7
    # NW school annex covered walkway on its east face (round-2 shift W:
    # was at x2698.6 over the Church road edge; annex east face x~2696.5).
    _wgz = sampler.sample(2694.2, -2314.0)
    _box_rot2(2694.2, -2314.0, _wgz + 3.0, 3.4, 18.5, 0.18, 0.0, "trim_arch", "concrete_wall", 1)
    for _wy in (-2322, -2318, -2314, -2310, -2306):
        _box_rot2(2695.4, float(_wy), sampler.sample(2695.4, float(_wy)), 0.14, 0.14, 3.0, 0.0,
                  "trim_arch", "siding_white", 1)
        _bc_n[0] += 1
    _bc_n[0] += 1
    # Riprap ditch rocks along College-SW north roadside.
    _CSEG = [(2702.3, -2326.3), (2671.2, -2352.1), (2652.4, -2368.9), (2642.1, -2375.8)]
    for _sa, _sb in zip(_CSEG, _CSEG[1:]):
        _dx2, _dy2 = _sb[0] - _sa[0], _sb[1] - _sa[1]
        _ln3 = math.hypot(_dx2, _dy2) or 1.0
        _ux2, _uy2 = _dx2 / _ln3, _dy2 / _ln3
        _px2, _py2 = -_uy2, _ux2
        if _py2 < 0:
            _px2, _py2 = _uy2, -_ux2
        _d3, _k3 = 2.0, 0
        while _d3 < _ln3 - 1.0:
            _x = _sa[0] + _ux2 * _d3 + _px2 * 6.5
            _y = _sa[1] + _uy2 * _d3 + _py2 * 6.5
            _box_rot2(_x, _y, sampler.sample(_x, _y) + 0.02, 0.7 + (_k3 * 31) % 5 / 10, 0.65, 0.35,
                      math.atan2(_dy2, _dx2) + ((_k3 * 47) % 30 - 15) * 0.017,
                      "trim_arch", "concrete_wall", 1)
            _bc_n[0] += 1
            _d3 += 3.0; _k3 += 1
    # CHURCH ST blade sign, freestanding at the SE junction corner
    # (round-2: larger 1.8x0.4 blade extending N from the post; spot
    # refined from the prescribed (2718,-2348) so it sits in the lens18
    # frame of a junction pano looking east).
    _bx, _by = 2714.0, -2338.0
    _bgz = sampler.sample(_bx, _by)
    _box_rot2(_bx, _by, _bgz, 0.08, 0.08, 2.9, 0.0, "trim_roads", "asphalt_plain", M_BC_BLACK)
    if "street_sign_church" in _bc_sign_idx:
        _bc_textured_box(_bx, _by + 0.85, _bgz + 2.5, 0.06, 2.2, 0.45, "-x", _bc_sign_idx["street_sign_church"])
        _bc_textured_box(_bx + 0.08, _by + 0.85, _bgz + 2.5, 0.06, 2.2, 0.45, "+x", _bc_sign_idx["street_sign_church"])
        _bc_n[0] += 2
    # SE red-brick porch house (west face x2756.3): white columned porch.
    _pz = sampler.sample(2754.0, -2350.0)
    _box_rot2(2754.3, -2349.8, _pz + 0.05, 3.4, 9.5, 0.35, 0.0, "trim_arch", "concrete_wall", 1)
    for _py3 in (-2353.5, -2351.2, -2348.9, -2346.6):
        _box_rot2(2752.9, _py3, _pz + 0.4, 0.15, 0.15, 2.25, 0.0, "trim_arch", "siding_white", 1)
        _bc_n[0] += 1
    _box_rot2(2754.2, -2349.8, _pz + 2.65, 3.9, 10.0, 0.16, 0.0, "trim_arch", "siding_white", 1)
    _bc_n[0] += 2
    # Round-14: SE porch house at the junction corner (OSM 642669505,
    # centroid 2727.5,-2355.4; west face x2716.3 toward Church St per SV
    # yaw90 red-brick porch house). Tier1 paint cannot change post-hoc, so
    # additive white porch (deck+columns+roof slab, same stacking as above)
    # on its west face + dark roof overlay over the light Tier1 gable.
    _pz2 = sampler.sample(2714.6, -2355.4)
    _box_rot2(2714.6, -2355.4, _pz2 + 0.05, 3.4, 16.0, 0.35, 0.0, "trim_arch", "concrete_wall", 1)
    for _py4 in (-2362.0, -2357.0, -2352.0, -2347.0):
        _box_rot2(2713.1, _py4, _pz2 + 0.4, 0.15, 0.15, 2.25, 0.0, "trim_arch", "siding_white", 1)
        _bc_n[0] += 1
    _box_rot2(2714.5, -2355.4, _pz2 + 2.65, 3.9, 16.5, 0.16, 0.0, "trim_arch", "siding_white", 1)
    _bc_n[0] += 2
    for _b in osm["buildings"]:
        if str(_b.get("id")) == "642669505":
            _pts_sh = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
            _shx, _shy, _shsx, _shsy, _shang = _footprint_box_params(_pts_sh)
            _shz0 = _footprint_base_z(sampler, _shx, _shy, _shsx, _shsy, _shang)
            _tmp_sh = MeshBuffer()
            _add_gable_roof(_tmp_sh, 0.0, 0.0, 3.35, _shsx + 0.9, _shsy + 0.9,
                            min(2.6, min(_shsx, _shsy) * 0.25) + 0.35,
                            "trim_arch", "roof_shingle", M_BC_ROOFDARK,
                            gable_mat_idx=M_BC_ROOFDARK, gable_tile_id="roof_shingle")
            _append_transformed(detail, _tmp_sh, (_shx, _shy, _shz0), _shang)
            _bc_n[0] += 1
            break
    # S weathered gray gable (west face x2720.4): attached lean-to shed.
    _lz = sampler.sample(2718.2, -2406.0)
    _box_rot2(2718.2, -2406.0, _lz, 4.4, 12.5, 2.3, 0.0, "trim_arch", "concrete_wall", 1)
    _box_rot2(2718.0, -2406.0, _lz + 2.3, 4.9, 13.0, 0.16, 0.0, "trim_arch", "roof_shingle", 1)
    _bc_n[0] += 2

    # --- Spring x Townview + Wheeler/Ala-207 SV loop (SV panos
    # rYA6TGyXkYa764iCmh2Ywg / x0yfwtBaooFohFG5eZYpkA; baselines
    # bl_spring_yaw* / bl_wheeler207_yaw*): signpost + paired poles +
    # trash bin + W chain-link (Spring); sports-field fence/floodlights/
    # entrance sign + NE green roof + W gravel drive/mailbox (Wheeler).
    # Additive detail only; road-surface items raycast-placed.
    _sv_n = [0]
    _sv_green = _make_solid_material("Mat_Downtown_RoofGreen", (0.16, 0.32, 0.20, 1.0), 0.55)
    M_SV_GREEN = len(materials); materials.append(_sv_green)
    _sv_gravel = _make_solid_material("Mat_Downtown_Gravel", (0.72, 0.68, 0.60, 1.0), 0.95)
    M_SV_GRAVEL = len(materials); materials.append(_sv_gravel)
    _sv_wood = _make_solid_material("Mat_Downtown_PoleWood", (0.32, 0.24, 0.16, 1.0), 0.9)
    M_SV_WOOD = len(materials); materials.append(_sv_wood)

    def _sv_top_z(x_, y_, fallback_off=0.35):
        try:
            _dg = bpy.context.evaluated_depsgraph_get()
            _hit, _loc, _n, _i, _o, _m = bpy.context.scene.ray_cast(
                _dg, (x_, y_, 200.0), (0.0, 0.0, -1.0))
            if _hit:
                return _loc.z
        except Exception:
            pass
        return sampler.sample(x_, y_) + fallback_off

    def _sv_fence_run(x1_, y1_, x2_, y2_, height_=1.8, post_step=3.0, top_rail_t=0.06):
        _dx, _dy = x2_ - x1_, y2_ - y1_
        _ln = math.hypot(_dx, _dy) or 1.0
        _ux, _uy = _dx / _ln, _dy / _ln
        _ang = math.atan2(_dy, _dx)
        _d = 0.0
        while _d <= _ln + 0.01:
            _x, _y = x1_ + _ux * _d, y1_ + _uy * _d
            _box_rot2(_x, _y, sampler.sample(_x, _y), 0.11, 0.11, height_,
                      _ang, "trim_roads", "asphalt_plain", 3)
            _sv_n[0] += 1
            _d += post_step
        _d = 0.0
        while _d < _ln:
            _seg = min(6.0, _ln - _d)
            _mx, _my = x1_ + _ux * (_d + _seg / 2), y1_ + _uy * (_d + _seg / 2)
            _mgz = sampler.sample(_mx, _my)
            for _rz, _rt in ((height_ * 0.5, 0.06), (height_ - 0.12, top_rail_t)):
                _box_rot2(_mx, _my, _mgz + _rz, _seg, 0.05, _rt, _ang,
                          "trim_roads", "asphalt_plain", 3)
                _sv_n[0] += 1
            _d += _seg

    # Spring signpost (NE corner, in yaw0 right edge): post + blades
    # extending E (Townview) and S (Spring) from the post.
    _spx, _spy = 2471.0, -2927.0
    _spgz = sampler.sample(_spx, _spy) - 0.05
    _box_rot2(_spx, _spy, _spgz, 0.09, 0.09, 2.9, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _sv_n[0] += 1
    if "street_sign_townview" in _bc_sign_idx:
        _bc_textured_box(_spx + 0.75, _spy, _spgz + 2.3, 1.7, 0.06, 0.42, "+y",
                         _bc_sign_idx["street_sign_townview"])
        _bc_textured_box(_spx + 0.75, _spy - 0.08, _spgz + 2.3, 1.7, 0.06, 0.42, "-y",
                         _bc_sign_idx["street_sign_townview"])
        _sv_n[0] += 2
    if "street_sign_spring" in _bc_sign_idx:
        _bc_textured_box(_spx, _spy - 0.65, _spgz + 2.75, 0.06, 1.5, 0.4, "-x",
                         _bc_sign_idx["street_sign_spring"])
        _bc_textured_box(_spx + 0.08, _spy - 0.65, _spgz + 2.75, 0.06, 1.5, 0.4, "+x",
                         _bc_sign_idx["street_sign_spring"])
        _sv_n[0] += 2
    # Spring paired utility poles S of junction (SV yaw180 foreground;
    # baseline showed no pole here, so both poles of the pair are new,
    # 1.2 m apart E-W, crossarms at top).
    for _pi, _px3 in enumerate((2466.5, 2467.7)):
        _py3 = -2958.0
        _pgz = sampler.sample(_px3, _py3) - 0.05
        _box_rot2(_px3, _py3, _pgz, 0.28, 0.28, 9.0, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_px3, _py3, _pgz + 8.33, 1.8, 0.12, 0.14, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_px3, _py3, _pgz + 7.74, 1.4, 0.1, 0.12, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _sv_n[0] += 3
    # Spring trash bin at W brick-ranch drive mouth (SV yaw270 foreground):
    # concrete drive pad from the road to the ranch + bin at its road edge.
    _box_rot2(2438.0, -2952.0, sampler.sample(2438.0, -2952.0) + 0.02, 12.0, 14.0, 0.08, 0.0,
              "trim_roads", "sidewalk_concrete", 0)
    _sv_n[0] += 1
    _tbx, _tby = 2440.0, -2946.0
    _tbgz = sampler.sample(_tbx, _tby) - 0.05
    _box_rot2(_tbx, _tby, _tbgz, 0.62, 0.72, 1.15, 0.35,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _box_rot2(_tbx, _tby, _tbgz + 1.15, 0.68, 0.78, 0.09, 0.35,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _sv_n[0] += 2
    # Spring chain-link segment W (SV yaw270 left-centre, in front of the
    # low metal outbuilding SW): 30 m E-W run, posts + 2 rails.
    _sv_fence_run(2395.0, -2970.0, 2425.0, -2970.0, 1.7)
    # Spring E pine stand (SV yaw90 right): 5 cypress copies SE of the
    # junction. Standalone copies with visibility restored (tree_jobs
    # copies inherit hide_render from the preserved prototypes).
    _sv_proto = bpy.data.objects.get("dark_cypress")
    if _sv_proto is not None and _sv_proto.type == "MESH":
        for _pi2, (_px4, _py4, _pr4, _psc4) in enumerate((
                (2518.0, -2962.0, 0.5, 0.8), (2530.0, -2976.0, 1.9, 0.8),
                (2526.0, -2964.0, 2.7, 1.0), (2538.0, -2978.0, 0.9, 1.0),
                (2518.0, -2992.0, 1.4, 1.0))):
            _pdup = _sv_proto.copy()
            _pdup.name = f"Downtown_SV_PineTree_{_pi2 + 1}"
            col.objects.link(_pdup)
            _pdup.hide_render = False
            _pdup.hide_viewport = False
            _pdup.location = (_px4, _py4, sampler.sample(_px4, _py4) - 0.1)
            _pdup.rotation_euler = (0.0, 0.0, _pr4)
            _pdup.scale = (1.5 * _psc4, 1.5 * _psc4, 3.4 * _psc4)
            _sv_n[0] += 1

    # Wheeler sports-field chain-link perimeter (E side): frame only
    # (posts + rails, no mesh panels), rect refined to x2335..2510 /
    # y-1240..-1050 from baseline yaw90/180 + OSM sheds inside E edge.
    _sv_fence_run(2335.0, -1240.0, 2510.0, -1240.0)
    _sv_fence_run(2510.0, -1240.0, 2510.0, -1050.0)
    _sv_fence_run(2510.0, -1050.0, 2335.0, -1050.0)
    _sv_fence_run(2335.0, -1050.0, 2335.0, -1240.0, post_step=2.0, top_rail_t=0.14)
    # Floodlight poles inside the field (7 m poles + head banks).
    for _fi, (_flx, _fly) in enumerate(((2420.0, -1120.0), (2470.0, -1200.0))):
        _fgz2 = sampler.sample(_flx, _fly)
        _box_rot2(_flx, _fly, _fgz2, 0.22, 0.22, 7.0, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_flx, _fly, _fgz2 + 6.6, 0.3, 1.9, 0.95, 0.0,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
        for _fj in (-0.6, 0.0, 0.6):
            _box_rot2(_flx - 0.18, _fly + _fj, _fgz2 + 6.8, 0.06, 0.42, 0.6, 0.0,
                      "trim_roads", "asphalt_plain", M_BC_WHITE)
        _sv_n[0] += 5
    # Sports entrance sign (SV yaw180 left): 2 posts + textured board
    # facing N/S at the field SW entrance.
    _esx, _esy = 2342.0, -1244.0
    for _ex2 in (_esx - 2.8, _esx + 2.8):
        _egz = sampler.sample(_ex2, _esy)
        _box_rot2(_ex2, _esy, _egz, 0.14, 0.14, 3.0, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _sv_n[0] += 1
    if "sports_sign" in _bc_sign_idx:
        _egz0 = sampler.sample(_esx, _esy)
        _bc_textured_box(_esx, _esy - 0.08, _egz0 + 2.55, 6.2, 0.14, 1.15, "-y",
                         _bc_sign_idx["sports_sign"])
        _bc_textured_box(_esx, _esy + 0.08, _egz0 + 2.55, 6.2, 0.14, 1.15, "+y",
                         _bc_sign_idx["sports_sign"])
        _sv_n[0] += 2
    # NE white house (OSM 648220689, centroid 2304,-1142): baseline roof
    # is dark grey -> additive green metal gable overlay on its footprint.
    for _b in osm["buildings"]:
        if str(_b.get("id")) == "648220689":
            _pts_h = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
            _hcx, _hcy, _hsx, _hsy, _hang = _footprint_box_params(_pts_h)
            _hz0 = _footprint_base_z(sampler, _hcx, _hcy, _hsx, _hsy, _hang)
            _tmp_h = MeshBuffer()
            _add_gable_roof(_tmp_h, 0.0, 0.0, 3.35, _hsx + 0.9, _hsy + 0.9,
                            min(2.6, min(_hsx, _hsy) * 0.25) + 0.35,
                            "trim_arch", "roof_metal", M_SV_GREEN,
                            gable_mat_idx=1, gable_tile_id="siding_white")
            _append_transformed(detail, _tmp_h, (_hcx, _hcy, _hz0), _hang)
            _sv_n[0] += 1
            break
    # W gravel drive (SV yaw270 centre): pale strip westward from Ala-207,
    # raycast-placed on the road-ribbon top.
    _grx, _gry = 2245.0, -1180.0
    _grz = _sv_top_z(2248.0, -1180.0, 0.3)
    _box_rot2(_grx, _gry, _grz + 0.02, 32.0, 4.2, 0.09, 0.0,
              "trim_roads", "asphalt_plain", M_SV_GRAVEL)
    _sv_n[0] += 1
    # Tilted mailbox at the gravel-drive mouth (SV yaw270 left foreground).
    _mbx, _mby = 2260.0, -1192.0
    _mbgz = sampler.sample(_mbx, _mby) - 0.05
    _box_rot2(_mbx, _mby, _mbgz, 0.09, 0.09, 1.1, math.radians(8),
              "trim_roads", "asphalt_plain", M_SV_WOOD)
    bpy.ops.mesh.primitive_cube_add(location=(_mbx, _mby, _mbgz + 1.18))
    _mbo = bpy.context.active_object
    _mbo.name = "Downtown_SV_Mailbox"
    _mbo.scale = (0.55, 0.26, 0.26)
    _mbo.rotation_mode = "ZYX"
    _mbo.rotation_euler = (0.0, math.radians(10), math.radians(-14))
    _mbo.data.materials.append(_bc_black)
    for _c in list(_mbo.users_collection):
        _c.objects.unlink(_mbo)
    col.objects.link(_mbo)
    _sv_n[0] += 2

    # --- US-72 x Civitan SV loop (SV pano lyZMclUsQesoyisNIPwANA;
    # baselines bl_civitan_yaw*): NW cemetery headstones/perimeter trees/
    # crepe-myrtle/brown sign, NE church (brown roof overlay + white
    # steeple envelope over the Tier1 brick tower + round cross window +
    # shrub row + twin-post signboard), junction stop bar + stop sign
    # (red face north to Civitan traffic, grey back to the US-72 pano per
    # SV yaw0/315) + double-yellow centrelines, 2 north-side poles with
    # sagging wires east of the junction.
    _cv_n = [0]
    _cv_stone = _make_solid_material("Mat_Downtown_CivStone", (0.52, 0.53, 0.52, 1.0), 0.9)  # R30 #4: near-white -> grey stone
    M_CV_STONE = len(materials); materials.append(_cv_stone)
    _cv_roofbr = _make_solid_material("Mat_Downtown_CivRoofBrown", (0.30, 0.19, 0.12, 1.0), 0.8)
    M_CV_ROOFBR = len(materials); materials.append(_cv_roofbr)
    _cv_pink = _make_solid_material("Mat_Downtown_CivMyrtle", (0.55, 0.10, 0.24, 1.0), 0.95)
    _cv_yellow = _make_solid_material("Mat_Downtown_CivYellow", (0.85, 0.62, 0.12, 1.0), 0.6)
    M_CV_YELLOW = len(materials); materials.append(_cv_yellow)
    _cv_dark = _make_solid_material("Mat_Downtown_CivDarkWin", (0.10, 0.12, 0.16, 1.0), 0.4)

    def _cv_beam(p1_, p2_, thick_):
        _dx, _dy = p2_[0] - p1_[0], p2_[1] - p1_[1]
        _tmp = MeshBuffer()
        _add_box(_tmp, 0.0, 0.0, 0.0, math.hypot(_dx, _dy), thick_, thick_,
                 "trim_roads", "asphalt_plain", M_BC_BLACK)
        _append_transformed(detail, _tmp,
                            ((p1_[0] + p2_[0]) / 2, (p1_[1] + p2_[1]) / 2,
                             (p1_[2] + p2_[2]) / 2 - thick_ / 2), math.atan2(_dy, _dx))

    # NW cemetery headstones: loose rows on the flat grass west of Civitan,
    # north of US-72 (SV yaw0/315; baseline NW quadrant was empty grass).
    # R30 #4: stones x0.55 (were oversize white cubes), grey material above,
    # and skip any stone <8 m from the US-72 centreline (way 7778466 cuts
    # the SW rows — sim: nearest stones 0.5-2.9 m from centreline, those
    # read as road-edge bollards at us72e_yaw270).
    _cv_us72 = []
    for _r72 in osm["roads"]:
        if int(_r72.get("id", -1)) == 7778466:
            _cv_us72 = [latlon_to_meters(_cc72[0], _cc72[1], lat0, lon0) for _cc72 in _r72["coords"]]
            break
    for _ri in range(12):
        _hy = -2896.0 + _ri * 2.9
        for _ci in range(8):
            if (_ri * 13 + _ci * 7) % 3 == 0:
                continue
            _hx = 3043.0 + _ci * 6.3 + ((_ri * 37 + _ci * 11) % 10 - 5) * 0.45
            _hy2 = _hy + ((_ri * 29 + _ci * 17) % 10 - 5) * 0.28
            if _cv_us72 and _lines_dist(_hx, _hy2, [_cv_us72]) < 8.0:
                continue  # R30 #4: road-centreline setback
            _hh = (0.55 + ((_ri * 41 + _ci * 19) % 10) / 10 * 0.32) * 0.55
            _box_rot2(_hx, _hy2, sampler.sample(_hx, _hy2) - 0.04, 0.29, 0.05, _hh,
                      ((_ri * 53 + _ci * 23) % 12 - 6) * 0.017,
                      "trim_arch", "concrete_wall", M_CV_STONE)
            _cv_n[0] += 1
    # Perimeter oaks behind the cemetery (N edge + W edge, SV yaw315).
    _cv_proto = bpy.data.objects.get("gothic_oak")
    if _cv_proto is not None and _cv_proto.type == "MESH":
        for _ti, (_tx, _ty, _trot, _tsc) in enumerate((
                (3044.0, -2856.0, 0.6, 2.3), (3066.0, -2852.0, 1.8, 2.5),
                (3086.0, -2858.0, 2.9, 2.2), (3036.0, -2882.0, 1.2, 2.4),
                # R30 #4: 3 more canopy oaks over the cemetery back (north)
                # edge — SV small grey stones sit under trees, no sky gap.
                (3028.0, -2848.0, 1.1, 2.4), (3062.0, -2844.0, 2.0, 2.6),
                (3092.0, -2850.0, 0.4, 2.3))):
            _tdup = _cv_proto.copy()
            _tdup.name = f"Downtown_CV_Tree_{_ti + 1}"
            col.objects.link(_tdup)
            _tdup.hide_render = False
            _tdup.hide_viewport = False
            _tdup.location = (_tx, _ty, sampler.sample(_tx, _ty) - 0.1)
            _tdup.rotation_euler = (0.0, 0.0, _trot)
            _tdup.scale = (_tsc, _tsc, _tsc * 1.08)
            _cv_n[0] += 1
    # Crepe-myrtle tree at the cemetery SW corner (SV yaw0 left / yaw315).
    # AF-073/R28: (3090,-2903) bears -21deg at 19.8 m from the us72e pano
    # (fully in-frame left). R30 #2: pink dome spheres -> real tree form
    # via _add_crepe_tree (splayed trunks + dark-green flattened canopy +
    # pink flower clusters; _cv_pink kept for the flowers only).
    _myx, _myy = 3090.0, -2903.0
    _cv_n[0] += _add_crepe_tree(
        "Downtown_CV_Crepe", _myx, _myy, sampler.sample(_myx, _myy), col,
        _sv_wood, _bc_shrub, _cv_pink, face_dir=(0.36, -0.93))  # toward the us72e pano
    # Small brown cemetery sign at the field S edge, facing US-72 (SV yaw315).
    _csx, _csy = 3053.0, -2901.0
    _csgz = sampler.sample(_csx, _csy)
    for _dx in (-1.05, 1.05):
        _box_rot2(_csx + _dx, _csy, sampler.sample(_csx + _dx, _csy), 0.11, 0.11, 2.3, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _cv_n[0] += 1
    if "cemetery_sign" in _bc_sign_idx:
        _bc_textured_box(_csx, _csy - 0.06, _csgz + 1.7, 2.7, 0.1, 0.85, "-y",
                         _bc_sign_idx["cemetery_sign"])
        _bc_textured_box(_csx, _csy + 0.06, _csgz + 1.7, 2.7, 0.1, 0.85, "+y",
                         _bc_sign_idx["cemetery_sign"])
        _cv_n[0] += 2

    # NE church (OSM 642670833): baseline Tier1 box reads as a plain tan
    # wall with no visible brown roof/shrubs/sign. Additive fixes only.
    _cv_face = ((3142.0, -2884.5), (3197.0, -2884.5))
    for _b in osm["buildings"]:
        if str(_b.get("id")) != "642670833":
            continue
        _pts_c = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
        _ccx, _ccy, _csx2, _csy2, _cang = _footprint_box_params(_pts_c)
        # AF-034/AF-099: same small nave as Tier1 (polygon west end,
        # centre shifted -26.8 m along local y + 8 m east) so this roof
        # overlay sits on the rebuilt church, not the 44x78 mass.
        # R31 #1: R29 config 11x20, centre +8/+12 — keep in sync with Tier1.
        _ccx, _ccy = _ccx + 26.8 * math.sin(_cang) - 11.0, _ccy - 26.8 * math.cos(_cang) - 16.0  # MODEL-LOOP AF-399: sync Tier1/Downtown_CV/US72TailsProps
        # Enterable nave: Tier1 shell now has a doorway on the local -y
        # face below this roof overlay (eave pre-existing 4.55 vs wall
        # 4.8); this overlay is unchanged and does not seal it.
        _csx2, _csy2 = 11.0, 20.0
        _cz0 = _footprint_base_z(sampler, _ccx, _ccy, _csx2, _csy2, _cang)
        _tmp_c = MeshBuffer()
        _add_gable_roof(_tmp_c, 0.0, 0.0, 4.55, _csx2 + 1.2, _csy2 + 1.2, 3.0,
                        "trim_arch", "roof_shingle", M_CV_ROOFBR,
                        gable_mat_idx=M_CV_ROOFBR, gable_tile_id="roof_shingle")
        _append_transformed(detail, _tmp_c, (_ccx, _ccy, _cz0), _cang)
        _cv_n[0] += 1
        # AF-099: duplicate Downtown_CV steeple tower deleted — the single
        # steeple builder is US72TailsProps (front-ridge tower below).
        # Round cross window on the SW gable end (local +x end face).
        _nx, _ny = math.cos(_cang), math.sin(_cang)
        _face_d = (_csx2 + 1.2) / 2 + 0.12
        _gx2 = _ccx + _nx * _face_d
        _gy2 = _ccy + _ny * _face_d
        _gwz = _cz0 + 5.75
        from mathutils import Vector as _CvVec
        _wnq = _CvVec((_nx, _ny, 0.0)).to_track_quat("Z", "Y")
        # White rim disc + smaller dark glass disc in front of it.
        for _wi2, (_wr, _woff, _wmat) in enumerate(((0.95, 0.0, _bc_white),
                                                    (0.74, 0.1, _cv_dark))):
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=20, radius=_wr, depth=0.12,
                location=(_gx2 + _nx * _woff, _gy2 + _ny * _woff, _gwz))
            _wn = bpy.context.active_object
            _wn.name = f"Downtown_CV_CrossWindow_{_wi2}"
            _wn.rotation_mode = "QUATERNION"
            _wn.rotation_quaternion = _wnq
            _wn.data.materials.append(_wmat)
            for _c in list(_wn.users_collection):
                _c.objects.unlink(_wn)
            col.objects.link(_wn)
        _cwx, _cwy = _gx2 + _nx * 0.2, _gy2 + _ny * 0.2
        _cang2 = math.atan2(_ny, _nx)
        _box_rot2(_cwx, _cwy, _gwz - 0.52, 0.05, 0.13, 1.05, _cang2,
                  "trim_roads", "asphalt_plain", M_BC_WHITE)
        _box_rot2(_cwx, _cwy, _gwz + 0.12, 0.05, 0.7, 0.11, _cang2,
                  "trim_roads", "asphalt_plain", M_BC_WHITE)
        _cv_n[0] += 4
        # South-face line (for the shrub row below): local +x end face,
        # offset outward along the face normal to hug the wall.
        _fca = (_ccx + _nx * ((_csx2 + 1.2) / 2 + 0.9),
                _ccy + _ny * ((_csx2 + 1.2) / 2 + 0.9))
        _ty = (-_ny, _nx)
        _cv_face = ((_fca[0] - _ty[0] * (_csy2 / 2 - 4.0),
                     _fca[1] - _ty[1] * (_csy2 / 2 - 4.0)),
                    (_fca[0] + _ty[0] * (_csy2 / 2 - 4.0),
                     _fca[1] + _ty[1] * (_csy2 / 2 - 4.0)))
        break
    # Shrub row along the church south facade (SV yaw0/45), hugging the
    # Tier1 box south face line computed above.
    for _shi in range(13):
        _st = _shi / 12.0
        _shx = _cv_face[0][0] + (_cv_face[1][0] - _cv_face[0][0]) * _st
        _shy = _cv_face[0][1] + (_cv_face[1][1] - _cv_face[0][1]) * _st \
            + ((_shi * 31) % 5 - 2) * 0.3
        _shr = 0.85 + ((_shi * 37) % 10) / 10 * 0.35
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=_shr,
                                             location=(_shx, _shy,
                                                       sampler.sample(_shx, _shy) + _shr * 0.7))
        _sho = bpy.context.active_object
        _sho.name = f"Downtown_CV_Shrub_{_shi}"
        _sho.scale = (1.15, 1.15, 0.8)
        _sho.data.materials.append(_bc_shrub)
        for _c in list(_sho.users_collection):
            _c.objects.unlink(_sho)
        col.objects.link(_sho)
        _cv_n[0] += 1
    # Parody church signboard on twin posts at the lawn edge facing US-72.
    _chx, _chy = 3188.0, -2901.5
    for _dx in (-1.7, 1.7):
        _box_rot2(_chx + _dx, _chy, sampler.sample(_chx + _dx, _chy), 0.13, 0.13, 3.0, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _cv_n[0] += 1
    if "church_sign" in _bc_sign_idx:
        _chgz = sampler.sample(_chx, _chy)
        _bc_textured_box(_chx, _chy - 0.07, _chgz + 2.35, 4.6, 0.12, 1.3, "-y",
                         _bc_sign_idx["church_sign"])
        _bc_textured_box(_chx, _chy + 0.07, _chgz + 2.35, 4.6, 0.12, 1.3, "+y",
                         _bc_sign_idx["church_sign"])
        _cv_n[0] += 2

    # Junction markings: stop bar across the Civitan north arm
    # (raycast-placed on the road-ribbon top) + double-yellow centrelines.
    _sbx, _sby = 3100.3, -2903.0
    _box_rot2(_sbx, _sby, _sv_top_z(_sbx, _sby, 0.35) + 0.02, 6.2, 0.5, 0.05, 0.0,
              "trim_roads", "asphalt_plain", M_BC_WHITE)
    _cv_n[0] += 1
    for _s1, _s2 in (((3099.4, -2896.0), (3100.6, -2855.0)),
                     ((3097.5, -2928.0), (3093.5, -2985.0))):
        _ln = math.hypot(_s2[0] - _s1[0], _s2[1] - _s1[1])
        _ang = math.atan2(_s2[1] - _s1[1], _s2[0] - _s1[0])
        _px, _py = -math.sin(_ang), math.cos(_ang)
        _d = 2.0
        while _d < _ln - 1.0:
            _seg = min(11.0, _ln - _d)
            _mx = _s1[0] + math.cos(_ang) * (_d + _seg / 2)
            _my = _s1[1] + math.sin(_ang) * (_d + _seg / 2)
            for _off in (-0.19, 0.19):
                _x, _y = _mx + _px * _off, _my + _py * _off
                _box_rot2(_x, _y, _sv_top_z(_x, _y, 0.35) + 0.02, _seg, 0.13, 0.05, _ang,
                          "trim_roads", "asphalt_plain", M_CV_YELLOW)
                _cv_n[0] += 1
            _d += _seg
    # Stop sign on the NW corner: red face north (+y, toward Civitan
    # traffic), plain grey back south toward the US-72 pano (SV yaw0/315).
    _stx, _sty = 3092.8, -2899.0
    _stgz = sampler.sample(_stx, _sty)
    _box_rot2(_stx, _sty, _stgz, 0.08, 0.08, 2.7, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _cv_n[0] += 1
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42, depth=0.06,
                                        location=(_stx, _sty, _stgz + 2.15))
    _sto2 = bpy.context.active_object
    _sto2.name = "Downtown_CV_StopSign"
    _sto2.rotation_euler = (-math.pi / 2, 0.0, 0.0)  # local +z cap faces +y (north)
    _sto2.data.materials.append(_stop_grey)
    _stop_sp2 = project_root / "assets" / "textures" / "signs" / "stop_sign.png"
    if _stop_sp2.exists():
        _sto2.data.materials.append(_make_image_material("Mat_Sign_stop_sign", _stop_sp2, 0.55))
        for _spoly in _sto2.data.polygons:
            if _spoly.normal.z > 0.9:  # local +z cap faces +y after Rx-90
                _spoly.material_index = 1
    for _c in list(_sto2.users_collection):
        _c.objects.unlink(_sto2)
    col.objects.link(_sto2)
    _cv_n[0] += 1
    # Two north-side US-72 poles E of the junction (baseline yaw0/90 lacked
    # the NE-corner pole line) with crossarms, transformer can + sagging wires.
    _cv_tops = []
    for _pi3, (_ppx, _ppy) in enumerate(((3113.0, -2896.0), (3172.0, -2905.0))):
        _ppgz = sampler.sample(_ppx, _ppy) - 0.2
        _box_rot2(_ppx, _ppy, _ppgz, 0.34, 0.34, 10.5, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_ppx, _ppy, _ppgz + 9.55, 0.13, 2.4, 0.15, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_ppx, _ppy, _ppgz + 8.6, 0.12, 1.7, 0.13, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _cv_n[0] += 3
        if _pi3 == 0:
            _box_rot2(_ppx + 0.45, _ppy, _ppgz + 7.6, 0.65, 0.65, 1.1, 0.0,
                      "trim_roads", "asphalt_plain", M_BC_BLACK)
            _cv_n[0] += 1
        _cv_tops.append([(_ppx, _ppy + _oy, _ppgz + 9.55) for _oy in (-0.95, 0.95)]
                        + [(_ppx, _ppy + _oy, _ppgz + 8.6) for _oy in (-0.65, 0.65)])
    for _wi in range(4):
        _a, _b = _cv_tops[0][_wi], _cv_tops[1][_wi]
        _mid = ((_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2, (_a[2] + _b[2]) / 2 - 0.85)
        _cv_beam(_a, _mid, 0.045)
        _cv_beam(_mid, _b, 0.045)
        _cv_n[0] += 2

    # AF-054/056: Co.91 centreline dashes at true scale (3 m dash / 9 m gap,
    # 0.15 m wide) within 180 m of the downtown pano (2279.6,-3041.1). The
    # stage-1 asphalt_dashed_yellow tile is suppressed for way 7783603
    # (its dashes stretched to huge rectangles); raycast-seated here like
    # the Civitan markings above.
    _co91 = []
    for _r91 in osm["roads"]:
        if int(_r91.get("id", -1)) == 7783603:
            _co91 = [latlon_to_meters(_cc91[0], _cc91[1], lat0, lon0) for _cc91 in _r91["coords"]]
            break
    if len(_co91) >= 2:
        import bisect as _bis91
        _cum91 = [0.0]
        for _aa91, _bb91 in zip(_co91, _co91[1:]):
            _cum91.append(_cum91[-1] + math.hypot(_bb91[0] - _aa91[0], _bb91[1] - _aa91[1]))
        _i91 = min(range(len(_co91)),
                   key=lambda _j91: (_co91[_j91][0] - 2279.6) ** 2 + (_co91[_j91][1] + 3041.1) ** 2)
        _t91 = _cum91[_i91] - 180.0
        while _t91 < _cum91[_i91] + 180.0:
            if 0.0 <= _t91 < _cum91[-1]:
                _k91 = max(0, min(len(_cum91) - 2, _bis91.bisect_right(_cum91, _t91) - 1))
                _sg91 = _cum91[_k91 + 1] - _cum91[_k91] or 1.0
                _tt91 = (_t91 - _cum91[_k91]) / _sg91
                _ax91, _ay91 = _co91[_k91]
                _bx91, _by91 = _co91[_k91 + 1]
                _dx91 = _ax91 + (_bx91 - _ax91) * _tt91
                _dy91 = _ay91 + (_by91 - _ay91) * _tt91
                _box_rot2(_dx91, _dy91, _sv_top_z(_dx91, _dy91, 0.35) + 0.02, 3.0, 0.15, 0.05,
                          math.atan2(_by91 - _ay91, _bx91 - _ax91),
                          "trim_roads", "asphalt_plain", M_CV_YELLOW)
                _cv_n[0] += 1
            _t91 += 12.0

    # --- Lurleen St x US-72 SV loop (SV pano zOJ3-ylDXL6Aj-KvalYnPw at
    # (1485.1,-2407.5); baselines bl_lurleen_yaw*): NE house (OSM
    # 646104217) porch completion + stone skirt + brown roof overlay,
    # red-clay gravel drive + mailbox/trash at its mouth, stop bar +
    # stop sign (red face north to Lurleen traffic, grey back south to
    # the US-72 pano per SV yaw0) / delineators on Lurleen, west-arm
    # turn-arrow marking. Additive detail only; road items raycast-placed.
    # (Tier1 pale-green paint cannot change post-hoc on the merged mesh.)
    _lu_n = [0]
    _lu_clay = _make_solid_material("Mat_Downtown_LuClay", (0.60, 0.35, 0.22, 1.0), 0.95)
    M_LU_CLAY = len(materials); materials.append(_lu_clay)
    _lu_roofbr = _make_solid_material("Mat_Downtown_LuRoofBrown", (0.20, 0.11, 0.07, 1.0), 0.85)
    M_LU_ROOFBR = len(materials); materials.append(_lu_roofbr)
    for _b in osm["buildings"]:
        if str(_b.get("id")) != "646104217":
            continue
        _pts_lu = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
        _lx2, _ly2, _lsx2, _lsy2, _lang = _footprint_box_params(_pts_lu)
        _ux2, _uy2 = math.cos(_lang), math.sin(_lang)
        _vx2, _vy2 = -math.sin(_lang), math.cos(_lang)  # local +y (north face dir)
        _lz0 = _footprint_base_z(sampler, _lx2, _ly2, _lsx2, _lsy2, _lang)
        # Brown gable overlay over the dark Tier1 roof (eave just above the
        # 3.5 m Tier1 wall top; ridge proud of the Tier1 2.6 m rise).
        _tmp_lu = MeshBuffer()
        _add_gable_roof(_tmp_lu, 0.0, 0.0, 3.55, _lsx2 + 1.0, _lsy2 + 1.0, 2.8,
                        "trim_arch", "roof_shingle", M_LU_ROOFBR,
                        gable_mat_idx=1, gable_tile_id="siding_white")
        _append_transformed(detail, _tmp_lu, (_lx2, _ly2, _lz0), _lang)
        _lu_n[0] += 1
        # Stone skirt band along the south (US-72) face base.
        _skx = _lx2 - _vx2 * (_lsy2 / 2 + 0.06)
        _sky = _ly2 - _vy2 * (_lsy2 / 2 + 0.06)
        _skz = sampler.sample(_skx, _sky)
        _box_rot2(_skx, _sky, _skz + 0.42, _lsx2 * 0.94, 0.3, 0.85, _lang,
                  "trim_arch", "concrete_wall", M_CV_STONE)
        _lu_n[0] += 1
        # Porch completion on the east part of the south face: baseline
        # already has an awning slab on posts, so add only the missing
        # deck floor + dark-wood railing + corner posts under it.
        _pfx = _lx2 + _ux2 * 3.0 - _vx2 * (_lsy2 / 2 + 1.6)
        _pfy = _ly2 + _uy2 * 3.0 - _vy2 * (_lsy2 / 2 + 1.6)
        # Sampler height, NOT raycast: a downward ray here hits the
        # existing awning slab and floats the deck at awning level.
        _pfz = sampler.sample(_pfx, _pfy) + 0.05
        _box_rot2(_pfx, _pfy, _pfz + 0.12, 7.5, 3.2, 0.35, _lang,
                  "trim_arch", "wood_deck", M_SV_WOOD)
        _lu_n[0] += 1
        _frx = _pfx - _vx2 * 1.55
        _fry = _pfy - _vy2 * 1.55
        _box_rot2(_frx, _fry, _pfz + 1.05, 7.5, 0.09, 0.11, _lang,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_frx, _fry, _pfz + 0.62, 7.5, 0.06, 0.08, _lang,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _lu_n[0] += 2
        for _lxoff in (-3.5, -1.75, 0.0, 1.75, 3.5):
            _bx1 = _frx + _ux2 * _lxoff
            _by1 = _fry + _uy2 * _lxoff
            _box_rot2(_bx1, _by1, _pfz + 0.55, 0.09, 0.09, 0.8, _lang,
                      "trim_roads", "asphalt_plain", M_SV_WOOD)
            _lu_n[0] += 1
        for _lxoff in (-3.55, 3.55):
            # Railing-height newel posts only (round-1 posts to the awning
            # poked through the roofline; the baseline awning slab/posts
            # already carry the porch roof).
            _bx1 = _pfx + _ux2 * _lxoff - _vx2 * 1.45
            _by1 = _pfy + _uy2 * _lxoff - _vy2 * 1.45
            _box_rot2(_bx1, _by1, _pfz + 0.75, 0.16, 0.16, 1.15, _lang,
                      "trim_roads", "asphalt_plain", M_SV_WOOD)
            _lu_n[0] += 1
        # Red-clay gravel drive: strip from the US-72 edge (along local
        # -y from the porch front) to the porch, raycast-placed.
        _pfx2 = _pfx - _vx2 * 1.6
        _pfy2 = _pfy - _vy2 * 1.6
        _drx = _pfx2 - _vx2 * 6.5
        _dry = _pfy2 - _vy2 * 6.5
        _dra = math.atan2(_vy2, _vx2)
        _box_rot2(_drx, _dry, _sv_top_z(_drx, _dry, 0.3) + 0.04, 13.0, 3.4, 0.09, _dra,
                  "trim_roads", "asphalt_plain", M_LU_CLAY)
        _lu_n[0] += 1
        # Mailbox on a post at the west side of the drive mouth.
        _mbx2 = _drx - _vx2 * 5.5 - _ux2 * 2.3
        _mby2 = _dry - _vy2 * 5.5 - _uy2 * 2.3
        _mbg2 = sampler.sample(_mbx2, _mby2) - 0.05
        _box_rot2(_mbx2, _mby2, _mbg2, 0.09, 0.09, 1.1, math.radians(8),
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        bpy.ops.mesh.primitive_cube_add(location=(_mbx2, _mby2, _mbg2 + 1.18))
        _mbo2 = bpy.context.active_object
        _mbo2.name = "Downtown_LU_Mailbox"
        _mbo2.scale = (0.55, 0.26, 0.26)
        _mbo2.rotation_mode = "ZYX"
        _mbo2.rotation_euler = (0.0, math.radians(10), math.radians(-14))
        _mbo2.data.materials.append(_bc_black)
        for _c in list(_mbo2.users_collection):
            _c.objects.unlink(_mbo2)
        col.objects.link(_mbo2)
        _lu_n[0] += 2
        # Trash can on the grass east of the drive mouth.
        _tbx2 = _drx - _vx2 * 4.0 + _ux2 * 5.5
        _tby2 = _dry - _vy2 * 4.0 + _uy2 * 5.5
        _tbg2 = sampler.sample(_tbx2, _tby2) - 0.05
        _box_rot2(_tbx2, _tby2, _tbg2, 0.58, 0.68, 0.95, 0.3,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
        _box_rot2(_tbx2, _tby2, _tbg2 + 0.95, 0.64, 0.74, 0.09, 0.3,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
        _lu_n[0] += 2
        break
    # Stop bar across Lurleen just north of the US-72 junction mouth
    # (raycast-placed on the ribbon top).
    _sbx2, _sby2 = 1486.0, -2389.0
    _box_rot2(_sbx2, _sby2, _sv_top_z(_sbx2, _sby2, 0.35) + 0.02, 5.5, 0.5, 0.05, 0.0,
              "trim_roads", "asphalt_plain", M_BC_WHITE)
    _lu_n[0] += 1
    # Delineator posts (white post + red cap) along the Lurleen west verge.
    for _dy2 in (-2382.0, -2368.0, -2354.0):
        _dgz = sampler.sample(1479.8, _dy2)
        _box_rot2(1479.8, _dy2, _dgz, 0.13, 0.13, 0.95, 0.0,
                  "trim_roads", "asphalt_plain", M_BC_WHITE)
        _box_rot2(1479.8, _dy2, _dgz + 0.95, 0.15, 0.15, 0.22, 0.0,
                  "trim_roads", "asphalt_plain", M_BC_RED)
        _lu_n[0] += 2
    # Stop sign at the NW corner of the mouth: red face north (+y, to
    # Lurleen traffic), plain grey back south toward the US-72 pano.
    _stx2, _sty2 = 1478.0, -2392.0
    _stgz2 = sampler.sample(_stx2, _sty2)
    _box_rot2(_stx2, _sty2, _stgz2, 0.08, 0.08, 2.7, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _lu_n[0] += 1
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42, depth=0.06,
                                        location=(_stx2, _sty2, _stgz2 + 2.15))
    _sto3 = bpy.context.active_object
    _sto3.name = "Downtown_LU_StopSign"
    _sto3.rotation_euler = (-math.pi / 2, 0.0, 0.0)  # local +z cap faces +y (north)
    _sto3.data.materials.append(_stop_grey)
    _stop_sp3 = project_root / "assets" / "textures" / "signs" / "stop_sign.png"
    if _stop_sp3.exists():
        _sto3.data.materials.append(_make_image_material("Mat_Sign_stop_sign", _stop_sp3, 0.55))
        for _spoly in _sto3.data.polygons:
            if _spoly.normal.z > 0.9:  # local +z cap faces +y after Rx-90
                _spoly.material_index = 1
    for _c in list(_sto3.users_collection):
        _c.objects.unlink(_sto3)
    col.objects.link(_sto3)
    _lu_n[0] += 1
    # Turn-arrow marking in the westbound (north) lane of the US-72 west
    # arm, ~28 m west of the junction: shaft box + flattened 3-vert
    # prism head pointing west-northwest along the road.
    _wax, _way = 1457.9, -2388.0
    _wa_ang = math.atan2(9.1, -29.3)
    _box_rot2(_wax, _way, _sv_top_z(_wax, _way, 0.35) + 0.03, 3.4, 0.55, 0.05, _wa_ang,
              "trim_roads", "asphalt_plain", M_BC_WHITE)
    _lu_n[0] += 1
    _hx3 = _wax + math.cos(_wa_ang) * 2.1
    _hy3 = _way + math.sin(_wa_ang) * 2.1
    bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=0.95, depth=0.06,
                                        location=(_hx3, _hy3, _sv_top_z(_hx3, _hy3, 0.35) + 0.03))
    _aho = bpy.context.active_object
    _aho.name = "Downtown_LU_TurnArrowHead"
    _aho.rotation_euler = (0.0, 0.0, _wa_ang)  # prism apex (+x local) points westbound
    _aho.scale = (1.3, 0.75, 1.0)
    _aho.data.materials.append(_bc_white)
    for _c in list(_aho.users_collection):
        _c.objects.unlink(_aho)
    col.objects.link(_aho)
    _lu_n[0] += 1

    # --- College St x Cherry St SV loop (SV pano 3hXjntckPSxxJTg9j7X1eA
    # at (3089.9,-1985.0); baselines bl_cherrycoll_yaw*): T-junction (Cherry
    # dead-ends into College from the west). Baseline diffs: no DEAD END /
    # stop signs, no NW chain-link yard or red pickup, no NE concrete pad,
    # no College double-yellow, no SW twin poles; SE house Tier1 white +
    # dark roof already matches SV so roof overlay skipped, garage annex
    # missing. Additive detail only; road items raycast-placed.
    _cc_n = [0]
    _cc_red = _make_solid_material("Mat_Downtown_PickupRed", (0.42, 0.07, 0.07, 1.0), 0.5)
    M_CC_RED = len(materials); materials.append(_cc_red)
    _cc_sign_idx = None
    _cc_sign_sp = project_root / "assets" / "textures" / "signs" / "deadend_sign.png"
    if _cc_sign_sp.exists():
        _cc_sign_idx = len(materials)
        materials.append(_make_image_material("Mat_Sign_deadend_sign", _cc_sign_sp, 0.55))

    # DEAD END diamond at the NW corner verge (3080,-1980), inside the
    # yard fence corner. NOTE: SV yaw270 (looking west from the pano)
    # reads the sign front, so the textured face points EAST (+x toward
    # the junction pano); a west-facing board would show only its back.
    _dex, _dey = 3080.0, -1980.0
    _degz = sampler.sample(_dex, _dey) - 0.05
    _box_rot2(_dex, _dey, _degz, 0.08, 0.08, 2.1, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _cc_n[0] += 1
    if _cc_sign_idx is not None:
        _der = 0.63  # half-diagonal of the 0.9x0.9 diamond board
        _decx, _decz = _dex, _degz + 1.78
        _def = [(_decx + 0.035, _dey, _decz + _der), (_decx + 0.035, _dey - _der, _decz),
                (_decx + 0.035, _dey, _decz - _der), (_decx + 0.035, _dey + _der, _decz)]
        _deb = [(x_ - 0.07, y_, z_) for (x_, y_, z_) in _def]
        _de_base = len(detail.verts)
        detail.verts.extend(_def + _deb)
        _de_uv_f = [(0.5, 1.0), (0.0, 0.5), (0.5, 0.0), (1.0, 0.5)]
        detail.faces.append(tuple(_de_base + i for i in (0, 1, 2, 3)))  # +x front
        detail.uvs.append(_de_uv_f)
        detail.mat_indices.append(_cc_sign_idx)
        detail.faces.append(tuple(_de_base + 4 + i for i in (0, 3, 2, 1)))  # -x back
        detail.uvs.append([(0.0, 0.0)] * 4)
        detail.mat_indices.append(M_BC_BLACK)
        for _ei in range(4):  # thin edges, grey-black
            _ej = (_ei + 1) % 4
            detail.faces.append((_de_base + _ei, _de_base + _ej,
                                 _de_base + 4 + _ej, _de_base + 4 + _ei))
            detail.uvs.append([(0.0, 0.0)] * 4)
            detail.mat_indices.append(M_BC_BLACK)
        _cc_n[0] += 6
    else:  # fallback: plain yellow board facing east
        _box_rot2(_dex, _dey, _degz + 1.35, 0.06, 0.9, 0.9, 0.0,
                  "trim_roads", "asphalt_plain", M_CV_YELLOW)
        _cc_n[0] += 1

    # STOP sign on the Cherry south verge west of the junction
    # (3076,-1994; refined from the prescribed SW-corner spot so it sits
    # ~31 deg south of the west axis in yaw270 like SV, instead of
    # cropping out): red face west (-x, to Cherry traffic heading east
    # to College), grey back east to the pano (SV yaw270 shows it).
    _ssx, _ssy = 3076.0, -1994.0
    _ssgz = sampler.sample(_ssx, _ssy)
    _box_rot2(_ssx, _ssy, _ssgz, 0.08, 0.08, 2.7, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _cc_n[0] += 1
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42, depth=0.06,
                                        location=(_ssx, _ssy, _ssgz + 2.15))
    _sto4 = bpy.context.active_object
    _sto4.name = "Downtown_CC_StopSign"
    _sto4.rotation_euler = (0.0, -math.pi / 2, 0.0)  # local +z cap faces -x (west)
    _sto4.data.materials.append(_stop_grey)
    _stop_sp4 = project_root / "assets" / "textures" / "signs" / "stop_sign.png"
    if _stop_sp4.exists():
        _sto4.data.materials.append(_make_image_material("Mat_Sign_stop_sign", _stop_sp4, 0.55))
        for _spoly in _sto4.data.polygons:
            if _spoly.normal.z > 0.9:  # local +z cap faces -x after Ry-90
                _spoly.material_index = 1
    for _c in list(_sto4.users_collection):
        _c.objects.unlink(_sto4)
    col.objects.link(_sto4)
    _cc_n[0] += 1

    # NW house chain-link yard (OSM 647459196 x3063-3072 / y-1979..-1958):
    # fence rect refined to x3057..3083 / y-1982..-1952 (south run on the
    # Cherry north verge, east run on the College west verge), frame only
    # (posts + 2 rails, sports-fence pattern).
    _sv_fence_run(3057.0, -1952.0, 3083.0, -1952.0, 1.45)
    _sv_fence_run(3083.0, -1952.0, 3083.0, -1982.0, 1.45)
    _sv_fence_run(3083.0, -1982.0, 3057.0, -1982.0, 1.45)
    _sv_fence_run(3057.0, -1982.0, 3057.0, -1952.0, 1.45)
    # Red pickup in the east yard strip (baseline had no vehicle there):
    # merged body/cab boxes (dark red) + window band + 4 cylinder wheels,
    # oriented N-S (cab north), crude but distant behind the fence.
    _pux, _puy = 3077.0, -1968.0
    _pugz = sampler.sample(_pux, _puy) - 0.05
    _box_rot2(_pux, _puy, _pugz + 0.38, 1.8, 4.6, 0.68, 0.0,
              "trim_roads", "asphalt_plain", M_CC_RED)
    _box_rot2(_pux, _puy + 1.05, _pugz + 1.02, 1.68, 1.7, 0.72, 0.0,
              "trim_roads", "asphalt_plain", M_CC_RED)
    _box_rot2(_pux, _puy + 1.05, _pugz + 1.28, 1.72, 1.62, 0.3, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _cc_n[0] += 3
    for _wi3, (_wox, _woy) in enumerate(((-0.82, -1.55), (0.82, -1.55),
                                         (-0.82, 1.55), (0.82, 1.55))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.38, depth=0.24,
                                            location=(_pux + _wox, _puy + _woy, _pugz + 0.38))
        _who = bpy.context.active_object
        _who.name = f"Downtown_CC_PickupWheel_{_wi3}"
        _who.rotation_euler = (0.0, math.pi / 2, 0.0)  # axle along x (vehicle N-S)
        _who.data.materials.append(_bc_black)
        for _c in list(_who.users_collection):
            _c.objects.unlink(_who)
        col.objects.link(_who)
        _cc_n[0] += 1

    # SE house garage annex (OSM 647459229 east edge x~3125): white box +
    # white west door panel + dark roof slab, detached SE of the house
    # at (3128,-2019) — south-east rather than due east so it clears the
    # wide Tier1 house footprint from the pano (due-east spot at
    # (3130,-2010) hid entirely behind the house in the first renders).
    # (Tier1 house already white with dark roof per baseline -> no overlay.)
    _gax, _gay = 3128.0, -2019.0
    _gagz = sampler.sample(_gax, _gay) - 0.1
    _box_rot2(_gax, _gay, _gagz, 6.0, 6.5, 3.1, 0.0,
              "trim_arch", "siding_white", 1)
    _box_rot2(_gax - 3.06, _gay, _gagz + 0.05, 0.12, 3.4, 2.3, 0.0,
              "trim_arch", "siding_white", M_BC_WHITE)
    _box_rot2(_gax, _gay, _gagz + 3.1, 6.8, 7.3, 0.18, 0.0,
              "trim_arch", "roof_shingle", M_BC_ROOFDARK)
    _cc_n[0] += 3

    # NE vacant-lot concrete pad (SV yaw0 right foreground): thin slab,
    # raycast-placed on the grass top at (3108,-1963), ~11x7.5 m (shifted
    # west from the prescribed spot so it sits in the lens18 yaw0 frame
    # instead of cropping at the right edge).
    _pdx, _pdy = 3108.0, -1963.0
    _box_rot2(_pdx, _pdy, _sv_top_z(_pdx, _pdy, 0.05) - 0.03, 11.0, 7.5, 0.09, 0.0,
              "trim_roads", "sidewalk_concrete", 0)
    _cc_n[0] += 1

    # College St faded double-yellow: two strips offset +-0.18 m along
    # the OSM College way (7778578 pts, y -2044..-1905 within the
    # -2050..-1900 window), chunked <=12 m, raycast on the ribbon top
    # like the Bank/Civitan loops. Cherry St: none (per SV).
    _cc_way = [(3080.3, -2044.2), (3086.9, -2020.9), (3090.5, -1997.0),
               (3091.5, -1984.9), (3093.0, -1970.1), (3093.5, -1942.9),
               (3093.6, -1905.1), (3093.7, -1869.5)]
    for _a4, _b4 in zip(_cc_way, _cc_way[1:]):
        if _b4[1] < -2050.0 or _a4[1] > -1900.0:
            continue
        _ln4 = math.hypot(_b4[0] - _a4[0], _b4[1] - _a4[1])
        _ang4 = math.atan2(_b4[1] - _a4[1], _b4[0] - _a4[0])
        _px4, _py4 = -math.sin(_ang4), math.cos(_ang4)
        _d4 = 0.0
        while _d4 < _ln4 - 0.5:
            _seg4 = min(12.0, _ln4 - _d4)
            _mx4 = _a4[0] + math.cos(_ang4) * (_d4 + _seg4 / 2)
            _my4 = _a4[1] + math.sin(_ang4) * (_d4 + _seg4 / 2)
            for _off4 in (-0.18, 0.18):
                _x4, _y4 = _mx4 + _px4 * _off4, _my4 + _py4 * _off4
                _box_rot2(_x4, _y4, _sv_top_z(_x4, _y4, 0.35) + 0.02, _seg4, 0.13, 0.05, _ang4,
                          "trim_roads", "asphalt_plain", M_CV_YELLOW)
                _cc_n[0] += 1
            _d4 += _seg4

    # Twin utility poles at the SW corner (Cherry south verge at
    # (3071..3072.6,-1999) — refined west of the prescribed spot to
    # clear the existing College tree job at (3080.9,-2003.8) and to sit
    # ~34 deg south of the west axis in yaw270 like SV, instead of
    # cropping at the frame edge): paired poles 1.6 m apart E-W +
    # crossarms. Sagging wires skipped (time-boxed).
    for _px5 in (3071.0, 3072.6):
        _py5 = -1999.0
        _pgz5 = sampler.sample(_px5, _py5) - 0.1
        _box_rot2(_px5, _py5, _pgz5, 0.3, 0.3, 9.5, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_px5, _py5, _pgz5 + 8.35, 1.9, 0.12, 0.14, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_px5, _py5, _pgz5 + 7.75, 1.5, 0.1, 0.12, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _cc_n[0] += 3

    # --- Turner Lane x Hannah Dr SV loop (SV pano 1cPELeyLIA3OA9uHLG0Tcg
    # at (1106.14,-1475.43); baselines bl_turnerlane_yaw*): NE orange
    # crossroad diamond + HANNAH blade, junction manholes, SE-verge crepe
    # myrtle (triangulated from SV yaw45/90/135 at bearing ~90-95 deg,
    # ~15 m east of the pano — the prescribed NE-corner spot would sit
    # at the yaw90 left edge), SE-corner pole, Turner-north pole row, SE
    # white house (OSM 647450361) white-metal roof overlay + west carport
    # annex (SV yaw135 shows the dark carport at the house west end),
    # Turner-south faded double-yellow, W verge marker post, SW antenna
    # tower (SV bearing ~244 deg in yaw225/270). Additive detail only;
    # road-surface items raycast-placed like the Bank loop.
    _tl_n = [0]
    _tl_roofw = _make_solid_material("Mat_Downtown_TL_RoofWhite", (0.88, 0.88, 0.86, 1.0), 0.45)
    M_TL_ROOFW = len(materials); materials.append(_tl_roofw)
    _tl_grey = _make_solid_material("Mat_Downtown_TL_GreyBox", (0.55, 0.56, 0.58, 1.0), 0.7)
    M_TL_GREY = len(materials); materials.append(_tl_grey)
    _tl_sign_idx = None
    _tl_sign_sp = project_root / "assets" / "textures" / "signs" / "crossroad_sign.png"
    if _tl_sign_sp.exists():
        _tl_sign_idx = len(materials)
        materials.append(_make_image_material("Mat_Sign_crossroad_sign", _tl_sign_sp, 0.55))
    _tl_blade_idx = None
    _tl_blade_sp = project_root / "assets" / "textures" / "signs" / "street_sign_hannah.png"
    if _tl_blade_sp.exists():
        _tl_blade_idx = len(materials)
        materials.append(_make_image_material("Mat_Sign_street_sign_hannah", _tl_blade_sp, 0.55))

    # Orange crossroad diamond at the NE corner verge (1114,-1466;
    # SV yaw0 right foreground, yaw45 center-left): post + diamond quad
    # facing south (-y, toward Turner traffic / the pano), dark back.
    _sgx, _sgy = 1114.0, -1466.0
    _sggz = sampler.sample(_sgx, _sgy) - 0.05
    _box_rot2(_sgx, _sgy, _sggz, 0.08, 0.08, 3.0, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _tl_n[0] += 1
    if _tl_sign_idx is not None:
        _sgr = 0.46  # half-diagonal of the 0.92 m diamond board
        _sgcx, _sgcz = _sgx, _sggz + 2.0
        _sgf = [(_sgcx, _sgy - 0.035, _sgcz + _sgr), (_sgcx - _sgr, _sgy - 0.035, _sgcz),
                (_sgcx, _sgy - 0.035, _sgcz - _sgr), (_sgcx + _sgr, _sgy - 0.035, _sgcz)]
        _sgb = [(x_ - 0.0, y_ + 0.07, z_) for (x_, y_, z_) in _sgf]
        _sg_base = len(detail.verts)
        detail.verts.extend(_sgf + _sgb)
        detail.faces.append(tuple(_sg_base + i for i in (0, 1, 2, 3)))  # -y front
        detail.uvs.append([(0.5, 1.0), (0.0, 0.5), (0.5, 0.0), (1.0, 0.5)])
        detail.mat_indices.append(_tl_sign_idx)
        detail.faces.append(tuple(_sg_base + 4 + i for i in (0, 3, 2, 1)))  # +y back
        detail.uvs.append([(0.0, 0.0)] * 4)
        detail.mat_indices.append(M_BC_BLACK)
        for _ei2 in range(4):  # thin edges, black
            _ej2 = (_ei2 + 1) % 4
            detail.faces.append((_sg_base + _ei2, _sg_base + _ej2,
                                 _sg_base + 4 + _ej2, _sg_base + 4 + _ei2))
            detail.uvs.append([(0.0, 0.0)] * 4)
            detail.mat_indices.append(M_BC_BLACK)
        _tl_n[0] += 6
    else:  # fallback: plain amber diamond board facing south
        _box_rot2(_sgx, _sgy, _sggz + 1.6, 0.66, 0.05, 0.66, 0.0,
                  "trim_roads", "asphalt_plain", M_BC_AMBER)
        _tl_n[0] += 1
    # HANNAH DR blade above the diamond (SV yaw0), both faces.
    if _tl_blade_idx is not None:
        _bc_textured_box(_sgx, _sgy - 0.05, _sggz + 2.72, 1.5, 0.06, 0.32, "-y", _tl_blade_idx)
        _bc_textured_box(_sgx, _sgy + 0.05, _sggz + 2.72, 1.5, 0.06, 0.32, "+y", _tl_blade_idx)
        _tl_n[0] += 2

    # Junction manholes: flat dark cylinders on the Hannah/Turner
    # pavement (SV yaw90 foreground + yaw45 center; raycast z).
    for _mi, (_mhx, _mhy) in enumerate(((1112.0, -1473.0), (1121.0, -1465.0))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.7, depth=0.03,
                                            location=(_mhx, _mhy, _sv_top_z(_mhx, _mhy, 0.35) + 0.02))
        _mho = bpy.context.active_object
        _mho.name = f"Downtown_TL_Manhole_{_mi}"
        _mho.data.materials.append(_bc_black)
        for _c in list(_mho.users_collection):
            _c.objects.unlink(_mho)
        col.objects.link(_mho)
        _tl_n[0] += 1

    # Flowering crepe-myrtle on the SE verge east of Turner (triangulated
    # spot (1122,-1476)): trunk + pink canopy spheres + green base.
    _crx, _cry = 1122.0, -1476.0
    _crgz = sampler.sample(_crx, _cry) - 0.05
    _box_rot2(_crx, _cry, _crgz, 0.22, 0.22, 2.6, 0.0,
              "trim_roads", "asphalt_plain", M_SV_WOOD)
    _tl_n[0] += 1
    for _ci2, (_cox, _coy, _coz, _cor) in enumerate((
            (0.0, 0.0, 3.6, 1.75), (-1.5, 0.6, 4.2, 1.35), (1.5, -0.5, 4.0, 1.3))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=_cor,
                                             location=(_crx + _cox, _cry + _coy, _crgz + _coz))
        _cro = bpy.context.active_object
        _cro.name = f"Downtown_TL_Crepe_{_ci2}"
        _cro.scale = (1.15, 1.15, 0.8)
        _cro.data.materials.append(_cv_pink)
        for _c in list(_cro.users_collection):
            _c.objects.unlink(_cro)
        col.objects.link(_cro)
        _tl_n[0] += 1
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=1.6,
                                         location=(_crx + 0.2, _cry + 0.3, _crgz + 1.8))
    _crg = bpy.context.active_object
    _crg.name = "Downtown_TL_CrepeBase"
    _crg.scale = (1.4, 1.4, 0.6)
    _crg.data.materials.append(_bc_shrub)
    for _c in list(_crg.users_collection):
        _c.objects.unlink(_crg)
    col.objects.link(_crg)
    _tl_n[0] += 1

    # SE-corner utility pole (SV yaw90 foreground): pole + crossarms +
    # grey box at the base west side.
    _sepx, _sepy = 1115.0, -1479.0
    _sepgz = sampler.sample(_sepx, _sepy) - 0.1
    _box_rot2(_sepx, _sepy, _sepgz, 0.3, 0.3, 10.0, 0.0,
              "trim_roads", "asphalt_plain", M_SV_WOOD)
    _box_rot2(_sepx, _sepy, _sepgz + 9.1, 2.0, 0.12, 0.14, 0.0,
              "trim_roads", "asphalt_plain", M_SV_WOOD)
    _box_rot2(_sepx, _sepy, _sepgz + 8.4, 1.6, 0.1, 0.12, 0.0,
              "trim_roads", "asphalt_plain", M_SV_WOOD)
    _box_rot2(_sepx - 0.45, _sepy, _sepgz, 0.4, 0.4, 1.2, 0.0,
              "trim_roads", "asphalt_plain", M_TL_GREY)
    _tl_n[0] += 4

    # Turner north pole row, east verge (SV yaw0 wires + yaw45 left-edge
    # pole; baseline had no near poles on Turner Lane proper).
    for _npy in (-1445.0, -1415.0, -1385.0):
        _npgz = sampler.sample(1115.0, _npy) - 0.1
        _box_rot2(1115.0, _npy, _npgz, 0.28, 0.28, 9.5, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(1115.0, _npy, _npgz + 8.35, 1.9, 0.12, 0.14, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(1115.0, _npy, _npgz + 7.75, 1.5, 0.1, 0.12, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _tl_n[0] += 3

    # NE lawn shade oaks behind the sign (SV yaw0 right / yaw45 center;
    # linked prototype duplicates like the Civitan perimeter trees).
    _tl_proto = bpy.data.objects.get("gothic_oak")
    if _tl_proto is not None and _tl_proto.type == "MESH":
        for _oi, (_tox, _toy, _tosc, _torot) in enumerate((
                (1121.0, -1453.0, 2.3, 0.8), (1133.0, -1429.0, 2.5, 2.1))):
            _tdup2 = _tl_proto.copy()
            _tdup2.name = f"Downtown_TL_Oak_{_oi + 1}"
            col.objects.link(_tdup2)
            _tdup2.hide_render = False
            _tdup2.hide_viewport = False
            _tdup2.location = (_tox, _toy, sampler.sample(_tox, _toy) - 0.1)
            _tdup2.rotation_euler = (0.0, 0.0, _torot)
            _tdup2.scale = (_tosc, _tosc, _tosc * 1.08)
            _tl_n[0] += 1

    # SE white house (OSM 647450361): baseline Tier1 dark shingle gable
    # vs SV white low-pitch metal roof — additive white gable overlay
    # (Tier1 eave 3.5 m, ridge +0.35 m, footprint +1.0 m) + west-end
    # carport annex (dark back box, 2 posts, roof slab; SV yaw135).
    for _b in osm["buildings"]:
        if str(_b.get("id")) != "647450361":
            continue
        _pts_tl = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
        _tlhx, _tlhy, _tlhsx, _tlsy, _tlang = _footprint_box_params(_pts_tl)
        _tlhz0 = _footprint_base_z(sampler, _tlhx, _tlhy, _tlhsx, _tlsy, _tlang)
        _tmp_tl = MeshBuffer()
        _add_gable_roof(_tmp_tl, 0.0, 0.0, 3.5, _tlhsx + 1.0, _tlsy + 1.0,
                        min(2.6, min(_tlhsx, _tlsy) * 0.25) + 0.35,
                        "trim_arch", "roof_shingle", M_TL_ROOFW,
                        gable_mat_idx=M_TL_ROOFW, gable_tile_id="roof_shingle")
        _append_transformed(detail, _tmp_tl, (_tlhx, _tlhy, _tlhz0), _tlang)
        _tl_n[0] += 1
        break
    _cpx, _cpy = 1116.5, -1500.0
    _cpgz = sampler.sample(_cpx, _cpy) - 0.1
    _box_rot2(_cpx + 2.5, _cpy, _cpgz, 0.7, 6.5, 2.75, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    for _cpy2 in (-1503.0, -1497.0):
        _box_rot2(_cpx - 2.6, _cpy2, _cpgz, 0.18, 0.18, 2.75, 0.0,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
    _box_rot2(_cpx, _cpy, _cpgz + 2.75, 6.0, 7.0, 0.16, 0.0,
              "trim_roads", "asphalt_plain", M_BC_ROOFDARK)
    _tl_n[0] += 4

    # Turner south faded double-yellow: strips offset +-0.18 m along the
    # OSM Turner Lane way south of the pano, 70 m, chunked <=12 m,
    # raycast on the ribbon top (CherryColl College pattern).
    _tl_way = [(1106.14, -1475.43), (1106.3, -1505.1), (1106.0, -1642.6)]
    _tl_cum = 0.0
    for _a5, _b5 in zip(_tl_way, _tl_way[1:]):
        if _tl_cum >= 70.0:
            break
        _ln5 = math.hypot(_b5[0] - _a5[0], _b5[1] - _a5[1])
        _ang5 = math.atan2(_b5[1] - _a5[1], _b5[0] - _a5[0])
        _px5b, _py5b = -math.sin(_ang5), math.cos(_ang5)
        _d5 = 0.0
        while _d5 < _ln5 - 0.5 and _tl_cum < 70.0:
            _seg5 = min(12.0, _ln5 - _d5, 70.0 - _tl_cum)
            _mx5 = _a5[0] + math.cos(_ang5) * (_d5 + _seg5 / 2)
            _my5 = _a5[1] + math.sin(_ang5) * (_d5 + _seg5 / 2)
            for _off5 in (-0.18, 0.18):
                _x5, _y5 = _mx5 + _px5b * _off5, _my5 + _py5b * _off5
                _box_rot2(_x5, _y5, _sv_top_z(_x5, _y5, 0.35) + 0.02, _seg5, 0.13, 0.05, _ang5,
                          "trim_roads", "asphalt_plain", M_CV_YELLOW)
                _tl_n[0] += 1
            _d5 += _seg5
            _tl_cum += _seg5

    # Orange marker post on the west verge (SV yaw270 foreground /
    # yaw225 right): thin cylinder at (1099,-1476).
    _mkx, _mky = 1099.0, -1476.0
    _mkgz = sampler.sample(_mkx, _mky)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=1.2,
                                        location=(_mkx, _mky, _mkgz + 0.55))
    _mko = bpy.context.active_object
    _mko.name = "Downtown_TL_MarkerPost"
    _mko.data.materials.append(_bc_red)
    for _c in list(_mko.users_collection):
        _c.objects.unlink(_mko)
    col.objects.link(_mko)
    _tl_n[0] += 1

    # SW antenna tower on the 244-deg bearing (SV yaw225/270 thin tower
    # above the distant treeline; baseline yaw270 horizon gap there):
    # stepped lattice legs (34 m) + crossarms + top mast, grey.
    _twx2, _twy2 = 888.0, -1592.0
    _twgz = sampler.sample(_twx2, _twy2) - 0.1
    for _lvl in range(5):
        _inset = 3.0 - _lvl * 0.44 - 0.22
        for _sx6, _sy6 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            _box_rot2(_twx2 + _sx6 * _inset, _twy2 + _sy6 * _inset,
                      _twgz + _lvl * 6.8, 0.22, 0.22, 6.8, 0.0,
                      "trim_roads", "asphalt_plain", M_TL_GREY)
            _tl_n[0] += 1
    for _ch in (10.0, 20.0, 30.0):
        _cw = 2.0 * (3.0 - (_ch / 34.0) * 1.76) + 0.4
        _box_rot2(_twx2, _twy2, _twgz + _ch, _cw, 0.16, 0.16, 0.0,
                  "trim_roads", "asphalt_plain", M_TL_GREY)
        _box_rot2(_twx2, _twy2, _twgz + _ch, 0.16, _cw, 0.16, 0.0,
                  "trim_roads", "asphalt_plain", M_TL_GREY)
        _tl_n[0] += 2
    _box_rot2(_twx2, _twy2, _twgz + 34.0, 0.12, 0.12, 6.0, 0.0,
              "trim_roads", "asphalt_plain", M_TL_GREY)
    _tl_n[0] += 1

    # --- Lamoray Dr x Thornton Terr SV loop (SV pano GxwOyLLyYm1HE5uCKqEt7g
    # at (2088.3,-2044.6); baselines bl_lamoray_yaw*): T-junction (Thornton
    # south arm only; Louis St north arm is the centre road in yaw0).
    # Baseline diffs: all Tier1 houses plain white/dark-roof, no SE-corner
    # sign, no NE deck/canopy/picnic/vehicles, no SE porch/shrubs, no E
    # garage/play equipment, no Lamoray poles/wires, only one small tree
    # at the NE house. Tier1 sidewalks already line every corner (SV curb/
    # gutter only S corners -> globals left alone, noted not modelled).
    # Footprint checks (baseline + _footprint_box_params): NE brick =
    # OSM 647456393 (2108.9,-2010.7); SE ranch = OSM 647456384
    # (2121.2,-2066.7, sx24.4 ang90 -> long axis N-S, long front is its
    # WEST face toward Thornton, so the porch sits there, not on the
    # short north gable); E tan house = OSM 647456396 (2141.9,-2019.1)
    # with the SV white double garage on its south face west end (annex
    # projecting south, doors facing Lamoray), not an east-side annex.
    # Additive detail only; Tier1 wall paint cannot change post-hoc, so
    # only the badly-wrong Tier1 roof colours get gable overlays (SE
    # light roof, E tan roof; NE dark shingle already matches SV).
    _lm_n = [0]
    _lm_darkveh = _make_solid_material("Mat_Downtown_LM_DarkVeh", (0.07, 0.08, 0.09, 1.0), 0.5)
    M_LM_DARKVEH = len(materials); materials.append(_lm_darkveh)
    _lm_rooflight = _make_solid_material("Mat_Downtown_LM_RoofLight", (0.72, 0.65, 0.52, 1.0), 0.8)
    M_LM_ROOFLIGHT = len(materials); materials.append(_lm_rooflight)
    _lm_rooftan = _make_solid_material("Mat_Downtown_LM_RoofTan", (0.52, 0.36, 0.20, 1.0), 0.8)
    M_LM_ROOFTAN = len(materials); materials.append(_lm_rooftan)
    _lm_sign_sp = project_root / "assets" / "textures" / "signs" / "street_sign_thornton.png"
    _lm_sign_idx = None
    if _lm_sign_sp.exists():
        _lm_sign_idx = len(materials)
        materials.append(_make_image_material("Mat_Sign_street_sign_thornton", _lm_sign_sp, 0.55))

    # North-side Lamoray pole row (baseline yaw90/270 had none; SV yaw90
    # pole + yaw0 overhead wires): poles every ~35 m on the north verge
    # (y-2031), junction gap at x2090 skipped so no pole stands in the
    # yaw0 centre, crossarms N-S, sagging wires along the road.
    _lm_tops = []
    for _pi6, _ppx6 in enumerate((2020.0, 2055.0, 2125.0, 2160.0, 2195.0, 2230.0)):
        _ppy6 = -2031.0
        _ppgz6 = sampler.sample(_ppx6, _ppy6) - 0.1
        _box_rot2(_ppx6, _ppy6, _ppgz6, 0.3, 0.3, 10.0, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_ppx6, _ppy6, _ppgz6 + 9.3, 0.12, 2.4, 0.14, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_ppx6, _ppy6, _ppgz6 + 8.5, 0.12, 1.7, 0.12, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _lm_n[0] += 3
        if _ppx6 == 2160.0:  # transformer can (SV yaw90 pole)
            _box_rot2(_ppx6 + 0.45, _ppy6, _ppgz6 + 7.4, 0.65, 0.65, 1.1, 0.0,
                      "trim_roads", "asphalt_plain", M_BC_BLACK)
            _lm_n[0] += 1
        _lm_tops.append([(_ppx6, _ppy6 + _oy6, _ppgz6 + _oz6)
                         for _oy6, _oz6 in ((-0.95, 9.4), (0.95, 9.4),
                                            (-0.65, 8.6), (0.65, 8.6))])
    for _si6 in range(len(_lm_tops) - 1):
        for _wi6 in range(4):
            _a6, _b6 = _lm_tops[_si6][_wi6], _lm_tops[_si6 + 1][_wi6]
            _mid6 = ((_a6[0] + _b6[0]) / 2, (_a6[1] + _b6[1]) / 2,
                     (_a6[2] + _b6[2]) / 2 - 0.9)
            _cv_beam(_a6, _mid6, 0.045)
            _cv_beam(_mid6, _b6, 0.045)
            _lm_n[0] += 2

    # THORNTON TER blade + grey stop-sign back on the SE corner grass
    # (2108,-2048; refined from (2105,-2055) by bearing/baseline so it
    # sits left of the SE house in yaw90 like SV, ~96 deg bearing):
    # blade faces W/E for Lamoray traffic (text readable from the pano),
    # octagon below with plain grey back west toward the pano (SV).
    _thx, _thy = 2108.0, -2048.0
    _thgz = sampler.sample(_thx, _thy) - 0.05
    _box_rot2(_thx, _thy, _thgz, 0.09, 0.09, 2.9, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _lm_n[0] += 1
    if _lm_sign_idx is not None:
        _bc_textured_box(_thx, _thy + 0.85, _thgz + 2.5, 0.06, 2.2, 0.45, "-x",
                         _lm_sign_idx)
        _bc_textured_box(_thx + 0.08, _thy + 0.85, _thgz + 2.5, 0.06, 2.2, 0.45, "+x",
                         _lm_sign_idx)
        _lm_n[0] += 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42, depth=0.06,
                                        location=(_thx, _thy, _thgz + 1.9))
    _sto6 = bpy.context.active_object
    _sto6.name = "Downtown_LM_StopBack"
    _sto6.rotation_euler = (0.0, -math.pi / 2, 0.0)  # cap faces -x (west, pano)
    _sto6.data.materials.append(_stop_grey)
    for _c in list(_sto6.users_collection):
        _c.objects.unlink(_sto6)
    col.objects.link(_sto6)
    _lm_n[0] += 1

    # NE brick house (647456393): rear deck on the south face east end
    # (baseline plain; SV yaw0 right shows the deck at the SE corner).
    # Platform south of the south face + railing on south/east edges +
    # steps east (round-1 east-face deck sat outside the lens18 yaw0
    # frame at bearing ~50 deg, so it moved to the south face).
    _dkx, _dky = 2114.0, -2022.5
    _dkgz = sampler.sample(_dkx, _dky)
    _box_rot2(_dkx, _dky, _dkgz + 0.05, 5.5, 3.2, 0.35, 0.0,
              "trim_arch", "wood_deck", M_SV_WOOD)
    _lm_n[0] += 1
    for _rx6, _ry6, _rsx6, _rsy6 in ((_dkx + 2.65, _dky, 0.09, 3.2),
                                     (_dkx, _dky - 1.5, 5.5, 0.09)):
        _box_rot2(_rx6, _ry6, _dkgz + 1.0, _rsx6, _rsy6, 0.11, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_rx6, _ry6, _dkgz + 0.62, _rsx6 * 0.98 if _rsx6 > 1 else 0.06,
                  _rsy6 * 0.98 if _rsy6 > 1 else 0.06, 0.07, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _lm_n[0] += 2
    for _by6 in (-2023.8, -2022.6, -2021.4):
        _box_rot2(_dkx + 2.65, _by6, _dkgz + 0.4, 0.08, 0.08, 0.62, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _lm_n[0] += 1
    for _bx6 in (2112.0, 2113.2, 2114.4, 2115.6):
        _box_rot2(_bx6, _dky - 1.5, _dkgz + 0.4, 0.08, 0.08, 0.62, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _lm_n[0] += 1
    _box_rot2(_dkx + 3.6, _dky, _dkgz + 0.02, 1.8, 2.0, 0.2, 0.0,
              "trim_arch", "concrete_wall", 1)
    _lm_n[0] += 1

    # NE huge front oak (explicit copy, scale 2.6) at the SW front yard
    # corner (2101,-2020) — refined west of the prescribed (2110,-2015)
    # by baseline/SV bearings (round-1 at (2110,-2027) fell outside the
    # lens18 yaw0 frame at bearing ~51 deg; (2101,-2020) at ~27 deg sits
    # in yaw0 right-of-centre like SV, trunk clear of the SW wall).
    _lm_proto = bpy.data.objects.get("gothic_oak")
    if _lm_proto is not None and _lm_proto.type == "MESH":
        for _oi6, (_tox6, _toy6, _tosc6, _torot6) in enumerate((
                (2101.0, -2020.0, 2.6, 0.7), (2112.0, -2049.0, 1.6, 2.0))):
            _tdup6 = _lm_proto.copy()
            _tdup6.name = f"Downtown_LM_Tree_{_oi6 + 1}"
            col.objects.link(_tdup6)
            _tdup6.hide_render = False
            _tdup6.hide_viewport = False
            _tdup6.location = (_tox6, _toy6, sampler.sample(_tox6, _toy6) - 0.1)
            _tdup6.rotation_euler = (0.0, 0.0, _torot6)
            _tdup6.scale = (_tosc6, _tosc6, _tosc6 * 1.08)
            _lm_n[0] += 1

    # NE blue pop-up canopy in the west side yard (2096,-2024; baseline
    # yard empty where SV shows the tent left of the oak): 4 thin legs
    # + blue slab + 4-sided pyramid top (a flat slab reads edge-on as
    # a thin blue line from the pano; gazebo-cone pattern).
    _cnx, _cny = 2096.0, -2024.0
    _cngz = sampler.sample(_cnx, _cny)
    for _ox6, _oy7 in ((-1.05, -1.05), (1.05, -1.05), (-1.05, 1.05), (1.05, 1.05)):
        _box_rot2(_cnx + _ox6, _cny + _oy7, _cngz, 0.06, 0.06, 2.3, 0.0,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
        _lm_n[0] += 1
    _box_rot2(_cnx, _cny, _cngz + 2.3, 2.4, 2.4, 0.1, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLUE)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.75, radius2=0.08,
                                    depth=0.75,
                                    location=(_cnx, _cny, _cngz + 2.75))
    _cno6 = bpy.context.active_object
    _cno6.name = "Downtown_LM_CanopyTop"
    _cno6.rotation_euler = (0.0, 0.0, math.pi / 4)
    _cno6.data.materials.append(_bc_blue)
    for _c in list(_cno6.users_collection):
        _c.objects.unlink(_cno6)
    col.objects.link(_cno6)
    _lm_n[0] += 2
    # Picnic table under the oak SE side (2109,-2023): top slab +
    # 2 benches + 2 leg panels (SV yaw0, table right of oak trunk).
    _ptx, _pty = 2109.0, -2023.0
    _ptgz = sampler.sample(_ptx, _pty)
    _box_rot2(_ptx, _pty, _ptgz + 0.72, 1.9, 1.0, 0.07, 0.0,
              "trim_arch", "wood_deck", M_SV_WOOD)
    for _oy8 in (-0.75, 0.75):
        _box_rot2(_ptx, _pty + _oy8, _ptgz + 0.42, 1.9, 0.35, 0.07, 0.0,
                  "trim_arch", "wood_deck", M_SV_WOOD)
        _lm_n[0] += 1
    for _ox7 in (-0.7, 0.7):
        _box_rot2(_ptx + _ox7, _pty, _ptgz, 0.1, 1.6, 0.72, 0.0,
                  "trim_arch", "wood_deck", M_SV_WOOD)
        _lm_n[0] += 1
    _lm_n[0] += 1

    # NE vehicles on the west driveway strip (baseline yard empty; SV
    # yaw0 shows dark pickup + white sedan west of the canopy). Placed
    # at (2096,-2005)/(2099.5,-2002) N-S — NOT the prescribed (2130,-2035),
    # which lies on the Lamoray carriageway. Merged body/cab boxes +
    # window band + 4 cylinder wheels each (CherryColl pickup pattern).
    for _vi6, (_vx6, _vy6, _vmat6) in enumerate((
            (2096.0, -2005.0, M_LM_DARKVEH), (2099.5, -2002.0, M_BC_WHITE))):
        _vgz6 = sampler.sample(_vx6, _vy6) - 0.05
        _box_rot2(_vx6, _vy6, _vgz6 + 0.35, 1.8, 4.6, 0.68, 0.0,
                  "trim_roads", "asphalt_plain", _vmat6)
        _box_rot2(_vx6, _vy6 - 1.0, _vgz6 + 1.0, 1.68, 1.7, 0.72, 0.0,
                  "trim_roads", "asphalt_plain", _vmat6)
        _box_rot2(_vx6, _vy6 - 1.0, _vgz6 + 1.32, 1.72, 1.62, 0.3, 0.0,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
        _lm_n[0] += 3
        for _wi7, (_wox7, _woy7) in enumerate(((-0.82, -1.55), (0.82, -1.55),
                                               (-0.82, 1.55), (0.82, 1.55))):
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=10, radius=0.38, depth=0.24,
                location=(_vx6 + _wox7, _vy6 + _woy7, _vgz6 + 0.38))
            _who6 = bpy.context.active_object
            _who6.name = f"Downtown_LM_VehWheel_{_vi6}_{_wi7}"
            _who6.rotation_euler = (0.0, math.pi / 2, 0.0)
            _who6.data.materials.append(_bc_black)
            for _c in list(_who6.users_collection):
                _c.objects.unlink(_who6)
            col.objects.link(_who6)
            _lm_n[0] += 1

    # SE ranch (647456384) west-face porch + foundation shrubs (above
    # in the tree loop is its NW-corner small oak scale 1.6 at
    # (2112,-2049)): baseline west face plain white, SV shows white
    # porch steps/railing along the west front south of the big
    # shuttered window. Deck + 2 posts + roof slab + split railing
    # (gap at the steps) + 2 step boxes west.
    _sepx6, _sepy6 = 2112.6, -2064.5
    _sepgz6 = sampler.sample(_sepx6, _sepy6)
    _box_rot2(_sepx6, _sepy6, _sepgz6 + 0.05, 3.2, 9.0, 0.35, 0.0,
              "trim_arch", "wood_deck", M_SV_WOOD)
    _lm_n[0] += 1
    for _py7 in (-2068.0, -2061.0):
        _box_rot2(2111.4, _py7, _sepgz6, 0.14, 0.14, 2.5, 0.0,
                  "trim_arch", "siding_white", 1)
        _lm_n[0] += 1
    _box_rot2(_sepx6, _sepy6, _sepgz6 + 2.55, 3.9, 9.8, 0.16, 0.0,
              "trim_arch", "roof_shingle", M_LM_ROOFLIGHT)
    _lm_n[0] += 1
    for _ry7, _rln6 in ((-2067.4, 3.0), (-2061.8, 2.6)):
        _box_rot2(2111.2, _ry7, _sepgz6 + 1.0, 0.09, _rln6, 0.11, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(2111.2, _ry7, _sepgz6 + 0.62, 0.06, _rln6, 0.07, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _lm_n[0] += 2
    for _by7 in (-2068.5, -2067.0, -2065.8, -2063.2, -2061.9, -2060.7):
        _box_rot2(2111.2, float(_by7), _sepgz6 + 0.4, 0.08, 0.08, 0.62, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _lm_n[0] += 1
    _box_rot2(2109.8, -2064.5, sampler.sample(2109.8, -2064.5) + 0.02, 1.6, 2.4, 0.22, 0.0,
              "trim_arch", "concrete_wall", 1)
    _box_rot2(2110.7, -2064.5, sampler.sample(2110.7, -2064.5) + 0.02, 0.9, 2.4, 0.4, 0.0,
              "trim_arch", "concrete_wall", 1)
    _lm_n[0] += 2
    for _shi6, _shy6 in enumerate((-2057.5, -2059.5, -2071.0)):
        _shx6 = 2113.2
        _shr6 = 0.85
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=8, ring_count=6, radius=_shr6,
            location=(_shx6, _shy6, sampler.sample(_shx6, _shy6) + _shr6 * 0.7))
        _sho6 = bpy.context.active_object
        _sho6.name = f"Downtown_LM_SEShrub_{_shi6}"
        _sho6.scale = (1.15, 1.15, 0.8)
        _sho6.data.materials.append(_bc_shrub)
        for _c in list(_sho6.users_collection):
            _c.objects.unlink(_sho6)
        col.objects.link(_sho6)
        _lm_n[0] += 1

    # E tan house (647456396) garage annex on its south face west end
    # (baseline has no garage; SV yaw90 shows white double doors there
    # under the tan hip roof): white box + 2 south door panels + dark
    # roof slab (CherryColl garage pattern, doors rotated to south).
    _gax6, _gay6 = 2138.0, -2027.5
    _gagz6 = sampler.sample(_gax6, _gay6) - 0.1
    _box_rot2(_gax6, _gay6, _gagz6, 9.0, 5.0, 3.1, 0.0,
              "trim_arch", "siding_white", 1)
    for _dox6 in (-1.6, 1.6):
        _box_rot2(_gax6 + _dox6, _gay6 - 2.56, _gagz6 + 0.05, 2.7, 0.12, 2.2, 0.0,
                  "trim_arch", "siding_white", M_BC_WHITE)
        _lm_n[0] += 1
    _box_rot2(_gax6, _gay6, _gagz6 + 3.1, 9.8, 5.8, 0.18, 0.0,
              "trim_arch", "roof_shingle", M_BC_ROOFDARK)
    _lm_n[0] += 1

    # E play equipment in the north-side lawn west of the tan house
    # (baseline bare; SV yaw90 left foreground): trampoline (dark
    # cylinder r1.1 h0.25 on 4 legs) at (2130,-2028) + swing frame
    # (2 A-frame leg pairs + top bar + 2 seats) at (2118,-2028).
    _trx, _try = 2130.0, -2028.0
    _trgz = sampler.sample(_trx, _try)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.1, depth=0.25,
                                        location=(_trx, _try, _trgz + 0.35))
    _tro6 = bpy.context.active_object
    _tro6.name = "Downtown_LM_Trampoline"
    _tro6.data.materials.append(_bc_black)
    for _c in list(_tro6.users_collection):
        _c.objects.unlink(_tro6)
    col.objects.link(_tro6)
    _lm_n[0] += 1
    for _ox8, _oy9 in ((-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)):
        _box_rot2(_trx + _ox8, _try + _oy9, _trgz, 0.08, 0.08, 0.35, 0.0,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
        _lm_n[0] += 1
    _swx, _swy = 2118.0, -2028.0
    _swgz = sampler.sample(_swx, _swy)
    for _ox9 in (-1.9, 1.9):
        for _oy10 in (-0.7, 0.7):
            _box_rot2(_swx + _ox9, _swy + _oy10, _swgz, 0.09, 0.09, 2.3, 0.0,
                      "trim_roads", "asphalt_plain", M_BC_BLUE)
            _lm_n[0] += 1
    _box_rot2(_swx, _swy, _swgz + 2.25, 4.2, 0.1, 0.1, 0.0,
              "trim_roads", "asphalt_plain", M_BC_RED)
    _lm_n[0] += 1
    for _sox6 in (-0.9, 0.9):
        _box_rot2(_swx + _sox6, _swy, _swgz + 0.55, 0.55, 0.2, 0.07, 0.0,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
        _lm_n[0] += 1

    # E mailbox on a post at the road edge east of the tan house
    # ((2159,-2031) is the pole spot and (2168,-2031) hides behind that
    # pole on the same bearing, so (2178,-2031) well east of it).
    _mbx6, _mby6 = 2178.0, -2031.0
    _mbgz6 = sampler.sample(_mbx6, _mby6) - 0.05
    _box_rot2(_mbx6, _mby6, _mbgz6, 0.09, 0.09, 1.1, math.radians(8),
              "trim_roads", "asphalt_plain", M_SV_WOOD)
    bpy.ops.mesh.primitive_cube_add(location=(_mbx6, _mby6, _mbgz6 + 1.18))
    _mbo6 = bpy.context.active_object
    _mbo6.name = "Downtown_LM_MailboxE"
    _mbo6.scale = (0.55, 0.26, 0.26)
    _mbo6.rotation_mode = "ZYX"
    _mbo6.rotation_euler = (0.0, math.radians(10), math.radians(-14))
    _mbo6.data.materials.append(_bc_black)
    for _c in list(_mbo6.users_collection):
        _c.objects.unlink(_mbo6)
    col.objects.link(_mbo6)
    _lm_n[0] += 2

    # Roof overlays for the two badly-wrong Tier1 roofs (SE light roof
    # over dark Tier1, E tan roof over dark Tier1; Civitan/Lurleen
    # _footprint_box_params gable-overlay pattern, eave just above the
    # Tier1 wall top, ridge proud of the Tier1 rise).
    for _b in osm["buildings"]:
        _bid6 = str(_b.get("id"))
        if _bid6 not in ("647456384", "647456396"):
            continue
        _pts_lm = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
        _lmx, _lmy, _lsx6, _lsy6, _lang6 = _footprint_box_params(_pts_lm)
        _lz06 = _footprint_base_z(sampler, _lmx, _lmy, _lsx6, _lsy6, _lang6)
        _rmat6 = M_LM_ROOFLIGHT if _bid6 == "647456384" else M_LM_ROOFTAN
        _tmp_lm = MeshBuffer()
        _add_gable_roof(_tmp_lm, 0.0, 0.0, 3.5, _lsx6 + 1.0, _lsy6 + 1.0,
                        min(2.6, min(_lsx6, _lsy6) * 0.25) + 0.35,
                        "trim_arch", "roof_shingle", _rmat6,
                        gable_mat_idx=_rmat6, gable_tile_id="roof_shingle")
        _append_transformed(detail, _tmp_lm, (_lmx, _lmy, _lz06), _lang6)
        _lm_n[0] += 1

    # --- TLBend: Turner Lindsey west bend, light loop (SV pano woHAOxM7Zbs
    # 10g1rWX6aRg at (-485.8,-185.7), yaw=true north; baselines
    # bl_tlbend_yaw*): N curves right into a dense canopy tunnel (baseline:
    # one oak ~35 m NE + one distant cypress, high/sparse roadside trees,
    # no tar patches, no gravel pull-off); E is a bare tan field slab with
    # fence/pole (SV: dense woods on raised leafy bank, hollow-trunk tree);
    # S opens abruptly to bright field E / scrub W (baseline opening there
    # already); W is empty (SV: dense woods, leaf litter, small pale
    # gravel apron at the west verge by twin trees, yaw315 foreground).
    # Additive only; NO Coleman Dr junction/feature here (~479 m ESE in
    # SV geography, nothing within ~347 m). Pre-existing streetscape wire
    # fences + field-patch slabs overlapping the bend are out of scope.
    # Hollow-trunk detail skipped: no prototype has a trunk cavity.
    _tlb_n = [0]
    _tlb_tar = _make_solid_material("Mat_Downtown_TarPatch", (0.05, 0.05, 0.06, 1.0), 0.9)
    M_TLB_TAR = len(materials); materials.append(_tlb_tar)
    # OSM Turner Lindsey way pts in the bend window (y -247..-121, verified
    # against the baseline renders / road ribbon).
    _tlb_way = [(-479.3, -247.2), (-482.7, -205.0), (-483.4, -188.9),
                (-482.6, -173.0), (-479.8, -157.2), (-471.8, -134.7),
                (-468.1, -127.6), (-464.0, -120.7)]

    def _tlb_pt(y_target, off_west):
        for _a7, _b7 in zip(_tlb_way, _tlb_way[1:]):
            if _a7[1] <= y_target <= _b7[1]:
                _tt = (y_target - _a7[1]) / ((_b7[1] - _a7[1]) or 1.0)
                _cx7 = _a7[0] + (_b7[0] - _a7[0]) * _tt
                _dx7, _dy7 = _b7[0] - _a7[0], _b7[1] - _a7[1]
                _ln7 = math.hypot(_dx7, _dy7) or 1.0
                # left-of-heading perp (-dy, dx): west while heading north
                return (_cx7 - (_dy7 / _ln7) * off_west,
                        y_target + (_dx7 / _ln7) * off_west,
                        math.atan2(_dy7, _dx7))
        _lx7, _ly7 = _tlb_way[-1]
        return (_lx7, _ly7, math.pi / 2)

    _tlb_bcenters = []
    for _b7 in osm["buildings"]:
        _pts7 = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b7["coords"]]
        if _pts7:
            _tlb_bcenters.append((sum(p[0] for p in _pts7) / len(_pts7),
                                  sum(p[1] for p in _pts7) / len(_pts7)))

    # Canopy tunnel: explicit jobs appended to tree_jobs before its placed
    # loop (below); both sides along the bend, trunks 9-13 m off centre.
    _tlb_tree_jobs = []
    _tlb_cypress = {(1, -211.0), (-1, -159.0), (1, -133.0)}
    _ti7 = 0
    for _yy7 in (-237.0, -224.0, -211.0, -198.0, -185.0, -172.0, -159.0,
                 -146.0, -133.0, -124.0):
        for _sign7 in (1, -1):  # +1 west, -1 east
            _off7 = 9.0 + ((_ti7 * 29) % 9) * 0.5
            _x7, _y7, _ang7 = _tlb_pt(_yy7, _sign7 * _off7)
            if all(math.hypot(_x7 - _bx7, _y7 - _by7) > 11.0
                   for _bx7, _by7 in _tlb_bcenters):
                _rot7 = ((_ti7 * 53) % 360) * math.pi / 180.0
                if (_sign7, _yy7) in _tlb_cypress:
                    _tlb_tree_jobs.append(("dark_cypress", _x7, _y7, _rot7,
                                           (2.2, 2.2, 2.2 * 1.15)))
                else:
                    _sc7 = 2.4 + ((_ti7 * 37) % 10) * 0.06
                    _tlb_tree_jobs.append(("gothic_oak", _x7, _y7, _rot7,
                                           (_sc7, _sc7, _sc7 * 1.08)))
                _tlb_n[0] += 1
            _ti7 += 1

    # Gravel pull-off at the NW/west verge near the twin trees (SV yaw315):
    # pale thin strip 10 x 3.5 m, centre 5.2 m west of centreline at
    # y~-178 (final ~(-488.0,-177.7)), east edge at the road shoulder.
    _gx7, _gy7, _gang7 = _tlb_pt(-178.0, 5.2)
    _box_rot2(_gx7, _gy7, sampler.sample(_gx7, _gy7) + 0.03, 10.0, 3.5, 0.08,
              _gang7, "trim_roads", "sidewalk_concrete", 0)
    _tlb_n[0] += 1

    # Tar patches on the carriageway (SV yaw0/45, dark patches ~15-30 m
    # northbound): 4 thin boxes raycast-placed on the ribbon top.
    for _ty7, _toff7 in ((-205.0, 0.8), (-168.0, -0.7), (-152.0, 0.6),
                         (-138.0, -1.0)):
        _x7, _y7, _ang7 = _tlb_pt(_ty7, _toff7)
        _box_rot2(_x7, _y7, _sv_top_z(_x7, _y7, 0.35) + 0.015, 0.9, 0.6, 0.02,
                  _ang7, "trim_roads", "asphalt_plain", M_TLB_TAR)
        _tlb_n[0] += 1

    # --- TLNorth: Turner Lindsey x Lauderdale Co. 92 T-terminus (SV pano
    # 2dLl9tAUBcg4T7Tr26cfhA at (-54.9,1580.6), yaw=true; baselines
    # bl_tlnorth_yaw*): NE grey 2-storey house (OSM 650376873 at
    # (-34.6,1612.3), LotTlRem white 1-storey, no porch) gets grey south/
    # west shells + stone base + south porch + dark roof overlay; NW
    # pasture post-and-wire fence x-160..-60 at y~1608 with ajar gate at
    # (-120,1608); distant red barn missing at bearing ~340 (new small
    # red barn at (-137,1807)); SW green-roof shed is OSM 650376877 at
    # (-79.6,1560.2) on the pano bearing-219 sightline (white shell +
    # green gable); antenna masts SW refined onto SV sightlines
    # (bearing ~222/-119,1510 h36 and ~202/-104,1460 h32; the raw
    # (-260,1420)/(-300,1380) points sit on one bearing-232 line 260 m+
    # out, where a 35 m mast hides behind the tree line); SE-corner
    # LAUDERDALE CO 92 blade at (-38,1570) (normal +/-y); Co. 92 north
    # pole row every 40 m (baseline had none; wires skipped).
    _tln_n = [0]
    _tln_grey = _make_solid_material("Mat_Downtown_HouseGrey", (0.42, 0.43, 0.42, 1.0), 0.85)
    _tln_stone = _make_solid_material("Mat_Downtown_StoneBase", (0.38, 0.34, 0.28, 1.0), 0.95)
    _tln_roofdark = _make_solid_material("Mat_Downtown_RoofDarkGrey", (0.13, 0.13, 0.14, 1.0), 0.9)
    _tln_red = _make_solid_material("Mat_Downtown_BarnRed", (0.52, 0.10, 0.07, 1.0), 0.8)
    _tln_mast = _make_solid_material("Mat_Downtown_MastGrey", (0.36, 0.37, 0.38, 1.0), 0.45, metallic=0.35)
    M_TLN_GREY = len(materials); materials.append(_tln_grey)
    M_TLN_STONE = len(materials); materials.append(_tln_stone)
    M_TLN_ROOFDARK = len(materials); materials.append(_tln_roofdark)
    M_TLN_RED = len(materials); materials.append(_tln_red)
    M_TLN_MAST = len(materials); materials.append(_tln_mast)

    def _tln_rp(cx_, cy_, ang_, lx_, ly_):
        return (cx_ + lx_ * math.cos(ang_) - ly_ * math.sin(ang_),
                cy_ + lx_ * math.sin(ang_) + ly_ * math.cos(ang_))

    # NE house dressing (LotTlRem dims for 650376873).
    _nhx, _nhy, _nhang = -34.6, 1612.3, math.radians(93.9)
    _nhsx, _nhsy = 26.8, 15.4
    _nhcz = _footprint_base_z(sampler, _nhx, _nhy, _nhsx, _nhsy, _nhang)
    for _lx9, _ly9, _sx9, _sy9 in ((-13.44, 0.0, 0.08, _nhsy), (0.0, 7.74, _nhsx, 0.08)):
        _x9, _y9 = _tln_rp(_nhx, _nhy, _nhang, _lx9, _ly9)
        _box_rot2(_x9, _y9, _nhcz, _sx9, _sy9, 3.2, _nhang,
                  "trim_arch", "siding_white", M_TLN_GREY)
        _tln_n[0] += 1
    _x9, _y9 = _tln_rp(_nhx, _nhy, _nhang, -13.55, 0.0)
    _box_rot2(_x9, _y9, _nhcz, 0.28, 13.0, 0.9, _nhang,
              "trim_arch", "concrete_wall", M_TLN_STONE)
    _tln_n[0] += 1
    _x9, _y9 = _tln_rp(_nhx, _nhy, _nhang, -14.6, 0.0)
    _box_rot2(_x9, _y9, _nhcz + 0.02, 2.4, 12.0, 0.18, _nhang,
              "trim_roads", "sidewalk_concrete", 0)
    _x9, _y9 = _tln_rp(_nhx, _nhy, _nhang, -14.7, 0.0)
    _box_rot2(_x9, _y9, _nhcz + 2.55, 2.8, 12.4, 0.14, _nhang,
              "trim_arch", "roof_shingle", M_TLN_ROOFDARK)
    for _ly9 in (-5.5, -1.8, 1.8, 5.5):
        _x9, _y9 = _tln_rp(_nhx, _nhy, _nhang, -15.5, _ly9)
        _box_rot2(_x9, _y9, _nhcz, 0.16, 0.16, 2.55, _nhang,
                  "trim_arch", "siding_white", M_BC_WHITE)
    _tln_n[0] += 6
    _tmp_nh = MeshBuffer()
    _add_gable_roof(_tmp_nh, 0.0, 0.0, 0.0, _nhsx + 0.8, _nhsy + 0.8, 2.6,
                    "trim_arch", "roof_shingle", M_TLN_ROOFDARK,
                    gable_mat_idx=M_TLN_GREY, gable_tile_id="siding_white")
    _append_transformed(detail, _tmp_nh, (_nhx, _nhy, _nhcz + 3.15), _nhang)
    _tln_n[0] += 1

    # NW pasture fence + ajar gate (posts 4 m, 2 wire rails, gate gap).
    _fy9 = 1608.0
    _fx9 = -160.0
    while _fx9 <= -60.0:
        if not (-124.0 <= _fx9 <= -116.0):
            _gz9 = sampler.sample(_fx9, _fy9)
            _box_rot2(_fx9, _fy9, _gz9, 0.13, 0.13, 1.15, 0.0,
                      "trim_arch", "wood_deck", M_SV_WOOD)
            _tln_n[0] += 1
        _fx9 += 4.0
    _fx9 = -160.0
    while _fx9 < -60.0:
        if not (-124.0 <= _fx9 + 2.0 <= -116.0):
            _mgz9 = sampler.sample(_fx9 + 2.0, _fy9)
            for _rz9 in (0.55, 1.0):
                _box_rot2(_fx9 + 2.0, _fy9, _mgz9 + _rz9, 4.0, 0.04, 0.04, 0.0,
                          "trim_roads", "asphalt_plain", M_BC_BLACK)
                _tln_n[0] += 1
        _fx9 += 4.0
    _ggx9, _ggy9 = -124.0 + 1.9 * math.cos(math.radians(28.0)), _fy9 + 1.9 * math.sin(math.radians(28.0))
    _box_rot2(_ggx9, _ggy9, sampler.sample(_ggx9, _ggy9), 3.8, 0.07, 1.0, math.radians(28.0),
              "trim_arch", "wood_deck", M_SV_WOOD)
    _tln_n[0] += 1

    # Distant red barn NW (missing at the SV bearing-340 sightline).
    _bgz9 = sampler.sample(-137.0, 1807.0) - 0.1
    _box_rot2(-137.0, 1807.0, _bgz9, 14.0, 8.0, 4.2, 0.0,
              "trim_arch", "brick_red", M_TLN_RED)
    _tmp_bg = MeshBuffer()
    _add_gable_roof(_tmp_bg, 0.0, 0.0, 0.0, 14.8, 8.8, 2.0,
                    "trim_arch", "roof_shingle", M_TLN_ROOFDARK,
                    gable_mat_idx=M_TLN_RED, gable_tile_id="brick_red")
    _append_transformed(detail, _tmp_bg, (-137.0, 1807.0, _bgz9 + 4.15), 0.0)
    _tln_n[0] += 2

    # SW green-roof shed: white shell + green gable over LotTlRem shed
    # 650376877 (-79.6,1560.2, 7.2x6.7 @118deg, wall 2.4, ridge 1.6).
    _sdx, _sdy, _sdang = -79.6, 1560.2, math.radians(118.0)
    _sdcz = _footprint_base_z(sampler, _sdx, _sdy, 7.5, 7.0, _sdang)
    _box_rot2(_sdx, _sdy, _sdcz, 7.5, 7.0, 2.45, _sdang,
              "trim_arch", "siding_white", M_BC_WHITE)
    _tmp_sd = MeshBuffer()
    _add_gable_roof(_tmp_sd, 0.0, 0.0, 0.0, 7.9, 7.4, 1.9,
                    "trim_arch", "roof_shingle", M_SV_GREEN,
                    gable_mat_idx=M_BC_WHITE, gable_tile_id="siding_white")
    _append_transformed(detail, _tmp_sd, (_sdx, _sdy, _sdcz + 2.35), _sdang)
    _tln_n[0] += 2

    # Antenna masts SW (stepped lattice legs + crossarms, grey).
    def _tln_mast(mx_, my_, height_, base_off_):
        _mgz = sampler.sample(mx_, my_) - 0.1
        _tiers = ((0.0, 1.4), (height_ * 0.38, 0.95), (height_ * 0.68, 0.55))
        for _ti9, (_tz9, _off9) in enumerate(_tiers):
            _th9 = height_ * (0.38 if _ti9 < 2 else 0.32)
            for _sx9 in (-_off9, _off9):
                for _sy9 in (-_off9, _off9):
                    _box_rot2(mx_ + _sx9, my_ + _sy9, _mgz + _tz9, 0.15, 0.15, _th9, 0.0,
                              "trim_roads", "asphalt_plain", M_TLN_MAST)
            _box_rot2(mx_, my_ + _off9, _mgz + _tz9 + _th9 - 0.1, _off9 * 2 + 0.15, 0.09, 0.09, 0.0,
                      "trim_roads", "asphalt_plain", M_TLN_MAST)
            _box_rot2(mx_ + _off9, my_, _mgz + _tz9 + _th9 - 0.1, 0.09, _off9 * 2 + 0.15, 0.09, 0.0,
                      "trim_roads", "asphalt_plain", M_TLN_MAST)
        _box_rot2(mx_, my_, _mgz + height_, 0.14, 0.14, 2.2, 0.0,
                  "trim_roads", "asphalt_plain", M_TLN_MAST)
        for _cz9, _cl9 in ((height_ - 4.0, 5.0), (height_ - 1.6, 3.4), (height_ + 1.2, 2.0)):
            _box_rot2(mx_, my_, _mgz + _cz9, _cl9, 0.08, 0.08, 0.0,
                      "trim_roads", "asphalt_plain", M_TLN_MAST)
            _box_rot2(mx_, my_, _mgz + _cz9 - 0.7, 0.08, _cl9 * 0.9, 0.08, 0.0,
                      "trim_roads", "asphalt_plain", M_TLN_MAST)
        return 3 * 6 + 1 + 6

    _tln_n[0] += _tln_mast(-119.0, 1510.0, 36.0, 0.0)
    _tln_n[0] += _tln_mast(-104.0, 1460.0, 32.0, 0.0)

    # SE-corner county-road blade (post + double-faced textured board,
    # board plane E-W so faces read north/south from the Turner approach).
    _blx, _bly = -38.0, 1570.0
    _blgz = sampler.sample(_blx, _bly) - 0.05
    _box_rot2(_blx, _bly, _blgz, 0.08, 0.08, 2.9, 0.0,
              "trim_roads", "asphalt_plain", M_BC_BLACK)
    _tln_n[0] += 1
    if "street_sign_co92" in _bc_sign_idx:
        _bc_textured_box(_blx, _bly + 0.05, _blgz + 2.62, 2.0, 0.05, 0.4, "+y",
                         _bc_sign_idx["street_sign_co92"])
        _bc_textured_box(_blx, _bly - 0.05, _blgz + 2.62, 2.0, 0.05, 0.4, "-y",
                         _bc_sign_idx["street_sign_co92"])
        _tln_n[0] += 2

    # Co. 92 north pole row (every ~40 m, crossarms; wires skipped).
    _px9 = -200.0
    while _px9 <= 160.0:
        _py9 = 1601.0
        if all(math.hypot(_px9 - _bx9, _py9 - _by9) > 14.0
               for _bx9, _by9 in _tlb_bcenters):
            _pgz9 = sampler.sample(_px9, _py9) - 0.05
            _box_rot2(_px9, _py9, _pgz9, 0.30, 0.30, 9.0, 0.0,
                      "trim_arch", "wood_deck", M_SV_WOOD)
            _box_rot2(_px9, _py9, _pgz9 + 8.33, 1.8, 0.12, 0.14, 0.0,
                      "trim_arch", "wood_deck", M_SV_WOOD)
            _box_rot2(_px9, _py9, _pgz9 + 7.74, 1.4, 0.10, 0.12, 0.0,
                      "trim_arch", "wood_deck", M_SV_WOOD)
            _tln_n[0] += 3
        _px9 += 40.0

    # --- Audit widening: systematic street props, interior pole rows and
    # junction markings (DOWNTOWN_DETAIL_AUDIT fixes 1/3/4). One clipped
    # piece list feeds all three loops; guards are the stage patterns
    # (building footprint bbox, junction-centre clearance). ---
    _dt_counts = {"mailboxes": 0, "trash_cans": 0, "hydrants": 0, "poles": 0,
                  "pole_wires": 0, "junction_markings": 0, "junctions": 0}
    _dt_rect = (600.0, 3400.0, -3300.0, -1400.0)
    _dt_streets = ("lee street", "college street", "cedar street", "park street",
                   "taylor street", "comer street", "dora drive", "dement street",
                   "mackey street", "pine ridge place", "rolling brook drive",
                   "church street", "rose street", "hickory drive", "patton street",
                   "spring street", "bank street", "cherry street",
                   "lauderdale county 91", "united states highway 72")  # R23 AF-078/079 frontage
    _dt_pieces = []  # (name_lower, highway, pts, cum, road_width)
    for _r in osm["roads"]:
        _nm = (_r.get("name") or "").lower()
        if not any(_s in _nm for _s in _dt_streets):
            continue
        _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _r["coords"]]
        # R23 AF-078/079: US-72 pieces clip to the downtown frontage
        # (x1800-2600); Co.91 (way 7783603) pieces clip to the audit rect.
        _clip = (1800.0, 2600.0, -3300.0, -1400.0) \
            if "united states highway 72" in _nm else _dt_rect
        for _cp in clip_polyline_to_rect(_pts, *_clip):
            if len(_cp) < 2:
                continue
            _cum = [0.0]
            for _a, _b in zip(_cp, _cp[1:]):
                _cum.append(_cum[-1] + math.hypot(_b[0] - _a[0], _b[1] - _a[1]))
            if _cum[-1] <= 0.0:
                continue
            _tier = classify_road_tier(_r.get("name", ""), _r.get("highway", ""), _cp)
            _dt_pieces.append((_nm, _r.get("highway") or "", _cp, _cum,
                               road_width_for_highway(_r.get("highway", ""), _tier)))
    _dt_bboxes = []  # (cx, cy, sx, sy, ang, reject_radius)
    for _b in osm["buildings"]:
        _pts_b = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
        if len(_pts_b) < 3:
            continue
        _bcx, _bcy, _bsx, _bsy, _bang = _footprint_box_params(_pts_b)
        if not (_dt_rect[0] - 40.0 <= _bcx <= _dt_rect[1] + 40.0
                and _dt_rect[2] - 40.0 <= _bcy <= _dt_rect[3] + 40.0):
            continue
        _dt_bboxes.append((_bcx, _bcy, _bsx, _bsy, _bang,
                           0.5 * math.hypot(_bsx, _bsy) + 2.0))

    def _dt_in_bldg(x_, y_):
        for _bcx, _bcy, _bsx, _bsy, _bang, _brad in _dt_bboxes:
            _dx, _dy = x_ - _bcx, y_ - _bcy
            if _dx * _dx + _dy * _dy > _brad * _brad:
                continue
            _ca, _sa = math.cos(_bang), math.sin(_bang)
            if abs(_dx * _ca + _dy * _sa) < _bsx / 2 + 1.5 \
                    and abs(-_dx * _sa + _dy * _ca) < _bsy / 2 + 1.5:
                return True
        return False

    # Junction centres: vertex-coincident pairs among audit streets (+US-72/
    # Wheeler/Lurleen partners), deduped on a 25 m grid; hero junctions that
    # already carry hand markings are skipped whole.
    _dt_jset = set(_dt_streets) | {"united states highway 72", "wheeler street",
                                   "lurleen street"}
    _dt_jpieces = []
    for _r in osm["roads"]:
        _nm = (_r.get("name") or "").lower()
        if not any(_s in _nm for _s in _dt_jset):
            continue
        _hw = (_r.get("highway") or "").lower()
        if _hw in ("service", "path", "footway", "cycleway") and "lurleen" not in _nm:
            continue
        _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _r["coords"]]
        for _cp in clip_polyline_to_rect(_pts, *_dt_rect):
            if len(_cp) >= 2:
                _dt_jpieces.append((_nm, _r.get("highway") or "", _cp))
    _dt_junctions = []  # (cx, cy, [(ux, uy, road_width, is_terminus_arm), ...])
    _dt_seen = set()
    _dt_hero_j = ((2519.0, -2560.0), (3098.0, -2911.0), (1486.0, -2400.0),
                  (2460.0, -2944.0))
    for _ji in range(len(_dt_jpieces)):
        for _jj in range(_ji + 1, len(_dt_jpieces)):
            _na, _ha, _pa = _dt_jpieces[_ji]
            _nb, _hb, _pb = _dt_jpieces[_jj]
            if _na == _nb:
                continue
            _hit = None
            for _pi, _p in enumerate(_pa):
                for _qi, _q in enumerate(_pb):
                    if math.hypot(_p[0] - _q[0], _p[1] - _q[1]) < 7.0:
                        _hit = (_pi, _p, _qi, _q)
                        break
                if _hit is not None:
                    break
            if _hit is None:
                continue
            _pi, _p, _qi, _q = _hit
            _cx, _cy = (_p[0] + _q[0]) / 2, (_p[1] + _q[1]) / 2
            _key = (round(_cx / 25.0), round(_cy / 25.0))
            if _key in _dt_seen:
                continue
            _dt_seen.add(_key)
            if any(math.hypot(_cx - _hx, _cy - _hy) < 25.0 for _hx, _hy in _dt_hero_j):
                continue
            _arms = []
            for _nm2, _hw2, _pts2, _idx2 in ((_na, _ha, _pa, _pi), (_nb, _hb, _pb, _qi)):
                _w2 = road_width_for_highway(
                    _hw2, classify_road_tier(_nm2, _hw2, _pts2))
                if _idx2 > 0:
                    _dx, _dy = _pts2[_idx2 - 1][0] - _cx, _pts2[_idx2 - 1][1] - _cy
                    _ln = math.hypot(_dx, _dy) or 1.0
                    _arms.append((_dx / _ln, _dy / _ln, _w2, _idx2 == len(_pts2) - 1))
                if _idx2 < len(_pts2) - 1:
                    _dx, _dy = _pts2[_idx2 + 1][0] - _cx, _pts2[_idx2 + 1][1] - _cy
                    _ln = math.hypot(_dx, _dy) or 1.0
                    _arms.append((_dx / _ln, _dy / _ln, _w2, _idx2 == 0))
            _dt_junctions.append((_cx, _cy, _arms))

    def _dt_clear(x_, y_, junc_r=12.0):
        return not _dt_in_bldg(x_, y_) and all(
            math.hypot(x_ - _jx, y_ - _jy) > junc_r for _jx, _jy, _a in _dt_junctions) \
            and all(math.hypot(x_ - _hx, y_ - _hy) > junc_r for _hx, _hy in _dt_hero_j)

    # Junction markings (Bank x Lee pattern generalized): ladder crosswalk
    # stripes 11 m out on every arm narrower than a trunk carriageway, plus
    # a stop bar behind them on terminating (T-mouth) arms only.
    for _cx, _cy, _arms in _dt_junctions:
        _marked = False
        # Stop bar sits behind the crosswalk; 8 m clears a residential
        # partner junction box, 13.5 m clears a trunk (US-72) mouth.
        _sb_d = 13.5 if any(_w2 > 9.5 for _ux2, _uy2, _w2, _t2 in _arms) else 8.0
        for _ux, _uy, _w2, _term in _arms:
            if _w2 > 9.5:
                continue
            _ang = math.atan2(_uy, _ux)
            _px, _py = -_uy, _ux
            for _off in (-2.4, -1.2, 0.0, 1.2, 2.4):
                _x, _y = _cx + _ux * 11.0 + _px * _off, _cy + _uy * 11.0 + _py * _off
                _box_rot2(_x, _y, _sv_top_z(_x, _y, 0.35) + 0.02, 2.6, 0.55, 0.05, _ang,
                          "trim_roads", "asphalt_plain", M_BC_WHITE)
                _dt_counts["junction_markings"] += 1
                _marked = True
            if _term:
                _x, _y = _cx + _ux * _sb_d, _cy + _uy * _sb_d
                _box_rot2(_x, _y, _sv_top_z(_x, _y, 0.35) + 0.02,
                          max(3.0, min(6.2, _w2 - 1.2)), 0.5, 0.05, _ang + math.pi / 2,
                          "trim_roads", "asphalt_plain", M_BC_WHITE)
                _dt_counts["junction_markings"] += 1
                _marked = True
        if _marked:
            _dt_counts["junctions"] += 1

    def _dt_stations(names, step, start, co91_dense=False):
        for _pi, (_nm, _hw, _pts, _cum, _w) in enumerate(_dt_pieces):
            if not any(_s in _nm for _s in names):
                continue
            _side, _d = 1, start
            while _d < _cum[-1] - 8.0:
                _i = next(i for i in range(len(_cum) - 1) if _cum[i] <= _d <= _cum[i + 1])
                _sl = (_cum[_i + 1] - _cum[_i]) or 1.0
                _t = (_d - _cum[_i]) / _sl
                _x = _pts[_i][0] + (_pts[_i + 1][0] - _pts[_i][0]) * _t
                _y = _pts[_i][1] + (_pts[_i + 1][1] - _pts[_i][1]) * _t
                _dxr = _pts[_i + 1][0] - _pts[_i][0]
                _dyr = _pts[_i + 1][1] - _pts[_i][1]
                yield (_pi, _x, _y, math.atan2(_dyr, _dxr), _side, _w)
                _side = -_side
                # R30 #9: densify Co.91 props near the downtown pano
                # (45 m -> 25 m stations within 120 m of (2279.6,-3041.1)).
                _step = 25.0 if (co91_dense and "lauderdale county 91" in _nm
                                 and math.hypot(_x - 2279.6, _y + 3041.1) <= 120.0) else step
                _d += _step

    # Mailbox + trash can at 45 m lot-front stations (alternating sides,
    # just past the sidewalk edge); fire hydrant every 5th station on the
    # opposite verge. Small-prop bases: sampler - 0.15.
    _dt_station_i = 0
    for _pi, _x, _y, _ang, _side, _w in _dt_stations(_dt_streets, 45.0, 22.0, co91_dense=True):
        _ux, _uy = math.cos(_ang), math.sin(_ang)
        _px, _py = -_uy, _ux
        _off = _w / 2 + 2.0
        _mx, _my = _x + _px * _off * _side, _y + _py * _off * _side
        if not _dt_clear(_mx, _my) or _near_pano(_mx, _my, 15.0):
            continue  # R23: pano keep-out (mailbox/trash/hydrant station)
        _dt_station_i += 1
        _base = sampler.sample(_mx, _my) - 0.15
        _box_rot2(_mx, _my, _base, 0.09, 0.09, 1.05, _ang,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
        _box_rot2(_mx, _my, _base + 1.0, 0.62, 0.30, 0.28, _ang + math.pi / 2,
                  "trim_roads", "asphalt_plain", M_BC_BLACK)
        _box_rot2(_mx - _px * _side * 0.20, _my - _py * _side * 0.20, _base + 1.10,
                  0.20, 0.05, 0.18, _ang, "trim_roads", "asphalt_plain", M_BC_RED)
        _dt_counts["mailboxes"] += 1
        _tx, _ty = _mx + _ux * 2.4, _my + _uy * 2.4
        if _dt_clear(_tx, _ty) and not _near_pano(_tx, _ty, 15.0):
            _tb = sampler.sample(_tx, _ty) - 0.15
            _box_rot2(_tx, _ty, _tb, 0.58, 0.68, 1.0, _ang,
                      "trim_roads", "asphalt_plain", M_BC_BLACK)
            _box_rot2(_tx, _ty, _tb + 1.0, 0.64, 0.74, 0.09, _ang,
                      "trim_roads", "asphalt_plain", M_BC_BLACK)
            _dt_counts["trash_cans"] += 1
        if _dt_station_i % 5 == 0:
            _hx, _hy = _x - _px * _off * _side, _y - _py * _off * _side
            if _dt_clear(_hx, _hy) and not _near_pano(_hx, _hy, 15.0):
                _hb = sampler.sample(_hx, _hy) - 0.15
                _hn = _dt_counts["hydrants"]
                for _suf, _rad, _dep, _dz in (("Body", 0.16, 0.58, 0.36),
                                              ("Cap", 0.13, 0.14, 0.72),
                                              ("Nut", 0.06, 0.10, 0.83)):
                    bpy.ops.mesh.primitive_cylinder_add(
                        vertices=10, radius=_rad, depth=_dep,
                        location=(_hx, _hy, _hb + _dz))
                    _ho = bpy.context.active_object
                    _ho.name = f"Downtown_DT_Hydrant_{_hn}_{_suf}"
                    _ho.data.materials.append(_bc_red)
                    for _c in list(_ho.users_collection):
                        _c.objects.unlink(_ho)
                    col.objects.link(_ho)
                for _si2, _sc2 in enumerate((-1, 1)):
                    bpy.ops.mesh.primitive_cylinder_add(
                        vertices=8, radius=0.065, depth=0.22,
                        location=(_hx + _px * _sc2 * 0.18, _hy + _py * _sc2 * 0.18,
                                  _hb + 0.48))
                    _ho2 = bpy.context.active_object
                    _ho2.name = f"Downtown_DT_Hydrant_{_hn}_SideCap{_si2}"
                    _ho2.rotation_mode = "ZYX"
                    _ho2.rotation_euler = (0.0, math.pi / 2, _ang + math.pi / 2)
                    _ho2.data.materials.append(_bc_red)
                    for _c in list(_ho2.users_collection):
                        _c.objects.unlink(_ho2)
                    col.objects.link(_ho2)
                _dt_counts["hydrants"] += 1

    # Utility pole rows on interior streets (Lamoray triple + _cv_beam
    # wires): 40 m stations on one verge (road half-width + 3.5 m), tops
    # wired span-to-span per piece with a 0.9 m sag.
    _dt_pole_streets = ("cedar street", "park street", "taylor street",
                        "comer street", "dora drive", "dement street",
                        "mackey street", "pine ridge place",
                        "rolling brook drive", "church street", "rose street",
                        "hickory drive", "patton street", "spring street",
                        "lauderdale county 91", "united states highway 72")  # R23 AF-078/079
    _dt_hero_poles = ((2466.5, -2958.0), (2467.7, -2958.0))
    _dt_pole_tops: dict[int, list] = {}
    for _pi, _x, _y, _ang, _side, _w in _dt_stations(_dt_pole_streets, 40.0, 20.0):
        _px, _py = -math.sin(_ang), math.cos(_ang)
        _off = _w / 2 + 3.5
        _ppx, _ppy = _x + _px * _off, _y + _py * _off
        if not _dt_clear(_ppx, _ppy, junc_r=14.0):
            continue
        if _near_pano(_ppx, _ppy, 15.0):
            continue  # R23: pano keep-out (pole row, AF-078/060)
        if any(math.hypot(_ppx - _hx, _ppy - _hy) < 16.0 for _hx, _hy in _dt_hero_poles):
            continue
        _pgz = sampler.sample(_ppx, _ppy) - 0.1
        _box_rot2(_ppx, _ppy, _pgz, 0.30, 0.30, 10.0, 0.0,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_ppx, _ppy, _pgz + 9.3, 2.4, 0.12, 0.14, _ang + math.pi / 2,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _box_rot2(_ppx, _ppy, _pgz + 8.5, 1.7, 0.10, 0.12, _ang + math.pi / 2,
                  "trim_roads", "asphalt_plain", M_SV_WOOD)
        _dt_counts["poles"] += 1
        _dt_pole_tops.setdefault(_pi, []).append(
            [(_ppx + _px * _oy, _ppy + _py * _oy, _pgz + _oz)
             for _oy, _oz in ((-0.95, 9.4), (0.95, 9.4), (-0.65, 8.6), (0.65, 8.6))])
    for _tops in _dt_pole_tops.values():
        for _ta, _tb2 in zip(_tops, _tops[1:]):
            for _wa, _wb in zip(_ta, _tb2):
                _mid = ((_wa[0] + _wb[0]) / 2, (_wa[1] + _wb[1]) / 2,
                        (_wa[2] + _wb[2]) / 2 - 0.9)
                _cv_beam(_wa, _mid, 0.045)
                _cv_beam(_mid, _wb, 0.045)
                _dt_counts["pole_wires"] += 2

    # R23 AF-078/079: storefront ground-floor band on the buildings flanking
    # the downtown pano street (Co.91, footprint centre <60 m, kept by the
    # Tier1/Tier2 pano-footprint guard): window_storefront tiles + a plain
    # sign board on the road-facing face (leemid-panel pattern). No generic
    # sign/awning helper existed in this stage before this loop.
    _sf_n = 0
    _apr_n = 0
    # slice-6: skin approach abandoned (boss-scored 4-5); masses pulled in Tier1 via PULL_TO_SIDEWALK_IDS
    # R30 #9: awning canvas (green/red alternating by building id hash).
    _sf_cg = _make_solid_material("Mat_Downtown_CanvasGreen", (0.16, 0.35, 0.22, 1.0), 0.9)
    M_SF_CG = len(materials); materials.append(_sf_cg)
    _sf_cr = _make_solid_material("Mat_Downtown_CanvasRed", (0.48, 0.12, 0.10, 1.0), 0.9)
    M_SF_CR = len(materials); materials.append(_sf_cr)
    # MODEL-LOOP AF-418..421: plain coloured sign-board palette (parody colours, no text/trademarks)
    _sf_teal = _make_solid_material("Mat_Downtown_SignTeal", (0.08, 0.26, 0.30, 1.0), 0.7)
    M_SF_TEAL = len(materials); materials.append(_sf_teal)
    _sf_must = _make_solid_material("Mat_Downtown_SignMustard", (0.62, 0.42, 0.10, 1.0), 0.7)
    M_SF_MUST = len(materials); materials.append(_sf_must)
    _sf_navy = _make_solid_material("Mat_Downtown_SignNavy", (0.10, 0.14, 0.30, 1.0), 0.7)
    M_SF_NAVY = len(materials); materials.append(_sf_navy)
    # slice-8: parody sign textures for the pulled-mass loop buildings (explicit
    # table — these OSM records carry no business linkage; nearest business
    # records are 200m+ away). Unmapped loop buildings keep coloured boards.
    _sf_sign_by_id = {642668949: "auto_parts", 642669183: "fuel_store",
                      642669181: "grocery_market", 642669189: "discount_store",
                      642669182: "nails_salon"}
    _sf_sign_aspect = {"auto_parts": 4.0, "fuel_store": 5.33, "grocery_market": 8.0,
                       "discount_store": 4.0, "nails_salon": 5.33, "realty_sign": 4.0,
                       "insurance": 5.33, "soda_panel": 4.0, "fuel_fascia": 8.0,
                       "grill_pylon": 2.0, "bd_storefront": 3.2}
    _sf_sign_pool = ["auto_parts", "discount_store", "fuel_store", "grocery_market",
                     "nails_salon", "realty_sign", "insurance", "soda_panel",
                     "fuel_fascia", "grill_pylon", "bd_storefront"]  # slice-9: hash rotation for unmapped loop buildings (shared Mat_Sign_* datablocks)
    _sf_sign_mats: dict[str, int] = {}
    for _sn8 in _sf_sign_pool:
        if _sn8 in _sf_sign_mats:
            continue
        _sp8 = project_root / "assets" / "textures" / "signs" / f"{_sn8}.png"
        if _sp8.exists():
            _sf_sign_mats[_sn8] = len(materials)
            materials.append(_make_image_material(f"Mat_Sign_{_sn8}", _sp8, 0.55))
    _sf_gla = _make_solid_material("Mat_Downtown_GlassA", (0.10, 0.16, 0.22, 1.0), 0.35, metallic=0.1)
    M_SF_GLA = len(materials); materials.append(_sf_gla)
    _sf_glb = _make_solid_material("Mat_Downtown_GlassB", (0.16, 0.22, 0.28, 1.0), 0.3, metallic=0.15)
    M_SF_GLB = len(materials); materials.append(_sf_glb)
    if len(_co91) >= 2:
        def _sf_nearest_co91(x_, y_):
            _best91 = None
            for _a91, _b91 in zip(_co91, _co91[1:]):
                _dx91b, _dy91b = _b91[0] - _a91[0], _b91[1] - _a91[1]
                _l291 = _dx91b * _dx91b + _dy91b * _dy91b
                _t91b = 0.0 if _l291 <= 1e-12 else max(0.0, min(1.0,
                    ((x_ - _a91[0]) * _dx91b + (y_ - _a91[1]) * _dy91b) / _l291))
                _qx91, _qy91 = _a91[0] + _dx91b * _t91b, _a91[1] + _dy91b * _t91b
                _d91 = math.hypot(x_ - _qx91, y_ - _qy91)
                if _best91 is None or _d91 < _best91[0]:
                    _best91 = (_d91, _qx91, _qy91)
            return _best91

        def _sf_textured_board(ccx, ccy, ccz, sx_, sy_, sz_, rot_z, front, mat_idx, uv_rep=1.0):
            # sign board box with the texture on ONE face (front), rotated like _box_rot2 (slice-8)
            _tmp = MeshBuffer()
            hx, hy, hz = sx_ / 2, sy_ / 2, sz_ / 2
            for (dx, dy, dz) in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz),
                                 (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz),
                                 (hx, hy, hz), (-hx, hy, hz)):
                _tmp.verts.append((dx, dy, dz))
            _fronts = {"+y": (2, 3, 7, 6), "-y": (0, 1, 5, 4), "+x": (1, 2, 6, 5), "-x": (3, 0, 4, 7)}
            for _f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
                _uv = [(0.0, 0.0), (uv_rep, 0.0), (uv_rep, 1.0), (0.0, 1.0)] if _fronts.get(front) == _f else [(0.0, 0.0)] * 4
                _tmp.faces.append(tuple(_f)); _tmp.uvs.append(_uv); _tmp.mat_indices.append(mat_idx)
            _append_transformed(detail, _tmp, (ccx, ccy, ccz), rot_z)

        for _b in osm["buildings"]:
            _pts_sf = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
            if len(_pts_sf) < 3:
                continue
            _scx, _scy, _ssx, _ssy, _sang = _footprint_box_params(_pts_sf)
            if math.hypot(_scx - 2279.6, _scy + 3041.1) >= 85.0:  # slice-12: widened 60->85m (adds 947/948/9144/9030 textured-board coverage)
                continue
            if _pano_in_footprint(_scx, _scy, _ssx, _ssy, _sang):
                continue  # skipped in Tier1/Tier2 (R23 guard) - no overlay
            _near91 = _sf_nearest_co91(_scx, _scy)
            if _near91 is None:
                continue
            _pulled = int(_b["id"]) in PULL_TO_SIDEWALK_IDS
            if _pulled:  # slice-6: mass already pulled to the sidewalk line in Tier1 — move the overlay centre to match
                _pdx, _pdy, _poff = _sidewalk_pull(_scx, _scy, _ssx, _ssy, _sang, _co91)
                _scx, _scy = _scx + _pdx, _scy + _pdy
                _near91 = _sf_nearest_co91(_scx, _scy)
            _sca, _ssa = math.cos(_sang), math.sin(_sang)
            _rvx, _rvy = _near91[1] - _scx, _near91[2] - _scy
            _rlx, _rly = _rvx * _sca + _rvy * _ssa, -_rvx * _ssa + _rvy * _sca
            _sfz = _footprint_base_z(sampler, _scx, _scy, _ssx, _ssy, _sang)
            _sf_wall_h = max(3.3, int(_b.get("levels", 1) or 1) * 3.5)
            _sf_canvas = M_SF_CG if int(_b["id"]) % 2 == 0 else M_SF_CR  # R30 #9 by id hash
            _sf_sign = (M_SF_CR, M_SF_TEAL, M_SF_MUST, M_SF_NAVY)[int(_b["id"]) % 4]  # MODEL-LOOP: hashed coloured sign board (was black trim stripe)

            def _sfloc(lx_, ly_):
                return (_scx + lx_ * _sca - ly_ * _ssa, _scy + lx_ * _ssa + ly_ * _sca)

            if abs(_rlx) * _ssy >= abs(_rly) * _ssx:  # +/-x face (length sy)
                _fsign = 1 if _rlx >= 0 else -1
                _flen = _ssy * 0.82

                for _frc in (-0.27, 0.0, 0.27):  # slice-8: two glass tones + varied bay size (centre door bay distinct)
                    _bay = 0 if _frc < 0 else (2 if _frc > 0 else 1)
                    _fx9, _fy9 = _sfloc(_fsign * (_ssx / 2 + 0.07), _frc * _ssy)
                    _box_rot2(_fx9, _fy9, _sfz + (1.3 if _bay == 1 else 1.45), 0.14,
                              _flen * 0.26 * (0.85 if _bay == 1 else 1.0), 2.4 if _bay == 1 else 2.7, _sang,
                              "trim_roads", "asphalt_plain", M_SF_GLB if _bay == 1 else M_SF_GLA)
                    _sf_n += 1
                for _mrc in (-0.135, 0.135):  # slice-7: cream mullions between bays (frame contrast so glazing doesn't read as one band)
                    _mx9, _my9 = _sfloc(_fsign * (_ssx / 2 + 0.09), _mrc * _ssy)
                    _box_rot2(_mx9, _my9, _sfz + 1.45, 0.18, 0.22, 2.7, _sang,
                              "trim_roads", "asphalt_plain", M_BC_WHITE)
                    _sf_n += 1
                _sx9, _sy9 = _sfloc(_fsign * (_ssx / 2 + 0.09), 0.0)  # sill strip under the glazing band
                _box_rot2(_sx9, _sy9, _sfz + 0.12, 0.18, _flen * 0.9, 0.24, _sang,
                          "trim_roads", "asphalt_plain", M_BC_WHITE)
                _sf_n += 1
                if _pulled:  # door inset on the pulled mass face (centre bay)
                    _dx9, _dy9 = _sfloc(_fsign * (_ssx / 2 + 0.05), 0.0)
                    _box_rot2(_dx9, _dy9, _sfz + 1.25, 0.10, 1.1, 2.5, _sang,
                              "trim_roads", "asphalt_plain", M_BC_BLACK)
                    _sf_n += 1
                _fx9, _fy9 = _sfloc(_fsign * (_ssx / 2 + 0.15), 0.0)
                _sign8 = _sf_sign_by_id.get(int(_b["id"])) or _sf_sign_pool[int(_b["id"]) % len(_sf_sign_pool)]
                if _sign8 and _sign8 in _sf_sign_mats:  # slice-8: textured board face (repeat keeps the sign aspect readable)
                    _blen8 = _flen * 0.85
                    _sf_textured_board(_fx9, _fy9, _sfz + 3.35, 0.30, _blen8, 0.8, _sang,
                                       "+x" if _fsign > 0 else "-x", _sf_sign_mats[_sign8],
                                       max(1, round(_blen8 / (0.8 * _sf_sign_aspect[_sign8]))))
                else:
                    _box_rot2(_fx9, _fy9, _sfz + 3.35, 0.30, _flen * 0.85, 0.8, _sang,
                              "trim_roads", "asphalt_plain", _sf_sign)  # thick board seated on the awning line
                    _fx9, _fy9 = _sfloc(_fsign * (_ssx / 2 + 0.32), 0.0)  # cream inset panel proud of the board face
                    _box_rot2(_fx9, _fy9, _sfz + 3.35, 0.06, _flen * 0.85 * 0.55, 0.45, _sang,
                              "trim_roads", "asphalt_plain", M_BC_WHITE)
                _sf_n += 1
                # R30 #9: stepped sloped awning over the storefront band
                # (two thin slabs stepping down/out) + hanging sign on a
                # bracket at the face corner (board perpendicular to face).
                for _aw_o, _aw_z, _aw_w in ((0.45, 3.02, 0.9), (1.45, 2.72, 0.85)):
                    _ax9, _ay9 = _sfloc(_fsign * (_ssx / 2 + _aw_o), 0.0)
                    _box_rot2(_ax9, _ay9, _sfz + _aw_z, _aw_w, _flen * 0.82, 0.12, _sang,
                              "trim_roads", "asphalt_plain", _sf_canvas)
                    _sf_n += 1
                _ax9, _ay9 = _sfloc(_fsign * (_ssx / 2 + 1.8), 0.0)  # MODEL-LOOP: awning valance drop at the outer edge
                _box_rot2(_ax9, _ay9, _sfz + 2.72 - 0.20, 0.06, _flen * 0.82, 0.40, _sang,
                          "trim_roads", "asphalt_plain", _sf_canvas)
                _sf_n += 1
                _bx9, _by9 = _sfloc(_fsign * (_ssx / 2 + 0.65), 0.38 * _flen)
                _box_rot2(_bx9, _by9, _sfz + 3.35, 1.3, 0.08, 0.08, _sang,
                          "trim_roads", "asphalt_plain", M_BC_BLACK)
                _bx9, _by9 = _sfloc(_fsign * (_ssx / 2 + 1.3), 0.38 * _flen)
                _box_rot2(_bx9, _by9, _sfz + 2.80, 1.2, 0.07, 0.85, _sang,
                          "trim_roads", "asphalt_plain", _sf_sign)
                _sf_n += 2
            else:  # +/-y face (length sx)
                _fsign = 1 if _rly >= 0 else -1
                _flen = _ssx * 0.82

                for _frc in (-0.27, 0.0, 0.27):  # slice-8: two glass tones + varied bay size (centre door bay distinct)
                    _bay = 0 if _frc < 0 else (2 if _frc > 0 else 1)
                    _fx9, _fy9 = _sfloc(_frc * _ssx, _fsign * (_ssy / 2 + 0.07))
                    _box_rot2(_fx9, _fy9, _sfz + (1.3 if _bay == 1 else 1.45),
                              _flen * 0.26 * (0.85 if _bay == 1 else 1.0), 0.14, 2.4 if _bay == 1 else 2.7, _sang,
                              "trim_roads", "asphalt_plain", M_SF_GLB if _bay == 1 else M_SF_GLA)
                    _sf_n += 1
                for _mrc in (-0.135, 0.135):  # slice-7: cream mullions between bays
                    _mx9, _my9 = _sfloc(_mrc * _ssx, _fsign * (_ssy / 2 + 0.09))
                    _box_rot2(_mx9, _my9, _sfz + 1.45, 0.22, 0.18, 2.7, _sang,
                              "trim_roads", "asphalt_plain", M_BC_WHITE)
                    _sf_n += 1
                _sx9, _sy9 = _sfloc(0.0, _fsign * (_ssy / 2 + 0.09))  # sill strip under the glazing band
                _box_rot2(_sx9, _sy9, _sfz + 0.12, _flen * 0.9, 0.18, 0.24, _sang,
                          "trim_roads", "asphalt_plain", M_BC_WHITE)
                _sf_n += 1
                if _pulled:  # door inset on the pulled mass face (centre bay)
                    _dx9, _dy9 = _sfloc(0.0, _fsign * (_ssy / 2 + 0.05))
                    _box_rot2(_dx9, _dy9, _sfz + 1.25, 1.1, 0.10, 2.5, _sang,
                              "trim_roads", "asphalt_plain", M_BC_BLACK)
                    _sf_n += 1
                _fx9, _fy9 = _sfloc(0.0, _fsign * (_ssy / 2 + 0.15))
                _sign8 = _sf_sign_by_id.get(int(_b["id"])) or _sf_sign_pool[int(_b["id"]) % len(_sf_sign_pool)]
                if _sign8 and _sign8 in _sf_sign_mats:  # slice-8: textured board face
                    _blen8 = _flen * 0.85
                    _sf_textured_board(_fx9, _fy9, _sfz + 3.35, _blen8, 0.30, 0.8, _sang,
                                       "+y" if _fsign > 0 else "-y", _sf_sign_mats[_sign8],
                                       max(1, round(_blen8 / (0.8 * _sf_sign_aspect[_sign8]))))
                else:
                    _box_rot2(_fx9, _fy9, _sfz + 3.35, _flen * 0.85, 0.30, 0.8, _sang,
                              "trim_roads", "asphalt_plain", _sf_sign)  # thick board seated on the awning line
                    _fx9, _fy9 = _sfloc(0.0, _fsign * (_ssy / 2 + 0.32))  # cream inset panel proud of the board face
                    _box_rot2(_fx9, _fy9, _sfz + 3.35, _flen * 0.85 * 0.55, 0.06, 0.45, _sang,
                              "trim_roads", "asphalt_plain", M_BC_WHITE)
                _sf_n += 1
                # R30 #9: awning + hanging sign (mirror of the +/-x branch).
                for _aw_o, _aw_z, _aw_w in ((0.45, 3.02, 0.9), (1.45, 2.72, 0.85)):
                    _ax9, _ay9 = _sfloc(0.0, _fsign * (_ssy / 2 + _aw_o))
                    _box_rot2(_ax9, _ay9, _sfz + _aw_z, _flen * 0.82, _aw_w, 0.12, _sang,
                              "trim_roads", "asphalt_plain", _sf_canvas)
                    _sf_n += 1
                _ax9, _ay9 = _sfloc(0.0, _fsign * (_ssy / 2 + 1.8))  # MODEL-LOOP: awning valance drop at the outer edge
                _box_rot2(_ax9, _ay9, _sfz + 2.72 - 0.20, _flen * 0.82, 0.06, 0.40, _sang,
                          "trim_roads", "asphalt_plain", _sf_canvas)
                _sf_n += 1
                _bx9, _by9 = _sfloc(0.38 * _flen, _fsign * (_ssy / 2 + 0.65))
                _box_rot2(_bx9, _by9, _sfz + 3.35, 0.08, 1.3, 0.08, _sang,
                          "trim_roads", "asphalt_plain", M_BC_BLACK)
                _bx9, _by9 = _sfloc(0.38 * _flen, _fsign * (_ssy / 2 + 1.3))
                _box_rot2(_bx9, _by9, _sfz + 2.80, 0.07, 1.2, 0.85, _sang,
                          "trim_roads", "asphalt_plain", _sf_sign)
                _sf_n += 2
            # AF-106/107: apron from the sidewalk outer edge (Co91 Tier1:
            # half-width 4.75 + 1.5 sidewalk = 6.25 m from centreline) to
            # the road face, where the OSM footprint sits back (measured
            # kept flank faces 17.7/18.3 m; Tier1 placement is the polygon
            # box itself — no offset source to fix).
            # Terrain-following grid strip, LotUS72 pad pattern.
            # R28 #16: full-depth asphalt_plain aprons (sidewalk edge ->
            # building face) instead of the R24 4 m-capped concrete
            # strips, so the gaps read as parking lots, not lawns.
            # Buildings stay put (face distances are OSM truth).
            if abs(_rlx) * _ssy >= abs(_rly) * _ssx:
                _fcx6, _fcy6 = _sfloc(_fsign * (_ssx / 2), 0.0)
            else:
                _fcx6, _fcy6 = _sfloc(0.0, _fsign * (_ssy / 2))
            _fd91 = _sf_nearest_co91(_fcx6, _fcy6)
            _apr_gap = (_fd91[0] - 6.25) if _fd91 else 0.0
            # R28: full depth to the face (was R24's 4 m cap anchored at
            # the sidewalk). R24 sim: 7 aprons, gaps 4.8-50.1 m; the one
            # 50.1 m gap becomes a deep parking lot (accepted per brief).
            _apr_d = _apr_gap
            if _apr_d > 0.5:
                _fu06, _fv06, _fu16, _fv16 = get_uv_rect("trim_roads", "asphalt_plain")
                if abs(_rlx) * _ssy >= abs(_rly) * _ssx:
                    _lx0, _lx1 = _fsign * (_ssx / 2 + _apr_gap - _apr_d), _fsign * (_ssx / 2 + _apr_gap)
                    _ly0, _ly1 = -_flen / 2, _flen / 2
                else:
                    _lx0, _lx1 = -_flen / 2, _flen / 2
                    _ly0, _ly1 = _fsign * (_ssy / 2 + _apr_gap - _apr_d), _fsign * (_ssy / 2 + _apr_gap)
                _na6 = max(1, int(abs(_lx1 - _lx0) // 3))
                _nb6 = max(1, int(abs(_ly1 - _ly0) // 3))
                _grid6 = []
                for _ia6 in range(_na6 + 1):
                    _row6 = []
                    for _ib6 in range(_nb6 + 1):
                        _wx6, _wy6 = _sfloc(_lx0 + (_lx1 - _lx0) * _ia6 / _na6,
                                            _ly0 + (_ly1 - _ly0) * _ib6 / _nb6)
                        _row6.append((_wx6, _wy6, sampler.sample(_wx6, _wy6) + 0.07))
                    _grid6.append(_row6)
                _gb6 = len(detail.verts)
                for _row6 in _grid6:
                    detail.verts.extend(_row6)
                _st6 = _nb6 + 1
                for _ia6 in range(_na6):
                    for _ib6 in range(_nb6):
                        _p006, _p106 = _grid6[_ia6][_ib6], _grid6[_ia6 + 1][_ib6]
                        _p116, _p016 = _grid6[_ia6 + 1][_ib6 + 1], _grid6[_ia6][_ib6 + 1]
                        _e16 = (_p106[0] - _p006[0], _p106[1] - _p006[1])
                        _e26 = (_p116[0] - _p006[0], _p116[1] - _p006[1])
                        _ai6 = _gb6 + _ia6 * _st6 + _ib6
                        if _e16[0] * _e26[1] - _e16[1] * _e26[0] >= 0:
                            detail.faces.append((_ai6, _ai6 + _st6, _ai6 + _st6 + 1, _ai6 + 1))
                        else:
                            detail.faces.append((_ai6, _ai6 + 1, _ai6 + _st6 + 1, _ai6 + _st6))
                        detail.uvs.append([(_fu06, _fv06), (_fu16, _fv06), (_fu16, _fv16), (_fu06, _fv16)])
                        detail.mat_indices.append(0)
                _apr_n += 1

    mesh_buffer_to_object("Downtown_Details", detail, materials, col)

    # --- Street trees along Lee St + College St frontages ---
    def _src_buffer(t_obj):
        src_mesh = t_obj.data
        buf = MeshBuffer(
            verts=[tuple(v.co) for v in src_mesh.vertices],
            faces=[tuple(p.vertices) for p in src_mesh.polygons],
            mat_indices=[p.material_index for p in src_mesh.polygons],
        )
        if src_mesh.uv_layers.active:
            uv_data = src_mesh.uv_layers.active.data
            buf.uvs = [[tuple(uv_data[li].uv) for li in p.loop_indices] for p in src_mesh.polygons]
        return buf

    bcenters = []
    for b in osm["buildings"]:
        pts_b = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b["coords"]]
        if pts_b:
            bcenters.append((sum(p[0] for p in pts_b) / len(pts_b),
                             sum(p[1] for p in pts_b) / len(pts_b)))

    def _clear_of_buildings(x, y):
        return all(math.hypot(x - bx, y - by) > 12.0 for bx, by in bcenters)

    tree_jobs = []
    for rname in ("lee street", "college street", "cedar street", "park street",
                  "taylor street", "comer street", "dora drive", "dement street",
                  "mackey street", "pine ridge place", "rolling brook drive",
                  "church street", "rose street", "hickory drive", "patton street",
                  "spring street", "bank street", "cherry street",
                  "lauderdale county 91", "united states highway 72"):
        for r in osm["roads"]:
            if rname not in (r.get("name") or "").lower():
                continue
            pts_r = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
            cum = [0.0]
            for a_, b_ in zip(pts_r, pts_r[1:]):
                cum.append(cum[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
            _side = 1
            _d = 14.0
            while _d < cum[-1] - 8.0:
                i = next(i for i in range(len(cum) - 1) if cum[i] <= _d <= cum[i + 1])
                seg_len = (cum[i + 1] - cum[i]) or 1.0
                t = (_d - cum[i]) / seg_len
                x = pts_r[i][0] + (pts_r[i + 1][0] - pts_r[i][0]) * t
                y = pts_r[i][1] + (pts_r[i + 1][1] - pts_r[i][1]) * t
                dxr = pts_r[i + 1][0] - pts_r[i][0]
                dyr = pts_r[i + 1][1] - pts_r[i][1]
                ln = math.hypot(dxr, dyr) or 1.0
                ox, oy = x + (dyr / ln) * 8.5 * _side, y - (dxr / ln) * 8.5 * _side
                # Sightline clearance at the Bank/Church SV panos: generated
                # jobs landing within 14 m of a pano filled the frame once
                # visibility was restored (round-2 renders).
                # R23 AF-078/079: Co.91/US-72 frontage scope for the new
                # street sets (US-72 x1800-2600; Co.91 within 180 m of pano).
                _frontage_ok = True
                if "united states highway 72" in rname:
                    _frontage_ok = 1800.0 <= ox <= 2600.0
                elif "lauderdale county 91" in rname:
                    _frontage_ok = math.hypot(ox - 2279.6, oy + 3041.1) <= 180.0
                if _frontage_ok and _clear_of_buildings(ox, oy) and math.hypot(ox - 2523.2, oy + 2563.2) > 20.0 \
                        and math.hypot(ox - 2702.3, oy + 2325.5) > 14.0:
                    proto = "dark_cypress" if (_d // 18) % 4 == 3 else "gothic_oak"
                    sc = (1.5 + ((_d * 7) % 10) / 14.0) * 1.3
                    tree_jobs.append((proto, ox, oy, (_d * 13) % 360 * math.pi / 180.0, (sc, sc, sc * 1.15)))
                _side = -_side
                _d += 18.0
    # Large foreground oak SW of 16060 strip (SV yaw180 right foreground).
    tree_jobs.append(("gothic_oak", 2040.0, -2664.0, 0.7, (2.2, 2.2, 2.4)))
    # Round-12 foreground shade oaks: Lee fence (SV lee yaw0) + College pano.
    tree_jobs.append(("gothic_oak", 2162.0, -2368.0, 0.4, (2.4, 2.4, 2.6)))
    tree_jobs.append(("gothic_oak", 2198.0, -2364.0, 2.2, (2.3, 2.3, 2.5)))
    tree_jobs.append(("gothic_oak", 2448.0, -2372.0, 1.1, (2.3, 2.3, 2.5)))
    # Playground shade trees NE of Church x College (SV churchcollege yaw0).
    tree_jobs.append(("gothic_oak", 2725.0, -2290.0, 0.9, (2.2, 2.2, 2.4)))
    tree_jobs.append(("gothic_oak", 2713.0, -2295.0, 2.0, (2.0, 2.0, 2.2)))
    # Lurleen x US-72: NW bank mature canopy cluster (SV yaw0 left;
    # baseline bank was empty grass) + SE shaded embankment pines
    # (SV yaw90 right). Positions clear of roads/buildings (nearest
    # building is the NE house at (1521,-2376), >40 m from all five).
    for _ox6, _oy6, _os6, _or6 in ((1468.0, -2382.0, 2.5, 0.5), (1458.0, -2376.0, 2.6, 1.9),
                                   (1474.0, -2374.0, 2.4, 2.8)):
        tree_jobs.append(("gothic_oak", _ox6, _oy6, _or6, (_os6, _os6, _os6 * 1.08)))
    # SE pines shifted NE vs the first pick: at (1505,-2435) they sat at
    # -54 deg off the yaw90 axis (outside lens18) though visible in yaw180.
    for _ox7, _oy7, _os7, _or7 in ((1512.0, -2428.0, 2.2, 0.8), (1528.0, -2438.0, 2.4, 2.1)):
        tree_jobs.append(("dark_cypress", _ox7, _oy7, _or7, (_os7, _os7, _os7 * 1.15)))
    # Round-2 explicit canopy oaks: playground S edge, Church S row,
    # College NW, Bank E frontage (critic canopy items).
    for _ox5, _oy5, _os5, _or5 in ((2732.0, -2312.0, 2.6, 0.4), (2708.0, -2395.0, 2.4, 1.2),
                                   (2698.0, -2455.0, 2.4, 2.1), (2562.0, -2542.0, 2.4, 0.9),
                                   (2682.0, -2358.0, 2.5, 1.7),
                                   (2543.0, -2539.0, 2.6, 0.6), (2553.0, -2547.0, 2.6, 2.4)):
        tree_jobs.append(("gothic_oak", _ox5, _oy5, _or5, (_os5, _os5, _os5 * 1.05)))
    # College x Cherry NE vacant lot: explicit lone oak (SV yaw0 right;
    # the generated College jobs put trees at (3099.8,-1987.8) /
    # (3101.9,-1951.4), neither at the SV lone-tree spot in the lot).
    tree_jobs.append(("gothic_oak", 3114.0, -1952.0, 1.3, (2.2, 2.2, 2.38)))
    # TLBend canopy tunnel jobs (built in the TLBend section above).
    tree_jobs.extend(_tlb_tree_jobs)
    # Linked duplicates sharing prototype mesh data (GLB dedups shared
    # meshes — merged copies cost ~21 MB for these 236 trees).
    placed = 0
    for proto_name, tx, ty, rot_z, tscale in tree_jobs:  # slice-7 EXEMPT: deliberate SV-positioned sidewalk street trees (by design ~2-5 m from carriageway edge); the >=8m guard applies to scatter/lot/imported placements
        t_obj = bpy.data.objects.get(proto_name)
        if t_obj is None or t_obj.type != "MESH":
            continue
        if _near_pano(tx, ty, 15.0):
            continue  # R23: pano keep-out (all tree jobs incl. frontage)
        if proto_name in ("pine_2", "dark_cypress") and _near_pano(tx, ty, 60.0):
            proto_name = "gothic_oak"  # R28/R30 #1: tiered pine crops downtown_yaw180 (25 -> 60 m)
            t_obj = bpy.data.objects.get(proto_name)
            if t_obj is None or t_obj.type != "MESH":
                continue
        placed += 1
        dup = t_obj.copy()
        dup.name = f"Downtown_Tree_{proto_name}_{placed}"
        col.objects.link(dup)
        dup.hide_render = False  # prototypes are hidden templates; copies must render
        dup.hide_viewport = False
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
    return {"downtown_trees": placed, "jobs": len(tree_jobs), "bank_church_props": _bc_n[0],
            "spring_wheeler_props": _sv_n[0], "civitan_props": _cv_n[0],
            "lurleen_props": _lu_n[0], "cherrycoll_props": _cc_n[0],
            "turnerlane_props": _tl_n[0], "lamoray_props": _lm_n[0],
            "tlbend_props": _tlb_n[0], "tlnorth_props": _tln_n[0],
            "street_mailboxes": _dt_counts["mailboxes"],
            "street_trash_cans": _dt_counts["trash_cans"],
            "fire_hydrants": _dt_counts["hydrants"],
            "interior_poles": _dt_counts["poles"],
            "pole_wire_beams": _dt_counts["pole_wires"],
            "junction_markings": _dt_counts["junction_markings"],
            "junctions_marked": _dt_counts["junctions"],
            "downtown_frontage_parts": _sf_n, "downtown_aprons": _apr_n}


# --- Rose St x Lee St / Adams Ln props (Phase 1: additive overlays only) ---

def build_stage_roseadams_props(project_root: Path) -> dict[str, int]:
    """Lee x Rose/Adams dressing (SV pano legacy 726,-1655): stop signs on
    the Rose + Adams arms, utility poles along Lee north side, white
    3-rail fence behind the north myrtle hedge, NE-house dormers/arched
    window (OSM 647450297), NW-house carport (OSM 647450439), mailbox.
    Lee OSM 7785033 runs -18.1 deg through (726.7,-1654.9); Rose 7779331
    mouth (738.6,-1660.4); Adams 7773643 mouth (701.1,-1647.1). Poles/fence
    are offset from the Lee centreline (a constant y would leave the road
    eastward). Idempotent via RoseAdamsProps_."""
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _ra_wood = _make_solid_material("Mat_RoseAdams_PoleWood", (0.23, 0.17, 0.12, 1.0), 0.9)
    _ra_steel = _make_solid_material("Mat_RoseAdams_Steel", (0.42, 0.43, 0.44, 1.0), 0.55)
    _ra_dark = _make_solid_material("Mat_RoseAdams_Dark", (0.07, 0.09, 0.07, 1.0), 0.6)
    _ra_white = _make_solid_material("Mat_RoseAdams_White", (0.92, 0.92, 0.90, 1.0), 0.55)
    _ra_glass = _make_solid_material("Mat_RoseAdams_Glass", (0.06, 0.08, 0.10, 1.0), 0.35)
    _ra_red = _make_solid_material("Mat_RoseAdams_Red", (0.65, 0.12, 0.09, 1.0), 0.55)
    M_RA_WOOD = len(materials); materials.append(_ra_wood)
    M_RA_STEEL = len(materials); materials.append(_ra_steel)
    M_RA_DARK = len(materials); materials.append(_ra_dark)
    M_RA_RED = len(materials); materials.append(_ra_red)
    _ra_stop_idx = None
    _sp = project_root / "assets" / "textures" / "signs" / "stop_sign.png"
    if _sp.exists():
        _ra_stop_idx = len(materials)
        materials.append(_make_image_material("Mat_Sign_stop_sign", _sp, 0.55))
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("RoseAdamsProps_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()
    _ra_n = [0]

    def _box_rot2(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    def _textured_box(buf, ccx, ccy, ccz, sx_, sy_, sz_, front, mat_idx):
        hx, hy, hz = sx_ / 2, sy_ / 2, sz_ / 2
        base = len(buf.verts)
        for (dx, dy, dz) in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz),
                             (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz),
                             (hx, hy, hz), (-hx, hy, hz)):
            buf.verts.append((ccx + dx, ccy + dy, ccz + dz))
        fronts = {"+y": (2, 3, 7, 6), "-y": (0, 1, 5, 4),
                  "+x": (1, 2, 6, 5), "-x": (3, 0, 4, 7)}
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6),
                  (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
            uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] \
                if fronts.get(front) == f else [(0.0, 0.0)] * 4
            buf.faces.append(tuple(base + v for v in f))
            buf.uvs.append(uv)
            buf.mat_indices.append(mat_idx)

    # Lee baseline: origin at pano junction point, east unit + north perp.
    _JX, _JY = 726.7, -1654.9
    _LEE_A = math.atan2(-1660.4 + 1632.6, 738.6 - 653.5)  # OSM 7785033 pts
    _EE = (math.cos(_LEE_A), math.sin(_LEE_A))
    _EN = (-_EE[1], _EE[0])

    def _on_lee(s_, off_):
        return (_JX + _EE[0] * s_ + _EN[0] * off_, _JY + _EE[1] * s_ + _EN[1] * off_)

    def _by_id(bid):
        return next(b for b in osm["buildings"] if int(b["id"]) == bid)

    # --- Stop signs (SV: grey backs toward pano on Lee) ---
    # Rose arm: westbound Rose drivers approach Lee from the east, so the
    # red face looks EAST (+x); placed on the north shoulder just east of
    # the mouth (738.6,-1660.4) rather than in the junction centre.
    # Adams arm: northbound Adams drivers approach from the south, so the
    # red face looks SOUTH (-y) toward them (grey back north to the pano);
    # east shoulder just south of the mouth (701.1,-1647.1).
    for (_sx2, _sy2, _front) in ((744.0, -1654.5, "+x"), (703.5, -1653.0, "-y")):
        _gz = sampler.sample(_sx2, _sy2)
        _box_rot2(_sx2, _sy2, _gz, 0.08, 0.08, 2.6, 0.0,
                  "trim_roads", "asphalt_plain", M_RA_STEEL)
        if _ra_stop_idx is not None:
            if _front == "+x":
                _textured_box(detail, _sx2, _sy2, _gz + 2.35, 0.05, 1.0, 1.0,
                              _front, _ra_stop_idx)
            else:
                _textured_box(detail, _sx2, _sy2, _gz + 2.35, 1.0, 0.05, 1.0,
                              _front, _ra_stop_idx)
        _ra_n[0] += 2

    # --- Utility poles along Lee north side (9 m off centreline, ~35 m) ---
    _pole_tops = []
    for _ps in (-85.0, -50.0, -15.0, 20.0, 55.0, 90.0):
        _px, _py = _on_lee(_ps, 9.0)
        _pgz = sampler.sample(_px, _py)
        _box_rot2(_px, _py, _pgz, 0.22, 0.22, 8.5, 0.0,
                  "trim_roads", "asphalt_plain", M_RA_WOOD)
        _box_rot2(_px, _py, _pgz + 7.9, 1.8, 0.16, 0.16, _LEE_A + math.pi / 2,
                  "trim_roads", "asphalt_plain", M_RA_WOOD)
        _pole_tops.append([(_px + _EN[0] * _wo, _py + _EN[1] * _wo, _pgz + 7.9)
                           for _wo in (-0.8, 0.8)])
        _ra_n[0] += 2
    for _ta, _tb in zip(_pole_tops, _pole_tops[1:]):
        for _wa, _wb in zip(_ta, _tb):
            _mid = ((_wa[0] + _wb[0]) / 2, (_wa[1] + _wb[1]) / 2,
                    (_wa[2] + _wb[2]) / 2 - 0.8)
            for _p1, _p2 in ((_wa, _mid), (_mid, _wb)):
                _ln = math.hypot(_p2[0] - _p1[0], _p2[1] - _p1[1], _p2[2] - _p1[2])
                _box_rot2((_p1[0] + _p2[0]) / 2, (_p1[1] + _p2[1]) / 2,
                          (_p1[2] + _p2[2]) / 2,
                          _ln, 0.05, 0.05, math.atan2(_p2[1] - _p1[1], _p2[0] - _p1[0]),
                          "trim_roads", "asphalt_plain", M_RA_WOOD)
                _ra_n[0] += 1

    # --- White 3-rail fence, north side behind the myrtle hedge ---
    # 20 m north of the Lee centreline, s=-52..+18 from the pano point
    # (x~681..747; y~-1619..-1641 along the slope, ~-1630 mid-span).
    # Vegetation agent: coordinate myrtles ~17 m off centreline so this
    # row sits ~3 m behind (north of) them; boss to confirm at render slot.
    _ra_fence_posts = 0
    _fs = -52.0
    while _fs <= 18.0:
        _x, _y = _on_lee(_fs, 20.0)
        _box_rot2(_x, _y, sampler.sample(_x, _y) + 0.5, 0.12, 0.12, 1.1, _LEE_A,
                  "trim_arch", "siding_white", 1)
        _ra_fence_posts += 1
        _fs += 3.0
    _rcx, _rcy = _on_lee(-17.0, 20.0)
    _rgz = sampler.sample(_rcx, _rcy)
    for _rz in (0.35, 0.7, 1.0):
        _box_rot2(_rcx, _rcy, _rgz + _rz, 70.0, 0.05, 0.12, _LEE_A,
                  "trim_arch", "siding_white", 1)
    _ra_n[0] += _ra_fence_posts + 3

    # --- NE white 2-storey house 647450297 (additive only) ---
    # ang~83 deg: local -X face is the south (Lee-facing) front, local X
    # runs N-S (sx~22.5), local Y runs E-W (sy~25.4). Tier1 generic massing
    # for levels=1 is wall_h=3.5 + gable (min(2.6, min(sx,sy)*0.25)=2.6).
    _b = _by_id(647450297)
    _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
    _ncx, _ncy, _nsx, _nsy, _nang = _footprint_box_params(_pts)
    _ncz = _footprint_base_z(sampler, _ncx, _ncy, _nsx, _nsy, _nang)
    _nca, _nsa = math.cos(_nang), math.sin(_nang)

    def _nloc(lx, ly):
        return (_ncx + lx * _nca - ly * _nsa, _ncy + lx * _nsa + ly * _nca)

    for _along in (-6.0, 6.0):  # dormers on the south roof slope
        _dx, _dy = _nloc(-_nsx / 2 + 0.3, _along)
        _box_rot2(_dx, _dy, _ncz + 4.35, 1.5, 1.9, 1.7, _nang,
                  "trim_arch", "siding_white", 1)
        _wx, _wy = _nloc(-_nsx / 2 - 0.5, _along)
        _box_rot2(_wx, _wy, _ncz + 4.35, 0.1, 1.1, 1.1, _nang,
                  "trim_arch", "window_residential", 1)
        _cx2, _cy2 = _nloc(-_nsx / 2 + 0.25, _along)
        _box_rot2(_cx2, _cy2, _ncz + 5.3, 1.8, 2.1, 0.15, _nang,
                  "trim_arch", "roof_shingle", 1)
        _ra_n[0] += 3
    # Arched window centred on the south face (white rim disc + dark disc).
    _ax, _ay = _nloc(-_nsx / 2 - 0.02, 0.0)
    for _suffix, _rad, _dep, _mat in (("ArchRim", 0.58, 0.18, _ra_white),
                                      ("ArchGlass", 0.44, 0.22, _ra_glass)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=_rad, depth=_dep,
                                            location=(_ax, _ay, _ncz + 2.1))
        _ao = bpy.context.active_object
        _ao.name = f"RoseAdamsProps_NE{_suffix}"
        _ao.rotation_euler = (math.pi / 2, 0.0, 0.0)
        _ao.data.materials.append(_mat)
        for _c in list(_ao.users_collection):
            _c.objects.unlink(_ao)
        col.objects.link(_ao)
        _ra_n[0] += 1

    # --- Mailbox at the road edge nearest the NE house centroid ---
    # Project the centroid onto Lee, then 6 m north (verge past the kerb):
    # ~(755.9,-1658.1), close to the SV low stone wall/mailbox far right.
    _ms = (_ncx - _JX) * _EE[0] + (_ncy - _JY) * _EE[1]
    _mx, _my = _on_lee(_ms, 6.0)
    _mgz = sampler.sample(_mx, _my)
    _box_rot2(_mx, _my, _mgz + 0.5, 0.09, 0.09, 1.05, 0.0,
              "trim_roads", "asphalt_plain", M_RA_DARK)
    _box_rot2(_mx, _my, _mgz + 1.12, 0.62, 0.30, 0.30, _LEE_A + math.pi / 2,
              "trim_roads", "asphalt_plain", M_RA_DARK)
    _box_rot2(_mx + 0.20, _my + 0.05, _mgz + 1.22, 0.05, 0.20, 0.18, 0.0,
              "trim_roads", "asphalt_plain", M_RA_RED)
    _ra_n[0] += 3

    # --- NW brick house 647450439 carport (additive only) ---
    # NW junction quadrant (west of Adams Lane line, north of Lee);
    # footprint is a plain rectangle with no annex. ang~-90 deg: local +Y
    # face is the east side, local Y runs E-W, local X runs N-S.
    _b = _by_id(647450439)
    _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
    _wcx, _wcy, _wsx, _wsy, _wang = _footprint_box_params(_pts)
    _wca, _wsa = math.cos(_wang), math.sin(_wang)

    def _wloc(lx, ly):
        return (_wcx + lx * _wca - ly * _wsa, _wcy + lx * _wsa + ly * _wca)

    _ccx, _ccy = _wloc(0.0, _wsy / 2 + 2.2)
    _wgz = _footprint_base_z(sampler, _ccx, _ccy, 10.5, 4.6, _wang)
    _box_rot2(_ccx, _ccy, _wgz + 2.6, 10.5, 4.6, 0.18, _wang,
              "trim_arch", "roof_shingle", 1)  # carport roof slab
    for _plx in (-4.6, 4.6):  # two outer posts at the east corners
        _px2, _py2 = _wloc(_plx, _wsy / 2 + 4.2)
        _box_rot2(_px2, _py2, _wgz + 1.25, 0.14, 0.14, 2.5, _wang,
                  "trim_roads", "asphalt_plain", M_RA_WOOD)
    _bx2, _by2 = _wloc(_wsx / 2 - 0.1, _wsy / 2 + 2.2)  # north-end back panel
    _box_rot2(_bx2, _by2, _wgz + 1.25, 0.15, 4.4, 2.4, _wang,
              "trim_roads", "asphalt_plain", M_RA_WOOD)
    _ra_n[0] += 4

    mesh_buffer_to_object("RoseAdamsProps_Details", detail, materials, col)
    return {"roseadams_props": _ra_n[0], "stop_signs": 2, "utility_poles": 6,
            "fence_posts": _ra_fence_posts, "ne_house_id": 647450297,
            "nw_house_id": 647450439}


# --- RoseAdams roads stage (Lee x Rose / Adams, pano 726,-1655; phase 1) ---
def build_stage_roseadams_roads(project_root: Path) -> dict[str, int]:
    """Lee/Rose/Adams markings + OSM driveways near pano legacy (726,-1655).

    SV audit (audit_renders/sv_roseadams_yaw*): west Lee leg double-yellow +
    white edges, east Lee leg white edge lines only, Rose handled as the
    east arm branching at Lee vertex (738.6,-1660.4), Adams T south at
    (701.1,-1647.1) ~25 m west of pano; stop bars on Rose/Adams arms.
    Z NOTE (measured BVH vs Tier1/Tier2 ribbons, boss render slot): road
    profile is smoothed below/above raw sampler, so a flat sampler offset
    cannot fit everywhere. Ribbon-minus-sampler: west yellow median -0.23
    (specified mid -0.256), east white edges +0.137/+0.226, stop bars
    +0.074/+0.033, junction centres rose -0.153 / adams -0.156 (the
    Adams arm surface 2 m from its centre is sampler+0.03; overlapping
    ribbons differ there).
    Constants below are therefore per-type (yellow -0.20, white +0.18,
    stop bars +0.05; box bottom = sampler+offset, top +0.05). Residual
    spread along each run follows the smoothed profile and remains a
    known risk; a profile-based z would be needed to fit every segment.
    Driveway strips sit at sampler+0.12 (top +0.24).
    Idempotent: RoseAdams_* objects are removed and rebuilt each run.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("RoseAdams_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()

    def _box_rot2(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    M_YELLOW = len(materials)
    materials.append(_make_solid_material(
        "Mat_RoseAdams_LineYellow", (0.55, 0.42, 0.12, 1.0), 0.6))
    M_WHITE = len(materials)
    materials.append(_make_solid_material(
        "Mat_RoseAdams_LineWhite", (0.90, 0.90, 0.88, 1.0), 0.55))

    pano = (726.0, -1655.0)

    def _road_lines(name):
        return [[latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
                for r in osm["roads"] if name in (r.get("name") or "").lower()]

    lee_lines = _road_lines("lee street")
    rose_lines = _road_lines("rose street")
    adams_lines = _road_lines("adams lane")
    if not lee_lines:
        mesh_buffer_to_object("RoseAdams_Roads_Details", detail, materials, col)
        return {"roseadams_yellow_segments": 0, "roseadams_white_segments": 0,
                "roseadams_stop_bars": 0, "roseadams_driveways": 0,
                "roseadams_driveway_segments": 0}
    # Lee main way: polyline with a vertex nearest the pano (726.7,-1654.9).
    lee_line = min(lee_lines, key=lambda ln: min(
        math.hypot(x - pano[0], y - pano[1]) for x, y in ln))
    pano_i = min(range(len(lee_line)),
                 key=lambda i: math.hypot(lee_line[i][0] - pano[0], lee_line[i][1] - pano[1]))

    def _line_from_pano(lines):
        # Way whose nearer endpoint is closest to pano, ordered junction-first.
        line = min(lines, key=lambda ln: min(
            math.hypot(ln[0][0] - pano[0], ln[0][1] - pano[1]),
            math.hypot(ln[-1][0] - pano[0], ln[-1][1] - pano[1])))
        d0 = math.hypot(line[0][0] - pano[0], line[0][1] - pano[1])
        d1 = math.hypot(line[-1][0] - pano[0], line[-1][1] - pano[1])
        return list(reversed(line)) if d1 < d0 else list(line)

    rose_line = _line_from_pano(rose_lines) if rose_lines else []
    adams_line = _line_from_pano(adams_lines) if adams_lines else []
    rose_j = rose_line[0] if rose_line else lee_line[pano_i]
    rose_i = min(range(len(lee_line)),
                 key=lambda i: math.hypot(lee_line[i][0] - rose_j[0], lee_line[i][1] - rose_j[1]))

    def _densify(points, max_len, max_seg=15.0):
        """Stations from points[0] following the polyline, <=max_seg apart."""
        if len(points) < 2:
            return list(points)
        out = [points[0]]
        total = 0.0
        for a, b in zip(points, points[1:]):
            if total >= max_len:
                break
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            if seg < 1e-9:
                continue
            use = min(seg, max_len - total)
            n = max(1, math.ceil(use / max_seg))
            for k in range(1, n + 1):
                t = use * k / n / seg
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            total += use
        return out

    _counts = {"yellow": 0, "white": 0}

    def _strip_run(points, max_len, offsets, width, mat_idx, key, z_off):
        stations = _densify(points, max_len, max_seg=15.0)
        for a, b in zip(stations, stations[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            seg = math.hypot(dx, dy)
            if seg < 1e-6:
                continue
            ang = math.atan2(dy, dx)
            px, py = -dy / seg, dx / seg
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            for off in offsets:
                cx, cy = mx + px * off, my + py * off
                _box_rot2(cx, cy, sampler.sample(cx, cy) + z_off, seg + 0.25, width,
                          0.05, ang, "trim_roads", "asphalt_plain", mat_idx)
                _counts[key] += 1

    # West leg double-yellow: two 0.18 m strips at centreline +/-0.18, ~180 m.
    # z_off -0.20: ribbon there is sampler-0.23 median (see Z NOTE).
    _strip_run(lee_line[pano_i::-1], 180.0, (-0.18, 0.18), 0.18, M_YELLOW, "yellow", -0.20)
    # East leg white edge lines: strips at centreline +/-2.6, ~150 m from Rose jct.
    # z_off +0.18: specified edge samples ribbon-sampler +0.137/+0.226.
    _strip_run(lee_line[rose_i:], 150.0, (-2.6, 2.6), 0.18, M_WHITE, "white", 0.18)

    # Stop bars across Rose and Adams arms, 6 m out from the Lee junction.
    stop_bars = 0
    for arm in (rose_line, adams_line):
        if len(arm) < 2:
            continue
        jx, jy = arm[0]
        ux, uy = arm[1][0] - jx, arm[1][1] - jy
        ln = math.hypot(ux, uy) or 1.0
        ang = math.atan2(uy, ux)
        cx, cy = jx + ux / ln * 6.0, jy + uy / ln * 6.0
        # z_off +0.05: stop-bar ribbons are sampler+0.074/+0.033 (see Z NOTE).
        _box_rot2(cx, cy, sampler.sample(cx, cy) + 0.05, 5.4, 0.5, 0.05,
                  ang + math.pi / 2, "trim_roads", "asphalt_plain", M_WHITE)
        stop_bars += 1

    # Driveways: OSM buildings only, pano box x600-850, y-1750..-1550.
    # NOTE: a literal centroid<=25 m rule matches only 1 OSM building in the
    # box (647450344, 21.5 m to Adams; next nearest 32.3 m) because SV houses
    # sit back on lawns. Selection therefore uses footprint-edge (vertices +
    # edge midpoints) to carriageway-edge gap <=25 m (half-width ~3.6 m),
    # which matches 6 OSM buildings; capped at 14 nearest the pano.
    all_lines = lee_lines + rose_lines + adams_lines

    def _nearest_on_road(pt):
        best_d, best_p = 1e18, None
        for ln in all_lines:
            for a, b in zip(ln, ln[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                l2 = dx * dx + dy * dy or 1e-9
                t = max(0.0, min(1.0, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / l2))
                px, py = a[0] + dx * t, a[1] + dy * t
                d = math.hypot(pt[0] - px, pt[1] - py)
                if d < best_d:
                    best_d, best_p = d, (px, py)
        return best_d, best_p

    def _edge_dist(bpts):
        uniq = bpts[:-1] if len(bpts) > 2 and bpts[0] == bpts[-1] else bpts
        samples = []
        for a, b in zip(uniq, uniq[1:] + uniq[:1]):
            samples.append(a)
            samples.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        return min((_nearest_on_road(s)[0] for s in samples), default=1e18)

    candidates = []
    for b in osm.get("buildings", []):
        bp = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b.get("coords", [])]
        if len(bp) < 3:
            continue
        cx = sum(p[0] for p in bp) / len(bp)
        cy = sum(p[1] for p in bp) / len(bp)
        if not (600.0 <= cx <= 850.0 and -1750.0 <= cy <= -1550.0):
            continue
        if _edge_dist(bp) - 3.6 > 25.0:
            continue
        _, near = _nearest_on_road((cx, cy))
        if near is not None:
            candidates.append((math.hypot(cx - pano[0], cy - pano[1]), cx, cy, near))
    candidates.sort(key=lambda c: c[0])

    drives = 0
    drive_segs = 0
    for _, cx, cy, near in candidates[:14]:
        length = math.hypot(cx - near[0], cy - near[1])
        stations = _densify([near, (cx, cy)], length, max_seg=4.0)
        for a, b in zip(stations, stations[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            seg = math.hypot(dx, dy)
            if seg < 1e-6:
                continue
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            _box_rot2(mx, my, sampler.sample(mx, my) + 0.12, seg + 0.2, 4.0, 0.12,
                      math.atan2(dy, dx), "trim_roads", "curb_concrete", 0)
            drive_segs += 1
        drives += 1

    mesh_buffer_to_object("RoseAdams_Roads_Details", detail, materials, col)
    return {"roseadams_yellow_segments": _counts["yellow"],
            "roseadams_white_segments": _counts["white"],
            "roseadams_stop_bars": stop_bars,
            "roseadams_driveways": drives,
            "roseadams_driveway_segments": drive_segs}


def build_stage_roseadams_terrain(project_root: Path) -> dict[str, int]:
    """Lee St x Rose St / Adams Ln terrain dressing (SV pano legacy
    (726,-1655), sv_roseadams_yaw*; yaw0=north, ~90deg HFOV cross-rays):
    north crape-myrtle row, NE white-house shade trees, south lawn oaks,
    SE dense cluster, SW lattice cell tower. Vegetation/skyline only —
    no roads, buildings, fences, signs or poles (other stages own those).
    Every placement verified vs OSM: >11 m from building centroids and
    >8 m from road centrelines. Idempotent via RoseAdamsTerr_*.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _ra_trunk = _make_solid_material("Mat_RoseAdams_Trunk", (0.16, 0.10, 0.07, 1.0), 0.9)
    _ra_tower = _make_solid_material("Mat_RoseAdams_TowerGrey", (0.42, 0.44, 0.46, 1.0), 0.6)
    _ra_pink = _make_solid_material("Mat_RoseAdams_MyrtlePink", (0.62, 0.16, 0.26, 1.0), 0.9)
    M_RA_TRUNK = len(materials); materials.append(_ra_trunk)
    M_RA_TOWER = len(materials); materials.append(_ra_tower)
    osm, _, sampler = _load_project_data(project_root)
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("RoseAdamsTerr_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()
    _ra_n = [0]

    def _ra_box(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    # --- North crape-myrtle row (SV yaw0: continuous red row bearings
    # ~313-36deg at 22-33 m, white fence behind = Props stage). Refined
    # from x680/y-1635/7 m: that westmost point is 6.0 m from the Lee St
    # centreline (<8 m fail) and the SV row is a continuous canopy, so
    # x702..742 at 5 m spacing, all >13 m from Lee St here).
    for _mi in range(9):
        _mx, _my = 702.0 + 5.0 * _mi, -1633.0
        _gz = sampler.sample(_mx, _my)
        for (_tx, _ty) in [(0.0, 0.0), (0.55, 0.3), (-0.5, -0.35)]:
            _ra_box(_mx + _tx, _my + _ty, _gz, 0.14, 0.14, 2.0, 0.0,
                    "trim_roads", "asphalt_plain", M_RA_TRUNK)
            _ra_n[0] += 1
        for _si, (_ox, _oy, _oz, _or) in enumerate([(0.0, 0.0, 3.0, 1.75),
                                                    (1.25, -0.75, 2.4, 1.15),
                                                    (-1.15, 0.8, 2.5, 1.2)]):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=_or,
                                                 location=(_mx + _ox, _my + _oy, _gz + _oz))
            _mo = bpy.context.active_object
            _mo.name = f"RoseAdamsTerr_Myrtle_{_mi}_{_si}"
            _mo.scale = (1.15, 1.15, 0.8)
            _mo.data.materials.append(_ra_pink)
            for _c in list(_mo.users_collection):
                _c.objects.unlink(_mo)
            col.objects.link(_mo)
            _mo.hide_render = False
            _mo.hide_viewport = False

    # --- Prototype linked-duplicate trees (gothic_oak/dark_cypress;
    # copies inherit hidden-template flags, restored below). NE pair from
    # SV yaw45/90 east of white house 647450297 (770,-1620 was its centroid:
    # tall cypress bearing 67deg/70 m + oak bearing 82deg/63 m, both >11 m
    # from centroid, >10 m from Meadow Ln). South pair from SV yaw180:
    # foreground oak bearing 210deg/14 m in front of grey bldg 647450344
    # (715,-1690 lay inside its footprint), spreading oak bearing 174deg/
    # 55 m south of it. SE cluster bearings 130-146deg, 52-99 m (SV
    # yaw135 centre / yaw180 left edge), south of Lee St east leg.
    _ra_trees = [0]

    def _ra_tree(proto_name, tx, ty, rot_z, tscale, label):
        if proto_name in ("pine_2", "dark_cypress") and _near_pano(tx, ty, 60.0):
            proto_name = "gothic_oak"  # R31 #3: missed source — literal helpers bypassed the R7-B swap
        proto = bpy.data.objects.get(proto_name)
        if proto is None or proto.type != "MESH":
            return
        dup = proto.copy()
        dup.name = f"RoseAdamsTerr_{label}"
        col.objects.link(dup)
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        _ra_trees[0] += 1

    # R21 scale-down (critic: oversized bare trunks/lollipop canopies):
    # oak 2.2-2.6 -> 1.7-1.85 (z x1.08), cypress xy 1.5-1.6/z 3.0-3.2 -> 1.2-1.25/2.0-2.1.
    _ra_tree("dark_cypress", 790.0, -1628.0, 0.7, (1.25, 1.25, 2.1), "NE_Cypress")
    _ra_tree("gothic_oak", 788.0, -1646.0, 2.1, (1.8, 1.8, 1.94), "NE_Oak")
    _ra_tree("gothic_oak", 719.0, -1667.0, 1.2, (1.7, 1.7, 1.84), "S_ForegroundOak")
    _ra_tree("gothic_oak", 732.0, -1710.0, 0.4, (1.85, 1.85, 2.0), "S_CentreOak")
    _ra_tree("gothic_oak", 762.0, -1692.0, 0.9, (1.7, 1.7, 1.84), "SE_Oak1")
    _ra_tree("dark_cypress", 782.0, -1702.0, 1.7, (1.2, 1.2, 2.0), "SE_Cypress2")
    _ra_tree("gothic_oak", 770.0, -1720.0, 2.6, (1.75, 1.75, 1.89), "SE_Oak3")
    _ra_tree("gothic_oak", 790.0, -1730.0, 1.4, (1.8, 1.8, 1.94), "SE_Oak4")
    _ra_myrtle_parts = _ra_n[0]

    # --- SW lattice cell tower (~38 m class): pano (726,-1655) + 260 m
    # at bearing 245deg = (490,-1765) (cross-ray: SV yaw225 tower right of
    # centre, yaw270 left of centre). Approx (560,-1850) is bearing
    # 220deg/256 m, ~25deg off both rays, so bearing/distance were
    # re-derived and the 256 m range kept. Legs step inward per level
    # (half-width 3.2 m at base -> 0.9 m at z34), square rings, 3 crossarm
    # levels, mast to z40.
    _twx, _twy = 490.0, -1765.0
    _twgz = sampler.sample(_twx, _twy)
    _tw_top, _tw_levels = 34.0, 7
    for _lv in range(_tw_levels):
        _z0 = _tw_top * _lv / _tw_levels
        _z1 = _tw_top * (_lv + 1) / _tw_levels
        _h0 = 3.2 + (0.9 - 3.2) * (_lv / _tw_levels)
        _h1 = 3.2 + (0.9 - 3.2) * ((_lv + 1) / _tw_levels)
        _hm = (_h0 + _h1) / 2
        _zc = _twgz + (_z0 + _z1) / 2
        for (_sx, _sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            _ra_box(_twx + _sx * _hm, _twy + _sy * _hm, _zc, 0.32, 0.32,
                    (_z1 - _z0) + 0.25, 0.0, "trim_roads", "asphalt_plain", M_RA_TOWER)
            _ra_n[0] += 1
        for (_bx, _by, _bsx, _bsy) in ((0, -_h1, 2 * _h1, 0.18), (0, _h1, 2 * _h1, 0.18),
                                      (-_h1, 0, 0.18, 2 * _h1), (_h1, 0, 0.18, 2 * _h1)):
            _ra_box(_twx + _bx, _twy + _by, _twgz + _z1, _bsx, _bsy, 0.18, 0.0,
                    "trim_roads", "asphalt_plain", M_RA_TOWER)
            _ra_n[0] += 1
    for _az in (20.0, 26.0, 32.0):
        _ahw = 3.2 + (0.9 - 3.2) * (_az / _tw_top)
        _alen = 2 * _ahw + 3.0
        _ra_box(_twx, _twy, _twgz + _az, _alen, 0.26, 0.26, 0.0,
                "trim_roads", "asphalt_plain", M_RA_TOWER)
        _ra_box(_twx, _twy, _twgz + _az, 0.26, _alen, 0.26, 0.0,
                "trim_roads", "asphalt_plain", M_RA_TOWER)
        _ra_n[0] += 2
    _ra_box(_twx, _twy, _twgz + 37.0, 0.20, 0.20, 6.0, 0.0,
            "trim_roads", "asphalt_plain", M_RA_TOWER)
    _ra_n[0] += 1
    for _wx in (-1.8, 1.8):
        _ra_box(_twx + _wx, _twy, _twgz + 33.4, 0.08, 0.08, 2.8, 0.0,
                "trim_roads", "asphalt_plain", M_RA_TOWER)
        _ra_n[0] += 1

    mesh_buffer_to_object("RoseAdamsTerr_Details", detail, materials, col)
    return {"myrtles": 9, "myrtle_spheres": 27, "trees": _ra_trees[0],
            "tower_parts": _ra_n[0] - _ra_myrtle_parts}


def build_stage_swwest_roads(project_root: Path) -> dict[str, int]:
    """Lee/US-72 west terminus x McLean Dr markings + south guardrail +
    NE gravel drive (pano legacy (30.1,-1845.5), SV audit_renders/
    sv_swwest_yaw*, panoid MBEh1s7j2B9-Tn37wdvmRg). Roads only — no
    vegetation, buildings, props or signs (other stages own those).

    OSM geometry (python-measured vs data/rogersville_osm.json, origin
    34.848307,-87.319506): junction vertex J=(25.6,-1844.5) is shared by
    US-72 way 1540106919 (southern/eastbound carriageway, trunk, 2 lanes),
    Lee St 7785033 (residential, NE arm) and McLean Dr 7781266
    (unclassified, 2 lanes, south arm seg0 to (0.6,-1882.2)). The northern
    (westbound) carriageway is ways 1543251863+52254506 via (39.8,-1824.5).
    All US-72 pieces classify tier1 here (Turner-corridor zone) so the
    terrain stage gives them width 17.0 and the is_trunk branch already
    paints asphalt_double_yellow centre + asphalt_white_edge shoulders —
    those markings exist and are NOT duplicated. McLean classifies tier1
    too (6.5 m), so its ribbon is tier1 asphalt_plain with NO centreline:
    the SV double-yellow (yaw225) is genuinely missing and added below.
    Missing items added: McLean double-yellow + stop bar, westbound turn
    arrow, south-side guardrail, NE house gravel drive. The south dirt
    spur is skipped (terrain/vegetation agents own ground cover).

    Z NOTE (render-slot verification, RoseAdams-roads pattern): paint
    boxes use bottom = sampler+0.42 (sz 0.05) as specified; ribbon-minus-
    sampler is NOT yet BVH-measured at this junction (tier1 lift is only
    +0.05 before profile smoothing, trunk +0.08), so +0.42 may float —
    measure ribbon z per run in the render slot and retune constants.
    Driveway strips sit at sampler+0.12 (sz 0.12, top +0.24).
    FOLLOW-UP: yellow/stop/arrow now follow the ribbon per segment —
    BVH raycast down at each box centre (stage-1 ribbon objects),
    bottom = hit_z + 0.015, fallback sampler+0.42. Drive stays -0.45
    (swale terrain sits ~0.5 under sampler at the NE house drive).

    Arrow NOTE: brief approx (10,-1865) lies on McLean seg0 ~18 m south
    of J, not on any US-72 way. The arrow is therefore placed by OSM
    geometry on the westbound (northern) carriageway B, 55 m west of the
    Lee junction vertex (39.8,-1824.5), left-lane offset 2.8 m — cross-
    check its bearing in SV yaw270 at render-slot time and retarget if
    the painted arrow is actually on the southern carriageway/McLean.

    Driveway NOTE: python check found NO OSM building centroid within
    60 m of approx (60,-1820) (nearest OSM building 647449110 at
    (37.2,-1679.9), 165 m north). The strip anchors to (60,-1820) as the
    presumed house front; the buildings agent/render slot must verify
    the actual house face and retarget the strip if it moves.

    Idempotent: SWWestRoads_* objects are removed and rebuilt each run.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("SWWestRoads_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()

    def _box_rot2(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    # Per-segment ribbon following (follow-up): BVH-raycast down onto the
    # stage-1 ribbon meshes at each paint-box centre; bottom = hit + 0.015.
    # Fallback sampler+0.42 where no ribbon is hit (junction overlaps).
    _ribbon_bvhs = []
    try:
        from mathutils import Vector as _Vec
        from mathutils.bvhtree import BVHTree as _BVH
        _dg = bpy.context.evaluated_depsgraph_get()
        for _rn in ("Roads_Tier1_Core", "Roads_Tier2_Batch_0",
                    "Roads_Tier2_Batch_1", "Roads_Tier2_Batch_2",
                    "Roads_Tier2_Batch_3"):
            _ro = bpy.data.objects.get(_rn)
            if _ro is None or _ro.type != "MESH":
                continue
            try:
                _rb = _BVH.FromObject(_ro, _dg)
            except Exception:
                _rb = _BVH.FromMesh(_ro.evaluated_get(_dg).to_mesh())
            _ribbon_bvhs.append((_ro, _rb))
    except Exception:
        _ribbon_bvhs = []

    def _paint_z(px, py):
        if _ribbon_bvhs:
            _ztop = sampler.sample(px, py) + 15.0
            _best = None
            for _ro, _rb in _ribbon_bvhs:
                _inv = _ro.matrix_world.inverted()
                _loc, _n, _i, _d = _rb.ray_cast(
                    _inv @ _Vec((px, py, _ztop)),
                    (_inv.to_3x3() @ _Vec((0.0, 0.0, -1.0))).normalized(), 60.0)
                if _loc is not None:
                    _wz = (_ro.matrix_world @ _loc).z
                    if _best is None or _wz > _best:
                        _best = _wz
            if _best is not None:
                return _best + 0.015
        return sampler.sample(px, py) + 0.42

    M_YELLOW = len(materials)
    materials.append(_make_solid_material(
        "Mat_SWWest_LineYellow", (0.55, 0.42, 0.12, 1.0), 0.6))
    M_WHITE = len(materials)
    materials.append(_make_solid_material(
        "Mat_SWWest_LineWhite", (0.90, 0.90, 0.88, 1.0), 0.55))
    M_STEEL = len(materials)
    materials.append(_make_solid_material(
        "Mat_SWWest_GuardSteel", (0.45, 0.47, 0.48, 1.0), 0.55))
    M_GRAVEL = len(materials)
    materials.append(_make_solid_material(
        "Mat_SWWest_GravelDrive", (0.58, 0.38, 0.26, 1.0), 0.95))

    pano = (30.1, -1845.5)
    junction = (25.6, -1844.5)

    def _road_lines(name=None, highway=None):
        out = []
        for r in osm["roads"]:
            if name and name not in (r.get("name") or "").lower():
                continue
            if highway and (r.get("highway") or "").lower() not in highway:
                continue
            out.append([latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]])
        return out

    def _nearest_on_line(pt, line):
        best_d, best_p, best_i = 1e18, line[0], 0
        for i, (a, b) in enumerate(zip(line, line[1:])):
            dx, dy = b[0] - a[0], b[1] - a[1]
            l2 = dx * dx + dy * dy or 1e-9
            t = max(0.0, min(1.0, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / l2))
            px, py = a[0] + dx * t, a[1] + dy * t
            d = math.hypot(pt[0] - px, pt[1] - py)
            if d < best_d:
                best_d, best_p, best_i = d, (px, py), i
        return best_d, best_p, best_i

    def _polyline_len(points):
        return sum(math.hypot(b[0] - a[0], b[1] - a[1])
                   for a, b in zip(points, points[1:]))

    def _run_points(points, s0, s1, step):
        """Interpolated stations at arc-length s0..s1 (<=step apart)."""
        total = _polyline_len(points)
        s1 = min(s1, total)
        if s1 <= s0 or len(points) < 2:
            return []
        stations = [s0]
        s = s0 + step
        while s < s1 - 1e-9:
            stations.append(s)
            s += step
        stations.append(s1)
        out = []
        seg_i, seg_start = 0, 0.0
        for st in stations:
            while seg_i < len(points) - 2:
                seg_len = math.hypot(points[seg_i + 1][0] - points[seg_i][0],
                                     points[seg_i + 1][1] - points[seg_i][1])
                if seg_start + seg_len >= st:
                    break
                seg_start += seg_len
                seg_i += 1
            a, b = points[seg_i], points[seg_i + 1]
            seg_len = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-9
            t = (st - seg_start) / seg_len
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return out

    def _at_station(points, s_at):
        """Point + unit direction at arc-length s_at along points."""
        acc = 0.0
        for a, b in zip(points, points[1:]):
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            if acc + seg >= s_at and seg > 1e-9:
                t = (s_at - acc) / seg
                return ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t),
                        ((b[0] - a[0]) / seg, (b[1] - a[1]) / seg))
            acc += seg
        a, b = points[-2], points[-1]
        seg = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        return b, ((b[0] - a[0]) / seg, (b[1] - a[1]) / seg)

    # --- McLean Dr south leg: double-yellow (unclassified 2-lane paved,
    # NOT service/path, so painted) + stop bar. Stations 10..120 m south
    # of J (first 10 m overlap the US-72 trunk ribbons' own markings).
    mclean_lines = _road_lines("mclean")
    _counts = {"yellow": 0, "rail_segs": 0, "rail_posts": 0, "drive_segs": 0}
    stop_bars = 0
    arrow_parts = 0
    if mclean_lines:
        mclean = min(mclean_lines, key=lambda ln: min(
            math.hypot(ln[0][0] - junction[0], ln[0][1] - junction[1]),
            math.hypot(ln[-1][0] - junction[0], ln[-1][1] - junction[1])))
        d0 = math.hypot(mclean[0][0] - junction[0], mclean[0][1] - junction[1])
        d1 = math.hypot(mclean[-1][0] - junction[0], mclean[-1][1] - junction[1])
        if d1 < d0:
            mclean = list(reversed(mclean))
        stations = _run_points(mclean, 10.0, 120.0, 12.0)
        for a, b in zip(stations, stations[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            seg = math.hypot(dx, dy)
            if seg < 1e-6:
                continue
            ang = math.atan2(dy, dx)
            px, py = -dy / seg, dx / seg
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            for off in (-0.18, 0.18):
                cx, cy = mx + px * off, my + py * off
                _box_rot2(cx, cy, _paint_z(cx, cy), seg + 0.25, 0.18,
                          0.05, ang, "trim_roads", "asphalt_plain", M_YELLOW)
                _counts["yellow"] += 1
        # Stop bar across the McLean approach, 9 m south of J (just clear
        # of the US-72 ribbon mouth; see Z NOTE in docstring).
        (sx0, sy0), (ux0, uy0) = _at_station(mclean, 9.0)
        _box_rot2(sx0, sy0, _paint_z(sx0, sy0), 5.4, 0.5, 0.05,
                  math.atan2(uy0, ux0) + math.pi / 2,
                  "trim_roads", "asphalt_plain", M_WHITE)
        stop_bars += 1

    # --- US-72 carriageways: southern way (nearest pano) carries the
    # south guardrail; northern way is the westbound carriageway.
    trunk_lines = _road_lines("united states highway 72",
                              highway=("trunk", "trunk_link", "motorway"))
    south_line = westbound_line = None
    if trunk_lines:
        south_line = min(trunk_lines, key=lambda ln: _nearest_on_line(pano, ln)[0])
        others = [ln for ln in trunk_lines if ln is not south_line]
        if others:
            # Westbound = the other carriageway whose Lee-junction vertex
            # (39.8,-1824.5) it passes; fall back to nearest other line.
            lee_j = (39.8, -1824.5)
            westbound_line = min(others, key=lambda ln: _nearest_on_line(lee_j, ln)[0])

    # Westbound turn arrow: shaft box + flattened 3-vert prism head on
    # the westbound carriageway, 55 m west of the Lee junction vertex,
    # 2.8 m left of centreline (left-turn lane), pointing WNW. See the
    # Arrow NOTE in the docstring (brief approx (10,-1865) is on McLean).
    if westbound_line is not None and len(westbound_line) >= 3:
        lee_j = (39.8, -1824.5)
        j_i = min(range(len(westbound_line)),
                  key=lambda i: math.hypot(westbound_line[i][0] - lee_j[0],
                                           westbound_line[i][1] - lee_j[1]))
        wb_arm = westbound_line[j_i:]  # listed order heads WNW (westbound)
        (ax, ay), (ux, uy) = _at_station(wb_arm, 55.0)
        left_x, left_y = -uy, ux  # CCW from heading = south/left side here
        cx, cy = ax + left_x * 2.8, ay + left_y * 2.8
        ang_wb = math.atan2(uy, ux)
        shx, shy = cx - ux * 1.0, cy - uy * 1.0
        _box_rot2(shx, shy, _paint_z(shx, shy), 3.4, 0.45, 0.05,
                  ang_wb, "trim_roads", "asphalt_plain", M_WHITE)
        arrow_parts += 1
        hx, hy = cx + ux * 1.7, cy + uy * 1.7
        bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=0.95, depth=0.05,
                                            location=(hx, hy, _paint_z(hx, hy) + 0.025))
        _ho = bpy.context.active_object
        _ho.name = "SWWestRoads_TurnArrowHead"
        _ho.rotation_euler = (0.0, 0.0, ang_wb)
        _ho.scale = (1.4, 0.85, 1.0)
        _ho.data.materials.append(materials[M_WHITE])
        for _c in list(_ho.users_collection):
            _c.objects.unlink(_ho)
        col.objects.link(_ho)
        arrow_parts += 1

    # --- Guardrail, US-72 south shoulder: 3 intermittent runs (~120 m)
    # on the southern carriageway at 9.5 m south of centreline (17 m
    # ribbon half-width 8.5 + 0.8 shoulder = paved edge ~9.3 m). Posts
    # every 4 m (0.12 sq, h 0.7); rail ribbon 0.08 thick, 0.25 deep with
    # bottom at sampler+0.42 (centre ~0.55). West runs start 12 m west
    # of J (clear of the McLean mouth), with a 10 m gap between them.
    rail_runs = 0
    if south_line is not None and len(south_line) >= 3:
        j_i = min(range(len(south_line)),
                  key=lambda i: math.hypot(south_line[i][0] - junction[0],
                                           south_line[i][1] - junction[1]))
        arms = [(south_line[j_i::-1], (12.0, 52.0)),    # west run 1, 40 m
                (south_line[j_i::-1], (62.0, 92.0)),    # west run 2, 30 m
                (south_line[j_i:], (12.0, 62.0))]       # east run, 50 m
        for arm, (s0, s1) in arms:
            if len(arm) < 2:
                continue
            stations = _run_points(arm, s0, s1, 8.0)
            if len(stations) < 2:
                continue
            rail_runs += 1
            last_post_s = -1e9
            acc = 0.0
            for a, b in zip(stations, stations[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                seg = math.hypot(dx, dy)
                if seg < 1e-6:
                    continue
                # South perpendicular: pick the sign with negative y.
                px, py = -dy / seg, dx / seg
                if py > 0:
                    px, py = -px, -py
                mx, my = (a[0] + b[0]) / 2 + px * 9.5, (a[1] + b[1]) / 2 + py * 9.5
                _box_rot2(mx, my, sampler.sample(mx, my) + 0.42, seg + 0.3, 0.08,
                          0.25, math.atan2(dy, dx),
                          "trim_roads", "asphalt_plain", M_STEEL)
                _counts["rail_segs"] += 1
                acc += seg
                if acc - last_post_s >= 4.0:
                    gx, gy = a[0] + px * 9.5, a[1] + py * 9.5
                    _box_rot2(gx, gy, sampler.sample(gx, gy), 0.12, 0.12, 0.7,
                              math.atan2(dy, dx),
                              "trim_roads", "asphalt_plain", M_STEEL)
                    _counts["rail_posts"] += 1
                    last_post_s = acc

    # --- NE house gravel drive: pale red-clay strip from the westbound
    # carriageway edge to the presumed house front at approx (60,-1820)
    # (no OSM footprint there — see Driveway NOTE in docstring).
    if westbound_line is not None:
        target = (60.0, -1820.0)
        _, near_p, _ = _nearest_on_line(target, westbound_line)
        vx, vy = target[0] - near_p[0], target[1] - near_p[1]
        vlen = math.hypot(vx, vy)
        if vlen > 9.0:
            ux, uy = vx / vlen, vy / vlen
            start = (near_p[0] + ux * 8.0, near_p[1] + uy * 8.0)
            dstations = _run_points([start, target], 0.0, vlen - 8.0, 4.0)
            for a, b in zip(dstations, dstations[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                seg = math.hypot(dx, dy)
                if seg < 1e-6:
                    continue
                mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                _box_rot2(mx, my, sampler.sample(mx, my) - 0.45, seg + 0.2, 3.5,
                          0.12, math.atan2(dy, dx),
                          "trim_roads", "asphalt_plain", M_GRAVEL)
                _counts["drive_segs"] += 1

    if detail.verts:
        mesh_buffer_to_object("SWWestRoads_Details", detail, materials, col)
    return {"swwest_yellow_segments": _counts["yellow"],
            "swwest_stop_bars": stop_bars,
            "swwest_arrow_parts": arrow_parts,
            "swwest_guardrail_runs": rail_runs,
            "swwest_guardrail_segments": _counts["rail_segs"],
            "swwest_guardrail_posts": _counts["rail_posts"],
            "swwest_driveway_segments": _counts["drive_segs"]}


def build_stage_swwest_terrain(project_root: Path) -> dict[str, int]:
    """Lee St x US-72 west terminus / McLean Dr terrain+vegetation (SV pano
    legacy (30.1,-1845.5), sv_swwest_yaw*): NW tree wall north of the
    divided US-72 bend, NE tall pines, SE shade embankment, SW kudzu
    embankment west of McLean, south dirt spur east of McLean's mouth.
    Terrain/vegetation only - no roads, buildings, signs or poles (other
    stages own those); grass triangles at the junction need no geometry.
    Placement verified vs OSM (latlon_to_meters): every tree centre is
    >14 m from US-72 centrelines (all carriageway ways), >26 m from
    McLean, and >56 m from the nearest building centroid; kudzu centres
    >13 m from McLean. Idempotent via SWWestTerr_*.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _sw_dirt = _make_solid_material("Mat_SWWest_Dirt", (0.16, 0.13, 0.09, 1.0), 1.0)
    M_SW_DIRT = len(materials); materials.append(_sw_dirt)
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("SWWestTerr_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()

    def _sw_box(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    # --- Prototype linked-duplicate trees (downtown/RoseAdams pattern:
    # copies inherit hidden-template flags, restored below). NW wall is
    # offset 15-30 m north of the US-72 north carriageway (way 1543251863:
    # (-41,-1775)->(4,-1801)->(39,-1824)->(61,-1839)) following the bend;
    # the brief's y-1780..-1750 band would sit on that carriageway near
    # x-40, and the east end pinches against Lee St (way 7785033), so
    # NW5 stops 16 m west of Lee. NE pines sit in the Lee/US-72 wedge
    # (Lee to the NW, both carriageways south), SE trees south of the
    # US-72 south carriageway and east of McLean, SW oaks behind the
    # kudzu west of McLean.
    _sw_trees = [0]

    def _sw_tree(proto_name, tx, ty, rot_z, tscale, label, sink=0.1):
        if proto_name in ("pine_2", "dark_cypress") and _near_pano(tx, ty, 60.0):
            proto_name = "gothic_oak"  # R31 #3: missed source (see _ra_tree)
        proto = bpy.data.objects.get(proto_name)
        if proto is None or proto.type != "MESH":
            return False
        dup = proto.copy()
        dup.name = f"SWWestTerr_{label}"
        col.objects.link(dup)
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = (tx, ty, sampler.sample(tx, ty) - sink)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        # R21 scale-down: trees/willows x0.72 (oak 2.2-3.2 -> 1.58-2.30,
        # cypress (1.6,3.4) -> (1.15,2.45)), bushes x0.85 (2.2-3.4 -> 1.87-2.89).
        _swk = 0.85 if proto_name.startswith("bush") else 0.72
        dup.scale = (tscale[0] * _swk, tscale[1] * _swk, tscale[2] * _swk)
        _sw_trees[0] += 1
        return True

    for _wx, _wy, _wr, _ws in ((-46.0, -1756.0, 0.6, 2.4), (-16.0, -1769.0, 1.9, 2.8),
                               (8.0, -1786.0, 2.7, 3.0), (30.0, -1800.0, 0.9, 2.6),
                               (43.0, -1791.0, 2.2, 2.5)):
        _sw_tree("gothic_oak", _wx, _wy, _wr, (_ws, _ws, _ws * 1.08), f"NW_Oak{_sw_trees[0] + 1}")
    _sw_tree("dark_cypress", 88.0, -1808.0, 0.7, (1.6, 1.6, 3.4), "NE_Pine1")
    _sw_tree("dark_cypress", 104.0, -1794.0, 2.0, (1.6, 1.6, 3.4), "NE_Pine2")
    _sw_tree("gothic_oak", 58.0, -1914.0, 1.3, (2.2, 2.2, 2.38), "SE_Oak1")
    _sw_tree("dark_cypress", 74.0, -1924.0, 0.4, (2.2, 2.2, 2.53), "SE_Cypress2")
    _sw_tree("gothic_oak", 88.0, -1912.0, 2.6, (2.2, 2.2, 2.38), "SE_Oak3")
    _sw_tree("gothic_oak", -48.0, -1916.0, 0.8, (2.4, 2.4, 2.59), "SW_Oak1")
    _sw_tree("gothic_oak", -42.0, -1946.0, 2.3, (2.4, 2.4, 2.59), "SW_Oak2")
    # SW occlusion infill (yaw270 sightline; python-checked: bldg>=84 m,
    # US-72>=79 m, McLean>=14 m from every trunk).
    _sw_tree("gothic_oak", -66.0, -1932.0, 1.1, (2.6, 2.6, 2.81), "SW_Oak3")
    _sw_tree("gothic_oak", -56.0, -1968.0, 2.9, (2.8, 2.8, 3.02), "SW_Oak4")
    _sw_tree("gothic_oak", -30.0, -1958.0, 0.5, (2.5, 2.5, 2.70), "SW_Oak5")
    _sw_tree("gothic_oak", 28.0, -1942.0, 1.8, (2.4, 2.4, 2.59), "SW_Oak6")
    # SW water-band infill (render-slot follow-up: yaw270 WNW sightline
    # still showed the Water_Wheeler_Lake plane; plant foliage BEFORE
    # the water edge). RELOCATED 2026-12-11: python shoreline survey
    # (sampler vs plane z=-32.1) showed the first planting at r110-214
    # sat at sampler -33.9..-35.9 (trunks submerged) and the whole
    # x-200..-60 / y-1980..-1860 grid is <=-34.2; dry bank >=-30.5
    # exists only at r38-74 in bearings az230-270 (0-40 deg left of
    # west; ground drops below -32.1 at r60 az270 .. r82 az230).
    # Coords below are the greedy highest-sampler picks in that strip
    # (all sampler >=-29.6, US-72 >=19 m, McLean >=12.4 m, buildings
    # >=148 m, >=10 m from existing SWWestTerr centres).
    _sw_tree("gothic_oak", -17.0, -1885.0, 0.9, (2.6, 2.6, 2.81), "WaterBand_Oak1")
    _sw_tree("gothic_oak", -12.0, -1880.0, 2.2, (2.8, 2.8, 3.02), "WaterBand_Oak2")
    _sw_tree("gothic_oak", -18.0, -1870.0, 1.4, (2.5, 2.5, 2.70), "WaterBand_Oak3")
    _sw_tree("gothic_oak", -14.0, -1857.0, 2.8, (2.7, 2.7, 2.92), "WaterBand_Oak4")
    # SW water-band infill 2 (yaw270 centre-frame leak persists at
    # az260-270, where only low WB kudzu stood): python shoreline survey
    # (sampler, pano (30.1,-1845.5)) puts the -30.5 crossing at
    # r50.1-50.7 for az255-275, so both oaks sit just inside the dry
    # edge (sampler -30.15/-30.46; US-72/McLean >=25.9 m, nearest
    # building centroid >=175 m).
    _sw_tree("gothic_oak", -18.0, -1853.0, 1.7, (2.4, 2.4, 2.59), "WaterBand_Oak5")
    _sw_tree("gothic_oak", -20.0, -1846.0, 0.4, (2.3, 2.3, 2.48), "WaterBand_Oak6")

    # --- SW kudzu embankment: rough foliage spheres trailing south-west
    # along the McLean west bank (SV yaw270/315 left foreground).
    for _ki, (_kx, _ky, _kr) in enumerate(((-25.0, -1892.0, 1.5), (-33.0, -1906.0, 1.8),
                                          (-27.0, -1922.0, 1.4), (-36.0, -1936.0, 1.6),
                                          (-29.0, -1950.0, 1.3), (-37.0, -1964.0, 1.7),
                                          (-20.0, -1920.0, 1.6), (10.0, -1935.0, 1.5),
                                          (35.0, -1910.0, 1.7), (-55.0, -1945.0, 1.4))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=_kr,
                                             location=(_kx, _ky, sampler.sample(_kx, _ky) + _kr * 0.55))
        _ko = bpy.context.active_object
        _ko.name = f"SWWestTerr_Kudzu_{_ki + 1}"
        _ko.scale = (1.15, 1.0, 0.75)
        _ko.data.materials.append(materials[4])  # Mat_Foliage_Canopy
        for _c in list(_ko.users_collection):
            _c.objects.unlink(_ko)
        col.objects.link(_ko)
        _ko.hide_render = False
        _ko.hide_viewport = False

    # --- SW water-band kudzu: 12 foliage spheres (r1.5-2.0) at the bank
    # edge along the yaw270 sightline (see WaterBand oaks above for the
    # python clearance/azimuth verification). Entries 6-12 are the
    # az255-270 infill 2 screen (sampler >=-30.29, US-72/McLean
    # >=23.3 m, buildings >=158 m; centres >=3.16 m apart). ---
    for _wi, (_wx2, _wy2, _wr2) in enumerate(((-8.0, -1872.0, 1.5), (-4.0, -1863.0, 1.7),
                                             (-12.0, -1865.0, 1.9), (-7.0, -1855.0, 1.6),
                                             (-8.0, -1846.0, 1.8), (-10.0, -1856.0, 1.6),
                                             (-18.0, -1858.0, 1.7), (-11.0, -1853.0, 2.0),
                                             (-14.0, -1851.0, 1.8), (-12.0, -1848.0, 1.6),
                                             (-19.0, -1849.0, 1.6), (-16.0, -1846.0, 2.0))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=_wr2,
                                             location=(_wx2, _wy2, sampler.sample(_wx2, _wy2) + _wr2 * 0.55))
        _wo = bpy.context.active_object
        _wo.name = f"SWWestTerr_WaterBand_Kudzu_{_wi + 1}"
        _wo.scale = (1.15, 1.0, 0.75)
        _wo.data.materials.append(materials[4])  # Mat_Foliage_Canopy
        for _c in list(_wo.users_collection):
            _c.objects.unlink(_wo)
        col.objects.link(_wo)
        _wo.hide_render = False
        _wo.hide_viewport = False

    # --- SW hedge row (render-slot fix: bl_swwest_yaw270 still showed the
    # lake plane between bank tree trunks): 6 overlapping kudzu spheres
    # r2.4-3.0 every ~3.5 m along arc az252-272 at r47-50 from pano
    # (30.1,-1845.5), python-verified sampler -29.7..-30.5 (dry bank,
    # >=-30.5), roads >=24 m (US-72/McLean), building edges >=162 m;
    # +2 scale-3.0 oaks at az260/268 r48 (sampler -30.0, dry+clear). ---
    _sw_tree("gothic_oak", -17.0, -1854.0, 0.6, (3.0, 3.0, 3.24), "Hedge_Oak1")
    _sw_tree("gothic_oak", -18.0, -1847.0, 2.4, (3.0, 3.0, 3.24), "Hedge_Oak2")
    # Interspersed oaks (boss steer: plane still leaked between trunks after
    # the hedge row): 6 more prototypes at az246-274 r50-51, python-verified
    # sampler -29.3..-30.7 (dry), roads >=22.5 m, building edges >=158 m.
    for _hx3, _hy3, _hrot, _hws, _hlab in (
            (-15.6, -1865.8, 1.2, 2.8, "Hedge_Oak3"), (-18.9, -1859.6, 2.7, 3.0, "Hedge_Oak4"),
            (-20.4, -1852.6, 0.4, 3.2, "Hedge_Oak5"), (-20.8, -1849.1, 1.8, 2.9, "Hedge_Oak6"),
            (-20.9, -1845.5, 2.9, 3.1, "Hedge_Oak7"), (-19.8, -1842.0, 0.9, 2.8, "Hedge_Oak8")):
        _sw_tree("gothic_oak", _hx3, _hy3, _hrot, (_hws, _hws, _hws * 1.08), _hlab)
    for _hi2, (_hx, _hy2, _hr) in enumerate(((-17.5, -1861.0, 2.4), (-15.5, -1856.9, 2.7),
                                            (-19.1, -1854.2, 3.0), (-19.6, -1850.7, 2.8),
                                            (-19.9, -1847.2, 2.6), (-19.9, -1843.8, 2.4))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=_hr,
                                             location=(_hx, _hy2, sampler.sample(_hx, _hy2) + _hr * 0.55))
        _ho = bpy.context.active_object
        _ho.name = f"SWWestTerr_Hedge_Kudzu_{_hi2 + 1}"
        _ho.scale = (1.15, 1.0, 0.75)
        _ho.data.materials.append(materials[4])  # Mat_Foliage_Canopy
        for _c in list(_ho.users_collection):
            _c.objects.unlink(_ho)
        col.objects.link(_ho)
        _ho.hide_render = False
        _ho.hide_viewport = False

    # --- Edge/waterline fill (AF-003 follow-up; python-verified vs
    # ElevationSampler + OSM roads from pano (30.1,-1845.5), az from north:
    # 4 oaks az240-250 r45-60 sampler >=-30.67/-30.7, roads >=15.8 m;
    # 2 willow_1 MOVED (AF-011) from az246/258 r56 (buried behind the
    # hedge oaks) to FRONT of the oak line: az252 r38 / az264 r39,
    # sampler -27.47/-27.82 (>= -31.0 primary, no fallback needed),
    # roads 19.3/22.8 m (>12), building edges 154/161 m (>100),
    # >=7.6 m from nearest bank tree trunk; 3 bush_1/bush_2
    # az254/262/268 r44-55 sampler -31.14/-29.04/-31.36, roads >=27.1 m.
    # No spheres >r2 added. ---
    for _ex, _ey, _erot, _ews, _elab in (
            (-8.9, -1868.0, 0.7, 2.7, "Edge_Oak1"), (-24.1, -1871.3, 2.1, 2.9, "Edge_Oak2"),
            (-11.6, -1862.4, 1.4, 2.6, "Edge_Oak3"), (-21.4, -1864.8, 2.8, 3.0, "Edge_Oak4")):
        _sw_tree("gothic_oak", _ex, _ey, _erot, (_ews, _ews, _ews * 1.08), _elab)
    _sw_tree("willow_1", -6.0, -1857.2, 0.9, (3.4, 3.4, 3.4), "Bank_Willow1")
    _sw_tree("willow_1", -8.7, -1849.6, 2.3, (3.3, 3.3, 3.3), "Bank_Willow2")
    _sw_tree("bush_1", -22.8, -1860.7, 0.5, (2.4, 2.4, 2.4), "Waterline_Bush1")
    _sw_tree("bush_2", -13.5, -1851.6, 1.9, (2.8, 2.8, 2.8), "Waterline_Bush2")
    _sw_tree("bush_1", -24.9, -1847.4, 2.7, (2.2, 2.2, 2.2), "Waterline_Bush3")

    # --- AF-011 near-bank screen (r17 FAIL: water band ~1/3 frame through
    # trunks): python-picked bush_2 row az240-275 from pano (30.1,-1845.5),
    # 16 spots every 2.3deg at r40-47.5 (arc ~1.8 m; plan gaps to 4.4 m only
    # where trunks force radial jogs: B4 r40, B7 r47.5 behind Screen_Willow2),
    # sampler -27.4..-29.8 (all >=-30.8; no azimuth impossible in r40-52 --
    # at r50 sampler is still >=-30.5, so r was pulled in for hedge-front
    # clearance, not dryness), roads >=14.8 m, building edges >=150 m,
    # >=2.0 m from tree trunks, 3.5-10 m in FRONT of hedge oaks (r48-51);
    # base sunk 0.3. +4 willow_1 az246/254/262/270 r42, sampler -27.9..-28.6,
    # roads >=18.3 m, >=3.3 m from existing trunks, 8-9 m in front of hedge.
    # Kudzu hedge spheres r2.4-3.0 stay (SV kudzu reads blobby). ---
    _sw_screen_bushes = 0
    for _sbx, _sby, _sbs, _sblab in (
            (-7.1, -1867.0, 2.4, "Screen_Bush1"), (-8.4, -1865.7, 2.7, "Screen_Bush2"),
            (-9.7, -1864.3, 2.2, "Screen_Bush3"), (-6.7, -1861.1, 2.6, "Screen_Bush4"),
            (-10.1, -1860.7, 2.8, "Screen_Bush5"), (-11.2, -1859.2, 2.3, "Screen_Bush6"),
            (-15.6, -1858.6, 2.5, "Screen_Bush7"), (-12.2, -1855.8, 2.8, "Screen_Bush8"),
            (-12.6, -1854.0, 2.2, "Screen_Bush9"), (-13.4, -1852.4, 2.6, "Screen_Bush10"),
            (-13.6, -1850.6, 2.4, "Screen_Bush11"), (-13.3, -1848.8, 2.7, "Screen_Bush12"),
            (-13.4, -1847.0, 2.3, "Screen_Bush13"), (-13.9, -1845.2, 2.5, "Screen_Bush14"),
            (-13.4, -1843.5, 2.8, "Screen_Bush15"), (-13.2, -1841.7, 2.2, "Screen_Bush16")):
        if _sw_tree("bush_2", _sbx, _sby, 0.4 + 0.5 * (_sw_screen_bushes % 5),
                    (_sbs, _sbs, _sbs), _sblab, sink=0.3):
            _sw_screen_bushes += 1
    _sw_screen_willows = 0
    for _svx, _svy, _svrot, _svs, _svlab in (
            (-8.3, -1862.6, 0.7, 3.4, "Screen_Willow1"),
            (-10.3, -1857.1, 1.9, 3.6, "Screen_Willow2"),
            (-11.5, -1851.3, 2.6, 3.8, "Screen_Willow3"),
            (-11.9, -1845.5, 1.2, 3.5, "Screen_Willow4")):
        if _sw_tree("willow_1", _svx, _svy, _svrot, (_svs, _svs, _svs), _svlab):
            _sw_screen_willows += 1

    # --- AF-020 screen extension (r18: water leak left of screen,
    # az<240): python-picked from pano (30.1,-1845.5) vs ElevationSampler
    # + all OSM road centrelines: 4 bush_2 az228/232/235/239 r48-52,
    # sampler -26.8..-28.2 (all >=-30.8), McLean >=9.1m (az226 omitted:
    # best spot 7.4m from McLean centreline at r52), >=3.5m from existing
    # screen centres; +1 willow_1 az234 r45 (-6.3,-1872.0) sampler -26.85,
    # McLean 11.4m. Bushes sunk 0.3 like the AF-011 screen row. ---
    _sw_ext_bushes = 0
    for _ebx, _eby, _ebs, _eblab in (
            (-8.5, -1880.3, 2.4, "ScreenExt_Bush1"),
            (-9.3, -1876.3, 2.7, "ScreenExt_Bush2"),
            (-11.7, -1874.7, 2.2, "ScreenExt_Bush3"),
            (-11.0, -1870.2, 2.6, "ScreenExt_Bush4"),
            # Front row (iteration: rear row tops sat below the water
            # sightline at az~231): az232/236/240 r40-42, sampler
            # -26.2..-26.9 (higher/drier), McLean >=9.0m, sunk 0.3.
            (-3.0, -1871.4, 2.6, "ScreenExtF_Bush1"),
            (-4.7, -1869.0, 2.8, "ScreenExtF_Bush2"),
            (-4.5, -1865.5, 2.4, "ScreenExtF_Bush3")):
        if _sw_tree("bush_2", _ebx, _eby, 0.4 + 0.5 * (_sw_ext_bushes % 5),
                    (_ebs, _ebs, _ebs), _eblab, sink=0.3):
            _sw_ext_bushes += 1
    # +2 willows (iteration: trunk-zone leak at az~231 persisted past
    # the bush rows; willow canopy droops to ground like the centre
    # screen): az230 r44 (-3.6,-1873.8) sampler -26.15 road 8.2m,
    # az238 r44 (-7.2,-1868.8) sampler -27.26 road 13.9m, scale 3.4.
    _sw_ext_willows = 0
    for _ewx, _ewy, _ewrot, _ewlab in (
            (-6.3, -1872.0, 1.4, "ScreenExt_Willow1"),
            (-3.6, -1873.8, 0.8, "ScreenExt_Willow2"),
            (-7.2, -1868.8, 2.1, "ScreenExt_Willow3")):
        if _sw_tree("willow_1", _ewx, _ewy, _ewrot, (3.4, 3.4, 3.4), _ewlab):
            _sw_ext_willows += 1

    # --- AF-020 round2 second screen row (behind the first screen:
    # under-canopy water gaps): 10 bush_2 scale 3.0-3.4 sunk 0.2,
    # python-picked from pano (30.1,-1845.5) at az232-272 step ~4deg
    # (az268 omitted: no spot at r50-58 is dry AND >=2.5m from existing
    # centres), r50-58, sampler >=-30.8 all (range -28.25..-30.76),
    # roads >=15.1 m (McLean/US-72 centrelines), >=2.5 m from existing
    # SWWestTerr centres, 3.5-7.2 m apart. ---
    _sw_screen2 = 0
    for _s2x, _s2y, _s2s, _s2lab in (
            (-15.6, -1881.2, 3.0, "Screen2_Bush1"),   # az232 r58.0
            (-16.3, -1876.8, 3.4, "Screen2_Bush2"),   # az236 r56.0
            (-14.5, -1871.2, 3.0, "Screen2_Bush3"),   # az240 r51.5
            (-14.8, -1867.4, 3.4, "Screen2_Bush4"),   # az244 r50.0
            (-16.3, -1864.2, 3.0, "Screen2_Bush5"),   # az248 r50.0
            (-18.4, -1861.3, 3.4, "Screen2_Bush6"),   # az252 r51.0
            (-19.4, -1857.8, 3.0, "Screen2_Bush7"),   # az256 r51.0
            (-20.6, -1854.4, 3.4, "Screen2_Bush8"),   # az260 r51.5
            (-21.1, -1850.9, 3.0, "Screen2_Bush9"),   # az264 r51.5
            (-21.9, -1843.7, 3.4, "Screen2_Bush10")):  # az272 r52.0
        if _sw_tree("bush_2", _s2x, _s2y, 0.4 + 0.5 * (_sw_screen2 % 5),
                    (_s2s, _s2s, _s2s), _s2lab, sink=0.2):
            _sw_screen2 += 1

    # --- AF-027 SW screen extension (r19: water leak left of screen +
    # under-canopy ground-line gaps): python picks from pano
    # (30.1,-1845.5) vs ElevationSampler (all >=-30.8) + ALL OSM road
    # centrelines (roads >=9.0 m) + existing SWWestTerr centres
    # (>=2.0 m south row / >=1.5 m knit). South segment az222-243:
    # az218-222 at r42-54 is the McLean centreline itself (road dist
    # 0.4-4.1 m, ray follows the road) so first feasible west-of-road
    # spots are az223.5 r64 / az226.5 r56. 8 bush_2 scale 2.4-3.0 sunk
    # 0.3. Knit row az232-267 r38-44: 8 bush_2 scale 3.0-3.4 sunk 0.5
    # closing ground-line gaps in front of the AF-011 screen row.
    # Sampler z: south -29.16..-26.47, knit -28.30..-25.93. ---
    _sw_south27 = 0
    for _t7x, _t7y, _t7s, _t7lab in (
            (-14.0, -1891.9, 2.4, "ScreenSouth_Bush1"),   # az223.5 r64 z-27.93 road9.1
            (-10.5, -1884.0, 2.7, "ScreenSouth_Bush2"),   # az226.5 r56 z-27.25 road9.3
            (-7.2, -1877.3, 3.0, "ScreenSouth_Bush3"),    # az229.5 r49 z-26.67 road9.2
            (-5.4, -1874.8, 2.5, "ScreenSouth_Bush4"),    # az230.5 r46 z-26.47 road9.1
            (-8.5, -1874.1, 2.8, "ScreenSouth_Bush5"),    # az233.5 r48 z-27.18 road12.1
            (-12.1, -1872.4, 2.4, "ScreenSouth_Bush6"),   # az237.5 r50 z-28.08 road16.0
            (-11.2, -1867.9, 2.9, "ScreenSouth_Bush7"),   # az241.5 r47 z-28.21 road17.8
            (-16.0, -1869.5, 2.6, "ScreenSouth_Bush8")):  # az242.5 r52 z-29.16 road20.9
        if _sw_tree("bush_2", _t7x, _t7y, 0.4 + 0.5 * (_sw_south27 % 5),
                    (_t7s, _t7s, _t7s), _t7lab, sink=0.3):
            _sw_south27 += 1
    _sw_knit27 = 0
    for _k7x, _k7y, _k7s, _k7lab in (
            (-4.6, -1872.6, 3.0, "ScreenKnit_Bush1"),   # az232 r44 z-26.43 road9.6
            (-0.8, -1867.6, 3.3, "ScreenKnit_Bush2"),   # az234.5 r38 z-25.93 road9.3
            (-2.8, -1864.5, 3.4, "ScreenKnit_Bush3"),   # az240 r38 z-26.57 road12.6
            (-4.5, -1861.3, 3.1, "ScreenKnit_Bush4"),   # az245.5 r38 z-27.16 road15.8
            (-7.5, -1859.2, 3.2, "ScreenKnit_Bush5"),   # az250 r40 z-27.90 road20.6
            (-7.1, -1853.4, 3.0, "ScreenKnit_Bush6"),   # az258 r38 z-27.57 road22.3
            (-10.7, -1849.4, 3.4, "ScreenKnit_Bush7"),  # az264.5 r41 z-28.30 road23.8
            (-7.8, -1847.8, 3.2, "ScreenKnit_Bush8")):  # az266.5 r38 z-27.54 road20.9
        if _sw_tree("bush_2", _k7x, _k7y, 0.4 + 0.5 * (_sw_knit27 % 5),
                    (_k7s, _k7s, _k7s), _k7lab, sink=0.5):
            _sw_knit27 += 1

    # --- South dirt spur: informal track east of McLean's first leg,
    # computed at build time from the McLean junction way (7781266:
    # (25.6,-1844.5)->(0.6,-1882.2)->(-6.2,-1896.9)) offset 16 m ESE
    # (perpendicular, +x side), sampled at cumulative 10-46 m (~36 m,
    # mouth just south of the US-72 south carriageway). Thin pale-dirt
    # boxes following the terrain at sampler+0.03, 2.2 m wide.
    _sw_spur_segs = 0
    _mc_pts = []
    for _r in osm["roads"]:
        if "mclean" in (_r.get("name") or "").lower():
            _cand = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _r["coords"]]
            if _cand and math.hypot(_cand[0][0] - 25.6, _cand[0][1] + 1844.5) < 5.0:
                _mc_pts = _cand
                break
    if len(_mc_pts) >= 2:
        _cum = [0.0]
        for _a, _b in zip(_mc_pts, _mc_pts[1:]):
            _cum.append(_cum[-1] + math.hypot(_b[0] - _a[0], _b[1] - _a[1]))

        def _sw_at(_d):
            for _i in range(len(_cum) - 1):
                if _cum[_i] <= _d <= _cum[_i + 1]:
                    _t = (_d - _cum[_i]) / ((_cum[_i + 1] - _cum[_i]) or 1.0)
                    _dx, _dy = _mc_pts[_i + 1][0] - _mc_pts[_i][0], _mc_pts[_i + 1][1] - _mc_pts[_i][1]
                    _ln = math.hypot(_dx, _dy) or 1.0
                    _px, _py = -_dy / _ln, _dx / _ln
                    if _px < 0:
                        _px, _py = -_px, -_py
                    return (_mc_pts[_i][0] + _dx * _t + _px * 16.0,
                            _mc_pts[_i][1] + _dy * _t + _py * 16.0)
            return _mc_pts[-1]

        _spur = [_sw_at(_d) for _d in (10.0, 22.0, 34.0, 46.0)]
        for _a, _b in zip(_spur, _spur[1:]):
            _mx, _my = (_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2
            _seg = math.hypot(_b[0] - _a[0], _b[1] - _a[1])
            _sw_box(_mx, _my, sampler.sample(_mx, _my) + 0.03, _seg + 0.4, 2.2, 0.05,
                    math.atan2(_b[1] - _a[1], _b[0] - _a[0]),
                    "trim_roads", "sidewalk_concrete", M_SW_DIRT)
            _sw_spur_segs += 1

    # --- Valley forest + understory walls (boss loop; bl_swwest_yaw270
    # still showed the white lake plane through/below bank canopies:
    # valley floor sampler -35.9 is below water_z -32.1 for x -50..-290,
    # and oak canopies start ~10 m over near-bank ground, leaving the
    # trunk zone transparent. Python-verified: valley rows roads >=16 m,
    # understory rows y<=-1825 roads >=12 m (US-72 corridor north kept
    # clear). AF-005: understory spheres -> bush prototypes at the same
    # x,y, z base max(sampler,-31.5) (see _sw_under_bush); kudzu spheres
    # above stay (underbrush read, r<=2.0 banks + hedge row). ---
    _sw_valley = 0
    for _vx, _vy in ((-80.0, -1900.0), (-80.0, -1860.0), (-80.0, -1820.0),
                     (-160.0, -1920.0), (-160.0, -1860.0), (-160.0, -1800.0),
                     (-240.0, -1900.0), (-240.0, -1845.0), (-240.0, -1800.0)):
        _sw_tree("gothic_oak", _vx, _vy, 0.6 + 0.4 * (_sw_valley % 5),
                 (3.4, 3.4, 3.67), f"Valley_Oak{_sw_valley + 1}")
        _sw_valley += 1
    _sw_under = 0
    _sw_under_bushes = 0
    _sw_under_removed = 0

    def _sw_under_bush(_ux, _uy):
        # AF-005: understory spheres -> bush_1/bush_2 linked duplicates
        # (_sw_tree pattern; silently skips if the template is missing,
        # counted honestly via _sw_under_bushes). Same x,y as the spheres;
        # z keeps the max(sampler,-31.5) bank clamp (bush origin at ground).
        # AF-011: lakebed jobs deleted -- the clamp floated valley-row
        # bushes (x<=-70, sampler~-35) at the waterline as domes in water.
        # Jobs with sampler < -31.8 are skipped (counted in
        # _sw_under_removed); valley/farbank TREES stay. Near-bank jobs
        # (sampler >= -31.5) are unaffected.
        nonlocal _sw_under, _sw_under_bushes, _sw_under_removed
        _idx = _sw_under
        _sw_under += 1
        _us = sampler.sample(_ux, _uy)
        if _us < -31.8:
            _sw_under_removed += 1
            return
        _proto = "bush_2" if _idx % 2 else "bush_1"
        _ws = (2.0, 2.4, 2.8, 2.2, 2.6)[_idx % 5]
        _tmpl = bpy.data.objects.get(_proto)
        if _tmpl is None or _tmpl.type != "MESH":
            return
        _dup = _tmpl.copy()
        _dup.name = f"SWWestTerr_UnderstoryBush{_idx + 1}"
        col.objects.link(_dup)
        _dup.hide_render = False
        _dup.hide_viewport = False
        _dup.location = (_ux, _uy, max(_us, -31.5) - 0.1)
        _dup.rotation_euler = (0.0, 0.0, 0.5 + 0.6 * (_idx % 5))
        _dup.scale = (_ws, _ws, _ws)
        _sw_under_bushes += 1

    for _ux in (-35.0, -70.0):
        for _uy in range(-1960, -1824, 15):
            _sw_under_bush(_ux, float(_uy))
    for _vx2 in (-80.0, -160.0, -240.0):
        for _uy2 in range(-1940, -1759, 24):
            _sw_under_bush(_vx2, float(_uy2))
    # Far-bank row x=-300 (python: roads >=57 m, sampler -35.9..-32.3) -
    # round-3 centre-right horizon still showed a white water sliver at
    # pitch ~-2 deg past the x=-240 row; far-bank trees+understory close it.
    _sw_far = 0
    for _fy3 in range(-1920, -1759, 40):
        _sw_tree("gothic_oak", -300.0, float(_fy3), 0.9 + 0.5 * _sw_far,
                 (3.6, 3.6, 3.89), f"Farbank_Oak{_sw_far + 1}")
        _sw_far += 1
    for _fy4 in range(-1920, -1759, 20):
        _sw_under_bush(-300.0, float(_fy4))

    mesh_buffer_to_object("SWWestTerr_Details", detail, materials, col)
    return {"trees": _sw_trees[0], "nw_oaks": 5, "ne_pines": 2, "se_trees": 3,
            "sw_oaks": 12, "kudzu_spheres": 22, "waterband_oaks": 6,
            "waterband_kudzu": 12, "hedge_kudzu": 6, "hedge_oaks": 8,
            "edge_oaks": 4, "bank_willows": 2, "waterline_bushes": 3,
            "screen_bushes": _sw_screen_bushes,
            "screen_willows": _sw_screen_willows,
            "screen_ext_bushes": _sw_ext_bushes,
            "screen_ext_willows": _sw_ext_willows,
            "screen2_bushes": _sw_screen2,
            "screen_south_bushes": _sw_south27,
            "screen_knit_bushes": _sw_knit27,
            "valley_oaks": _sw_valley, "farbank_oaks": _sw_far,
            "understory_bushes": _sw_under_bushes,
            "understory_removed": _sw_under_removed,
            "spur_segments": _sw_spur_segs}


# --- Lee St x US-72 west terminus / McLean Dr props (Phase 1: additive) ---

def build_stage_swwest_props(project_root: Path) -> dict[str, int]:
    """Lee x US-72W / McLean dressing (SV pano legacy (30,-1845.5),
    sv_swwest_yaw*; yaw0=north): JWSP entrance sign SE grass triangle,
    US-72 shield SW corner, McLean stop sign, NE house (SV-only, no OSM
    footprint: nearest OSM bldg 647449263 is 145 m SE; Tier1 renders
    nothing at ~(60,-1820)), mailbox + trash can at NE drive mouth,
    north-side US-72 utility poles west ext. Buildings/props only — no
    roads/markings/driveways (Roads), no vegetation/terrain (Terrain).
    Idempotent via SWWestProps_. _box cz = BASE z (RoseAdams pattern)."""
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _sw_stone = _make_solid_material("Mat_SWWest_Stone", (0.46, 0.45, 0.42, 1.0), 0.9)
    _sw_green = _make_solid_material("Mat_SWWest_HouseGreen", (0.55, 0.66, 0.50, 1.0), 0.8)
    _sw_brown = _make_solid_material("Mat_SWWest_RoofBrown", (0.36, 0.23, 0.14, 1.0), 0.85)
    _sw_dark = _make_solid_material("Mat_SWWest_Dark", (0.16, 0.16, 0.17, 1.0), 0.6)
    _sw_white = _make_solid_material("Mat_SWWest_White", (0.90, 0.90, 0.88, 1.0), 0.6)
    M_SW_STONE = len(materials); materials.append(_sw_stone)
    M_SW_GREEN = len(materials); materials.append(_sw_green)
    M_SW_BROWN = len(materials); materials.append(_sw_brown)
    M_SW_DARK = len(materials); materials.append(_sw_dark)
    M_SW_WHITE = len(materials); materials.append(_sw_white)
    _sw_jwsp_idx = None
    _jwsp_sp = project_root / "assets" / "textures" / "signs" / "jwsp_sign.png"
    if _jwsp_sp.exists():
        _sw_jwsp_idx = len(materials)
        materials.append(_make_image_material("Mat_Sign_jwsp_sign", _jwsp_sp, 0.55))
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("SWWestProps_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()
    _sw_n = [0]

    def _sw_box(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)
        _sw_n[0] += 1

    def _textured_box(buf, ccx, ccy, ccz, sx_, sy_, sz_, front, mat_idx):
        # Copied from RoseAdams stage (front-face UVs only; other faces
        # sample texture pixel (0,0) = border colour).
        hx, hy, hz = sx_ / 2, sy_ / 2, sz_ / 2
        base = len(buf.verts)
        for (dx, dy, dz) in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz),
                             (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz),
                             (hx, hy, hz), (-hx, hy, hz)):
            buf.verts.append((ccx + dx, ccy + dy, ccz + dz))
        fronts = {"+y": (2, 3, 7, 6), "-y": (0, 1, 5, 4),
                  "+x": (1, 2, 6, 5), "-x": (3, 0, 4, 7)}
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6),
                  (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
            uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] \
                if fronts.get(front) == f else [(0.0, 0.0)] * 4
            buf.faces.append(tuple(base + v for v in f))
            buf.uvs.append(uv)
            buf.mat_indices.append(mat_idx)

    def _way_pts(wid):
        for r in osm["roads"]:
            if int(r.get("id", -1)) == wid:
                return [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        return []

    # Junction vertex J shared by McLean 7781266 / Lee 7785033 / US-72W
    # 1540106919 (+ 1543251863 & 52254506 dual carriageways east arm).
    _mclean = _way_pts(7781266)
    _us72w = _way_pts(1540106919)
    _jx, _jy = _mclean[0] if _mclean else (25.6, -1844.5)
    _eang = math.atan2(_us72w[-1][1] - _jy, _us72w[-1][0] - _jx) if len(_us72w) >= 2 \
        else math.atan2(-51.8, 76.9)
    _edir = (math.cos(_eang), math.sin(_eang))          # US-72 east arm (ESE)
    _sperp = (_edir[1], -_edir[0])                       # south of eastward dir
    _nperp = (-_edir[1], _edir[0])                       # north

    def _at_x(pts, xt):
        for a, b in zip(pts, pts[1:]):
            if min(a[0], b[0]) <= xt <= max(a[0], b[0]) and abs(b[0] - a[0]) > 1e-6:
                t = (xt - a[0]) / (b[0] - a[0])
                return (xt, a[1] + (b[1] - a[1]) * t, math.atan2(b[1] - a[1], b[0] - a[0]))
        return None

    def _at_y(pts, yt):
        for a, b in zip(pts, pts[1:]):
            if min(a[1], b[1]) <= yt <= max(a[1], b[1]) and abs(b[1] - a[1]) > 1e-6:
                t = (yt - a[1]) / (b[1] - a[1])
                return (a[0] + (b[0] - a[0]) * t, yt, math.atan2(b[1] - a[1], b[0] - a[0]))
        return None

    _sw_house = _sw_jwsp = _sw_shield = _sw_stop = _sw_mail = 0
    _sw_poles = 0

    # --- JWSP sign: twin posts + stone base + dark board, SE grass triangle.
    # Front faces WNW (normal = -_edir, rot=_eang on local -x front): east-
    # bound drivers approaching from the west read it; pano NE of sign sees
    # front-right (SV yaw180 front-left-of-frame ✓). BOARD 6.0x1.8 m. ---
    _scx = _jx + _edir[0] * 42.0 + _sperp[0] * 15.0
    _scy = _jy + _edir[1] * 42.0 + _sperp[1] * 15.0
    _sgz = sampler.sample(_scx, _scy) - 0.15
    _wax, _way = -math.sin(_eang), math.cos(_eang)      # board width axis
    for _so in (-2.2, 2.2):
        _sw_box(_scx + _wax * _so, _scy + _way * _so, _sgz, 0.16, 0.16, 2.6,
                _eang, "trim_roads", "asphalt_plain", M_SW_DARK)
    _sw_box(_scx, _scy, _sgz, 0.7, 5.4, 0.85, _eang,
            "trim_roads", "curb_concrete", M_SW_STONE)  # stone base
    if _sw_jwsp_idx is not None:
        _tmp = MeshBuffer()
        _textured_box(_tmp, 0.0, 0.0, 0.0, 0.18, 6.0, 1.8, "-x", _sw_jwsp_idx)
        _append_transformed(detail, _tmp, (_scx, _scy, _sgz + 1.75), _eang)
        _sw_n[0] += 1
    else:
        _sw_box(_scx, _scy, _sgz + 0.85, 0.18, 6.0, 1.8, _eang,
                "trim_roads", "asphalt_plain", M_SW_DARK)
    _sw_jwsp = _sw_n[0]

    # --- US-72 shield: SW corner of McLean mouth (McLean centreline at
    # y=-1862, 9 m west), trim_signs tile on all faces (hero pattern),
    # board rotated to US-72W junction segment (-10.5,-1821)->J angle. ---
    _shp = _at_y(_mclean, -1862.0) if _mclean else None
    _shx, _shy = (_shp[0] - 9.0, _shp[1]) if _shp else (-5.0, -1865.0)
    _shang = _eang
    if len(_us72w) >= 4:
        _a, _b = _us72w[-3], _us72w[-2]
        _shang = math.atan2(_b[1] - _a[1], _b[0] - _a[0])
    _shgz = sampler.sample(_shx, _shy) - 0.1
    _sw_box(_shx, _shy, _shgz, 0.08, 0.08, 3.1, 0.0,
            "trim_arch", "concrete_wall", 1)
    _sw_box(_shx, _shy, _shgz + 2.52, 0.06, 1.15, 1.15, _shang,
            "trim_signs", "us72_shield", 2)
    _sw_shield = _sw_n[0] - _sw_jwsp

    # --- Stop sign at McLean mouth: 14 m south of J along McLean + 4.5 m
    # east (right shoulder for NB approach). Front faces SOUTH (grey back
    # north to US-72/pano, SV yaw180/225 ✓). Octagon cylinder Rx90 pattern
    # (downtown stage): local +z cap faces -y after rotation. ---
    if len(_mclean) >= 2:
        _mdx, _mdy = _mclean[1][0] - _jx, _mclean[1][1] - _jy
        _mln = math.hypot(_mdx, _mdy) or 1.0
        _mdx, _mdy = _mdx / _mln, _mdy / _mln
    else:
        _mdx, _mdy = -0.553, -0.834
    _epx, _epy = -_mdy, _mdx                             # east of NB travel
    _stx = _jx + _mdx * 14.0 + _epx * 4.5
    _sty = _jy + _mdy * 14.0 + _epy * 4.5
    _stgz = sampler.sample(_stx, _sty) - 0.1
    _sw_box(_stx, _sty, _stgz, 0.09, 0.09, 2.7, 0.0,
            "trim_roads", "asphalt_plain", M_SW_DARK)
    _stop_grey = _make_solid_material("Mat_SWWest_StopBack", (0.45, 0.46, 0.48, 1.0), 0.6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42, depth=0.07,
                                        location=(_stx, _sty, _stgz + 2.35))
    _sto = bpy.context.active_object
    _sto.name = "SWWestProps_StopSign"
    _sto.rotation_euler = (math.pi / 2, 0.0, 0.0)
    _sto.data.materials.append(_stop_grey)
    _stop_sp = project_root / "assets" / "textures" / "signs" / "stop_sign.png"
    if _stop_sp.exists():
        _sto.data.materials.append(_make_image_material("Mat_Sign_stop_sign", _stop_sp, 0.55))
        for _spoly in _sto.data.polygons:
            if _spoly.normal.z > 0.9:  # local +z cap faces -y (south) after Rx90
                _spoly.material_index = 1
    for _c in list(_sto.users_collection):
        _c.objects.unlink(_sto)
    col.objects.link(_sto)
    _sw_stop = 2

    # --- NE house (SV-derived; NO OSM footprint — verified: nearest OSM
    # bldg 647449263 centroid 145 m SE, Tier1 absent here so full house is
    # built, not an overlay). 1-storey pale-green, 12x9 m, brown gable,
    # stone skirt S+E, porch (deck/3 cols/roof slab/railing) south face.
    # Centre (60,-1820): 14 m east of Lee 7785033 centreline, knoll lot
    # between Lee arm and US-72 east arm (SV yaw0/45 tree-occluded from
    # pano — boss to confirm exact siting at render slot). ---
    _hcx, _hcy, _hsx, _hsy = 60.0, -1820.0, 12.0, 9.0
    _hgz = _footprint_base_z(sampler, _hcx, _hcy, _hsx, _hsy, 0.0)
    _hw_h = 3.2
    _n0 = _sw_n[0]
    _sw_box(_hcx, _hcy, _hgz, _hsx, _hsy, _hw_h, 0.0,
            "trim_arch", "siding_white", M_SW_GREEN)
    _roof = MeshBuffer()
    _add_gable_roof(_roof, 0.0, 0.0, 0.0, _hsx + 0.5, _hsy + 0.5, 2.2,
                    "trim_arch", "roof_shingle", M_SW_BROWN,
                    gable_mat_idx=M_SW_GREEN, gable_tile_id="siding_white")
    _append_transformed(detail, _roof, (_hcx, _hcy, _hgz + _hw_h), 0.0)
    _sw_n[0] += 1
    _sw_box(_hcx, _hcy - _hsy / 2 - 0.08, _hgz - 0.05, _hsx + 0.3, 0.35, 0.95, 0.0,
            "trim_arch", "concrete_wall", M_SW_STONE)   # south stone skirt
    _sw_box(_hcx + _hsx / 2 + 0.08, _hcy, _hgz - 0.05, 0.35, _hsy + 0.3, 0.95, 0.0,
            "trim_arch", "concrete_wall", M_SW_STONE)   # east stone skirt
    for _wxo in (-3.6, 3.6):                            # south windows
        _sw_box(_hcx + _wxo, _hcy - _hsy / 2 - 0.03, _hgz + 1.1, 1.1, 0.1, 1.2, 0.0,
                "trim_arch", "window_residential", 1)
    _sw_box(_hcx + _hsx / 2 + 0.03, _hcy, _hgz + 1.1, 0.1, 1.1, 1.2, 0.0,
            "trim_arch", "window_residential", 1)      # east window
    # Porch, south face: deck, front columns, roof slab, railing.
    _praw = _hcy - _hsy / 2 - 1.15
    _sw_box(_hcx, _praw, _hgz + 0.17, 8.4, 2.3, 0.18, 0.0,
            "trim_arch", "wood_deck", 1)
    for _co in (-3.9, 0.0, 3.9):
        _sw_box(_hcx + _co, _praw - 1.0, _hgz + 0.35, 0.14, 0.14, 2.3, 0.0,
                "trim_arch", "siding_white", M_SW_WHITE)
    _sw_box(_hcx, _praw, _hgz + 2.62, 8.8, 2.8, 0.14, 0.0,
            "trim_arch", "roof_shingle", M_SW_BROWN)
    _sw_box(_hcx, _praw - 1.12, _hgz + 1.12, 8.3, 0.08, 0.1, 0.0,
            "trim_arch", "siding_white", M_SW_WHITE)   # front top rail
    for _bo in range(9):
        _sw_box(_hcx - 3.8 + _bo * 0.95, _praw - 1.12, _hgz + 0.35, 0.06, 0.06, 0.8, 0.0,
                "trim_arch", "siding_white", M_SW_WHITE)
    for _so2 in (-4.15, 4.15):                          # side top rails
        _sw_box(_hcx + _so2, _praw, _hgz + 1.12, 0.08, 2.3, 0.1, 0.0,
                "trim_arch", "siding_white", M_SW_WHITE)
    _sw_house = _sw_n[0] - _n0

    # --- Mailbox + trash can at NE drive mouth (Roads agent owns drive
    # strip): US-72 east-arm centreline at x=48, 10 m north (verge), box
    # rotated to road; trash can 1.3 m east along road from mailbox. ---
    _mbp = _at_x(_us72w, 48.0) if _us72w else None
    if _mbp:
        _mbx, _mby = _mbp[0] + _nperp[0] * 10.0, _mbp[1] + _nperp[1] * 10.0
    else:
        _mbx, _mby = 52.0, -1848.0
    _mbgz = sampler.sample(_mbx, _mby) - 0.1
    _n1 = _sw_n[0]
    _sw_box(_mbx, _mby, _mbgz, 0.09, 0.09, 1.05, 0.0,
            "trim_roads", "asphalt_plain", M_SW_DARK)
    _sw_box(_mbx, _mby, _mbgz + 1.05, 0.55, 0.28, 0.28, _eang,
            "trim_roads", "asphalt_plain", M_SW_DARK)
    _sw_box(_mbx + _edir[0] * 0.3, _mby + _edir[1] * 0.3, _mbgz + 1.15, 0.05, 0.2, 0.18, 0.0,
            "trim_roads", "asphalt_plain", M_SW_WHITE)
    _tcx, _tcy = _mbx + _edir[0] * 1.3, _mby + _edir[1] * 1.3
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.30, depth=0.85,
                                        location=(_tcx, _tcy, sampler.sample(_tcx, _tcy) + 0.35))
    _tcan = bpy.context.active_object
    _tcan.name = "SWWestProps_TrashCan"
    _tcan.data.materials.append(_sw_dark)
    for _c in list(_tcan.users_collection):
        _c.objects.unlink(_tcan)
    col.objects.link(_tcan)
    _sw_mail = _sw_n[0] - _n1 + 1

    # --- North-side US-72 utility poles, west extension (hero line in
    # build_stage_us72_hero is SOUTH side only). Northern carriageway =
    # 1543251863 (west of J) + 52254506 (east of J), each reversed to
    # west->east; poles at x=300/200/100/0 offset 11 m north. Crossarms
    # only (hero pattern); wires intentionally skipped (note). ---
    _north = []
    for _wid in (1543251863, 52254506):
        _wp = _way_pts(_wid)
        if _wp:
            _wp = list(reversed(_wp))
            for _p in _wp:
                if not _north or math.hypot(_p[0] - _north[-1][0], _p[1] - _north[-1][1]) > 3.0:
                    _north.append(_p)
    for _tx2 in (300.0, 200.0, 100.0, 0.0):
        _pp = _at_x(_north, _tx2) if _north else None
        if _pp is None:
            continue
        _px3, _py3, _pang = _pp
        _pnx, _pny = -math.sin(_pang), math.cos(_pang)  # north of eastward dir
        _ox3, _oy3 = _px3 + _pnx * 11.0, _py3 + _pny * 11.0
        if math.hypot(_ox3 - _hcx, _oy3 - _hcy) < max(_hsx, _hsy) / 2 + 3.0:
            continue
        _pgz3 = sampler.sample(_ox3, _oy3) - 0.2
        _sw_box(_ox3, _oy3, _pgz3, 0.36, 0.36, 9.5, _pang,
                "trim_arch", "wood_deck", 1)
        _sw_box(_ox3, _oy3, _pgz3 + 8.9, 2.4, 0.13, 0.15, _pang + math.pi / 2,
                "trim_arch", "wood_deck", 1)
        _sw_box(_ox3, _oy3, _pgz3 + 8.1, 1.6, 0.12, 0.13, _pang + math.pi / 2,
                "trim_arch", "wood_deck", 1)
        _sw_poles += 1

    mesh_buffer_to_object("SWWestProps_Details", detail, materials, col)
    return {"swwest_parts": _sw_n[0], "swwest_jwsp_parts": _sw_jwsp,
            "swwest_shield_parts": _sw_shield, "swwest_stop_parts": _sw_stop,
            "swwest_house_parts": _sw_house, "swwest_mailbox_parts": _sw_mail,
            "swwest_poles": _sw_poles, "ne_house_osm_id": 0}


# --- Lauderdale Co. 55 x Co. 559 NE-corner terrain+vegetation (Phase 1) ---

def build_stage_necorr_terrain(project_root: Path) -> dict[str, int]:
    """Co.55 x Co.559 junction terrain+vegetation (SV pano legacy
    (1945.9,302.4), sv_necorr_yaw*): dense north treeline, east treeline
    behind the white house, NE lawn specimen shrubs, west field far-edge
    trees (field itself stays open), hedge row at the E white house.
    Terrain/vegetation only - no roads/markings, buildings, props, poles
    or signs (other stages own those); no fences anywhere per recon.

    Placement verified vs OSM (latlon_to_meters, origin from OSM data):
    Co.559 way 7778696 runs north at x~1947 from J(1949,305) and Co.55 way
    7779002 runs south then west at y~333-345, so the brief's x1850-2050
    north row is split either side of Co.559 and kept clear of the NW
    ranch footprint 649587211 (centroid (1910,378)). Every tree/shrub
    centre is >21 m from the Co.55/Co.559 centrelines (min 21.1 m),
    >27 m from the nearest building centroid (min 27.8 m) and >18 m from
    the nearest building footprint edge (min 18.2 m); tree centres are
    >=20 m apart. Hedge spheres sit 2.1-2.7 m west of the white house
    (OSM 649587209) west wall x=1976.8, 24.9 m from Co.55 and 11.4-13.5 m
    from its centroid - frontage placement by design, Buildings agent
    owns the house itself. Idempotent via NECorrTerr_.

    Round-15 (sv_necorr_yaw270/180): WEST wall 9 (x1835-1878,
    y236-363, zigzag two-depth row; wall-free gap y260-315 with 2
    scale-2.4 specimens at (1845,278)/(1848,298); road gap at the
    Co.55 west arm y~335) - min 10.3 m to road centrelines, min
    29.8 m to any building footprint edge (52.4 m to ranch 649587211,
    61.9 m at the nearest northern tree), min 18.4 m to existing
    trees, no new pair <16 m. SOUTH tunnel 8 alternating both sides
    of Co.55 way 7779002 (centreline pts (1948.3,85.5),
    (1950.0,182.3), (1949.9,292.4) via latlon_to_meters; offsets
    13-17 m W14/E14/W17/E13/W14/E16/W13/E15, stations y288->130 =
    ~175 m south of the junction; gaps at houses 649587209/208 east
    and 649587139 west) - min 13.1 m to a footprint edge. EAST
    backdrop +4 behind the white house (existing E trees stay) -
    min 19.8 m to existing trees, min 53.5 m to a footprint edge.
    """
    cols = ensure_collections()
    _foliage = bpy.data.materials.get("Mat_Foliage_Canopy") or _make_solid_material(
        "Mat_Foliage_Canopy", (0.11, 0.24, 0.10, 1.0), 0.92)
    _rusty = _make_solid_material("Mat_NECorr_RustyShrub", (0.32, 0.23, 0.11, 1.0), 0.95)
    _, _, sampler = _load_project_data(project_root)
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("NECorrTerr_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    _n_trees = [0]
    _n_spheres = [0]
    # AF-026: pine/cypress ban <250 m from NE pano (1945.9,302.4), except
    # the 2 far-north y445 cypress kept below. Explicit sites hand-assigned
    # rot[0..6]; dynamic helpers continue this rotation (same scales).
    _af026_rot = ("gothic_oak", "common_2", "birch_1", "common_3")
    _af026_n = [7]

    def _ne_tree(proto_name, tx, ty, rot_z, tscale, label):
        # Downtown linked-duplicate pattern: copies inherit the hidden
        # template flags, restored explicitly below.
        if proto_name in ("pine_2", "dark_cypress") and _near_pano(tx, ty, 60.0):
            proto_name = "gothic_oak"  # R31 #3: missed source (see _ra_tree)
        proto = bpy.data.objects.get(proto_name)
        if proto is None or proto.type != "MESH":
            return
        dup = proto.copy()
        dup.name = f"NECorrTerr_{label}"
        col.objects.link(dup)
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        # R21 scale-down: trees x0.62 (literal tables 2.2-4.2 -> 1.36-2.60);
        # bush_2 hedge connectors keep scale.
        _nek = 1.0 if proto_name.startswith("bush") else 0.62
        dup.scale = (tscale[0] * _nek, tscale[1] * _nek, tscale[2] * _nek)
        _n_trees[0] += 1

    def _ne_sphere(sx, sy, radius, mat, sscale, z_off, label):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=radius,
                                             location=(sx, sy, sampler.sample(sx, sy) + z_off))
        sobj = bpy.context.active_object
        sobj.name = f"NECorrTerr_{label}"
        sobj.scale = sscale
        sobj.data.materials.append(mat)
        for _c in list(sobj.users_collection):
            _c.objects.unlink(sobj)
        col.objects.link(sobj)
        sobj.hide_render = False
        sobj.hide_viewport = False
        _n_spheres[0] += 1

    def _ne_bush(proto_name, bx, by, rot_z, bscale, label, sink=0.1):
        # AF-013 r17 base-bush row: _tlm_bush pattern (linked duplicate,
        # returns False on a missing template so callers count honestly).
        proto = bpy.data.objects.get(proto_name)
        if proto is None or proto.type != "MESH":
            return False
        dup = proto.copy()
        dup.name = f"NECorrTerr_{label}"
        col.objects.link(dup)
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = (bx, by, sampler.sample(bx, by) - sink)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = bscale
        return True

    # --- North treeline densify: 5 oaks in a row 25-45 m north of the
    # junction's west arm / either side of Co.559 (the centreline itself
    # at x~1947 is kept clear); NW pair stays west/south of the ranch
    # footprint 649587211, NE trio east of Co.559. Scales 2.4-3.0. ---
    for _tx, _ty, _rot, _ws in ((1860.0, 360.0, 0.7, 2.4), (1895.0, 355.0, 2.1, 2.7),
                                (1985.0, 360.0, 1.4, 2.5), (2020.0, 375.0, 2.8, 3.0),
                                (2060.0, 360.0, 0.4, 2.6)):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08),
                 f"N_Oak{_n_trees[0] + 1}")

    # --- East treeline behind the white house (649587209): 3 oaks +
    # 2 cypress, x2050-2150 / y275-340, clear of the small NE building
    # 649587588 (centroid (2026,341)). Cypress uses the SWWest SE tall-
    # pine scale (2.2, 2.2, 2.53). ---
    for _tx, _ty, _rot, _ws in ((2055.0, 315.0, 1.2, 2.3), (2100.0, 295.0, 2.9, 2.5),
                                (2140.0, 320.0, 0.5, 2.2)):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08),
                 f"E_Oak{_n_trees[0] - 4}")
    # AF-013: back-row cypress scaled up 2.2 -> >=3.0 (132/178 m from pano).
    # AF-026: both -> broadleaf rot[0]/[1] (132.0/178.1 m <250), same scale.
    for _proto26, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", 2075.0, 275.0, 0.9, 3.0, "E_Broad1"),
            ("common_2", 2120.0, 340.0, 2.4, 3.1, "E_Broad2")):
        _ne_tree(_proto26, _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)

    # --- West field far-edge trees: 3 oaks (scale 2.2) along x~1750,
    # 23-63 m south of the Co.55 west arm; the rough tall-grass field
    # itself stays open - no trees mid-field. ---
    for _tx, _ty, _rot in ((1750.0, 275.0, 1.6), (1745.0, 295.0, 0.3), (1760.0, 315.0, 2.6)):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (2.2, 2.2, 2.38), f"W_Oak{_n_trees[0] - 9}")

    # --- NE lawn-corner specimen shrubs: 1 round green (r1.3, foliage
    # mat) + 1 rusty-brown (r1.1, brown-green mat), isolated on the
    # mowed corner east of Co.559 with the north treeline behind. ---
    _ne_sphere(1990.0, 330.0, 1.3, _foliage, (1.0, 1.0, 0.85), 0.95, "NE_ShrubGreen")
    # AF-014: rusty shrub was isolated mid-field NE90 at (2008,320);
    # moved east to (2028,338) toward the east trees / outbuilding 588.
    _ne_sphere(2028.0, 338.0, 1.1, _rusty, (1.15, 1.0, 0.8), 0.72, "NE_ShrubRusty")

    # --- Hedge row at the E white house front: 5 spheres (r0.7,
    # y-elongated) along the west frontage of OSM footprint 649587209
    # (west wall segment (1976.8,280.0)-(1977.5,295.5), offset 2.2 m
    # west; house faces Co.55). Fixed OSM-derived coords - Buildings
    # agent may move the house, boss to re-check at the render slot. ---
    for _hi, _hy in enumerate((281.5, 285.0, 288.5, 292.0, 295.0)):
        # AF-014: sunk 0.15 (z_off 0.5 -> 0.35) + bush_2 connectors below.
        _ne_sphere(1974.8, _hy, 0.7, _foliage, (1.0, 2.2, 0.75), 0.35, f"Hedge{_hi + 1}")
    # AF-014: 4 bush_2 (scale 1.6) at the gaps between hedge spheres
    # (centres 3.5/3.5/3.5/3.0 m apart, sphere y-half-extent 1.54 m) so
    # the row reads continuous instead of 5 detached pills.
    _hedge_before = _n_trees[0]
    for _hci, _hmy in enumerate((283.25, 286.75, 290.25, 293.5)):
        _ne_tree("bush_2", 1974.8, _hmy, 0.6 + 0.5 * _hci, (1.6, 1.6, 1.6),
                 f"HedgeConn{_hci + 1}")
    _hedge_conn = _n_trees[0] - _hedge_before

    # --- Round-15 WEST treeline wall (sv_necorr_yaw270: wall 60-120 m
    # west across left/centre): 9 oaks/cypress scale 2.6-3.2 in a
    # two-depth zigzag x1835-1878 / y236-363 (~15 m in-view spacing).
    # Wall-free gap y260-315 (brief gap ~270-300) holds 2 scale-2.4
    # gap-edge specimens, not wall trees; the Co.55 west arm at
    # y~335 cuts a second natural gap (min road clearance 10.3 m). ---
    for _proto, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", 1868.0, 236.0, 0.8, 2.9, "RW_Wall1"),
            ("birch_1", 1842.0, 248.0, 2.0, 3.0, "RW_Wall2"),  # AF-013 r17: was cypress - no pines in west wall rows
            ("gothic_oak", 1878.0, 255.0, 1.3, 3.1, "RW_Wall3"),
            ("gothic_oak", 1862.0, 260.0, 2.7, 2.8, "RW_Wall4"),
            ("gothic_oak", 1860.0, 315.0, 1.1, 3.0, "RW_Wall5"),
            ("common_3", 1838.0, 320.0, 2.4, 3.1, "RW_Wall6"),  # AF-013 r17: was cypress - no pines in west wall rows
            ("gothic_oak", 1878.0, 324.0, 0.6, 2.8, "RW_Wall7"),  # AF-013: was cypress 71 m from pano (<80)
            ("gothic_oak", 1848.0, 346.0, 1.8, 2.9, "RW_Wall8"),
            ("gothic_oak", 1835.0, 363.0, 2.9, 3.2, "RW_Wall9")):
        _zs = _ws * 1.15 if _proto == "dark_cypress" else _ws * 1.08
        _ne_tree(_proto, _tx, _ty, _rot, (_ws, _ws, _zs), _lab)
    for _proto, _tx, _ty, _rot, _lab in (
            ("gothic_oak", 1845.0, 278.0, 0.5, "RW_Spec1"),
            ("gothic_oak", 1848.0, 298.0, 1.9, "RW_Spec2")):  # AF-013: gap specimen, was cypress scale 2.4
        _zs = 2.4 * 1.15 if _proto == "dark_cypress" else 2.4 * 1.08
        _ne_tree(_proto, _tx, _ty, _rot, (2.4, 2.4, _zs), _lab)

    # --- Round-15 SOUTH tunnel (sv_necorr_yaw180: tree-tunnel both
    # roadsides): 8 alternating scale 2.4-2.8, offsets from the
    # Co.55 way-7779002 centreline (1948.3,85.5)-(1950.0,182.3)-
    # (1949.9,292.4) computed via latlon_to_meters then hardcoded:
    # W14/E14/W17/E13/W14/E16/W13/E15 at y288..130. Gaps at the
    # east houses 649587209/208 and west house 649587139. ---
    for _proto, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", 1935.9, 288.0, 1.0, 2.6, "RS_Tun1"),
            ("common_2", 1963.9, 268.0, 2.2, 2.8, "RS_Tun2"),  # AF-013: was cypress 38.8 m from pano (<80)
            ("gothic_oak", 1932.9, 243.0, 0.4, 2.8, "RS_Tun3"),
            ("birch_1", 1963.0, 222.0, 1.7, 2.9, "RS_Tun4"),  # AF-026: was cypress 82.2 m, rot[2]
            ("gothic_oak", 1936.0, 188.0, 2.6, 2.5, "RS_Tun5"),
            ("common_3", 1965.8, 172.0, 0.9, 3.0, "RS_Tun6"),  # AF-026: was cypress 131.9 m, rot[3]
            ("gothic_oak", 1936.4, 150.0, 1.4, 2.4, "RS_Tun7"),
            ("gothic_oak", 1964.1, 130.0, 2.8, 2.8, "RS_Tun8")):  # AF-026: was cypress 173.4 m, rot[0]
        _zs = _ws * 1.15 if _proto == "dark_cypress" else _ws * 1.08
        _ne_tree(_proto, _tx, _ty, _rot, (_ws, _ws, _zs), _lab)

    # --- Round-15 EAST backdrop densify behind the white house:
    # +4 scale 2.5-2.8 (existing E trees stay). RE_Back1 moved
    # (2045,262)->(2085,250): python edge distance to the whitehouse
    # footprint 95.2 m (>=25), nearest road centreline 135 m (>8), so
    # its canopy no longer peeks over the whitehouse ridge centre. ---
    for _proto, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", 2085.0, 250.0, 1.5, 2.6, "RE_Back1"),
            ("common_2", 2060.0, 288.0, 0.7, 2.7, "RE_Back2"),  # AF-026: was cypress 115.0 m, rot[1]
            ("gothic_oak", 2085.0, 308.0, 2.3, 2.5, "RE_Back3"),
            ("birch_1", 2115.0, 272.0, 1.1, 2.8, "RE_Back4")):  # AF-026: was cypress 171.8 m, rot[2]
        _zs = _ws * 1.15 if _proto == "dark_cypress" else _ws * 1.08
        _ne_tree(_proto, _tx, _ty, _rot, (_ws, _ws, _zs), _lab)

    # --- Diagnostic-slot NE fix (bl_necorr_yaw0 vs SV: ranch fully exposed,
    # NE backdrop sparse): 2 scale-2.8 oaks ~13-15 m south of the ranch
    # footprint south edge (python: footprint-edge 13.9/15.4 m to
    # 649587211, roads >=23.5 m) so the ranch reads tree-obscured from the
    # pano; +4 scale 2.6-3.0 NE backdrop oaks x2000-2110 / y380-390
    # (python: roads >=48 m, footprint edges >=42 m, >=22 m from existing
    # NECorrTerr centres, >=31 m apart). ---
    for _tx, _ty, _rot, _lab in ((1906.0, 357.0, 0.9, "RanchS_Oak1"),
                                 (1922.0, 357.0, 2.2, "RanchS_Oak2")):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (3.8, 3.8, 4.1), _lab)
    for _tx, _ty, _rot, _ws, _lab in ((2000.0, 385.0, 1.4, 2.8, "NEBack_Oak1"),
                                     (2040.0, 390.0, 2.6, 3.0, "NEBack_Oak2"),
                                     (2080.0, 390.0, 0.5, 2.7, "NEBack_Oak3"),
                                     (2110.0, 380.0, 1.9, 2.6, "NEBack_Oak4")):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)

    # --- Boss-loop infill (NE slice; python-verified vs Co55/Co559
    # centrelines + OSM building centres + sampler: roads >=14 m except
    # west-arm row2 26 m, buildings >=17 m centres): north rows either
    # side of Co559, west-wall infill + row2, east foreground tree (SV
    # yaw90 big tree) + backdrop extension, south tunnel infill both
    # verges, ranch understory screen oaks south of the ranch face. ---
    for _tx, _ty, _rot, _ws, _lab in ((1922.0, 360.0, 0.6, 3.4, "InfillNW1"),
                                      (1926.0, 395.0, 2.0, 3.6, "InfillNW2"),
                                      (1972.0, 355.0, 1.3, 3.6, "InfillNE1"),
                                      (1985.0, 395.0, 2.7, 3.4, "InfillNE2"),
                                      (1978.0, 435.0, 0.9, 3.2, "InfillNE3")):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    for _tx, _ty, _rot, _ws, _lab in ((1852.0, 275.0, 1.8, 3.4, "InfillW1"),
                                      (1868.0, 300.0, 0.4, 3.2, "InfillW2"),
                                      (1815.0, 290.0, 2.4, 3.6, "InfillW3"),
                                      (1820.0, 310.0, 1.1, 3.4, "InfillW4")):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    for _tx, _ty, _rot, _ws, _lab in ((1992.0, 318.0, 0.8, 3.8, "EastFg_Oak"),
                                      (2060.0, 360.0, 2.2, 3.4, "EastBack2a"),
                                      (2090.0, 390.0, 1.6, 3.6, "EastBack2b"),
                                      (2120.0, 420.0, 2.9, 3.4, "EastBack2c")):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    for _tx, _ty, _rot, _ws, _lab in ((1968.0, 240.0, 1.0, 3.2, "InfillS1"),
                                      (1972.0, 180.0, 2.5, 3.4, "InfillS2"),
                                      (1965.0, 120.0, 0.3, 3.2, "InfillS3"),
                                      (1932.0, 140.0, 1.9, 3.4, "InfillS4")):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    # Ranch screen: r4.5 spheres read as balls burying the NW ranch -
    # replaced by 3 gothic_oak linked duplicates at the same coords
    # (python: footprint-edge distance to 649587211 = 19.8/16.8/20.9 m,
    # bbox 18.8/16.8/19.3 m, roads >=18.3 m; all >=13 m).
    for _si3, (_sx3, _sy3, _sws3, _srot3) in enumerate((
            (1900.0, 352.0, 2.7, 0.8), (1914.0, 354.0, 2.9, 2.0),
            (1928.0, 352.0, 3.0, 1.3))):
        _ne_tree("gothic_oak", _sx3, _sy3, _srot3, (_sws3, _sws3, _sws3 * 1.08),
                 f"RanchScreenOak{_si3 + 1}")

    # --- Round-4 understory walls + west-verge tunnel row (python: all
    # spots road >=17 m; NW row capped y<=420 for a building centre 11 m
    # at (1924,440)). AF-005: the r4.2 trunk-zone spheres here (ball read
    # in yaw90/180/270) are converted to tree prototypes by
    # _ne_under_tree at the same x,y; small spheres below r2.2 stay. ---
    _ne_tun_w = 0
    for _ty2 in range(230, 99, -13):
        _ne_tree("gothic_oak", 1930.0, float(_ty2), 0.5 + 0.5 * (_ne_tun_w % 4),
                 (3.4, 3.4, 3.67), f"TunnelW_{_ne_tun_w + 1}")
        _ne_tun_w += 1
    _ne_under = 0
    _ne_under_trees = 0

    def _ne_under_tree(_ux3, _uy3, _west=False):
        # AF-005: r4.2 understory spheres -> tree prototypes at the same
        # x,y, scales 2.2-2.8 (brief: sphere r4.2/z_off2.4 -> ~2.4).
        # Linked-duplicate pattern of _ne_tree (silently skips a missing
        # template); _ne_under_trees counts only successful placements.
        # AF-013 r17 (_west=x1855 west-wall row): conifer slots -> broadleaf.
        nonlocal _ne_under_trees
        _proto3 = ("gothic_oak", "common_2", "birch_1", "dark_cypress",
                   "pine_2", "common_3")[_ne_under % 6]
        if _west and _proto3 in ("dark_cypress", "pine_2"):
            _proto3 = "birch_1" if _ne_under % 2 else "common_3"
        _ws3 = (2.4, 2.6, 2.2, 2.8, 2.5, 2.3)[_ne_under % 6]
        if _proto3 in ("dark_cypress", "pine_2"):  # AF-026: ban <250 m (all loops here)
            _d26 = math.hypot(_ux3 - 1945.9, _uy3 - 302.4)
            if _d26 >= 80.0:
                _ws3 = max(_ws3, 3.0)  # scale the conifer slot had (>=80 m)
            if _d26 < 250.0:
                _proto3 = _af026_rot[_af026_n[0] % 4]
                _af026_n[0] += 1
        _zs3 = _ws3 * 1.15 if _proto3 in ("dark_cypress", "pine_2") else _ws3 * 1.08
        _before3 = _n_trees[0]
        _ne_tree(_proto3, _ux3, _uy3, 0.5 + 0.4 * (_ne_under % 5),
                 (_ws3, _ws3, _zs3), f"UnderTree{_ne_under + 1}")
        if _n_trees[0] > _before3:
            _ne_under_trees += 1

    for _uy3 in range(245, 376, 11):
        _ne_under_tree(1855.0, float(_uy3), _west=True); _ne_under += 1
    for _uy3 in range(355, 421, 12):
        _ne_under_tree(1924.0, float(_uy3)); _ne_under += 1
    # East horizon ball rows (x1978/2045/2085 columns): r4.2 spheres read
    # as a ball row in yaw0 - converted to oak/cypress prototypes at the
    # same coords, counts kept (8+7+6=21; python roads >=30.9 m).
    _ne_east_trees = 0

    def _ne_east_tree(_ex3, _ey3):
        nonlocal _ne_east_trees
        _proto3 = "dark_cypress" if _ne_east_trees % 2 else "gothic_oak"
        _ws3 = (2.4, 2.6, 2.8, 2.5)[_ne_east_trees % 4]
        if _proto3 == "dark_cypress":  # AF-026: ban <250 m (all east cols <190 m)
            _d26 = math.hypot(_ex3 - 1945.9, _ey3 - 302.4)
            if _d26 >= 80.0:
                _ws3 = max(_ws3, 3.0)  # scale the cypress slot had (>=80 m)
            if _d26 < 250.0:
                _proto3 = _af026_rot[_af026_n[0] % 4]
                _af026_n[0] += 1
        _zs3 = _ws3 * 1.15 if _proto3 == "dark_cypress" else _ws3 * 1.08
        _ne_tree(_proto3, _ex3, _ey3, 0.5 + 0.4 * (_ne_east_trees % 5),
                 (_ws3, _ws3, _zs3), f"EastUnder{_ne_east_trees + 1}")
        _ne_east_trees += 1

    for _uy3 in range(350, 436, 12):
        _ne_east_tree(1978.0, float(_uy3))
    for _uy3 in range(315, 396, 12):
        _ne_east_tree(2045.0, float(_uy3))
    for _uy3 in range(340, 421, 14):
        _ne_east_tree(2085.0, float(_uy3))
    for _uy3 in range(115, 246, 13):
        _ne_under_tree(1968.0, float(_uy3)); _ne_under += 1
    for _uy3 in range(115, 236, 13):
        _ne_under_tree(1930.0, float(_uy3)); _ne_under += 1
    # Backdrop canopy giants behind the E house (yaw90: round-4 hedge row
    # showed but canopy above it stayed sky-gapped) + west-verge tunnel
    # foreground pair (yaw180 right frame). Python: roads >=25 m,
    # buildings >=40 m centres (BackBig1 candidate dropped at 15 m).
    for _tx, _ty, _rot, _ws, _lab in ((2075.0, 365.0, 1.2, 4.2, "BackBig2"),
                                      (2110.0, 395.0, 2.6, 4.2, "BackBig3"),
                                      (2095.0, 382.0, 0.4, 3.8, "BackMid"),
                                      (1925.0, 262.0, 1.8, 3.8, "TunW_Fg1"),
                                      (1920.0, 288.0, 2.8, 3.8, "TunW_Fg2")):
        _ne_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)

    # AF-007 rear rows (python vs OSM centrelines + building footprint
    # edges + sampler: west rear roads >=14.4 m, bldg edges >=44.9 m,
    # existing centres >=13.9 m; north row roads >=62.6 m, bldg edges
    # >=23.2 m, existing centres >=17.5 m; heights z 12.2-14.8 sane).
    # No conifers in either new row.
    _af007_before = _n_trees[0]
    for _proto7, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", 1812.0, 242.0, 0.7, 2.9, "AF007_WestRear1"),
            ("common_2", 1828.0, 260.0, 2.1, 3.1, "AF007_WestRear2"),
            ("birch_1", 1808.0, 278.0, 1.4, 3.0, "AF007_WestRear3"),
            ("common_3", 1832.0, 296.0, 2.8, 3.3, "AF007_WestRear4"),
            ("gothic_oak", 1806.0, 322.0, 0.5, 2.8, "AF007_WestRear5"),
            ("common_2", 1822.0, 352.0, 1.9, 3.2, "AF007_WestRear6"),
            ("birch_1", 1808.0, 370.0, 2.5, 3.0, "AF007_WestRear7")):
        _ne_tree(_proto7, _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    _af007_west = _n_trees[0] - _af007_before
    _af007_before = _n_trees[0]
    for _proto7, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", 1862.0, 418.0, 0.8, 3.0, "AF007_North1"),
            ("common_2", 1878.0, 432.0, 2.2, 3.2, "AF007_North2"),
            ("birch_1", 2008.0, 418.0, 1.3, 2.9, "AF007_North3"),
            ("common_3", 2032.0, 426.0, 2.7, 3.1, "AF007_North4"),
            ("gothic_oak", 2068.0, 414.0, 0.4, 2.8, "AF007_North5"),
            ("common_2", 2098.0, 428.0, 1.8, 3.0, "AF007_North6")):
        _ne_tree(_proto7, _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    _af007_north = _n_trees[0] - _af007_before

    # --- AF-013 r17 canopy-wall closure (python vs ALL OSM road
    # centrelines + building footprint edges + sampler + existing
    # NECorrTerr centres incl. loop rows: west mid roads >=10.1 m,
    # bldg edges >=20.8 m, existing centres >=7.1 m, new-new >=14.4 m;
    # north rows roads >=23.5 m, bldg edges >=26.1 m (y380) /
    # >=31.6 m (y445), existing centres >=12.8 m; heights z
    # 13.4-14.9 sane). West mid row sits
    # between front wall x1835-1878 and AF-007 rear x1805-1835 (zigzag
    # x1870-1892), 10 broadleaf only, scale 3.0-3.6 (x1.08 z); the
    # Co.55 west-arm gap y~326-340 is kept clear (road <8 m there).
    # North: 5 at y380 + 5 at y445 either side of Co.559 (x~1947 kept
    # clear); the 2 far-north y445 cypress at (2010,445)/(2070,445)
    # scale 3.4/3.5 are the only new conifers (156-172 m from pano) -
    # AF-013 keeps >=2 pines only in the far north row. Base bush row:
    # bush_2 scale 1.8-2.2 at x1898 (pano side of the west wall front),
    # y240-366 step 6 skipping the road gap (roads >=9.8 m chosen,
    # bldg edges >=13.1 m, centres >=4.5 m incl. new rows). ---
    _af013_before = _n_trees[0]
    for _proto13, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", 1888.0, 242.0, 0.6, 3.0, "AF013_WestMid1"),
            ("common_2", 1870.0, 256.0, 2.0, 3.2, "AF013_WestMid2"),
            ("birch_1", 1888.0, 270.0, 1.3, 3.1, "AF013_WestMid3"),
            ("common_3", 1870.0, 284.0, 2.7, 3.3, "AF013_WestMid4"),
            ("gothic_oak", 1888.0, 298.0, 0.9, 3.4, "AF013_WestMid5"),
            ("common_2", 1870.0, 312.0, 2.3, 3.2, "AF013_WestMid6"),
            ("birch_1", 1892.0, 344.0, 1.7, 3.5, "AF013_WestMid7"),
            ("common_3", 1876.0, 346.0, 0.4, 3.4, "AF013_WestMid8"),
            ("gothic_oak", 1888.0, 354.0, 2.5, 3.3, "AF013_WestMid9"),
            ("common_2", 1870.0, 368.0, 1.1, 3.6, "AF013_WestMid10")):
        _ne_tree(_proto13, _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    _af013_west_mid = _n_trees[0] - _af013_before
    _af013_before = _n_trees[0]
    for _proto13, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", 1850.0, 380.0, 0.8, 3.0, "AF013_N380_1"),
            ("common_2", 1870.0, 380.0, 2.1, 3.2, "AF013_N380_2"),
            ("birch_1", 1970.0, 380.0, 1.4, 3.1, "AF013_N380_3"),
            ("common_3", 2010.0, 380.0, 2.8, 3.3, "AF013_N380_4"),
            ("gothic_oak", 2070.0, 380.0, 0.5, 3.4, "AF013_N380_5")):
        _ne_tree(_proto13, _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    _af013_n380 = _n_trees[0] - _af013_before
    _af013_before = _n_trees[0]
    for _proto13, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", 1850.0, 445.0, 1.9, 3.1, "AF013_N445_1"),
            ("common_2", 1870.0, 445.0, 0.7, 3.3, "AF013_N445_2"),
            ("birch_1", 1970.0, 445.0, 2.4, 3.2, "AF013_N445_3"),
            ("dark_cypress", 2010.0, 445.0, 1.2, 3.4, "AF013_N445_4"),
            ("dark_cypress", 2070.0, 445.0, 2.9, 3.5, "AF013_N445_5")):
        _zs13 = _ws * 1.15 if _proto13 == "dark_cypress" else _ws * 1.08
        _ne_tree(_proto13, _tx, _ty, _rot, (_ws, _ws, _zs13), _lab)
    _af013_n445 = _n_trees[0] - _af013_before
    _af013_ne_bushes = 0
    for _by13 in range(240, 371, 6):
        if _by13 in (330, 336, 342, 354, 366):  # Co.55 west-arm road gap / ranch edge
            continue
        _bws13 = (2.2, 2.4, 2.6, 2.3, 2.5)[(_by13 // 6) % 5]  # AF-022: was 1.8-2.2
        if _ne_bush("bush_2", 1898.0, float(_by13), 0.4 + 0.5 * ((_by13 // 6) % 5),
                    (_bws13, _bws13, _bws13), f"AF013_WBase{_by13}", sink=0.6):  # AF-022: was sink 0.1
            _af013_ne_bushes += 1

    return {"trees": _n_trees[0], "north_oaks": 5, "east_oaks": 3,
            "east_cypress": 0, "af026_replaced": _af026_n[0],
            "af026_kept_far_north_cypress": 2, "west_oaks": 3, "ne_shrubs": 2,
            "hedge_spheres": 5, "hedge_connectors": _hedge_conn, "spheres": _n_spheres[0],
            "west_wall": 9, "west_gap_specimens": 2,
            "south_tunnel": 8, "east_backdrop": 4,
            "ranch_south_oaks": 2, "ne_backdrop_oaks": 4,
            "infill_trees": 22, "ranch_screen_oaks": 3,
            "east_understory_trees": _ne_east_trees,
            "tunnel_west_trees": _ne_tun_w, "understory_trees": _ne_under_trees,
            "af007_west_rear_trees": _af007_west, "af007_north_row_trees": _af007_north,
            "af013_west_mid_trees": _af013_west_mid,
            "af013_north380_trees": _af013_n380, "af013_north445_trees": _af013_n445,
            "af013_west_base_bushes": _af013_ne_bushes}


# --- NECorr roads stage (Lauderdale Co. 55 x Co. 559, pano 1945.9,302.4; phase 1) ---
def build_stage_necorr_roads(project_root: Path) -> dict[str, int]:
    """Lauderdale Co. 55 x Co. 559 markings near pano legacy (1945.9,302.4).

    Roads/markings only — no buildings, props or vegetation (other stages
    own those). SV audit (audit_renders/sv_necorr_yaw*): Co. 55 south arm
    faded SOLID single-yellow centreline, grass shoulders, no curb/
    sidewalk; junction convergence worn bare (no stop bar/centreline AT
    the junction, west leg unmarked); Co. 559 arm faded double-yellow
    pair + white fog lines with gravel shoulder.

    OSM geometry (python-measured vs data/rogersville_osm.json, origin
    34.848307,-87.319506, via geo.latlon_to_meters): junction vertex
    J=(1949.4,304.9) is shared by Co. 55 way 7779002 (residential; south
    arm from (2350.2,-310.5), west arm continuing past J to
    (729.2,1560.1)) and Co. 559 way 7778696 (residential; starts at J,
    heads north to ~(1945.5,730.0) then bends east). NOTE: OSM has NO
    straight east arm at J — the Co. 559 run below therefore follows the
    OSM Co. 559 polyline from J (initial north leg, 180 m arc via way
    pts); the render slot must verify against the SV east-leg recon and
    retarget if a separate east-arm ribbon is built. Pano legacy sits
    4.2 m from J, so the Co. 55 south run anchors at the way vertex
    nearest the pano (the J vertex itself).

    Tier/tile findings (build_stage_terrain_and_roads road_jobs):
    Co. 55 classifies tier1 (its western tail enters the Turner-corridor
    zone; geo.classify_road_tier any-point rule), NOT rural (is_rural_road
    is Turner-Lindsey/Coleman only), NOT trunk; width 7.2 and the tier1
    branch passes center_tile=None (only "wheeler" gets double-yellow),
    so road_mesh falls back to asphalt_plain — NO centreline tile.
    Co. 559 classifies tier2, not rural/trunk; width 6.2 and the default
    tier2 branch paints asphalt_dashed_yellow centre + curb_concrete
    shoulders — NO double-yellow pair and NO white fog edge. Neither way
    is a trunk ribbon (which would already paint double-yellow +
    white-edge), so both markings are genuinely missing and are added
    here as additive solid-material box strips (RoseAdams-roads pattern).

    Z NOTE (render-slot verification, RoseAdams lesson): paint boxes use
    bottom = sampler+0.42 (sz 0.05) as specified; ribbon-minus-sampler
    is NOT yet BVH-measured at this junction (Co. 55 tier1 lift is only
    +0.05 before profile smoothing), so +0.42 may float or bury per
    segment — measure ribbon z per run in the render slot and retune
    (BVH-raycast follow-up pattern).
    FOLLOW-UP (render slot 2026-12-11): BVH-measured pre-fix gaps
    paint_bottom(sampler+0.42) - ribbon_z were +0.36..+0.71 m (Co.55
    paint s11..s179, Co.559 double-yellow/fog s50/s110) — all float
    outside +/-0.06. Paint now follows the ribbon per segment like
    SWWestRoads: BVH raycast down at each box centre, bottom =
    hit_z + 0.015, fallback sampler+0.42 at junction overlaps.

    Junction bare: both runs start 8 m out from J/pano so no paint sits
    on the worn convergence; the west leg gets nothing (SV unmarked).

    Idempotent: NECorrRoads_* objects are removed and rebuilt each run.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("NECorrRoads_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()

    def _box_rot2(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    # Per-segment ribbon following (SWWestRoads pattern, render-slot
    # follow-up): BVH-raycast down onto stage-1 ribbons at each paint-box
    # centre; bottom = hit + 0.015. Fallback sampler+0.42 (junction).
    _ribbon_bvhs = []
    try:
        from mathutils import Vector as _Vec
        from mathutils.bvhtree import BVHTree as _BVH
        _dg = bpy.context.evaluated_depsgraph_get()
        for _rn in ("Roads_Tier1_Core", "Roads_Tier2_Batch_0",
                    "Roads_Tier2_Batch_1", "Roads_Tier2_Batch_2",
                    "Roads_Tier2_Batch_3"):
            _ro = bpy.data.objects.get(_rn)
            if _ro is None or _ro.type != "MESH":
                continue
            try:
                _rb = _BVH.FromObject(_ro, _dg)
            except Exception:
                _rb = _BVH.FromMesh(_ro.evaluated_get(_dg).to_mesh())
            _ribbon_bvhs.append((_ro, _rb))
    except Exception:
        _ribbon_bvhs = []

    def _paint_z(px, py):
        if _ribbon_bvhs:
            _ztop = sampler.sample(px, py) + 15.0
            _best = None
            for _ro, _rb in _ribbon_bvhs:
                _inv = _ro.matrix_world.inverted()
                _loc, _n, _i, _d = _rb.ray_cast(
                    _inv @ _Vec((px, py, _ztop)),
                    (_inv.to_3x3() @ _Vec((0.0, 0.0, -1.0))).normalized(), 60.0)
                if _loc is not None:
                    _wz = (_ro.matrix_world @ _loc).z
                    if _best is None or _wz > _best:
                        _best = _wz
            if _best is not None:
                return _best + 0.015
        return sampler.sample(px, py) + 0.42

    M_YELLOW = len(materials)
    materials.append(_make_solid_material(
        "Mat_NECorr_LineYellow", (0.55, 0.42, 0.12, 1.0), 0.6))
    M_WHITE = len(materials)
    materials.append(_make_solid_material(
        "Mat_NECorr_LineWhite", (0.90, 0.90, 0.88, 1.0), 0.55))
    M_GRASS = len(materials)
    materials.append(_make_solid_material(
        "Mat_Lot_Shrub", (0.05, 0.12, 0.04, 1.0), 0.95))

    pano = (1945.9, 302.4)
    # paint z: BVH ribbon-follow via _paint_z above (fallback sampler+0.42)

    def _road_lines(suffix):
        return [[latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
                for r in osm["roads"]
                if (r.get("name") or "").lower().endswith(suffix)]

    co55_lines = _road_lines("county 55")
    co559_lines = _road_lines("county 559")
    _counts = {"yellow_solid_segments": 0, "double_yellow": 0, "fog": 0,
               "grass_verge": 0}

    def _cumlen(points):
        cum = [0.0]
        for a, b in zip(points, points[1:]):
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        return cum

    def _point_at(points, cum, s):
        if len(points) < 2:
            return points[0] if points else (0.0, 0.0)
        if s <= 0:
            return points[0]
        if s >= cum[-1]:
            return points[-1]
        for i, (a, b) in enumerate(zip(points, points[1:])):
            if cum[i] <= s <= cum[i + 1]:
                seg_len = cum[i + 1] - cum[i]
                t = (s - cum[i]) / seg_len if seg_len > 1e-9 else 0.0
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        return points[-1]

    def _strip_run(points, s0, s1, offsets, width, mat_idx, key, dash_period=None):
        if len(points) < 2:
            return
        cum = _cumlen(points)
        s1 = min(s1, cum[-1])
        if s1 <= s0:
            return
        if dash_period:  # 6 m paint / 6 m gap, densified to <=3 m boxes
            intervals = []
            s = s0
            while s < s1 - 1e-9:
                intervals.append((s, min(s + 6.0, s1)))
                s += dash_period
            max_seg = 3.0
        else:
            intervals = [(s0, s1)]
            max_seg = 10.0
        for p0, p1 in intervals:
            stations = [p0]
            x = p0 + max_seg
            while x < p1 - 1e-9:
                stations.append(x)
                x += max_seg
            stations.append(p1)
            pts = [_point_at(points, cum, st) for st in stations]
            for a, b in zip(pts, pts[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                seg = math.hypot(dx, dy)
                if seg < 1e-6:
                    continue
                ang = math.atan2(dy, dx)
                px, py = -dy / seg, dx / seg
                mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                for off in offsets:
                    cx, cy = mx + px * off, my + py * off
                    _box_rot2(cx, cy, _paint_z(cx, cy), seg + 0.25,
                              width, 0.05, ang, "trim_roads", "asphalt_plain", mat_idx)
                    _counts[key] += 1

    junction = pano
    if co55_lines:
        # Co. 55 main way: vertex nearest the pano is J (1949.4,304.9).
        co55_line = min(co55_lines, key=lambda ln: min(
            math.hypot(x - pano[0], y - pano[1]) for x, y in ln))
        pano_i = min(range(len(co55_line)),
                     key=lambda i: math.hypot(co55_line[i][0] - pano[0],
                                              co55_line[i][1] - pano[1]))
        junction = co55_line[pano_i]
        south_line = list(reversed(co55_line[:pano_i + 1]))
        # Solid yellow centreline (SV sv_necorr_yaw180: single solid faded,
        # not dashed): single 0.15 m strip, continuous from 8 m south of
        # pano/J to ~220 m south along the way pts.
        _strip_run(south_line, 8.0, 220.0, (0.0,), 0.15, M_YELLOW,
                   "yellow_solid_segments")
        # AF-027 (replaces AF-024 flat strip, which floated at the toe +
        # ended before the slit past the bend): slope-following ribbon
        # from grid-raycast (2026-12-11, Terrain+Roads_Tier1/2 BVH max-hit
        # down-rays) along the Co.55 west arm (way 7779002 from J).
        # Stations s=2..54 step 2 m from J; offsets [3.4,4.2,4.6,5.0,5.8]
        # (+ = left/SW verge); z below = profile hit per offset, verts at
        # hit+0.015. (o4.6 added: the road-skirt fold there pokes
        # 0.05-0.09 m through the 4.2->5.0 chord at s4-6/26/42.)
        # Dip vs o3.2 shoulder >0.15 m at s2-14, s24-28, s38-42; a
        # ~0.10 m seam persists to s54 (bend ends ~s36), so the ribbon
        # covers s2..54. Mat_Lot_Shrub (M_GRASS); count = quads (104).
        _west = co55_line[pano_i:]
        _wcum = _cumlen(_west)
        _ts = list(range(2, 56, 2))
        _toff = (3.4, 4.2, 4.6, 5.0, 5.8)
        _tz = [(14.626, 14.530, 14.508, 14.401, 14.419), (14.641, 14.379, 14.524, 14.400, 14.427),
               (14.656, 14.453, 14.540, 14.480, 14.507), (14.671, 14.527, 14.555, 14.542, 14.557),
               (14.686, 14.536, 14.571, 14.554, 14.572), (14.694, 14.538, 14.577, 14.556, 14.573),
               (14.708, 14.566, 14.592, 14.586, 14.607), (14.722, 14.611, 14.621, 14.631, 14.647),
               (14.736, 14.651, 14.652, 14.654, 14.657), (14.742, 14.654, 14.655, 14.656, 14.657),
               (14.749, 14.669, 14.669, 14.670, 14.671), (14.756, 14.613, 14.640, 14.618, 14.623),
               (14.764, 14.561, 14.648, 14.569, 14.590), (14.769, 14.602, 14.631, 14.593, 14.597),
               (14.770, 14.668, 14.663, 14.659, 14.650), (14.771, 14.690, 14.690, 14.690, 14.690),
               (14.773, 14.690, 14.691, 14.691, 14.692), (14.778, 14.653, 14.657, 14.662, 14.671),
               (14.771, 14.632, 14.655, 14.646, 14.661), (14.767, 14.584, 14.651, 14.602, 14.620),
               (14.763, 14.610, 14.647, 14.616, 14.624), (14.759, 14.648, 14.642, 14.644, 14.652),
               (14.752, 14.657, 14.658, 14.660, 14.666), (14.744, 14.651, 14.652, 14.653, 14.660),
               (14.736, 14.645, 14.646, 14.647, 14.653), (14.727, 14.643, 14.643, 14.643, 14.648),
               (14.722, 14.640, 14.640, 14.640, 14.644)]
        assert len(_tz) == len(_ts)
        _tc = [_point_at(_west, _wcum, float(_s)) for _s in _ts]
        _tr_base = len(detail.verts)
        for _ti, (_cx, _cy) in enumerate(_tc):
            _pa = _tc[max(0, _ti - 1)]
            _pb = _tc[min(len(_tc) - 1, _ti + 1)]
            _tdx, _tdy = _pb[0] - _pa[0], _pb[1] - _pa[1]
            _tl = math.hypot(_tdx, _tdy) or 1.0
            _tpx, _tpy = -_tdy / _tl, _tdx / _tl
            for _off, _hz in zip(_toff, _tz[_ti]):
                detail.verts.append(
                    (_cx + _tpx * _off, _cy + _tpy * _off, _hz + 0.015))
        _tu0, _tv0, _tu1, _tv1 = get_uv_rect("trim_roads", "asphalt_plain")
        for _ti in range(len(_tc) - 1):
            _a = _tr_base + _ti * 5
            for _oi in range(4):
                detail.faces.append(
                    (_a + _oi, _a + 5 + _oi, _a + 6 + _oi, _a + 1 + _oi))
                detail.uvs.append([(_tu0, _tv0), (_tu1, _tv0),
                                   (_tu1, _tv1), (_tu0, _tv1)])
                detail.mat_indices.append(M_GRASS)
                _counts["grass_verge"] += 1

    if co559_lines:
        # Junction-first Co. 559 way (see OSM NOTE in docstring).
        co559_line = min(co559_lines, key=lambda ln: min(
            math.hypot(ln[0][0] - junction[0], ln[0][1] - junction[1]),
            math.hypot(ln[-1][0] - junction[0], ln[-1][1] - junction[1])))
        d0 = math.hypot(co559_line[0][0] - junction[0], co559_line[0][1] - junction[1])
        d1 = math.hypot(co559_line[-1][0] - junction[0], co559_line[-1][1] - junction[1])
        if d1 < d0:
            co559_line = list(reversed(co559_line))
        # Double-yellow pair at centreline +/-0.18 m + white fog lines at
        # +/-2.7 m, 8 m out from J to the 180 m arc point (baseline tier2
        # tile paints neither — see docstring).
        _strip_run(co559_line, 8.0, 180.0, (-0.18, 0.18), 0.15, M_YELLOW,
                   "double_yellow")
        _strip_run(co559_line, 8.0, 180.0, (-2.7, 2.7), 0.15, M_WHITE, "fog")

    mesh_buffer_to_object("NECorrRoads_Details", detail, materials, col)
    return {"necorr_yellow_solid_segments": _counts["yellow_solid_segments"],
            "necorr_double_yellow_segments": _counts["double_yellow"],
            "necorr_fog_segments": _counts["fog"],
            "necorr_grass_verge_segments": _counts["grass_verge"]}


def build_stage_necorr_props(project_root: Path) -> dict[str, int]:
    """Lauderdale Co. 55 x Co. 559 junction dressing (SV pano legacy
    (1945.9,302.4), sv_necorr_yaw*): NW brick-ranch carport + red vehicle,
    NW leaning pole + guy wire, Co.55 south utility-pole rows, NE blue
    sign. Buildings/props only — no roads (Roads), no vegetation (Terrain).
    Idempotent via NECorrProps_. _box cz = BASE z (SWWest pattern).

    OSM recon (centroid proximity, _footprint_box_params incl. bbox-midpoint
    recenter): NW ranch 649587211 c(1909.8,379.3) 17.0x27.4 ang-90.4deg
    (nearest bldg NW of junction, 85 m; L-shaped polygon incl. east wing
    x1913.6-1923.5,y372.4-383.0 — Tier2 solid box fills it, so the carport
    is placed just EAST of the traced bbox face per SV); white house
    649587209 c(1985.9,287.4) 17.6x15.5 ang177.5deg (the hedged E house =
    S-segment east-side white house; hedge discriminator per Terrain
    stage, west wall x1976.8 faces Co.55); farther S east-side structure
    649587208 c(1980.2,253.0) 13.1x12.5 = grey shed/garage candidate (no
    OSM bldg at approx (1980,180), nearest 65-73 m — not built, none
    requested); 649587588 c(2025.7,341.4) 9.1x6.2 is a small NE
    outbuilding nearest the (2050,320) guess but unhedged. Baseline for
    all is the Tier2 ranch archetype (pitched gable, roof_shingle) — not
    flat — so houses get no overlay (guard below).
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _nc_red = _make_solid_material("Mat_NECorr_VehicleRed", (0.62, 0.08, 0.07, 1.0), 0.45)
    _nc_tire = _make_solid_material("Mat_NECorr_Tire", (0.05, 0.05, 0.055, 1.0), 0.8)
    _nc_cproof = _make_solid_material("Mat_NECorr_CarportRoof", (0.42, 0.40, 0.38, 1.0), 0.7)
    _nc_blue = _make_solid_material("Mat_NECorr_SignBlue", (0.08, 0.18, 0.55, 1.0), 0.55)
    _nc_dark = _make_solid_material("Mat_NECorr_Dark", (0.14, 0.14, 0.15, 1.0), 0.65)
    _nc_droof = _make_solid_material("Mat_NECorr_RoofDarkGreen", (0.13, 0.17, 0.14, 1.0), 0.85)
    _nc_wire_m = _make_solid_material("Mat_NECorr_Wire", (0.07, 0.07, 0.07, 1.0), 0.55)
    _nc_brick = _make_solid_material("Mat_NECorr_BrickRed", (0.28, 0.08, 0.05, 1.0), 0.85)
    _nc_rbrown = _make_solid_material("Mat_NECorr_RoofBrown", (0.38, 0.22, 0.13, 1.0), 0.9)
    M_NC_RED = len(materials); materials.append(_nc_red)
    M_NC_TIRE = len(materials); materials.append(_nc_tire)
    M_NC_CPROOF = len(materials); materials.append(_nc_cproof)
    M_NC_BLUE = len(materials); materials.append(_nc_blue)
    M_NC_DARK = len(materials); materials.append(_nc_dark)
    M_NC_DROOF = len(materials); materials.append(_nc_droof)
    M_NC_WIRE = len(materials); materials.append(_nc_wire_m)
    M_NC_BRICK = len(materials); materials.append(_nc_brick)
    M_NC_RBROWN = len(materials); materials.append(_nc_rbrown)
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("NECorrProps_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()
    _nc_n = [0]

    def _nc_box(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)
        _nc_n[0] += 1

    def _nc_wire(a_pt, b_pt, mat_idx):
        """Straight 0.03 sq prism A->B (pitched; _nc_box is plan-only)."""
        _dx = (b_pt[0] - a_pt[0], b_pt[1] - a_pt[1], b_pt[2] - a_pt[2])
        _len = math.sqrt(sum(v_ * v_ for v_ in _dx))
        if _len < 1e-6:
            return
        _u = tuple(v_ / _len for v_ in _dx)
        _ax = (0.0, 0.0, 1.0) if abs(_u[2]) < 0.9 else (1.0, 0.0, 0.0)
        _e1 = (_u[1] * _ax[2] - _u[2] * _ax[1], _u[2] * _ax[0] - _u[0] * _ax[2],
               _u[0] * _ax[1] - _u[1] * _ax[0])
        _el = math.sqrt(sum(v_ * v_ for v_ in _e1)) or 1.0
        _e1 = tuple(v_ / _el for v_ in _e1)
        _e2 = (_u[1] * _e1[2] - _u[2] * _e1[1], _u[2] * _e1[0] - _u[0] * _e1[2],
               _u[0] * _e1[1] - _u[1] * _e1[0])
        _base = len(detail.verts)
        for _p in (a_pt, b_pt):
            for _s1, _s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
                detail.verts.append(tuple(
                    _p[_k] + 0.015 * (_s1 * _e1[_k] + _s2 * _e2[_k]) for _k in range(3)))
        for _i in range(4):
            _j = (_i + 1) % 4
            detail.faces.append((_base + _i, _base + 4 + _i, _base + 4 + _j, _base + _j))
            detail.uvs.append([(0.0, 0.0)] * 4)
            detail.mat_indices.append(mat_idx)
        for _cap in ((_base, _base + 1, _base + 2, _base + 3),
                     (_base + 4, _base + 7, _base + 6, _base + 5)):
            detail.faces.append(_cap)
            detail.uvs.append([(0.0, 0.0)] * 4)
            detail.mat_indices.append(mat_idx)
        _nc_n[0] += 1

    def _way_pts(wid):
        for r in osm["roads"]:
            if int(r.get("id", -1)) == wid:
                return [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        return []

    def _bldg(bid):
        for b in osm["buildings"]:
            if int(b.get("id", -1)) == bid:
                return b
        return None

    def _bldg_pts(bid):
        b = _bldg(bid)
        return ([latlon_to_meters(c[0], c[1], lat0, lon0) for c in b["coords"]]
                if b else [])

    def _loc(cx, cy, ang, lx, ly):
        return (cx + lx * math.cos(ang) - ly * math.sin(ang),
                cy + lx * math.sin(ang) + ly * math.cos(ang))

    _carport_parts = _lean_parts = _sign_parts = 0
    _south_poles = _south_parts = _overlays = 0
    _south_wires = _ranch_overlay_parts = 0
    _nw_id = 0

    # --- NW ranch (649587211) carport + red vehicle, east side. Local +y
    # of ang~-90deg maps to world +x (east), local +x to world -y (south),
    # so the carport length runs N-S and depth E-W off the bbox east face.
    # SV: red vehicle parked under/beside the carport. ---
    _rpts = _bldg_pts(649587211)
    if _rpts:
        _rcx, _rcy, _rsx, _rsy, _rang = _footprint_box_params(_rpts)
        # Mirror Tier2 AF-074 ranch cap (15x11 when max>15) so carport +
        # ranch overlay below sit on the capped Tier2 body, not the
        # uncapped 17.0x27.4 footprint.
        if max(_rsx, _rsy) > 15:
            _rsx, _rsy = min(_rsx, 15.0), min(_rsy, 11.0)
        if math.hypot(_rcx - 1946.0, _rcy - 302.0) < 110.0 and _rcx < 1946.0 and _rcy > 302.0:
            _nw_id = 649587211
            _n0 = _nc_n[0]
            _cp_len, _cp_dep = 10.0, 5.5
            _ccx, _ccy = _loc(_rcx, _rcy, _rang, 0.0, _rsy / 2 + _cp_dep / 2 + 0.1)
            _cgz = sampler.sample(_ccx, _ccy) - 0.1
            _nc_box(_ccx, _ccy, _cgz + 2.55, _cp_len + 0.4, _cp_dep + 0.4, 0.14, _rang,
                    "trim_arch", "roof_metal", M_NC_CPROOF)          # roof slab
            for _plx in (-_cp_len / 2 + 0.3, _cp_len / 2 - 0.3):      # 2 posts, east edge
                _pxx, _pyy = _loc(_rcx, _rcy, _rang, _plx, _rsy / 2 + _cp_dep - 0.15)
                _nc_box(_pxx, _pyy, _cgz, 0.12, 0.12, 2.55, _rang,
                        "trim_arch", "siding_white", 1)
            _pbx, _pby = _loc(_rcx, _rcy, _rang, 0.0, _rsy / 2 + 0.14)
            _nc_box(_pbx, _pby, _cgz, _cp_len, 0.08, 2.4, _rang,
                    "trim_arch", "siding_gray", 1)                    # back panel
            _vgz = sampler.sample(_ccx, _ccy)
            _nc_box(_ccx, _ccy, _vgz + 0.32, 4.6, 1.75, 0.58, _rang,
                    "trim_arch", "brick_red", M_NC_RED)               # vehicle body
            _kbx, _kby = _loc(_rcx, _rcy, _rang, -0.25, _rsy / 2 + _cp_dep / 2 + 0.1)
            _nc_box(_kbx, _kby, _vgz + 0.88, 2.3, 1.6, 0.52, _rang,
                    "trim_roads", "asphalt_plain", M_NC_DARK)         # cab/glass
            for _wlx, _wly in ((-1.55, -0.85), (-1.55, 0.85), (1.55, -0.85), (1.55, 0.85)):
                _wwx, _wwy = _loc(_rcx, _rcy, _rang, _wlx, _rsy / 2 + _cp_dep / 2 + 0.1 + _wly)
                _nc_box(_wwx, _wwy, _vgz, 0.62, 0.24, 0.62, _rang,
                        "trim_roads", "asphalt_plain", M_NC_TIRE)     # wheels
            _carport_parts = _nc_n[0] - _n0

            # Round-15 ranch overlay, recomputed (boss-verified): the
            # Tier2 guard forces overlay-dependent ids (649587211) onto the
            # box ranch_house pool[0] - base 14x9, wall box 3.2, gable at
            # 3.2 with ridge 2.0 over roof foot 14.6x9.6 (skate_kit
            # build_tier2_archetypes), scaled (sx/14, sy/9, z x1). The old
            # raycast dims (wall 4.7 / ridge 2.9, measured when it built
            # as metal_barn) floated the slabs ~1.5 m and showed the black
            # atlas band. For 649587211: sx16.96 x sy27.36 ang-90.39deg ->
            # scale (1.211, 3.040), mass 16.96x27.36, roof foot 17.68x29.18
            # (14.6/9.6-scaled, AF-001 compensation), half-span 14.590.
            # Brick panels sit 0.07 m out (inner face), 0.12 thick, full
            # 3.2 wall height, on south (+x local) and east (+y local)
            # faces. East panel is split around the carport (roof
            # local-x +-5.2, back panel +-5.0): gap +-5.5 m local-x.
            _n0 = _nc_n[0]
            _mscx = max(0.4, min(3.5, _rsx / 14.0))
            _mscy = max(0.4, min(3.5, _rsy / 9.0))
            _msx, _msy = 14.0 * _mscx, 9.0 * _mscy
            _wall_h = 3.2
            _rz0 = _footprint_base_z(sampler, _rcx, _rcy, _msx, _msy, _rang)
            _off = 0.07 + 0.06  # inner face 0.07 out + half-thickness
            _spx, _spy = _loc(_rcx, _rcy, _rang, _msx / 2 + _off, 0.0)
            _nc_box(_spx, _spy, _rz0, 0.12, _msy, _wall_h, _rang,
                    "trim_arch", "brick_red", M_NC_BRICK)       # south panel
            _e_len = _msx / 2 - 5.5
            if _e_len > 0:
                for _esgn in (1.0, -1.0):
                    _epx, _epy = _loc(_rcx, _rcy, _rang,
                                      _esgn * (5.5 + _e_len / 2), _msy / 2 + _off)
                    _nc_box(_epx, _epy, _rz0, _e_len, 0.12, _wall_h, _rang,
                            "trim_arch", "brick_red", M_NC_BRICK)  # east, split
            # AF-009/AF-023 brown roof, TRUE ranch dims: two 0.08 slabs
            # pitched atan2(2.55, hy 14.590) = 9.9deg (true atlas pitch
            # atan2(2.0, hy) = 7.8deg; ridge raised +0.55 for the SV
            # gable read), eave nominal line at wall top (3.2). AF-023:
            # underside normal offset 0.12 -> 0.04 (centre offset
            # 0.04+half-thickness = 0.08), slab extended 0.5 m down-slope
            # beyond the eave + 1.0 m in x (0.5/end) so the overhang
            # covers the black atlas band from low angles. Python
            # clearance (101 samples along the atlas span vs atlas slope
            # wall3.2/ridge2.0): min vertical = 0.041 m at the eave, min
            # perpendicular = 0.040 m (both >= 0.03, no intersection;
            # beyond the atlas eave there is no atlas material).
            _roof_sx, _roof_sy, _ridge_h = 14.6 * _mscx, 9.6 * _mscy, 2.55
            _hy_r = _roof_sy / 2
            _pitch = math.atan2(_ridge_h, _hy_r)
            _slope = math.hypot(_hy_r, _ridge_h)
            _off_c = 0.08  # AF-023: centre offset (underside 0.08-0.04 = 0.04)
            for _ssgn in (1.0, -1.0):
                _tmp_s = MeshBuffer()
                _add_box(_tmp_s, 0.0, 0.0, 0.0, _roof_sx + 1.0, _slope + 0.5, 0.08,
                         "trim_arch", "roof_shingle", M_NC_RBROWN)
                _cth = math.cos(-_ssgn * _pitch)
                _sth = math.sin(-_ssgn * _pitch)
                _scy = _ssgn * (_hy_r / 2) + _ssgn * _ridge_h / _slope * _off_c
                _scz = _wall_h + _ridge_h / 2 + _hy_r / _slope * _off_c
                # AF-023: shift 0.25 down-slope (length +0.5) so the ridge
                # end is unchanged and the eave end overhangs 0.5 m.
                _scy += _ssgn * 0.25 * math.cos(_pitch)
                _scz -= 0.25 * math.sin(_pitch)
                _tmp_s.verts = [
                    (vx, _scy + vy * _cth - vz * _sth, _scz + vy * _sth + vz * _cth)
                    for vx, vy, vz in _tmp_s.verts]
                _append_transformed(detail, _tmp_s, (_rcx, _rcy, _rz0), _rang)
                _nc_n[0] += 1
            # AF-023 fascia/ridge recomputed to the extended slab: fascia
            # (0.18h x 0.10, length _roof_sx+1.0) centred on the extended
            # eave-tip centreline (abs local-y _hy_r+ridge/slope*_off_c+
            # 0.5*cos(pitch) = 15.10, centre-z _wall_h+hy/slope*_off_c-
            # 0.5*sin(pitch) = 3.19 rel. _rz0, bottom centre-0.09) +
            # ridge cap (0.25 x 0.12, length _roof_sx+1.0, bottom ridge
            # centreline-0.06 = 5.77 rel. _rz0), silhouette reads brown.
            _eave_y = _hy_r + _ridge_h / _slope * _off_c + 0.5 * math.cos(_pitch)
            _eave_zc = _wall_h + _hy_r / _slope * _off_c - 0.5 * math.sin(_pitch)
            for _fsgn in (1.0, -1.0):
                _fpx, _fpy = _loc(_rcx, _rcy, _rang, 0.0,
                                  _fsgn * (_eave_y + 0.05))
                _nc_box(_fpx, _fpy, _rz0 + _eave_zc - 0.09,
                        _roof_sx + 1.0, 0.10, 0.18,
                        _rang, "trim_arch", "roof_shingle", M_NC_RBROWN)
            _nc_box(_rcx, _rcy, _rz0 + _wall_h + _ridge_h + _hy_r / _slope * _off_c - 0.06,
                    _roof_sx + 1.0, 0.25, 0.12, _rang,
                    "trim_arch", "roof_shingle", M_NC_RBROWN)
            # AF-023 brown frieze band: 4 thin boxes (0.12 thick, bottom
            # _wall_h-0.5) perimeter at wall top covering the atlas black
            # band. Top computed per face from the slab underside line
            # (no gap/overlap >0.05): long (+-y) faces meet the underside
            # at their centre plane (h 0.66/0.68, gap <=0.011 across the
            # 0.12 thickness); gable (+-x) faces meet it at the eave
            # corner (h 0.54, atlas gable fills behind). A nominal h0.95
            # would top at 3.65, poking 0.21 m through the slab top
            # (3.44 at the +y frieze plane) - rejected by the <=0.05 rule.
            # +x/+y faces sit flush outside the brick panels (outer face
            # at mass+0.19, band centre +0.25); -x/-y at panel offset
            # (+0.13). Lengths wrap corners (+0.48), corners overlap.
            def _slab_under_z(_y_abs):
                return (_wall_h + _ridge_h * (1.0 - _y_abs / _hy_r)
                        + (_off_c - 0.04) / math.cos(_pitch))

            _fr_bot = _wall_h - 0.5
            for _flx, _fly, _fsx, _fsy, _ftop_y in (
                    (_msx / 2 + 0.25, 0.0, 0.12, _msy + 0.48, _hy_r),
                    (-(_msx / 2 + 0.13), 0.0, 0.12, _msy + 0.48, _hy_r),
                    (0.0, _msy / 2 + 0.25, _msx + 0.48, 0.12, _msy / 2 + 0.25),
                    (0.0, -(_msy / 2 + 0.13), _msx + 0.48, 0.12, _msy / 2 + 0.13)):
                _fr_h = _slab_under_z(_ftop_y) - _fr_bot
                _fbx, _fby = _loc(_rcx, _rcy, _rang, _flx, _fly)
                _nc_box(_fbx, _fby, _rz0 + _fr_bot, _fsx, _fsy, _fr_h,
                        _rang, "trim_arch", "roof_shingle", M_NC_RBROWN)
            _ranch_overlay_parts = _nc_n[0] - _n0

    # --- NW leaning pole + guy wire, far NW corner approx (1920,345).
    # Lean faked by stepping segment centres NW with height (tan8deg over
    # 9.5 m ~= 1.34 m top offset; _box_rot2 is plan-only). Guy wire stepped
    # boxes from pole top to a ground anchor block 12 m NW of the base. ---
    _ppx, _ppy = 1920.0, 345.0
    _ppgz = sampler.sample(_ppx, _ppy) - 0.2
    _lean = (-0.85, 0.53)
    _ln = math.hypot(*_lean)
    _lean = (_lean[0] / _ln, _lean[1] / _ln)
    _n0 = _nc_n[0]
    for _si in range(5):
        _off = 1.34 * _si / 4
        _nc_box(_ppx + _lean[0] * _off, _ppy + _lean[1] * _off, _ppgz + _si * 1.9,
                0.30, 0.30, 1.9, 0.0, "trim_arch", "wood_deck", 1)
    _topx, _topy = _ppx + _lean[0] * 1.34, _ppy + _lean[1] * 1.34
    _nc_box(_topx, _topy, _ppgz + 8.9, 1.8, 0.12, 0.14, 0.0,
            "trim_arch", "wood_deck", 1)                             # top crossarm
    _ax, _ay = _ppx + _lean[0] * 12.0, _ppy + _lean[1] * 12.0
    _agz = sampler.sample(_ax, _ay) - 0.1
    _nc_box(_ax, _ay, _agz, 0.7, 0.7, 0.5, math.atan2(_lean[1], _lean[0]),
            "trim_arch", "concrete_wall", 1)                         # anchor block
    _tz = _ppgz + 9.3
    _gz2 = _agz + 0.5
    _gang = math.atan2(_ay - _topy, _ax - _topx)
    _gseg = math.hypot(_ax - _topx, _ay - _topy) / 12.0
    for _gi in range(12):
        _t0, _t1 = _gi / 12.0, (_gi + 1) / 12.0
        _nc_box(_topx + (_ax - _topx) * (_t0 + _t1) / 2,
                _topy + (_ay - _topy) * (_t0 + _t1) / 2,
                _tz + (_gz2 - _tz) * (_t0 + _t1) / 2,
                _gseg + 0.05, 0.05, 0.05, _gang,
                "trim_roads", "asphalt_plain", M_NC_DARK)             # guy wire steps
    _lean_parts = _nc_n[0] - _n0

    # --- Co.55 south poles, both sides: way 7779002 (Lauderdale County
    # 55) from junction vertex southward, +/-8 m verge offset, every 38 m
    # from 25 m to ~200 m arc. Offsets computed from way pts at build
    # time; round-15 adds straight wires between top-crossarm tips. ---
    _co55 = _way_pts(7779002)
    if _co55:
        _jidx = min(range(len(_co55)),
                    key=lambda _i: math.hypot(_co55[_i][0] - 1949.4, _co55[_i][1] - 304.9))
        _south = list(reversed(_co55[: _jidx + 1]))   # junction -> south

        def _at_arc(pts, s_want):
            _acc = 0.0
            for _a, _b in zip(pts, pts[1:]):
                _seg = math.hypot(_b[0] - _a[0], _b[1] - _a[1])
                if _acc + _seg >= s_want and _seg > 1e-6:
                    _t = (s_want - _acc) / _seg
                    return (_a[0] + (_b[0] - _a[0]) * _t,
                            _a[1] + (_b[1] - _a[1]) * _t,
                            math.atan2(_b[1] - _a[1], _b[0] - _a[0]))
                _acc += _seg
            return None

        _n0 = _nc_n[0]
        _south_tips = {8.0: [[], []], -8.0: [[], []]}
        for _s_arc in (25.0, 63.0, 101.0, 139.0, 177.0):
            _sp = _at_arc(_south, _s_arc)
            if _sp is None:
                continue
            _sx2, _sy2, _sh = _sp
            _perpx, _perpy = -math.sin(_sh), math.cos(_sh)   # +perp = east of southward dir
            for _side in (8.0, -8.0):
                _ox, _oy = _sx2 + _perpx * _side, _sy2 + _perpy * _side
                _ogz = sampler.sample(_ox, _oy) - 0.2
                _nc_box(_ox, _oy, _ogz, 0.32, 0.32, 9.5, _sh,
                        "trim_arch", "wood_deck", 1)
                _nc_box(_ox, _oy, _ogz + 8.9, 2.4, 0.13, 0.15, _sh + math.pi / 2,
                        "trim_arch", "wood_deck", 1)
                _nc_box(_ox, _oy, _ogz + 8.1, 1.6, 0.12, 0.13, _sh + math.pi / 2,
                        "trim_arch", "wood_deck", 1)
                # Top crossarm (2.4 m at +8.9, sz 0.15) tips: +-1.2 along perp.
                for _ti, _tsgn in ((0, 1.0), (1, -1.0)):
                    _south_tips[_side][_ti].append(
                        (_ox + _perpx * 1.2 * _tsgn, _oy + _perpy * 1.2 * _tsgn,
                         _ogz + 8.975))
                _south_poles += 1
        _south_parts = _nc_n[0] - _n0
        # Round-15 wires: straight prisms between consecutive tips, same
        # side/sign (2 wires/side/gap = 16; sag skipped).
        for _side in (8.0, -8.0):
            for _ti in (0, 1):
                _tl = _south_tips[_side][_ti]
                for _wa, _wb in zip(_tl, _tl[1:]):
                    _nc_wire(_wa, _wb, M_NC_WIRE)
                    _south_wires += 1

    # --- Small blue sign, NE corner approx (1995,330), blank blue board
    # (illegible in SV — no text). Board width axis perpendicular to the
    # sign->pano sightline so a face reads toward (1945.9,302.4). ---
    _sgx, _sgy = 1995.0, 330.0
    _sggz = sampler.sample(_sgx, _sgy) - 0.1
    _sva = math.atan2(302.4 - _sgy, 1945.9 - _sgx)
    _n0 = _nc_n[0]
    _nc_box(_sgx, _sgy, _sggz, 0.09, 0.09, 2.4, 0.0,
            "trim_roads", "asphalt_plain", M_NC_DARK)
    _nc_box(_sgx, _sgy, _sggz + 1.55, 0.8, 0.06, 0.5, _sva + math.pi / 2,
            "trim_roads", "asphalt_plain", M_NC_BLUE)
    _sign_parts = _nc_n[0] - _n0

    # --- E/S white houses: additive dark gable overlay ONLY if baseline
    # massing is flat-roofed (retail/commercial/roof kinds). Recon kinds
    # are all "yes" -> Tier2 ranch pitched gable (roof_shingle) stands;
    # SV dark green/grey roof = atlas tile, acceptable, no overlay. ---
    for _hid in (649587209, 649587208, 649587588):
        _hb = _bldg(_hid)
        if _hb is None:
            continue
        if (_hb.get("kind") or "yes").lower() not in ("retail", "commercial", "industrial", "roof"):
            continue
        _hpts = _bldg_pts(_hid)
        _hcx, _hcy, _hsx, _hsy, _hang = _footprint_box_params(_hpts)
        _hz0 = _footprint_base_z(sampler, _hcx, _hcy, _hsx, _hsy, _hang)
        _tmp_h = MeshBuffer()
        _add_gable_roof(_tmp_h, 0.0, 0.0, 3.2, _hsx + 0.9, _hsy + 0.9,
                        min(2.6, min(_hsx, _hsy) * 0.25) + 0.35,
                        "trim_arch", "roof_shingle", M_NC_DROOF,
                        gable_mat_idx=M_NC_DROOF, gable_tile_id="roof_shingle")
        _append_transformed(detail, _tmp_h, (_hcx, _hcy, _hz0), _hang)
        _nc_n[0] += 1
        _overlays += 1

    mesh_buffer_to_object("NECorrProps_Details", detail, materials, col)
    return {"necorr_parts": _nc_n[0], "necorr_carport_parts": _carport_parts,
            "necorr_leanpole_parts": _lean_parts, "necorr_south_poles": _south_poles,
            "necorr_south_pole_parts": _south_parts, "necorr_south_wires": _south_wires,
            "necorr_ranch_overlay_parts": _ranch_overlay_parts,
            "necorr_sign_parts": _sign_parts,
            "necorr_house_overlays": _overlays, "nw_ranch_osm_id": _nw_id,
            "e_house_osm_id": 649587209, "s_house_osm_id": 649587209,
            "s_shed_osm_id": 649587208, "ne_outbuilding_osm_id": 649587588}


def build_stage_tlmids_roads(project_root: Path) -> dict[str, int]:
    """Turner Lindsey Rd mid-south stretch roads (SV pano
    ubbwv2Gc3bHOtsfMWU0F6g, audit_renders/sv_tlmids_yaw*): NO-OP by audit.

    Roads/drives/markings only. OSM (geo.latlon_to_meters, origin
    34.848307,-87.319506): single TL way 7774667 (residential, 128 pts,
    3900 m). Midpoint between TL688 pano (~(688,-826), chainage 456 m
    from the SE terminus) and the 1205 lot (chainage 1019 m) is chainage
    ~737 m at ~(415,-750), on segs 21-22 ((479,-771)->(385,-741)->
    (317,-720)). Stage-1 as built: the whole way is one FOCUS_RECT clip
    (avg_y 0.0 > -750) so classify_road_tier=tier1 but
    is_rural_turner_lindsey=True, giving the rural branch: width 6.2 m,
    build_tier2_road_mesh centre_tile="asphalt_double_yellow" (trim tile
    paints two solid faded-yellow lines, NO white edges - "Turner Lindsey
    has none"), shoulder_tile="asphalt_plain" (AF-012), ditch=True. That already
    matches SV in every yaw: solid double-yellow centreline, grass
    shoulders, no fog/edge lines, no gravel drive/pull-off/field track.
    No OSM service/track way within 80 m of the midpoint; nearest OSM
    buildings are 87-150 m away (their drives belong to other lot stages).
    Adding SWWest-pattern paint boxes would duplicate the tile and risk
    floating (no _paint_z/BVH needed when no boxes are emitted), so this
    stage intentionally adds nothing; the single distant pole W is the
    props agent's. Idempotent: stale TLMidsRoads_* objects are removed.
    """
    for obj in list(bpy.data.objects):
        if obj.name.startswith("TLMidsRoads_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    return {"tlmids_yellow_segments": 0, "tlmids_edge_segments": 0,
            "tlmids_driveway_segments": 0}


# --- TLMids terrain stage (Turner Lindsey Rd mid-south straight, pano
# ubbwv2Gc3bHOtsfMWU0F6g, sv_tlmids_yaw*; phase 1) ---
def build_stage_tlmids_terrain(project_root: Path) -> dict[str, int]:
    """Turner Lindsey mid-south terrain+vegetation at the TRUE TLmids
    pano (-235.8,-581.6), on TL way 7774667 seg34-35, 1.6 m off the
    centreline (boss-resolved panoid; audit_renders/sv_tlmids_yaw*).
    Terrain/vegetation only - no roads, buildings, props or poles
    (other stages own those).

    SV facts per yaw (0=N,90=E,180=S,270=W): yaw0/45 N/NE open pasture,
    continuous FAR treeline at the north field edge + 2 tall pines
    centre-right; yaw90 E road uphill, open pastures both sides; yaw135
    SE open pasture, isolated 2-tree+small-conifer cluster mid-right at
    the field edge, dense woods far right; yaw180 S dense CLOSE woods
    centre/right, open SE field left; yaw225 SW dense close woods ahead;
    yaw270 W woods close along the SOUTH verge, open north pasture right
    + distant specimens + far treeline; yaw315 NW open pasture right,
    far N treeline. So the north pasture stays OPEN (nothing
    mid-field); planting is only the far north treeline edge, the south
    close-woods edge + edge shrubs, the isolated SE field-edge cluster,
    and 2 far-west specimens on the south verge only (north pasture
    open). Count honest: 14 trees + 2 shrubs.

    Placement verified in python (geo.latlon_to_meters vs
    data/rogersville_osm.json origin 34.848307,-87.319506;
    _footprint_box_params building centres; ElevationSampler vs
    data/rogersville_elevation.json): every centre >100 m from the
    nearest building centroid (min 123.7 m, N_EOak vs 649225167) and
    >8 m from the TL centreline (min 9.7 m, the W_Oak1/W_Oak2 south-verge
    specimens ~10 m off seg38/39); centres >=20.1 m apart. Heights
    sampled at all 16 centres: min centre-z minus nearest-centreline
    sampler-z is -0.86 m (W_Oak2), i.e. none below local road level
    minus 1.0 m drainage allowance. WET SPOT deliberately unplanted
    near the true pano: the SE hollow (bearing ~120-155deg, y-620..-670
    east of x-200) sits 1.1-5.0 m below the nearest road sampler, the
    strip y-615..-620 south of the road is below -1.0 m at every x,
    and the SW verge dip west of the pano falls to -1.5..-4.0 m beyond
    ~12 m south of the centreline. The SE cluster therefore sits on
    the dry southern rise at bearing 160-170deg (field edge, margins
    -0.66..+2.56 m), the south row on the dry rims (y-605/-610 east,
    y-625/-630 west), and the west specimens at a 10 m verge offset.
    Idempotent via TLMidsTerr_.
    """
    cols = ensure_collections()
    _, _, sampler = _load_project_data(project_root)
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("TLMidsTerr_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    _n_trees = [0]

    def _tlm_tree(proto_name, tx, ty, rot_z, tscale, label):
        # Linked-duplicate pattern (NECorr/SWLedg): copies inherit the
        # hidden template flags, restored explicitly below.
        if proto_name in ("pine_2", "dark_cypress") and _near_pano(tx, ty, 60.0):
            proto_name = "gothic_oak"  # R31 #3: missed source (see _ra_tree)
        proto = bpy.data.objects.get(proto_name)
        if proto is None or proto.type != "MESH":
            return
        dup = proto.copy()
        dup.name = f"TLMidsTerr_{label}"
        col.objects.link(dup)
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        # R21 scale-down: trees x0.62 (literal tables/loops 2.2-4.0 -> 1.36-2.48).
        dup.scale = (tscale[0] * 0.62, tscale[1] * 0.62, tscale[2] * 0.62)
        _n_trees[0] += 1

    def _tlm_bush(proto_name, tx, ty, rot_z, tscale, label, sink=0.1):
        # AF-005: dome spheres -> bush prototypes. Linked-duplicate
        # pattern of _tlm_tree (silently skips a missing template;
        # returns False then so callers count honestly). proc_bush_a is
        # a joined single mesh (see _build_procedural_tree_templates),
        # so .copy() needs no child handling.
        proto = bpy.data.objects.get(proto_name)
        if proto is None or proto.type != "MESH":
            return False
        dup = proto.copy()
        dup.name = f"TLMidsTerr_{label}"
        col.objects.link(dup)
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = (tx, ty, sampler.sample(tx, ty) - sink)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        return True

    # --- Far north treeline edge (90-140 m N of the true pano,
    # y-445..-465, x-318..-158; pasture between road and this row stays
    # open per SV yaw0/45/315): 4 oaks (scale 2.6-3.0) + commons
    # (AF-013 r17: N_Pine1 dark_cypress at (-218,-445) scale 3.2 read
    # as the TL0 foreground toy pine centre-left -> common_2 same spot/
    # scale; no conifer <100 m from the TL pano remains - nearest are
    # N_Row2 cypresses 107.7-129.9 m and S_Row2_4 103.8 m, back rows). ---
    for _tx, _ty, _rot, _ws, _lab in ((-318.0, -465.0, 1.8, 3.4, "N_WOak"),
                                     (-278.0, -452.0, 0.6, 3.6, "N_Oak1"),
                                     (-208.0, -462.0, 2.6, 3.8, "N_Oak2"),
                                     (-158.0, -445.0, 1.2, 3.8, "N_EOak")):
        _tlm_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    _tlm_tree("common_2", -218.0, -445.0, 0.9, (3.2, 3.2, 3.46), "N_Common2")
    _tlm_tree("common_2", -178.0, -450.0, 2.2, (2.8, 2.8, 3.02), "N_Common1")

    # --- South close woods edge (SV yaw180 centre/right, 225, 270 left:
    # dense woods 25-45 m S/SW of the pano/road): 3 oaks (scale 2.5-2.9)
    # on the dry rims either side of the wet y-615..-620 strip. ---
    for _tx, _ty, _rot, _ws, _lab in ((-280.0, -628.0, 1.4, 3.2, "S_Oak1"),
                                     (-235.0, -625.0, 2.9, 3.4, "S_Oak2"),
                                     (-185.0, -610.0, 0.5, 3.4, "S_Oak3")):
        _tlm_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)

    # --- SE field-edge isolated cluster (SV yaw135 mid-right: bearing
    # 160-170deg, 70-100 m SE, on the dry southern rise - the
    # bearing120-155deg hollow is the wet spot, deliberately
    # unplanted): 2 oaks + 1 common_2 (AF-013: was a scale-2.2 cypress
    # specimen), all scale 2.2; the SE pasture itself stays open. ---
    _tlm_tree("gothic_oak", -212.0, -647.0, 2.4, (2.2, 2.2, 2.38), "SE_Oak1")
    _tlm_tree("gothic_oak", -202.0, -676.0, 1.1, (2.2, 2.2, 2.38), "SE_Oak2")
    _tlm_tree("common_2", -221.0, -665.0, 0.7, (2.2, 2.2, 2.38), "SE_Common1")

    # --- Far-west specimens on the SOUTH verge only (SV yaw270: woods
    # close along the south verge; north pasture stays open): 2 oaks
    # (scale 2.3) ~10 m south of the centreline at seg38/39, 69/94 m W
    # of the pano - the dip beyond ~12 m south is the wet verge,
    # unplanted. ---
    for _tx, _ty, _rot, _ws, _lab in ((-305.0, -583.0, 1.7, 2.3, "W_Oak1"),
                                     (-330.0, -577.0, 2.8, 2.3, "W_Oak2")):
        _tlm_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)

    # --- South woods-edge shrubs (SV yaw225/270 edge bushes): 2 bushes
    # in front of the south oak row on the dry y-605 rim (AF-005: were
    # r1.2-1.3 spheres). No verge/weed planting along the open north
    # pasture verge (SV mowed/open). ---
    _tl_edge_bushes = 0
    for _proto_b, _sx, _sy, _srot, _sws, _lab in (
            ("bush_1", -215.0, -605.0, 0.5, 1.8, "BushS1"),
            ("proc_bush_a", -165.0, -605.0, 1.7, 2.0, "BushS2")):
        if _tlm_bush(_proto_b, _sx, _sy, _srot, (_sws, _sws, _sws), _lab):
            _tl_edge_bushes += 1

    # --- Render-slot densify (boss loop): first-pass rows read as isolated
    # trees at lens18 vs SV continuous treelines. Python-verified vs OSM
    # TL centreline + buildings + sampler: north infill >=112 m off road,
    # >=109 m off buildings, crest z +5..+11 over pano; south infill/row2
    # >=31 m off road on dry rims (dz -0.8..+4.8); west south-verge row
    # >=22 m off centreline. Diagnostic-slot correction (17:13 render):
    # the r6.5-7.5 canopy GROUND BALLS read as a row of green balls, not a
    # treeline - replaced by staggered second ROWS of oak/cypress
    # prototypes (scale 2.6-3.2) only; no spheres as treeline. Row2 north
    # y-474 python-verified: sampler -2.6..-7.3 (crest +4.5..+9 over pano),
    # road >=94 m, building edges >=95 m; south row2 road >=45 m. ---
    for _tx, _ty, _rot, _ws, _lab in ((-298.0, -458.0, 2.1, 3.8, "N_Infill1"),
                                      (-258.0, -456.0, 0.4, 4.0, "N_Infill2"),
                                      (-228.0, -460.0, 1.7, 3.8, "N_Infill3"),
                                      (-188.0, -458.0, 2.8, 3.6, "N_Infill4"),
                                      (-140.0, -452.0, 1.1, 3.2, "N_Infill5")):
        _tlm_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    for _tx, _ty, _rot, _ws, _lab in ((-258.0, -626.0, 0.8, 3.4, "S_Infill1"),
                                      (-210.0, -618.0, 2.3, 3.2, "S_Infill2"),
                                      (-265.0, -648.0, 1.5, 3.4, "S_Row2a"),
                                      (-215.0, -645.0, 2.9, 3.2, "S_Row2b"),
                                      (-160.0, -632.0, 0.6, 3.4, "S_Row2c")):
        _tlm_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    for _tx, _ty, _rot, _ws, _lab in ((-280.0, -600.0, 1.9, 3.2, "W_South1"),
                                      (-320.0, -606.0, 0.5, 3.4, "W_South2"),
                                      (-360.0, -612.0, 2.5, 3.4, "W_South3"),
                                      (-405.0, -618.0, 1.3, 3.6, "W_South4")):
        _tlm_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    # Close south row (python: road >=16 m, buildings >=160 m, dz -1.8..+3.5
    # vs pano) - SV yaw180 woods are CLOSE (25-45 m), first-pass rows sat
    # 45-90 m out and read as isolated trees on a bare hill.
    for _tx, _ty, _rot, _ws, _lab in ((-252.0, -610.0, 0.7, 3.4, "S_Close1"),
                                      (-218.0, -614.0, 2.0, 3.4, "S_Close2"),
                                      (-188.0, -606.0, 1.2, 3.2, "S_Close3")):
        _tlm_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    _n_row2 = 0
    # AF-026: pine/cypress ban <250 m from TLmids pano (-235.8,-581.6):
    # replaced slots cycle this broadleaf rotation at the same scale.
    _af026_rot = ("gothic_oak", "common_2", "birch_1", "common_3")
    _af026_n = [0]
    for _cx in range(-306, -124, 11):  # R21 densify: 13 m -> 11 m pitch (15 -> 17 trees)
        if _n_row2 % 3 == 2:  # AF-026: was dark_cypress (108-130 m)
            _proto = _af026_rot[_af026_n[0] % 4]
            _af026_n[0] += 1
        else:
            _proto = "gothic_oak"
        _ws = 3.4 + 0.3 * (_n_row2 % 3)
        _zs = _ws * 1.08
        _tlm_tree(_proto, float(_cx), -474.0, 0.5 + 0.7 * (_n_row2 % 4),
                  (_ws, _ws, _zs), f"N_Row2_{_n_row2 + 1}")
        _n_row2 += 1
    for _si2, (_cx, _cy) in enumerate(((-290, -640), (-240, -642), (-190, -640),
                                       (-335, -612), (-385, -618))):
        # AF-013: idx1 (-240,-642) sits 60 m from the pano (<80) -> common_2.
        # AF-026: idx3 (-335,-612, 103.8 m) was cypress -> broadleaf rotation.
        if _si2 == 3:
            _proto = _af026_rot[_af026_n[0] % 4]
            _af026_n[0] += 1
        else:
            _proto = "gothic_oak" if _si2 % 2 == 0 else "common_2"
        _ws = 3.4 + 0.2 * (_si2 % 3)
        _zs = _ws * 1.08
        _tlm_tree(_proto, float(_cx), float(_cy), 1.1 + 0.6 * _si2,
                  (_ws, _ws, _zs), f"S_Row2_{_si2 + 1}")

    # Centre-close south oak + understory (python: (-238,-614) road 31 m,
    # buildings 207 m) - yaw180 centre gap between S_Close1/2 showed bare
    # hill through trunk zone; AF-005: the r3.8/r4.2 dome spheres here
    # (and at W_South tree bases) become bush prototypes at the same
    # x,y, scales 1.6-2.4 rotating bush_1/bush_2/proc_bush_a.
    _tlm_tree("gothic_oak", -238.0, -614.0, 1.6, (3.6, 3.6, 3.89), "S_Close0")
    _tl_us = 0
    _tl_s_bushes = 0
    _tl_w_bushes = 0
    for _ux2 in range(-275, -184, 11):
        _proto_b = ("bush_1", "bush_2", "proc_bush_a")[_tl_us % 3]
        _ws_b = (1.6, 1.9, 2.2, 2.4, 1.8, 2.1, 2.3, 1.7)[_tl_us % 8]
        if _tlm_bush(_proto_b, float(_ux2), -618.0, 0.4 + 0.6 * (_tl_us % 5),
                     (_ws_b, _ws_b, _ws_b), f"S_Bush{_tl_us + 1}"):
            _tl_s_bushes += 1
        _tl_us += 1
    for _wx2, _wy2 in ((-280.0, -600.0), (-320.0, -606.0), (-360.0, -612.0),
                       (-405.0, -618.0)):
        _proto_b = ("bush_1", "bush_2", "proc_bush_a")[_tl_us % 3]
        _ws_b = (1.6, 1.9, 2.2, 2.4, 1.8, 2.1, 2.3, 1.7)[_tl_us % 8]
        if _tlm_bush(_proto_b, _wx2, _wy2, 0.4 + 0.6 * (_tl_us % 5),
                     (_ws_b, _ws_b, _ws_b), f"W_Bush{_tl_us + 1}"):
            _tl_w_bushes += 1
        _tl_us += 1

    # AF-007 density (python vs OSM TL centreline + building footprint
    # edges + sampler: north row roads >=129 m, bldg edges >=110 m,
    # existing centres >=31 m; south deepen roads >=76 m, bldg edges
    # >=206 m, existing centres >=14.9 m, dry-rim margin sampler minus
    # nearest TL-road sampler +4.0..+7.6 m, i.e. above the -1.0 m
    # drainage allowance; x>-220 in the y-645..-665 band failed that
    # margin (-1.2..-5.2) and was not planted). No conifers added.
    _af007_before = _n_trees[0]
    for _ti7, (_proto7, _tx, _ty, _rot, _ws) in enumerate((
            ("gothic_oak", -330.0, -415.0, 0.7, 3.1),
            ("common_2", -300.0, -420.0, 2.0, 3.3),
            ("birch_1", -260.0, -410.0, 1.2, 3.0),
            ("gothic_oak", -220.0, -415.0, 2.6, 3.4),
            ("common_2", -180.0, -410.0, 0.5, 3.2),
            ("birch_1", -150.0, -415.0, 1.8, 3.0))):
        _tlm_tree(_proto7, _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), f"N_AF007_{_ti7 + 1}")
    _af007_tln = _n_trees[0] - _af007_before
    _af007_before = _n_trees[0]
    for _ti7, (_tx, _ty, _rot, _ws) in enumerate((
            (-295.0, -655.0, 0.9, 2.9), (-275.0, -665.0, 2.1, 3.1),
            (-255.0, -660.0, 1.4, 3.2), (-235.0, -660.0, 2.8, 2.8))):
        _tlm_tree("gothic_oak", _tx, _ty, _rot, (_ws, _ws, _ws * 1.08),
                  f"S_Deepen{_ti7 + 1}")
    _af007_tls = _n_trees[0] - _af007_before

    # --- AF-013 r17 canopy-wall closure (python vs ALL OSM road
    # centrelines + building footprint edges + sampler drainage
    # (sampler minus nearest TL centreline sampler, allowance -1.0 m)
    # + existing TLMidsTerr centres incl. loop rows: north mid row
    # roads >=116 m, bldg edges >=87 m, existing centres >=15.0 m,
    # drainage +0.23..+13.63 m; south woods roads >=61 m, bldg edges
    # >=225 m, existing centres >=7.8 m, drainage +3.39..+9.30 m
    # (dry rim only - x>-260 in the y-640..-675 band failed drainage
    # and was not planted); north base bushes roads >=113 m, bldg
    # edges >=96 m, drainage -0.40..+13.91 m). North mid row y-435
    # sits between front row y-445..-465 and AF-007 row y-410..-420,
    # 8 broadleaf scale 3.2-3.6; south +6 broadleaf scale 3.0-3.3
    # zigzag y-642..-672. Base bush row: bush_2 scale 1.8-2.2 at
    # y-440 step 7 x-322..-140 (pano side of the front row base;
    # >=5.4 m from the new mid trees). No conifers added. ---
    _af013_before = _n_trees[0]
    for _proto13, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", -325.0, -435.0, 0.7, 3.2, "AF013_NMid1"),
            ("common_2", -310.0, -435.0, 2.0, 3.4, "AF013_NMid2"),
            ("birch_1", -295.0, -435.0, 1.2, 3.3, "AF013_NMid3"),
            ("common_3", -265.0, -435.0, 2.6, 3.6, "AF013_NMid4"),
            ("gothic_oak", -235.0, -435.0, 0.5, 3.2, "AF013_NMid5"),
            ("common_2", -205.0, -435.0, 1.8, 3.5, "AF013_NMid6"),
            ("birch_1", -175.0, -435.0, 2.3, 3.4, "AF013_NMid7"),
            ("common_3", -145.0, -435.0, 0.9, 3.6, "AF013_NMid8")):
        _tlm_tree(_proto13, _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    _af013_tln = _n_trees[0] - _af013_before
    _af013_before = _n_trees[0]
    for _proto13, _tx, _ty, _rot, _ws, _lab in (
            ("gothic_oak", -360.0, -642.0, 0.9, 3.0, "AF013_S1"),
            ("common_2", -340.0, -652.0, 2.1, 3.2, "AF013_S2"),
            ("birch_1", -320.0, -662.0, 1.4, 3.1, "AF013_S3"),
            ("common_3", -300.0, -672.0, 2.8, 3.3, "AF013_S4"),
            ("gothic_oak", -280.0, -652.0, 0.6, 3.3, "AF013_S5"),
            ("common_2", -260.0, -642.0, 1.9, 3.0, "AF013_S6")):
        _tlm_tree(_proto13, _tx, _ty, _rot, (_ws, _ws, _ws * 1.08), _lab)
    _af013_tls = _n_trees[0] - _af013_before
    _af013_tl_bushes = 0
    for _bi13, _bx13 in enumerate(range(-322, -139, 7)):
        _bws13 = (2.2, 2.4, 2.6, 2.3, 2.5)[_bi13 % 5]  # AF-022: was 1.8-2.2
        if _tlm_bush("bush_2", float(_bx13), -440.0, 0.4 + 0.6 * (_bi13 % 5),
                     (_bws13, _bws13, _bws13), f"AF013_NBase{_bi13 + 1}", sink=0.6):  # AF-022: was sink 0.1
            _af013_tl_bushes += 1

    return {"trees": _n_trees[0], "north_oaks": 4, "north_pines": 0,
            "north_common": 2,
            "south_oaks": 3, "se_oaks": 2, "se_cypress": 0, "se_common": 1,
            "west_oaks": 2, "edge_bushes": _tl_edge_bushes,
            "north_infill_oaks": 5,
            "south_infill_oaks": 5, "west_south_oaks": 4,
            "north_row2_trees": _n_row2, "south_row2_trees": 5,
            "south_close_oaks": 4, "south_understory_bushes": _tl_s_bushes,
            "west_understory_bushes": _tl_w_bushes,
            "af007_north_row_trees": _af007_tln,
            "af007_south_deepen_trees": _af007_tls,
            "af013_north_mid_trees": _af013_tln,
            "af013_south_trees": _af013_tls,
            "af013_north_base_bushes": _af013_tl_bushes,
            "af026_replaced": _af026_n[0],
            "bushes": _tl_edge_bushes + _tl_s_bushes + _tl_w_bushes + _af013_tl_bushes}


def build_stage_tlmids_props(project_root: Path) -> dict[str, int]:
    """Turner Lindsey Rd mid-south props (SV pano ubbwv2Gc3bHOtsfMWU0F6g,
    audit_renders/sv_tlmids_yaw*): ONE utility pole W only. Buildings/
    props only — no roads (Roads stage), no vegetation (Terrain stage).
    Idempotent via TLMidsProps_. _box cz = BASE z (SWWest pattern).

    SV per yaw (0=N,90=E,180=S,270=W): yaw0 N pasture+far treeline, no
    structure (faint E-W wires top-left); yaw45 NE pasture, tiny distant
    white specks at right horizon (= east cluster 250 m+ E, below);
    yaw90 E road to crest, distant houses/barn specks right of road +
    thin far pole top above crest trees centre (E pole line 250 m+,
    top only — not locatable, not built); yaw135 SE pasture, same
    distant specks centre-left horizon; yaw180/225 S/SW close woods,
    nothing; yaw270 W road to bend tree-tunnel, ONE clear pole right
    in pasture at x~0.77; yaw315 NW same pole near centre x~0.36 in
    front of a lone tree cluster, wires running E along the road.
    NO mailbox, sign or fence legible in any yaw (verges are tall
    weeds) — none built.

    OSM recon (latlon_to_meters + _footprint_box_params; origin
    34.848307,-87.319506; TL way 7774667, 3900 m). This stretch is the
    long building-free gap: nearest buildings to the road are east
    cluster 649225166 c(-41.1,-539.1) 37.9x17.2 ang-3.9deg (~199 m E of
    true pano, the yaw90/135 horizon specks), 649225163 c(15.1,-569.1)
    17.8x21.3, 649225128 c(83.7,-574.1) 17.2x22.0, and north cluster
    649586134 c(19.7,418.4) ~990 m N past the bend (never visible).
    Visible specks are 250 m+ away, massing not assessable; all kind
    "yes" (pitched archetype stands) — no overlay (guard below fires
    only on retail/commercial/industrial/roof kinds).

    Pole math (corrected): TRUE pano is (-235.8,-581.6), on TL way
    7774667 seg34-35 (~1.5 m off centreline). The predecessor pole at
    (-362.4,-541.7) was derived from a wrong pano at (-317.5,-570.0):
    ~132 m from the true pano at bearing ~287deg. Bearing transfers
    (yaw270 x~0.77, yaw315 x~0.36 => ~298deg, NECorr fov90) but
    distance does not: ~50 m by apparent height. Code computes
    pano + 50 m at 298deg (dx=sin, dy=cos; N=+y, E=+x) = ray point
    (-279.9,-558.1), then snaps to >=7 m off the TL centreline on
    the north/west verge if that ray lands on the road (it does not:
    ~18.9 m north of seg37 centreline, so no snap fires).
    Crossarms perpendicular to the road.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _tm_wood = _make_solid_material("Mat_TLMids_WoodPole", (0.30, 0.21, 0.13, 1.0), 0.9)
    _tm_droof = _make_solid_material("Mat_TLMids_RoofDark", (0.16, 0.15, 0.14, 1.0), 0.85)
    M_TM_WOOD = len(materials); materials.append(_tm_wood)
    M_TM_DROOF = len(materials); materials.append(_tm_droof)
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("TLMidsProps_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()
    _tm_n = [0]

    def _tm_box(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)
        _tm_n[0] += 1

    def _bldg(bid):
        for b in osm["buildings"]:
            if int(b.get("id", -1)) == bid:
                return b
        return None

    def _bldg_pts(bid):
        b = _bldg(bid)
        return ([latlon_to_meters(c[0], c[1], lat0, lon0) for c in b["coords"]]
                if b else [])

    _pole_parts = _overlays = 0
    _pole_xy = (0.0, 0.0)

    # --- The one W pole: TRUE pano (-235.8,-581.6) on way 7774667
    # seg34-35 + 50 m at bearing 298deg (dx=sin, dy=cos). Snap to
    # >=7 m off the TL centreline on the north/west verge only if the
    # ray lands on the road. Crossarms only (wires skipped,
    # NECorr/US-72 hero precedent). ---
    _pano = (-235.8, -581.6)
    _bearing = math.radians(298.0)
    _ox = _pano[0] + 50.0 * math.sin(_bearing)
    _oy = _pano[1] + 50.0 * math.cos(_bearing)
    _sh = _bearing  # fallback heading if the TL way is absent
    _tl = []
    for r in osm["roads"]:
        if int(r.get("id", -1)) == 7774667:
            _tl = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
            break
    if _tl:
        _best = None  # (dist, seg_i, closest_x, closest_y, heading)
        for _i, (_a, _b) in enumerate(zip(_tl, _tl[1:])):
            _dx, _dy = _b[0] - _a[0], _b[1] - _a[1]
            _l2 = _dx * _dx + _dy * _dy
            _t = 0.0 if _l2 <= 1e-12 else max(
                0.0, min(1.0, ((_ox - _a[0]) * _dx + (_oy - _a[1]) * _dy) / _l2))
            _cx, _cy = _a[0] + _t * _dx, _a[1] + _t * _dy
            _d = math.hypot(_ox - _cx, _oy - _cy)
            if _best is None or _d < _best[0]:
                _best = (_d, _i, _cx, _cy, math.atan2(_dy, _dx))
        if _best is not None:
            _clr, _seg_i, _cx, _cy, _sh = _best
            if _clr < 7.0:  # on the road: push to 7 m on the N/W verge
                _perpx, _perpy = -math.sin(_sh), math.cos(_sh)
                if _perpx * -0.7071 + _perpy * 0.7071 < 0:  # NW = (-x,+y)
                    _perpx, _perpy = -_perpx, -_perpy
                _ox, _oy = _cx + _perpx * 7.0, _cy + _perpy * 7.0
    _pole_xy = (_ox, _oy)
    _ogz = sampler.sample(_ox, _oy) - 0.2
    _n0 = _tm_n[0]
    _tm_box(_ox, _oy, _ogz, 0.32, 0.32, 9.5, _sh,
            "trim_arch", "wood_deck", M_TM_WOOD)
    _tm_box(_ox, _oy, _ogz + 8.9, 2.4, 0.13, 0.15, _sh + math.pi / 2,
            "trim_arch", "wood_deck", M_TM_WOOD)
    _tm_box(_ox, _oy, _ogz + 8.1, 1.6, 0.12, 0.13, _sh + math.pi / 2,
            "trim_arch", "wood_deck", M_TM_WOOD)
    _pole_parts = _tm_n[0] - _n0

    # --- Distant east/north clusters: additive dark gable overlay ONLY
    # if baseline massing is flat-roofed (retail/commercial/roof kinds).
    # Recon kinds are all "yes" -> pitched gable stands, no overlay. ---
    for _hid in (649225166, 649225163, 649225128, 649586134):
        _hb = _bldg(_hid)
        if _hb is None:
            continue
        if (_hb.get("kind") or "yes").lower() not in ("retail", "commercial", "industrial", "roof"):
            continue
        _hpts = _bldg_pts(_hid)
        _hcx, _hcy, _hsx, _hsy, _hang = _footprint_box_params(_hpts)
        _hz0 = _footprint_base_z(sampler, _hcx, _hcy, _hsx, _hsy, _hang)
        _tmp_h = MeshBuffer()
        _add_gable_roof(_tmp_h, 0.0, 0.0, 3.2, _hsx + 0.9, _hsy + 0.9,
                        min(2.6, min(_hsx, _hsy) * 0.25) + 0.35,
                        "trim_arch", "roof_shingle", M_TM_DROOF,
                        gable_mat_idx=M_TM_DROOF, gable_tile_id="roof_shingle")
        _append_transformed(detail, _tmp_h, (_hcx, _hcy, _hz0), _hang)
        _tm_n[0] += 1
        _overlays += 1

    mesh_buffer_to_object("TLMidsProps_Details", detail, materials, col)
    return {"tlmids_parts": _tm_n[0], "tlmids_poles": 1 if _pole_parts else 0,
            "tlmids_pole_parts": _pole_parts, "tlmids_house_overlays": _overlays,
            "tlmids_pole_x": round(_pole_xy[0], 1), "tlmids_pole_y": round(_pole_xy[1], 1),
            "tlmids_pole_road_osm_id": 7774667,
            "e_house_osm_id": 649225166, "ne_house_osm_id": 649586134}


# --- AF-001 NEcorr white-house recolor/redesign (docs/ASSET_FEEDBACK.md) ---
def build_stage_necorr_whitehouse_fix(project_root: Path) -> dict[str, int]:
    """AF-001: OSM 649587209 white house (critic round15 yaw90, 4/10).

    Params recomputed at build time via _footprint_box_params, then the
    Tier2 ranch_house scaling of build_stage_necorr_props' ranch overlay
    (sx/14, sy/9, z x1): wall 3.2 m, roof foot 14.6/9.6-scaled, ridge 2.0
    along local-x. Current OSM: c(1985.9,287.4) 17.6x15.5 ang177.5deg ->
    scale (1.259,1.719), mass 17.63x15.47, roof 18.39x16.50, half-span
    8.25, pitch 13.6deg, slope 8.49. At this angle local +x points
    world-west, so the hedge/pano-facing west face is the local +x gable
    end (sign derived from cos(ang), not assumed). The ranch wall tile
    (window_residential) is a repeating atlas texture with no discrete
    window layout, hence evenly spaced fallback panels. Hedge row
    (x1974.8, y281.5..295) untouched; window bottoms at 1.5 m above the
    house base clear the ~1.0 m hedge tops. AF-008: roof slabs lightened
    to (0.32,0.38,0.31) (+0.12 raise kept) and a white siding panel added
    on the west face under the windows/door. AF-014: slabs lightened
    further to (0.42,0.48,0.40) and thin gable-prism panels (inner face
    +0.06 out from the roof ends at local-x +-(18.39/2)) cover the
    near-black atlas gable triangles. Idempotent via AF001_.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _af_roof = _make_solid_material("Mat_AF001_RoofGreenGrey", (0.42, 0.48, 0.40, 1.0), 0.85)
    _af_win = _make_solid_material("Mat_AF001_WindowDark", (0.05, 0.07, 0.10, 1.0), 0.4)
    _af_siding = _make_solid_material("Mat_AF001_SidingWhite", (0.82, 0.81, 0.76, 1.0), 0.85)
    M_AF_ROOF = len(materials); materials.append(_af_roof)
    M_AF_WIN = len(materials); materials.append(_af_win)
    M_AF_SIDING = len(materials); materials.append(_af_siding)
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("AF001_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    _b = None
    for b in osm["buildings"]:
        if int(b.get("id", -1)) == 649587209:
            _b = b
            break
    if _b is None:
        return {"af001_parts": 0, "af001_roof_slabs": 0, "af001_gable_panels": 0, "af001_window_panels": 0,
                "af001_door_panels": 0, "af001_siding_panels": 0, "af001_south_windows": 0,
                "af001_dup_siding_panels": 0, "af001_dup_window_panels": 0,
                "af001_dup_door_panels": 0,
                "af001_osm_id": 649587209}
    _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
    _cx, _cy, _sx, _sy, _ang = _footprint_box_params(_pts)
    # Mirror Tier2 AF-074 ranch cap (15x11 when max>15; this house is
    # 17.6x15.5) so roof/window overlays sit on the capped Tier2 body.
    if max(_sx, _sy) > 15:
        _sx, _sy = min(_sx, 15.0), min(_sy, 11.0)
    _scx = max(0.4, min(3.5, _sx / 14.0))
    _scy = max(0.4, min(3.5, _sy / 9.0))
    _msx, _msy = 14.0 * _scx, 9.0 * _scy
    _wall_h = 3.2
    _rz0 = _footprint_base_z(sampler, _cx, _cy, _msx, _msy, _ang)

    def _loc(lx, ly):
        return (_cx + lx * math.cos(_ang) - ly * math.sin(_ang),
                _cy + lx * math.sin(_ang) + ly * math.cos(_ang))

    detail = MeshBuffer()
    _n = [0]

    def _box(lx, ly, z_off, sx, sy, sz, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, "trim_arch", tile, mat_idx)
        _wx, _wy = _loc(lx, ly)
        _append_transformed(detail, tmp, (_wx, _wy, _rz0 + z_off), _ang)
        _n[0] += 1

    # Roof: 2 slabs pitched to the existing slope, underside 0.12 m above
    # it along the normal (centre offset 0.12 + half the 0.08 slab).
    _roof_sx, _roof_sy, _ridge_h = 14.6 * _scx, 9.6 * _scy, 2.0
    _hy = _roof_sy / 2
    _pitch = math.atan2(_ridge_h, _hy)
    _slope = math.hypot(_hy, _ridge_h)
    _off = 0.12 + 0.04
    for _ssgn in (1.0, -1.0):
        _tmp_s = MeshBuffer()
        _add_box(_tmp_s, 0.0, 0.0, 0.0, _roof_sx, _slope, 0.08,
                 "trim_arch", "roof_shingle", M_AF_ROOF)
        _cth = math.cos(-_ssgn * _pitch)
        _sth = math.sin(-_ssgn * _pitch)
        _slab_y = _ssgn * (_hy / 2) + _ssgn * _ridge_h / _slope * _off
        _slab_z = _wall_h + _ridge_h / 2 + _hy / _slope * _off
        _tmp_s.verts = [
            (vx, _slab_y + vy * _cth - vz * _sth, _slab_z + vy * _sth + vz * _cth)
            for vx, vy, vz in _tmp_s.verts]
        _append_transformed(detail, _tmp_s, (_cx, _cy, _rz0), _ang)
        _n[0] += 1

    # AF-014 gable ends: thin gable prisms (0.12 thick in local-x, span
    # _roof_sy, ridge 2.0 at wall_h+0.12 to match the raised slabs) whose
    # inner triangle faces sit +0.06 out from the roof-slab ends, covering
    # the atlas near-black triangles on both local-x gable faces.
    for _gsgn in (1.0, -1.0):
        _tmp_g = MeshBuffer()
        _add_gable_roof(_tmp_g, _gsgn * (_roof_sx / 2 + 0.12), 0.0,
                        _wall_h + _off - 0.04, 0.12, _roof_sy, _ridge_h,
                        "trim_arch", "roof_shingle", M_AF_ROOF,
                        gable_mat_idx=M_AF_ROOF, gable_tile_id="roof_shingle")
        _append_transformed(detail, _tmp_g, (_cx, _cy, _rz0), _ang)
        _n[0] += 1

    # AF-008 west facade: siding panel (depth _msy ~15.5 x wall_h 3.2,
    # 0.06 thick, inner face 0.05 out from the wall face) covering the
    # blue atlas grid; windows/door sit on it (centre 0.03 beyond the
    # panel outer face at 0.11, i.e. flush). Windows 0.75x0.95, bottom
    # 1.5 (top 2.45 < panel top 3.2, clear of hedge tops); door 0.9x2.0
    # between the inner pair, unchanged.
    _sgn = 1.0 if math.cos(_ang) < 0 else -1.0
    _box(_sgn * (_msx / 2 + 0.08), 0.0, 0.0, 0.06, _msy, _wall_h,
         "siding_white", M_AF_SIDING)
    _lx = _sgn * (_msx / 2 + 0.14)
    _wins = 0
    for _frac in (-0.36, -0.13, 0.13, 0.36):
        _box(_lx, _frac * _msy, 1.5, 0.06, 0.75, 0.95, "window_residential", M_AF_WIN)
        _wins += 1
    _box(_lx, 0.0, 0.05, 0.06, 0.9, 2.0, "window_residential", M_AF_WIN)

    # AF-021 (r18: long facade still reads atlas-blue on the long
    # sides): SOUTH+NORTH siding panels (local -/+y faces; local +y
    # maps to world south at ang~177.5deg), same pattern as the west
    # panel (0.06 thick, inner face 0.05 out, full _msx length x
    # _wall_h), +2 small dark windows each (centre 0.03 beyond panel
    # outer face, same 0.75x0.95 at bottom 1.5 as the west windows).
    _side_wins = 0
    _south_wins = 0
    for _ysgn in (1.0, -1.0):
        _box(0.0, _ysgn * (_msy / 2 + 0.08), 0.0, _msx, 0.06, _wall_h,
             "siding_white", M_AF_SIDING)
        # AF-025: south face (local +y = world south at ang177.5, the
        # long face seen in yaw90) gets 3 windows instead of 2.
        _wfracs = (-0.36, 0.0, 0.36) if _ysgn > 0 else (-0.28, 0.28)
        for _wfrac in _wfracs:
            _box(_wfrac * _msx, _ysgn * (_msy / 2 + 0.14), 1.5, 0.75, 0.06, 0.95,
                 "window_residential", M_AF_WIN)
            _side_wins += 1
            if _ysgn > 0:
                _south_wins += 1

    # AF-021 duplicate house (raycast-ID NE90 far-left: Tier2_ranch_house
    # instance OSM 649587588 c(2025.7,341.4) 9.1x6.2 ang6.6deg, black
    # atlas roof): mini AF-001 treatment = 2 green-grey roof slabs at
    # its Tier2 ranch_house dims (wall 3.2 / ridge 2.0 / roof foot
    # 14.6/9.6-scaled, underside +0.12 along normal like AF-001 slabs).
    _dup_slabs = 0
    _dup_gables = 0
    _dup_sidings = _dup_wins = _dup_doors = 0
    for _b2 in osm["buildings"]:
        if int(_b2.get("id", -1)) != 649587588:
            continue
        _pts2 = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b2["coords"]]
        _dcx, _dcy, _dsx, _dsy, _dang = _footprint_box_params(_pts2)
        _dscx = max(0.4, min(3.5, _dsx / 14.0))
        _dscy = max(0.4, min(3.5, _dsy / 9.0))
        _dmsx, _dmsy = 14.0 * _dscx, 9.0 * _dscy  # 9.10 x 6.20 mass
        _drz0 = _footprint_base_z(sampler, _dcx, _dcy, _dmsx, _dmsy, _dang)
        _droof_sx, _droof_sy = 14.6 * _dscx, 9.6 * _dscy
        _dhy = _droof_sy / 2
        _dpitch = math.atan2(2.0, _dhy)
        _dslope = math.hypot(_dhy, 2.0)
        for _dssgn in (1.0, -1.0):
            _tmp_d = MeshBuffer()
            _add_box(_tmp_d, 0.0, 0.0, 0.0, _droof_sx, _dslope, 0.08,
                     "trim_arch", "roof_shingle", M_AF_ROOF)
            _dcth = math.cos(-_dssgn * _dpitch)
            _dsth = math.sin(-_dssgn * _dpitch)
            _dslab_y = _dssgn * (_dhy / 2) + _dssgn * 2.0 / _dslope * 0.16
            _dslab_z = _wall_h + 1.0 + _dhy / _dslope * 0.16
            _tmp_d.verts = [
                (vx, _dslab_y + vy * _dcth - vz * _dsth,
                 _dslab_z + vy * _dsth + vz * _dcth)
                for vx, vy, vz in _tmp_d.verts]
            _append_transformed(detail, _tmp_d, (_dcx, _dcy, _drz0), _dang)
            _n[0] += 1
            _dup_slabs += 1
        # AF-014 pattern: 2 thin gable prisms (0.12 thick in local-x,
        # span _droof_sy, base wall 3.2+0.16-0.04, ridge 2.0) whose inner
        # faces sit +0.06 out from the dup slab ends (_droof_sx/2),
        # covering the near-black atlas gable triangles on both ends.
        for _dgsgn in (1.0, -1.0):
            _tmp_dg = MeshBuffer()
            _add_gable_roof(_tmp_dg, _dgsgn * (_droof_sx / 2 + 0.12), 0.0,
                            _wall_h + 0.16 - 0.04, 0.12, _droof_sy, 2.0,
                            "trim_arch", "roof_shingle", M_AF_ROOF,
                            gable_mat_idx=M_AF_ROOF, gable_tile_id="roof_shingle")
            _append_transformed(detail, _tmp_dg, (_dcx, _dcy, _drz0), _dang)
            _n[0] += 1
            _dup_gables += 1
        # AF-025 west facade (yaw90 far-left: blue atlas grid): siding
        # panel (_dmsy 6.20 x wall 3.2, 0.06 thick, inner face +0.05 out:
        # centre _dmsx/2+0.08) + 2 dark windows 0.7x0.9 (bottom 1.5,
        # centre +0.14 flush on panel outer +0.11) + door 0.9x2.0 between
        # them. West sign from cos(_dang) like the main house west face
        # (ang 6.6deg -> local -x face, outward normal points west).
        def _dbox(_lx, _ly, _zo, _sx, _sy, _sz, _tile, _mi):
            _tmp_w = MeshBuffer()
            _add_box(_tmp_w, 0.0, 0.0, 0.0, _sx, _sy, _sz, "trim_arch", _tile, _mi)
            _wx, _wy = (_dcx + _lx * math.cos(_dang) - _ly * math.sin(_dang),
                        _dcy + _lx * math.sin(_dang) + _ly * math.cos(_dang))
            _append_transformed(detail, _tmp_w, (_wx, _wy, _drz0 + _zo), _dang)
            _n[0] += 1

        _dwsgn = 1.0 if math.cos(_dang) < 0 else -1.0
        _dbox(_dwsgn * (_dmsx / 2 + 0.08), 0.0, 0.0, 0.06, _dmsy, _wall_h,
              "siding_white", M_AF_SIDING)
        _dup_sidings += 1
        for _dwfrac in (-0.25, 0.25):
            _dbox(_dwsgn * (_dmsx / 2 + 0.14), _dwfrac * _dmsy, 1.5,
                  0.06, 0.7, 0.9, "window_residential", M_AF_WIN)
            _dup_wins += 1
        _dbox(_dwsgn * (_dmsx / 2 + 0.14), 0.0, 0.05, 0.06, 0.9, 2.0,
              "window_residential", M_AF_WIN)
        _dup_doors += 1
        break

    mesh_buffer_to_object("AF001_NEcorrWhiteHouse", detail, materials, col)
    return {"af001_parts": _n[0], "af001_roof_slabs": 2,
            "af001_gable_panels": 2,
            "af001_window_panels": _wins, "af001_door_panels": 1,
            "af001_siding_panels": 3, "af001_side_windows": _side_wins,
            "af001_south_windows": _south_wins,
            "af001_dup_roof_slabs": _dup_slabs,
            "af001_dup_gable_panels": _dup_gables,
            "af001_dup_siding_panels": _dup_sidings,
            "af001_dup_window_panels": _dup_wins,
            "af001_dup_door_panels": _dup_doors, "af001_osm_id": 649587209}


# --- end AF-001 ---

# --- Jimmy Sims x McLean roads (SV audit sv_jimmysims_yaw* / sv_mcleanmid_yaw*) ---
def build_stage_jimmysims_roads(project_root: Path) -> dict[str, int]:
    """Jimmy Sims Trail x McLean Dr markings/path near panos legacy
    (1039,-3290) junction and (626,-3299) McLean mid. Roads only.

    SV facts (thumbs read): Jimmy Sims = flat leaf/moss, NO distinct tread,
    width unverifiable; McLean = paved 2-lane, double-yellow centre pair +
    solid white edges, bleached gravel pull-offs on the north verge; dense
    tree tunnel both roads; no buildings/poles/fences/mailboxes in frame.

    Stage-1 findings (python vs data/rogersville_osm.json, FOCUS_RECT clip,
    build_stage_terrain_and_roads road_jobs):
    - Jimmy Sims Trail way 1272206938 (highway=path): tier2 (path outside
      the downtown tier1 rect), not rural, not trunk, width 4.5 m. The
      default tier2 branch (build_tier2_road_mesh defaults) paints
      asphalt_dashed_yellow centre + curb_concrete 1.5 m shoulders + skirt
      — a ~10.5 m paved-looking corridor, inconsistent with the SV leaf
      path. Per brief the stage-1 ribbon is NOT removed here (boss call
      later); a 2.4 m dark leaf-brown strip (0.13,0.11,0.05) is overlaid
      on the way centreline from the junction vertex nearest the pano
      (1038.4,-3300.1) westward (reversed way pts) 500 m arc (visible
      extent; way continues bent south-west past s500 ~(658,-3340)), as a
      continuous quad strip (stations every ~4 m, width 2.4 m), per-vertex
      BVH ribbon hit+0.03 where hit else sampler+0.12.
    - McLean Dr way 7781266 near junction (highway unclassified): tier1
      (any-point in tier1 zone), width 6.5 m, not rural/trunk. Tier1 branch
      passes center_tile=None (only "wheeler" named) so road_mesh falls
      back to asphalt_plain — NO double-yellow, NO white edges, plus 1.5 m
      sidewalks both sides (SV shows none). Markings are genuinely missing
      and are added as additive BVH-z strips (NEcorr pattern): double-
      yellow pair at centreline +/-0.18 m, white fog lines at +/-(3.25-0.3)
      = +/-2.95 m, starting 8 m out from junction vertex (1041.4,-3286.9):
      west arm to s430 (covers McLean-mid pano at ~416 m west, proj. on
      seg85 cum1832.7) and east arm to s180.
    - Gravel pull-offs (2, eyed from junction SV thumbs, python-derived):
      strips 2.0 m wide, mat (0.55,0.50,0.40), box segments at BVH hit+0.02:
      PO-A east arm s10-38 centred 4.6 m north of McLean centreline
      (covers offset 3.6-5.6 m, edge at the fog line; sits on the
      sidewalk/skirt edge — was centred 6.0 m s10-30, read as a detached
      slab); PO-B west arm s25-45 centred 6.0 m north, centre
      ~(1006.5,-3279.0) (sv_jimmysims_yaw270: pale gravel right/north verge
      ahead looking west). North sign derived per arm from segment heading
      (perp_y>0 side), not assumed. Render slot must verify side/extent.
    - Buildings verify (python, OSM edge distance): 0 buildings within
      150 m of junction (nearest edge 739.9 m, id 645781199 centroid
      (818.6,-4004.5)) and 0 within 150 m of McLean mid (nearest edge
      505.6 m, id 646103358 centroid (316.3,-2891.1)). Samuel Harden /
      Dianna subdivision (centroid x50-260) is a separate cluster ~1.18 km
      north (nearest centroid id 646103298 at (211.8,-2452.2), 1177.4 m
      from junction) — reported only, nothing built there.

    Z: BVH raycast down onto stage-1 ribbons per box centre (NEcorr
    _paint_z pattern), bottom = hit+0.015 (leaf strip hit+0.03 per
    vertex, pull-offs hit+0.02); fallback sampler+0.42 for McLean
    strips/pull-offs, sampler+0.12 for the Jimmy overlay.
    Idempotent: JimmySimsRoads_* objects removed/rebuilt each run.
    NOTE: not yet registered in build_in_blender run_all (brief: boss
    decision / next slot wires the call).
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("JimmySimsRoads_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()

    def _box_rot2(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    # Per-segment ribbon following (NEcorr _paint_z pattern): BVH raycast
    # down at each box centre, bottom = hit + 0.015; sampler fallback.
    _ribbon_bvhs = []
    try:
        from mathutils import Vector as _Vec
        from mathutils.bvhtree import BVHTree as _BVH
        _dg = bpy.context.evaluated_depsgraph_get()
        for _rn in ("Roads_Tier1_Core", "Roads_Tier2_Batch_0",
                    "Roads_Tier2_Batch_1", "Roads_Tier2_Batch_2",
                    "Roads_Tier2_Batch_3"):
            _ro = bpy.data.objects.get(_rn)
            if _ro is None or _ro.type != "MESH":
                continue
            try:
                _rb = _BVH.FromObject(_ro, _dg)
            except Exception:
                _rb = _BVH.FromMesh(_ro.evaluated_get(_dg).to_mesh())
            _ribbon_bvhs.append((_ro, _rb))
    except Exception:
        _ribbon_bvhs = []

    def _paint_z(px, py, fallback_off=0.42, hit_off=0.015):
        if _ribbon_bvhs:
            _ztop = sampler.sample(px, py) + 15.0
            _best = None
            for _ro, _rb in _ribbon_bvhs:
                _inv = _ro.matrix_world.inverted()
                _loc, _n, _i, _d = _rb.ray_cast(
                    _inv @ _Vec((px, py, _ztop)),
                    (_inv.to_3x3() @ _Vec((0.0, 0.0, -1.0))).normalized(), 60.0)
                if _loc is not None:
                    _wz = (_ro.matrix_world @ _loc).z
                    if _best is None or _wz > _best:
                        _best = _wz
            if _best is not None:
                return _best + hit_off
        return sampler.sample(px, py) + fallback_off

    M_LEAF = len(materials)
    # R26: flat brown Mat_LitterBrown (R25 pattern, roughness 1.0) instead of
    # the leaf-olive solid — the olive read near-white in EEVEE where the strip
    # surfaces through the raised terrain. Winding proved UP (GLB prim 500/500
    # verts normal +Y; cross-product of the builder order is +z for any
    # heading), so the face order below is intentionally unchanged.
    materials.append(_make_solid_material(
        "Mat_LitterBrown", (0.10, 0.07, 0.04, 1.0), 1.0, specular=0.0))
    M_YELLOW = len(materials)
    materials.append(_make_solid_material(
        "Mat_JimmySims_LineYellow", (0.55, 0.42, 0.12, 1.0), 0.6))
    M_WHITE = len(materials)
    materials.append(_make_solid_material(
        "Mat_JimmySims_LineWhite", (0.90, 0.90, 0.88, 1.0), 0.55))
    M_GRAVEL = len(materials)
    materials.append(_make_solid_material(
        "Mat_JimmySims_Gravel", (0.55, 0.50, 0.40, 1.0), 0.95))

    def _way_line(way_id):
        for r in osm["roads"]:
            if int(r.get("id", -1)) == way_id:
                pts = [latlon_to_meters(c[0], c[1], lat0, lon0)
                       for c in r["coords"]]
                pieces = clip_polyline_to_rect(pts, *FOCUS_RECT)
                if not pieces:
                    return []
                # Longest clipped piece (stage-1 builds one ribbon per piece).
                def _plen(p):
                    return sum(math.hypot(b[0] - a[0], b[1] - a[1])
                               for a, b in zip(p, p[1:]))
                return max(pieces, key=_plen)
        return []

    _counts = {"leaf_path": 0, "double_yellow": 0, "fog": 0, "pulloff": 0}

    def _cumlen(points):
        cum = [0.0]
        for a, b in zip(points, points[1:]):
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        return cum

    def _point_at(points, cum, s):
        if len(points) < 2:
            return points[0] if points else (0.0, 0.0)
        if s <= 0:
            return points[0]
        if s >= cum[-1]:
            return points[-1]
        for i, (a, b) in enumerate(zip(points, points[1:])):
            if cum[i] <= s <= cum[i + 1]:
                seg_len = cum[i + 1] - cum[i]
                t = (s - cum[i]) / seg_len if seg_len > 1e-9 else 0.0
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        return points[-1]

    def _strip_run(points, s0, s1, offsets, width, mat_idx, key,
                   fallback_off=0.42, max_seg=8.0, hit_off=0.015):
        if len(points) < 2:
            return
        cum = _cumlen(points)
        s1 = min(s1, cum[-1])
        if s1 <= s0:
            return
        stations = [s0]
        x = s0 + max_seg
        while x < s1 - 1e-9:
            stations.append(x)
            x += max_seg
        stations.append(s1)
        pts = [_point_at(points, cum, st) for st in stations]
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            seg = math.hypot(dx, dy)
            if seg < 1e-6:
                continue
            ang = math.atan2(dy, dx)
            px, py = -dy / seg, dx / seg
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            for off in offsets:
                cx, cy = mx + px * off, my + py * off
                _box_rot2(cx, cy, _paint_z(cx, cy, fallback_off, hit_off), seg + 0.25,
                          width, 0.05, ang, "trim_roads", "asphalt_plain",
                          mat_idx)
                _counts[key] += 1

    def _north_sign(points):
        # Offset sign whose perpendicular points north (+y): perp=(-dy,dx),
        # so perp_y = dx; sign = +1 when heading east-ish, -1 west-ish.
        for a, b in zip(points, points[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 1.0:
                return 1.0 if (b[0] - a[0]) >= 0 else -1.0
        return 1.0

    junction_pano = (1039.0, -3290.0)

    jimmy = _way_line(1272206938)
    if len(jimmy) >= 2:
        ji = min(range(len(jimmy)),
                 key=lambda i: math.hypot(jimmy[i][0] - junction_pano[0],
                                          jimmy[i][1] - junction_pano[1]))
        west_line = list(reversed(jimmy[:ji + 1]))
        # Continuous quad strip (was <=8 m boxes, read as segmented
        # plates): stations every ~4 m, verts at centreline +/-1.2 m,
        # per-vertex z via _paint_z (BVH hit+0.03, sampler+0.12 fallback).
        _cum_j = _cumlen(west_line)
        _s_end = min(500.0, _cum_j[-1])
        _stations = [0.0]
        _sx = 4.0
        while _sx < _s_end - 1e-9:
            _stations.append(_sx)
            _sx += 4.0
        _stations.append(_s_end)
        _cpts = [_point_at(west_line, _cum_j, _st) for _st in _stations]
        _leaf_base = len(detail.verts)
        for _i, _cp in enumerate(_cpts):
            _a = _cpts[max(0, _i - 1)]
            _b = _cpts[min(len(_cpts) - 1, _i + 1)]
            _dx, _dy = _b[0] - _a[0], _b[1] - _a[1]
            _ln = math.hypot(_dx, _dy) or 1.0
            _px, _py = -_dy / _ln, _dx / _ln
            for _sgn in (1.0, -1.0):
                _vx, _vy = _cp[0] + _px * _sgn * 1.2, _cp[1] + _py * _sgn * 1.2
                detail.verts.append(
                    (_vx, _vy, _paint_z(_vx, _vy, 0.12, 0.03)))
        for _i in range(len(_cpts) - 1):
            _l0 = _leaf_base + 2 * _i
            detail.faces.append((_l0, _l0 + 1, _l0 + 3, _l0 + 2))
            detail.uvs.append([(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)])
            detail.mat_indices.append(M_LEAF)
            _counts["leaf_path"] += 1

    mclean = _way_line(7781266)
    if len(mclean) >= 2:
        mi = min(range(len(mclean)),
                 key=lambda i: math.hypot(mclean[i][0] - junction_pano[0],
                                          mclean[i][1] - junction_pano[1]))
        west_line = list(reversed(mclean[:mi + 1]))
        east_line = mclean[mi:]
        for _line, _s1 in ((west_line, 430.0), (east_line, 180.0)):
            _strip_run(_line, 8.0, _s1, (-0.18, 0.18), 0.15, M_YELLOW,
                       "double_yellow")
            _strip_run(_line, 8.0, _s1, (-2.95, 2.95), 0.15, M_WHITE, "fog")
        # Gravel pull-offs, north verge (see docstring derivation).
        _strip_run(east_line, 10.0, 38.0, (_north_sign(east_line) * 4.6,),
                   2.0, M_GRAVEL, "pulloff", hit_off=0.02)
        _strip_run(west_line, 25.0, 45.0, (_north_sign(west_line) * 6.0,),
                   2.0, M_GRAVEL, "pulloff", hit_off=0.02)

    mesh_buffer_to_object("JimmySimsRoads_Details", detail, materials, col)
    return {"jimmysims_leaf_path_segments": _counts["leaf_path"],
            "jimmysims_double_yellow_segments": _counts["double_yellow"],
            "jimmysims_fog_segments": _counts["fog"],
            "jimmysims_gravel_pulloff_strips": 2,
            "jimmysims_gravel_pulloff_segments": _counts["pulloff"]}


# --- end Jimmy Sims x McLean ---


# --- Jimmy Sims x McLean terrain vegetation (SV tree tunnel / banks) ---
def build_stage_jimmysims_terrain(project_root: Path) -> dict[str, int]:
    """McLean tree tunnel + Jimmy Sims bank trees (SV pano legacy
    (1039,-3290) junction and (626,-3299) McLean mid; sv_jimmysims_yaw* /
    sv_mcleanmid_yaw*): dense tunnel both sides of McLean, Jimmy path
    flanked north (bank strip between the roads) and south (lake slope).
    Vegetation only — roads/markings are build_stage_jimmysims_roads.

    Python-simulated 2026-12-11 (sampler + McLean corridor grader,
    longest FOCUS_RECT-clipped piece per way, arc-length stations;
    corridor grader identical to the full stage-1 grader at east
    candidates, max diff 0.0 n=300):
    - Tunnel row 1 west (centreline x<=1212): way 7781266 from s1807
      (x600) to first x>1212 station, both sides every 6 m, offsets
      cycling 9-15 m (fallbacks 15/9/13), scale 3.2-3.8, species cycle
      (gothic_oak, common_2, common_3, gothic_oak, common_2, common_3,
      birch_1) — no pine_2, birch scale capped 2.8, birch within 25 m of
      pano (1039,-3290) becomes common_2. 185 accepted, 21 west rejected.
    - East rows + south-shore bushes (x>1212, s2423-2721):
      embankment-base planting (round 3) — DEM lakebed at 7-26 m is
      -32..-34.2 (below the -32.1 water plane) and the corridor grader
      is cut-only, so trees are rooted at road-grade edge height with
      trunks burying into the road skirt slope: base = max(grader_z,
      road_z-1.4) row 1 (alternating sides every 8 m, offsets 9-13 m,
      scale 3.2-3.8, broadleaf cycle above): 38/38 simulated. Row 2
      east: alternating sides every 10 m from s2428, offsets 20-26 m,
      scale 3.4-4.0, base = max(grader_z, road_z-2.2): 28/30. South
      shore bushes: bush_2 every 6 m south, offsets 7.5-9 m, scale
      2.6-3.2, base = max(grader_z, road_z-1.2): 40/50 (10 pair-
      rejected; 298 m arc at 6 m spacing is 50 attempts). road_z is
      the smoothed grader-profile z at the nearest centreline point
      (east -31.48..-30.89; bases row1 -32.88..-31.29, row2
      -33.68..-30.52, bushes -32.68..-32.09 — mostly at/below the
      water plane, trunks in the skirt).
    - Tunnel row 2 west: both sides every ~9 m (from s600+4.5, stops
      at x>1212), offsets 22-28 m, scale 3.4-4.0, same species cycle,
      sampler >=-31.6: 104 accepted.
    - Jimmy banks (unchanged): 8 north + 8 south, west leg from junction
      vertex (1038.4,-3300.1), offsets 8.5-14 m north / 10-20 m south;
      simulated coords shift west where the denser tunnel rows now
      block early stations. South slope sampler >=-31.8 only.
    - West tunnel ext (r20; tunnel ended at x600, bare west of the
      McLean-mid pano): row1+row2 west patterns mirrored x300-600
      (s300-s600, both sides, fresh counters): row1 every 6 m, offsets
      9-15 m, scale 3.2-3.8, sampler >=-31.6: 141/101 (242 att, road
      min 8.88 m); row2 every 9 m from s300+4.5, offsets 22-28 m,
      scale 3.4-4.0: 111/49 (160 att, road min 8.23 m).
    - South edge screen (r20; r21 pano exclusion + east extension;
      embankment bases restored): McLean south side, x850-1350 every
      ~7 m — broadleaf trees offset 8-14 m, scale 3.0-3.6: 48/24
      (72 att; 16 normal + 32 embankment bases -32.67..-24.42; road
      min 7.07 m (Jimmy segment; excl-Jimmy 8.0 m), Jimmy min 7.07 m,
      pair >=4 m) and bush_2 between stations (+3.5 m, offset
      7.5-10 m, scale 2.6-3.2): 31/41 (72 att; 16 normal + 15
      embankment -32.69..-24.68; road/Jimmy min >6.0 m, excl-Jimmy
      7.0 m). Base split: grader >=-31.9 -> normal (base = grader),
      else embankment base = max(grader, road_z-1.4), labelled *Emb*
      (pre-raise rule: raised_ground_z has no lift <=12 m from a road,
      so raised bases at 8-14 m offsets rejected; embankment bases
      read grounded on the skirt slope). r21: primary candidates
      within 22 m of the junction pano (1039,-3290) relocate to
      offsets 18-25 m south at the same station, scale capped 3.0,
      every try filtered at <22 m and relocated tries need >=10 m
      from the Jimmy path (sim: none <22 m; tree pano min 35.65 m,
      bush pano min 22.18 m). East extension x1350-1650 (same 7 m /
      base split, >=10 m Jimmy corridor): trees 45/0 (45 att, all
      embankment) + bushes 27/18 (45 att; 1 normal + 26 embankment).
      Pine guard: screen cycle has no pine_2 slot; JimmySouth banks'
      2 pine_2 slots likewise swapped — no pines south x800-1450.
    - South slope woods (unified): seeded grid (Random(20261211),
      jitter +/-4 m) x800-1420, y-3320..-3440 at 10 m pitch (819 att),
      broadleaf cycle (gothic_oak/common_2/common_3), scale 2.8-3.4.
      Bases = raised_ground_z(..., road_dist=25) full-lift inside Z1
      (shortcut: ignores the <=20 m road falloff the stage-1 mesh
      uses — sim 14/71 bases sit >0.5 m above the real-corridor
      raised profile, max 4.2 m; upgrade when the stage-1 raise
      aligns the Jimmy corridor). Clearances: Jimmy path >=6 m
      (min 6.40 m), other roads >8 m (excl-Jimmy min 13.46 m), pair
      >=5 m vs all accepted plus >=30 m thinning among slope trees:
      71 accepted / 748 rejected (bases -31.15..-23.63; east subset
      x>1180: 25). Unthinned pitch-10 would accept ~600.
    - Far shore line: seeded band (same RNG stream) y-3455..-3479,
      x820-1400 at 12 m pitch, jitter +/-3 m, broadleaf cycle,
      scale 3.2-3.8, full-lift raised bases, Jimmy >=6 m, road >8 m,
      raised >=-31.5: 49 accepted / 98 rejected (147 att; bases
      -31.32..-31.15, road min 46.91 m). Only the north row
      (y-3457.9..-3452.4) clears the zone-border falloff; southern
      rows reject (stage-1 mesh there is submerged lakebed).
    Guards: sampler floors (-31.6 tunnel west/north, -31.8 south),
    embankment floors road_z-1.4/-2.2/-1.2 east + south screen
    (normal/embankment split at grader >=-31.9; base_z plumbed through
    _jt_ok/_jt_tree), south slope + far shore raised >=-31.5
    (full-lift bases), pano exclusion >=22 m for south screen (r21),
    Jimmy path corridor >=10 m for relocated/east screen, >=6 m for
    slope + far shore (other roads >8 m for slope), road >8 m west
    rows / >7 m east+bushes+screen trees / >6 m screen bushes,
    pair >=5 m tunnel+slope+farshore / >=9 banks / >=4 bushes.
    Sim east road minima:
    row1 7.04 m, row2 7.09 m, bushes 7.28 m (parallel Jimmy Sims
    segments squeeze north-side candidates).
    Lakebed raise: east-row/shore-bush embankment fallbacks key off
    raised_ground_z inside Z1 (base toward -31.15, no lift <=12 m
    from a road, acceptance raised >=-31.5); south-screen fallbacks
    reverted to the road_z-cap (above). Slope + far-shore bases use
    road_dist=25 full-lift (above). Outside Z1 road_z-cap bases are
    unchanged. Stage-1 terrain verts are displaced with the
    real-corridor profile, so full-lift bases near roads may float
    (slope bullet).
    Prototype linked-duplicates mirror _sw_tree (proto mesh check,
    hidden-template flags restored, sink 0.1 vs sampler/grader base).
    Idempotent via JimmyTerr_*.
    - R22 forest blocks (critic R22, code-only; python-simulated
      2026-12-12, Random(20261222/20261224/20261211), guards
      mirrored): McLean band scatter (s300-s1650, offsets 10-65 m,
      1/105 m2 attempts pre-guard): 1051 accepted / 823 rejected
      of 1874 (offset <32 m: 409, >=32 m: 642; pine_2 264/1051),
      scale 1.4-2.3 -- replaces row1/row2/west-ext/east/screen
      station rows (those counters stay 0; row1/row2 = band split).
      Bush clusters: 85 clusters, 213 accepted / 83 rejected
      (replaces the 6 m station understory row). Jimmy banks after
      the band: 7 north + 9 south. South fill block x0-1420,
      y-3446..-3320: 677/375 of 1052 (east x>1180: 108), bases
      >=-31.5 -- replaces the slope grid + backdrop rows; far
      shore unchanged 49/98. Stage total (sim): 2006 accepted,
      pano min 15.2 m. Litter ribbons: brown Mat_Lot_Dirt with
      apron floor -31.88 (see ribbon code; water evidence there).
    - R23 canopy closure (code-only; python-simulated 2026-12-12,
      Random(20261222/20261224), guards mirrored): band near
      (10-35 m) attempts x1.8 scale 1.5-2.3, far (35-65 m) attempts
      unchanged scale 2.1-3.1: 1272 accepted / 2555 attempts (was
      1051/1874; near <35 m 683, was 446). Bush clusters 2-4 at
      scale 0.9-1.4, pano keep-out 18 m for bushes: 85 clusters,
      197 accepted / 54 rejected (was 213/83). South fill near
      sub-band y-3400..-3320 attempts x1.8, far scale 2.4-3.2:
      908/1586 (was 677/1052), bases >=-31.5 kept.
    NOTE: no Blender run was made for this code-only slice; counts are
    the python simulation above, mirrored by the guards below.
    - R24 understory (code-only, python-simmed): bush_1/bush_2/proc_bush_a
      dome clusters -> gothic_oak/common_2 small trees scale 0.8-1.3,
      2-5 per cluster, pano keep-out 18 m, 85 clusters kept; litter
      ribbon widened 4.4-7.4 -> 4.0-11.0 m, floor -31.88 -> -31.5,
      seating grader+0.03 (streak sim in the ribbon code below).
    - R33 placement/density (critic R32: archetype shapes changed,
      scores flat; dominant gap = woods-to-shoulder density, no
      understory, no canopy closure; code-only, python-simmed
      2026-12-13, Random(20261222) band stream + fresh
      Random(20261233/20261234) edge loops, guards mirrored):
      McLean band near (10-35 m) attempts x3 vs R23 (mult 1.8 -> 5.4),
      near pair >=5 -> >=4 m (pair was the dominant near reject,
      2215/~4600 at pair 5): sim 5622 attempts / 2108 accepted
      (near 1539 over 89,450 m2 = ~1/58 m2, was 683 = 1/131; far 569).
      Edge understory: R24 small trees (gothic_oak/common_2, scale
      0.8-1.3) at jittered 4-6 m stations, offsets 7.5-11 m, both
      McLean edges (s300-s1650) + Jimmy west leg (s0-292), pano
      keep-out 15 m, pair >=2.5 m (cluster guard). Canopy overhang:
      broadleaf scale 2.6-3.2 at offsets 8-12 m both sides every
      12 m on the McLean tunnel segment + Jimmy west leg, pair
      >=5 m, existing pano/road guards. Roadside pine swap: pine_2/
      dark_cypress at offset <35 m -> gothic_oak at the species
      point in the band, south-fill (road distance <35 m) and Jimmy
      bank loops; pines kept only >=35 m deep. Sim counts (final
      order band -> overhang -> clusters -> understory, overhang
      first or the understory line starves it via pair): overhang
      74 accepted (McLean 54 + west leg 20), edge understory 327
      (McLean 273 + west leg 54), pine swaps 518 accepted (band
      424 + south fill 94 + banks 0), zero accepted pines <35 m.
      Knock-on: Jimmy banks sim 3 north + 9 south (pair vs the
      denser band); south fill 904/1586 (was 908).
    - R34 brush wall (critic R33 #1/#2: crowns closed, ground line
      open; code-only, python-simmed 2026-12-13, Random(20261238)):
      brush_wall segments (6 m along X) ~4.5 m stepped (+/-1.2
      jitter, offsets 6.5-9.5 m, heading +/-8 deg, scale 0.9-1.4)
      on both McLean edges (s300-s1650) + Jimmy west leg (s0-292),
      placed last, no pair guard. Sim: McLean 560/800 (pano 21,
      water 198 east lakebed, road 21), west leg 116/132; 676 total.
    """
    cols = ensure_collections()
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("JimmyTerr_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    # R21 leaf-litter shoulder ribbons (Jimmy leaf-path pattern, roads stage).
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    # R22: litter ribbons use the existing brown dirt material
    # (Mat_Lot_Dirt definition, lot stages) -- the old leaf-olive read
    # grey-blue where submerged (see ribbon z floor below).
    # R25 #2: dedicated flat solid brown (no texture sampling at all, and
    # not the shared lot material other stages may retexture); face winding
    # fixed per side below (was 50% down-facing, GLB-proved).
    M_LEAF_JT = len(materials)
    materials.append(_make_solid_material(
        "Mat_LitterBrown", (0.10, 0.07, 0.04, 1.0), 1.0, specular=0.0))
    _jt_detail = MeshBuffer()

    def _way_line(way_id):
        for r in osm["roads"]:
            if int(r.get("id", -1)) == way_id:
                pts = [latlon_to_meters(c[0], c[1], lat0, lon0)
                       for c in r["coords"]]
                pieces = clip_polyline_to_rect(pts, *FOCUS_RECT)
                if not pieces:
                    return []
                def _plen(p):
                    return sum(math.hypot(b[0] - a[0], b[1] - a[1])
                               for a, b in zip(p, p[1:]))
                return max(pieces, key=_plen)
        return []

    # Every clipped road segment, for the >8 m centreline guard.
    _road_segs = []
    for r in osm["roads"]:
        _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        for _cp in clip_polyline_to_rect(_pts, *FOCUS_RECT):
            _road_segs.extend(zip(_cp, _cp[1:]))

    def _seg_dist(px, py, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / l2))
        return math.hypot(px - (a[0] + dx * t), py - (a[1] + dy * t))

    def _road_dist(x, y):
        return min((_seg_dist(x, y, a, b) for a, b in _road_segs), default=1e9)

    def _raised_z(tx, ty):
        # Lakebed-raise ground (stage-1 mesh profile): sampler lifted toward
        # -31.15 inside RAISE_ZONES, no lift within 12 m of any road.
        return raised_ground_z(tx, ty, sampler.sample(tx, ty), _road_dist(tx, ty))

    def _cumlen(points):
        cum = [0.0]
        for a, b in zip(points, points[1:]):
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        return cum

    def _arc_at(points, cum, s):
        # (x, y, unit heading) at arc length s (clamped to polyline ends).
        if len(points) < 2:
            return points[0][0], points[0][1], 1.0, 0.0
        i = len(points) - 2
        if s <= 0:
            i = 0
        elif s < cum[-1]:
            i = 0
            while i < len(points) - 2 and cum[i + 1] < s:
                i += 1
        a, b = points[i], points[i + 1]
        seg = cum[i + 1] - cum[i]
        t = (s - cum[i]) / seg if seg > 1e-9 else 0.0
        t = max(0.0, min(1.0, t))
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                dx / ln, dy / ln)

    _jt_accepted: list[tuple[float, float]] = []
    _jt_trees = [0]

    def _jt_ok(tx, ty, min_samp, min_pair=9.0, min_road=8.0, base_z=None):
        if _near_pano(tx, ty):  # R22 global pano keep-out (12 m)
            return False
        # base_z: embankment-base/grader ground when given (east rows,
        # bushes), else raw sampler; min_pair/min_road per row (banks
        # keep defaults). East callers pass the embankment floor
        # (road_z-cap) as min_samp so base_z is the acceptance floor.
        if (base_z if base_z is not None else sampler.sample(tx, ty)) < min_samp:
            return False
        if _road_dist(tx, ty) <= min_road:
            return False
        return all(math.hypot(tx - ax, ty - ay) >= min_pair
                   for ax, ay in _jt_accepted)

    def _jt_tree(proto_name, tx, ty, rot_z, tscale, label, base_z=None):
        # Linked-duplicate placement mirroring _sw_tree guards.
        if proto_name in ("pine_2", "dark_cypress") and _near_pano(tx, ty, 60.0):
            proto_name = "gothic_oak"  # R28/R30 #1: tiered pine crops pano foregrounds (25 -> 60 m)
        proto = bpy.data.objects.get(proto_name)
        if proto is None or proto.type != "MESH":
            return False
        dup = proto.copy()
        dup.name = f"JimmyTerr_{label}"
        col.objects.link(dup)
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = (tx, ty, (base_z if base_z is not None
                                  else sampler.sample(tx, ty)) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        _jt_accepted.append((tx, ty))
        _jt_trees[0] += 1
        return True

    # R21/AF-041: birch_1 slot -> common_3 (white/pale trunk read as the
    # unpainted white trunk at jimmysims_yaw270/mcleanmid_yaw0).
    _SPECIES = ("gothic_oak", "common_2", "common_3", "pine_2", "common_3")

    # McLean-only corridor grader for the east fallback + shore bushes:
    # stage-1 grading for way 7781266 (tier1 width 6.5 + 6.0 graded,
    # +0.05 lift, spans split cut-only). Python-checked identical to the
    # full stage-1 grader at all east candidates (max diff 0.0, n=300).
    _grader = None
    _grader_line = _way_line(7781266)
    if len(_grader_line) >= 2:
        _water_m = []
        for _w in osm["water"]:
            _wpts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _w["coords"]]
            _water_m += clip_polyline_to_rect(_wpts, *FOCUS_RECT)
        _gspans = find_bridge_segments(_grader_line, _water_m, is_bridge_tag=False)
        _gcross = find_bridge_crossings(_grader_line, _water_m, is_bridge_tag=False)
        if _gspans or _gcross:
            _gprof = smooth_road_profile(_grader_line, sampler, water_z=-32.1,
                                         bridge_spans=_gspans, bridge_crossings=_gcross,
                                         min_road_z=-31.75)
        else:
            _gprof = smooth_road_profile(_grader_line, sampler, min_road_z=-31.75)
        _gprof = [(gx, gy, gz + 0.05) for gx, gy, gz in _gprof]
        _gruns, _gspan_runs = split_grading_by_bridge(
            _grader_line, _gprof, _gspans, _gcross, 25.0)
        _grader = GroundGrader(
            [(extend_polyline_ends(gp, FOCUS_RECT), 12.5, False, 0.0) for gp in _gruns]
            + [(extend_polyline_ends(gp, FOCUS_RECT), 12.5, True, 0.0)
               for gp in _gspan_runs])

    def _road_z_at(qx, qy):
        # Smoothed grader-profile z at the nearest centreline point.
        # Grader ground_z at the centreline is cut-only (reads lakebed
        # east), so embankment bases must key off this profile z.
        if _grader is None:
            return sampler.sample(qx, qy)
        _bd, _bz = 1e18, _gprof[0][2]
        for _a, _b in zip(_gprof, _gprof[1:]):
            _dx, _dy = _b[0] - _a[0], _b[1] - _a[1]
            _l2 = _dx * _dx + _dy * _dy
            _t = (0.0 if _l2 < 1e-12 else
                  max(0.0, min(1.0, ((qx - _a[0]) * _dx + (qy - _a[1]) * _dy) / _l2)))
            _d = math.hypot(qx - (_a[0] + _dx * _t), qy - (_a[1] + _dy * _t))
            if _d < _bd:
                _bd, _bz = _d, _a[2] + (_b[2] - _a[2]) * _t
        return _bz

    # R22 forest blocks (critic R22: R21 station rows read as formal
    # dome-shrub hedges on lawn; canopy never closed). Seeded uniform
    # scatter in a 10-65 m band both sides of McLean (arc _s300.._s1650,
    # the old row1/row2/west-ext/east/screen extent), attempts at
    # ~1 per 105 m2 pre-guard (~1 per 165 m2 accepted, sim), species
    # mix incl pine_2, scale 1.4-2.3, NO
    # station pitch. Guards/bases: _jt_ok (road >8 m, raised/sampler
    # floor, pair >=5 m, pano keep-out) + _jt_base below (_raised_z in
    # Z1, grader ground >=-31.9 elsewhere, waterline lift -31.5 on
    # lakebed outside Z1 -- shortcut: those bases sit at the waterline
    # over the lakebed mesh west of x780; upgrade when stage-1
    # RAISE_ZONES (terrain_math.py) extends west of x780).
    _row1_n = 0
    _row2_n = 0
    _east_acc = 0
    _east_rej = 0
    _east2_acc = 0
    _east2_rej = 0
    _bush_n = 0
    _bush_rej = 0
    _west1_acc = 0
    _west1_rej = 0
    _west2_acc = 0
    _west2_rej = 0
    _screen_acc = 0
    _screen_rej = 0
    _screen_emb = 0
    _screenbush_acc = 0
    _screenbush_rej = 0
    _screenbush_emb = 0
    _screen_east_acc = 0
    _screen_east_rej = 0
    _screen_east_emb = 0
    _screenbush_east_acc = 0
    _screenbush_east_rej = 0
    _screenbush_east_emb = 0
    _screen_reloc_jobs = 0
    _screen_reloc_acc = 0
    _screenbush_reloc_jobs = 0
    _screenbush_reloc_acc = 0
    _slope_east_acc = 0
    _slope_east_rej = 0
    _slope_east_emb = 0
    _underbush_acc = _underbush_rej = _litter_n = 0
    _band_acc = 0
    _band_rej = 0
    _band_clusters = 0
    _edge_under_n = _edge_under_rej = 0  # R33 #2 edge understory
    _over_n = _over_rej = 0  # R33 #3 canopy overhang
    _pine_swaps_jt = 0  # R33 #4 roadside pine -> gothic_oak (accepted)
    _JT_SPECIES = ("gothic_oak", "common_2", "common_3", "pine_2",
                   "common_2", "common_3", "gothic_oak", "pine_2")
    _rng_jt = __import__("random").Random(20261222)
    _rng_jt_us = __import__("random").Random(20261233)  # R33 #2 edge understory
    _rng_jt_over = __import__("random").Random(20261234)  # R33 #3 overhang

    def _jt_base(tx, ty):
        if in_raise_zone(tx, ty):
            return _raised_z(tx, ty), -31.5
        _gz = (_grader.ground_z(tx, ty, sampler) if _grader is not None
               else sampler.sample(tx, ty))
        if _gz >= -31.9:
            return _gz, -31.6
        return -31.5, -31.5  # waterline lift, lakebed outside Z1 (above)

    mclean = _way_line(7781266)
    if len(mclean) >= 2:
        _cum_m = _cumlen(mclean)
        _s300 = None
        _s600 = None
        _s850 = None
        _s1212 = None
        _s1350 = None
        _s1500 = None
        _s1650 = None
        for _si in range(int(_cum_m[-1]) + 1):
            _sx = _arc_at(mclean, _cum_m, float(_si))[0]
            if _s300 is None and _sx >= 300.0:
                _s300 = float(_si)
            if _s600 is None and _sx >= 600.0:
                _s600 = float(_si)
            if _s850 is None and _sx >= 850.0:
                _s850 = float(_si)
            if _s1212 is None and _sx >= 1212.0:
                _s1212 = float(_si)
            if _sx <= 1350.0:
                _s1350 = float(_si)
            if _sx <= 1500.0:
                _s1500 = float(_si)
            if _sx <= 1650.0:
                _s1650 = float(_si)
        _band_pts = []
        if _s300 is not None and _s1650 is not None and _s1650 > _s300:
            # R23 canopy closure (critic R23: spaced trees on lawn, sky
            # gaps): near band (10-35 m) attempts x1.8 (~1 attempt per
            # 58 m2 pre-guard), far band (35-65 m) attempts unchanged.
            # R33 #1 (critic R32: density still 1/131 m2 near): near
            # attempts x3 vs R23 (mult 1.8 -> 5.4) and near pair >=5 ->
            # >=4 m (pair was the dominant near reject in sim).
            _near_attempts = int((_s1650 - _s300) * 50.0 / 105.0 * 5.4)
            _attempts = _near_attempts + int((_s1650 - _s300) * 60.0 / 105.0)
            for _bi in range(_attempts):
                _s = _rng_jt.uniform(_s300, _s1650)
                _side = 1.0 if _rng_jt.random() < 0.5 else -1.0
                if _bi < _near_attempts:
                    _off = _rng_jt.uniform(10.0, 35.0)
                    _sc_lo, _sc_hi = 1.5, 2.3
                else:
                    _off = _rng_jt.uniform(35.0, 65.0)
                    _sc_lo, _sc_hi = 2.1, 3.1  # taller backdrop layer
                _sp = _rng_jt.choice(_JT_SPECIES)
                # R33 #4: no roadside pines <35 m (species point; far
                # band offsets >=35 m keep pine_2 deep in forest).
                _pine_swapped = _off < 35.0 and _sp in ("pine_2", "dark_cypress")
                if _pine_swapped:
                    _sp = "gothic_oak"
                _sc = _rng_jt.uniform(_sc_lo, _sc_hi)
                _rot = _rng_jt.uniform(0.0, 6.2832)
                _x, _y, _dx, _dy = _arc_at(mclean, _cum_m, _s)
                _px, _py = -_dy, _dx
                _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                _bz, _ms = _jt_base(_tx, _ty)
                if _jt_ok(_tx, _ty, _ms,
                          min_pair=4.0 if _bi < _near_attempts else 5.0,
                          min_road=8.0, base_z=_bz) and _jt_tree(
                        _sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                        f"McLeanBlock_{_bi:04d}", base_z=_bz):
                    if _pine_swapped:
                        _pine_swaps_jt += 1
                    _band_acc += 1
                    _band_pts.append((_tx, _ty))
                    if _off < 32.0:
                        _row1_n += 1
                    else:
                        _row2_n += 1
                else:
                    _band_rej += 1
            # R33 #3 canopy overhang (tunnel cue): large broadleaf
            # scale 2.6-3.2 at offsets 8-12 m both sides every 12 m
            # along the McLean tunnel segment, so crowns overlap the
            # road edges; _jt_ok guards (pano 12 m, road >8 m) apply.
            # Placed FIRST after the band (before clusters/understory):
            # sim showed the edge-understory line at the same offsets
            # otherwise starves it via the pair guard (4/346 accepted).
            _s_ov = _s300 + 6.0
            while _s_ov <= _s1650:
                for _side in (1.0, -1.0):
                    _off = _rng_jt_over.uniform(8.0, 12.0)
                    _sp = _rng_jt_over.choice(
                        ("gothic_oak", "common_2", "common_3"))
                    _sc = _rng_jt_over.uniform(2.6, 3.2)
                    _rot = _rng_jt_over.uniform(0.0, 6.2832)
                    _x, _y, _dx, _dy = _arc_at(mclean, _cum_m, _s_ov)
                    _px, _py = -_dy, _dx
                    _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                    _bz, _ms = _jt_base(_tx, _ty)
                    if _jt_ok(_tx, _ty, _ms, min_pair=5.0, min_road=8.0,
                              base_z=_bz) and _jt_tree(
                            _sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                            f"McLeanOverhang_{_over_n:04d}", base_z=_bz):
                        _over_n += 1
                    else:
                        _over_rej += 1
                _s_ov += 12.0
            # Irregular understory clusters inside the block (R24: bush_1/
            # bush_2 dome clusters replaced by small trees -- gothic_oak/
            # common_2 at scale 0.8-1.3, 2-5 per cluster, pano keep-out
            # 18 m; cluster count/caps unchanged from R23). Pair >=2.5 m vs
            # all accepted (trees too).
            _ctry = 0
            while _band_clusters < 85 and _ctry < 400 and _band_pts:
                _ctry += 1
                _cx, _cy = _rng_jt.choice(_band_pts)
                _nb = _rng_jt.randint(2, 5)
                _placed_c = 0
                for _bj in range(_nb):
                    _ang = _rng_jt.uniform(0.0, 6.2832)
                    _rad = _rng_jt.uniform(2.5, 9.0)
                    _bsp = _rng_jt.choice(("gothic_oak", "common_2"))
                    _bsc = _rng_jt.uniform(0.8, 1.3)
                    _brot = _rng_jt.uniform(0.0, 6.2832)
                    _tx = _cx + math.cos(_ang) * _rad
                    _ty = _cy + math.sin(_ang) * _rad
                    _bz, _ms = _jt_base(_tx, _ty)
                    if not _near_pano(_tx, _ty, 18.0) and _jt_ok(
                              _tx, _ty, _ms, min_pair=2.5, min_road=8.0,
                              base_z=_bz) and _jt_tree(
                            _bsp, _tx, _ty, _brot, (_bsc, _bsc, _bsc),
                            f"BlockBush_{_band_clusters:03d}_{_bj}",
                            base_z=_bz):
                        _placed_c += 1
                        _underbush_acc += 1
                    else:
                        _underbush_rej += 1
                if _placed_c:
                    _band_clusters += 1
            # R33 #2 edge understory (critic R32: trunk bases on bare
            # lawn, no brush line at the shoulder): R24 small-tree
            # understory stepped along BOTH McLean edges at jittered
            # 4-6 m stations, offsets 7.5-11 m (road guard >8 m in
            # _jt_ok still applies), pano keep-out 15 m, pair >=2.5 m.
            _s_us = _s300 + _rng_jt_us.uniform(4.0, 6.0)
            while _s_us <= _s1650:
                for _side in (1.0, -1.0):
                    _off = _rng_jt_us.uniform(7.5, 11.0)
                    _sp = _rng_jt_us.choice(("gothic_oak", "common_2"))
                    _sc = _rng_jt_us.uniform(0.8, 1.3)
                    _rot = _rng_jt_us.uniform(0.0, 6.2832)
                    _x, _y, _dx, _dy = _arc_at(mclean, _cum_m, _s_us)
                    _px, _py = -_dy, _dx
                    _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                    _bz, _ms = _jt_base(_tx, _ty)
                    if not _near_pano(_tx, _ty, 15.0) and _jt_ok(
                            _tx, _ty, _ms, min_pair=2.5, min_road=8.0,
                            base_z=_bz) and _jt_tree(
                            _sp, _tx, _ty, _rot, (_sc, _sc, _sc),
                            f"McLeanEdgeUnder_{_edge_under_n:04d}", base_z=_bz):
                        _edge_under_n += 1
                    else:
                        _edge_under_rej += 1
                _s_us += _rng_jt_us.uniform(4.0, 6.0)
    # --- Jimmy Sims banks (first 300 m west of the junction) ---
    def _north_sign(points):
        for a, b in zip(points, points[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 1.0:
                return 1.0 if (b[0] - a[0]) >= 0 else -1.0
        return 1.0

    _north_n = 0
    _south_n = 0
    jimmy = _way_line(1272206938)
    if len(jimmy) >= 2:
        _ji = min(range(len(jimmy)),
                  key=lambda i: math.hypot(jimmy[i][0] - 1039.0,
                                           jimmy[i][1] + 3290.0))
        _west = list(reversed(jimmy[:_ji + 1]))
        _cum_w = _cumlen(_west)
        _ns = _north_sign(_west)

        def _scan_group(prefix, sign, off_cycle, off_tries, scales,
                        min_samp, species_shift, broadleaf_south=False):
            nonlocal _pine_swaps_jt
            placed = 0
            for pass_s0 in (24.0, 15.0):
                kk = 0
                # R21 densify banks: 8 -> 12 per side at 15 m stations (was 18 m).
                while placed < 12 and pass_s0 + 15.0 * kk <= 292.0:
                    _s = pass_s0 + 15.0 * kk
                    _x, _y, _dx, _dy = _arc_at(_west, _cum_w, _s)
                    _px, _py = -_dy, _dx
                    _tries = []
                    for _o in (off_cycle[kk % len(off_cycle)],) + off_tries:
                        if _o not in _tries:
                            _tries.append(_o)
                    for _o in _tries:
                        _tx, _ty = _x + sign * _px * _o, _y + sign * _py * _o
                        _sc = scales[placed % len(scales)]
                        _sp = _SPECIES[(placed + species_shift) % 5]
                        if broadleaf_south and _sp == "pine_2":
                            _sp = ("common_2", "gothic_oak")[placed % 2]
                        # R33 #4: bank offsets are all <35 m, so any
                        # surviving pine_2 slot becomes gothic_oak.
                        _bank_swapped = (_o < 35.0
                                         and _sp in ("pine_2", "dark_cypress"))
                        if _bank_swapped:
                            _sp = "gothic_oak"
                        if _jt_ok(_tx, _ty, min_samp) and _jt_tree(
                                _sp,
                                _tx, _ty, (placed * 0.83) % 6.2832,
                                (_sc, _sc, _sc * 1.08), f"{prefix}_{placed}"):
                            if _bank_swapped:
                                _pine_swaps_jt += 1
                            placed += 1
                            break
                    kk += 1
                if placed >= 12:
                    break
            return placed

        # R21: bank offsets +3 m, scales north 2.6-3.2 -> 1.55-1.85,
        # south 2.4-3.0 -> 1.50-1.75.
        _north_n = _scan_group(
            "JimmyNorth", _ns,
            (14.0, 17.0, 12.0, 15.5, 13.0, 16.5, 13.5, 17.0),
            (12.0, 17.0, 14.0), (1.55, 1.85, 1.65, 1.75, 1.6, 1.8, 1.7), -31.6, 0)
        _south_n = _scan_group(
            "JimmySouth", -_ns,
            (15.0, 19.0, 23.0, 17.0, 21.0, 14.0, 18.0, 22.0),
            (14.0, 23.0, 18.0, 15.0, 21.0), (1.5, 1.75, 1.6, 1.7, 1.55, 1.65),
            -31.8, 2, broadleaf_south=True)
        # R33 #3/#2 west leg: canopy overhang (scale 2.6-3.2, offsets
        # 8-12 m every 12 m) FIRST, then edge understory (4-6 m
        # jittered stations, offsets 7.5-11 m) on BOTH Jimmy west-leg
        # edges (sim: understory-first starves overhang via pair);
        # sampler bases like the banks (south floor -31.8), pano
        # keep-out 15 m (understory) / _jt_ok 12 m (overhang).
        _s_wov = 6.0
        while _s_wov <= 292.0:
            for _side in (1.0, -1.0):
                _off = _rng_jt_over.uniform(8.0, 12.0)
                _sp = _rng_jt_over.choice(
                    ("gothic_oak", "common_2", "common_3"))
                _sc = _rng_jt_over.uniform(2.6, 3.2)
                _rot = _rng_jt_over.uniform(0.0, 6.2832)
                _x, _y, _dx, _dy = _arc_at(_west, _cum_w, _s_wov)
                _px, _py = -_dy, _dx
                _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                if _jt_ok(_tx, _ty, -31.8, min_pair=5.0, min_road=8.0) \
                        and _jt_tree(
                            _sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                            f"JimmyWestOverhang_{_over_n:04d}"):
                    _over_n += 1
                else:
                    _over_rej += 1
            _s_wov += 12.0
        _s_wu = _rng_jt_us.uniform(4.0, 6.0)
        while _s_wu <= 292.0:
            for _side in (1.0, -1.0):
                _off = _rng_jt_us.uniform(7.5, 11.0)
                _sp = _rng_jt_us.choice(("gothic_oak", "common_2"))
                _sc = _rng_jt_us.uniform(0.8, 1.3)
                _rot = _rng_jt_us.uniform(0.0, 6.2832)
                _x, _y, _dx, _dy = _arc_at(_west, _cum_w, _s_wu)
                _px, _py = -_dy, _dx
                _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                if not _near_pano(_tx, _ty, 15.0) and _jt_ok(
                        _tx, _ty, -31.8, min_pair=2.5, min_road=8.0) and _jt_tree(
                        _sp, _tx, _ty, _rot, (_sc, _sc, _sc),
                        f"JimmyWestEdgeUnder_{_edge_under_n:04d}"):
                    _edge_under_n += 1
                else:
                    _edge_under_rej += 1
            _s_wu += _rng_jt_us.uniform(4.0, 6.0)
    # --- South fill block (R22; replaces slope grid + backdrop rows):
    # uniform scatter x0-1420, y-3446..-3320 between McLean and the far
    # shore, bases _raised_full lifted to >=-31.5 (lakebed west of Z1
    # sits at the waterline -- shortcut in _jt_base note), Jimmy path
    # >=6 m / other roads >8 m (old slope guards), pair >=5 m. Covers
    # the old slope woods (x800-1420) + backdrop rows (x300-950) extent
    # and extends west of x300 to x0 for the mcleanmid SW sightlines,
    # so yaw180 from (626,-3299) sees woods immediately south.
    _fill_acc = 0
    _fill_rej = 0
    _back_acc = 0
    _back_rej = 0
    _slope_acc = 0
    _slope_rej = 0
    _rng_slope = __import__("random").Random(20261211)
    _rng_fill = __import__("random").Random(20261224)
    _slope_sp = ("gothic_oak", "common_2", "common_3", "pine_2")
    _jimmy_segs_slope = list(zip(jimmy, jimmy[1:])) if len(jimmy) >= 2 else []
    _jimmy_seg_set = set(_jimmy_segs_slope)
    _road_segs_excl = [_s for _s in _road_segs if _s not in _jimmy_seg_set]

    def _jimmy_dist_slope(_qx, _qy):
        return min((_seg_dist(_qx, _qy, _a, _b)
                    for _a, _b in _jimmy_segs_slope), default=1e9)

    def _road_dist_excl(_qx, _qy):
        return min((_seg_dist(_qx, _qy, _a, _b)
                    for _a, _b in _road_segs_excl), default=1e9)

    def _raised_full(_qx, _qy):
        return raised_ground_z(_qx, _qy, sampler.sample(_qx, _qy), 25.0)

    # R23: near sub-band y-3400..-3320 (toward McLean) attempts x1.8,
    # far sub-band attempts unchanged at taller scale 2.4-3.2 so the
    # yaw180 horizon strip closes without a flat-topped wall.
    _fill_near = int(1420.0 * 80.0 / 170.0 * 1.8)
    _fill_attempts = _fill_near + int(1420.0 * 46.0 / 170.0)
    for _fi in range(_fill_attempts):
        _tx = _rng_fill.uniform(0.0, 1420.0)
        if _fi < _fill_near:
            _ty = _rng_fill.uniform(-3400.0, -3320.0)
            _sc_lo, _sc_hi = 1.5, 2.3
        else:
            _ty = _rng_fill.uniform(-3446.0, -3400.0)
            _sc_lo, _sc_hi = 2.4, 3.2
        _sp = _rng_fill.choice(_JT_SPECIES)
        # R33 #4: swap roadside pines (<35 m from any road centreline)
        # at the species point; deep fill pines (south band) stay.
        _fill_swapped = (_sp in ("pine_2", "dark_cypress")
                         and _road_dist(_tx, _ty) < 35.0)
        if _fill_swapped:
            _sp = "gothic_oak"
        _sc = _rng_fill.uniform(_sc_lo, _sc_hi)
        _rot = _rng_fill.uniform(0.0, 6.2832)
        _bz = max(_raised_full(_tx, _ty), -31.5)
        if (_jimmy_dist_slope(_tx, _ty) >= 6.0
                and _road_dist_excl(_tx, _ty) > 8.0
                and _jt_ok(_tx, _ty, -31.5, min_pair=5.0, min_road=0.0,
                           base_z=_bz) and _jt_tree(
                _sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                f"SouthFill_{_fi:04d}", base_z=_bz)):
            if _fill_swapped:
                _pine_swaps_jt += 1
            _fill_acc += 1
            _slope_acc += 1
            if _tx > 1180.0:
                _slope_east_acc += 1
        else:
            _fill_rej += 1
            _slope_rej += 1
            if _tx > 1180.0:
                _slope_east_rej += 1

    # --- Far shore line: horizon closure along the raised south
    # edge, band y-3455..-3479 x820-1400, 12 m pitch, jitter +/-3 m,
    # scale 3.2-3.8, broadleaf cycle, full-lift raised bases as
    # above. Only the north row clears the zone-border falloff
    # (raised >=-31.5); southern rows reject (mesh is lakebed). ---
    _far_acc = 0
    _far_rej = 0
    _far_sc = (1.9, 2.05, 2.2, 2.0, 2.1)  # R21: was 3.2-3.8
    _fk = 0
    _gy = -3455.0
    while _gy >= -3480.0:
        _gx = 820.0
        while _gx <= 1400.0:
            _tx = _gx + _rng_slope.uniform(-3.0, 3.0)
            _ty = _gy + _rng_slope.uniform(-3.0, 3.0)
            _sc = _far_sc[_fk % 5]
            _sp = _slope_sp[_fk % 3]
            _bz = _raised_full(_tx, _ty)
            if _jimmy_dist_slope(_tx, _ty) >= 6.0 and _jt_ok(
                    _tx, _ty, -31.5, min_pair=5.0, min_road=8.0,
                    base_z=_bz) and _jt_tree(
                    _sp, _tx, _ty, (_fk * 0.83) % 6.2832,
                    (_sc, _sc, _sc * 1.08), f"JimmyFarShore_{_fk:03d}",
                    base_z=_bz):
                _far_acc += 1
            else:
                _far_rej += 1
            _fk += 1
            _gx += 12.0
        _gy -= 12.0

    # R22: backdrop rows deleted -- the south fill block above
    # (x0-1420, bases >=-31.5) supersedes them; counters stay 0.
    # R29 #1b: leaf-litter PATCHES replace the R21 continuous 4.0-11.0 m
    # ribbons (flat brown apron bands in every rural view): scattered
    # 2.5-5 m discs along the corridor (offsets 5-10.5 m, irregular) and
    # under near-band accepted trees (8-38 m from a road, x<=1212 west
    # tunnel extent kept). z = corridor grader +0.03 floored -31.5 (R22/
    # R24 water evidence: grader cut-only follows lakebed below -32.1
    # west of Z1; floor keeps patches above the plane). _litter_n now
    # counts patches (return key kept). Jimmy path leaf ribbon (roads
    # stage) untouched.
    _rng_lit_jt = __import__("random").Random(20261229)

    def _jt_patch_z(_tx, _ty):
        _gz = (_grader.ground_z(_tx, _ty, sampler)
               if _grader is not None else sampler.sample(_tx, _ty) + 0.24)
        return max(_gz + 0.03, -31.5)

    if len(mclean) >= 2 and _s300 is not None and _s1212 is not None:
        _cum_l = _cumlen(mclean)
        _s = _s300
        while _s <= _s1212:
            _x, _y, _dx, _dy = _arc_at(mclean, _cum_l, _s)
            if _x > 1212.0:
                break
            for _side in (1.0, -1.0):
                if _rng_lit_jt.random() < 0.4:
                    continue
                _sx2, _sy2, _dx2, _dy2 = _arc_at(
                    mclean, _cum_l, _s + _rng_lit_jt.uniform(-3.0, 3.0))
                if _sx2 > 1212.0:
                    continue
                _o = _rng_lit_jt.uniform(5.0, 10.5)
                _lx, _ly = _sx2 - _dy2 * _side * _o, _sy2 + _dx2 * _side * _o
                if not _near_pano(_lx, _ly, 15.0):  # R31 #4: pano keep-out
                    _append_litter_patch(
                        _jt_detail, _lx, _ly,
                        _rng_lit_jt, M_LEAF_JT, _jt_patch_z)
                    _litter_n += 1
            _s += 3.0
        for _tx, _ty in _jt_accepted:
            if _tx > 1212.0 or _rng_lit_jt.random() < 0.35:
                continue
            if 8.0 <= _road_dist(_tx, _ty) <= 38.0:
                _lx, _ly = (_tx + _rng_lit_jt.uniform(-2.0, 2.0),
                            _ty + _rng_lit_jt.uniform(-2.0, 2.0))
                if not _near_pano(_lx, _ly, 15.0):  # R31 #4: pano keep-out
                    _append_litter_patch(
                        _jt_detail, _lx, _ly,
                        _rng_lit_jt, M_LEAF_JT, _jt_patch_z)
                    _litter_n += 1
    if _jt_detail.faces:
        mesh_buffer_to_object("JimmyTerr_LeafLitter", _jt_detail, materials, col)

    # R34 brush wall (critic R33 #1/#2: crowns closed but the ground
    # line stayed open -- sky between spaced trunks on lawn, no
    # understory at bases): brush_wall hedge segments (6 m along X,
    # ~1.2 m tall, _proc_brush_wall_parts) stepped ~4.5 m (+/-1.2
    # jitter) along both edges at offsets 6.5-9.5 m, rotation = road
    # heading +/-8 deg, scale 0.9-1.4. Same station walks as the R33
    # edge-understory rows (McLean _s300-_s1650, Jimmy west s0-292),
    # placed LAST with no pair guard (5.4-8.4 m segments at 4.5 m
    # pitch overlap = continuous wall; a pair guard vs accepted
    # trees would re-open it). Gaps only where guards fire: pano
    # 15 m, road >6 m (crossings/parallel squeeze; the 6.5 m minimum
    # offset must pass its own road), building >11 m (local segs
    # below -- _jt_ok has no building guard), water (McLean
    # _jt_base/_ms like the edge rows; west leg sampler >=-31.8).
    _brush_n = _brush_rej = 0
    _rng_jt_bw = __import__("random").Random(20261238)  # R34 brush wall
    _bldg_segs_bw = []
    for _b in osm.get("buildings", []):
        _bp = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b.get("coords", [])]
        if len(_bp) >= 2 and _bp[0] == _bp[-1]:
            _bp = _bp[:-1]
        if len(_bp) < 3:
            continue
        if not (max(p[0] for p in _bp) >= -50.0 and min(p[0] for p in _bp) <= 1750.0
                and max(p[1] for p in _bp) >= -3450.0 and min(p[1] for p in _bp) <= -2650.0):
            continue
        _bldg_segs_bw.extend(zip(_bp, _bp[1:] + _bp[:1]))

    def _bldg_dist_bw(_qx, _qy):
        return min((_seg_dist(_qx, _qy, _a, _b) for _a, _b in _bldg_segs_bw), default=1e9)

    if len(mclean) >= 2 and _s300 is not None and _s1650 is not None and _s1650 > _s300:
        _s_bw = _s300 + _rng_jt_bw.uniform(3.3, 5.7)
        while _s_bw <= _s1650:
            for _side in (1.0, -1.0):
                _off = _rng_jt_bw.uniform(6.5, 9.5)
                _sc = _rng_jt_bw.uniform(0.9, 1.4)
                _jit = _rng_jt_bw.uniform(-math.radians(8.0), math.radians(8.0))
                _x, _y, _dx, _dy = _arc_at(mclean, _cum_m, _s_bw)
                _px, _py = -_dy, _dx
                _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                _bz, _ms = _jt_base(_tx, _ty)
                if not _near_pano(_tx, _ty, 15.0) and _bz >= _ms and _bz >= -31.8 \
                        and _road_dist(_tx, _ty) > 6.0 and _bldg_dist_bw(_tx, _ty) > 11.0 \
                        and _jt_tree("brush_wall", _tx, _ty,
                                     math.atan2(_dy, _dx) + _jit, (_sc, _sc, _sc),
                                     f"McLeanBrushWall_{_brush_n:04d}", base_z=_bz):
                    _brush_n += 1
                else:
                    _brush_rej += 1
            _s_bw += _rng_jt_bw.uniform(3.3, 5.7)
    if len(jimmy) >= 2:
        _s_bw = _rng_jt_bw.uniform(3.3, 5.7)
        while _s_bw <= 292.0:
            for _side in (1.0, -1.0):
                _off = _rng_jt_bw.uniform(6.5, 9.5)
                _sc = _rng_jt_bw.uniform(0.9, 1.4)
                _jit = _rng_jt_bw.uniform(-math.radians(8.0), math.radians(8.0))
                _x, _y, _dx, _dy = _arc_at(_west, _cum_w, _s_bw)
                _px, _py = -_dy, _dx
                _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                _bz = sampler.sample(_tx, _ty)
                if not _near_pano(_tx, _ty, 15.0) and _bz >= -31.8 \
                        and _road_dist(_tx, _ty) > 6.0 and _bldg_dist_bw(_tx, _ty) > 11.0 \
                        and _jt_tree("brush_wall", _tx, _ty,
                                     math.atan2(_dy, _dx) + _jit, (_sc, _sc, _sc),
                                     f"JimmyWestBrushWall_{_brush_n:04d}"):
                    _brush_n += 1
                else:
                    _brush_rej += 1
            _s_bw += _rng_jt_bw.uniform(3.3, 5.7)

    return {"jimmysims_tunnel_trees": _row1_n + _row2_n,
            "jimmysims_tunnel_row1_trees": _row1_n,
            "jimmysims_tunnel_row2_trees": _row2_n,
            "jimmysims_tunnel_east_grader_trees": _east_acc,
            "jimmysims_tunnel_east_rejected": _east_rej,
            "jimmysims_tunnel_east_row2_trees": _east2_acc,
            "jimmysims_tunnel_east_row2_rejected": _east2_rej,
            "jimmysims_south_shore_bushes": _bush_n,
            "jimmysims_south_shore_rejected": _bush_rej,
            "jimmysims_tunnel_west_ext_trees": _west1_acc,
            "jimmysims_tunnel_west_ext_rejected": _west1_rej,
            "jimmysims_tunnel_west_ext_row2_trees": _west2_acc,
            "jimmysims_tunnel_west_ext_row2_rejected": _west2_rej,
            "jimmysims_south_edge_trees": _screen_acc,
            "jimmysims_south_edge_rejected": _screen_rej,
            "jimmysims_south_edge_embankment_trees": _screen_emb,
            "jimmysims_south_edge_bushes": _screenbush_acc,
            "jimmysims_south_edge_bushes_rejected": _screenbush_rej,
            "jimmysims_south_edge_bushes_embankment": _screenbush_emb,
            "jimmysims_south_edge_east_trees": _screen_east_acc,
            "jimmysims_south_edge_east_rejected": _screen_east_rej,
            "jimmysims_south_edge_east_embankment_trees": _screen_east_emb,
            "jimmysims_south_edge_east_bushes": _screenbush_east_acc,
            "jimmysims_south_edge_east_bushes_rejected": _screenbush_east_rej,
            "jimmysims_south_edge_east_bushes_embankment": _screenbush_east_emb,
            "jimmysims_south_edge_relocated_jobs": _screen_reloc_jobs,
            "jimmysims_south_edge_relocated_trees": _screen_reloc_acc,
            "jimmysims_south_edge_bush_relocated_jobs": _screenbush_reloc_jobs,
            "jimmysims_south_edge_bush_relocated": _screenbush_reloc_acc,
            "jimmysims_south_slope_trees": _slope_acc,
            "jimmysims_south_slope_rejected": _slope_rej,
            "jimmysims_south_slope_east_trees": _slope_east_acc,
            "jimmysims_south_slope_east_rejected": _slope_east_rej,
            "jimmysims_south_slope_east_embankment_trees": _slope_east_emb,
            "jimmysims_south_farshore_trees": _far_acc,
            "jimmysims_south_farshore_rejected": _far_rej,
            "jimmysims_north_trees": _north_n,
            "jimmysims_south_trees": _south_n,
            "jimmysims_backdrop_trees": _back_acc,
            "jimmysims_backdrop_rejected": _back_rej,
            "jimmysims_understory_bushes": _underbush_acc,
            "jimmysims_understory_rejected": _underbush_rej,
            "jimmysims_leaf_litter_segments": _litter_n,
            "jimmysims_forest_band_trees": _band_acc,
            "jimmysims_forest_band_rejected": _band_rej,
            "jimmysims_bush_clusters": _band_clusters,
            "jimmysims_south_fill_trees": _fill_acc,
            "jimmysims_south_fill_rejected": _fill_rej,
            "jimmysims_edge_understory_trees": _edge_under_n,
            "jimmysims_edge_understory_rejected": _edge_under_rej,
            "jimmysims_brush_wall_segments": _brush_n,
            "jimmysims_brush_wall_rejected": _brush_rej,
            "jimmysims_canopy_overhang_trees": _over_n,
            "jimmysims_canopy_overhang_rejected": _over_rej,
            "jimmysims_pine_swaps": _pine_swaps_jt,
            "jimmysims_terrain_trees": _jt_trees[0]}


# --- end Jimmy Sims vegetation ---
# --- US-72 tails vegetation (west woods wall + east fields) ---
def build_stage_us72tails_terrain(project_root: Path) -> dict[str, int]:
    """US-72 west/east tail vegetation (SV panos W (-310.6,-1678.7) and
    E (3097.1,-2921.5); sv_us72w_yaw* / sv_us72e_yaw*): W is a continuous
    mixed deciduous/pine woodland wall both sides of the highway; E is
    open mown fields with scattered large trees, cemetery NW and church
    NE (those plots are the buildings agent's — no trees planted there).
    Vegetation only.

    Python-verified vs data/rogersville_osm.json + elevation sampler;
    the accepted lists below are coded literally (counts are the
    post-filter accepts, not attempts):
    - W wall: 84 trees. Stations along every clipped US-72 piece whose
      centreline point lies within 280 m of the pano, spacing cycling
      10-14 m, sides alternating, offsets cycling 12-30 m with fallbacks
      (12,18,24,30,15,21,27, then opposite side). 8 stations rejected
      after all fallbacks (3 sampler, 5 road). Accepted span
      x-589..-53, y-1802..-1626; species rotate by accepted index
      (gothic_oak, common_2, pine_2, common_3, birch_1; pine_2 17/84 =
      20%), scale cycling 2.8-3.6. Of the post-median-guard 58, the
      nearer-carriageway partition is 37 south-table entries (28 placed,
      placed unchanged below) and 47 north-table entries (30 previously
      placed); the north entries are REPLACED by the north wall + row2
      below (their sampler-only acceptance left the DEM lakebed inlet
      north of the W pano bare — sampler -35.9..-31.5 at 12-34 m north
      of the bridge-gap stations, vs SV continuous woods).
    - W north wall (raised): along the north carriageway chain
      1540106924/1540106921 (591.8 m clipped, the bridge gap between the
      pieces included as the straight joint segment), stations pano
      +/-300 m (arc 91.5..591.8; east end clipped at the chain end),
      5.5 m spacing, north-side offsets cycling (20,22,24,21,23,20,24,22) m
      (the >=20 m sub-band of 18-24 m: full road-corridor raise there,
      vs 12-13 m offsets where raised ~= sampler), scale cycling
      3.2-4.0, species cycle (gothic_oak, common_2, common_3, birch_1,
      gothic_oak, pine_2; pine 15/85 = 18%). 91 attempts, 85 placed
      (4 floor, 2 road rejects; max run 2 stations at the road crossing
      ~s471-476). Bases _raised_z for every tree (in-Z2 raised profile
      55, outside-Z2 sampler via the same helper 30; acceptance
      raised >=-32.0, the -32.1 water plane +0.1 — at -31.5 the Z2
      border ramp left a 66 m central gap in the bridge-gap segment).
    - W north row2: 7 m spacing (phase +5 m), offsets cycling
      (26,30,34,28,32,36,29,33) m, scale cycling 3.4-4.2, same species
      cycle (pine 9/58 = 16%). 71 attempts, 58 placed (11 pairwise,
      2 road rejects). Bases: in-Z2 _raised_z (45, >=-32.0 as above),
      outside-Z2 embankment rule max(grader, road_z-2.4) (13 grader,
      0 toes; WNorth2Emb_* / WNorth2_*).
    - W north inner screen: bush_2 at 6 m stations (phase +3 m),
      offsets cycling (13,15,14,16,13.5,15.5) m, scale cycling
      2.4-3.0, pairwise >=4 m. 83 attempts, 79 placed (4 road rejects).
      Bases embankment rule max(grader, road_z-1.6): embankment toes 22
      (WNorthScreenEmb_*), grader 57 (WNorthScreen_*); screens the
      skirt/lake gap at the road edge behind the median guard.
    - E specimens: 10 large trees (scale 3.0-3.6) in the SW/NW/NE/SE
      fields around the junction, grid-scanned (20 m) preferring
      110-320 m from the pano, pairwise >=55 m.
    - E treeline: 21 trees on the NE horizon row (3380,-2600) ->
      (3840,-2760) at ~22 m spacing; 2 row points rejected (<=15 m
      from a building).
    Guards (python check + runtime mirror): sampler floor (W south
    >=-31.6, water -32.1 — the south lakebed at -35.9 stays bare; E
    >=-14 python-side), north rows plumbing base_z through _ut_ok/
    _ut_tree (wall _raised_z >=-32.0; row2 in-Z2 _raised_z >=-32.0,
    outside-Z2 embankment floor road_z-2.4 as min_samp; screen
    embankment floor road_z-1.6), >8 m from every clipped road
    centreline (W south min accepted 8.12 m, wall min 8.06 m — other-road
    proximity at the east crossing, north-chain offset min 18.31 m —
    row2 min 8.66 m, screen min 10.90 m; E min 12.2 m, runtime guard
    >12 m), >11 m from every building polygon edge (runtime guard now
    in _ut_ok, segs prefiltered to the W/E corridors; W south min
    99.9 m, wall min 125.7 m, row2 min 122.6 m, screen min 135.6 m;
    E specimen/treeline mins 17.2/17.0 m), median guard unchanged in
    _ut_ok (north rows min 40.8 / 48.1 m and screen 33.3 m from the
    south chain, so never in the <13 m-both band), >=9 m pairwise
    south/E (W min 9.1 m), >=5 m pairwise north tree rows / >=4 m
    screen bushes (Jimmy precedents; north sim pairwise min 4.12 m).
    Accepted sampler minima: W south -31.58, E spec -13.2,
    treeline -12.91.
    Lakebed raise: wall (and row2 inside Z2) bases are _raised_z
    (toward -31.15 at >=20 m from a road, Z2 border ramp inside;
    acceptance >=-32.0 = water +0.1 so the border-ramp band plants on
    raised land just above the plane); row2 outside Z2 keeps its
    embankment fallback. Stage-1 terrain verts carry the same profile,
    so raised bases sit on the mesh (sim max +0.03 m vs north-grader
    raised ground); screen embankment toes can sit above the lakebed
    mesh in-Z2 (sim max +3.59 m, masked by the road skirt from the
    carriageway).
    Prototype linked-duplicates mirror
    _sw_tree (proto mesh check, hidden-template flags restored, sink
    0.1 vs sampler/grader-embankment base).
    Idempotent via US72TailsTerr_*.
    - R22 forest blocks (code-only; python-simulated 2026-12-12,
      Random(20261226)): south block (15-70 m south of the south
      chains, centreline within 310 m of the W pano): 128
      accepted / 63 rejected of 191 -- replaces the _W_S literal
      south trees + south screen station row. North block
      (15-70 m north, pano +/-300 m arc): 107/54 of 161 --
      replaces wall+row2 station rows (row2 counter 0).
      South-of-creek backdrop rect x-600..0, y-1900..-1750:
      291/238 of 529. Bush clusters: 60 clusters, 184 bushes
      (31 north-centred, 153 south; replaces the north inner
      screen). E specimens/treeline unchanged: 14 + 21. Stage
      total (sim): 745 accepted, pano min 13.8 m.
    - R23 canopy closure (code-only; python-simulated 2026-12-12,
      Random(20261226), guards mirrored): near sub-band (15-35 m)
      attempts x1.8 in south block, north block and the backdrop's
      north strip (y-1785..-1750); far attempts, varied scale
      1.6-3.1, jitter and 25% skips unchanged. Sim: south 56/246
      (was 44/191 replicated from current code -- the R22 bullet's
      128/191 is NOT reproduced: south bases are sampler-based and
      ~60% of the band is lakebed < -32.0), north 97/207 (was
      82/161), backdrop 175/627 (was 154/529; R22 bullet's 291
      likewise not reproduced). Bush clusters 2-4 at scale
      0.9-1.4, pano keep-out 18 m: 60 clusters, 161 accepted
      (was 164).
    NOTE: not yet registered in build_in_blender run_all (boss wires
    the call); no Blender run was made for this code-only slice.
    - R24 understory/carpet/creek (code-only, python-simmed): bush
      clusters -> gothic_oak/common_2 small trees scale 0.8-1.3, 2-5
      per cluster, pano keep-out 18 m, 60 clusters kept; litter carpets
      10-17 m offsets (north grader+0.03 floored -31.5, south
      sampler+0.03); creek near-bank fill x-550..-50, y-1700..-1760,
      500 attempts, pair >=5 m, base >=-32.0 (sim in code below).
    - R33 placement/density (critic R32: spaced blobs on bare lawn,
      no understory, toy tiered pines at roadside; code-only,
      python-simmed 2026-12-13, Random(20261226) block stream +
      fresh Random(20261235) edge loop, guards mirrored incl. the
      R28 feather): south+north near sub-bands (15-35 m) attempts
      x3 vs R23 (mult 1.8 -> 5.4), near pair >=7 -> >=4 m (pair the
      dominant _ut_ok guard reject in the north block): sim north
      419 att / 146 acc (near 113 over 10,006 m2 = ~1/89 m2, was
      30 = 1/334 at current code), south 497 att / 84 acc (near 66
      = 1/179 m2 gross, ~1/72 m2 on plantable ground -- ~60% of
      the south band is lakebed below the -32.0 sampler floor, so
      the gross density is floor-capped). Backdrop attempts/pair
      unchanged (rect block, not a road-offset band). Edge
      understory: R24 small trees (gothic_oak/common_2, scale
      0.8-1.3) at jittered 4-6 m stations, offsets 7.5-11 m on
      both outer edges (south segs + north pano+/-300 m arc),
      pano keep-out 15 m, pair >=2.5 m. Roadside pine swap:
      pine_2/dark_cypress at final offset <35 m -> gothic_oak in
      the south/north blocks (after the feather jitter), at road
      distance <35 m in the backdrop block and in _place (E
      tables; their pines sit >=35 m out, sim 0 swaps there);
      pines kept only >=35 m deep. Sim counts: edge understory
      144 accepted (south 86 + north 58), pine swaps 43 accepted
      (south 14 + north 24 + backdrop 5), zero accepted pines at
      final offset <35 m in the south/north blocks.
    - R34 brush wall (critic R33 #1/#2 ground-line closure;
      code-only, python-simmed 2026-12-13, Random(20261239)):
      brush_wall segments (6 m along X) ~4.5 m stepped (+/-1.2
      jitter, offsets 6.5-9.5 m, heading +/-8 deg, scale 0.9-1.4)
      on the outer edges within pano +/-350 m (south chains
      midpoint<=350 m, north arc _s_pano+/-350), placed last, no
      pair guard. Sim: south 134/147 (water 13), north 91/123
      (pano 4, water 25, road 3); 225 total.
    """
    cols = ensure_collections()
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("US72TailsTerr_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    # R24 litter carpet ribbons (Jimmy/Lee pattern): brown Mat_Lot_Dirt.
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    M_LEAF_UT = len(materials)
    # R25 #2: dedicated flat solid brown (see JimmyTerr note).
    materials.append(_make_solid_material(
        "Mat_LitterBrown", (0.10, 0.07, 0.04, 1.0), 1.0, specular=0.0))
    # R25 #3: flat grass-green creek-bank ribbon material (no texture).
    M_BANK_UT = len(materials)
    materials.append(_make_solid_material(
        "Mat_SkirtGrass", (0.15, 0.19, 0.07, 1.0), 1.0, specular=0.0))
    _ut_detail = MeshBuffer()
    _bank_ut_n = [0]
    _litter_ut_n = [0]

    # Every clipped road segment, for the centreline guard.
    _road_segs = []
    for r in osm["roads"]:
        _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        for _cp in clip_polyline_to_rect(_pts, *FOCUS_RECT):
            _road_segs.extend(zip(_cp, _cp[1:]))

    def _seg_dist(px, py, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / l2))
        return math.hypot(px - (a[0] + dx * t), py - (a[1] + dy * t))

    def _road_dist(x, y):
        return min((_seg_dist(x, y, a, b) for a, b in _road_segs), default=1e9)

    def _raised_z(tx, ty):
        # Lakebed-raise ground (stage-1 mesh profile): sampler lifted toward
        # -31.15 inside RAISE_ZONES, no lift within 12 m of any road.
        return raised_ground_z(tx, ty, sampler.sample(tx, ty), _road_dist(tx, ty))

    # Building polygon edges near the W/E corridors, for the >11 m guard
    # (prefilter covers any building within 11 m of a candidate).
    _bldg_segs = []
    for _b in osm.get("buildings", []):
        _bp = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b.get("coords", [])]
        if len(_bp) >= 2 and _bp[0] == _bp[-1]:
            _bp = _bp[:-1]
        if len(_bp) < 3:
            continue
        _bx0, _bx1 = min(p[0] for p in _bp), max(p[0] for p in _bp)
        _by0, _by1 = min(p[1] for p in _bp), max(p[1] for p in _bp)
        if not ((_bx1 >= -750.0 and _bx0 <= 200.0
                 and _by1 >= -1950.0 and _by0 <= -1450.0)
                or (_bx1 >= 2750.0 and _bx0 <= 3950.0
                    and _by1 >= -3250.0 and _by0 <= -2450.0)):
            continue
        _bldg_segs.extend(zip(_bp, _bp[1:] + _bp[:1]))

    def _bldg_dist(x, y):
        return min((_seg_dist(x, y, a, b) for a, b in _bldg_segs), default=1e9)

    _ut_accepted: list[tuple[float, float]] = []
    _ut_trees = [0]
    _pine_swaps_ut = 0  # R33 #4 (init before _place calls at stage end)
    _median_chains_w = _us72_median_chains(osm, lat0, lon0)

    def _ut_ok(tx, ty, min_samp, min_road, base_z=None, min_pair=9.0):
        if _near_pano(tx, ty):  # R22 global pano keep-out (12 m)
            return False
        # base_z: embankment/grader ground for the north rows (Jimmy east
        # pattern), else raw sampler; north callers pass the embankment
        # floor (road_z-cap) as min_samp so base_z is the acceptance floor.
        if _in_us72_median(tx, ty, _median_chains_w):
            return False  # median-band trees in the coded _W list (measured
            # 26/84, incl. pine_2 27 m west of the W pano) — r20 yaw270 defect
        if (base_z if base_z is not None else sampler.sample(tx, ty)) < min_samp:
            return False
        if _road_dist(tx, ty) <= min_road:
            return False
        if _road_edge_dist(osm, tx, ty) < 8.0:  # slice-7: >=8m from carriageway edge
            return False
        if _bldg_dist(tx, ty) <= 11.0:
            return False
        return all(math.hypot(tx - ax, ty - ay) >= min_pair
                   for ax, ay in _ut_accepted)

    def _ut_tree(proto_name, tx, ty, rot_z, tscale, label, base_z=None):
        # Linked-duplicate placement mirroring _sw_tree guards.
        if proto_name in ("pine_2", "dark_cypress") and _near_pano(tx, ty, 60.0):
            proto_name = "gothic_oak"  # R28/R30 #1: tiered pine crops pano foregrounds (25 -> 60 m)
        proto = bpy.data.objects.get(proto_name)
        if proto is None or proto.type != "MESH":
            return False
        dup = proto.copy()
        dup.name = f"US72TailsTerr_{label}"
        col.objects.link(dup)
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = (tx, ty, (base_z if base_z is not None
                                  else sampler.sample(tx, ty)) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        dup.scale = tscale
        _ut_accepted.append((tx, ty))
        _ut_trees[0] += 1
        return True

    def _place(table, prefix, min_samp, min_road):
        # R21 scale-down: literal-table trees x0.52 (_W 2.8-3.6 ->
        # 1.46-1.87, E spec 3.0-3.6 -> 1.56-1.87, E line 3.2-3.6 -> 1.66-1.87).
        nonlocal _pine_swaps_ut
        placed = 0
        for i, (sp, tx, ty, rot, sc) in enumerate(table):
            _sc2 = sc * 0.52
            # R33 #4: no roadside pines <35 m (E tables sit >=35 m
            # out in sim, so this is a guard, not a change, there).
            _ut_swapped = (sp in ("pine_2", "dark_cypress")
                           and _road_dist(tx, ty) < 35.0)
            if _ut_swapped:
                sp = "gothic_oak"
            if _ut_ok(tx, ty, min_samp, min_road) and _ut_tree(
                    sp, tx, ty, rot, (_sc2, _sc2, _sc2 * 1.08),
                    f"{prefix}_{i:03d}"):
                if _ut_swapped:
                    _pine_swaps_ut += 1
                placed += 1
        return placed

    # R22: _W literal south table deleted -- replaced by the
    # south forest block below (_W_S partition gone with it).
    _E_SPEC = (
        ("gothic_oak",2890.0,-2960.0,0.4,3.0), ("common_3",2970.0,-3060.0,1.47,3.3), ("common_2",3010.0,-3140.0,2.54,3.6),
        ("birch_1",2980.0,-2760.0,3.61,3.2), ("gothic_oak",2920.0,-2760.0,4.68,3.5), ("gothic_oak",3260.0,-2780.0,5.75,3.1),
        ("common_3",3320.0,-2780.0,0.5368,3.4), ("common_2",3300.0,-3040.0,1.6068,3.0), ("birch_1",3280.0,-3100.0,2.6768,3.6),
        ("gothic_oak",3360.0,-3020.0,3.7468,3.3),
        # AF-036 yard trees at the Comer St ranches (642670938 W / 642670964
        # E): python-verified bldg 12.3-19.0 m, road 28-53 m, sampler >-10.
        ("gothic_oak",3048.0,-2968.0,0.9,3.2), ("common_2",3062.0,-2946.0,1.8,3.4),
        ("common_3",3125.0,-2962.0,2.7,3.3), ("gothic_oak",3148.0,-3010.0,3.6,3.5),
    )
    _E_LINE = (
        ("gothic_oak",3380.0,-2600.0,0.2,3.2), ("common_2",3400.9,-2607.3,1.17,3.5), ("pine_2",3421.8,-2614.5,2.14,3.6),
        ("common_3",3442.7,-2621.8,3.11,3.3), ("birch_1",3463.6,-2629.1,4.08,3.4), ("gothic_oak",3484.5,-2636.4,5.05,3.2),
        ("common_2",3505.5,-2643.6,6.02,3.5), ("pine_2",3526.4,-2650.9,0.7068,3.6), ("common_3",3547.3,-2658.2,1.6768,3.3),
        ("birch_1",3568.2,-2665.5,2.6468,3.4), ("gothic_oak",3589.1,-2672.7,3.6168,3.2), ("common_2",3610.0,-2680.0,4.5868,3.5),
        ("pine_2",3630.9,-2687.3,5.5568,3.6), ("common_3",3651.8,-2694.5,0.2436,3.3), ("birch_1",3714.5,-2716.4,1.2136,3.4),
        ("gothic_oak",3735.5,-2723.6,2.1836,3.2), ("common_2",3756.4,-2730.9,3.1536,3.5), ("pine_2",3777.3,-2738.2,4.1236,3.6),
        ("common_3",3798.2,-2745.5,5.0936,3.3), ("birch_1",3819.1,-2752.7,6.0636,3.4), ("gothic_oak",3840.0,-2760.0,0.7504,3.2),
    )

    # --- North embankment wall + row2 (6924/6921 chain) ---
    # Stage-1-identical corridor grader for the two north pieces (Jimmy
    # McLean pattern): per-way smooth profile (min_road_z water+0.35,
    # trunk lift), split by bridge spans, graded width+3.6. The chain
    # profile/line are west->east per piece, so the bridge gap between
    # the pieces is the straight joint segment (road_z interpolates it).
    _n_by = {int(r["id"]): r for r in osm["roads"]}
    _n_water = []
    for _nw in osm["water"]:
        _nwpts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _nw["coords"]]
        _n_water.extend(clip_polyline_to_rect(_nwpts, *FOCUS_RECT))
    _nprof: list[tuple[float, float, float]] = []
    _n_entries: list[tuple] = []
    _n_line: list[tuple[float, float]] = []
    for _wid in (1540106924, 1540106921):
        _nr = _n_by.get(_wid)
        if _nr is None:
            continue
        _npts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _nr["coords"]]
        _npieces = clip_polyline_to_rect(_npts, *FOCUS_RECT)
        if not _npieces:
            continue
        _ncp = max(_npieces, key=lambda c: sum(
            math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(c, c[1:])))
        _ntier = classify_road_tier(_nr.get("name", ""), _nr.get("highway", ""), _ncp)
        _nwidth = road_width_for_highway(_nr.get("highway", ""), _ntier)
        _ntrunk = (_nr.get("highway") or "").lower() in ("trunk", "trunk_link", "motorway")
        if _ntrunk and _ntier == "tier1":
            _nwidth = 17.0
        _nspans = find_bridge_segments(_ncp, _n_water, is_bridge_tag=bool(_nr.get("bridge")))
        _ncross = find_bridge_crossings(_ncp, _n_water, is_bridge_tag=bool(_nr.get("bridge")))
        if _nspans or _ncross:
            _np3 = smooth_road_profile(_ncp, sampler, water_z=-32.1,
                                       bridge_spans=_nspans, bridge_crossings=_ncross,
                                       min_road_z=-32.1 + 0.35)
        else:
            _np3 = smooth_road_profile(_ncp, sampler, min_road_z=-32.1 + 0.35)
        _nlift = 0.08 if (_ntrunk and _ntier == "tier1") else 0.05
        _np3 = [(px, py, pz + _nlift) for px, py, pz in _np3]
        _nout, _nspan = split_grading_by_bridge(_ncp, _np3, _nspans, _ncross, 25.0)
        _n_entries += [(extend_polyline_ends(gp, FOCUS_RECT), _nwidth + 3.6, False, 0.0)
                       for gp in _nout]
        _n_entries += [(extend_polyline_ends(gp, FOCUS_RECT), _nwidth + 3.6, True, 0.0)
                       for gp in _nspan]
        _nseg = list(_ncp)
        _nrev = _nseg[0][0] > _nseg[-1][0]
        if _nrev:
            _nseg.reverse()
        _n_line.extend(_nseg)
        _nprof.extend(list(reversed(_np3)) if _nrev else _np3)
    _n_grader = GroundGrader(_n_entries) if _n_entries and _nprof else None

    def _n_road_z_at(qx, qy):
        # Smoothed profile z at the nearest centreline segment (Jimmy
        # pattern). Grader ground_z is cut-only (reads lakebed over the
        # inlet), so embankment bases key off this profile z.
        if not _nprof:
            return sampler.sample(qx, qy)
        _bd, _bz = 1e18, _nprof[0][2]
        for _a, _b in zip(_nprof, _nprof[1:]):
            _dx, _dy = _b[0] - _a[0], _b[1] - _a[1]
            _l2 = _dx * _dx + _dy * _dy
            _t = (0.0 if _l2 < 1e-12 else
                  max(0.0, min(1.0, ((qx - _a[0]) * _dx + (qy - _a[1]) * _dy) / _l2)))
            _d = math.hypot(qx - (_a[0] + _dx * _t), qy - (_a[1] + _dy * _t))
            if _d < _bd:
                _bd, _bz = _d, _a[2] + (_b[2] - _a[2]) * _t
        return _bz

    def _n_cumlen(points):
        cum = [0.0]
        for a, b in zip(points, points[1:]):
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        return cum

    def _n_arc_at(points, cum, s):
        s = max(0.0, min(cum[-1], s))
        i = 0
        while i < len(points) - 2 and cum[i + 1] < s:
            i += 1
        a, b = points[i], points[i + 1]
        seg = cum[i + 1] - cum[i]
        t = (s - cum[i]) / seg if seg > 1e-9 else 0.0
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                (b[0] - a[0]) / ln, (b[1] - a[1]) / ln)

    # R22 south forest block (critic R22: _W literal south rows +
    # bush screen read as spaced trunks on lawn): seeded scatter
    # 15-70 m south of the south chains within 310 m of the W pano
    # (old screen extent), ~1 per 170 m2, pair >=7 m, median/building/
    # road/pano guards in _ut_ok. AF-099b (R23 AF-091/097): scale
    # 1.6-3.1, ~25% random skips, bases follow the sampler (no -31.5
    # clamp shelf — flat-topped wall); only underwater avoidance
    # (base >= -32.0, water -32.1 + 0.1) rejects.
    _rng_ut = __import__("random").Random(20261226)
    _rng_ut_us = __import__("random").Random(20261235)  # R33 #2 edge understory
    _edge_under_ut = _edge_under_rej_ut = 0  # R33 #2 (init before south loop)
    _UT_SPECIES = ("gothic_oak", "common_2", "common_3", "pine_2",
                   "common_2", "common_3", "gothic_oak", "pine_2")
    _block_pts = []  # (x, y, side) side 'N'/'S', for bush clusters
    _w_n = 0
    _south_block_rej = 0
    _north_block_rej = 0
    _south_segs = []
    for _sline in _median_chains_w[1]:
        for _a, _b in zip(_sline, _sline[1:]):
            _mx, _my = (_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2
            if math.hypot(_mx + 310.6, _my + 1678.7) <= 310.0:
                _south_segs.append((_a, _b, math.hypot(_b[0] - _a[0],
                                                        _b[1] - _a[1])))
    _south_len = sum(_l for _a, _b, _l in _south_segs)
    # R23: near sub-band (15-35 m) attempts x1.8; far unchanged.
    # R33 #1: near attempts x3 vs R23 (mult 1.8 -> 5.4), near pair
    # >=7 -> >=4 m in the acceptance calls below.
    _south_near = int(_south_len * 20.0 / 170.0 * 5.4)
    _south_attempts = _south_near + int(_south_len * 35.0 / 170.0)
    for _bi in range(_south_attempts):
        if _rng_ut.random() < 0.25:  # AF-091/097: break uniform density
            _south_block_rej += 1
            continue
        _pick = _rng_ut.uniform(0.0, _south_len)
        _a, _b, _sl = _south_segs[-1]
        _acc = 0.0
        for _sa, _sb, _sl2 in _south_segs:
            if _pick <= _acc + _sl2:
                _a, _b, _sl = _sa, _sb, _sl2
                break
            _acc += _sl2
        _t = _rng_ut.uniform(0.0, 1.0)
        # South side of this segment = perp sign landing nearer the
        # south chain (midpoint test; the candidate test below rechecks).
        _mx2, _my2 = (_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2
        _dx0, _dy0 = _b[0] - _a[0], _b[1] - _a[1]
        _ln0 = math.hypot(_dx0, _dy0) or 1.0
        _sgn = 1.0 if _lines_dist(
            _mx2 - _dy0 / _ln0 * 30.0, _my2 + _dx0 / _ln0 * 30.0,
            _median_chains_w[1]) < _lines_dist(
            _mx2 - _dy0 / _ln0 * 30.0, _my2 + _dx0 / _ln0 * 30.0,
            _median_chains_w[0]) else -1.0
        _off = (_rng_ut.uniform(15.0, 35.0) if _bi < _south_near
                else _rng_ut.uniform(35.0, 70.0))
        _sp = _rng_ut.choice(_UT_SPECIES)
        _sc = _rng_ut.uniform(1.6, 3.1)
        _rot = _rng_ut.uniform(0.0, 6.2832)
        _bx, _by = _a[0] + (_b[0] - _a[0]) * _t, _a[1] + (_b[1] - _a[1]) * _t
        _dx, _dy = _b[0] - _a[0], _b[1] - _a[1]
        _ln = math.hypot(_dx, _dy) or 1.0
        _px, _py = -_dy / _ln, _dx / _ln
        _tx, _ty = _bx + _px * _sgn * _off, _by + _py * _sgn * _off
        # R28 #6: feather band edges (offset 15/70 + segment ends):
        # acceptance ramp + scaled jitter within 30 m of any edge.
        _d_edge = min(_off - 15.0, 70.0 - _off, _t * _sl, (1.0 - _t) * _sl)
        if _d_edge < 30.0:
            _f_edge = 1.0 - max(_d_edge, 0.0) / 30.0
            if _rng_ut.random() < 0.5 * _f_edge:
                _south_block_rej += 1
                continue
            _off = max(12.0, min(90.0, _off + _rng_ut.uniform(-20.0, 20.0) * _f_edge))
            _along = max(0.0, min(_sl, _t * _sl
                                   + _rng_ut.uniform(-20.0, 20.0) * _f_edge))
            _bx, _by = (_a[0] + _dx / _ln * _along, _a[1] + _dy / _ln * _along)
            _tx, _ty = _bx + _px * _sgn * _off, _by + _py * _sgn * _off
        _bz = sampler.sample(_tx, _ty)
        # R33 #4: swap on the FINAL offset (after feather jitter).
        _s_swapped = _off < 35.0 and _sp in ("pine_2", "dark_cypress")
        if _s_swapped:
            _sp = "gothic_oak"
        if (_lines_dist(_tx, _ty, _median_chains_w[1])
                < _lines_dist(_tx, _ty, _median_chains_w[0])
                and _ut_ok(_tx, _ty, -32.0, 8.0, base_z=_bz,
                           min_pair=4.0 if _bi < _south_near else 7.0)
                and _ut_tree(_sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                             f"WSouthBlock_{_bi:04d}", base_z=_bz)):
            if _s_swapped:
                _pine_swaps_ut += 1
            _w_n += 1
            _block_pts.append((_tx, _ty, "S"))
        else:
            _south_block_rej += 1

    # R33 #2 south edge understory (critic R32: woods-to-shoulder
    # gap): R24 small trees at jittered 4-6 m stations along the
    # south segs, offsets 7.5-11 m south, pano keep-out 15 m,
    # pair >=2.5 m; _ut_ok guards (median/road/building) apply.
    for _a, _b, _sl in _south_segs:
        _mx2, _my2 = (_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2
        _dx0, _dy0 = _b[0] - _a[0], _b[1] - _a[1]
        _ln0 = math.hypot(_dx0, _dy0) or 1.0
        _sgn_us = 1.0 if _lines_dist(
            _mx2 - _dy0 / _ln0 * 30.0, _my2 + _dx0 / _ln0 * 30.0,
            _median_chains_w[1]) < _lines_dist(
            _mx2 - _dy0 / _ln0 * 30.0, _my2 + _dx0 / _ln0 * 30.0,
            _median_chains_w[0]) else -1.0
        _pxl, _pyl = -_dy0 / _ln0, _dx0 / _ln0
        _along_us = _rng_ut_us.uniform(4.0, 6.0)
        while _along_us <= _sl:
            _t_us = _along_us / _sl
            _off = _rng_ut_us.uniform(7.5, 11.0)
            _sp = _rng_ut_us.choice(("gothic_oak", "common_2"))
            _sc = _rng_ut_us.uniform(0.8, 1.3)
            _rot = _rng_ut_us.uniform(0.0, 6.2832)
            _bx, _by = (_a[0] + (_b[0] - _a[0]) * _t_us,
                        _a[1] + (_b[1] - _a[1]) * _t_us)
            _tx, _ty = _bx + _pxl * _sgn_us * _off, _by + _pyl * _sgn_us * _off
            _bz = sampler.sample(_tx, _ty)
            if not _near_pano(_tx, _ty, 15.0) and _ut_ok(
                    _tx, _ty, -32.0, 8.0, base_z=_bz, min_pair=2.5) \
                    and _ut_tree(_sp, _tx, _ty, _rot, (_sc, _sc, _sc),
                                 f"WSEdgeUnder_{_edge_under_ut:04d}",
                                 base_z=_bz):
                _edge_under_ut += 1
                _block_pts.append((_tx, _ty, "S"))
            else:
                _edge_under_rej_ut += 1
            _along_us += _rng_ut_us.uniform(4.0, 6.0)

    _wn1 = 0
    _wn2 = 0
    _wn3 = 0
    _n_species = ("gothic_oak", "common_2", "common_3",
                  "birch_1", "gothic_oak", "pine_2")
    if _n_grader is not None and len(_n_line) >= 2:
        _cum_n = _n_cumlen(_n_line)
        _pano_w = (-310.6, -1678.7)
        _s_pano, _bdmin = 0.0, 1e18
        for _i, (_aa, _bb) in enumerate(zip(_n_line, _n_line[1:])):
            _dx, _dy = _bb[0] - _aa[0], _bb[1] - _aa[1]
            _l2 = _dx * _dx + _dy * _dy or 1e-9
            _t = max(0.0, min(1.0, ((_pano_w[0] - _aa[0]) * _dx
                                    + (_pano_w[1] - _aa[1]) * _dy) / _l2))
            _qd = math.hypot(_pano_w[0] - (_aa[0] + _dx * _t),
                             _pano_w[1] - (_aa[1] + _dy * _t))
            if _qd < _bdmin:
                _bdmin, _s_pano = _qd, _cum_n[_i] + _t * math.sqrt(_l2)
        _s_lo = max(0.0, _s_pano - 300.0)
        _s_hi = min(_cum_n[-1], _s_pano + 300.0)
        # R22 north forest block (replaces wall + row2 station rows):
        # seeded scatter 15-70 m north of the north chain, pano
        # +/-300 m arc, ~1 per 170 m2, pair >=7 m. Bases: inside Z2
        # _raised_z >=-32.0; outside Z2 the old row2 embankment rule
        # max(grader, road_z-2.4) as base+floor (inside _n_grader block).
        # R23: near sub-band (15-35 m) attempts x1.8; far unchanged.
        # R33 #1: near attempts x3 (mult 1.8 -> 5.4), near pair ->4 m.
        _north_near = int((_s_hi - _s_lo) * 20.0 / 170.0 * 5.4)
        _north_attempts = _north_near + int((_s_hi - _s_lo) * 35.0 / 170.0)
        for _bi in range(_north_attempts):
            if _rng_ut.random() < 0.25:  # AF-091/097: same break-up as south
                _north_block_rej += 1
                continue
            _s = _rng_ut.uniform(_s_lo, _s_hi)
            _off = (_rng_ut.uniform(15.0, 35.0) if _bi < _north_near
                    else _rng_ut.uniform(35.0, 70.0))
            # R28 #6: feather band/arc edges (offset 15/70, arc ends):
            # acceptance ramp + scaled jitter within 30 m of any edge.
            _d_edge = min(_off - 15.0, 70.0 - _off, _s - _s_lo, _s_hi - _s)
            if _d_edge < 30.0:
                _f_edge = 1.0 - max(_d_edge, 0.0) / 30.0
                if _rng_ut.random() < 0.5 * _f_edge:
                    _north_block_rej += 1
                    continue
                _off = max(12.0, min(90.0, _off + _rng_ut.uniform(-20.0, 20.0) * _f_edge))
                _s = max(0.0, min(_cum_n[-1], _s
                                   + _rng_ut.uniform(-20.0, 20.0) * _f_edge))
            _sp = _rng_ut.choice(_UT_SPECIES)
            # R33 #4: swap on the final offset (feather already ran).
            _n_swapped = _off < 35.0 and _sp in ("pine_2", "dark_cypress")
            if _n_swapped:
                _sp = "gothic_oak"
            _sc = _rng_ut.uniform(1.6, 3.1)
            _rot = _rng_ut.uniform(0.0, 6.2832)
            _x, _y, _dx, _dy = _n_arc_at(_n_line, _cum_n, _s)
            _px, _py = -_dy, _dx
            _tx, _ty = _x + _px * _off, _y + _py * _off
            _rz = _n_road_z_at(_x, _y)
            _gz = _n_grader.ground_z(_tx, _ty, sampler)
            if in_raise_zone(_tx, _ty):
                _bz, _ms = _raised_z(_tx, _ty), -32.0
            else:
                _bz, _ms = max(_gz, _rz - 2.4), _rz - 2.4
            if _ut_ok(_tx, _ty, _ms, 8.0, base_z=_bz,
                      min_pair=4.0 if _bi < _north_near else 7.0) and _ut_tree(
                    _sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                    f"WNorthBlock_{_bi:04d}", base_z=_bz):
                if _n_swapped:
                    _pine_swaps_ut += 1
                _wn1 += 1
                _block_pts.append((_tx, _ty, "N"))
            else:
                _north_block_rej += 1
        # R33 #2 north edge understory: R24 small trees at jittered
        # 4-6 m stations, offsets 7.5-11 m north of the north chain
        # (pano +/-300 m arc), pano keep-out 15 m, pair >=2.5 m;
        # bases/floors mirror the north block above.
        _s_us = _s_lo + _rng_ut_us.uniform(4.0, 6.0)
        while _s_us <= _s_hi:
            _off = _rng_ut_us.uniform(7.5, 11.0)
            _sp = _rng_ut_us.choice(("gothic_oak", "common_2"))
            _sc = _rng_ut_us.uniform(0.8, 1.3)
            _rot = _rng_ut_us.uniform(0.0, 6.2832)
            _x, _y, _dx, _dy = _n_arc_at(_n_line, _cum_n, _s_us)
            _px, _py = -_dy, _dx
            _tx, _ty = _x + _px * _off, _y + _py * _off
            _rz = _n_road_z_at(_x, _y)
            _gz = _n_grader.ground_z(_tx, _ty, sampler)
            if in_raise_zone(_tx, _ty):
                _bz, _ms = _raised_z(_tx, _ty), -32.0
            else:
                _bz, _ms = max(_gz, _rz - 2.4), _rz - 2.4
            if not _near_pano(_tx, _ty, 15.0) and _ut_ok(
                    _tx, _ty, _ms, 8.0, base_z=_bz, min_pair=2.5) \
                    and _ut_tree(_sp, _tx, _ty, _rot, (_sc, _sc, _sc),
                                 f"WNEdgeUnder_{_edge_under_ut:04d}",
                                 base_z=_bz):
                _edge_under_ut += 1
                _block_pts.append((_tx, _ty, "N"))
            else:
                _edge_under_rej_ut += 1
            _s_us += _rng_ut_us.uniform(4.0, 6.0)
        # R29 #1b: north litter PATCHES replace the R24 continuous
        # 10-17 m carpet ribbon (flat brown band): ~420 scattered
        # 2.5-5 m discs over the pano +/-300 m arc at offsets 11-17 m
        # (similar total area) + under north-block trees near the road.
        # z = north-grader ground +0.03 floored -31.5 (kept).
        _rng_lit_ut = __import__("random").Random(20261230)

        def _ut_patch_n_z(_tx, _ty):
            return max(_n_grader.ground_z(_tx, _ty, sampler) + 0.03, -31.5)

        for _pi in range(420):
            _x, _y, _dx, _dy = _n_arc_at(
                _n_line, _cum_n, _rng_lit_ut.uniform(_s_lo, _s_hi))
            _o = _rng_lit_ut.uniform(11.0, 17.0)
            _lx, _ly = _x - _dy * _o, _y + _dx * _o
            if _near_pano(_lx, _ly, 15.0):
                continue  # R31 #4: pano keep-out
            _append_litter_patch(
                _ut_detail, _lx, _ly,
                _rng_lit_ut, M_LEAF_UT, _ut_patch_n_z)
            _litter_ut_n[0] += 1
        for _tx, _ty, _sd in _block_pts:
            if _sd == "N" and _rng_lit_ut.random() >= 0.5 \
                    and 10.0 <= _lines_dist(_tx, _ty, _median_chains_w[0]) <= 35.0:
                _lx, _ly = (_tx + _rng_lit_ut.uniform(-2.0, 2.0),
                            _ty + _rng_lit_ut.uniform(-2.0, 2.0))
                if not _near_pano(_lx, _ly, 15.0):  # R31 #4: pano keep-out
                    _append_litter_patch(
                        _ut_detail, _lx, _ly,
                        _rng_lit_ut, M_LEAF_UT, _ut_patch_n_z)
                    _litter_ut_n[0] += 1

    # R22 south-of-creek backdrop block + bush clusters (critic R22:
    # white void at yaw180/270 south of the creek bridge): uniform
    # scatter x-600..0, y-1900..-1750 across the south bank, ~1 per
    # 170 m2. AF-091/097 (R23): y jitter +-15 m (ragged rect edges),
    # scale 1.6-3.1, ~25% skips, bases follow _raised_z with only
    # underwater avoidance (>= -32.0) — the -31.5 clamp shelf made a
    # flat-topped wall slab.
    _back_n = 0
    _sscr_n = 0
    _back_rej = 0
    _clusters_ut = 0
    # R23: north strip y-1785..-1750 (nearest the road/creek edge of
    # the rect) attempts x1.8; rest unchanged. Jitter/skips kept.
    _back_near = int(600.0 * 35.0 / 170.0 * 1.8)
    _back_attempts = _back_near + int(600.0 * 115.0 / 170.0)
    for _fi in range(_back_attempts):
        if _rng_ut.random() < 0.25:
            _back_rej += 1
            continue
        _tx = _rng_ut.uniform(-600.0, 0.0)
        if _fi < _back_near:
            _ty = _rng_ut.uniform(-1785.0, -1750.0) + _rng_ut.uniform(-15.0, 15.0)
        else:
            _ty = _rng_ut.uniform(-1900.0, -1785.0) + _rng_ut.uniform(-15.0, 15.0)
        # R28 #6: feather rect borders (x-600..0, y-1900..-1750):
        # acceptance ramp + scaled jitter within 30 m of any border.
        _d_edge = min(_tx + 600.0, -_tx, _ty + 1900.0, -1750.0 - _ty)
        if _d_edge < 30.0:
            _f_edge = 1.0 - max(_d_edge, 0.0) / 30.0
            if _rng_ut.random() < 0.5 * _f_edge:
                _back_rej += 1
                continue
            _tx += _rng_ut.uniform(-20.0, 20.0) * _f_edge
            _ty += _rng_ut.uniform(-20.0, 20.0) * _f_edge
        _sp = _rng_ut.choice(_UT_SPECIES)
        # R33 #4: swap roadside pines (<35 m from any centreline) at
        # the species point (attempts/pair unchanged in this block).
        _b_swapped = (_sp in ("pine_2", "dark_cypress")
                      and _road_dist(_tx, _ty) < 35.0)
        if _b_swapped:
            _sp = "gothic_oak"
        _sc = _rng_ut.uniform(1.6, 3.1)
        _rot = _rng_ut.uniform(0.0, 6.2832)
        _bz = _raised_z(_tx, _ty)
        if _ut_ok(_tx, _ty, -32.0, 8.0, base_z=_bz, min_pair=7.0) and _ut_tree(
                _sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                f"WSouthBack_{_fi:04d}", base_z=_bz):
            if _b_swapped:
                _pine_swaps_ut += 1
            _back_n += 1
            _block_pts.append((_tx, _ty, "S"))
        else:
            _back_rej += 1
    # R24 creek near-bank fill (us72w_yaw180 centre-left white band):
    # dense small trees south of the south carriageway, x-550..-50,
    # y-1700..-1760, occluding the trench/water from the pano
    # (-310.6,-1678.7) looking south. Sim: sampler in the rect spans
    # -36.1..-8.0 (19% below the -32.1 plane, in the creek trench);
    # the -32.0 base guard keeps trees on the banks, pair >=5 m.
    _rng_creek = __import__("random").Random(20261227)
    _creek_n = 0
    _creek_rej = 0
    for _ci in range(500):
        _tx = _rng_creek.uniform(-550.0, -50.0)
        # R26: north edge to y-1692 (touching the carriageway skirt); half the
        # attempts concentrated in the near-edge band y-1705..-1692 so the
        # strip between carriageway toe and the R25 ribbon is tree-occluded.
        _ty = (_rng_creek.uniform(-1705.0, -1692.0) if _ci % 2 == 0
               else _rng_creek.uniform(-1760.0, -1692.0))
        # R28 #6: feather rect borders (x-550..-50, y-1760..-1692).
        _d_edge = min(_tx + 550.0, -50.0 - _tx, _ty + 1760.0, -1692.0 - _ty)
        if _d_edge < 30.0:
            _f_edge = 1.0 - max(_d_edge, 0.0) / 30.0
            if _rng_creek.random() < 0.5 * _f_edge:
                _creek_rej += 1
                continue
            _tx += _rng_creek.uniform(-20.0, 20.0) * _f_edge
            _ty += _rng_creek.uniform(-20.0, 20.0) * _f_edge
        _sp = _rng_creek.choice(("gothic_oak", "common_2"))
        _sc = _rng_creek.uniform(0.8, 1.3)
        _rot = _rng_creek.uniform(0.0, 6.2832)
        _bz = _raised_z(_tx, _ty)
        if not _near_pano(_tx, _ty, 18.0) and _ut_ok(
                _tx, _ty, -31.5, 8.0, base_z=_bz, min_pair=5.0) and _ut_tree(
                _sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                f"CreekBank_{_ci:04d}", base_z=_bz):
            _creek_n += 1
            _block_pts.append((_tx, _ty, "S"))
        else:
            _creek_rej += 1
    # R29 #1b: south litter PATCHES replace the R24 continuous 10-17 m
    # carpet ribbon: scattered 2.5-5 m discs along the south carriageway
    # segs (within 310 m of the pano, offsets 11-17 m south, ~1 per 3 m
    # of seg) + under south-block trees near the road. z = sampler
    # +0.03 floored -31.5 (R26 floor kept).
    _rng_lit_uts = __import__("random").Random(20261231)

    def _ut_patch_s_z(_tx, _ty):
        return max(sampler.sample(_tx, _ty) + 0.03, -31.5)

    for _a, _b, _sl in _south_segs:
        _mx2, _my2 = (_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2
        _dx0, _dy0 = _b[0] - _a[0], _b[1] - _a[1]
        _ln0 = math.hypot(_dx0, _dy0) or 1.0
        _sgn_lit = 1.0 if _lines_dist(
            _mx2 - _dy0 / _ln0 * 30.0, _my2 + _dx0 / _ln0 * 30.0,
            _median_chains_w[1]) < _lines_dist(
            _mx2 - _dy0 / _ln0 * 30.0, _my2 + _dx0 / _ln0 * 30.0,
            _median_chains_w[0]) else -1.0
        _pxl, _pyl = -_dy0 / _ln0, _dx0 / _ln0
        for _pi in range(int(_sl / 3.0) + 1):
            _t_lit = _rng_lit_uts.uniform(0.0, 1.0)
            _bx, _by = _a[0] + (_b[0] - _a[0]) * _t_lit, _a[1] + (_b[1] - _a[1]) * _t_lit
            _o = _rng_lit_uts.uniform(11.0, 17.0)
            _lx, _ly = _bx + _pxl * _sgn_lit * _o, _by + _pyl * _sgn_lit * _o
            if _near_pano(_lx, _ly, 15.0):
                continue  # R31 #4: pano keep-out
            _append_litter_patch(
                _ut_detail, _lx, _ly,
                _rng_lit_uts, M_LEAF_UT, _ut_patch_s_z)
            _litter_ut_n[0] += 1
    for _tx, _ty, _sd in _block_pts:
        if _sd == "S" and _rng_lit_uts.random() >= 0.5 \
                and 10.0 <= _lines_dist(_tx, _ty, _median_chains_w[1]) <= 35.0:
            _lx, _ly = (_tx + _rng_lit_uts.uniform(-2.0, 2.0),
                        _ty + _rng_lit_uts.uniform(-2.0, 2.0))
            if not _near_pano(_lx, _ly, 15.0):  # R31 #4: pano keep-out
                _append_litter_patch(
                    _ut_detail, _lx, _ly,
                    _rng_lit_uts, M_LEAF_UT, _ut_patch_s_z)
                _litter_ut_n[0] += 1

    # Irregular understory clusters inside the north+south blocks (R24:
    # bush_1/bush_2 domes -> gothic_oak/common_2 small trees, scale
    # 0.8-1.3, 2-5 per cluster, pano keep-out 18 m; replaces the north
    # inner screen + south screen station rows).
    # _wn3/_sscr_n count cluster trees by centre side.
    _ctry = 0
    while _clusters_ut < 60 and _ctry < 300 and _block_pts:
        _ctry += 1
        _cx, _cy, _cs = _rng_ut.choice(_block_pts)
        _nb = _rng_ut.randint(2, 5)
        _placed_c = 0
        for _bj in range(_nb):
            _ang = _rng_ut.uniform(0.0, 6.2832)
            _rad = _rng_ut.uniform(2.5, 9.0)
            _bsp = _rng_ut.choice(("gothic_oak", "common_2"))
            _bsc = _rng_ut.uniform(0.8, 1.3)
            _brot = _rng_ut.uniform(0.0, 6.2832)
            _tx = _cx + math.cos(_ang) * _rad
            _ty = _cy + math.sin(_ang) * _rad
            _bz = _raised_z(_tx, _ty)
            if not _near_pano(_tx, _ty, 18.0) and _ut_ok(
                    _tx, _ty, -32.0, 8.0, base_z=_bz, min_pair=2.5) and _ut_tree(
                    _bsp, _tx, _ty, _brot, (_bsc, _bsc, _bsc),
                    f"BlockBushCl_{_clusters_ut:03d}_{_bj}", base_z=_bz):
                _placed_c += 1
                if _cs == "N":
                    _wn3 += 1
                else:
                    _sscr_n += 1
        if _placed_c:
            _clusters_ut += 1

    _e_n = _place(_E_SPEC, "ESpec", -31.6, 12.0)
    _l_n = _place(_E_LINE, "ELine", -31.6, 12.0)
    # R25 #3: creek grass-bank ribbon along the south side of the creek
    # trench (GLB-proved: 19.6% of terrain verts in x[-550,-50],
    # y[-1760,-1690] sit below the -32.1 water plane, whose two triangles
    # span the whole map -- the yaw180 white band is sky-reflecting water
    # in the trench). Ribbon spans y-1698 (carriageway toe) to y-1745 at
    # raised terrain height floored at -31.5 (above the plane), so no
    # water shows from the pano (-310.6,-1678.7) looking south.
    # R26: north edge extended to y-1692 to touch the carriageway skirt —
    # the y-1698..-1692 gap still showed the water plane (yaw180 band).
    _prev_bank = None
    _bx = -560.0
    while _bx <= -40.0:
        _base_bank = len(_ut_detail.verts)
        for _by in (-1692.0, -1745.0):
            _ut_detail.verts.append(
                (_bx, _by, max(_raised_z(_bx, _by) + 0.05, -31.5)))
        if _prev_bank is not None:
            _ut_detail.faces.append((_prev_bank, _prev_bank + 1, _base_bank + 1, _base_bank))
            _ut_detail.uvs.append([(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)])
            _ut_detail.mat_indices.append(M_BANK_UT)
            _bank_ut_n[0] += 1
        _prev_bank = _base_bank
        _bx += 8.0
    # R28 #2: north-side twin ribbon (y-1648..-1598, same drape/floor) —
    # the creek trench mouth north of the north carriageway had no
    # ribbon, so the -32.1 water plane showed through it as the white
    # trapezoid at road centre-distance (us72w_yaw270).
    _prev_bank = None
    _bx = -560.0
    while _bx <= -40.0:
        _base_bank = len(_ut_detail.verts)
        for _by in (-1648.0, -1598.0):
            _ut_detail.verts.append(
                (_bx, _by, max(_raised_z(_bx, _by) + 0.05, -31.5)))
        if _prev_bank is not None:
            _ut_detail.faces.append((_prev_bank, _base_bank, _base_bank + 1, _prev_bank + 1))
            _ut_detail.uvs.append([(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)])
            _ut_detail.mat_indices.append(M_BANK_UT)
            _bank_ut_n[0] += 1
        _prev_bank = _base_bank
        _bx += 8.0
    # R29 #2: median-trench + south-extension fills (GLB raycast proved):
    # the -32.1 Mat_Water plane showed through (a) the uncovered band
    # y-1692..-1648 between the R25/R28 ribbons — white trapezoid across
    # the road at centre-distance looking west (ray az270/-3deg hit water
    # at (-387,-1679) d77 m, tri verts x-379..-413 y-1670..-1716) — and
    # (b) south of the south ribbon's y-1745 edge (yaw180 centre-left
    # void, water tri (-299,-1751)/(-337,-1708)/(-366,-1716)). Same
    # drape/floor, bridge sector only (decks x-475..-311, +margin):
    # (a) y-1692..-1648 under both decks/median (soffit clearance ~1.2 m),
    # (b) y-1745..-1790 beyond the south ribbon. Winding copies the
    # twin patterns above (+Z proved).
    for _by0, _by1, _flip in ((-1692.0, -1648.0, True), (-1745.0, -1790.0, False)):
        _prev_bank = None
        _bx = -490.0
        while _bx <= -300.0:
            _base_bank = len(_ut_detail.verts)
            for _by in (_by0, _by1):
                _ut_detail.verts.append(
                    (_bx, _by, max(_raised_z(_bx, _by) + 0.05, -31.5)))
            if _prev_bank is not None:
                if _flip:
                    _ut_detail.faces.append((_prev_bank, _base_bank, _base_bank + 1, _prev_bank + 1))
                else:
                    _ut_detail.faces.append((_prev_bank, _prev_bank + 1, _base_bank + 1, _base_bank))
                _ut_detail.uvs.append([(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)])
                _ut_detail.mat_indices.append(M_BANK_UT)
                _bank_ut_n[0] += 1
            _prev_bank = _base_bank
            _bx += 8.0
    if _ut_detail.faces:
        mesh_buffer_to_object("US72TailsTerr_LeafLitter", _ut_detail, materials, col)

    # R34 brush wall (critic R33 #1/#2 ground-line closure):
    # brush_wall hedge segments (6 m along X, _proc_brush_wall_parts)
    # stepped ~4.5 m (+/-1.2 jitter) along both OUTER edges at
    # offsets 6.5-9.5 m, rotation = road heading +/-8 deg, scale
    # 0.9-1.4, within pano +/-350 m (south: chain segs with
    # midpoint <=350 m of (-310.6,-1678.7), cf. the 310 m block
    # filter; north: arc _s_pano+/-350, cf. the +/-300 m block arc).
    # Same walks as the R33 edge-understory rows, placed LAST with
    # no pair guard (segments overlap at 4.5 m pitch = continuous
    # wall). Gaps only where guards fire: pano 15 m, road >6 m
    # (crossings; 6.5 m min offset must pass its own road), building
    # >11 m + median guard (_ut_ok guards, inlined here so the pair
    # guard stays out), water (south sampler >=-31.8; north
    # _raised_z/embankment base + floor like the north edge row).
    _brush_ut = _brush_rej_ut = 0
    _rng_ut_bw = __import__("random").Random(20261239)  # R34 brush wall
    _south_segs_bw = []
    for _sline in _median_chains_w[1]:
        for _a, _b in zip(_sline, _sline[1:]):
            _mx, _my = (_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2
            if math.hypot(_mx + 310.6, _my + 1678.7) <= 350.0:
                _south_segs_bw.append((_a, _b, math.hypot(_b[0] - _a[0],
                                                           _b[1] - _a[1])))
    for _a, _b, _sl in _south_segs_bw:
        _mx2, _my2 = (_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2
        _dx0, _dy0 = _b[0] - _a[0], _b[1] - _a[1]
        _ln0 = math.hypot(_dx0, _dy0) or 1.0
        _sgn_bw = 1.0 if _lines_dist(
            _mx2 - _dy0 / _ln0 * 30.0, _my2 + _dx0 / _ln0 * 30.0,
            _median_chains_w[1]) < _lines_dist(
            _mx2 - _dy0 / _ln0 * 30.0, _my2 + _dx0 / _ln0 * 30.0,
            _median_chains_w[0]) else -1.0
        _pxl, _pyl = -_dy0 / _ln0, _dx0 / _ln0
        _along_bw = _rng_ut_bw.uniform(3.3, 5.7)
        while _along_bw <= _sl:
            _t_bw = _along_bw / _sl
            _off = _rng_ut_bw.uniform(6.5, 9.5)
            _sc = _rng_ut_bw.uniform(0.9, 1.4)
            _jit = _rng_ut_bw.uniform(-math.radians(8.0), math.radians(8.0))
            _bx, _by = (_a[0] + (_b[0] - _a[0]) * _t_bw,
                        _a[1] + (_b[1] - _a[1]) * _t_bw)
            _tx, _ty = _bx + _pxl * _sgn_bw * _off, _by + _pyl * _sgn_bw * _off
            _bz = sampler.sample(_tx, _ty)
            if not _near_pano(_tx, _ty, 15.0) and _bz >= -31.8 \
                    and _road_dist(_tx, _ty) > 6.0 and _bldg_dist(_tx, _ty) > 11.0 \
                    and not _in_us72_median(_tx, _ty, _median_chains_w) \
                    and _ut_tree("brush_wall", _tx, _ty,
                                 math.atan2(_dy0, _dx0) + _jit, (_sc, _sc, _sc),
                                 f"WSBrushWall_{_brush_ut:04d}", base_z=_bz):
                _brush_ut += 1
            else:
                _brush_rej_ut += 1
            _along_bw += _rng_ut_bw.uniform(3.3, 5.7)
    if _n_grader is not None and len(_n_line) >= 2:
        _s_lo_bw = max(0.0, _s_pano - 350.0)
        _s_hi_bw = min(_cum_n[-1], _s_pano + 350.0)
        _s_bw = _s_lo_bw + _rng_ut_bw.uniform(3.3, 5.7)
        while _s_bw <= _s_hi_bw:
            _off = _rng_ut_bw.uniform(6.5, 9.5)
            _sc = _rng_ut_bw.uniform(0.9, 1.4)
            _jit = _rng_ut_bw.uniform(-math.radians(8.0), math.radians(8.0))
            _x, _y, _dx, _dy = _n_arc_at(_n_line, _cum_n, _s_bw)
            _px, _py = -_dy, _dx
            _tx, _ty = _x + _px * _off, _y + _py * _off
            _rz = _n_road_z_at(_x, _y)
            _gz = _n_grader.ground_z(_tx, _ty, sampler)
            if in_raise_zone(_tx, _ty):
                _bz, _ms = _raised_z(_tx, _ty), -32.0
            else:
                _bz, _ms = max(_gz, _rz - 2.4), _rz - 2.4
            if not _near_pano(_tx, _ty, 15.0) and _bz >= _ms and _bz >= -31.8 \
                    and _road_dist(_tx, _ty) > 6.0 and _bldg_dist(_tx, _ty) > 11.0 \
                    and not _in_us72_median(_tx, _ty, _median_chains_w) \
                    and _ut_tree("brush_wall", _tx, _ty,
                                 math.atan2(_dy, _dx) + _jit, (_sc, _sc, _sc),
                                 f"WNBrushWall_{_brush_ut:04d}", base_z=_bz):
                _brush_ut += 1
            else:
                _brush_rej_ut += 1
            _s_bw += _rng_ut_bw.uniform(3.3, 5.7)
    return {"us72w_wall_trees": _w_n,
            "us72w_north_wall_trees": _wn1,
            "us72w_north_row2_trees": _wn2,
            "us72w_north_screen_bushes": _wn3,
            "us72w_south_screen_bushes": _sscr_n,
            "us72e_specimen_trees": _e_n,
            "us72e_treeline_trees": _l_n,
            "us72w_south_backdrop_trees": _back_n,
            "us72w_south_backdrop_rejected": _back_rej,
            "us72w_forest_block_rejected": _south_block_rej + _north_block_rej,
            "us72w_bush_clusters": _clusters_ut,
            "us72w_edge_understory_trees": _edge_under_ut,
            "us72w_edge_understory_rejected": _edge_under_rej_ut,
            "us72w_brush_wall_segments": _brush_ut,
            "us72w_brush_wall_rejected": _brush_rej_ut,
            "us72w_pine_swaps": _pine_swaps_ut,
            "us72w_creek_bank_trees": _creek_n,
            "us72w_creek_bank_rejected": _creek_rej,
            "us72w_litter_segments": _litter_ut_n[0],
            "us72w_creek_bank_ribbon_segments": _bank_ut_n[0],
            "us72tails_terrain_trees": _ut_trees[0]}


# --- end US-72 tails vegetation ---


def build_stage_us72tails_roads(project_root: Path) -> dict[str, int]:
    """US-72 west/east tail ROAD markings (SV panos W legacy (-310.6,-1678.7)
    C9WNR4D9BbB1sdZfJVYAuw / E (3097.1,-2921.5) m7nUhIRdOkm62TIfAOjyUg;
    audit_renders/sv_us72w_yaw* + sv_us72e_yaw*). Roads only — terrain,
    vegetation, buildings, signs and props are parallel stages' lanes.
    NOT wired into scripts/build_in_blender.py yet (Phase-1 code-only).

    Baseline (python-measured vs data/rogersville_osm.json + stage-1 code):
    - W: both carriageways are OSM trunk. North chain west->east
      1540106924 (tier2, stage width 12) -> bridge 562517740 (bridge=True,
      deck+parapets) -> 1540106921 (tier1, 17) -> 1543251863 (tier1, 17);
      south chain 1540106923 (tier2, 12) -> bridge 562517744 ->
      1540106919 (tier1, 17). Centres ~22 m apart (5 m grass median between
      17 m ribbons). Stage-1's is_trunk branch paints asphalt_white_edge
      shoulders on every non-bridge carriageway piece, so the white OUTER
      edge exists; for DIVIDED_US72_W it now paints asphalt_plain centre
      (was asphalt_double_yellow — SV per carriageway shows no centre
      double-yellow), and this stage adds the solid YELLOW median edge
      (inner shoulder is white) plus the dashed-white lane divider at
      centre offset 0. Guardrail: us72_hero has
      none (frontage buildings only); SWWest's south-shoulder runs sit
      280+ m east of the W pano station on way 1540106919 (outside the
      +/-250 m window below); bridge decks carried concrete parapets
      (AF-071/072: now low-curb decks with this stage's guardrail on them).
      So the genuine gaps in-window are: outer guardrails both sides
      (bridge decks included), and the yellow median edge line. East
      continuation (same divided pair, x 62..1117; all trunk/lanes=2/
      bridge=False, no oneway key, centres ~24-26 m apart): N chain
      1543251863 -> 52254506 -> 954403432, S chain 1540106919 ->
      1540106927 -> 562517730 -> 954403433, both 954403432/433 ending at
      the shared merge node (1116.7,-2286.7) where lanes-5 562517728
      begins; they are in DIVIDED_US72_W (stage-1 asphalt_plain, was
      double-yellow) and this stage adds full-length dashed dividers on
      them (the W +/-250 m window ends x~-75 and never reaches them).
    - E: US-72 way 7778466 (trunk, tier1, 17 m) already gets double-yellow
      centre + white edges from stage 1. The south side road is Comer St
      7779309 (residential, tier1, 7.2 m): stage-1 tier1 ribbon is
      asphalt_plain (no centreline, no white fog edges) with
      sidewalk/curb strips, so Comer's SV double-yellow and white edges
      are absent — per brief this stage adds only the stop bar + white
      edge lines for the first 60 m south of the junction (3098.3,-2910.7,
      shared US-72/Comer/Civitan vertex); the missing double-yellow is
      flagged in the return report, not duplicated here. Curb returns:
      Comer's tier1 curb strips taper at its junction endpoint, so
      concrete returns exist on the Comer corners only; the US-72-side
      corners have no curb (trunk ribbon is curb-free) — skipped per brief.

    Added (additive only): W outer guardrails (rail boxes + posts every
    4 m, galvanized steel) on both carriageways for arc stations
    pano -250 m / +550 m eastward (AF-066), bridge decks included
    (AF-071/072, seated via _paint_z) and
    using per-piece stage widths for offsets (tier1 9.5 m, tier2 7.0 m
    from centreline); W solid-yellow median edge at hw-0.35 full-length
    on all DIVIDED_US72_W non-bridge pieces (FOCUS_RECT-clipped: stage-1
    ribbon ends at x=-700, so the 6924/6923 OSM tails beyond it are
    excluded), guardrails likewise full-length on the east pieces, and
    dashed-white centre divider (6 m paint / 9 m gap along chain arc
    length) on the same non-bridge pieces/window; E Comer stop bar
    (northbound lane, 11 m south of
    the junction vertex, clear of the 9.3 m US-72 paved edge) + white
    edge lines at +/-3.25 m for stations 11..60 m south. Paint follows
    the stage-1 ribbon per segment (SWWest _paint_z pattern: BVH raycast
    down at each box centre, bottom = hit+0.015, fallback sampler+0.42);
    guardrail z follows SWWest (rail bottom sampler+0.42, posts from
    sampler). Median grass strip (r20 bl_us72w_yaw270: the grey skirt/
    shoulder gap between carriageways reads as concrete; SV shows a grass
    median): 8 m stations along the south chain spanning between the two
    paved edges (hw+0.8 shoulder, edges inset 0.5 m under the ribbons),
    merge-taper (gap <0.8 m) stations skipped (bridge stations now
    included, AF-032/033), z = centreline _paint_z avg -0.05 (bridge
    decks in the BVH set). Measured separations (python, bridge-inclusive
    chains): centres 21.6-26.0 m (pano +/-250 m: 21.3-23.1), paved-edge
    gap median 6.1 m. Idempotent: US72TailsRoads_* objects removed and
    rebuilt.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("US72TailsRoads_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()

    def _box_rot2(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    # Per-segment ribbon following (SWWest _paint_z pattern).
    _ribbon_bvhs = []
    try:
        from mathutils import Vector as _Vec
        from mathutils.bvhtree import BVHTree as _BVH
        _dg = bpy.context.evaluated_depsgraph_get()
        # AF-032/033: Bridges_Network included so _paint_z seats the median
        # grass strip on the bridge decks at the W pano (creek crossing);
        # without it the strip fell back to sampler in the gap (trench).
        for _rn in ("Roads_Tier1_Core", "Roads_Tier2_Batch_0",
                    "Roads_Tier2_Batch_1", "Roads_Tier2_Batch_2",
                    "Roads_Tier2_Batch_3", "Bridges_Network"):
            _ro = bpy.data.objects.get(_rn)
            if _ro is None or _ro.type != "MESH":
                continue
            try:
                _rb = _BVH.FromObject(_ro, _dg)
            except Exception:
                _rb = _BVH.FromMesh(_ro.evaluated_get(_dg).to_mesh())
            _ribbon_bvhs.append((_ro, _rb))
    except Exception:
        _ribbon_bvhs = []

    def _paint_z(px, py):
        if _ribbon_bvhs:
            _ztop = sampler.sample(px, py) + 15.0
            _best = None
            for _ro, _rb in _ribbon_bvhs:
                _inv = _ro.matrix_world.inverted()
                _loc, _n, _i, _d = _rb.ray_cast(
                    _inv @ _Vec((px, py, _ztop)),
                    (_inv.to_3x3() @ _Vec((0.0, 0.0, -1.0))).normalized(), 60.0)
                if _loc is not None:
                    _wz = (_ro.matrix_world @ _loc).z
                    if _best is None or _wz > _best:
                        _best = _wz
            if _best is not None:
                return _best + 0.015
        return sampler.sample(px, py) + 0.42

    M_YELLOW = len(materials)
    materials.append(_make_solid_material(
        "Mat_US72Tails_LineYellow", (0.55, 0.42, 0.12, 1.0), 0.6))
    M_WHITE = len(materials)
    materials.append(_make_solid_material(
        "Mat_US72Tails_LineWhite", (0.90, 0.90, 0.88, 1.0), 0.55))
    M_STEEL = len(materials)
    materials.append(_make_solid_material(
        "Mat_US72Tails_GalvSteel", (0.52, 0.54, 0.55, 1.0), 0.45, metallic=0.7))

    _counts = {"rail_segs": 0, "rail_posts": 0, "median_segs": 0,
               "divider_segs": 0, "edge_segs": 0, "stop_bars": 0,
               "median_grass_segs": 0}
    rail_runs = 0

    by_id = {int(r["id"]): r for r in osm["roads"]}

    def _pts(wid):
        r = by_id.get(wid)
        if r is None:
            return None
        return [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]

    def _stage_width(r, pts):
        tier = classify_road_tier(r.get("name", ""), r.get("highway", ""), pts)
        if (r.get("highway") or "").lower() in ("trunk", "trunk_link", "motorway") and tier == "tier1":
            return 17.0
        return road_width_for_highway(r.get("highway", ""), tier)

    def _chain(specs):
        """specs: [(way_id, reversed)] west->east. Returns (segs, total) with
        segs = [(a, b, bridge, width)] and joints re-oriented by proximity."""
        segs, prev_end = [], None
        for wid, rev in specs:
            r = by_id.get(wid)
            pts = _pts(wid)
            if r is None or pts is None or len(pts) < 2:
                return None, 0.0
            if rev:
                pts = list(reversed(pts))
            if prev_end is not None and math.hypot(prev_end[0] - pts[-1][0],
                                                  prev_end[1] - pts[-1][1]) < math.hypot(prev_end[0] - pts[0][0], prev_end[1] - pts[0][1]):
                pts = list(reversed(pts))
            w = _stage_width(r, pts)
            br = bool(r.get("bridge"))
            for a, b in zip(pts, pts[1:]):
                if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-9:
                    segs.append((a, b, br, w))
            prev_end = pts[-1]
        total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b, _, _ in segs)
        return segs, total

    def _at(segs, s):
        """(point, dir, bridge, width) at arc-length s along segs."""
        acc = 0.0
        for a, b, br, w in segs:
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            if acc + seg >= s and seg > 1e-9:
                t = (s - acc) / seg
                return ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t),
                        ((b[0] - a[0]) / seg, (b[1] - a[1]) / seg), br, w)
            acc += seg
        a, b, br, w = segs[-1]
        seg = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        return b, ((b[0] - a[0]) / seg, (b[1] - a[1]) / seg), br, w

    def _nearest_s(segs, pt):
        best_d, best_s, acc = 1e18, 0.0, 0.0
        for a, b, _, _ in segs:
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            dx, dy = b[0] - a[0], b[1] - a[1]
            l2 = dx * dx + dy * dy or 1e-9
            t = max(0.0, min(1.0, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / l2))
            q = (a[0] + dx * t, a[1] + dy * t)
            d = math.hypot(pt[0] - q[0], pt[1] - q[1])
            if d < best_d:
                best_d, best_s = d, acc + t * seg
            acc += seg
        return best_s

    # --- W: both carriageway chains, pano -310.6,-1678.7 ---
    pano_w = (-310.6, -1678.7)
    chains = []
    for _specs in (
        [(1540106924, True), (562517740, True), (1540106921, True), (1543251863, True)],
        [(1540106923, False), (562517744, False), (1540106919, False)],
    ):
        _segs, _total = _chain(_specs)
        if _segs:
            chains.append((_segs, _total))
    for ci, (segs, total) in enumerate(chains):
        other = chains[1 - ci][0] if len(chains) > 1 else None
        s_p = _nearest_s(segs, pano_w)
        (pp, (udx, udy), _, _) = _at(segs, s_p)
        # Outer side = perpendicular pointing away from the other carriageway.
        opx, opy = -udy, udx
        if other is not None:
            (qx, qy), _, _, _ = _at(other, _nearest_s(other, pp))
            if opx * (pp[0] - qx) + opy * (pp[1] - qy) < 0:
                opx, opy = -opx, -opy
        # AF-066: east bound +550 m (was +250): the +-250 m window ended at
        # x~-75 while the east-continuation guardrails start at x=62/102,
        # leaving a 136-182 m guardrail gap at the us72w yaw90 vanishing
        # point. Both west chains have <550 m left, so the rail now runs
        # to each chain end and meets the east continuation.
        w0, w1 = max(0.0, s_p - 250.0), min(total, s_p + 550.0)

        def _stations(step, lo=None, hi=None):
            lo = w0 if lo is None else lo
            hi = w1 if hi is None else hi
            out = [lo]
            s = lo + step
            while s < hi - 1e-9:
                out.append(s)
                s += step
            out.append(hi)
            return out

        in_run = False
        # Full-length 8 m stations (median); window bounds inserted so the
        # guardrail window segments/posts keep their original stationing.
        st8 = _stations(8.0, 0.0, total)
        for _wb in (w0, w1):
            if all(abs(_wb - _s) > 1e-9 for _s in st8):
                st8.append(_wb)
        st8.sort()
        for sa, sb in zip(st8, st8[1:]):
            sm = (sa + sb) / 2
            (mp, (dx, dy), m_bridge, m_w) = _at(segs, sm)
            # AF-071/072: bridge segs (562517740/744 in these chains) now
            # carry the guardrail too (stage-1 decks are low-curb, no solid
            # parapet); only the yellow median edge stays off-deck.
            seg = sb - sa
            if seg < 1e-6:
                continue
            px, py = -dy, dx
            if px * opx + py * opy < 0:
                px, py = -px, -py
            ang = math.atan2(dy, dx)
            # Outer guardrail: west pano +/-250 m window only (east pieces
            # full-length below); rail box + counted in runs.
            if w0 - 1e-9 <= sa and sb <= w1 + 1e-9:
                off = m_w / 2 + 0.8 + 0.2
                gx, gy = mp[0] + px * off, mp[1] + py * off
                _gz_r = (_paint_z(gx, gy) + 0.42) if m_bridge else (sampler.sample(gx, gy) + 0.42)
                _box_rot2(gx, gy, _gz_r, seg + 0.3, 0.08,
                          0.25, ang, "trim_roads", "asphalt_plain", M_STEEL)
                _counts["rail_segs"] += 1
                if not in_run:
                    rail_runs += 1
                    in_run = True
            else:
                in_run = False
            # Solid-yellow median edge (opposite side, hw-0.35), full-length
            # on non-bridge pieces, FOCUS-clipped to the stage-1 ribbon.
            if (not m_bridge
                    and FOCUS_RECT[0] <= mp[0] <= FOCUS_RECT[1]
                    and FOCUS_RECT[2] <= mp[1] <= FOCUS_RECT[3]):
                mx, my = mp[0] - px * (m_w / 2 - 0.35), mp[1] - py * (m_w / 2 - 0.35)
                _box_rot2(mx, my, _paint_z(mx, my), seg + 0.25, 0.18, 0.05,
                          ang, "trim_roads", "asphalt_plain", M_YELLOW)
                _counts["median_segs"] += 1
        # Posts every 4 m on the same window, bridge decks included
        # (AF-071/072: deck posts seat on _paint_z, not the creek sampler).
        for s in _stations(4.0):
            (pp2, (dx2, dy2), p_bridge, p_w) = _at(segs, s)
            px, py = -dy2, dx2
            if px * opx + py * opy < 0:
                px, py = -px, -py
            off = p_w / 2 + 0.8 + 0.2
            gx, gy = pp2[0] + px * off, pp2[1] + py * off
            _gz_p = (_paint_z(gx, gy) - 0.02) if p_bridge else sampler.sample(gx, gy)
            _box_rot2(gx, gy, _gz_p, 0.12, 0.12, 0.7,
                      math.atan2(dy2, dx2), "trim_roads", "asphalt_plain", M_STEEL)
            _counts["rail_posts"] += 1
        # Dashed-white centre lane divider (6 m paint / 9 m gap, SV yaw270)
        # at offset 0 on the same non-bridge pieces/window: stage-1 now paints
        # DIVIDED_US72_W carriageways asphalt_plain (no centre double-yellow),
        # so per carriageway this reads yellow-median / dashed-white / white-edge.
        _dacc = 0.0
        for _da, _db, _dbridge, _dw in segs:
            _dlen = math.hypot(_db[0] - _da[0], _db[1] - _da[1])
            _ds0, _ds1 = _dacc, _dacc + _dlen
            _dacc = _ds1
            if _dbridge or _dlen < 1e-9:
                continue
            _dk0 = math.floor((max(_ds0, w0) - 6.0) / 15.0)
            _dk1 = math.floor(min(_ds1, w1) / 15.0) + 1
            for _dk in range(_dk0, _dk1 + 1):
                _lo, _hi = max(_ds0, w0, _dk * 15.0), min(_ds1, w1, _dk * 15.0 + 6.0)
                if _hi - _lo <= 0.5:
                    continue
                _tm = ((_lo - _ds0) + (_hi - _ds0)) / (2.0 * _dlen)
                _cx, _cy = _da[0] + (_db[0] - _da[0]) * _tm, _da[1] + (_db[1] - _da[1]) * _tm
                _box_rot2(_cx, _cy, _paint_z(_cx, _cy), _hi - _lo, 0.15, 0.05,
                          math.atan2(_db[1] - _da[1], _db[0] - _da[0]),
                          "trim_roads", "asphalt_plain", M_WHITE)
                _counts["divider_segs"] += 1

    # --- East continuation: divided pair x 62..1117 ---
    # Stage-1 paints these asphalt_plain via DIVIDED_US72_W; the W +/-250 m
    # window above ends x~-75 and never reaches them, so add the same
    # dashed-white divider (6 m paint / 9 m gap, offset 0) full-length on
    # the new non-bridge pieces, dash phase continued from each west
    # chain's arc length (chains[ci][1]: N joins after 1543251863, S after
    # 1540106919). Simulator counts: N 52254506=66 + 954403432=20,
    # S 1540106927=6 + 562517730=53 + 954403433=22 (167 added; 228 total).
    # Also full-length here (bridge=False verified for all five pieces;
    # only 562517740/562517744 are bridge=True decks): solid-yellow median
    # edge (hw-0.35, same 8 m stationing as west) + outer guardrails
    # (hw+1.0 posts every 4 m). Simulator counts (midpoint-attributed):
    # median+rail N 52254506=109 + 954403432=36, S 1540106927=11 +
    # 562517730=90 + 954403433=36 (282); posts N 219+71, S 23+180+72 (565).
    # West full-length median simulator: 6924=29, 6921=29, 1863=28,
    # 6923=35, 6919=59 (180 FOCUS-clipped; 152 unclipped segs on the
    # 6924/6923 tails beyond x=-700 excluded).
    _echains_e = [_chain(list(_s)) for _s in (
        [(52254506, True), (954403432, True)],
        [(1540106927, False), (562517730, False), (954403433, False)],
    )]
    for ci, (_segs_e, _total_e) in enumerate(_echains_e):
        if ci >= len(chains) or not _segs_e:
            continue
        _off_e = chains[ci][1]
        _ew0, _ew1 = _off_e, _off_e + _total_e
        # Outer side = perpendicular away from the other east carriageway,
        # fixed at this chain's midpoint (as west uses the pano point).
        _other_e = _echains_e[1 - ci][0] if len(_echains_e) > 1 else None
        (_mp_e, (_udx_e, _udy_e), _, _) = _at(_segs_e, _total_e / 2)
        _opx_e, _opy_e = -_udy_e, _udx_e
        if _other_e:
            (_qx_e, _qy_e), _, _, _ = _at(_other_e, _nearest_s(_other_e, _mp_e))
            if _opx_e * (_mp_e[0] - _qx_e) + _opy_e * (_mp_e[1] - _qy_e) < 0:
                _opx_e, _opy_e = -_opx_e, -_opy_e

        def _estations(step):
            out = [0.0]
            s = step
            while s < _total_e - 1e-9:
                out.append(s)
                s += step
            out.append(_total_e)
            return out

        _in_run_e = False
        _st8e = _estations(8.0)
        for _sa, _sb in zip(_st8e, _st8e[1:]):
            (_mp, (_dx, _dy), _mbridge, _mw) = _at(_segs_e, (_sa + _sb) / 2)
            if _mbridge:
                _in_run_e = False
                continue
            if not (FOCUS_RECT[0] <= _mp[0] <= FOCUS_RECT[1]
                    and FOCUS_RECT[2] <= _mp[1] <= FOCUS_RECT[3]):
                continue
            _seg_e = _sb - _sa
            if _seg_e < 1e-6:
                continue
            _px, _py = -_dy, _dx
            if _px * _opx_e + _py * _opy_e < 0:
                _px, _py = -_px, -_py
            _ang_e = math.atan2(_dy, _dx)
            _off_r = _mw / 2 + 0.8 + 0.2
            _gx, _gy = _mp[0] + _px * _off_r, _mp[1] + _py * _off_r
            _box_rot2(_gx, _gy, sampler.sample(_gx, _gy) + 0.42, _seg_e + 0.3,
                      0.08, 0.25, _ang_e, "trim_roads", "asphalt_plain", M_STEEL)
            _counts["rail_segs"] += 1
            if not _in_run_e:
                rail_runs += 1
                _in_run_e = True
            _mx, _my = _mp[0] - _px * (_mw / 2 - 0.35), _mp[1] - _py * (_mw / 2 - 0.35)
            _box_rot2(_mx, _my, _paint_z(_mx, _my), _seg_e + 0.25, 0.18, 0.05,
                      _ang_e, "trim_roads", "asphalt_plain", M_YELLOW)
            _counts["median_segs"] += 1
        for _s_e in _estations(4.0):
            (_pp2, (_dx2, _dy2), _pbridge, _pw) = _at(_segs_e, _s_e)
            if _pbridge:
                continue
            if not (FOCUS_RECT[0] <= _pp2[0] <= FOCUS_RECT[1]
                    and FOCUS_RECT[2] <= _pp2[1] <= FOCUS_RECT[3]):
                continue
            _px, _py = -_dy2, _dx2
            if _px * _opx_e + _py * _opy_e < 0:
                _px, _py = -_px, -_py
            _off_r = _pw / 2 + 0.8 + 0.2
            _gx, _gy = _pp2[0] + _px * _off_r, _pp2[1] + _py * _off_r
            _box_rot2(_gx, _gy, sampler.sample(_gx, _gy), 0.12, 0.12, 0.7,
                      math.atan2(_dy2, _dx2), "trim_roads", "asphalt_plain", M_STEEL)
            _counts["rail_posts"] += 1
        _dacc = _off_e
        for _da, _db, _dbridge, _dw in _segs_e:
            _dlen = math.hypot(_db[0] - _da[0], _db[1] - _da[1])
            _ds0, _ds1 = _dacc, _dacc + _dlen
            _dacc = _ds1
            if _dbridge or _dlen < 1e-9:
                continue
            _dk0 = math.floor((max(_ds0, _ew0) - 6.0) / 15.0)
            _dk1 = math.floor(min(_ds1, _ew1) / 15.0) + 1
            for _dk in range(_dk0, _dk1 + 1):
                _lo, _hi = max(_ds0, _ew0, _dk * 15.0), min(_ds1, _ew1, _dk * 15.0 + 6.0)
                if _hi - _lo <= 0.5:
                    continue
                _tm = ((_lo - _ds0) + (_hi - _ds0)) / (2.0 * _dlen)
                _cx, _cy = _da[0] + (_db[0] - _da[0]) * _tm, _da[1] + (_db[1] - _da[1]) * _tm
                _box_rot2(_cx, _cy, _paint_z(_cx, _cy), _hi - _lo, 0.15, 0.05,
                          math.atan2(_db[1] - _da[1], _db[0] - _da[0]),
                          "trim_roads", "asphalt_plain", M_WHITE)
                _counts["divider_segs"] += 1

    # --- Divided median grass strip (see docstring): stations along the
    # south chain (west + east continuation combined, _chain-ordered);
    # strip edge verts sit hw_total-0.5 from each centreline toward the
    # other carriageway (tucked under the ribbons), quad spanning the gap.
    # AF-032/033: strip z is seated per station from the two carriageway
    # centrelines (incl. bridge decks via the BVH list above), not per
    # edge vert: edge verts in the creek gap at the W pano missed every
    # ribbon and fell back to sampler+0.05, dropping the strip into a
    # trench between the deck parapets/skirt walls (grey wall + tilting
    # green slabs in bl2_us72w_yaw180/270). The strip also runs across
    # the bridge decks now (grass over the gap between parapets reads
    # as the SV median).
    # R28 #1/#2: per-side seating (_paint_z of each centreline +0.02,
    # smoothed over stations) replaces the cross-average -0.05, which
    # buried the strip under the higher deck/ribbon in stepped grey
    # bands at the creek bridge; colour matched to Mat_SkirtGrass
    # (was pale mint vs the terrain grass).

    M_MEDGRASS = len(materials)
    materials.append(_make_solid_material(
        "Mat_US72Tails_MedianGrass", (0.15, 0.19, 0.07, 1.0), 1.0))
    if len(chains) > 1 and len(_echains_e) > 1 and _echains_e[0][0] and _echains_e[1][0]:
        _nsegs_m = chains[0][0] + _echains_e[0][0]
        _ssegs_m = chains[1][0] + _echains_e[1][0]

        def _nearest_north_m(pt):
            _bd, _bq, _bbr, _bw = 1e18, None, True, 17.0
            for _a, _b, _br, _w in _nsegs_m:
                _dx, _dy = _b[0] - _a[0], _b[1] - _a[1]
                _l2 = _dx * _dx + _dy * _dy or 1e-9
                _t = max(0.0, min(1.0, ((pt[0] - _a[0]) * _dx + (pt[1] - _a[1]) * _dy) / _l2))
                _qx, _qy = _a[0] + _dx * _t, _a[1] + _dy * _t
                _d = math.hypot(pt[0] - _qx, pt[1] - _qy)
                if _d < _bd:
                    _bd, _bq, _bbr, _bw = _d, (_qx, _qy), _br, _w
            return _bd, _bq, _bbr, _bw

        _stot_m = sum(math.hypot(_b[0] - _a[0], _b[1] - _a[1]) for _a, _b, _, _ in _ssegs_m)
        _stm = [0.0]
        _sm = 8.0
        while _sm < _stot_m - 1e-9:
            _stm.append(_sm)
            _sm += 8.0
        _stm.append(_stot_m)
        _msta = []
        for _sa_m, _sb_m in zip(_stm, _stm[1:]):
            (_mp_m, _mdir_m, _mbr_m, _mw_m) = _at(_ssegs_m, (_sa_m + _sb_m) / 2)
            if not (-700.0 <= _mp_m[0] <= 1117.0):  # AF-032: strip continues over bridge decks (was skipped -> trench gap at pano)
                _msta.append(None)
                continue
            (_sep_m, _qn_m, _nbr_m, _nw_m) = _nearest_north_m(_mp_m)
            _hw_s, _hw_n = _mw_m / 2 + 0.8, _nw_m / 2 + 0.8
            if _sep_m - _hw_s - _hw_n < 0.8:
                _msta.append(None)
                continue
            _ux, _uy = (_qn_m[0] - _mp_m[0]) / _sep_m, (_qn_m[1] - _mp_m[1]) / _sep_m
            _es = (_mp_m[0] + _ux * (_hw_s - 0.5), _mp_m[1] + _uy * (_hw_s - 0.5))
            _en = (_qn_m[0] - _ux * (_hw_n - 0.5), _qn_m[1] - _uy * (_hw_n - 0.5))
            _zm = min(_paint_z(_mp_m[0], _mp_m[1]),
                      _paint_z(_qn_m[0], _qn_m[1])) + 0.02  # R31 #5: flat strip at the lower deck level (per-side seating tilted quads 0.9-1.3 m between the stepped decks — GLB-probed US72TailsRoads_Details prim3)
            _msta.append((_es, _en, _zm, _zm))
        for _pass_m in range(2):  # per-side z smoothing: no station steps
            _sm_m = list(_msta)
            for _mi in range(1, len(_msta) - 1):
                if (_msta[_mi] is None or _msta[_mi - 1] is None
                        or _msta[_mi + 1] is None):
                    continue
                _sm_m[_mi] = (_msta[_mi][0], _msta[_mi][1],
                              0.25 * _msta[_mi - 1][2] + 0.5 * _msta[_mi][2]
                              + 0.25 * _msta[_mi + 1][2],
                              0.25 * _msta[_mi - 1][3] + 0.5 * _msta[_mi][3]
                              + 0.25 * _msta[_mi + 1][3])
            _msta = _sm_m
        _prev_m = None
        for _st_m in _msta:
            if _st_m is None:
                _prev_m = None
                continue
            _es, _en, _zs_m, _zn_m = _st_m
            _base_m = len(detail.verts)
            detail.verts.append((_es[0], _es[1], _zs_m))
            detail.verts.append((_en[0], _en[1], _zn_m))
            if _prev_m is not None:
                detail.faces.append((_prev_m, _base_m, _base_m + 1, _prev_m + 1))
                detail.uvs.append([(0.0, 0.0)] * 4)
                detail.mat_indices.append(M_MEDGRASS)
                _counts["median_grass_segs"] += 1
            _prev_m = _base_m

    # --- E: Comer St south arm (7779309), junction vertex (3098.3,-2910.7) ---
    comer_pts = _pts(7779309) or []
    if len(comer_pts) >= 2:
        comer = list(reversed(comer_pts))  # station 0 = US-72 junction, heading south
        segs_e = [(a, b, False, 7.2) for a, b in zip(comer, comer[1:])]

        def _run_stations(s0, s1, step):
            out = [s0]
            s = s0 + step
            while s < s1 - 1e-9:
                out.append(s)
                s += step
            out.append(s1)
            return out

        st_e = _run_stations(11.0, 60.0, 8.0)
        for sa, sb in zip(st_e, st_e[1:]):
            (mp, (dx, dy), _, _) = _at(segs_e, (sa + sb) / 2)
            seg = sb - sa
            if seg < 1e-6:
                continue
            px, py = -dy, dx
            ang = math.atan2(dy, dx)
            for sgn in (-1.0, 1.0):
                cx, cy = mp[0] + px * sgn * 3.25, mp[1] + py * sgn * 3.25
                _box_rot2(cx, cy, _paint_z(cx, cy), seg + 0.25, 0.15, 0.05,
                          ang, "trim_roads", "asphalt_plain", M_WHITE)
                _counts["edge_segs"] += 1
        # Stop bar across the northbound (east) lane, 11 m south of junction.
        (sp, (sdx, sdy), _, _) = _at(segs_e, 11.0)
        epx, epy = -sdy, sdx  # heading south -> perp points east (northbound lane side)
        if epx < 0:
            epx, epy = -epx, -epy
        bx, by = sp[0] + epx * 1.8, sp[1] + epy * 1.8
        _box_rot2(bx, by, _paint_z(bx, by), 3.2, 0.5, 0.05,
                  math.atan2(sdy, sdx) + math.pi / 2,
                  "trim_roads", "asphalt_plain", M_WHITE)
        _counts["stop_bars"] += 1

    if detail.verts:
        mesh_buffer_to_object("US72TailsRoads_Details", detail, materials, col)
    return {"us72tails_w_guardrail_runs": rail_runs,
            "us72tails_w_guardrail_segments": _counts["rail_segs"],
            "us72tails_w_guardrail_posts": _counts["rail_posts"],
            "us72tails_w_median_segments": _counts["median_segs"],
            "us72tails_w_median_grass_segments": _counts["median_grass_segs"],
            "us72tails_w_divider_segments": _counts["divider_segs"],
            "us72tails_e_edge_segments": _counts["edge_segs"],
            "us72tails_e_stop_bars": _counts["stop_bars"]}


# --- US-72 tails props (west/east junction panos; buildings overlays + signs) ---
def build_stage_us72tails_props(project_root: Path) -> dict[str, int]:
    """US-72 E/W tail props (SV panos E (3097.1,-2921.5) / W (-310.6,-1678.7),
    audit_renders/sv_us72e_yaw* + sv_us72w_yaw*): E cemetery NW + brick church
    NE, W brown bridge sign + orange diamond. BUILDINGS overlays + PROPS/signs
    only — no road paint/guardrail (US72TailsRoads), no trees/shrubs
    (US72TailsTerrain). Idempotent via US72TailsProps_.
    NOTE: not wired into scripts/build_in_blender.py (Phase-1 code-only).

    OSM recon (latlon_to_meters + _footprint_box_params, python-verified):
    E pano sits on Comer St 7779309 seg5 at the US-72 (7778466 seg34) x
    Civitan (7778948) junction vertex (3098,-2911). Church 642670833
    (First Cumberland Presbyterian, kind=church, levels=1, Tier 1):
    c(3168.5,-2868.0) 44.2x77.6 ang-102.3deg, 89 m at bearing 53deg (NE).
    Local +x face (normal (-0.21,-0.98)) is the US-72 south face, edge
    (3125.9,-2881.3)->(3201.8,-2897.8); local -y face is the west face.
    Tier-1 baseline: brick_tan wall 4.8 m, pitched roof, brick tower +
    white cone steeple at local (sx*0.32,-sy/2) -> (3127.6,-2873.8).
    build_stage_downtown_props' Civitan loop ALREADY adds: brown gable
    roof overlay (4.55+3.0), white steeple envelope (2.3 sq x 10.5 m +
    cone) at that same spot, round cross window, shrub row, twin-post
    textured church signboard (3188,-2901.5), ~64 flat cemetery stones
    (x3043-3087, y-2896..-2864), textured brown cemetery sign
    (3053,-2901), north-arm stop sign (3092,-2899, red face north).
    Those verified-correct items are NOT duplicated here. Genuine gaps
    added below: (1) brick-RED wall panels (Tier-1 brick_tan != SV red
    brick south/west faces) + tapered white steeple envelope + cross
    finial over the tower spot; (2) rounded-top cemetery stones
    extending the parcel west (x3014-3034, between Ezell St 7781304 at
    x~3002 and the existing patch) and north (y-2860..-2838) of the
    existing patch — no cemetery landuse polygon exists in the OSM
    extract (parks = 3 named parks only), so bounds derive from the
    junction roads: NW quadrant, >13 m north of the US-72 centreline
    (y-at-x interpolated from way 7778466), west of Civitan, east of
    Ezell, building-bbox guarded; (3) SOUTH-arm stop sign (Comer St
    east verge, station 26 m south of the junction, 7.5 m east offset):
    SV yaw180 shows its pale BACK to the pano (north side), so the red
    face points south to northbound Comer traffic — consistent with
    the roads stage's northbound stop bar at station 11 m. (The brief
    said "facing north"; SV evidence says red-south, back-north.)
    (4) W brown bridge-name sign (parody generic: brown board + white
    illegible bars, NO real-name text) and orange diamond at the W
    ramp diverge — placements derived below from pano bearings snapped
    to OSM carriageway ways.

    Low flat building behind the church (SV yaw90, behind the signboard):
    candidates 642670834 c(3208.3,-2832.7) 13.2x8.3 and 642670835
    c(3220.8,-2834.2) 7.0x6.0, both Tier-1 kind=yes pitched — or the
    grey annex inside church polygon 642670833's east tail (satellite).
    Identity uncertain at 140 m+ and the pitched massing reads flat at
    that distance, so no overlay (flagged risk). South-road houses
    (SV yaw180, set back both sides): 642670938 c(3073.7,-2967.9)
    25.6x10.3 W side, 642670964 c(3124.3,-2987.7) 26.4x12.2 E side,
    642670934/935 farther south — all Tier-1 kind=yes pitched
    (window_residential + roof_shingle), acceptable vs SV single-story
    ranches; overlay guard (retail/commercial/industrial/roof only)
    does not fire. Pink-flowering cemetery tree + church shrubs are
    the terrain lane — not built here.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _tp_stone = _make_solid_material("Mat_US72Tails_StoneGrey", (0.52, 0.53, 0.52, 1.0), 0.9)  # R30 #4: pale -> grey (sync CV stone)
    _tp_brick = _make_solid_material("Mat_US72Tails_BrickRed", (0.40, 0.155, 0.10, 1.0), 0.85)
    _tp_white = _make_solid_material("Mat_US72Tails_SteepleWhite", (0.92, 0.92, 0.90, 1.0), 0.8)
    _tp_post = _make_solid_material("Mat_US72Tails_PostGrey", (0.34, 0.35, 0.37, 1.0), 0.5, metallic=0.5)
    _tp_red = _make_solid_material("Mat_US72Tails_StopRed", (0.60, 0.055, 0.045, 1.0), 0.55)
    _tp_brown = _make_solid_material("Mat_US72Tails_BridgeBrown", (0.30, 0.17, 0.085, 1.0), 0.7)
    _tp_bar = _make_solid_material("Mat_US72Tails_BarWhite", (0.87, 0.86, 0.81, 1.0), 0.65)
    _tp_orange = _make_solid_material("Mat_US72Tails_DiamondOrange", (0.83, 0.36, 0.05, 1.0), 0.6)
    _tp_wood = _make_solid_material("Mat_US72Tails_PoleWood", (0.30, 0.21, 0.13, 1.0), 0.9)  # AF-036 Comer poles
    M_TP_STONE = len(materials); materials.append(_tp_stone)
    M_TP_BRICK = len(materials); materials.append(_tp_brick)
    _tp_chbrick = _make_tiled_material("Mat_ChurchBrickRed", "trim_arch", "brick_red", 4.0, 0.85)
    M_TP_CHBRICK = len(materials); materials.append(_tp_chbrick)  # MODEL-LOOP AF-398: tiled brick for church panels (was flat solid)
    M_TP_WHITE = len(materials); materials.append(_tp_white)
    M_TP_POST = len(materials); materials.append(_tp_post)
    M_TP_RED = len(materials); materials.append(_tp_red)
    M_TP_BROWN = len(materials); materials.append(_tp_brown)
    M_TP_BAR = len(materials); materials.append(_tp_bar)
    M_TP_ORANGE = len(materials); materials.append(_tp_orange)
    M_TP_WOOD = len(materials); materials.append(_tp_wood)
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("US72TailsProps_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()
    _tp_n = [0]

    def _tp_box(cx, cy, cz, sx, sy, sz, rot_z, mat_idx, tile="asphalt_plain", atlas="trim_roads"):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)
        _tp_n[0] += 1

    def _prism_xz(cx, cy, cz, outline, half_t, rot_z, ccw, mat_a, mat_b, mat_side):
        """Extruded XZ-outline prism (A ring at +y, B ring at -y). `ccw` =
        outline is CCW in the XZ plane. Face/side winding derived per ring."""
        ca, sa = math.cos(rot_z), math.sin(rot_z)
        base = len(detail.verts)
        for sgn_y in (1.0, -1.0):  # A (+y) ring, then B (-y) ring
            for (ox, oz) in outline:
                detail.verts.append((cx + ox * ca - sgn_y * half_t * sa,
                                     cy + ox * sa + sgn_y * half_t * ca, cz + oz))
        k = len(outline)
        ia = list(range(base, base + k))
        ib = list(range(base + k, base + 2 * k))
        detail.faces.append(tuple(reversed(ia)) if ccw else tuple(ia))
        detail.uvs.append([(0.0, 0.0)] * k); detail.mat_indices.append(mat_a)
        detail.faces.append(tuple(ib) if ccw else tuple(reversed(ib)))
        detail.uvs.append([(0.0, 0.0)] * k); detail.mat_indices.append(mat_b)
        for i in range(k):
            j = (i + 1) % k
            quad = (ib[i], ia[i], ia[j], ib[j]) if ccw else (ia[i], ib[i], ib[j], ia[j])
            detail.faces.append(quad)
            detail.uvs.append([(0.0, 0.0)] * 4); detail.mat_indices.append(mat_side)
        _tp_n[0] += 1

    def _way_pts(wid):
        for r in osm["roads"]:
            if int(r.get("id", -1)) == wid:
                return [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        return []

    def _bldg_pts(bid):
        for b in osm["buildings"]:
            if int(b.get("id", -1)) == bid:
                return [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b["coords"]]
        return []

    def _loc(cx, cy, ang, lx, ly):
        return (cx + lx * math.cos(ang) - ly * math.sin(ang),
                cy + lx * math.sin(ang) + ly * math.cos(ang))

    def _at_arc(pts, s_want):
        acc = 0.0
        for a, b in zip(pts, pts[1:]):
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            if acc + seg >= s_want and seg > 1e-9:
                t = (s_want - acc) / seg
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                        math.atan2(b[1] - a[1], b[0] - a[0]))
            acc += seg
        return None

    def _closest_on_way(pts, px, py):
        best = None
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            l2 = dx * dx + dy * dy
            t = 0.0 if l2 <= 1e-12 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / l2))
            qx, qy = a[0] + dx * t, a[1] + dy * t
            d = math.hypot(px - qx, py - qy)
            if best is None or d < best[0]:
                best = (d, qx, qy, math.atan2(dy, dx))
        return best

    # --- Cemetery extension: rounded-top stones west + north of the
    # existing Downtown_CV patch. West rows ride 13 m north of the
    # US-72 centreline (y-at-x from way 7778466); north rows continue
    # the existing patch's column x-range. ~60 placed after skips. ---
    _e72 = _way_pts(7778466)

    def _y_at_x(x_want):
        for a, b in zip(_e72, _e72[1:]):
            if min(a[0], b[0]) <= x_want <= max(a[0], b[0]) and abs(b[0] - a[0]) > 1e-9:
                t = (x_want - a[0]) / (b[0] - a[0])
                return a[1] + t * (b[1] - a[1])
        _cb = _closest_on_way(_e72, x_want, -2890.0)
        return _cb[2] if _cb else -2890.0

    _bb = []
    for _b in osm["buildings"]:
        _bp = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _b["coords"]]
        if _bp:
            _xs = [p[0] for p in _bp]; _ys = [p[1] for p in _bp]
            if max(_xs) > 2980.0 and min(_xs) < 3120.0 and max(_ys) > -2980.0 and min(_ys) < -2780.0:
                _bb.append((min(_xs) - 2.0, max(_xs) + 2.0, min(_ys) - 2.0, max(_ys) + 2.0))

    _stones = _stone_skips = 0

    def _stone(sx_, sy_, hs_, rot_):
        nonlocal _stones, _stone_skips
        if _near_pano(sx_, sy_, 15.0):
            _stone_skips += 1  # R23: pano keep-out (AF-060)
            return
        if any(bx0 <= sx_ <= bx1 and by0 <= sy_ <= by1 for bx0, bx1, by0, by1 in _bb):
            _stone_skips += 1
            return
        if _lines_dist(sx_, sy_, [_e72]) < 8.0:
            _stone_skips += 1  # R30 #4: road-centreline setback (us72e_yaw270)
            return
        _w2 = 0.14  # R30 #4: 0.25 x0.55
        _out = [(-_w2, 0.0), (-_w2, hs_)]
        for _ad in (135.0, 90.0, 45.0):
            _ar = math.radians(_ad)
            _out.append((_w2 * math.cos(_ar), hs_ + _w2 * math.sin(_ar)))
        _out.extend([(_w2, hs_), (_w2, 0.0)])  # CW in XZ: A(+y)=back, B(-y)=front
        _prism_xz(sx_, sy_, sampler.sample(sx_, sy_) - 0.05, _out, 0.035, rot_,  # R30 #4 thickness x0.55
                  False, M_TP_STONE, M_TP_STONE, M_TP_STONE)
        _stones += 1

    for _r in range(10):  # west strip, x3014..3034 (Ezell .. existing patch)
        for _c, _x0 in enumerate((3014.0, 3020.5, 3027.0, 3033.5)):
            if (_r * 7 + _c * 3) % 4 == 0:
                _stone_skips += 1
                continue
            _sx1 = _x0 + ((_r * 37 + _c * 11) % 10 - 5) * 0.4
            _sy1 = (_y_at_x(_x0) + 13.0 + _r * 3.2
                    + ((_r * 29 + _c * 17) % 10 - 5) * 0.25)
            _stone(_sx1, _sy1, (0.52 + ((_r * 41 + _c * 19) % 10) * 0.018) * 0.55,  # R30 #4 x0.55
                   -0.31 + ((_r * 53 + _c * 23) % 12 - 6) * 0.017)
    for _r in range(8):  # north block, y-2860..-2838 (existing patch north edge -2864)
        for _c, _x0 in enumerate((3044.0, 3050.3, 3056.6, 3062.9, 3069.2)):
            if (_r * 7 + _c * 3) % 4 == 0:
                _stone_skips += 1
                continue
            _sx2 = _x0 + ((_r * 37 + _c * 11) % 10 - 5) * 0.4
            _sy2 = (-2860.0 + _r * 3.2
                    + ((_r * 29 + _c * 17) % 10 - 5) * 0.25)
            _stone(_sx2, _sy2, (0.52 + ((_r * 41 + _c * 19) % 10) * 0.018) * 0.55,  # R30 #4 x0.55
                   -0.31 + ((_r * 53 + _c * 23) % 12 - 6) * 0.017)

    # --- Church 642670833: AF-034/AF-099 small nave at the polygon west
    # end (same dims/centre shift as Tier1 + Downtown_CV): brick-red
    # south (+x local) and west (-y local) wall panels (0.12 thick; south
    # panel top 4.7 clears the Downtown cross-window rim bottom at 4.8)
    # with window_residential tiles on both faces + the single white
    # steeple.
    # R31 #1: revert R30 #3 to the R29 winning config: nave 11x20,
    # centre +8/+12 (bearing ~37deg at us72e_yaw0, scored 5); ridge-
    # CENTRE steeple kept (2.2x2.2 tower local (0,0), box top at CV
    # ridge (cz0+7.55) + 1.8, pyramid + cross above — R7-B). Tier1/
    # Downtown_CV build no tower. ---
    _church_parts = _steeple_parts = 0
    _cpts = _bldg_pts(642670833)
    if _cpts:
        _ccx, _ccy, _csx, _csy, _cang = _footprint_box_params(_cpts)
        _ccx, _ccy = _ccx + 26.8 * math.sin(_cang) - 11.0, _ccy - 26.8 * math.cos(_cang) - 16.0  # MODEL-LOOP AF-399: sync Tier1/Downtown_CV/US72TailsProps
        _csx, _csy = 11.0, 20.0
        _cz0 = _footprint_base_z(sampler, _ccx, _ccy, _csx, _csy, _cang)
        _n0 = _tp_n[0]
        _psx, _psy = _loc(_ccx, _ccy, _cang, _csx / 2 + 0.08, 0.0)
        _tp_box(_psx, _psy, _cz0, 0.12, _csy - 0.24, 4.7, _cang, M_TP_CHBRICK, "brick_red", atlas="trim_arch")
        # West (-y local) panel segmented around the Tier1 nave doorway
        # (1.2 m wide x 2.4 m high at centre, see _add_oriented_building_open
        # at the Tier1 church site): left/right/lintel pieces instead of
        # one skin; the old centre west-cap window sat in the doorway and
        # is dropped (south-face windows unchanged).
        _pw_w = (_csx - 0.24 - 1.2) / 2
        for _sgn_p in (-1.0, 1.0):
            _pwx, _pwy = _loc(_ccx, _ccy, _cang, _sgn_p * (0.6 + _pw_w / 2), -_csy / 2 - 0.08)
            _tp_box(_pwx, _pwy, _cz0, _pw_w, 0.12, 4.55, _cang, M_TP_CHBRICK, "brick_red", atlas="trim_arch")
        _pwx, _pwy = _loc(_ccx, _ccy, _cang, 0.0, -_csy / 2 - 0.08)
        _tp_box(_pwx, _pwy, _cz0 + 2.4, 1.2, 0.12, 4.55 - 2.4, _cang, M_TP_CHBRICK, "brick_red", atlas="trim_arch")
        for _wly in (-7.5, -2.5, 0.0, 2.5, 7.5):  # south-face windows (20 m nave); slice-12: taller panels incl. centre bay
            _fwx, _fwy = _loc(_ccx, _ccy, _cang, _csx / 2 + 0.10, _wly)  # slice-9: white frame behind the glass
            _tp_box(_fwx, _fwy, _cz0 + 1.3, 0.06, 1.8, 2.8, _cang, M_TP_WHITE, "siding_white", atlas="trim_arch")
            _wwx, _wwy = _loc(_ccx, _ccy, _cang, _csx / 2 + 0.16, _wly)
            _tp_box(_wwx, _wwy, _cz0 + 1.3, 0.08, 1.6, 2.6, _cang, 1, "window_residential", atlas="trim_arch")
        _church_parts = _tp_n[0] - _n0
        _n0 = _tp_n[0]
        _twx, _twy = _loc(_ccx, _ccy, _cang, 0.0, 0.0)  # ridge centre
        _tz0 = _footprint_base_z(sampler, _twx, _twy, 2.2, 2.2, _cang)
        _ca, _sa = math.cos(_cang), math.sin(_cang)
        _hh = _cz0 + 7.55 + 3.0 - _tz0  # MODEL-LOOP AF-398: tower top ridge+3.0 (was +1.8 cupola-peek)
        _tp_box(_twx, _twy, _tz0, 2.2, 2.2, _hh, _cang, M_TP_WHITE,
                "siding_white", atlas="trim_arch")
        _pb = len(detail.verts)
        _ph = 1.0  # MODEL-LOOP AF-398: narrower than the 2.2 tower (thin spire)
        for _lx, _ly in ((-_ph, -_ph), (_ph, -_ph), (_ph, _ph), (-_ph, _ph)):
            detail.verts.append((_twx + _lx * _ca - _ly * _sa,
                                 _twy + _lx * _sa + _ly * _ca, _tz0 + _hh))
        detail.verts.append((_twx, _twy, _tz0 + _hh + 3.8))
        for _f in ((_pb + 3, _pb + 2, _pb + 1, _pb),
                   (_pb, _pb + 1, _pb + 4), (_pb + 1, _pb + 2, _pb + 4),
                   (_pb + 2, _pb + 3, _pb + 4), (_pb + 3, _pb, _pb + 4)):
            detail.faces.append(tuple(_f))
            detail.uvs.append([(0.0, 0.0)] * len(_f)); detail.mat_indices.append(M_TP_WHITE)
        _tp_n[0] += 1  # pyramid only; siding tower counted by _tp_box
        _apex_z = _tz0 + _hh + 3.8
        _tp_box(_twx, _twy, _apex_z - 0.12, 0.07, 0.07, 1.45, _cang, M_TP_WHITE)
        _tp_box(_twx, _twy, _apex_z + 0.9, 0.55, 0.07, 0.07, _cang, M_TP_WHITE)
        _steeple_parts = _tp_n[0] - _n0

    # --- South-arm stop sign: Comer St 7779309 reversed (station 0 =
    # junction heading south, roads-stage pattern), station 26 m,
    # east verge +7.5 m. Red face south (-y), grey back north (+y)
    # per SV yaw180 (see docstring). Octagon r0.42, white bar skipped. ---
    _stop_parts = 0
    _comer = list(reversed(_way_pts(7779309)))
    if len(_comer) >= 2:
        _sp = _at_arc(_comer, 26.0)
        if _sp is not None:
            _sx3, _sy3, _sh3 = _sp
            _epx, _epy = -math.sin(_sh3), math.cos(_sh3)  # east of southbound heading
            if _epx < 0:
                _epx, _epy = -_epx, -_epy
            _gx3, _gy3 = _sx3 + _epx * 7.5, _sy3 + _epy * 7.5
            _ggz3 = sampler.sample(_gx3, _gy3) - 0.05
            _n0 = _tp_n[0]
            _tp_box(_gx3, _gy3, _ggz3, 0.09, 0.09, 2.7, 0.0, M_TP_POST)
            _oct = [(0.42 * math.cos(math.radians(22.5 + 45 * _k)),
                     0.42 * math.sin(math.radians(22.5 + 45 * _k))) for _k in range(8)]
            _prism_xz(_gx3, _gy3, _ggz3 + 2.15, _oct, 0.03, 0.0, True,
                      M_TP_POST, M_TP_RED, M_TP_POST)  # A(+y)=grey back, B(-y)=red face
            _stop_parts = _tp_n[0] - _n0

    # --- AF-036 Comer St utility pole row: east verge +7.5 m at stations
    # 45/80/115/165 m south of the junction (SV yaw180 pole line; pattern =
    # LeeMidProps foreground pole: 0.32 sq x 9.5 m + crossarm perp heading).
    # Station 45 lands ~10 m west of house 642670964's west edge. ---
    _pole_parts = 0
    if len(_comer) >= 2:
        _n0 = _tp_n[0]
        for _ps4 in (45.0, 80.0, 115.0, 165.0):
            _sp4 = _at_arc(_comer, _ps4)
            if _sp4 is None:
                continue
            _sx4, _sy4, _sh4 = _sp4
            _epx4, _epy4 = -math.sin(_sh4), math.cos(_sh4)
            if _epx4 < 0:
                _epx4, _epy4 = -_epx4, -_epy4
            _gx4, _gy4 = _sx4 + _epx4 * 7.5, _sy4 + _epy4 * 7.5
            if _near_pano(_gx4, _gy4, 15.0):
                continue  # R23: pano keep-out (AF-061; stations are 35 m+ out)
            _ggz4 = sampler.sample(_gx4, _gy4) - 0.05
            _tp_box(_gx4, _gy4, _ggz4, 0.32, 0.32, 9.5, 0.0, M_TP_WOOD, "wood_deck", "trim_arch")
            _tp_box(_gx4, _gy4, _ggz4 + 8.9, 0.14, 2.4, 0.15, _sh4, M_TP_WOOD, "wood_deck", "trim_arch")
        _pole_parts = _tp_n[0] - _n0

    # --- W brown bridge sign: pano + 24 m at bearing 318deg (SV yaw270
    # right edge, board cropped; ~22 m by apparent size), snapped to
    # 11 m north of the north carriageway way 1540106921 (grass verge
    # east of the bridge merge). Parody generic brown board + white
    # illegible bars, face toward the pano. ---
    _bridge_parts = 0
    _pano_w = (-310.6, -1678.7)
    _brg = math.radians(318.0)
    _bx0 = _pano_w[0] + 24.0 * math.sin(_brg)
    _by0 = _pano_w[1] + 24.0 * math.cos(_brg)
    _bway = _way_pts(1540106921)
    _bsx, _bsy = _bx0, _by0
    if len(_bway) >= 2:
        _bc = _closest_on_way(_bway, _bx0, _by0)
        if _bc is not None:
            _bh = _bc[3]
            _npx, _npy = -math.sin(_bh), math.cos(_bh)
            if _npy < 0:
                _npx, _npy = -_npx, -_npy
            _bsx, _bsy = _bc[1] + _npx * 11.0, _bc[2] + _npy * 11.0
    _bgz = sampler.sample(_bsx, _bsy) - 0.05
    _bnl = math.hypot(_pano_w[0] - _bsx, _pano_w[1] - _bsy) or 1.0
    _bnx, _bny = (_pano_w[0] - _bsx) / _bnl, (_pano_w[1] - _bsy) / _bnl
    _bwx, _bwy = -_bny, _bnx
    _brot = math.atan2(_bwy, _bwx)
    _n0 = _tp_n[0]
    for _sgn in (1.0, -1.0):
        _tp_box(_bsx + _bwx * 1.35 * _sgn, _bsy + _bwy * 1.35 * _sgn, _bgz,
                0.09, 0.09, 2.4, 0.0, M_TP_POST)
    _tp_box(_bsx, _bsy, _bgz + 1.85, 3.4, 0.08, 0.95, _brot, M_TP_BROWN)
    _tp_box(_bsx + _bnx * 0.065, _bsy + _bny * 0.065, _bgz + 2.10,
            2.3, 0.03, 0.13, _brot, M_TP_BAR)
    _tp_box(_bsx + _bnx * 0.065, _bsy + _bny * 0.065, _bgz + 2.48,
            1.9, 0.03, 0.13, _brot, M_TP_BAR)
    _bridge_parts = _tp_n[0] - _n0

    # --- W orange diamond: pano + 70 m at bearing 135deg (SV yaw90
    # right edge, ~62 m by apparent size), snapped to 10 m south of
    # the eastbound (southern) carriageway way 1540106919 south verge,
    # face toward the pano. Rotated-square thin prism (half-diag 0.63)
    # on a post. ---
    _diamond_parts = 0
    _dsx, _dsy = 0.0, 0.0
    _dway = _way_pts(1540106919)
    if len(_dway) >= 2:
        _dbrg = math.radians(135.0)
        _dbx = _pano_w[0] + 70.0 * math.sin(_dbrg)
        _dby = _pano_w[1] + 70.0 * math.cos(_dbrg)
        _dc2 = _closest_on_way(_dway, _dbx, _dby)
        _dh = _dc2[3]
        _spx, _spy = -math.sin(_dh), math.cos(_dh)
        if _spy > 0:
            _spx, _spy = -_spx, -_spy
        _dsx, _dsy = _dc2[1] + _spx * 10.0, _dc2[2] + _spy * 10.0
        _dgz = sampler.sample(_dsx, _dsy) - 0.05
        _dnl = math.hypot(_pano_w[0] - _dsx, _pano_w[1] - _dsy) or 1.0
        _dnx, _dny = (_pano_w[0] - _dsx) / _dnl, (_pano_w[1] - _dsy) / _dnl
        _dwx, _dwy = -_dny, _dnx
        _n0 = _tp_n[0]
        _tp_box(_dsx, _dsy, _dgz, 0.08, 0.08, 2.6, 0.0, M_TP_POST)
        _dr2 = 0.63
        _dout = [(0.0, _dr2), (_dr2, 0.0), (0.0, -_dr2), (-_dr2, 0.0)]  # CW in (w,z)
        _dcx, _dcy, _dcz = _dsx, _dsy, _dgz + 2.0
        _db = len(detail.verts)
        for _s_off in (1.0, -1.0):  # F (+normal) ring, then B (-normal) ring
            for (_ow, _oz) in _dout:
                detail.verts.append((_dcx + _ow * _dwx + _s_off * 0.03 * _dnx,
                                     _dcy + _ow * _dwy + _s_off * 0.03 * _dny,
                                     _dcz + _oz))
        _if = list(range(_db, _db + 4)); _ib2 = list(range(_db + 4, _db + 8))
        detail.faces.append(tuple(reversed(_if)))
        detail.uvs.append([(0.0, 0.0)] * 4); detail.mat_indices.append(M_TP_ORANGE)
        detail.faces.append(tuple(_ib2))
        detail.uvs.append([(0.0, 0.0)] * 4); detail.mat_indices.append(M_TP_ORANGE)
        for _i in range(4):
            _j = (_i + 1) % 4
            detail.faces.append((_ib2[_i], _if[_i], _if[_j], _ib2[_j]))
            detail.uvs.append([(0.0, 0.0)] * 4); detail.mat_indices.append(M_TP_POST)
        _tp_n[0] += 1
        _diamond_parts = _tp_n[0] - _n0

    if detail.verts:
        mesh_buffer_to_object("US72TailsProps_Details", detail, materials, col)
    return {"us72tails_props_parts": _tp_n[0],
            "us72tails_cemetery_stones": _stones,
            "us72tails_cemetery_skips": _stone_skips,
            "us72tails_church_panels": _church_parts,
            "us72tails_steeple_parts": _steeple_parts,
            "us72tails_stop_sign_parts": _stop_parts,
            "us72tails_comer_poles": _pole_parts,
            "us72tails_bridge_sign_parts": _bridge_parts,
            "us72tails_diamond_parts": _diamond_parts,
            "us72tails_church_osm_id": 642670833,
            "us72tails_bridge_sign_x": round(_bsx, 1), "us72tails_bridge_sign_y": round(_bsy, 1),
            "us72tails_diamond_x": round(_dsx, 1) if _dway else 0.0,
            "us72tails_diamond_y": round(_dsy, 1) if _dway else 0.0}


# --- Lee St mid (pano 1603,-2087) props (Phase 1: buildings overlays + props) ---
def build_stage_leemid_props(project_root: Path) -> dict[str, int]:
    """Lee St mid-segment dressing (SV pano (1603,-2087), audit_renders/
    sv_leemid_yaw*): brick house S w/ porch, dirt drive W, low brick wall
    + signpost NW, mailbox at E apron, foreground pole + grey cabinet.
    BUILDINGS overlays + PROPS only — apron slab is Roads stage, trees/
    myrtle are Terrain stage. Idempotent via LeeMidProps_.
    NOTE: not wired into scripts/build_in_blender.py (Phase-1 code-only).

    SV per yaw (0=N,90=E,180=S,270=W; fov90): yaw180 brick house glimpsed
    through trees centre-left (visible brick x~0.29-0.40, white porch
    columns x~0.40-0.47 => centre bearing ~170deg), dark roof, set back
    S; yaw270 pole + grey box left foreground (x~0.11 => bearing ~235deg,
    ~11 m), pale dirt drive crossing left verge mid-frame to hidden
    houses, low red-brick wall + tiny white signpost right verge ahead
    (x~0.75 => bearing ~295deg); yaw90 wide paved apron entering from
    left (N side) + mailbox under pole near centre; yaw0 trees/pole/verge
    grass only, no structure.

    OSM recon (latlon_to_meters + _footprint_box_params, python-verified):
    pano is 2.0 m off Lee St 7785033 seg25 (heading -19.9deg at pano;
    E=(0.94,-0.34), N=(0.34,0.94); arc s=1767.3 m). Buildings x1300-1900
    with centroid 25-60 m SOUTH of centreline (signed perp dist):
    647451647 c(1607.8,-2120.7) 15.8x13.4 ang-107.8deg, -32.0 m (along
    +15.9 m E of pano foot, 34.0 m from pano at bearing 172deg) =
    BRICK HOUSE (bearing matches SV ~170deg; width 15.8 m at 34 m spans
    ~x0.26-0.57, right part tree-occluded as in SV); runner-up
    647451645 c(1622.0,-2137.0) 13.3x9.1 ang-97.6deg, -42.6 m (brg159deg,
    53.5 m) — flagged risk, no overlay on it. Also south:
    647451485 c(1641.6,-2133.3) 15.4x8.2 ang-17.6deg -32.4 m brg140deg,
    647451658 c(1650.8,-2150.1) 7.3x4.8 -45.1 m, 647451483
    c(1516.3,-2103.0) 35.3x30.6 ang-19.9deg -46.5 m (along -76 m, the
    hidden-house cluster the W dirt drive serves; NE footprint corner
    (1532.3,-2101.4)). All kind=yes levels=1 => Tier1 else-branch:
    wall_h=max(3.3,1*3.5)=3.5 m, window_residential walls, pitched
    roof_shingle (atlas fill (68,66,68) dark grey = SV dark roof, so
    NO roof-slab overlay; Tier1 rise min(2.6,min(sx,sy)*0.25)=2.6 m
    over sx+0.4/sy+0.4 stands). Nearest NORTH buildings: 647451493
    c(1645.2,-2054.8) +42.6 m brg53deg and 647451604 c(1633.7,-2031.6)
    +60.5 m brg29deg — both outside/edge of yaw0 frame, unseen in SV,
    no overlay. No streetscape pole exists near Lee seg25 in code
    (RoseAdams poles are x~650-780; SWWest/TL poles elsewhere), so the
    foreground pole is built here with its grey cabinet (not box-only).
    Far poles (yaw270 right ~70 m, yaw0 centre) not built — not in brief.

    Derivations (_on_lee = pano-foot + s*E + off*N, computed from OSM):
    dirt drive mouth along-60/off-3 (south verge, ~(1546,-2068)) then
    35 m at bearing 202.5deg (SSW, dx=sin dy=cos) in <=7 m boxes to
    ~(1533,-2100), ~1 m from 647451483's NE corner — bearing/mouth
    uncertainty +-10deg/+-20 m => terminus +-~15 m; brick wall centre
    along-80/off+7 (~(1531,-2051), brg~297deg/81 m from pano = SV right
    verge), 18 m in 3x6 m contour segments, h1.0 (tools/
    asset_variants_draft.make_brick_wall_segment pattern inlined:
    base+cap+pillars); signpost at wall W end along-89/off+7, blank
    white 0.5x0.35 board illegible; mailbox along+25/off+6
    (~(1629,-2088)) at E apron edge (apron slab = Roads stage; SV
    mailbox/pole pair reads ~35-50 m E, so +-~15 m along-road risk);
    pole pano+11 m at bearing 238deg (~(1594,-2093)), snapped >=7 m
    off centreline S if needed (it lands ~10 m S, no snap).
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    _lm_brick = _make_solid_material("Mat_LeeMid_BrickRed", (0.40, 0.155, 0.10, 1.0), 0.85)
    _lm_white = _make_solid_material("Mat_LeeMid_PorchWhite", (0.92, 0.92, 0.90, 1.0), 0.7)
    _lm_roofd = _make_solid_material("Mat_LeeMid_PorchRoofDark", (0.22, 0.20, 0.18, 1.0), 0.85)
    _lm_cap = _make_solid_material("Mat_LeeMid_CapStone", (0.62, 0.60, 0.55, 1.0), 0.9)
    _lm_wood = _make_solid_material("Mat_LeeMid_PoleWood", (0.30, 0.21, 0.13, 1.0), 0.9)
    _lm_grey = _make_solid_material("Mat_LeeMid_GreyBox", (0.55, 0.57, 0.58, 1.0), 0.6, metallic=0.3)
    _lm_dirt = _make_solid_material("Mat_LeeMid_DirtTan", (0.62, 0.54, 0.38, 1.0), 0.95)
    _lm_dark = _make_solid_material("Mat_LeeMid_PostDark", (0.16, 0.16, 0.17, 1.0), 0.6)
    _lm_flag = _make_solid_material("Mat_LeeMid_FlagRed", (0.65, 0.12, 0.09, 1.0), 0.55)
    _lm_board = _make_solid_material("Mat_LeeMid_BoardWhite", (0.90, 0.90, 0.87, 1.0), 0.6)
    _lm_siding = _make_solid_material("Mat_LeeMid_HouseSiding", (0.85, 0.80, 0.70, 1.0), 0.8)  # AF-075
    _lm_ivy = _make_solid_material("Mat_LeeMid_Ivy", (0.08, 0.16, 0.06, 1.0), 0.95)  # R30 #7
    M_LM_BRICK = len(materials); materials.append(_lm_brick)
    M_LM_WHITE = len(materials); materials.append(_lm_white)
    M_LM_ROOFD = len(materials); materials.append(_lm_roofd)
    M_LM_CAP = len(materials); materials.append(_lm_cap)
    M_LM_WOOD = len(materials); materials.append(_lm_wood)
    M_LM_GREY = len(materials); materials.append(_lm_grey)
    M_LM_DIRT = len(materials); materials.append(_lm_dirt)
    M_LM_DARK = len(materials); materials.append(_lm_dark)
    M_LM_FLAG = len(materials); materials.append(_lm_flag)
    M_LM_BOARD = len(materials); materials.append(_lm_board)
    M_LM_SIDING = len(materials); materials.append(_lm_siding)
    M_LM_IVY = len(materials); materials.append(_lm_ivy)
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("LeeMidProps_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()
    _lm_n = [0]

    def _lm_box(cx, cy, cz, sx, sy, sz, rot_z, mat_idx, tile="asphalt_plain", atlas="trim_roads"):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)
        _lm_n[0] += 1

    def _way_pts(wid):
        for r in osm["roads"]:
            if int(r.get("id", -1)) == wid:
                return [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        return []

    def _closest_on_way(pts, px, py):
        best = None
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            l2 = dx * dx + dy * dy
            t = 0.0 if l2 <= 1e-12 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / l2))
            qx, qy = a[0] + dx * t, a[1] + dy * t
            d = math.hypot(px - qx, py - qy)
            if best is None or d < best[0]:
                best = (d, qx, qy, math.atan2(dy, dx))
        return best

    # Lee baseline from OSM 7785033: pano foot + seg25 heading (-19.9deg).
    _pano = (1603.0, -2087.0)
    _lee = _way_pts(7785033)
    _lc = _closest_on_way(_lee, *_pano) if len(_lee) >= 2 else None
    if _lc is None:
        return {"leemid_props_parts": 0, "leemid_house_osm_id": 647451647}
    _fx, _fy, _head = _lc[1], _lc[2], _lc[3]
    _E = (math.cos(_head), math.sin(_head))
    _N = (-_E[1], _E[0])

    def _on_lee(s_, off_):
        return (_fx + _E[0] * s_ + _N[0] * off_, _fy + _E[1] * s_ + _N[1] * off_)

    # Per-box z (NEcorr _paint_z pattern, compact): BVH raycast down onto
    # stage-1 road ribbons, hit+0.02; sampler+0.05 fallback (dirt strip).
    _ribbon_bvhs = []
    try:
        from mathutils import Vector as _Vec
        from mathutils.bvhtree import BVHTree as _BVH
        _dg = bpy.context.evaluated_depsgraph_get()
        for _rn in ("Roads_Tier1_Core", "Roads_Tier2_Batch_0",
                    "Roads_Tier2_Batch_1", "Roads_Tier2_Batch_2",
                    "Roads_Tier2_Batch_3"):
            _ro = bpy.data.objects.get(_rn)
            if _ro is None or _ro.type != "MESH":
                continue
            try:
                _rb = _BVH.FromObject(_ro, _dg)
            except Exception:
                _rb = _BVH.FromMesh(_ro.evaluated_get(_dg).to_mesh())
            _ribbon_bvhs.append((_ro, _rb))
    except Exception:
        _ribbon_bvhs = []

    def _paint_z(px, py):
        if _ribbon_bvhs:
            _ztop = sampler.sample(px, py) + 15.0
            _best = None
            for _ro, _rb in _ribbon_bvhs:
                _inv = _ro.matrix_world.inverted()
                _loc, _n, _i, _d = _rb.ray_cast(
                    _inv @ _Vec((px, py, _ztop)),
                    (_inv.to_3x3() @ _Vec((0.0, 0.0, -1.0))).normalized(), 60.0)
                if _loc is not None:
                    _wz = (_ro.matrix_world @ _loc).z
                    if _best is None or _wz > _best:
                        _best = _wz
            if _best is not None:
                return _best + 0.02
        return sampler.sample(px, py) + 0.05

    _house_parts = _porch_parts = _ivy_parts = 0

    # --- House 647451647: panels on the two pano/Lee-facing sides
    # (local -x = NNE face, local -y = WNW face; ang-107.8deg) full Tier1
    # wall_h 3.5 m, 0.12 thick outside baseline. R28 #12: AF-075's
    # siding_white read as a plain white house centre-frame in
    # leemid_yaw180 — reverted to the brick_red family (SV brick house). ---
    _hb = next((b for b in osm["buildings"] if int(b.get("id", -1)) == 647451647), None)
    if _hb is not None and (_hb.get("kind") or "yes").lower() == "yes":
        _lv = int(_hb.get("levels") or 1)
        _wall_h = max(3.3, _lv * 3.5)
        _hpts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in _hb["coords"]]
        _hcx, _hcy, _hsx, _hsy, _hang = _footprint_box_params(_hpts)
        _hz0 = _footprint_base_z(sampler, _hcx, _hcy, _hsx, _hsy, _hang)
        _hca, _hsa = math.cos(_hang), math.sin(_hang)

        def _hloc(lx, ly):
            return (_hcx + lx * _hca - ly * _hsa, _hcy + lx * _hsa + ly * _hca)

        _n0 = _lm_n[0]
        _px2, _py2 = _hloc(-_hsx / 2 - 0.08, 0.0)   # north (-x) face panel
        _lm_box(_px2, _py2, _hz0, 0.12, _hsy - 0.24, _wall_h, _hang, M_LM_BRICK, "brick_red", "trim_arch")
        _wx2, _wy2 = _hloc(0.0, -_hsy / 2 - 0.08)   # west (-y) face panel
        _lm_box(_wx2, _wy2, _hz0, _hsx - 0.24, 0.12, _wall_h, _hang, M_LM_BRICK, "brick_red", "trim_arch")
        # AF-048 windows on both panels (R28: brick panels, not siding).
        for _wly2 in (-4.0, 0.0, 4.0):
            _wwx2, _wwy2 = _hloc(-_hsx / 2 - 0.15, _wly2)
            _lm_box(_wwx2, _wwy2, _hz0 + 1.15, 0.08, 1.3, 1.6, _hang, 1, "window_residential", "trim_arch")
        for _wlx2 in (-3.0, 3.0):
            _wwx3, _wwy3 = _hloc(_wlx2, -_hsy / 2 - 0.15)
            _lm_box(_wwx3, _wwy3, _hz0 + 1.15, 1.3, 0.08, 1.6, _hang, 1, "window_residential", "trim_arch")
        _house_parts = _lm_n[0] - _n0
        # Porch on the north face: floor slab + flat roof + 4 white posts
        # + 2 steps (SV columns). Width 55% of the sy-wide north face.
        _n0 = _lm_n[0]
        _pw = _hsy * 0.55
        _pfx, _pfy = _hloc(-_hsx / 2 - 0.95, 0.0)
        _lm_box(_pfx, _pfy, _hz0 + 0.12, 2.1, _pw, 0.25, _hang, M_LM_CAP)
        _prx, _pry = _hloc(-_hsx / 2 - 1.05, 0.0)
        _lm_box(_prx, _pry, _hz0 + _wall_h - 0.55, 2.4, _pw + 0.3, 0.15, _hang, M_LM_ROOFD)
        for _frac in (-0.42, -0.14, 0.14, 0.42):
            _qpx, _qpy = _hloc(-_hsx / 2 - 1.85, _frac * _pw)
            _lm_box(_qpx, _qpy, _hz0 + 0.37, 0.14, 0.14, _wall_h - 0.92, _hang, M_LM_WHITE)
        for _si, (_sxoff, _sh2) in enumerate(((-2.25, 0.16), (-2.6, 0.08))):
            _stx, _sty = _hloc(-_hsx / 2 + _sxoff, 0.0)
            _lm_box(_stx, _sty, _hz0 + 0.02, 0.4, 1.8, _sh2, _hang, M_LM_CAP)
        _porch_parts = _lm_n[0] - _n0
        # R30 #7: ivy patches flat against the south (+x local) and east
        # (+y local) walls — thin dark-green boxes proud of the Tier1 wall
        # (0.08 out), 2 south + 1 east.
        _n0 = _lm_n[0]
        for _ivx_off, _ivz, _ivw, _ivh in ((-3.0, 0.5, 4.5, 2.4), (2.5, 1.2, 3.0, 1.8)):
            _ivx, _ivy2 = _hloc(_hsx / 2 + 0.08, _ivx_off)
            _lm_box(_ivx, _ivy2, _hz0 + _ivz, 0.08, _ivw, _ivh, _hang, M_LM_IVY)
        _ivx, _ivy2 = _hloc(-2.0, _hsy / 2 + 0.08)
        _lm_box(_ivx, _ivy2, _hz0 + 0.6, 4.5, 0.08, 2.2, _hang, M_LM_IVY)
        _ivy_parts = _lm_n[0] - _n0

    # --- Dirt driveway west: mouth along-60/off-3 (south verge), 35 m at
    # bearing 202.5deg (SSW) in 7 m pale-tan boxes, BVH z at the road
    # mouth / sampler z on terrain (see _paint_z). ---
    _drive_parts = 0
    _m0x, _m0y = _on_lee(-60.0, -3.0)
    _dbrg = math.radians(202.5)
    _ddx, _ddy = math.sin(_dbrg), math.cos(_dbrg)
    _dang = math.atan2(_ddy, _ddx)
    _n0 = _lm_n[0]
    for _ds in (3.5, 10.5, 17.5, 24.5, 31.5):
        _cx2, _cy2 = _m0x + _ddx * _ds, _m0y + _ddy * _ds
        _lm_box(_cx2, _cy2, _paint_z(_cx2, _cy2), 7.2, 3.2, 0.09, _dang, M_LM_DIRT)
    _drive_parts = _lm_n[0] - _n0
    _dex, _dey = _m0x + _ddx * 35.0, _m0y + _ddy * 35.0

    # --- Low brick wall, north verge: centre along-80/off+7, 18 m in
    # three 6 m contour segments (own sampler z each), h1.0 base + cap;
    # pillars (h1.3) + caps at both ends and both joints. Blank white
    # signpost board at the west end. ---
    _wall_parts = _sign_parts = 0
    _n0 = _lm_n[0]
    for _ws in (-86.0, -80.0, -74.0):
        _wx3, _wy3 = _on_lee(_ws, 7.0)
        _wgz = sampler.sample(_wx3, _wy3) - 0.05
        _lm_box(_wx3, _wy3, _wgz, 6.1, 0.35, 1.0, _head, M_LM_BRICK, "brick_red", "trim_arch")
        _lm_box(_wx3, _wy3, _wgz + 1.0, 6.16, 0.49, 0.12, _head, M_LM_CAP)
    for _ws in (-89.0, -83.0, -77.0, -71.0):
        _px3, _py3 = _on_lee(_ws, 7.0)
        _pgz = sampler.sample(_px3, _py3) - 0.05
        _lm_box(_px3, _py3, _pgz, 0.5, 0.5, 1.3, _head, M_LM_BRICK, "brick_red", "trim_arch")
        _lm_box(_px3, _py3, _pgz + 1.3, 0.66, 0.66, 0.12, _head, M_LM_CAP)
    _wall_parts = _lm_n[0] - _n0
    _sgx, _sgy = _on_lee(-91.0, 7.0)
    _sgz = sampler.sample(_sgx, _sgy) - 0.05
    _n0 = _lm_n[0]
    _lm_box(_sgx, _sgy, _sgz, 0.07, 0.07, 1.6, 0.0, M_LM_DARK)
    _lm_box(_sgx, _sgy, _sgz + 1.25, 0.04, 0.5, 0.35, _head, M_LM_BOARD)
    _sign_parts = _lm_n[0] - _n0

    # --- Mailbox at the E apron edge (yaw90): along+25/off+6 (north
    # verge). Apron slab itself is the Roads stage's. ---
    _mbx, _mby = _on_lee(25.0, 6.0)
    _mgz = sampler.sample(_mbx, _mby) - 0.05
    _n0 = _lm_n[0]
    _lm_box(_mbx, _mby, _mgz, 0.09, 0.09, 1.05, 0.0, M_LM_DARK)
    _lm_box(_mbx, _mby, _mgz + 1.0, 0.30, 0.62, 0.30, _head, M_LM_DARK)
    _lm_box(_mbx + _N[0] * 0.20, _mby + _N[1] * 0.20, _mgz + 1.12, 0.05, 0.20, 0.18, _head, M_LM_FLAG)
    _mail_parts = _lm_n[0] - _n0

    # --- Foreground pole + grey cabinet (yaw270 left): pano + 22 m at
    # bearing 238deg (AF-049: was 11 m, cropped pole + box huge at yaw270),
    # snapped to >=7 m S off centreline if on the road. No pole exists near
    # seg25 in code, so pole + cabinet both built here. Crossarms perp to Lee. ---
    _pbrg = math.radians(238.0)
    _pox = _pano[0] + 22.0 * math.sin(_pbrg)
    _poy = _pano[1] + 22.0 * math.cos(_pbrg)
    _pc = _closest_on_way(_lee, _pox, _poy)
    if _pc is not None and _pc[0] < 7.0:
        _pox, _poy = _pc[1] - _N[0] * 8.0, _pc[2] - _N[1] * 8.0
    _pole_x, _pole_y = _pox, _poy
    _ogz = sampler.sample(_pox, _poy) - 0.2
    _n0 = _lm_n[0]
    _lm_box(_pox, _poy, _ogz, 0.32, 0.32, 9.5, _head, M_LM_WOOD, "wood_deck", "trim_arch")
    _lm_box(_pox, _poy, _ogz + 8.9, 0.13, 2.4, 0.15, _head, M_LM_WOOD, "wood_deck", "trim_arch")
    _lm_box(_pox, _poy, _ogz + 8.1, 0.12, 1.6, 0.13, _head, M_LM_WOOD, "wood_deck", "trim_arch")
    _pole_parts = _lm_n[0] - _n0
    _cbx, _cby = _pox + _N[0] * 1.1, _poy + _N[1] * 1.1
    _cgz = sampler.sample(_cbx, _cby) - 0.05
    _lm_box(_cbx, _cby, _cgz, 0.4, 0.6, 1.0, _head, M_LM_GREY)
    _box_parts = 1

    if detail.verts:
        mesh_buffer_to_object("LeeMidProps_Details", detail, materials, col)
    return {"leemid_props_parts": _lm_n[0],
            "leemid_house_panels": _house_parts, "leemid_porch_parts": _porch_parts,
            "leemid_ivy_parts": _ivy_parts,
            "leemid_drive_segments": _drive_parts,
            "leemid_drive_mouth_x": round(_m0x, 1), "leemid_drive_mouth_y": round(_m0y, 1),
            "leemid_drive_end_x": round(_dex, 1), "leemid_drive_end_y": round(_dey, 1),
            "leemid_wall_parts": _wall_parts, "leemid_signpost_parts": _sign_parts,
            "leemid_mailbox_parts": _mail_parts,
            "leemid_mailbox_x": round(_mbx, 1), "leemid_mailbox_y": round(_mby, 1),
            "leemid_pole_parts": _pole_parts, "leemid_greybox_parts": _box_parts,
            "leemid_pole_x": round(_pole_x, 1), "leemid_pole_y": round(_pole_y, 1),
            "leemid_house_osm_id": 647451647, "leemid_road_osm_id": 7785033}


# --- Mid-Lee St roads stage (Lee Rose->Bank, pano 1603,-2087; phase 1) ---
def build_stage_leemid_roads(project_root: Path) -> dict[str, int]:
    """Mid-Lee St markings + north driveway apron near pano legacy
    (1603,-2087), SV DaiPEHECTGgS1SXJSwqwxA (audit_renders/sv_leemid_yaw*;
    0=N, 90=E, 180=S, 270=W). Roads/markings only — no buildings, props or
    vegetation (other stages own those). Wire in run_all BEFORE
    build_stage_collision_meshes (Phase 2; not yet called from
    build_in_blender.py).

    SV audit: no sidewalks/curbs anywhere, grass verges; yaw270 westbound
    faint worn double-yellow pair + white edge lines; yaw90 eastbound road
    ahead with a wide paved driveway apron on the LEFT (north) ~20 m ahead;
    yaw0 north grass verge/trees, yaw180 south house behind trees.

    Stage-1 dispatch (geo.split_lee_mid_rural, python-measured vs
    rogersville_osm.json): Lee way 7785033 (residential, 83 pts) was one
    FOCUS_RECT clip piece classed tier1 by the any-point downtown-zone rule,
    so it got the tier1 sidewalk branch whole. It now splits at the Rose St
    junction vertex idx14 (738.6,-1660.4) and Bank St idx51
    (2518.9,-2559.8): west of Rose tier1 sidewalk, Rose->Bank (2009.5 m)
    rural branch (width 6.2, asphalt_plain shoulder, ditch; centre tile
    asphalt_plain — only Turner Lindsey gets the double-yellow tile, so the
    worn centreline genuinely missing), Bank eastward tier1 sidewalk
    (downtown core). East tails 7785030/7778795 sit outside FOCUS_RECT
    (x>3900) and get no stage-1 ribbon — unchanged.

    Markings added here as BVH-following paint boxes (NECorr/SWWest
    _paint_z pattern: bottom = ribbon hit + 0.015, fallback sampler+0.42):
    faded double-yellow pair at centreline +/-0.18 (worn mat
    (0.55,0.45,0.15)) and white edge lines at +/-2.95, both over the
    Rose->Bank arc from 6 m past the Rose junction (junction mouth kept
    bare). OVERLAP NOTE: build_stage_roseadams_roads paints white edges at
    +/-2.6 for 150 m east of Rose; this stage's +/-2.95 lines supersede
    that strip — render slot should retire/retune it.

    Apron derivation (python): no OSM service/track way within 80 m of the
    pano. Nearest north-side building footprint edge is 647451493
    (centroid (1644,-2053)): edge 34.2 m from the Lee centreline, nearest
    edge point at chainage s=1788 (ds +21 m east of the pano projection
    s=1767 on seg25; anchor (1623.1,-2092.2), tangent (0.94,-0.34), north
    perp (0.34,0.94)) — matches the SV yaw90 apron mouth ~20 m ahead left.
    Strip: 18 m from perp offset 2.8 (just inside the rural paved edge),
    6.0 m wide, 4x4.5 m boxes at sampler+0.10 (RoseAdams drive pattern),
    paved/gravel solid material. Next north building 647451604 edge is
    52.5 m out (ds +8) — not the apron source.

    Idempotent: LeeMidRoads_* objects are removed and rebuilt each run.
    """
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("LeeMidRoads_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    detail = MeshBuffer()

    def _box_rot2(cx, cy, cz, sx, sy, sz, rot_z, atlas, tile, mat_idx):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, sz, atlas, tile, mat_idx)
        _append_transformed(detail, tmp, (cx, cy, cz), rot_z)

    # BVH ribbon-follow (NECorr pattern): bottom = hit + 0.015 per box.
    _ribbon_bvhs = []
    try:
        from mathutils import Vector as _Vec
        from mathutils.bvhtree import BVHTree as _BVH
        _dg = bpy.context.evaluated_depsgraph_get()
        for _rn in ("Roads_Tier1_Core", "Roads_Tier2_Batch_0",
                    "Roads_Tier2_Batch_1", "Roads_Tier2_Batch_2",
                    "Roads_Tier2_Batch_3"):
            _ro = bpy.data.objects.get(_rn)
            if _ro is None or _ro.type != "MESH":
                continue
            try:
                _rb = _BVH.FromObject(_ro, _dg)
            except Exception:
                _rb = _BVH.FromMesh(_ro.evaluated_get(_dg).to_mesh())
            _ribbon_bvhs.append((_ro, _rb))
    except Exception:
        _ribbon_bvhs = []

    def _paint_z(px, py):
        if _ribbon_bvhs:
            _ztop = sampler.sample(px, py) + 15.0
            _best = None
            for _ro, _rb in _ribbon_bvhs:
                _inv = _ro.matrix_world.inverted()
                _loc, _n, _i, _d = _rb.ray_cast(
                    _inv @ _Vec((px, py, _ztop)),
                    (_inv.to_3x3() @ _Vec((0.0, 0.0, -1.0))).normalized(), 60.0)
                if _loc is not None:
                    _wz = (_ro.matrix_world @ _loc).z
                    if _best is None or _wz > _best:
                        _best = _wz
            if _best is not None:
                return _best + 0.015
        return sampler.sample(px, py) + 0.42

    M_YELLOW = len(materials)
    materials.append(_make_solid_material(
        "Mat_LeeMid_LineYellow", (0.55, 0.45, 0.15, 1.0), 0.75))
    M_WHITE = len(materials)
    materials.append(_make_solid_material(
        "Mat_LeeMid_LineWhite", (0.90, 0.90, 0.88, 1.0), 0.55))
    M_APRON = len(materials)
    materials.append(_make_solid_material(
        "Mat_LeeMid_Apron", (0.60, 0.58, 0.52, 1.0), 0.95))

    def _cumlen(points):
        cum = [0.0]
        for a, b in zip(points, points[1:]):
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        return cum

    def _point_at(points, cum, s):
        if s <= 0:
            return points[0]
        if s >= cum[-1]:
            return points[-1]
        for i, (a, b) in enumerate(zip(points, points[1:])):
            if cum[i] <= s <= cum[i + 1]:
                seg_len = cum[i + 1] - cum[i]
                t = (s - cum[i]) / seg_len if seg_len > 1e-9 else 0.0
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        return points[-1]

    _counts = {"yellow": 0, "white": 0, "apron": 0}
    anchor = (0.0, 0.0)

    def _strip_run(points, s0, s1, offsets, width, mat_idx, key):
        if len(points) < 2:
            return
        cum = _cumlen(points)
        s1 = min(s1, cum[-1])
        if s1 <= s0:
            return
        stations = [s0]
        x = s0 + 10.0
        while x < s1 - 1e-9:
            stations.append(x)
            x += 10.0
        stations.append(s1)
        pts = [_point_at(points, cum, st) for st in stations]
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            seg = math.hypot(dx, dy)
            if seg < 1e-6:
                continue
            ang = math.atan2(dy, dx)
            px, py = -dy / seg, dx / seg
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            for off in offsets:
                cx, cy = mx + px * off, my + py * off
                _box_rot2(cx, cy, _paint_z(cx, cy), seg + 0.25,
                          width, 0.05, ang, "trim_roads", "asphalt_plain", mat_idx)
                _counts[key] += 1

    lee_recs = [r for r in osm["roads"] if int(r.get("id", -1)) == 7785033]
    if lee_recs:
        lee_line = [latlon_to_meters(c[0], c[1], lat0, lon0)
                    for c in lee_recs[0]["coords"]]
        rose_i = min(range(len(lee_line)), key=lambda i: math.hypot(
            lee_line[i][0] - 738.6, lee_line[i][1] + 1660.4))
        bank_i = min(range(len(lee_line)), key=lambda i: math.hypot(
            lee_line[i][0] - 2518.9, lee_line[i][1] + 2559.8))
        mid_line = lee_line[rose_i:bank_i + 1]
        mid_len = _cumlen(mid_line)[-1]
        # Faded double-yellow pair + white edge lines, 6 m past Rose to Bank.
        _strip_run(mid_line, 6.0, mid_len, (-0.18, 0.18), 0.18, M_YELLOW, "yellow")
        _strip_run(mid_line, 6.0, mid_len, (-2.95, 2.95), 0.15, M_WHITE, "white")

        # Wide north driveway apron (yaw90 left): anchor at chainage s=1788
        # of the full Lee way (building 647451493 edge projection; see
        # docstring). North perp = left of the ESE heading (py > 0).
        cum = _cumlen(lee_line)
        anchor = _point_at(lee_line, cum, 1788.0)
        pa = _point_at(lee_line, cum, 1783.0)
        pb = _point_at(lee_line, cum, 1793.0)
        tx, ty = pb[0] - pa[0], pb[1] - pa[1]
        tl = math.hypot(tx, ty) or 1.0
        px, py = -ty / tl, tx / tl
        if py < 0:
            px, py = -px, -py
        for k in range(4):
            off = 2.8 + (k + 0.5) * 4.5
            cx, cy = anchor[0] + px * off, anchor[1] + py * off
            _box_rot2(cx, cy, sampler.sample(cx, cy) + 0.10, 4.5 + 0.2, 6.0,
                      0.12, math.atan2(py, px),
                      "trim_roads", "asphalt_plain", M_APRON)
            _counts["apron"] += 1

    if detail.verts:
        mesh_buffer_to_object("LeeMidRoads_Details", detail, materials, col)
    return {"leemid_yellow_segments": _counts["yellow"],
            "leemid_white_segments": _counts["white"],
            "leemid_apron_segments": _counts["apron"],
            "leemid_apron_anchor_x": round(anchor[0], 1),
            "leemid_apron_anchor_y": round(anchor[1], 1)}


# --- LeeMid vegetation (Lee St pano (1603,-2087)) ---
def build_stage_leemid_terrain(project_root: Path) -> dict[str, int]:
    """LeeMid terrain/vegetation (SV pano (1603,-2087) on Lee St
    7785033; audit_renders/sv_leemid_yaw*): yaw0 north woods wall +
    pink crepe-myrtle at the right (NE) edge, yaw180 south ivy/grass
    slope with mature shade trees in front of the house and a
    rough-grass field, yaw270 tall pine centre-west. Vegetation only
    — house/drive/wall/sign are the buildings agent's lane.

    Python-simulated 2026-12-11 (OSM Lee 7785033 longest FOCUS-clipped
    piece via latlon_to_meters, arc-length stations; north = perp
    (-dy,dx) since the road runs ESE there, so +perp is the NE side;
    accepted lists coded literally, counts are post-filter accepts):
    - North wall (r20 densified 2026-12-11, code-only; SV yaw0 is a
      continuous dense wall 15-25 m back, no buildings visible):
      front row 139 accepted / 170 attempts at constant 6 m spacing,
      NE offsets cycling 18/22/26/20/24/16/21/25 m (fallbacks
      26/16/21/18), scale cycling 3.4-4.2, species 5-cycle as before
      (pine_2 28/139 = 20.1% originally, 15/139 after the r21 east
      swap in the infill bullet below); primary rejects 20 building
      + 11 pairwise. Back row (_NORTH2) 76 accepted / 113 attempts at
      9 m spacing, offsets cycling within 36-40 m (inside the
      30-40 m spec band, house side so the >11 m building guard
      rejects 33 geographic stations + 4 pairwise), scale 3.6-4.4,
      species 8-cycle with pine_2 9/76 = 11.8% (all pine scale
      >=3.6 by construction), same 0.83 rad/attempt rotation.
      Base bush row (_BUSHROW) 95 accepted / 204 attempts at 5 m
      spacing, offsets cycling 13/15/14/16 m (fallbacks
      16/13/15/14), bush_2 scale cycling 2.0-2.6, hiding trunks;
      94 pairwise rejects are odd stations vs the previous bush
      (>=9 m bush-bush) and 15 building. The brief's ~55/~40
      row2/bush estimates are unreachable at the specified
      9 m/5 m spacings over 1015 m (113/204 attempts); the honest
      sim counts are coded.
    - East infill (r21, code-only; SV yaw0 right side houses exposed
      through front-row gaps/rejects): _NORTH_INFILL 23 accepted / 83
      candidates at 7 m stations, centreline x 1650-2150, NE offsets
      cycling 13/14/15 m (road-side of the 16-26 m front row, hence
      further from the north-side houses), scale cycling
      3.2/3.4/3.6/3.8/4.0, species cycle gothic_oak/common_2/common_3
      (no pine_2), 0.83 rad/attempt rotation; pairwise >=5 m vs
      front-row accepts + earlier infill (47 pairwise rejects in
      dense stretches, 11 building, 2 road). Front-row pine_2 with
      centreline x>1650 (13 trees, centre x 1657.9-2099.2) swapped to
      common_2 at same coords/scale; row2 pines kept (>=3.6 scale).
    - East verge (r22, code-only; Lee0 FAIL east/right white houses
      through front-row gaps): _VERGE 87 accepted / 99 attempts
      (+18 gap-zone stations skipped to the gap pass) at 6 m arc
      stations, centreline x 1600-2200 outside x 1700-1800, NE
      offsets cycling 8.5/10/11/9/10.5/9.5 m, scale cycling
      3.4/3.7/4.0/4.2/3.6/3.9, species gothic_oak/common_2/common_3
      cycle (32/26/29, no pine), 0.83 rad/attempt rotation; each
      station searched ds 0,-0.5,+0.5,...,-3,+3 m along-road for
      >11 m building clearance first (16 accepted nudged, 1 tree
      accepted only at >=10 m after every >11 m nudge failed, the
      rest >11 m; 12 rejects failed every nudge: 8 pairwise,
      4 road). _VERGE_GAP 17 accepted / 22 attempts at 5 m stations
      centreline x 1700-1800 (same cycles restarted; 15 nudged,
      all >11 m building; 5 rejects: 3 pairwise, 2 building <10 m
      at every nudge); gap trees x1727.5-1774.3 cover the stubborn
      x1731-1770 front gap. Sightline proxy (segment pano
      (1603,-2087) to north-house centroids x1650-2200 at signed
      centreline offset 0-200 m, n=48): passes within scale*2.2 m
      of a verge/front (north+infill+verge+gap) tree for 48/48
      (32/32 at offset <=150 m) — the same proxy also passes 48/48
      front-only, so it does not prove the render fix.
    - South mature: 13 accepted. Candidates at 14/16/18/15/17 m arc
      steps, SW offsets cycling 16/22/28/19/25/14/21/27 m (fallbacks
      18/26/14/22), scale cycling 3.0-3.6, broadleaf cycle
      (gothic_oak, common_2, common_3); offline greedy pairwise
      >=40 m among south trees (table min 45.0 m) keeps the field
      open, and centreline x>1850 is skipped as the east-segment
      field gap (last south tree candidate x1818.9). Offline
      rejects: pair 17, building 7, road 1 of 38 non-gap attempts.
    - Pines: 2 pine_2 scale 3.6 at (1329.5,-1942.8),
      (1356.1,-1952.2) — NE offsets 20/24 m from the centreline
      near (1350,-1980); the literal task point is only 3.5 m from
      the centreline, so the offset picks are 29-42 m from it.
    - Myrtle: 1 bush_2 scale 2.2 at (1623.5,-2066.5): bearing 45 deg
      from the pano (yaw0 right edge / yaw90 left edge), 29 m from
      the pano, 24.3 m from the Lee centreline, sampler -18.43. The
      task point (1630,-2045) is bearing 32.7 deg, 50 m from the
      pano, 46.7 m from the centreline and 6.2 m from a building
      edge (fails >11 m), hence the refined pick. Method: mesh-copy
      material swap (dup.data = dup.data.copy(), so the linked
      prototype stays green) — polygons whose material name hints
      foliage (green/leaf/foliage/canopy) are reassigned to a new
      Mat_LeeMyrtlePink (0.55,0.25,0.35); if no slot matches, all
      polygons become pink.
    Guards (python check + runtime mirror, placement order myrtle,
    pines, north, infill, verge, gap, north2, bush, south = sim
    order; sim guard-checks the literal rounded table coords):
    sampler >=-22.0 (accepted minima front -21.48, infill -21.06,
    verge -21.36, gap -20.72, row2 -21.30, bush -21.46,
    south -21.75), >8 m from every clipped road centreline (mins
    front 15.94, infill 9.49, verge 8.06, gap 8.49, row2 30.49,
    bush 12.94, south 14.0, specimens 20.0), >11 m from every
    building polygon edge (mins front 11.13, infill 12.80, verge
    10.77, gap 11.06, row2 11.03, bush 11.14, south 12.32,
    specimens 13.2; verge-only relaxation to >=10 m for the one
    >=10-only tree above — sim measured it vs ALL buildings,
    runtime prefilter min also 10.77; runtime segs prefiltered to
    buildings whose bbox meets the corridor rect expanded 20 m,
    which covers any building within 11 m of a candidate), >=9 m
    pairwise global for trees (min 9.0) except infill/verge/gap
    >=5 m (mins infill 5.06, verge 5.10, gap 5.06 at placement);
    the bush row keeps >=9 m among bushes only (trees exempt by
    design — bushes sit at trunk bases).
    Prototype linked-duplicates mirror _ut_tree/_sw_tree (proto mesh
    check, hidden-template flags restored, sink 0.1 vs sampler; the
    myrtle is the one mesh-copy exception above). Idempotent via
    LeeTerr_*.
    - R22 forest blocks (code-only; python-simulated 2026-12-12,
      Random(20261225)): band scatter both sides (centreline
      x1150-2250, offsets 10-60 m): 402 accepted / 340 rejected
      of 742 (north 216, south 186; pine_2 98/402), literal scale
      2.8-4.6 -> effective 1.4-2.3 -- replaces the _NORTH/
      _NORTH2/_NORTH_INFILL/_VERGE/_VERGE_GAP/_SOUTH station
      tables (their counters stay 0). Bush clusters: 45 clusters,
      130 bushes (55 south-centred; replaces _BUSHROW + the R21
      south station bush row). Myrtle 1 + pines 2 first, shade
      cluster after the band: 3/5. Stage total (sim): 538
      accepted, pano min 17.1 m. Litter ribbons brown
      Mat_Lot_Dirt (z unchanged sampler+0.22; Lee ground is well
      above the water plane, so no apron floor needed).
    - R23 canopy closure (code-only; python-simulated 2026-12-12,
      Random(20261225), guards mirrored): band near (10-35 m)
      attempts x1.8, literal scale 3.0-4.6 (effective 1.5-2.3);
      far attempts unchanged, literal 4.2-6.2 (effective
      2.1-3.1): 499 accepted / 1039 attempts (was 402/742; near
      <35 m 317, was 225). Bush clusters 2-4 at scale 0.9-1.4,
      _lm_bush_ok pano keep-out 18 m: 45 clusters, 108 accepted
      (was 130). Yard concealment (north-side houses within
      155 m of pano (1603,-2087), centroid 20-80 m from Lee):
      6 accepted / 12 candidates (houses 647451492/-493/-604/
      -617 by footprint proximity; see yard loop below).
    NOTE: not yet wired into scripts/build_in_blender.py run_all
    (boss wires it before build_stage_collision_meshes); no Blender
    run was made for this code-only slice.
    - R24 understory/carpet (code-only, python-simmed): bush clusters ->
      gothic_oak/common_2 small trees scale effective 0.8-1.3 (literal
      1.6-2.6 x0.50), 2-5 per cluster, pano keep-out 18 m, 45 clusters
      kept; litter ribbon widened 4.4-7.2 -> 4.4-11.2 m at sampler+0.03.
    - R33 placement/density (critic R32: spaced parkland blobs, no
      understory, no canopy closure; code-only, python-simmed
      2026-12-13, Random(20261225) band stream + fresh
      Random(20261236/20261237) edge loops, guards mirrored):
      band near (10-35 m) + mid (20-35 m) attempts x3 vs R23/R28
      (mult 1.8 -> 5.4), near/mid pair >=7 -> >=4 m (pair was the
      dominant near reject, 1429/~2300 at pair 7): sim 2676 attempts
      / 1146 accepted (near+mid 997 over 63,150 m2 = ~1/63 m2, was
      344 = 1/184 at current code). Edge understory: R24 small
      trees (literal scale 1.6-2.6) at jittered 4-6 m stations,
      offsets 7.5-11 m both edges (centreline x1150-2250), pano
      keep-out 18 m via _lm_bush_ok, pair >=2.5 m among bushes.
      Canopy overhang: broadleaf literal scale 5.2-6.4 (effective
      2.6-3.2 after x0.50) at offsets 8-12 m both sides every 12 m,
      pair >=5 m, _lm_ok guards (pano 12 m, building >11 m) apply.
      Roadside pine swap: pine_2/dark_cypress at offset <35 m ->
      gothic_oak at the species point in the band loop and in
      _place (the 2 literal specimen pines at 20-24 m likewise);
      band pines kept only >=35 m deep. Sim counts (final order
      band -> overhang -> clusters -> understory): overhang 81
      accepted, edge understory 399, pine swaps 234 accepted
      (band 232 + specimen pair 2), zero accepted pines <35 m.
    - R34 brush wall (critic R33 #1/#2 ground-line closure;
      code-only, python-simmed 2026-12-13, Random(20261240)):
      brush_wall segments (6 m along X) ~4.5 m stepped (+/-1.2
      jitter, offsets 6.5-9.5 m, heading +/-8 deg, literal scale
      1.8-2.8 = effective 0.9-1.4 after _lm_tree x0.50) on both
      Lee edges (x1150-2250 arc), placed last, no pair guard.
      Sim: 528/556 (pano 11, road 13, building 4); 528 total.
    """
    cols = ensure_collections()
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col = cols["02_Skate_Core_Landmarks"]
    for obj in list(bpy.data.objects):
        if obj.name.startswith("LeeTerr_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    # R21 leaf-litter shoulder ribbons (Jimmy leaf-ribbon pattern).
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    M_LEAF_LM = len(materials)
    # R25 #2: dedicated flat solid brown (see JimmyTerr note).
    materials.append(_make_solid_material(
        "Mat_LitterBrown", (0.10, 0.07, 0.04, 1.0), 1.0, specular=0.0))  # R22: brown litter
    _lm_detail = MeshBuffer()

    # Every clipped road segment, for the >8 m centreline guard.
    _road_segs = []
    for r in osm["roads"]:
        _pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        for _cp in clip_polyline_to_rect(_pts, *FOCUS_RECT):
            _road_segs.extend(zip(_cp, _cp[1:]))

    # Building polygon edges near the corridor, for the >11 m guard.
    _bldg_segs = []
    for b in osm.get("buildings", []):
        _bp = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b.get("coords", [])]
        if len(_bp) >= 2 and _bp[0] == _bp[-1]:
            _bp = _bp[:-1]
        if len(_bp) < 3:
            continue
        if not (min(p[0] for p in _bp) <= 2320.0 and max(p[0] for p in _bp) >= 1130.0
                and min(p[1] for p in _bp) <= -1780.0 and max(p[1] for p in _bp) >= -2420.0):
            continue
        _bldg_segs.extend(zip(_bp, _bp[1:] + _bp[:1]))

    def _seg_dist(px, py, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / l2))
        return math.hypot(px - (a[0] + dx * t), py - (a[1] + dy * t))

    def _road_dist(x, y):
        return min((_seg_dist(x, y, a, b) for a, b in _road_segs), default=1e9)

    def _bldg_dist(x, y):
        return min((_seg_dist(x, y, a, b) for a, b in _bldg_segs), default=1e9)

    _lm_accepted: list[tuple[float, float]] = []
    _lm_trees = [0]
    _pine_swaps_lm = 0  # R33 #4 (init before the _PINES _place call)

    def _lm_ok(tx, ty, min_pair=9.0):
        if _near_pano(tx, ty):  # R22 global pano keep-out (12 m)
            return False
        if sampler.sample(tx, ty) < -22.0:
            return False
        if _road_dist(tx, ty) <= 8.0:
            return False
        if _road_edge_dist(osm, tx, ty) < 8.0:  # slice-7: >=8m from carriageway edge
            return False
        if _bldg_dist(tx, ty) <= 11.0:
            return False
        return all(math.hypot(tx - ax, ty - ay) >= min_pair
                   for ax, ay in _lm_accepted)

    _bush_accepted: list[tuple[float, float]] = []

    def _lm_bush_ok(tx, ty):
        # Bush clusters sit at trunk bases by design: trees are exempt
        # from its pairwise guard; bushes keep >=2.5 m among themselves
        # (R22: was >=9 m station row). R23: pano keep-out 18 m for
        # bushes (trees keep 12 m via _lm_ok).
        if _near_pano(tx, ty, 18.0):
            return False
        if sampler.sample(tx, ty) < -22.0:
            return False
        if _road_dist(tx, ty) <= 8.0:
            return False
        if _road_edge_dist(osm, tx, ty) < 8.0:  # slice-7: >=8m from carriageway edge
            return False
        if _bldg_dist(tx, ty) <= 11.0:
            return False
        return all(math.hypot(tx - ax, ty - ay) >= 2.5
                   for ax, ay in _bush_accepted)

    def _lm_tree(proto_name, tx, ty, rot_z, tscale, label):
        # Linked-duplicate placement mirroring _ut_tree guards.
        if proto_name in ("pine_2", "dark_cypress") and _near_pano(tx, ty, 60.0):
            proto_name = "gothic_oak"  # R28/R30 #1: tiered pine crops pano foregrounds (25 -> 60 m)
        proto = bpy.data.objects.get(proto_name)
        if proto is None or proto.type != "MESH":
            return False
        dup = proto.copy()
        dup.name = f"LeeTerr_{label}"
        col.objects.link(dup)
        dup.hide_render = False
        dup.hide_viewport = False
        dup.location = (tx, ty, sampler.sample(tx, ty) - 0.1)
        dup.rotation_euler = (0.0, 0.0, rot_z)
        # R21 scale-down: trees x0.50 (literal tables: north 3.4-4.2 ->
        # 1.70-2.10, north2 3.6-4.4 -> 1.80-2.20, infill 3.2-4.0 -> 1.60-2.00,
        # verge 3.4-4.2 -> 1.70-2.10, south 3.0-3.6 -> 1.50-1.80, pines 3.6 ->
        # 1.80); bush_2 rows keep scale.
        _lmk = 1.0 if "bush" in proto_name else 0.50
        dup.scale = (tscale[0] * _lmk, tscale[1] * _lmk, tscale[2] * _lmk)
        _lm_accepted.append((tx, ty))
        _lm_trees[0] += 1
        return True

    def _place(table, prefix):
        nonlocal _pine_swaps_lm
        placed = 0
        for i, (sp, tx, ty, rot, sc) in enumerate(table):
            # R33 #4: no roadside pines <35 m (covers the _PINES
            # specimen pair at 20-24 m offsets).
            _lm_swapped = (sp in ("pine_2", "dark_cypress")
                           and _road_dist(tx, ty) < 35.0)
            if _lm_swapped:
                sp = "gothic_oak"
            if _lm_ok(tx, ty) and _lm_tree(
                    sp, tx, ty, rot, (sc, sc, sc * 1.08),
                    f"{prefix}_{i:03d}"):
                if _lm_swapped:
                    _pine_swaps_lm += 1
                placed += 1
        return placed

    # R22: _NORTH/_NORTH_INFILL/_VERGE/_VERGE_GAP/_NORTH2/
    # _BUSHROW/_SOUTH literal station tables deleted --
    # replaced by the forest-block scatter below.
    _PINES = (
        ("pine_2",1329.5,-1942.8,0.0,3.6), ("pine_2",1356.1,-1952.2,1.7,3.6),
    )

    # Crepe-myrtle specimen first (sim order). R30 #2: bush_2 pink mesh-copy
    # (read as a faceted boulder at leemid_yaw0, absent at yaw90) -> real
    # tree form via _add_crepe_tree at bearing 40deg / 20 m from the pano
    # (0.94,0.34)*20 offset: in-frame yaw0-right AND yaw90-left partially.
    # Guards python-checked vs OSM: Lee centreline 16.8 m (>8), nearest
    # building edge 22.4 m (647451493, >11), pano 20.0 m (>12).
    _myrtle_n = 0
    _mx = 1603.0 + 20.0 * math.sin(math.radians(40.0))
    _my = -2087.0 + 20.0 * math.cos(math.radians(40.0))
    if _lm_ok(_mx, _my):
        _add_crepe_tree(
            "LeeTerr_Crepe", _mx, _my, sampler.sample(_mx, _my), col,
            _make_solid_material("Mat_LeeMyrtleTrunk", (0.30, 0.21, 0.13, 1.0), 0.9),
            _make_solid_material("Mat_LeeMyrtleGreen", (0.10, 0.22, 0.09, 1.0), 0.95),
            _make_solid_material("Mat_LeeMyrtlePink", (0.55, 0.10, 0.24, 1.0), 0.95),
            face_dir=(-0.64, -0.76))  # toward the leemid pano (1603,-2087)
        _lm_accepted.append((_mx, _my))
        _lm_trees[0] += 1
        _myrtle_n = 1

    _pine_n = _place(_PINES, "Pine")
    # R22 forest blocks (critic R22: literal station tables read as
    # spaced giant trunks + dome rows): seeded uniform scatter both
    # sides of Lee, centreline x1150-2250, offsets 10-60 m, ~1 tree
    # per 170 m2 of band, species incl pine_2, literal scale 2.8-4.6
    # (x0.50 for trees in _lm_tree -> effective 1.4-2.3). Guards
    # _lm_ok (sampler >=-22, road >8 m, building >11 m, pair >=7 m,
    # pano keep-out 12 m around (1603,-2087) included).
    _north_n = _infill_n = _verge_n = _gap_n = _north2_n = _south_n = 0
    _bush_n = 0
    _sbush_n = 0
    _block_acc = 0
    _block_rej = 0
    _band_clusters = 0
    _edge_under_lm = _edge_under_rej_lm = 0  # R33 #2 edge understory
    _over_lm = _over_rej_lm = 0  # R33 #3 canopy overhang
    _rng_lm = __import__("random").Random(20261225)
    _rng_lm_us = __import__("random").Random(20261236)  # R33 #2
    _rng_lm_over = __import__("random").Random(20261237)  # R33 #3
    _LM_SPECIES = ("gothic_oak", "common_2", "common_3", "pine_2",
                   "common_2", "common_3", "gothic_oak", "pine_2")
    _lee_b = []
    for _r in osm["roads"]:
        if int(_r.get("id", -1)) == 7785033:
            _pts_b = [latlon_to_meters(c[0], c[1], lat0, lon0)
                      for c in _r["coords"]]
            _pieces_b = clip_polyline_to_rect(_pts_b, *FOCUS_RECT)
            if _pieces_b:
                _lee_b = max(_pieces_b, key=lambda c: sum(
                    math.hypot(b[0] - a[0], b[1] - a[1])
                    for a, b in zip(c, c[1:])))
            break
    _band_pts_lm = []
    if len(_lee_b) >= 2:
        _cum_b = [0.0]
        for _a, _b in zip(_lee_b, _lee_b[1:]):
            _cum_b.append(_cum_b[-1] + math.hypot(_b[0] - _a[0], _b[1] - _a[1]))

        def _lee_at_b(_s):
            if _s <= 0 or len(_lee_b) < 2:
                return _lee_b[0][0], _lee_b[0][1], 1.0, 0.0
            _i = len(_lee_b) - 2
            if _s < _cum_b[-1]:
                _i = 0
                while _i < len(_lee_b) - 2 and _cum_b[_i + 1] < _s:
                    _i += 1
            _a, _b = _lee_b[_i], _lee_b[_i + 1]
            _seg = math.hypot(_b[0] - _a[0], _b[1] - _a[1])
            _t = (0.0 if _seg < 1e-9 else
                  max(0.0, min(1.0, (_s - _cum_b[_i]) / _seg)))
            _ln = _seg or 1.0
            return (_a[0] + (_b[0] - _a[0]) * _t, _a[1] + (_b[1] - _a[1]) * _t,
                    (_b[0] - _a[0]) / _ln, (_b[1] - _a[1]) / _ln)

        _s_lo_b = None
        _s_hi_b = None
        for _si in range(int(_cum_b[-1]) + 1):
            _bx = _lee_at_b(float(_si))[0]
            if _s_lo_b is None and _bx >= 1150.0:
                _s_lo_b = float(_si)
            if _bx <= 2250.0:
                _s_hi_b = float(_si)
        if _s_lo_b is not None and _s_hi_b is not None and _s_hi_b > _s_lo_b:
            # R23 canopy closure (critic R23: spaced trees, sky gaps,
            # exposed houses): near band (10-35 m) attempts x1.8;
            # far band (35-60 m) attempts unchanged, taller scale.
            # R28 #12: mid-band (20-35 m) gets +x0.5 attempts (x1.5 total
            # vs the near-band base) so fuller canopy conceals houses
            # from road views; 10-20 m and far bands unchanged.
            # R33 #1: near+mid attempts x3 vs R23/R28 (mult 1.8 -> 5.4;
            # sim density ~1/63 m2 near with the pair relax below).
            _near_b = int((_s_hi_b - _s_lo_b) * 50.0 / 170.0 * 5.4)
            _mid_b = int((_s_hi_b - _s_lo_b) * 15.0 / 170.0 * 5.4 * 0.5)
            _attempts_b = (_near_b + _mid_b
                           + int((_s_hi_b - _s_lo_b) * 50.0 / 170.0))
            for _bi in range(_attempts_b):
                _s = _rng_lm.uniform(_s_lo_b, _s_hi_b)
                _side = 1.0 if _rng_lm.random() < 0.5 else -1.0
                if _bi < _near_b:
                    _off = _rng_lm.uniform(10.0, 35.0)
                    _sc_lo, _sc_hi = 3.0, 4.6  # literal; x0.50 -> 1.5-2.3
                elif _bi < _near_b + _mid_b:
                    _off = _rng_lm.uniform(20.0, 35.0)
                    _sc_lo, _sc_hi = 3.0, 4.6  # literal; x0.50 -> 1.5-2.3
                else:
                    _off = _rng_lm.uniform(35.0, 60.0)
                    _sc_lo, _sc_hi = 4.2, 6.2  # literal; x0.50 -> 2.1-3.1
                _sp = _rng_lm.choice(_LM_SPECIES)
                # R33 #4: no roadside pines <35 m (species point;
                # far band offsets >=35 m keep pine_2).
                _pine_swapped = _off < 35.0 and _sp in ("pine_2", "dark_cypress")
                if _pine_swapped:
                    _sp = "gothic_oak"
                _sc = _rng_lm.uniform(_sc_lo, _sc_hi)
                _rot = _rng_lm.uniform(0.0, 6.2832)
                _x, _y, _dx, _dy = _lee_at_b(_s)
                _px, _py = -_dy, _dx
                _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                # R33 #1: near/mid pair >=7 -> >=4 m (pair dominant).
                if _lm_ok(_tx, _ty, 4.0 if _bi < _near_b + _mid_b
                          else 7.0) and _lm_tree(
                        _sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                        f"LeeBlock_{_bi:04d}"):
                    if _pine_swapped:
                        _pine_swaps_lm += 1
                    _block_acc += 1
                    _band_pts_lm.append((_tx, _ty, _side))
                    if _side > 0:
                        _north_n += 1
                    else:
                        _south_n += 1
                else:
                    _block_rej += 1
            # R33 #3 canopy overhang (tunnel cue): large broadleaf
            # (literal 5.2-6.4 = effective 2.6-3.2) at offsets 8-12 m
            # both sides every 12 m along Lee mid, crowns overlapping
            # the road edges; _lm_ok guards apply (pair >=5 m).
            # Placed FIRST after the band (before clusters/understory):
            # sim showed the edge-understory line at the same offsets
            # otherwise starves it via the pair guard (1/210 accepted).
            _s_ov = _s_lo_b + 6.0
            while _s_ov <= _s_hi_b:
                for _side in (1.0, -1.0):
                    _off = _rng_lm_over.uniform(8.0, 12.0)
                    _sp = _rng_lm_over.choice(
                        ("gothic_oak", "common_2", "common_3"))
                    _sc = _rng_lm_over.uniform(5.2, 6.4)
                    _rot = _rng_lm_over.uniform(0.0, 6.2832)
                    _x, _y, _dx, _dy = _lee_at_b(_s_ov)
                    _px, _py = -_dy, _dx
                    _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                    if _lm_ok(_tx, _ty, 5.0) and _lm_tree(
                            _sp, _tx, _ty, _rot, (_sc, _sc, _sc * 1.08),
                            f"LeeOverhang_{_over_lm:04d}"):
                        _over_lm += 1
                    else:
                        _over_rej_lm += 1
                _s_ov += 12.0
            # Irregular understory clusters inside the block (R24: bush_1/
            # bush_2 domes -> gothic_oak/common_2 small trees, 2-5 per
            # cluster; literal scale 1.6-2.6 = effective 0.8-1.3 after
            # the x0.50 in _lm_tree). Replaces _BUSHROW + R21 south
            # station bush row. Pano keep-out 18 m via _lm_bush_ok.
            _ctry = 0
            while _band_clusters < 45 and _ctry < 250 and _band_pts_lm:
                _ctry += 1
                _cx, _cy, _cs = _rng_lm.choice(_band_pts_lm)
                _nb = _rng_lm.randint(2, 5)
                _placed_c = 0
                for _bj in range(_nb):
                    _ang = _rng_lm.uniform(0.0, 6.2832)
                    _rad = _rng_lm.uniform(2.5, 9.0)
                    _bsp = _rng_lm.choice(("gothic_oak", "common_2"))
                    _bsc = _rng_lm.uniform(1.6, 2.6)
                    _brot = _rng_lm.uniform(0.0, 6.2832)
                    _tx = _cx + math.cos(_ang) * _rad
                    _ty = _cy + math.sin(_ang) * _rad
                    if _lm_bush_ok(_tx, _ty) and _lm_tree(
                            _bsp, _tx, _ty, _brot, (_bsc, _bsc, _bsc * 1.08),
                            f"LeeBushCl_{_band_clusters:03d}_{_bj}"):
                        _bush_accepted.append((_tx, _ty))
                        _placed_c += 1
                        _bush_n += 1
                        if _cs < 0:
                            _sbush_n += 1
                if _placed_c:
                    _band_clusters += 1
            # R33 #2 edge understory (critic R32: no brush line at the
            # shoulder): R24 small trees at jittered 4-6 m stations,
            # offsets 7.5-11 m on BOTH Lee edges (x1150-2250 arc),
            # _lm_bush_ok guards (pano 18 m, road >8 m, building
            # >11 m, pair >=2.5 m among bushes).
            _s_us = _s_lo_b + _rng_lm_us.uniform(4.0, 6.0)
            while _s_us <= _s_hi_b:
                for _side in (1.0, -1.0):
                    _off = _rng_lm_us.uniform(7.5, 11.0)
                    _bsp = _rng_lm_us.choice(("gothic_oak", "common_2"))
                    _bsc = _rng_lm_us.uniform(1.6, 2.6)
                    _brot = _rng_lm_us.uniform(0.0, 6.2832)
                    _x, _y, _dx, _dy = _lee_at_b(_s_us)
                    _px, _py = -_dy, _dx
                    _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                    if _lm_bush_ok(_tx, _ty) and _lm_tree(
                            _bsp, _tx, _ty, _brot, (_bsc, _bsc, _bsc * 1.08),
                            f"LeeEdgeUnder_{_edge_under_lm:04d}"):
                        _bush_accepted.append((_tx, _ty))
                        _edge_under_lm += 1
                    else:
                        _edge_under_rej_lm += 1
                _s_us += _rng_lm_us.uniform(4.0, 6.0)
    # AF-048 shade cluster around brick house 647451647 (centre-front arc
    # between the pano and the house + flanks; SV yaw180 house glimpsed
    # through shade trees, render showed it bare centre-frame). Coords
    # python-verified vs ALL corridor buildings/roads: bldg 11.1-26.5 m
    # (>11 guard), road 10.9-23.6 m (>8), sampler -16.8..-18.5 (>= -22);
    # pairwise >=5 m (infill-style _lm_ok) vs band trees + each other
    # (>=8.5 m). Literal scale 3.6-4.0 (x0.50 in _lm_tree -> 1.8-2.0).
    # R22: now runs after the forest block, so band trees may block
    # some shade slots (sim: 3/5 accepted).
    _SHADE = (
        ("gothic_oak",1592.0,-2106.0,0.4,3.8), ("common_2",1618.0,-2104.0,1.3,3.6),
        ("common_3",1582.0,-2096.0,2.2,3.6), ("gothic_oak",1626.0,-2108.0,3.1,3.8),
        ("common_2",1632.0,-2114.0,4.0,4.0),
    )
    _shade_n = 0
    for _shi2, (_ssp, _stx2, _sty2, _srot2, _ssc2) in enumerate(_SHADE):
        if _lm_ok(_stx2, _sty2, 5.0) and _lm_tree(
                _ssp, _stx2, _sty2, _srot2, (_ssc2, _ssc2, _ssc2 * 1.08),
                f"Shade_{_shi2:03d}"):
            _shade_n += 1
    # AF-075: wall-hugging shade trees outside house 647451647's walls
    # (local N1/N2/E/W spots, python-verified vs footprint: >19 m from
    # the pano, ~17 m off the Lee centreline) so the house is
    # half-concealed by canopy from the pano. Bypasses _lm_ok's 11 m
    # building guard by design (canopy clears the walls); pano/sampler
    # guards kept.
    # R28 #12: leemid_yaw180 still showed the house bare centre-frame —
    # north pair scaled up to literal 5.6/5.4 (effective 2.8/2.7 after
    # the x0.50 in _lm_tree) and the former E spot moved NE to
    # (1630,-2104) at literal 5.2 (effective 2.6; python: bldg ~15 m,
    # pano 32 m, Lee 15 m). W spot unchanged.
    _SHADE2 = (
        ("gothic_oak", 1609.5, -2105.6, 0.9, 5.6), ("common_2", 1616.5, -2106.8, 2.0, 5.4),
        ("common_3", 1630.0, -2104.0, 1.1, 5.2), ("gothic_oak", 1594.1, -2118.4, 2.8, 3.8),
        # R30 #7: ONE big shade oak directly north of the house — 12 m from
        # the north (-x local) wall: centre (1607.8,-2120.7) + local
        # -(15.8/2+12) -> (1613.9,-2101.7), pano dist 18.3 m (>12), Lee
        # centreline 12.1 m (>8); literal 6.4 = effective 3.2 (x0.50).
        ("gothic_oak", 1613.9, -2101.7, 0.5, 6.4),
    )
    for _shi3, (_ssp2, _stx3, _sty3, _srot3, _ssc3) in enumerate(_SHADE2):
        if _near_pano(_stx3, _sty3) or sampler.sample(_stx3, _sty3) < -22.0:
            continue
        if _lm_tree(_ssp2, _stx3, _sty3, _srot3, (_ssc3, _ssc3, _ssc3 * 1.08),
                    f"ShadeWall_{_shi3:03d}"):
            _shade_n += 1

    # R23 yard concealment (critic R23 leemid yaw0-right/yaw90-left:
    # white houses exposed on lawn): north-side (+perp) houses within
    # 155 m of the pano (1603,-2087) with centroid 20-80 m from the
    # Lee centreline get 3 candidate trees on the centroid->nearest-
    # road-point line (fractions 0.40/0.58/0.76, between road and
    # house front), placed only where _lm_ok passes (road >8 m,
    # building >11 m, pair >=5 m, pano keep-out, sampler >=-22).
    # Sim houses: 647451492 (1627,-2017), 647451493 (1644,-2053),
    # 647451604 (1632,-2031), 647451617 (1755,-2096) -- identified by
    # footprint proximity to the pano, not render-verified.
    _yard_n = 0
    _yard_sp = ("gothic_oak", "common_2", "common_3")
    _yard_sc = (3.2, 3.5, 3.8)  # literal; x0.50 in _lm_tree -> 1.6-1.9
    if len(_lee_b) >= 2:
        for _b in osm.get("buildings", []):
            _bp = [latlon_to_meters(c[0], c[1], lat0, lon0)
                   for c in _b.get("coords", [])]
            if len(_bp) >= 2 and _bp[0] == _bp[-1]:
                _bp = _bp[:-1]
            if len(_bp) < 3:
                continue
            _cx = sum(p[0] for p in _bp) / len(_bp)
            _cy = sum(p[1] for p in _bp) / len(_bp)
            if math.hypot(_cx - 1603.0, _cy + 2087.0) > 155.0:
                continue
            _bd, _bqx, _bqy, _bdx, _bdy = 1e18, 0.0, 0.0, 1.0, 0.0
            for _a, _bb in zip(_lee_b, _lee_b[1:]):
                _dx, _dy = _bb[0] - _a[0], _bb[1] - _a[1]
                _l2 = _dx * _dx + _dy * _dy or 1e-9
                _t = max(0.0, min(1.0, ((_cx - _a[0]) * _dx
                                       + (_cy - _a[1]) * _dy) / _l2))
                _qx, _qy = _a[0] + _dx * _t, _a[1] + _dy * _t
                _dd = math.hypot(_cx - _qx, _cy - _qy)
                if _dd < _bd:
                    _bd, _bqx, _bqy = _dd, _qx, _qy
                    _ln = math.sqrt(_l2)
                    _bdx, _bdy = _dx / _ln, _dy / _ln
            if not (20.0 <= _bd <= 80.0):
                continue
            if (-_bdy) * (_cx - _bqx) + _bdx * (_cy - _bqy) <= 0:
                continue  # north (+perp) side only: yaw0-right/yaw90-left
            for _frac in (0.40, 0.58, 0.76):
                _tx = _cx + (_bqx - _cx) * _frac
                _ty = _cy + (_bqy - _cy) * _frac
                _yk = _yard_n
                if _lm_ok(_tx, _ty, 5.0) and _lm_tree(
                        _yard_sp[_yk % 3], _tx, _ty, (_yk * 0.83) % 6.2832,
                        (_yard_sc[_yk % 3], _yard_sc[_yk % 3],
                         _yard_sc[_yk % 3] * 1.08),
                        f"Yard_{_yk:03d}"):
                    _yard_n += 1

    # R22: litter only here (understory = bush clusters with
    # the forest block above; the R21 south station bush row is gone).
    # R29 #1b: leaf-litter PATCHES replace the continuous 4.4-11.2 m
    # ribbons (flat brown bands): scattered 2.5-5 m discs both edges
    # (offsets 5.5-10.5 m, x1250-2150) + under forest-block trees
    # (_band_pts_lm). z = sampler+0.03 (no corridor grader in this
    # stage; sim: 0/762 samples below the rural grader mesh at +0.03).
    # _litter_n now counts patches (return key kept).
    _litter_n = 0  # _sbush_n counted in block clusters above
    _lee_line = []
    for _r in osm["roads"]:
        if int(_r.get("id", -1)) == 7785033:
            _pts_l = [latlon_to_meters(c[0], c[1], lat0, lon0)
                      for c in _r["coords"]]
            _pieces_l = clip_polyline_to_rect(_pts_l, *FOCUS_RECT)
            if _pieces_l:
                _lee_line = max(_pieces_l, key=lambda c: sum(
                    math.hypot(b[0] - a[0], b[1] - a[1])
                    for a, b in zip(c, c[1:])))
            break
    if len(_lee_line) >= 2:
        _cum_lee = [0.0]
        for _a, _b in zip(_lee_line, _lee_line[1:]):
            _cum_lee.append(_cum_lee[-1] + math.hypot(_b[0] - _a[0], _b[1] - _a[1]))

        def _lee_at(_s):
            if _s <= 0 or len(_lee_line) < 2:
                return _lee_line[0][0], _lee_line[0][1], 1.0, 0.0
            _i = len(_lee_line) - 2
            if _s < _cum_lee[-1]:
                _i = 0
                while _i < len(_lee_line) - 2 and _cum_lee[_i + 1] < _s:
                    _i += 1
            _a, _b = _lee_line[_i], _lee_line[_i + 1]
            _seg = math.hypot(_b[0] - _a[0], _b[1] - _a[1])
            _t = (0.0 if _seg < 1e-9 else
                  max(0.0, min(1.0, (_s - _cum_lee[_i]) / _seg)))
            _ln = _seg or 1.0
            return (_a[0] + (_b[0] - _a[0]) * _t, _a[1] + (_b[1] - _a[1]) * _t,
                    (_b[0] - _a[0]) / _ln, (_b[1] - _a[1]) / _ln)

        # R22: south station bush row deleted -- cluster bushes
        # are placed with the forest block above.
        _rng_lit_lm = __import__("random").Random(20261232)

        def _lm_patch_z(_tx, _ty):
            return sampler.sample(_tx, _ty) + 0.03

        _s = 0.0
        while _s <= _cum_lee[-1]:
            _x, _y, _dx, _dy = _lee_at(_s)
            if 1250.0 <= _x <= 2150.0:
                for _side in (1.0, -1.0):
                    if _rng_lit_lm.random() < 0.4:
                        continue
                    _sx2, _sy2, _dx2, _dy2 = _lee_at(
                        _s + _rng_lit_lm.uniform(-2.5, 2.5))
                    if not (1250.0 <= _sx2 <= 2150.0):
                        continue
                    _o = _rng_lit_lm.uniform(5.5, 10.5)
                    _lx, _ly = _sx2 - _dy2 * _side * _o, _sy2 + _dx2 * _side * _o
                    if not _near_pano(_lx, _ly, 15.0):  # R31 #4: pano keep-out
                        _append_litter_patch(
                            _lm_detail, _lx, _ly,
                            _rng_lit_lm, M_LEAF_LM, _lm_patch_z)
                        _litter_n += 1
            _s += 3.0
        for _tx, _ty, _sd in _band_pts_lm:
            if _rng_lit_lm.random() < 0.4 or not (1250.0 <= _tx <= 2150.0):
                continue
            _lx, _ly = (_tx + _rng_lit_lm.uniform(-2.0, 2.0),
                        _ty + _rng_lit_lm.uniform(-2.0, 2.0))
            if not _near_pano(_lx, _ly, 15.0):  # R31 #4: pano keep-out
                _append_litter_patch(
                    _lm_detail, _lx, _ly,
                    _rng_lit_lm, M_LEAF_LM, _lm_patch_z)
                _litter_n += 1
        if _lm_detail.faces:
            mesh_buffer_to_object("LeeTerr_LeafLitter", _lm_detail, materials, col)

    # R34 brush wall (critic R33 #1/#2 ground-line closure):
    # brush_wall hedge segments (6 m along X, _proc_brush_wall_parts)
    # stepped ~4.5 m (+/-1.2 jitter) along both Lee edges at offsets
    # 6.5-9.5 m, rotation = road heading +/-8 deg, placed LAST with
    # no pair guard (segments overlap at 4.5 m pitch = continuous
    # wall); same x1150-2250 arc as the R33 edge-understory row.
    # _lm_tree halves non-bush scales, so the literal scale is
    # doubled (1.8-2.8 -> effective 0.9-1.4, the Lee literal
    # convention). Gaps only where guards fire: pano 15 m (task;
    # _lm_bush_ok keeps 18 m for cluster bushes), sampler >=-22.0
    # (neighbour floor; Lee ground is far above the water plane),
    # road >6 m (crossings; 6.5 m min offset must pass its own
    # road), building >11 m (_bldg_dist).
    _brush_lm = _brush_rej_lm = 0
    _rng_lm_bw = __import__("random").Random(20261240)  # R34 brush wall
    if len(_lee_b) >= 2 and _s_lo_b is not None and _s_hi_b is not None and _s_hi_b > _s_lo_b:
        _s_bw = _s_lo_b + _rng_lm_bw.uniform(3.3, 5.7)
        while _s_bw <= _s_hi_b:
            for _side in (1.0, -1.0):
                _off = _rng_lm_bw.uniform(6.5, 9.5)
                _sc = _rng_lm_bw.uniform(0.9, 1.4)
                _jit = _rng_lm_bw.uniform(-math.radians(8.0), math.radians(8.0))
                _x, _y, _dx, _dy = _lee_at_b(_s_bw)
                _px, _py = -_dy, _dx
                _tx, _ty = _x + _px * _side * _off, _y + _py * _side * _off
                _bz = sampler.sample(_tx, _ty)
                if not _near_pano(_tx, _ty, 15.0) and _bz >= -22.0 \
                        and _road_dist(_tx, _ty) > 6.0 and _bldg_dist(_tx, _ty) > 11.0 \
                        and _lm_tree("brush_wall", _tx, _ty,
                                     math.atan2(_dy, _dx) + _jit,
                                     (_sc * 2.0, _sc * 2.0, _sc * 2.0),
                                     f"LeeBrushWall_{_brush_lm:04d}"):
                    _brush_lm += 1
                else:
                    _brush_rej_lm += 1
            _s_bw += _rng_lm_bw.uniform(3.3, 5.7)

    return {"leemid_north_trees": _north_n,
            "leemid_north_infill_trees": _infill_n,
            "leemid_verge_trees": _verge_n,
            "leemid_verge_gap_trees": _gap_n,
            "leemid_north2_trees": _north2_n,
            "leemid_bush_row": _bush_n,
            "leemid_south_trees": _south_n,
            "leemid_shade_trees": _shade_n,
            "leemid_south_bushes": _sbush_n,
            "leemid_leaf_litter_segments": _litter_n,
            "leemid_pine_trees": _pine_n,
            "leemid_myrtle": _myrtle_n,
            "leemid_forest_block_trees": _block_acc,
            "leemid_forest_block_rejected": _block_rej,
            "leemid_bush_clusters": _band_clusters,
            "leemid_edge_understory_trees": _edge_under_lm,
            "leemid_edge_understory_rejected": _edge_under_rej_lm,
            "leemid_brush_wall_segments": _brush_lm,
            "leemid_brush_wall_rejected": _brush_rej_lm,
            "leemid_canopy_overhang_trees": _over_lm,
            "leemid_canopy_overhang_rejected": _over_rej_lm,
            "leemid_pine_swaps": _pine_swaps_lm,
            "leemid_yard_trees": _yard_n,
            "leemid_terrain_trees": _lm_trees[0]}


# --- end LeeMid vegetation ---


def build_stage_collision_meshes(project_root: Path) -> dict[str, int]:
    """Simplified game collision (master-prompt section 8).

    Buildings: one merged prism mesh from OSM footprints inside FOCUS_RECT
    (terrain-following skirt, flat top at eave-plus-roof allowance from OSM
    levels). Roads: linked copies of the (already low-poly) road ribbon
    meshes. Exported separately as rogersville_collision.glb; excluded from
    the visual GLB via glTF_not_exported dual membership.
    """
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    xmin, xmax, ymin, ymax = FOCUS_RECT
    col11 = _get_or_create_collection(COLLISION_COLLECTION)
    col_ne = _get_or_create_collection(NOT_EXPORTED_COLLECTION)

    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, ...]] = []
    n_buildings = 0
    for b in osm.get("buildings", []):
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b.get("coords", [])]
        if len(pts) >= 2 and pts[0] == pts[-1]:
            pts = pts[:-1]
        if len(pts) < 3:
            continue
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        if not (xmin <= cx <= xmax and ymin <= cy <= ymax):
            continue
        area = 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1]
                             - pts[(i + 1) % len(pts)][0] * pts[i][1]
                             for i in range(len(pts))))
        if area < 4.0:
            continue
        try:
            levels = max(1, int(b.get("levels") or 1))
        except (TypeError, ValueError):
            levels = 1
        cz = sampler.sample(cx, cy)
        height = 2.8 * levels + 1.8 + (1.5 if area > 800.0 else 0.0)
        base = len(verts)
        verts.append((cx, cy, cz - 0.5))            # bottom centroid
        verts.append((cx, cy, cz + height))         # top centroid
        for (x, y) in pts:
            verts.append((x, y, sampler.sample(x, y) - 0.5))
        for (x, y) in pts:
            verts.append((x, y, cz + height))
        n = len(pts)
        cb, ct, rb = base, base + 1, base + 2
        rt = rb + n
        for i in range(n):
            j = (i + 1) % n
            faces.append((ct, rt + i, rt + j))
            faces.append((cb, rb + j, rb + i))
            faces.append((rb + i, rb + j, rt + j, rt + i))
        n_buildings += 1

    mesh = bpy.data.meshes.new("Collision_Buildings_FocusRect_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(_make_solid_material("Mat_Collision", (0.75, 0.25, 0.2, 1.0), 0.9))
    buildings_obj = bpy.data.objects.new("Collision_Buildings_FocusRect", mesh)
    _link_collision_object(buildings_obj, col11, col_ne)

    n_roads = 0
    for src_name in ("Roads_Tier1_Core", "Roads_Tier2_Batch_0", "Roads_Tier2_Batch_1",
                     "Roads_Tier2_Batch_2", "Roads_Tier2_Batch_3", "Bridges_Network"):
        src = bpy.data.objects.get(src_name)
        if src is None or src.type != "MESH":
            continue
        dup = src.copy()  # shares mesh data; separate GLB gets its own copy
        dup.name = f"Collision_{src_name}"
        _link_collision_object(dup, col11, col_ne)
        n_roads += 1
    return {"buildings": n_buildings, "road_copies": n_roads, "faces": len(faces)}


def _master_target_for(obj) -> str:
    """Map an object to its section-9 master collection by name/parent rules."""
    name = obj.name
    if obj.type == "CAMERA":
        return "13_CAMERAS"
    if obj.type == "LIGHT" or name == "Rogersville_Sun":
        return "12_LIGHTING"
    if name in PRESERVE_OBJECT_NAMES or name.endswith("_Template"):
        return "14_REFERENCE_DATA"
    root = obj
    while root.parent is not None:
        root = root.parent
    if root.name.startswith("Imp_Car") or name.startswith("Imp_Car"):
        return "10_VEHICLES"
    if name.startswith("Terrain_") or name.startswith("Water_"):
        return "01_TERRAIN"
    if name in ("Roads_Tier1_Core", "Bridges_Network"):
        return "02_MAIN_ROADS"
    if name.startswith("Roads_Tier2"):
        return "03_SECONDARY_ROADS"
    if "Tree" in name or "Shrub" in name or "canopy" in name:
        return "08_VEGETATION"
    if (name.startswith("Imp_Bin") or name.startswith("Prop_")
            or name == "Tier1_Skate_Plazas_And_Pads"
            or name.startswith("LotStreetscape_Pipe")
            or name == "LotStreetscape_Details"):
        return "09_STREET_FURNITURE"
    return "06_BUILDINGS" if obj.type == "MESH" else "14_REFERENCE_DATA"


def organize_master_collections() -> dict[str, int]:
    """Remap all objects into the section-9 master collections (idempotent).

    Collision objects keep their 11_COLLISION_MESHES + glTF_not_exported dual
    membership. Empty legacy build collections are removed; the next rebuild
    recreates them (ensure_collections) and clears master collections first.
    """
    masters = {n: _get_or_create_collection(n) for n in MASTER_COLLECTION_NAMES}
    col_ne = _get_or_create_collection(NOT_EXPORTED_COLLECTION)
    counts: dict[str, int] = {}
    for obj in list(bpy.data.objects):
        col_names = {c.name for c in obj.users_collection}
        if COLLISION_COLLECTION in col_names:
            for c in list(obj.users_collection):
                if c.name not in (COLLISION_COLLECTION, NOT_EXPORTED_COLLECTION):
                    c.objects.unlink(obj)
            if col_ne not in obj.users_collection:
                col_ne.objects.link(obj)
            counts[COLLISION_COLLECTION] = counts.get(COLLISION_COLLECTION, 0) + 1
            continue
        target_name = _master_target_for(obj)
        _link_object_exclusively(obj, masters[target_name])
        counts[target_name] = counts.get(target_name, 0) + 1
    for cname in COLLECTION_NAMES:
        col = bpy.data.collections.get(cname)
        if col is not None and len(col.objects) == 0 and len(col.children) == 0:
            bpy.data.collections.remove(col)
    return counts


def export_world_glbs(project_root: Path) -> dict[str, object]:
    """Export visual GLB (collision excluded) + separate collision GLB."""
    visual = project_root / "rogersville_skate_world.glb"
    bpy.ops.export_scene.gltf(filepath=str(visual), export_format="GLB")
    result: dict[str, object] = {"visual_bytes": visual.stat().st_size}
    col11 = bpy.data.collections.get(COLLISION_COLLECTION)
    collision = project_root / "rogersville_collision.glb"
    if col11 is not None and len(col11.objects) > 0:
        # glTF_not_exported membership blocks even use_selection exports
        # (verified 2026-12-11), so unlink temporarily and relink after.
        col_ne = bpy.data.collections.get(NOT_EXPORTED_COLLECTION)
        detached = []
        if col_ne is not None:
            for o in col11.objects:
                if col_ne in o.users_collection:
                    col_ne.objects.unlink(o)
                    detached.append(o)
        try:
            bpy.ops.object.select_all(action="DESELECT")
            selected = []
            for o in col11.objects:
                o.select_set(True)
                selected.append(o)
            bpy.context.view_layer.objects.active = selected[0]
            bpy.ops.export_scene.gltf(filepath=str(collision), export_format="GLB",
                                      use_selection=True)
        finally:
            if col_ne is not None:
                for o in detached:
                    col_ne.objects.link(o)
            bpy.ops.object.select_all(action="DESELECT")
        result["collision_bytes"] = collision.stat().st_size
    return result


def save_compressed_world(project_root: Path) -> Path:
    """Fix imported materials, apply lot atlas textures, purge orphans, save."""
    _fix_imported_materials()
    _apply_lot_atlas_textures(project_root)
    purge_orphan_data()
    out_path = project_root / "rogersville_skate_world.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path), compress=True)
    return out_path
