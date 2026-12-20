"""Game Bible slices 1+2 story layer (Eli/letter/Postage Due).

Runs the Node checks against web/story_state.js. Run pytest from repo root.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_story_state():
    node = shutil.which("node")
    assert node, "node is required for the story state tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "story_state_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        f"story_state_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout
