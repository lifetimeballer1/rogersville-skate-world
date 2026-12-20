"""Playable vertical slice: animation, story loop, raider/Hallow combat."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_vertical_slice():
    node = shutil.which("node")
    assert node, "node is required for the vertical slice tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "vertical_slice_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        f"vertical_slice_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout
