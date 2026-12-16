"""Model id / slot wiring tests (base pieces, weapons/tools, raiders, props).

Runs the Node checks against the real web modules. Run pytest from the repo root.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS_DIR = ROOT / "tests" / "js"
MODEL_PACK = ROOT / "web" / "model_pack.js"
PIECES = ROOT / "data" / "game" / "base_pieces.json"


def run_node(script: str, *args: str) -> str:
    node = shutil.which("node")
    assert node, "node is required for the model slot tests"
    proc = subprocess.run(
        [node, str(JS_DIR / script), *args],
        cwd=str(ROOT), capture_output=True, text=True, timeout=180,
    )
    assert proc.returncode == 0, (
        f"{script} {' '.join(args)} failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    return proc.stdout


def test_model_slots_wiring_and_soft_fail():
    out = run_node("model_slots_test.mjs")
    assert "PASS MODEL_IDS: 24 new spec ids wired" in out
    assert "PASS model pack:" in out
    assert "PASS base pieces:" in out
    assert "PASS house pieces:" in out
    assert "PASS night raid actors:" in out
    assert "PASS model slots test" in out


def test_new_spec_ids_all_have_model_ids_entries():
    src = MODEL_PACK.read_text(encoding="utf-8")
    block = src[src.index("export const MODEL_IDS"):src.index("const SAFE_ID")]
    specs = sorted((ROOT / "models" / "specs").glob("*.md"))
    queue = (ROOT / "models" / "specs" / "QUEUE.md").read_text(encoding="utf-8")
    new_ids = []
    # All 24 new spec ids: 21 rows still marked `**no**` plus the 3 base pieces
    # wired at 89a6f2c (beacon, board_rack, barricade).
    wired_base = ("yes (`base-beacon`", "yes (`base-board-rack`", "yes (`base-barricade`")
    for line in queue.splitlines():
        if "**no**" not in line and not any(w in line for w in wired_base):
            continue
        m = re.match(r"\|\s*\d+\s*\|\s*`([a-z0-9-]+)\.md`", line)
        if m:
            new_ids.append(m.group(1))
    assert len(new_ids) == 24, f"expected 24 new spec ids in QUEUE.md, got {len(new_ids)}"
    missing = [i for i in new_ids if f"'{i}'" not in block]
    assert not missing, f"MODEL_IDS missing new spec ids: {missing}"
    assert len(specs) >= 38


def test_base_pieces_include_beacon_and_barricade():
    data = json.loads(PIECES.read_text(encoding="utf-8"))
    by_type = {p["type"]: p for p in data["pieces"]}
    assert "beacon" in by_type, "beacon piece missing from base_pieces.json"
    assert "barricade" in by_type, "barricade piece missing from base_pieces.json"
    assert by_type["beacon"]["w"] == 1 and by_type["beacon"]["d"] == 1
    assert by_type["barricade"]["w"] == 2 and by_type["barricade"]["d"] == 0.4
