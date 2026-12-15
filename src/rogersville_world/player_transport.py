"""Player-side kit for the skate world: the skateboard, the bicycle and the rider.

Same conventions as vehicles.py: pure MeshBuffer geometry with no bpy, so it is
unit-testable headlessly. Local frame: +X = forward, Y = width, Z = up, origin
on the ground under the centre of the kit. The drivable cars are the sedan,
pickup and SUV archetypes in vehicles.py.

Style follows the world: stylized low-poly, flat colour, readable silhouettes,
a muted sun-bleached palette. Sizes are real: a 26 in cruiser, an 8 in street
deck and a 1.75 m rider.

Material indices are caller-supplied:
  build_bicycle:    mats = (frame, tire, chrome, dark, seat)
  build_skateboard: mats = (deck, grip, tire, hub, truck)
  build_rider:      mats = (hoodie, jeans, skin, shoe, cap)
"""

from __future__ import annotations

import math

from rogersville_world.road_mesh import MeshBuffer
from rogersville_world.skate_kit import _add_box
from rogersville_world.vehicles import _extrude_profile, _face, _wheel


def _unit(v: tuple[float, float, float]) -> tuple[float, float, float]:
    length = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / length, v[1] / length, v[2] / length)


def _cross(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _tube(buf: MeshBuffer, p0, p1, radius: float, mat_idx: int, sides: int = 8) -> None:
    """Round capped tube from p0 to p1: frame tubes, limbs, spokes."""
    d = _unit((p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]))
    ref = (0.0, 0.0, 1.0) if abs(d[2]) < 0.95 else (0.0, 1.0, 0.0)
    u = _unit(_cross(d, ref))
    v = _cross(d, u)
    base = len(buf.verts)
    for end in (p0, p1):
        for k in range(sides):
            a = 2 * math.pi * k / sides
            c = radius * math.cos(a)
            s = radius * math.sin(a)
            buf.verts.append(tuple(end[i] + c * u[i] + s * v[i] for i in range(3)))
    c0 = len(buf.verts)
    buf.verts.append(tuple(p0))
    buf.verts.append(tuple(p1))
    c1 = c0 + 1
    for k in range(sides):
        j = (k + 1) % sides
        _face(buf, (base + k, base + j, base + sides + j, base + sides + k), mat_idx)
        _face(buf, (c0, base + j, base + k), mat_idx)
        _face(buf, (c1, base + sides + k, base + sides + j), mat_idx)


def _ball(buf: MeshBuffer, c, radius: float, mat_idx: int, seg: int = 8, rings: int = 5) -> None:
    """Low-poly latitude/longitude sphere: heads, hands, knees, cap crown."""
    cx, cy, cz = c
    base = len(buf.verts)
    for i in range(1, rings):
        th = math.pi * i / rings
        rr = radius * math.sin(th)
        zz = cz + radius * math.cos(th)
        for k in range(seg):
            ph = 2 * math.pi * k / seg
            buf.verts.append((cx + rr * math.cos(ph), cy + rr * math.sin(ph), zz))
    top = len(buf.verts)
    buf.verts.append((cx, cy, cz + radius))
    bot = top + 1
    buf.verts.append((cx, cy, cz - radius))

    def ring(i: int, k: int) -> int:
        return base + (i - 1) * seg + (k % seg)

    for k in range(seg):
        _face(buf, (top, ring(1, k), ring(1, k + 1)), mat_idx)
    for i in range(1, rings - 1):
        for k in range(seg):
            _face(buf, (ring(i, k), ring(i + 1, k), ring(i + 1, k + 1), ring(i, k + 1)), mat_idx)
    for k in range(seg):
        _face(buf, (bot, ring(rings - 1, k + 1), ring(rings - 1, k)), mat_idx)


def _spokes(buf: MeshBuffer, cx: float, cz: float, radius: float, mat_idx: int) -> None:
    """Twelve chrome spokes per side of a wheel whose axis is Y, just outside its faces."""
    for sy in (-0.029, 0.029):
        for k in range(12):
            a = 2 * math.pi * k / 12
            _tube(buf, (cx, sy, cz), (cx + radius * math.cos(a), sy, cz + radius * math.sin(a)),
                  0.003, mat_idx, sides=4)


def build_skateboard(mats: tuple[int, int, int, int, int]) -> MeshBuffer:
    """Street deck, 0.88 m long with kicked nose and tail, on two trucks and four 54 mm wheels."""
    deck, grip, tire, hub, truck = mats
    buf = MeshBuffer()
    # Side profile: flat deck with kicked tips. Widths taper the plan outline to the tips.
    # Closed side profile, counter-clockwise in XZ: kicked tips, flat middle.
    profile = [(-0.44, 0.12), (-0.36, 0.075), (0.36, 0.075), (0.44, 0.12),
               (0.36, 0.105), (-0.36, 0.105)]
    widths = [0.05, 0.09, 0.10, 0.05, 0.10, 0.10]
    _extrude_profile(buf, profile, widths, deck)
    _add_box(buf, 0.0, 0.0, 0.105, 0.72, 0.19, 0.002, "trim_roads", "asphalt_plain", grip)
    for sx in (-0.25, 0.25):
        _add_box(buf, sx, 0.0, 0.058, 0.10, 0.20, 0.017, "trim_arch", "roof_metal", truck)  # baseplate
        _add_box(buf, sx, 0.0, 0.030, 0.05, 0.18, 0.028, "trim_arch", "roof_metal", truck)  # hanger
        _tube(buf, (sx, -0.12, 0.027), (sx, 0.12, 0.027), 0.007, truck)
        for sy in (-0.11, 0.11):
            _wheel(buf, sx, sy, 0.027, 0.027, 0.032, tire, hub)
    return buf


def build_bicycle(mats: tuple[int, int, int, int, int]) -> MeshBuffer:
    """Cruiser bicycle: 1.72 m long, 26 in wheels, diamond frame with riser bars."""
    frame, tire, chrome, dark, seat = mats
    buf = MeshBuffer()
    radius = 0.34
    rear = (-0.52, 0.0, radius)
    front = (0.52, 0.0, radius)
    bb = (-0.02, 0.0, 0.30)
    seat_top = (-0.20, 0.0, 0.92)
    head_low = (0.42, 0.0, 0.90)
    head_top = (0.40, 0.0, 1.02)

    # Diamond frame: seat tube, top tube, down tube, head tube.
    _tube(buf, bb, seat_top, 0.017, frame)
    _tube(buf, seat_top, head_top, 0.017, frame)
    _tube(buf, bb, head_low, 0.019, frame)
    _tube(buf, head_top, head_low, 0.024, frame)
    for sy in (-0.04, 0.04):
        _tube(buf, (bb[0], sy, bb[2]), (rear[0], sy, rear[2]), 0.016, frame)       # chainstays
        _tube(buf, (seat_top[0], sy, 0.88), (rear[0], sy, rear[2]), 0.014, frame)  # seat stays
        _tube(buf, (head_low[0], sy, head_low[2]), (front[0], sy, front[2]), 0.016, frame)  # fork legs
    _tube(buf, (rear[0], -0.04, rear[2]), (rear[0], 0.04, rear[2]), 0.012, chrome)
    _tube(buf, (front[0], -0.04, front[2]), (front[0], 0.04, front[2]), 0.012, chrome)

    # Wheels with chrome spokes.
    for wx in (rear[0], front[0]):
        _wheel(buf, wx, 0.0, radius, radius, 0.05, tire, chrome)
        _spokes(buf, wx, radius, 0.30, chrome)

    # Cruiser riser bars with grips, stem on the head tube.
    _tube(buf, head_top, (0.42, 0.0, 1.12), 0.018, chrome)
    _tube(buf, (0.42, -0.30, 1.12), (0.42, 0.30, 1.12), 0.014, chrome)
    for sy in (-1, 1):
        _tube(buf, (0.42, sy * 0.22, 1.12), (0.42, sy * 0.31, 1.12), 0.022, dark)

    # Saddle on the seat tube.
    _add_box(buf, seat_top[0], 0.0, seat_top[2], 0.26, 0.11, 0.05, "trim_arch", "concrete_wall", seat)

    # Bottom bracket, cranks and pedals (forward on +Y, back on -Y).
    _tube(buf, (bb[0], -0.10, bb[2]), (bb[0], 0.10, bb[2]), 0.014, chrome)
    _tube(buf, (bb[0], 0.10, bb[2]), (0.15, 0.12, bb[2]), 0.012, dark)
    _tube(buf, (bb[0], -0.10, bb[2]), (-0.19, -0.12, bb[2]), 0.012, dark)
    _add_box(buf, 0.15, 0.12, 0.29, 0.10, 0.12, 0.02, "trim_arch", "concrete_wall", dark)
    _add_box(buf, -0.19, -0.12, 0.29, 0.10, 0.12, 0.02, "trim_arch", "concrete_wall", dark)
    return buf


# Joint positions per pose. Side keys: +1 = left (+Y), -1 = right (-Y).
_RIDER_POSES = {
    "skate": {
        "hip": (0.0, 0.0, 0.98),
        "chest": (0.0, 0.0, 1.40),
        "head": (0.0, 0.0, 1.56),
        "shoulder": {1: (0.0, 0.20, 1.36), -1: (0.0, -0.20, 1.36)},
        "elbow": {1: (0.08, 0.32, 1.16), -1: (0.08, -0.32, 1.16)},
        "hand": {1: (0.14, 0.36, 1.00), -1: (0.14, -0.36, 1.00)},
        "hip_side": {1: (0.0, 0.10, 0.98), -1: (0.0, -0.10, 0.98)},
        "knee": {1: (0.08, 0.11, 0.58), -1: (0.08, -0.11, 0.58)},
        "ankle": {1: (0.02, 0.11, 0.20), -1: (0.02, -0.11, 0.20)},
        "foot_z": 0.13,
    },
    "bike": {
        "hip": (-0.16, 0.0, 1.02),
        "chest": (0.08, 0.0, 1.34),
        "head": (0.16, 0.0, 1.50),
        "shoulder": {1: (0.06, 0.20, 1.30), -1: (0.06, -0.20, 1.30)},
        "elbow": {1: (0.26, 0.22, 1.16), -1: (0.26, -0.22, 1.16)},
        "hand": {1: (0.40, 0.26, 1.10), -1: (0.40, -0.26, 1.10)},
        "hip_side": {1: (-0.16, 0.10, 1.02), -1: (-0.16, -0.10, 1.02)},
        "knee": {1: (0.10, 0.12, 0.72), -1: (0.00, -0.12, 0.72)},
        "ankle": {1: (0.15, 0.12, 0.40), -1: (-0.19, -0.12, 0.40)},
        "foot_z": 0.33,
    },
    # On foot: no deck or saddle under the rider. Upright, relaxed arms, feet
    # flat at ground height (0.13 m soles, the same foot height as the skate
    # pose). Used by the web on-foot mode and as a neutral standing fallback.
    "walk": {
        "hip": (0.0, 0.0, 0.98),
        "chest": (0.0, 0.0, 1.40),
        "head": (0.0, 0.0, 1.56),
        "shoulder": {1: (0.0, 0.20, 1.36), -1: (0.0, -0.20, 1.36)},
        "elbow": {1: (0.04, 0.25, 1.12), -1: (0.04, -0.25, 1.12)},
        "hand": {1: (0.08, 0.27, 0.90), -1: (0.08, -0.27, 0.90)},
        "hip_side": {1: (0.0, 0.10, 0.98), -1: (0.0, -0.10, 0.98)},
        "knee": {1: (0.02, 0.11, 0.56), -1: (0.02, -0.11, 0.56)},
        "ankle": {1: (0.0, 0.11, 0.20), -1: (0.0, -0.11, 0.20)},
        "foot_z": 0.13,
    },
}
# Clean alias for callers that want a neutral standing rider rather than a gait.
_RIDER_POSES["stand"] = _RIDER_POSES["walk"]


def build_rider(pose: str, mats: tuple[int, int, int, int, int]) -> MeshBuffer:
    """Stylized rider in a hoodie, jeans and a cap.

    Poses: 'skate' stands on a deck, 'bike' sits on a saddle, and 'walk' (alias
    'stand') is upright on foot with no board or bicycle under the rider.
    """
    if pose not in _RIDER_POSES:
        raise ValueError(f"unknown rider pose {pose!r}")
    hoodie, jeans, skin, shoe, cap = mats
    p = _RIDER_POSES[pose]
    buf = MeshBuffer()
    hip, chest, head = p["hip"], p["chest"], p["head"]

    _tube(buf, p["hip_side"][1], p["hip_side"][-1], 0.12, jeans)   # pelvis
    _tube(buf, hip, chest, 0.16, hoodie)                           # torso
    _tube(buf, p["shoulder"][1], p["shoulder"][-1], 0.07, hoodie)  # shoulders
    _tube(buf, chest, (head[0], head[1], head[2] - 0.12), 0.05, skin)  # neck
    _ball(buf, head, 0.11, skin)
    _ball(buf, (head[0] - 0.02, head[1], head[2] + 0.035), 0.118, cap)  # dome sits on top, front hidden in head
    _add_box(buf, head[0] + 0.07, head[1], head[2] + 0.05, 0.09, 0.16, 0.015,
             "trim_arch", "roof_shingle", cap)                     # cap brim

    for side in (1, -1):
        sh, el, hd = p["shoulder"][side], p["elbow"][side], p["hand"][side]
        _tube(buf, sh, el, 0.055, hoodie)
        _tube(buf, el, hd, 0.05, hoodie)
        _ball(buf, hd, 0.055, skin, seg=6, rings=4)

        hs, kn, an = p["hip_side"][side], p["knee"][side], p["ankle"][side]
        _tube(buf, hs, kn, 0.085, jeans)
        _tube(buf, kn, an, 0.07, jeans)
        _ball(buf, kn, 0.075, jeans)
        _tube(buf, (an[0] - 0.06, an[1], p["foot_z"]), (an[0] + 0.12, an[1], p["foot_z"]), 0.045, shoe)
    return buf
