"""Shared 19-bone armature layout and embedded animation clips."""
import math
import bpy
from mathutils import Euler, Vector

BONES_19 = [
    "hips", "spine", "chest", "neck", "head",
    "shoulder.L", "upper_arm.L", "lower_arm.L", "hand.L",
    "shoulder.R", "upper_arm.R", "lower_arm.R", "hand.R",
    "upper_leg.L", "lower_leg.L", "foot.L",
    "upper_leg.R", "lower_leg.R", "foot.R",
]
BONE_NAMES = BONES_19


def bone_layout(height):
    s = height / 1.75
    # Child: slightly larger head relative to body.
    hs = s * (1.08 if height < 1.5 else 1.0)
    def z(v):
        return v * s
    bones = [
        ("hips", (0, 0, z(0.92)), (0, 0, z(1.04)), None, "v"),
        ("spine", (0, 0, z(1.04)), (0, 0, z(1.20)), "hips", "v"),
        ("chest", (0, 0, z(1.20)), (0, 0, z(1.40)), "spine", "v"),
        ("neck", (0, 0, z(1.42)), (0, 0, z(1.52) * (hs / s)), "chest", "v"),
        ("head", (0, 0, z(1.52) * (hs / s)), (0, 0, height), "neck", "v"),
        ("shoulder.L", (-0.05 * s, 0, z(1.40)), (-0.21 * s, 0, z(1.38)), "chest", "a"),
        ("upper_arm.L", (-0.21 * s, 0, z(1.38)), (-0.52 * s, 0, z(1.38)), "shoulder.L", "a"),
        ("lower_arm.L", (-0.52 * s, 0, z(1.38)), (-0.76 * s, 0, z(1.38)), "upper_arm.L", "a"),
        ("hand.L", (-0.76 * s, 0, z(1.38)), (-0.875 * s, 0, z(1.38)), "lower_arm.L", "a"),
        ("shoulder.R", (0.05 * s, 0, z(1.40)), (0.21 * s, 0, z(1.38)), "chest", "a"),
        ("upper_arm.R", (0.21 * s, 0, z(1.38)), (0.52 * s, 0, z(1.38)), "shoulder.R", "a"),
        ("lower_arm.R", (0.52 * s, 0, z(1.38)), (0.76 * s, 0, z(1.38)), "upper_arm.R", "a"),
        ("hand.R", (0.76 * s, 0, z(1.38)), (0.875 * s, 0, z(1.38)), "lower_arm.R", "a"),
        ("upper_leg.L", (-0.095 * s, 0, z(0.94)), (-0.095 * s, 0, z(0.52)), "hips", "l"),
        ("lower_leg.L", (-0.095 * s, 0, z(0.52)), (-0.095 * s, 0, z(0.14)), "upper_leg.L", "l"),
        ("foot.L", (-0.095 * s, 0, z(0.14)), (-0.095 * s, 0.17 * s, z(0.03)), "lower_leg.L", "f"),
        ("upper_leg.R", (0.095 * s, 0, z(0.94)), (0.095 * s, 0, z(0.52)), "hips", "l"),
        ("lower_leg.R", (0.095 * s, 0, z(0.52)), (0.095 * s, 0, z(0.14)), "upper_leg.R", "l"),
        ("foot.R", (0.095 * s, 0, z(0.14)), (0.095 * s, 0.17 * s, z(0.03)), "lower_leg.R", "f"),
    ]
    return bones, s


def make_armature(prefix, height, coll):
    bones, scale = bone_layout(height)
    connected = {"spine", "chest", "head", "upper_arm.L", "lower_arm.L", "hand.L",
                 "upper_arm.R", "lower_arm.R", "hand.R", "lower_leg.L", "foot.L",
                 "lower_leg.R", "foot.R"}
    root = bpy.data.objects.new(prefix + "_Root", None)
    coll.objects.link(root)
    arm_data = bpy.data.armatures.new(prefix + "_Armature")
    arm = bpy.data.objects.new(prefix + "_Armature", arm_data)
    coll.objects.link(arm)
    arm.parent = root
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    made = {}
    for name, head, tail, parent, kind in bones:
        eb = arm_data.edit_bones.new(name)
        eb.head = head
        eb.tail = tail
        if parent:
            eb.parent = made[parent]
        if kind == "v":
            eb.align_roll(Vector((0, -1, 0)))
        else:
            eb.align_roll(Vector((0, 0, 1)))
        if name in connected:
            eb.use_connect = True
        made[name] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    assert len(arm_data.bones) == 19
    return root, arm, scale



KEYMAP_BASE = {n: (0.0, 0.0, 0.0) for n in BONE_NAMES}



def merge(over):
    r = dict(KEYMAP_BASE)
    r.update(over)
    return r


def K(frame, over, loc=(0.0, 0.0, 0.0)):
    return (frame, merge(over), loc)


def clip_idle():
    keys = []
    for f in range(0, 49, 12):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "chest": (-1.5 * s, 0, 0), "spine": (-1.0 * s, 0, 0), "head": (2.0 * s, 0, 0),
            "upper_arm.L": (-74, -4 - 2 * s, 0), "upper_arm.R": (-74, 4 + 2 * s, 0),
            "lower_arm.L": (0, 0, -14 - 3 * s), "lower_arm.R": (0, 0, 14 + 3 * s),
        }, (0.0, 0.0, 0.006 * s)))
    return keys


def clip_walk():
    keys = []
    for f in range(0, 49, 4):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-6, 0, 0), "chest": (-2, 0, 0), "head": (3, 0, 0),
            "upper_leg.L": (26 * s, 0, 0), "lower_leg.L": (-(10 + 30 * max(0.0, -math.sin(ph - 0.5))), 0, 0),
            "foot.L": (6 * s, 0, 0),
            "upper_leg.R": (-26 * s, 0, 0), "lower_leg.R": (-(10 + 30 * max(0.0, math.sin(ph - 0.5))), 0, 0),
            "foot.R": (-6 * s, 0, 0),
            "upper_arm.L": (-72, 20 * s, 0), "upper_arm.R": (-72, 20 * s, 0),
            "lower_arm.L": (0, 0, -18 - 8 * s), "lower_arm.R": (0, 0, 18 + 8 * s),
        }, (0.0, 0.0, -0.014 - 0.018 * abs(s))))
    return keys


def clip_push():
    keys = []
    for f in range(0, 49, 4):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-10 - 4 * s, 0, 0), "chest": (-4, 5 * s, 0), "head": (5, 0, 0),
            "upper_leg.L": (24, 0, 0), "lower_leg.L": (-26, 0, 0), "foot.L": (4, 0, 0),
            "upper_leg.R": (-4 - 22 * s, 0, 0), "lower_leg.R": (-14 - 40 * max(0.0, -s), 0, 0),
            "upper_arm.L": (-66, -12 + 6 * s, 0), "upper_arm.R": (-66, 10 - 5 * s, 0),
            "lower_arm.L": (0, 0, -28), "lower_arm.R": (0, 0, 28),
        }, (-0.015, 0.0, -0.07 - 0.02 * abs(s))))
    return keys


def clip_glide():
    keys = []
    for f in (0, 8, 16, 24):
        ph = 2 * math.pi * f / 24.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-9, 0, 0), "chest": (-3, 4 * s, 0), "head": (4, 0, 0),
            "upper_leg.L": (22, 0, 0), "lower_leg.L": (-28, 0, 0),
            "upper_leg.R": (8, 0, 0), "lower_leg.R": (-34, 0, 0),
            "upper_arm.L": (-62, -24 - 6 * s, 0), "upper_arm.R": (-62, 24 - 6 * s, 0),
            "lower_arm.L": (0, 0, -28), "lower_arm.R": (0, 0, 28),
        }, (0.012 * s, 0.0, -0.075)))
    return keys


def clip_ollie():
    g = {"spine": (-9, 0, 0), "upper_leg.L": (22, 0, 0), "lower_leg.L": (-28, 0, 0),
         "upper_leg.R": (8, 0, 0), "lower_leg.R": (-34, 0, 0),
         "upper_arm.L": (-62, -24, 0), "upper_arm.R": (-62, 24, 0)}
    return [
        K(0, g, (0, 0, -0.075)),
        K(4, {"spine": (-24, 0, 0), "upper_leg.L": (46, 0, 0), "lower_leg.L": (-72, 0, 0),
              "upper_leg.R": (34, 0, 0), "lower_leg.R": (-74, 0, 0)}, (0, 0.02, -0.17)),
        K(9, {"spine": (-6, 0, 0), "upper_leg.L": (14, 0, 0), "lower_leg.L": (-16, 0, 0),
              "upper_arm.L": (-38, -10, 0), "upper_arm.R": (-38, 10, 0)}, (0, 0, 0.10)),
        K(14, {"spine": (-12, 0, 0), "upper_leg.L": (36, 0, 0), "lower_leg.L": (-58, 0, 0)}, (0, 0, 0.24)),
        K(19, {"spine": (-22, 0, 0), "upper_leg.L": (44, 0, 0), "lower_leg.L": (-70, 0, 0)}, (0, 0, -0.15)),
        K(24, g, (0, 0, -0.075)),
    ]


def clip_brake():
    keys = []
    for f in range(0, 25, 6):
        s = math.sin(2 * math.pi * f / 24.0)
        keys.append(K(f, {
            "spine": (8, 0, 0), "chest": (4 + 2 * s, 5 * s, 0),
            "upper_leg.L": (30, 0, 0), "lower_leg.L": (-42, 0, 0),
            "upper_leg.R": (14, 0, 0), "lower_leg.R": (-34, 0, 0),
            "upper_arm.L": (-56, -34 - 4 * s, 0), "upper_arm.R": (-56, 34 - 4 * s, 0),
        }, (0.015 * s, 0.0, -0.11)))
    return keys


def clip_bail():
    return [
        K(0, {"spine": (-9, 0, 0), "upper_leg.L": (22, 0, 0), "lower_leg.L": (-28, 0, 0)}, (0, 0, -0.075)),
        K(8, {"spine": (-12, 0, 0), "upper_leg.L": (55, 0, 0), "upper_arm.R": (-15, -15, 0)}, (0, 0.04, -0.22)),
        K(16, {"spine": (10, 0, 0), "upper_leg.L": (78, 0, 0), "upper_leg.R": (70, 0, 0)}, (0, 0, -0.40)),
        K(29, {"spine": (15, 0, 0), "upper_leg.L": (84, 0, 0), "upper_leg.R": (78, 0, 0)}, (0.02, 0, -0.50)),
        K(36, {"spine": (16, 0, 0), "upper_leg.L": (84, 0, 0)}, (0.02, 0, -0.50)),
    ]


def clip_bike():
    keys = []
    for f in range(0, 49, 6):
        ph = 2 * math.pi * f / 48.0
        s = math.sin(ph)
        keys.append(K(f, {
            "spine": (-16, 0, 0), "head": (14, 0, 0),
            "upper_leg.L": (62 + 14 * s, 0, 0), "lower_leg.L": (-80, 0, 0),
            "upper_leg.R": (62 - 14 * s, 0, 0), "lower_leg.R": (-80, 0, 0),
            "upper_arm.L": (-52, -52, 0), "upper_arm.R": (-52, 52, 0),
            "lower_arm.L": (0, 0, -48), "lower_arm.R": (0, 0, 48),
        }, (0.008 * s, 0.0, -0.31)))
    return keys


def clip_cardrive():
    keys = []
    turns = [0, 14, 0, -12, 0]
    for i, f in enumerate((0, 12, 24, 36, 48)):
        ht = turns[i]
        keys.append(K(f, {
            "head": (0, ht, 0),
            "upper_leg.L": (72, 0, 0), "lower_leg.L": (-66, 0, 0),
            "upper_leg.R": (72, 0, 0), "lower_leg.R": (-66, 0, 0),
            "upper_arm.L": (-54, -44, 0), "upper_arm.R": (-54, 44, 0),
        }, (0.0, 0.0, -0.30)))
    return keys


def clip_sit():
    keys = []
    for f in (0, 12, 24, 36, 48):
        br = math.sin(2 * math.pi * f / 48.0)
        keys.append(K(f, {
            "chest": (1 + 1.5 * br, 0, 0), "head": (-1 - 1.5 * br, 0, 0),
            "upper_leg.L": (80, 0, 0), "lower_leg.L": (-78, 0, 0),
            "upper_leg.R": (80, 0, 0), "lower_leg.R": (-78, 0, 0),
            "upper_arm.L": (-62, -22, 0), "upper_arm.R": (-62, 22, 0),
        }, (0.0, 0.0, -0.38)))
    return keys


def clip_idlelook():
    turns = [0, 18, 26, 22, -10, -4, 0]
    frames = [0, 8, 16, 24, 32, 40, 48]
    keys = []
    for f, t in zip(frames, turns):
        keys.append(K(f, {
            "neck": (-1, t * 0.35, 0), "head": (-1, t * 0.65, 0),
            "upper_arm.L": (-74, -4, 0), "upper_arm.R": (-74, 4, 0),
        }, (0.0, 0.0, 0.004)))
    return keys


def clip_wave():
    return [
        K(0, {}),
        K(8, {"upper_arm.R": (-14, 10, 0), "lower_arm.R": (88, 0, 0), "head": (-2, 6, 0)}),
        K(14, {"upper_arm.R": (-14, 10, 0), "lower_arm.R": (92, 0, 0), "hand.R": (0, 0, -18)}),
        K(20, {"upper_arm.R": (-14, 10, 0), "lower_arm.R": (80, 0, 0), "hand.R": (0, 0, 20)}),
        K(26, {"upper_arm.R": (-14, 10, 0), "lower_arm.R": (90, 0, 0)}),
        K(36, {}),
    ]


def clip_point():
    return [
        K(0, {}),
        K(10, {"upper_arm.R": (-72, 84, 0), "chest": (0, 6, 0), "head": (0, 5, 0)}),
        K(22, {"upper_arm.R": (-72, 85, 0), "chest": (0, 6, 0)}),
        K(36, {}),
    ]


def clip_victory():
    return [
        K(0, {}),
        K(12, {"upper_arm.L": (20, 0, 0), "upper_arm.R": (20, 0, 0), "head": (8, 0, 0)}, (0, 0, 0.10)),
        K(24, {"upper_arm.L": (26, 0, 0), "upper_arm.R": (26, 0, 0)}, (0, 0, 0.10)),
        K(36, {"upper_arm.L": (-30, 0, 0), "upper_arm.R": (-30, 0, 0)}),
        K(48, {}),
    ]


CLIP_FNS = {
    "Idle": clip_idle, "Walk": clip_walk, "SkatePush": clip_push, "SkateGlide": clip_glide,
    "SkateOllie": clip_ollie, "Brake": clip_brake, "Bail": clip_bail, "BikePedal": clip_bike,
    "Sit": clip_sit, "CarDrive": clip_cardrive, "IdleLook": clip_idlelook,
    "EmoteWave": clip_wave, "Point": clip_point, "Victory": clip_victory,
}
ALIASES = [("SkateCruise", "SkateGlide"), ("Ollie", "SkateOllie"), ("Fall", "Bail")]


def apply_clips(arm, clip_names):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    ad = arm.animation_data_create()
    actions = {}
    wanted = [c for c in clip_names if c in CLIP_FNS]
    for cname in wanted:
        keys = CLIP_FNS[cname]()
        act = bpy.data.actions.new(cname)
        act.use_fake_user = True
        ad.action = act
        if hasattr(act, "slots"):
            slot = act.slots.new(id_type="OBJECT", name=arm.name)
            if hasattr(ad, "action_slot"):
                ad.action_slot = slot
        for frame, rots, loc in keys:
            for pb in arm.pose.bones:
                rx, ry, rz = rots.get(pb.name, (0, 0, 0))
                pb.rotation_quaternion = Euler(
                    (math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ"
                ).to_quaternion()
                pb.keyframe_insert("rotation_quaternion", frame=frame)
            hips = arm.pose.bones["hips"]
            hips.location = (loc[0], loc[2], -loc[1])
            hips.keyframe_insert("location", frame=frame)
        actions[cname] = act
    if "Idle" in actions:
        for aname, src in ALIASES:
            if aname in clip_names and src in actions:
                a = actions[src].copy()
                a.name = aname
                a.use_fake_user = True
                actions[aname] = a
        ad.action = actions["Idle"]
    return actions


