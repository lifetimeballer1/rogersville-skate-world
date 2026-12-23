"""F12 one tutorial, one voice: guide folded into the plate, teach-once control highlights, goal-first help card, phone options."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f12_tutorial_test.mjs"


def test_f12_tutorial():
    node = shutil.which("node")
    assert node, "node is required for the F12 tutorial test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, f"f12_tutorial_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f12 PASS" in proc.stdout, proc.stdout
