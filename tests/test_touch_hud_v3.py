"""Wave D touch HUD v3: layout boxes, targets, labels, contextual orbs, haul."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "tests" / "js" / "touch_hud_v3_test.mjs"


def test_touch_hud_v3_node_suite():
    node = shutil.which("node")
    assert node, "node is required for the touch HUD v3 suite"
    proc = subprocess.run(
        [node, str(SUITE)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    assert "touch_hud_v3_test:" in proc.stdout
