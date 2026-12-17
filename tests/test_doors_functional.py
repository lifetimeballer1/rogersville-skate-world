"""Functional doors: connected asset, hinged leaf, collision, prompt.

Runs the Node checks against the real web modules, and grounds the house
leaf-extraction box against the shipped base-house GLB triangles.
Run pytest from the repo root.
"""
from __future__ import annotations

import json
import shutil
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS_DIR = ROOT / "tests" / "js"


def run_node(script: str) -> str:
    node = shutil.which("node")
    assert node, "node is required for the doors tests"
    proc = subprocess.run(
        [node, str(JS_DIR / script)],
        cwd=str(ROOT), capture_output=True, text=True, timeout=180,
    )
    assert proc.returncode == 0, (
        f"{script} failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    return proc.stdout


def test_doors_functional_node_script():
    out = run_node("doors_functional_test.mjs")
    assert "PASS prompt:" in out
    assert "PASS asset:" in out
    assert "PASS posed asset:" in out
    assert "PASS placeholder:" in out
    assert "PASS placed door:" in out
    assert "PASS house door:" in out
    assert "PASS contract:" in out
    assert "PASS doors functional test" in out


def _glb(path: Path):
    data = path.read_bytes()
    (length,) = struct.unpack_from("<I", data, 12)
    gltf = json.loads(data[20:20 + length])
    off = 20 + length
    (blen,) = struct.unpack_from("<I", data, off)
    return gltf, data[off + 8:off + 8 + blen]


def _accessor(gltf, buf, index):
    acc = gltf["accessors"][index]
    view = gltf["bufferViews"][acc["bufferView"]]
    fmt, _ = {5126: ("f", 4), 5123: ("H", 2), 5125: ("I", 4), 5121: ("B", 1)}[
        acc["componentType"]
    ]
    count = acc["count"] * {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[acc["type"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    return struct.unpack_from(f"<{count}{fmt}", buf, start)


def test_house_leaf_box_matches_shipped_glb():
    """The extraction box in web/base_house_site.js must actually contain
    the merged front-door leaf triangles of models/base-house/base-house.glb
    (247 tris at the time of writing), or the GLB door stays decorative."""
    gltf, buf = _glb(ROOT / "models" / "base-house" / "base-house.glb")
    inside = {}
    for node in gltf["nodes"]:
        if "mesh" not in node or node["name"] not in ("BaseHouse_Paint", "BaseHouse_ink"):
            continue
        count = 0
        for prim in gltf["meshes"][node["mesh"]]["primitives"]:
            pos = _accessor(gltf, buf, prim["attributes"]["POSITION"])
            idx = _accessor(gltf, buf, prim["indices"])
            for t in range(len(idx) // 3):
                cx = sum(pos[idx[t * 3 + k] * 3] for k in range(3)) / 3
                cy = sum(pos[idx[t * 3 + k] * 3 + 1] for k in range(3)) / 3
                cz = sum(pos[idx[t * 3 + k] * 3 + 2] for k in range(3)) / 3
                if 2.94 <= cx <= 3.24 and 0.31 <= cy <= 2.13 and -0.615 <= cz <= 0.615:
                    count += 1
        inside[node["name"]] = count
    assert inside.get("BaseHouse_Paint", 0) > 50, inside
    assert inside.get("BaseHouse_ink", 0) > 50, inside


def test_door_prompt_wired_into_game():
    """The walk-up prompt must reach the context-Use action and both inputs
    (touch Use button and E key), not just exist as a helper."""
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    assert "nearestDoorHere()" in game
    assert "toggleNearestDoor()" in game
    assert "act.kind === 'door'" in game
    assert "doorPieceTemplate" in game
    pack = (ROOT / "web" / "model_pack.js").read_text(encoding="utf-8")
    assert "door: 'base-door'" in pack


def test_doors_contract_report_covers_every_placed_building():
    """Brief acceptance: every placed new-asset building is either an
    enterable functional door or explicitly reported texture/merged-only
    in docs/DOORS_CONTRACT.md — none silently decorative."""
    import json as _json

    report = (ROOT / "docs" / "DOORS_CONTRACT.md").read_text(encoding="utf-8")
    placements = _json.loads(
        (ROOT / "data" / "game" / "building_overrides.json").read_text(encoding="utf-8")
    )["buildings"]
    assert placements, "building placements present"
    for b in placements:
        assert f"`{b['id']}`" in report, f"{b['id']} missing from doors audit report"
    for enterable in ("base-door", "base-house"):
        assert f"`{enterable}`" in report
    assert "Phone check" in report and "not done" in report
