"""Early-game loop polish: interiors, entry, loot seating, longer days."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_early_game_loop_node_suite():
    node = shutil.which("node")
    assert node, "node is required for the early-game loop tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "early_game_loop_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=120,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    assert "PASS early_game_loop" in proc.stdout
