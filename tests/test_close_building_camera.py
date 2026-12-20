"""Close-to-building chase camera regressions."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_close_building_camera_node_suite():
    node = shutil.which("node")
    assert node, "node is required for the close-building camera tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "close_building_camera_test.mjs")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    assert "PASS close_building_camera" in proc.stdout


def test_game_uses_collision_aware_camera_boom():
    game = (ROOT / "web" / "game.js").read_text()
    assert "createChaseCameraSolver" in game
    assert "cameraCollisionBoxes" in game
    boom = (ROOT / "web" / "chase_camera.js").read_text()
    assert "resolveBoom" in boom
    assert "CAM_MIN_DIST_M" in boom
    assert "CAM_CLEAR_M" in boom
    assert "cameraHasLos" in boom
    assert "footprintPoly" in boom
    assert "cameraCrossesShell" in boom
    assert "playerInsideAny" in boom
    assert "cameraOnly" in game
    assert "nearX > 22" in game
    assert "playerInsideAny" in game
    house = (ROOT / "web" / "house_interior.js").read_text()
    assert "houseDoorApproach" in house
    assert "rescueCameraLineOfSight" in game
    assert "layoutCorridor" in game
    assert "sharedCameraClear" in game
    assert "keepCameraInsideSharedShell" in game
    assert "cameraClipped" in game
    assert "cameraForwardBlocked" in game
    assert "maxStep" in game
    assert "eaveH" in game
    assert "playerUnder" in game
