"""F5 loot, haul and economy: place tell, haul at risk, chit prices, reserve reload, no gun in loot."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "f5_loot_economy_test.mjs"


def test_f5_loot_economy():
    node = shutil.which("node")
    assert node, "node is required for the F5 loot/economy test"
    proc = subprocess.run([node, str(TEST)], cwd=str(ROOT), capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, f"f5_loot_economy_test.mjs failed (exit {proc.returncode})\n{proc.stdout}\n{proc.stderr}"
    assert "f5 PASS" in proc.stdout, proc.stdout
