# fixpass3-school-gym-the-gym-per-face-uv
# fixpass2-school-gym-the-gym-revert-uv
# fixpass1-school-gym-the-gym-build
# school-gym-the-gym build (spec models/specs/school-gym-the-gym.md) - runs LIVE
# in the open Blender window on Air12_Lite through Blender MCP. Never headless,
# never factory reset. Staged: STAGE=0 resets the scene and makes the two
# materials; STAGE=1..7 add small groups of parts and save the editable blend
# after each step; STAGE=8 adds the 29 preserved-name empties, the merged
# 0.030 m ink shell, joins the paint mesh, saves and exports the GLB.
# 29 parts (29 hull, 0 detail), 4654 paint + 4654 ink tris, 2 draws,
# 2 mats, building class ink 0.030 m. Root node school-gym-the-gym.
import bpy
import bmesh
import json
import math
import os
import shutil
from mathutils import Matrix, Vector

STAGE = globals().get("STAGE", "all")

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_spec = importlib.util.spec_from_file_location("gym_layout", os.path.join(HERE, "layout.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

# Workspace layout: <ws>/models/school-gym-the-gym-build/ -> <ws>/skate-refs/models/school-gym-the-gym
# Repo layout:      <repo>/models/school-gym-the-gym/build/ -> <repo>/models/school-gym-the-gym
if os.path.basename(HERE) == "build":
    OUT_DIR = os.path.abspath(os.path.join(HERE, ".."))
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
else:
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))
    OUT_DIR = os.path.join(REPO, "models", "school-gym-the-gym")
ATLAS_SRC = os.path.join(HERE, "school-gym-the-gym-paint.png")
if not os.path.exists(ATLAS_SRC):
    ATLAS_SRC = os.path.join(OUT_DIR, "school-gym-the-gym-paint.png")
ATLAS_DST = os.path.join(OUT_DIR, "school-gym-the-gym-paint.png")
BLEND = os.path.join(OUT_DIR, "school-gym-the-gym.blend")
GLB = os.path.join(OUT_DIR, "school-gym-the-gym.glb")
LOG = os.path.join(HERE, "build.log")
INK_HEX = "#2A1C14"
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.0, 1.0, 1.0)
STEP_MID = (0.80, 0.75, 0.68)
STEP_DARK = (0.56, 0.46, 0.38)
PREFIX = L.PREFIX
PAINTED_MAT = L.PAINTED_MAT
ATLAS_IMG = L.ATLAS_IMG
N_PARTS = len(L.PARTS)
PAINT_TRIS = L.HULL_TRIS

STAGES = {
    1: ["Roof", "Roof_Seams", "Roof_Ridge_Vent", "Roof_Coping_Front", "Roof_Coping_Back",
        "Roof_Eave_Cornice_L", "Roof_Eave_Cornice_R", "Gable_Vent", "Gable_Vent_Back"],
    2: ["Ground_Slab", "Foundation", "Body", "Gable_Wall_Front", "Gable_Wall_Back"],
    3: ["Door_Leaf_L", "Door_Leaf_R", "Door_Surround", "Step_1", "Step_2", "Step_3"],
    4: ["Small_Window_L", "Small_Window_R", "Door_Lantern_L", "Door_Lantern_R", "Door_Lantern_C"],
    5: ["Win_PosX_1", "Win_PosX_2", "Win_PosX_3", "Win_PosX_4", "Win_PosX_5"],
    6: ["Win_NegX_1", "Win_NegX_2", "Win_NegX_3", "Win_NegX_4", "Win_NegX_5"],
    7: ["Back_Door", "Back_Door_Surround", "Back_Lantern", "Back_Window", "Weed_Front", "Weed_Rear"],
}


def log(*a):
    s = " ".join(str(x) for x in a)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")
    print(s)


def save_blend(tag):
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, check_existing=False, compress=True)
    log("SAVED %s %d bytes (%s)" % (BLEND, os.path.getsize(BLEND), tag))


def reset_scene():
    try:
        if bpy.context.object is not None and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
    except Exception as e:
        log("mode reset:", e)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.actions,
                bpy.data.armatures, bpy.data.cameras, bpy.data.lights, bpy.data.node_groups,
                bpy.data.textures, bpy.data.curves):
        for d in list(blk):
            try:
                blk.remove(d)
            except Exception:
                pass
    scn = bpy.context.scene
    scn.name = "Scene"
    for o in list(scn.collection.objects):
        scn.collection.objects.unlink(o)
    scn.unit_settings.system = "METRIC"
    scn.unit_settings.scale_length = 1.0
    log("reset done: objects=%d meshes=%d mats=%d" % (len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.materials)))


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
    if os.path.abspath(ATLAS_SRC) != os.path.abspath(ATLAS_DST):
        shutil.copyfile(ATLAS_SRC, ATLAS_DST)
    img = bpy.data.images.get(ATLAS_IMG)
    if img is None:
        img = bpy.data.images.load(ATLAS_DST)
        img.name = ATLAS_IMG
    img.colorspace_settings.name = "sRGB"
    img.pack()
    pm = bpy.data.materials.get(PAINTED_MAT)
    if pm is None:
        pm = make_painted_material(img)
    im = bpy.data.materials.get("ink")
    if im is None:
        im = make_ink_material()
    return pm, im, img


# ------------------------------------------------------------- geometry -----
def to_bl(v):
    """spec (x, y up, z front=-Z) -> Blender (x, -z, y)."""
    return (v[0], -v[2], v[1])


def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind in ("prism", "custom"):
        return L.gen_part_geom(p)
    raise RuntimeError("unknown kind " + kind)


# --------------------------------------------------------------- UVs --------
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


def roof_arc_v(sx, sy):
    prof = [(L.ROOF_HX * ux, L.ROOF_CY + L.ROOF_SKIN_HY * uy)
            for ux, uy in reversed(L.BARREL_BASE)]
    seglen = []
    cum = [0.0]
    for i in range(len(prof) - 1):
        ln = math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1])
        seglen.append(ln)
        cum.append(cum[-1] + ln)
    total = cum[-1]
    best = (1e18, 0.0)
    for i in range(len(prof) - 1):
        ax, ay = prof[i]
        bx, by = prof[i + 1]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        t = ((sx - ax) * dx + (sy - ay) * dy) / l2 if l2 > 1e-12 else 0.0
        t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
        px, py = ax + dx * t, ay + dy * t
        d = (sx - px) ** 2 + (sy - py) ** 2
        if d < best[0]:
            best = (d, (cum[i] + seglen[i] * t) / total)
    return best[1]


def _new_uv(obj):
    me = obj.data
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    uv = me.uv_layers.new(name="UVMap")
    me.uv_layers.active = uv
    uv.active_render = True
    return me, uv


def assign_seams_uv(obj, rect):
    me, uv = _new_uv(obj)
    x0, y0, x1, y1 = rect
    vs = me.vertices
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx, sy, sz = co.x, co.z, -co.y
            zc = min(L._SEAM_ZS, key=lambda z: abs(z - sz))
            w = min(max((sz - zc) / 0.09 + 0.5, 0.0), 1.0)
            u = 0.15 + 0.80 * roof_arc_v(sx, sy)
            q = 0.24 + 0.16 * w
            px = x0 + u * (x1 - x0)
            py = y0 + q * (y1 - y0)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)


def assign_ridge_uv(obj, rect):
    """SG-05/SG-11 ridge vent: top cap (ny 1.0) uses the clean 3-band metal
    strip of the tile; both long sloped side banks (ny 0.72) and the closed
    end faces (nz +-1) use the dark 7-slat louver bank under the ink edge."""
    me, uv = _new_uv(obj)
    x0, y0, x1, y1 = rect
    vs = me.vertices
    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx, sy, sz = co.x, co.z, -co.y
            u = clamp01((sz - L.RIDGE_Z0) / L.RIDGE_LEN)
            if ny > 0.98:
                vv = clamp01((sy - L.RIDGE_Y0) / (L.RIDGE_Y1 - L.RIDGE_Y0))
                q = 0.04 + 0.26 * vv
                uu = 0.04 + 0.92 * clamp01((sx + 0.75) / 1.50)
            else:
                vv = clamp01((sy - L.RIDGE_Y0) / (L.RIDGE_Y1 - L.RIDGE_Y0))
                q = 0.40 + 0.56 * vv
                uu = 0.04 + 0.92 * u
            px = x0 + uu * (x1 - x0)
            py = y0 + q * (y1 - y0)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)


def assign_roof_uv(obj, rect):
    """Cylindrical unwrap for the barrel roof skin: u along length, v across the arch.
    Front/back cap fans map to the clean light/mid band area (no streaks)."""
    me, uv = _new_uv(obj)
    arc_v = roof_arc_v
    x0, y0, x1, y1 = rect
    vs = me.vertices
    for poly in me.polygons:
        nb = poly.normal
        spec_nz = -nb.y
        cap = abs(spec_nz) > 0.5
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx, sy, sz = co.x, co.z, -co.y
            if cap:
                u = min(max((sx + L.ROOF_HX) / (2.0 * L.ROOF_HX), 0.0), 1.0)
                v = 0.04 + 0.52 * min(max((sy - L.EAVE) / (2.0 * L.ROOF_SKIN_HY), 0.0), 1.0)
                px = x0 + (0.04 + 0.92 * u) * (x1 - x0)
                py = y0 + v * (y1 - y0)
            else:
                u = min(max((sz - L.ROOF_Z0) / L.ROOF_D, 0.0), 1.0)
                v = arc_v(sx, sy)
                q = 0.18 + 0.64 * v
                px = x0 + (0.02 + 0.96 * u) * (x1 - x0)
                py = y0 + q * (y1 - y0)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)


def assign_brick_uv(obj, rect):
    """Global brick bond for Body + gable walls: same course/brick scale across
    the y=6.86 seam so the gable is in bond with the field brick."""
    me, uv = _new_uv(obj)
    x0, y0, x1, y1 = rect
    vs = me.vertices
    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx, sy, sz = co.x, co.z, -co.y
            if abs(nz) >= abs(nx) and abs(nz) >= abs(ny):
                u = (sx + 4.265) / 8.53
                v = (8.534 - sy) / 8.534 * 0.66
            elif abs(nx) >= abs(ny):
                u = (sz + 9.554) / 19.507
                v = (8.534 - sy) / 8.534 * 0.66
            else:
                u = (sx + 4.265) / 8.53
                v = (sz + 9.554) / 19.507
            u = clamp01(u); v = clamp01(v)
            px = x0 + u * (x1 - x0)
            py = y0 + v * (y1 - y0)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)


def assign_local_uv(obj, rect):
    """Planar full-tile UV from the object's own bbox (vent fan caps stay
    seamless across all fan triangles)."""
    me, uv = _new_uv(obj)
    x0, y0, x1, y1 = rect
    vs = me.vertices
    sxs = [v.co.x for v in vs]; sys_ = [v.co.z for v in vs]; szs = [-v.co.y for v in vs]
    xmin, xmax, ymin, ymax, zmin, zmax = min(sxs), max(sxs), min(sys_), max(sys_), min(szs), max(szs)
    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx, sy, sz = co.x, co.z, -co.y
            if abs(nz) >= abs(nx) and abs(nz) >= abs(ny):
                u = (sx - xmin) / max(xmax - xmin, 1e-9)
                v = (ymax - sy) / max(ymax - ymin, 1e-9)
            elif abs(nx) >= abs(ny):
                u = (sz - zmin) / max(zmax - zmin, 1e-9)
                v = (ymax - sy) / max(ymax - ymin, 1e-9)
            else:
                u = (sx - xmin) / max(xmax - xmin, 1e-9)
                v = (sz - zmin) / max(zmax - zmin, 1e-9)
            u = clamp01(u); v = clamp01(v)
            px = x0 + u * (x1 - x0)
            py = y0 + v * (y1 - y0)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)


def assign_face_uv(obj, rect):
    """Map each face's own bbox to the full tile (flat-art doors, windows,
    lanterns, stone surrounds). Keeps art upright and unstretched by aspect."""
    me, uv = _new_uv(obj)
    x0, y0, x1, y1 = rect
    vs = me.vertices
    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        coords = [vs[me.loops[li].vertex_index].co for li in poly.loop_indices]
        xlo = min(c.x for c in coords); xhi = max(c.x for c in coords)
        ylo = min(c.z for c in coords); yhi = max(c.z for c in coords)
        zlo = min(-c.y for c in coords); zhi = max(-c.y for c in coords)
        for li, c in zip(poly.loop_indices, coords):
            if abs(nz) >= abs(nx) and abs(nz) >= abs(ny):
                u = (c.x - xlo) / max(xhi - xlo, 1e-9)
                v = (yhi - c.z) / max(yhi - ylo, 1e-9)
            elif abs(nx) >= abs(ny):
                u = ((-c.y) - zlo) / max(zhi - zlo, 1e-9)
                v = (yhi - c.z) / max(yhi - ylo, 1e-9)
            else:
                u = (c.x - xlo) / max(xhi - xlo, 1e-9)
                v = ((-c.y) - zlo) / max(zhi - zlo, 1e-9)
            u = clamp01(u); v = clamp01(v)
            px = x0 + u * (x1 - x0)
            py = y0 + v * (y1 - y0)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)


def assign_uv(obj, p, rect):
    if p[0] == "Roof":
        assign_roof_uv(obj, rect)
        return
    if p[0] == "Roof_Seams":
        assign_seams_uv(obj, rect)
        return
    if p[0] == "Roof_Ridge_Vent":
        assign_ridge_uv(obj, rect)
        return
    if p[0] in ("Body", "Gable_Wall_Front", "Gable_Wall_Back"):
        assign_brick_uv(obj, rect)
        return
    if p[0] in ("Gable_Vent", "Gable_Vent_Back", "Roof_Coping_Front", "Roof_Coping_Back",
                "Roof_Eave_Cornice_L", "Roof_Eave_Cornice_R"):
        assign_local_uv(obj, rect)
        return
    if (p[0] in ("Door_Leaf_L", "Door_Leaf_R", "Door_Surround", "Small_Window_L", "Small_Window_R",
                 "Door_Lantern_L", "Door_Lantern_R", "Door_Lantern_C", "Back_Door", "Back_Door_Surround",
                 "Back_Lantern", "Back_Window")
            or p[0].startswith("Win_PosX_") or p[0].startswith("Win_NegX_")):
        assign_local_uv(obj, rect)
        return
    me = obj.data
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    uv = me.uv_layers.new(name="UVMap")
    me.uv_layers.active = uv
    uv.active_render = True
    vs = me.vertices
    sxs = [v.co.x for v in vs]; sys_ = [v.co.z for v in vs]; szs = [-v.co.y for v in vs]
    xmin, xmax, ymin, ymax, zmin, zmax = min(sxs), max(sxs), min(sys_), max(sys_), min(szs), max(szs)
    x0, y0, x1, y1 = rect
    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        _xs = [vs[me.loops[li].vertex_index].co.x for li in poly.loop_indices]
        _ys = [vs[me.loops[li].vertex_index].co.z for li in poly.loop_indices]
        _zs = [-vs[me.loops[li].vertex_index].co.y for li in poly.loop_indices]
        _xlo = min(_xs); _xhi = max(_xs)
        _ylo = min(_ys); _yhi = max(_ys)
        _zlo = min(_zs); _zhi = max(_zs)
        if abs(nx) >= abs(ny) and abs(nx) >= abs(nz):
            _fw = _zhi - _zlo; _fh = _yhi - _ylo
        elif abs(ny) >= abs(nz):
            _fw = _xhi - _xlo; _fh = _zhi - _zlo
        else:
            _fw = _xhi - _xlo; _fh = _yhi - _ylo
        _tw = x1 - x0; _th = y1 - y0
        _sc = min(_tw, _th) / max(_fw, _fh, 1e-9)
        _ox = x0 + 0.5 * (_tw - _fw * _sc)
        _oy = y0 + 0.5 * (_th - _fh * _sc)
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx_, sy_, sz_ = co.x, co.z, -co.y
            if abs(nx) >= abs(ny) and abs(nx) >= abs(nz):
                _p = sz_ - _zlo; _q = _yhi - sy_
            elif abs(ny) >= abs(nz):
                _p = sx_ - _xlo; _q = sz_ - _zlo
            else:
                _p = sx_ - _xlo; _q = _yhi - sy_
            px = _ox + _p * _sc
            py = _oy + _q * _sc
            px = x0 if px < x0 else (x1 if px > x1 else px)
            py = y0 if py < y0 else (y1 if py > y1 else py)
            uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)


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


# ------------------------------------------------------------ build parts ---
RECTS = L.tile_rects()


def build_one(name, painted_mat):
    p = L.PART_BY_NAME[name]
    nm, grp, size, pos, col, tris, kind, prm = p
    vs, fs = build_geom(p)
    got = sum(len(f) - 2 for f in fs)
    assert got == tris, "%s tris %d != %d" % (name, got, tris)
    vol = L.signed_volume(vs, fs)
    if not (kind == "custom" and prm.get("open")):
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
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    me.materials.append(painted_mat)
    for poly in me.polygons:
        poly.material_index = 0
    assign_uv(obj, p, RECTS[name])
    cc = add_col_steps(obj)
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
        if bpy.data.objects.get(name) is not None:
            log("skip %s (exists)" % name)
            continue
        obj, cc = build_one(name, painted_mat)
        for i in range(3):
            steps[i] += cc[i]
        made += 1
        log("part %-18s tris %4d faces %3d vol ok" % (name, L.PART_BY_NAME[name][5], len(obj.data.polygons)))
    log("stage built %d new parts, col steps %s" % (made, steps))


def finalize(painted_mat, ink_mat):
    scn = bpy.context.scene
    coll = scn.collection
    part_objs = {p[0]: bpy.data.objects.get(p[0]) for p in L.PARTS}
    fresh = all(o is not None for o in part_objs.values())
    root = bpy.data.objects.get(L.ROOT_NAME)
    if fresh and root is not None:
        return  # already finalized in this session
    if fresh:
        # bounds check (paint, spec coords)
        allx = [v.co.x for o in part_objs.values() for v in o.data.vertices]
        ally = [v.co.z for o in part_objs.values() for v in o.data.vertices]
        allz = [-v.co.y for o in part_objs.values() for v in o.data.vertices]
        log("PAINT bounds x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
            min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
        for _k, (_vals, _lo, _hi) in enumerate(((allx, -4.5, 4.5), (ally, 0.0, 8.70), (allz, -10.6, 10.6))):
            assert abs(min(_vals) - _lo) < 1e-4 and abs(max(_vals) - _hi) < 1e-4, ("bounds", _k, min(_vals), max(_vals))
        root = bpy.data.objects.new(L.ROOT_NAME, None)
        root.empty_display_size = 0.5
        coll.objects.link(root)
        # 29 preserved source names as empties at their bbox centres (Gym_<Part>)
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
        # G14: 3 old-only names kept as empties at old bbox centres, no geometry
        assert len(L.EXTRA_EMPTIES) == 3
        for nm, ex, ey, ez in L.EXTRA_EMPTIES:
            e = bpy.data.objects.new(nm, None)
            e.empty_display_size = 0.35
            coll.objects.link(e)
            e.parent = root
            e.matrix_parent_inverse = Matrix.Identity(4)
            e.location = (ex, -ez, ey)
            records.append([nm, ex, ey, ez])
        log("EXTRA_EMPTIES", [x[0] for x in L.EXTRA_EMPTIES])
        for o in part_objs.values():
            o.parent = root
            o.matrix_parent_inverse = Matrix.Identity(4)
        # ink hull: one merged shell over all 29 hull parts (0 detail)
        hull_names = L.HULL_PARTS
        assert len(hull_names) == N_PARTS, len(hull_names)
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
        ink.name = PREFIX + "_ink"
        ink.data.name = PREFIX + "_ink"
        ime = ink.data
        ime.update()
        src_tris = sum(len(p.vertices) - 2 for p in ime.polygons)
        src_verts = len(ime.vertices)
        assert src_tris == PAINT_TRIS, src_tris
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
        cap = 0.035  # G3 2-band growth <= 0.035 m (nominal Solidify 0.030 m)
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
            if ime.vertices[src_verts + i].co.z > 8.735:
                ime.vertices[src_verts + i].co.z = 8.735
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
        # root extras (styled building part accounting)
        paint_parts = [[p[0], p[5], round(max(p[2]), 4)] for p in L.PARTS]
        root["style"] = "painted-ink-v1"
        root["source_mesh_count"] = N_PARTS
        root["source_tris"] = PAINT_TRIS
        root["source_bounds"] = [-4.5, 0.0, -10.6, 4.5, 8.70, 10.6]
        root["paint_parts"] = json.dumps(paint_parts)
        root["hull_skips"] = "[]"
        root["dropped_parts"] = "[]"
        root["preserved_nodes"] = json.dumps(records)
        root["ink_thickness"] = L.INK_T
        scn["audit_class"] = L.CLASS
        scn["audit_size_m"] = "9.0,21.2,8.70"
        scn["audit_expected_parts"] = ",".join(p[0] for p in L.PARTS)
        save_blend("editable, %d parts + ink + %d empties" % (N_PARTS, N_PARTS))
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
        log("GROUP Paint -> %s parts=%d tris=%d mats=%d" % (paint.name, N_PARTS, paint_tris, len(paint.data.materials)))
        assert paint_tris == PAINT_TRIS, paint_tris
        paint.parent = root
        paint.matrix_parent_inverse = Matrix.Identity(4)
    else:
        paint = bpy.data.objects.get(PREFIX + "_Paint")
        ink = bpy.data.objects.get(PREFIX + "_ink")
        if paint is None or ink is None or root is None:
            raise RuntimeError("finalize needs the 29 parts or the already joined meshes")
    # export
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = root
    kw = dict(
        filepath=GLB, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_animations=False, export_skins=False,
        export_draco_mesh_compression_enable=False, export_meshopt_compression_enable=False,
        export_extras=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
        export_image_format="AUTO", export_morph=False, export_cameras=False, export_lights=False,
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
    log("EXPORT stripped scene props:", sorted(stray))
    _s2 = importlib.util.spec_from_file_location("gym_strip", os.path.join(HERE, "strip_glb_extras.py"))
    _m2 = importlib.util.module_from_spec(_s2)
    _s2.loader.exec_module(_m2)
    _m2.strip(GLB)
    import hashlib
    _glb_bytes = os.path.getsize(GLB)
    log("EXPORTED %s %d bytes (%.1f KB) sha256=%s" % (GLB, _glb_bytes, _glb_bytes / 1024.0,
        hashlib.sha256(open(GLB, "rb").read()).hexdigest()))
    assert _glb_bytes < 1200 * 1024, _glb_bytes
    import re as _re
    _mp = os.path.join(REPO, "models", "manifest.json")
    with open(_mp, "r", encoding="utf-8", newline="") as _fh:
        _mt = _fh.read()
    _mt2, _mn = _re.subn(r'("id": "school-gym-the-gym",\s*"file": "school-gym-the-gym/school-gym-the-gym\.glb",\s*"bytes": )\d+',
                         lambda m: m.group(1) + str(_glb_bytes), _mt, count=1)
    if _mn == 1:
        with open(_mp, "w", encoding="utf-8", newline="") as _fh:
            _fh.write(_mt2)
        log("MANIFEST school-gym-the-gym bytes", _glb_bytes)
    _rp = os.path.join(REPO, "models", "README.md")
    with open(_rp, "r", encoding="utf-8", newline="") as _fh:
        _rt = _fh.read()
    _head = "### School-Gym-The-Gym build"
    _hi = _rt.find(_head)
    if _hi >= 0:
        _pre, _tail = _rt[:_hi], _rt[_hi:]
        _tail2 = _re.sub(r"GLB [\d,]+ B \([\d.]+ KB\)",
                         lambda m: "GLB %s B (%.1f KB)" % (format(_glb_bytes, ","), _glb_bytes / 1024.0), _tail, count=1)
        if _tail2 != _tail:
            _rt2 = _pre + _tail2
            with open(_rp, "w", encoding="utf-8", newline="") as _fh:
                _fh.write(_rt2)
            log("README school-gym-the-gym GLB bytes", _glb_bytes)
    log("BUILD_DONE")


def run_stage(st):
    log("=== STAGE %s ===" % st)
    if st in (0, "all"):
        reset_scene()
    painted_mat, ink_mat, _img = ensure_materials()
    if st == 0:
        save_blend("stage 0 empty scene + materials")
        return
    if st in STAGES:
        stage_parts(STAGES[st], painted_mat)
        save_blend("stage %s parts" % st)
        return
    if st in (8, "all"):
        finalize(painted_mat, ink_mat)
        return
    raise RuntimeError("unknown stage %r" % (st,))


if STAGE == "all":
    for _s in range(0, 9):
        run_stage(_s)
else:
    run_stage(STAGE)
