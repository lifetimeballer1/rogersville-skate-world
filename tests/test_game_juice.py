"""Skate and combat juice: buffers, coyote, hit-stop, camera clamps."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_game_juice_node_suite():
    node = shutil.which("node")
    assert node, "node is required for the game juice tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "game_juice_test.mjs")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    assert "game_juice_test" in proc.stdout
    assert "checks pass" in proc.stdout


def test_game_juice_hooks_stay_off_story_files():
    game = (ROOT / "web" / "game.js").read_text()
    story = (ROOT / "web" / "story_state.js").read_text()
    social = (ROOT / "web" / "character_social.js").read_text()
    juice = (ROOT / "web" / "game_juice.js").read_text()
    cam = (ROOT / "web" / "chase_camera.js").read_text()
    vfx = (ROOT / "web" / "vfx.js").read_text()
    html = (ROOT / "web" / "game_juice_test.html").read_text()
    assert "from './game_juice.js'" in game
    assert "createGameJuice" in game
    assert "game_juice.js" not in story
    assert "game_juice.js" not in social
    assert "createGameJuice" in juice
    assert "JUICE.jumpBufferMs" in juice or "jumpBufferMs: 120" in juice
    assert "applyChaseJuiceHook" in cam
    assert "asphaltDust" in vfx and "inkSplash" in vfx
    assert "game_juice.js" in html
    assert "createOscillator" not in juice
