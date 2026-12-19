"""Live Blender build for bicycle (run through MCP execute_blender_code).

Stages, called from the open Blender 5.3.1 window on Air12_Lite:
  init_scene()        new `Bicycle` scene (other scenes untouched) + paint material
  build_parts(names)  painted parts (all parts by default), UV + 3-step Col
  build_ink()         one merged ink hull over static hull parts (no wheels/cranks/detail), Solidify 0.014 m
  finalize()          join Paint + wheel_F/R + crank_L/R meshes, root, save .blend,
                      export GLB, strip MCP extras, check materials + nodes + size

Game bike hook waiver: 2 materials (`ink`, `mat_bicycle`), 6 draws:
Bicycle_Paint, Bicycle_ink, wheel_F, wheel_R, crank_L, crank_R.
Real wheel meshes on both wheels, no wheel empties, no glass, no tail-light material.
"""
import hashlib
import json
import math
import os
import struct
import sys

import bmesh
import bpy
from mathutils import Vector

WS = r"C:/Users/Bubs/.config/freebuff-desktop/local-projects/11f00a7d-e1b2-48ac-abf4-b3d0ff0f748f"
BUILD = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(WS, "skate-refs")
OUT_DIR = os.path.join(REPO, "models", "bicycle")
BLEND = os.path.join(OUT_DIR, "bicycle.blend")
GLB = os.path.join(OUT_DIR, "bicycle.glb")
ATLAS = os.path.join(OUT_DIR, "bicycle-paint.png")
LOG = os.path.join(BUILD, "build.log")
while BUILD in sys.path:
    sys.path.remove(BUILD)
sys.path.insert(0, BUILD)
import importlib
for _m in ("layout", "geometry", "strip_glb_extras"):
    sys.modules.pop(_m, None)
import layout as L  # noqa: E402
import geometry as G  # noqa: E402
import strip_glb_extras as STRIP  # noqa: E402
assert os.path.dirname(os.path.abspath(L.__file__)) == BUILD, L.__file__

PREFIX = "Bicycle"
ATLAS_PX = L.ATLAS
INK_HEX = "2A1C14"
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.00, 1.00, 1.00)
STEP_MID = (0.80, 0.75, 0.68)
STEP_DARK = (0.56, 0.46, 0.38)
PAINT_MATS = ["mat_bicycle"]
AUDIT_SIZE = "0.700,1.720,1.165"


def log(*a):
    txt = " ".join(str(x) for x in a)
    print(txt, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(txt + "\n")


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


def make_painted_material(name, img):
    old = bpy.data.materials.get(name)
    if old is not None:
        bpy.data.materials.remove(old, do_unlink=True)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    b = principled(m)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Specular IOR Level"].default_value = 0.10
    for k, v in (("Coat Weight", 0.0), ("Sheen Weight", 0.0), ("Subsurface Weight", 0.0),
                 ("Transmission Weight", 0.0), ("Emission Strength", 0.0), ("Alpha", 1.0)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "AtlasTex"
    tex.image = img
    tex.interpolation = "Linear"
    tex.location = (-520, 260)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.name = "ColAttr"
    vc.layer_name = "Col"
    vc.location = (-520, -40)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.name = "ColMultiply"
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.location = (-240, 140)
    mix.inputs[0].default_value = 1.0
    nt.links.new(tex.outputs["Color"], mix.inputs[6])
    nt.links.new(vc.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def make_ink_material():
    m = bpy.data.materials.get("ink")
    if m is None:
        m = bpy.data.materials.new("ink")
    m.use_nodes = True
    m.use_backface_culling = True
    b = principled(m)
    r, g, bl = hex_to_linear(INK_HEX)
    b.inputs["Base Color"].default_value = (r, g, bl, 1.0)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    for k, v in (("Coat Weight", 0.0), ("Sheen Weight", 0.0), ("Subsurface Weight", 0.0),
                 ("Transmission Weight", 0.0), ("Emission Strength", 0.0), ("Alpha", 1.0)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    return m


def _active_scene():
    scn = bpy.data.scenes.get("Bicycle")
    if scn is None:
        raise RuntimeError("Bicycle scene not created; run init_scene() first")
    win = bpy.context.window
    if win is not None and win.scene != scn:
        win.scene = scn
    return scn


def _coll(scn):
    c = bpy.data.collections.get("BicycleParts")
    if c is None:
        c = bpy.data.collections.new("BicycleParts")
        scn.collection.children.link(c)
    return c


def init_scene():
    with open(LOG, "w", encoding="utf-8") as fh:
        fh.write("start bicycle build\n")
    try:
        if bpy.context.object is not None and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
    except Exception as e:
        log("mode reset:", e)
    scn = bpy.data.scenes.get("Bicycle")
    if scn is not None:
        for o in list(scn.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        c = bpy.data.collections.get("BicycleParts")
        if c is not None:
            bpy.data.collections.remove(c)
    else:
        scn = bpy.data.scenes.new("Bicycle")
    for nm in PAINT_MATS:
        old = bpy.data.materials.get(nm)
        if old is not None:
            bpy.data.materials.remove(old, do_unlink=True)
    for blk in list(bpy.data.images):
        if blk.name.startswith("TX_Bicycle_paint"):
            try:
                bpy.data.images.remove(blk)
            except Exception:
                pass
    for blk in list(bpy.data.meshes):
        if blk.users == 0:
            try:
                bpy.data.meshes.remove(blk)
            except Exception:
                pass
    win = bpy.context.window
    if win is not None:
        win.scene = scn
    scn.unit_settings.system = "METRIC"
    scn.unit_settings.scale_length = 1.0
    scn["audit_class"] = L.CLASS
    scn["audit_size_m"] = AUDIT_SIZE
    scn["audit_expected_parts"] = ",".join(p[0] for p in L.PARTS)
    coll = _coll(scn)
    img = bpy.data.images.load(ATLAS, check_existing=False)
    img.name = "TX_Bicycle_paint"
    img.colorspace_settings.name = "sRGB"
    img.pack()
    mats = [make_painted_material(nm, img) for nm in PAINT_MATS]
    im = make_ink_material()
    for other in bpy.data.scenes:
        if other is scn:
            continue
        for o in other.objects:
            if o.type == "MESH" and o.name.endswith("_ink"):
                slots = [s.material for s in o.material_slots]
                if not slots or any(s is None for s in slots):
                    o.data.materials.clear()
                    o.data.materials.append(im)
    log("init_scene ok: scene=%s other_scenes=%s objects=%d mats=[%s]" % (
        scn.name, ",".join(s.name for s in bpy.data.scenes if s is not scn), len(scn.objects),
        ",".join(m.name for m in mats + [im])))
    return {"scene": scn.name, "scenes": [s.name for s in bpy.data.scenes]}


def clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def box_uv(sx_, sy_, sz_, nx, ny, nz, xmin, xmax, ymin, ymax, zmin, zmax):
    if abs(nx) >= abs(ny) and abs(nx) >= abs(nz):
        u = (sz_ - zmin) / max(1e-9, zmax - zmin)
        v = (ymax - sy_) / max(1e-9, ymax - ymin)
    elif abs(ny) >= abs(nz):
        u = (sx_ - xmin) / max(1e-9, xmax - xmin)
        v = (sz_ - zmin) / max(1e-9, zmax - zmin)
    else:
        u = (sx_ - xmin) / max(1e-9, xmax - xmin)
        v = (ymax - sy_) / max(1e-9, ymax - ymin)
    return clamp01(u), clamp01(v)


def assign_uv(obj, p):
    name, kind, prm = p[0], p[6], p[7]
    style = prm.get("style", "")
    tx, ty, s = L.TILES[name]
    x0, y0, x1, y1 = tx, ty, tx + s, ty + s
    me = obj.data
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    uv = me.uv_layers.new(name="UVMap")
    me.uv_layers.active = uv
    uv.active_render = True
    S = [(v.co.x, v.co.z, -v.co.y) for v in me.vertices]
    xs = [q[0] for q in S]
    ys = [q[1] for q in S]
    zs = [q[2] for q in S]
    xmin, xmax, ymin, ymax, zmin, zmax = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    cx, cy, cz = prm.get("cx", p[3][0]), prm.get("cy", p[3][1]), prm.get("cz", p[3][2])
    polar = kind == "ring" or (kind == "cylx" and style in ("chainring", "hub"))
    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, -nb.z, nb.y
        corners = []
        for li in poly.loop_indices:
            sx_, sy_, sz_ = S[me.loops[li].vertex_index]
            r = None
            if kind == "ring":
                dx = sx_ - cx
                dy, dz = sy_ - cy, sz_ - cz
                u = (math.atan2(dz, dy) / (2.0 * math.pi)) % 1.0
                rr = math.hypot(dy, dz)
                rmid = 0.312 if style == "tyre" else 0.270
                psi = math.atan2(dx, rr - rmid)
                v = ((math.pi * 0.5 - psi) / (2.0 * math.pi)) % 1.0
            elif kind == "cylx" and style in ("chainring", "hub"):
                dx, dy = sy_ - cy, sz_ - cz
                u = (math.atan2(dy, dx) / (2.0 * math.pi)) % 1.0
                if abs(nx) > 0.5:
                    r = math.hypot(dx, dy)
                    v = 0.5 + 0.5 * clamp01(r / max(1e-9, prm["radius"]))
                else:
                    u = (math.atan2(dy, dx) / (2.0 * math.pi)) % 1.0
                    v = 0.5 * clamp01((sx_ - xmin) / max(1e-9, xmax - xmin))
            else:
                u, v = box_uv(sx_, sy_, sz_, nx, ny, nz, xmin, xmax, ymin, ymax, zmin, zmax)
            corners.append([li, u, v, r])
        if polar and len(corners) == 3 and kind == "cylx" and abs(nx) > 0.5:
            rs = [(c[3] if c[3] is not None else 1e9) for c in corners]
            ci = rs.index(min(rs))
            if rs[ci] < 0.004:
                others = [c for k, c in enumerate(corners) if k != ci]
                u1, u2 = others[0][1], others[1][1]
                if abs(u1 - u2) > 0.5:
                    if u1 < u2:
                        u1 += 1.0
                    else:
                        u2 += 1.0
                corners[ci][1] = ((u1 + u2) * 0.5) % 1.0
        for li, u, v, _r in corners:
            px = x0 + u * (x1 - x0)
            py = y0 + v * (y1 - y0)
            uv.data[li].uv = (px / ATLAS_PX, 1.0 - py / ATLAS_PX)


def add_col_steps(obj):
    me = obj.data
    me.update()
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


def build_parts(names=None):
    scn = _active_scene()
    coll = _coll(scn)
    wanted = list(names) if names else [p[0] for p in L.PARTS]
    stages = [0, 0, 0]
    made = []
    for p in L.PARTS:
        name = p[0]
        if name not in wanted:
            continue
        old = bpy.data.objects.get(name)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)
        vs, fs = G.build_geom(p)
        kind = p[6]
        if kind == "prism" or kind == "cylx" or kind == "fender":
            pass
        elif G.signed_volume(vs, fs) < 0.0:
            fs = [tuple(reversed(f)) for f in fs]
        # gen_ring winding is fixed in build_geom: recalc here too for the raw path
        if G.signed_volume(vs, fs) < 0.0:
            fs = [tuple(reversed(f)) for f in fs]
        bvs = [G.to_bl(v) for v in vs]
        me = bpy.data.meshes.new(name)
        me.from_pydata(bvs, [], fs)
        me.update()
        smooth = kind == "ring"
        for poly in me.polygons:
            poly.use_smooth = smooth
        obj = bpy.data.objects.new(name, me)
        coll.objects.link(obj)
        mat = bpy.data.materials[L.MATERIAL_OF_MESH[p[1]]]
        me.materials.append(mat)
        for poly in me.polygons:
            poly.material_index = 0
        got = G.tri_count([], fs)
        assert got == p[5], "%s tris %d != %d" % (name, got, p[5])
        assign_uv(obj, p)
        cc = add_col_steps(obj)
        for i in range(3):
            stages[i] += cc[i]
        made.append(name)
    log("build_parts n=%d tris=%d col_steps=%s scene_objs=%d" % (
        len(made), sum(L.PART_BY_NAME[n][5] for n in made), stages, len(scn.objects)))
    return {"built": len(made)}


def deselect_all_scenes():
    win = bpy.context.window
    for sc in bpy.data.scenes:
        for vl in sc.view_layers:
            with bpy.context.temp_override(window=win, scene=sc, view_layer=vl):
                for o in vl.objects:
                    o.select_set(False)


def join_objects(objs):
    active = objs[0]
    if len(objs) == 1:
        return active
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    return active


def build_ink():
    scn = _active_scene()
    coll = _coll(scn)
    old = bpy.data.objects.get(PREFIX + "_ink")
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    ink_mat = bpy.data.materials["ink"]
    copies = []
    for nm in L.HULL_PARTS:
        src = bpy.data.objects.get(nm)
        if src is None:
            raise RuntimeError("missing hull part " + nm)
        c = src.copy()
        c.data = src.data.copy()
        coll.objects.link(c)
        cme = c.data
        for layer in list(cme.uv_layers):
            cme.uv_layers.remove(layer)
        uv = cme.uv_layers.new(name="HullPart")
        for d in uv.data:
            d.uv = (0.0, 1.0)
        copies.append(c)
    ink = join_objects(copies)
    ink.name = PREFIX + "_ink"
    ink.data.name = PREFIX + "_ink"
    ime = ink.data
    ime.update()
    src_tris = sum(len(poly.vertices) - 2 for poly in ime.polygons)
    src_verts = len(ime.vertices)
    want = sum(L.PART_BY_NAME[n][5] for n in L.HULL_PARTS)
    assert src_tris == want, (src_tris, want)
    mod = ink.modifiers.new("InkShell", "SOLIDIFY")
    mod.thickness = L.INK_T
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
    cap = 2.5 * L.INK_T
    maxdisp = 0.0
    clamped = 0
    grounded = 0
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
        if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:
            ime.vertices[src_verts + i].co.z = 0.0
            grounded += 1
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
    for layer in list(ime.uv_layers):
        if layer.name != "HullPart":
            ime.uv_layers.remove(layer)
    if ime.uv_layers.get("HullPart"):
        ime.uv_layers.active = ime.uv_layers["HullPart"]
        ime.uv_layers["HullPart"].active_render = True
    for ca in list(ime.color_attributes):
        ime.color_attributes.remove(ca)
    ime.materials.clear()
    ime.materials.append(ink_mat)
    for poly in ime.polygons:
        poly.material_index = 0
    out_tris = sum(len(poly.vertices) - 2 for poly in ime.polygons)
    log("INK src_verts=%d src_tris=%d -> verts=%d tris=%d maxdisp=%.4f clamped=%d grounded=%d dropped_inner=%d" % (
        src_verts, src_tris, len(ime.vertices), out_tris, maxdisp, clamped, grounded, len(inner)))
    assert out_tris == src_tris, (out_tris, src_tris)
    ink["audit_role"] = "ink"
    ink["ink_thickness"] = L.INK_T
    ink["hull_parts"] = json.dumps([[nm, L.PART_BY_NAME[nm][5]] for nm in L.HULL_PARTS])
    return {"ink_tris": out_tris, "verts": len(ime.vertices), "grounded": grounded}


def _single_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.material_index = 0


def finalize():
    scn = _active_scene()
    coll = _coll(scn)
    objs = {p[0]: bpy.data.objects.get(p[0]) for p in L.PARTS}
    missing = [n for n, o in objs.items() if o is None]
    if missing:
        raise RuntimeError("missing paint parts: " + ", ".join(missing[:8]))
    paint_tris = sum(p[5] for p in L.PARTS)
    ink_tris = sum(L.PART_BY_NAME[n][5] for n in L.HULL_PARTS)
    ink = bpy.data.objects.get(PREFIX + "_ink")
    if ink is None:
        raise RuntimeError("missing Bicycle_ink; run build_ink() first")

    root = bpy.data.objects.new(PREFIX + "_Root", None)
    coll.objects.link(root)
    root.empty_display_size = 0.2
    root["style"] = "painted-ink-bike-hooks-v1"
    root["bike_slug"] = "bicycle"
    root["source_mesh_count"] = len(L.PARTS)
    root["paint_tris"] = paint_tris
    root["ink_tris"] = ink_tris
    root["node_nodes"] = json.dumps([[nm, [round(v, 4) for v in L.ORIGINS[nm]]] for nm in L.WHEEL_NODES])
    for o in list(objs.values()) + [ink]:
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
    bpy.context.view_layer.update()

    if os.path.exists(BLEND):
        os.remove(BLEND)
    bpy.data.libraries.write(BLEND, {scn}, path_remap="NONE", fake_user=False, compress=True)
    log("SAVED %s %d bytes (clean single-scene blend, %d parts + ink + root)" % (
        BLEND, os.path.getsize(BLEND), len(L.PARTS)))

    mat = bpy.data.materials["mat_bicycle"]
    built = {}
    paint = join_objects([objs[n] for n in L.MESH_GROUPS["Paint"]])
    paint.name = PREFIX + "_Paint"
    paint.data.name = PREFIX + "_Paint"
    _single_mat(paint, mat)
    paint.parent = root
    paint.matrix_parent_inverse = root.matrix_world.inverted()
    built["Bicycle_Paint"] = sum(len(poly.vertices) - 2 for poly in paint.data.polygons)
    assert built["Bicycle_Paint"] == sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS["Paint"])

    name_stash = []
    for other in list(bpy.data.objects):
        if other.name in L.WHEEL_NODES:
            orig = other.name
            other.name = "LiveTmp_" + orig
            name_stash.append((other, orig))
    node_objs = []
    for nm in L.WHEEL_NODES:
        w = join_objects([objs[n] for n in L.MESH_GROUPS[nm]])
        w.name = nm
        w.data.name = PREFIX + "_" + nm
        _single_mat(w, mat)
        hub_bl = Vector(G.to_bl(L.ORIGINS[nm]))
        for v in w.data.vertices:
            v.co -= hub_bl
        w.data.update()
        w.location = hub_bl
        w.rotation_euler = (0.0, 0.0, 0.0)
        w.scale = (1.0, 1.0, 1.0)
        w.parent = root
        w.matrix_parent_inverse = root.matrix_world.inverted()
        built[nm] = sum(len(poly.vertices) - 2 for poly in w.data.polygons)
        assert built[nm] == sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS[nm])
        node_objs.append(w)
    bpy.context.view_layer.update()

    export_objs = [root, paint, ink] + node_objs
    deselect_all_scenes()
    for o in export_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    kw = dict(
        filepath=GLB, export_format="GLB", use_selection=True, use_active_scene=True,
        export_yup=True, export_apply=True, export_animations=False, export_skins=False,
        export_draco_mesh_compression_enable=False, export_meshopt_compression_enable=False,
        export_extras=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
        export_image_format="AUTO", export_morph=False, export_cameras=False, export_lights=False,
        export_texcoords=True, export_normals=True, export_tangents=False,
    )
    valid = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    dropped = sorted(k for k in kw if k not in valid)
    for k in dropped:
        kw.pop(k)
    log("EXPORT dropped kwargs:", dropped)
    stray = {k: scn[k] for k in list(scn.keys()) if k.startswith("blendermcp")}
    for k in stray:
        del scn[k]
    bpy.ops.export_scene.gltf(**kw)
    for k, v in stray.items():
        scn[k] = v
    STRIP.strip(GLB)
    for w, nm in zip(node_objs, L.WHEEL_NODES):
        w.name = "BicycleLive_" + nm
    for other, orig in name_stash:
        try:
            other.name = orig
        except Exception:
            pass
    glb_bytes = os.path.getsize(GLB)
    sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest()
    log("EXPORTED %s %d bytes (%.1f KB) sha256=%s" % (GLB, glb_bytes, glb_bytes / 1024.0, sha))
    assert glb_bytes < 1536 * 1024, glb_bytes

    with open(GLB, "rb") as fh:
        gdata = fh.read()
    clen = struct.unpack("<I", gdata[12:16])[0]
    gj = json.loads(gdata[20:20 + clen].decode("utf-8").rstrip("\x00 "))
    gm = {m.get("name"): m for m in gj.get("materials", [])}
    assert sorted(gm) == sorted(PAINT_MATS + ["ink"]), sorted(gm)
    pm = gm["mat_bicycle"]
    pspec = pm.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
    prough = pm.get("pbrMetallicRoughness", {}).get("roughnessFactor", 0.0)
    assert abs(pspec - 0.2) < 0.01, pspec
    assert abs(prough - 0.95) < 0.01, prough
    assert not pm.get("doubleSided", False)
    im = gm["ink"]
    ispec = im.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
    irough = im.get("pbrMetallicRoughness", {}).get("roughnessFactor", 1.0)
    assert abs(ispec) < 1e-6, ispec
    assert abs(irough - 1.0) < 0.01, irough
    assert not im.get("doubleSided", False), "ink material must be single-sided"
    nodes = {n.get("name"): n for n in gj.get("nodes", [])}
    assert sorted(nodes) == sorted(L.NODES), sorted(nodes)
    for nm in L.WHEEL_NODES:
        assert "mesh" in nodes[nm], ("node is not a mesh", nm)
        tr = nodes[nm].get("translation", [0.0, 0.0, 0.0])
        want = L.ORIGINS[nm]
        assert all(abs(tr[i] - want[i]) < 1e-4 for i in range(3)), (nm, tr, want)
    draws = sum(len(m.get("primitives", [])) for m in gj.get("meshes", []))
    assert len(gj.get("meshes", [])) == 6 and draws == 6, (len(gj.get("meshes", [])), draws)
    log("GLBCHECK mats=%s paint_mat spec=%.3f rough=%.3f | ink spec=%.3f rough=%.3f | meshes=%d prims=%d nodes=%d bytes=%d sha=%s" % (
        sorted(gm), pspec, prough, ispec, irough, len(gj.get("meshes", [])), draws,
        len(gj.get("nodes", [])), glb_bytes, sha))
    log("BUILD_DONE")
    return {"glb_bytes": glb_bytes, "sha256": sha, "paint_tris": paint_tris,
            "ink_tris": ink_tris, "materials": sorted(gm), "draws": draws,
            "meshes": len(gj.get("meshes", [])), "nodes": len(gj.get("nodes", [])),
            "node_tris": built}
