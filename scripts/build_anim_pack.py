#!/usr/bin/env python3
"""Build the shared 19-bone animation pack GLB.

Canonical path (headless Blender):

    blender --background --python scripts/build_anim_pack.py

The script imports models/rider-a-slate/rider-a-slate.glb for the rest
pose, authors every clip on that 19-bone armature, strips the mesh, and
exports models/anim-pack-19/anim-pack-19.glb plus a JSON manifest.

Clips use eased keyframes, hip weight shift, opposite arm/leg swing, and
matching first/last poses on loops. Character GLBs are left unchanged.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RIDER = ROOT / "models" / "rider-a-slate" / "rider-a-slate.glb"
OUT_DIR = ROOT / "models" / "anim-pack-19"
OUT_GLB = OUT_DIR / "anim-pack-19.glb"
OUT_JSON = OUT_DIR / "anim-pack-19.json"

BONES = [
    "hips", "spine", "chest", "neck", "head",
    "shoulder.L", "shoulder.R",
    "upper_arm.L", "upper_arm.R",
    "lower_arm.L", "lower_arm.R",
    "hand.L", "hand.R",
    "upper_leg.L", "upper_leg.R",
    "lower_leg.L", "lower_leg.R",
    "foot.L", "foot.R",
]

FPS = 20
HANG_L = (-1.15, 0.0, 0.10)
HANG_R = (-1.15, 0.0, -0.10)


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ping(t: float) -> float:
    """0..1..0 over a clip, eased."""
    t = t % 1.0
    return ease(t * 2.0) if t < 0.5 else ease((1.0 - t) * 2.0)


def wave(t: float, turns: float = 1.0) -> float:
    return math.sin(t * math.tau * turns)


def hang(pose: dict) -> dict:
    pose.setdefault("upper_arm.L", HANG_L)
    pose.setdefault("upper_arm.R", HANG_R)
    pose.setdefault("lower_arm.L", (-0.18, 0.0, 0.0))
    pose.setdefault("lower_arm.R", (-0.18, 0.0, 0.0))
    return pose


def stand(t: float = 0.0) -> dict:
    breath = 0.03 * wave(t, 0.5)
    return hang({
        "spine": (0.04 + breath, 0.0, 0.0),
        "chest": (0.02, 0.0, 0.0),
        "hips_loc": (0.0, 0.0, 0.012 * wave(t, 0.5)),
    })


def walk_cycle(t: float, stride: float = 0.48, arm: float = 0.38, lean: float = 0.06,
               bounce: float = 0.028, knee: float = 0.42) -> dict:
    s = wave(t)
    c = wave(t + 0.25)
    pose = hang({
        "hips": (lean * 0.3, 0.0, 0.06 * s),
        "hips_loc": (0.012 * s, 0.0, bounce * abs(c)),
        "spine": (lean, 0.0, -0.05 * s),
        "chest": (0.02, 0.0, 0.08 * s),
        "head": (0.03, 0.0, -0.04 * s),
        "upper_leg.L": (stride * s, 0.0, 0.0),
        "upper_leg.R": (-stride * s, 0.0, 0.0),
        "lower_leg.L": (-0.12 - knee * max(0.0, -s), 0.0, 0.0),
        "lower_leg.R": (-0.12 - knee * max(0.0, s), 0.0, 0.0),
        "foot.L": (0.10 * s, 0.0, 0.0),
        "foot.R": (-0.10 * s, 0.0, 0.0),
        "upper_arm.L": (HANG_L[0], 0.0, HANG_L[2] + arm * s),
        "upper_arm.R": (HANG_R[0], 0.0, HANG_R[2] + arm * s),
        "lower_arm.L": (-0.28 - 0.12 * max(0.0, s), 0.0, 0.0),
        "lower_arm.R": (-0.28 - 0.12 * max(0.0, -s), 0.0, 0.0),
        "shoulder.L": (0.0, 0.0, 0.06 * s),
        "shoulder.R": (0.0, 0.0, 0.06 * s),
    })
    return pose


def crouch_base(t: float, walk: bool = False) -> dict:
    s = wave(t) if walk else 0.0
    pose = hang({
        "hips": (0.28, 0.0, 0.04 * s),
        "hips_loc": (0.0, 0.04, -0.28),
        "spine": (0.22, 0.0, -0.04 * s),
        "chest": (0.10, 0.0, 0.05 * s),
        "head": (-0.08, 0.0, 0.0),
        "upper_leg.L": (0.55 + 0.22 * s, 0.0, 0.04),
        "upper_leg.R": (0.55 - 0.22 * s, 0.0, -0.04),
        "lower_leg.L": (-0.95 - 0.18 * max(0.0, -s), 0.0, 0.0),
        "lower_leg.R": (-0.95 - 0.18 * max(0.0, s), 0.0, 0.0),
        "foot.L": (0.22, 0.0, 0.0),
        "foot.R": (0.22, 0.0, 0.0),
        "upper_arm.L": (-0.85, 0.0, 0.18 + 0.12 * s),
        "upper_arm.R": (-0.85, 0.0, -0.18 + 0.12 * s),
    })
    return pose


def skate_base(t: float, push: bool = False, carve: float = 0.0, brake: bool = False) -> dict:
    s = wave(t)
    pose = hang({
        "hips": (0.18, 0.0, 0.10 * carve),
        "hips_loc": (0.02 * carve, 0.0, -0.08),
        "spine": (0.16, 0.0, 0.12 * carve),
        "chest": (0.08, 0.0, 0.10 * carve),
        "head": (-0.06, 0.12 * carve, 0.0),
        "upper_leg.L": (0.28, 0.0, 0.06),
        "upper_leg.R": (0.22, 0.0, -0.04),
        "lower_leg.L": (-0.42, 0.0, 0.0),
        "lower_leg.R": (-0.36, 0.0, 0.0),
        "upper_arm.L": (-0.70, 0.0, 0.35),
        "upper_arm.R": (-0.70, 0.0, -0.35),
        "lower_arm.L": (-0.35, 0.0, 0.0),
        "lower_arm.R": (-0.35, 0.0, 0.0),
    })
    if push:
        pose["upper_leg.R"] = (-0.15 + 0.55 * max(0.0, s), 0.0, -0.08)
        pose["lower_leg.R"] = (-0.20 - 0.45 * max(0.0, s), 0.0, 0.0)
        pose["hips_loc"] = (0.0, 0.0, -0.08 + 0.02 * abs(s))
    if brake:
        pose["hips"] = (0.05, 0.0, 0.0)
        pose["spine"] = (-0.08, 0.0, 0.0)
        pose["upper_leg.R"] = (-0.35, 0.0, 0.0)
        pose["foot.R"] = (-0.25, 0.0, 0.0)
    return pose


def sit_base(t: float, talk: bool = False) -> dict:
    n = 0.08 * wave(t, 0.5) if talk else 0.03 * wave(t, 0.4)
    return hang({
        "hips": (0.08, 0.0, 0.0),
        "hips_loc": (0.0, 0.02, -0.40),
        "spine": (0.06, 0.0, n),
        "chest": (0.04, 0.0, 0.0),
        "head": (0.04 + (0.08 * wave(t) if talk else 0.0), 0.10 * wave(t, 0.5) if talk else 0.0, 0.0),
        "upper_leg.L": (1.35, 0.0, 0.08),
        "upper_leg.R": (1.35, 0.0, -0.08),
        "lower_leg.L": (-1.45, 0.0, 0.0),
        "lower_leg.R": (-1.45, 0.0, 0.0),
        "foot.L": (0.20, 0.0, 0.0),
        "foot.R": (0.20, 0.0, 0.0),
        "upper_arm.L": (-0.55, 0.0, 0.25),
        "upper_arm.R": (-0.55, 0.0, -0.25),
        "lower_arm.L": (-0.55, 0.0, 0.0),
        "lower_arm.R": (-0.55, 0.0, 0.0),
    })


def reach_hands(pose: dict, amount: float, height: float = -0.4) -> dict:
    pose["upper_arm.L"] = (HANG_L[0] + amount, 0.0, 0.35)
    pose["upper_arm.R"] = (HANG_R[0] + amount, 0.0, -0.35)
    pose["lower_arm.L"] = (height, 0.0, 0.0)
    pose["lower_arm.R"] = (height, 0.0, 0.0)
    pose["spine"] = (0.18 + 0.08 * amount, 0.0, 0.0)
    return pose


# --- clip pose functions: t in 0..1 -----------------------------------------

def pose_idle(t):
    return stand(t)


def pose_idle_look(t):
    p = stand(t)
    p["head"] = (0.04, 0.28 * wave(t), 0.06 * wave(t, 0.5))
    p["neck"] = (0.0, 0.12 * wave(t), 0.0)
    p["chest"] = (0.02, 0.06 * wave(t), 0.0)
    return p


def pose_walk(t):
    return walk_cycle(t)


def pose_run(t):
    return walk_cycle(t, stride=0.72, arm=0.55, lean=0.16, bounce=0.045, knee=0.62)


def pose_sprint(t):
    return walk_cycle(t, stride=0.88, arm=0.70, lean=0.24, bounce=0.055, knee=0.75)


def pose_crouch_idle(t):
    p = crouch_base(t, walk=False)
    p["head"] = (-0.06, 0.10 * wave(t, 0.5), 0.0)
    return p


def pose_crouch_walk(t):
    return crouch_base(t, walk=True)


def pose_turn(t):
    yaw = 0.55 * math.sin(t * math.pi)
    p = stand(t)
    p["hips"] = (0.04, 0.0, yaw)
    p["chest"] = (0.02, 0.0, yaw * 0.4)
    p["head"] = (0.0, yaw * 0.5, 0.0)
    p["upper_leg.L"] = (0.12 * math.sin(t * math.tau), 0.0, 0.08)
    p["upper_leg.R"] = (-0.12 * math.sin(t * math.tau), 0.0, -0.08)
    return p


def pose_jump(t):
    crouch = ping(min(1.0, t * 2.0)) if t < 0.45 else 0.0
    air = ping((t - 0.35) / 0.5) if 0.35 < t < 0.85 else 0.0
    p = stand(t)
    if t < 0.35:
        p.update(crouch_base(0.0))
        p["hips_loc"] = (0.0, 0.02, -0.18 * crouch)
    else:
        p["hips_loc"] = (0.0, 0.0, 0.16 * air)
        p["upper_leg.L"] = (0.35 * air, 0.0, 0.0)
        p["upper_leg.R"] = (0.35 * air, 0.0, 0.0)
        p["lower_leg.L"] = (-0.55 * air, 0.0, 0.0)
        p["lower_leg.R"] = (-0.55 * air, 0.0, 0.0)
        p["upper_arm.L"] = (-0.4, 0.0, 0.4)
        p["upper_arm.R"] = (-0.4, 0.0, -0.4)
    return p


def pose_vault(t):
    p = pose_jump(t)
    p["spine"] = (0.35 * ping(t), 0.0, 0.0)
    p["upper_arm.L"] = (-0.2, 0.0, 0.8)
    p["upper_arm.R"] = (-0.2, 0.0, -0.8)
    return p


def pose_climb(t):
    s = wave(t)
    p = hang({
        "hips": (0.12, 0.0, 0.0),
        "hips_loc": (0.0, 0.06, 0.08 * abs(s)),
        "spine": (0.18, 0.0, 0.0),
        "upper_arm.L": (-0.2, 0.0, 0.9 + 0.25 * s),
        "upper_arm.R": (-0.2, 0.0, -0.9 + 0.25 * s),
        "lower_arm.L": (-0.7, 0.0, 0.0),
        "lower_arm.R": (-0.7, 0.0, 0.0),
        "upper_leg.L": (0.55 + 0.25 * s, 0.0, 0.0),
        "upper_leg.R": (0.55 - 0.25 * s, 0.0, 0.0),
        "lower_leg.L": (-0.7, 0.0, 0.0),
        "lower_leg.R": (-0.7, 0.0, 0.0),
    })
    return p


def pose_fall(t):
    p = hang({
        "hips": (-0.35 * ease(t), 0.0, 0.25 * ease(t)),
        "hips_loc": (0.0, -0.04 * ease(t), -0.12 * ease(t)),
        "spine": (-0.25 * ease(t), 0.0, 0.15 * ease(t)),
        "upper_arm.L": (-0.3, 0.0, 0.9),
        "upper_arm.R": (-0.2, 0.0, -1.1),
        "upper_leg.L": (0.4, 0.0, 0.1),
        "upper_leg.R": (-0.2, 0.0, -0.15),
        "lower_leg.L": (-0.5, 0.0, 0.0),
        "lower_leg.R": (-0.3, 0.0, 0.0),
    })
    return p


def pose_land(t):
    squash = ping(t)
    p = stand(0)
    p["hips_loc"] = (0.0, 0.0, -0.16 * squash)
    p["upper_leg.L"] = (0.35 * squash, 0.0, 0.0)
    p["upper_leg.R"] = (0.35 * squash, 0.0, 0.0)
    p["lower_leg.L"] = (-0.55 * squash, 0.0, 0.0)
    p["lower_leg.R"] = (-0.55 * squash, 0.0, 0.0)
    p["spine"] = (0.18 * squash, 0.0, 0.0)
    return p


def pose_skate_push(t):
    return skate_base(t, push=True)


def pose_skate_glide(t):
    p = skate_base(t)
    p["hips_loc"] = (0.0, 0.0, -0.08 + 0.012 * wave(t, 0.5))
    return p


def pose_skate_cruise(t):
    p = skate_base(t)
    p["spine"] = (0.22, 0.0, 0.0)
    p["hips"] = (0.22, 0.0, 0.0)
    return p


def pose_carve_left(t):
    return skate_base(t, carve=-1.0)


def pose_carve_right(t):
    return skate_base(t, carve=1.0)


def pose_ollie(t):
    p = skate_base(0)
    if t < 0.28:
        c = ease(t / 0.28)
        p["hips_loc"] = (0.0, 0.02, -0.08 - 0.16 * c)
        p["upper_leg.L"] = (0.28 + 0.35 * c, 0.0, 0.06)
        p["upper_leg.R"] = (0.22 + 0.35 * c, 0.0, -0.04)
        p["lower_leg.L"] = (-0.42 - 0.35 * c, 0.0, 0.0)
        p["lower_leg.R"] = (-0.36 - 0.35 * c, 0.0, 0.0)
    else:
        a = ping((t - 0.28) / 0.72)
        p["hips_loc"] = (0.0, 0.0, -0.04 + 0.18 * a)
        p["upper_leg.L"] = (0.45, 0.0, 0.06)
        p["upper_leg.R"] = (0.40, 0.0, -0.04)
        p["lower_leg.L"] = (-0.7, 0.0, 0.0)
        p["lower_leg.R"] = (-0.65, 0.0, 0.0)
        p["upper_arm.L"] = (-0.45, 0.0, 0.5)
        p["upper_arm.R"] = (-0.45, 0.0, -0.5)
    return p


def pose_skate_brake(t):
    return skate_base(t, brake=True)


def pose_pickup_board(t):
    p = stand(0)
    bend = ping(t)
    p["hips_loc"] = (0.0, 0.04 * bend, -0.22 * bend)
    p["spine"] = (0.45 * bend, 0.0, 0.0)
    reach_hands(p, 0.55 * bend, -0.2)
    p["upper_leg.L"] = (0.35 * bend, 0.0, 0.0)
    p["upper_leg.R"] = (0.35 * bend, 0.0, 0.0)
    p["lower_leg.L"] = (-0.5 * bend, 0.0, 0.0)
    p["lower_leg.R"] = (-0.5 * bend, 0.0, 0.0)
    return p


def pose_drop_board(t):
    return pose_pickup_board(1.0 - t)


def pose_bail(t):
    return pose_fall(t)


def pose_bike(t):
    s = wave(t)
    p = sit_base(0)
    p["hips_loc"] = (0.0, 0.0, -0.36)
    p["upper_leg.L"] = (1.15 + 0.28 * s, 0.0, 0.06)
    p["upper_leg.R"] = (1.15 - 0.28 * s, 0.0, -0.06)
    p["lower_leg.L"] = (-1.25 - 0.22 * s, 0.0, 0.0)
    p["lower_leg.R"] = (-1.25 + 0.22 * s, 0.0, 0.0)
    p["upper_arm.L"] = (-0.35, 0.0, 0.55)
    p["upper_arm.R"] = (-0.35, 0.0, -0.55)
    p["lower_arm.L"] = (-0.45, 0.0, 0.0)
    p["lower_arm.R"] = (-0.45, 0.0, 0.0)
    p["spine"] = (0.22, 0.0, 0.0)
    return p


def pose_car(t):
    p = sit_base(t)
    p["hips_loc"] = (0.0, 0.0, -0.42)
    p["upper_arm.L"] = (-0.45, 0.0, 0.45)
    p["upper_arm.R"] = (-0.45, 0.0, -0.45)
    p["lower_arm.L"] = (-0.65, 0.0, 0.0)
    p["lower_arm.R"] = (-0.65, 0.0, 0.0)
    p["head"] = (0.02, 0.04 * wave(t, 0.3), 0.0)
    return p


def pose_sit(t):
    return sit_base(t)


def pose_open_door(t):
    p = stand(0)
    reach = ping(t)
    p["upper_arm.R"] = (-0.55, 0.0, -0.15 - 0.55 * reach)
    p["lower_arm.R"] = (-0.35, 0.0, 0.0)
    p["chest"] = (0.04, -0.18 * reach, 0.0)
    p["head"] = (0.0, -0.12 * reach, 0.0)
    return p


def pose_unlock(t):
    p = pose_open_door(t)
    p["upper_arm.R"] = (-0.75, 0.0, -0.35)
    p["hand.R"] = (0.0, 0.4 * wave(t, 2.0), 0.0)
    return p


def pose_lockpick(t):
    p = crouch_base(0)
    p["upper_arm.R"] = (-0.45, 0.0, -0.55)
    p["lower_arm.R"] = (-0.85, 0.0, 0.0)
    p["hand.R"] = (0.15 * wave(t, 3.0), 0.25 * wave(t, 2.0), 0.0)
    p["head"] = (-0.18, -0.12, 0.0)
    p["upper_arm.L"] = (-0.70, 0.0, 0.35)
    return p


def pose_barricade(t):
    p = stand(0)
    swing = ping(t)
    p["upper_arm.R"] = (-0.2 - 0.9 * swing, 0.0, -0.25)
    p["lower_arm.R"] = (-0.4, 0.0, 0.0)
    p["spine"] = (0.12, 0.0, 0.10 * swing)
    p["chest"] = (0.06, 0.0, 0.12 * swing)
    return p


def pose_hammer(t):
    return pose_barricade(t)


def pose_knock(t):
    p = stand(0)
    k = abs(wave(t, 2.0))
    p["upper_arm.R"] = (-0.55, 0.0, -0.45)
    p["lower_arm.R"] = (-0.55 - 0.25 * k, 0.0, 0.0)
    return p


def pose_force_door(t):
    p = stand(0)
    hit = ping(t)
    p["spine"] = (0.22 * hit, 0.0, 0.0)
    p["hips_loc"] = (0.0, 0.06 * hit, -0.04)
    p["upper_arm.L"] = (-0.4, 0.0, 0.7)
    p["upper_arm.R"] = (-0.4, 0.0, -0.7)
    p["upper_leg.L"] = (0.25 * hit, 0.0, 0.0)
    return p


def pose_search(t):
    p = stand(0)
    s = wave(t)
    p["spine"] = (0.28, 0.12 * s, 0.0)
    p["head"] = (-0.12, 0.16 * s, 0.0)
    p["upper_arm.L"] = (-0.55, 0.0, 0.45 + 0.15 * s)
    p["upper_arm.R"] = (-0.55, 0.0, -0.45 + 0.15 * s)
    p["lower_arm.L"] = (-0.55, 0.0, 0.0)
    p["lower_arm.R"] = (-0.45, 0.0, 0.0)
    p["hips_loc"] = (0.0, 0.03, -0.08)
    return p


def pose_pickup_ground(t):
    return pose_pickup_board(t)


def pose_pickup_table(t):
    p = stand(0)
    r = ping(t)
    p["upper_arm.R"] = (-0.45, 0.0, -0.55 * r)
    p["lower_arm.R"] = (-0.35, 0.0, 0.0)
    p["spine"] = (0.10 * r, 0.0, 0.0)
    return p


def pose_backpack(t):
    p = stand(0)
    r = ping(t)
    p["upper_arm.L"] = (-0.35, 0.0, 0.85 * r)
    p["upper_arm.R"] = (-0.85, 0.0, -0.25)
    p["head"] = (0.12 * r, 0.18 * r, 0.0)
    p["spine"] = (0.08, 0.12 * r, 0.0)
    return p


def pose_inventory(t):
    return pose_backpack(t)


def pose_craft(t):
    p = stand(0)
    s = wave(t, 1.5)
    p["spine"] = (0.22, 0.0, 0.0)
    p["head"] = (-0.16, 0.0, 0.0)
    p["hips_loc"] = (0.0, 0.02, -0.06)
    p["upper_arm.L"] = (-0.55, 0.0, 0.40)
    p["upper_arm.R"] = (-0.35 - 0.35 * abs(s), 0.0, -0.35)
    p["lower_arm.L"] = (-0.55, 0.0, 0.0)
    p["lower_arm.R"] = (-0.45, 0.0, 0.0)
    return p


def pose_repair(t):
    p = pose_craft(t)
    p["upper_arm.L"] = (-0.25, 0.0, 0.55)
    p["head"] = (-0.22, 0.08 * wave(t), 0.0)
    return p


def pose_place(t):
    p = pose_pickup_board(t)
    p["upper_arm.L"] = (-0.45, 0.0, 0.45)
    p["upper_arm.R"] = (-0.45, 0.0, -0.45)
    return p


def pose_carry(t):
    p = walk_cycle(t, stride=0.32, arm=0.05, lean=0.10)
    p["upper_arm.L"] = (-0.45, 0.0, 0.55)
    p["upper_arm.R"] = (-0.45, 0.0, -0.55)
    p["lower_arm.L"] = (-0.85, 0.0, 0.0)
    p["lower_arm.R"] = (-0.85, 0.0, 0.0)
    return p


def pose_set_trap(t):
    p = crouch_base(0)
    r = ping(t)
    p["upper_arm.L"] = (-0.55, 0.0, 0.45)
    p["upper_arm.R"] = (-0.45 - 0.25 * r, 0.0, -0.40)
    p["head"] = (-0.22, 0.0, 0.0)
    return p


def pose_check_trap(t):
    p = crouch_base(0)
    p["head"] = (-0.18, 0.16 * wave(t), 0.0)
    p["upper_arm.R"] = (-0.50, 0.0, -0.45)
    return p


def pose_sit_down(t):
    a = ease(t)
    stand_p = stand(0)
    sit_p = sit_base(0)
    return blend(stand_p, sit_p, a)


def pose_stand_up(t):
    return pose_sit_down(1.0 - t)


def pose_sit_talk(t):
    return sit_base(t, talk=True)


def pose_sleep(t):
    p = sit_base(t)
    p["hips"] = (0.55, 0.0, 0.15)
    p["hips_loc"] = (0.0, 0.08, -0.55)
    p["spine"] = (0.35, 0.0, 0.08)
    p["head"] = (0.25, 0.20, 0.0)
    p["upper_leg.L"] = (1.15, 0.0, 0.12)
    p["upper_leg.R"] = (0.95, 0.0, -0.05)
    p["chest"] = (0.08 + 0.03 * wave(t, 0.4), 0.0, 0.0)
    return p


def pose_rest(t):
    return pose_sleep(t)


def pose_eat(t):
    p = stand(0)
    r = ping(t)
    p["upper_arm.R"] = (-0.35, 0.0, -0.15)
    p["lower_arm.R"] = (-1.15 * r - 0.2, 0.0, 0.0)
    p["head"] = (0.10 * r, 0.0, 0.0)
    return p


def pose_bandage(t):
    p = stand(0)
    r = ping(t)
    p["upper_arm.L"] = (-0.55, 0.0, 0.35)
    p["upper_arm.R"] = (-0.65, 0.0, -0.15)
    p["lower_arm.L"] = (-0.85, 0.0, 0.0)
    p["lower_arm.R"] = (-0.95, 0.0, 0.0)
    p["head"] = (0.16 * r, 0.0, 0.0)
    p["spine"] = (0.10, 0.0, 0.0)
    return p


def pose_talk(t):
    p = stand(t)
    s = wave(t)
    p["upper_arm.R"] = (-0.55, 0.0, -0.25 - 0.25 * s)
    p["lower_arm.R"] = (-0.45, 0.0, 0.0)
    p["head"] = (0.04, 0.08 * s, 0.0)
    p["chest"] = (0.02, 0.06 * s, 0.0)
    return p


def pose_listen(t):
    p = stand(t)
    p["head"] = (0.10 * abs(wave(t, 1.5)), 0.06, 0.0)
    p["neck"] = (0.06 * abs(wave(t, 1.5)), 0.0, 0.0)
    return p


def pose_handover(t):
    p = stand(0)
    r = ping(t)
    p["upper_arm.R"] = (-0.45, 0.0, -0.15 - 0.45 * r)
    p["lower_arm.R"] = (-0.25, 0.0, 0.0)
    p["chest"] = (0.04, -0.10 * r, 0.0)
    return p


def pose_read(t):
    p = stand(0)
    p["head"] = (0.28, 0.04 * wave(t), 0.0)
    p["upper_arm.L"] = (-0.55, 0.0, 0.35)
    p["upper_arm.R"] = (-0.55, 0.0, -0.35)
    p["lower_arm.L"] = (-0.95, 0.0, 0.0)
    p["lower_arm.R"] = (-0.95, 0.0, 0.0)
    return p


def pose_ledger(t):
    return pose_read(t)


def pose_radio(t):
    p = stand(t)
    p["upper_arm.L"] = (-0.35, 0.0, 0.15)
    p["lower_arm.L"] = (-1.25, 0.0, 0.0)
    p["head"] = (0.08, 0.18, 0.0)
    p["hand.L"] = (0.0, 0.1 * wave(t, 2.0), 0.0)
    return p


def pose_bartend(t):
    p = stand(0)
    s = wave(t)
    p["spine"] = (0.12, 0.10 * s, 0.0)
    p["upper_arm.R"] = (-0.55, 0.0, -0.35 + 0.25 * s)
    p["lower_arm.R"] = (-0.45, 0.0, 0.0)
    p["upper_arm.L"] = (-0.70, 0.0, 0.30)
    return p


def pose_guard(t):
    p = stand(t)
    p["upper_arm.L"] = (-0.95, 0.0, 0.18)
    p["upper_arm.R"] = (-0.95, 0.0, -0.18)
    p["lower_arm.L"] = (-0.55, 0.0, 0.0)
    p["lower_arm.R"] = (-0.55, 0.0, 0.0)
    p["head"] = (0.02, 0.16 * wave(t, 0.4), 0.0)
    return p


def pose_patrol(t):
    p = pose_guard(t)
    p["head"] = (0.0, 0.35 * wave(t), 0.0)
    p["chest"] = (0.02, 0.12 * wave(t), 0.0)
    return p


def pose_tied(t):
    p = crouch_base(t)
    p["upper_arm.L"] = (-0.35, 0.0, 0.85)
    p["upper_arm.R"] = (-0.35, 0.0, -0.85)
    p["lower_arm.L"] = (-0.95, 0.0, 0.0)
    p["lower_arm.R"] = (-0.95, 0.0, 0.0)
    p["head"] = (0.12, 0.10 * wave(t, 0.5), 0.0)
    p["spine"] = (0.18, 0.0, 0.04 * wave(t, 0.5))
    return p


def pose_wave(t):
    p = stand(0)
    p["upper_arm.R"] = (-0.15, 0.0, -0.15)
    p["lower_arm.R"] = (-0.35, 0.0, 0.35 * wave(t, 2.0))
    p["hand.R"] = (0.0, 0.0, 0.25 * wave(t, 2.0))
    return p


def pose_point(t):
    p = stand(0)
    r = ease(min(1.0, t * 1.4))
    p["upper_arm.R"] = (-0.35, 0.0, -0.15 - 0.85 * r)
    p["lower_arm.R"] = (-0.10, 0.0, 0.0)
    p["head"] = (0.0, -0.12 * r, 0.0)
    return p


def pose_victory(t):
    p = stand(0)
    r = ping(t)
    p["upper_arm.L"] = (-0.15, 0.0, 0.15)
    p["upper_arm.R"] = (-0.15, 0.0, -0.15)
    p["hips_loc"] = (0.0, 0.0, 0.06 * r)
    p["head"] = (-0.08 * r, 0.0, 0.0)
    return p


def pose_melee(t):
    p = stand(0)
    swing = math.sin(min(1.0, t) * math.pi)
    p["chest"] = (0.06, 0.0, 0.35 * swing)
    p["spine"] = (0.08, 0.0, 0.20 * swing)
    p["hips"] = (0.04, 0.0, 0.18 * swing)
    p["upper_arm.R"] = (-0.25, 0.0, -0.2 - 1.1 * swing)
    p["lower_arm.R"] = (-0.35, 0.0, 0.0)
    p["upper_arm.L"] = (-0.85, 0.0, 0.25)
    return p


def pose_melee_heavy(t):
    p = pose_melee(t)
    p["spine"] = (0.16, 0.0, 0.28 * math.sin(min(1.0, t) * math.pi))
    p["hips_loc"] = (0.0, 0.04 * ping(t), -0.06)
    return p


def pose_block(t):
    p = stand(t)
    p["upper_arm.L"] = (-0.35, 0.0, 0.55)
    p["upper_arm.R"] = (-0.35, 0.0, -0.55)
    p["lower_arm.L"] = (-1.05, 0.0, 0.0)
    p["lower_arm.R"] = (-1.05, 0.0, 0.0)
    p["spine"] = (0.10, 0.0, 0.0)
    return p


def pose_dodge(t):
    p = stand(0)
    d = ping(t)
    p["hips"] = (0.08, 0.0, 0.35 * d)
    p["hips_loc"] = (0.16 * d, 0.0, -0.08 * d)
    p["spine"] = (0.10, 0.0, 0.18 * d)
    p["upper_leg.L"] = (0.25 * d, 0.0, 0.1)
    return p


def pose_hit(t):
    p = stand(0)
    h = ping(t)
    p["spine"] = (-0.22 * h, 0.0, 0.18 * h)
    p["head"] = (-0.18 * h, 0.12 * h, 0.0)
    p["hips_loc"] = (0.0, -0.05 * h, 0.0)
    return p


def pose_throw(t):
    p = stand(0)
    swing = math.sin(min(1.0, t) * math.pi)
    p["upper_arm.R"] = (-0.15, 0.0, 0.4 - 1.3 * swing)
    p["chest"] = (0.04, 0.0, 0.25 * swing)
    return p


def pose_surrender(t):
    p = stand(t)
    p["upper_arm.L"] = (-0.15, 0.0, 0.10)
    p["upper_arm.R"] = (-0.15, 0.0, -0.10)
    p["lower_arm.L"] = (-0.15, 0.0, 0.0)
    p["lower_arm.R"] = (-0.15, 0.0, 0.0)
    return p


def pose_hallow_stalk(t):
    p = walk_cycle(t, stride=0.38, arm=0.12, lean=0.28, bounce=0.02, knee=0.35)
    p["head"] = (0.18, 0.08 * wave(t, 0.5), 0.0)
    p["upper_arm.L"] = (-0.75, 0.0, 0.25)
    p["upper_arm.R"] = (-0.75, 0.0, -0.25)
    return p


def pose_hallow_lunge(t):
    p = pose_hallow_stalk(0)
    lunge = ping(t)
    p["hips_loc"] = (0.0, 0.12 * lunge, -0.06)
    p["spine"] = (0.40 * lunge, 0.0, 0.0)
    p["upper_arm.L"] = (-0.25, 0.0, 0.7)
    p["upper_arm.R"] = (-0.25, 0.0, -0.7)
    return p


def blend(a: dict, b: dict, t: float) -> dict:
    keys = set(a) | set(b)
    out = {}
    for k in keys:
        va = a.get(k, (0.0, 0.0, 0.0))
        vb = b.get(k, (0.0, 0.0, 0.0))
        out[k] = tuple(va[i] + (vb[i] - va[i]) * t for i in range(3))
    return out


CLIPS = [
    ("Idle", 2.0, True, pose_idle),
    ("IdleLook", 3.2, True, pose_idle_look),
    ("Walk", 1.0, True, pose_walk),
    ("Run", 0.72, True, pose_run),
    ("Sprint", 0.58, True, pose_sprint),
    ("CrouchIdle", 1.6, True, pose_crouch_idle),
    ("CrouchWalk", 1.1, True, pose_crouch_walk),
    ("Turn", 0.8, False, pose_turn),
    ("Jump", 0.7, False, pose_jump),
    ("Vault", 0.85, False, pose_vault),
    ("Climb", 1.2, True, pose_climb),
    ("Fall", 0.7, False, pose_fall),
    ("Land", 0.45, False, pose_land),
    ("SkatePush", 0.9, True, pose_skate_push),
    ("SkateCruise", 1.2, True, pose_skate_cruise),
    ("SkateGlide", 1.2, True, pose_skate_glide),
    ("SkateCarveLeft", 1.0, True, pose_carve_left),
    ("SkateCarveRight", 1.0, True, pose_carve_right),
    ("SkateOllie", 0.7, False, pose_ollie),
    ("Ollie", 0.7, False, pose_ollie),
    ("SkateBrake", 0.8, True, pose_skate_brake),
    ("Brake", 0.8, True, pose_skate_brake),
    ("SkatePickupBoard", 0.9, False, pose_pickup_board),
    ("SkateDropBoard", 0.8, False, pose_drop_board),
    ("Bail", 0.7, False, pose_bail),
    ("BikePedal", 0.8, True, pose_bike),
    ("CarDrive", 1.6, True, pose_car),
    ("Sit", 2.0, True, pose_sit),
    ("OpenDoor", 0.8, False, pose_open_door),
    ("UnlockDoor", 0.9, False, pose_unlock),
    ("Lockpick", 1.4, True, pose_lockpick),
    ("BarricadeDoor", 0.9, False, pose_barricade),
    ("HammerBoard", 0.7, False, pose_hammer),
    ("KnockDoor", 0.8, False, pose_knock),
    ("ForceDoor", 0.7, False, pose_force_door),
    ("SearchContainer", 1.4, True, pose_search),
    ("PickupGround", 0.8, False, pose_pickup_ground),
    ("PickupTable", 0.7, False, pose_pickup_table),
    ("OpenBackpack", 0.9, False, pose_backpack),
    ("InventoryCheck", 1.0, False, pose_inventory),
    ("CraftTable", 1.3, True, pose_craft),
    ("RepairTech", 1.4, True, pose_repair),
    ("PlaceFurniture", 0.9, False, pose_place),
    ("CarryBox", 1.1, True, pose_carry),
    ("SetTrap", 1.1, False, pose_set_trap),
    ("CheckTrap", 1.0, False, pose_check_trap),
    ("SitDown", 0.8, False, pose_sit_down),
    ("StandUp", 0.8, False, pose_stand_up),
    ("SitIdleTalk", 2.0, True, pose_sit_talk),
    ("Sleep", 2.4, True, pose_sleep),
    ("Rest", 2.4, True, pose_rest),
    ("EatDrink", 1.0, False, pose_eat),
    ("BandageHeal", 1.1, False, pose_bandage),
    ("TalkGesture", 1.6, True, pose_talk),
    ("ListenNod", 1.4, True, pose_listen),
    ("HandOverItem", 0.9, False, pose_handover),
    ("ReadNote", 1.6, True, pose_read),
    ("CheckLedger", 1.6, True, pose_ledger),
    ("UseRadio", 1.5, True, pose_radio),
    ("BartendWipe", 1.4, True, pose_bartend),
    ("GuardIdle", 2.2, True, pose_guard),
    ("PatrolLookout", 2.4, True, pose_patrol),
    ("TiedCapturedIdle", 2.0, True, pose_tied),
    ("EmoteWave", 1.4, False, pose_wave),
    ("Point", 1.0, False, pose_point),
    ("Victory", 1.2, False, pose_victory),
    ("MeleeSwing", 0.55, False, pose_melee),
    ("MeleeHeavy", 0.75, False, pose_melee_heavy),
    ("BlockGuard", 1.2, True, pose_block),
    ("DodgeStep", 0.5, False, pose_dodge),
    ("HitReact", 0.5, False, pose_hit),
    ("ThrowItem", 0.6, False, pose_throw),
    ("SurrenderHandsUp", 1.4, True, pose_surrender),
    ("HallowStalk", 1.3, True, pose_hallow_stalk),
    ("HallowLunge", 0.6, False, pose_hallow_lunge),
]


def apply_pose(arm, pose: dict) -> None:
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
    for name, value in pose.items():
        if name == "hips_loc":
            arm.pose.bones["hips"].location = value
            continue
        pb = arm.pose.bones.get(name)
        if pb is None:
            continue
        pb.rotation_euler = value


def key_pose(arm, frame: int) -> None:
    for pb in arm.pose.bones:
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    arm.pose.bones["hips"].keyframe_insert(data_path="location", frame=frame)


def build() -> None:
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(RIDER))

    # Drop leftover meshes / helpers; keep the rider armature + root.
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for obj in list(bpy.data.objects):
        if obj.type == "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    for act in list(bpy.data.actions):
        bpy.data.actions.remove(act)

    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    arm.animation_data_create()

    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start = 1

    missing = [b for b in BONES if b not in arm.pose.bones]
    if missing:
        raise SystemExit("missing bones: " + ", ".join(missing))

    manifest = {"id": "anim-pack-19", "fps": FPS, "bones": BONES, "clips": []}

    for name, dur, loop, fn in CLIPS:
        frames = max(2, int(round(dur * FPS)))
        action = bpy.data.actions.new(name)
        arm.animation_data.action = action
        last = frames if loop else frames
        for i in range(last + 1):
            t = 0.0 if last == 0 else i / last
            if loop and i == last:
                t = 0.0
            apply_pose(arm, fn(t))
            key_pose(arm, i + 1)
        # Linear keys keep the GLB small; runtime interpolates.
        for fc in action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        scene.frame_end = last + 1
        manifest["clips"].append({
            "name": name,
            "duration": round(dur, 3),
            "loop": loop,
            "frames": last + 1,
        })
        print(f"keyed {name} frames={last + 1} loop={loop}")

    # NLA tracks so the exporter writes every action, not only the active one.
    arm.animation_data.action = None
    while arm.animation_data.nla_tracks:
        arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])
    for name, dur, loop, fn in CLIPS:
        action = bpy.data.actions[name]
        track = arm.animation_data.nla_tracks.new()
        track.name = name
        track.strips.new(name, 1, action)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format="GLB",
        export_animations=True,
        export_animation_mode="ACTIONS",
        export_nla_strips=False,
        export_def_bones=False,
        export_skins=False,
        export_morph=False,
        export_apply=False,
        export_yup=True,
    )
    strip_unused_tracks(OUT_GLB)
    manifest["bytes"] = OUT_GLB.stat().st_size
    OUT_JSON.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT_GLB} ({manifest['bytes']} bytes) clips={len(CLIPS)}")


def strip_unused_tracks(path: Path) -> None:
    """Keep 19 bone rotations + hips translation. Drop scale / other translations."""
    import struct

    data = path.read_bytes()
    json_len = struct.unpack_from("<I", data, 12)[0]
    js = json.loads(data[20:20 + json_len])
    bin_chunk_off = 20 + json_len
    chunk_len, _chunk_type = struct.unpack_from("<I4s", data, bin_chunk_off)
    blob = data[bin_chunk_off + 8: bin_chunk_off + 8 + chunk_len]
    nodes = [n.get("name") for n in js["nodes"]]

    new_blob = bytearray()
    new_views = []
    new_accs = []
    acc_map = {}

    def keep_acc(old_i):
        if old_i in acc_map:
            return acc_map[old_i]
        acc = js["accessors"][old_i]
        bv = js["bufferViews"][acc["bufferView"]]
        ncomp = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[acc["type"]]
        width = {5126: 4, 5123: 2, 5121: 1, 5125: 4}[acc["componentType"]]
        start = (bv.get("byteOffset") or 0) + (acc.get("byteOffset") or 0)
        payload = blob[start:start + acc["count"] * ncomp * width]
        while len(new_blob) % 4:
            new_blob.append(0)
        view_i = len(new_views)
        new_views.append({"buffer": 0, "byteOffset": len(new_blob), "byteLength": len(payload)})
        new_blob.extend(payload)
        new_acc = {k: acc[k] for k in acc if k not in ("bufferView", "byteOffset")}
        new_acc["bufferView"] = view_i
        acc_i = len(new_accs)
        new_accs.append(new_acc)
        acc_map[old_i] = acc_i
        return acc_i

    kept = []
    for anim in js["animations"]:
        channels, samplers, samp_map = [], [], {}
        for ch in anim["channels"]:
            node = nodes[ch["target"]["node"]]
            path_name = ch["target"]["path"]
            if path_name == "scale":
                continue
            if path_name == "translation" and node != "hips":
                continue
            old_s = ch["sampler"]
            if old_s not in samp_map:
                samp = anim["samplers"][old_s]
                samp_map[old_s] = len(samplers)
                samplers.append({
                    "input": keep_acc(samp["input"]),
                    "output": keep_acc(samp["output"]),
                    "interpolation": samp.get("interpolation", "LINEAR"),
                })
            channels.append({"sampler": samp_map[old_s], "target": ch["target"]})
        kept.append({"name": anim["name"], "channels": channels, "samplers": samplers})

    js["animations"] = kept
    js["accessors"] = new_accs
    js["bufferViews"] = new_views
    js["buffers"] = [{"byteLength": len(new_blob)}]
    js_bytes = json.dumps(js, separators=(",", ":")).encode("utf-8")
    js_bytes += b" " * ((4 - (len(js_bytes) % 4)) % 4)
    blob_padded = bytes(new_blob) + (b"\x00" * ((4 - (len(new_blob) % 4)) % 4))
    total = 12 + 8 + len(js_bytes) + 8 + len(blob_padded)
    out = bytearray()
    out += struct.pack("<4sII", b"glTF", 2, total)
    out += struct.pack("<I4s", len(js_bytes), b"JSON")
    out += js_bytes
    out += struct.pack("<I4s", len(blob_padded), b"BIN\x00")
    out += blob_padded
    path.write_bytes(out)


if __name__ == "__main__":
    # Allow `python3 scripts/build_anim_pack.py` to re-exec under Blender.
    try:
        import bpy  # noqa: F401
    except ImportError:
        blender = os.environ.get("BLENDER", "/tmp/blender/blender-4.2.3-linux-x64/blender")
        if not Path(blender).exists():
            raise SystemExit("Blender not found. Set BLENDER or install headless Blender.")
        os.execv(blender, [blender, "--background", "--python", str(Path(__file__).resolve())])
    build()
