"""Gameplay-first buildings: grounding, walls, doors, lockpicks, containers."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_building_gameplay_node_suite():
    node = shutil.which("node")
    assert node, "node is required for the building gameplay tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "building_gameplay_test.mjs")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    assert "PASS building_gameplay" in proc.stdout


def test_game_wires_doors_lockpicks_and_grounding():
    game = (ROOT / "web" / "game.js").read_text()
    assert "createDoorBook" in game
    assert "Locked — Use Lockpick" in game or "doorPromptLabel" in game
    assert "seatCarOnTerrain" in game
    assert "relocateLootIndoors" in game
    assert "promptText" in game
    assert "building-skirt-" in (ROOT / "web" / "building_overrides.js").read_text()
    scav = (ROOT / "web" / "scavenge.js").read_text()
    assert "node.access === 'interior' || node.access === 'roof'" in scav
    assert "canReach(node.place || node, player)" in scav
    assert "addMissingLayoutColliders" in game
    assert "layoutCollidersAdded" in game
    assert "START_1295" in game
    assert "seatAudit" in (ROOT / "web" / "layout_visual_consumer.js").read_text()
    assert "seatAudit" in (ROOT / "web" / "placement_consumer.js").read_text()
    assert "containingBuildingIndex" in (ROOT / "web" / "building_entry.js").read_text()
    assert "n.retired = true" in scav
    assert "keep.has(id)" in (ROOT / "web" / "loot_director.js").read_text()
    assert "groundHeight: (x, y) => groundHeight(x, y)" in game
    assert "typeof groundHeight === 'function'" in (ROOT / "web" / "world_dressing.js").read_text()
    audio = (ROOT / "web" / "game_audio.js").read_text()
    assert "loot_rummage.mp3" in audio
    assert "door_creak.mp3" in audio
    assert "melee_hit.mp3" in audio
