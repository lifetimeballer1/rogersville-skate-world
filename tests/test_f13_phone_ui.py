"""F13 phone UI tests: runs tests/js/f13_phone_ui_test.mjs with node."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f13_phone_ui_test.mjs"


def test_f13_phone_ui():
    node = shutil.which("node")
    assert node, "node is required for the F13 phone UI test"
    proc = subprocess.run([node, str(TEST)], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "f13 PASS" in proc.stdout, proc.stdout
