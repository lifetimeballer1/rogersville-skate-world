# Prop-sandbag-stack rebuild (spec models/specs/prop-sandbag-stack.md) - runs LIVE
# in the open Blender window on Air12_Lite through Blender MCP. Never headless,
# never factory reset. 14 parts (14 hull, 0 detail), 1416 paint tris, 1416 ink
# tris, 2 draws, 2 mats, prop class ink 0.008 m. Static prop: one root empty
# (PropSandbagStack_Root), no other empties.
import bpy
import bmesh
import json
import math
import os
import shutil
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_spec = importlib.util.spec_from_file_location("prop_sandbag_stack_layout", os.path.join(HERE, "layout.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

# Workspace layout: <ws>/models/prop-sandbag-stack-build/ -> <ws>/skate-refs/models/prop-sandbag-stack
# Repo layout:      <repo>/models/prop-sandbag-stack/build/ -> <repo>/models/prop-sandbag-stack
if os.path.basename(HERE) == "build":
    OUT_DIR = os.path.abspath(os.path.join(HERE, ".."))
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
else:
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))
    OUT_DIR = os.path.join(REPO, "models", "prop-sandbag-stack")
ATLAS_SRC = os.path.join(HERE, "prop-sandbag-stack-paint.png")
if not os.path.exists(ATLAS_SRC):
    ATLAS_SRC = os.path.join(OUT_DIR, "prop-sandbag-stack-paint.png")
ATLAS_DST = os.path.join(OUT_DIR, "prop-sandbag-stack-paint.png")
BLEND = os.path.join(OUT_DIR, "prop-sandbag-stack.blend")
GLB = os.path.join(OUT_DIR, "prop-sandbag-stack.glb")
LOG = os.path.join(HERE, "build.log")
INK_HEX = "#2A1C14"
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.0, 1.0, 1.0)
STEP_MID = (0.80, 0.75, 0.68)
STEP_DARK = (0.56, 0.46, 0.38)
PREFIX = "PropSandbagStack"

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
    m = bpy.data.materials.new("mat_prop-sandbag-stack")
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
if os.path.abspath(ATLAS_SRC) != os.path.abspath(ATLAS_DST):
    shutil.copyfile(ATLAS_SRC, ATLAS_DST)
atlas_img = bpy.data.images.load(ATLAS_DST)
atlas_img.name = "TX_PropSandbagStack_paint"
atlas_img.colorspace_settings.name = "sRGB"
atlas_img.pack()
painted_mat = make_painted_material(atlas_img)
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
    if prof == "hex":
        return [(hx, 0.0), (hx * 0.5, hy), (-hx * 0.5, hy), (-hx, 0.0), (-hx * 0.5, -hy), (hx * 0.5, -hy)]
    if prof == "dodec":
        return [(hx * math.cos(2.0 * math.pi * j / 12.0), hy * math.sin(2.0 * math.pi * j / 12.0))
                for j in range(12)]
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
    scales = p.get("scale")
    shifts = p.get("shift")
    for ri, (t, ins) in enumerate(rings):
        fx, fy = scales[ri] if scales else (1.0, 1.0)
        sh_y, sh_z = shifts[ri] if shifts else (0.0, 0.0)
        pts = profile_pts(prof, hx * fx, hy * fy, c, ins)
        n = len(pts)
        for (u, v) in pts:
            if axis == "z":
                verts.append((cx + u, cy + v + sh_y, t))
            elif axis == "x":
                verts.append((t, cy + u + sh_y, cz + v + sh_z))
            else:
                verts.append((cx + u + sh_y, t, cz + v + sh_z))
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


def gen_bipyramid(p, pos, size):
    """n-sided lens: ring at the mid plane + two apex points (2n tris, closed solid, exact AABB)."""
    prof = p["prof"]
    cx, cy, cz = pos
    hx, hy = size[0] * 0.5, size[1] * 0.5
    z0, z1 = cz - size[2] * 0.5, cz + size[2] * 0.5
    ring = profile_pts(prof, hx, hy, p.get("c", 0.0), 0.0)
    n = len(ring)
    verts = [(cx + u, cy + v, cz) for (u, v) in ring]
    a0 = len(verts); verts.append((cx, cy, z0))
    a1 = len(verts); verts.append((cx, cy, z1))
    faces = []
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((a0, j1, j))
        faces.append((j, j1, a1))
    return verts, faces


def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        return gen_prism(prm, pos, size)
    if kind == "bipyramid":
        return gen_bipyramid(prm, pos, size)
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


def _hull2d(pts):
    pts = sorted(set((round(a, 6), round(b, 6)) for a, b in pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for q in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    up = []
    for q in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def assign_uv(obj, p, rect):
    """UV v2 (fix pass): near-square mm/px on every face, 0 zero-area UV tris,
    0 out-of-tile UV tris.
    style cyl : u along the axis (0..1 over the full length), v around the
                section once (0..1, seam at the bottom, NO repeats around);
                caps map to the bottom-left block at the same mm/px.
                Axes x, y and z are all handled.
    box       : fit mapping at one physical scale S = longest part dim, so
                1 tile px = S / tile_px in both u and v (anisotropy 1.0).
                The L x B face fills the face band v 0..B/S, normalized by layout.UV_BAND
                so the rectangular tile is the exact face band;
                thin side faces map v 0..C/S; end caps map to the bottom-left
                block u 0..B/S, v 1-C/S..1.
    """
    name, grp, size, pos, col, tris, kind, prm = p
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
    tw, th = x1 - x0, y1 - y0
    cx, cy, cz = pos
    axis = prm.get("axis", "z") if kind == "prism" else "z"
    cyl = kind == "prism" and prm.get("style") == "cyl"
    S = max(max(size), 1e-6)

    def put(li, u, v):
        px = x0 + clamp01(u) * tw
        # fixpass3: rectangular tiles are the exact face band; normalize v by UV_BAND
        vv = clamp01(v) if cyl else clamp01(v / L.UV_BAND[name])
        py = y0 + vv * th
        uv.data[li].uv = (px / L.ATLAS, 1.0 - py / L.ATLAS)

    if cyl:
        if axis == "y":
            sec_pts = [(v.co.x, -v.co.y) for v in vs]
            sec_dims = (size[0], size[2])
            amin, amax, bmin, bmax = xmin, xmax, zmin, zmax
            Lax = size[1]
        elif axis == "x":
            sec_pts = [(v.co.z, -v.co.y) for v in vs]
            sec_dims = (size[1], size[2])
            amin, amax, bmin, bmax = ymin, ymax, zmin, zmax
            Lax = size[0]
        else:
            sec_pts = [(v.co.x, v.co.z) for v in vs]
            sec_dims = (size[0], size[1])
            amin, amax, bmin, bmax = xmin, xmax, ymin, ymax
            Lax = size[2]
        hull = _hull2d(sec_pts)
        per = 0.0
        for i in range(len(hull)):
            a = hull[i]; b = hull[(i + 1) % len(hull)]
            per += math.hypot(b[0] - a[0], b[1] - a[1])
        capf = min(0.5, max(sec_dims) / max(Lax, 1e-6))
        for poly in me.polygons:
            nb = poly.normal
            nx, ny, nz = nb.x, nb.z, -nb.y
            an = abs(nx) if axis == "x" else (abs(ny) if axis == "y" else abs(nz))
            loops = []
            for li in poly.loop_indices:
                co = vs[me.loops[li].vertex_index].co
                loops.append((li, co.x, co.z, -co.y))
            if an >= 0.5:
                for (li, sx_, sy_, sz_) in loops:
                    if axis == "y":
                        uu = (sx_ - amin) / max(1e-9, amax - amin)
                        vv = (sz_ - bmin) / max(1e-9, bmax - bmin)
                    elif axis == "x":
                        uu = (sy_ - amin) / max(1e-9, amax - amin)
                        vv = (sz_ - bmin) / max(1e-9, bmax - bmin)
                    else:
                        uu = (sx_ - amin) / max(1e-9, amax - amin)
                        vv = (sy_ - bmin) / max(1e-9, bmax - bmin)
                    put(li, uu * capf, 1.0 - capf + vv * capf)
                continue
            if axis == "y":
                fu = [(l[1] - cx, l[3] - cz) for l in loops]
            elif axis == "x":
                fu = [(l[2] - cy, l[3] - cz) for l in loops]
            else:
                fu = [(l[1] - cx, l[2] - cy) for l in loops]
            ac = math.atan2(sum(q[1] for q in fu) / len(fu), sum(q[0] for q in fu) / len(fu))
            vc = ((ac + math.pi * 0.5) / (2.0 * math.pi)) % 1.0
            vv = []
            for (qa, qb) in fu:
                da = math.atan2(qb, qa) - ac
                while da > math.pi:
                    da -= 2.0 * math.pi
                while da < -math.pi:
                    da += 2.0 * math.pi
                vv.append(vc + da / (2.0 * math.pi))
            if min(vv) < 0.0:
                vv = [v + 1.0 for v in vv]
            elif max(vv) > 1.0:
                vv = [v - 1.0 for v in vv]
            for (li, sx_, sy_, sz_), v in zip(loops, vv):
                if axis == "y":
                    u = (sy_ - ymin) / max(1e-9, ymax - ymin)
                elif axis == "x":
                    u = (sx_ - xmin) / max(1e-9, xmax - xmin)
                else:
                    u = (sz_ - zmin) / max(1e-9, zmax - zmin)
                put(li, u, v)
        return
    # box parts: fit mapping, uniform physical scale S
    dx, dy, dz = xmax - xmin, ymax - ymin, zmax - zmin
    for poly in me.polygons:
        nb = poly.normal
        nx, ny, nz = nb.x, nb.z, -nb.y
        ax, ay, az = abs(nx), abs(ny), abs(nz)
        loops = []
        for li in poly.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            loops.append((li, co.x, co.z, -co.y))
        if ay >= ax and ay >= az:
            if dx >= dz:
                for (li, sx_, sy_, sz_) in loops:
                    put(li, (sx_ - xmin) / S, (zmax - sz_) / S)
            else:
                for (li, sx_, sy_, sz_) in loops:
                    put(li, (sz_ - zmin) / S, (xmax - sx_) / S)
        elif ax >= az:
            if dy >= dz:
                for (li, sx_, sy_, sz_) in loops:
                    put(li, (sy_ - ymin) / S, (zmax - sz_) / S)
            else:
                for (li, sx_, sy_, sz_) in loops:
                    put(li, (sz_ - zmin) / S, (ymax - sy_) / S)
        else:
            if dx >= dy:
                for (li, sx_, sy_, sz_) in loops:
                    put(li, (sx_ - xmin) / S, (ymax - sy_) / S)
            else:
                for (li, sx_, sy_, sz_) in loops:
                    put(li, (sy_ - ymin) / S, (xmax - sx_) / S)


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
    vol = signed_volume(vs, fs)
    assert vol > 0.0, "%s negative volume %.6f" % (name, vol)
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
    for poly in me.polygons:
        poly.use_smooth = False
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
log("parts ok n=%d tris=%d steps=%s" % (len(PART_OBJS), sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in PART_OBJS.values()), total_steps))

# bounds check (paint, spec coords)
allx = [v.co.x for o in PART_OBJS.values() for v in o.data.vertices]
ally = [v.co.z for o in PART_OBJS.values() for v in o.data.vertices]
allz = [-v.co.y for o in PART_OBJS.values() for v in o.data.vertices]
log("PAINT bounds x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f" % (min(allx), max(allx), min(ally), max(ally), min(allz), max(allz)))
for _k, (_vals, _lo, _hi) in enumerate(((allx, -0.60, 0.60), (ally, 0.0, 0.48), (allz, -0.305, 0.305))):
    assert abs(min(_vals) - _lo) < 1e-4 and abs(max(_vals) - _hi) < 1e-4, ("bounds", _k, min(_vals), max(_vals))

# ------------------------------------------------------------- ink hull -----
hull_names = L.HULL_PARTS
assert len(hull_names) == 14, len(hull_names)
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
assert src_tris == sum(p[5] for p in L.PARTS), src_tris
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
root.empty_display_size = 0.1
for o in list(PART_OBJS.values()) + [ink]:
    o.parent = root
    o.matrix_parent_inverse = root.matrix_world.inverted()

scn["audit_class"] = L.CLASS
scn["audit_size_m"] = "1.20,0.61,0.48"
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
    FINAL[g] = o
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    log("GROUP %-8s -> %-22s parts=%2d tris=%4d" % (g, o.name, len(objs), tris))
for o in list(FINAL.values()) + [ink]:
    o.parent = root
    o.matrix_parent_inverse = root.matrix_world.inverted()
bpy.context.view_layer.update()

# root extras (styled item part accounting, same shape as the styled base items)
def row(p):
    return [p[0], p[5], round(max(p[2]), 4)]


paint_parts = [row(p) for p in L.PARTS]
hull_skips = [row(L.PART_BY_NAME[nm]) for nm in L.DETAIL_PARTS]
root["style"] = "painted-ink-v1"
root["prop_sandbag_stack_slug"] = "prop-sandbag-stack"
root["source_mesh_count"] = len(L.PARTS)
root["source_tris"] = sum(p[5] for p in L.PARTS)
root["source_bounds"] = [-0.60, 0.0, -0.305, 0.60, 0.48, 0.305]
root["paint_parts"] = json.dumps(paint_parts)
root["hull_skips"] = json.dumps(hull_skips)
root["dropped_parts"] = "[]"
root["ink_thickness"] = L.INK_T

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
_s2 = importlib.util.spec_from_file_location("prop_sandbag_stack_strip", os.path.join(HERE, "strip_glb_extras.py"))
_m2 = importlib.util.module_from_spec(_s2)
_s2.loader.exec_module(_m2)
_m2.strip(GLB)
import hashlib
_glb_bytes = os.path.getsize(GLB)
log("EXPORTED %s %d bytes (%.1f KB) sha256=%s" % (GLB, _glb_bytes, _glb_bytes / 1024.0,
    hashlib.sha256(open(GLB, "rb").read()).hexdigest()))
assert _glb_bytes < 1024 * 1024, _glb_bytes
log("BUILD_DONE")
