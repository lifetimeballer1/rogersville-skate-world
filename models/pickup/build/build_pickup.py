# Pickup rebuild (spec models/specs/pickup.md) - runs LIVE in the open Blender
# window on Air12_Lite through Blender MCP. Never headless, never factory reset.
# 53 parts (53 hull, 0 detail), 3192 paint tris, 3192 ink tris, 8 draws, 4 mats.
import bpy
import bmesh
import json
import math
import os
import shutil
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_spec = importlib.util.spec_from_file_location("pickup_layout", os.path.join(HERE, "layout.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

# Workspace layout: <ws>/models/pickup-build/ -> <ws>/skate-refs/models/pickup
# Repo layout:      <repo>/models/pickup/build/ -> <repo>/models/pickup
if os.path.basename(HERE) == "build":
    OUT_DIR = os.path.abspath(os.path.join(HERE, ".."))
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
else:
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))
    OUT_DIR = os.path.join(REPO, "models", "pickup")
ATLAS_SRC = os.path.join(HERE, "pickup-paint.png")
if not os.path.exists(ATLAS_SRC):
    ATLAS_SRC = os.path.join(OUT_DIR, "pickup-paint.png")
ATLAS_DST = os.path.join(OUT_DIR, "pickup-paint.png")
BLEND = os.path.join(OUT_DIR, "pickup.blend")
GLB = os.path.join(OUT_DIR, "pickup.glb")
LOG = os.path.join(HERE, "build.log")
INK_HEX = "#2A1C14"
GLASS_HEX = "#B9C2B8"
TAIL_HEX = "#8A3A32"
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.0, 1.0, 1.0)
STEP_MID = (0.80, 0.75, 0.68)
STEP_DARK = (0.56, 0.46, 0.38)
PREFIX = "Pickup"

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


def set_defaults(b, rough, spec, metallic=0.0):
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Specular IOR Level"].default_value = spec
    for k, v in (("Coat Weight", 0.0), ("Sheen Weight", 0.0), ("Subsurface Weight", 0.0),
                 ("Transmission Weight", 0.0), ("Emission Strength", 0.0), ("Alpha", 1.0)):
        if k in b.inputs:
            b.inputs[k].default_value = v


def make_painted_material(img):
    m = bpy.data.materials.new("mat_pickup_paint")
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


def make_surface_material(name, hexcol, rough, spec=0.10):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = False
    b = principled(m)
    r, g, bl = hex_to_linear(hexcol)
    b.inputs["Base Color"].default_value = (r, g, bl, 1.0)
    set_defaults(b, rough, spec)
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


os.makedirs(OUT_DIR, exist_ok=True)
shutil.copyfile(ATLAS_SRC, ATLAS_DST)
atlas_img = bpy.data.images.load(ATLAS_DST)
atlas_img.name = "TX_Pickup_paint"
atlas_img.colorspace_settings.name = "sRGB"
atlas_img.pack()
painted_mat = make_painted_material(atlas_img)
glass_mat = make_surface_material("mat_pickup_glass", GLASS_HEX, 0.72)
tail_mat = make_surface_material("mat_pickup_taillight", TAIL_HEX, 0.82)
ink_mat = make_ink_material()
log("materials ok")


# ------------------------------------------------------------- geometry -----
def to_bl(v):
    """spec (x, y up, z front=-Z) -> Blender (x, -z, y)."""
    return (v[0], -v[2], v[1])


def profile_pts(prof, hx, hy, c, inset):
    hx = hx - inset
    hy = hy - inset
    if hx <= 1e-6 or hy <= 1e-6:
        raise RuntimeError("profile collapsed %s inset %.4f" % (prof, inset))
    if prof == "rect":
        return [(hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
    if prof == "oct":
        cc = min(c, 0.45 * min(hx, hy))
        return [(hx - cc, -hy), (hx, -hy + cc), (hx, hy - cc), (hx - cc, hy),
                (-hx + cc, hy), (-hx, hy - cc), (-hx, -hy + cc), (-hx + cc, -hy)]
    if prof == "hex_top":
        cc = min(c, 0.45 * min(hx, hy))
        return [(hx, -hy), (hx, hy - cc), (hx - cc, hy), (-hx + cc, hy), (-hx, hy - cc), (-hx, -hy)]
    if prof == "rrect12":
        cc = min(c, 0.45 * min(hx, hy))
        k = 0.3 * cc
        return [(hx - cc, -hy), (hx - k, -hy + k), (hx, -hy + cc),
                (hx, hy - cc), (hx - k, hy - k), (hx - cc, hy),
                (-hx + cc, hy), (-hx + k, hy - k), (-hx, hy - cc),
                (-hx, -hy + cc), (-hx + k, -hy + k), (-hx + cc, -hy)]
    if prof == "hex":
        return [(hx, 0.0), (hx * 0.5, hy), (-hx * 0.5, hy), (-hx, 0.0), (-hx * 0.5, -hy), (hx * 0.5, -hy)]
    raise ValueError(prof)


def centroid(pts):
    n = float(len(pts))
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def gen_prism(p, pos, size):
    axis = p["axis"]; prof = p["prof"]; c = p.get("c", 0.0); rings = p["rings"]; cap = p["cap"]
    cx, cy, cz = pos
    sx, sy, sz = size
    if axis == "z":
        hx, hy = sx * 0.5, sy * 0.5
    elif axis == "x":
        hx, hy = sy * 0.5, sz * 0.5
    else:  # axis y: cross-section is (x, z)
        hx, hy = sx * 0.5, sz * 0.5
    verts = []
    n = 0
    for t, ins in rings:
        pts = profile_pts(prof, hx, hy, c, ins)
        n = len(pts)
        for (u, v) in pts:
            if axis == "z":
                verts.append((cx + u, cy + v, t))
            elif axis == "x":
                verts.append((t, cy + u, cz + v))
            else:
                verts.append((cx + u, t, cz + v))
    k = len(rings)
    faces = []
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            a, b = i * n + j, i * n + j1
            c2, d2 = (i + 1) * n + j1, (i + 1) * n + j
            if axis == "y":
                faces.append((a, d2, c2, b))
            else:
                faces.append((a, b, c2, d2))
    last = (k - 1) * n
    if cap == "fan":
        i0 = len(verts); verts.append(centroid(verts[0:n]))
        i1 = len(verts); verts.append(centroid(verts[last:last + n]))
        for j in range(n):
            j1 = (j + 1) % n
            if axis == "y":
                faces.append((i0, j, j1)); faces.append((i1, last + j1, last + j))
            else:
                faces.append((i0, j1, j)); faces.append((i1, last + j, last + j1))
    else:
        if axis == "y":
            faces.append(tuple(range(n)))
            faces.append(tuple(range(last + n - 1, last - 1, -1)))
        else:
            faces.append(tuple(range(n - 1, -1, -1)))
            faces.append(tuple(range(last, last + n)))
    return verts, faces


def gen_arch(p, pos, size):
    y0 = p["y0"]; z0 = p["z0"]; a_o = p["a_o"]; b_o = p["b_o"]; a_i = p["a_i"]; b_i = p["b_i"]
    n_arc = p["n_arc"]; x0 = p["x0"]; x1 = p["x1"]
    pts = []
    for i in range(n_arc):
        th = math.pi * (n_arc - 1 - i) / (n_arc - 1)
        pts.append((y0 + b_o * math.sin(th), z0 + a_o * math.cos(th)))
    for i in range(n_arc):
        th = math.pi * i / (n_arc - 1)
        pts.append((y0 + b_i * math.sin(th), z0 + a_i * math.cos(th)))
    n = len(pts)
    verts = []
    for x in (x0, x1):
        for (u, v) in pts:
            verts.append((x, u, v))
    faces = []
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((j, j1, n + j1, n + j))
    i0 = len(verts); verts.append(centroid(verts[0:n]))
    i1 = len(verts); verts.append(centroid(verts[n:2 * n]))
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((i0, j1, j))
        faces.append((i1, n + j, n + j1))
    return verts, faces


def gen_tyre(p, pos, size):
    seg = p["seg"]; r_out = p["r_out"]; r_in = p["r_in"]; side = p["side"]
    cx, cy, cz = pos
    hw = size[0] * 0.5
    # build the right-wheel layout (outer side at +x), then mirror about x = cx for left wheels
    x_out = cx + hw
    x_in = cx - hw
    verts = []
    for i in range(seg):
        ph = 2.0 * math.pi * i / seg
        c, s = math.cos(ph), math.sin(ph)
        verts.append((x_in, cy + r_in * c, cz + r_in * s))
        verts.append((x_in, cy + r_out * c, cz + r_out * s))
        verts.append((x_out, cy + r_out * c, cz + r_out * s))
        verts.append((x_out, cy + r_in * c, cz + r_in * s))
    faces = []
    for i in range(seg):
        i1 = (i + 1) % seg
        A, B, C, D = 4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3
        A1, B1, C1, D1 = 4 * i1, 4 * i1 + 1, 4 * i1 + 2, 4 * i1 + 3
        faces.append((B, B1, C1, C))      # tread
        faces.append((D, C, C1, D1))      # outer sidewall (+x)
        faces.append((A, A1, B1, B))      # inner sidewall (-x)
    cD = len(verts); verts.append((x_out, cy, cz))
    for i in range(seg):
        i1 = (i + 1) % seg
        faces.append((cD, 4 * i + 3, 4 * i1 + 3))
    if side < 0:
        verts = [(2.0 * cx - x, y, z) for (x, y, z) in verts]
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def gen_hubcap(p, pos, size):
    n = p["n"]; rings = p["rings"]
    cx, cy, cz = pos
    verts = []
    for (x, r) in rings:
        for j in range(n):
            ph = 2.0 * math.pi * j / n
            verts.append((x, cy + r * math.cos(ph), cz + r * math.sin(ph)))
    faces = []
    k = len(rings)
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            faces.append((i * n + j, i * n + j1, (i + 1) * n + j1, (i + 1) * n + j))
    c0 = len(verts); verts.append((rings[0][0], cy, cz))
    c1 = len(verts); verts.append((rings[-1][0], cy, cz))
    last = (k - 1) * n
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((c0, j1, j))
        faces.append((c1, last + j, last + j1))
    return verts, faces


def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        return gen_prism(prm, pos, size)
    if kind == "arch":
        return gen_arch(prm, pos, size)
    if kind == "tyre":
        return gen_tyre(prm, pos, size)
    if kind == "hubcap":
        return gen_hubcap(prm, pos, size)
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
        nx, ny, nz = nb.x, -nb.z, nb.y
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            sx_, sy_, sz_ = co.x, co.z, -co.y
            if kind == "tyre":
                dx, dy = sy_ - cy, sz_ - cz
                u = (math.atan2(dy, dx) / (2.0 * math.pi)) % 1.0
                if abs(nx) < 0.5:
                    v = 0.5 * clamp01((sx_ - xmin) / max(1e-9, xmax - xmin))
                else:
                    r = math.hypot(dx, dy)
                    v = 0.5 + 0.5 * clamp01((r - prm["r_in"]) / (prm["r_out"] - prm["r_in"]))
            elif kind == "arch" and abs(nx) <= 0.7:
                u = (sx_ - xmin) / max(1e-9, xmax - xmin)
                th = math.atan2((sy_ - prm["y0"]) / prm["b_o"], (sz_ - prm["z0"]) / prm["a_o"])
                v = clamp01(th / math.pi)
            else:
                u, v = box_uv(sx_, sy_, sz_, nx, ny, nz, xmin, xmax, ymin, ymax, zmin, zmax)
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
    if kind != "tyre":
        vol = signed_volume(vs, fs)
        assert vol > 0.0, "%s negative volume %.6f" % (name, vol)
    else:
        # open ring: check every face normal points the right way
        seg = prm["seg"]; side = prm["side"]
        for fi, f in enumerate(fs):
            a, b, c = Vector(vs[f[0]]), Vector(vs[f[1]]), Vector(vs[f[2]])
            nrm = (b - a).cross(c - a).normalized()
            cen = (a + b + c) / 3.0
            if fi < 3 * seg:
                r = fi % 3
                if r == 0:    # tread: radial outward
                    rad = Vector((0.0, cen.y - pos[1], cen.z - pos[2])).normalized()
                    assert nrm.dot(rad) > 0.9, "%s tread normal %d" % (name, fi)
                elif r == 1:  # outer sidewall: +side x
                    assert nrm.x * side > 0.9, "%s outer sidewall normal %d" % (name, fi)
                else:         # inner sidewall: -side x
                    assert nrm.x * side < -0.9, "%s inner sidewall normal %d" % (name, fi)
            else:             # fan at outer side: +side x
                assert nrm.x * side > 0.9, "%s fan normal %d" % (name, fi)
    # exact AABB check against the spec size/pos
    for k in range(3):
        lo = min(v[k] for v in vs); hi = max(v[k] for v in vs)
        want_lo = pos[k] - size[k] * 0.5; want_hi = pos[k] + size[k] * 0.5
        assert abs(lo - want_lo) < 1e-6 and abs(hi - want_hi) < 1e-6, \
            "%s axis %d AABB %.5f..%.5f != %.5f..%.5f" % (name, k, lo, hi, want_lo, want_hi)
    bvs = [to_bl(v) for v in vs]
    me = bpy.data.meshes.new(name)
    me.from_pydata(bvs, [], fs)
    me.update()
    smooth = kind in ("tyre", "hubcap", "arch")
    for poly in me.polygons:
        poly.use_smooth = smooth
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    if grp in L.ATLAS_GROUPS:
        me.materials.append(painted_mat)
        for poly in me.polygons:
            poly.material_index = 0
        assign_uv(obj, p, rects[name])
        cc = add_col_steps(obj)
        for i in range(3):
            total_steps[i] += cc[i]
    elif grp == "glass":
        me.materials.append(glass_mat)
        for poly in me.polygons:
            poly.material_index = 0
    else:
        me.materials.append(tail_mat)
        for poly in me.polygons:
            poly.material_index = 0
    PART_OBJS[name] = obj
log("parts ok n=%d tris=%d steps=%s" % (len(PART_OBJS), sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in PART_OBJS.values()), total_steps))

# bounds check (paint, spec coords)
allx = [v.co.x for o in PART_OBJS.values() for v in o.data.vertices]
ally = [v.co.z for o in PART_OBJS.values() for v in o.data.vertices]
allz = [-v.co.y for o in PART_OBJS.values() for v in o.data.vertices]
log("PAINT bounds x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))

# ------------------------------------------------------------- ink hull -----
hull_names = L.HULL_PARTS
assert len(hull_names) == 53, len(hull_names)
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
assert src_tris == 3192, src_tris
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
ink["hull_parts"] = json.dumps([[nm, L.PART_BY_NAME[nm][5]] for nm in hull_names])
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
scn["audit_size_m"] = "2.02,5.90,1.90"
scn["audit_expected_parts"] = ",".join(p[0] for p in L.PARTS)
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
    log("GROUP %-9s -> %-14s parts=%2d tris=%4d loc=(%.2f,%.2f,%.2f)" % (g, o.name, len(objs), tris, o.location.x, o.location.y, o.location.z))
for o in list(FINAL.values()) + [ink]:
    o.parent = root
    o.matrix_parent_inverse = root.matrix_world.inverted()
bpy.context.view_layer.update()

# root extras (vehicle part accounting, same shape as the styled police-cruiser)
def row(p):
    return [p[0], p[5], round(max(p[2]), 4)]


paint_parts = [row(p) for p in L.PARTS]
glass_parts = [row(p) for p in L.PARTS if p[1] == "glass"]
tail_parts = [row(p) for p in L.PARTS if p[1] == "taillight"]
wheel_parts = [row(p) for p in L.PARTS if p[1].startswith("wheel_")]
preserved = [[p[0], round(p[3][0], 6), round(p[3][1], 6), round(p[3][2], 6)] for p in L.PARTS]
wheel_nodes = [[g, [round(v, 4) for v in L.ORIGINS[g]]] for g in ("wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR")]
root["style"] = "painted-ink-vehicle-v1"
root["pickup_slug"] = "pickup"
root["source_mesh_count"] = len(L.PARTS)
root["source_tris"] = 3192
root["source_bounds"] = [-1.01, 0.0, -2.95, 1.01, 1.90, 2.95]
root["paint_parts"] = json.dumps(paint_parts)
root["hull_skips"] = "[]"
root["dropped_parts"] = "[]"
root["glass_parts"] = json.dumps(glass_parts)
root["taillight_parts"] = json.dumps(tail_parts)
root["wheel_parts"] = json.dumps(wheel_parts)
root["wheel_nodes"] = json.dumps(wheel_nodes)
root["preserved_nodes"] = json.dumps(preserved)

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
# keep live-session MCP scene props out of the shipped GLB scene extras
stray = {k: scn[k] for k in list(scn.keys()) if k.startswith("blendermcp")}
for k in stray:
    del scn[k]
bpy.ops.export_scene.gltf(**kw)
for k, v in stray.items():
    scn[k] = v
log("EXPORT stripped scene props:", sorted(stray))
# the MCP addon injects blendermcp_server_running into exported scene extras:
# strip it from the GLB JSON chunk (pure Python, BIN chunk untouched)
_s2 = importlib.util.spec_from_file_location("pickup_strip", os.path.join(HERE, "strip_glb_extras.py"))
_m2 = importlib.util.module_from_spec(_s2)
_s2.loader.exec_module(_m2)
_m2.strip(GLB)
log("EXPORTED %s %d bytes (%.1f KB)" % (GLB, os.path.getsize(GLB), os.path.getsize(GLB) / 1024.0))
log("BUILD_DONE")
