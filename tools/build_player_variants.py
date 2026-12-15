"""Build 5 stylized low-poly player variants (shared rig) for the web game.

Run from repo root:
  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" --background \
      --python tools/build_player_variants.py

Outputs per variant (assets/player/): .blend + .glb (three.js GLTFLoader),
plus proof renders in audit_renders/. Plain GLB, no Draco/meshopt.
Character faces +Y, feet at z=0 in rest pose, up is +Z (Blender) -> +Y (glTF).
Source model details: ears, brows, nose, mouth (head bone); wrist watch
(forearm.L); laces, toe caps and heel tabs (foot bones); per-variant clothing
trim, pockets, hoodie strings, flannel/backpack straps, workwear cross-stripes
and tool loop, and summer tank/shorts trim. Runtime web/player_look.js adds
matching accents to the shipped GLBs without needing a Blender rebuild.
"""
import math
import os
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

try:
    ROOT = Path(__file__).resolve().parent.parent
except NameError:
    ROOT = Path.cwd()
PLAYER_DIR = ROOT / "assets" / "player"
RENDER_DIR = ROOT / "audit_renders"
PLAYER_DIR.mkdir(parents=True, exist_ok=True)
RENDER_DIR.mkdir(parents=True, exist_ok=True)

FPS = 24
# Seated hip heights (world z of hips bone head in those actions):
# rest hips head z = 0.92; bike dz ~-0.375 -> ~0.545, car dz -0.42 -> 0.50.
BIKE_HIP_DZ = -0.375
CAR_HIP_DZ = -0.42
REST_HIP_Z = 0.92
# Flat sideways sole eulers (solved per leg pose: sole long axis -> toe dir
# (0.906,0.423,0), sole normal -> up; verified spread = sole thickness).
FOOT_GLIDE_L = (-11, 23, -83)
FOOT_GLIDE_R = (-4, 22, -82)


# ---------------------------------------------------------------- materials
def make_mat(name, rgb, roughness=0.9):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


# ---------------------------------------------------------------- geometry
# All meshes are authored in armature space (object at origin, verts in world
# coords) and skinned 100% to one bone via vertex group + Armature modifier.
def _rot(deg):
    return Euler(tuple(math.radians(d) for d in deg), "XYZ").to_matrix()


def box_geo(center, size, rot_deg=(0, 0, 0)):
    cx, cy, cz = center
    sx, sy, sz = (s / 2 for s in size)
    corners = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
               (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    m = _rot(rot_deg)
    verts = []
    for c in corners:
        v = m @ Vector(c)
        verts.append((v.x + cx, v.y + cy, v.z + cz))
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (2, 3, 7, 6),
             (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)]
    return verts, faces


def tapered_box_geo(bot_c, bot_s, top_c, top_s):
    def ring(c, s):
        x, y, z = c
        hx, hy = s[0] / 2, s[1] / 2
        return [(x - hx, y - hy, z), (x + hx, y - hy, z),
                (x + hx, y + hy, z), (x - hx, y + hy, z)]
    verts = ring(bot_c, bot_s) + ring(top_c, top_s)
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (2, 3, 7, 6),
             (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)]
    return verts, faces


def _basis_u_v(d):
    helper = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    u = helper.cross(d).normalized()
    v = d.cross(u).normalized()
    return u, v


def cylinder_geo(p1, p2, r1, r2, sides=10):
    p1, p2 = Vector(p1), Vector(p2)
    d = (p2 - p1).normalized()
    u, v = _basis_u_v(d)
    verts = []
    for p, r in ((p1, r1), (p2, r2)):
        for i in range(sides):
            a = 2 * math.pi * i / sides
            off = u * (math.cos(a) * r) + v * (math.sin(a) * r)
            q = p + off
            verts.append(tuple(q))
    cb = len(verts); verts.append(tuple(p1))
    ct = len(verts); verts.append(tuple(p2))
    faces = []
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((i, j, sides + j, sides + i))
        faces.append((cb, j, i))
        faces.append((ct, sides + i, sides + j))
    return verts, faces


def sphere_geo(center, radii, seg=12, rings=8):
    cx, cy, cz = center
    rx, ry, rz = radii
    verts = [(cx, cy, cz + rz)]
    ring_start = []
    for r in range(1, rings):
        phi = math.pi * r / rings
        ring_start.append(len(verts))
        for s in range(seg):
            th = 2 * math.pi * s / seg
            verts.append((cx + rx * math.sin(phi) * math.cos(th),
                          cy + ry * math.sin(phi) * math.sin(th),
                          cz + rz * math.cos(phi)))
    bot = len(verts); verts.append((cx, cy, cz - rz))
    faces = []
    first = ring_start[0]
    for s in range(seg):
        faces.append((0, first + s, first + (s + 1) % seg))
    for ri in range(len(ring_start) - 1):
        a0, b0 = ring_start[ri], ring_start[ri + 1]
        for s in range(seg):
            j = (s + 1) % seg
            faces.append((a0 + s, b0 + s, b0 + j, a0 + j))
    last = ring_start[-1]
    for s in range(seg):
        faces.append((last + s, bot, last + (s + 1) % seg))
    return verts, faces


def torus_arc_geo(center, radius, tube, arc_seg=12, tube_seg=6):
    cx, cy, cz = center
    verts = []
    for i in range(arc_seg + 1):
        a = math.pi * i / arc_seg
        radial = Vector((math.cos(a), 0, math.sin(a)))
        c = Vector(center) + radial * radius
        for j in range(tube_seg):
            b = 2 * math.pi * j / tube_seg
            off = radial * (math.cos(b) * tube) + Vector((0, 1, 0)) * (math.sin(b) * tube)
            verts.append(tuple(c + off))
    faces = []
    for i in range(arc_seg):
        for j in range(tube_seg):
            j2 = (j + 1) % tube_seg
            a0, a1 = i * tube_seg, (i + 1) * tube_seg
            faces.append((a0 + j, a0 + j2, a1 + j2, a1 + j))
    return verts, faces


def add_mesh(arm, name, geo, mat, bone):
    verts, faces = geo
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth = False
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = arm
    vg = obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(verts))), 1.0, "REPLACE")
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    mod.use_vertex_groups = True
    if mat:
        mesh.materials.append(mat)
    return obj


# ---------------------------------------------------------------- skeleton
# name, head, tail, parent  (X = world X local axis for every bone, see builder)
BONES = [
    ("hips",        (0, 0, 0.92),        (0, 0, 1.04),        None),
    ("spine",       (0, 0, 1.04),        (0, 0, 1.20),        "hips"),
    ("chest",       (0, 0, 1.20),        (0, 0, 1.40),        "spine"),
    ("head",        (0, 0, 1.40),        (0, 0, 1.66),        "chest"),
    ("upper_arm.L", (0.21, 0, 1.34),     (0.28, 0.01, 1.09),  "chest"),
    ("forearm.L",   (0.28, 0.01, 1.09),  (0.30, 0.07, 0.85),  "upper_arm.L"),
    ("hand.L",      (0.30, 0.07, 0.85),  (0.31, 0.09, 0.73),  "forearm.L"),
    ("upper_arm.R", (-0.21, 0, 1.34),    (-0.28, 0.01, 1.09), "chest"),
    ("forearm.R",   (-0.28, 0.01, 1.09), (-0.30, 0.07, 0.85), "upper_arm.R"),
    ("hand.R",      (-0.30, 0.07, 0.85), (-0.31, 0.09, 0.73), "forearm.R"),
    ("thigh.L",     (0.11, 0, 0.92),     (0.12, 0.01, 0.50),  "hips"),
    ("shin.L",      (0.12, 0.01, 0.50),  (0.12, 0.02, 0.13),  "thigh.L"),
    ("foot.L",      (0.12, 0.02, 0.13),  (0.12, 0.22, 0.08),  "shin.L"),
    ("thigh.R",     (-0.11, 0, 0.92),    (-0.12, 0.01, 0.50), "hips"),
    ("shin.R",      (-0.12, 0.01, 0.50), (-0.12, 0.02, 0.13), "thigh.R"),
    ("foot.R",      (-0.12, 0.02, 0.13), (-0.12, 0.22, 0.08), "shin.R"),
]
BONE_NAMES = [b[0] for b in BONES]
# Connected bones (tail of parent == head of child): use_connect where exact.
CONNECTED = {"spine", "chest", "head", "forearm.L", "hand.L", "forearm.R",
             "hand.R", "shin.L", "foot.L", "shin.R", "foot.R"}


def build_armature():
    data = bpy.data.armatures.new("PlayerArmature")
    arm = bpy.data.objects.new("PlayerArmature", data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    made = {}
    for name, head, tail, parent in BONES:
        eb = data.edit_bones.new(name)
        eb.head = head
        eb.tail = tail
        if parent:
            eb.parent = made[parent]
        # Force local axes: Y along bone, X ~ world X (roll 0 equivalent).
        h, t = Vector(head), Vector(tail)
        y = (t - h).normalized()
        x_hint = Vector((1, 0, 0)) if abs(y.x) < 0.9 else Vector((0, 1, 0))
        z = x_hint.cross(y).normalized()
        x = y.cross(z).normalized()
        m = Matrix(((x.x, y.x, z.x, h.x), (x.y, y.y, z.y, h.y),
                    (x.z, y.z, z.z, h.z), (0, 0, 0, 1)))
        eb.matrix = m
        eb.tail = tail  # restore length (matrix assignment preserves it, be safe)
        if name in CONNECTED:
            eb.use_connect = True
        made[name] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


# ---------------------------------------------------------------- character
def build_character(spec):
    arm = build_armature()
    k = spec["key"]
    mats = {
        "skin": make_mat(f"{k}_skin", spec["skin"]),
        "torso": make_mat(f"{k}_torso", spec["torso"]),
        "sleeve": make_mat(f"{k}_sleeve", spec.get("sleeve", spec["torso"])),
        "pants": make_mat(f"{k}_pants", spec["pants"]),
        "shoe": make_mat(f"{k}_shoe", spec["shoe"]),
        "sole": make_mat(f"{k}_sole", spec["sole"]),
        "dark": make_mat(f"{k}_dark", (0.08, 0.08, 0.09)),
        # Extra small-detail materials (runtime web/player_look.js adds matching
        # face/trim/watch accents if these GLBs have not been rebuilt yet).
        "brow": make_mat(f"{k}_brow", spec.get("hair_mat", (0.12, 0.09, 0.07))),
        "mouth": make_mat(f"{k}_mouth", (0.32, 0.16, 0.14), roughness=0.8),
        "lace": make_mat(f"{k}_lace", spec.get("lace_mat", (0.90, 0.88, 0.82))),
        "trim": make_mat(f"{k}_trim", spec.get("trim_mat", spec.get("cap_mat", spec["shoe"]))),
        "watch": make_mat(f"{k}_watch", (0.82, 0.88, 0.92), roughness=0.3),
    }
    forearm_mat = mats["sleeve"] if spec.get("sleeve_long") else mats["skin"]

    # Head + neck + eyes (front = +Y). Face details sit outside the head
    # sphere but clear of the eye boxes: ears, brows, a low-poly nose and a
    # subtle mouth line. All bind to the head bone so they follow IdleLook /
    # emote head turns and BikePedal/CarDrive glance keys.
    add_mesh(arm, f"{k}_head", sphere_geo((0, 0, 1.535), (0.155, 0.145, 0.17)), mats["skin"], "head")
    add_mesh(arm, f"{k}_neck", cylinder_geo((0, 0, 1.30), (0, 0, 1.46), 0.052, 0.048), mats["skin"], "chest")
    for side, sx in (("L", 1), ("R", -1)):
        add_mesh(arm, f"{k}_eye.{side}", box_geo((sx * 0.06, 0.135, 1.565), (0.028, 0.02, 0.045)), mats["dark"], "head")
        add_mesh(arm, f"{k}_ear.{side}", box_geo((sx * 0.151, 0.0, 1.535), (0.032, 0.055, 0.07)), mats["skin"], "head")
        # Outer end tilted down a little: a relaxed, friendly brow line.
        add_mesh(arm, f"{k}_brow.{side}", box_geo((sx * 0.06, 0.135, 1.597), (0.058, 0.022, 0.013), rot_deg=(0, 8 * sx, 0)), mats["brow"], "head")
    add_mesh(arm, f"{k}_nose", box_geo((0, 0.152, 1.536), (0.04, 0.044, 0.052)), mats["skin"], "head")
    add_mesh(arm, f"{k}_mouth", box_geo((0, 0.139, 1.468), (0.06, 0.018, 0.014)), mats["mouth"], "head")

    # Torso (tapered) + pelvis
    add_mesh(arm, f"{k}_torso", tapered_box_geo((0, 0, 0.96), (0.34, 0.21), (0, 0, 1.40), (0.40, 0.23)), mats["torso"], "chest")
    add_mesh(arm, f"{k}_pelvis", box_geo((0, 0, 0.90), (0.36, 0.22, 0.24)), mats["pants"], "hips")

    # Arms (slightly bent rest pose) + shoulder balls + mitten hands
    arm_mat = mats["skin"] if spec.get("tank") else mats["sleeve"]
    for side, sx in (("L", 1), ("R", -1)):
        sh = (sx * 0.205, 0, 1.345)
        el = (sx * 0.28, 0.01, 1.09)
        wr = (sx * 0.30, 0.07, 0.85)
        add_mesh(arm, f"{k}_shoulder.{side}", sphere_geo(sh, (0.075,) * 3, seg=10, rings=6), arm_mat, f"upper_arm.{side}")
        add_mesh(arm, f"{k}_upper_arm.{side}", cylinder_geo(sh, el, 0.062, 0.05), arm_mat, f"upper_arm.{side}")
        if not spec.get("sleeve_long") and not spec.get("tank"):
            # short tee sleeve cuff over top of forearm
            top = Vector(el).lerp(Vector(wr), 0.38)
            add_mesh(arm, f"{k}_sleeve_cuff.{side}", cylinder_geo(el, tuple(top), 0.058, 0.054), mats["sleeve"], f"forearm.{side}")
        add_mesh(arm, f"{k}_forearm.{side}", cylinder_geo(el, wr, 0.05, 0.04), forearm_mat, f"forearm.{side}")
        add_mesh(arm, f"{k}_hand.{side}", box_geo((sx * 0.305, 0.08, 0.78), (0.08, 0.07, 0.14), rot_deg=(-10, 0, 0)), mats["skin"], f"hand.{side}")

    # Wrist watch on the left forearm: dark strap ring + pale dial on the
    # outer (+X) side, just above the wrist. Mirrors web/player_look.js so a
    # future Blender export and the runtime add-on read as the same detail.
    fore_elbow = Vector((0.28, 0.01, 1.09))
    fore_wrist = Vector((0.30, 0.07, 0.85))
    fore_dir = (fore_wrist - fore_elbow).normalized()
    wrist_c = fore_wrist - fore_dir * 0.032
    add_mesh(arm, f"{k}_watch_strap",
             cylinder_geo(tuple(wrist_c - fore_dir * 0.024), tuple(wrist_c + fore_dir * 0.024),
                          0.054, 0.053, sides=10), mats["dark"], "forearm.L")
    add_mesh(arm, f"{k}_watch_dial",
             box_geo(tuple(wrist_c + Vector((0.05, 0.004, 0.0))), (0.024, 0.052, 0.058)),
             mats["watch"], "forearm.L")

    # Legs + shoes/boots. Shoe details bind to the foot bone: three lace bars
    # across the top, a rubber toe cap on low sneakers (not boots), and a heel
    # pull tab. They follow every Walk/Bail/Victory foot key without clipping
    # the existing shoe/sole boxes.
    for side, sx in (("L", 1), ("R", -1)):
        hip = (sx * 0.11, 0, 0.96)
        knee = (sx * 0.12, 0.01, 0.50)
        ank = (sx * 0.12, 0.02, 0.13)
        if spec.get("shorts"):
            mid = tuple(Vector(hip).lerp(Vector(knee), 0.55))
            add_mesh(arm, f"{k}_short_leg.{side}", cylinder_geo(hip, mid, 0.09, 0.078), mats["pants"], f"thigh.{side}")
            add_mesh(arm, f"{k}_thigh_skin.{side}", cylinder_geo(mid, knee, 0.072, 0.064), mats["skin"], f"thigh.{side}")
            add_mesh(arm, f"{k}_shin.{side}", cylinder_geo(knee, ank, 0.06, 0.046), mats["skin"], f"shin.{side}")
            # Rolled shorts cuff in the shirt trim colour, slightly proud of
            # the short leg and ending just past its hem so it reads at distance.
            cuff_a = tuple(Vector(hip).lerp(Vector(knee), 0.48))
            cuff_b = tuple(Vector(hip).lerp(Vector(knee), 0.62))
            add_mesh(arm, f"{k}_shorts_cuff.{side}", cylinder_geo(cuff_a, cuff_b, 0.087, 0.083), mats["trim"], f"thigh.{side}")
        else:
            add_mesh(arm, f"{k}_thigh.{side}", cylinder_geo(hip, knee, 0.088, 0.064), mats["pants"], f"thigh.{side}")
            add_mesh(arm, f"{k}_shin.{side}", cylinder_geo(knee, ank, 0.06, 0.046), mats["pants"], f"shin.{side}")
        if spec.get("boot"):
            add_mesh(arm, f"{k}_boot_shaft.{side}", box_geo((sx * 0.12, 0.015, 0.25), (0.135, 0.165, 0.30)), mats["shoe"], f"shin.{side}")
        add_mesh(arm, f"{k}_shoe.{side}", box_geo((sx * 0.12, 0.07, 0.062), (0.115, 0.28, 0.105)), mats["shoe"], f"foot.{side}")
        add_mesh(arm, f"{k}_sole.{side}", box_geo((sx * 0.12, 0.07, 0.018), (0.125, 0.295, 0.036)), mats["sole"], f"foot.{side}")
        for li, ly in enumerate((0.075, 0.107, 0.139)):
            add_mesh(arm, f"{k}_lace_{li}.{side}", box_geo((sx * 0.12, ly, 0.117), (0.078, 0.017, 0.014)), mats["lace"], f"foot.{side}")
        if not spec.get("boot"):
            add_mesh(arm, f"{k}_toe_cap.{side}", box_geo((sx * 0.12, 0.183, 0.057), (0.122, 0.06, 0.075)), mats["sole"], f"foot.{side}")
        add_mesh(arm, f"{k}_heel_tab.{side}", box_geo((sx * 0.12, -0.079, 0.108), (0.045, 0.022, 0.07)), mats["lace"], f"foot.{side}")

    # Clothing details per variant. Every piece binds to the existing chest,
    # hips or thigh bone, uses the established box/cylinder helpers, and stays
    # proud of the torso by ~5-20 mm so it reads without z-fighting.
    acc = spec["accessory"]
    if acc == "cap":
        # Slate: teal tee pocket, hem band and crew-neck collar (matches cap).
        add_mesh(arm, f"{k}_tee_pocket", box_geo((0.085, 0.120, 1.265), (0.08, 0.02, 0.085)), mats["trim"], "chest")
        add_mesh(arm, f"{k}_tee_hem", tapered_box_geo((0, 0, 0.978), (0.36, 0.226), (0, 0, 1.018), (0.356, 0.224)), mats["trim"], "chest")
        add_mesh(arm, f"{k}_tee_collar", box_geo((0, 0.119, 1.372), (0.15, 0.018, 0.028)), mats["trim"], "chest")
    elif acc == "flannel":
        # Flannel: darker button placket, lower pocket, hem band, and more
        # readable backpack straps (side compression straps + rear buckle).
        add_mesh(arm, f"{k}_flannel_placket", box_geo((0, 0.122, 1.20), (0.036, 0.022, 0.34)), mats["trim"], "chest")
        add_mesh(arm, f"{k}_flannel_pocket", box_geo((0.09, 0.119, 1.047), (0.15, 0.02, 0.052)), mats["trim"], "chest")
        add_mesh(arm, f"{k}_flannel_hem", tapered_box_geo((0, 0, 0.978), (0.36, 0.226), (0, 0, 1.018), (0.356, 0.224)), mats["trim"], "chest")
        for side, sx in (("L", 1), ("R", -1)):
            for zi, zz in enumerate((1.10, 1.28)):
                add_mesh(arm, f"{k}_pack_side_strap_{zi}.{side}", box_geo((sx * 0.155, -0.20, zz), (0.026, 0.15, 0.045)), mats["dark"], "chest")
        add_mesh(arm, f"{k}_pack_buckle", box_geo((0, -0.278, 1.255), (0.10, 0.028, 0.045)), mats["dark"], "chest")
    elif acc == "hoodie":
        # Hoodie: flat drawstrings, kangaroo pocket and ribbed hem band.
        add_mesh(arm, f"{k}_hoodie_pocket", box_geo((0, 0.119, 1.0885), (0.22, 0.022, 0.105)), mats["trim"], "chest")
        add_mesh(arm, f"{k}_hoodie_hem", tapered_box_geo((0, 0, 0.978), (0.36, 0.226), (0, 0, 1.018), (0.356, 0.224)), mats["trim"], "chest")
        for side, sx in (("L", 1), ("R", -1)):
            add_mesh(arm, f"{k}_hoodie_string.{side}", box_geo((sx * 0.045, 0.127, 1.325), (0.016, 0.022, 0.11)), mats["lace"], "chest")
    elif acc == "workwear":
        # Workwear: reflective cross-stripes (two vertical bars front and back
        # crossing the existing horizontal stripe) and a hanging tool loop.
        for side, sx in (("L", 1), ("R", -1)):
            for face, fy in (("front", 1), ("back", -1)):
                for zi, zz, hh in ((0, 1.10, 0.11), (1, 1.29, 0.13)):
                    add_mesh(arm, f"{k}_vest_cross_{zi}_{face}.{side}",
                             box_geo((sx * 0.10, fy * 0.128, zz), (0.045, 0.016, hh)), mats["trim"], "chest")
        add_mesh(arm, f"{k}_tool_loop", box_geo((-0.212, 0.02, 0.86), (0.034, 0.07, 0.14)), mats["dark"], "hips")
        add_mesh(arm, f"{k}_tool_loop_clip", box_geo((-0.233, 0.02, 0.902), (0.018, 0.055, 0.045)), mats["trim"], "hips")
    elif acc == "summer":
        # Summer: tank neckline and chest band trim (front + back), hem band.
        add_mesh(arm, f"{k}_tank_neck_trim", box_geo((0, 0.119, 1.355), (0.16, 0.018, 0.03)), mats["trim"], "chest")
        add_mesh(arm, f"{k}_tank_band_front", box_geo((0, 0.119, 1.20), (0.36, 0.016, 0.04)), mats["trim"], "chest")
        add_mesh(arm, f"{k}_tank_band_back", box_geo((0, -0.119, 1.20), (0.36, 0.016, 0.04)), mats["trim"], "chest")
        add_mesh(arm, f"{k}_tank_hem", tapered_box_geo((0, 0, 0.978), (0.36, 0.226), (0, 0, 1.018), (0.356, 0.224)), mats["trim"], "chest")

    # --- accessories per variant
    if acc == "cap":
        cap = make_mat(f"{k}_cap", spec["cap_mat"])
        # Crown starts above the brow line (z 1.606) and hugs the head sphere,
        # leaving the new brows/eyes clear instead of hiding the forehead.
        add_mesh(arm, f"{k}_cap_top", cylinder_geo((0, 0, 1.606), (0, 0, 1.72), 0.152, 0.14, sides=12), cap, "head")
        add_mesh(arm, f"{k}_cap_brim_back", box_geo((0, -0.20, 1.63), (0.17, 0.16, 0.025), rot_deg=(-8, 0, 0)), cap, "head")
    elif acc == "flannel":
        hair = make_mat(f"{k}_hair", spec["hair_mat"])
        # Hair cap sits slightly higher and shallower at the front so the brow
        # line stays readable while the top/back silhouette is unchanged.
        add_mesh(arm, f"{k}_hair", sphere_geo((0, -0.02, 1.60), (0.168, 0.155, 0.115)), hair, "head")
        pack = make_mat(f"{k}_pack", (0.30, 0.26, 0.13))
        pack_dark = make_mat(f"{k}_pack_dark", (0.20, 0.17, 0.08))
        add_mesh(arm, f"{k}_backpack", box_geo((0, -0.20, 1.18), (0.30, 0.13, 0.40)), pack, "chest")
        add_mesh(arm, f"{k}_backpack_flap", box_geo((0, -0.205, 1.36), (0.32, 0.15, 0.10)), pack_dark, "chest")
        add_mesh(arm, f"{k}_backpack_pocket", box_geo((0, -0.28, 1.10), (0.20, 0.04, 0.18)), pack_dark, "chest")
        for side, sx in (("L", 1), ("R", -1)):
            add_mesh(arm, f"{k}_pack_strap.{side}", box_geo((sx * 0.10, 0.125, 1.22), (0.07, 0.03, 0.30)), pack_dark, "chest")
    elif acc == "hoodie":
        add_mesh(arm, f"{k}_hood", sphere_geo((0, -0.145, 1.42), (0.17, 0.12, 0.19)), mats["sleeve"], "chest")
        hp = make_mat(f"{k}_headphone", (0.10, 0.10, 0.12))
        add_mesh(arm, f"{k}_headphone_band", torus_arc_geo((0, 0, 1.535), 0.175, 0.02), hp, "head")
        for side, sx in (("L", 1), ("R", -1)):
            add_mesh(arm, f"{k}_earcup.{side}", cylinder_geo((sx * 0.20, 0, 1.535), (sx * 0.155, 0, 1.535), 0.062, 0.062, sides=10), hp, "head")
            add_mesh(arm, f"{k}_earcup_accent.{side}", cylinder_geo((sx * 0.205, 0, 1.535), (sx * 0.19, 0, 1.535), 0.034, 0.034, sides=10), mats["shoe"], "head")
    elif acc == "workwear":
        cap = make_mat(f"{k}_cap", spec["cap_mat"])
        # Same brow-clearing cap crown as Slate; front brim unchanged in shape.
        add_mesh(arm, f"{k}_cap_top", cylinder_geo((0, 0, 1.606), (0, 0, 1.72), 0.152, 0.14, sides=12), cap, "head")
        add_mesh(arm, f"{k}_cap_brim_front", box_geo((0, 0.20, 1.63), (0.17, 0.16, 0.025), rot_deg=(-8, 0, 0)), cap, "head")
        hivis = make_mat(f"{k}_hivis", (0.98, 0.42, 0.06))
        refl = make_mat(f"{k}_refl", (0.78, 0.80, 0.82), roughness=0.5)
        # hi-vis vest shell over the grey tee torso (+ horizontal reflective
        # stripe; the vertical cross-stripes are added in the clothing pass).
        add_mesh(arm, f"{k}_vest", tapered_box_geo((0, 0, 1.00), (0.365, 0.24), (0, 0, 1.38), (0.425, 0.26)), hivis, "chest")
        add_mesh(arm, f"{k}_vest_stripe", tapered_box_geo((0, 0, 1.16), (0.40, 0.258), (0, 0, 1.22), (0.41, 0.263)), refl, "chest")
        # tool belt: box strip around the waist (hips) + front pouches/buckle
        belt = make_mat(f"{k}_belt", (0.32, 0.19, 0.10))
        pouch = make_mat(f"{k}_pouch", (0.55, 0.40, 0.22))
        for sname, sy in (("front", 1), ("back", -1)):
            add_mesh(arm, f"{k}_belt_{sname}", box_geo((0, sy * 0.125, 0.97), (0.39, 0.03, 0.09)), belt, "hips")
        for side, sx in (("L", 1), ("R", -1)):
            add_mesh(arm, f"{k}_belt_side.{side}", box_geo((sx * 0.195, 0, 0.97), (0.03, 0.25, 0.09)), belt, "hips")
            add_mesh(arm, f"{k}_belt_pouch.{side}", box_geo((sx * 0.11, 0.16, 0.94), (0.11, 0.05, 0.13)), pouch, "hips")
        add_mesh(arm, f"{k}_belt_buckle", box_geo((0, 0.145, 0.97), (0.09, 0.015, 0.05)), refl, "hips")
    elif acc == "summer":
        hair = make_mat(f"{k}_hair", spec["hair_mat"])
        # messy hair: flattened sphere tufts on top of the head
        add_mesh(arm, f"{k}_hair_tuft", sphere_geo((0, -0.015, 1.625), (0.175, 0.165, 0.085)), hair, "head")
        add_mesh(arm, f"{k}_hair_tuft2", sphere_geo((0.06, -0.06, 1.66), (0.09, 0.09, 0.05)), hair, "head")
        # sunglasses: single dark strip across the eyes
        add_mesh(arm, f"{k}_sunglasses", box_geo((0, 0.148, 1.565), (0.27, 0.028, 0.075)), mats["dark"], "head")
    return arm


# ---------------------------------------------------------------- animation
# Pose-bone local axes (forced in build_armature): X = world X.
#  limbs pointing down: RX+ swings forward, RX- back; RZ- raises .L arm out, RZ+ .R.
#  spine/chest/head pointing up: RX- leans forward; RY+ twists front toward +X;
#  hips: RY = world-Z twist, location local = (world_dx, world_dz, -world_dy).
def _leg(side, thigh, shin, foot):
    return {f"thigh.{side}": thigh, f"shin.{side}": shin, f"foot.{side}": foot}


def _arm(side, upper, fore, hand=(0, 0, 0)):
    return {f"upper_arm.{side}": upper, f"forearm.{side}": fore, f"hand.{side}": hand}


def key_pose(arm, frame, rotations, hips_world=(0, 0, 0), chest_scale=(1, 1, 1)):
    for pb in arm.pose.bones:
        e = rotations.get(pb.name, (0, 0, 0))
        pb.rotation_euler = tuple(math.radians(d) for d in e)
        pb.keyframe_insert("rotation_euler", frame=frame)
    hips = arm.pose.bones["hips"]
    hips.location = (hips_world[0], hips_world[2], -hips_world[1])
    hips.keyframe_insert("location", frame=frame)
    chest = arm.pose.bones["chest"]
    chest.scale = chest_scale
    chest.keyframe_insert("scale", frame=frame)


def build_action(arm, name, keys):
    """keys: list of (frame, rotations, hips_world, chest_scale)."""
    act = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = act
    slot = act.slots.new(id_type="OBJECT", name=arm.name)
    arm.animation_data.action_slot = slot
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    for bone in arm.pose.bones:
        bone.rotation_mode = "XYZ"
    for frame, rot, hips_w, cscale in keys:
        key_pose(arm, frame, rot, hips_w, cscale)
    bpy.ops.object.mode_set(mode="OBJECT")
    return act


def relaxed_legs():
    d = {}
    d.update(_leg("L", (3, 0, -2), (-5, 0, 0), (-1, 4, 0)))
    d.update(_leg("R", (3, 0, 2), (-5, 0, 0), (-1, -4, 0)))
    return d


def arm_hang(upper_rx=2, fore_rx=10, out=6):
    d = {}
    d.update(_arm("L", (upper_rx, 0, -out), (fore_rx, 0, 0)))
    d.update(_arm("R", (upper_rx, 0, out), (fore_rx, 0, 0)))
    return d


def clip_bail():
    # 36f @24fps, non-loop: SkateGlide -> front foot slips + torso pitches
    # forward/sideways + arms windmill -> body drops -> seated slump on the
    # ground (hips head 0.92 -> 0.25), legs sprawled/splayed, R hand planted,
    # head down. Rows like clip_ollie plus dy; R-leg/R-arm angles are
    # probe-solved per key so sole/hand min-z stays >= 0 (FEET Bail lines).
    gL, gR = FOOT_GLIDE_L, FOOT_GLIDE_R
    # frame, dz, dy, Lleg(thRX, shRX, foot, thRZ), Rleg, Larm(up,fore),
    # Rarm, hips, spine, chest, head
    frames = [
        (-0.023, 0.00, (20, -30, gL, -3), (20, -30, gR, 3),
         ((8, 0, -58), (18, 0, -8)), ((-6, 0, 58), (24, 0, 8)),
         (0, 18, -4), (-6, -8, -2), (-6, -10, -4), (-4, -6, 0)),
        (-0.025, 0.04, (30, -12, (-12, 18, -72), -16), (35, -10, (-20, 20, -60), 45),
         ((75, 0, -100), (35, 0, -25)), ((-35, 0, 95), (-25, 0, 20)),
         (0, 16, 10), (-16, -6, 2), (-14, -8, 6), (-10, -2, 4)),
        (-0.22, 0.12, (38, -12, (-18, 12, -55), -26), (50, -25, (-40, -20, -10), 65),
         ((-95, 0, -75), (-45, 0, -15)), ((125, 0, 55), (45, 0, 10)),
         (2, 12, 18), (-26, -4, 6), (-24, -6, 10), (-16, 2, 8)),
        (-0.42, 0.18, (52, -5, (-24, 8, -35), -34), (65, 5, (-40, -20, 15), 45),
         ((145, 0, -45), (55, 0, -10)), ((95, 0, 30), (20, 0, 5)),
         (4, 10, 20), (-32, -2, 8), (-30, -4, 14), (-22, 6, 10)),
        (-0.57, 0.12, (68, -8, (-30, 0, -18), -40), (80, -10, (-40, 20, -10), 45),
         ((55, 0, -40), (45, 0, -10)), ((90, 0, 30), (-15, 0, 0), (-30, 0, 0)),
         (4, 8, 14), (-30, 0, 7), (-28, -2, 11), (-26, 8, 8)),
        (-0.66, 0.02, (80, -8, (-36, 0, -12), -42), (95, -25, (-60, 0, -10), 45),
         ((28, 0, -32), (52, 0, -8)), ((90, 0, 30), (5, 0, 0), (-30, 0, 0)),
         (2, 8, 11), (-28, 0, 6), (-26, 0, 10), (-28, 4, 10)),
        (-0.67, -0.02, (80, -10, (-38, 0, -10), -44), (95, -10, (-40, -20, -10), 25),
         ((22, 0, -28), (58, 0, -6)), ((90, 0, 10), (5, 0, 0), (0, 0, 0)),
         (2, 9, 11), (-30, 0, 7), (-28, 0, 11), (-32, 6, 12)),
    ]
    key_frames = [0, 6, 12, 18, 24, 30, 36]
    keys = []
    for i, (dz, dy, lleg, rleg, larm, rarm, hips, spine, chest, head) in enumerate(frames):
        d = {}
        d.update(_leg("L", (lleg[0], 0, lleg[3]), (lleg[1], 0, 0), lleg[2]))
        d.update(_leg("R", (rleg[0], 0, rleg[3]), (rleg[1], 0, 0), rleg[2]))
        d.update(_arm("L", larm[0], larm[1]))
        d.update(_arm("R", rarm[0], rarm[1], rarm[2] if len(rarm) > 2 else (0, 0, 0)))
        d.update({"hips": hips, "spine": spine, "chest": chest, "head": head})
        keys.append((key_frames[i], d, (0, dy, dz), (1, 1, 1)))
    return keys


def clip_idle_look():
    # Idle variant: slow head turns L/R (chest/spine follow at fractions),
    # breathing scale + arm sway borrowed from clip_idle. Loops to frame 0.
    keys = []
    head_ry = [0, 34, 6, -34, 0]
    for i in range(5):
        d = relaxed_legs()
        d.update(arm_hang(upper_rx=2 + (2 if i % 2 else 0), out=6))
        ry = head_ry[i]
        d.update({
            "hips": (0, 0, -1),
            "spine": (-2, ry * 0.15, 0),
            "chest": (-1, ry * 0.35, 0),
            "head": (-4, ry, 0),
        })
        s = 1.035 if i % 2 else 1.0
        keys.append((i * 12, d, (0, 0, 0), (s, 1.0, s)))
    return keys


def clip_idle():
    keys = []
    head_ry = [0, 8, 0, -8, 0]
    roll = [-1, -3, -1, 2, -1]
    for i in range(5):
        d = relaxed_legs()
        d.update(arm_hang(upper_rx=2 + (2 if i % 2 else 0), out=6))
        d.update({
            "hips": (0, 0, roll[i]),
            "spine": (-2, 0, 0),
            "chest": (-1, 0, 0),
            "head": (-2, head_ry[i], 0),
        })
        s = 1.035 if i % 2 else 1.0
        keys.append((i * 12, d, (0, 0, 0), (s, 1.0, s)))
    return keys


def clip_glide():
    keys = []
    rolls = [-4, 4, -4, 4, -4]
    # dz per roll key so the lower sole sits at z~0.005 (measured, flat soles)
    dzs = [-0.023, -0.014, -0.023, -0.014, -0.023]
    armout = [(58, 58), (68, 50), (58, 58), (50, 68), (58, 58)]
    for i in range(5):
        d = {}
        # both feet sideways on the board (toes toward +X), knees bent
        d.update(_leg("L", (20, 0, -3), (-30, 0, 0), FOOT_GLIDE_L))
        d.update(_leg("R", (20, 0, 3), (-30, 0, 0), FOOT_GLIDE_R))
        d.update({
            "hips": (0, 18, rolls[i]),
            "spine": (-6, -8, rolls[i] * 0.5),
            "chest": (-6, -10, rolls[i]),
            "head": (-4, -6, 0),
        })
        d.update(_arm("L", (8, 0, -armout[i][0]), (18, 0, -8)))
        d.update(_arm("R", (-6, 0, armout[i][1]), (24, 0, 8)))
        keys.append((i * 6, d, (0, 0, dzs[i]), (1, 1, 1)))
    return keys


def clip_push():
    # frame: hips_dz, hips_roll, Lleg, Rleg, Larm, Rarm, twist
    # dz per key measured so board-foot (L) flat sole min-z ~ +0.005;
    # R foot keeps toe-down push shapes (contact at key 1, f12).
    frames = [
        (-0.024, -2, (20, -28, (-12, 21, -81)), (16, -44, (24, 10, 0)),
         ((2, 0, -18), (16, 0, 0)), ((-4, 0, 18), (14, 0, 0)), -6),
        # f6 mid-sweep: toe still tucked so the bezier path to contact
        # at f12 does not dip the toe under the ground mid-swing.
        (-0.024, 0, (18, -25, (-15, 22, -81)), (2, -34, (38, 10, 0)),
         ((-13, 0, -20), (16, 0, 0)), ((13, 0, 20), (17, 0, 0)), -10),
        (-0.024, 2, (17, -23, (-16, 22, -81)), (-16, -34, (8, 8, 0)),
         ((-20, 0, -21), (16, 0, 0)), ((22, 0, 21), (18, 0, 0)), -12),
        (-0.024, 3, (16, -22, (-17, 22, -81)), (-30, -6, (-38, 6, 0)),
         ((-28, 0, -22), (16, 0, 0)), ((30, 0, 22), (20, 0, 0)), -14),
        (-0.049, -3, (28, -38, (-11, 23, -81)), (-10, -52, (10, 0, 0)),
         ((-20, 0, -18), (26, 0, 0)), ((22, 0, 18), (10, 0, 0)), -10),
        (-0.026, 2, (18, -24, (-16, 21, -81)), (26, -64, (16, 15, 0)),
         ((24, 0, -20), (14, 0, 0)), ((-14, 0, 20), (24, 0, 0)), 8),
        None,  # closing = first
    ]
    key_frames = [0, 6, 9, 12, 24, 36, 48]
    keys = []
    for i, fr in enumerate(frames):
        if fr is None:
            fr = frames[0]
        dz, roll, lleg, rleg, larm, rarm, twist = fr
        d = {}
        d.update(_leg("L", (lleg[0], 0, -2), (lleg[1], 0, 0), lleg[2]))
        d.update(_leg("R", (rleg[0], 0, 2), (rleg[1], 0, 0), rleg[2]))
        d.update(_arm("L", larm[0], larm[1]))
        d.update(_arm("R", rarm[0], rarm[1]))
        d.update({
            "hips": (0, 16, roll),
            "spine": (-8, twist * 0.6, 0),
            "chest": (-5, twist, 0),
            "head": (-2, -8, 0),
        })
        keys.append((key_frames[i], d, (0, 0, dz), (1, 1, 1)))
    return keys


def clip_ollie():
    # 24f @24fps: glide -> crouch -> pop -> tuck -> descend -> land -> glide.
    # frame: dz, Lleg(thighRX,shinRX,foot), Rleg, Larm(upper,fore), Rarm,
    #        hips, spine, chest, head
    gL, gR = FOOT_GLIDE_L, FOOT_GLIDE_R
    cL, cR = (-14, 26, -83), (-7, 25, -81)
    tL, tR = (-14, 30, -83), (-6, 29, -81)
    frames = [
        (-0.023, (20, -30, gL), (20, -30, gR),
         ((8, 0, -58), (18, 0, -8)), ((-6, 0, 58), (24, 0, 8)),
         (0, 18, -4), (-6, -8, -2), (-6, -10, -4), (-4, -6, 0)),
        (-0.115, (44, -58, cL), (44, -58, cR),
         ((-28, 0, -26), (8, 0, 0)), ((-28, 0, 26), (8, 0, 0)),
         (0, 18, -2), (-16, -6, -1), (-12, -8, -2), (-8, -6, 0)),
        (0.0, (26, -30, (-15, 18, -83)), (6, -32, (44, 18, -30)),
         ((30, 0, -62), (24, 0, -6)), ((30, 0, 62), (24, 0, 6)),
         (0, 18, 2), (-4, -10, 1), (-2, -12, 2), (-2, -8, 0)),
        (-0.01, (52, -68, tL), (52, -68, tR),
         ((12, 0, -72), (20, 0, -8)), ((12, 0, 72), (20, 0, 8)),
         (0, 16, 0), (-10, -8, 0), (-8, -10, 0), (-6, -6, 0)),
        (-0.065, (44, -58, tL), (44, -58, tR),
         ((10, 0, -64), (18, 0, -6)), ((10, 0, 64), (18, 0, 6)),
         (0, 17, -2), (-10, -8, -1), (-8, -10, -1), (-5, -6, 0)),
        (-0.082, (38, -50, cL), (38, -50, cR),
         ((-4, 0, -55), (18, 0, -4)), ((-4, 0, 55), (18, 0, 4)),
         (0, 18, -3), (-14, -8, -1), (-10, -10, -2), (-6, -6, 0)),
        None,  # closing = first (glide, loop-safe)
    ]
    key_frames = [0, 6, 10, 14, 17, 20, 24]
    keys = []
    for i, fr in enumerate(frames):
        if fr is None:
            fr = frames[0]
        dz, lleg, rleg, larm, rarm, hips, spine, chest, head = fr
        d = {}
        d.update(_leg("L", (lleg[0], 0, -3), (lleg[1], 0, 0), lleg[2]))
        d.update(_leg("R", (rleg[0], 0, 3), (rleg[1], 0, 0), rleg[2]))
        d.update(_arm("L", larm[0], larm[1]))
        d.update(_arm("R", rarm[0], rarm[1]))
        d.update({"hips": hips, "spine": spine, "chest": chest, "head": head})
        keys.append((key_frames[i], d, (0, 0, dz), (1, 1, 1)))
    return keys


_BONE_BY_NAME = {b[0]: b for b in BONES}


def _bone_len(name):
    _, head, tail, _p = _BONE_BY_NAME[name]
    return (Vector(tail) - Vector(head)).length


def _rest_phi(name):
    """Rest bone direction angle from straight-down, +forward (deg)."""
    _, head, tail, _p = _BONE_BY_NAME[name]
    return math.degrees(math.atan2(tail[1] - head[1], -(tail[2] - head[2])))


THIGH_LEN = _bone_len("thigh.L")
SHIN_LEN = _bone_len("shin.L")
THIGH_REST_PHI = _rest_phi("thigh.L")
SHIN_REST_PHI = _rest_phi("shin.L")


def _bike_leg(hy, hz, ay, az):
    """2-link IK (knee forward) in the sagittal plane -> (thighRX, shinRX)."""
    dy, dz = ay - hy, az - hz
    d = min(max(math.hypot(dy, dz), 0.05), (THIGH_LEN + SHIN_LEN) * 0.995)
    phi_a = math.atan2(dy, -dz)
    cos_a = (THIGH_LEN ** 2 + d ** 2 - SHIN_LEN ** 2) / (2 * THIGH_LEN * d)
    phi_t = phi_a + math.acos(max(-1.0, min(1.0, cos_a)))
    ky = hy + THIGH_LEN * math.sin(phi_t)
    kz = hz - THIGH_LEN * math.cos(phi_t)
    phi_s = math.atan2(ay - ky, -(az - kz))
    thigh_rx = math.degrees(phi_t) - THIGH_REST_PHI
    shin_rx = math.degrees(phi_s - phi_t) - (SHIN_REST_PHI - THIGH_REST_PHI)
    return thigh_rx, shin_rx


def clip_bike():
    # Legs IK-solved so the shoe sole centre tracks the pedal circle
    # (BIKE_BB_PLAYER, radius BIKE_CRANK_R; see measure_motion). Phase p:
    # crank angle a=p*45deg from top, rotating forward; R at a, L at a+180.
    # Ankle target = pedal + (0,-0.05,+0.139) (sole centre under ankle when
    # foot is flat: rest offset (0,+0.05,-0.112) + sole-over-pedal 0.027).
    rolls = [0, 2, 3, 2, 0, -2, -3, -2]
    keys = []
    for i in range(9):
        p = i % 8
        a_r = math.radians(p * 45)
        bob = -0.375 - 0.010 * math.cos(2 * a_r)
        hip_y, hip_z = 0.04, REST_HIP_Z + bob
        d = {}
        for side, sx, ang in (("R", -1, a_r), ("L", 1, a_r + math.pi)):
            py = BIKE_BB_PLAYER[1] + BIKE_CRANK_R * math.sin(ang)
            pz = BIKE_BB_PLAYER[2] + BIKE_CRANK_R * math.cos(ang)
            trx, srx = _bike_leg(hip_y, hip_z, py - 0.05, pz + 0.139)
            # thigh RZ = hips roll counters roll-induced lateral foot drift
            d.update(_leg(side, (trx, 0, rolls[p]), (srx, 0, 0),
                          (-(trx + srx) - 2, 0, 0)))
        d.update(_arm("L", (40, 0, -14), (30, 0, 0), (12, 0, 0)))
        d.update(_arm("R", (40, 0, 14), (30, 0, 0), (12, 0, 0)))
        d.update({
            "hips": (0, 0, rolls[p]),
            "spine": (-12, 0, 0),
            "chest": (-10, rolls[p] * 0.5, 0),
            "head": (16, 0, 0),  # head up against the forward lean
        })
        keys.append((i * 6, d, (0, 0.04, bob), (1, 1, 1)))
    return keys


def clip_car():
    keys = []
    head_ry = [6, -3, -8, 3, 6]  # subtle road glances (loop: last = first)
    fore_drift = [0, 3, 0, -3, 0]  # steering-wheel hand drift, +-3 deg
    rolls = [-1.5, 1.5, -1.5, 1.5, -1.5]
    scales = [1.0, 1.03, 1.0, 1.02, 1.0]
    for i in range(5):
        d = {}
        d.update(_leg("L", (82, 0, -4), (-80, 0, 0), (-2, 6, 0)))
        d.update(_leg("R", (82, 0, 4), (-80, 0, 0), (-2, -6, 0)))
        fd = fore_drift[i]
        d.update(_arm("L", (44, 0, -16), (36 + fd, 0, fd * 0.7), (18, 0, 0)))
        d.update(_arm("R", (44, 0, 16), (36 - fd, 0, -fd * 0.7), (18, 0, 0)))
        d.update({
            "hips": (0, 0, rolls[i]),
            "spine": (4, 0, 0),
            "chest": (-2, head_ry[i] * 0.3, 0),
            "head": (-3, head_ry[i], rolls[i] * 0.5),
        })
        s = scales[i]
        keys.append((i * 6, d, (0, -0.03, CAR_HIP_DZ), (s, 1.0, s)))
    return keys


# Walk gait table per leg at eighths of its cycle (0 = heel strike):
# (thighRX, shinRX, foot_abs_pitch) foot_abs 0 = sole flat, + toe up.
WALK_LEG = [(25, -2, 20), (17, -14, 0), (0, -24, -2), (-18, -12, -16),
            (-25, -26, -52), (-16, -38, 2), (0, -45, 4), (18, -12, 8)]


def _walk_leg(phase):
    x = (phase % 1.0) * 8
    i, f = int(x) % 8, x - int(x)
    s = f * f * (3 - 2 * f)
    a, b = WALK_LEG[i], WALK_LEG[(i + 1) % 8]
    return tuple(a[k] + (b[k] - a[k]) * s for k in range(3))


def _rot_x(v, deg):
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a),
            v[0] * math.sin(a) + v[1] * math.cos(a))


def _limb_vec(name):
    _, head, tail, _p = _BONE_BY_NAME[name]
    return (tail[1] - head[1], tail[2] - head[2])


WALK_THIGH_VEC = _limb_vec("thigh.L")
WALK_SHIN_VEC = _limb_vec("shin.L")
# Sole corners relative ankle (sole box centre (0.07,0.018) rel ankle (0.02,0.13)).
WALK_SOLE_CORNERS = [(dy, dz) for dy in (-0.0975, 0.1975)
                     for dz in (-0.13, -0.094)]


def _walk_ankle(thigh, shin, dz):
    ky, kz = _rot_x(WALK_THIGH_VEC, thigh)
    ay, az = _rot_x(WALK_SHIN_VEC, thigh + shin)
    return (ky + ay, REST_HIP_Z + dz + kz + az)


def _walk_sole_min(thigh, shin, foot_rx, dz):
    _ankle_y, ankle_z = _walk_ankle(thigh, shin, dz)
    total = thigh + shin + foot_rx
    return ankle_z + min(_rot_x(c, total)[1] for c in WALK_SOLE_CORNERS)


def _walk_dz(p):
    """Hips dz putting the stance foot's sole min-z at +0.006 (FK-solved)."""
    mins = []
    for phase in (p % 1.0, (p + 0.5) % 1.0):
        if phase < 0.5:  # stance half of that leg's cycle
            th, sh, fa = _walk_leg(phase)
            mins.append(_walk_sole_min(th, sh, fa - (th + sh), 0.0))
    return 0.006 - min(mins)


def clip_walk():
    # 48f @24fps (2s) loop. Keys every 2f from the gait table; hips dz is
    # FK-solved per key so the stance sole sits at +0.006 (measured in
    # measure_motion): dz range ~-0.045..-0.007 (bob +-~0.019, 2 cycles).
    # Thigh +-25, knee flexes in swing (shin lag), foot rolls heel->toe
    # (foot_abs +20 at strike -> 0 flat -> -52 toe-off), arms swing +-20
    # opposite the same-side leg, pelvis yaw +-4 with chest counter-yaw.
    keys = []
    for f in range(0, 49, 2):
        p = f / 48
        c = math.cos(2 * math.pi * p)
        s = math.sin(2 * math.pi * p)
        d = {}
        for side, phase, rz in (("L", p, -2), ("R", p + 0.5, 2)):
            th, sh, fa = _walk_leg(phase)
            d.update(_leg(side, (th, 0, rz), (sh, 0, 0),
                          (fa - (th + sh), 0, 0)))
        d.update(_arm("L", (2 - 20 * c, 0, -7), (19 - 4 * c, 0, 0)))
        d.update(_arm("R", (2 + 20 * c, 0, 7), (19 + 4 * c, 0, 0)))
        d.update({
            "hips": (0, 4 * c, -2 * s),
            "spine": (-4, -2 * c, 0),
            "chest": (-3, -5 * c, 0),
            "head": (-2, 2 * c, 0),
        })
        keys.append((f, d, (0, 0, _walk_dz(p)), (1, 1, 1)))
    return keys


def _stand_legs():
    # Relaxed stand with flat soles (foot_abs ~0); used at hips dz +0.010 so
    # sole min-z stays >= 0 (FEET EmoteWave/Point/Victory lines).
    d = {}
    d.update(_leg("L", (3, 0, -2), (-5, 0, 0), (2, 3, 0)))
    d.update(_leg("R", (3, 0, 2), (-5, 0, 0), (2, -3, 0)))
    return d


def clip_emote_wave():
    # 48f @24fps loop: relaxed stand, R upper arm raised out-up (RZ+142),
    # elbow bent (forearm RZ 48+-24 -> hand above head, swings inboard/
    # outboard 3x over the clip), forearm RX flop + lagging hand, head
    # tilted/yawed toward the wave, L arm hangs. Keys every 4f; f48 == f0
    # (sin completes 3 cycles), hips dz +0.010 flat-footed throughout.
    keys = []
    for f in range(0, 49, 4):
        ph = 2 * math.pi * 3 * f / 48
        br = 2 * math.pi * f / 48
        d = _stand_legs()
        d.update(_arm("L", (2, 0, -6), (12 + 2 * math.sin(br), 0, 0)))
        d.update(_arm("R", (-4, 0, 142),
                      (10 * math.cos(ph), 0, 48 + 24 * math.sin(ph)),
                      (0, 0, 12 * math.sin(ph - 0.7))))
        d.update({
            "hips": (0, 0, -1),
            "spine": (-2, -2, 0),
            "chest": (-1, -3, 2 + math.sin(br)),
            "head": (2 + 2 * math.sin(br), -6, 10),
        })
        keys.append((f, d, (0, 0, 0.010), (1.0, 1.0, 1.0)))
    return keys


def clip_victory():
    # 36f @24fps non-loop: Idle-ish stand -> crouch gather (f3 halfway,
    # f6 dz-0.12 FK-solved flat soles) -> push-off (f9) -> takeoff (f12)
    # -> apex (f18, hips dz+0.25,
    # arms V overhead, legs scissored, toes pointed; airborne by design)
    # -> land absorb crouch (f24, dz-0.08 flat soles) -> settle (f30) ->
    # Idle start-ish end pose (f36, = f0, loop-safe). Grounded keys FK-
    # solved like clip_walk so sole min-z ~ +0.006; measured per FEET line.
    # frame: dz, Lleg(th,sh,foot,thRZ,footRY), Rleg, Larm(up,fore,hand), Rarm,
    #        hips, spine, chest, head
    frames = [
        (0.010, (3, -5, (2, 3, 0), -2), (3, -5, (2, -3, 0), 2),
         ((2, 0, -6), (10, 0, 0), (0, 0, 0)), ((2, 0, 6), (10, 0, 0), (0, 0, 0)),
         (0, 0, -1), (-2, 0, 0), (-1, 0, 0), (-2, 0, 0)),
        (-0.03, (24, -30, (6, 3, 0), -3), (24, -30, (6, -3, 0), 3),
         ((-13, 0, -10), (2, 0, 0), (0, 0, 0)), ((-13, 0, 10), (2, 0, 0), (0, 0, 0)),
         (0, 0, 0), (-9, 0, 0), (-6, 0, 0), (-4, 0, 0)),
        (-0.12, (44, -54, (10, 3, 0), -4), (44, -54, (10, -3, 0), 4),
         ((-28, 0, -14), (-6, 0, 0), (0, 0, 0)), ((-28, 0, 14), (-6, 0, 0), (0, 0, 0)),
         (0, 0, 0), (-16, 0, 0), (-12, 0, 1), (-6, 0, 0)),
        (-0.02, (33, -42, (-2, 2, 0), -3), (27, -36, (2, -2, 0), 3),
         ((14, 0, -50), (7, 0, -8), (0, 0, 0)), ((14, 0, 50), (7, 0, 8), (0, 0, 0)),
         (0, 0, 0), (-7, 0, 0), (-6, 0, 0), (-1, 0, 0)),
        (0.10, (22, -30, (-22, 2, 0), -3), (10, -18, (-25, -2, 0), 3),
         ((55, 0, -85), (20, 0, -15), (0, 0, 0)), ((55, 0, 85), (20, 0, 15), (0, 0, 0)),
         (0, 0, 0), (2, 0, 0), (0, 0, 0), (4, 0, 0)),
        (0.25, (28, -38, (-12, 2, 0), -6), (-20, -10, (-28, -2, 0), 8),
         ((-6, 0, -145), (-4, 0, -18), (0, 0, -8)), ((-6, 0, 145), (-4, 0, 18), (0, 0, 8)),
         (0, -4, 0), (6, -4, 0), (5, -3, 0), (8, -2, 0)),
        (-0.08, (36, -46, (10, 3, 0), -4), (36, -46, (10, -3, 0), 4),
         ((15, 0, -55), (15, 0, -10), (0, 0, 0)), ((15, 0, 55), (15, 0, 10), (0, 0, 0)),
         (0, 0, 0), (-12, 0, 0), (-9, 0, 0), (-4, 0, 0)),
        (-0.02, (20, -26, (6, 3, 0), -2), (20, -26, (6, -3, 0), 2),
         ((6, 0, -22), (10, 0, 0), (0, 0, 0)), ((6, 0, 22), (10, 0, 0), (0, 0, 0)),
         (0, 0, -1), (-6, 0, 0), (-4, 0, 0), (-2, 0, 0)),
        None,  # closing = first (Idle-ish stand, loop-safe)
    ]
    key_frames = [0, 3, 6, 9, 12, 18, 24, 30, 36]
    keys = []
    for i, fr in enumerate(frames):
        if fr is None:
            fr = frames[0]
        dz, lleg, rleg, larm, rarm, hips, spine, chest, head = fr
        d = {}
        d.update(_leg("L", (lleg[0], 0, lleg[3]), (lleg[1], 0, 0), lleg[2]))
        d.update(_leg("R", (rleg[0], 0, rleg[3]), (rleg[1], 0, 0), rleg[2]))
        d.update(_arm("L", larm[0], larm[1], larm[2]))
        d.update(_arm("R", rarm[0], rarm[1], rarm[2]))
        d.update({"hips": hips, "spine": spine, "chest": chest, "head": head})
        keys.append((key_frames[i], d, (0, 0, dz), (1, 1, 1)))
    return keys


def clip_point():
    # 24f @24fps loop: relaxed stand, R arm extended forward pointing
    # (upper RX+~88, elbow near-straight), head/chest/spine yawed toward
    # the pointing (-X) side so the gaze follows the hand, L arm hangs.
    # Small bob on a 5-key cycle; f24 == f0.
    bob = [0, -4, 0, 4, 0]
    head_ry = [-12, -9, -12, -9, -12]
    chest_ry = [-8, -6, -8, -6, -8]
    keys = []
    for i in range(5):
        d = _stand_legs()
        d.update(_arm("L", (2, 0, -8), (14, 0, 0)))
        d.update(_arm("R", (88 + bob[i], 0, 10), (4, 0, 3), (-4, 0, 0)))
        d.update({
            "hips": (0, 0, -1),
            "spine": (-2, chest_ry[i] * 0.4, 0),
            "chest": (-3, chest_ry[i], 0),
            "head": (-2, head_ry[i], 0),
        })
        keys.append((i * 6, d, (0, 0, 0.010), (1, 1, 1)))
    return keys


CLIPS = [("SkatePush", clip_push), ("SkateGlide", clip_glide),
         ("SkateOllie", clip_ollie), ("BikePedal", clip_bike),
         ("CarDrive", clip_car), ("Idle", clip_idle),
         ("Bail", clip_bail), ("IdleLook", clip_idle_look),
         ("Walk", clip_walk), ("EmoteWave", clip_emote_wave),
         ("Victory", clip_victory), ("Point", clip_point)]

# Bike pedal geometry in PLAYER-LOCAL coords. build_vehicles.py: BB at
# (0,-0.05,0.27) vehicle-Blender, crank radius 0.17, pedal centres x=+-0.135.
# game.js GLB_RIDER_OFFSET.bike glTF [0,0.46,0.34] -> vehicle-Blender player
# origin (0,-0.34,0.46), so BB in player space = (0, 0.29, -0.19).
BIKE_BB_PLAYER = (0.0, 0.29, -0.19)
BIKE_CRANK_R = 0.17
BIKE_PEDAL_X = 0.135
SOLE_OVER_PEDAL = 0.027  # sole centre sits this far above pedal centre


def _sole_stats(obj):
    """(min_z, mean Vector) of evaluated mesh verts (armature at origin)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    mean = sum(pts, Vector((0, 0, 0))) / len(pts)
    return min(p.z for p in pts), mean


def pedal_point(side_sign, angle_rad):
    y = BIKE_BB_PLAYER[1] + BIKE_CRANK_R * math.sin(angle_rad)
    z = BIKE_BB_PLAYER[2] + BIKE_CRANK_R * math.cos(angle_rad)
    return Vector((side_sign * BIKE_PEDAL_X, y, z + SOLE_OVER_PEDAL))


def measure_motion(arm, actions, stem, key):
    """Print evaluated sole min-z per clip frame + shoe-to-pedal offsets."""
    scene = bpy.context.scene
    soles = {s: bpy.data.objects[f"{key}_sole.{s}"] for s in ("L", "R")}
    hands = {s: bpy.data.objects[f"{key}_hand.{s}"] for s in ("L", "R")}
    if "Walk" in actions:
        hs_th, hs_sh, _fa = _walk_leg(0.0)
        to_th, to_sh, _fa = _walk_leg(0.5)
        step = (_walk_ankle(hs_th, hs_sh, 0.0)[0]
                - _walk_ankle(to_th, to_sh, 0.0)[0])
        dzs = [_walk_dz(i / 8) for i in range(8)]
        stride = 2 * step
        print(f"WALKSTRIDE {stem} step_m={step:.3f} "
              f"stride_m={stride:.3f}/cycle cycle_s=2.0 "
              f"speed_at_1x_mps={stride / 2:.2f} "
              f"timescale_1.4mps={1.4 / (stride / 2):.2f} "
              f"hips_dz_range=({min(dzs):.3f}..{max(dzs):.3f})")
    plan = [("SkatePush", range(0, 49, 3)), ("SkateGlide", range(0, 25, 6)),
            ("SkateOllie", range(0, 25, 3)), ("BikePedal", range(0, 49, 6)),
            ("Bail", range(0, 37, 3)), ("Walk", range(0, 49, 3)),
            ("EmoteWave", range(0, 49, 6)), ("Victory", range(0, 37, 3)),
            ("Point", range(0, 25, 6))]
    for clip_name, frames in plan:
        if clip_name not in actions:
            continue
        arm.animation_data.action = actions[clip_name]
        for f in frames:
            scene.frame_set(f)
            bpy.context.view_layer.update()
            lz, lm = _sole_stats(soles["L"])
            rz, rm = _sole_stats(soles["R"])
            line = (f"FEET {stem} {clip_name} f{f} "
                    f"Lminz={lz:.3f} Rminz={rz:.3f} "
                    f"Lsole=({lm.x:.2f},{lm.y:.2f},{lm.z:.2f}) "
                    f"Rsole=({rm.x:.2f},{rm.y:.2f},{rm.z:.2f})")
            if clip_name in ("Bail", "Victory"):
                lhz, _ = _sole_stats(hands["L"])
                rhz, _ = _sole_stats(hands["R"])
                hip = arm.pose.bones["hips"].head
                line += (f" HIPz={hip.z:.3f} Lhandminz={lhz:.3f} "
                         f"Rhandminz={rhz:.3f}")
            if clip_name == "BikePedal":
                a = math.radians((f // 6 % 8) * 45)
                lo = (lm - pedal_point(1, a + math.pi)).length
                ro = (rm - pedal_point(-1, a)).length
                hip = arm.pose.bones["hips"].head
                line += (f" PEDALoff L={lo:.3f} R={ro:.3f} "
                         f"hip=({hip.x:.2f},{hip.y:.2f},{hip.z:.2f})")
            print(line)


# ---------------------------------------------------------------- variants
VARIANTS = [
    dict(key="a", name="slate", label="Slate", accessory="cap", cap_mat=(0.05, 0.45, 0.48),
         trim_mat=(0.05, 0.45, 0.48), lace_mat=(0.05, 0.45, 0.48),
         skin=(0.72, 0.47, 0.31), torso=(0.86, 0.62, 0.14), sleeve=(0.86, 0.62, 0.14),
         sleeve_long=False, pants=(0.13, 0.20, 0.38), shoe=(0.92, 0.92, 0.90),
         sole=(0.25, 0.25, 0.27), boot=False),
    dict(key="b", name="flannel", label="Flannel", accessory="flannel", hair_mat=(0.35, 0.20, 0.10),
         trim_mat=(0.36, 0.07, 0.06), lace_mat=(0.86, 0.80, 0.68),
         skin=(0.83, 0.61, 0.43), torso=(0.62, 0.12, 0.10), sleeve=(0.62, 0.12, 0.10),
         sleeve_long=True, pants=(0.20, 0.33, 0.56), shoe=(0.38, 0.22, 0.11),
         sole=(0.16, 0.10, 0.06), boot=True),
    dict(key="c", name="hoodie", label="Hoodie", accessory="hoodie",
         trim_mat=(0.07, 0.085, 0.19), lace_mat=(0.90, 0.88, 0.85),
         skin=(0.46, 0.30, 0.19), torso=(0.10, 0.12, 0.28), sleeve=(0.10, 0.12, 0.28),
         sleeve_long=True, pants=(0.07, 0.07, 0.09), shoe=(0.95, 0.42, 0.05),
         sole=(0.90, 0.88, 0.85), boot=False),
    dict(key="d", name="workwear", label="Workwear", accessory="workwear", cap_mat=(0.10, 0.09, 0.08),
         trim_mat=(0.78, 0.80, 0.82), lace_mat=(0.82, 0.72, 0.55),
         skin=(0.72, 0.50, 0.34), torso=(0.48, 0.49, 0.50), sleeve=(0.48, 0.49, 0.50),
         sleeve_long=False, pants=(0.60, 0.52, 0.34), shoe=(0.34, 0.20, 0.11),
         sole=(0.18, 0.12, 0.08), boot=True),
    dict(key="e", name="summer", label="Summer", accessory="summer", hair_mat=(0.48, 0.32, 0.16),
         trim_mat=(0.04, 0.55, 0.56), lace_mat=(0.92, 0.92, 0.90),
         skin=(0.84, 0.60, 0.42), torso=(0.94, 0.93, 0.90), sleeve=(0.94, 0.93, 0.90),
         sleeve_long=False, tank=True, shorts=True, pants=(0.17, 0.29, 0.54),
         shoe=(0.04, 0.55, 0.56), sole=(0.92, 0.92, 0.90), boot=False),
]

SHOTS = [
    ("SkatePush", 16, (3.6, 1.3, 1.40), (0, -0.05, 0.82), "skate_push"),
    ("BikePedal", 6, (2.7, 3.2, 1.70), (0, 0.05, 0.68), "bike_pedal"),
    ("CarDrive", 6, (2.6, 3.2, 1.65), (0, 0, 0.72), "car_drive"),
]

# Animation-quality proof renders: player2_<key>_<pose>.png
SHOTS2 = [
    ("SkateOllie", 6, (3.6, 1.3, 1.40), (0, -0.05, 0.82), "ollie_crouch"),
    ("SkateOllie", 10, (3.6, 1.3, 1.40), (0, -0.05, 0.85), "ollie_pop"),
    ("SkateOllie", 20, (3.6, 1.3, 1.40), (0, -0.05, 0.82), "ollie_land"),
    ("BikePedal", 0, (3.9, 0.15, 0.75), (0, 0.15, 0.48), "bike_side0"),
    ("BikePedal", 12, (3.9, 0.15, 0.75), (0, 0.15, 0.48), "bike_side1"),
    ("BikePedal", 24, (3.9, 0.15, 0.75), (0, 0.15, 0.48), "bike_side2"),
    ("BikePedal", 36, (3.9, 0.15, 0.75), (0, 0.15, 0.48), "bike_side3"),
    ("CarDrive", 12, (2.6, 3.2, 1.65), (0, 0, 0.72), "car_drive2"),
    ("Bail", 14, (3.4, 1.9, 1.15), (0, 0.05, 0.55), "bail_mid"),
    ("Bail", 36, (3.4, 1.9, 1.15), (0, 0.10, 0.40), "bail_land"),
    ("Walk", 6, (3.8, 0.0, 1.0), (0, 0, 0.82), "walk"),
    ("Walk", 0, (0, 3.6, 1.05), (0, 0, 0.85), "walk_front0"),
    ("Walk", 24, (0, 3.6, 1.05), (0, 0, 0.85), "walk_front24"),
    ("EmoteWave", 8, (0, 4.6, 1.25), (0, 0, 1.00), "wave"),
    ("Victory", 18, (3.6, 3.6, 1.50), (0, 0, 1.05), "victory"),
    ("Point", 12, (4.4, 0.6, 1.15), (0, 0.05, 0.92), "point"),
]


def setup_render_scene():
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.render.resolution_x = 640
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.45, 0.45, 0.48, 1.0)
    bg.inputs[1].default_value = 1.0
    scene.world = world
    sun_data = bpy.data.lights.new("Sun", "SUN")
    sun_data.energy = 3.0
    sun = bpy.data.objects.new("Sun", sun_data)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 55
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    return cam


def look_at(cam, target):
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def build_variant(spec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 0
    scene.frame_end = 48

    arm = build_character(spec)
    actions = {}
    for clip_name, builder in CLIPS:
        actions[clip_name] = build_action(arm, clip_name, builder())

    stem = f"player_{spec['key']}_{spec['name']}"
    measure_motion(arm, actions, stem, spec["key"])

    # leave the saved .blend in a neutral Idle pose at frame 0
    arm.animation_data.action = actions["Idle"]
    scene.frame_set(0)
    bpy.context.view_layer.update()

    blend_path = PLAYER_DIR / f"{stem}.blend"
    glb_path = PLAYER_DIR / f"{stem}.glb"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)

    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_animations=True,
        export_animation_mode="ACTIONS",
        export_anim_slide_to_zero=True,
        export_force_sampling=True,
        export_rest_position_armature=True,
        export_leaf_bone=False,
        export_draco_mesh_compression_enable=False,
        export_meshopt_compression_enable=False,
    )

    # proof renders (camera/lights added after save/export so they stay out)
    cam = setup_render_scene()
    arm.animation_data.action = actions["Idle"]  # rebind after any resets
    for clip_name, frame, cam_loc, target, shot in SHOTS:
        arm.animation_data.action = actions[clip_name]
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        if clip_name in ("BikePedal", "CarDrive"):
            hip_z = arm.pose.bones["hips"].head.z
            print(f"HIPZ {stem} {clip_name} f{frame} hips_head_z={hip_z:.3f}")
        cam.location = cam_loc
        look_at(cam, target)
        out = RENDER_DIR / f"player_{spec['key']}_{shot}.png"
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        print(f"RENDER {out}")
    for clip_name, frame, cam_loc, target, shot in SHOTS2:
        if shot in ("wave", "point") and spec["key"] != "a":
            continue  # shared builder: emote proof renders for A only
        if shot == "victory" and spec["key"] not in ("a", "b"):
            continue  # victory spot-check also on B
        arm.animation_data.action = actions[clip_name]
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        cam.location = cam_loc
        look_at(cam, target)
        out = RENDER_DIR / f"player2_{spec['key']}_{shot}.png"
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        print(f"RENDER {out}")

    mesh_objs = [o for o in arm.children if o.type == "MESH"]
    clip_info = []
    for a in actions.values():
        fr = a.frame_range
        clip_info.append((a.name, int(fr[0]), int(fr[1])))
    print(f"SUMMARY {stem} meshes={len(mesh_objs)} bones={len(arm.data.bones)} "
          f"clips={clip_info} glb_bytes={os.path.getsize(glb_path)} "
          f"blend_bytes={os.path.getsize(blend_path)}")
    return stem, glb_path


def main():
    for spec in VARIANTS:
        build_variant(spec)
    print("BUILD_PLAYER_VARIANTS_DONE")


main()
