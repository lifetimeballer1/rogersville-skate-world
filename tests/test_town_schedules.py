"""Living town schedules. Runs the Node checks."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_town_schedules():
    node = shutil.which("node")
    assert node, "node is required for the town schedule tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "town_schedules_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        f"town_schedules_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout
