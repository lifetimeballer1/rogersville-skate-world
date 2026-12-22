"""F8 the Tollmen: no anywhere auto-picks, sites off hazards, L1-L6 choices, fail-forward, card fit."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f8_tollmen_test.mjs"


def test_f8_tollmen():
    node = shutil.which("node")
    assert node, "node is required for the F8 Tollmen test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, f"f8_tollmen_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f8 PASS" in proc.stdout, proc.stdout
