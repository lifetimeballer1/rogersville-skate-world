"""F10 choices, consequences and side missions: choice ledger, six consequence hooks, side missions, combined-failure walker."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f10_choices_test.mjs"


def test_f10_choices():
    node = shutil.which("node")
    assert node, "node is required for the F10 choices test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, f"f10_choices_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f10 PASS" in proc.stdout, proc.stdout
