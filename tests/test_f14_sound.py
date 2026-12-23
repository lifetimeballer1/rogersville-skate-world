"""F14 sound tests: runs tests/js/f14_sound_test.mjs with node."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f14_sound_test.mjs"


def test_f14_sound():
    node = shutil.which("node")
    assert node, "node is required for the F14 sound test"
    proc = subprocess.run([node, str(TEST)], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "f14 PASS" in proc.stdout, proc.stdout
