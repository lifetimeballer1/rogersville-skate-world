"""F3 early arc mission pass: E2–E8 scene helpers, beat data, E5 never skips, one reward per beat."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f3_early_arc_test.mjs"


def test_f3_early_arc():
    node = shutil.which("node")
    assert node, "node is required for the F3 early arc test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=9)
    assert proc.returncode == 0, f"f3_early_arc_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f3 PASS" in proc.stdout, proc.stdout
