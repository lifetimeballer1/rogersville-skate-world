"""Render bright, crisp turnaround, close-up, and lineup contact sheets from exported GLBs."""
import math
import os
import sys
import bpy
from mathutils import Vector

def setup_scene(w, h, bg=(0.56, 0.55, 0.52, 1.0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 24
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    bgn = world.node_tree.nodes.get("Background")
    bgn.inputs[0].default_value = bg
    bgn.inputs[1].default_value = 0.85

    def sun(name, rot, energy, col=(1, 1, 1)):
        l = bpy.data.lights.new(name, "SUN")
        l.energy = energy
        l.color = col
        l.angle = math.radians(18)
        o = bpy.data.objects.new(name, l)
        sc.collection.objects.link(o)
        o.rotation_euler = rot

    # Character faces +Y in Blender! Key from front-left (+Y), fill from front-right, rim from back (-Y)
    sun("key",  (math.radians(52), 0, math.radians(150)), 2.8, (1.0, 0.97, 0.92))
    sun("fill", (math.radians(65), 0, math.radians(-140)), 1.3, (0.90, 0.94, 1.0))
    sun("rim",  (math.radians(60), 0, math.radians(10)), 1.4, (1.0, 0.96, 0.90))

def make_cam(loc, target, ortho_scale=None, lens=55):
    c = bpy.data.cameras.new("Cam")
    o = bpy.data.objects.new("Cam", c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    o.location = Vector(loc)
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale:
        c.type = "ORTHO"
        c.ortho_scale = ortho_scale
    else:
        c.lens = lens
    return o

def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new_objs = [o for o in bpy.data.objects if o not in before]
    # Clear any active action so we render clean T-pose / rest pose
    for o in new_objs:
        if o.type == "ARMATURE" and o.animation_data:
            o.animation_data.action = None
            for t in list(o.animation_data.nla_tracks):
                o.animation_data.nla_tracks.remove(t)
    # Find top-level roots
    roots = [o for o in new_objs if o.parent is None]
    return roots, new_objs

def render_turnaround(glb_path, out_turn_dir, prefix):
    os.makedirs(out_turn_dir, exist_ok=True)
    # Front (+Y), 3/4 (+Y/+X), Back (-Y)
    views = [
        ("front", (0.0, 4.8, 0.92), (0.0, 0.0, 0.90), 2.15),
        ("tq",    (2.8, 3.8, 0.98), (0.0, 0.0, 0.90), 2.15),
        ("back",  (0.0, -4.8, 0.92), (0.0, 0.0, 0.90), 2.15),
    ]
    paths = []
    for tag, loc, tgt, sc in views:
        setup_scene(600, 760)
        import_glb(glb_path)
        make_cam(loc, tgt, ortho_scale=sc)
        out_p = os.path.join(out_turn_dir, f"{prefix}_{tag}.png")
        bpy.context.scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        paths.append(out_p)

    # Head & shoulders closeup
    setup_scene(760, 760)
    import_glb(glb_path)
    make_cam((0.38, 2.2, 1.56), (0.0, 0.0, 1.52), ortho_scale=0.68)
    close_p = os.path.join(out_turn_dir, f"{prefix}_closeup.png")
    bpy.context.scene.render.filepath = close_p
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", paths, close_p)

def render_lineup(glb_paths, out_png, spacing=1.95, w=2000, h=760):
    setup_scene(w, h)
    n = len(glb_paths)
    x0 = -0.5 * (n - 1) * spacing
    for i, gp in enumerate(glb_paths):
        roots, _ = import_glb(gp)
        for r in roots:
            r.location.x += x0 + i * spacing
    span = max(3.6, (n + 0.4) * spacing)
    # Ortho scale = width when w > h
    make_cam((0.0, 6.5, 0.92), (0.0, 0.0, 0.88), ortho_scale=span)
    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print("RENDERED LINEUP:", out_png)

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    mode = argv[0]
    if mode == "turnaround":
        render_turnaround(argv[1], argv[2], argv[3])
    elif mode == "lineup":
        render_lineup(argv[2:], argv[1])
