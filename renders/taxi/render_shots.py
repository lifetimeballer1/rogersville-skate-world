"""Local QA shots for taxi rendered from the live built Suv scene (not shipped).

Run in the open Blender window on Air12_Lite (MCP execute_blender_code) with
the TrailTaxi scene active and the new GLB already built:
  import importlib.util as u
  s = u.spec_from_file_location("rs", r".../renders/taxi/render_shots.py")
  m = u.module_from_spec(s); s.loader.exec_module(m); m.main()
Writes renders/taxi/taxi_final_{front,back,side,side_left,three_quarter,night_front}.png.
Adds a temp camera, sun and ground to the active scene, renders, removes them.
No factory reset, no GLB import, no scene wipe: Taxi, Suv and others stay.
"""
import math
import os

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
GLB = os.path.join(REPO, "models", "taxi", "taxi.glb")
OUT = HERE


def _mat(name, color):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = 1.0
    return m


def _bounds():
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and not o.name.startswith("R_"):
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                for i in range(3):
                    mn[i] = min(mn[i], w[i])
                    mx[i] = max(mx[i], w[i])
    return mn, mx


def _setup():
    scn = bpy.context.scene
    try:
        scn.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception:
        scn.render.engine = "BLENDER_EEVEE"
    scn.render.film_transparent = False
    scn.view_settings.view_transform = "Standard"
    scn.view_settings.look = "None"
    scn.view_settings.exposure = 0.0
    w = scn.world or bpy.data.worlds.new("R_World")
    scn.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.62, 0.62, 0.62, 1.0)
    bg.inputs[1].default_value = 1.0
    me = bpy.data.meshes.new("R_Ground")
    me.from_pydata([(-200, -200, -0.002), (200, -200, -0.002), (200, 200, -0.002), (-200, 200, -0.002)],
                   [], [(0, 1, 2, 3)])
    me.update()
    g = bpy.data.objects.new("R_Ground", me)
    scn.collection.objects.link(g)
    me.materials.append(_mat("R_Grey", (0.60, 0.60, 0.60)))
    ld = bpy.data.lights.new("R_Sun", "SUN")
    ld.energy = 2.0
    ld.angle = math.radians(15)
    sun = bpy.data.objects.new("R_Sun", ld)
    scn.collection.objects.link(sun)
    sun.rotation_euler = Vector((0.4, 0.5, 0.75)).normalized().to_track_quat("Z", "Y").to_euler()
    cd = bpy.data.cameras.new("R_Cam")
    cd.lens = 50
    cam = bpy.data.objects.new("R_Cam", cd)
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, g, sun, cam


def render_views(suffix):
    scn, g, sun, cam = _setup()
    mn, mx = _bounds()
    ctr = (mn + mx) * 0.5
    size = mx - mn
    cd = cam.data
    cd.type = "ORTHO"
    d = size.length * 2.0
    corners = [Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    views = (("front", (0, 1, 0)), ("back", (0, -1, 0)), ("side", (1, 0, 0)),
             ("side_left", (-1, 0, 0)), ("three_quarter", (0.55, 0.80, 0.30)))
    for name, dirv in views:
        # side_left is lit from the camera side so the primer door and fuel cap read (not in shade)
        sdir = (-0.4, 0.5, 0.75) if name == "side_left" else (0.4, 0.5, 0.75)
        sun.rotation_euler = Vector(sdir).normalized().to_track_quat("Z", "Y").to_euler()
        cam.location = ctr + Vector(dirv).normalized() * d
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        R = cam.rotation_euler.to_matrix().inverted()
        px = [abs((R @ (c - ctr)).x) for c in corners]
        py = [abs((R @ (c - ctr)).y) for c in corners]
        cd.ortho_scale = max(max(px), max(py)) * 2.0 * 1.12
        scn.render.resolution_x = scn.render.resolution_y = 512
        scn.render.resolution_percentage = 100
        scn.render.filepath = os.path.join(OUT, suffix + "_" + name + ".png")
        bpy.ops.render.render(write_still=True)
    for o in (g, sun, cam):
        bpy.data.objects.remove(o, do_unlink=True)
    scn.camera = None


def render_night(suffix):
    """Lit front night shot: dark blue night world, warm floodlight key from
    front-left, weak cool rim from behind."""
    scn, g, sun, cam = _setup()
    bg = scn.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.030, 0.045, 0.070, 1.0)
    bg.inputs[1].default_value = 1.0
    gm = bpy.data.materials.get("R_Grey")
    for n in gm.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = (0.075, 0.085, 0.105, 1.0)
    sun.data.energy = 0.30
    sun.data.color = (0.62, 0.74, 1.0)
    sun.rotation_euler = Vector((-0.35, -0.55, 0.75)).normalized().to_track_quat("Z", "Y").to_euler()
    kd = bpy.data.lights.new("R_Key", "AREA")
    kd.energy = 700.0
    kd.size = 3.0
    kd.color = (1.0, 0.86, 0.66)
    key = bpy.data.objects.new("R_Key", kd)
    scn.collection.objects.link(key)
    key.location = (1.5, 4.0, 2.8)
    key.rotation_euler = (Vector((0.0, -0.5, 0.85)) - key.location).to_track_quat("-Z", "Y").to_euler()
    mn, mx = _bounds()
    ctr = (mn + mx) * 0.5
    size = mx - mn
    cd = cam.data
    cd.type = "ORTHO"
    d = size.length * 2.0
    dirv = Vector((0.18, 1.0, 0.06)).normalized()
    cam.location = ctr + dirv * d
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    corners = [Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    R = cam.rotation_euler.to_matrix().inverted()
    px = [abs((R @ (c - ctr)).x) for c in corners]
    py = [abs((R @ (c - ctr)).y) for c in corners]
    cd.ortho_scale = max(max(px), max(py)) * 2.0 * 1.12
    scn.render.resolution_x = scn.render.resolution_y = 512
    scn.render.resolution_percentage = 100
    scn.render.filepath = os.path.join(OUT, suffix + "_night_front.png")
    bpy.ops.render.render(write_still=True)
    for o in (g, sun, cam, key):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.lights.remove(kd)
    scn.camera = None


def main():
    scn = bpy.context.scene
    if scn.name != "Taxi":
        raise RuntimeError("activate the Taxi scene first; no scene wipe or GLB import")
    mn, mx = _bounds()
    print("LIVE BOUNDS", tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx))
    render_views("taxi_final")
    render_night("taxi_final")
    print("RENDER_DONE")


if __name__ == "__main__":
    main()
