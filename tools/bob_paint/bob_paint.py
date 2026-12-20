"""Shared Bob -> paint + ink -> GLB pipeline for the OPEN Blender window (Blender MCP).

Never headless. Call from execute_blender_code. Keeps every object in the scene
that you do not pass in untouched. Phases: import_bob -> box_uv / cyl3_uv ->
add_col_steps -> build_ink -> export_glb (+ strip) -> save_blend_copy.
"""
import bmesh
import bpy
import hashlib
import importlib.util
import math
import os
import time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ATLAS_SIZE = 1024
INK_HEX = "#2A1C14"
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.0, 1.0, 1.0)
STEP_MID = (0.80, 0.75, 0.68)
STEP_DARK = (0.56, 0.46, 0.38)


def clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def hex_to_linear(h):
    h = h.lstrip("#")

    def s2l(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(s2l(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def principled(mat):
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def set_defaults(b, rough, spec, metallic=0.0):
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Specular IOR Level"].default_value = spec
    for k, v in (("Coat Weight", 0.0), ("Sheen Weight", 0.0), ("Subsurface Weight", 0.0),
                 ("Transmission Weight", 0.0), ("Emission Strength", 0.0), ("Alpha", 1.0)):
        if k in b.inputs:
            b.inputs[k].default_value = v


# ------------------------------------------------------------- materials ----
def make_painted_material(name, image, roughness=0.90, specular=0.10):
    """Atlas texture multiplied by the 3-step Col attribute (same look as other props)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = False
    nt = m.node_tree
    b = principled(m)
    set_defaults(b, roughness, specular)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "AtlasTex"
    tex.image = image
    tex.interpolation = "Linear"
    tex.location = (-520, 260)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.name = "ColAttr"
    vc.layer_name = "Col"
    vc.location = (-520, -40)
    mixn = nt.nodes.new("ShaderNodeMix")
    mixn.name = "ColMultiply"
    mixn.data_type = "RGBA"
    mixn.blend_type = "MULTIPLY"
    mixn.location = (-240, 140)
    mixn.inputs[0].default_value = 1.0
    nt.links.new(tex.outputs["Color"], mixn.inputs[6])
    nt.links.new(vc.outputs["Color"], mixn.inputs[7])
    nt.links.new(mixn.outputs[2], b.inputs["Base Color"])
    return m


def make_ink_material(name="ink"):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    b = principled(m)
    r, g, bl = hex_to_linear(INK_HEX)
    b.inputs["Base Color"].default_value = (r, g, bl, 1.0)
    set_defaults(b, 1.0, 0.0)
    return m


def load_atlas(path, image_name, size=ATLAS_SIZE):
    img = bpy.data.images.get(image_name)
    if img is None:
        img = bpy.data.images.load(path)
        img.name = image_name
    img.colorspace_settings.name = "sRGB"
    img.pack()
    return img


# --------------------------------------------------------------- import -----
def weld_stats(me):
    tmp = me.copy()
    bm = bmesh.new()
    bm.from_mesh(tmp)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    bound = sum(1 for e in bm.edges if e.is_boundary)
    vol0 = bm.calc_volume(signed=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    vol1 = bm.calc_volume(signed=True)
    merged = len(bm.verts)
    bm.free()
    bpy.data.meshes.remove(tmp)
    return {"merged_verts": merged, "nonmanifold": nonman, "boundary": bound,
            "vol_signed": round(vol0, 6), "vol_after_recalc": round(vol1, 6),
            "normals_outward": vol0 > 0 and abs(vol0 - vol1) <= 1e-5 * max(1.0, abs(vol0))}


def import_bob(glb_path, name_map=None):
    """Import a Bob GLB. Returns (objects, seconds, stats_per_object)."""
    before = set(bpy.data.objects)
    t0 = time.perf_counter()
    bpy.ops.import_scene.gltf(filepath=glb_path)
    secs = time.perf_counter() - t0
    objs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    extra = [o for o in bpy.data.objects if o not in before and o.type != "MESH"]
    for o in extra:
        bpy.data.objects.remove(o, do_unlink=True)
    stats = {}
    for o in objs:
        if name_map and o.name in name_map:
            o.name = name_map[o.name]
            o.data.name = o.name
        me = o.data
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        info = {"tris": tris, "verts": len(me.vertices), "mats": [m.name if m else None for m in me.materials],
                "scale": [round(v, 4) for v in o.scale], "loc": [round(v, 4) for v in o.location],
                "dims": [round(v, 4) for v in o.dimensions], "uvs": len(me.uv_layers)}
        info.update(weld_stats(me))
        stats[o.name] = info
    return objs, secs, stats


# ------------------------------------------------------------------- UV -----
def _uv_layer(me):
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    uv = me.uv_layers.new(name="UVMap")
    me.uv_layers.active = uv
    uv.active_render = True
    return uv


def box_uv(obj, rect, atlas_size=ATLAS_SIZE, flip_u=False):
    """Box / trim UV: each face is fitted to the tile rect. v follows world up
    for side faces (top of the face = tile top), x/y for top and bottom faces."""
    me = obj.data
    uv = _uv_layer(me)
    vs = me.vertices
    x0, y0, x1, y1 = rect
    tw, th = x1 - x0, y1 - y0
    for poly in me.polygons:
        nb = poly.normal
        cos = [vs[me.loops[li].vertex_index].co for li in poly.loop_indices]
        if abs(nb.z) >= 0.7:
            us = [c.x for c in cos]
            vv = [c.y for c in cos]
        elif abs(nb.x) >= abs(nb.y):
            us = [c.y for c in cos]
            vv = [-c.z for c in cos]
        else:
            us = [c.x for c in cos]
            vv = [-c.z for c in cos]
        ulo, uhi = min(us), max(us)
        vlo, vhi = min(vv), max(vv)
        for li, u, v in zip(poly.loop_indices, us, vv):
            fu = (u - ulo) / (uhi - ulo) if uhi - ulo > 1e-9 else 0.5
            fv = (v - vlo) / (vhi - vlo) if vhi - vlo > 1e-9 else 0.5
            if flip_u:
                fu = 1.0 - fu
            px = x0 + clamp01(fu) * tw
            py = y0 + clamp01(fv) * th
            uv.data[li].uv = (px / atlas_size, 1.0 - py / atlas_size)
    return uv


def cyl3_uv(obj, side, top, bottom, atlas_size=ATLAS_SIZE, axis_y_front=0.0):
    """Round prop: side faces wrap the Side tile once (front +Y at u 0.5),
    lid faces map planarly to Top, base faces to Bottom. Tiles are rects."""
    me = obj.data
    uv = _uv_layer(me)
    vs = me.vertices
    zmax = max(v.co.z for v in vs)
    rmax = max(math.hypot(v.co.x, v.co.y) for v in vs)
    sx0, sy0, sx1, sy1 = side
    tx0, ty0, tx1, ty1 = top
    bx0, by0, bx1, by1 = bottom
    for poly in me.polygons:
        nb = poly.normal
        c = poly.center
        if nb.z > 0.6 and c.z > 0.80 * zmax:
            tile, planar = top, True
        elif nb.z < -0.6:
            tile, planar = bottom, True
        else:
            tile, planar = side, False
        x0, y0, x1, y1 = tile
        tw, th = x1 - x0, y1 - y0
        if planar:
            for li in poly.loop_indices:
                co = vs[me.loops[li].vertex_index].co
                px = x0 + clamp01((co.x + rmax) / (2 * rmax)) * tw
                py = y0 + clamp01((rmax - co.y) / (2 * rmax)) * th
                uv.data[li].uv = (px / atlas_size, 1.0 - py / atlas_size)
        else:
            tc = math.atan2(c.x, c.y) + axis_y_front
            uc = (tc / (2.0 * math.pi) + 0.5) % 1.0
            for li in poly.loop_indices:
                co = vs[me.loops[li].vertex_index].co
                ti = math.atan2(co.x, co.y) + axis_y_front
                d = (ti - tc + math.pi) % (2.0 * math.pi) - math.pi
                u = clamp01(uc + d / (2.0 * math.pi))
                v = clamp01(1.0 - co.z / zmax)
                uv.data[li].uv = ((x0 + u * tw) / atlas_size, 1.0 - (y0 + v * th) / atlas_size)
    return uv


def add_col_steps(obj):
    """3-step light attribute Col (top light, sides mid, down faces dark)."""
    me = obj.data
    me.update()
    old = me.color_attributes.get("Col")
    if old is not None:
        me.color_attributes.remove(old)
    attr = me.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    counts = [0, 0, 0]
    for p in me.polygons:
        dd = p.normal.dot(LIGHT)
        if dd >= 0.20:
            col, k = STEP_LIGHT, 0
        elif dd >= -0.25:
            col, k = STEP_MID, 1
        else:
            col, k = STEP_DARK, 2
        counts[k] += 1
        for li in p.loop_indices:
            attr.data[li].color_srgb = (col[0], col[1], col[2], 1.0)
    me.color_attributes.active_color = attr
    return counts


# ------------------------------------------------------------------ ink -----
def join_objects(objs, name):
    active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = active
        bpy.ops.object.join()
    active.name = name
    active.data.name = name
    return active


def build_ink(src_objs, name, thickness, cap, ink_mat, zmin=0.0, zmax=None):
    """Ink shell from copies of src_objs: weld, flipped Solidify, growth clamp
    (<= cap), ground clamp, keep outer faces only. Returns (ink_obj, stats)."""
    coll = bpy.context.scene.collection
    copies = []
    for src in src_objs:
        c = src.copy()
        c.data = src.data.copy()
        coll.objects.link(c)
        copies.append(c)
    ink = join_objects(copies, name)
    ime = ink.data
    attr = ime.attributes.get("custom_normal")
    if attr is not None:
        ime.attributes.remove(attr)
    bm = bmesh.new()
    bm.from_mesh(ime)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(ime)
    bm.free()
    ime.update()
    for layer in list(ime.uv_layers):
        ime.uv_layers.remove(layer)
    uv = ime.uv_layers.new(name="HullPart")
    for d in uv.data:
        d.uv = (0.5, 0.0)
    for ca in list(ime.color_attributes):
        ime.color_attributes.remove(ca)
    src_verts = len(ime.vertices)
    src_tris = sum(len(p.vertices) - 2 for p in ime.polygons)
    mod = ink.modifiers.new("InkShell", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.use_even_offset = True
    mod.use_quality_normals = True
    bpy.ops.object.select_all(action="DESELECT")
    ink.select_set(True)
    bpy.context.view_layer.objects.active = ink
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ime = ink.data
    if len(ime.vertices) != 2 * src_verts:
        raise RuntimeError("solidify verts %d != 2 x %d" % (len(ime.vertices), src_verts))
    maxdisp = 0.0
    clamped = grounded = capped = 0
    for i in range(src_verts):
        o0 = ime.vertices[i].co
        dv = ime.vertices[src_verts + i].co - o0
        dl = dv.length
        if dl > cap:
            ime.vertices[src_verts + i].co = o0 + dv * (cap / dl)
            clamped += 1
            dl = cap
        if dl > maxdisp:
            maxdisp = dl
        if o0.z >= zmin and ime.vertices[src_verts + i].co.z < zmin:
            ime.vertices[src_verts + i].co.z = zmin
            grounded += 1
        if zmax is not None and ime.vertices[src_verts + i].co.z > zmax:
            ime.vertices[src_verts + i].co.z = zmax
            capped += 1
    ime.update()
    bm = bmesh.new()
    bm.from_mesh(ime)
    bm.verts.ensure_lookup_table()
    inner = [f for f in bm.faces if all(v.index < src_verts for v in f.verts)]
    bmesh.ops.delete(bm, geom=inner, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(ime)
    bm.free()
    ime.update()
    ime.validate()
    ime.materials.clear()
    ime.materials.append(ink_mat)
    for poly in ime.polygons:
        poly.material_index = 0
    out_tris = sum(len(p.vertices) - 2 for p in ime.polygons)
    assert out_tris == src_tris, (out_tris, src_tris)
    ink["audit_role"] = "ink"
    ink["ink_thickness"] = thickness
    ink["ink_max_growth"] = round(maxdisp, 5)
    stats = {"src_verts": src_verts, "src_tris": src_tris, "out_tris": out_tris,
             "maxdisp": round(maxdisp, 5), "clamped": clamped, "grounded": grounded, "zcap": capped}
    return ink, stats


# --------------------------------------------------------------- export -----
def export_glb(objs, path, extras=None, max_bytes=1200 * 1024):
    root = objs[0]
    for k, v in (extras or {}).items():
        root[k] = v
    scn = bpy.context.scene
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    kw = dict(
        filepath=path, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_animations=False, export_skins=False,
        export_draco_mesh_compression_enable=False, export_meshopt_compression_enable=False,
        export_extras=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
        export_image_format="AUTO", export_morph=False, export_cameras=False, export_lights=False,
    )
    valid = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    for k in [k for k in kw if k not in valid]:
        kw.pop(k)
    stray = {k: scn[k] for k in list(scn.keys()) if k.startswith("blendermcp")}
    for k in stray:
        del scn[k]
    bpy.ops.export_scene.gltf(**kw)
    for k, v in stray.items():
        scn[k] = v
    s2 = importlib.util.spec_from_file_location("bob_strip", os.path.join(HERE, "strip_glb_extras.py"))
    m2 = importlib.util.module_from_spec(s2)
    s2.loader.exec_module(m2)
    m2.strip(path)
    nbytes = os.path.getsize(path)
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if max_bytes:
        assert nbytes < max_bytes, nbytes
    return {"bytes": nbytes, "sha256": sha}


def save_blend_copy(path):
    """Save an editable copy without changing the open file path."""
    bpy.ops.wm.save_as_mainfile(filepath=path, check_existing=False, compress=True, copy=True)
    return os.path.getsize(path)
