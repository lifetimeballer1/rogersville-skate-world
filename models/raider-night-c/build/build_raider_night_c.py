"""Build raider-night-c live in the open Blender window (run through MCP exec).

1. reset to an empty scene, 2. atlas material + ink material, 3. 19-bone rider
rig (hanging arms rest pose), 4. 33 painted parts as lofts/boxes fitted to the
exact spec AABB (mirrored twins, box UVs into the painted 1024 tiles, 3-step
Col, weights, armature modifiers; Hood_Crown is the cap crown + flat brim),
5. ink hull from the 32 hull copies (solidify 0.012, part-ID UV, hull_parts
extras; R_Scope_Lens is paint-only detail), 6. 17 clips (sparse LINEAR keys,
3 aliases are copies) with glTF-slerp-safe ground contact (Walk ink hull
clamped at y=0; Point and all other clips stay above ground), 7. audit props +
clip_check.json, 8. save editable .blend (33 parts + ink) to the repo, 9. join
to 5 nodes, export GLB, strip MCP scene extras, check exported material
specularFactor 0.2 and run precheck_layout.py.

Run from the repo root:  exec(open(<repo>/models/raider-night-c/build/build_raider_night_c.py, encoding='utf-8').read())
"""
import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

WS = r"C:/Users/Bubs/.config/freebuff-desktop/local-projects/11f00a7d-e1b2-48ac-abf4-b3d0ff0f748f"
BUILD = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(WS, "skate-refs")
OUT_DIR = os.path.join(REPO, "models", "raider-night-c")
BLEND = os.path.join(OUT_DIR, "raider-night-c.blend")
GLB = os.path.join(OUT_DIR, "raider-night-c.glb")
ATLAS_SRC = os.path.join(OUT_DIR, "raider-night-c-paint.png")
ATLAS_DST = os.path.join(OUT_DIR, "raider-night-c-paint.png")
if BUILD not in sys.path:
    sys.path.insert(0, BUILD)
import importlib
for _m in ("layout", "strip_glb_extras"):
    if _m in sys.modules:
        sys.modules.pop(_m)
import layout as L  # noqa: E402
import strip_glb_extras as STRIP  # noqa: E402

ATLAS = L.ATLAS
PREFIX = "RaiderNightC"
FPS = L.FPS
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.00, 1.00, 1.00)
STEP_MID = (0.80, 0.75, 0.68)
STEP_DARK = (0.56, 0.46, 0.38)
INK_HEX = "2A1C14"

# --------------------------------------------------------------- reset ------
LOG = os.path.join(BUILD, "build.log")


def log(*a):
    txt = " ".join(str(x) for x in a)
    print(txt, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(txt + "\n")


with open(LOG, "w", encoding="utf-8") as fh:
    fh.write("start\n")
# NOTE: never call read_factory_settings() from the MCP addon: it resets the
# preferences and unloads the addon (kills the live connection). Clear the file
# with the data API instead.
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
for w in list(bpy.data.worlds)[1:]:
    bpy.data.worlds.remove(w)
scn = bpy.context.scene
scn.name = "Scene"
for o in list(scn.collection.objects):
    scn.collection.objects.unlink(o)
log("reset done: objects=%d meshes=%d mats=%d" % (len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.materials)))
scn.render.fps = FPS
scn.render.fps_base = 1.0
scn.frame_start = 0
scn.frame_end = 90
scn.unit_settings.system = "METRIC"
scn.unit_settings.scale_length = 1.0
coll = scn.collection


# ------------------------------------------------------------ materials -----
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


def make_painted_material(img):
    m = bpy.data.materials.new("mat_raider-night-c")
    m.use_nodes = True
    m.use_backface_culling = False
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


if os.path.abspath(ATLAS_SRC) != os.path.abspath(ATLAS_DST):
    shutil.copyfile(ATLAS_SRC, ATLAS_DST)
atlas_img = bpy.data.images.load(ATLAS_DST)
atlas_img.name = "TX_" + PREFIX + "_paint"
atlas_img.colorspace_settings.name = "sRGB"
atlas_img.pack()
painted_mat = make_painted_material(atlas_img)
ink_mat = make_ink_material()
log("materials ok")

# ---------------------------------------------------------------- armature ---
# Bind-pose rest metres (Blender x, y=front +Y, z=up), front -Z in the GLB via
# export_yup. Kinds: "v" spine chain (align -Y: -rx leans forward), "a"
# shoulders (align +Z), "d" hanging limbs (align +Y: +rx swings forward), "f"
# feet (align +Z: -rx points toe down).
BONES = [
    ("hips", (0.0, 0.0, 0.88), (0.0, 0.0, 0.99), None, "v"),
    ("spine", (0.0, 0.0, 0.99), (0.0, 0.005, 1.18), "hips", "v"),
    ("chest", (0.0, 0.005, 1.18), (0.0, 0.01, 1.46), "spine", "v"),
    ("neck", (0.0, 0.01, 1.47), (0.0, 0.02, 1.56), "chest", "v"),
    ("head", (0.0, 0.02, 1.56), (0.0, 0.03, 1.78), "neck", "v"),
    ("shoulder.L", (-0.06, 0.0, 1.40), (-0.22, 0.005, 1.42), "chest", "a"),
    ("upper_arm.L", (-0.27, -0.01, 1.44), (-0.30, -0.015, 1.14), "shoulder.L", "d"),
    ("lower_arm.L", (-0.30, -0.015, 1.14), (-0.30, -0.02, 0.85), "upper_arm.L", "d"),
    ("hand.L", (-0.30, -0.02, 0.85), (-0.30, -0.02, 0.77), "lower_arm.L", "d"),
    ("shoulder.R", (0.06, 0.0, 1.40), (0.22, 0.005, 1.42), "chest", "a"),
    ("upper_arm.R", (0.27, -0.01, 1.44), (0.30, -0.015, 1.14), "shoulder.R", "d"),
    ("lower_arm.R", (0.30, -0.015, 1.14), (0.30, -0.02, 0.85), "upper_arm.R", "d"),
    ("hand.R", (0.30, -0.02, 0.85), (0.30, -0.02, 0.77), "lower_arm.R", "d"),
    ("upper_leg.L", (-0.1, 0.0, 0.88), (-0.1, 0.0, 0.46), "hips", "d"),
    ("lower_leg.L", (-0.1, 0.0, 0.46), (-0.1, 0.005, 0.10), "upper_leg.L", "d"),
    ("foot.L", (-0.1, 0.005, 0.10), (-0.1, 0.15, 0.03), "lower_leg.L", "f"),
    ("upper_leg.R", (0.1, 0.0, 0.88), (0.1, 0.0, 0.46), "hips", "d"),
    ("lower_leg.R", (0.1, 0.0, 0.46), (0.1, 0.005, 0.10), "upper_leg.R", "d"),
    ("foot.R", (0.1, 0.005, 0.10), (0.1, 0.15, 0.03), "lower_leg.R", "f"),
]
CONNECTED = {"spine", "chest", "head", "lower_arm.L", "hand.L", "lower_arm.R", "hand.R",
             "lower_leg.L", "foot.L", "lower_leg.R", "foot.R"}
ROOT = bpy.data.objects.new(PREFIX + "_Root", None)
coll.objects.link(ROOT)
arm_data = bpy.data.armatures.new(PREFIX + "_Armature")
arm = bpy.data.objects.new(PREFIX + "_Armature", arm_data)
coll.objects.link(arm)
arm.parent = ROOT
arm.show_in_front = True
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
made = {}
for name, head, tail, parent, kind in BONES:
    eb = arm_data.edit_bones.new(name)
    eb.head = head
    eb.tail = tail
    if parent:
        eb.parent = made[parent]
    if kind == "v":
        eb.align_roll(Vector((0.0, -1.0, 0.0)))
    elif kind == "d":
        eb.align_roll(Vector((0.0, 1.0, 0.0)))
    else:
        eb.align_roll(Vector((0.0, 0.0, 1.0)))
    if name in CONNECTED:
        eb.use_connect = True
    made[name] = eb
bpy.ops.object.mode_set(mode="OBJECT")
assert len(arm_data.bones) == 19, len(arm_data.bones)
log("armature ok bones=%d" % len(arm_data.bones))

# ------------------------------------------------------------ geometry ------
PHASE = {4: 0.5, 6: 0.5, 8: 0.5}


def build_loft(axis, rings, n, cap="fan", p=2.0, phase=None):
    """rings: (t, cu, cv, ru, rv). Returns verts, faces, meta.
    axis 'Z': (x=cu, y=cv, z=t); 'X': (x=t, y=cu, z=cv); 'Y': (x=cu, y=t, z=cv)."""
    if phase is None:
        phase = PHASE.get(n, 0.0)
    m = len(rings)
    verts = []
    meta = []
    for k, (t, cu, cv, ru, rv) in enumerate(rings):
        for i in range(n):
            a = 2.0 * math.pi * (i + phase) / n
            c, s = math.cos(a), math.sin(a)
            if p == 2.0:
                du, dv = ru * c, rv * s
            else:
                e = 2.0 / p
                du = ru * math.copysign(abs(c) ** e, c)
                dv = rv * math.copysign(abs(s) ** e, s)
            if axis == "Z":
                verts.append((cu + du, cv + dv, t))
            elif axis == "X":
                verts.append((t, cu + du, cv + dv))
            else:
                verts.append((cu + du, t, cv + dv))
            meta.append((k, i))
    faces = []
    for k in range(m - 1):
        for i in range(n):
            a = k * n + i
            b = k * n + (i + 1) % n
            c2 = (k + 1) * n + (i + 1) % n
            d = (k + 1) * n + i
            faces.append((a, b, c2, d))

    def center(ring):
        return (sum(q[0] for q in ring) / n, sum(q[1] for q in ring) / n, sum(q[2] for q in ring) / n)

    r0 = verts[0:n]
    r1 = verts[(m - 1) * n: m * n]
    if cap == "fan":
        c0 = len(verts)
        verts.append(center(r0))
        meta.append(None)
        for i in range(n):
            faces.append((c0, (i + 1) % n, i))
        c1 = len(verts)
        verts.append(center(r1))
        meta.append(None)
        b0 = (m - 1) * n
        for i in range(n):
            faces.append((c1, b0 + i, b0 + (i + 1) % n))
    else:
        faces.append(tuple(reversed(range(0, n))))
        b0 = (m - 1) * n
        faces.append(tuple(range(b0, b0 + n)))
    return verts, faces, meta


def signed_volume(verts, faces):
    vol = 0.0
    for f in faces:
        a = verts[f[0]]
        for k in range(1, len(f) - 1):
            b, c = verts[f[k]], verts[f[k + 1]]
            vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return vol


def fit_verts(verts, center, size):
    mn = [min(v[k] for v in verts) for k in range(3)]
    mx = [max(v[k] for v in verts) for k in range(3)]
    out = []
    for v in verts:
        q = []
        for k in range(3):
            ext = mx[k] - mn[k]
            t = (v[k] - (mn[k] + mx[k]) * 0.5) / ext if ext > 1e-9 else 0.0
            q.append(center[k] + t * size[k])
        out.append(tuple(q))
    return out


def prof(kind, t):
    if kind == "sphere":
        return 0.42 + 0.58 * max(0.0, math.sin(math.pi * t)) ** 0.75
    if kind == "cyl":
        return 1.0
    if kind == "torso":
        return 0.80 + 0.20 * max(0.0, math.sin(math.pi * t)) ** 0.5
    if kind == "barrel":
        return 0.86 + 0.14 * math.sin(math.pi * t)
    if kind == "jacket":
        return 0.90 + 0.10 * max(0.0, math.sin(math.pi * t)) ** 0.5
    if kind == "pack":
        return 0.88 + 0.12 * math.sin(math.pi * t)
    if kind == "roll":
        return 0.94 + 0.06 * math.sin(math.pi * t)
    if kind == "hood":
        return 0.78 + 0.22 * max(0.0, math.sin(math.pi * t)) ** 0.40
    if kind == "thigh":
        return 0.86 + 0.16 * t + 0.06 * math.sin(math.pi * t)
    if kind == "shin":
        return 0.78 + 0.22 * t + 0.05 * math.sin(math.pi * t)
    if kind == "uarm":
        return 0.84 + 0.16 * t + 0.04 * math.sin(math.pi * t)
    if kind == "farm":
        return 0.80 + 0.18 * t + 0.03 * math.sin(math.pi * t)
    if kind == "glove":
        return 0.70 + 0.32 * max(0.0, math.sin(math.pi * t)) ** 0.75
    if kind == "boot":
        return 1.0 - 0.34 * (t ** 1.2)
    if kind == "stock":
        return 1.0 - 0.32 * t
    if kind == "box":
        return 0.96 + 0.04 * math.sin(math.pi * t)
    raise KeyError(kind)


# name -> (n, m, axis, p, cap, kind)
SIMPLE = {
    # Body (12 parts, 1852 tris; same as raider-night A)
    "Head": (10, 15, "Z", 2.2, "fan", "sphere"),
    "Neck": (13, 2, "Z", 2.0, "fan", "cyl"),
    "Torso": (10, 11, "Z", 3.4, "fan", "torso"),
    "Trousers_Waist": (10, 8, "Z", 3.4, "fan", "barrel"),
    "Thigh_L": (10, 7, "Z", 2.8, "fan", "thigh"),
    "Shin_L": (13, 5, "Z", 2.8, "fan", "shin"),
    "Boot_L": (17, 5, "Z", 3.2, "fan", "boot"),
    "Mits_L": (10, 6, "Z", 2.8, "fan", "glove"),
    # Gear_Jacket (6 parts, 828 tris)
    "Jacket_Body": (10, 16, "Z", 3.6, "fan", "jacket"),
    "Jacket_Hem": (4, 6, "Z", 8.0, "fan", "box"),
    "Jacket_Sleeve_Upper_L": (10, 6, "Z", 2.4, "fan", "uarm"),
    "Jacket_Sleeve_Fore_L": (11, 5, "Z", 2.4, "fan", "farm"),
    # Gear_Hood (5 parts, 264 tris; Hood_Crown custom cap + brim = 132)
    "Hood_Crown": (10, 6, "Z", 3.0, "fan", "hood"),
    "Hood_Collar": (4, 6, "Z", 8.0, "fan", "box"),
    "Mask_Face": (6, 3, "Z", 3.0, "fan", "box"),
    "Mask_Strap_L": (4, 3, "Z", 8.0, "fan", "box"),
    # Gear_Pack (5 parts, 352 tris)
    "Pack_Body": (10, 12, "Z", 3.6, "fan", "pack"),
    "Pack_Straps_L": (4, 4, "Z", 8.0, "fan", "box"),
    "Strap_Buckle_1": (4, 3, "Z", 8.0, "fan", "box"),
    # Gear_Rifle (5 parts, 240 tris; 216 hull + 24 detail R_Scope_Lens)
    "R_Butt_Stock": (4, 6, "Z", 8.0, "fan", "stock"),
    "R_Receiver": (4, 7, "Z", 8.0, "fan", "box"),
    "R_Scope": (8, 3, "Z", 2.0, "fan", "cyl"),
    "R_Barrel": (8, 4, "Z", 2.0, "fan", "cyl"),
    "R_Scope_Lens": (6, 2, "Z", 2.0, "fan", "cyl"),
}
ASPECT = {}


def simple_geom(name):
    n, m, axis, p, cap, kind = SIMPLE[name]
    asp = ASPECT.get(name, 1.0)
    rings = []
    for k in range(m):
        t = k / (m - 1)
        s = prof(kind, t)
        rings.append((t, 0.0, 0.0, s, s * asp))
    return build_loft(axis, rings, n, cap, p)


def target(name):
    p = L.PART_BY_NAME[name]
    size, pos = p[2], p[3]
    # spec (x, y up, z depth) -> Blender (x, -z, y)
    center = (pos[0], -pos[2], pos[1])
    size_b = (size[0], size[2], size[1])
    return center, size_b


def cap_geom():
    """Baseball cap crown (10-sided 6-ring dome) + flat front brim; 132 tris."""
    rings = []
    fs = (0.96, 1.0, 0.96, 0.84, 0.64, 0.34)
    for k, s in enumerate(fs):
        z = 0.16 + 0.84 * k / (len(fs) - 1)
        rings.append((z, 0.0, 0.0, 0.50 * s, 0.55 * s))
    v, f, meta = build_loft("Z", rings, 10, "fan", 3.0, 0.5)
    base = len(v)
    # flat front brim; root overlaps the dome front, tip projects ~4 cm
    coords = [
        (-0.46, 0.40, 0.00), (0.46, 0.40, 0.00), (0.34, 0.72, 0.00), (-0.34, 0.72, 0.00),
        (-0.46, 0.40, 0.14), (0.46, 0.40, 0.14), (0.34, 0.72, 0.14), (-0.34, 0.72, 0.14),
    ]
    v = v + coords
    meta = meta + [None] * 8
    b = base
    f = f + [
        (b + 0, b + 3, b + 2, b + 1),
        (b + 4, b + 5, b + 6, b + 7),
        (b + 0, b + 1, b + 5, b + 4),
        (b + 1, b + 2, b + 6, b + 5),
        (b + 2, b + 3, b + 7, b + 6),
        (b + 3, b + 0, b + 4, b + 7),
    ]
    return v, f, meta


# build base (non mirrored) geometries
BASE_GEOM = {}
for p in L.PARTS:
    name, mirror = p[0], p[8]
    if mirror is not None:
        continue
    if name == "Hood_Crown":
        v, f, meta = cap_geom()
    else:
        v, f, meta = simple_geom(name)
    center, size = target(name)
    v = fit_verts(v, center, size)
    vol = signed_volume(v, f)
    if vol < 0:
        f = [tuple(reversed(face)) for face in f]
    BASE_GEOM[name] = (v, f, meta)

# mirrored twins: exact X mirror of the finished L geometry
for p in L.PARTS:
    name, mirror = p[0], p[8]
    if mirror is None:
        continue
    lv, lf, _lm = BASE_GEOM[mirror]
    v = [(-x, y, z) for (x, y, z) in lv]
    f = [tuple(reversed(face)) for face in lf]
    center, size = target(name)
    v = fit_verts(v, center, size)
    BASE_GEOM[name] = (v, f, [None] * len(v))


def assign_uv(obj, name):
    me = obj.data
    rects = L.face_rects(name)  # global pixel rects (x0, y0, x1, y1) in PIL top-left px
    swap = L.UV_SWAP_BY_NAME.get(name, {})
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    uv = me.uv_layers.new(name="UVMap")
    me.uv_layers.active = uv
    uv.active_render = True
    vs = me.vertices
    xs = [v.co.x for v in vs]
    ys = [v.co.y for v in vs]
    zs = [v.co.z for v in vs]
    xmin, xmax, ymin, ymax, zmin, zmax = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    w, d, h = xmax - xmin, ymax - ymin, zmax - zmin
    for poly in me.polygons:
        nb = poly.normal
        if abs(nb.y) >= abs(nb.x) and abs(nb.y) >= abs(nb.z):
            code = "Y+" if nb.y >= 0 else "Y-"
        elif abs(nb.x) >= abs(nb.z):
            code = "X+" if nb.x >= 0 else "X-"
        else:
            code = "Z+" if nb.z >= 0 else "Z-"
        key = swap.get(code, L.AXIS_RECT[code])
        rect = rects[key]
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            x, y, z = co.x, co.y, co.z
            if code == "Y+":
                u, v = (xmax - x) / w, (zmax - z) / h
            elif code == "Y-":
                u, v = (x - xmin) / w, (zmax - z) / h
            elif code == "X-":
                u, v = (ymax - y) / d, (zmax - z) / h
            elif code == "X+":
                u, v = (y - ymin) / d, (zmax - z) / h
            elif code == "Z+":
                u, v = (x - xmin) / w, (y - ymin) / d
            else:
                u, v = (x - xmin) / w, (ymax - y) / d
            px = rect[0] + u * (rect[2] - rect[0])
            py = rect[1] + v * (rect[3] - rect[1])
            uv.data[li].uv = (px / ATLAS, 1.0 - py / ATLAS)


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


PART_OBJS = {}
for p in L.PARTS:
    name = p[0]
    verts, faces, meta = BASE_GEOM[name]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    n = SIMPLE[L.MIRROR_OF.get(name) or name][0]
    smooth = n >= 6
    for poly in me.polygons:
        poly.use_smooth = smooth
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    me.materials.append(painted_mat)
    for poly in me.polygons:
        poly.material_index = 0
    got = sum(len(poly.vertices) - 2 for poly in me.polygons)
    want = L.TRIS[name]
    assert got == want, "%s tris %d != %d" % (name, got, want)
    assign_uv(obj, name)
    cc = add_col_steps(obj)
    for bone, wgt in p[4].items():
        vg = obj.vertex_groups.new(name=bone)
        vg.add(list(range(len(me.vertices))), wgt, "REPLACE")
    PART_OBJS[name] = obj
log("parts ok n=%d faces=%d" % (len(PART_OBJS), sum(len(o.data.polygons) for o in PART_OBJS.values())))
assert sum(L.TRIS[p[0]] for p in L.PARTS) == 3536

# ------------------------------------------------------------- ink hull -----
hull_names = L.HULL_PARTS
assert len(hull_names) == 32, len(hull_names)
copies = []
for idx, nm in enumerate(hull_names):
    src = PART_OBJS[nm]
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


ink = join_objects(copies)
ink.name = PREFIX + "_ink"
ink.data.name = PREFIX + "_ink"
ime = ink.data
ime.update()
src_tris = sum(len(p.vertices) - 2 for p in ime.polygons)
src_verts = len(ime.vertices)
assert src_tris == 3512, src_tris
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
out_tris = sum(len(p.vertices) - 2 for p in ime.polygons)
unweighted = sum(1 for v in ime.vertices if len(v.groups) == 0)
log("INK src_verts=%d src_tris=%d -> verts=%d tris=%d unweighted=%d maxdisp=%.4f clamped=%d grounded=%d dropped_inner=%d"
    % (src_verts, src_tris, len(ime.vertices), out_tris, unweighted, maxdisp, clamped, grounded, len(inner)))
assert out_tris == src_tris and unweighted == 0
ink["hull_parts"] = json.dumps([[nm, L.TRIS[nm]] for nm in hull_names])
ink["audit_role"] = "ink"
ink["ink_thickness"] = L.INK_T

# armature modifiers + parenting for every mesh (painted parts + ink)
for o in list(PART_OBJS.values()) + [ink]:
    m = o.modifiers.new("Armature", "ARMATURE")
    m.object = arm
    m.use_vertex_groups = True
    o.parent = arm
    o.matrix_parent_inverse = arm.matrix_world.inverted()

# ------------------------------------------------------------- animation ----
# Base pose: standing, both arms hanging relaxed at the sides; the rifle is
# slung vertically on the right side of the pack.
BASE = {
    "hips": (0, 0, 0), "spine": (-1, 0, 0), "chest": (-1, 0, 0), "neck": (-1, 0, 0), "head": (-2, 0, 0),
    "shoulder.L": (0, 0, 0), "shoulder.R": (0, 0, 0),
    "upper_arm.L": (2, 0, 0), "upper_arm.R": (2, 0, 0),
    "lower_arm.L": (4, 0, 0), "lower_arm.R": (4, 0, 0),
    "hand.L": (0, 0, 0), "hand.R": (0, 0, 0),
    "upper_leg.L": (0, 0, 0), "upper_leg.R": (0, 0, 0),
    "lower_leg.L": (0, 0, 0), "lower_leg.R": (0, 0, 0),
    "foot.L": (0, 0, 0), "foot.R": (0, 0, 0),
}
KEYMAP = {
    "hips": "hips", "spine": "spine", "chest": "chest", "neck": "neck", "head": "head",
    "sh_l": "shoulder.L", "sh_r": "shoulder.R", "ua_l": "upper_arm.L", "ua_r": "upper_arm.R",
    "la_l": "lower_arm.L", "la_r": "lower_arm.R", "hand_l": "hand.L", "hand_r": "hand.R",
    "ul_l": "upper_leg.L", "ul_r": "upper_leg.R", "ll_l": "lower_leg.L", "ll_r": "lower_leg.R",
    "foot_l": "foot.L", "foot_r": "foot.R",
}


def merge(over):
    r = dict(BASE)
    for k, v in over.items():
        r[KEYMAP[k]] = v
    return r


def K(frame, over, loc=(0.0, 0.0, 0.0)):
    """loc = (dx, dy_front, dz_up) world offsets of the hips."""
    return (frame, merge(over), loc)


def clip_idle():
    # 90 frames = 3.0 s loop at 30 fps: breathing, torso/head sweep, arms relaxed
    keys = []
    for f in range(0, 91, 15):
        ph = 2 * math.pi * f / 90.0
        s = math.sin(ph)
        c = math.cos(ph)
        keys.append(K(f, {
            "spine": (-1.0 - 0.8 * s, 0, 0.5 * s),
            "chest": (-1.0 - 1.2 * s, 1.5 * s, 0),
            "neck": (-1.0 + 0.6 * s, 2.0 * s, 0),
            "head": (-2.0 + 1.0 * s, 4.0 * s, 0),
            "ua_l": (2.0 + 1.0 * s, 0, 0), "la_l": (4.0 + 1.5 * s, 0, 0),
            "ua_r": (2.0 + 1.0 * s, 0, 0), "la_r": (4.0 + 1.5 * s, 0, 0),
        }, (0.006 * s, 0.0, 0.003 * (c - 1))))
    return keys


def clip_walk():
    # 24 frames = 0.8 s loop, steady approach (~1.1 m/s, 0.88 m per cycle):
    # relaxed opposite arm swing, rifle remains slung on the pack
    keys = []
    for f in range(0, 25, 3):
        ph = 2 * math.pi * f / 24.0
        s = math.sin(ph)
        thL, thR = 24 * s, -24 * s
        knL = -(8 + 34 * max(0.0, -math.sin(ph - 0.5)))
        knR = -(8 + 34 * max(0.0, math.sin(ph - 0.5)))
        keys.append(K(f, {
            "spine": (-4, 0, 1.2 * s), "chest": (-3, 1.5 * s, 0), "neck": (-1, 0, 0),
            "head": (-4, -1.2 * s, 0),
            "ul_l": (thL, 0, 0), "ll_l": (knL, 0, 0), "foot_l": (7 * s, 0, 0),
            "ul_r": (thR, 0, 0), "ll_r": (knR, 0, 0), "foot_r": (-7 * s, 0, 0),
            "ua_l": (2 + 14 * s, 0, 0), "ua_r": (2 - 14 * s, 0, 0),
            "la_l": (4 + 5 * s, 0, 0), "la_r": (4 - 5 * s, 0, 0),
        }, (0.008 * s, 0.0, -0.012 - 0.012 * abs(s))))
    return keys


def clip_point():
    # aim / point-forward one-shot, no jump: wind-up 0..6, thrust 6..12,
    # point hold 12..20, settle 20..28, recover 28..44 (frames at 30 fps)
    thrust = {
        "spine": (-10, 6, 0), "chest": (-6, 8, 0), "neck": (-1, 0, 0), "head": (-2, -4, 0),
        "ua_r": (62, 0, 10), "la_r": (34, 0, 0), "hand_r": (10, 0, 0),
        "ua_l": (10, 0, 4), "la_l": (14, 0, 0),
        "ul_l": (8, 0, 0), "ll_l": (-10, 0, 0), "foot_l": (2, 0, 0),
        "ul_r": (-4, 0, 0), "ll_r": (-6, 0, 0), "foot_r": (-3, 0, 0),
    }
    push = dict(thrust)
    push.update({"spine": (-11, 6, 0), "chest": (-7, 8, 0), "ua_r": (65, 0, 10)})
    return [
        K(0, {}),
        K(6, {"spine": (-3, -3, 0), "chest": (-2, -4, 0), "head": (-2, 3, 0),
              "ua_r": (34, 0, -4), "la_r": (46, 0, 0), "hand_r": (4, 0, 0),
              "ua_l": (8, 0, 2), "la_l": (12, 0, 0),
              "ul_l": (3, 0, 0), "ll_l": (-5, 0, 0)},
          (0.0, -0.01, -0.015)),
        K(12, thrust, (0.0, 0.05, -0.030)),
        K(20, push, (0.006, 0.06, -0.035)),
        K(28, thrust, (0.004, 0.05, -0.030)),
        K(36, {"spine": (-4, 2, 0), "chest": (-2, 3, 0), "head": (-2, -1, 0),
               "ua_r": (26, 0, 4), "la_r": (26, 0, 0),
               "ua_l": (4, 0, 0), "la_l": (7, 0, 0),
               "ul_l": (2, 0, 0), "ll_l": (-3, 0, 0)},
          (0.002, 0.008, -0.008)),
        K(44, {}),
    ]


def clip_push():
    # low-key fill: 30-frame shove sway derived from Walk/Idle (no skate motion)
    keys = []
    for f in range(0, 31, 5):
        ph = 2 * math.pi * f / 30.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-4 - 1.2 * s, 0, 0.8 * s), "chest": (-3, 1.5 * s, 0),
            "head": (-4 + 0.8 * s, -0.8 * s, 0),
            "ua_l": (5 + 16 * s, 0, 0), "ua_r": (8 - 3 * s, 0, 0),
            "la_l": (8 + 6 * s, 0, 0), "la_r": (20 - 1.5 * s, 0, 0),
            "ul_l": (4 * s, 0, 0), "ll_l": (-6 - 4 * max(0.0, s), 0, 0),
            "ul_r": (-4 * s, 0, 0), "ll_r": (-6 - 4 * max(0.0, -s), 0, 0),
        }, (0.006 * s, 0.0, -0.014 + 0.006 * math.cos(ph))))
    return keys


def clip_glide():
    # low-key fill: 24-frame standing sway loop
    keys = []
    for f in range(0, 25, 6):
        ph = 2 * math.pi * f / 24.0
        s = math.sin(ph)
        c = math.cos(ph)
        keys.append(K(f, {
            "spine": (-2, 0, 1.5 * s), "chest": (-1, 1.2 * s, 0), "head": (-2, 2.0 * s, 0),
            "ua_l": (3 + 3 * s, 0, 0), "ua_r": (8 - 2 * s, 0, 0),
            "la_l": (5 + 3 * s, 0, 0), "la_r": (20 + 1.5 * s, 0, 0),
            "ul_l": (3 * s, 0, 0), "ll_l": (-4 * max(0.0, -s), 0, 0),
            "ul_r": (-3 * s, 0, 0), "ll_r": (-4 * max(0.0, s), 0, 0),
        }, (0.010 * s, 0.0, 0.004 * (c - 1))))
    return keys


def clip_ollie():
    # low-key fill: 24-frame knee dip bob loop
    keys = []
    for f in range(0, 25, 4):
        ph = 2 * math.pi * f / 24.0
        dip = max(0.0, 0.5 - 0.5 * math.cos(ph))
        keys.append(K(f, {
            "spine": (-2 - 5 * dip, 0, 0), "chest": (-1 - 3 * dip, 0, 0), "head": (-2 + 2 * dip, 0, 0),
            "ul_l": (10 * dip, 0, 0), "ll_l": (-16 * dip, 0, 0), "foot_l": (-4 * dip, 0, 0),
            "ul_r": (10 * dip, 0, 0), "ll_r": (-16 * dip, 0, 0), "foot_r": (-4 * dip, 0, 0),
            "ua_l": (3 - 4 * dip, 0, 0), "ua_r": (8 - 2 * dip, 0, 0),
            "la_l": (5 + 6 * dip, 0, 0), "la_r": (20 + 3 * dip, 0, 0),
        }, (0.0, 0.0, -0.035 * dip)))
    return keys


def clip_brake():
    # low-key fill: 24-frame lean-back sway loop
    keys = []
    for f in range(0, 25, 6):
        ph = 2 * math.pi * f / 24.0
        s = math.sin(ph)
        c = math.cos(ph)
        keys.append(K(f, {
            "spine": (3, 0, 1.0 * s), "chest": (1, 1.0 * s, 0), "head": (-1, 0, 0),
            "ul_l": (6, 0, 0), "ll_l": (-10, 0, 0), "foot_l": (4, 0, 0),
            "ul_r": (2, 0, 0), "ll_r": (-8, 0, 0), "foot_r": (3, 0, 0),
            "ua_l": (9 + 2 * s, 0, 0), "ua_r": (11 + 1.5 * s, 0, 0),
            "la_l": (12 + 2 * s, 0, 0), "la_r": (22 + 2 * s, 0, 0),
        }, (0.004 * s, 0.0, -0.020 + 0.002 * (c - 1))))
    return keys


def clip_bail():
    # low-key fill: 40-frame stumble and recover (loop-clean)
    return [
        K(0, {}),
        K(5, {"spine": (-10, 0, 4), "chest": (-7, 3, 0), "head": (-7, -3, 0),
              "ul_l": (14, 0, 0), "ll_l": (-20, 0, 0), "foot_l": (-4, 0, 0),
              "ul_r": (-6, 0, 0), "ll_r": (-10, 0, 0),
              "ua_l": (-4, 0, 0), "ua_r": (8, 0, 0),
              "la_l": (12, 0, 0), "la_r": (20, 0, 0)},
          (0.010, 0.0, -0.030)),
        K(12, {"spine": (-18, 0, 6), "chest": (-11, 4, 0), "head": (-4, -4, 0),
               "ul_l": (24, 0, 0), "ll_l": (-34, 0, 0), "foot_l": (-8, 0, 0),
               "ul_r": (6, 0, 0), "ll_r": (-22, 0, 0), "foot_r": (-6, 0, 0),
               "ua_l": (-12, 0, 0), "ua_r": (4, 0, 0),
               "la_l": (18, 0, 0), "la_r": (24, 0, 0)},
           (0.016, 0.02, -0.070)),
        K(20, {"spine": (-12, 0, 3), "chest": (-7, 2, 0), "head": (-6, -2, 0),
               "ul_l": (16, 0, 0), "ll_l": (-22, 0, 0), "foot_l": (-4, 0, 0),
               "ul_r": (2, 0, 0), "ll_r": (-14, 0, 0), "foot_r": (-2, 0, 0),
               "ua_l": (-2, 0, 0), "ua_r": (7, 0, 0),
               "la_l": (12, 0, 0), "la_r": (21, 0, 0)},
           (0.010, 0.01, -0.045)),
        K(30, {"spine": (-5, 0, 1), "chest": (-3, 0, 0), "head": (-3, 0, 0),
               "ul_l": (5, 0, 0), "ll_l": (-8, 0, 0),
               "ua_l": (2, 0, 0), "ua_r": (8, 0, 0),
               "la_l": (7, 0, 0), "la_r": (20, 0, 0)},
           (0.004, 0.0, -0.014)),
        K(40, {}),
    ]


def clip_bike():
    # low-key fill: 36-frame weight shift sway loop
    keys = []
    for f in range(0, 37, 6):
        ph = 2 * math.pi * f / 36.0
        s = math.sin(ph)
        c = math.cos(ph)
        keys.append(K(f, {
            "spine": (-3, 0, 1.2 * s), "chest": (-2, 1.2 * s, 0), "head": (-3, -1.6 * s, 0),
            "ul_l": (5 + 4 * s, 0, 0), "ll_l": (-8 - 4 * max(0.0, s), 0, 0),
            "ul_r": (5 - 4 * s, 0, 0), "ll_r": (-8 - 4 * max(0.0, -s), 0, 0),
            "ua_l": (4 + 3 * s, 0, 0), "ua_r": (8 - 2 * s, 0, 0),
            "la_l": (7 + 2 * s, 0, 0), "la_r": (20 - 1.5 * s, 0, 0),
        }, (0.006 * s, 0.0, -0.010 + 0.004 * (c - 1))))
    return keys


def clip_sit():
    # low-key fill: 30-frame breathing idle variant loop
    keys = []
    for f in range(0, 31, 6):
        ph = 2 * math.pi * f / 30.0
        s = math.sin(ph)
        c = math.cos(ph)
        keys.append(K(f, {
            "spine": (-2 - 1.0 * s, 0, 0), "chest": (-2, 0.8 * s, 0),
            "head": (-3 + 1.0 * s, 1.5 * s, 0),
            "ua_l": (4, 0, 0), "ua_r": (8, 0, 0),
            "la_l": (7 + 2 * s, 0, 0), "la_r": (20 + 1.5 * s, 0, 0),
        }, (0.0, 0.0, 0.003 * (c - 1))))
    return keys


def clip_cardrive():
    # low-key fill: 36-frame idle with slow head turns, loop-clean
    keys = []
    for f in range(0, 37, 6):
        ph = 2 * math.pi * f / 36.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-1, 0, 0), "chest": (-1, 2.0 * s, 0), "neck": (-1, 2.5 * s, 0),
            "head": (-2, 5.0 * s, 0),
            "ua_l": (3, 0, 0), "ua_r": (8, 0, 0),
            "la_l": (5 + 1.5 * s, 0, 0), "la_r": (20 + 1.0 * s, 0, 0),
        }, (0.0, 0.0, 0.0)))
    return keys


def clip_idlelook():
    turns = [0, 16, 20, 10, -12, -6, 0]
    frames = [0, 9, 18, 27, 36, 45, 54]
    keys = []
    for f, t in zip(frames, turns):
        ph = 2 * math.pi * f / 54.0
        keys.append(K(f, {
            "spine": (-1, 0, 0), "chest": (-1, 0.18 * t, 0), "neck": (-1, 0.35 * t, 0),
            "head": (-2, 0.65 * t, 0),
            "ua_l": (3 + 0.04 * t, 0, 0), "ua_r": (8 - 0.02 * t, 0, 0),
            "la_l": (5, 0, 0), "la_r": (20, 0, 0),
        }, (0.006 * math.sin(ph), 0.0, 0.0)))
    return keys


def clip_wave():
    # low-key fill: 40-frame small LEFT arm lift and return (right hand keeps
    # the flashlight), loop-clean
    return [
        K(0, {}),
        K(6, {"ua_l": (28, 0, 10), "la_l": (34, 0, 0), "hand_l": (6, 0, 0),
              "chest": (-1, -2, 0), "head": (-2, -3, 0)}, (0.004, 0, 0)),
        K(12, {"ua_l": (44, 0, 16), "la_l": (52, 0, 0), "hand_l": (10, 0, 0),
               "chest": (-1, -3, 0), "head": (-2, -4, 0)}, (0.006, 0, 0.003)),
        K(17, {"ua_l": (44, 0, 16), "la_l": (44, 0, 0), "hand_l": (-6, 0, 0),
               "chest": (-1, -3, 0), "head": (-2, -4, 0)}, (0.006, 0, 0.003)),
        K(22, {"ua_l": (44, 0, 16), "la_l": (54, 0, 0), "hand_l": (10, 0, 0),
               "chest": (-1, -3, 0), "head": (-2, -4, 0)}, (0.006, 0, 0.003)),
        K(27, {"ua_l": (42, 0, 14), "la_l": (40, 0, 0), "hand_l": (-4, 0, 0),
               "chest": (-1, -2, 0), "head": (-2, -3, 0)}, (0.004, 0, 0.002)),
        K(34, {"ua_l": (16, 0, 5), "la_l": (20, 0, 0),
               "chest": (-1, -1, 0), "head": (-2, -1, 0)}, (0.002, 0, 0)),
        K(40, {}),
    ]


def clip_victory():
    # low-key fill: 42-frame small posture lift and settle, loop-clean
    return [
        K(0, {}),
        K(8, {"spine": (2, 0, 0), "chest": (1, 0, 0), "head": (2, 0, 3),
              "ua_l": (8, 0, -4), "ua_r": (10, 0, 2),
              "la_l": (16, 0, 0), "la_r": (22, 0, 0)}, (0.0, 0.0, 0.006)),
        K(18, {"spine": (3, 0, 0), "chest": (2, 0, 0), "head": (4, 0, 5),
               "ua_l": (12, 0, -6), "ua_r": (12, 0, 3),
               "la_l": (22, 0, 0), "la_r": (26, 0, 0)}, (0.0, 0.0, 0.009)),
        K(28, {"spine": (2, 0, 0), "chest": (1, 0, 0), "head": (2, 0, 3),
               "ua_l": (8, 0, -4), "ua_r": (10, 0, 2),
               "la_l": (14, 0, 0), "la_r": (22, 0, 0)}, (0.0, 0.0, 0.004)),
        K(42, {}),
    ]


CLIPS = [
    ("Idle", clip_idle), ("Walk", clip_walk), ("SkatePush", clip_push),
    ("SkateGlide", clip_glide), ("SkateOllie", clip_ollie), ("Brake", clip_brake),
    ("Bail", clip_bail), ("BikePedal", clip_bike), ("Sit", clip_sit),
    ("CarDrive", clip_cardrive), ("IdleLook", clip_idlelook), ("EmoteWave", clip_wave),
    ("Point", clip_point), ("Victory", clip_victory),
]
ALIASES = [("SkateCruise", "SkateGlide"), ("Ollie", "SkateOllie"), ("Fall", "Bail")]


def act_fcurves(act):
    try:
        fcs = list(act.fcurves)
        if fcs:
            return fcs
    except Exception:
        pass
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out.extend(cb.fcurves)
    return out


def set_linear(act):
    n = 0
    for fc in act_fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
            n += 1
    return n


for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"
ad = arm.animation_data_create()
ACTIONS = {}
for cname, fn in CLIPS:
    keys = fn()
    act = bpy.data.actions.new(cname)
    act.use_fake_user = True
    ad.action = act
    slot = act.slots.new(id_type="OBJECT", name=arm.name)
    ad.action_slot = slot
    for frame, rots, loc in keys:
        for pb in arm.pose.bones:
            rx, ry, rz = rots[pb.name]
            pb.rotation_quaternion = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_quaternion()
            pb.keyframe_insert("rotation_quaternion", frame=frame)
        hips = arm.pose.bones["hips"]
        hips.location = (loc[0], loc[2], -loc[1])
        hips.keyframe_insert("location", frame=frame)
    nk = set_linear(act)
    ACTIONS[cname] = act
    log("CLIP %-11s keys=%d fcurves=%d kps=%d frames=%s" % (
        cname, len(keys), len(act_fcurves(act)), nk, tuple(act.frame_range)))
def eval_min_z():
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    paint_mn = 1e9
    ink_mn = 1e9
    for o in list(PART_OBJS.values()) + [ink]:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        mn = 1e9
        for v in me.vertices:
            z = (mw @ v.co).z
            if z < mn:
                mn = z
        ev.to_mesh_clear()
        if o is ink:
            ink_mn = mn
        elif mn < paint_mn:
            paint_mn = mn
    return paint_mn, ink_mn


def use_action(act):
    ad.action = act
    if hasattr(ad, "action_slot") and len(act.slots):
        ad.action_slot = act.slots[0]


def hip_y_curve(act):
    for fc in act_fcurves(act):
        if fc.data_path == 'pose.bones["hips"].location' and fc.array_index == 1:
            return fc
    raise RuntimeError("hips location y fcurve not found")


def eval_min_z_at(t):
    fl = math.floor(t)
    scn.frame_set(int(fl), subframe=float(t - fl))
    return eval_min_z()


def _densify_quarter(act, start, end):
    fcs = act_fcurves(act)
    fs = [start + i * 0.25 for i in range(int(round((end - start) / 0.25)) + 1)]
    qgroups = {}
    for fcv in fcs:
        if fcv.data_path.endswith(".rotation_quaternion"):
            qgroups.setdefault(fcv.data_path, {})[fcv.array_index] = fcv
    vals = {fcv: {f: fcv.evaluate(f) for f in fs} for fcv in fcs}
    for dp, grp in qgroups.items():
        if len(grp) == 4:
            for f in fs:
                q = [vals[grp[i]][f] for i in range(4)]
                nq = math.sqrt(sum(v * v for v in q)) or 1.0
                for i in range(4):
                    vals[grp[i]][f] = q[i] / nq
    for fcv in fcs:
        have = set(round(kp.co.x, 4) for kp in fcv.keyframe_points)
        for f in fs:
            fr = round(f, 4)
            if fr in have:
                continue
            placed = False
            for kp in fcv.keyframe_points:
                if abs(kp.co.x - f) < 1e-4:
                    kp.co.y = vals[fcv][f]
                    placed = True
                    break
            if not placed:
                fcv.keyframe_points.insert(f, vals[fcv][f], options={"FAST"})
        fcv.update()
    return fs


def _shift_hips_at(fc, f, delta):
    for kp in fc.keyframe_points:
        if abs(kp.co.x - f) < 1e-4:
            kp.co.y += delta
            kp.handle_left.y += delta
            kp.handle_right.y += delta
            fc.update()
            return True
    raise RuntimeError("hips key missing at %.2f" % f)


def shift_hip_keys(act, frames, clip):
    scn = bpy.context.scene
    use_action(act)
    fc = hip_y_curve(act)
    start, end = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    # Walk clamps the lowest ink hull point to y=0 with 0.3 mm clearance so the
    # exported glTF LINEAR (slerp) sampling stays on or above the ground.
    # Non-Walk clips keep a 1 mm ground margin (Point stays safely above y=0).
    clear = 0.0003 if clip == "Walk" else 0.0010
    if clip == "Walk":
        # Quarter-frame keys + grounding at every quarter time. Sparse keys
        # grounded only at integers let the long leg dip 2.8 mm mid-frame;
        # quarter keys with normalized quats keep glTF slerp above ground.
        fs = _densify_quarter(act, start, end)
        set_linear(act)
        for f in fs:
            pm, im = eval_min_z_at(f)
            mz = min(pm, im)
            if mz < clear - 1e-6:
                _shift_hips_at(fc, f, clear - mz)
                pm, im = eval_min_z_at(f)
                assert min(pm, im) >= clear - 5e-5, (f, pm, im)
        # final continuous audit at eighth-frame resolution
        fmin = (1e9, 1e9, 1e9, 0.0)
        probe = [round(start + i * 0.125, 4) for i in range(int(round((end - start) / 0.125)) + 1)]
        for f in probe:
            pm, im = eval_min_z_at(f)
            mz = min(pm, im)
            if mz < fmin[0]:
                fmin = (mz, pm, im, f)
        walk_half = []
        for hf in (0, 6, 12, 18, 24):
            pm, im = eval_min_z_at(float(hf))
            walk_half.append(round(min(pm, im), 5))
        return {"frames": [start, end], "min_z": round(fmin[0], 5), "paint_min_z": round(fmin[1], 5),
                "ink_min_z": round(fmin[2], 5), "worst_frame": round(fmin[3], 3),
                "walk_half_cycle_min_z": walk_half}
    # 1. correct the authored keyframes
    for f in sorted(set(int(round(kp.co.x)) for kp in fc.keyframe_points)):
        scn.frame_set(f)
        pm, im = eval_min_z()
        mz = min(pm, im)
        delta = (clear - mz) if mz < clear else 0.0
        if abs(delta) > 1e-8:
            for kp in fc.keyframe_points:
                if abs(kp.co.x - f) < 1e-6:
                    kp.co.y += delta
                    kp.handle_left.y += delta
                    kp.handle_right.y += delta
                    break
            fc.update()
    # 2. sample every frame; add a corrective hips-up key where needed
    for f in range(start, end + 1):
        scn.frame_set(f)
        pm, im = eval_min_z()
        mz = min(pm, im)
        delta = (clear - mz) if mz < clear - 1e-6 else 0.0
        if abs(delta) > 1e-9:
            val = fc.evaluate(f) + delta
            placed = False
            for kp in fc.keyframe_points:
                if abs(kp.co.x - f) < 1e-5:
                    kp.co.y = val
                    placed = True
                    break
            if not placed:
                fc.keyframe_points.insert(f, val, options={"FAST"})
            fc.update()
    set_linear(act)
    # 3. final frame-by-frame audit of the clamped clip
    fmin = (1e9, 1e9, 1e9, 0)
    for f in range(start, end + 1):
        scn.frame_set(f)
        pm, im = eval_min_z()
        mz = min(pm, im)
        if mz < fmin[0]:
            fmin = (mz, pm, im, f)
    return {"frames": [start, end], "min_z": round(fmin[0], 5), "paint_min_z": round(fmin[1], 5),
            "ink_min_z": round(fmin[2], 5), "worst_frame": fmin[3], "walk_half_cycle_min_z": []}

CLIP_REPORT = {}
for cname, fn in CLIPS:
    CLIP_REPORT[cname] = shift_hip_keys(ACTIONS[cname], None, cname)
    r = CLIP_REPORT[cname]
    log("CLIPCHECK %-11s frames=%s minZ=%.5f paint=%.5f ink=%.5f worst_f=%d%s" % (
        cname, tuple(r["frames"]), r["min_z"], r["paint_min_z"], r["ink_min_z"], r["worst_frame"],
        (" half=%s" % r["walk_half_cycle_min_z"]) if cname == "Walk" else ""))
    assert r["min_z"] >= -0.001, (cname, r)
    if cname == "Walk":
        assert all(abs(v) <= 0.002 for v in r["walk_half_cycle_min_z"]), r
    if cname == "Point":
        assert r["paint_min_z"] >= 0.0005 and r["ink_min_z"] >= 0.0005, r

use_action(ACTIONS["Idle"])
scn.frame_set(0)
for aname, src in ALIASES:
    a = ACTIONS[src].copy()
    a.name = aname
    a.use_fake_user = True
    ACTIONS[aname] = a
    log("ALIAS %-11s <- %s frames=%s" % (aname, src, tuple(a.frame_range)))
assert len(bpy.data.actions) == 17, len(bpy.data.actions)
for aname, src in ALIASES:
    CLIP_REPORT[aname] = dict(CLIP_REPORT[src])
    CLIP_REPORT[aname]["alias_of"] = src
with open(os.path.join(BUILD, "clip_check.json"), "w", encoding="utf-8") as fh:
    json.dump({"clips": CLIP_REPORT, "parts": len(L.PARTS),
               "paint_tris": sum(L.TRIS[p[0]] for p in L.PARTS)}, fh, indent=1, sort_keys=True)
ad.action = ACTIONS["Idle"]
if hasattr(ad, "action_slot") and len(ACTIONS["Idle"].slots):
    ad.action_slot = ACTIONS["Idle"].slots[0]
scn.frame_set(0)
bpy.context.view_layer.update()

# ------------------------------------------------------ audit props + save ---
scn["audit_class"] = "rider"
scn["audit_size_m"] = "0.74,0.61,1.86"
scn["audit_expected_parts"] = ",".join(p[0] for p in L.PARTS)
ROOT["rider_slug"] = "raider-night-c"
ROOT["ink_thickness"] = L.INK_T
ROOT["detail_parts"] = json.dumps([[nm, L.TRIS[nm]] for nm in L.DETAIL_PARTS])
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = arm
bpy.ops.wm.save_as_mainfile(filepath=BLEND, check_existing=False, compress=True)
log("SAVED %s %d bytes" % (BLEND, os.path.getsize(BLEND)))

# --------------------------------------------------- join groups + export ---
GROUPS = {g: [] for g in L.EXPORT_GROUPS}
for p in L.PARTS:
    GROUPS[p[1]].append(PART_OBJS[p[0]])
FINAL = {}
for g, objs in GROUPS.items():
    o = join_objects(objs)
    o.name = PREFIX + "_" + g
    o.data.name = o.name
    FINAL[g] = o
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    bb = [min(v.co[k] for v in o.data.vertices) for k in range(3)], [max(v.co[k] for v in o.data.vertices) for k in range(3)]
    log("GROUP %-14s parts=%2d tris=%4d bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (
        g, len(objs), tris, bb[0][0], bb[1][0], bb[0][1], bb[1][1], bb[0][2], bb[1][2]))
    assert tris == L.GROUP_TRIS[g], "%s tris %d != %d" % (g, tris, L.GROUP_TRIS[g])
allbb = [[min(min(v.co[k] for v in o.data.vertices) for o in FINAL.values()) for k in range(3)],
         [max(max(v.co[k] for v in o.data.vertices) for o in FINAL.values()) for k in range(3)]]
log("PAINT bbox x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (
    allbb[0][0], allbb[1][0], allbb[0][1], allbb[1][1], allbb[0][2], allbb[1][2]))
for k, (lo, hi) in enumerate(((-0.37, 0.37), (-0.42, 0.19), (0.0, 1.86))):
    assert abs(allbb[0][k] - lo) < 1e-4 and abs(allbb[1][k] - hi) < 1e-4, ("bounds", k, allbb)
ib = [min(v.co[k] for v in ink.data.vertices) for k in range(3)], [max(v.co[k] for v in ink.data.vertices) for k in range(3)]
log("INK bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f tris=%d verts=%d" % (
    ib[0][0], ib[1][0], ib[0][1], ib[1][1], ib[0][2], ib[1][2],
    sum(len(p.vertices) - 2 for p in ink.data.polygons), len(ink.data.vertices)))

bpy.ops.object.select_all(action="DESELECT")
for o in list(FINAL.values()) + [ink, arm, ROOT]:
    o.select_set(True)
bpy.context.view_layer.objects.active = arm

kw = dict(
    filepath=GLB, export_format="GLB", use_selection=True,
    export_yup=True, export_apply=True, export_animations=True,
    export_animation_mode="ACTIONS", export_anim_slide_to_zero=True,
    export_force_sampling=False, export_optimize_animation_size=True,
    export_rest_position_armature=True, export_leaf_bone=False,
    export_draco_mesh_compression_enable=False, export_meshopt_compression_enable=False,
    export_extras=True, export_skins=True, export_all_influences=False,
    export_vertex_color="ACTIVE", export_all_vertex_colors=False,
    export_image_format="AUTO", export_morph=False, export_cameras=False, export_lights=False,
)
valid = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
dropped = sorted(k for k in kw if k not in valid)
for k in dropped:
    kw.pop(k)
log("EXPORT dropped kwargs:", dropped)
bpy.ops.export_scene.gltf(**kw)
STRIP.strip(GLB)
glb_bytes = os.path.getsize(GLB)
sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest()
log("EXPORTED %s %d bytes (%.1f KB) sha256=%s" % (GLB, glb_bytes, glb_bytes / 1024.0, sha))
assert glb_bytes < 1400 * 1024, glb_bytes

# ---- exported GLB material check: painted specularFactor 0.2, ink 0 --------
with open(GLB, "rb") as fh:
    gdata = fh.read()
clen = struct.unpack("<I", gdata[12:16])[0]
gj = json.loads(gdata[20:20 + clen].decode("utf-8").rstrip("\x00 "))
gm = {m.get("name"): m for m in gj.get("materials", [])}
pm = gm.get("mat_raider-night-c", {})
im = gm.get("ink", {})
pspec = pm.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
ispec = im.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
prough = pm.get("pbrMetallicRoughness", {}).get("roughnessFactor", 0.0)
irough = im.get("pbrMetallicRoughness", {}).get("roughnessFactor", 1.0)
assert abs(pspec - 0.2) < 0.01, ("painted specularFactor", pspec)
assert abs(prough - 0.95) < 0.01, ("painted roughness", prough)
assert abs(ispec) < 1e-6, ("ink specularFactor", ispec)
assert abs(irough - 1.0) < 0.01, ("ink roughness", irough)
assert len(gj.get("meshes", [])) == 5, len(gj.get("meshes", []))
log("GLBCHECK mat_raider-night-c specularFactor=%.3f roughness=%.3f | ink specular=%.3f roughness=%.3f | meshes=%d" % (
    pspec, prough, ispec, irough, len(gj.get("meshes", []))))

pre = os.path.join(BUILD, "precheck_layout.py")
if os.path.exists(pre):
    py = shutil.which("python") or shutil.which("python3") or "python"
    pr = subprocess.run([py, pre], cwd=REPO, capture_output=True, text=True)
    for line in (pr.stdout or "").splitlines():
        log(line)
    if pr.returncode != 0:
        log("PRECHECK_STDERR", (pr.stderr or "").strip())
        raise RuntimeError("precheck_layout.py failed with exit %d" % pr.returncode)
log("BUILD_DONE")
