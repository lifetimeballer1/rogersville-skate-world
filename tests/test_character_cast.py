"""Game Bible character cast budgets and wiring."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_character_cast_budgets_and_wiring():
    node = shutil.which("node")
    assert node, "node is required for the character cast tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "character_cast_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        f"character_cast_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "character_cast PASS" in proc.stdout
