"""Live Blender scene builder for the Rogersville, AL 5-mile skateboard game world."""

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
    find_bridge_segments,
    latlon_to_meters,
    road_width_for_highway,
)
from rogersville_world.road_mesh import (
    MeshBuffer,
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
)
from rogersville_world.terrain_math import (
    ElevationSampler,
    build_adaptive_terrain_grid,
    smooth_road_profile,
)
from rogersville_world.trim_atlas import generate_all_trim_atlases, get_uv_rect

COLLECTION_NAMES = [
    "00_Terrain_And_Water",
    "01_Road_Network",
    "02_Skate_Core_Landmarks",
    "03_Outer_5Mile_Instances",
    "04_Materials_And_Trim_Atlas",
]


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


PRESERVE_OBJECT_NAMES = ("dark_cypress", "dead_tree", "gothic_oak")


def _clear_generated_collections() -> None:
    for cname in COLLECTION_NAMES:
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

    # Preserve existing lightweight tree prototypes in 04_Materials_And_Trim_Atlas (hidden template)
    for tree_name in ("dark_cypress", "dead_tree", "gothic_oak"):
        t_obj = bpy.data.objects.get(tree_name)
        if t_obj is not None:
            _link_object_exclusively(t_obj, cols["04_Materials_And_Trim_Atlas"])
            t_obj.hide_viewport = True
            t_obj.hide_render = True

    return cols


def _make_image_material(name: str, img_path: Path, roughness: float) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25

    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(img_path), check_existing=True)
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
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def create_trim_materials(atlas_dir: Path) -> list[bpy.types.Material]:
    """Create and pack export-safe Principled BSDF materials ordered by mat_index 0..6."""
    paths = generate_all_trim_atlases(atlas_dir)
    return [
        _make_image_material("Mat_Trim_Roads", paths["trim_roads"], roughness=0.86),
        _make_image_material("Mat_Trim_Arch", paths["trim_arch"], roughness=0.78),
        _make_image_material("Mat_Trim_Signs", paths["trim_signs"], roughness=0.45),
        _make_solid_material("Mat_Metal_Rail", (0.24, 0.26, 0.28, 1.0), roughness=0.28, metallic=0.85),
        _make_solid_material("Mat_Foliage_Canopy", (0.11, 0.24, 0.10, 1.0), roughness=0.92),
        _make_solid_material("Mat_Terrain", (0.20, 0.30, 0.14, 1.0), roughness=0.95),
        _make_solid_material("Mat_Water", (0.04, 0.18, 0.28, 1.0), roughness=0.08, metallic=0.05),
    ]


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


def build_stage_terrain_and_roads(project_root: Path) -> dict[str, object]:
    """Build materials, adaptive graded terrain, water, Tier 1/2 roads, and bridges."""
    _clear_generated_collections()
    cols = ensure_collections()
    materials = create_trim_materials(project_root / "assets" / "textures")
    osm, _, sampler = _load_project_data(project_root)

    lat0 = osm["origin"]["lat"]
    lon0 = osm["origin"]["lon"]
    water_z = -57.0

    # Project water features for bridge crossing detection
    water_lines_m: list[list[tuple[float, float]]] = []
    for w in osm["water"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in w["coords"]]
        for cp in clip_polyline_to_radius(pts, RADIUS_5_MI_M):
            water_lines_m.append(cp)

    graded_roads_for_terrain: list[tuple[list[tuple[float, float, float]], float]] = []
    tier1_buffers: list[MeshBuffer] = []
    tier2_buffers: list[MeshBuffer] = []
    bridge_buffers: list[MeshBuffer] = []

    for r in osm["roads"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        for cp in clip_polyline_to_radius(pts, RADIUS_5_MI_M):
            tier = classify_road_tier(r.get("name", ""), r.get("highway", ""), cp)
            width = road_width_for_highway(r.get("highway", ""), tier)
            spans = find_bridge_segments(cp, water_lines_m, is_bridge_tag=bool(r.get("bridge")))
            if spans:
                # Elevate bridges above local water/river level
                mid_pt = cp[len(cp) // 2]
                local_wz = max(water_z, sampler.sample(mid_pt[0], mid_pt[1]) - 0.5)
                pts3d = smooth_road_profile(cp, sampler, water_z=local_wz, bridge_spans=spans)
            else:
                pts3d = smooth_road_profile(cp, sampler)

            graded_roads_for_terrain.append((pts3d, width + (6.0 if tier == "tier1" else 3.0)))

            if spans and r.get("bridge"):
                bridge_buffers.append(build_bridge_mesh(pts3d, deck_width=width + 1.0))
            elif tier == "tier1":
                tier1_buffers.append(build_tier1_road_mesh(pts3d, road_width=width))
            else:
                tier2_buffers.append(build_tier2_road_mesh(pts3d, road_width=width))
                if spans:
                    for s0, s1 in spans:
                        b0 = max(0, s0 * 2)
                        b1 = min(len(pts3d), s1 * 2 + 2)
                        if b1 - b0 >= 2:
                            bridge_buffers.append(build_bridge_mesh(pts3d[b0:b1], deck_width=width + 0.8))

    # Terrain mesh
    t_verts, t_faces = build_adaptive_terrain_grid(RADIUS_5_MI_M, sampler, graded_roads_for_terrain)
    t_buf = MeshBuffer(verts=t_verts, faces=t_faces, mat_indices=[5] * len(t_faces))
    mesh_buffer_to_object("Terrain_Rogersville_5Mi", t_buf, materials, cols["00_Terrain_And_Water"])

    # Wheeler Lake / Elk River water disc at z = -57.0 m
    w_verts: list[tuple[float, float, float]] = [(0.0, 0.0, water_z)]
    w_faces: list[tuple[int, ...]] = []
    segs = 48
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        w_verts.append((RADIUS_5_MI_M * math.cos(ang), RADIUS_5_MI_M * math.sin(ang), water_z))
    for i in range(segs):
        w_faces.append((0, 1 + i, 1 + ((i + 1) % segs)))
    w_buf = MeshBuffer(verts=w_verts, faces=w_faces, mat_indices=[6] * len(w_faces))
    mesh_buffer_to_object("Water_Wheeler_Lake", w_buf, materials, cols["00_Terrain_And_Water"])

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
    return cx, cy, sx, sy, best_ang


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
) -> None:
    tmp = MeshBuffer()
    _add_box(tmp, 0.0, 0.0, 0.0, sx, sy, wall_h, "trim_arch", wall_tile, 1)
    if pitched:
        _add_gable_roof(tmp, 0.0, 0.0, wall_h, sx + 0.4, sy + 0.4, min(2.6, min(sx, sy) * 0.25), "trim_arch", roof_tile, 1)
    else:
        _add_box(tmp, 0.0, 0.0, wall_h, sx + 0.3, sy + 0.3, 0.45, "trim_arch", "brick_red", 1)

    ca, sa = math.cos(angle), math.sin(angle)
    base = len(buf.verts)
    for vx, vy, vz in tmp.verts:
        buf.verts.append((cx + vx * ca - vy * sa, cy + vx * sa + vy * ca, z0 + vz))
    for f in tmp.faces:
        buf.faces.append(tuple(base + idx for idx in f))
    buf.uvs.extend(tmp.uvs)
    buf.mat_indices.extend(tmp.mat_indices)


def build_stage_tier1_landmarks(project_root: Path) -> dict[str, int]:
    """Build detailed Tier 1 OSM footprints + skate-flow hero plazas and props."""
    cols = ensure_collections()
    materials = [bpy.data.materials[n] for n in (
        "Mat_Trim_Roads", "Mat_Trim_Arch", "Mat_Trim_Signs",
        "Mat_Metal_Rail", "Mat_Foliage_Canopy", "Mat_Terrain", "Mat_Water",
    )]
    osm, _, sampler = _load_project_data(project_root)
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    col_t1 = cols["02_Skate_Core_Landmarks"]

    # 1. Batch Tier 1 OSM buildings (928 buildings -> single clean merged mesh!)
    t1_bldg_buf = MeshBuffer()
    t1_count = 0
    for b in osm["buildings"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b["coords"]]
        if classify_road_tier("", "yes", pts) != "tier1":
            continue
        cx, cy, sx, sy, ang = _footprint_box_params(pts)
        z0 = sampler.sample(cx, cy) - 0.15
        kind = (b.get("kind") or "yes").lower()
        levels = b.get("levels", 1)
        wall_h = max(3.3, levels * 3.5)
        if kind in ("retail", "commercial", "industrial"):
            _add_oriented_building(t1_bldg_buf, cx, cy, z0, sx, sy, wall_h, ang, "window_storefront", "roof_metal", pitched=False)
        elif kind == "church":
            _add_oriented_building(t1_bldg_buf, cx, cy, z0, sx, sy, max(4.8, wall_h), ang, "brick_tan", "roof_shingle", pitched=True)
        else:
            _add_oriented_building(t1_bldg_buf, cx, cy, z0, sx, sy, wall_h, ang, "window_residential", "roof_shingle", pitched=True)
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

    # A) Downtown Wheeler St & Town Hall Fountain Plaza (~2318, -2553)
    th_z = _add_plaza_pad(2318.0, -2540.0, 48.0, 42.0, "sidewalk_concrete")
    _add_box(plaza_buf, 2318.0, -2540.0, th_z, 8.0, 8.0, 0.48, "trim_arch", "concrete_wall", 1)  # Fountain basin coping
    _add_box(plaza_buf, 2318.0, -2540.0, th_z + 0.48, 3.2, 3.2, 0.50, "trim_arch", "concrete_wall", 1)
    _add_box(plaza_buf, 2318.0, -2540.0, th_z + 0.35, 6.8, 6.8, 0.12, "trim_arch", "concrete_wall", 6)  # Fountain water
    for dx, dy, rot in [(0.0, 12.0, 0.0), (0.0, -12.0, 0.0), (14.0, 0.0, 1.57), (-14.0, 0.0, 1.57)]:
        _place_prop("Prop_Ledge", 2318.0 + dx, -2540.0 + dy, th_z, rot)
        _place_prop("Prop_Bench", 2318.0 + dx * 1.35, -2540.0 + dy * 1.35, th_z, rot)
    _place_prop("Prop_StairSet", 2306.0, -2540.0, th_z, 0.0)
    _place_prop("Prop_SlopedRail", 2306.0, -2538.4, th_z, 0.0)
    _place_prop("Prop_LightPole", 2298.0, -2522.0, th_z, 0.0)
    _place_prop("Prop_LightPole", 2338.0, -2558.0, th_z, 3.14)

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

    # Build shared Tier 2 archetype buffers once (hidden templates kept in 04)
    archetype_buffers = build_tier2_archetypes()
    for aname, abuf in archetype_buffers.items():
        aobj = mesh_buffer_to_object(f"Arch_{aname}_Template", abuf, materials, cols["04_Materials_And_Trim_Atlas"])
        aobj.hide_viewport = True
        aobj.hide_render = True

    # 1. Tier 2 buildings across 5-mile radius, merged per archetype into single
    # meshes (same transforms/scales as the old per-building objects, but ~7 objects
    # instead of thousands of nodes for clean .glb/.fbx export)
    merged_buildings: dict[str, MeshBuffer] = {}
    b_instances = 0
    for b in osm["buildings"]:
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in b["coords"]]
        cx, cy, sx, sy, ang = _footprint_box_params(pts)
        if math.hypot(cx, cy) > RADIUS_5_MI_M:
            continue
        if classify_road_tier("", "yes", pts) == "tier1":
            continue
        kind = (b.get("kind") or "yes").lower()
        name_l = (b.get("name") or "").lower()
        if "church" in kind or "church" in name_l:
            key, base_sx, base_sy = "church_hall", 15.0, 22.0
        elif "barn" in kind or "farm_auxiliary" in kind or (sx * sy > 280 and "retail" not in kind):
            key, base_sx, base_sy = "metal_barn", 18.0, 12.0
        elif "retail" in kind or "commercial" in kind or "industrial" in kind:
            key, base_sx, base_sy = "commercial_box", 16.0, 12.0
        elif cy < -3400.0:
            key, base_sx, base_sy = "lakeside_cabin", 10.0, 8.0
        elif b.get("levels", 1) >= 2:
            key, base_sx, base_sy = "farmhouse", 12.0, 9.5
        else:
            key, base_sx, base_sy = "ranch_house", 14.0, 9.0

        z0 = sampler.sample(cx, cy) - 0.15
        if z0 < -56.5:
            continue
        buf = merged_buildings.setdefault(key, MeshBuffer())
        _append_transformed(
            buf,
            archetype_buffers[key],
            (cx, cy, z0),
            ang,
            (max(0.4, min(3.5, sx / base_sx)), max(0.4, min(3.5, sy / base_sy)), 1.0),
        )
        b_instances += 1

    for arch_name, arch_buf in merged_buildings.items():
        if arch_buf.faces:
            mesh_buffer_to_object(f"Tier2_{arch_name}", arch_buf, materials, col_t2)

    # 2. Existing scene trees (dark_cypress, dead_tree, gothic_oak) along roads & parks,
    # merged per prototype tree into single meshes (preserving each tree's own materials/UVs)
    def _source_mesh_buffer(t_obj) -> MeshBuffer:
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

    tree_sources: list[tuple[str, MeshBuffer, list]] = []
    for tree_name in ("gothic_oak", "dark_cypress", "dead_tree"):
        t_proto = bpy.data.objects.get(tree_name)
        if t_proto is not None and t_proto.type == "MESH":
            tree_sources.append((tree_name, _source_mesh_buffer(t_proto), list(t_proto.data.materials)))
    tree_instances = 0
    merged_trees: dict[str, MeshBuffer] = {}
    if tree_sources:
        seen_cells: set[tuple[int, int]] = set()
        for r_idx, r in enumerate(osm["roads"]):
            if r_idx % 2 != 0:
                continue
            for pt_idx, c in enumerate(r["coords"][::3]):
                tx, ty = latlon_to_meters(c[0], c[1], lat0, lon0)
                if math.hypot(tx, ty) > RADIUS_5_MI_M - 30.0:
                    continue
                cell = (int(tx // 75), int(ty // 75))
                if cell in seen_cells:
                    continue
                seen_cells.add(cell)
                # Offset slightly off-road onto roadside verge
                ox = tx + (14.0 if (pt_idx % 2 == 0) else -14.0)
                oy = ty + (14.0 if (r_idx % 4 == 0) else -14.0)
                oz = sampler.sample(ox, oy)
                if oz < -56.0:
                    continue
                t_name, t_buf, _t_mats = tree_sources[(r_idx + pt_idx) % len(tree_sources)]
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
        if math.hypot(cx, cy) > RADIUS_5_MI_M:
            continue
        cz = sampler.sample(cx, cy) - 0.5
        if cz < -56.0:
            continue
        _append_transformed(
            canopy_buf,
            archetype_buffers["canopy_patch"],
            (cx, cy, cz),
            ang,
            (max(0.6, min(4.0, sx / 55.0)), max(0.6, min(4.0, sy / 32.0)), 1.0),
        )
        canopy_instances += 1

    # Add extra lakeside hillside canopy masses around Joe Wheeler State Park / southern shore
    for hx in range(-4500, 6500, 900):
        for hy in (-4800.0, -3900.0, -5600.0):
            if math.hypot(hx, hy) > RADIUS_5_MI_M - 100.0:
                continue
            hz = sampler.sample(float(hx), hy)
            if -54.0 < hz < -10.0:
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
        "tree_instances": tree_instances,
        "canopy_patches": canopy_instances,
    }


def build_stage_lot_1205(project_root: Path) -> dict[str, int]:
    """Detail pass for 1205 Turner Lindsey Rd from Google Maps / Street View recon.

    See data/google_maps_notes.md (2026-12-10 section) for the surveyed inventory:
    gravel driveway, mailbox, trash bin, yard pine + west oaks, utility poles with
    overhead lines, garage doors + porch on the house north face, open carport,
    south-yard log shed, parked vehicles, and neighbor driveway strips. All lot
    objects are named Lot1205_* and removed/rebuilt idempotently; placement is
    approximate from Street View + OSM footprints, to be corrected in review.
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

    # --- House front detail (main OSM footprint at 148.5, -707.7, 23.1 x 33.9, ang 75.8 deg) ---
    hx, hy = 148.5, -707.7
    hang = math.radians(75.8)
    hcz = sampler.sample(hx, hy) - 0.15
    nrm = (math.cos(hang), math.sin(hang))          # local +x: north-facing side
    fac = (math.sin(hang), -math.cos(hang))         # along the north facade, eastward
    face_c = (hx + nrm[0] * 23.1 / 2, hy + nrm[1] * 23.1 / 2)

    def _fac_point(along, out):
        return (face_c[0] + fac[0] * along + nrm[0] * out,
                face_c[1] + fac[1] * along + nrm[1] * out)

    # Two white garage doors on the east half of the north facade
    for along in (5.5, 9.5):
        gx, gy = _fac_point(along, 0.06)
        _box_rot(gx, gy, hcz + 0.05, 0.18, 2.7, 2.3, hang, "trim_arch", "siding_white", 1)
    # Front door (west portion) + step
    dx_, dy_ = _fac_point(-8.0, 0.06)
    _box_rot(dx_, dy_, hcz + 0.05, 0.16, 1.0, 2.1, hang, "trim_roads", "asphalt_plain", 0)
    sx_, sy_ = _fac_point(-8.0, 0.9)
    _box_rot(sx_, sy_, hcz, 1.8, 1.6, 0.18, hang, "trim_roads", "sidewalk_concrete", 0)
    # Covered porch over the front door: floor, roof slab, red-brick posts
    px_, py_ = _fac_point(-8.0, 1.1)
    _box_rot(px_, py_, hcz, 2.2, 7.0, 0.15, hang, "trim_roads", "sidewalk_concrete", 0)
    _box_rot(px_, py_, hcz + 2.7, 2.6, 7.4, 0.15, hang, "trim_arch", "roof_shingle", 1)
    for along in (-11.2, -4.8):
        qx, qy = _fac_point(along, 2.1)
        _box_rot(qx, qy, hcz, 0.18, 0.18, 2.7, hang, "trim_arch", "brick_red", 1)

    # --- Open carport between shed (137.2, -695.7) and house ---
    _box(142.0, -699.0, 7.0, 5.0, 0.15, "trim_arch", "roof_metal", 1, base_off=2.8)
    for (cpx, cpy) in ((139.0, -701.0), (145.0, -701.0), (139.0, -697.0), (145.0, -697.0)):
        _box(cpx, cpy, 0.18, 0.18, 2.8, "trim_arch", "wood_deck", 1, base_off=-0.05)
    _box(141.0, -699.5, 2.2, 1.2, 1.0, "trim_roads", "asphalt_plain", 0)
    _box(144.0, -698.0, 1.4, 1.0, 0.8, "trim_arch", "wood_deck", 1)

    # --- Gravel driveway: entrance strips (road -> pad) + parking pad before garage ---
    for (segx, segy) in ((162.0, -674.0), (161.0, -682.0), (160.0, -690.0)):
        _box_rot(segx, segy, sampler.sample(segx, segy) - 0.04, 5.5, 8.5, 0.12, 0.12,
                 "trim_roads", "sidewalk_concrete", 0)
    _box_rot(160.0, -691.0, sampler.sample(160.0, -691.0) - 0.04, 13.0, 16.0, 0.12, hang,
             "trim_roads", "sidewalk_concrete", 0)
    # Neighbor driveway strips (west 112.1,-683.8 and east 217.1,-716.4)
    for (segx, segy) in ((112.0, -674.0), (112.0, -666.0), (216.0, -709.0), (215.0, -702.0)):
        _box(segx, segy, 4.0, 8.0, 0.12, "trim_roads", "sidewalk_concrete", 0, base_off=-0.04)

    # --- Mailbox + trash bin at the road edge by the drive entrance ---
    _box(154.0, -676.0, 0.12, 0.12, 1.05, "trim_arch", "wood_deck", 1)
    _box(154.0, -676.0, 0.55, 0.28, 0.30, "trim_roads", "asphalt_plain", 0, base_off=1.0)
    _box(154.0, -676.0, 0.58, 0.30, 0.08, "trim_roads", "asphalt_plain", 0, base_off=1.28)
    _box(160.0, -674.0, 0.60, 0.65, 1.05, "trim_arch", "concrete_wall", 1)
    _box(160.0, -674.0, 0.68, 0.73, 0.08, "trim_roads", "asphalt_plain", 0, base_off=1.03)

    # --- Utility poles + crossarms + overhead wires along Turner Lindsey Rd ---
    road_pts = []
    for r in osm["roads"]:
        if "turner lindsey" in (r.get("name") or "").lower():
            road_pts.extend(latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"])
    road_pts = sorted({(round(x), round(y)) for x, y in road_pts if -80 <= x <= 320 and -780 <= y <= -600})
    poles: list[tuple[tuple[float, float, float], float]] = []
    for i, (rx, ry) in enumerate(road_pts):
        if poles and math.hypot(rx - poles[-1][0][0], ry - poles[-1][0][1]) < 38.0:
            continue
        j = min(i + 1, len(road_pts) - 1)
        k = max(i - 1, 0)
        dxr, dyr = road_pts[j][0] - road_pts[k][0], road_pts[j][1] - road_pts[k][1]
        ln = math.hypot(dxr, dyr) or 1.0
        heading = math.atan2(dyr, dxr)
        # South-side offset: heading-east -> (dy,-dx) points south
        ox, oy = rx + (dyr / ln) * 7.5, ry - (dxr / ln) * 7.5
        oz = sampler.sample(ox, oy)
        _box(ox, oy, 0.35, 0.35, 9.5, "trim_arch", "wood_deck", 1, base_off=-0.4)
        _box_rot(ox, oy, oz + 8.8, 0.15, 2.4, 0.15, heading, "trim_arch", "wood_deck", 1)
        poles.append(((ox, oy, oz + 8.8), heading))
    for (p_a, h_a), (p_b, _h_b) in zip(poles, poles[1:]):
        for end_off in (-1.0, 1.0):
            ca = (p_a[0] - math.sin(h_a) * end_off, p_a[1] + math.cos(h_a) * end_off, p_a[2])
            cb = (p_b[0] - math.sin(h_a) * end_off, p_b[1] + math.cos(h_a) * end_off, p_b[2])
            _beam(ca, cb, 0.06, "trim_roads", "asphalt_plain", 0)

    # --- South-yard log/lumber shed + log stacks (satellite: ~(150, -759)) ---
    _box(150.0, -759.0, 9.0, 5.5, 0.15, "trim_arch", "roof_metal", 1, base_off=3.1)
    for (cpx, cpy) in ((146.0, -761.5), (154.0, -761.5), (146.0, -756.5), (154.0, -756.5)):
        _box(cpx, cpy, 0.2, 0.2, 3.1, "trim_arch", "wood_deck", 1)
    for lvl in range(3):
        _box(150.0, -759.0, 5.5 - lvl * 0.7, 0.9, 0.35, "trim_arch", "wood_deck", 1, base_off=0.1 + lvl * 0.37)
    _box(147.5, -756.0, 1.6, 1.2, 0.9, "trim_arch", "wood_deck", 1)

    # --- Parked vehicles in the south-east side yard (white SUV + hatchback) ---
    def _car(cx, cy, rot):
        tmp = MeshBuffer()
        _add_box(tmp, 0.0, 0.0, 0.35, 4.4, 1.8, 0.6, "trim_arch", "siding_white", 1)
        _add_box(tmp, -0.2, 0.0, 0.95, 2.2, 1.6, 0.55, "trim_roads", "asphalt_plain", 0)
        for (wx, wy) in ((1.5, 0.85), (-1.5, 0.85), (1.5, -0.85), (-1.5, -0.85)):
            _add_box(tmp, wx, wy, 0.0, 0.7, 0.3, 0.7, "trim_roads", "asphalt_plain", 0)
        _append_transformed(detail, tmp, (cx, cy, sampler.sample(cx, cy)), rot)

    _car(163.0, -748.0, 0.35)
    _car(171.0, -756.0, -0.15)

    mesh_buffer_to_object("Lot1205_Details", detail, materials, col)

    # --- Yard trees merged per prototype (pine = tall cypress, oaks = gothic_oak) ---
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

    tree_jobs = [
        ("dark_cypress", 141.0, -684.0, 0.4, (1.7, 1.7, 2.8)),   # front-yard pine
        ("dark_cypress", 224.0, -710.0, 1.2, (1.8, 1.8, 2.2)),   # east neighbor
        ("gothic_oak", 118.0, -694.0, 0.7, (2.0, 2.0, 2.0)),     # west oaks behind shed
        ("gothic_oak", 123.0, -714.0, 2.1, (2.5, 2.5, 2.5)),
        ("gothic_oak", 112.0, -722.0, 4.0, (1.9, 1.9, 1.9)),
        ("gothic_oak", 129.0, -703.0, 1.5, (1.8, 1.8, 1.8)),     # behind carport
        ("gothic_oak", 172.0, -700.0, 5.2, (1.6, 1.6, 1.6)),     # east of house
        ("gothic_oak", 104.0, -690.0, 2.8, (2.2, 2.2, 2.2)),     # west neighbor
    ]
    merged_trees: dict[str, MeshBuffer] = {}
    tree_mats: dict[str, list] = {}
    src_cache: dict[str, MeshBuffer] = {}
    placed_trees = 0
    for proto_name, tx, ty, rot_z, tscale in tree_jobs:
        t_obj = bpy.data.objects.get(proto_name)
        if t_obj is None or t_obj.type != "MESH":
            continue
        if proto_name not in src_cache:
            src_cache[proto_name] = _src_buffer(t_obj)
            tree_mats[proto_name] = list(t_obj.data.materials)
        _append_transformed(
            merged_trees.setdefault(proto_name, MeshBuffer()), src_cache[proto_name],
            (tx, ty, sampler.sample(tx, ty) - 0.1), rot_z, tscale,
        )
        placed_trees += 1
    for proto_name, t_buf in merged_trees.items():
        if t_buf.faces:
            mesh_buffer_to_object(f"Lot1205_Trees_{proto_name}", t_buf, tree_mats[proto_name], col)

    return {"lot_detail_faces": len(detail.faces), "lot_trees": placed_trees, "utility_poles": len(poles)}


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


def save_compressed_world(project_root: Path) -> Path:
    """Purge orphan data, then save compressed .blend file and return its path."""
    purge_orphan_data()
    out_path = project_root / "rogersville_skate_world.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path), compress=True)
    return out_path
