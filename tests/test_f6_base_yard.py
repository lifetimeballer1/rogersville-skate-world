"""F6 base building and holding the yard: phone ground fix, roles, yard line, repair, toll label."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f6_base_yard_test.mjs"


def test_f6_base_yard():
    node = shutil.which("node")
    assert node, "node is required for the F6 base/yard test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, f"f6_base_yard_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f6 PASS" in proc.stdout, proc.stdout
