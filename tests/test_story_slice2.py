"""Game Bible Slice 2 — Outskirts and the trap (E3, E4, E5).

Runs the Node checks against web/story_state.js, web/survival_hud.js,
web/survival_save.js and the fail-forward walker. Run pytest from repo root.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(script: str) -> subprocess.CompletedProcess:
    node = shutil.which("node")
    assert node, "node is required for the story slice 2 tests"
    return subprocess.run(
        [node, str(ROOT / "tests" / "js" / script)],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )


def test_story_slice2():
    proc = _run("story_slice2_test.mjs")
    assert proc.returncode == 0, (
        f"story_slice2_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout


def test_story_slice2_walker():
    proc = _run("story_slice2_walker.mjs")
    assert proc.returncode == 0, (
        f"story_slice2_walker.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "6/6 combined-failure cases passed" in proc.stdout
