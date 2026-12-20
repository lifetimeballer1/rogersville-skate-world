"""Redrock-fuel QA renders (not shipped): run inside the live Blender with
render_rf(). Renders front (+Y Blender), east side (+X), west side (-X), back,
roof (top ortho), three-quarter from both front corners and a night shot into
renders/redrock-fuel/. Adds a temp camera, sun, world and ground, then removes
them and restores the previous scene. Model 24.0 x 16.0 x 7.8 m, centre
(0, 0, 3.9); front faces +Y in Blender.
"""
import math
import os

import bpy
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
ONLY = None   # optional list of shot names to render (resume a cut-off batch)


def _mat(name, color):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = 1.0
    return m


def render_rf(which="all"):
    prev = bpy.context.window.scene
    scn = bpy.data.scenes.get("RedrockFuel")
    bpy.context.window.scene = scn
    try:
        _render(scn, which)
    finally:
        bpy.context.window.scene = prev


def _render(scn, which="all"):
    try:
        scn.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception:
        scn.render.engine = "BLENDER_EEVEE"
    scn.render.film_transparent = False
    scn.view_settings.view_transform = "Standard"
    scn.view_settings.look = "None"
    scn.view_settings.exposure = 0.0
    w = bpy.data.worlds.new("R_World")
    scn.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[1].default_value = 1.0

    me = bpy.data.meshes.new("R_Ground")
    me.from_pydata([(-200, 200, -0.002), (200, 200, -0.002), (200, -200, -0.002), (-200, -200, -0.002)],
                   [], [(0, 1, 2, 3)])
    me.update()
    g = bpy.data.objects.new("R_Ground", me)
    scn.collection.objects.link(g)
    me.materials.append(_mat("R_GroundMat", (0.42, 0.39, 0.34)))

    ld = bpy.data.lights.new("R_Sun", "SUN")
    ld.angle = math.radians(12)
    sun = bpy.data.objects.new("R_Sun", ld)
    scn.collection.objects.link(sun)
    sun.rotation_euler = Vector((0.4, 0.5, 0.75)).normalized().to_track_quat("Z", "Y").to_euler()

    cd = bpy.data.cameras.new("R_Cam")
    cam = bpy.data.objects.new("R_Cam", cd)
    scn.collection.objects.link(cam)
    scn.camera = cam

    def set_day():
        bg.inputs[0].default_value = (0.62, 0.62, 0.60, 1.0)
        ld.color = (1.0, 0.96, 0.88)
        ld.energy = 2.6
        scn.view_settings.exposure = 0.0

    def set_night():
        bg.inputs[0].default_value = (0.055, 0.09, 0.14, 1.0)
        ld.color = (0.62, 0.72, 0.86)
        ld.energy = 1.3
        sun.rotation_euler = Vector((0.35, 0.55, 0.75)).normalized().to_track_quat("Z", "Y").to_euler()
        scn.view_settings.exposure = 0.4

    def shot(name, res, pos, tgt, ortho=None, lens=40):
        if ONLY is not None and name not in ONLY:
            return
        scn.render.resolution_x, scn.render.resolution_y = res
        scn.render.resolution_percentage = 100
        scn.render.image_settings.file_format = "PNG"
        if ortho is not None:
            cd.type = "ORTHO"
            cd.ortho_scale = ortho
        else:
            cd.type = "PERSP"
            cd.lens = lens
        cam.location = pos
        cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(OUT, name + ".png")
        bpy.ops.render.render(write_still=True)

    set_day()
    if which != "night":
        shot("redrock-fuel_qa_front", (1400, 700), (0, 40, 3.9), (0, 0, 3.9), ortho=27.0)
        shot("redrock-fuel_qa_west_side", (1200, 700), (-40, 0, 3.9), (0, 0, 3.9), ortho=19.0)
        shot("redrock-fuel_qa_east_side", (1200, 700), (40, 0, 3.9), (0, 0, 3.9), ortho=19.0)
        shot("redrock-fuel_qa_back", (1400, 700), (0, -40, 3.9), (0, 0, 3.9), ortho=27.0)
        shot("redrock-fuel_qa_roof", (1300, 950), (0, 0.02, 50), (0, 0, 3.9), ortho=28.0)
        shot("redrock-fuel_qa_three_quarter", (1400, 800), (22.0, 26.0, 11.0), (0.0, 0.0, 3.4), lens=32)
        shot("redrock-fuel_qa_three_quarter_west", (1400, 800), (-22.0, 26.0, 11.0), (-0.5, 0.0, 3.4), lens=32)
        # M26 QA: day-lit east/entry surfaces with a frontal sun (-0.5, 0.6, 0.5); game Noon shadows these sides.
        sun.rotation_euler = Vector((-0.5, 0.6, 0.5)).normalized().to_track_quat("Z", "Y").to_euler()
        shot("redrock-fuel_qa_side_daylit", (1200, 700), (-40, 0, 3.9), (0, 0, 3.9), ortho=19.0)
        shot("redrock-fuel_qa_entry_daylit", (1200, 800), (0, 12, 1.7), (0, 0, 1.55), lens=30)
        sun.rotation_euler = Vector((0.4, 0.5, 0.75)).normalized().to_track_quat("Z", "Y").to_euler()
    if which in ("all", "night"):
        set_night()
        shot("redrock-fuel_qa_night", (1400, 800), (22.0, 26.0, 11.0), (0.0, 0.0, 3.4), lens=32)

    for o in (g, sun, cam):
        bpy.data.objects.remove(o, do_unlink=True)
    scn.camera = None
    print("RENDERS_DONE", OUT)
