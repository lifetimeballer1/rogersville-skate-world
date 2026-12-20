"""Add Eli's secret bull-horn brand to the existing rider-a-slate GLB.

Keeps the authored courier mesh, rig, gear nodes and 17 clips. Paints the
brand onto a reserved atlas corner and skins a small back patch to `chest`.
"""
from __future__ import annotations

import os
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "models", "rider-a-slate")
GLB = os.path.join(OUT, "rider-a-slate.glb")
BLEND = os.path.join(OUT, "rider-a-slate.blend")
ATLAS = os.path.join(OUT, "rider-a-slate-paint.png")
LIB = os.path.join(ROOT, "models", "_lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)
from png_paint import Canvas, INK, RUST, hex_rgb, paint_brand  # noqa: E402


def paint_atlas_brand():
    # Reload original atlas from git if a previous pass already stamped it.
    img = bpy.data.images.load(ATLAS)
    w, h = img.size
    px = list(img.pixels)
    # Stamp into the unused lower-left atlas gutter; never cover the face tile.
    # Blender pixels are bottom-up RGBA floats.
    size = 96
    x0, y0 = 16, 16
    canvas = Canvas(size, size, (*hex_rgb("C99A72"), 255))
    paint_brand(canvas, 0, 0, size)
    for y in range(size):
        for x in range(size):
            r, g, b = canvas.get(x, y)
            # canvas is top-down; blender image is bottom-up
            ix = x0 + x
            iy = y0 + (size - 1 - y)
            i = (iy * w + ix) * 4
            px[i] = r / 255.0
            px[i + 1] = g / 255.0
            px[i + 2] = b / 255.0
            px[i + 3] = 1.0
    img.pixels = px
    img.filepath_raw = ATLAS
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img, w, h, x0, y0, size


def map_brand_uvs(mesh, atlas_w, atlas_h, x0, y0, size):
    """Fit the painted brand onto the outward back face; other faces stay in-tile."""
    uv = mesh.uv_layers.active or mesh.uv_layers.new(name="UVMap")
    u0, v0 = x0 / atlas_w, y0 / atlas_h
    u1, v1 = (x0 + size) / atlas_w, (y0 + size) / atlas_h
    xs = [v.co.x for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    xmin, xmax = min(xs), max(xs)
    zmin, zmax = min(zs), max(zs)
    dx = max(xmax - xmin, 1e-6)
    dz = max(zmax - zmin, 1e-6)
    for poly in mesh.polygons:
        back = poly.normal.y < -0.4
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if back:
                # Viewed from behind, +X is screen-left, so flip U.
                fu = (xmax - co.x) / dx
                fv = (co.z - zmin) / dz
            else:
                fu = (co.x - xmin) / dx
                fv = (co.z - zmin) / dz
            uv.data[li].uv = (u0 + fu * (u1 - u0), v0 + fv * (v1 - v0))


def add_brand_mesh(arm, mat, atlas_info):
    img, w, h, x0, y0, size = atlas_info
    bm = bmesh.new()
    # Back of jacket, below the pack: Blender front is +Y, so back is -Y.
    # Lower back, below the backpack so the secret brand can be seen.
    cx, cy, cz = 0.0, -0.188, 0.98
    sx, sy, sz = 0.16, 0.016, 0.16
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = cx + v.co.x * sx
        v.co.y = cy + v.co.y * sy
        v.co.z = cz + v.co.z * sz
    mesh = bpy.data.meshes.new("Brand_Back")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Brand_Back", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    uv = mesh.uv_layers.new(name="UVMap")
    map_brand_uvs(mesh, w, h, x0, y0, size)
    attr = mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    for i in range(len(attr.data)):
        attr.data[i].color = (1, 1, 1, 1)
    vg = obj.vertex_groups.new(name="chest")
    vg.add(list(range(len(mesh.vertices))), 1.0, "REPLACE")
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    obj.parent = arm
    return obj


def repair_existing_brand(body, atlas_info):
    """Remap UVs on the already-joined brand patch; do not add a second patch."""
    img, w, h, x0, y0, size = atlas_info
    me = body.data
    uv = me.uv_layers.active
    u0, v0 = (x0 - 2) / w, (y0 - 2) / h
    u1, v1 = (x0 + size + 2) / w, (y0 + size + 2) / h
    brand_faces = []
    for poly in me.polygons:
        hits = 0
        for li in poly.loop_indices:
            uu, vv = uv.data[li].uv
            if u0 <= uu <= u1 and v0 <= vv <= v1:
                hits += 1
        if hits >= 3:
            brand_faces.append(poly)
    if not brand_faces:
        raise RuntimeError("existing Eli brand faces not found")
    verts = sorted({me.loops[li].vertex_index for poly in brand_faces for li in poly.loop_indices})
    xs = [me.vertices[i].co.x for i in verts]
    zs = [me.vertices[i].co.z for i in verts]
    xmin, xmax = min(xs), max(xs)
    zmin, zmax = min(zs), max(zs)
    dx = max(xmax - xmin, 1e-6)
    dz = max(zmax - zmin, 1e-6)
    su0, sv0 = x0 / w, y0 / h
    su1, sv1 = (x0 + size) / w, (y0 + size) / h
    for poly in brand_faces:
        back = poly.normal.y < -0.2
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            fu = ((xmax - co.x) / dx) if back else ((co.x - xmin) / dx)
            fv = (co.z - zmin) / dz
            uv.data[li].uv = (su0 + fu * (su1 - su0), sv0 + fv * (sv1 - sv0))
    print("REPAIRED_BRAND_FACES", len(brand_faces))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    body = bpy.data.objects.get("RiderASlate_Body")
    mat = body.material_slots[0].material
    atlas_info = paint_atlas_brand()
    # Point material image at updated atlas
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.image = bpy.data.images.get(os.path.basename(ATLAS)) or atlas_info[0]
    repair_existing_brand(body, atlas_info)
    body.name = "RiderASlate_Body"

    # Export selection: root/armature/meshes
    bpy.ops.object.select_all(action="DESELECT")
    export_objs = [o for o in bpy.context.scene.objects if o.type in {"MESH", "ARMATURE", "EMPTY"}]
    for o in export_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    kw = dict(
        filepath=GLB, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=False, export_animations=True,
        export_animation_mode="ACTIONS", export_skins=True,
        export_force_sampling=True,
        export_draco_mesh_compression_enable=False,
    )
    valid = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    for k in list(kw):
        if k not in valid:
            kw.pop(k)
    bpy.ops.export_scene.gltf(**kw)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, check_existing=False, compress=True)
    print("ELI_BRAND_OK", os.path.getsize(GLB))


if __name__ == "__main__":
    main()
