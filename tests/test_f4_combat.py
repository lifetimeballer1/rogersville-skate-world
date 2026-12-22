"""F4a combat feel and enemies: feel numbers, wind-up, dodge, enemy kinds, aim lock, reload on touch."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f4_combat_test.mjs"


def test_f4_combat():
    node = shutil.which("node")
    assert node, "node is required for the F4 combat test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=9)
    assert proc.returncode == 0, f"f4_combat_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f4 PASS" in proc.stdout, proc.stdout
