"""F7 nights, raids and the ten days: night kinds, dusk line, 3-line dawn report, homestead day 10, day lengths, barrier stops."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f7_nights_test.mjs"


def test_f7_nights():
    node = shutil.which("node")
    assert node, "node is required for the F7 nights test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, f"f7_nights_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f7 PASS" in proc.stdout, proc.stdout
