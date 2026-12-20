"""Render bright front/back/3/4 turnarounds for the character cast.

    blender --background --python tools/render_character_cast.py -- rider-a-slate
"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.environ.get("CAST_RENDER_DIR", "/opt/cursor/artifacts")
os.makedirs(OUT, exist_ok=True)


def argv_ids():
    args = sys.argv
    if "--" in args:
        args = args[args.index("--") + 1:]
    else:
        args = []
    return [a for a in args if not a.startswith("-")]


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_world():
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "FLAT"
        scene.display.shading.color_type = "TEXTURE"
        scene.display.shading.show_shadows = False
        scene.display.shading.show_cavity = False
        try:
            scene.display.shading.show_backface_culling = True
        except Exception:
            pass
        try:
            scene.display.shading.studio_light = "Default"
        except Exception:
            pass
    except Exception:
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 8
    scene.render.resolution_x = 768
    scene.render.resolution_y = 1152
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    # Clean mid-grey studio so faces and paint read on a phone.
    bg.inputs[0].default_value = (0.52, 0.52, 0.52, 1)
    bg.inputs[1].default_value = 1.0
    try:
        scene.display.shading.background_type = "VIEWPORT"
        scene.display.shading.background_color = (0.52, 0.52, 0.52)
    except Exception:
        pass
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.5
    sun_ob = bpy.data.objects.new("Sun", sun)
    scene.collection.objects.link(sun_ob)
    sun_ob.rotation_euler = (math.radians(48), math.radians(12), math.radians(28))
    fill = bpy.data.lights.new("Fill", "SUN")
    fill.energy = 1.6
    fill_ob = bpy.data.objects.new("Fill", fill)
    scene.collection.objects.link(fill_ob)
    fill_ob.rotation_euler = (math.radians(70), math.radians(-20), math.radians(-40))
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 55
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def look_at(cam, target):
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def apply_idle():
    scene = bpy.context.scene
    arm = next((o for o in scene.objects if o.type == "ARMATURE"), None)
    if arm is None:
        return
    act = None
    for a in bpy.data.actions:
        if a.name == "Idle" or a.name.startswith("Idle_"):
            act = a
            break
    if act is None:
        return
    ad = arm.animation_data_create()
    for track in list(ad.nla_tracks):
        track.mute = True
    ad.action = act
    if hasattr(ad, "action_slot") and getattr(act, "slots", None) and len(act.slots):
        ad.action_slot = act.slots[0]
    start, end = act.frame_range
    scene.frame_set(int(start + min(8, max(0, end - start))))
    bpy.context.view_layer.update()


def import_glb(path):
    bpy.ops.import_scene.gltf(filepath=path)
    apply_idle()
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.materials]
    return meshes


def bounds(meshes):
    deps = bpy.context.evaluated_depsgraph_get()
    xs, ys, zs = [], [], []
    for o in meshes:
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        for v in me.vertices:
            p = ev.matrix_world @ v.co
            xs.append(p.x)
            ys.append(p.y)
            zs.append(p.z)
        ev.to_mesh_clear()
    return (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))


def render_one(cid):
    glb = os.path.join(ROOT, "models", cid, cid + ".glb")
    clear()
    scene, cam = setup_world()
    meshes = import_glb(glb)
    bb = bounds(meshes)
    cx = 0.5 * (bb[0] + bb[3])
    cy = 0.5 * (bb[1] + bb[4])
    cz = 0.5 * (bb[2] + bb[5])
    height = max(bb[5] - bb[2], 0.8)
    dist = max(2.35, height * 1.72)
    target = Vector((cx, cy, cz + 0.02))
    views = {
        "front": Vector((cx, cy + dist, cz + 0.04)),
        "back": Vector((cx, cy - dist, cz + 0.04)),
        "threequarter": Vector((cx + dist * 0.78, cy + dist * 0.78, cz + 0.10)),
    }
    close = os.environ.get("CAST_CLOSEUP") == "1"
    if close:
        head = Vector((cx, cy, bb[5] - 0.18 * height))
        views = {
            "front": Vector((head.x, head.y + 0.85, head.z + 0.02)),
            "back": Vector((head.x, head.y - 0.85, head.z + 0.02)),
            "threequarter": Vector((head.x + 0.55, head.y + 0.62, head.z + 0.04)),
        }
        target = head
    paths = []
    for name, loc in views.items():
        cam.location = loc
        look_at(cam, target)
        path = os.path.join(OUT, f"{cid}_{name}.png")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        paths.append(path)
        print("WROTE", path)
    return paths


def main():
    ids = argv_ids()
    if not ids:
        raise SystemExit("pass model ids")
    for cid in ids:
        render_one(cid)


if __name__ == "__main__":
    main()
