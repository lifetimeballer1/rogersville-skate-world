"""Render audit spots from the opened .blend. Headless, does not save."""
import math
import os
import time
import traceback

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SPOTS = [
    ("us72w", -310.6, -1678.7),
    ("us72e", 3097.1, -2921.5),
    ("jimmysims", 1039.0, -3290.0),
    ("mcleanmid", 626.0, -3299.0),
    ("leemid", 1603.0, -2087.0),
    ("tl688", 684.3, -834.5),
    ("downtown", 2279.6, -3041.1),
]
YAWS = [0, 90, 180, 270]


def repo_root():
    blend = bpy.data.filepath
    if blend:
        return os.path.dirname(os.path.abspath(blend))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def terrain_trees(depsgraph):
    trees = []
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and "terrain" in ob.name.lower():
            try:
                trees.append(BVHTree.FromObject(ob.evaluated_get(depsgraph), depsgraph))
            except Exception as exc:
                print(f"terrain BVH failed for {ob.name}: {exc}", flush=True)
    return trees


def terrain_z(x, y, trees, depsgraph):
    origin = Vector((x, y, 1000.0))
    direction = Vector((0.0, 0.0, -1.0))
    hits = []
    for tree in trees:
        loc, _normal, _index, _dist = tree.ray_cast(origin, direction)
        if loc is not None:
            hits.append(loc.z)
    if hits:
        return max(hits)
    hit, loc, _normal, _index, _ob, _mat = bpy.context.scene.ray_cast(
        depsgraph, origin, direction
    )
    if hit:
        return loc.z
    return 0.0


def main():
    start = time.time()
    scene = bpy.context.scene

    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE"
    print(f"engine={scene.render.engine}", flush=True)

    scene.render.resolution_x = 960
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.get("AuditCam")
    if cam_data is None:
        cam_data = bpy.data.cameras.new("AuditCam")
    cam = bpy.data.objects.get("AuditCam")
    if cam is None:
        cam = bpy.data.objects.new("AuditCam", cam_data)
        scene.collection.objects.link(cam)
    cam_data.lens = 18
    cam_data.clip_start = 0.1
    cam_data.clip_end = 20000.0
    if hasattr(cam_data, "dof") and cam_data.dof is not None:
        try:
            cam_data.dof.use_dof = False
        except Exception:
            pass
    scene.camera = cam

    out_dir = os.path.join(repo_root(), "audit_renders")
    os.makedirs(out_dir, exist_ok=True)

    depsgraph = bpy.context.evaluated_depsgraph_get()
    trees = terrain_trees(depsgraph)
    print(f"terrain trees={len(trees)} out_dir={out_dir}", flush=True)

    written = 0
    errors = []
    total = len(SPOTS) * len(YAWS)
    done = 0
    for name, x, y in SPOTS:
        try:
            zt = terrain_z(x, y, trees, depsgraph)
        except Exception as exc:
            errors.append(f"{name}:terrain_z:{exc}")
            print(f"ERROR {name} terrain_z: {exc}", flush=True)
            traceback.print_exc()
            done += len(YAWS)
            continue
        eye_z = zt + 2.5
        for yaw_deg in YAWS:
            done += 1
            out = os.path.join(out_dir, f"bl2_{name}_yaw{yaw_deg}.png")
            try:
                eye = Vector((x, y, eye_z))
                yaw = math.radians(yaw_deg)
                target = Vector((x + math.sin(yaw), y + math.cos(yaw), eye_z - 0.02))
                cam.location = eye
                cam.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()
                bpy.context.view_layer.update()
                scene.render.filepath = out
                print(f"[{done}/{total}] {name} yaw{yaw_deg} eye=({x:.1f},{y:.1f},{eye_z:.2f}) -> {out}", flush=True)
                bpy.ops.render.render(write_still=True)
                if os.path.exists(out):
                    written += 1
                else:
                    errors.append(f"{name}_yaw{yaw_deg}:no_file")
            except Exception as exc:
                errors.append(f"{name}_yaw{yaw_deg}:{exc}")
                print(f"ERROR {name} yaw{yaw_deg}: {exc}", flush=True)
                traceback.print_exc()

    elapsed = time.time() - start
    print(f"SUMMARY written={written} errors={len(errors)} elapsed_s={elapsed:.1f}", flush=True)
    for e in errors:
        print(f"ERROR_LIST {e}", flush=True)


main()
