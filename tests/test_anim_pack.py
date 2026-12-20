"""Shared 19-bone animation pack contract."""
from __future__ import annotations

import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLB = ROOT / "models" / "anim-pack-19" / "anim-pack-19.glb"
MANIFEST = ROOT / "models" / "anim-pack-19" / "anim-pack-19.json"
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
REQUIRED = [
    "Walk", "Run", "CrouchIdle", "CrouchWalk", "SkatePush", "SkateGlide",
    "SkateOllie", "Lockpick", "SearchContainer", "CraftTable", "Sit",
    "Sleep", "UseRadio", "HandOverItem", "MeleeSwing", "TiedCapturedIdle",
    "HallowStalk", "HallowLunge", "GuardIdle", "BartendWipe",
]


def _read_glb(path: Path):
    data = path.read_bytes()
    assert data[:4] == b"glTF"
    json_len = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + json_len]), data


def test_anim_pack_glb_exists_and_stays_small():
    assert GLB.is_file()
    assert GLB.stat().st_size <= 1_400_000


def test_anim_pack_has_19_bones_and_required_clips():
    js, _ = _read_glb(GLB)
    names = [n.get("name") for n in js["nodes"]]
    for bone in BONES:
        assert bone in names
    clips = [a["name"] for a in js["animations"]]
    for clip in REQUIRED:
        assert clip in clips
    assert not js.get("meshes")
    assert "KHR_draco_mesh_compression" not in (js.get("extensionsUsed") or [])
    assert "EXT_meshopt_compression" not in (js.get("extensionsUsed") or [])


def test_anim_pack_tracks_are_quaternions_and_hip_root():
    js, _ = _read_glb(GLB)
    nodes = [n.get("name") for n in js["nodes"]]
    walk = next(a for a in js["animations"] if a["name"] == "Walk")
    paths = {(nodes[ch["target"]["node"]], ch["target"]["path"]) for ch in walk["channels"]}
    for bone in BONES:
        assert (bone, "rotation") in paths
    assert ("hips", "translation") in paths
    assert all(path != "scale" for _, path in paths)


def test_anim_pack_manifest_matches_glb():
    meta = json.loads(MANIFEST.read_text(encoding="utf-8"))
    js, data = _read_glb(GLB)
    assert meta["id"] == "anim-pack-19"
    assert meta["bytes"] == len(data)
    assert sorted(c["name"] for c in meta["clips"]) == sorted(a["name"] for a in js["animations"])
    assert meta["bones"] == BONES
