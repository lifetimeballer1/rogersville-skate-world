# Times the OLD live Blender shape build of the same prop (prop-steel-drum:
# 11 hand-authored parts, 956 tris) in the OPEN Blender window, without
# touching any existing object. Only the old builder's geometry + mesh + UV +
# Col functions are loaded (AST), run into temp objects, then removed.
import ast
import bpy
import importlib.util
import math
import os
import time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.abspath(os.path.join(HERE, "..", "prop-steel-drum", "build"))
SRC = os.path.join(OLD, "build_prop_steel_drum.py")
spec = importlib.util.spec_from_file_location("old_layout", os.path.join(OLD, "layout.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

WANT = ["profile_pts", "centroid", "gen_prism", "gen_bipyramid", "build_geom", "signed_volume",
        "clamp01", "_hull2d", "assign_uv", "add_col_steps"]
tree = ast.parse(open(SRC, encoding="utf-8").read())
mod = ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in WANT],
                 type_ignores=[])
ns = {"bpy": bpy, "math": math, "Vector": Vector, "L": L,
      "LIGHT": Vector((0.4, 0.5, 0.75)).normalized(),
      "STEP_LIGHT": (1.0, 1.0, 1.0), "STEP_MID": (0.80, 0.75, 0.68), "STEP_DARK": (0.56, 0.46, 0.38)}
exec(compile(mod, SRC, "exec"), ns)
to_bl = lambda v: (v[0], -v[2], v[1])
rects = L.tile_rects()
coll = bpy.context.scene.collection
tmp_mat = bpy.data.materials.new("_OldLaneTmpMat")
made = []
t_geo = 0.0
t_mesh = 0.0
t0 = time.perf_counter()
for p in L.PARTS:
    name = p[0]
    a = time.perf_counter()
    vs, fs = ns["build_geom"](p)
    b = time.perf_counter()
    t_geo += b - a
    bvs = [to_bl(v) for v in vs]
    me = bpy.data.meshes.new("_OldLane_" + name)
    me.from_pydata(bvs, [], fs)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = False
    obj = bpy.data.objects.new("_OldLane_" + name, me)
    coll.objects.link(obj)
    me.materials.append(tmp_mat)
    for poly in me.polygons:
        poly.material_index = 0
    ns["assign_uv"](obj, p, rects[name])
    ns["add_col_steps"](obj)
    made.append((obj, me))
    t_mesh += time.perf_counter() - b
total = time.perf_counter() - t0
tris = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o, _ in made)
print("OLD_LANE parts=%d tris=%d geometry=%.4fs mesh+uv+col=%.4fs total=%.4fs" % (
    len(made), tris, t_geo, t_mesh, total))
for o, me in made:
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
bpy.data.materials.remove(tmp_mat)
print("OLD_LANE cleaned, objects now", len(bpy.data.objects))
