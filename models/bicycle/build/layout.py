"""Bicycle part layout, atlas tiles, hierarchy (spec coords, front = -Z, +Y up).

Sheet: roger-vehicles-ref-sheet.webp section 01 BICYCLE (cruiser / step-through):
faded sage frame, curved top tube head -> low seat tube, down tube head -> BB,
twin chain stays + seat stays, wire front basket with a cream paper parcel, rear
tube rack, intact sage fenders front + rear, chain guard, red rear reflector,
cream tyres with dark tread, steel rims + spokes, brown saddle, brown taped
grips, double-leg centre kickstand, worn single-speed.
"""
import os

import geometry as G

ATLAS = 1024
INK_T = 0.014
CLASS = "bike"
PREFIX = "Bicycle"
MATERIAL = "mat_bicycle"

# --- palette (matches pickup / sedan / suv / trail-suv / taxi families) ------
SAGE = "7E8A6E"
SAGE_LT = "97A184"
SAGE_DK = "5E6A55"
STEEL = "8D9086"
STEEL_LT = "A8ABA0"
STEEL_DK = "6C7069"
LEATHER = "8B6C4C"
LEATHER_LT = "A98A66"
LEATHER_DK = "6E5339"
RUBBER = "5A574E"
CREAM = "D8C7A4"
PAPER = "D8C7A4"
REFLECTOR = "B44A38"
RUST = "A6593A"

# --- wheel / bb constants (match web/game.js bike contract) ------------------
WHEEL_Y = 0.34
WHEEL_R = 0.34
Z_F = -0.52
Z_R = 0.52
BB = (0.0, 0.270, 0.050)

ORIGINS = {
    "wheel_F": (0.0, WHEEL_Y, Z_F),
    "wheel_R": (0.0, WHEEL_Y, Z_R),
    "crank_L": BB,
    "crank_R": BB,
}
WHEEL_NODES = ["wheel_F", "wheel_R", "crank_L", "crank_R"]
MESH_ORDER = ["Paint", "wheel_F", "wheel_R", "crank_L", "crank_R"]
MESH_NODE = {
    "Paint": "Bicycle_Paint",
    "wheel_F": "wheel_F",
    "wheel_R": "wheel_R",
    "crank_L": "crank_L",
    "crank_R": "crank_R",
}
NODES = ["Bicycle_Root", "Bicycle_Paint", "Bicycle_ink", "wheel_F", "wheel_R", "crank_L", "crank_R"]
MATERIAL_OF_MESH = {m: MATERIAL for m in MESH_ORDER}

PARTS = []
PART_BY_NAME = {}
TILES = {}
ROLL = []


def _add(name, mesh, kind, params, colour, style, role, tris=None):
    if kind == "prism":
        vs, fs = G.gen_prism(params, params["_pos"], params["_size"])
    elif kind == "tube":
        vs, fs = G.gen_tube(params)
    elif kind == "ring":
        vs, fs = G.gen_ring(params)
    elif kind == "cylx":
        vs, fs = G.gen_cylx(params)
    elif kind == "fender":
        vs, fs = G.gen_fender(params)
    else:
        raise ValueError(kind)
    if G.signed_volume(vs, fs) < 0.0:
        fs = [tuple(reversed(f)) for f in fs]
    nt = G.tri_count(vs, fs)
    if tris is not None:
        assert nt == tris, (name, nt, tris)
    a = G.v_aabb(vs)
    size = (a[1] - a[0], a[3] - a[2], a[5] - a[4])
    pos = ((a[0] + a[1]) * 0.5, (a[2] + a[3]) * 0.5, (a[4] + a[5]) * 0.5)
    if kind == "prism":
        params = {k: v for k, v in params.items() if not k.startswith("_")}
    params = dict(params)
    params["style"] = style
    params["role"] = role
    p = (name, mesh, size, pos, colour, nt, kind, params)
    assert name not in PART_BY_NAME, name
    ROLL.append(p)
    PART_BY_NAME[name] = p
    return p


SPAN = 1.0


def prism(name, mesh, axis, size, pos, colour, style, role="hull", prof="oct", c=0.010):
    params = {
        "axis": axis, "prof": prof, "c": c, "cap": "fan" if prof != "rect" else "flat",
        "rings": [(pos["xyz".index(axis)] - size["xyz".index(axis)] * 0.5, 0.0),
                  (pos["xyz".index(axis)] + size["xyz".index(axis)] * 0.5, 0.0)],
        "_pos": pos, "_size": size,
    }
    return _add(name, mesh, "prism", params, colour, style, role)


def P3(x, y, z):
    return (x, y, z)


def box(name, mesh, size, pos, colour, style, role="hull", prof="oct", c=0.010):
    return prism(name, mesh, "z", size, pos, colour, style, role, prof, c)


def tube(name, mesh, pts, t, n, colour, style, role="hull", cap="fan"):
    return _add(name, mesh, "tube", {"pts": [tuple(p) for p in pts], "t": t, "n": n, "cap": cap},
                colour, style, role)


def cyl(name, mesh, cx, cy, cz, radius, half_len, n, colour, style, role="hull"):
    return _add(name, mesh, "cylx", {"cx": cx, "cy": cy, "cz": cz, "radius": radius,
                                     "half_len": half_len, "n": n}, colour, style, role)


def ring(name, mesh, cx, cy, cz, profile, seg, colour, style, role="wheel"):
    return _add(name, mesh, "ring", {"cx": cx, "cy": cy, "cz": cz,
                                     "r_profile": list(profile), "seg": seg}, colour, style, role)


def fender(name, mesh, cy, cz, a0, a1, r_in, r_out, width, seg, colour, style, role="hull"):
    return _add(name, mesh, "fender", {"cy": cy, "cz": cz, "a0": a0, "a1": a1, "r_in": r_in,
                                       "r_out": r_out, "width": width, "seg": seg}, colour, style, role)


def mir(pts):
    return [(-p[0], p[1], p[2]) for p in pts]


# =============================================================================
# FRAME (step-through cruiser: curved top tube head -> low seat tube)
# =============================================================================
M = "Paint"
tube("HeadTube", M, [(0, 0.790, -0.370), (0, 1.000, -0.446)], 0.048, 6, SAGE, "frame")
tube("Headset_Top", M, [(0, 1.000, -0.446), (0, 1.022, -0.452)], 0.052, 6, STEEL, "steel")
tube("Stem", M, [(0, 1.015, -0.448), (0, 1.100, -0.398)], 0.036, 6, STEEL, "steel")
tube("Bar_Centre", M, [(-0.100, 1.100, -0.398), (0.100, 1.100, -0.398)], 0.034, 6, STEEL, "steel")

HB_L = [(-0.100, 1.100, -0.398), (-0.205, 1.104, -0.404), (-0.300, 1.126, -0.340), (-0.320, 1.1414, -0.262)]
tube("Handlebar_L", M, HB_L, 0.032, 6, STEEL, "steel")
tube("Handlebar_R", M, mir(HB_L), 0.032, 6, STEEL, "steel")
tube("Grip_L", M, [(-0.302, 1.126, -0.330), (-0.3295, 1.1414, -0.262)], 0.042, 6, LEATHER, "grip")
tube("Grip_R", M, [(0.302, 1.126, -0.330), (0.3295, 1.1414, -0.262)], 0.042, 6, LEATHER, "grip")

tube("TopTube", M, [(0, 0.925, -0.418), (0, 0.745, -0.165), (0, 0.540, 0.142)], 0.040, 6, SAGE, "frame")
tube("DownTube", M, [(0, 0.820, -0.385), (0, 0.545, -0.120), (0, 0.286, 0.038)], 0.044, 6, SAGE, "frame")
tube("SeatTube", M, [(0, 0.272, 0.050), (0, 0.840, 0.245)], 0.046, 6, SAGE, "frame")
cyl("BB_Shell", M, 0.0, 0.270, 0.050, 0.042, 0.090, 10, STEEL_DK, "steel_dark")
tube("SeatPost", M, [(0, 0.840, 0.245), (0, 0.930, 0.276)], 0.036, 6, STEEL, "steel")
box("Seat_Clamp", M, (0.060, 0.040, 0.060), (0.0, 0.848, 0.248), STEEL_DK, "steel_dark", c=0.008)

# twin stays outboard at x +/-0.064 so the wheel spokes stay visible beside them
tube("ChainStay_L", M, [(-0.064, 0.272, 0.075), (-0.064, 0.340, 0.520)], 0.036, 6, SAGE, "frame")
tube("ChainStay_R", M, [(0.064, 0.272, 0.075), (0.064, 0.340, 0.520)], 0.036, 6, SAGE, "frame")
tube("SeatStay_L", M, [(-0.064, 0.800, 0.232), (-0.064, 0.340, 0.520)], 0.036, 6, SAGE, "frame")
tube("SeatStay_R", M, [(0.064, 0.800, 0.232), (0.064, 0.340, 0.520)], 0.036, 6, SAGE, "frame")
box("StayBracket", M, (0.150, 0.040, 0.060), (0.0, 0.800, 0.232), SAGE, "frame", c=0.010)

# fork
box("Fork_Crown", M, (0.130, 0.050, 0.062), (0.0, 0.792, -0.372), STEEL_DK, "steel_dark", c=0.012)
FK_L = [(-0.048, 0.790, -0.374), (-0.058, 0.575, -0.470), (-0.064, 0.340, -0.520)]
tube("Fork_L", M, FK_L, 0.036, 6, SAGE, "fork")
tube("Fork_R", M, mir(FK_L), 0.036, 6, SAGE, "fork")

# saddle + springs
box("Saddle_Main", M, (0.190, 0.062, 0.240), (0.0, 0.946, 0.320), LEATHER, "saddle", c=0.016)
box("Saddle_Nose", M, (0.090, 0.050, 0.140), (0.0, 0.944, 0.150), LEATHER, "saddle", c=0.012)
tube("Spring_L", M, [(-0.060, 0.898, 0.400), (-0.060, 0.940, 0.400)], 0.036, 6, STEEL_DK, "spring")
tube("Spring_R", M, [(0.060, 0.898, 0.400), (0.060, 0.940, 0.400)], 0.036, 6, STEEL_DK, "spring")

# drivetrain (single speed)
cyl("Chainring", M, -0.074, 0.270, 0.050, 0.105, 0.018, 12, STEEL, "chainring")
box("ChainGuard", M, (0.036, 0.100, 0.500), (-0.080, 0.365, 0.290), SAGE, "chainguard", c=0.014)
cyl("Rear_Cog", M, -0.060, 0.340, 0.520, 0.0425, 0.016, 10, STEEL_DK, "steel_dark")
tube("Chain", M, [(-0.068, 0.196, 0.075), (-0.062, 0.318, 0.495)], 0.034, 4, STEEL_DK, "chain", cap="flat")

# fenders (front a0/a1 so z never passes the tyres at +/-0.86)
fender("Fender_Front", M, 0.34, -0.52, -62.0, 58.0, 0.350, 0.384, 0.064, 8, SAGE, "fender")
fender("Fender_Rear", M, 0.34, 0.52, -58.0, 52.0, 0.350, 0.384, 0.064, 8, SAGE, "fender")
box("Reflector", M, (0.068, 0.090, 0.028), (0.0, 0.590, 0.844), REFLECTOR, "reflector", role="detail", c=0.007)

# rear rack
box("Rack_Deck", M, (0.200, 0.034, 0.500), (0.0, 0.800, 0.530), STEEL_DK, "rack", c=0.012)
tube("Rack_Rail_L", M, [(-0.105, 0.785, 0.270), (-0.105, 0.785, 0.790)], 0.034, 6, STEEL_DK, "rack")
tube("Rack_Rail_R", M, [(0.105, 0.785, 0.270), (0.105, 0.785, 0.790)], 0.034, 6, STEEL_DK, "rack")
tube("Rack_Cross_F", M, [(-0.105, 0.785, 0.300), (0.105, 0.785, 0.300)], 0.034, 6, STEEL_DK, "rack")
tube("Rack_Cross_B", M, [(-0.105, 0.785, 0.770), (0.105, 0.785, 0.770)], 0.034, 6, STEEL_DK, "rack")
tube("Rack_Leg_L", M, [(-0.105, 0.782, 0.320), (-0.064, 0.665, 0.318)], 0.032, 6, STEEL_DK, "rack")
tube("Rack_Leg_R", M, [(0.105, 0.782, 0.320), (0.064, 0.665, 0.318)], 0.032, 6, STEEL_DK, "rack")
tube("Rack_Stay_L", M, [(-0.105, 0.782, 0.770), (-0.064, 0.345, 0.520)], 0.032, 6, STEEL_DK, "rack")
tube("Rack_Stay_R", M, [(0.105, 0.782, 0.770), (0.064, 0.345, 0.520)], 0.032, 6, STEEL_DK, "rack")

# double-leg centre kickstand
box("Stand_Mount", M, (0.090, 0.050, 0.070), (0.0, 0.215, 0.105), STEEL_DK, "stand", c=0.010)
tube("Stand_Leg_L", M, [(-0.040, 0.205, 0.110), (-0.165, 0.020, 0.155)], 0.032, 6, STEEL_DK, "stand")
tube("Stand_Leg_R", M, [(0.040, 0.205, 0.110), (0.165, 0.020, 0.155)], 0.032, 6, STEEL_DK, "stand")
box("Stand_Foot_L", M, (0.055, 0.024, 0.080), (-0.172, 0.012, 0.158), STEEL_DK, "stand", role="detail", c=0.008)
box("Stand_Foot_R", M, (0.055, 0.024, 0.080), (0.172, 0.012, 0.158), STEEL_DK, "stand", role="detail", c=0.008)

# wire front basket (dented wire cage) + cream paper load
BY0, BY1 = 0.800, 1.000
BX, BZF, BZB = 0.180, -0.820, -0.540
tube("Basket_Rim_F", M, [(-BX, BY1, BZF), (BX, BY1, BZF)], 0.034, 4, STEEL, "basketwire", cap="flat")
tube("Basket_Rim_B", M, [(-BX, BY1, BZB), (BX, BY1, BZB)], 0.034, 4, STEEL, "basketwire", cap="flat")
tube("Basket_Rim_L", M, [(-BX, BY1, BZF), (-BX, BY1, BZB)], 0.034, 4, STEEL, "basketwire", cap="flat")
tube("Basket_Rim_R", M, [(BX, BY1, BZF), (BX, BY1, BZB)], 0.034, 4, STEEL, "basketwire", cap="flat")
tube("Basket_Base_F", M, [(-BX, BY0, BZF), (BX, BY0, BZF)], 0.034, 4, STEEL, "basketwire", cap="flat")
tube("Basket_Base_B", M, [(-BX, BY0, BZB), (BX, BY0, BZB)], 0.034, 4, STEEL, "basketwire", cap="flat")
tube("Basket_Base_L", M, [(-BX, BY0, BZF), (-BX, BY0, BZB)], 0.034, 4, STEEL, "basketwire", cap="flat")
tube("Basket_Base_R", M, [(BX, BY0, BZF), (BX, BY0, BZB)], 0.034, 4, STEEL, "basketwire", cap="flat")
tube("Basket_Bracket", M, [(0.0, 0.920, -0.430), (0.0, 0.805, -0.545)], 0.034, 4, STEEL_DK, "basketwire", cap="flat")
BS_L = [(-0.058, 0.400, -0.500), (-0.160, 0.800, -0.800)]
tube("Basket_Strut_L", M, BS_L, 0.034, 4, STEEL_DK, "basketwire", cap="flat")
tube("Basket_Strut_R", M, mir(BS_L), 0.034, 4, STEEL_DK, "basketwire", cap="flat")
box("Basket_Load", M, (0.240, 0.100, 0.200), (0.010, 0.855, -0.680), PAPER, "load", c=0.020)

# vertical basket wires (front + back 9 each, sides 3 each, 4 corner posts)
WIRE_X = [-0.155, -0.116, -0.078, -0.039, 0.0, 0.039, 0.078, 0.116, 0.155]
for i, wx in enumerate(WIRE_X):
    tube("Wire_F%02d" % (i + 1), M, [(wx, BY0 + 0.017, BZF), (wx, BY1 - 0.017, BZF)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
    tube("Wire_B%02d" % (i + 1), M, [(wx, BY0 + 0.017, BZB), (wx, BY1 - 0.017, BZB)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
for i, wz in enumerate([-0.750, -0.680, -0.610]):
    tube("Wire_SL%02d" % (i + 1), M, [(-BX, BY0 + 0.017, wz), (-BX, BY1 - 0.017, wz)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
    tube("Wire_SR%02d" % (i + 1), M, [(BX, BY0 + 0.017, wz), (BX, BY1 - 0.017, wz)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
for nm, (px, pz) in (("Post_FL", (-0.170, -0.810)), ("Post_FR", (0.170, -0.810)),
                     ("Post_BL", (-0.170, -0.550)), ("Post_BR", (0.170, -0.550))):
    tube(nm, M, [(px, BY0 + 0.017, pz), (px, BY1 - 0.017, pz)], 0.014, 4, STEEL, "basketwire", role="detail", cap="flat")

# horizontal hoops at two levels: front/back split in halves, sides split fore/aft
for lvl, hy in ((1, 0.865), (2, 0.935)):
    tube("Hoop_F%dA" % lvl, M, [(-BX, hy, BZF), (0.0, hy, BZF)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
    tube("Hoop_F%dB" % lvl, M, [(0.0, hy, BZF), (BX, hy, BZF)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
    tube("Hoop_B%dA" % lvl, M, [(-BX, hy, BZB), (0.0, hy, BZB)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
    tube("Hoop_B%dB" % lvl, M, [(0.0, hy, BZB), (BX, hy, BZB)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
    zmid = (BZF + BZB) * 0.5
    tube("Hoop_L%dF" % lvl, M, [(-BX, hy, BZF), (-BX, hy, zmid)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
    tube("Hoop_L%dB" % lvl, M, [(-BX, hy, zmid), (-BX, hy, BZB)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
    tube("Hoop_R%dF" % lvl, M, [(BX, hy, BZF), (BX, hy, zmid)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")
    tube("Hoop_R%dB" % lvl, M, [(BX, hy, zmid), (BX, hy, BZB)], 0.011, 4, STEEL, "basketwire", role="detail", cap="flat")

# =============================================================================
# WHEELS (separate spinning meshes: real tyre, rim, hub, 16 spokes each)
# =============================================================================
TYRE_PROFILE = [(0.0, 0.340), (0.018, 0.334), (0.026, 0.318), (0.021, 0.295),
                (0.0, 0.284), (-0.021, 0.295), (-0.026, 0.318), (-0.018, 0.334)]
RIM_PROFILE = [(0.029, 0.284), (0.029, 0.256), (-0.029, 0.256), (-0.029, 0.284)]
SEG = 20
NSPOKE = 16
import math as _m
for tag, wz, mesh in (("Front", Z_F, "wheel_F"), ("Rear", Z_R, "wheel_R")):
    ring("Tyre_" + tag, mesh, 0.0, WHEEL_Y, wz, TYRE_PROFILE, SEG, CREAM, "tyre", role="wheel")
    ring("Rim_" + tag, mesh, 0.0, WHEEL_Y, wz, RIM_PROFILE, SEG, STEEL, "rim", role="wheel")
    cyl("Hub_" + tag, mesh, 0.0, WHEEL_Y, wz, 0.038, 0.050, 12, STEEL, "hub", role="wheel")
    for k in range(NSPOKE):
        ang = 2.0 * _m.pi * (k + 0.5) / NSPOKE
        side = -1.0 if k % 2 == 0 else 1.0
        ca, sa = _m.cos(ang), _m.sin(ang)
        p0 = (side * 0.038, WHEEL_Y + 0.034 * ca, wz + 0.034 * sa)
        p1 = (side * 0.030, WHEEL_Y + 0.250 * ca, wz + 0.250 * sa)
        tube("Spoke_%s%02d" % (tag, k + 1), mesh, [p0, p1], 0.014, 4, STEEL_LT, "spoke", role="wheel", cap="flat")

# =============================================================================
# CRANKS (separate spinning meshes; arm + pedal are detail rows under crank_*)
# =============================================================================
tube("ArmLow", "crank_L", [(-0.102, 0.268, 0.050), (-0.107, 0.140, 0.050)], 0.022, 4, STEEL, "crank", role="detail", cap="flat")
box("PedalLow", "crank_L", (0.100, 0.026, 0.080), (-0.148, 0.145, 0.050), RUBBER, "pedal", role="detail", c=0.006)
tube("ArmHigh", "crank_R", [(0.102, 0.272, 0.050), (0.107, 0.400, 0.050)], 0.022, 4, STEEL, "crank", role="detail", cap="flat")
box("PedalHigh", "crank_R", (0.100, 0.026, 0.080), (0.148, 0.395, 0.050), RUBBER, "pedal", role="detail", c=0.006)

# drop the placeholder None entries from the disabled lines
PARTS = [p for p in ROLL]
assert all(p is not None for p in PARTS)
PART_BY_NAME = {p[0]: p for p in PARTS}

# =============================================================================
# ROLES / GROUPS / TILES
# =============================================================================
HULL_PARTS = [p[0] for p in PARTS if p[7]["role"] == "hull"]
DETAIL_PARTS = [p[0] for p in PARTS if p[7]["role"] == "detail"]
WHEEL_PARTS = [p[0] for p in PARTS if p[7]["role"] == "wheel"]
GLASS_PARTS = []
MESH_GROUPS = {m: [p[0] for p in PARTS if p[1] == m] for m in MESH_ORDER}
assert sorted(sum(MESH_GROUPS.values(), [])) == sorted(p[0] for p in PARTS)
assert not any(n in HULL_PARTS for n in WHEEL_PARTS + DETAIL_PARTS)


def role_of(p):
    return p[7]["role"]


def tile_size(p):
    name, style, role = p[0], p[7]["style"], p[7]["role"]
    if style == "tyre":
        return 160
    if style == "rim":
        return 96
    if style == "fender":
        return 96
    if style == "chainguard":
        return 128
    if style == "chainring":
        return 96
    if style == "rack" and name == "Rack_Deck":
        return 96
    if style == "load":
        return 64
    if style == "saddle":
        return 64 if name == "Saddle_Main" else 48
    if style == "spoke":
        return 24
    if style in ("basketwire",) and name.startswith(("Wire_", "Post_", "Hoop_")):
        return 16
    if style in ("grip", "reflector", "pedal", "spring"):
        return 48 if style == "grip" else 32
    if style in ("crank", "chain", "stand", "hub"):
        return 32
    return 64


def _pack():
    items = [(p[0], tile_size(p)) for p in PARTS]
    items.sort(key=lambda t: (-t[1], t[0]))
    x, y, rowh = 2, 2, 0
    out = {}
    for name, s in items:
        if x + s + 2 > ATLAS:
            x = 2
            y += rowh + 4
            rowh = 0
        out[name] = (x, y, s)
        x += s + 4
        if s > rowh:
            rowh = s
    used_h = y + rowh + 2
    if used_h > ATLAS:
        raise RuntimeError("atlas overflow: used height %d > %d" % (used_h, ATLAS))
    return out, used_h


TILES, ATLAS_USED_H = _pack()
assert len(TILES) == len(PARTS)


def aabb(p):
    pos, size = p[3], p[2]
    return (pos[0] - size[0] * 0.5, pos[0] + size[0] * 0.5,
            pos[1] - size[1] * 0.5, pos[1] + size[1] * 0.5,
            pos[2] - size[2] * 0.5, pos[2] + size[2] * 0.5)


BOXES = [aabb(p) for p in PARTS]
BOUNDS = (
    min(b[0] for b in BOXES), max(b[1] for b in BOXES),
    min(b[2] for b in BOXES), max(b[3] for b in BOXES),
    min(b[4] for b in BOXES), max(b[5] for b in BOXES),
)


def _report():
    paint = sum(p[5] for p in PARTS)
    ink = sum(p[5] for p in PARTS if role_of(p) == "hull")
    print("PARTS rows=%d paint_tris=%d ink_tris=%d total=%d" % (len(PARTS), paint, ink, paint + ink))
    print("COUNTS hull=%d detail=%d wheel=%d mesh=%s" % (
        len(HULL_PARTS), len(DETAIL_PARTS), len(WHEEL_PARTS),
        {m: len(v) for m, v in MESH_GROUPS.items()}))
    print("BOUNDS x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f  size %.4f x %.4f x %.4f" % (
        BOUNDS[0], BOUNDS[1], BOUNDS[2], BOUNDS[3], BOUNDS[4], BOUNDS[5],
        BOUNDS[1] - BOUNDS[0], BOUNDS[5] - BOUNDS[4], BOUNDS[3] - BOUNDS[2]))
    print("TILES n=%d used_h=%d" % (len(TILES), ATLAS_USED_H))


if __name__ == "__main__":
    _report()
