# fixpass4-country-church-per-face-uv-inset
# Country-church rebuild (spec models/specs/country-church.md) - runs LIVE in
# the open Blender window on Air12_Lite through Blender MCP. Never headless,
# never factory reset. Staged: STAGE=0 resets the scene and makes the two
# materials; STAGE=1..7 add small groups of parts and save the editable blend
# after each step; STAGE=8 adds the 28 preserved-name empties, the merged
# 0.030 m ink shell, joins the paint mesh, saves and exports the GLB.
# 28 parts (28 hull, 0 detail), 5980 paint + 5980 ink tris, 2 draws, 2 mats,
# building class ink 0.030 m. Root node country-church.
import bpy
import bmesh
import json
import math
import os
import re
import shutil
from mathutils import Matrix, Vector

STAGE = globals().get("STAGE", "all")

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_spec = importlib.util.spec_from_file_location("country_church_layout", os.path.join(HERE, "layout.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

# Workspace layout: <ws>/models/country-church-build/ -> <ws>/skate-refs/models/country-church
# Repo layout:      <repo>/models/country-church/build/ -> <repo>/models/country-church
if os.path.basename(HERE) == "build":
    OUT_DIR = os.path.abspath(os.path.join(HERE, ".."))
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
else:
    REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))
    OUT_DIR = os.path.join(REPO, "models", "country-church")
ATLAS_SRC = os.path.join(HERE, "country-church-paint.png")
if not os.path.exists(ATLAS_SRC):
    ATLAS_SRC = os.path.join(OUT_DIR, "country-church-paint.png")
ATLAS_DST = os.path.join(OUT_DIR, "country-church-paint.png")
BLEND = os.path.join(OUT_DIR, "country-church.blend")
GLB = os.path.join(OUT_DIR, "country-church.glb")
LOG = os.path.join(HERE, "build.log")
INK_HEX = "#2A1C14"
LIGHT = Vector((0.4, 0.5, 0.75)).normalized()
STEP_LIGHT = (1.0, 1.0, 1.0)
STEP_MID = (0.80, 0.75, 0.68)
STEP_DARK = (0.56, 0.46, 0.38)
PREFIX = L.PREFIX
PAINTED_MAT = "mat_country-church"
ATLAS_IMG = "TX_CountryChurch_paint"

STAGES = {
    1: ["Base_Piers", "Steps_Lower", "Steps_Upper", "Steps_Landing"],
    2: ["Nave_Body", "Roof"],
    3: ["Steeple_Base", "Steeple_Belfry", "Steeple_Spire", "Steeple_Cross"],
    4: ["Door_Leaf_L", "Door_Leaf_R", "Door_Threshold"],
    5: ["Window_Front_L", "Window_Front_R", "Window_Rear_1", "Window_Rear_2"],
    6: ["Window_NegX_1", "Window_NegX_2", "Window_NegX_3", "Window_PosX_1", "Window_PosX_2", "Window_PosX_3"],
    7: ["Sign_Board", "Sign_Post_L", "Sign_Post_R", "Kudzu_Rear", "Kudzu_Front"],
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


def profile_pts(prof, hx, hy, c, inset, mirror=False):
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
    if prof == "pent":
        # half of one shared pointed arch: inner edge (toward the centre) tall,
        # outer shoulder lower, straight-curved haunch between them
        pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx * 0.30, hy * 0.95), (-hx, hy * 0.62)]
        if mirror:
            pts = [(-p[0], p[1]) for p in pts][::-1]
        return pts
    if prof == "gable":
        # convex solid gable: flat soffit at -hy, straight slopes to the apex
        # (collinear points keep the 10-point fan count without concavity)
        return [(hx, -hy), (hx * 0.75, -hy * 0.5), (hx * 0.5, 0.0), (hx * 0.25, hy * 0.5),
                (0.0, hy), (-hx * 0.25, hy * 0.5), (-hx * 0.5, 0.0), (-hx * 0.75, -hy * 0.5),
                (-hx, -hy), (0.0, -hy)]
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
    else:
        hx, hy = sx * 0.5, sz * 0.5
    verts = []
    n = 0
    scales = p.get("scale")
    for ri, (t, ins) in enumerate(rings):
        fx, fy = scales[ri] if scales else (1.0, 1.0)
        pts = profile_pts(prof, hx * fx, hy * fy, c, ins, bool(p.get("mirror")))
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




# ROOF-PASS-5-country-church: ridge cap + eave gutters on Roof
def _region_box(x0, x1, y0, y1, z0, z1):
    p = dict(axis="z", prof="rect", c=0.0, cap="flat", rings=[(z0, 0.0), (z1, 0.0)])
    return gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                     (x1 - x0, y1 - y0, z1 - z0))


def _roof_extras(name):
    if name != "Roof":
        return [], []
    boxes = [
        (-0.14, 0.14, 8.60, 8.68, -8.0, 9.0),
        (-5.56, -5.44, 5.50, 5.60, -8.0, 9.0),
        (5.44, 5.56, 5.50, 5.60, -8.0, 9.0),
    ]
    vs, fs = [], []
    for b in boxes:
        v, f = _region_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs


def _box_list(boxes):
    vs, fs = [], []
    for b in boxes:
        v, f = _region_box(*b)
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs


# DOORS-PASS-6-country-church: recessed doors + raised frames and window sills/lintels
def _doors_extras(name):
    if name == "Nave_Body":
        return _box_list([
            (-1.28, -1.10, 0.68, 3.30, -8.02, -7.74),
            (1.10, 1.28, 0.68, 3.30, -8.02, -7.74),
            (-1.28, 1.28, 3.30, 3.50, -8.02, -7.74),
            (-1.38, 1.38, 3.50, 3.58, -8.02, -7.74),
        ])
    if name.startswith("Window_"):
        p = L.PART_BY_NAME[name]
        cx, cy, cz = p[3]
        sx, sy, sz = p[2]
        if sx > sz:
            if cz < 0:
                z0, z1 = -8.05, -7.75
            else:
                z0, z1 = 8.50, 8.80
            return _box_list([
                (cx - 0.76, cx + 0.76, 1.80, 1.92, z0, z1),
                (cx - 0.78, cx + 0.78, 4.70, 4.86, z0, z1),
            ])
        if cx > 0:
            x0, x1 = 5.00, 5.30
        else:
            x0, x1 = -5.30, -5.00
        return _box_list([
            (x0, x1, 1.80, 1.92, cz - 0.76, cz + 0.76),
        ])
    return [], []


# WALLS-PASS-7-country-church: corner boards + raised sill band on Nave_Body
def _walls_extras(name):
    if name == "Nave_Body":
        return _box_list([
            (-5.08, -4.92, 0.60, 5.60, -7.90, -7.74),
            (4.92, 5.08, 0.60, 5.60, -7.90, -7.74),
            (-5.08, -4.92, 0.60, 5.60, 8.58, 8.74),
            (4.92, 5.08, 0.60, 5.60, 8.58, 8.74),
            (-5.08, -1.28, 0.60, 0.72, -7.90, -7.74),
            (1.28, 5.08, 0.60, 0.72, -7.90, -7.74),
        ])
    return [], []


# GROUND-PASS-8-country-church: concrete apron + stone step nosings
def _ground_extras(name):
    if name == "Steps_Lower":
        return _box_list([
            (-2.3, 2.3, 0.20, 0.22, -11.0, -10.6),
        ])
    if name == "Steps_Upper":
        return _box_list([
            (-2.05, 2.05, 0.42, 0.45, -10.24, -10.02),
        ])
    if name == "Steps_Landing":
        return _box_list([
            (-2.0, 2.0, 0.62, 0.65, -9.24, -9.02),
        ])
    return [], []


def _region_extras(name):
    vs, fs = [], []
    for fn in (_roof_extras, _doors_extras, _walls_extras, _ground_extras):
        ev, ef = fn(name)
        if ev:
            off = len(vs)
            vs.extend(ev)
            fs.extend([tuple(off + i for i in face) for face in ef])
    return vs, fs


def _sync_docs(glb_bytes):
    """Keep manifest bytes and README table bytes/SHA/KB in step with the GLB."""
    import hashlib as _hl
    sha = _hl.sha256(open(GLB, "rb").read()).hexdigest()
    mp = os.path.join(REPO, "models", "manifest.json")
    if os.path.exists(mp):
        mt = open(mp, "r", encoding="utf-8", newline="").read()
        pat = r'("id": "country-church",\r?\n\s*"file": "country-church/country-church\.glb",\r?\n\s*"bytes": )\d+'
        mn = re.sub(pat, lambda m: m.group(1) + str(glb_bytes), mt, count=1)
        if mn != mt:
            open(mp, "w", encoding="utf-8", newline="").write(mn)
            log("DOCS manifest bytes -> %d" % glb_bytes)
    rp = os.path.join(REPO, "models", "README.md")
    if os.path.exists(rp):
        rt = open(rp, "r", encoding="utf-8", newline="").read()
        kb = glb_bytes // 1024
        sc = "{:,}".format(glb_bytes)
        r1 = re.sub(r"(\| `country-church` \| [^\n]*?\| 1024 \| )\d+ KB( \|)",
                    lambda m: m.group(1) + str(kb) + " KB" + m.group(2), rt, count=1)
        r2 = re.sub(r"(\| [\d,]+ \| [\d,]+ \| [\d,]+ \| 28/28 \| 0 \| 0 \| 2 \| 1024 \| )"
                    r"[\d,]+ B \([\d,]+ KB\) \| `[0-9a-f]{64}` \|",
                    lambda m: m.group(1) + sc + " B (%d KB) | `%s` |" % (kb, sha), r1, count=1)
        if r2 != rt:
            open(rp, "w", encoding="utf-8", newline="").write(r2)
            log("DOCS README bytes/SHA/KB synced")


def build_geom(p):
    name, grp, size, pos, col, tris, kind, prm = p
    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)
        ev, ef = _region_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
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


def _plane_uv(nx, ny, nz):
    """Projection axes and orientation for a face normal (spec coords)."""
    if abs(nx) >= abs(ny) and abs(nx) >= abs(nz):
        return 2, 1, (1.0 if nz >= 0 else 1.0)
    if abs(ny) >= abs(nz):
        return 0, 2, 1.0
    return 0, 1, 1.0


def face_uv(sv, nx, ny, nz, ext, tile_px):
    """Aspect-true UV in tile-fraction space. Box mapping when the tile and
    the projected face are within 3x; otherwise an isotropic sub-rect of the
    tile centred on the face projection (no stretched texels)."""
    ui, vi, _sg = _plane_uv(nx, ny, nz)
    umin, umax, vmin, vmax = ext[ui] + ext[vi]
    du = umax - umin
    dv = vmax - vmin
    p = sv[ui] - umin
    q = (vmax - sv[vi]) if vi == 1 else (sv[vi] - vmin)
    tw = tile_px
    th = tile_px
    pu = tw / max(1e-9, du)
    pv = th / max(1e-9, dv)
    if du <= 1e-9 or dv <= 1e-9:
        return clamp01(p / max(1e-9, du)), clamp01(q / max(1e-9, dv))
    if max(pu / pv, pv / pu) <= 3.0:
        return clamp01(p / du), clamp01(q / dv)
    sc = min(pu, pv)
    su = du * sc
    sv_ = dv * sc
    ou = (tw - su) * 0.5
    ov = (th - sv_) * 0.5
    return clamp01((ou + p * sc) / tw), clamp01((ov + q * sc) / th)


def assign_uv(obj, p, rect):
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
        _pad = 1.0
        _sc = (min(_tw, _th) - 2.0 * _pad) / max(_fw, _fh, 1e-9)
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
            px = (x0 + _pad) if px < (x0 + _pad) else ((x1 - _pad) if px > (x1 - _pad) else px)
            py = (y0 + _pad) if py < (y0 + _pad) else ((y1 - _pad) if py > (y1 - _pad) else py)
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
        for _k, (_vals, _lo, _hi) in enumerate(((allx, -7.5, 7.5), (ally, 0.0, 12.0), (allz, -11.0, 11.0))):
            assert abs(min(_vals) - _lo) < 1e-4 and abs(max(_vals) - _hi) < 1e-4, ("bounds", _k, min(_vals), max(_vals))
        root = bpy.data.objects.new(L.ROOT_NAME, None)
        root.empty_display_size = 0.5
        coll.objects.link(root)
        # 28 preserved source names as empties at their bbox centres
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
        for o in part_objs.values():
            o.parent = root
            o.matrix_parent_inverse = Matrix.Identity(4)
        # ink hull: one merged shell over all 28 hull parts
        hull_names = L.HULL_PARTS
        assert len(hull_names) == 28, len(hull_names)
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
        assert src_tris == 5980, src_tris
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
        ink.parent = root
        ink.matrix_parent_inverse = Matrix.Identity(4)
        # root extras (styled building part accounting)
        paint_parts = [[p[0], p[5], round(max(p[2]), 4)] for p in L.PARTS]
        root["style"] = "painted-ink-v1"
        root["source_mesh_count"] = len(L.PARTS)
        root["source_tris"] = 5980
        root["source_bounds"] = [-7.5, 0.0, -11.0, 7.5, 12.0, 11.0]
        root["paint_parts"] = json.dumps(paint_parts)
        root["hull_skips"] = "[]"
        root["dropped_parts"] = "[]"
        root["preserved_nodes"] = json.dumps(records)
        root["ink_thickness"] = L.INK_T
        scn["audit_class"] = L.CLASS
        scn["audit_size_m"] = "15.0,22.0,12.0"
        scn["audit_expected_parts"] = ",".join(p[0] for p in L.PARTS)
        save_blend("editable, 28 parts + ink + 28 empties")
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
        log("GROUP Paint -> %s parts=28 tris=%d mats=%d" % (paint.name, paint_tris, len(paint.data.materials)))
        assert paint_tris == 5980, paint_tris
        paint.parent = root
        paint.matrix_parent_inverse = Matrix.Identity(4)
    else:
        paint = bpy.data.objects.get(PREFIX + "_Paint")
        ink = bpy.data.objects.get(PREFIX + "_ink")
        if paint is None or ink is None or root is None:
            raise RuntimeError("finalize needs the 28 parts or the already joined meshes")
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
    _s2 = importlib.util.spec_from_file_location("country_church_strip", os.path.join(HERE, "strip_glb_extras.py"))
    _m2 = importlib.util.module_from_spec(_s2)
    _s2.loader.exec_module(_m2)
    _m2.strip(GLB)
    import hashlib
    _glb_bytes = os.path.getsize(GLB)
    log("EXPORTED %s %d bytes (%.1f KB) sha256=%s" % (GLB, _glb_bytes, _glb_bytes / 1024.0,
        hashlib.sha256(open(GLB, "rb").read()).hexdigest()))
    _sync_docs(_glb_bytes)
    assert _glb_bytes < 1536 * 1024, _glb_bytes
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
