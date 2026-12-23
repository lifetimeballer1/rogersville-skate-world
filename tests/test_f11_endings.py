"""F11 endings, epilogue and after: ending resolver, epilogue lines, post-game flag, credits, failure endings, card fit."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f11_endings_test.mjs"


def test_f11_endings():
    node = shutil.which("node")
    assert node, "node is required for the F11 endings test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, f"f11_endings_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f11 PASS" in proc.stdout, proc.stdout
