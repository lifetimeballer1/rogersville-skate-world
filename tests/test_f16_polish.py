"""F16 polish tests: runs tests/js/f16_polish_test.mjs with node."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f16_polish_test.mjs"


def test_f16_polish():
    node = shutil.which("node")
    assert node, "node is required for the F16 polish test"
    proc = subprocess.run([node, str(TEST)], cwd=ROOT, capture_output=True, text=True, timeout=300)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "f16 PASS" in proc.stdout, proc.stdout
