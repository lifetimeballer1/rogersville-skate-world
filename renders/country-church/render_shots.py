"""Country-church QA renders (not shipped): run inside the live Blender with
render_cc(). Renders front, left (west), right (east), back, roof,
three-quarter from both front corners and a night shot into renders/country-church/.
Adds a temp camera, sun, world and ground, then removes them and restores the
previous scene.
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


def render_cc(which="all"):
    prev = bpy.context.window.scene
    scn = bpy.data.scenes.get("CountryChurch")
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
    L = Vector((0.4, 0.5, 0.75)).normalized()   # front +Y so sun comes from above-front
    # sun +Z axis points to the light source: (0.4, 0.5, 0.75) = above the FRONT (+Y)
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
    if which == "night":
        for o in (g, sun, cam):
            bpy.data.objects.remove(o, do_unlink=True)
        scn.camera = None
        print("RENDERS_DONE", OUT)
        return
    # front of model is +Y in Blender (spec -Z); model 15.0 x 21.0 x 12.0 m, centre z 6.0
    shot("country-church_qa_front", (1400, 800), (0, 34, 6.0), (0, 0, 6.0), ortho=25.0)
    shot("country-church_qa_west_side", (1100, 760), (30, 0, 6.0), (0, 0, 6.0), ortho=24.0)
    shot("country-church_qa_east_side", (1100, 760), (-30, 0, 6.0), (0, 0, 6.0), ortho=24.0)
    shot("country-church_qa_back", (1400, 800), (0, -34, 6.0), (0, 0, 6.0), ortho=25.0)
    shot("country-church_qa_roof", (1300, 1000), (0, 0.02, 45), (0, 0, 6.0), ortho=24.0)
    shot("country-church_qa_three_quarter", (1400, 860), (18.0, 24.0, 12.5), (0.4, 0.0, 5.5), lens=36)
    shot("country-church_qa_three_quarter_east", (1400, 860), (-18.0, 24.0, 12.5), (-0.4, 0.0, 5.5), lens=36)
    if which in ("all", "night"):
        set_night()
        shot("country-church_qa_night", (1400, 860), (18.0, 24.0, 12.5), (0.4, 0.0, 5.5), lens=36)

    for o in (g, sun, cam):
        bpy.data.objects.remove(o, do_unlink=True)
    scn.camera = None
    print("RENDERS_DONE", OUT)
