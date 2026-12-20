"""Bring rider-b-flannel under the 12,000 triangle phone cap."""
from __future__ import annotations

import os

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "models", "rider-b-flannel")
GLB = os.path.join(OUT, "rider-b-flannel.glb")
BLEND = os.path.join(OUT, "rider-b-flannel.blend")
TARGET = 11800


def tri_count(obj):
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    total = sum(tri_count(o) for o in meshes)
    print("BEFORE", total)
    if total > TARGET:
        ratio = max(0.35, TARGET / float(total) * 0.98)
        for o in meshes:
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            mod = o.modifiers.new("DecimateBudget", "DECIMATE")
            mod.ratio = ratio
            bpy.ops.object.modifier_apply(modifier="DecimateBudget")
            o.select_set(False)
    total = sum(tri_count(o) for o in meshes)
    print("AFTER", total)
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        if o.type in {"MESH", "ARMATURE", "EMPTY"}:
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
    print("RIDER_B_OK", os.path.getsize(GLB), "tris", total)


if __name__ == "__main__":
    main()
