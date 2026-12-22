"""B2 claim inference: fresh profile is not claimed at Lee St; old Lee St saves stay claimed."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "base_claim_test.mjs"


def test_base_claim():
    node = shutil.which("node")
    assert node, "node is required for the base claim test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=9)
    assert proc.returncode == 0, f"base_claim_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "base_claim PASS" in proc.stdout, proc.stdout
