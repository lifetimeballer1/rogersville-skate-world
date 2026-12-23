"""F15 pacing tests: runs tests/js/f15_pacing_test.mjs with node."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f15_pacing_test.mjs"


def test_f15_pacing():
    node = shutil.which("node")
    assert node, "node is required for the F15 pacing test"
    proc = subprocess.run([node, str(TEST)], cwd=ROOT, capture_output=True, text=True, timeout=300)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "f15 PASS" in proc.stdout, proc.stdout
