# Redrock-fuel build (spec models/specs/redrock-fuel.md) - runs LIVE in the open
# Blender window on Air12_Lite through Blender MCP. Never headless, never
# factory reset. Works in its own scene "RedrockFuel" so other live scenes stay
# untouched. Staged roof -> doors -> walls -> ground:
# STAGE=0 creates the scene and the two materials; STAGE=1..4 add parts and
# save a clean single-scene editable blend after each step; STAGE=5 adds the
# preserved-name empties, the merged 0.030 m ink shell, writes the clean
# single-scene blend, joins the paint mesh and exports the GLB.
# 57 parts (57 hull, 0 detail), 3738 paint + 3738 ink tris, 2 draws,
# 2 mats, building class ink 0.030 m. Root node redrock-fuel.
# 65 preserved-name empties (57 parts + 8 mapped old-only names).
import bpy
import bmesh
import hashlib
import importlib.util
import json
import math
import os
import re
from mathutils import Matrix, Vector

STAGE = globals().get("STAGE", "all")
HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("redrock_fuel_layout", os.path.join(HERE, "layout.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

if os.path.basename(HERE) == "build":
    OUT_DIR = os.path.abspath(os.path.join(HERE, ".."))
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
else:
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))
    OUT_DIR = os.path.join(REPO, "models", "redrock-fuel")
ATLAS_DST = os.path.join(OUT_DIR, "redrock-fuel-paint.png")
BLEND = os.path.join(OUT_DIR, "redrock-fuel.blend")
GLB = os.path.join(OUT_DIR, "redrock-fuel.glb")
LOG = os.path.join(HERE, "build.log")
SCENE_NAME = "RedrockFuel"
INK_HEX = "#2A1C14"
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.0, 1.0, 1.0)
STEP_MID = (0.80, 0.75, 0.68)
STEP_DARK = (0.56, 0.46, 0.38)
# P1-2 root cause: the old baked directional Col steps multiplied the east and
# back faces by the dark step (linear 0.27/0.18/0.12) on top of the game light,
# double-darkening the already shaded east wall. All paint faces now use the
# neutral (1, 1, 1) step; the game's own Noon/Night sun + hemisphere shade the
# model and the 3 value bands live in the atlas tiles.
NEUTRAL_LIGHT = (1.0, 1.0, 1.0)
NEUTRAL_MID = (1.0, 1.0, 1.0)
NEUTRAL_DARK = (1.0, 1.0, 1.0)
NEUTRAL_STYLES = tuple(sorted({p[7]["style"] for p in L.PARTS}))
PREFIX = L.PREFIX
PAINTED_MAT = L.MAT_NAME
ATLAS_IMG = L.ATLAS_IMG
TOP_CLAMP = round(L.BOUNDS[3] + 0.030, 4)


def log(*a):
    s = " ".join(str(x) for x in a)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")
    print(s)


def get_scene():
    scn = bpy.data.scenes.get(SCENE_NAME)
    if scn is None:
        scn = bpy.data.scenes.new(SCENE_NAME)
        scn.unit_settings.system = "METRIC"
        scn.unit_settings.scale_length = 1.0
    try:
        bpy.context.window.scene = scn
    except Exception:
        pass
    return scn


def reset_own_scene():
    """Delete only our RedrockFuel scene and its objects; other live scenes stay."""
    try:
        if bpy.context.object is not None and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
    except Exception as e:
        log("mode reset:", e)
    scn = bpy.data.scenes.get(SCENE_NAME)
    if scn is not None:
        for o in list(scn.collection.all_objects):
            try:
                bpy.data.objects.remove(o, do_unlink=True)
            except Exception:
                pass
        if len(bpy.data.scenes) > 1:
            bpy.data.scenes.remove(scn)
        else:
            for me in list(bpy.data.meshes):
                if (me.name.startswith(PREFIX + "_") or me.name in L.PART_BY_NAME) and me.users == 0:
                    bpy.data.meshes.remove(me)
    for coll in list(bpy.data.collections):
        if coll.name.startswith(SCENE_NAME + "_"):
            bpy.data.collections.remove(coll)
    # purge orphaned datablocks of earlier redrock-fuel sessions so fresh part
    # names never get a .001 suffix (only users==0 objects are touched)
    def _ours(nm):
        base = nm.split(".")[0]
        return (base in L.PART_BY_NAME or nm.startswith(PREFIX + "_")
                or nm in (L.INK_NAME, L.ROOT_NAME, L.NODE_NAME["Paint"]))
    for o in list(bpy.data.objects):
        if o.users == 0 and _ours(o.name):
            bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes):
        if (me.name.startswith(PREFIX + "_") or me.name.split(".")[0] in L.PART_BY_NAME) and me.users == 0:
            bpy.data.meshes.remove(me)
    for m in (bpy.data.materials.get(PAINTED_MAT), bpy.data.materials.get("ink")):
        pass  # keep shared 'ink' material if other live scenes use it
    scn = get_scene()
    log("own scene reset: RedrockFuel objects=%d (all live scenes: %s)" % (
        len(scn.collection.all_objects), [s.name for s in bpy.data.scenes]))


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


def make_painted_material(img):
    m = bpy.data.materials.new(PAINTED_MAT)
    m.use_nodes = True
    m.use_backface_culling = False
    nt = m.node_tree
    b = principled(m)
    set_defaults(b, 0.95, 0.10)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "AtlasTex"
    tex.image = img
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


def make_ink_material():
    m = bpy.data.materials.get("ink")
    if m is None:
        m = bpy.data.materials.new("ink")
    m.use_nodes = True
    m.use_backface_culling = True
    b = principled(m)
    r, g, bl = hex_to_linear(INK_HEX)
    b.inputs["Base Color"].default_value = (r, g, bl, 1.0)
    set_defaults(b, 1.0, 0.0)
    return m


def ensure_materials():
    os.makedirs(OUT_DIR, exist_ok=True)
    img = bpy.data.images.get(ATLAS_IMG)
    if img is None:
        img = bpy.data.images.load(ATLAS_DST)
        img.name = ATLAS_IMG
    else:
        img.filepath = ATLAS_DST
        img.reload()
    img.colorspace_settings.name = "sRGB"
    img.pack()
    pm = bpy.data.materials.get(PAINTED_MAT)
    if pm is None:
        pm = make_painted_material(img)
    else:
        for n in pm.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                n.image = img
    im = bpy.data.materials.get("ink")
    if im is None:
        im = make_ink_material()
    return pm, im, img


# ------------------------------------------------------------- geometry -----
def to_bl(v):
    """spec (x, y up, z front=-Z) -> Blender (x, -z, y)."""
    return (v[0], -v[2], v[1])


def signed_volume(verts, faces):
    vol = 0.0
    for f in faces:
        a = Vector(verts[f[0]])
        for i in range(1, len(f) - 1):
            b = Vector(verts[f[i]])
            c = Vector(verts[f[i + 1]])
            vol += a.dot(b.cross(c)) / 6.0
    return vol


def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        psize = prm.get("psize", size)
        ppos = prm.get("pcenter", pos)
        return L.gen_prism(prm, ppos, psize)
    if kind == "extrude":
        return L.gen_extrude(prm["pts"], prm["axis"], prm["t0"], prm["t1"], prm.get("seg", 1))
    raise RuntimeError("unknown kind " + kind)


# --------------------------------------------------------------- UVs --------
def clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def assign_uv(obj, p, rect):
    """Per-side shared uniform-fit UV. Polygons are grouped by projection
    plane (dominant normal axis and sign); each side gets ONE basis (screen
    right / down from the side's area-weighted average spec normal) and ONE
    uniform texel scale s = min((tw-2)/aw, (th-2)/ah) over the side's total
    in-plane extent aw x ah, centred in its tile rect. u runs left-to-right as
    seen from outside and v top-down, so brick courses, roof seams, panel rows
    and sign art stay upright, unmirrored and isotropic (including the sloped
    roof slabs and the ring-tapered strips)."""
    me = obj.data
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    uv = me.uv_layers.new(name="UVMap")
    me.uv_layers.active = uv
    uv.active_render = True
    vs = me.vertices
    x0, y0, x1, y1 = rect
    tw, th = float(x1 - x0), float(y1 - y0)
    pad = 1.0
    polys = []
    nsum = {}
    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        ax, ay, az = abs(nx), abs(ny), abs(nz)
        if ax >= ay and ax >= az:
            side = ("x", -1 if nx < 0 else 1)
        elif ay >= az:
            side = ("y", -1 if ny < 0 else 1)
        else:
            side = ("z", -1 if nz < 0 else 1)
        li_list = []
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            li_list.append((li, co.x, co.z, -co.y))
        polys.append((side, li_list, poly.area))
        sx = nsum.get(side, [0.0, 0.0, 0.0])
        nsum[side] = [sx[0] + nx * poly.area, sx[1] + ny * poly.area, sx[2] + nz * poly.area]
    basis = {}
    for side, sv in nsum.items():
        l = math.sqrt(sv[0] ** 2 + sv[1] ** 2 + sv[2] ** 2) or 1.0
        nnx, nny, nnz = sv[0] / l, sv[1] / l, sv[2] / l
        if abs(nny) > 0.999:
            basis[side] = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0))
        else:
            dx, dy, dz = -nnx, -nny, -nnz
            rx, rz = -dz, dx
            rl = math.sqrt(rx * rx + rz * rz)
            r = (rx / rl, 0.0, rz / rl)
            dn = (dy * r[2] - dz * r[1], dz * r[0] - dx * r[2], dx * r[1] - dy * r[0])
            basis[side] = (r, dn)
    groups = {}
    for side, li_list, _a in polys:
        r, dn = basis[side]
        coords = [(li, sx * r[0] + sy * r[1] + sz * r[2], sx * dn[0] + sy * dn[1] + sz * dn[2])
                  for li, sx, sy, sz in li_list]
        groups.setdefault(side, []).append(coords)
    for side, plist in groups.items():
        av = [c[1] for pl in plist for c in pl]
        bv = [c[2] for pl in plist for c in pl]
        amin, amax = min(av), max(av)
        bmin, bmax = min(bv), max(bv)
        aw, ah = amax - amin, bmax - bmin
        cand = []
        if aw > 1e-6:
            cand.append((tw - 2.0 * pad) / aw)
        if ah > 1e-6:
            cand.append((th - 2.0 * pad) / ah)
        if not cand:
            continue
        sc = min(cand)
        ox = x0 + pad + ((tw - 2.0 * pad) - aw * sc) * 0.5
        oy = y0 + pad + ((th - 2.0 * pad) - ah * sc) * 0.5
        for pl in plist:
            for li, a, b in pl:
                px = ox + (a - amin) * sc
                py = oy + (b - bmin) * sc
                uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)


def add_col_steps(obj, neutral=False):
    me = obj.data
    me.update()
    attr = me.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    light, mid, dark = (NEUTRAL_LIGHT, NEUTRAL_MID, NEUTRAL_DARK) if neutral else (STEP_LIGHT, STEP_MID, STEP_DARK)
    counts = [0, 0, 0]
    for p in me.polygons:
        dd = p.normal.dot(LIGHT)
        if dd >= 0.20:
            col, k = light, 0
        elif dd >= -0.25:
            col, k = mid, 1
        else:
            col, k = dark, 2
        counts[k] += 1
        for li in p.loop_indices:
            attr.data[li].color_srgb = (col[0], col[1], col[2], 1.0)
    me.color_attributes.active_color = attr
    return counts


# ------------------------------------------------------------ build parts ---
RECTS = L.tile_rects()


def build_one(name, painted_mat):
    p = L.PART_BY_NAME[name]
    nm, grp, size, pos, col, tris, kind, prm = p
    vs, fs = build_geom(p)
    got = sum(len(f) - 2 for f in fs)
    assert got == tris, "%s tris %d != %d" % (name, got, tris)
    vol = signed_volume(vs, fs)
    assert vol > 0.0, "%s negative volume %.6f" % (name, vol)
    for k in range(3):
        lo = min(v[k] for v in vs); hi = max(v[k] for v in vs)
        want_lo = pos[k] - size[k] * 0.5; want_hi = pos[k] + size[k] * 0.5
        assert abs(lo - want_lo) < 1e-6 and abs(hi - want_hi) < 1e-6, \
            "%s axis %d AABB %.5f..%.5f != %.5f..%.5f" % (name, k, lo, hi, want_lo, want_hi)
    bvs = [to_bl(v) for v in vs]
    me = bpy.data.meshes.new(name)
    me.from_pydata(bvs, [], fs)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = False
    obj = bpy.data.objects.new(PREFIX + "_part_" + name, me)
    get_scene().collection.objects.link(obj)
    me.materials.append(painted_mat)
    for poly in me.polygons:
        poly.material_index = 0
    assign_uv(obj, p, RECTS[name])
    cc = add_col_steps(obj, neutral=prm.get("style") in NEUTRAL_STYLES)
    return obj, cc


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


def stage_parts(names, painted_mat):
    steps = [0, 0, 0]
    made = 0
    for name in names:
        oname = PREFIX + "_part_" + name
        if bpy.data.objects.get(oname) is not None and \
                bpy.data.objects[oname] in list(get_scene().collection.all_objects):
            log("skip %s (exists)" % name)
            continue
        obj, cc = build_one(name, painted_mat)
        for i in range(3):
            steps[i] += cc[i]
        made += 1
        log("part %-18s tris %4d faces %3d vol ok" % (name, L.PART_BY_NAME[name][5], len(obj.data.polygons)))
    log("stage built %d new parts, col steps %s" % (made, steps))


def write_clean_blend(scn):
    """Write a single-scene editable blend without touching other live scenes."""
    objs = list(scn.collection.all_objects)
    ids = {scn, scn.collection}
    ids.update(objs)
    for o in objs:
        if o.data is not None:
            ids.add(o.data)
    for m in bpy.data.materials:
        if m.name in ("ink", PAINTED_MAT):
            ids.add(m)
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "TEX_IMAGE" and n.image is not None:
                        ids.add(n.image)
    for img in bpy.data.images:
        if img.name == ATLAS_IMG:
            ids.add(img)
    # The saved blend keeps the plain part names (Roof_Front, ...) that the
    # spec and audit R03 expect. Other live scenes may already hold objects
    # with some of those names (e.g. FireStation's Back_Door), so rename those
    # foreign objects for the write only and restore every name right after.
    part_objs = [o for o in objs if o.name.startswith(PREFIX + "_part_")]
    saved_names = {}
    foreign = {}
    for o in part_objs:
        plain = o.name[len(PREFIX + "_part_"):]
        other = bpy.data.objects.get(plain)
        if other is not None and other is not o:
            foreign[other.name] = other
            other.name = "ZZ_tmp_" + plain
        o.name = plain
        saved_names[o] = plain
    try:
        bpy.data.libraries.write(BLEND, ids, path_remap="NONE", fake_user=True, compress=True)
    finally:
        for o, plain in saved_names.items():
            o.name = PREFIX + "_part_" + plain
        for nm, other in foreign.items():
            other.name = nm
    log("SAVED %s %d bytes (clean single scene RedrockFuel, %d objects; %d part names restored)" % (
        BLEND, os.path.getsize(BLEND), len(objs), len(foreign)))


def finalize(painted_mat, ink_mat):
    scn = get_scene()
    coll = scn.collection
    part_objs = {p[0]: bpy.data.objects.get(PREFIX + "_part_" + p[0]) for p in L.PARTS}
    fresh = all(o is not None and o in list(coll.all_objects) for o in part_objs.values())
    root = bpy.data.objects.get(L.ROOT_NAME)
    if fresh and root is not None and root in list(coll.all_objects):
        log("already finalized in this session")
        return
    if fresh:
        allx = [v.co.x for o in part_objs.values() for v in o.data.vertices]
        ally = [v.co.z for o in part_objs.values() for v in o.data.vertices]
        allz = [-v.co.y for o in part_objs.values() for v in o.data.vertices]
        log("PAINT bounds x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
            min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
        for _k, (_vals, _lo, _hi) in enumerate(((allx, L.BOUNDS[0], L.BOUNDS[1]), (ally, L.BOUNDS[2], L.BOUNDS[3]),
                                                (allz, L.BOUNDS[4], L.BOUNDS[5]))):
            assert abs(min(_vals) - _lo) < 1e-4 and abs(max(_vals) - _hi) < 1e-4, ("bounds", _k, min(_vals), max(_vals))
        root = bpy.data.objects.new(L.ROOT_NAME, None)
        root.empty_display_size = 0.5
        coll.objects.link(root)
        records = []
        for p in L.PARTS:
            nm = PREFIX + "_" + p[0]
            e = bpy.data.objects.new(nm, None)
            e.empty_display_size = 0.35
            coll.objects.link(e)
            e.parent = root
            e.matrix_parent_inverse = Matrix.Identity(4)
            e.location = (p[3][0], -p[3][2], p[3][1])
            records.append([nm, p[3][0], p[3][1], p[3][2]])
        for enm, epos in L.EXTRA_EMPTIES:
            nm = PREFIX + "_" + enm
            e = bpy.data.objects.new(nm, None)
            e.empty_display_size = 0.35
            coll.objects.link(e)
            e.parent = root
            e.matrix_parent_inverse = Matrix.Identity(4)
            e.location = (epos[0], -epos[2], epos[1])
            records.append([nm, epos[0], epos[1], epos[2]])
        for o in part_objs.values():
            o.parent = root
            o.matrix_parent_inverse = Matrix.Identity(4)
        # ink hull: one merged shell over all 57 hull parts (0 detail)
        hull_names = L.HULL_PARTS
        assert len(hull_names) == len(L.HULL_PARTS), len(hull_names)
        copies = []
        for idx, nm in enumerate(hull_names):
            src = part_objs[nm]
            c = src.copy()
            c.data = src.data.copy()
            coll.objects.link(c)
            cme = c.data
            for layer in list(cme.uv_layers):
                cme.uv_layers.remove(layer)
            uv = cme.uv_layers.new(name="HullPart")
            u0 = (idx + 1) / 255.0
            for d in uv.data:
                d.uv = (u0, 0.0)
            copies.append(c)
        ink = join_objects(copies)
        ink.name = L.INK_NAME
        ink.data.name = L.INK_NAME
        ime = ink.data
        ime.update()
        src_tris = sum(len(p.vertices) - 2 for p in ime.polygons)
        src_verts = len(ime.vertices)
        assert src_tris == L.HULL_TRIS, (src_tris, L.HULL_TRIS)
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
        cap = 0.035  # bar G3: growth <= 0.035 m (hard cap 0.045); clamp miter spikes at 0.035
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
            if ime.vertices[src_verts + i].co.z > TOP_CLAMP:
                ime.vertices[src_verts + i].co.z = TOP_CLAMP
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
        out_tris = sum(len(p.vertices) - 2 for p in ime.polygons)
        log("INK src_verts=%d src_tris=%d -> verts=%d tris=%d maxdisp=%.4f clamped=%d grounded=%d dropped_inner=%d"
            % (src_verts, src_tris, len(ime.vertices), out_tris, maxdisp, clamped, grounded, len(inner)))
        assert out_tris == src_tris
        ink["hull_parts"] = json.dumps([[nm, L.PART_BY_NAME[nm][5]] for nm in hull_names])
        ink["audit_role"] = "ink"
        ink["ink_thickness"] = L.INK_T
        ink.parent = root
        ink.matrix_parent_inverse = Matrix.Identity(4)
        paint_parts = [[p[0], p[5], round(max(p[2]), 4)] for p in L.PARTS]
        root["style"] = "painted-ink-v1"
        root["source_mesh_count"] = len(L.PARTS)
        root["source_tris"] = L.HULL_TRIS
        root["source_bounds"] = [L.BOUNDS[0], L.BOUNDS[2], L.BOUNDS[4], L.BOUNDS[1], L.BOUNDS[3], L.BOUNDS[5]]
        root["paint_parts"] = json.dumps(paint_parts)
        root["part_aabbs"] = json.dumps([
            [p[0], round(p[3][0] - p[2][0] / 2.0, 4), round(p[3][0] + p[2][0] / 2.0, 4),
             round(p[3][1] - p[2][1] / 2.0, 4), round(p[3][1] + p[2][1] / 2.0, 4),
             round(p[3][2] - p[2][2] / 2.0, 4), round(p[3][2] + p[2][2] / 2.0, 4)] for p in L.PARTS])
        root["hull_skips"] = "[]"
        root["dropped_parts"] = "[]"
        root["preserved_nodes"] = json.dumps(records)
        root["ink_thickness"] = L.INK_T
        scn["audit_class"] = L.CLASS
        scn["audit_size_m"] = "%.2f,%.2f,%.2f" % L.SIZE
        scn["audit_expected_parts"] = ",".join(p[0] for p in L.PARTS)
        bpy.context.view_layer.update()
        write_clean_blend(scn)
        # merge the paint mesh (one draw)
        paint = join_objects([part_objs[p[0]] for p in L.PARTS])
        paint.name = L.NODE_NAME["Paint"]
        paint.data.name = paint.name
        paint.data.materials.clear()
        paint.data.materials.append(painted_mat)
        for poly in paint.data.polygons:
            poly.material_index = 0
        for layer in list(paint.data.uv_layers):
            if layer.name != "UVMap":
                paint.data.uv_layers.remove(layer)
        uv = paint.data.uv_layers["UVMap"]
        paint.data.uv_layers.active = uv
        uv.active_render = True
        if paint.data.color_attributes.get("Col"):
            paint.data.color_attributes.active_color = paint.data.color_attributes["Col"]
        paint_tris = sum(len(p.vertices) - 2 for p in paint.data.polygons)
        log("GROUP Paint -> %s parts=%d tris=%d mats=%d" % (paint.name, len(L.PARTS), paint_tris, len(paint.data.materials)))
        assert paint_tris == L.HULL_TRIS, paint_tris
        paint.parent = root
        paint.matrix_parent_inverse = Matrix.Identity(4)
    else:
        paint = bpy.data.objects.get(L.NODE_NAME["Paint"])
        ink = bpy.data.objects.get(L.INK_NAME)
        if paint is None or ink is None or root is None:
            raise RuntimeError("finalize needs the layout parts or the already joined meshes")
    export_glb(scn, root)


def export_glb(scn=None, root=None):
    scn = scn or get_scene()
    root = root or bpy.data.objects.get(L.ROOT_NAME)
    prev = bpy.context.window.scene
    try:
        bpy.context.window.scene = scn
        vl = scn.view_layers[0]
        with bpy.context.temp_override(scene=scn, view_layer=vl, window=bpy.context.window):
            bpy.ops.object.select_all(action="DESELECT")
            for o in scn.collection.all_objects:
                o.select_set(True)
            bpy.context.view_layer.objects.active = root
            kw = dict(
                filepath=GLB, export_format="GLB", use_selection=True,
                export_yup=True, export_apply=True, export_animations=False, export_skins=False,
                export_draco_mesh_compression_enable=False, export_meshopt_compression_enable=False,
                export_extras=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                export_image_format="AUTO", export_morph=False, export_cameras=False, export_lights=False,
            )
            valid = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
            if "use_active_scene" in valid:
                kw["use_active_scene"] = True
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
            log("EXPORT stripped scene props:", sorted(stray))
    finally:
        bpy.context.window.scene = prev
    _s2 = importlib.util.spec_from_file_location("redrock_fuel_strip", os.path.join(HERE, "strip_glb_extras.py"))
    _m2 = importlib.util.module_from_spec(_s2)
    _s2.loader.exec_module(_m2)
    _m2.strip(GLB)
    glb_bytes = os.path.getsize(GLB)
    sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest()
    log("EXPORTED %s %d bytes (%.1f KB) sha256=%s" % (GLB, glb_bytes, glb_bytes / 1024.0, sha))
    assert glb_bytes < 1536 * 1024, glb_bytes
    mp = os.path.join(REPO, "models", "manifest.json")
    with open(mp, "r", encoding="utf-8", newline="") as fh:
        mt = fh.read()
    mt2, mn = re.subn(r'("id": "redrock-fuel",\s*"file": "redrock-fuel/redrock-fuel\.glb",\s*"bytes": )\d+',
                      lambda m: m.group(1) + str(glb_bytes), mt, count=1)
    if mn == 1:
        with open(mp, "w", encoding="utf-8", newline="") as fh:
            fh.write(mt2)
        log("MANIFEST redrock-fuel bytes", glb_bytes)
    log("BUILD_DONE")


def run_stage(st):
    log("=== STAGE %s ===" % st)
    if st in (0, "all"):
        reset_own_scene()
    scn = get_scene()
    painted_mat, ink_mat, _img = ensure_materials()
    if st == 0:
        log("stage 0 scene %s ready, live scenes=%s" % (scn.name, [s.name for s in bpy.data.scenes]))
        return
    if st in L.STAGES:
        stage_parts(L.STAGES[st], painted_mat)
        log("stage %s built, objects=%d" % (st, len(scn.collection.all_objects)))
        return
    if st in (5, "all"):
        finalize(painted_mat, ink_mat)
        return
    if st == "export":
        export_glb()
        return
    raise RuntimeError("unknown stage %r" % (st,))


if STAGE == "all":
    for _s in range(0, 6):
        run_stage(_s)
else:
    run_stage(STAGE)
