"""Wanted / reputation fail-forward. Runs the Node checks."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_reputation_wanted():
    node = shutil.which("node")
    assert node, "node is required for the reputation tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "reputation_wanted_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        f"reputation_wanted_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout
