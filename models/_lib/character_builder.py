"""Shared Blender builder for the Rogersville 19-bone character cast.

Run inside Blender:
    blender --background --python tools/build_character_cast.py -- rider-a-slate
"""
from __future__ import annotations

import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

LIB = os.path.dirname(os.path.abspath(__file__))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

from png_paint import TILES, paint_atlas, tile_uv  # noqa: E402

FPS = 30
INK_HEX = (0x2A / 255.0, 0x1C / 255.0, 0x14 / 255.0)
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.00, 1.00, 1.00, 1.0)
STEP_MID = (0.80, 0.75, 0.68, 1.0)
STEP_DARK = (0.56, 0.46, 0.38, 1.0)

BONE_NAMES = [
    "hips", "spine", "chest", "neck", "head",
    "shoulder.L", "upper_arm.L", "lower_arm.L", "hand.L",
    "shoulder.R", "upper_arm.R", "lower_arm.R", "hand.R",
    "upper_leg.L", "lower_leg.L", "foot.L",
    "upper_leg.R", "lower_leg.R", "foot.R",
]


def hex_to_linear(h):
    h = h.lstrip("#")

    def s2l(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return tuple(s2l(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def reset_scene():
    try:
        if bpy.context.object is not None and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
    except Exception:
        pass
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
    scn.render.fps = FPS
    scn.unit_settings.system = "METRIC"
    scn.unit_settings.scale_length = 1.0
    return scn


def principled(mat):
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def make_painted_material(name, img):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = False
    nt = m.node_tree
    b = principled(m)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.10
    elif "Specular" in b.inputs:
        b.inputs["Specular"].default_value = 0.10
    for k, v in (("Coat Weight", 0.0), ("Sheen Weight", 0.0), ("Subsurface Weight", 0.0),
                 ("Transmission Weight", 0.0), ("Emission Strength", 0.0), ("Alpha", 1.0)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    nt.links.new(tex.outputs["Color"], mix.inputs[6])
    nt.links.new(vc.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def make_ink_material():
    m = bpy.data.materials.new("ink")
    m.use_nodes = True
    m.use_backface_culling = True
    b = principled(m)
    r, g, bl = hex_to_linear("2A1C14")
    b.inputs["Base Color"].default_value = (r, g, bl, 1.0)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.0
    return m


def bone_layout(height):
    s = height / 1.75
    # Child: slightly larger head relative to body.
    hs = s * (1.08 if height < 1.5 else 1.0)
    def z(v):
        return v * s
    bones = [
        ("hips", (0, 0, z(0.92)), (0, 0, z(1.04)), None, "v"),
        ("spine", (0, 0, z(1.04)), (0, 0, z(1.20)), "hips", "v"),
        ("chest", (0, 0, z(1.20)), (0, 0, z(1.40)), "spine", "v"),
        ("neck", (0, 0, z(1.42)), (0, 0, z(1.52) * (hs / s)), "chest", "v"),
        ("head", (0, 0, z(1.52) * (hs / s)), (0, 0, height), "neck", "v"),
        ("shoulder.L", (-0.05 * s, 0, z(1.40)), (-0.21 * s, 0, z(1.38)), "chest", "a"),
        ("upper_arm.L", (-0.21 * s, 0, z(1.38)), (-0.52 * s, 0, z(1.38)), "shoulder.L", "a"),
        ("lower_arm.L", (-0.52 * s, 0, z(1.38)), (-0.76 * s, 0, z(1.38)), "upper_arm.L", "a"),
        ("hand.L", (-0.76 * s, 0, z(1.38)), (-0.875 * s, 0, z(1.38)), "lower_arm.L", "a"),
        ("shoulder.R", (0.05 * s, 0, z(1.40)), (0.21 * s, 0, z(1.38)), "chest", "a"),
        ("upper_arm.R", (0.21 * s, 0, z(1.38)), (0.52 * s, 0, z(1.38)), "shoulder.R", "a"),
        ("lower_arm.R", (0.52 * s, 0, z(1.38)), (0.76 * s, 0, z(1.38)), "upper_arm.R", "a"),
        ("hand.R", (0.76 * s, 0, z(1.38)), (0.875 * s, 0, z(1.38)), "lower_arm.R", "a"),
        ("upper_leg.L", (-0.095 * s, 0, z(0.94)), (-0.095 * s, 0, z(0.52)), "hips", "l"),
        ("lower_leg.L", (-0.095 * s, 0, z(0.52)), (-0.095 * s, 0, z(0.14)), "upper_leg.L", "l"),
        ("foot.L", (-0.095 * s, 0, z(0.14)), (-0.095 * s, 0.17 * s, z(0.03)), "lower_leg.L", "f"),
        ("upper_leg.R", (0.095 * s, 0, z(0.94)), (0.095 * s, 0, z(0.52)), "hips", "l"),
        ("lower_leg.R", (0.095 * s, 0, z(0.52)), (0.095 * s, 0, z(0.14)), "upper_leg.R", "l"),
        ("foot.R", (0.095 * s, 0, z(0.14)), (0.095 * s, 0.17 * s, z(0.03)), "lower_leg.R", "f"),
    ]
    return bones, s


def make_armature(prefix, height, coll):
    bones, scale = bone_layout(height)
    connected = {"spine", "chest", "head", "upper_arm.L", "lower_arm.L", "hand.L",
                 "upper_arm.R", "lower_arm.R", "hand.R", "lower_leg.L", "foot.L",
                 "lower_leg.R", "foot.R"}
    root = bpy.data.objects.new(prefix + "_Root", None)
    coll.objects.link(root)
    arm_data = bpy.data.armatures.new(prefix + "_Armature")
    arm = bpy.data.objects.new(prefix + "_Armature", arm_data)
    coll.objects.link(arm)
    arm.parent = root
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    made = {}
    for name, head, tail, parent, kind in bones:
        eb = arm_data.edit_bones.new(name)
        eb.head = head
        eb.tail = tail
        if parent:
            eb.parent = made[parent]
        if kind == "v":
            eb.align_roll(Vector((0, -1, 0)))
        else:
            eb.align_roll(Vector((0, 0, 1)))
        if name in connected:
            eb.use_connect = True
        made[name] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    assert len(arm_data.bones) == 19
    return root, arm, scale


def _uv_face(bm, face, tile):
    uv_lay = bm.loops.layers.uv.verify()
    # planar project onto the two largest axes
    n = face.normal
    ax = max(range(3), key=lambda i: abs(n[i]))
    us = [i for i in range(3) if i != ax]
    coords = [loop.vert.co for loop in face.loops]
    minu = min(c[us[0]] for c in coords)
    maxu = max(c[us[0]] for c in coords)
    minv = min(c[us[1]] for c in coords)
    maxv = max(c[us[1]] for c in coords)
    du = max(maxu - minu, 1e-6)
    dv = max(maxv - minv, 1e-6)
    for loop in face.loops:
        u = (loop.vert.co[us[0]] - minu) / du
        v = (loop.vert.co[us[1]] - minv) / dv
        uu, vv = tile_uv(tile, u, v)
        loop[uv_lay].uv = (uu, vv)


def _paint_col(mesh):
    attr = mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    mesh.calc_loop_triangles()
    # per-face step from face normal
    for poly in mesh.polygons:
        d = poly.normal.dot(LIGHT)
        if d >= 0.20:
            col = STEP_LIGHT
        elif d >= -0.25:
            col = STEP_MID
        else:
            col = STEP_DARK
        for li in poly.loop_indices:
            attr.data[li].color = col


def make_mesh_obj(name, bm, tile, bone, arm, mat, coll, hull=True):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    mesh.materials.append(mat)
    # UVs
    bm2 = bmesh.new()
    bm2.from_mesh(mesh)
    for f in bm2.faces:
        _uv_face(bm2, f, tile)
    bm2.to_mesh(mesh)
    bm2.free()
    _paint_col(mesh)
    vg = obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(mesh.vertices))), 1.0, "REPLACE")
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    obj.parent = arm
    obj["audit_role"] = "body"
    obj["hull"] = 1 if hull else 0
    return obj


def bm_box(cx, cy, cz, sx, sy, sz):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = cx + v.co.x * sx
        v.co.y = cy + v.co.y * sy
        v.co.z = cz + v.co.z * sz
    return bm


def bm_cyl(cx, cy, cz, rx, ry, hz, segs=8, axis="Z"):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=1.0, radius2=1.0, depth=1.0,
    )
    for v in bm.verts:
        x, y, z = v.co.x * rx, v.co.y * ry, v.co.z * hz
        if axis == "X":
            v.co = Vector((cx + z, cy + x, cz + y))
        elif axis == "Y":
            v.co = Vector((cx + x, cy + z, cz + y))
        else:
            v.co = Vector((cx + x, cy + y, cz + z))
    return bm


def bm_sphere(cx, cy, cz, rx, ry, rz, u=8, v=6):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    for vt in bm.verts:
        vt.co.x = cx + vt.co.x * rx
        vt.co.y = cy + vt.co.y * ry
        vt.co.z = cz + vt.co.z * rz
    return bm


def add_part(parts, name, bm, tile, bone, arm, mat, coll, hull=True):
    obj = make_mesh_obj(name, bm, tile, bone, arm, mat, coll, hull=hull)
    parts.append(obj)
    return obj


def build_body(spec, arm, mat, coll, scale):
    look = spec["look"]
    s = scale
    h = spec["height"]
    child = look.get("age") == "child"
    female = look.get("sex") == "f"
    parts = []
    hip_z = 0.92 * s
    chest_z = 1.28 * s
    head_z = (1.62 * s) if not child else (h - 0.16)
    shoulder_z = 1.38 * s
    arm_x = 0.52 * s

    # Head + hair
    hr = 0.105 * s * (1.12 if child else 1.0)
    add_part(parts, "Head", bm_sphere(0, 0.01 * s, head_z, hr, hr * 0.95, hr * 1.05, 8, 6),
             "face", "head", arm, mat, coll)
    hair = look.get("hair") or "short"
    if hair != "none":
        hz = head_z + hr * 0.35
        add_part(parts, "Hair", bm_sphere(0, -0.01 * s, hz, hr * 1.05, hr * 1.0, hr * 0.7, 8, 5),
                 "hair", "head", arm, mat, coll)
        if hair in ("pony", "bun", "tied"):
            add_part(parts, "HairTail", bm_sphere(0, -hr * 0.9, head_z - 0.02, hr * 0.35, hr * 0.45, hr * 0.4, 6, 4),
                     "hair", "head", arm, mat, coll)

    add_part(parts, "Neck", bm_cyl(0, 0, 1.48 * s, 0.050 * s, 0.050 * s, 0.12 * s, 8),
             "skin", "neck", arm, mat, coll)

    # Torso layers
    tw = 0.17 * s * (0.92 if female else 1.0)
    td = 0.10 * s
    jacket = look.get("jacket")
    shirt_tile = "shirt"
    add_part(parts, "Torso_Shirt", bm_box(0, 0.0, chest_z - 0.02 * s, tw * 1.85, td * 1.7, 0.50 * s),
             shirt_tile, "chest", arm, mat, coll)

    if jacket and jacket not in ("tank",):
        jw = tw * 2.15
        jd = td * 2.25
        jh = 0.46 * s
        chest_j = chest_z
        if look.get("duster") or jacket == "duster":
            jh = 0.82 * s
            chest_j = chest_z - 0.18 * s
        elif look.get("cloak") or jacket == "cloak":
            jw *= 1.25
            jd *= 1.35
            jh = 0.74 * s
            chest_j = chest_z - 0.12 * s
        if jacket == "open":
            # Open courier jacket: two side panels leave the cream tee visible.
            add_part(parts, "Jacket_Body",
                     bm_box(0, -0.02 * s, chest_j, jw, jd * 0.72, jh),
                     "jacket", "chest", arm, mat, coll)
            add_part(parts, "Jacket_Panel_L",
                     bm_box(-0.11 * s, 0.10 * s, chest_j, 0.12 * s, 0.06 * s, jh * 0.92),
                     "jacket", "chest", arm, mat, coll)
            add_part(parts, "Jacket_Panel_R",
                     bm_box(0.11 * s, 0.10 * s, chest_j, 0.12 * s, 0.06 * s, jh * 0.92),
                     "jacket", "chest", arm, mat, coll)
            add_part(parts, "Jacket_Rust_Panel_L",
                     bm_box(-0.11 * s, 0.135 * s, chest_z - 0.02 * s, 0.08 * s, 0.03 * s, 0.16 * s),
                     "accent", "chest", arm, mat, coll)
            add_part(parts, "Jacket_Rust_Panel_R",
                     bm_box(0.11 * s, 0.135 * s, chest_z - 0.02 * s, 0.08 * s, 0.03 * s, 0.16 * s),
                     "accent", "chest", arm, mat, coll)
            add_part(parts, "Jacket_Shoulder_L",
                     bm_box(-0.14 * s, 0.02 * s, chest_z + 0.16 * s, 0.12 * s, 0.16 * s, 0.06 * s),
                     "accent", "chest", arm, mat, coll)
            add_part(parts, "Jacket_Shoulder_R",
                     bm_box(0.14 * s, 0.02 * s, chest_z + 0.16 * s, 0.12 * s, 0.16 * s, 0.06 * s),
                     "accent", "chest", arm, mat, coll)
        else:
            add_part(parts, "Jacket_Body", bm_box(0, 0.01 * s, chest_j, jw, jd, jh),
                     "jacket", "chest", arm, mat, coll)
        if look.get("brand"):
            add_part(parts, "Brand_Back",
                     bm_box(0, -0.13 * s, chest_z - 0.02 * s, 0.14 * s, 0.025 * s, 0.14 * s),
                     "brand", "chest", arm, mat, coll)

    if look.get("apron"):
        add_part(parts, "Apron", bm_box(0, 0.12 * s, 1.10 * s, 0.28 * s, 0.04 * s, 0.42 * s),
                 "extra", "spine", arm, mat, coll)
    if look.get("hivis"):
        add_part(parts, "HiVis", bm_box(0, 0.02 * s, chest_z, tw * 2.2, td * 2.3, 0.28 * s),
                 "accent", "chest", arm, mat, coll)
        add_part(parts, "TollSeal", bm_box(0.08 * s, 0.13 * s, chest_z + 0.04 * s, 0.07 * s, 0.02 * s, 0.07 * s),
                 "seal", "chest", arm, mat, coll)
    if look.get("scarf"):
        add_part(parts, "Scarf", bm_cyl(0, 0.02 * s, 1.46 * s, 0.09 * s, 0.08 * s, 0.08 * s, 8),
                 "accent", "neck", arm, mat, coll)
        add_part(parts, "ScarfTail", bm_box(0.04 * s, 0.10 * s, 1.32 * s, 0.06 * s, 0.03 * s, 0.18 * s),
                 "accent", "chest", arm, mat, coll)
    if look.get("cloak"):
        add_part(parts, "Cloak", bm_box(0, -0.04 * s, 1.15 * s, 0.46 * s, 0.28 * s, 0.72 * s),
                 "jacket", "chest", arm, mat, coll)

    # Hood / cap / mask / goggles
    if look.get("hood"):
        add_part(parts, "Hood", bm_sphere(0, -0.02 * s, head_z + 0.02 * s, hr * 1.25, hr * 1.3, hr * 1.2, 8, 5),
                 "cap", "head", arm, mat, coll)
    cap = look.get("cap")
    if cap:
        add_part(parts, "Cap_Crown", bm_sphere(0, 0.0, head_z + hr * 0.55, hr * 1.05, hr * 1.05, hr * 0.55, 8, 4),
                 "cap", "head", arm, mat, coll)
        if cap in ("trucker", "ball", "visor"):
            add_part(parts, "Cap_Brim", bm_box(0, 0.12 * s, head_z + hr * 0.25, 0.16 * s, 0.10 * s, 0.02 * s),
                     "cap", "head", arm, mat, coll)
        if cap == "trucker":
            add_part(parts, "Cap_Patch", bm_box(0, 0.09 * s, head_z + hr * 0.55, 0.06 * s, 0.02 * s, 0.04 * s),
                     "extra", "head", arm, mat, coll)
    if look.get("mask"):
        add_part(parts, "Mask", bm_box(0, 0.08 * s, head_z - 0.02 * s, 0.14 * s, 0.04 * s, 0.08 * s),
                 "glove", "head", arm, mat, coll)
    if look.get("goggles"):
        add_part(parts, "Goggles", bm_box(0, 0.09 * s, head_z + 0.03 * s, 0.16 * s, 0.04 * s, 0.04 * s),
                 "metal", "head", arm, mat, coll, hull=False)
    if look.get("headset"):
        add_part(parts, "Headset", bm_cyl(0, 0, head_z + hr * 0.7, hr * 1.15, hr * 1.15, 0.02 * s, 8),
                 "metal", "head", arm, mat, coll, hull=False)
        add_part(parts, "Headset_L", bm_box(-hr * 1.05, 0, head_z, 0.03 * s, 0.05 * s, 0.06 * s),
                 "metal", "head", arm, mat, coll, hull=False)
        add_part(parts, "Headset_R", bm_box(hr * 1.05, 0, head_z, 0.03 * s, 0.05 * s, 0.06 * s),
                 "metal", "head", arm, mat, coll, hull=False)

    # Arms in T-pose
    sleeve = "jacket" if jacket and jacket != "tank" else "shirt"
    for side, sx in (("L", -1), ("R", 1)):
        add_part(parts, f"Sleeve_Upper_{side}",
                 bm_cyl(sx * 0.34 * s, 0, shoulder_z, 0.058 * s, 0.058 * s, 0.34 * s, 8, axis="X"),
                 sleeve, f"upper_arm.{side}", arm, mat, coll)
        add_part(parts, f"Sleeve_Fore_{side}",
                 bm_cyl(sx * 0.62 * s, 0, shoulder_z, 0.050 * s, 0.050 * s, 0.30 * s, 8, axis="X"),
                 sleeve, f"lower_arm.{side}", arm, mat, coll)
        glove = look.get("gloves")
        gtile = "glove" if glove else "skin"
        add_part(parts, f"Hand_{side}",
                 bm_box(sx * 0.82 * s, 0, shoulder_z, 0.12 * s, 0.055 * s, 0.075 * s),
                 gtile, f"hand.{side}", arm, mat, coll)
        if glove == "fingerless":
            add_part(parts, f"Fingers_{side}",
                     bm_box(sx * 0.88 * s, 0.01 * s, shoulder_z, 0.05 * s, 0.04 * s, 0.05 * s),
                     "skin", f"hand.{side}", arm, mat, coll, hull=False)

    # Legs
    pants = look.get("pants")
    short = pants == "shorts"
    for side, sx in (("L", -1), ("R", 1)):
        thigh_h = 0.44 * s if not short else 0.26 * s
        thigh_z = 0.72 * s if not short else 0.80 * s
        add_part(parts, f"Thigh_{side}",
                 bm_cyl(sx * 0.095 * s, 0, thigh_z, 0.072 * s, 0.078 * s, thigh_h, 8),
                 "pants" if not short else "skin", f"upper_leg.{side}", arm, mat, coll)
        if short:
            add_part(parts, f"Shorts_{side}",
                     bm_cyl(sx * 0.095 * s, 0, 0.78 * s, 0.078 * s, 0.082 * s, 0.20 * s, 8),
                     "pants", f"upper_leg.{side}", arm, mat, coll)
            add_part(parts, f"Shin_{side}",
                     bm_cyl(sx * 0.095 * s, 0, 0.30 * s, 0.052 * s, 0.056 * s, 0.42 * s, 8),
                     "skin", f"lower_leg.{side}", arm, mat, coll)
        else:
            add_part(parts, f"Shin_{side}",
                     bm_cyl(sx * 0.095 * s, 0, 0.30 * s, 0.058 * s, 0.062 * s, 0.44 * s, 8),
                     "pants", f"lower_leg.{side}", arm, mat, coll)
        if look.get("pads"):
            add_part(parts, f"Knee_{side}",
                     bm_box(sx * 0.095 * s, 0.07 * s, 0.50 * s, 0.10 * s, 0.06 * s, 0.10 * s),
                     "pack", f"lower_leg.{side}", arm, mat, coll)
        shoe = look.get("shoes")
        add_part(parts, f"Shoe_{side}",
                 bm_box(sx * 0.095 * s, 0.05 * s, 0.055 * s, 0.11 * s, 0.26 * s, 0.11 * s),
                 "shoe", f"foot.{side}", arm, mat, coll)
        if look.get("wraps") or shoe == "wrap":
            add_part(parts, f"Wrap_{side}",
                     bm_cyl(sx * 0.095 * s, 0, 0.16 * s, 0.062 * s, 0.068 * s, 0.14 * s, 8),
                     "extra", f"lower_leg.{side}", arm, mat, coll)

    add_part(parts, "Pelvis", bm_box(0, 0, hip_z + 0.02 * s, 0.32 * s, 0.20 * s, 0.26 * s),
             "pants", "hips", arm, mat, coll)

    # Gear
    if look.get("pack"):
        add_part(parts, "Pack_Body", bm_box(0, -0.20 * s, 1.26 * s, 0.30 * s, 0.18 * s, 0.38 * s),
                 "pack", "chest", arm, mat, coll)
        add_part(parts, "Pack_Pocket", bm_box(0, -0.30 * s, 1.20 * s, 0.20 * s, 0.05 * s, 0.14 * s),
                 "pack", "chest", arm, mat, coll)
        if look.get("pack") in ("courier", "bedroll"):
            add_part(parts, "Blanket_Roll",
                     bm_cyl(0, -0.22 * s, 1.04 * s, 0.055 * s, 0.055 * s, 0.34 * s, 8, axis="X"),
                     "shirt", "chest", arm, mat, coll)
        add_part(parts, "Pack_Strap_L", bm_box(-0.10 * s, 0.02 * s, 1.38 * s, 0.04 * s, 0.28 * s, 0.035 * s),
                 "accent", "chest", arm, mat, coll)
        add_part(parts, "Pack_Strap_R", bm_box(0.10 * s, 0.02 * s, 1.38 * s, 0.04 * s, 0.28 * s, 0.035 * s),
                 "accent", "chest", arm, mat, coll)
    if look.get("radio"):
        add_part(parts, "Radio_Body", bm_box(-0.13 * s, 0.12 * s, 1.34 * s, 0.06 * s, 0.04 * s, 0.12 * s),
                 "metal", "chest", arm, mat, coll)
        add_part(parts, "Radio_Antenna", bm_box(-0.15 * s, 0.12 * s, 1.46 * s, 0.02 * s, 0.02 * s, 0.12 * s),
                 "metal", "chest", arm, mat, coll, hull=False)
    if look.get("satchel"):
        add_part(parts, "Satchel", bm_box(0.16 * s, 0.02 * s, 1.05 * s, 0.10 * s, 0.16 * s, 0.18 * s),
                 "pack", "hips", arm, mat, coll)
    if look.get("toolbelt"):
        add_part(parts, "ToolBelt", bm_cyl(0, 0, 0.98 * s, 0.17 * s, 0.12 * s, 0.05 * s, 8),
                 "extra", "hips", arm, mat, coll)
        add_part(parts, "BeltPouch_L", bm_box(-0.14 * s, 0.08 * s, 0.94 * s, 0.07 * s, 0.05 * s, 0.08 * s),
                 "pack", "hips", arm, mat, coll)
        add_part(parts, "BeltPouch_R", bm_box(0.14 * s, 0.08 * s, 0.94 * s, 0.07 * s, 0.05 * s, 0.08 * s),
                 "pack", "hips", arm, mat, coll)
    if look.get("bandolier"):
        add_part(parts, "Bandolier", bm_box(0.02 * s, 0.12 * s, 1.28 * s, 0.06 * s, 0.04 * s, 0.36 * s),
                 "extra", "chest", arm, mat, coll)
    weapon = look.get("weapon")
    if weapon:
        add_part(parts, "Weapon", bm_box(0.82 * s, 0.02 * s, 1.20 * s, 0.04 * s, 0.04 * s, 0.42 * s),
                 "extra", "hand.R", arm, mat, coll)

    return parts


def join_objects(objs, name):
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = name
    joined.data.name = name
    return joined


def build_ink(body_objs, prefix, arm, ink_mat, coll):
    hull_src = [o for o in body_objs if o.get("hull", 1)]
    if not hull_src:
        hull_src = list(body_objs)
    copies = []
    for src in hull_src:
        dup = src.copy()
        dup.data = src.data.copy()
        coll.objects.link(dup)
        copies.append(dup)
    ink = join_objects(copies, prefix + "_ink")
    # Solidify above armature
    bpy.context.view_layer.objects.active = ink
    ink.select_set(True)
    mod = ink.modifiers.new("InkSolidify", "SOLIDIFY")
    mod.thickness = 0.012
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    try:
        mod.use_even_offset = True
    except Exception:
        pass
    # Keep armature last
    while ink.modifiers.find("InkSolidify") > ink.modifiers.find("Armature") and ink.modifiers.find("Armature") != -1:
        bpy.ops.object.modifier_move_up(modifier="InkSolidify")
    bpy.ops.object.modifier_apply(modifier="InkSolidify")
    ink.data.materials.clear()
    ink.data.materials.append(ink_mat)
    ink["audit_role"] = "ink"
    # drop vertex colors on ink
    while ink.data.color_attributes:
        ink.data.color_attributes.remove(ink.data.color_attributes[0])
    return ink


# --- animation --------------------------------------------------------------
KEYMAP_BASE = {n: (0.0, 0.0, 0.0) for n in BONE_NAMES}


def merge(over):
    r = dict(KEYMAP_BASE)
    r.update(over)
    return r


def K(frame, over, loc=(0.0, 0.0, 0.0)):
    return (frame, merge(over), loc)


def clip_idle():
    keys = []
    for f in range(0, 49, 12):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "chest": (-1.5 * s, 0, 0), "spine": (-1.0 * s, 0, 0), "head": (2.0 * s, 0, 0),
            "upper_arm.L": (-74, -4 - 2 * s, 0), "upper_arm.R": (-74, 4 + 2 * s, 0),
            "lower_arm.L": (0, 0, -14 - 3 * s), "lower_arm.R": (0, 0, 14 + 3 * s),
        }, (0.0, 0.0, 0.006 * s)))
    return keys


def clip_walk():
    keys = []
    for f in range(0, 49, 4):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-6, 0, 0), "chest": (-2, 0, 0), "head": (3, 0, 0),
            "upper_leg.L": (26 * s, 0, 0), "lower_leg.L": (-(10 + 30 * max(0.0, -math.sin(ph - 0.5))), 0, 0),
            "foot.L": (6 * s, 0, 0),
            "upper_leg.R": (-26 * s, 0, 0), "lower_leg.R": (-(10 + 30 * max(0.0, math.sin(ph - 0.5))), 0, 0),
            "foot.R": (-6 * s, 0, 0),
            "upper_arm.L": (-72, 20 * s, 0), "upper_arm.R": (-72, 20 * s, 0),
            "lower_arm.L": (0, 0, -18 - 8 * s), "lower_arm.R": (0, 0, 18 + 8 * s),
        }, (0.0, 0.0, -0.014 - 0.018 * abs(s))))
    return keys


def clip_push():
    keys = []
    for f in range(0, 49, 4):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-10 - 4 * s, 0, 0), "chest": (-4, 5 * s, 0), "head": (5, 0, 0),
            "upper_leg.L": (24, 0, 0), "lower_leg.L": (-26, 0, 0), "foot.L": (4, 0, 0),
            "upper_leg.R": (-4 - 22 * s, 0, 0), "lower_leg.R": (-14 - 40 * max(0.0, -s), 0, 0),
            "upper_arm.L": (-66, -12 + 6 * s, 0), "upper_arm.R": (-66, 10 - 5 * s, 0),
            "lower_arm.L": (0, 0, -28), "lower_arm.R": (0, 0, 28),
        }, (-0.015, 0.0, -0.07 - 0.02 * abs(s))))
    return keys


def clip_glide():
    keys = []
    for f in (0, 8, 16, 24):
        ph = 2 * math.pi * f / 24.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-9, 0, 0), "chest": (-3, 4 * s, 0), "head": (4, 0, 0),
            "upper_leg.L": (22, 0, 0), "lower_leg.L": (-28, 0, 0),
            "upper_leg.R": (8, 0, 0), "lower_leg.R": (-34, 0, 0),
            "upper_arm.L": (-62, -24 - 6 * s, 0), "upper_arm.R": (-62, 24 - 6 * s, 0),
            "lower_arm.L": (0, 0, -28), "lower_arm.R": (0, 0, 28),
        }, (0.012 * s, 0.0, -0.075)))
    return keys


def clip_ollie():
    g = {"spine": (-9, 0, 0), "upper_leg.L": (22, 0, 0), "lower_leg.L": (-28, 0, 0),
         "upper_leg.R": (8, 0, 0), "lower_leg.R": (-34, 0, 0),
         "upper_arm.L": (-62, -24, 0), "upper_arm.R": (-62, 24, 0)}
    return [
        K(0, g, (0, 0, -0.075)),
        K(4, {"spine": (-24, 0, 0), "upper_leg.L": (46, 0, 0), "lower_leg.L": (-72, 0, 0),
              "upper_leg.R": (34, 0, 0), "lower_leg.R": (-74, 0, 0)}, (0, 0.02, -0.17)),
        K(9, {"spine": (-6, 0, 0), "upper_leg.L": (14, 0, 0), "lower_leg.L": (-16, 0, 0),
              "upper_arm.L": (-38, -10, 0), "upper_arm.R": (-38, 10, 0)}, (0, 0, 0.10)),
        K(14, {"spine": (-12, 0, 0), "upper_leg.L": (36, 0, 0), "lower_leg.L": (-58, 0, 0)}, (0, 0, 0.24)),
        K(19, {"spine": (-22, 0, 0), "upper_leg.L": (44, 0, 0), "lower_leg.L": (-70, 0, 0)}, (0, 0, -0.15)),
        K(24, g, (0, 0, -0.075)),
    ]


def clip_brake():
    keys = []
    for f in range(0, 25, 6):
        s = math.sin(2 * math.pi * f / 24.0)
        keys.append(K(f, {
            "spine": (8, 0, 0), "chest": (4 + 2 * s, 5 * s, 0),
            "upper_leg.L": (30, 0, 0), "lower_leg.L": (-42, 0, 0),
            "upper_leg.R": (14, 0, 0), "lower_leg.R": (-34, 0, 0),
            "upper_arm.L": (-56, -34 - 4 * s, 0), "upper_arm.R": (-56, 34 - 4 * s, 0),
        }, (0.015 * s, 0.0, -0.11)))
    return keys


def clip_bail():
    return [
        K(0, {"spine": (-9, 0, 0), "upper_leg.L": (22, 0, 0), "lower_leg.L": (-28, 0, 0)}, (0, 0, -0.075)),
        K(8, {"spine": (-12, 0, 0), "upper_leg.L": (55, 0, 0), "upper_arm.R": (-15, -15, 0)}, (0, 0.04, -0.22)),
        K(16, {"spine": (10, 0, 0), "upper_leg.L": (78, 0, 0), "upper_leg.R": (70, 0, 0)}, (0, 0, -0.40)),
        K(29, {"spine": (15, 0, 0), "upper_leg.L": (84, 0, 0), "upper_leg.R": (78, 0, 0)}, (0.02, 0, -0.50)),
        K(36, {"spine": (16, 0, 0), "upper_leg.L": (84, 0, 0)}, (0.02, 0, -0.50)),
    ]


def clip_bike():
    keys = []
    for f in range(0, 49, 6):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-16, 0, 0), "head": (14, 0, 0),
            "upper_leg.L": (62 + 14 * s, 0, 0), "lower_leg.L": (-80, 0, 0),
            "upper_leg.R": (62 - 14 * s, 0, 0), "lower_leg.R": (-80, 0, 0),
            "upper_arm.L": (-52, -52, 0), "upper_arm.R": (-52, 52, 0),
            "lower_arm.L": (0, 0, -48), "lower_arm.R": (0, 0, 48),
        }, (0.008 * s, 0.0, -0.31)))
    return keys


def clip_cardrive():
    keys = []
    turns = [0, 14, 0, -12, 0]
    for i, f in enumerate((0, 12, 24, 36, 48)):
        ht = turns[i]
        keys.append(K(f, {
            "head": (0, ht, 0),
            "upper_leg.L": (72, 0, 0), "lower_leg.L": (-66, 0, 0),
            "upper_leg.R": (72, 0, 0), "lower_leg.R": (-66, 0, 0),
            "upper_arm.L": (-54, -44, 0), "upper_arm.R": (-54, 44, 0),
        }, (0.0, 0.0, -0.30)))
    return keys


def clip_sit():
    keys = []
    for f in (0, 12, 24, 36, 48):
        br = math.sin(2 * math.pi * f / 48.0)
        keys.append(K(f, {
            "chest": (1 + 1.5 * br, 0, 0), "head": (-1 - 1.5 * br, 0, 0),
            "upper_leg.L": (80, 0, 0), "lower_leg.L": (-78, 0, 0),
            "upper_leg.R": (80, 0, 0), "lower_leg.R": (-78, 0, 0),
            "upper_arm.L": (-62, -22, 0), "upper_arm.R": (-62, 22, 0),
        }, (0.0, 0.0, -0.38)))
    return keys


def clip_idlelook():
    turns = [0, 18, 26, 22, -10, -4, 0]
    frames = [0, 8, 16, 24, 32, 40, 48]
    keys = []
    for f, t in zip(frames, turns):
        keys.append(K(f, {
            "neck": (-1, t * 0.35, 0), "head": (-1, t * 0.65, 0),
            "upper_arm.L": (-74, -4, 0), "upper_arm.R": (-74, 4, 0),
        }, (0.0, 0.0, 0.004)))
    return keys


def clip_wave():
    return [
        K(0, {}),
        K(8, {"upper_arm.R": (-14, 10, 0), "lower_arm.R": (88, 0, 0), "head": (-2, 6, 0)}),
        K(14, {"upper_arm.R": (-14, 10, 0), "lower_arm.R": (92, 0, 0), "hand.R": (0, 0, -18)}),
        K(20, {"upper_arm.R": (-14, 10, 0), "lower_arm.R": (80, 0, 0), "hand.R": (0, 0, 20)}),
        K(26, {"upper_arm.R": (-14, 10, 0), "lower_arm.R": (90, 0, 0)}),
        K(36, {}),
    ]


def clip_point():
    return [
        K(0, {}),
        K(10, {"upper_arm.R": (-72, 84, 0), "chest": (0, 6, 0), "head": (0, 5, 0)}),
        K(22, {"upper_arm.R": (-72, 85, 0), "chest": (0, 6, 0)}),
        K(36, {}),
    ]


def clip_victory():
    return [
        K(0, {}),
        K(12, {"upper_arm.L": (20, 0, 0), "upper_arm.R": (20, 0, 0), "head": (8, 0, 0)}, (0, 0, 0.10)),
        K(24, {"upper_arm.L": (26, 0, 0), "upper_arm.R": (26, 0, 0)}, (0, 0, 0.10)),
        K(36, {"upper_arm.L": (-30, 0, 0), "upper_arm.R": (-30, 0, 0)}),
        K(48, {}),
    ]


CLIP_FNS = {
    "Idle": clip_idle, "Walk": clip_walk, "SkatePush": clip_push, "SkateGlide": clip_glide,
    "SkateOllie": clip_ollie, "Brake": clip_brake, "Bail": clip_bail, "BikePedal": clip_bike,
    "Sit": clip_sit, "CarDrive": clip_cardrive, "IdleLook": clip_idlelook,
    "EmoteWave": clip_wave, "Point": clip_point, "Victory": clip_victory,
}
ALIASES = [("SkateCruise", "SkateGlide"), ("Ollie", "SkateOllie"), ("Fall", "Bail")]


def apply_clips(arm, clip_names):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    ad = arm.animation_data_create()
    actions = {}
    wanted = [c for c in clip_names if c in CLIP_FNS]
    for cname in wanted:
        keys = CLIP_FNS[cname]()
        act = bpy.data.actions.new(cname)
        act.use_fake_user = True
        ad.action = act
        if hasattr(act, "slots"):
            slot = act.slots.new(id_type="OBJECT", name=arm.name)
            if hasattr(ad, "action_slot"):
                ad.action_slot = slot
        for frame, rots, loc in keys:
            for pb in arm.pose.bones:
                rx, ry, rz = rots.get(pb.name, (0, 0, 0))
                pb.rotation_quaternion = Euler(
                    (math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ"
                ).to_quaternion()
                pb.keyframe_insert("rotation_quaternion", frame=frame)
            hips = arm.pose.bones["hips"]
            hips.location = (loc[0], loc[2], -loc[1])
            hips.keyframe_insert("location", frame=frame)
        actions[cname] = act
    if "Idle" in actions:
        for aname, src in ALIASES:
            if aname in clip_names and src in actions:
                a = actions[src].copy()
                a.name = aname
                a.use_fake_user = True
                actions[aname] = a
        ad.action = actions["Idle"]
    return actions


def export_glb(path, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    kw = dict(
        filepath=path, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_animations=True,
        export_animation_mode="ACTIONS", export_force_sampling=True,
        export_skins=True, export_extras=True,
        export_draco_mesh_compression_enable=False,
        export_texcoords=True, export_normals=True,
        export_materials="EXPORT", export_image_format="AUTO",
        export_cameras=False, export_lights=False,
    )
    valid = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    for k in list(kw):
        if k not in valid:
            kw.pop(k)
    bpy.ops.export_scene.gltf(**kw)


def build_character(spec, repo):
    out_dir = os.path.join(repo, "models", spec["id"])
    os.makedirs(out_dir, exist_ok=True)
    atlas_path = os.path.join(out_dir, spec["id"] + "-paint.png")
    blend_path = os.path.join(out_dir, spec["id"] + ".blend")
    glb_path = os.path.join(out_dir, spec["id"] + ".glb")
    paint_atlas(atlas_path, spec)

    scn = reset_scene()
    coll = scn.collection
    img = bpy.data.images.load(atlas_path)
    img.colorspace_settings.name = "sRGB"
    img.pack()
    mat = make_painted_material("mat_" + spec["id"], img)
    ink_mat = make_ink_material()
    prefix = spec["prefix"]
    root, arm, scale = make_armature(prefix, spec["height"], coll)
    parts = build_body(spec, arm, mat, coll, scale)
    apply_clips(arm, spec["clips"])
    ink = build_ink(parts, prefix, arm, ink_mat, coll)

    # Keep parts separate in the .blend so audit_model.py can check sides.
    expected = [p.name for p in parts]
    klass = {"hero": "hero", "rider": "rider", "npc": "rider"}[spec["class"]]
    scn["audit_class"] = klass
    xs, ys, zs = [], [], []
    for o in parts:
        for v in o.data.vertices:
            xs.append(v.co.x); ys.append(v.co.y); zs.append(v.co.z)
    sx, sy, sz = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
    scn["audit_size_m"] = f"{sx:.3f},{sy:.3f},{sz:.3f}"
    scn["audit_expected_parts"] = ",".join(expected)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, check_existing=False, compress=True)

    # Join copies for a compact game GLB; leave the saved parts intact.
    body_copies = []
    for src in parts:
        dup = src.copy()
        dup.data = src.data.copy()
        coll.objects.link(dup)
        body_copies.append(dup)
    body = join_objects(body_copies, prefix + "_Body")
    export_glb(glb_path, [root, arm, body, ink])
    bpy.data.objects.remove(body, do_unlink=True)
    return {
        "id": spec["id"],
        "glb": glb_path,
        "blend": blend_path,
        "atlas": atlas_path,
        "bytes": os.path.getsize(glb_path),
    }
