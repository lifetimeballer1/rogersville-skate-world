"""Phone-first game audio: mix, prefs, unlock graph, and wiring.

Runs the Node checks against web/game_audio.js. Run pytest from repo root.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_game_audio():
    node = shutil.which("node")
    assert node, "node is required for the game audio tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "game_audio_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        f"game_audio_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout
