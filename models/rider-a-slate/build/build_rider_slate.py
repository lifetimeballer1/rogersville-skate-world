"""# fixpass1-rider-a-slate-build
Build rider-a-slate live in the open Blender window (run through MCP exec).

1. reset to an empty scene, 2. atlas material + ink material, 3. 19-bone rig,
4. 33 painted parts as lofts fitted to the exact spec AABB (mirrored twins, box UVs
into the painted 1024 tiles, 3-step Col, weights, armature modifiers),
5. ink hull from the 31 hull copies (solidify 0.012, part-ID UV, hull_parts extras),
6. 17 clips (sparse LINEAR keys, 3 aliases are copies), 7. audit props,
8. save editable .blend (33 parts + ink) to the repo, 9. join to 5 nodes, export GLB.

Run from the repo root:  exec(open(<workspace>/models/rider-a-slate-build/build_rider_slate.py, encoding='utf-8').read())
"""
import json
import math
import os
import shutil
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

_cands = []
if "__file__" in globals():
    _cands.append(os.path.dirname(os.path.abspath(__file__)))
_cands.append(os.path.join(os.getcwd(), "models", "rider-a-slate", "build"))
_cands.append(os.path.join(os.getcwd(), "skate-refs", "models", "rider-a-slate", "build"))
BUILD = next((p for p in _cands if os.path.isfile(os.path.join(p, "layout.py"))), None)
if BUILD is None:
    raise RuntimeError("rider-a-slate build folder not found; run from the repo worktree root")
REPO = os.path.abspath(os.path.join(BUILD, "..", "..", ".."))
OUT_DIR = os.path.join(REPO, "models", "rider-a-slate")
BLEND = os.path.join(OUT_DIR, "rider-a-slate.blend")
GLB = os.path.join(OUT_DIR, "rider-a-slate.glb")
ATLAS_SRC = os.path.join(OUT_DIR, "rider-a-slate-paint.png")
ATLAS_DST = os.path.join(OUT_DIR, "rider-a-slate-paint.png")
if BUILD not in sys.path:
    sys.path.insert(0, BUILD)
import importlib
if "layout" in sys.modules:
    sys.modules.pop("layout")
import layout as L  # noqa: E402

ATLAS = L.ATLAS
PREFIX = "RiderASlate"
FPS = 30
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
    m = bpy.data.materials.new("mat_rider-a-slate")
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
BONES = [
    ("hips", (0, 0, 0.92), (0, 0, 1.04), None, "v"),
    ("spine", (0, 0, 1.04), (0, 0, 1.20), "hips", "v"),
    ("chest", (0, 0, 1.20), (0, 0, 1.40), "spine", "v"),
    ("neck", (0, 0, 1.42), (0, 0, 1.52), "chest", "v"),
    ("head", (0, 0, 1.52), (0, 0, 1.74), "neck", "v"),
    ("shoulder.L", (-0.05, 0, 1.40), (-0.21, 0, 1.38), "chest", "a"),
    ("upper_arm.L", (-0.21, 0, 1.38), (-0.52, 0, 1.38), "shoulder.L", "a"),
    ("lower_arm.L", (-0.52, 0, 1.38), (-0.76, 0, 1.38), "upper_arm.L", "a"),
    ("hand.L", (-0.76, 0, 1.38), (-0.875, 0, 1.38), "lower_arm.L", "a"),
    ("shoulder.R", (0.05, 0, 1.40), (0.21, 0, 1.38), "chest", "a"),
    ("upper_arm.R", (0.21, 0, 1.38), (0.52, 0, 1.38), "shoulder.R", "a"),
    ("lower_arm.R", (0.52, 0, 1.38), (0.76, 0, 1.38), "upper_arm.R", "a"),
    ("hand.R", (0.76, 0, 1.38), (0.875, 0, 1.38), "lower_arm.R", "a"),
    ("upper_leg.L", (-0.095, 0, 0.94), (-0.095, 0, 0.52), "hips", "l"),
    ("lower_leg.L", (-0.095, 0, 0.52), (-0.095, 0, 0.14), "upper_leg.L", "l"),
    ("foot.L", (-0.095, 0, 0.14), (-0.095, 0.17, 0.03), "lower_leg.L", "f"),
    ("upper_leg.R", (0.095, 0, 0.94), (0.095, 0, 0.52), "hips", "l"),
    ("lower_leg.R", (0.095, 0, 0.52), (0.095, 0, 0.14), "upper_leg.R", "l"),
    ("foot.R", (0.095, 0, 0.14), (0.095, 0.17, 0.03), "lower_leg.R", "f"),
]
CONNECTED = {"spine", "chest", "head", "upper_arm.L", "lower_arm.L", "hand.L",
             "upper_arm.R", "lower_arm.R", "hand.R", "lower_leg.L", "foot.L",
             "lower_leg.R", "foot.R"}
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
        eb.align_roll(Vector((0, -1, 0)))
    elif kind == "f":
        eb.align_roll(Vector((0, 0, 1)))
    else:
        eb.align_roll(Vector((0, 0, 1)))
    if name in CONNECTED:
        eb.use_connect = True
    made[name] = eb
bpy.ops.object.mode_set(mode="OBJECT")
assert len(arm_data.bones) == 19, len(arm_data.bones)
log("armature ok bones=%d" % len(arm_data.bones))

# ------------------------------------------------------------ geometry ------
PHASE = {4: 0.5, 6: 0.5, 8: 0.5}


def loft(rings, n, cap, phase=None, p=2.0):
    """rings: list of (t, cu, cv, ru, rv). axis fixed by caller closure."""
    raise NotImplementedError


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
    if kind == "torso":
        return 0.80 + 0.20 * max(0.0, math.sin(math.pi * t)) ** 0.5
    if kind == "barrel":
        return 0.86 + 0.14 * math.sin(math.pi * t)
    if kind == "jacket":
        s = 0.84 + 0.16 * max(0.0, math.sin(math.pi * t)) ** 0.45
        if t < 0.06:
            s = 0.92
        return s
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
    if kind == "shoe":
        return 0.80 + 0.20 * max(0.0, math.sin(math.pi * t)) ** 0.7 + 0.06 * t
    if kind == "crown":
        return 1.0 - 0.28 * t ** 1.5
    if kind == "pack":
        return 0.88 + 0.12 * math.sin(math.pi * t)
    if kind == "pocket":
        return 0.92 + 0.08 * math.sin(math.pi * t)
    if kind == "roll":
        return 0.94 + 0.06 * math.sin(math.pi * t)
    if kind == "ant":
        return 1.0 - 0.48 * t
    if kind == "box":
        return 0.96 + 0.04 * math.sin(math.pi * t)
    raise KeyError(kind)


# name -> (n, m, axis, p, cap, kind, ru/rv_aspect_mode)
# cross-section radii: ru=1.0, rv = aspect (depth/width for Z parts, y/z for X, x/z for Y)
# For Z parts ru is x half-width and rv is depth half-width; both scaled by prof.
SIMPLE = {
    "Head": (10, 16, "Z", 2.2, "fan", "sphere"),
    "Neck": (8, 3, "Z", 2.0, "fan", "barrel"),
    "Torso_Shirt": (10, 13, "Z", 3.4, "fan", "torso"),
    "Jacket_Body": (10, 20, "Z", 3.6, "fan", "jacket"),
    "Jacket_Collar": (4, 4, "Z", 8.0, "fan", "box"),
    "Jacket_Rust_Panel_L": (4, 4, "Z", 8.0, "fan", "box"),
    "Sleeve_Upper_L": (10, 6, "X", 2.4, "fan", "uarm"),
    "Sleeve_Fore_L": (10, 6, "X", 2.4, "fan", "farm"),
    "Glove_L": (10, 10, "X", 2.8, "fan", "glove"),
    "Jeans_Waist": (8, 10, "Z", 3.4, "fan", "barrel"),
    "Jeans_Thigh_L": (11, 7, "Z", 2.8, "ngon", "thigh"),
    "Jeans_Shin_L": (11, 7, "Z", 2.8, "ngon", "shin"),
    "Sneaker_L": (10, 10, "Y", 3.0, "fan", "shoe"),
    "Cap_Crown": (10, 6, "Z", 3.0, "fan", "crown"),
    "Cap_Brim": (8, 2, "Y", 4.0, "fan", "box"),
    "Pack_Body": (10, 13, "Z", 3.2, "fan", "pack"),
    "Pack_Pocket": (10, 3, "Z", 3.4, "fan", "pocket"),
    "Pack_Webbing": (4, 6, "Z", 8.0, "fan", "box"),
    "Pack_Straps_L": (4, 4, "Y", 8.0, "fan", "box"),
    "Blanket_Roll": (12, 3, "X", 2.0, "fan", "roll"),
    "Radio_Body": (4, 4, "Z", 8.0, "fan", "box"),
    "Radio_Antenna": (4, 2, "Z", 8.0, "fan", "ant"),
    "Radio_Speaker": (4, 2, "Z", 8.0, "ngon", "box"),
    "Radio_Clip": (4, 2, "Z", 8.0, "fan", "box"),
}
# aspect (rv/ru) so the un-fitted shape has sensible proportions (fit normalizes anyway)
ASPECT = {"Sleeve_Upper_L": 0.9, "Sleeve_Fore_L": 1.0, "Glove_L": 0.85, "Blanket_Roll": 1.0,
          "Cap_Brim": 1.0, "Sneaker_L": 0.9, "Pack_Straps_L": 0.8, "Head": 1.0}


def simple_geom(name):
    n, m, axis, p, cap, kind = SIMPLE[name]
    asp = ASPECT.get(name, 1.0)
    rings = []
    for k in range(m):
        t = k / (m - 1)
        s = prof(kind, t)
        rings.append((t, 0.0, 0.0, s, s * asp))
    return build_loft(axis, rings, n, cap, p)


def hair_geom():
    lobes = [
        (-0.080, 0.030, 0.022, 0.050, 1.660, 1.750),
        (0.080, 0.030, 0.022, 0.050, 1.660, 1.750),
        (0.000, -0.045, 0.042, 0.030, 1.650, 1.750),
        (-0.048, -0.035, 0.032, 0.038, 1.655, 1.750),
        (0.048, -0.035, 0.032, 0.038, 1.660, 1.750),
    ]
    verts, faces, meta = [], [], []
    for cx, cy, rx, ry, z0, z1 in lobes:
        rings = [(z0, cx, cy, rx * 0.5, ry * 0.5), (z1, cx, cy, rx, ry)]
        lv, lf, lm = build_loft("Z", rings, 6, "fan", 2.0)
        base = len(verts)
        verts.extend(lv)
        meta.extend([None] * len(lv))
        faces.extend([tuple(base + i for i in f) for f in lf])
    return verts, faces, meta


def target(name):
    p = L.PART_BY_NAME[name]
    size, pos = p[2], p[3]
    # spec (x, y up, z depth) -> Blender (x, -z, y)
    center = (pos[0], -pos[2], pos[1])
    size_b = (size[0], size[2], size[1])
    return center, size_b


# build base (non mirrored) geometries
BASE_GEOM = {}
for p in L.PARTS:
    name, mirror = p[0], p[8]
    if mirror is not None:
        continue
    if name == "Hair":
        v, f, meta = hair_geom()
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


def axis_mode(normal):
    ax = max(range(3), key=lambda k: abs(normal[k]))
    if ax == 0:
        return "X+", normal[0] >= 0
    if ax == 1:
        return "Y+", normal[1] >= 0
    return "Z+", normal[2] >= 0


def mode_key(mode, pos):
    return ("X+" if pos else "X-") if mode == "X+" else (("Y+" if pos else "Y-") if mode == "Y+" else ("Z+" if pos else "Z-"))


def assign_uv(obj, name, meta):
    me = obj.data
    preset = L.PRESET_BY_NAME[name]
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
    n = SIMPLE.get(name, (10,))[0] if name != "Hair" else 6
    for poly in me.polygons:
        nb = poly.normal
        if name == "Blanket_Roll" and abs(nb.x) < 0.5:
            rect = rects["front"]
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                co = vs[vi].co
                mt = meta[vi] if meta and vi < len(meta) else None
                u = (co.x - xmin) / w if w > 1e-9 else 0.5
                if mt is None:
                    vfrac = 0.5
                else:
                    vfrac = ((mt[1] / float(n)) + 0.25) % 1.0
                px = rect[0] + u * (rect[2] - rect[0])
                py = rect[1] + vfrac * (rect[3] - rect[1])
                uv.data[li].uv = (px / ATLAS, 1.0 - py / ATLAS)
            continue
        mode = "Y+" if abs(nb.y) >= abs(nb.x) and abs(nb.y) >= abs(nb.z) else ("X+" if abs(nb.x) >= abs(nb.z) else "Z+")
        if mode == "Y+":
            code = "Y+" if nb.y >= 0 else "Y-"
        elif mode == "X+":
            code = "X+" if nb.x >= 0 else "X-"
        else:
            code = "Z+" if nb.z >= 0 else "Z-"
        key = L.AXIS_RECT[code]
        if code in swap:
            key = swap[code]
        rect = rects[key]
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            x, y, z = co.x, co.y, co.z
            if preset == "limbX":
                if code == "Y+":
                    u, v = (x - xmin) / w, (zmax - z) / h
                elif code == "Y-":
                    u, v = (x - xmin) / w, (zmax - z) / h
                else:  # X caps
                    u, v = (y - ymin) / d, (zmax - z) / h
            elif preset == "shoe":
                if code in ("X+", "X-"):
                    u, v = (y - ymin) / d, (zmax - z) / h
                elif code == "Z+":
                    u, v = (x - xmin) / w, (ymax - y) / d
                elif code == "Z-":
                    u, v = (x - xmin) / w, (y - ymin) / d
                elif code == "Y+":
                    u, v = (xmax - x) / w, (zmax - z) / h
                else:
                    u, v = (x - xmin) / w, (zmax - z) / h
            else:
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
    n = SIMPLE.get(name, (10,))[0] if name != "Hair" else 6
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
    assign_uv(obj, name, meta)
    cc = add_col_steps(obj)
    for bone, wgt in p[4].items():
        vg = obj.vertex_groups.new(name=bone)
        vg.add(list(range(len(me.vertices))), wgt, "REPLACE")
    PART_OBJS[name] = obj
log("parts ok n=%d faces=%d" % (len(PART_OBJS), sum(len(o.data.polygons) for o in PART_OBJS.values())))

# ------------------------------------------------------------- ink hull -----
hull_names = L.HULL_PARTS
assert len(hull_names) == 31, len(hull_names)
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
assert src_tris == 3988, src_tris
mod = ink.modifiers.new("InkShell", "SOLIDIFY")
mod.thickness = 0.012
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
cap = 2.5 * 0.012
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
    if ime.vertices[src_verts + i].co.z > 1.810:
        ime.vertices[src_verts + i].co.z = 1.810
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

# armature modifiers + parenting for every mesh (painted parts + ink)
for o in list(PART_OBJS.values()) + [ink]:
    m = o.modifiers.new("Armature", "ARMATURE")
    m.object = arm
    m.use_vertex_groups = True
    o.parent = arm
    o.matrix_parent_inverse = arm.matrix_world.inverted()

# ------------------------------------------------------------- animation ----
BASE = {
    "hips": (0, 0, 0), "spine": (0, 0, 0), "chest": (0, 0, 0), "neck": (0, 0, 0), "head": (0, 0, 0),
    "shoulder.L": (0, 0, 0), "shoulder.R": (0, 0, 0),
    "upper_arm.L": (-74, -4, 0), "upper_arm.R": (-74, 4, 0),
    "lower_arm.L": (0, 0, -14), "lower_arm.R": (0, 0, 14),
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


def clip_glide(sway=0.0):
    return merge({
        "hips": (0, 0, 0), "spine": (-9, 0, 0), "chest": (-3, 4 * sway, 0), "head": (4, 0, 0),
        "ul_l": (22, 0, 0), "ll_l": (-28, 0, 0), "foot_l": (3, 0, 0),
        "ul_r": (8, 0, 0), "ll_r": (-34, 0, 0), "foot_r": (0, 0, 0),
        "ua_l": (-62, -24 + 5 * sway, 0), "ua_r": (-62, 24 + 5 * sway, 0),
        "la_l": (0, 0, -28), "la_r": (0, 0, 28),
    })


def K(frame, over, loc=(0.0, 0.0, 0.0)):
    """loc = (dx, dy_front, dz_up) world offsets of the hips."""
    return (frame, merge(over), loc)


def clip_idle():
    keys = []
    for f in range(0, 49, 12):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "chest": (-1.5 * s, 0, 0), "spine": (-1.0 * s, 0, 0), "head": (2.0 * s, 0, 0),
            "ua_l": (-74, -4 - 2 * s, 0), "ua_r": (-74, 4 + 2 * s, 0),
            "la_l": (0, 0, -14 - 3 * s), "la_r": (0, 0, 14 + 3 * s),
        }, (0.0, 0.0, 0.006 * s)))
    return keys


def clip_walk():
    keys = []
    for f in range(0, 49, 4):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        thL, thR = 26 * s, -26 * s
        knL = -(10 + 30 * max(0.0, -math.sin(ph - 0.5)))
        knR = -(10 + 30 * max(0.0, math.sin(ph - 0.5)))
        keys.append(K(f, {
            "spine": (-6, 0, 0), "chest": (-2, 0, 0), "head": (3, 0, 0),
            "ul_l": (thL, 0, 0), "ll_l": (knL, 0, 0), "foot_l": (6 * s, 0, 0),
            "ul_r": (thR, 0, 0), "ll_r": (knR, 0, 0), "foot_r": (-6 * s, 0, 0),
            "ua_l": (-72, 20 * s, 0), "ua_r": (-72, 20 * s, 0),
            "la_l": (0, 0, -18 - 8 * s), "la_r": (0, 0, 18 + 8 * s),
        }, (0.0, 0.0, -0.014 - 0.018 * abs(s))))
    return keys


def clip_push():
    keys = []
    for f in range(0, 49, 4):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-10 - 4 * s, 0, 0), "chest": (-4, 5 * s, 0), "head": (5, 0, 0),
            "ul_l": (24, 0, 0), "ll_l": (-26, 0, 0), "foot_l": (4, 0, 0),
            "ul_r": (-4 - 22 * s, 0, 0), "ll_r": (-14 - 40 * max(0.0, -s), 0, 0),
            "foot_r": (-8 * max(0.0, -s), 0, 0),
            "ua_l": (-66, -12 + 6 * s, 0), "ua_r": (-66, 10 - 5 * s, 0),
            "la_l": (0, 0, -28), "la_r": (0, 0, 28),
        }, (-0.015, 0.0, -0.07 - 0.02 * abs(s))))
    return keys


def clip_glide():
    keys = []
    for f in (0, 8, 16, 24):
        ph = 2 * math.pi * f / 24.0
        s = math.sin(ph)
        c = math.cos(ph)
        keys.append(K(f, {
            "spine": (-9, 0, 0), "chest": (-3, 4 * s, 0), "head": (4, 0, 0),
            "ul_l": (22, 0, 0), "ll_l": (-28, 0, 0), "foot_l": (3, 0, 0),
            "ul_r": (8, 0, 0), "ll_r": (-34, 0, 0),
            "ua_l": (-62, -24 - 6 * s, 0), "ua_r": (-62, 24 - 6 * s, 0),
            "la_l": (0, 0, -28), "la_r": (0, 0, 28),
        }, (0.012 * s, 0.0, -0.075 + 0.008 * c)))
    return keys


def clip_ollie():
    return [
        K(0, {"spine": (-9, 0, 0), "chest": (-3, 0, 0), "head": (4, 0, 0),
              "ul_l": (22, 0, 0), "ll_l": (-28, 0, 0), "foot_l": (3, 0, 0),
              "ul_r": (8, 0, 0), "ll_r": (-34, 0, 0),
              "ua_l": (-62, -24, 0), "ua_r": (-62, 24, 0), "la_l": (0, 0, -28), "la_r": (0, 0, 28)},
          (0, 0, -0.075)),
        K(4, {"spine": (-24, 0, 0), "chest": (-10, 0, 0), "head": (12, 0, 0),
              "ul_l": (46, 0, 0), "ll_l": (-72, 0, 0), "foot_l": (16, 0, 0),
              "ul_r": (34, 0, 0), "ll_r": (-74, 0, 0), "foot_r": (12, 0, 0),
              "ua_l": (-72, 18, 0), "ua_r": (-72, -14, 0), "la_l": (0, 0, -20), "la_r": (0, 0, 20)},
          (0, 0.02, -0.17)),
        K(9, {"spine": (-6, 0, 0), "chest": (-2, 0, 0), "head": (6, 0, 0),
              "ul_l": (14, 0, 0), "ll_l": (-16, 0, 0), "foot_l": (-18, 0, 0),
              "ul_r": (2, 0, 0), "ll_r": (-22, 0, 0), "foot_r": (-14, 0, 0),
              "ua_l": (-38, -10, 0), "ua_r": (-38, 10, 0), "la_l": (0, 0, -22), "la_r": (0, 0, 22)},
          (0, 0, 0.10)),
        K(14, {"spine": (-12, 0, 0), "chest": (-4, 0, 0), "head": (4, 0, 0),
               "ul_l": (36, 0, 0), "ll_l": (-58, 0, 0), "foot_l": (-6, 0, 0),
               "ul_r": (22, 0, 0), "ll_r": (-64, 0, 0), "foot_r": (-4, 0, 0),
               "ua_l": (-50, -20, 0), "ua_r": (-50, 20, 0), "la_l": (0, 0, -34), "la_r": (0, 0, 34)},
          (0, 0, 0.24)),
        K(19, {"spine": (-22, 0, 0), "chest": (-8, 0, 0), "head": (10, 0, 0),
               "ul_l": (44, 0, 0), "ll_l": (-70, 0, 0), "foot_l": (14, 0, 0),
               "ul_r": (30, 0, 0), "ll_r": (-70, 0, 0), "foot_r": (10, 0, 0),
               "ua_l": (-64, -12, 0), "ua_r": (-64, 12, 0), "la_l": (0, 0, -24), "la_r": (0, 0, 24)},
          (0, 0, -0.15)),
        K(24, {"spine": (-9, 0, 0), "chest": (-3, 0, 0), "head": (4, 0, 0),
               "ul_l": (22, 0, 0), "ll_l": (-28, 0, 0), "foot_l": (3, 0, 0),
               "ul_r": (8, 0, 0), "ll_r": (-34, 0, 0),
               "ua_l": (-62, -24, 0), "ua_r": (-62, 24, 0), "la_l": (0, 0, -28), "la_r": (0, 0, 28)},
          (0, 0, -0.075)),
    ]


def clip_brake():
    keys = []
    for f in range(0, 25, 6):
        ph = 2 * math.pi * f / 24.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (8, 0, 0), "chest": (4 + 2 * s, 5 * s, 0), "head": (2, 0, 0),
            "ul_l": (30, 0, 0), "ll_l": (-42, 0, 0), "foot_l": (6, 0, 0),
            "ul_r": (14, 0, 0), "ll_r": (-34, 0, 0),
            "ua_l": (-56, -34 - 4 * s, 0), "ua_r": (-56, 34 - 4 * s, 0),
            "la_l": (0, 0, -24), "la_r": (0, 0, 24),
        }, (0.015 * s, 0.0, -0.11)))
    return keys


def clip_bail():
    return [
        K(0, {"spine": (-9, 0, 0), "chest": (-3, 0, 0),
              "ul_l": (22, 0, 0), "ll_l": (-28, 0, 0), "foot_l": (3, 0, 0),
              "ul_r": (8, 0, 0), "ll_r": (-34, 0, 0),
              "ua_l": (-62, -24, 0), "ua_r": (-62, 24, 0), "la_l": (0, 0, -28), "la_r": (0, 0, 28)},
          (0, 0, -0.075)),
        K(5, {"spine": (-26, 0, 0), "chest": (-12, 0, 0), "head": (10, 0, 0),
              "ul_l": (30, 0, 0), "ll_l": (-40, 0, 0), "ul_r": (10, 0, 0), "ll_r": (-30, 0, 0),
              "ua_l": (-40, -40, 0), "ua_r": (-30, 55, 0), "la_l": (0, 0, -20), "la_r": (0, 0, 30)},
          (0, 0.03, -0.07)),
        K(10, {"spine": (-12, 0, 0), "chest": (-4, 0, 0), "head": (8, 0, 0),
               "ul_l": (55, 0, 0), "ll_l": (-50, 0, 0), "ul_r": (35, 0, 0), "ll_r": (-60, 0, 0),
               "ua_l": (-20, 10, 0), "ua_r": (-15, -15, 0), "la_l": (0, 0, -16), "la_r": (0, 0, 16)},
          (0, 0.04, -0.22)),
        K(16, {"spine": (10, 0, 0), "chest": (4, 0, 0), "head": (6, 0, 0),
               "ul_l": (78, 0, 0), "ll_l": (-32, 0, 0), "foot_l": (6, 0, 0),
               "ul_r": (70, 0, 0), "ll_r": (-44, 0, 0),
               "ua_l": (-48, 26, 0), "ua_r": (-52, 10, 0), "la_l": (0, 0, -14), "la_r": (0, 0, 10)},
          (0, 0, -0.40)),
        K(22, {"spine": (16, 0, 0), "chest": (6, 0, 0), "head": (10, 0, 0),
               "ul_l": (84, 0, 0), "ll_l": (-34, 0, 0), "foot_l": (6, 0, 0),
               "ul_r": (78, 0, 0), "ll_r": (-40, 0, 0), "foot_r": (-8, 0, 0),
               "ua_l": (-58, 30, 0), "ua_r": (-56, 8, 0), "la_l": (0, 0, -10), "la_r": (0, 0, 8)},
          (0.02, 0, -0.50)),
        K(29, {"spine": (15, 0, 0), "chest": (5, 0, 0), "head": (9, 0, 0),
               "ul_l": (84, 0, 0), "ll_l": (-34, 0, 0), "foot_l": (6, 0, 0),
               "ul_r": (78, 0, 0), "ll_r": (-40, 0, 0), "foot_r": (-8, 0, 0),
               "ua_l": (-58, 30, 0), "ua_r": (-56, 8, 0), "la_l": (0, 0, -10), "la_r": (0, 0, 8)},
          (0.02, 0, -0.492)),
        K(36, {"spine": (16, 0, 0), "chest": (6, 0, 0), "head": (10, 0, 0),
               "ul_l": (84, 0, 0), "ll_l": (-34, 0, 0), "foot_l": (6, 0, 0),
               "ul_r": (78, 0, 0), "ll_r": (-40, 0, 0), "foot_r": (-8, 0, 0),
               "ua_l": (-58, 30, 0), "ua_r": (-56, 8, 0), "la_l": (0, 0, -10), "la_r": (0, 0, 8)},
          (0.02, 0, -0.50)),
    ]


def clip_bike():
    keys = []
    for f in range(0, 49, 6):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-16, 0, 0), "chest": (-6, 3 * s, 0), "head": (14, 0, 0),
            "ul_l": (62 + 14 * s, 0, 0), "ll_l": (-80 - 14 * math.sin(ph + 0.8), 0, 0),
            "foot_l": (6 + 10 * math.sin(ph + 0.5), 0, 0),
            "ul_r": (62 + 14 * math.sin(ph + math.pi), 0, 0),
            "ll_r": (-80 - 14 * math.sin(ph + math.pi + 0.8), 0, 0),
            "foot_r": (6 + 10 * math.sin(ph + math.pi + 0.5), 0, 0),
            "ua_l": (-52, -52, 0), "ua_r": (-52, 52, 0),
            "la_l": (0, 0, -48), "la_r": (0, 0, 48),
        }, (0.008 * s, 0.0, -0.31)))
    return keys


def clip_cardrive():
    keys = []
    head_turn = [0, 14, 0, -12, 0]
    for i, f in enumerate((0, 12, 24, 36, 48)):
        ht = head_turn[i]
        keys.append(K(f, {
            "spine": (-5, 0, 0), "chest": (0, ht * 0.25, 0), "neck": (0, ht * 0.35, 0), "head": (0, ht, 0),
            "ul_l": (72, 0, 0), "ll_l": (-66, 0, 0), "foot_l": (8, 0, 0),
            "ul_r": (72, 0, 0), "ll_r": (-66, 0, 0), "foot_r": (8, 0, 0),
            "ua_l": (-54, -44, 0), "ua_r": (-54, 44, 0),
            "la_l": (0, 0, -40 - (5 if i == 1 else -4 if i == 3 else 0)),
            "la_r": (0, 0, 40 + (5 if i == 1 else -4 if i == 3 else 0)),
        }, (0.0, 0.0, -0.30)))
    return keys


def clip_sit():
    keys = []
    for i, f in enumerate((0, 12, 24, 36, 48)):
        br = math.sin(2 * math.pi * f / 48.0)
        keys.append(K(f, {
            "spine": (-3, 0, 0), "chest": (1 + 1.5 * br, 0, 0), "head": (-1 - 1.5 * br, 0, 0),
            "ul_l": (80, 0, 0), "ll_l": (-78, 0, 0), "foot_l": (4, 0, 0),
            "ul_r": (80, 0, 0), "ll_r": (-78, 0, 0), "foot_r": (4, 0, 0),
            "ua_l": (-62, -22, 0), "ua_r": (-62, 22, 0),
            "la_l": (0, 0, -46), "la_r": (0, 0, 46),
        }, (0.0, 0.0, -0.38 + 0.004 * br)))
    return keys


def clip_idlelook():
    turns = [0, 18, 26, 22, -10, -4, 0]
    frames = [0, 8, 16, 24, 32, 40, 48]
    keys = []
    for f, t in zip(frames, turns):
        ph = 2 * math.pi * f / 48.0
        keys.append(K(f, {
            "neck": (-1, t * 0.35, 0), "head": (-1, t * 0.65, 0),
            "chest": (-1, t * 0.15, 0),
            "spine": (-2, 0, 0),
            "ua_l": (-74, -4, 0), "ua_r": (-74, 4, 0),
            "la_l": (0, 0, -14), "la_r": (0, 0, 14),
        }, (0.012 * math.sin(ph), 0.0, 0.004 * math.sin(ph))))
    return keys


def clip_wave():
    return [
        K(0, {}),
        K(4, {"ua_r": (-48, 8, 0), "la_r": (55, 0, 10), "hand_r": (10, 0, 0), "head": (-2, 4, 0)}, (0, 0, -0.004)),
        K(8, {"ua_r": (-14, 10, 0), "la_r": (88, 0, 0), "head": (-2, 6, 0), "chest": (0, -5, 0)}, (0.008, 0, 0.004)),
        K(11, {"ua_r": (-14, 10, 0), "la_r": (80, 0, 0), "hand_r": (0, 0, 22), "head": (-2, 6, 0), "chest": (0, -5, 0)}, (0.008, 0, 0.004)),
        K(14, {"ua_r": (-14, 10, 0), "la_r": (92, 0, 0), "hand_r": (0, 0, -18), "head": (-2, 6, 0), "chest": (0, -5, 0)}, (0.008, 0, 0.004)),
        K(17, {"ua_r": (-14, 10, 0), "la_r": (80, 0, 0), "hand_r": (0, 0, 20), "head": (-2, 6, 0), "chest": (0, -5, 0)}, (0.008, 0, 0.004)),
        K(20, {"ua_r": (-14, 10, 0), "la_r": (92, 0, 0), "hand_r": (0, 0, -16), "head": (-2, 6, 0), "chest": (0, -5, 0)}, (0.008, 0, 0.004)),
        K(23, {"ua_r": (-14, 10, 0), "la_r": (82, 0, 0), "hand_r": (0, 0, 18), "head": (-2, 6, 0), "chest": (0, -5, 0)}, (0.008, 0, 0.004)),
        K(26, {"ua_r": (-14, 10, 0), "la_r": (90, 0, 0), "head": (-2, 5, 0), "chest": (0, -4, 0)}, (0.008, 0, 0.004)),
        K(30, {"ua_r": (-46, 8, 0), "la_r": (50, 0, 8), "head": (-1, 2, 0)}, (0.004, 0, 0)),
        K(36, {}),
    ]


def clip_point():
    return [
        K(0, {}),
        K(5, {"ua_r": (-40, 60, 0), "la_r": (0, 0, 10), "chest": (0, 4, 0), "head": (0, 4, 0)}, (0, 0, -0.004)),
        K(10, {"ua_r": (-72, 84, 0), "chest": (0, 6, 0), "neck": (0, 3, 0), "head": (0, 5, 0), "spine": (-3, 0, 0)}, (0, 0, 0)),
        K(16, {"ua_r": (-72, 82, 0), "chest": (0, 6, 0), "neck": (0, 3, 0), "head": (0, 5, 0), "spine": (-3, 0, 0)}, (0.004, 0, 0)),
        K(22, {"ua_r": (-72, 85, 0), "chest": (0, 6, 0), "neck": (0, 3, 0), "head": (0, 5, 0), "spine": (-3, 0, 0)}, (0, 0, 0)),
        K(27, {"ua_r": (-55, 55, 0), "la_r": (0, 0, 8), "chest": (0, 3, 0), "head": (0, 2, 0)}, (0, 0, -0.004)),
        K(32, {"ua_r": (-70, 18, 0)}, (0, 0, -0.006)),
        K(36, {}),
    ]


def clip_victory():
    return [
        K(0, {}),
        K(6, {"spine": (-12, 0, 0), "chest": (-4, 0, 0), "head": (6, 0, 0),
              "ul_l": (26, 0, 0), "ll_l": (-42, 0, 0), "ul_r": (26, 0, 0), "ll_r": (-42, 0, 0),
              "ua_l": (-66, 10, 0), "ua_r": (-66, -10, 0), "la_l": (0, 0, -20), "la_r": (0, 0, 20)},
          (0, 0, -0.10)),
        K(12, {"spine": (3, 0, 0), "chest": (2, 0, 0), "head": (8, 0, 0),
               "ul_l": (4, 0, 0), "ll_l": (-6, 0, 0), "foot_l": (-12, 0, 0),
               "ul_r": (4, 0, 0), "ll_r": (-6, 0, 0), "foot_r": (-12, 0, 0),
               "ua_l": (20, 0, 0), "ua_r": (20, 0, 0), "la_l": (0, 0, -30), "la_r": (0, 0, 30)},
          (0, 0, 0.10)),
        K(18, {"spine": (2, 0, 0), "chest": (2, 0, 0), "head": (10, 0, 0),
               "ul_l": (18, 0, 0), "ll_l": (-28, 0, 0), "ul_r": (18, 0, 0), "ll_r": (-28, 0, 0),
               "ua_l": (34, 0, 0), "ua_r": (34, 0, 0), "la_l": (0, 0, -34), "la_r": (0, 0, 34)},
          (0, 0, 0.20)),
        K(24, {"spine": (0, 0, 0), "chest": (1, 0, 0), "head": (8, 0, 0),
               "ul_l": (8, 0, 0), "ll_l": (-12, 0, 0), "ul_r": (8, 0, 0), "ll_r": (-12, 0, 0),
               "ua_l": (26, 0, 0), "ua_r": (26, 0, 0), "la_l": (0, 0, -30), "la_r": (0, 0, 30)},
          (0, 0, 0.10)),
        K(30, {"spine": (-14, 0, 0), "chest": (-5, 0, 0), "head": (8, 0, 0),
               "ul_l": (30, 0, 0), "ll_l": (-48, 0, 0), "foot_l": (12, 0, 0),
               "ul_r": (30, 0, 0), "ll_r": (-48, 0, 0), "foot_r": (12, 0, 0),
               "ua_l": (6, 0, 0), "ua_r": (6, 0, 0), "la_l": (0, 0, -26), "la_r": (0, 0, 26)},
          (0, 0, -0.11)),
        K(36, {"spine": (-4, 0, 0), "head": (3, 0, 0),
               "ua_l": (-30, 0, 0), "ua_r": (-30, 0, 0), "la_l": (0, 0, -18), "la_r": (0, 0, 18)},
          (0, 0, -0.03)),
        K(42, {"ua_l": (-66, -2, 0), "ua_r": (-66, 2, 0)}, (0, 0, -0.006)),
        K(48, {}),
    ]


CLIPS = [
    ("Idle", clip_idle), ("Walk", clip_walk), ("SkatePush", clip_push), ("SkateGlide", clip_glide),
    ("SkateOllie", clip_ollie), ("Brake", clip_brake), ("Bail", clip_bail), ("BikePedal", clip_bike),
    ("Sit", clip_sit), ("CarDrive", clip_cardrive), ("IdleLook", clip_idlelook),
    ("EmoteWave", clip_wave), ("Point", clip_point), ("Victory", clip_victory),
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
            kp.interpolation = "BEZIER"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"
            n += 1
    return n


CLIP_SECONDS = {"IdleLook": 3.0}
FOOT_LIFT = {"Idle": 0.007, "Walk": 0.031, "SkatePush": 0.093, "SkateGlide": 0.087, "Bail": 0.160}
SEAT_HIPS_Z = {"CarDrive": -0.416, "BikePedal": -0.362, "Sit": -0.398}
DEFAULT_FPS_AUTHORED = 24.0


def _lerp(a, b, t):
    return a + (b - a) * t


def resample_clip(cname, keys):
    dur = CLIP_SECONDS.get(cname)
    if dur is None:
        dur = (keys[-1][0] - keys[0][0]) / DEFAULT_FPS_AUTHORED
    nframes = int(round(dur * FPS))
    f0 = keys[0][0]
    out = []
    for fr in range(nframes + 1):
        src = f0 + (fr / float(nframes)) * (keys[-1][0] - f0)
        k0, k1 = keys[0], keys[-1]
        for i in range(len(keys) - 1):
            if keys[i][0] <= src <= keys[i + 1][0]:
                k0, k1 = keys[i], keys[i + 1]
                break
        span = k1[0] - k0[0]
        t = 0.0 if span <= 1e-9 else (src - k0[0]) / span
        rots = {}
        for bname in k0[1].keys():
            e0, e1 = k0[1][bname], k1[1][bname]
            rots[bname] = tuple(_lerp(e0[j], e1[j], t) for j in range(3))
        loc = tuple(_lerp(k0[2][j], k1[2][j], t) for j in range(3))
        if cname in SEAT_HIPS_Z:
            loc = (loc[0], loc[1], SEAT_HIPS_Z[cname])
        if cname in FOOT_LIFT:
            loc = (loc[0], loc[1], loc[2] + FOOT_LIFT[cname])
        out.append((fr, rots, loc))
    return out


for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"
ad = arm.animation_data_create()
ACTIONS = {}
for cname, fn in CLIPS:
    keys = resample_clip(cname, fn())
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
for aname, src in ALIASES:
    a = ACTIONS[src].copy()
    a.name = aname
    a.use_fake_user = True
    ACTIONS[aname] = a
    log("ALIAS %-11s <- %s frames=%s" % (aname, src, tuple(a.frame_range)))
assert len(bpy.data.actions) == 17, len(bpy.data.actions)
ad.action = ACTIONS["Idle"]
if hasattr(ad, "action_slot") and len(ACTIONS["Idle"].slots):
    ad.action_slot = ACTIONS["Idle"].slots[0]
scn.frame_set(0)
bpy.context.view_layer.update()

# ------------------------------------------------------ audit props + save ---
scn["audit_class"] = "hero"
scn["audit_size_m"] = "1.751,0.592,1.80"
scn["audit_expected_parts"] = ",".join(p[0] for p in L.PARTS)
ROOT["rider_slug"] = "rider-a-slate"
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = arm
bpy.ops.wm.save_as_mainfile(filepath=BLEND, check_existing=False, compress=True)
log("SAVED %s %d bytes" % (BLEND, os.path.getsize(BLEND)))

# --------------------------------------------------- join groups + export ---
GROUPS = {"Body": [], "Gear_Cap": [], "Gear_Backpack": [], "Gear_Radio": []}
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
log("EXPORTED %s %d bytes (%.1f KB)" % (GLB, os.path.getsize(GLB), os.path.getsize(GLB) / 1024.0))
import hashlib
import re as _re
_gs = os.path.getsize(GLB)
_sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest()
_mp = os.path.join(REPO, "models", "manifest.json")
with open(_mp, "r", encoding="utf-8", newline="") as _fh:
    _mt = _fh.read()
_mt2, _mn = _re.subn(r'("id": "rider-a-slate",\s*"file": "rider-a-slate/rider-a-slate\.glb",\s*"bytes": )\d+',
                     lambda m: m.group(1) + str(_gs), _mt, count=1)
if _mn == 1:
    with open(_mp, "w", encoding="utf-8", newline="") as _fh:
        _fh.write(_mt2)
    log("MANIFEST rider-a-slate bytes", _gs)
_rp = os.path.join(REPO, "models", "README.md")
with open(_rp, "r", encoding="utf-8", newline="") as _fh:
    _rt = _fh.read()
_rt2 = _re.sub(r"GLB [\d,]+ bytes, SHA-256(\s*)`[0-9a-f]{64}`",
               lambda m: "GLB %s bytes, SHA-256%s`%s`" % (format(_gs, ","), m.group(1), _sha), _rt, count=1)
if _rt2 != _rt:
    with open(_rp, "w", encoding="utf-8", newline="") as _fh:
        _fh.write(_rt2)
    log("README rider-a-slate GLB bytes", _gs, "sha", _sha)
log("BUILD_DONE")
