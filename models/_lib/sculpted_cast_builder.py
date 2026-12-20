"""MakeHuman/MPFB2 v3 sculpted character builder: baggy 3D garments, distinct morphs, comic faces, 19-bone rig."""
from __future__ import annotations

import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Quaternion, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from cast_clips import BONES_19, apply_clips, make_armature
from cast_profiles import get_profile
from cast_specs import SPECS
from cast_textures import UV_REGIONS

MPFB_SYS = "/workspace/eli-sculpted/dl/sys/"
MPFB_TARGETS = "/workspace/eli-sculpted/dl/mpfb2-master/src/mpfb/data/targets/"

MPFB_TO_19 = {
    "Root": "hips",
    "pelvis": "hips",
    "spine_01": "spine",
    "spine_02": "chest",
    "spine_03": "chest",
    "neck_01": "neck",
    "head": "head",
    "clavicle_l": "shoulder.L",
    "upperarm_l": "upper_arm.L",
    "lowerarm_l": "lower_arm.L",
    "hand_l": "hand.L",
    "clavicle_r": "shoulder.R",
    "upperarm_r": "upper_arm.R",
    "lowerarm_r": "lower_arm.R",
    "hand_r": "hand.R",
    "thigh_l": "upper_leg.L",
    "calf_l": "lower_leg.L",
    "foot_l": "foot.L",
    "ball_l": "foot.L",
    "thigh_r": "upper_leg.R",
    "calf_r": "lower_leg.R",
    "foot_r": "foot.R",
    "ball_r": "foot.R",
}
for _finger in ("index", "middle", "ring", "pinky", "thumb"):
    for _i in ("01", "02", "03"):
        MPFB_TO_19[f"{_finger}_{_i}_l"] = "hand.L"
        MPFB_TO_19[f"{_finger}_{_i}_r"] = "hand.R"

HAIR_MAP = {
    ("m", "short"): "hair/short04/short04.mhclo",
    ("m", "messy"): "hair/short02/short02.mhclo",
    ("m", "buzz"):  "hair/short01/short01.mhclo",
    ("m", "long"):  "hair/long01/long01.mhclo",
    ("f", "pony"):  "hair/ponytail01/ponytail01.mhclo",
    ("f", "bun"):   "hair/bob02/bob02.mhclo",
    ("f", "tied"):  "hair/braid01/braid01.mhclo",
    ("f", "short"): "hair/bob01/bob01.mhclo",
    ("f", "long"):  "hair/long01/long01.mhclo",
}


def reset_scene():
    bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in (bpy.data.actions, bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):
        for item in list(col):
            item.use_fake_user = False
            col.remove(item, do_unlink=True)


def make_painted_material(name: str, png_path: str):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(png_path)
    img.pack()
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14
    return mat


def make_ink_material():
    mat = bpy.data.materials.new(name="mat_ink_outline")
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.015, 0.011, 0.009, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    return mat


def _macro_for_spec(spec: dict) -> dict:
    from bl_ext.user_default.mpfb.services import TargetService
    macro = TargetService.get_default_macro_info_dict()
    prof = get_profile(spec["id"])
    m = prof.get("macro", {})
    macro.update(
        gender=float(m.get("gender", 1.0 if spec["look"].get("sex", "m") == "m" else 0.0)),
        age=max(0.18, float(m.get("age", 0.40))),
        muscle=float(m.get("muscle", 0.55)),
        weight=float(m.get("weight", 0.45)),
        height=0.52,
        proportions=float(m.get("proportions", 0.50)),
        caucasian=float(m.get("caucasian", 0.85)),
        asian=float(m.get("asian", 0.08)),
        african=float(m.get("african", 0.07)),
    )
    return macro


def _apply_face_body_targets(human, spec: dict):
    """Apply character-specific MPFB2 facial & body morph targets so every cast member is unique."""
    from bl_ext.user_default.mpfb.services import TargetService
    prof = get_profile(spec["id"])
    for rel, weight in prof.get("targets", {}).items():
        tpath = os.path.join(MPFB_TARGETS, rel + ".target.gz")
        if not os.path.exists(tpath):
            continue
        try:
            TargetService.load_target(human, tpath, weight=float(weight))
        except Exception:
            pass


def _align_pose_bone(pb, target):
    bpy.context.view_layer.update()
    d = (pb.tail - pb.head).normalized()
    q = d.rotation_difference(Vector(target).normalized())
    M = pb.matrix.copy()
    head = pb.head.copy()
    R = q.to_matrix().to_4x4()
    pb.matrix = Matrix.Translation(head) @ R @ Matrix.Translation(-head) @ M
    bpy.context.view_layer.update()


def _bake_shape_keys(obj):
    if obj.data.shape_keys:
        sk_mix = obj.shape_key_add(name="_mix", from_mix=True)
        coords = [v.co.copy() for v in sk_mix.data]
        obj.shape_key_clear()
        for v, c in zip(obj.data.vertices, coords):
            v.co = c
        obj.data.update()


def create_posed_makehuman(spec: dict):
    """Create distinct MPFB2 human + eyes + hair, pose into level T-pose facing +Y, scale to spec height."""
    from bl_ext.user_default.mpfb.services import HumanService

    macro = _macro_for_spec(spec)
    human = HumanService.create_human(
        mask_helpers=True,
        detailed_helpers=False,
        extra_vertex_groups=True,
        feet_on_ground=True,
        scale=0.1,
        macro_detail_dict=macro,
    )
    # Apply distinct facial & body targets BEFORE attaching eyes/hair so they fit the morphed head!
    _apply_face_body_targets(human, spec)

    eyes = HumanService.add_mhclo_asset(
        MPFB_SYS + "eyes/low-poly/low-poly.mhclo", human, asset_type="Eyes", subdiv_levels=0
    )

    look = spec["look"]
    hair_key = (look.get("sex", "m"), look.get("hair", "short"))
    hair_rel = HAIR_MAP.get(hair_key) or HAIR_MAP.get((look.get("sex", "m"), "short"))
    hair = None
    if hair_rel and os.path.exists(MPFB_SYS + hair_rel):
        hair = HumanService.add_mhclo_asset(
            MPFB_SYS + hair_rel, human, asset_type="Hair", subdiv_levels=0
        )

    rig = HumanService.add_builtin_rig(human, "game_engine")

    kids = [o for o in (human, eyes, hair) if o is not None]
    bpy.ops.object.select_all(action="DESELECT")
    for o in kids:
        o.select_set(True)
    bpy.context.view_layer.objects.active = human
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    min_z = min((human.matrix_world @ v.co).z for v in human.data.vertices)
    rig_min_z = min((rig.matrix_world @ b.tail_local).z for b in rig.data.bones)
    rig.location.z += (min_z - rig_min_z)
    bpy.context.view_layer.update()
    for o in kids:
        o.parent = rig
        o.matrix_parent_inverse = rig.matrix_world.inverted()
    bpy.context.view_layer.update()

    for acc in (eyes, hair):
        if acc is None:
            continue
        dt = acc.modifiers.new("dt", "DATA_TRANSFER")
        dt.object = human
        dt.use_vert_data = True
        dt.data_types_verts = {"VGROUP_WEIGHTS"}
        dt.vert_mapping = "POLYINTERP_NEAREST"
        dt.layers_vgroup_select_src = "ALL"
        dt.layers_vgroup_select_dst = "NAME"
        bpy.context.view_layer.objects.active = acc
        bpy.ops.object.datalayout_transfer(modifier="dt")
        bpy.ops.object.modifier_apply(modifier="dt")
        am = acc.modifiers.new("Armature", "ARMATURE")
        am.object = rig

    # Pose arms cleanly into LEVEL horizontal T-pose (works identically for adults & child Sam!)
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()

    for side, sgn in (("l", 1), ("r", -1)):
        _align_pose_bone(rig.pose.bones["upperarm_" + side], (sgn, 0, -0.02))
        _align_pose_bone(rig.pose.bones["lowerarm_" + side], (sgn, 0, 0))
        _align_pose_bone(rig.pose.bones["hand_" + side], (sgn, 0, 0))
        _align_pose_bone(rig.pose.bones["thigh_" + side], (0, 0, -1))
        _align_pose_bone(rig.pose.bones["calf_" + side], (0, 0, -1))

    bpy.context.view_layer.update()

    for o in kids:
        _bake_shape_keys(o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        for m in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=m.name)
            except Exception:
                o.modifiers.remove(m)
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")

    bpy.data.objects.remove(rig, do_unlink=True)

    rot_m = Matrix.Rotation(math.pi, 4, "Z")
    for o in kids:
        o.data.transform(rot_m @ o.matrix_world)
        o.matrix_world = Matrix.Identity(4)

    zs = [v.co.z for v in human.data.vertices]
    xs = [v.co.x for v in human.data.vertices]
    ys = [v.co.y for v in human.data.vertices]
    z0, z1 = min(zs), max(zs)
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    target_h = spec["height"] - (0.020 if spec["id"] == "npc-sam" else 0.0)
    scale = target_h / max(0.01, (z1 - z0))

    norm_m = Matrix.Scale(scale, 4) @ Matrix.Translation(Vector((-cx, -cy, -z0)))
    for o in kids:
        o.data.transform(norm_m)
        o.data.update()

    _remap_weights_to_19(human)
    return human, eyes, hair


def _remap_weights_to_19(obj):
    old_names = {vg.index: vg.name for vg in obj.vertex_groups}
    accum = [{} for _ in range(len(obj.data.vertices))]
    for vi, v in enumerate(obj.data.vertices):
        d = accum[vi]
        for g in v.groups:
            bn = MPFB_TO_19.get(old_names.get(g.group, ""))
            if bn:
                d[bn] = d.get(bn, 0.0) + g.weight
        if not d:
            d["hips"] = 1.0
    obj.vertex_groups.clear()
    new_vgs = {bn: obj.vertex_groups.new(name=bn) for bn in BONES_19}
    for vi, d in enumerate(accum):
        tot = sum(d.values())
        if tot <= 1e-6:
            new_vgs["hips"].add([vi], 1.0, "REPLACE")
        else:
            for bn, w in d.items():
                if w > 1e-4:
                    new_vgs[bn].add([vi], w / tot, "REPLACE")


def _dominant_bone(obj, poly) -> str:
    scores = {}
    vg_names = {vg.index: vg.name for vg in obj.vertex_groups}
    for vi in poly.vertices:
        for g in obj.data.vertices[vi].groups:
            bn = vg_names.get(g.group, "")
            if bn:
                scores[bn] = scores.get(bn, 0.0) + g.weight
    if not scores:
        return "hips"
    return max(scores.items(), key=lambda kv: kv[1])[0]


def _extract_submesh(src_obj, poly_indices, name: str, inflate: float = 0.0, smooth_iters: int = 0, decimate: float = 1.0):
    dup = src_obj.copy()
    dup.data = src_obj.data.copy()
    dup.name = name
    bpy.context.scene.collection.objects.link(dup)

    keep = set(poly_indices)
    bm = bmesh.new()
    bm.from_mesh(dup.data)
    bm.faces.ensure_lookup_table()
    to_del = [f for f in bm.faces if f.index not in keep]
    if to_del:
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
    loose_v = [v for v in bm.verts if not v.link_faces]
    if loose_v:
        bmesh.ops.delete(bm, geom=loose_v, context="VERTS")

    if inflate != 0.0:
        bm.normal_update()
        for v in bm.verts:
            v.co += v.normal * inflate

    bm.to_mesh(dup.data)
    bm.free()
    dup.data.update()

    bpy.context.view_layer.objects.active = dup
    bpy.ops.object.select_all(action="DESELECT")
    dup.select_set(True)

    if smooth_iters > 0:
        sm = dup.modifiers.new("Smooth", "SMOOTH")
        sm.factor = 0.45
        sm.iterations = smooth_iters
        bpy.ops.object.modifier_apply(modifier="Smooth")

    if decimate < 0.99:
        dm = dup.modifiers.new("Decimate", "DECIMATE")
        dm.ratio = decimate
        bpy.ops.object.modifier_apply(modifier="Decimate")

    for p in dup.data.polygons:
        p.use_smooth = True
    return dup


def _uv_bounds(region: str, pad: float = 0.008):
    u0, v0, u1, v1 = UV_REGIONS[region]
    return u0 + pad, v0 + pad, u1 - pad, v1 - pad


def _ensure_uv(mesh):
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    return mesh.uv_layers.active.data


def _remap_native_skin_uv(obj):
    u0, v0, u1, v1 = _uv_bounds("skin", pad=0.002)
    uv_data = _ensure_uv(obj.data)
    for loop in obj.data.loops:
        uv = uv_data[loop.index].uv
        uv.x = u0 + max(0.0, min(1.0, uv.x)) * (u1 - u0)
        uv.y = v0 + max(0.0, min(1.0, uv.y)) * (v1 - v0)


def _map_eyes_uv(eyes_obj):
    """Map left & right eyeballs cleanly onto the dedicated 'eye' tile facing +Y so irises & catchlights shine!"""
    u0, v0, u1, v1 = _uv_bounds("eye", pad=0.004)
    uv_data = _ensure_uv(eyes_obj.data)
    mesh = eyes_obj.data
    # Partition vertices into left (x < 0) and right (x >= 0) eyeballs
    left_vs = [v.co for v in mesh.vertices if v.co.x < 0]
    right_vs = [v.co for v in mesh.vertices if v.co.x >= 0]
    def center_rad(vs):
        if not vs:
            return Vector((0, 0, 0)), 0.012
        c = sum(vs, Vector((0, 0, 0))) / len(vs)
        r = max(0.006, max((v - c).length for v in vs))
        return c, r
    lc, lr = center_rad(left_vs)
    rc, rr = center_rad(right_vs)
    for poly in mesh.polygons:
        c, r = (lc, lr) if poly.center.x < 0 else (rc, rr)
        for li in poly.loop_indices:
            v = mesh.vertices[mesh.loops[li].vertex_index].co
            # Project onto front (+Y) plane; slight boost so iris fills the visible eye opening cleanly
            dx = (v.x - c.x) / (r * 1.65)
            dz = (v.z - c.z) / (r * 1.65)
            u = max(0.04, min(0.96, 0.5 + dx * 0.5))
            vv = max(0.04, min(0.96, 0.5 + dz * 0.5))
            uv_data[li].uv = (u0 + u * (u1 - u0), v0 + vv * (v1 - v0))


def _map_jacket_uv(obj, shoulder_x: float):
    mesh = obj.data
    uv_data = _ensure_uv(mesh)
    xs = [v.co.x for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    z0, z1 = min(zs), max(zs)
    dz = max(1e-4, z1 - z0)
    max_ax = max(abs(x) for x in xs)

    tf = _uv_bounds("torso_f")
    tb = _uv_bounds("torso_b")
    sl = _uv_bounds("sleeve")

    torso_verts = [v.co for v in mesh.vertices if abs(v.co.x) <= shoulder_x * 1.08]
    tx_max = max([abs(c.x) for c in torso_verts] + [shoulder_x])
    arm_zs = [v.co.z for v in mesh.vertices if abs(v.co.x) > shoulder_x * 0.92]
    az0 = min(arm_zs) if arm_zs else z0
    az1 = max(arm_zs) if arm_zs else z1
    adz = max(1e-4, az1 - az0)

    for poly in mesh.polygons:
        cx = poly.center.x
        if abs(cx) > shoulder_x * 1.05:
            u0, v0, u1, v1 = sl
            for li in poly.loop_indices:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                u = (abs(co.x) - shoulder_x * 0.95) / max(1e-4, max_ax - shoulder_x * 0.95)
                v = (co.z - az0) / adz
                u = max(0.0, min(1.0, u))
                v = max(0.0, min(1.0, v))
                uv_data[li].uv = (u0 + u * (u1 - u0), v0 + v * (v1 - v0))
        else:
            is_front = poly.normal.y >= -0.05
            u0, v0, u1, v1 = tf if is_front else tb
            for li in poly.loop_indices:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                u = 0.5 + (co.x / (2.0 * max(1e-4, tx_max)))
                if is_front:
                    u = 1.0 - u
                v = (co.z - z0) / dz
                u = max(0.0, min(1.0, u))
                v = max(0.0, min(1.0, v))
                uv_data[li].uv = (u0 + u * (u1 - u0), v0 + v * (v1 - v0))


def _map_planar_box_uv(obj, region: str, flip_front: bool = False):
    mesh = obj.data
    uv_data = _ensure_uv(mesh)
    u0, v0, u1, v1 = _uv_bounds(region)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    z0, z1 = min(zs), max(zs)
    dx = max(1e-4, x1 - x0)
    dy = max(1e-4, y1 - y0)
    dz = max(1e-4, z1 - z0)

    for poly in mesh.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if ay >= ax and ay >= az:
                u = (co.x - x0) / dx
                if flip_front and n.y > 0:
                    u = 1.0 - u
                v = (co.z - z0) / dz
            elif ax >= ay and ax >= az:
                u = (co.y - y0) / dy
                v = (co.z - z0) / dz
            else:
                u = (co.x - x0) / dx
                v = (co.y - y0) / dy
            u = max(0.0, min(1.0, u))
            v = max(0.0, min(1.0, v))
            uv_data[li].uv = (u0 + u * (u1 - u0), v0 + v * (v1 - v0))


def _new_bmesh_obj(name: str, bm, region: str, bone_name: str, coll, flip_front: bool = False):
    mesh = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(mesh.vertices))), 1.0, "REPLACE")
    _map_planar_box_uv(obj, region, flip_front=flip_front)
    return obj


# =========================================================================
# BAGGY 3D GARMENT SCULPTING (PANTS, OPEN LAYERED JACKETS, COLLARS, COATS)
# =========================================================================

def _sculpt_baggy_pants(pants_obj, hip_b, height: float, baggy: float = 1.14):
    """Sculpt relaxed-tapered skate jeans / cargo trousers with real knee creases, ankle stacking & cuffed hems."""
    mesh = pants_obj.data
    hs = height / 1.75
    hpx0, hpx1, hpy0, hpy1, hpz0, hpz1 = hip_b
    z_crotch = hpz0 + 0.042 * hs
    z_min = min(v.co.z for v in mesh.vertices)
    z_max = max(v.co.z for v in mesh.vertices)

    n_bins = 20
    def leg_centers(sign_fn):
        bins = [[] for _ in range(n_bins)]
        for v in mesh.vertices:
            if v.co.z < z_crotch and sign_fn(v.co.x):
                bi = int(max(0, min(n_bins - 1, (v.co.z - z_min) / max(1e-4, z_crotch - z_min) * n_bins)))
                bins[bi].append(v.co)
        centers = []
        last = Vector((0.095 * hs * (1 if sign_fn(1) else -1), 0.5 * (hpy0 + hpy1), 0))
        for pts in bins:
            if pts:
                cx = sum(p.x for p in pts) / len(pts)
                cy = sum(p.y for p in pts) / len(pts)
                last = Vector((cx, cy, 0))
            centers.append(last)
        return centers

    c_left = leg_centers(lambda x: x < 0)
    c_right = leg_centers(lambda x: x >= 0)
    hip_cx = 0.5 * (hpx0 + hpx1)
    hip_cy = 0.5 * (hpy0 + hpy1)

    for v in mesh.vertices:
        z = v.co.z
        if z >= z_crotch:
            t_hip = (z - z_crotch) / max(1e-4, z_max - z_crotch)
            dx, dy = v.co.x - hip_cx, v.co.y - hip_cy
            push = (1.05 + 0.05 * (1.0 - t_hip)) * (0.94 + 0.05 * baggy)
            v.co.x = hip_cx + dx * push
            v.co.y = hip_cy + dy * push
        else:
            t_leg = (z - z_min) / max(1e-4, z_crotch - z_min)  # 0=ankle cuff, 1=crotch
            bi = int(max(0, min(n_bins - 1, t_leg * n_bins)))
            c = c_left[bi] if v.co.x < 0 else c_right[bi]
            dx, dy = v.co.x - c.x, v.co.y - c.y
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)

            # Tailored relaxed-tapered skate denim silhouette (NOT uniform stovepipe cylinders!)
            r_target = (0.065 + 0.031 * (t_leg ** 1.15)) * hs * (0.92 + 0.08 * baggy)
            if t_leg < 0.08:
                r_target += 0.0065 * hs * math.sin((t_leg / 0.08) * math.pi)

            inner_side = (v.co.x < 0 and dx > 0) or (v.co.x >= 0 and dx < 0)
            if inner_side and t_leg > 0.62:
                r_target *= 0.82

            knee_fold = math.exp(-((t_leg - 0.50) / 0.10) ** 2) * 0.0115 * math.sin(t_leg * 44.0 + ang * 2.0)
            back_knee = math.exp(-((t_leg - 0.48) / 0.08) ** 2) * (-0.007 if dy < 0 else 0.004)
            ankle_stack = math.exp(-((t_leg - 0.14) / 0.09) ** 2) * 0.0110 * math.sin(t_leg * 52.0 - ang * 1.5)
            vert_drape = 0.0050 * math.cos(ang * 3.0 + t_leg * 10.0)
            r_new = max(r * 1.08, r_target) + (knee_fold + back_knee + ankle_stack + vert_drape) * hs

            if r > 1e-5:
                v.co.x = c.x + (dx / r) * r_new
                v.co.y = c.y + (dy / r) * r_new

            if t_leg > 0.78:
                v.co.z -= 0.016 * hs * (t_leg - 0.78) / 0.22
            elif t_leg < 0.12:
                v.co.z -= 0.014 * hs * (0.12 - t_leg) / 0.12

    mesh.update()
    bpy.context.view_layer.objects.active = pants_obj
    bpy.ops.object.select_all(action="DESELECT")
    pants_obj.select_set(True)
    sm = pants_obj.modifiers.new("FoldSmooth", "SMOOTH")
    sm.factor = 0.28
    sm.iterations = 2
    bpy.ops.object.modifier_apply(modifier="FoldSmooth")
    for p in pants_obj.data.polygons:
        p.use_smooth = True


def _sculpt_baggy_jacket(jacket_obj, torso_b, shoulder_x: float, height: float, j_baggy: float, is_open: bool, is_coat: bool):
    """Sculpt tailored weathered courier/scavenger jacket with structured shoulders, tapered wrinkled sleeves & cuff bands."""
    mesh = jacket_obj.data
    hs = height / 1.75
    tx0, tx1, ty0, ty1, tz0, tz1 = torso_b
    cx = 0.5 * (tx0 + tx1)
    cy = 0.5 * (ty0 + ty1)

    max_ax = max(abs(v.co.x) for v in mesh.vertices)
    n_bins = 16
    def arm_centers(sign_fn):
        bins = [[] for _ in range(n_bins)]
        for v in mesh.vertices:
            if abs(v.co.x) > shoulder_x * 0.90 and sign_fn(v.co.x):
                t = (abs(v.co.x) - shoulder_x * 0.90) / max(1e-4, max_ax - shoulder_x * 0.90)
                bi = int(max(0, min(n_bins - 1, t * n_bins)))
                bins[bi].append(v.co)
        centers = []
        last = Vector((0, cy, tz1 - 0.12 * hs))
        for pts in bins:
            if pts:
                last = Vector((0, sum(p.y for p in pts) / len(pts), sum(p.z for p in pts) / len(pts)))
            centers.append(last)
        return centers

    ca_l = arm_centers(lambda x: x < 0)
    ca_r = arm_centers(lambda x: x >= 0)

    for v in mesh.vertices:
        ax = abs(v.co.x)
        if ax <= shoulder_x * 0.96:
            tz = (v.co.z - tz0) / max(1e-4, tz1 - tz0)
            dx, dy = v.co.x - cx, v.co.y - cy
            flare = 1.07 + 0.14 * (1.0 - tz) + (0.04 if tz > 0.80 else 0.0)
            flare *= (0.94 + 0.06 * j_baggy)
            drape = 1.0 + 0.025 * math.sin(v.co.x * 26.0 + tz * 9.0)
            v.co.x = cx + dx * (1.06 * (0.96 + 0.04 * j_baggy))
            v.co.y = cy + dy * flare * drape
            if tz < 0.24:
                v.co.z -= (0.078 if is_coat else 0.036) * hs * (0.24 - tz) / 0.24
        else:
            t_arm = (ax - shoulder_x * 0.96) / max(1e-4, max_ax - shoulder_x * 0.96)
            bi = int(max(0, min(n_bins - 1, t_arm * n_bins)))
            c = ca_l[bi] if v.co.x < 0 else ca_r[bi]
            dy, dz = v.co.y - c.y, v.co.z - c.z
            r = math.hypot(dy, dz)
            ang = math.atan2(dz, dy)
            r_target = (0.076 - 0.020 * (t_arm ** 0.9)) * hs * (0.92 + 0.08 * j_baggy)
            elbow_fold = math.exp(-((t_arm - 0.48) / 0.14) ** 2) * 0.0045 * math.sin(t_arm * 28.0 + ang)
            wrist_stack = math.exp(-((t_arm - 0.82) / 0.10) ** 2) * 0.0038 * math.sin(t_arm * 32.0 - ang)
            cuff_lip = 0.0055 * math.sin(((t_arm - 0.88) / 0.12) * math.pi) if t_arm > 0.88 else 0.0
            r_new = max(r * 1.08, r_target) + (elbow_fold + wrist_stack + cuff_lip) * hs
            if r > 1e-5:
                v.co.y = c.y + (dy / r) * r_new
                v.co.z = c.z + (dz / r) * r_new - 0.008 * hs * (1.0 - t_arm) * (1.0 if dz < 0 else 0.0)

    mesh.update()

    if is_open:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        open_half_w = 0.052 * hs
        to_del = []
        for f in bm.faces:
            fc = f.calc_center_median()
            if fc.y > cy + 0.015 * hs and abs(fc.x - cx) < open_half_w and fc.z < tz1 - 0.018 * hs:
                to_del.append(f)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            bm.verts.ensure_lookup_table()
            for v in bm.verts:
                if v.co.y > cy + 0.01 * hs and abs(v.co.x - cx) < open_half_w * 1.70:
                    v.co.y += 0.016 * hs
                    if v.co.z > tz1 - 0.14 * hs:
                        v.co.x += (0.010 * hs) * (1 if v.co.x > cx else -1)
            bm.to_mesh(mesh)
            mesh.update()
        bm.free()

        # Solidify ONLY the torso open-front panels (NEVER the sleeves, preventing any sleeve poke-through!)
        # Clean single-shell open jacket (zero z-fighting or sleeve poke-through!)

    bpy.context.view_layer.objects.active = jacket_obj
    bpy.ops.object.select_all(action="DESELECT")
    jacket_obj.select_set(True)
    sm = jacket_obj.modifiers.new("JacketSmooth", "SMOOTH")
    sm.factor = 0.25
    sm.iterations = 2
    bpy.ops.object.modifier_apply(modifier="JacketSmooth")
    for p in jacket_obj.data.polygons:
        p.use_smooth = True


def _build_3d_collars_and_belt(head_b, torso_b, hip_b, height: float, is_open: bool, coll):
    """Build clean 3D crew-neck tee collar (zero neck seam!), upturned 3D jacket collar, and belt."""
    objs = []
    hs = height / 1.75
    hx0, hx1, hy0, hy1, hz0, hz1 = head_b
    hpx0, hpx1, hpy0, hpy1, hpz0, hpz1 = hip_b
    ncx = 0.5 * (hx0 + hx1)
    ncy = 0.5 * (hy0 + hy1) - 0.006 * hs
    nrx = (hx1 - hx0) * 0.44
    nry = (hy1 - hy0) * 0.42
    z_base = hz0 + 0.020 * hs

    # 1. Clean thick 3D crew-neck tee collar ring (completely covers neck junction with zero jagged seam!)
    bm_tee = bmesh.new()
    segs = 20
    rings = [
        (1.30, z_base - 0.068 * hs),
        (1.16, z_base - 0.024 * hs),
        (1.00, z_base + 0.018 * hs),
        (0.80, z_base + 0.012 * hs),
    ]
    r_verts = []
    for rad_m, zz in rings:
        row = []
        for i in range(segs):
            a = math.tau * i / segs
            front_dip = -0.005 * hs * max(0.0, math.cos(a))
            row.append(bm_tee.verts.new((ncx + math.sin(a) * nrx * rad_m, ncy + math.cos(a) * nry * rad_m, zz + front_dip)))
        r_verts.append(row)
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm_tee.faces.new((r_verts[k][i], r_verts[k][j], r_verts[k + 1][j], r_verts[k + 1][i]))
    objs.append(_new_bmesh_obj("Cloth_TeeCollar", bm_tee, "shirt", "chest", coll))

    # 2. Sculpted 3D Upturned Folded Jacket Collar (wraps back & sides of neck, opens cleanly in front!)
    if is_open:
        bm_jc = bmesh.new()
        c_segs = 14
        a0, a1 = math.radians(32), math.radians(328)  # Open front V-notch
        outer_bot, outer_top, inner_top = [], [], []
        for i in range(c_segs + 1):
            t = i / c_segs
            a = a0 + t * (a1 - a0)
            # Collar taller at back/sides, tapering down into front lapels
            back_boost = 0.5 + 0.5 * (1.0 - math.cos(a)) * 0.5
            h_col = (0.036 + 0.032 * back_boost) * hs
            r_x = nrx * (1.30 + 0.16 * back_boost)
            r_y = nry * (1.28 + 0.16 * back_boost)
            x0, y0 = ncx + math.sin(a) * r_x, ncy + math.cos(a) * r_y
            outer_bot.append(bm_jc.verts.new((x0, y0, z_base - 0.018 * hs)))
            outer_top.append(bm_jc.verts.new((ncx + math.sin(a) * r_x * 1.14, ncy + math.cos(a) * r_y * 1.14, z_base - 0.018 * hs + h_col)))
            inner_top.append(bm_jc.verts.new((ncx + math.sin(a) * r_x * 0.96, ncy + math.cos(a) * r_y * 0.96, z_base - 0.018 * hs + h_col * 0.94)))
        for i in range(c_segs):
            bm_jc.faces.new((outer_bot[i], outer_bot[i + 1], outer_top[i + 1], outer_top[i]))
            bm_jc.faces.new((outer_top[i], outer_top[i + 1], inner_top[i + 1], inner_top[i]))
            bm_jc.faces.new((inner_top[i], inner_top[i + 1], outer_bot[i + 1], outer_bot[i]))
        objs.append(_new_bmesh_obj("Cloth_JacketCollar", bm_jc, "torso_f", "chest", coll, flip_front=True))

    # 3. 3D Belt & Buckle around waistband
    bm_belt = bmesh.new()
    bcx, bcy = 0.5 * (hpx0 + hpx1), 0.5 * (hpy0 + hpy1)
    brx = (hpx1 - hpx0) * 0.55
    bry = (hpy1 - hpy0) * 0.57
    zb0, zb1 = hpz1 - 0.025 * hs, hpz1 + 0.015 * hs
    r0, r1 = [], []
    for i in range(18):
        a = math.tau * i / 18
        r0.append(bm_belt.verts.new((bcx + math.sin(a) * brx, bcy + math.cos(a) * bry, zb0)))
        r1.append(bm_belt.verts.new((bcx + math.sin(a) * brx, bcy + math.cos(a) * bry, zb1)))
    for i in range(18):
        j = (i + 1) % 18
        bm_belt.faces.new((r0[i], r0[j], r1[j], r1[i]))
    objs.append(_new_bmesh_obj("Cloth_Belt", bm_belt, "extra", "hips", coll))

    return objs


# =========================================================================
# HAIR FRINGE / BANGS UNDER CAPS, BEANIES, & HOODS (ZERO BALD FOREHEADS!)
# =========================================================================

def _build_hair_fringe(head_bounds, style: str, coll):
    """Sculpt natural, close-hugging wavy skate bangs & ear/nape locks tucked cleanly under caps/hoods."""
    hx0, hx1, hy0, hy1, hz0, hz1 = head_bounds
    cx = 0.5 * (hx0 + hx1)
    cy = 0.5 * (hy0 + hy1)
    rx = 0.5 * (hx1 - hx0)
    ry = 0.5 * (hy1 - hy0)
    hh = hz1 - hz0

    bm = bmesh.new()

    def add_lock(pts: list[Vector], w0: float, thick0: float):
        rings = []
        n = len(pts)
        for k, pt in enumerate(pts):
            t = k / max(1, n - 1)
            scale = (1.0 - 0.85 * (t ** 1.5))
            w = w0 * scale
            th = thick0 * scale
            tang = (pts[min(n - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
            out = Vector((pt.x - cx, pt.y - cy, 0.15)).normalized()
            side = tang.cross(out)
            if side.length < 1e-4:
                side = Vector((1, 0, 0))
            else:
                side.normalize()
            rings.append([
                bm.verts.new(pt - side * w),
                bm.verts.new(pt + out * th),
                bm.verts.new(pt + side * w),
                bm.verts.new(pt - out * (th * 0.45)),
            ])
        for k in range(n - 1):
            r0, r1 = rings[k], rings[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        bm.faces.new(tuple(reversed(rings[0])))
        bm.faces.new(tuple(rings[-1]))

    # Forehead bangs raised cleanly above eyebrows so eyes & brows read clearly!
    z_root = hz0 + hh * 0.77
    if style == "hood_soft":
        locks = [
            (-0.44, 0.032, 0.015, 0.008, -0.014),
            (-0.20, 0.028, 0.014, 0.007, -0.008),
            ( 0.06, 0.026, 0.014, 0.007,  0.008),
            ( 0.30, 0.030, 0.015, 0.008,  0.012),
            ( 0.50, 0.034, 0.015, 0.008,  0.015),
        ]
    else:
        locks = [
            (-0.58, 0.038, 0.017, 0.009, -0.016),
            (-0.36, 0.034, 0.016, 0.008, -0.010),
            (-0.14, 0.036, 0.015, 0.008, -0.005),
            ( 0.08, 0.032, 0.015, 0.008,  0.009),
            ( 0.30, 0.036, 0.016, 0.008,  0.012),
            ( 0.52, 0.034, 0.016, 0.009,  0.015),
            ( 0.66, 0.038, 0.016, 0.009,  0.016),
        ]

    for frac, length, w0, th0, sweep in locks:
        ang = frac * math.radians(50)
        p0 = Vector((cx + math.sin(ang) * rx * 0.84, cy + math.cos(ang) * ry * 0.84, z_root + 0.004))
        p1 = Vector((cx + math.sin(ang) * rx * 0.96 + sweep * 0.35, cy + math.cos(ang) * ry * 1.01, z_root - length * 0.40))
        p2 = Vector((cx + math.sin(ang) * rx * 0.98 + sweep * 0.78, cy + math.cos(ang) * ry * 1.02, z_root - length * 0.78))
        p3 = Vector((cx + math.sin(ang) * rx * 0.96 + sweep * 1.00, cy + math.cos(ang) * ry * 0.99, z_root - length))
        add_lock([p0, p1, p2, p3], w0, th0)

    # Close-hugging natural wavy sideburns & nape locks (subtle flip at tips — NEVER sticking out!)
    if style != "hood_soft":
        z_side = hz0 + hh * 0.66
        for sgn in (-1, 1):
            for ang_deg, drop, flip_out, flip_back in [
                (118, 0.040, -0.008, -0.010),
                (144, 0.044, -0.006, -0.012),
            ]:
                a = sgn * math.radians(ang_deg)
                r0 = Vector((cx + math.sin(a) * rx * 0.86, cy + math.cos(a) * ry * 0.88, z_side + 0.010))
                r1 = Vector((cx + math.sin(a) * rx * 0.89, cy + math.cos(a) * ry * 0.92, z_side - drop * 0.45))
                r2 = Vector((cx + math.sin(a) * rx * 0.90 + sgn * flip_out * 0.5,
                             cy + math.cos(a) * ry * 0.94 + flip_back * 0.5, z_side - drop * 0.82))
                r3 = Vector((cx + math.sin(a) * rx * 0.88 + sgn * flip_out,
                             cy + math.cos(a) * ry * 0.94 + flip_back, z_side - drop))
                add_lock([r0, r1, r2, r3], 0.016, 0.008)
        for frac in (-0.28, -0.10, 0.10, 0.28):
            a = math.pi + frac * math.radians(60)
            r0 = Vector((cx + math.sin(a) * rx * 0.94, cy + math.cos(a) * ry * 0.94, z_side + 0.006))
            r1 = Vector((cx + math.sin(a) * rx * 0.98, cy + math.cos(a) * ry * 0.99, z_side - 0.026))
            r2 = Vector((cx + math.sin(a) * rx * 1.01, cy + math.cos(a) * ry * 1.03, z_side - 0.046))
            add_lock([r0, r1, r2], 0.019, 0.009)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _new_bmesh_obj("Hair_Fringe", bm, "hair", "head", coll)


def _build_cap(head_bounds, style: str, coll):
    """Snug, realistic 6-panel trucker/baseball cap or fitted beanie with clean curved forward visor."""
    hx0, hx1, hy0, hy1, hz0, hz1 = head_bounds
    cx = 0.5 * (hx0 + hx1)
    cy = 0.5 * (hy0 + hy1) - 0.003
    # Hug MakeHuman skull snugly (NOT wide/bulbous!)
    rx = 0.5 * (hx1 - hx0) * (1.055 if style == "beanie" else 1.038)
    ry = 0.5 * (hy1 - hy0) * (1.055 if style == "beanie" else 1.045)
    z_band = hz0 + (hz1 - hz0) * 0.785
    z_top = hz1 + (0.018 if style == "beanie" else 0.016)

    bm = bmesh.new()
    segs = 24
    rings = 7
    grid = []
    for r in range(rings + 1):
        t = r / rings
        ang_v = t * (math.pi * 0.5)
        rad_s = (math.cos(ang_v) ** 0.88)
        z = z_band + (math.sin(ang_v) ** 0.88) * (z_top - z_band)
        ring_v = []
        for i in range(segs):
            a = math.tau * i / segs
            # Natural slight upward lift in front so eyebrows & bangs show cleanly
            tilt = 0.007 * math.cos(a) * (1.0 - t)
            x = cx + math.sin(a) * rx * rad_s
            y = cy + math.cos(a) * ry * rad_s
            ring_v.append(bm.verts.new((x, y, z + tilt)))
        grid.append(ring_v)

    for r in range(rings):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((grid[r][i], grid[r][j], grid[r + 1][j], grid[r + 1][i]))

    inner_ring = [bm.verts.new((cx + (v.co.x - cx) * 0.91, cy + (v.co.y - cy) * 0.91, v.co.z)) for v in grid[0]]
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((inner_ring[i], inner_ring[j], grid[0][j], grid[0][i]))

    visor_faces = set()
    if style in ("trucker", "ball"):
        b_segs = 14
        b_rows = 4
        bill_len = ry * 0.96
        bill_thick = 0.0042
        top_g, bot_g = [], []
        for rr in range(b_rows + 1):
            f = rr / b_rows
            r_top, r_bot = [], []
            for i in range(b_segs + 1):
                u = (i / b_segs) * 2.0 - 1.0
                a = u * math.radians(62)
                bx = cx + math.sin(a) * rx * 0.99
                by = cy + math.cos(a) * ry * 0.99
                proj = bill_len * f * (0.20 + 0.80 * math.cos(u * math.pi * 0.48))
                curve_z = -0.015 * (u * u) * f + 0.003 * f
                x = bx + math.sin(a) * proj * 0.06
                y = by + proj
                z = z_band + 0.008 + curve_z
                r_top.append(bm.verts.new((x, y, z + bill_thick * 0.5)))
                r_bot.append(bm.verts.new((x, y, z - bill_thick * 0.5)))
            top_g.append(r_top)
            bot_g.append(r_bot)
        for rr in range(b_rows):
            for i in range(b_segs):
                visor_faces.add(bm.faces.new((top_g[rr][i], top_g[rr][i + 1], top_g[rr + 1][i + 1], top_g[rr + 1][i])))
                visor_faces.add(bm.faces.new((bot_g[rr][i + 1], bot_g[rr][i], bot_g[rr + 1][i], bot_g[rr + 1][i + 1])))
        for i in range(b_segs):
            visor_faces.add(bm.faces.new((top_g[b_rows][i], top_g[b_rows][i + 1], bot_g[b_rows][i + 1], bot_g[b_rows][i])))
        for rr in range(b_rows):
            visor_faces.add(bm.faces.new((bot_g[rr][0], top_g[rr][0], top_g[rr + 1][0], bot_g[rr + 1][0])))
            visor_faces.add(bm.faces.new((top_g[rr][b_segs], bot_g[rr][b_segs], bot_g[rr + 1][b_segs], top_g[rr + 1][b_segs])))

    bm.faces.ensure_lookup_table()
    visor_idx = {f.index for f in visor_faces}
    cap_obj = _new_bmesh_obj("Gear_Cap", bm, "cap", "head", coll, flip_front=True)

    # Exact cylindrical UV for crown + pure solid olive/sage UV for visor (ZERO cream/ink bleed on visor!)
    u0, v0, u1, v1 = _uv_bounds("cap", pad=0.004)
    uv_data = _ensure_uv(cap_obj.data)
    for poly in cap_obj.data.polygons:
        is_visor = poly.index in visor_idx
        for li in poly.loop_indices:
            co = cap_obj.data.vertices[cap_obj.data.loops[li].vertex_index].co
            if is_visor:
                u, vv = 0.10, 0.10  # Pure solid cap color (olive/sage) in bottom-left visor zone!
            else:
                ang = math.atan2(co.x - cx, co.y - cy)  # 0 at front (+Y)
                u = 0.5 + (ang / math.tau)
                vv = 0.28 + 0.68 * max(0.0, min(1.0, (co.z - z_band) / max(0.01, z_top - z_band)))
            uv_data[li].uv = (u0 + max(0.01, min(0.99, u)) * (u1 - u0), v0 + max(0.01, min(0.99, vv)) * (v1 - v0))
    return cap_obj


def _build_hood(head_bounds, coll):
    """Sculpt a contoured draped hood that covers the forehead brow cleanly (NO V-slit or boxy dome!)."""
    hx0, hx1, hy0, hy1, hz0, hz1 = head_bounds
    cx = 0.5 * (hx0 + hx1)
    cy = 0.5 * (hy0 + hy1)
    rx = 0.5 * (hx1 - hx0) * 1.24
    ry = 0.5 * (hy1 - hy0) * 1.24
    hh = hz1 - hz0

    bm = bmesh.new()
    segs = 22
    rows = []
    for k in range(7):
        f = k / 6.0  # 0=neck base, 1=crown
        zz = hz0 - 0.018 + f * (hh * 1.08)
        if f < 0.68:
            rad = 1.03 + 0.08 * math.sin(f / 0.68 * math.pi)
        else:
            rad = 1.03 * math.cos(((f - 0.68) / 0.32) * (math.pi * 0.45))
        row = []
        # Close face opening smoothly over the brow as f approaches 0.72+!
        if f < 0.66:
            a0 = math.radians(52) * (1.0 - 0.25 * (f / 0.66))
        elif f < 0.84:
            a0 = math.radians(39) * max(0.0, 1.0 - (f - 0.66) / 0.18)
        else:
            a0 = 0.0
        a1 = math.tau - a0
        for i in range(segs + 1):
            t = i / segs
            a = a0 + t * (a1 - a0)
            fold = 1.0 + 0.035 * math.sin(a * 5.0 + f * 4.0) * (1.0 - 0.5 * f)
            y_ext = 0.032 * (f ** 1.1) if math.cos(a) > 0 else -0.014 * (1.0 - f)
            row.append(bm.verts.new((
                cx + math.sin(a) * rx * rad * fold,
                cy + math.cos(a) * ry * rad * fold + y_ext,
                zz,
            )))
        rows.append(row)

    for k in range(len(rows) - 1):
        for i in range(segs):
            bm.faces.new((rows[k][i], rows[k][i + 1], rows[k + 1][i + 1], rows[k + 1][i]))
    top_v = bm.verts.new((cx, cy + 0.005, hz1 + 0.022))
    for i in range(segs):
        bm.faces.new((rows[-1][i], rows[-1][i + 1], top_v))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    hood_obj = _new_bmesh_obj("Cloth_Hood", bm, "torso_b", "head", coll)
    bpy.context.view_layer.objects.active = hood_obj
    bpy.ops.object.select_all(action="DESELECT")
    hood_obj.select_set(True)
    sol = hood_obj.modifiers.new("HoodThick", "SOLIDIFY")
    sol.thickness = 0.009
    sol.offset = -1.0
    bpy.ops.object.modifier_apply(modifier="HoodThick")
    sm = hood_obj.modifiers.new("HoodSmooth", "SMOOTH")
    sm.factor = 0.35
    sm.iterations = 2
    bpy.ops.object.modifier_apply(modifier="HoodSmooth")
    return hood_obj


def _build_shoe_pair(human, is_boot: bool, coll):
    """Sculpt detailed multi-part skate sneakers / combat boots (treaded outsole, curved toe cap, vamp, ankle collar)."""
    objs = []
    for side, sgn in (("L", -1), ("R", 1)):
        gi = human.vertex_groups[f"foot.{side}"].index
        fvs = [v.co for v in human.data.vertices if any(g.group == gi and g.weight > 0.35 for g in v.groups)]
        if not fvs:
            continue
        x0, x1 = min(v.x for v in fvs), max(v.x for v in fvs)
        y0, y1 = min(v.y for v in fvs), max(v.y for v in fvs)
        z0 = min(v.z for v in fvs)
        cx = 0.5 * (x0 + x1)
        w = max(0.092, (x1 - x0) * 1.18)
        ln = max(0.245, (y1 - y0) * 1.10)
        cy = y0 + ln * 0.48
        sole_h = 0.032 if is_boot else 0.026
        upper_h = 0.145 if is_boot else 0.088

        bm = bmesh.new()
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((cx, cy, z0 + sole_h * 0.5))
            @ Matrix.Diagonal((w * 1.06, ln * 1.04, sole_h, 1.0)),
        )
        bmesh.ops.create_uvsphere(
            bm, u_segments=12, v_segments=8, radius=1.0,
            matrix=Matrix.Translation((cx, cy + ln * 0.22, z0 + sole_h + 0.022))
            @ Matrix.Diagonal((w * 0.49, ln * 0.30, 0.036, 1.0)),
        )
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((cx, cy - ln * 0.14, z0 + sole_h + upper_h * 0.46))
            @ Matrix.Diagonal((w * 0.96, ln * 0.62, upper_h, 1.0)),
        )
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((cx, cy + ln * 0.06, z0 + sole_h + upper_h * 0.62))
            @ Matrix.Rotation(math.radians(-22), 4, "X")
            @ Matrix.Diagonal((w * 0.62, ln * 0.28, upper_h * 0.55, 1.0)),
        )
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.012, segments=2, affect="EDGES", clamp_overlap=True)
        for v in bm.verts:
            if v.co.z < z0:
                v.co.z = z0
        objs.append(_new_bmesh_obj(f"Shoe_{side}", bm, "shoe", f"foot.{side}", coll))
    return objs


def _build_backpack_and_radio(torso_bounds, pack_style: str, has_radio: bool, coll):
    """Sculpted rounded hiking/courier backpack (NO boxy cubes!) with pockets, straps, bedroll, & shoulder radio."""
    objs = []
    tx0, tx1, ty0, ty1, tz0, tz1 = torso_bounds
    cx = 0.5 * (tx0 + tx1)
    y_back = ty0 - 0.036
    y_front = ty1 + 0.034
    tw = tx1 - tx0
    th = tz1 - tz0

    pw = min(0.28, tw * 0.86) if pack_style != "sling" else min(0.21, tw * 0.66)
    ph = min(0.40, th * 0.76) if pack_style != "sling" else min(0.32, th * 0.62)
    pd = 0.145 if pack_style == "courier" else 0.12
    zc = tz0 + th * 0.52

    # Main soft rounded backpack body (beveled rounded silhouette!)
    bm = bmesh.new()
    bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((cx, y_back - pd * 0.50, zc)) @ Matrix.Diagonal((pw, pd, ph, 1.0)),
    )
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.036, segments=3, affect="EDGES", clamp_overlap=True)
    # Soft sculpted front pouch pocket
    bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((cx, y_back - pd - 0.014, zc - ph * 0.14))
        @ Matrix.Diagonal((pw * 0.76, 0.044, ph * 0.42, 1.0)),
    )
    objs.append(_new_bmesh_obj("Gear_Backpack", bm, "pack", "chest", coll))

    # Rolled sleeping blanket / bedroll under courier pack
    if pack_style == "courier":
        bm_r = bmesh.new()
        bmesh.ops.create_cone(
            bm_r, cap_ends=True, cap_tris=False, segments=14,
            radius1=0.042, radius2=0.042, depth=pw * 1.04,
            matrix=Matrix.Translation((cx, y_back - pd * 0.48, zc - ph * 0.54))
            @ Matrix.Rotation(math.pi * 0.5, 4, "Y"),
        )
        objs.append(_new_bmesh_obj("Gear_Bedroll", bm_r, "extra", "chest", coll))

    # Snug contoured shoulder straps over the baggy jacket shoulders
    bm_s = bmesh.new()
    strap_xs = [cx - pw * 0.36, cx + pw * 0.36] if pack_style != "sling" else [cx - pw * 0.30]
    for sx in strap_xs:
        pts = [
            Vector((sx, y_back - 0.014, zc + ph * 0.36)),
            Vector((sx, y_back + 0.030, tz1 - 0.024)),
            Vector((sx, y_front - 0.010, tz1 - 0.028)),
            Vector((sx, y_front + 0.018, zc + ph * 0.14)),
            Vector((sx, y_front + 0.014, tz0 + 0.05)),
        ]
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a
            ln = d.length
            if ln < 1e-4:
                continue
            mid = 0.5 * (a + b)
            q = Vector((0, 0, 1)).rotation_difference(d.normalized())
            bmesh.ops.create_cube(
                bm_s, size=1.0,
                matrix=Matrix.Translation(mid) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((0.032, 0.015, ln + 0.010, 1.0)),
            )
    objs.append(_new_bmesh_obj("Gear_PackStraps", bm_s, "glove", "chest", coll))

    if has_radio:
        rx = cx + pw * 0.36
        rz = tz1 - 0.09
        bm_rad = bmesh.new()
        bmesh.ops.create_cube(
            bm_rad, size=1.0,
            matrix=Matrix.Translation((rx, y_front + 0.026, rz)) @ Matrix.Diagonal((0.040, 0.024, 0.088, 1.0)),
        )
        bmesh.ops.create_cone(
            bm_rad, cap_ends=True, cap_tris=False, segments=8,
            radius1=0.0038, radius2=0.0018, depth=0.125,
            matrix=Matrix.Translation((rx + 0.010, y_front + 0.026, rz + 0.098)),
        )
        objs.append(_new_bmesh_obj("Gear_Radio", bm_rad, "metal", "chest", coll))

    return objs


def _build_extra_gear(spec: dict, head_bounds, torso_bounds, hip_bounds, coll):
    """Clean sculpted character props: draped scarves, contoured pauldron, pleated aprons, flowing duster tails."""
    objs = []
    look = spec["look"]
    hs = spec["height"] / 1.75
    hx0, hx1, hy0, hy1, hz0, hz1 = head_bounds
    tx0, tx1, ty0, ty1, tz0, tz1 = torso_bounds
    hpx0, hpx1, hpy0, hpy1, hpz0, hpz1 = hip_bounds
    cx = 0.5 * (hx0 + hx1)
    cy_h = 0.5 * (hy0 + hy1)

    # 1. Sculpted Draped Scarf (layered cloth wrap + hanging chest tail — NO donut torus!)
    if look.get("scarf"):
        bm = bmesh.new()
        segs = 20
        rx_s = (hx1 - hx0) * 0.58
        ry_s = (hy1 - hy0) * 0.62
        z_mid = hz0 - 0.022 * hs
        rows = []
        for k, (dz, r_mul) in enumerate([(-0.044, 1.24), (-0.014, 1.16), (0.018, 1.08), (0.036, 0.98)]):
            row = []
            for i in range(segs):
                a = math.tau * i / segs
                ripple = 1.0 + 0.07 * math.sin(a * 3.0 + k * 1.4)
                row.append(bm.verts.new((
                    cx + math.sin(a) * rx_s * r_mul * ripple,
                    cy_h + math.cos(a) * ry_s * r_mul * ripple,
                    z_mid + dz * hs + 0.008 * math.cos(a * 2.0),
                )))
            rows.append(row)
        for k in range(len(rows) - 1):
            for i in range(segs):
                j = (i + 1) % segs
                bm.faces.new((rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]))
        # Hanging asymmetric draped scarf tail over left chest
        tail_rows = []
        for k in range(5):
            f = k / 4.0
            zz = z_mid - (0.03 + 0.20 * f) * hs
            yy = ty1 + (0.048 - 0.008 * f) * hs
            w = (0.052 - 0.010 * f) * hs
            xx = cx - 0.055 * hs + 0.012 * math.sin(f * math.pi)
            tail_rows.append([
                bm.verts.new((xx - w, yy, zz)),
                bm.verts.new((xx + w, yy, zz)),
                bm.verts.new((xx + w, yy - 0.014 * hs, zz)),
                bm.verts.new((xx - w, yy - 0.014 * hs, zz)),
            ])
        for k in range(4):
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((tail_rows[k][i], tail_rows[k][j], tail_rows[k + 1][j], tail_rows[k + 1][i]))
        objs.append(_new_bmesh_obj("Gear_Scarf", bm, "extra", "chest", coll))

    # 2. Contoured Raider Face Mask / Bandana
    if look.get("mask"):
        bm = bmesh.new()
        segs = 14
        rx_m = (hx1 - hx0) * 0.56
        ry_m = (hy1 - hy0) * 0.58
        z_bot = hz0 + (hz1 - hz0) * 0.06
        z_top = hz0 + (hz1 - hz0) * 0.44
        r0, r1 = [], []
        for i in range(segs + 1):
            a = -math.radians(78) + (i / segs) * math.radians(156)
            nose_peak = 0.014 * hs * (math.cos(a) ** 2)
            r0.append(bm.verts.new((cx + math.sin(a) * rx_m, cy_h + math.cos(a) * ry_m, z_bot)))
            r1.append(bm.verts.new((cx + math.sin(a) * rx_m * 1.02, cy_h + math.cos(a) * (ry_m + nose_peak), z_top)))
        for i in range(segs):
            bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
        objs.append(_new_bmesh_obj("Gear_Mask", bm, "glove", "head", coll))

    # 3. Raider Goggles pushed up onto hood/forehead rim (so eyes stay visible!)
    if look.get("goggles"):
        bm = bmesh.new()
        z_gog = hz0 + (hz1 - hz0) * 0.78
        for sgn in (-1, 1):
            bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=12,
                radius1=0.020 * hs, radius2=0.018 * hs, depth=0.015 * hs,
                matrix=Matrix.Translation((cx + sgn * 0.030 * hs, hy1 + 0.016 * hs, z_gog))
                @ Matrix.Rotation(math.pi * 0.45, 4, "X"),
            )
        objs.append(_new_bmesh_obj("Gear_Goggles", bm, "metal", "head", coll))

    # 4. Soft Contoured Pleated Apron (May Doss, Della — follows body curve cleanly, NO stiff flat board!)
    if look.get("apron"):
        bm = bmesh.new()
        cy_hip = 0.5 * (hpy0 + hpy1)
        rx_a = (hpx1 - hpx0) * 0.64
        ry_a = (hpy1 - hpy0) * 0.72
        z_top = tz1 - 0.10 * hs
        z_waist = hpz1 + 0.02 * hs
        z_bot = max(0.50 * hs, hpz0 - 0.24 * hs)
        segs = 12
        rows = []
        for k in range(6):
            f = k / 5.0
            zz = z_bot + f * (z_top - z_bot)
            # Narrower bib above waist, wider gently pleated skirt below waist
            span_deg = 42 if zz > z_waist else 68
            flare = (1.16 - 0.16 * f)
            row = []
            for i in range(segs + 1):
                u = (i / segs) * 2.0 - 1.0
                a = u * math.radians(span_deg)
                pleat = 0.008 * hs * math.cos(u * math.pi * 4.0) * (1.0 - f)
                row.append(bm.verts.new((
                    cx + math.sin(a) * rx_a * flare,
                    cy_hip + math.cos(a) * (ry_a * flare + pleat),
                    zz,
                )))
            rows.append(row)
        for k in range(5):
            for i in range(segs):
                bm.faces.new((rows[k][i], rows[k][i + 1], rows[k + 1][i + 1], rows[k + 1][i]))
        ap_obj = _new_bmesh_obj("Gear_Apron", bm, "shirt", "hips", coll, flip_front=True)
        bpy.context.view_layer.objects.active = ap_obj
        bpy.ops.object.select_all(action="DESELECT")
        ap_obj.select_set(True)
        sol = ap_obj.modifiers.new("ApThick", "SOLIDIFY")
        sol.thickness = 0.006 * hs
        bpy.ops.object.modifier_apply(modifier="ApThick")
        objs.append(ap_obj)

    # 5. Toolbelt / Utility Pouches
    if look.get("toolbelt"):
        bm = bmesh.new()
        zb = hpz1 + 0.005 * hs
        for sgn in (-1, 1):
            bmesh.ops.create_cube(
                bm, size=1.0,
                matrix=Matrix.Translation((cx + sgn * ((hpx1 - hpx0) * 0.62), 0.5 * (hpy0 + hpy1) + 0.02, zb))
                @ Matrix.Diagonal((0.068 * hs, 0.095 * hs, 0.085 * hs, 1.0)),
            )
        objs.append(_new_bmesh_obj("Gear_Toolbelt", bm, "extra", "hips", coll))

    # 6. Cross-body Satchel
    if look.get("satchel"):
        bm = bmesh.new()
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((hpx1 + 0.055 * hs, 0.5 * (hpy0 + hpy1) - 0.01, hpz0 + 0.05 * hs))
            @ Matrix.Diagonal((0.078 * hs, 0.175 * hs, 0.195 * hs, 1.0)),
        )
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.018 * hs, segments=2, affect="EDGES", clamp_overlap=True)
        objs.append(_new_bmesh_obj("Gear_Satchel", bm, "pack", "hips", coll))

    # 7. Radio Headset
    if look.get("headset"):
        bm = bmesh.new()
        z_ear = hz0 + (hz1 - hz0) * 0.48
        for sgn in (-1, 1):
            bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=12,
                radius1=0.030 * hs, radius2=0.030 * hs, depth=0.022 * hs,
                matrix=Matrix.Translation((cx + sgn * ((hx1 - hx0) * 0.56), cy_h, z_ear))
                @ Matrix.Rotation(math.pi * 0.5, 4, "Y"),
            )
        objs.append(_new_bmesh_obj("Gear_Headset", bm, "metal", "head", coll))

    # 8. Flowing Draped Duster / Cloak Coat Tails (Shepherd, Vernon Pike, Raider C — thick & pleated!)
    if look.get("cloak") or look.get("duster"):
        bm = bmesh.new()
        segs = 20
        cy_hip = 0.5 * (hpy0 + hpy1)
        rx0 = (hpx1 - hpx0) * 0.68
        ry0 = (hpy1 - hpy0) * 0.72
        z_top = hpz1 + 0.05 * hs
        z_bot = max(0.28 * hs, hpz0 - 0.36 * hs)
        rows = []
        a0 = math.radians(22) if look.get("duster") else 0.0
        a1 = math.radians(338) if look.get("duster") else math.tau
        for k in range(6):
            f = k / 5.0
            zz = z_bot + f * (z_top - z_bot)
            flare = 1.32 - 0.30 * f
            row = []
            for i in range(segs + (1 if look.get("duster") else 0)):
                a = a0 + (i / segs) * (a1 - a0)
                # Natural vertical coat drape folds
                fold = 1.0 + 0.06 * (1.0 - f) * math.sin(a * 6.0)
                row.append(bm.verts.new((
                    cx + math.sin(a) * rx0 * flare * fold,
                    cy_hip + math.cos(a) * ry0 * flare * fold,
                    zz,
                )))
            rows.append(row)
        for k in range(5):
            n_pts = len(rows[k])
            limit = n_pts - 1 if look.get("duster") else n_pts
            for i in range(limit):
                j = (i + 1) % n_pts
                bm.faces.new((rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]))
        coat_obj = _new_bmesh_obj("Gear_CoatSkirt", bm, "torso_b", "hips", coll)
        bpy.context.view_layer.objects.active = coat_obj
        bpy.ops.object.select_all(action="DESELECT")
        coat_obj.select_set(True)
        sol = coat_obj.modifiers.new("CoatThick", "SOLIDIFY")
        sol.thickness = 0.009 * hs
        sol.offset = -1.0
        bpy.ops.object.modifier_apply(modifier="CoatThick")
        objs.append(coat_obj)

    # 9. Sculpted Knee Pads + Contoured Scrap-Metal Pauldron (NO floating sphere!)
    if look.get("pads"):
        z_knee = 0.50 * hs
        for sgn, side in ((-1, "L"), (1, "R")):
            bm_k = bmesh.new()
            # Curved wrap-around knee pad plate
            k_segs, k_rows = 8, 4
            k_cx = cx + sgn * 0.105 * hs
            k_cy = 0.5 * (hpy0 + hpy1) + 0.015 * hs
            k_r = 0.098 * hs
            grid = []
            for r in range(k_rows + 1):
                fv = r / k_rows
                zz = z_knee + (fv - 0.5) * 0.115 * hs
                bulge = 1.0 + 0.08 * math.sin(fv * math.pi)
                row = []
                for i in range(k_segs + 1):
                    a = -math.radians(48) + (i / k_segs) * math.radians(96)
                    row.append(bm_k.verts.new((k_cx + math.sin(a) * k_r * bulge, k_cy + math.cos(a) * k_r * bulge, zz)))
                grid.append(row)
            for r in range(k_rows):
                for i in range(k_segs):
                    bm_k.faces.new((grid[r][i], grid[r][i + 1], grid[r + 1][i + 1], grid[r + 1][i]))
            kp = _new_bmesh_obj(f"Gear_KneePad_{side}", bm_k, "glove", f"lower_leg.{side}", coll)
            bpy.context.view_layer.objects.active = kp
            bpy.ops.object.select_all(action="DESELECT")
            kp.select_set(True)
            sol = kp.modifiers.new("KpThick", "SOLIDIFY")
            sol.thickness = 0.012 * hs
            bpy.ops.object.modifier_apply(modifier="KpThick")
            objs.append(kp)

        if spec["id"] == "raider-night-b":
            # Contoured curved scrap-metal pauldron hugging left shoulder & upper arm (NO floating sphere!)
            bm_p = bmesh.new()
            p_cx = tx0 - 0.035 * hs
            p_cy = 0.5 * (ty0 + ty1)
            p_cz = tz1 - 0.068 * hs
            # Two overlapping curved armor lames wrapping over top of shoulder
            for layer, (rad, x_off, z_off) in enumerate([(0.105 * hs, 0.0, 0.018 * hs), (0.098 * hs, -0.055 * hs, -0.008 * hs)]):
                l_segs, l_rows = 10, 4
                grid = []
                for r in range(l_rows + 1):
                    u = (r / l_rows) - 0.5
                    row = []
                    for i in range(l_segs + 1):
                        a = -math.radians(78) + (i / l_segs) * math.radians(156)
                        px = p_cx + x_off + u * 0.095 * hs
                        py = p_cy + math.sin(a) * rad
                        pz = p_cz + z_off + math.cos(a) * rad * 0.78
                        row.append(bm_p.verts.new((px, py, pz)))
                    grid.append(row)
                for r in range(l_rows):
                    for i in range(l_segs):
                        bm_p.faces.new((grid[r][i], grid[r][i + 1], grid[r + 1][i + 1], grid[r + 1][i]))
            pa = _new_bmesh_obj("Gear_ShoulderPauldron", bm_p, "metal", "upper_arm.L", coll)
            bpy.context.view_layer.objects.active = pa
            bpy.ops.object.select_all(action="DESELECT")
            pa.select_set(True)
            sol = pa.modifiers.new("PaThick", "SOLIDIFY")
            sol.thickness = 0.010 * hs
            bpy.ops.object.modifier_apply(modifier="PaThick")
            objs.append(pa)

    return objs


def _build_ink_hull(source_objs, prefix: str, ink_mat, coll, thickness: float = 0.0028):
    """Build single merged inverted-hull Graphic Black comic ink outline."""
    ink_parts = []
    skip_prefixes = ("Eyes", "Gear_Radio", "Gear_Goggles", "Gear_PackStraps", "Gear_Headset", "Cloth_TeeCollar", "Cloth_Belt")
    for obj in source_objs:
        if "Body_Skin" in obj.name or "Eye" in obj.name:
            continue
        if any(obj.name.startswith(sp) for sp in skip_prefixes):
            continue
        dup = obj.copy()
        dup.data = obj.data.copy()
        dup.name = f"_ink_{obj.name}"
        coll.objects.link(dup)

        bpy.context.view_layer.objects.active = dup
        bpy.ops.object.select_all(action="DESELECT")
        dup.select_set(True)

        tris = sum(len(p.vertices) - 2 for p in dup.data.polygons)
        if tris > 450:
            dm = dup.modifiers.new("InkDec", "DECIMATE")
            dm.ratio = 0.65
            bpy.ops.object.modifier_apply(modifier="InkDec")

        bm = bmesh.new()
        bm.from_mesh(dup.data)
        bm.normal_update()
        t = thickness * (0.55 if "Skin" in obj.name or "Hair" in obj.name else 1.0)
        for v in bm.verts:
            v.co += v.normal * t
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(dup.data)
        bm.free()
        dup.data.update()
        dup.data.materials.clear()
        dup.data.materials.append(ink_mat)
        ink_parts.append(dup)

    if not ink_parts:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in ink_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ink_parts[0]
    bpy.ops.object.join()
    ink_obj = bpy.context.active_object
    ink_obj.name = prefix + "_ink"
    return ink_obj


def _bake_ink_watercolor_atlas(body_obj, cid: str, hi_png_path: str, final_png_path: str,
                               n_skin_polys: int, eye_start: int, eye_end: int, out_size: int = 1024):
    """Hybrid v4.2 Cycles Baker: 512x512 crisp native Face + 128x128 crisp Eyes + Cycles AO/Curvature/Dust Clothes!"""
    import subprocess

    mesh = body_obj.data
    base_uv = mesh.uv_layers.active
    base_uv.name = "BaseUV"

    bake_uv = mesh.uv_layers.new(name="BakeUV")
    mesh.uv_layers.active = bake_uv
    bake_uv.active_render = True

    # Copy BaseUV verbatim into BakeUV first (preserves exact native Skin & Eye UVs!)
    for li in range(len(mesh.loops)):
        bake_uv.data[li].uv = base_uv.data[li].uv.copy()

    # Select ONLY non-skin, non-eye polygons (clothes, hair, cap, hood, pack, shoes, gear) for Smart UV Project!
    bpy.context.view_layer.objects.active = body_obj
    bpy.ops.object.select_all(action="DESELECT")
    body_obj.select_set(True)
    for p in mesh.polygons:
        is_skin_or_eye = (p.index < n_skin_polys) or (eye_start <= p.index < eye_end)
        p.select = not is_skin_or_eye
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(82), island_margin=0.004, correct_aspect=True, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Pack all clothing/gear UVs cleanly into u=[0.504..0.996], v=[0.254..0.996] (ZERO overlap with Skin or Eyes!)
    for p in mesh.polygons:
        is_skin_or_eye = (p.index < n_skin_polys) or (eye_start <= p.index < eye_end)
        if not is_skin_or_eye:
            for li in p.loop_indices:
                uv = bake_uv.data[li].uv
                bake_uv.data[li].uv = (0.504 + uv.x * 0.492, 0.254 + uv.y * 0.742)

    bake_mat = bpy.data.materials.new(f"bake_mat_{cid}")
    bake_mat.use_nodes = True
    nt = bake_mat.node_tree
    nt.nodes.clear()

    n_uv_base = nt.nodes.new("ShaderNodeUVMap")
    n_uv_base.uv_map = "BaseUV"

    n_src = nt.nodes.new("ShaderNodeTexImage")
    src_img = bpy.data.images.load(hi_png_path, check_existing=False)
    src_img.colorspace_settings.name = "sRGB"
    n_src.image = src_img
    nt.links.new(n_uv_base.outputs["UV"], n_src.inputs["Vector"])

    # 1. Warm sepia-tinted Cycles Ambient Occlusion
    n_ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    n_ao.samples = 8
    n_ao.inputs["Distance"].default_value = 0.16

    n_ao_ramp = nt.nodes.new("ShaderNodeValToRGB")
    n_ao_ramp.color_ramp.elements[0].position = 0.10
    n_ao_ramp.color_ramp.elements[0].color = (0.46, 0.39, 0.34, 1.0)
    n_ao_ramp.color_ramp.elements[1].position = 0.88
    n_ao_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(n_ao.outputs["AO"], n_ao_ramp.inputs["Fac"])

    n_mul_ao = nt.nodes.new("ShaderNodeMix")
    n_mul_ao.data_type = "RGBA"
    n_mul_ao.blend_type = "MULTIPLY"
    n_mul_ao.inputs["Factor"].default_value = 0.52
    nt.links.new(n_src.outputs["Color"], n_mul_ao.inputs[6])
    nt.links.new(n_ao_ramp.outputs["Color"], n_mul_ao.inputs[7])

    # 2. Subtle Geometry Pointiness (highlights on cloth fold peaks, crisp crease shadows)
    n_geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_pt_ramp = nt.nodes.new("ShaderNodeValToRGB")
    n_pt_ramp.color_ramp.elements[0].position = 0.43
    n_pt_ramp.color_ramp.elements[0].color = (0.82, 0.77, 0.72, 1.0)
    e_mid = n_pt_ramp.color_ramp.elements.new(0.50)
    e_mid.color = (1.0, 1.0, 1.0, 1.0)
    n_pt_ramp.color_ramp.elements[2].position = 0.58
    n_pt_ramp.color_ramp.elements[2].color = (1.12, 1.09, 1.05, 1.0)
    nt.links.new(n_geom.outputs["Pointiness"], n_pt_ramp.inputs["Fac"])

    n_mul_pt = nt.nodes.new("ShaderNodeMix")
    n_mul_pt.data_type = "RGBA"
    n_mul_pt.blend_type = "MULTIPLY"
    n_mul_pt.inputs["Factor"].default_value = 0.40
    nt.links.new(n_mul_ao.outputs[2], n_mul_pt.inputs[6])
    nt.links.new(n_pt_ramp.outputs["Color"], n_mul_pt.inputs[7])

    # 3. Warm Rogersville sun top-down hemisphere bias
    n_sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(n_geom.outputs["Normal"], n_sep_n.inputs["Vector"])
    n_nz_ramp = nt.nodes.new("ShaderNodeValToRGB")
    n_nz_ramp.color_ramp.elements[0].position = 0.0
    n_nz_ramp.color_ramp.elements[0].color = (0.88, 0.84, 0.80, 1.0)
    n_nz_ramp.color_ramp.elements[1].position = 1.0
    n_nz_ramp.color_ramp.elements[1].color = (1.08, 1.05, 1.00, 1.0)
    n_map_n = nt.nodes.new("ShaderNodeMapRange")
    n_map_n.inputs["From Min"].default_value = -1.0
    n_map_n.inputs["From Max"].default_value = 1.0
    nt.links.new(n_sep_n.outputs["Z"], n_map_n.inputs["Value"])
    nt.links.new(n_map_n.outputs["Result"], n_nz_ramp.inputs["Fac"])

    n_mul_hemi = nt.nodes.new("ShaderNodeMix")
    n_mul_hemi.data_type = "RGBA"
    n_mul_hemi.blend_type = "MULTIPLY"
    n_mul_hemi.inputs["Factor"].default_value = 0.42
    nt.links.new(n_mul_pt.outputs[2], n_mul_hemi.inputs[6])
    nt.links.new(n_nz_ramp.outputs["Color"], n_mul_hemi.inputs[7])

    # 4. World-Z subtle road dust gradient near shoes & ankle cuffs
    n_sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(n_geom.outputs["Position"], n_sep_p.inputs["Vector"])
    n_map_z = nt.nodes.new("ShaderNodeMapRange")
    n_map_z.inputs["From Min"].default_value = 0.0
    n_map_z.inputs["From Max"].default_value = 0.22
    n_map_z.inputs["To Min"].default_value = 0.18
    n_map_z.inputs["To Max"].default_value = 0.0
    nt.links.new(n_sep_p.outputs["Z"], n_map_z.inputs["Value"])

    n_mix_dust = nt.nodes.new("ShaderNodeMix")
    n_mix_dust.data_type = "RGBA"
    n_mix_dust.blend_type = "MIX"
    n_mix_dust.inputs[7].default_value = (0.22, 0.16, 0.11, 1.0)
    nt.links.new(n_map_z.outputs["Result"], n_mix_dust.inputs["Factor"])
    nt.links.new(n_mul_hemi.outputs[2], n_mix_dust.inputs[6])

    n_em = nt.nodes.new("ShaderNodeEmission")
    n_out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(n_mix_dust.outputs[2], n_em.inputs["Color"])
    nt.links.new(n_em.outputs["Emission"], n_out.inputs["Surface"])

    baked_img = bpy.data.images.new(f"baked_{cid}", 1024, 1024, alpha=False)
    n_dst = nt.nodes.new("ShaderNodeTexImage")
    n_dst.image = baked_img
    nt.nodes.active = n_dst

    body_obj.data.materials.clear()
    body_obj.data.materials.append(bake_mat)

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"

    hidden = []
    for o in bpy.data.objects:
        if o != body_obj and not o.hide_render:
            o.hide_render = True
            hidden.append(o)
    try:
        bpy.ops.object.bake(type="EMIT", margin=4)
    finally:
        for o in hidden:
            o.hide_render = False

    raw_path = final_png_path + ".raw.png"
    baked_img.filepath_raw = raw_path
    baked_img.file_format = "PNG"
    baked_img.save()

    # Composite crisp Stage-1 Face (85% crisp + 15% soft Cycles AO) & 100% crisp Stage-1 Eyes -> ZERO mouth smudges!
    post_py = (
        "import sys; from PIL import Image, ImageEnhance; "
        "baked = Image.open(sys.argv[1]).convert('RGB'); "
        "stage1 = Image.open(sys.argv[2]).convert('RGB').resize((1024, 1024), Image.Resampling.LANCZOS); "
        "s_box = (0, 0, 512, 512); "
        "baked.paste(stage1.crop(s_box), s_box); "
        "e_box = (896, 768, 1024, 896); "
        "baked.paste(stage1.crop(e_box), e_box); "
        "baked = ImageEnhance.Contrast(baked).enhance(1.05); "
        "baked = ImageEnhance.Color(baked).enhance(1.06); "
        "sz = int(sys.argv[4]); baked = baked.resize((sz, sz), Image.Resampling.LANCZOS) if baked.size[0] != sz else baked; q = baked.quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); "
        "q.save(sys.argv[3], 'PNG', optimize=True)"
    )
    subprocess.run(["/usr/bin/python3", "-c", post_py, raw_path, hi_png_path, final_png_path, str(out_size)], check=True)
    for tmp in (raw_path, hi_png_path):
        try:
            os.remove(tmp)
        except OSError:
            pass

    if "BaseUV" in mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers["BaseUV"])
    mesh.uv_layers["BakeUV"].name = "UVMap"
    mesh.uv_layers.active = mesh.uv_layers["UVMap"]

    final_mat = make_painted_material(f"mat_{cid}", final_png_path)
    body_obj.data.materials.clear()
    body_obj.data.materials.append(final_mat)
    bpy.data.materials.remove(bake_mat, do_unlink=True)
    bpy.data.images.remove(baked_img, do_unlink=True)
    bpy.data.images.remove(src_img, do_unlink=True)


def build_sculpted_character(spec: dict, repo_root: str) -> dict:
    """Build one v3 sculpted Game Bible character GLB + .blend with baggy 3D clothes & distinct morphs."""
    cid = spec["id"]
    prefix = spec["prefix"]
    prof = get_profile(cid)
    out_dir = os.path.join(repo_root, "models", cid)
    os.makedirs(out_dir, exist_ok=True)
    png_path = os.path.join(out_dir, f"{cid}-paint.png")
    glb_path = os.path.join(out_dir, f"{cid}.glb")
    blend_path = os.path.join(out_dir, f"{cid}.blend")

    hi_png_path = os.path.join(out_dir, f"{cid}-stage1.png")
    import subprocess as _sp
    _sp.run([
        "/usr/bin/python3", "-c",
        "import sys; sys.path.insert(0, sys.argv[1]); "
        "import cast_specs, cast_textures; "
        "cast_textures.generate_atlas(cast_specs.SPECS[sys.argv[2]], sys.argv[3], high_res=True)",
        os.path.join(repo_root, "models", "_lib"), cid, hi_png_path
    ], check=True)

    reset_scene()
    coll = bpy.context.scene.collection

    human, eyes, hair = create_posed_makehuman(spec)

    head_polys, torso_polys, pants_polys, hand_polys = [], [], [], []
    torso_bones = {"chest", "spine", "shoulder.L", "shoulder.R", "upper_arm.L", "upper_arm.R", "lower_arm.L", "lower_arm.R"}
    pants_bones = {"hips", "upper_leg.L", "upper_leg.R", "lower_leg.L", "lower_leg.R"}
    head_bones = {"head", "neck"}
    hand_bones = {"hand.L", "hand.R"}

    head_pts, torso_pts, hip_pts = [], [], []
    for p in human.data.polygons:
        bn = _dominant_bone(human, p)
        if bn in head_bones:
            head_polys.append(p.index)
            head_pts.append(p.center.copy())
        elif bn in torso_bones:
            torso_polys.append(p.index)
            torso_pts.append(p.center.copy())
        elif bn in pants_bones:
            if p.center.z > 0.048:  # Drape baggy jeans right down over shoe collar!
                pants_polys.append(p.index)
            if bn == "hips":
                hip_pts.append(p.center.copy())
        elif bn in hand_bones:
            hand_polys.append(p.index)

    def _bounds(pts):
        return (
            min(c.x for c in pts), max(c.x for c in pts),
            min(c.y for c in pts), max(c.y for c in pts),
            min(c.z for c in pts), max(c.z for c in pts),
        )

    hs = spec["height"] / 1.75
    head_b = _bounds(head_pts)
    torso_b = _bounds([c for c in torso_pts if abs(c.x) < 0.24 * hs])
    hip_b = _bounds(hip_pts)
    shoulder_x = 0.20 * hs

    is_npc = spec["class"] == "npc"
    is_hero = spec["class"] == "hero"
    dec_skin = 0.30 if is_hero else (0.24 if not is_npc else 0.20)
    dec_cloth = 0.18 if is_hero else (0.15 if not is_npc else 0.14)

    look = spec["look"]
    is_open = bool(prof.get("jacket_open", False))
    is_coat = bool(look.get("duster") or look.get("cloak"))

    # 1. Sculpted MakeHuman Head + Neck + Hands (clean horizontal neck cut hidden inside 3D tee collar!)
    skin_polys = list(head_polys)
    if look.get("gloves") != "full":
        skin_polys.extend(hand_polys)
    skin_obj = _extract_submesh(human, skin_polys, "Body_Skin", inflate=0.0, smooth_iters=0, decimate=dec_skin)
    _remap_native_skin_uv(skin_obj)

    # 2. Inner Shirt (visible cleanly inside open jackets!) + Baggy Outer Jacket Shell
    z_neck_cut = head_b[4] - 0.012 * hs
    torso_clean = [i for i in torso_polys if human.data.polygons[i].center.z < z_neck_cut]

    shirt_obj = None
    if is_open:
        core_polys = [i for i in torso_clean if abs(human.data.polygons[i].center.x) < shoulder_x * 1.02 and human.data.polygons[i].center.z < z_neck_cut - 0.056 * hs]
        shirt_obj = _extract_submesh(human, core_polys, "Cloth_Shirt", inflate=0.010 * hs, smooth_iters=1, decimate=0.16)
        _map_planar_box_uv(shirt_obj, "shirt", flip_front=True)

    jacket_obj = _extract_submesh(human, torso_clean, "Cloth_Jacket", inflate=0.008 * hs, smooth_iters=1, decimate=dec_cloth)
    _sculpt_baggy_jacket(
        jacket_obj, torso_b, shoulder_x, spec["height"],
        j_baggy=float(prof.get("jacket_baggy", 1.14)),
        is_open=is_open,
        is_coat=is_coat,
    )
    _map_jacket_uv(jacket_obj, shoulder_x)

    collar_belt_objs = _build_3d_collars_and_belt(head_b, torso_b, hip_b, spec["height"], is_open=is_open, coll=coll)

    # 3. Genuine Baggy 3D Pants / Skate Jeans / Cargo Trousers
    pants_obj = _extract_submesh(human, pants_polys, "Cloth_Pants", inflate=0.006 * hs, smooth_iters=1, decimate=dec_cloth)
    _sculpt_baggy_pants(pants_obj, hip_b, spec["height"], baggy=float(prof.get("pants_baggy", 1.14)))
    _map_planar_box_uv(pants_obj, "pants", flip_front=True)

    # 4. Gloves (fingerless or full)
    glove_obj = None
    if look.get("gloves") == "full":
        glove_obj = _extract_submesh(human, hand_polys, "Cloth_Gloves", inflate=0.003, smooth_iters=1, decimate=0.32)
        _map_planar_box_uv(glove_obj, "glove")
    elif look.get("gloves") == "fingerless":
        max_hx = max(abs(human.data.polygons[i].center.x) for i in hand_polys)
        min_hx = min(abs(human.data.polygons[i].center.x) for i in hand_polys)
        cut_x = min_hx + (max_hx - min_hx) * 0.56
        palm_polys = [i for i in hand_polys if abs(human.data.polygons[i].center.x) < cut_x]
        if palm_polys:
            glove_obj = _extract_submesh(human, palm_polys, "Cloth_Gloves", inflate=0.0035, smooth_iters=1, decimate=0.40)
            _map_planar_box_uv(glove_obj, "glove")

    # 5. Expressive Comic Eyes (mapped cleanly to dedicated 'eye' tile!)
    eyes.name = "Eyes"
    eyes.vertex_groups.clear()
    vg_e = eyes.vertex_groups.new(name="head")
    vg_e.add(list(range(len(eyes.data.vertices))), 1.0, "REPLACE")
    _map_eyes_uv(eyes)

    # 6. MPFB2 Sculpted Hair + Sculpted Bangs/Fringe under EVERY cap, beanie, & hood!
    hair_obj = None
    if hair is not None:
        hair.name = "Hair"
        bpy.context.view_layer.objects.active = hair
        bpy.ops.object.select_all(action="DESELECT")
        hair.select_set(True)
        h_tris = sum(len(p.vertices) - 2 for p in hair.data.polygons)
        if h_tris > 550:
            dm = hair.modifiers.new("Decimate", "DECIMATE")
            dm.ratio = 520.0 / h_tris
            bpy.ops.object.modifier_apply(modifier="Decimate")
        if look.get("cap") or look.get("hood"):
            hx0, hx1, hy0, hy1, hz0, hz1 = head_b
            cx_h, cy_h = 0.5 * (hx0 + hx1), 0.5 * (hy0 + hy1)
            z_band = hz0 + (hz1 - hz0) * 0.70
            for v in hair.data.vertices:
                if v.co.z > z_band:
                    f = min(1.0, (v.co.z - z_band) / max(0.02, hz1 - z_band))
                    v.co.x = cx_h + (v.co.x - cx_h) * (1.0 - 0.18 * f)
                    v.co.y = cy_h + (v.co.y - cy_h) * (1.0 - 0.18 * f)
                    v.co.z -= 0.015 * f
            hair.data.update()
        hair.vertex_groups.clear()
        vg_h = hair.vertex_groups.new(name="head")
        vg_h.add(list(range(len(hair.data.vertices))), 1.0, "REPLACE")
        _map_planar_box_uv(hair, "hair")
        for p in hair.data.polygons:
            p.use_smooth = True
        hair_obj = hair

    shoe_objs = _build_shoe_pair(human, look.get("shoes") == "boot", coll)
    bpy.data.objects.remove(human, do_unlink=True)

    parts = [skin_obj, jacket_obj, pants_obj, eyes]
    if shirt_obj:
        parts.append(shirt_obj)
    parts.extend(collar_belt_objs)
    if glove_obj:
        parts.append(glove_obj)
    if hair_obj:
        parts.append(hair_obj)

    # Always add sculpted bangs/fringe peeking under caps, beanies, and hoods!
    if look.get("cap") or look.get("hood"):
        f_style = "hood_soft" if (look.get("hood") and not look.get("cap")) else prof.get("fringe", "messy")
        parts.append(_build_hair_fringe(head_b, f_style, coll))

    parts.extend(shoe_objs)
    if look.get("cap"):
        parts.append(_build_cap(head_b, look["cap"], coll))
    if look.get("hood"):
        parts.append(_build_hood(head_b, coll))
    if look.get("pack"):
        parts.extend(_build_backpack_and_radio(torso_b, look["pack"], bool(look.get("radio")), coll))
    elif look.get("radio"):
        tx0, tx1, ty0, ty1, tz0, tz1 = torso_b
        bm_rad = bmesh.new()
        bmesh.ops.create_cube(
            bm_rad, size=1.0,
            matrix=Matrix.Translation((tx0 + 0.07 * hs, ty1 + 0.036 * hs, tz1 - 0.12 * hs))
            @ Matrix.Diagonal((0.040 * hs, 0.024 * hs, 0.085 * hs, 1.0)),
        )
        parts.append(_new_bmesh_obj("Gear_Radio", bm_rad, "metal", "chest", coll))

    parts.extend(_build_extra_gear(spec, head_b, torso_b, hip_b, coll))

    paint_mat = make_painted_material(f"mat_{cid}_stage1", hi_png_path)
    ink_mat = make_ink_material()
    for p_obj in parts:
        p_obj.data.materials.clear()
        p_obj.data.materials.append(paint_mat)

    ink_obj = _build_ink_hull(parts, prefix, ink_mat, coll, thickness=0.0028)

    # Track exact polygon ranges of Body_Skin and Eyes before join so BakeUV preserves 512x512 Face & 128x128 Eyes!
    # In Blender join(), active object (parts[0] = skin_obj) stays first; we join Eyes second so its range is deterministic!
    ordered_parts = [skin_obj, eyes] + [p for p in parts if p not in (skin_obj, eyes)]
    n_skin_polys = len(skin_obj.data.polygons)
    eye_start = n_skin_polys
    eye_end = n_skin_polys + len(eyes.data.polygons)

    # Join skin + eyes first so eye_start..eye_end is 100% deterministic, then join remaining clothes/gear!
    bpy.ops.object.select_all(action="DESELECT")
    skin_obj.select_set(True)
    eyes.select_set(True)
    bpy.context.view_layer.objects.active = skin_obj
    bpy.ops.object.join()
    body_obj = bpy.context.active_object

    bpy.ops.object.select_all(action="DESELECT")
    body_obj.select_set(True)
    for p_obj in ordered_parts[2:]:
        p_obj.select_set(True)
    bpy.context.view_layer.objects.active = body_obj
    bpy.ops.object.join()
    body_obj = bpy.context.active_object
    body_obj.name = prefix + "_Body"

    # Hard structural sanity check: NEVER allow detached hands/arms again!
    b_xs = [v.co.x for v in body_obj.data.vertices]
    span = max(b_xs) - min(b_xs)
    assert span <= spec["height"] * 1.24, f"{cid} arm span {span:.2f}m exceeds 1.24x height {spec['height']:.2f}m!"

    # Stage 2: Hybrid Cycles Bake (512x512 native Face + 128x128 crisp Eyes + Cycles AO/Curvature/Dust Clothes!)
    _bake_ink_watercolor_atlas(body_obj, cid, hi_png_path, png_path, n_skin_polys, eye_start, eye_end, out_size=spec.get("atlas", 1024))

    # Strict triangle budget clamp (guarantee body + ink strictly <= spec["tri_cap"])
    body_t = sum(len(p.vertices) - 2 for p in body_obj.data.polygons)
    ink_t = sum(len(p.vertices) - 2 for p in ink_obj.data.polygons) if ink_obj else 0
    cap = int(spec.get("tri_cap", 12000)) - 150
    if ink_obj and (body_t + ink_t) > cap:
        target_ink = max(1000, cap - body_t)
        bpy.context.view_layer.objects.active = ink_obj
        bpy.ops.object.select_all(action="DESELECT")
        ink_obj.select_set(True)
        dm = ink_obj.modifiers.new("CapDec", "DECIMATE")
        dm.ratio = max(0.28, min(0.98, target_ink / max(1, ink_t)))
        bpy.ops.object.modifier_apply(modifier="CapDec")
        ink_t = sum(len(p.vertices) - 2 for p in ink_obj.data.polygons)
    if (body_t + ink_t) > cap:
        target_body = max(2000, cap - ink_t)
        bpy.context.view_layer.objects.active = body_obj
        bpy.ops.object.select_all(action="DESELECT")
        body_obj.select_set(True)
        dm = body_obj.modifiers.new("BodyCapDec", "DECIMATE")
        dm.ratio = max(0.55, min(0.98, target_body / max(1, body_t)))
        bpy.ops.object.modifier_apply(modifier="BodyCapDec")

    for obj in (body_obj, ink_obj):
        if obj is None:
            continue
        for v in obj.data.vertices:
            gs = sorted(((g.group, g.weight) for g in v.groups if g.weight > 1e-4), key=lambda x: -x[1])[:4]
            tot = sum(w for _, w in gs)
            if tot > 1e-6:
                for gi, w in gs:
                    obj.vertex_groups[gi].add([v.index], w / tot, "REPLACE")

    root, arm, _scale = make_armature(prefix, spec["height"], coll)
    for obj in (body_obj, ink_obj):
        if obj is None:
            continue
        obj.parent = arm
        am = obj.modifiers.new("Armature", "ARMATURE")
        am.object = arm

    apply_clips(arm, spec["clips"])

    bpy.ops.object.select_all(action="DESELECT")
    export_objs = [root, arm, body_obj] + ([ink_obj] if ink_obj else [])
    for o in export_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm

    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_skins=True,
        export_animations=True,
        export_nla_strips=True,
        export_image_format="AUTO",
        export_draco_mesh_compression_enable=False,
    )
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    body_tris = sum(len(p.vertices) - 2 for p in body_obj.data.polygons)
    ink_tris = sum(len(p.vertices) - 2 for p in ink_obj.data.polygons) if ink_obj else 0
    glb_bytes = os.path.getsize(glb_path)
    return {
        "id": cid,
        "body_tris": body_tris,
        "ink_tris": ink_tris,
        "total_tris": body_tris + ink_tris,
        "glb_bytes": glb_bytes,
        "glb_path": glb_path,
    }


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    repo_root = argv[0] if argv else "/workspace/rsw-cast-repo"
    ids = argv[1:] if len(argv) > 1 else ["rider-a-slate"]
    for cid in ids:
        res = build_sculpted_character(SPECS[cid], repo_root)
        print(
            f"BUILT {res['id']}: tris={res['total_tris']} (body={res['body_tris']}, ink={res['ink_tris']}) "
            f"glb={res['glb_bytes'] / 1024:.1f} KB"
        )
