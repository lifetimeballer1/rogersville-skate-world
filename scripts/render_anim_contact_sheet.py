#!/usr/bin/env python3
"""Render pose contact sheets for the shared 19-bone animation pack.

    blender --background --python scripts/render_anim_contact_sheet.py

Uses the same pose functions as scripts/build_anim_pack.py so the sheets
match the exported clips. Writes PNG sheets to /opt/cursor/artifacts/.
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

RIDER = ROOT / "models" / "rider-a-slate" / "rider-a-slate.glb"
ART = Path("/opt/cursor/artifacts")
LOCAL = ROOT / "models" / "anim-pack-19" / "previews"

SHEETS = [
    ("locomotion", ["Walk", "Run", "Sprint", "CrouchIdle", "CrouchWalk", "Turn", "Jump", "Land"]),
    ("skate", ["SkatePush", "SkateGlide", "SkateCarveLeft", "SkateCarveRight", "SkateOllie", "SkateBrake", "SkatePickupBoard", "Bail"]),
    ("doors", ["OpenDoor", "UnlockDoor", "Lockpick", "BarricadeDoor", "KnockDoor", "ForceDoor", "HammerBoard", "SearchContainer"]),
    ("craft", ["CraftTable", "RepairTech", "PlaceFurniture", "CarryBox", "SetTrap", "CheckTrap", "PickupGround", "OpenBackpack"]),
    ("rest_story", ["Sit", "SitDown", "Sleep", "UseRadio", "HandOverItem", "ReadNote", "TalkGesture", "BartendWipe"]),
    ("combat", ["MeleeSwing", "MeleeHeavy", "BlockGuard", "DodgeStep", "HitReact", "GuardIdle", "TiedCapturedIdle", "HallowStalk"]),
]


def setup_scene():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(RIDER))
    rider_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if rider_arm.animation_data:
        rider_arm.animation_data.action = None

    cam_data = bpy.data.cameras.new("sheet_cam")
    cam = bpy.data.objects.new("sheet_cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = (1.85, -2.55, 1.15)
    cam.rotation_euler = (math.radians(78), 0.0, math.radians(36))
    cam_data.lens = 45
    bpy.context.scene.camera = cam

    light_data = bpy.data.lights.new("key", "SUN")
    light_data.energy = 3.2
    light = bpy.data.objects.new("key", light_data)
    bpy.context.scene.collection.objects.link(light)
    light.rotation_euler = (math.radians(48), math.radians(12), math.radians(28))

    fill_data = bpy.data.lights.new("fill", "SUN")
    fill_data.energy = 1.2
    fill = bpy.data.objects.new("fill", fill_data)
    bpy.context.scene.collection.objects.link(fill)
    fill.rotation_euler = (math.radians(65), 0.0, math.radians(-150))

    world = bpy.data.worlds.new("sheet_world")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.22, 0.23, 0.26, 1.0)
    bg.inputs[1].default_value = 1.0

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "SINGLE"
    scene.display.shading.single_color = (0.78, 0.70, 0.58)
    scene.render.resolution_x = 320
    scene.render.resolution_y = 420
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    return rider_arm


def render_sheets():
    import bpy
    from build_anim_pack import CLIPS, apply_pose

    ART.mkdir(parents=True, exist_ok=True)
    LOCAL.mkdir(parents=True, exist_ok=True)
    rider_arm = setup_scene()
    bpy.context.view_layer.objects.active = rider_arm
    bpy.ops.object.mode_set(mode="POSE")
    pose_fn = {name: fn for name, dur, loop, fn in CLIPS}

    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        Image = None

    written = []
    for sheet_name, clips in SHEETS:
        tiles = []
        for clip in clips:
            fn = pose_fn[clip]
            sample_t = 0.25 if clip in {
                "Walk", "Run", "Sprint", "CrouchWalk", "SkatePush", "CarryBox",
                "HallowStalk", "Climb", "BikePedal",
            } else 0.5
            apply_pose(rider_arm, fn(sample_t))
            bpy.context.view_layer.update()
            out = LOCAL / f"{sheet_name}_{clip}.png"
            bpy.context.scene.render.filepath = str(out)
            bpy.ops.render.render(write_still=True)
            tiles.append((clip, out))
            print("rendered", clip)

        if Image is None:
            print("PIL missing inside Blender; tiles written, compose with system python")
            continue
        cols = 4
        rows = math.ceil(len(tiles) / cols)
        tw, th, label_h = 320, 420, 28
        sheet = Image.new("RGB", (cols * tw, rows * (th + label_h)), (18, 20, 24))
        draw = ImageDraw.Draw(sheet)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
        except Exception:
            font = ImageFont.load_default()
        for i, (clip, path) in enumerate(tiles):
            im = Image.open(path).convert("RGB")
            r, c = divmod(i, cols)
            x, y = c * tw, r * (th + label_h)
            sheet.paste(im, (x, y))
            draw.rectangle([x, y + th, x + tw, y + th + label_h], fill=(10, 12, 16))
            draw.text((x + 8, y + th + 6), clip, fill=(240, 230, 210), font=font)
        dest = ART / f"anim-pack-{sheet_name}.png"
        sheet.save(dest)
        sheet.save(LOCAL / f"{sheet_name}.png")
        written.append(str(dest))
        print("sheet", dest)
    return written


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
    except ImportError:
        blender = os.environ.get("BLENDER", "/tmp/blender/blender-4.2.3-linux-x64/blender")
        os.execv(blender, [blender, "--background", "--python", str(Path(__file__).resolve())])
    render_sheets()
