"""Gym roof fix pass QA renders (not shipped). Run inside the live Blender
with render_gym('all') after the gym .blend is the open scene.

Outputs in renders/school-gym-the-gym/:
- school-gym-the-gym_day_roof_390x844.png / _night_roof_390x844.png
  front-right elevated 3/4 (whole building, roof barrel, ridge vent, louvers)
- school-gym-the-gym_day_roof_rear_right_390x844.png / _night_... (G9 mask source)
- school-gym-the-gym_day_roof_rear_left_390x844.png / _night_... (mirror)
- school-gym-the-gym_day_roof_ridge_closeup_390x844.png / _night_... (phone closeup)
- school-gym-the-gym_day_roof_louver_closeup_390x844.png / _night_... (phone closeup)
- school-gym-the-gym_day_qa_roof_vent_long_posX.png / _negX.png and night:
    closeups of both long sloped slat banks of Roof_Ridge_Vent (SG-05/SG-11)
- school-gym-the-gym_qa_roof_top.png + qa_doors_front/back/side (QA checks)

Adds a temp camera, sun, world and ground, then removes them. Model is the
current gym scene. Front is +Y in Blender, up is +Z.
"""
import math
import os

import bpy
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
ONLY = None


def _srgb(h):
    h = h.lstrip("#")
    def f(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(int(h[0:2], 16)), f(int(h[2:4], 16)), f(int(h[4:6], 16)))


def _mat(name, color):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = 1.0
    return m


def render_gym(which="all"):
    scn = bpy.context.window.scene if bpy.context.window else bpy.context.scene
    _render(scn, which)


def _render(scn, which="all"):
    try:
        scn.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception:
        scn.render.engine = "BLENDER_EEVEE"
    scn.render.film_transparent = False
    scn.view_settings.view_transform = "Standard"
    scn.view_settings.look = "None"
    scn.view_settings.exposure = 0.94

    old_world = scn.world
    w = bpy.data.worlds.new("R_GymWorld")
    scn.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    mix = nt.nodes.new("ShaderNodeMixShader")
    cam_bg = nt.nodes.new("ShaderNodeBackground")
    amb_bg = nt.nodes.new("ShaderNodeBackground")
    lp = nt.nodes.new("ShaderNodeLightPath")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(amb_bg.outputs[0], mix.inputs[1])
    nt.links.new(cam_bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    cam_bg.inputs[1].default_value = 1.0
    amb_bg.inputs[1].default_value = 1.0

    # ground context only, temp
    me = bpy.data.meshes.new("R_Ground")
    me.from_pydata([(-200, 200, -0.002), (200, 200, -0.002), (200, -200, -0.002), (-200, -200, -0.002)],
                   [], [(0, 1, 2, 3)])
    me.update()
    g = bpy.data.objects.new("R_Ground", me)
    scn.collection.objects.link(g)
    me.materials.append(_mat("R_GroundMat", (0.20, 0.19, 0.16)))

    ld = bpy.data.lights.new("R_Sun", "SUN")
    ld.angle = math.radians(8)
    sun = bpy.data.objects.new("R_Sun", ld)
    scn.collection.objects.link(sun)
    cd = bpy.data.cameras.new("R_Cam")
    cam = bpy.data.objects.new("R_Cam", cd)
    scn.collection.objects.link(cam)
    scn.camera = cam

    def set_day():
        cam_bg.inputs[0].default_value = (*_srgb("#dcc8a4"), 1.0)
        amb_bg.inputs[0].default_value = (*_srgb("#aeb8b8"), 1.0)
        amb_bg.inputs[1].default_value = 0.55
        ld.color = _srgb("#ffd2a0")
        ld.energy = 3.25
        sun.rotation_euler = Vector((-0.62, 0.66, 0.42)).normalized().to_track_quat("Z", "Y").to_euler()
        scn.view_settings.exposure = 0.94

    def set_night():
        cam_bg.inputs[0].default_value = (*_srgb("#0c1826"), 1.0)
        amb_bg.inputs[0].default_value = (*_srgb("#6d8098"), 1.0)
        amb_bg.inputs[1].default_value = 0.85
        ld.color = _srgb("#b4c6da")
        ld.energy = 1.85
        sun.rotation_euler = Vector((0.42, -0.58, 0.70)).normalized().to_track_quat("Z", "Y").to_euler()
        scn.view_settings.exposure = 0.97

    def shot(name, res, pos, tgt, ortho=None, lens=30):
        if ONLY is not None and name not in ONLY:
            return
        scn.render.resolution_x, scn.render.resolution_y = res
        scn.render.resolution_percentage = 100
        scn.render.image_settings.file_format = "PNG"
        scn.render.image_settings.color_mode = "RGB"
        if ortho is not None:
            cd.type = "ORTHO"
            cd.ortho_scale = ortho
        else:
            cd.type = "PERSP"
            cd.lens = lens
        cd.sensor_fit = "AUTO"
        cam.location = pos
        cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(OUT, name + ".png")
        bpy.ops.render.render(write_still=True)

    PHONE = (390, 844)
    set_day()
    if which in ("all", "day", "top"):
        shot("school-gym-the-gym_qa_doors_front", (1100, 800), (0, 35, 4.5), (0, 0, 4.5), ortho=16.0)
        shot("school-gym-the-gym_qa_doors_back", (1100, 800), (0, -35, 4.5), (0, 0, 4.5), ortho=16.0)
        shot("school-gym-the-gym_qa_doors_side", (1200, 800), (35, 0, 4.5), (0, 0, 4.5), ortho=23.0)
        shot("school-gym-the-gym_qa_roof_top", (1200, 800), (0, 0.2, 45), (0, 0.2001, 4.5), ortho=23.0)
        shot("school-gym-the-gym_day_roof_390x844", PHONE, (11.5, 25.5, 14.5), (0.0, 0.1, 4.9), lens=26.5)
        shot("school-gym-the-gym_day_roof_rear_right_390x844", PHONE, (-11.5, -26.0, 14.5), (0.0, 0.2, 4.9), lens=26.5)
        shot("school-gym-the-gym_day_roof_rear_left_390x844", PHONE, (11.5, -26.0, 14.5), (0.0, 0.2, 4.9), lens=26.5)
        shot("school-gym-the-gym_day_roof_ridge_closeup_390x844", PHONE, (4.6, 2.4, 11.4), (0.0, 0.5, 8.42), lens=46)
        shot("school-gym-the-gym_day_roof_louver_closeup_390x844", PHONE, (0.0, 17.0, 7.65), (0.0, 9.9, 7.45), lens=55)
        shot("school-gym-the-gym_qa_roof_vent_long_posX", (900, 500), (4.2, -0.2, 9.55), (0.0, -0.2, 8.58), lens=62)
        shot("school-gym-the-gym_qa_roof_vent_long_negX", (900, 500), (-4.2, -0.2, 9.55), (0.0, -0.2, 8.58), lens=62)
    if which in ("all", "night"):
        set_night()
        shot("school-gym-the-gym_night_roof_390x844", PHONE, (11.5, 25.5, 14.5), (0.0, 0.1, 4.9), lens=26.5)
        shot("school-gym-the-gym_night_roof_rear_right_390x844", PHONE, (-11.5, -26.0, 14.5), (0.0, 0.2, 4.9), lens=26.5)
        shot("school-gym-the-gym_night_roof_rear_left_390x844", PHONE, (11.5, -26.0, 14.5), (0.0, 0.2, 4.9), lens=26.5)
        shot("school-gym-the-gym_night_roof_ridge_closeup_390x844", PHONE, (4.6, 2.4, 11.4), (0.0, 0.5, 8.42), lens=46)
        shot("school-gym-the-gym_night_roof_louver_closeup_390x844", PHONE, (0.0, 17.0, 7.65), (0.0, 9.9, 7.45), lens=55)
        shot("school-gym-the-gym_night_qa_roof_vent_long_posX", (900, 500), (4.2, -0.2, 9.55), (0.0, -0.2, 8.58), lens=62)
        shot("school-gym-the-gym_night_qa_roof_vent_long_negX", (900, 500), (-4.2, -0.2, 9.55), (0.0, -0.2, 8.58), lens=62)

    scn.camera = None
    scn.world = old_world
    for o in (g, sun, cam):
        bpy.data.objects.remove(o, do_unlink=True)
    print("GYM_RENDERS_DONE", OUT)
