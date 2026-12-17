"""Base-piece drop-in tests (node contracts, GLB swap, stand-in fallback).

Runs the Node checks against the real web modules and verifies the contract
names come from models/specs/base-*.md and the merged base-fence GLB.
Run pytest from the repo root.
"""
from __future__ import annotations

import json
import re
import shutil
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS_DIR = ROOT / "tests" / "js"
MODELS_JS = ROOT / "web" / "base_piece_models.js"
PIECES = ROOT / "data" / "game" / "base_pieces.json"
FENCE_GLB = ROOT / "models" / "base-fence" / "base-fence.glb"

BASE_IDS = [
    "base-gate", "base-workbench", "base-garden-plot", "base-board-rack",
    "base-campfire", "base-bedroll", "base-stash", "base-water-collector",
    "base-barricade", "base-beacon", "base-fence", "base-door",
]
BASE_TYPES = [
    "gate", "workbench", "garden_plot", "board_rack", "campfire", "bedroll",
    "stash", "water_collector", "barricade", "beacon", "fence", "door",
]


def run_node(script: str, *args: str) -> str:
    node = shutil.which("node")
    assert node, "node is required for the base piece drop-in tests"
    proc = subprocess.run(
        [node, str(JS_DIR / script), *args],
        cwd=str(ROOT), capture_output=True, text=True, timeout=180,
    )
    assert proc.returncode == 0, (
        f"{script} {' '.join(args)} failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    return proc.stdout


def contract_from_js() -> dict[str, list[str]]:
    src = MODELS_JS.read_text(encoding="utf-8")
    start = src.index("export const BASE_PIECE_NODE_NAMES")
    end = src.index("export function basePieceContractNodes")
    block = src[start:end]
    rows = re.findall(r"'([a-z0-9-]+)':\s*Object\.freeze\(\[(.*?)\]\)", block, re.S)
    return {key: re.findall(r"'([^']+)'", value) for key, value in rows}


def spec_nodes(model_id: str) -> list[str]:
    text = (ROOT / "models" / "specs" / f"{model_id}.md").read_text(encoding="utf-8")
    if model_id == "base-door":
        raise AssertionError("base-door has no spec; see contract test")
    root = re.search(r"Root node `([A-Za-z0-9_]+)`", text)
    paint = re.search(r"Parts \(painted meshes `([A-Za-z0-9_]+)`", text)
    ink = re.search(r"\*\*Ink mesh:\*\* `([A-Za-z0-9_]+)`", text)
    assert root, f"{model_id} spec missing root node line"
    assert paint, f"{model_id} spec missing painted mesh name"
    assert ink, f"{model_id} spec missing ink mesh name"
    return [root.group(1), paint.group(1), ink.group(1)]


def glb_node_names(path: Path) -> set[str]:
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67 and version == 2, "not a GLB v2 file"
    offset = 12
    while offset < min(length, len(data)):
        chunk_len, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        chunk = data[offset:offset + chunk_len]
        offset += chunk_len
        if chunk_type == 0x4E4F534A:  # JSON
            doc = json.loads(chunk.decode("utf-8"))
            return {str(n.get("name", "")) for n in doc.get("nodes", []) if isinstance(n, dict)}
    raise AssertionError("GLB has no JSON chunk")


def test_base_piece_dropin_node_script():
    out = run_node("base_piece_dropin_test.mjs")
    assert "PASS base contracts:" in out
    assert "PASS present: all 11 base ids" in out
    assert "PASS absent: all 11 base ids" in out
    assert "PASS drift:" in out
    assert "PASS direct load:" in out
    assert "PASS house hooks:" in out
    assert "PASS base piece drop-in test" in out


def test_base_piece_contract_names_come_from_specs_and_merged_fence():
    contract = contract_from_js()
    assert sorted(contract) == sorted(BASE_IDS), f"contract ids drifted: {sorted(contract)}"
    for model_id in BASE_IDS:
        if model_id == "base-door":
            # House-kit part-mesh door: no models/specs/base-door.md yet, and
            # no merged Paint/ink pair to spec. Its contract nodes are
            # verified against the shipped GLBs in test_doors_functional.py.
            assert contract[model_id][0] == "BaseDoor_Root"
            continue
        assert contract[model_id] == spec_nodes(model_id), (
            f"{model_id} contract {contract[model_id]} != spec {spec_nodes(model_id)}"
        )
    # The merged base-fence GLB is the reference layout: root + Paint + ink.
    assert FENCE_GLB.exists(), "merged models/base-fence/base-fence.glb is missing"
    names = glb_node_names(FENCE_GLB)
    missing = [n for n in contract["base-fence"] if n not in names]
    assert not missing, f"base-fence.glb missing contract nodes: {missing}"


def test_base_piece_slots_exist_in_pieces_and_specs():
    data = json.loads(PIECES.read_text(encoding="utf-8"))
    by_type = {p["type"]: p for p in data["pieces"]}
    for piece_type in BASE_TYPES:
        assert piece_type in by_type, f"{piece_type} missing from base_pieces.json"
    for model_id in BASE_IDS:
        if model_id == "base-door":
            continue  # no spec yet; see contract test above
        assert (ROOT / "models" / "specs" / f"{model_id}.md").is_file(), f"missing spec {model_id}.md"
