"""Controller support: Xbox-first standard Gamepad mapping + menu nav.

Runs the Node checks against web/gamepad.js. Run pytest from repo root.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_gamepad():
    node = shutil.which("node")
    assert node, "node is required for the gamepad tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "gamepad_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        f"gamepad_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout
