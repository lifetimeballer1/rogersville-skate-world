# Bicycle rebuild (spec models/specs/bicycle.md) - runs LIVE in the open Blender
# window on Air12_Lite through Blender MCP. Never headless, never factory reset.
# 51 parts (51 hull, 0 detail), 2792 paint tris, 2792 ink tris, 6 draws, 2 mats.
import bpy
import bmesh
import json
import math
import os
import shutil
import sys
import traceback
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_spec = importlib.util.spec_from_file_location("bicycle_layout", os.path.join(HERE, "layout.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))
OUT_DIR = os.path.join(REPO, "models", "bicycle")
ATLAS_SRC = os.path.join(HERE, "bicycle-paint.png")
ATLAS_DST = os.path.join(OUT_DIR, "bicycle-paint.png")
BLEND = os.path.join(OUT_DIR, "bicycle.blend")
GLB = os.path.join(OUT_DIR, "bicycle.glb")
LOG = os.path.join(HERE, "build.log")
INK_HEX = "#2A1C14"
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.0, 1.0, 1.0)
STEP_MID = (0.80, 0.75, 0.68)
STEP_DARK = (0.56, 0.46, 0.38)
PREFIX = "Bicycle"

_log_lines = []


def log(*a):
    s = " ".join(str(x) for x in a)
    _log_lines.append(s)
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(_log_lines) + "\n")
    print(s)


# ---------------------------------------------------------------- reset -----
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
coll = scn.collection
log("reset done: objects=%d meshes=%d mats=%d" % (len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.materials)))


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
    m = bpy.data.materials.new("mat_bicycle")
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


os.makedirs(OUT_DIR, exist_ok=True)
shutil.copyfile(ATLAS_SRC, ATLAS_DST)
atlas_img = bpy.data.images.load(ATLAS_DST)
atlas_img.name = "TX_Bicycle_paint"
atlas_img.colorspace_settings.name = "sRGB"
atlas_img.pack()
painted_mat = make_painted_material(atlas_img)
ink_mat = make_ink_material()
log("materials ok")


# ------------------------------------------------------------- geometry -----
def to_bl(v):
    """spec (x, y up, z front=-Z) -> Blender (x, -z, y)."""
    return (v[0], -v[2], v[1])


def gen_tube(cx, cy, cz, sx, sy, sz, axis, n, k, scales):
    verts = []
    faces = []
    for i in range(k):
        t = i / float(k - 1) if k > 1 else 0.5
        s = scales[i] if i < len(scales) else 1.0
        for j in range(n):
            th = 2.0 * math.pi * (j + 0.5) / n
            c, sn = math.cos(th), math.sin(th)
            if axis == "y":
                verts.append((cx + sx * 0.5 * s * c, cy - sy * 0.5 + t * sy, cz + sz * 0.5 * s * sn))
            elif axis == "z":
                verts.append((cx + sx * 0.5 * s * c, cy + sy * 0.5 * s * sn, cz - sz * 0.5 + t * sz))
            else:
                verts.append((cx - sx * 0.5 + t * sx, cy + sy * 0.5 * s * c, cz + sz * 0.5 * s * sn))
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            a, b = i * n + j, i * n + j1
            c2, d2 = (i + 1) * n + j1, (i + 1) * n + j
            if axis in ("z", "x"):
                faces.append((a, b, c2, d2))
            else:
                faces.append((a, d2, c2, b))
    # caps (fan from centre)
    if axis == "y":
        c0 = (cx, cy - sy * 0.5, cz)
        c1 = (cx, cy + sy * 0.5, cz)
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((len(verts), j, j1)); verts.append(c0)
            faces.append((len(verts), (k - 1) * n + j1, (k - 1) * n + j)); verts.append(c1)
    elif axis == "z":
        c0 = (cx, cy, cz - sz * 0.5)
        c1 = (cx, cy, cz + sz * 0.5)
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((len(verts), j1, j)); verts.append(c0)
            faces.append((len(verts), (k - 1) * n + j, (k - 1) * n + j1)); verts.append(c1)
    else:
        c0 = (cx - sx * 0.5, cy, cz)
        c1 = (cx + sx * 0.5, cy, cz)
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((len(verts), j1, j)); verts.append(c0)
            faces.append((len(verts), (k - 1) * n + j, (k - 1) * n + j1)); verts.append(c1)
    return verts, faces


def gen_plate(cx, cy, cz, sx, sy, sz):
    c = min(sz * 0.5, 0.008)
    rings = [(cz - sz * 0.5, c), (cz - sz * 0.5 + c, 0.0), (cz + sz * 0.5 - c, 0.0), (cz + sz * 0.5, c)]
    verts = []
    for z, ins in rings:
        hx, hy = sx * 0.5 - ins, sy * 0.5 - ins
        verts += [(cx - hx, cy - hy, z), (cx + hx, cy - hy, z), (cx + hx, cy + hy, z), (cx - hx, cy + hy, z)]
    faces = [(3, 2, 1, 0)]
    for i in range(3):
        for j in range(4):
            j1 = (j + 1) % 4
            faces.append((i * 4 + j, i * 4 + j1, (i + 1) * 4 + j1, (i + 1) * 4 + j))
    faces.append((12, 13, 14, 15))
    return verts, faces


def gen_ring(cx, cy, cz, seg=30, R=0.34, r=0.30, w=0.03):
    verts = []
    for i in range(seg):
        ph = 2.0 * math.pi * i / seg
        c, sn = math.cos(ph), math.sin(ph)
        verts += [(cx - w, cy + r * c, cz + r * sn), (cx - w, cy + R * c, cz + R * sn),
                  (cx + w, cy + R * c, cz + R * sn), (cx + w, cy + r * c, cz + r * sn)]
    faces = []
    for i in range(seg):
        i1 = (i + 1) % seg
        A, B, C, D = i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3
        A1, B1, C1, D1 = i1 * 4, i1 * 4 + 1, i1 * 4 + 2, i1 * 4 + 3
        faces.append((B, B1, C1, C))      # tread, outward
        faces.append((A, A1, B1, B))      # left sidewall (-X)
        faces.append((D, C, C1, D1))      # right sidewall (+X)
    return verts, faces


def gen_dome(cx, cy, cz, sx, sy, sz, n=9):
    verts = []
    y0, y1 = cy - sy * 0.5, cy + sy * 0.5
    for j in range(n):
        th = 2.0 * math.pi * (j + 0.5) / n
        verts.append((cx + sx * 0.5 * math.cos(th), y0, cz + sz * 0.5 * math.sin(th)))
    for j in range(n):
        th = 2.0 * math.pi * (j + 0.5) / n
        verts.append((cx + sx * 0.5 * 0.93 * math.cos(th), y0 + sy * 0.58, cz + sz * 0.5 * 0.93 * math.sin(th)))
    faces = []
    c0 = len(verts); verts.append((cx, y0, cz))
    apex = len(verts); verts.append((cx, y1, cz))
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((c0, j, j1))
        faces.append((j, n + j, n + j1, j1))
        faces.append((apex, n + j1, n + j))
    return verts, faces


def gen_saddle(cx, cy, cz, sx, sy, sz, n=8, k=6):
    verts = []
    for i in range(k):
        t = i / float(k - 1)
        w = sx * 0.5 * (0.25 + 0.75 * (t ** 1.5))
        z = cz - sz * 0.5 + t * sz
        for j in range(n):
            th = 2.0 * math.pi * (j + 0.5) / n
            verts.append((cx + w * math.cos(th), cy + sy * 0.5 * math.sin(th), z))
    faces = []
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((i * n + j, i * n + j1, (i + 1) * n + j1, (i + 1) * n + j))
    c0 = len(verts); verts.append((cx, cy, cz - sz * 0.5))
    c1 = len(verts); verts.append((cx, cy, cz + sz * 0.5))
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((c0, j1, j))
        faces.append((c1, (k - 1) * n + j, (k - 1) * n + j1))
    return verts, faces


def gen_fender(cx, cy, cz, sx, sy, sz, n=8, k=4):
    verts = []
    for i in range(k):
        t = -1.0 + 2.0 * i / float(k - 1)
        z = cz + t * sz * 0.5
        y_out = cy + sy * 0.5 - (sy * 0.5) * t * t
        yc = y_out - sy * 0.25
        ry = sy * 0.25
        for j in range(n):
            th = 2.0 * math.pi * (j + 0.5) / n
            verts.append((cx + sx * 0.5 * math.cos(th), yc + ry * math.sin(th), z))
    faces = []
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((i * n + j, i * n + j1, (i + 1) * n + j1, (i + 1) * n + j))
    c0 = len(verts); verts.append((cx, cy, cz - sz * 0.5))
    c1 = len(verts); verts.append((cx, cy, cz + sz * 0.5))
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((c0, j1, j))
        faces.append((c1, (k - 1) * n + j, (k - 1) * n + j1))
    return verts, faces


def gen_chainring(cx, cy, cz, sx, sy, sz, n=12):
    xs = [cx - sx * 0.5, cx - sx * 0.5 + 0.008, cx + sx * 0.5 - 0.008, cx + sx * 0.5]
    rs = [0.06, 0.11, 0.11, 0.06]
    verts = []
    for x, r in zip(xs, rs):
        for j in range(n):
            th = 2.0 * math.pi * (j + 0.5) / n
            verts.append((x, cy + r * math.cos(th), cz + r * math.sin(th)))
    faces = []
    for i in range(3):
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((i * n + j, i * n + j1, (i + 1) * n + j1, (i + 1) * n + j))
    c0 = len(verts); verts.append((xs[0], cy, cz))
    c1 = len(verts); verts.append((xs[-1], cy, cz))
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((c0, j1, j))
        faces.append((c1, 3 * n + j, 3 * n + j1))
    return verts, faces


def gen_bottle(cx, cy, cz, sx, sy, sz, n=8):
    y0, y1 = cy - sy * 0.5, cy + sy * 0.5
    rings = [(y0, 0.90), (y0 + 0.02, 1.0), (y1 - 0.04, 1.0), (y1, 0.45)]
    verts = []
    for y, s in rings:
        for j in range(n):
            th = 2.0 * math.pi * (j + 0.5) / n
            verts.append((cx + sx * 0.5 * s * math.cos(th), y, cz + sz * 0.5 * s * math.sin(th)))
    faces = []
    for i in range(3):
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((i * n + j, (i + 1) * n + j, (i + 1) * n + j1, i * n + j1))
    c0 = len(verts); verts.append((cx, y0, cz))
    c1 = len(verts); verts.append((cx, y1, cz))
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((c0, j, j1))
        faces.append((c1, 3 * n + j1, 3 * n + j))
    return verts, faces


def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    cx, cy, cz = pos
    sx, sy, sz = size
    if kind == "tube":
        return gen_tube(cx, cy, cz, sx, sy, sz, prm["axis"], prm["n"], prm["k"], prm["scales"])
    if kind == "plate":
        return gen_plate(cx, cy, cz, sx, sy, sz)
    if kind == "ring":
        return gen_ring(cx, cy, cz, seg=prm["seg"])
    if kind == "dome":
        return gen_dome(cx, cy, cz, sx, sy, sz, n=prm["n"])
    if kind == "saddle":
        return gen_saddle(cx, cy, cz, sx, sy, sz, n=prm["n"], k=prm["k"])
    if kind == "fender":
        return gen_fender(cx, cy, cz, sx, sy, sz, n=prm["n"], k=prm["k"])
    if kind == "chainring":
        return gen_chainring(cx, cy, cz, sx, sy, sz, n=prm["n"])
    if kind == "bottle":
        return gen_bottle(cx, cy, cz, sx, sy, sz, n=prm["n"])
    raise RuntimeError("unknown kind " + kind)


def signed_volume(verts, faces):
    vol = 0.0
    for f in faces:
        a = Vector(verts[f[0]])
        for i in range(1, len(f) - 1):
            b = Vector(verts[f[i]])
            c = Vector(verts[f[i + 1]])
            vol += a.dot(b.cross(c)) / 6.0
    return vol


# --------------------------------------------------------------- UVs --------
def assign_uv(obj, p, rect):
    name, grp, size, pos, col, tris, kind, prm = p
    me = obj.data
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    uv = me.uv_layers.new(name="UVMap")
    me.uv_layers.active = uv
    uv.active_render = True
    vs = me.vertices
    xs = [v.co.x for v in vs]; ys = [v.co.y for v in vs]; zs = [v.co.z for v in vs]
    xmin, xmax, ymin, ymax, zmin, zmax = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    x0, y0, x1, y1 = rect
    cx, cy, cz = pos
    for poly in me.polygons:
        nb = poly.normal
        # Blender normal -> spec normal (x, -z, y)
        nx, ny, nz = nb.x, -nb.z, nb.y
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx_, sy_, sz_ = co.x, co.z, -co.y   # Blender -> spec
            if kind == "ring":
                dx, dz = sy_ - cy, sz_ - cz
                ang = math.atan2(dz, dx)
                u = (ang / (2.0 * math.pi)) % 1.0
                r = math.hypot(dx, dz)
                if abs(nx) > 0.7:
                    v = 0.5 + 0.5 * max(0.0, min(1.0, (r - 0.30) / 0.04))
                else:
                    v = 0.5 * max(0.0, min(1.0, (sx_ - (cx - 0.03)) / 0.06))
            else:
                if abs(nx) >= abs(ny) and abs(nx) >= abs(nz):
                    u = (sz_ - (cz - size[2] * 0.5)) / max(1e-9, size[2])
                    v = ((cy + size[1] * 0.5) - sy_) / max(1e-9, size[1])
                elif abs(ny) >= abs(nz):
                    u = (sx_ - (cx - size[0] * 0.5)) / max(1e-9, size[0])
                    v = ((cz + size[2] * 0.5) - sz_) / max(1e-9, size[2])
                else:
                    u = (sx_ - (cx - size[0] * 0.5)) / max(1e-9, size[0])
                    v = ((cy + size[1] * 0.5) - sy_) / max(1e-9, size[1])
                u = max(0.0, min(1.0, u)); v = max(0.0, min(1.0, v))
            px = x0 + u * (x1 - x0)
            py = y0 + v * (y1 - y0)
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


# ------------------------------------------------------------- build parts --
rects = L.tile_rects()
PART_OBJS = {}
total_steps = [0, 0, 0]
for p in L.PARTS:
    name, grp, size, pos, col, tris, kind, prm = p
    vs, fs = build_geom(p)
    got = sum(len(f) - 2 for f in fs)
    assert got == tris, "%s tris %d != %d" % (name, got, tris)
    if kind not in ("ring",):
        vol = signed_volume(vs, fs)
        assert vol > 0.0, "%s negative volume %.6f" % (name, vol)
    bvs = [to_bl(v) for v in vs]
    me = bpy.data.meshes.new(name)
    me.from_pydata(bvs, [], fs)
    me.update()
    smooth = kind != "plate"
    for poly in me.polygons:
        poly.use_smooth = smooth
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    me.materials.append(painted_mat)
    for poly in me.polygons:
        poly.material_index = 0
    assign_uv(obj, p, rects[name])
    cc = add_col_steps(obj)
    for i in range(3):
        total_steps[i] += cc[i]
    PART_OBJS[name] = obj
log("parts ok n=%d tris=%d steps=%s" % (len(PART_OBJS), sum(len(o.data.polygons) and sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in PART_OBJS.values()), total_steps))

# bounds check (paint, spec coords)
allx = [v.co.x for o in PART_OBJS.values() for v in o.data.vertices]
ally = [v.co.z for o in PART_OBJS.values() for v in o.data.vertices]
allz = [-v.co.y for o in PART_OBJS.values() for v in o.data.vertices]
log("PAINT bounds x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))

# ------------------------------------------------------------- ink hull -----
hull_names = L.HULL_PARTS
assert len(hull_names) == 51, len(hull_names)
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
assert src_tris == 2792, src_tris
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
log("INK src_verts=%d src_tris=%d -> verts=%d tris=%d maxdisp=%.4f clamped=%d grounded=%d dropped_inner=%d"
    % (src_verts, src_tris, len(ime.vertices), out_tris, maxdisp, clamped, grounded, len(inner)))
assert out_tris == src_tris
ink["hull_parts"] = json.dumps([[nm, L.TRIS[nm]] for nm in hull_names]) if hasattr(L, "TRIS") else json.dumps([[nm, L.PART_BY_NAME[nm][5]] for nm in hull_names])
ink["audit_role"] = "ink"
ink["ink_thickness"] = L.INK_T

# root + parenting (pre-join editable file)
root = bpy.data.objects.new(PREFIX + "_Root", None)
coll.objects.link(root)
root.empty_display_size = 0.2
for o in list(PART_OBJS.values()) + [ink]:
    o.parent = root
    o.matrix_parent_inverse = root.matrix_world.inverted()

scn["audit_class"] = L.CLASS
scn["audit_size_m"] = "0.70,1.72,1.165"
scn["audit_expected_parts"] = ",".join(p[0] for p in L.PARTS)
root["style"] = "painted-ink-v1"
root["bicycle_slug"] = "bicycle"
root["source_mesh_count"] = len(L.PARTS)
root["source_tris"] = 2792
root["source_bounds"] = "[-0.35,0.0,-0.86,0.35,1.165,0.86]"
root["hull_skips"] = "[]"
root["dropped_parts"] = "[]"
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = root
bpy.ops.wm.save_as_mainfile(filepath=BLEND, check_existing=False, compress=True)
log("SAVED %s %d bytes" % (BLEND, os.path.getsize(BLEND)))

# --------------------------------------------------- join groups + export ---
FINAL = {}
for g in L.GROUPS:
    objs = [PART_OBJS[p[0]] for p in L.PARTS if p[1] == g]
    o = join_objects(objs)
    o.name = L.NODE_NAME[g]
    o.data.name = o.name
    if g in L.ORIGINS:
        ox, oy, oz = L.ORIGINS[g]
        ob = (ox, -oz, oy)
        for v in o.data.vertices:
            v.co.x -= ob[0]; v.co.y -= ob[1]; v.co.z -= ob[2]
        o.location = ob
    FINAL[g] = o
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    log("GROUP %-8s -> %-14s parts=%2d tris=%4d loc=(%.2f,%.2f,%.2f)" % (g, o.name, len(objs), tris, o.location.x, o.location.y, o.location.z))
for o in list(FINAL.values()) + [ink]:
    o.parent = root
    o.matrix_parent_inverse = root.matrix_world.inverted()
bpy.context.view_layer.update()

bpy.ops.object.select_all(action="DESELECT")
for o in list(FINAL.values()) + [ink, root]:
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
dropped = sorted(k for k in kw if k not in valid)
for k in dropped:
    kw.pop(k)
log("EXPORT dropped kwargs:", dropped)
bpy.ops.export_scene.gltf(**kw)
log("EXPORTED %s %d bytes (%.1f KB)" % (GLB, os.path.getsize(GLB), os.path.getsize(GLB) / 1024.0))
log("BUILD_DONE")
