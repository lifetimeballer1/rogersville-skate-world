"""Build 5 flat-shaded low-poly rides (skateboard, bicycle, sedan, pickup, SUV)
for the web game, following tools/build_player_variants.py conventions.

Run from repo root:
  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" --background \
      --python tools/build_vehicles.py

Outputs per vehicle (assets/player/vehicles/): .blend + plain .glb (no
Draco/meshopt), plus audit_renders/vehicle_<name>.png proof renders.
Frame: forward = +Y, up = +Z, origin at ground-contact centre, z=0 at wheel
bottoms. Left = +X (same as player GLBs). Wheel/crank objects have their
origin at the hub / bottom bracket so the game can spin/steer them.
Sedan/pickup/SUV side profiles mirror src/rogersville_world/vehicles.py.
"""
import math
import os
from pathlib import Path

import bpy
from mathutils import Euler, Vector

try:
    ROOT = Path(__file__).resolve().parent.parent
except NameError:
    ROOT = Path.cwd()
OUT_DIR = ROOT / "assets" / "player" / "vehicles"
RENDER_DIR = ROOT / "audit_renders"
OUT_DIR.mkdir(parents=True, exist_ok=True)
RENDER_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------- materials
def make_mat(name, rgb, roughness=0.9, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def mats_for(key, body_rgb=None):
    m = {
        "tyre": make_mat(f"{key}_tyre", (0.030, 0.030, 0.035), 0.95),
        "hub": make_mat(f"{key}_hub", (0.72, 0.74, 0.76), 0.35, 0.5),
        "dark": make_mat(f"{key}_dark", (0.070, 0.070, 0.080), 0.85),
        "metal": make_mat(f"{key}_metal", (0.160, 0.160, 0.180), 0.45, 0.6),
        "glass": make_mat(f"{key}_glass", (0.100, 0.160, 0.220), 0.25),
        "headlight": make_mat(f"{key}_headlight", (0.920, 0.900, 0.780), 0.30),
        "taillight": make_mat(f"{key}_taillight", (0.550, 0.040, 0.040), 0.30),
        "plate": make_mat(f"{key}_plate", (0.900, 0.900, 0.870), 0.50),
    }
    if body_rgb is not None:
        m["body"] = make_mat(f"{key}_body", body_rgb, 0.40)
    return m


# ---------------------------------------------------------------- geometry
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


def _basis_u_v(d):
    helper = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    u = helper.cross(d).normalized()
    v = d.cross(u).normalized()
    return u, v


def cylinder_geo(p1, p2, r1, r2=None, sides=10):
    if r2 is None:
        r2 = r1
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


def torus_geo(center, major, tube, arc_seg=24, tube_seg=8):
    """Full torus in the YZ plane (axle along X), centred at `center`."""
    cx, cy, cz = center
    verts = []
    for i in range(arc_seg):
        a = 2 * math.pi * i / arc_seg
        radial = Vector((0, math.cos(a), math.sin(a)))
        c = Vector((cx, cy, cz)) + radial * major
        for j in range(tube_seg):
            b = 2 * math.pi * j / tube_seg
            off = radial * (math.cos(b) * tube) + Vector((1, 0, 0)) * (math.sin(b) * tube)
            verts.append(tuple(c + off))
    faces = []
    for i in range(arc_seg):
        i2 = (i + 1) % arc_seg
        for j in range(tube_seg):
            j2 = (j + 1) % tube_seg
            a0, a1 = i * tube_seg, i2 * tube_seg
            faces.append((a0 + j, a0 + j2, a1 + j2, a1 + j))
    return _outward(verts, faces)


def _signed_volume(verts, faces):
    vol = 0.0
    for f in faces:
        a = Vector(verts[f[0]])
        for k in range(1, len(f) - 1):
            vol += a.dot(Vector(verts[f[k]]).cross(Vector(verts[f[k + 1]]))) / 6.0
    return vol


def _outward(verts, faces):
    if _signed_volume(verts, faces) < 0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def extrude_profile(profile, widths):
    """Extrude a (y,z) side profile across X with per-point half-widths.

    Same construction as vehicles.py _extrude_profile (axis-swapped).
    """
    n = len(profile)
    verts = []
    for side in (-1.0, 1.0):
        for (y, z), w in zip(profile, widths):
            verts.append((side * w, y, z))
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, n + i, n + j, j))
    cy = sum(p[0] for p in profile) / n
    cz = sum(p[1] for p in profile) / n
    avg_w = sum(widths) / n
    for ring_off, flip in ((0, True), (n, False)):
        sx = -avg_w if ring_off == 0 else avg_w
        ci = len(verts)
        verts.append((sx, cy, cz))
        for i in range(n):
            j = (i + 1) % n
            if flip:
                faces.append((ci, ring_off + j, ring_off + i))
            else:
                faces.append((ci, ring_off + i, ring_off + j))
    return _outward(verts, faces)


# ---------------------------------------------------------------- mesh utils
def _link_mesh(name, verts, faces, mat_slots):
    """mat_slots: list of (material, face_count) in face order."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    seen = {}
    for mat, _count in mat_slots:
        if mat.name not in seen:
            seen[mat.name] = len(mesh.materials)
            mesh.materials.append(mat)
    idx = 0
    for mat, count in mat_slots:
        for p in mesh.polygons[idx:idx + count]:
            p.use_smooth = False
            p.material_index = seen[mat.name]
        idx += count
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def add_mesh(name, geo, mat):
    verts, faces = geo
    return _link_mesh(name, verts, faces, [(mat, len(faces))])


def merge_mesh(name, parts):
    """parts: [(geo, mat), ...] merged into one multi-material mesh."""
    verts, faces, slots = [], [], []
    for geo, mat in parts:
        gv, gf = geo
        base = len(verts)
        verts.extend(gv)
        faces.extend(tuple(base + i for i in f) for f in gf)
        slots.append((mat, len(gf)))
    return _link_mesh(name, verts, faces, slots)


def add_empty(name, location):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.empty_display_size = 0.1
    return obj


# ------------------------------------------------------------------ wheels
def wheel_parts(radius, width, mats, spoked=False):
    """ONE wheel builder: tyre (+hub), or bike torus+rim+hub+spokes.

    Returns [(geo, mat), ...] in local space, axle along X, origin at hub.
    """
    if spoked:
        tube = 0.018
        parts = [(torus_geo((0, 0, 0), radius - tube, tube, arc_seg=24, tube_seg=8), mats["tyre"]),
                 (torus_geo((0, 0, 0), radius - 0.045, 0.007, arc_seg=24, tube_seg=6), mats["hub"])]
        for k in range(12):
            a = 2 * math.pi * k / 12
            xo = 0.012 if k % 2 else -0.012
            hub_p = (xo, 0.028 * math.cos(a + 0.35), 0.028 * math.sin(a + 0.35))
            rim_p = (0.0, (radius - 0.05) * math.cos(a), (radius - 0.05) * math.sin(a))
            parts.append((cylinder_geo(hub_p, rim_p, 0.0035, sides=5), mats["hub"]))
        parts.append((cylinder_geo((-width / 2, 0, 0), (width / 2, 0, 0), 0.020, sides=10), mats["hub"]))
        return parts
    parts = [(cylinder_geo((-width / 2, 0, 0), (width / 2, 0, 0), radius, sides=18), mats["tyre"]),
             (cylinder_geo((-width / 2 - 0.002, 0, 0), (width / 2 + 0.002, 0, 0),
                           0.52 * radius, sides=18), mats["hub"]),
             (cylinder_geo((-width / 2 - 0.005, 0, 0), (width / 2 + 0.005, 0, 0),
                           0.17 * radius, sides=10), mats["metal"])]
    return parts


def add_wheel(name, center, radius, width, mats, spoked=False, steer=False):
    wheel = merge_mesh(name, wheel_parts(radius, width, mats, spoked))
    if steer:
        pivot = add_empty(f"steer_{name.split('_', 1)[1]}", center)
        wheel.parent = pivot
        wheel.location = (0, 0, 0)
    else:
        wheel.location = center
    return wheel


def add_car_wheels(mats, wheel_x, wheel_ys, radius, width):
    """wheel_ys = (front_y, rear_y). Front wheels get steer pivots."""
    names = []
    for tag, wy in (("F", wheel_ys[0]), ("R", wheel_ys[1])):
        for side, sx in (("L", 1), ("R", -1)):
            nm = f"wheel_{tag}{side}"
            add_wheel(nm, (sx * wheel_x, wy, radius), radius, width, mats,
                      steer=(tag == "F"))
            names.append(nm)
    return names


# -------------------------------------------------------------- skateboard
def build_skateboard():
    mats = mats_for("skate")
    mats["deck"] = make_mat("skate_deck", (0.060, 0.500, 0.520), 0.55)
    mats["grip"] = make_mat("skate_grip", (0.020, 0.020, 0.025), 0.95)
    mats["stripe"] = make_mat("skate_stripe", (0.920, 0.420, 0.050), 0.6)

    outline = [(-0.41, 0.108), (-0.35, 0.092), (-0.27, 0.082),
               (0.27, 0.082), (0.35, 0.092), (0.41, 0.108),
               (0.41, 0.120), (0.35, 0.104), (0.27, 0.094),
               (-0.27, 0.094), (-0.35, 0.104), (-0.41, 0.120)]
    widths = [0.082, 0.100, 0.105, 0.105, 0.100, 0.082,
              0.082, 0.100, 0.105, 0.105, 0.100, 0.082]
    add_mesh("deck", extrude_profile(outline, widths), mats["deck"])

    grip = extrude_profile([(-0.30, 0.0935), (0.30, 0.0935),
                            (0.30, 0.0975), (-0.30, 0.0975)],
                           [0.100] * 4)
    add_mesh("grip", grip, mats["grip"])
    add_mesh("stripe", box_geo((0, 0, 0.0808), (0.070, 0.520, 0.0025)), mats["stripe"])
    # Underside graphic: white logo disc (teal deck mat centre dot) just below deck underside.
    mats["logo"] = make_mat("skate_logo", (0.920, 0.920, 0.900), 0.6)
    merge_mesh("underside_logo", [
        (cylinder_geo((0, 0, 0.0790), (0, 0, 0.0820), 0.052, sides=20), mats["logo"]),
        (cylinder_geo((0, 0, 0.0770), (0, 0, 0.0795), 0.028, sides=16), mats["deck"]),
    ])

    truck_parts = []
    for wy in (0.29, -0.29):
        truck_parts.append((box_geo((0, wy, 0.072), (0.055, 0.085, 0.020)), mats["metal"]))
        truck_parts.append((box_geo((0, wy, 0.045), (0.150, 0.035, 0.030)), mats["metal"]))
        truck_parts.append((cylinder_geo((0, wy, 0.040), (0, wy, 0.070), 0.009, sides=8), mats["metal"]))
        truck_parts.append((cylinder_geo((-0.100, wy, 0.027), (0.100, wy, 0.027), 0.006, sides=8), mats["metal"]))
    merge_mesh("trucks", truck_parts)

    names = []
    for tag, wy in (("F", 0.29), ("R", -0.29)):
        for side, sx in (("L", 1), ("R", -1)):
            nm = f"wheel_{tag}{side}"
            add_wheel(nm, (sx * 0.088, wy, 0.027), 0.027, 0.020, mats)
            names.append(nm)
    return [], names


# ----------------------------------------------------------------- bicycle
def build_bicycle():
    mats = mats_for("bike")
    mats["frame"] = make_mat("bike_frame", (0.050, 0.450, 0.480), 0.45, 0.1)
    mats["saddle"] = make_mat("bike_saddle", (0.080, 0.060, 0.050), 0.8)

    R = 0.34
    hub_f = (0.0, 0.51, R)
    hub_r = (0.0, -0.51, R)
    bb = (0.0, -0.05, 0.27)
    seat_cluster = (0.0, -0.27, 0.87)
    head_top = (0.0, 0.420, 0.920)
    head_bot = (0.0, 0.455, 0.815)

    tubes = [
        (bb, head_bot, 0.018),                    # down tube
        (seat_cluster, head_top, 0.017),          # top tube
        (bb, seat_cluster, 0.017),                # seat tube
        (head_top, head_bot, 0.020),              # head tube
        ((0.010, 0.450, 0.830), (0.045, hub_f[1], hub_f[2]), 0.011),   # fork L
        ((-0.010, 0.450, 0.830), (-0.045, hub_f[1], hub_f[2]), 0.011),  # fork R
        ((0.0, seat_cluster[1], seat_cluster[2]), (0.045, hub_r[1], hub_r[2]), 0.008),   # seat stay L
        ((0.0, seat_cluster[1], seat_cluster[2]), (-0.045, hub_r[1], hub_r[2]), 0.008),  # seat stay R
        ((0.030, bb[1], bb[2]), (0.045, hub_r[1], hub_r[2]), 0.009),    # chain stay L
        ((-0.030, bb[1], bb[2]), (-0.045, hub_r[1], hub_r[2]), 0.009),  # chain stay R
        (bb, seat_cluster, 0.013),                # (seat tube core, hidden extra taper skip)
        (head_top, (0.0, 0.415, 0.985), 0.013),   # stem
        (seat_cluster, (0.0, -0.285, 0.925), 0.011),  # seat post
    ]
    merge_mesh("frame", [(cylinder_geo(p1, p2, r, sides=10), mats["frame"]) for p1, p2, r in tubes])

    add_wheel("wheel_F", hub_f, R, 0.055, mats, spoked=True)
    add_wheel("wheel_R", hub_r, R, 0.055, mats, spoked=True)

    bar_parts = [
        (cylinder_geo((-0.215, 0.415, 0.985), (0.215, 0.415, 0.985), 0.011, sides=8), mats["metal"]),
        (cylinder_geo((-0.215, 0.415, 0.985), (-0.130, 0.415, 0.985), 0.016, sides=8), mats["dark"]),
        (cylinder_geo((0.130, 0.415, 0.985), (0.215, 0.415, 0.985), 0.016, sides=8), mats["dark"]),
    ]
    for sx in (1, -1):  # brake hoods hint at bar ends
        bar_parts.append((box_geo((sx * 0.195, 0.452, 0.978), (0.034, 0.105, 0.042),
                                  rot_deg=(-18, 0, 0)), mats["dark"]))
    merge_mesh("handlebar", bar_parts)

    add_mesh("saddle", sphere_geo((0, -0.300, 0.942), (0.065, 0.135, 0.028)), mats["saddle"])

    # Chainring + rear cog + chain runs as thin boxes (right side = -X)
    add_mesh("chainring",
             cylinder_geo((-0.052, bb[1], bb[2]), (-0.040, bb[1], bb[2]), 0.095, sides=20),
             mats["metal"])
    add_mesh("rear_cog",
             cylinder_geo((-0.052, hub_r[1], hub_r[2]), (-0.040, hub_r[1], hub_r[2]), 0.045, sides=14),
             mats["metal"])
    chain_runs = [
        ((-0.046, bb[1] - 0.010, bb[2] + 0.080), (-0.046, hub_r[1] + 0.010, hub_r[2] + 0.028)),
        ((-0.046, bb[1] - 0.010, bb[2] - 0.080), (-0.046, hub_r[1] + 0.010, hub_r[2] - 0.028)),
    ]
    chain_parts = []
    for p1, p2 in chain_runs:
        dy, dz = p2[1] - p1[1], p2[2] - p1[2]
        center = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2)
        chain_parts.append((box_geo(center, (0.014, math.hypot(dy, dz), 0.014),
                                    rot_deg=(math.degrees(math.atan2(dz, dy)), 0, 0)), mats["dark"]))
    merge_mesh("chain", chain_parts)

    # Brake calipers hint: small dark boxes astride each wheel top.
    merge_mesh("calipers", [
        (box_geo((0, hub_f[1], hub_f[2] + R - 0.015), (0.050, 0.070, 0.035)), mats["dark"]),
        (box_geo((0, hub_r[1] - 0.020, hub_r[2] + R - 0.015), (0.050, 0.070, 0.035)), mats["dark"]),
    ])

    # Bottle on the down tube (axis along the tube, offset to the rider side).
    tube_dir = (Vector(head_bot) - Vector(bb)).normalized()
    perp = Vector((0, -tube_dir.z, tube_dir.y))
    mid = Vector(bb).lerp(Vector(head_bot), 0.45) + perp * 0.050
    add_mesh("bottle",
             cylinder_geo(tuple(mid - tube_dir * 0.090), tuple(mid + tube_dir * 0.090), 0.032, sides=12),
             mats["plate"])

    # Cranks: origins at the bottom bracket, pedal arms opposite.
    crank_names = []
    ang = math.radians(40)
    for tag, sx, sgn in (("L", 1, 1), ("R", -1, -1)):
        dy, dz = sgn * math.cos(ang), sgn * math.sin(ang)
        x_arm = sx * 0.058
        parts = [
            (box_geo((x_arm, dy * 0.085, dz * 0.085), (0.022, 0.170, 0.032),
                     rot_deg=(sgn * 40, 0, 0)), mats["metal"]),
            (cylinder_geo((x_arm, dy * 0.155, dz * 0.155),
                          (sx * 0.105, dy * 0.170, dz * 0.170), 0.008, sides=8), mats["metal"]),
            (box_geo((sx * 0.135, dy * 0.170, dz * 0.170), (0.100, 0.075, 0.018)), mats["dark"]),
        ]
        crank = merge_mesh(f"crank_{tag}", parts)
        crank.location = bb
        crank_names.append(f"crank_{tag}")
    return [], crank_names


# -------------------------------------------------------------------- cars
def car_details(mats, length, width, door_x, handle_ys):
    hl = length / 2
    trim_parts = [
        (box_geo((0, hl - 0.07, 0.38), (width * 0.92, 0.14, 0.22)), mats["dark"]),    # front bumper
        (box_geo((0, -(hl - 0.07), 0.38), (width * 0.92, 0.14, 0.22)), mats["dark"]),  # rear bumper
        (box_geo((0, hl - 0.09, 0.58), (width * 0.45, 0.18, 0.18)), mats["dark"]),     # grille
    ]
    for sx in (1, -1):
        for wy in handle_ys:
            trim_parts.append((box_geo((sx * door_x, wy, 0.70), (0.018, 0.160, 0.035)), mats["dark"]))
        # side trim strip along the body between the wheel arches (flush, dark)
        trim_parts.append((box_geo((sx * (door_x + 0.004), 0, 0.62),
                                   (0.014, length * 0.44, 0.045)), mats["dark"]))
    merge_mesh("trim", trim_parts)

    # License plates: thin light boxes flush on the bumper faces (no length growth).
    plate_parts = [
        (box_geo((0, hl - 0.007, 0.38), (0.46, 0.014, 0.130)), mats["plate"]),
        (box_geo((0, -(hl - 0.007), 0.38), (0.46, 0.014, 0.130)), mats["plate"]),
    ]
    merge_mesh("plates", plate_parts)

    # Exhaust pipe tip at the rear underside (recessed behind the rear bumper face).
    ex_x = width * 0.28
    add_mesh("exhaust",
             cylinder_geo((ex_x, -(hl - 0.37), 0.24), (ex_x, -(hl - 0.02), 0.24), 0.032, sides=10),
             mats["hub"])

    light_parts = []
    for sx in (1, -1):
        light_parts.append((box_geo((sx * width * 0.30, hl - 0.09, 0.62),
                                    (width * 0.24, 0.18, 0.15)), mats["headlight"]))
        light_parts.append((box_geo((sx * width * 0.30, -(hl - 0.09), 0.62),
                                    (width * 0.24, 0.18, 0.14)), mats["taillight"]))
    merge_mesh("lights", light_parts)


def pillars_and_roof(mats, pillar_ys, pillar_x, pillar_z, pillar_h,
                     roof_center_y, roof_size_y, roof_x, roof_cz, roof_h):
    parts = []
    for wy in pillar_ys:
        for sx in (1, -1):
            # 0.07 thick, callers pass pillar_x so the outer face sits flush with glass
            parts.append(box_geo((sx * pillar_x, wy, pillar_z), (0.07, 0.10, pillar_h)))
    merge_mesh("pillars", [(g, mats["body"]) for g in parts])
    add_mesh("roof", box_geo((0, roof_center_y, roof_cz), (roof_x, roof_size_y, roof_h)), mats["body"])


def mirrors(mats, mirror_y, mirror_x, mirror_z, attach_x):
    """Housing at mirror_x (outer extent unchanged); thin dark stalk reaching
    back to attach_x in the glasshouse/A-pillar base so it isn't floating."""
    parts = []
    inner = mirror_x - 0.06
    stalk_len = inner - attach_x + 0.04
    stalk_cx = attach_x + stalk_len / 2 - 0.02
    for sx in (1, -1):
        parts.append((box_geo((sx * mirror_x, mirror_y, mirror_z), (0.12, 0.08, 0.12)), mats["body"]))
        parts.append((box_geo((sx * stalk_cx, mirror_y, mirror_z - 0.02),
                              (stalk_len, 0.035, 0.035)), mats["dark"]))
    merge_mesh("mirrors", parts)


def build_sedan():
    mats = mats_for("sedan", (0.920, 0.900, 0.825))
    lower = [(2.45, 0.22), (2.47, 0.52), (2.30, 0.68), (1.30, 0.78),
             (-1.60, 0.76), (-2.30, 0.68), (-2.47, 0.52), (-2.45, 0.22),
             (-2.30, 0.18), (-1.86, 0.18), (-1.74, 0.46), (-1.50, 0.58),
             (-1.26, 0.46), (-1.14, 0.18), (1.14, 0.18), (1.26, 0.46),
             (1.50, 0.58), (1.74, 0.46), (1.86, 0.18), (2.30, 0.18)]
    widths = [0.84, 0.92, 0.90, 0.88, 0.88, 0.90, 0.92, 0.84] + [0.80] * 12
    add_mesh("body", extrude_profile(lower, widths), mats["body"])
    cabin = [(1.35, 0.72), (0.95, 1.22), (0.45, 1.42), (-0.45, 1.38),
             (-0.88, 1.12), (-1.15, 0.72)]
    add_mesh("glasshouse", extrude_profile(cabin, [0.80, 0.70, 0.66, 0.66, 0.70, 0.80]), mats["glass"])
    pillars_and_roof(mats, (-0.45, 0.45), 0.625, 1.02, 0.38, 0.0, 1.05, 1.30, 1.42, 0.05)
    mirrors(mats, 0.98, 0.90, 1.08, 0.66)
    add_mesh("antenna", box_geo((0, -0.55, 1.465), (0.030, 0.120, 0.050)), mats["body"])
    car_details(mats, 4.9, 1.85, 0.886, (0.50, -0.55))
    return add_car_wheels(mats, 0.80, (1.50, -1.50), 0.33, 0.24)


def build_pickup():
    mats = mats_for("pickup", (0.620, 0.120, 0.100))
    mats["crate"] = make_mat("pickup_crate", (0.550, 0.380, 0.200), 0.9)
    mats["barrel"] = make_mat("pickup_barrel", (0.150, 0.300, 0.500), 0.5, 0.2)
    lower = [(2.97, 0.38), (2.90, 0.75), (2.35, 0.92), (1.55, 1.02),
             (-0.60, 1.05), (-2.80, 1.02), (-2.97, 0.85), (-2.95, 0.30),
             (-2.80, 0.24), (-2.32, 0.24), (-2.18, 0.52), (-1.85, 0.62),
             (-1.52, 0.52), (-1.38, 0.24), (1.38, 0.24), (1.52, 0.52),
             (1.85, 0.62), (2.18, 0.52), (2.32, 0.24), (2.80, 0.24)]
    widths = [0.94, 1.0, 1.01, 1.0, 1.0, 1.0, 1.0, 0.94] + [0.90] * 12
    add_mesh("body", extrude_profile(lower, widths), mats["body"])
    cab = [(2.25, 0.88), (2.05, 1.55), (1.85, 1.85), (0.75, 1.82),
           (0.35, 1.55), (0.15, 0.88)]
    add_mesh("glasshouse", extrude_profile(cab, [0.92, 0.84, 0.80, 0.80, 0.84, 0.92]), mats["glass"])
    pillars_and_roof(mats, (0.95, 1.70), 0.765, 1.38, 0.42, 1.30, 1.15, 1.58, 1.865, 0.07)
    mirrors(mats, 2.02, 1.00, 1.48, 0.74)
    # Open bed: dark floor, body walls + tailgate
    add_mesh("bed_floor", box_geo((0, -1.42, 1.06), (1.62, 2.85, 0.06)), mats["dark"])
    bed_parts = []
    for sx in (1, -1):
        bed_parts.append(box_geo((sx * 0.93, -1.42, 1.40), (0.09, 2.95, 0.40)))
    bed_parts.append(box_geo((0, -2.92, 1.40), (1.86, 0.09, 0.40)))
    merge_mesh("bed_walls", [(g, mats["body"]) for g in bed_parts])
    add_mesh("bed_crate", box_geo((-0.35, -2.05, 1.365), (0.60, 0.60, 0.55)), mats["crate"])
    add_mesh("bed_barrel", cylinder_geo((0.38, -0.85, 1.09), (0.38, -0.85, 1.81), 0.29, sides=14), mats["barrel"])
    # Spare tyre lying flat in the bed (front-left, clear of crate/barrel) + hub disc on top.
    merge_mesh("bed_spare", [
        (cylinder_geo((-0.42, -0.62, 1.09), (-0.42, -0.62, 1.33), 0.33, sides=18), mats["tyre"]),
        (cylinder_geo((-0.42, -0.62, 1.30), (-0.42, -0.62, 1.345), 0.17, sides=14), mats["hub"]),
    ])
    # Toolbox against the cab wall of the bed, dark lid strip on top.
    merge_mesh("bed_toolbox", [
        (box_geo((0.35, 0.0, 1.27), (0.85, 0.30, 0.36)), mats["hub"]),
        (box_geo((0.35, 0.0, 1.46), (0.87, 0.32, 0.04)), mats["dark"]),
    ])
    car_details(mats, 5.9, 2.02, 1.006, (1.05, 1.95))
    return add_car_wheels(mats, 0.86, (1.85, -1.85), 0.40, 0.28)


def build_suv():
    mats = mats_for("suv", (0.320, 0.420, 0.550))
    lower = [(2.60, 0.32), (2.58, 0.62), (2.30, 0.95), (1.60, 1.10),
             (-2.45, 1.08), (-2.62, 0.95), (-2.60, 0.25), (-2.40, 0.20),
             (-2.15, 0.20), (-2.02, 0.46), (-1.70, 0.56), (-1.38, 0.46),
             (-1.25, 0.20), (1.25, 0.20), (1.38, 0.46), (1.70, 0.56),
             (2.02, 0.46), (2.15, 0.20), (2.40, 0.20)]
    widths = [0.95, 1.02, 1.0, 0.99, 0.99, 1.02, 0.95] + [0.90] * 12
    add_mesh("body", extrude_profile(lower, widths), mats["body"])
    glass = [(2.35, 0.98), (2.05, 1.45), (1.55, 1.82), (-1.95, 1.80),
             (-2.30, 1.62), (-2.35, 0.98)]
    add_mesh("glasshouse", extrude_profile(glass, [0.92, 0.84, 0.82, 0.82, 0.86, 0.92]), mats["glass"])
    pillars_and_roof(mats, (-1.20, 0.20, 1.50), 0.785, 1.42, 0.38, -0.20, 3.60, 1.62, 1.825, 0.05)
    mirrors(mats, 1.98, 1.00, 1.45, 0.73)
    rail_parts = []
    for sx in (1, -1):
        rail_parts.append(box_geo((sx * 0.55, -0.20, 1.885), (0.05, 3.20, 0.07)))
    merge_mesh("roof_rails", [(g, mats["dark"]) for g in rail_parts])
    car_details(mats, 5.2, 2.05, 0.996, (1.15, -0.05, -1.25))
    return add_car_wheels(mats, 0.88, (1.70, -1.70), 0.38, 0.27)


# ---------------------------------------------------------- paint variants
# Variants wrap the base builders (same nodes/origins/wheels) and only add
# paint + accessories kept inside the base silhouette envelope, so the
# overall dims stay identical to the base vehicle.
def _recolor(key, rgb, roughness=None):
    """Retint the base builder's `<key>_body` material for a variant."""
    bsdf = next(n for n in bpy.data.materials.get(key + "_body").node_tree.nodes
                if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    if roughness is not None:
        bsdf.inputs["Roughness"].default_value = roughness


def build_sedan_police():
    wheels = build_sedan()
    _recolor("sedan", (0.900, 0.900, 0.900), 0.35)
    black = make_mat("sedan_police_black", (0.030, 0.030, 0.035), 0.50)
    red = make_mat("sedan_police_red", (0.850, 0.040, 0.040), 0.30)
    blue = make_mat("sedan_police_blue", (0.050, 0.100, 0.850), 0.30)
    # Two-tone: black door panels + hood/trunk bands over the white body.
    band_parts = []
    for sx in (1, -1):
        band_parts.append((box_geo((sx * 0.898, -0.05, 0.60), (0.034, 1.80, 0.34)), black))
    band_parts.append((box_geo((0, 1.82, 0.735), (1.10, 0.85, 0.055), rot_deg=(-6, 0, 0)), black))
    band_parts.append((box_geo((0, -1.92, 0.730), (1.10, 0.65, 0.055), rot_deg=(6, 0, 0)), black))
    merge_mesh("police_bands", band_parts)
    # Roof light bar (red/blue halves): top stays below the antenna tip (1.49).
    merge_mesh("light_bar", [
        (box_geo((0, 0, 1.420), (1.12, 0.24, 0.070)), black),
        (box_geo((0.285, 0, 1.460), (0.55, 0.20, 0.055)), red),
        (box_geo((-0.285, 0, 1.460), (0.55, 0.20, 0.055)), blue),
    ])
    # Push bumper frame flush inside the front face (body front y=2.47).
    push_parts = []
    for bx in (0.42, -0.42):
        push_parts.append((box_geo((bx, 2.430, 0.48), (0.070, 0.070, 0.44)), black))
        push_parts.append((box_geo((bx, 2.330, 0.48), (0.060, 0.20, 0.060)), black))
    for bz in (0.66, 0.48, 0.30):
        push_parts.append((box_geo((0, 2.430, bz), (0.91, 0.060, 0.070)), black))
    merge_mesh("push_bumper", push_parts)
    return wheels


def build_sedan_taxi():
    wheels = build_sedan()
    _recolor("sedan", (0.920, 0.680, 0.040), 0.40)
    sign = make_mat("sedan_taxi_sign", (0.950, 0.920, 0.800), 0.40)
    trim = make_mat("sedan_taxi_trim", (0.050, 0.050, 0.055), 0.60)
    # Low roof sign kept under the antenna tip so the silhouette is unchanged.
    merge_mesh("roof_sign", [
        (box_geo((0, 0, 1.425), (0.66, 0.22, 0.120)), sign),
        (box_geo((0, 0, 1.462), (0.68, 0.24, 0.024)), trim),
    ])
    return wheels


def build_pickup_farm():
    wheels = build_pickup()
    _recolor("pickup", (0.230, 0.470, 0.390), 0.65)
    rail = bpy.data.materials.get("pickup_metal")
    # Tube rails around the bed top (bed wall top z=1.60; cab roof is 1.90).
    parts = []
    for sx in (1, -1):
        parts.append((box_geo((sx * 0.93, -1.42, 1.630), (0.050, 2.90, 0.050)), rail))
        for py in (-2.80, -1.42, -0.05):
            parts.append((box_geo((sx * 0.93, py, 1.560), (0.050, 0.050, 0.170)), rail))
    parts.append((box_geo((0, -2.90, 1.630), (1.86, 0.050, 0.050)), rail))
    parts.append((box_geo((0, 0.02, 1.630), (1.86, 0.050, 0.050)), rail))
    merge_mesh("bed_rails", parts)
    return wheels


def build_suv_trail():
    wheels = build_suv()
    _recolor("suv", (0.270, 0.310, 0.170), 0.60)
    metal = bpy.data.materials.get("suv_metal")
    hub = bpy.data.materials.get("suv_hub")
    # Roof-rack crossbars between the existing rails (rail top z=1.92).
    merge_mesh("roof_rack", [
        (box_geo((0, ry, 1.885), (1.15, 0.070, 0.050)), metal)
        for ry in (1.20, -0.20, -1.60)
    ])
    # Bull bar inside the front face (body front y=2.60) + skid plate hint.
    bull_parts = []
    for bx in (0.30, -0.30):
        bull_parts.append((box_geo((bx, 2.520, 0.650), (0.070, 0.080, 0.560)), metal))
        bull_parts.append((box_geo((bx, 2.400, 0.480), (0.070, 0.170, 0.070)), metal))
    for bz in (0.880, 0.650, 0.420):
        bull_parts.append((box_geo((0, 2.520, bz), (0.67, 0.070, 0.070)), metal))
    merge_mesh("bull_bar", bull_parts)
    add_mesh("skid_plate",
             box_geo((0, 2.300, 0.250), (0.950, 0.550, 0.040), rot_deg=(14, 0, 0)), hub)
    return wheels


# ------------------------------------------------------- longboard / ebike / atv
# New vehicle types appended after the original five; existing builders and
# their outputs are untouched. Same frame/material/node conventions.
def build_longboard():
    mats = mats_for("longboard")
    wood = make_mat("longboard_wood", (0.560, 0.380, 0.200), 0.65)
    wood_light = make_mat("longboard_wood_light", (0.640, 0.450, 0.250), 0.65)
    mats["grip"] = make_mat("longboard_grip", (0.020, 0.020, 0.025), 0.95)
    mats["teal"] = make_mat("longboard_teal", (0.050, 0.450, 0.480), 0.55)

    # 1.00 x 0.24 deck, kicktail only at the rear (-Y), flat front tip.
    outline = [(0.50, 0.078), (0.38, 0.075), (0.0, 0.075), (-0.35, 0.075),
               (-0.43, 0.083), (-0.50, 0.108), (-0.50, 0.128), (-0.43, 0.103),
               (-0.35, 0.093), (0.0, 0.093), (0.38, 0.093), (0.50, 0.096)]
    # Constant half-width: varying widths make extrude_profile's side-cap fan
    # overshoot the thin deck and poke through the grip as spikes.
    widths = [0.120] * len(outline)
    add_mesh("deck", extrude_profile(outline, widths), wood)

    grip = extrude_profile([(-0.36, 0.0940), (0.46, 0.0940),
                            (0.46, 0.0970), (-0.36, 0.0970)], [0.110] * 4)
    add_mesh("grip", grip, mats["grip"])

    # Underside: wood panel + teal centre stripe below it.
    merge_mesh("underside", [
        (extrude_profile([(-0.42, 0.0725), (0.42, 0.0725),
                          (0.42, 0.0755), (-0.42, 0.0755)],
                         [0.085, 0.085, 0.085, 0.085]), wood_light),
        (box_geo((0, 0, 0.0710), (0.075, 0.720, 0.0025)), mats["teal"]),
    ])

    # Drop-through trucks: baseplate on top of the deck, hanger/axle below.
    truck_parts = []
    for wy in (0.32, -0.32):
        truck_parts.append((box_geo((0, wy, 0.099), (0.110, 0.150, 0.010)), mats["metal"]))
        truck_parts.append((cylinder_geo((0, wy, 0.045), (0, wy, 0.095), 0.010, sides=8), mats["metal"]))
        truck_parts.append((box_geo((0, wy, 0.043), (0.190, 0.040, 0.022)), mats["metal"]))
        truck_parts.append((cylinder_geo((-0.130, wy, 0.035), (0.130, wy, 0.035), 0.006, sides=8), mats["metal"]))
    merge_mesh("trucks", truck_parts)

    cream = make_mat("longboard_wheel", (0.920, 0.870, 0.720), 0.85)
    wheel_mats = dict(mats)
    wheel_mats["tyre"] = cream
    wheel_mats["hub"] = make_mat("longboard_wheel_hub", (0.780, 0.740, 0.660), 0.70)
    names = []
    for tag, wy in (("F", 0.32), ("R", -0.32)):
        for side, sx in (("L", 1), ("R", -1)):
            nm = f"wheel_{tag}{side}"
            add_wheel(nm, (sx * 0.112, wy, 0.035), 0.035, 0.034, wheel_mats)
            names.append(nm)
    return [], names


def _fat_wheel(name, center, radius, mats, tube=0.045):
    """Bike wheel like wheel_parts(spoked=True) but with a fat torus tyre."""
    parts = [(torus_geo((0, 0, 0), radius - tube, tube, arc_seg=24, tube_seg=10), mats["tyre"]),
             (torus_geo((0, 0, 0), radius - 0.065, 0.009, arc_seg=24, tube_seg=6), mats["hub"])]
    for k in range(12):
        a = 2 * math.pi * k / 12
        xo = 0.016 if k % 2 else -0.016
        hub_p = (xo, 0.032 * math.cos(a + 0.35), 0.032 * math.sin(a + 0.35))
        rim_p = (0.0, (radius - 0.07) * math.cos(a), (radius - 0.07) * math.sin(a))
        parts.append((cylinder_geo(hub_p, rim_p, 0.0035, sides=5), mats["hub"]))
    parts.append((cylinder_geo((-0.045, 0, 0), (0.045, 0, 0), 0.022, sides=10), mats["hub"]))
    wheel = merge_mesh(name, parts)
    wheel.location = center
    return wheel


def build_ebike():
    mats = mats_for("ebike")
    mats["frame"] = make_mat("ebike_frame", (0.800, 0.320, 0.090), 0.45, 0.1)
    mats["saddle"] = make_mat("ebike_saddle", (0.080, 0.060, 0.050), 0.8)
    mats["battery"] = make_mat("ebike_battery", (0.075, 0.075, 0.085), 0.55, 0.2)

    R = 0.33
    hub_f = (0.0, 0.52, R)
    hub_r = (0.0, -0.52, R)
    bb = (0.0, -0.06, 0.27)
    seat_cluster = (0.0, -0.27, 0.85)
    head_top = (0.0, 0.420, 0.910)
    head_bot = (0.0, 0.455, 0.810)
    low_mid = (0.0, 0.080, 0.600)        # low step-through top tube
    seat_join = (0.0, -0.170, 0.575)     # meets the seat tube well below the saddle

    tubes = [
        (bb, head_bot, 0.021),                    # down tube (battery mounts on it)
        (low_mid, head_bot, 0.018),               # step-through top tube, front leg
        (seat_join, low_mid, 0.018),              # step-through top tube, low run
        (bb, seat_cluster, 0.018),                # seat tube
        (head_top, head_bot, 0.022),              # head tube
        ((0.012, 0.450, 0.830), (0.055, hub_f[1], hub_f[2]), 0.012),   # fork L
        ((-0.012, 0.450, 0.830), (-0.055, hub_f[1], hub_f[2]), 0.012),  # fork R
        ((0.0, seat_cluster[1], seat_cluster[2]), (0.055, hub_r[1], hub_r[2]), 0.009),   # seat stay L
        ((0.0, seat_cluster[1], seat_cluster[2]), (-0.055, hub_r[1], hub_r[2]), 0.009),  # seat stay R
        ((0.035, bb[1], bb[2]), (0.055, hub_r[1], hub_r[2]), 0.010),    # chain stay L
        ((-0.035, bb[1], bb[2]), (-0.055, hub_r[1], hub_r[2]), 0.010),  # chain stay R
        (head_top, (0.0, 0.415, 0.980), 0.014),   # stem
        (seat_cluster, (0.0, -0.285, 0.925), 0.012),  # seat post
    ]
    merge_mesh("frame", [(cylinder_geo(p1, p2, r, sides=10), mats["frame"]) for p1, p2, r in tubes])

    _fat_wheel("wheel_F", hub_f, R, mats, tube=0.045)
    _fat_wheel("wheel_R", hub_r, R, mats, tube=0.045)

    bar_parts = [
        (cylinder_geo((-0.215, 0.415, 0.985), (0.215, 0.415, 0.985), 0.011, sides=8), mats["metal"]),
        (cylinder_geo((-0.215, 0.415, 0.985), (-0.130, 0.415, 0.985), 0.016, sides=8), mats["dark"]),
        (cylinder_geo((0.130, 0.415, 0.985), (0.215, 0.415, 0.985), 0.016, sides=8), mats["dark"]),
    ]
    for sx in (1, -1):  # brake hoods hint at bar ends (as bicycle)
        bar_parts.append((box_geo((sx * 0.195, 0.452, 0.978), (0.034, 0.105, 0.042),
                                  rot_deg=(-18, 0, 0)), mats["dark"]))
    merge_mesh("handlebar", bar_parts)

    add_mesh("saddle", sphere_geo((0, -0.300, 0.942), (0.070, 0.140, 0.030)), mats["saddle"])

    # Bottom-bracket motor drum + cranks (crank construction follows bicycle).
    add_mesh("motor", cylinder_geo((-0.058, bb[1], bb[2]), (0.058, bb[1], bb[2]), 0.088, sides=18),
             mats["dark"])

    # Battery box strapped along the down tube, with a metal top strip.
    tube_dir = (Vector(head_bot) - Vector(bb)).normalized()
    perp = Vector((0, -tube_dir.z, tube_dir.y))
    rot_x = math.degrees(math.atan2(tube_dir.z, tube_dir.y))
    mid = Vector(bb).lerp(Vector(head_bot), 0.46) + perp * 0.060
    top_mid = Vector(bb).lerp(Vector(head_bot), 0.46) + perp * 0.108
    merge_mesh("battery", [
        (box_geo(tuple(mid), (0.078, 0.360, 0.090), rot_deg=(rot_x, 0, 0)), mats["battery"]),
        (box_geo(tuple(top_mid), (0.082, 0.300, 0.016), rot_deg=(rot_x, 0, 0)), mats["hub"]),
    ])

    # Rear rack: platform, stays to the rear hub and up to the seat cluster.
    rack_parts = [(box_geo((0, -0.430, 0.720), (0.340, 0.380, 0.025)), mats["metal"])]
    for sx in (1, -1):
        rack_parts.append((cylinder_geo((sx * 0.140, -0.280, 0.715),
                                        (sx * 0.050, hub_r[1], hub_r[2] + 0.020), 0.009, sides=8), mats["metal"]))
        rack_parts.append((cylinder_geo((sx * 0.140, -0.560, 0.715),
                                        (sx * 0.050, hub_r[1], hub_r[2] + 0.020), 0.009, sides=8), mats["metal"]))
        rack_parts.append((cylinder_geo((sx * 0.140, -0.280, 0.715),
                                        (0.0, -0.260, 0.800), 0.008, sides=8), mats["metal"]))
    merge_mesh("rear_rack", rack_parts)

    # Pannier boxes hung either side of the rear wheel under the rack.
    pannier_parts = []
    for sx in (1, -1):
        pannier_parts.append((box_geo((sx * 0.200, -0.430, 0.500), (0.130, 0.380, 0.340)), mats["dark"]))
        pannier_parts.append((box_geo((sx * 0.200, -0.430, 0.678), (0.142, 0.400, 0.040)), mats["frame"]))
        pannier_parts.append((box_geo((sx * 0.268, -0.430, 0.550), (0.006, 0.240, 0.050)), mats["plate"]))
        for py in (-0.350, -0.520):
            pannier_parts.append((box_geo((sx * 0.200, py, 0.698), (0.050, 0.050, 0.045)), mats["dark"]))
    merge_mesh("panniers", pannier_parts)

    # Headlight box on a short bracket off the fork crown.
    merge_mesh("headlight", [
        (cylinder_geo((0, 0.460, 0.835), (0, 0.505, 0.835), 0.012, sides=8), mats["metal"]),
        (box_geo((0, 0.520, 0.835), (0.120, 0.070, 0.100)), mats["dark"]),
        (box_geo((0, 0.558, 0.835), (0.100, 0.018, 0.080)), mats["headlight"]),
    ])

    # Chainring + rear cog + chain runs (right side = -X), as bicycle.
    add_mesh("chainring",
             cylinder_geo((-0.048, bb[1], bb[2]), (-0.062, bb[1], bb[2]), 0.095, sides=20),
             mats["metal"])
    add_mesh("rear_cog",
             cylinder_geo((-0.048, hub_r[1], hub_r[2]), (-0.062, hub_r[1], hub_r[2]), 0.045, sides=14),
             mats["metal"])
    chain_runs = [
        ((-0.060, bb[1] - 0.010, bb[2] + 0.080), (-0.060, hub_r[1] + 0.010, hub_r[2] + 0.028)),
        ((-0.060, bb[1] - 0.010, bb[2] - 0.080), (-0.060, hub_r[1] + 0.010, hub_r[2] - 0.028)),
    ]
    chain_parts = []
    for p1, p2 in chain_runs:
        dy, dz = p2[1] - p1[1], p2[2] - p1[2]
        center = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2)
        chain_parts.append((box_geo(center, (0.014, math.hypot(dy, dz), 0.014),
                                    rot_deg=(math.degrees(math.atan2(dz, dy)), 0, 0)), mats["dark"]))
    merge_mesh("chain", chain_parts)

    # Cranks: origins at the bottom bracket, pedal arms opposite (as bicycle).
    crank_names = []
    ang = math.radians(40)
    for tag, sx, sgn in (("L", 1, 1), ("R", -1, -1)):
        dy, dz = sgn * math.cos(ang), sgn * math.sin(ang)
        x_arm = sx * 0.075
        parts = [
            (box_geo((x_arm, dy * 0.085, dz * 0.085), (0.022, 0.170, 0.032),
                     rot_deg=(sgn * 40, 0, 0)), mats["metal"]),
            (cylinder_geo((x_arm, dy * 0.155, dz * 0.155),
                          (sx * 0.120, dy * 0.170, dz * 0.170), 0.008, sides=8), mats["metal"]),
            (box_geo((sx * 0.150, dy * 0.170, dz * 0.170), (0.100, 0.075, 0.018)), mats["dark"]),
        ]
        crank = merge_mesh(f"crank_{tag}", parts)
        crank.location = bb
        crank_names.append(f"crank_{tag}")
    return [], crank_names


def build_atv():
    mats = mats_for("atv", (0.320, 0.360, 0.180))
    mats["tan"] = make_mat("atv_tan", (0.620, 0.520, 0.350), 0.60)
    mats["crate"] = make_mat("atv_crate", (0.550, 0.380, 0.200), 0.9)

    # Chunky layered body: main tub, sloped nose, rear deck, side stripes.
    body_parts = [
        (box_geo((0, 0, 0.520), (0.780, 1.550, 0.380)), mats["body"]),
        (box_geo((0, 0.750, 0.620), (0.720, 0.550, 0.300), rot_deg=(-15, 0, 0)), mats["body"]),
        (box_geo((0, -0.780, 0.600), (0.760, 0.500, 0.340)), mats["body"]),
        (box_geo((0, 0.350, 0.750), (0.360, 0.450, 0.180)), mats["tan"]),  # tank spine
    ]
    for sx in (1, -1):
        body_parts.append((box_geo((sx * 0.395, 0.150, 0.550), (0.016, 0.900, 0.120)), mats["tan"]))
    merge_mesh("body", body_parts)

    trim_parts = [
        (box_geo((0, 0.990, 0.480), (0.600, 0.120, 0.280)), mats["dark"]),    # front bumper/grille block
        (box_geo((0, 0.960, 0.680), (0.360, 0.050, 0.120)), mats["dark"]),    # headlight housing
    ]
    for sx in (1, -1):  # footwells clear of the main tub
        trim_parts.append((box_geo((sx * 0.430, -0.020, 0.300), (0.260, 0.750, 0.070)), mats["dark"]))
    merge_mesh("trim", trim_parts)

    merge_mesh("lights", [
        (box_geo((0, 0.990, 0.680), (0.300, 0.016, 0.090)), mats["headlight"]),
        (box_geo((0, -1.020, 0.680), (0.300, 0.050, 0.100)), mats["taillight"]),
    ])

    # Stepped seat: low front nose, main pad, raised rear pad.
    merge_mesh("seat", [
        (box_geo((0, 0.120, 0.740), (0.420, 0.300, 0.120)), mats["dark"]),
        (box_geo((0, -0.250, 0.780), (0.520, 0.750, 0.160)), mats["dark"]),
        (box_geo((0, -0.480, 0.920), (0.500, 0.380, 0.140), rot_deg=(-8, 0, 0)), mats["dark"]),
    ])

    # Steering column, handlebar with grips and centre pad (top z ~1.11).
    bar_parts = [
        (cylinder_geo((0, 0.480, 0.720), (0, 0.380, 1.050), 0.030, sides=10), mats["metal"]),
        (cylinder_geo((-0.340, 0.360, 1.080), (0.340, 0.360, 1.080), 0.022, sides=10), mats["metal"]),
        (cylinder_geo((-0.360, 0.360, 1.080), (-0.240, 0.360, 1.080), 0.032, sides=10), mats["dark"]),
        (cylinder_geo((0.240, 0.360, 1.080), (0.360, 0.360, 1.080), 0.032, sides=10), mats["dark"]),
        (box_geo((0, 0.360, 1.080), (0.160, 0.080, 0.090)), mats["tan"]),
    ]
    merge_mesh("handlebar", bar_parts)

    # Fender boxes flat over each wheel (wheel top z=0.56, fender underside 0.565).
    fender_parts = []
    for sx in (1, -1):
        for wy in (0.680, -0.680):
            fender_parts.append((box_geo((sx * 0.440, wy, 0.600), (0.270, 0.660, 0.070)), mats["body"]))
    merge_mesh("fenders", fender_parts)

    # Front + rear racks: platform plus a low perimeter rail on short posts.
    rack_parts = [
        (box_geo((0, 0.830, 0.870), (0.620, 0.380, 0.035)), mats["dark"]),
        (box_geo((0, -0.840, 0.880), (0.660, 0.420, 0.035)), mats["dark"]),
    ]
    for sx in (1, -1):
        rack_parts.append((box_geo((sx * 0.290, 0.830, 0.905), (0.030, 0.380, 0.030)), mats["metal"]))
        rack_parts.append((box_geo((sx * 0.315, -0.840, 0.915), (0.030, 0.420, 0.030)), mats["metal"]))
    rack_parts.append((box_geo((0, 1.005, 0.905), (0.610, 0.030, 0.030)), mats["metal"]))
    rack_parts.append((box_geo((0, 0.655, 0.905), (0.610, 0.030, 0.030)), mats["metal"]))
    rack_parts.append((box_geo((0, -1.035, 0.915), (0.660, 0.030, 0.030)), mats["metal"]))
    rack_parts.append((box_geo((0, -0.645, 0.915), (0.660, 0.030, 0.030)), mats["metal"]))
    for sx in (1, -1):
        for py, pz in ((0.690, 0.820), (0.970, 0.820)):
            rack_parts.append((box_geo((sx * 0.260, py, pz), (0.040, 0.040, 0.100)), mats["metal"]))
        for py in (-0.680, -1.000):
            rack_parts.append((box_geo((sx * 0.280, py, 0.830), (0.040, 0.040, 0.090)), mats["metal"]))
    merge_mesh("racks", rack_parts)

    # Crate strapped on the rear rack, with lid and dark bands.
    merge_mesh("crate", [
        (box_geo((0, -0.850, 1.008), (0.520, 0.340, 0.220)), mats["crate"]),
        (box_geo((0, -0.850, 1.125), (0.550, 0.370, 0.025)), mats["tan"]),
        (box_geo((0, -0.950, 1.008), (0.535, 0.050, 0.235)), mats["dark"]),
        (box_geo((0, -0.750, 1.008), (0.535, 0.050, 0.235)), mats["dark"]),
    ])

    add_mesh("exhaust",
             cylinder_geo((-0.380, -0.450, 0.420), (-0.380, -1.000, 0.480), 0.045, sides=10),
             mats["hub"])

    return add_car_wheels(mats, 0.440, (0.680, -0.680), 0.280, 0.220)


# ---------------------------------------------------------------- rendering
def look_at(cam, target):
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def world_dims():
    bpy.context.view_layer.update()
    lo = Vector((1e9,) * 3)
    hi = Vector((-1e9,) * 3)
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            w = obj.matrix_world @ Vector(corner)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return hi - lo, lo, hi


def setup_render_scene(cam_pos, target):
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
    # ground shadow-catcher plane (render only; added after save/export)
    ground_mat = make_mat("render_ground", (0.38, 0.38, 0.40), 1.0)
    add_mesh("render_ground",
             box_geo((0, 0, -0.01), (40, 40, 0.02)), ground_mat)
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = cam_pos
    look_at(cam, target)
    scene.camera = cam
    return cam


# -------------------------------------------------------------------- build
VEHICLES = [
    ("skateboard", build_skateboard),
    ("bicycle", build_bicycle),
    ("sedan", build_sedan),
    ("pickup", build_pickup),
    ("suv", build_suv),
    ("sedan_police", build_sedan_police),
    ("sedan_taxi", build_sedan_taxi),
    ("pickup_farm", build_pickup_farm),
    ("suv_trail", build_suv_trail),
    ("longboard", build_longboard),
    ("ebike", build_ebike),
    ("atv", build_atv),
]


def build_vehicle(name, builder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start = 0
    scene.frame_end = 1

    result = builder()
    wheel_names = result[1] if isinstance(result, tuple) else result
    dims, lo, hi = world_dims()

    blend_path = OUT_DIR / f"{name}.blend"
    glb_path = OUT_DIR / f"{name}.glb"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_draco_mesh_compression_enable=False,
        export_meshopt_compression_enable=False,
    )

    # 3/4 front proof render (camera/lights/ground added after save/export)
    center = (lo + hi) / 2
    maxdim = max(dims.x, dims.y)
    dist = 1.55 * maxdim + 0.4
    direction = Vector((0.62, 0.72, 0.38)).normalized()
    cam_pos = center + direction * dist
    cam_pos.z = max(cam_pos.z, dims.z * 0.9)
    setup_render_scene(tuple(cam_pos), tuple(center))
    out = RENDER_DIR / f"vehicle_{name}.png"
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)

    all_names = [o.name for o in scene.objects]
    print(f"SUMMARY {name} dims={dims.x:.3f}x{dims.y:.3f}x{dims.z:.3f} "
          f"wheel_objects={wheel_names} objects={all_names} "
          f"glb_bytes={os.path.getsize(glb_path)} blend_bytes={os.path.getsize(blend_path)} "
          f"render={out}")
    return name, glb_path


def main():
    for name, builder in VEHICLES:
        build_vehicle(name, builder)
    print("BUILD_VEHICLES_DONE")


main()
