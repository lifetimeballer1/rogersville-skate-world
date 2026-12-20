"""Interior house movement and camera after the 1205 / loot-house regressions."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_house_interior_move_camera_node_suite():
    node = shutil.which("node")
    assert node, "node is required for the house interior movement/camera tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "house_interior_move_camera_test.mjs")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    assert "PASS house_interior_move_camera" in proc.stdout


def test_game_keeps_interior_camera_on_the_player():
    game = (ROOT / "web" / "game.js").read_text()
    assert "houseColliderPolys" in game
    assert "houseCameraZone" in game
    assert "interiorCam" in game
    assert "houseInteriorCamera" in game
    assert "createChaseCameraSolver" in game
    house = (ROOT / "web" / "house_interior.js").read_text()
    assert "houseDoorwayCamRect" in house
    assert "lookX: player.x" in house
    entry = (ROOT / "web" / "building_entry.js").read_text()
    assert "polyArea(pts) < 8" in entry
    assert "cameraRoom" in entry
