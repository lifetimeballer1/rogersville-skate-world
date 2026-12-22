"""F2 mission framework: shape, plate, fail-forward text, reward grant, ledger, journal."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "missions_test.mjs"


def test_f2_missions():
    node = shutil.which("node")
    assert node, "node is required for the F2 mission test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=9)
    assert proc.returncode == 0, f"missions_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "missions PASS" in proc.stdout, proc.stdout
