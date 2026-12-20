"""Posed bounding-box and skin-weight sanity check for the character cast.

    blender --background --python tools/check_cast_bounds.py --
    blender --background --python tools/check_cast_bounds.py -- npc-hunter raider-night-b
"""
from __future__ import annotations

import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIB = os.path.join(ROOT, "models", "_lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

from cast_specs import CAST_IDS  # noqa: E402

MAX_WIDTH = 1.20
MAX_DEPTH = 1.05
MAX_HEIGHT = 2.10
MAX_OUTLIER = 0.08  # metres beyond the posed body AABB for ink verts


def argv_ids():
    args = sys.argv
    if "--" in args:
        args = args[args.index("--") + 1:]
    else:
        args = []
    ids = [a for a in args if not a.startswith("-")]
    return ids or list(CAST_IDS)


def apply_idle():
    scene = bpy.context.scene
    arm = next((o for o in scene.objects if o.type == "ARMATURE"), None)
    if arm is None:
        return None
    act = next((a for a in bpy.data.actions if a.name == "Idle" or a.name.startswith("Idle_")), None)
    if act is None:
        return arm
    ad = arm.animation_data_create()
    for track in list(ad.nla_tracks):
        track.mute = True
    ad.action = act
    if hasattr(ad, "action_slot") and getattr(act, "slots", None) and len(act.slots):
        ad.action_slot = act.slots[0]
    start, end = act.frame_range
    scene.frame_set(int(start + min(8, max(0, end - start))))
    bpy.context.view_layer.update()
    return arm


def evaluated_points(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(deps)
    me = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    return pts


def weight_issues(obj):
    bad = 0
    missing = 0
    for v in obj.data.vertices:
        total = sum(g.weight for g in v.groups)
        if not v.groups:
            missing += 1
        elif abs(total - 1.0) > 0.02:
            bad += 1
    return missing, bad


def check_one(cid):
    glb = os.path.join(ROOT, "models", cid, cid + ".glb")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    apply_idle()
    meshes = [o for o in bpy.context.scene.objects
              if o.type == "MESH" and (o.parent and o.parent.type == "ARMATURE" or o.find_armature())]
    if not meshes:
        meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name != "Icosphere"]
    body = [o for o in meshes if not o.name.endswith("_ink") and "ink" not in o.name.lower()]
    ink = [o for o in meshes if o not in body]
    body_pts = []
    issues = []
    for o in body:
        missing, bad = weight_issues(o)
        if missing or bad:
            issues.append(f"{o.name} weights missing={missing} unnormalized={bad}")
        body_pts.extend(evaluated_points(o))
    if not body_pts:
        return [f"{cid}: no body mesh"]
    xs = [p.x for p in body_pts]
    ys = [p.y for p in body_pts]
    zs = [p.z for p in body_pts]
    # Blender glTF import is Z-up.
    width = max(xs) - min(xs)
    depth = max(ys) - min(ys)
    height = max(zs) - min(zs)
    if width >= MAX_WIDTH:
        issues.append(f"posed width {width:.3f} >= {MAX_WIDTH}")
    if depth >= MAX_DEPTH:
        issues.append(f"posed depth {depth:.3f} >= {MAX_DEPTH}")
    if height >= MAX_HEIGHT or height < 1.20:
        issues.append(f"posed height {height:.3f} out of range")
    pad = MAX_OUTLIER
    xmin, xmax = min(xs) - pad, max(xs) + pad
    ymin, ymax = min(ys) - pad, max(ys) + pad
    zmin, zmax = min(zs) - pad, max(zs) + pad
    outliers = 0
    for o in ink:
        missing, bad = weight_issues(o)
        if missing or bad:
            issues.append(f"{o.name} weights missing={missing} unnormalized={bad}")
        for p in evaluated_points(o):
            if p.x < xmin or p.x > xmax or p.y < ymin or p.y > ymax or p.z < zmin or p.z > zmax:
                outliers += 1
    if outliers:
        issues.append(f"ink outliers {outliers}")
    status = "PASS" if not issues else "FAIL"
    print(f"{status} {cid} w={width:.3f} d={depth:.3f} h={height:.3f} "
          f"x[{min(xs):.3f},{max(xs):.3f}] y[{min(ys):.3f},{max(ys):.3f}] z[{min(zs):.3f},{max(zs):.3f}]")
    for msg in issues:
        print("  ", msg)
    return issues


def main():
    failed = []
    for cid in argv_ids():
        issues = check_one(cid)
        if issues:
            failed.append(cid)
    if failed:
        print("BOUNDS_FAIL", ",".join(failed))
        sys.exit(1)
    print("BOUNDS_OK", len(argv_ids()))


if __name__ == "__main__":
    main()
