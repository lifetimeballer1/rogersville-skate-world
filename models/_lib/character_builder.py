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


def _clamp01(v):
    return 0.0 if v < 0.0 else 1.0 if v > 1.0 else v


def _mesh_aabb(mesh):
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def _axis_uv(co, code, aabb):
    xmin, xmax, ymin, ymax, zmin, zmax = aabb
    w = max(xmax - xmin, 1e-6)
    d = max(ymax - ymin, 1e-6)
    h = max(zmax - zmin, 1e-6)
    x, y, z = co.x, co.y, co.z
    # tile_uv treats v=0 as the top of the painted tile, so mesh top is v=0.
    if code == "Y+":
        return (xmax - x) / w, (zmax - z) / h
    if code == "Y-":
        return (x - xmin) / w, (zmax - z) / h
    if code == "X-":
        return (ymax - y) / d, (zmax - z) / h
    if code == "X+":
        return (y - ymin) / d, (zmax - z) / h
    if code == "Z+":
        return (x - xmin) / w, (y - ymin) / d
    return (x - xmin) / w, (ymax - y) / d


def _face_code(normal):
    if abs(normal.y) >= abs(normal.x) and abs(normal.y) >= abs(normal.z):
        return "Y+" if normal.y >= 0 else "Y-"
    if abs(normal.x) >= abs(normal.z):
        return "X+" if normal.x >= 0 else "X-"
    return "Z+" if normal.z >= 0 else "Z-"


def _cyl_uv(co, aabb):
    xmin, xmax, ymin, ymax, zmin, zmax = aabb
    cx = 0.5 * (xmin + xmax)
    cy = 0.5 * (ymin + ymax)
    dx, dy, dz = xmax - xmin, ymax - ymin, zmax - zmin
    # Unwrap around the longest axis so limbs, torsos and weapons stay continuous.
    if dx >= dy and dx >= dz:
        axis = "X"
        ang = math.atan2(co.z - 0.5 * (zmin + zmax), co.y - cy)
        t = (xmax - co.x) / max(dx, 1e-6)
    elif dy >= dx and dy >= dz:
        axis = "Y"
        ang = math.atan2(co.z - 0.5 * (zmin + zmax), co.x - cx)
        t = (ymax - co.y) / max(dy, 1e-6)
    else:
        axis = "Z"
        ang = math.atan2(co.y - cy, co.x - cx)
        t = (zmax - co.z) / max(dz, 1e-6)
    u = (ang + math.pi) / (2.0 * math.pi)
    return u, t, axis


def uv_mode_for(name):
    if name in ("Head",):
        return "head"
    if name.startswith(("Hair", "Hood", "Cap_Crown", "Ear_", "Nose", "Brow")):
        return "sphere"
    # Axis projection per part, same contract as the authored raider/rider
    # builders: the whole mesh AABB maps once into the tile, so cloth does
    # not swirl or stamp a tile onto every face.
    return "box"


def assign_part_uv(mesh, tile, mode="box"):
    """Map the whole part into one atlas tile. Never stamp the tile per face."""
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv = mesh.uv_layers.active
    aabb = _mesh_aabb(mesh)
    xmin, xmax, ymin, ymax, zmin, zmax = aabb
    w = max(xmax - xmin, 1e-6)
    h = max(zmax - zmin, 1e-6)
    cy = 0.5 * (ymin + ymax)
    for poly in mesh.polygons:
        loops = list(poly.loop_indices)
        raw = []
        use_tile = tile
        if mode == "head":
            # Front of the skull carries the painted face; back/sides stay skin.
            cy = 0.5 * (ymin + ymax)
            front = poly.center.y > cy + 0.28 * (ymax - ymin) and poly.normal.y > 0.48
            if front:
                use_tile = "face"
                # Fit the painted face onto the front of the skull, not the ears.
                fx0, fx1 = xmin + 0.12 * w, xmax - 0.12 * w
                fz0, fz1 = zmin + 0.10 * h, zmax - 0.08 * h
                fw, fh = max(fx1 - fx0, 1e-6), max(fz1 - fz0, 1e-6)
                for li in loops:
                    co = mesh.vertices[mesh.loops[li].vertex_index].co
                    raw.append(((co.x - fx0) / fw, (fz1 - co.z) / fh))
            else:
                use_tile = "skin" if tile == "face" else tile
                code = _face_code(poly.normal)
                for li in loops:
                    co = mesh.vertices[mesh.loops[li].vertex_index].co
                    raw.append(_axis_uv(co, code, aabb))
        elif mode == "cyl":
            us = []
            vs = []
            for li in loops:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                u, v, _axis = _cyl_uv(co, aabb)
                us.append(u)
                vs.append(v)
            if max(us) - min(us) > 0.5:
                us = [u + 1.0 if u < 0.5 else u for u in us]
                umin = min(us)
                us = [u - math.floor(umin) for u in us]
            raw = list(zip(us, vs))
        elif mode == "sphere":
            for li in loops:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                raw.append(((co.x - xmin) / w, (zmax - co.z) / h))
        else:
            code = _face_code(poly.normal)
            for li in loops:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                raw.append(_axis_uv(co, code, aabb))
        for li, (u, v) in zip(loops, raw):
            uu, vv = tile_uv(use_tile, _clamp01(u), _clamp01(v))
            uv.data[li].uv = (uu, vv)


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
    for p in mesh.polygons:
        p.use_smooth = True
    assign_part_uv(mesh, tile, uv_mode_for(name))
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
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    for v in bm.verts:
        v.co.x = cx + v.co.x * sx
        v.co.y = cy + v.co.y * sy
        v.co.z = cz + v.co.z * sz
    return bm


def bm_loft(rings, segs=14, axis="Z", cap=True):
    """rings: list of (t, cu, cv, ru, rv) along axis. Elliptical organic loft."""
    bm = bmesh.new()
    rows = []
    for t, cu, cv, ru, rv in rings:
        row = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            du, dv = ru * math.cos(a), rv * math.sin(a)
            if axis == "Z":
                co = Vector((cu + du, cv + dv, t))
            elif axis == "X":
                co = Vector((t, cu + du, cv + dv))
            else:
                co = Vector((cu + du, t, cv + dv))
            row.append(bm.verts.new(co))
        rows.append(row)
    bm.verts.ensure_lookup_table()
    for r in range(len(rows) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rows[r][i], rows[r][j], rows[r + 1][j], rows[r + 1][i]))
    if cap:
        c0 = bm.verts.new(sum((v.co for v in rows[0]), Vector()) / segs)
        c1 = bm.verts.new(sum((v.co for v in rows[-1]), Vector()) / segs)
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((c0, rows[0][j], rows[0][i]))
            bm.faces.new((c1, rows[-1][i], rows[-1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_cyl(cx, cy, cz, rx, ry, hz, segs=12, axis="Z"):
    half = hz * 0.5
    if axis == "X":
        rings = [
            (cx - half, cy, cz, rx, ry),
            (cx - half * 0.35, cy, cz, rx * 1.04, ry * 1.04),
            (cx + half * 0.35, cy, cz, rx * 0.96, ry * 0.96),
            (cx + half, cy, cz, rx * 0.88, ry * 0.88),
        ]
    elif axis == "Y":
        rings = [
            (cy - half, cx, cz, rx, ry),
            (cy, cx, cz, rx, ry),
            (cy + half, cx, cz, rx, ry),
        ]
    else:
        rings = [
            (cz - half, cx, cy, rx * 0.92, ry * 0.92),
            (cz - half * 0.25, cx, cy, rx, ry),
            (cz + half * 0.25, cx, cy, rx * 1.02, ry * 1.02),
            (cz + half, cx, cy, rx * 0.90, ry * 0.90),
        ]
    return bm_loft(rings, segs=segs, axis=axis)


def bm_sphere(cx, cy, cz, rx, ry, rz, u=16, v=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    for vt in bm.verts:
        vt.co.x = cx + vt.co.x * rx
        vt.co.y = cy + vt.co.y * ry
        vt.co.z = cz + vt.co.z * rz
    return bm


def bm_torso(cx, cy, z0, z1, chest_w, waist_w, hip_w, depth, segs=16):
    rings = []
    zs = [z0, z0 + (z1 - z0) * 0.22, z0 + (z1 - z0) * 0.48, z0 + (z1 - z0) * 0.74, z1]
    widths = [hip_w, waist_w, waist_w * 1.04, chest_w, chest_w * 0.92]
    depths = [depth * 0.92, depth * 0.86, depth, depth * 1.04, depth * 0.88]
    for z, w, d in zip(zs, widths, depths):
        rings.append((z, cx, cy, w * 0.5, d * 0.5))
    return bm_loft(rings, segs=segs, axis="Z")


def bm_limb(p0, p1, r0, r1, segs=12):
    p0, p1 = Vector(p0), Vector(p1)
    axis = p1 - p0
    length = axis.length or 1e-6
    direction = axis.normalized()
    helper = Vector((0, 0, 1)) if abs(direction.z) < 0.9 else Vector((0, 1, 0))
    u = direction.cross(helper).normalized()
    v = direction.cross(u).normalized()
    bm = bmesh.new()
    rings_n = 5
    rows = []
    for k in range(rings_n):
        t = k / (rings_n - 1)
        c = p0.lerp(p1, t)
        r = r0 + (r1 - r0) * t
        # slight muscle bulge in the middle
        r *= 1.0 + 0.08 * math.sin(math.pi * t)
        row = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            row.append(bm.verts.new(c + u * (math.cos(a) * r) + v * (math.sin(a) * r * 0.92)))
        rows.append(row)
    for r in range(rings_n - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rows[r][i], rows[r][j], rows[r + 1][j], rows[r + 1][i]))
    c0 = bm.verts.new(p0)
    c1 = bm.verts.new(p1)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((c0, rows[0][j], rows[0][i]))
        bm.faces.new((c1, rows[-1][i], rows[-1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_boot(cx, cy, cz, sx, sy, sz, boot=True):
    # Organic shoe/boot: sole sits on z=0.
    z0 = 0.0
    rings = [
        (z0, cx, cy - sy * 0.15, sx * 0.42, sy * 0.38),
        (z0 + sz * 0.35, cx, cy, sx * 0.50, sy * 0.48),
        (z0 + sz * 0.70, cx, cy + sy * 0.12, sx * 0.46, sy * 0.42),
        (z0 + sz, cx, cy + sy * 0.22, sx * 0.36, sy * 0.28),
    ]
    if boot:
        rings.append((z0 + sz * 1.35, cx, cy - sy * 0.02, sx * 0.40, sy * 0.34))
    return bm_loft(rings, segs=12, axis="Z")


def bm_hood(cx, cy, cz, rx, ry, rz, u=12, v=8):
    """Open cowl: keep the crown and back, leave the face readable."""
    bm = bm_sphere(cx, cy, cz, rx, ry, rz, u, v)
    doomed = []
    for f in bm.faces:
        c = f.calc_center_median()
        if c.y > cy + ry * 0.08 and c.z < cz + rz * 0.22:
            doomed.append(f)
    if doomed:
        bmesh.ops.delete(bm, geom=doomed, context="FACES")
    loose = [vt for vt in bm.verts if not vt.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    return bm


def bm_hand(cx, cy, cz, sx, female=False):
    sign = 1 if cx >= 0 else -1
    palm = bm_sphere(cx, cy, cz, sx * 0.055, sx * 0.032, sx * 0.038, 10, 8)
    fingers = bm_sphere(cx + sign * sx * 0.055, cy + sx * 0.004, cz, sx * 0.038, sx * 0.024, sx * 0.030, 8, 6)
    thumb = bm_sphere(cx + sign * sx * 0.01, cy + sx * 0.028, cz - sx * 0.02, sx * 0.018, sx * 0.016, sx * 0.022, 8, 6)
    me = bpy.data.meshes.new("_tmp_f")
    fingers.to_mesh(me)
    fingers.free()
    palm.from_mesh(me)
    bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("_tmp_t")
    thumb.to_mesh(me)
    thumb.free()
    palm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return palm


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
    broad = spec["id"] in ("npc-vernon-pike", "raider-night-c")
    parts = []
    hip_z = 0.92 * s
    chest_z = 1.28 * s
    head_z = (1.62 * s) if not child else (h - 0.15)
    shoulder_z = 1.38 * s

    # Anatomical head with sculpted features.
    hr = 0.108 * s * (1.14 if child else 1.0)
    add_part(parts, "Head", bm_sphere(0, 0.012 * s, head_z, hr * 0.92, hr * 0.98, hr * 1.08, 14, 10),
             "face", "head", arm, mat, coll)
    add_part(parts, "Nose", bm_sphere(0, hr * 0.92, head_z - hr * 0.08, hr * 0.16, hr * 0.22, hr * 0.18, 8, 6),
             "skin", "head", arm, mat, coll, hull=False)
    add_part(parts, "Ear_L", bm_sphere(-hr * 0.88, 0.0, head_z, hr * 0.16, hr * 0.22, hr * 0.28, 8, 6),
             "skin", "head", arm, mat, coll, hull=False)
    add_part(parts, "Ear_R", bm_sphere(hr * 0.88, 0.0, head_z, hr * 0.16, hr * 0.22, hr * 0.28, 8, 6),
             "skin", "head", arm, mat, coll, hull=False)
    add_part(parts, "Brow", bm_box(0, hr * 0.78, head_z + hr * 0.22, hr * 1.15, hr * 0.16, hr * 0.12),
             "hair", "head", arm, mat, coll, hull=False)
    hair = look.get("hair") or "short"
    if hair != "none":
        hz = head_z + hr * 0.28
        add_part(parts, "Hair", bm_sphere(0, -0.012 * s, hz, hr * 1.02, hr * 1.04, hr * 0.78, 12, 8),
                 "hair", "head", arm, mat, coll)
        if hair in ("pony", "bun", "tied"):
            add_part(parts, "HairTail", bm_sphere(0, -hr * 0.95, head_z - 0.03 * s, hr * 0.38, hr * 0.50, hr * 0.42, 10, 8),
                     "hair", "head", arm, mat, coll)
        if hair == "messy":
            add_part(parts, "HairTuft", bm_sphere(0.04 * s, -0.02 * s, head_z + hr * 0.85, hr * 0.42, hr * 0.38, hr * 0.28, 8, 6),
                     "hair", "head", arm, mat, coll)

    add_part(parts, "Neck", bm_limb((0, 0, 1.42 * s), (0, 0.01 * s, 1.54 * s), 0.048 * s, 0.042 * s, 12),
             "skin", "neck", arm, mat, coll)

    # Proportions: feminine narrower shoulders / softer hips; Vernon broader.
    chest_w = (0.34 if female else 0.38) * s * (1.12 if broad else 1.0)
    waist_w = (0.28 if female else 0.32) * s * (1.08 if broad else 1.0)
    hip_w = (0.34 if female else 0.32) * s
    depth = 0.20 * s * (1.08 if broad else 1.0)
    jacket = look.get("jacket")
    add_part(parts, "Torso_Shirt",
             bm_torso(0, 0.0, 1.02 * s, 1.46 * s, chest_w * 0.92, waist_w * 0.92, hip_w * 0.90, depth * 0.90, 10),
             "shirt", "chest", arm, mat, coll)

    if jacket and jacket not in ("tank",):
        z0, z1 = 1.00 * s, 1.48 * s
        jw, ww, hw, dd = chest_w * 1.08, waist_w * 1.08, hip_w * 1.05, depth * 1.12
        if look.get("duster") or jacket == "duster":
            z0 = 0.62 * s
            z1 = 1.48 * s
        elif look.get("cloak") or jacket == "cloak":
            z0 = 0.78 * s
            jw *= 1.18
            dd *= 1.22
        add_part(parts, "Jacket_Body",
                 bm_torso(0, 0.01 * s, z0, z1, jw, ww, hw, dd, 10),
                 "jacket", "chest", arm, mat, coll)
        add_part(parts, "Collar",
                 bm_loft([(1.46 * s, 0, 0.01 * s, jw * 0.38, dd * 0.42),
                          (1.52 * s, 0, 0.02 * s, jw * 0.34, dd * 0.38)], segs=14),
                 "jacket", "chest", arm, mat, coll)
        if jacket == "open":
            add_part(parts, "Jacket_Panel_L",
                     bm_torso(-0.08 * s, 0.08 * s, 1.08 * s, 1.42 * s, 0.12 * s, 0.11 * s, 0.11 * s, 0.06 * s, 10),
                     "jacket", "chest", arm, mat, coll)
            add_part(parts, "Jacket_Panel_R",
                     bm_torso(0.08 * s, 0.08 * s, 1.08 * s, 1.42 * s, 0.12 * s, 0.11 * s, 0.11 * s, 0.06 * s, 10),
                     "jacket", "chest", arm, mat, coll)
        if look.get("brand"):
            add_part(parts, "Brand_Back",
                     bm_box(0, -dd * 0.52, chest_z - 0.02 * s, 0.14 * s, 0.02 * s, 0.14 * s),
                     "brand", "chest", arm, mat, coll)

    if look.get("apron"):
        add_part(parts, "Apron",
                 bm_torso(0, 0.11 * s, 0.86 * s, 1.28 * s, 0.26 * s, 0.24 * s, 0.26 * s, 0.05 * s, 12),
                 "extra", "spine", arm, mat, coll)
    if look.get("hivis"):
        add_part(parts, "HiVis",
                 bm_torso(0, 0.02 * s, 1.12 * s, 1.44 * s, chest_w * 1.12, waist_w * 1.10, hip_w, depth * 1.16, 14),
                 "accent", "chest", arm, mat, coll)
        add_part(parts, "TollSeal", bm_box(0.08 * s, depth * 0.62, chest_z + 0.04 * s, 0.07 * s, 0.02 * s, 0.07 * s),
                 "seal", "chest", arm, mat, coll)
    if look.get("scarf"):
        add_part(parts, "Scarf", bm_cyl(0, 0.02 * s, 1.46 * s, 0.095 * s, 0.085 * s, 0.09 * s, 14),
                 "accent", "neck", arm, mat, coll)
        add_part(parts, "ScarfTail",
                 bm_limb((0.03 * s, 0.09 * s, 1.42 * s), (0.05 * s, 0.11 * s, 1.22 * s), 0.028 * s, 0.022 * s, 10),
                 "accent", "chest", arm, mat, coll)
    if look.get("cloak"):
        add_part(parts, "Cloak",
                 bm_torso(0, -0.03 * s, 0.78 * s, 1.50 * s, chest_w * 1.28, waist_w * 1.30, hip_w * 1.25, depth * 1.35, 12),
                 "jacket", "chest", arm, mat, coll)

    if look.get("hood"):
        add_part(parts, "Hood", bm_hood(0, -0.03 * s, head_z + 0.03 * s, hr * 1.22, hr * 1.26, hr * 1.16, 12, 8),
                 "cap", "head", arm, mat, coll)
        add_part(parts, "Hood_Drape",
                 bm_torso(0, -0.02 * s, 1.38 * s, 1.56 * s, chest_w * 0.95, chest_w * 0.80, chest_w * 0.70, depth * 1.05, 12),
                 "cap", "chest", arm, mat, coll)
    cap = look.get("cap")
    if cap:
        add_part(parts, "Cap_Crown", bm_sphere(0, 0.0, head_z + hr * 0.52, hr * 1.02, hr * 1.04, hr * 0.52, 12, 8),
                 "cap", "head", arm, mat, coll)
        if cap in ("trucker", "ball", "visor"):
            add_part(parts, "Cap_Brim", bm_box(0, 0.13 * s, head_z + hr * 0.22, 0.17 * s, 0.11 * s, 0.018 * s),
                     "cap", "head", arm, mat, coll)
    if look.get("mask"):
        add_part(parts, "Mask", bm_box(0, hr * 0.78, head_z - hr * 0.28, 0.13 * s, 0.035 * s, 0.07 * s),
                 "glove", "head", arm, mat, coll)
    if look.get("goggles"):
        add_part(parts, "Goggles", bm_box(0, hr * 0.80, head_z + 0.03 * s, 0.16 * s, 0.035 * s, 0.04 * s),
                 "metal", "head", arm, mat, coll, hull=False)
    if look.get("headset"):
        add_part(parts, "Headset", bm_cyl(0, 0, head_z + hr * 0.72, hr * 1.12, hr * 1.12, 0.018 * s, 12),
                 "metal", "head", arm, mat, coll, hull=False)
        add_part(parts, "Headset_L", bm_sphere(-hr * 1.02, 0, head_z, 0.028 * s, 0.04 * s, 0.045 * s, 8, 6),
                 "metal", "head", arm, mat, coll, hull=False)
        add_part(parts, "Headset_R", bm_sphere(hr * 1.02, 0, head_z, 0.028 * s, 0.04 * s, 0.045 * s, 8, 6),
                 "metal", "head", arm, mat, coll, hull=False)

    sleeve = "jacket" if jacket and jacket != "tank" else "shirt"
    sh_x = 0.20 * s * (1.10 if broad else (0.92 if female else 1.0))
    for side, sx in (("L", -1), ("R", 1)):
        add_part(parts, f"Shoulder_{side}",
                 bm_sphere(sx * sh_x, 0, shoulder_z, 0.062 * s, 0.058 * s, 0.058 * s, 10, 8),
                 sleeve, f"shoulder.{side}", arm, mat, coll)
        add_part(parts, f"Sleeve_Upper_{side}",
                 bm_limb((sx * 0.22 * s, 0, shoulder_z), (sx * 0.52 * s, 0, shoulder_z), 0.052 * s, 0.044 * s, 8),
                 sleeve, f"upper_arm.{side}", arm, mat, coll)
        add_part(parts, f"Sleeve_Fore_{side}",
                 bm_limb((sx * 0.52 * s, 0, shoulder_z), (sx * 0.76 * s, 0, shoulder_z), 0.044 * s, 0.036 * s, 8),
                 sleeve, f"lower_arm.{side}", arm, mat, coll)
        glove = look.get("gloves")
        gtile = "glove" if glove else "skin"
        add_part(parts, f"Hand_{side}",
                 bm_hand(sx * 0.80 * s, 0.0, shoulder_z, s, female=female),
                 gtile, f"hand.{side}", arm, mat, coll)

    pants = look.get("pants")
    short = pants == "shorts"
    for side, sx in (("L", -1), ("R", 1)):
        add_part(parts, f"Thigh_{side}",
                 bm_limb((sx * 0.095 * s, 0, 0.94 * s), (sx * 0.095 * s, 0.01 * s, 0.52 * s), 0.078 * s, 0.062 * s, 8),
                 "pants" if not short else "skin", f"upper_leg.{side}", arm, mat, coll)
        if short:
            add_part(parts, f"Shorts_{side}",
                     bm_limb((sx * 0.095 * s, 0, 0.92 * s), (sx * 0.095 * s, 0, 0.74 * s), 0.082 * s, 0.074 * s, 10),
                     "pants", f"upper_leg.{side}", arm, mat, coll)
        add_part(parts, f"Shin_{side}",
                 bm_limb((sx * 0.095 * s, 0.01 * s, 0.52 * s), (sx * 0.095 * s, 0.01 * s, 0.12 * s), 0.058 * s, 0.046 * s, 8),
                 "pants" if not short else "skin", f"lower_leg.{side}", arm, mat, coll)
        if look.get("pads"):
            add_part(parts, f"Knee_{side}",
                     bm_sphere(sx * 0.095 * s, 0.055 * s, 0.50 * s, 0.055 * s, 0.040 * s, 0.055 * s, 10, 8),
                     "pack", f"lower_leg.{side}", arm, mat, coll)
        shoe = look.get("shoes")
        add_part(parts, f"Shoe_{side}",
                 bm_boot(sx * 0.095 * s, 0.04 * s, 0.055 * s, 0.11 * s, 0.24 * s, 0.10 * s, boot=(shoe != "sneaker")),
                 "shoe", f"foot.{side}", arm, mat, coll)
        if look.get("wraps") or shoe == "wrap":
            add_part(parts, f"Wrap_{side}",
                     bm_cyl(sx * 0.095 * s, 0.01 * s, 0.16 * s, 0.058 * s, 0.060 * s, 0.14 * s, 12),
                     "extra", f"lower_leg.{side}", arm, mat, coll)

    add_part(parts, "Pelvis",
             bm_torso(0, 0, 0.84 * s, 1.06 * s, hip_w * 1.02, waist_w, hip_w * 1.05, depth * 0.95, 12),
             "pants", "hips", arm, mat, coll)

    if look.get("pack"):
        add_part(parts, "Pack_Body",
                 bm_torso(0, -0.20 * s, 1.08 * s, 1.44 * s, 0.28 * s, 0.26 * s, 0.27 * s, 0.16 * s, 12),
                 "pack", "chest", arm, mat, coll)
        add_part(parts, "Pack_Pocket",
                 bm_box(0, -0.30 * s, 1.20 * s, 0.18 * s, 0.05 * s, 0.13 * s),
                 "pack", "chest", arm, mat, coll)
        if look.get("pack") in ("courier", "bedroll"):
            add_part(parts, "Blanket_Roll",
                     bm_limb((-0.16 * s, -0.22 * s, 1.04 * s), (0.16 * s, -0.22 * s, 1.04 * s), 0.05 * s, 0.05 * s, 12),
                     "shirt", "chest", arm, mat, coll)
        add_part(parts, "Pack_Strap_L",
                 bm_limb((-0.10 * s, 0.10 * s, 1.44 * s), (-0.11 * s, -0.12 * s, 1.18 * s), 0.018 * s, 0.016 * s, 8),
                 "accent", "chest", arm, mat, coll)
        add_part(parts, "Pack_Strap_R",
                 bm_limb((0.10 * s, 0.10 * s, 1.44 * s), (0.11 * s, -0.12 * s, 1.18 * s), 0.018 * s, 0.016 * s, 8),
                 "accent", "chest", arm, mat, coll)
    if look.get("radio"):
        add_part(parts, "Radio_Body", bm_box(-0.13 * s, 0.12 * s, 1.34 * s, 0.06 * s, 0.04 * s, 0.12 * s),
                 "metal", "chest", arm, mat, coll)
        add_part(parts, "Radio_Antenna",
                 bm_limb((-0.15 * s, 0.12 * s, 1.40 * s), (-0.15 * s, 0.12 * s, 1.54 * s), 0.008 * s, 0.006 * s, 6),
                 "metal", "chest", arm, mat, coll, hull=False)
    if look.get("satchel"):
        add_part(parts, "Satchel",
                 bm_torso(0.16 * s, 0.02 * s, 0.96 * s, 1.16 * s, 0.12 * s, 0.11 * s, 0.12 * s, 0.14 * s, 10),
                 "pack", "hips", arm, mat, coll)
    if look.get("toolbelt"):
        add_part(parts, "ToolBelt", bm_cyl(0, 0, 0.98 * s, 0.17 * s, 0.12 * s, 0.05 * s, 14),
                 "extra", "hips", arm, mat, coll)
        add_part(parts, "BeltPouch_L", bm_box(-0.14 * s, 0.08 * s, 0.94 * s, 0.07 * s, 0.05 * s, 0.08 * s),
                 "pack", "hips", arm, mat, coll)
        add_part(parts, "BeltPouch_R", bm_box(0.14 * s, 0.08 * s, 0.94 * s, 0.07 * s, 0.05 * s, 0.08 * s),
                 "pack", "hips", arm, mat, coll)
    if look.get("bandolier"):
        add_part(parts, "Bandolier",
                 bm_limb((-0.10 * s, 0.10 * s, 1.42 * s), (0.12 * s, 0.10 * s, 1.12 * s), 0.022 * s, 0.020 * s, 8),
                 "extra", "chest", arm, mat, coll)
    weapon = look.get("weapon")
    if weapon:
        add_part(parts, "Weapon",
                 bm_limb((0.84 * s, 0.02 * s, 1.38 * s), (0.84 * s, 0.02 * s, 0.96 * s), 0.016 * s, 0.014 * s, 8),
                 "extra", "hand.R", arm, mat, coll)

    # Shirt sits under the jacket; keep it out of the ink hull to save tris.
    if jacket and jacket not in ("tank",):
        for p in parts:
            if p.name == "Torso_Shirt":
                p["hull"] = 0
    return parts


def join_objects(objs, name, weld=True):
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = name
    joined.data.name = name
    # Weld coincident verts so the phone GLB stays inside the file cap.
    # Ink copies must stay unwelded: welding overlapping shells makes
    # non-manifold edges and solidify spikes.
    if weld:
        bm = bmesh.new()
        bm.from_mesh(joined.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
        bm.to_mesh(joined.data)
        bm.free()
        joined.data.update()
    return joined


def normalize_weights(obj):
    """Every vertex needs normalized 19-bone weights that sum to 1."""
    me = obj.data
    names = [g.name for g in obj.vertex_groups]
    fallback = "hips" if "hips" in names else (names[0] if names else None)
    if fallback is None:
        obj.vertex_groups.new(name="hips")
        fallback = "hips"
    fb = obj.vertex_groups[fallback]
    for v in me.vertices:
        total = 0.0
        held = []
        for g in v.groups:
            if g.weight > 1e-6:
                held.append((g.group, g.weight))
                total += g.weight
        if total <= 1e-6:
            fb.add([v.index], 1.0, "REPLACE")
            continue
        if abs(total - 1.0) > 1e-4:
            for gi, w in held:
                obj.vertex_groups[gi].add([v.index], w / total, "REPLACE")


def build_ink(body_objs, prefix, arm, ink_mat, coll):
    skip = ("Nose", "Ear_", "Brow", "Headset", "Goggles", "Radio_Antenna",
            "Pack_Strap", "Collar", "BeltPouch", "Cap_Brim", "TollSeal",
            "Hand_", "HairTuft", "ScarfTail", "Radio_Body", "Weapon",
            "Knee_", "Wrap_", "Bandolier", "ToolBelt", "Blanket_Roll",
            "Pack_Pocket", "Hood_Drape", "Apron", "Mask", "Shorts_", "Pack_Body")
    hull_src = [o for o in body_objs if o.get("hull", 1) and not any(o.name.startswith(s) or s in o.name for s in skip)]
    if not hull_src:
        hull_src = list(body_objs)
    copies = []
    for src in hull_src:
        dup = src.copy()
        dup.data = src.data.copy()
        coll.objects.link(dup)
        copies.append(dup)
    ink = join_objects(copies, prefix + "_ink", weld=False)
    src_verts = len(ink.data.vertices)
    src_cos = [v.co.copy() for v in ink.data.vertices]
    # Solidify above armature
    bpy.context.view_layer.objects.active = ink
    ink.select_set(True)
    # Drop armature while solidifying so rest-pose hulls stay in bind space.
    arm_mod = ink.modifiers.get("Armature")
    if arm_mod:
        ink.modifiers.remove(arm_mod)
    mod = ink.modifiers.new("InkSolidify", "SOLIDIFY")
    thickness = 0.012
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    try:
        mod.use_even_offset = False
    except Exception:
        pass
    bpy.ops.object.modifier_apply(modifier="InkSolidify")
    ime = ink.data
    cap = 2.5 * thickness
    # Solidify appends the offset shell after the original verts. Clamp any
    # even-offset explosion back onto the authored hull.
    if len(ime.vertices) >= src_verts * 2:
        for i in range(src_verts):
            o0 = src_cos[i]
            dv = ime.vertices[src_verts + i].co - o0
            dl = dv.length
            if dl > cap:
                ime.vertices[src_verts + i].co = o0 + dv * (cap / dl)
            if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:
                ime.vertices[src_verts + i].co.z = 0.0
    else:
        for v in ime.vertices:
            # Fallback: snap any vertex that left the source AABB by > 4 cm.
            pass
        xs = [c.x for c in src_cos]
        ys = [c.y for c in src_cos]
        zs = [c.z for c in src_cos]
        pad = 0.04
        xmin, xmax = min(xs) - pad, max(xs) + pad
        ymin, ymax = min(ys) - pad, max(ys) + pad
        zmin, zmax = min(zs) - pad, max(zs) + pad
        for v in ime.vertices:
            v.co.x = min(max(v.co.x, xmin), xmax)
            v.co.y = min(max(v.co.y, ymin), ymax)
            v.co.z = min(max(v.co.z, zmin), zmax)
    ime.update()
    if ink.modifiers.get("Armature") is None:
        am = ink.modifiers.new("Armature", "ARMATURE")
        am.object = arm
    ink.data.materials.clear()
    ink.data.materials.append(ink_mat)
    ink["audit_role"] = "ink"
    # drop vertex colors on ink
    while ink.data.color_attributes:
        ink.data.color_attributes.remove(ink.data.color_attributes[0])
    normalize_weights(ink)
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
        export_animation_mode="ACTIONS", export_force_sampling=False,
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
    # Ink solidify must run on the bind pose, not the Idle preview.
    if arm.animation_data:
        arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    ink = build_ink(parts, prefix, arm, ink_mat, coll)
    if "Idle" in bpy.data.actions:
        arm.animation_data_create()
        arm.animation_data.action = bpy.data.actions["Idle"]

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
    normalize_weights(body)
    export_glb(glb_path, [root, arm, body, ink])
    bpy.data.objects.remove(body, do_unlink=True)
    return {
        "id": spec["id"],
        "glb": glb_path,
        "blend": blend_path,
        "atlas": atlas_path,
        "bytes": os.path.getsize(glb_path),
    }
