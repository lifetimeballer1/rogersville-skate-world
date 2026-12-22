"""F9 Sam arc: Bible mid order + migration, Sam actor per stage, M2-M6, trust in journal only, F2 missions, no auto-picks."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f9_sam_test.mjs"


def test_f9_sam():
    node = shutil.which("node")
    assert node, "node is required for the F9 Sam test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, f"f9_sam_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f9 PASS" in proc.stdout, proc.stdout
