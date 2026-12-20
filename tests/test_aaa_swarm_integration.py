"""Live AAA swarm wiring: juice, firearms, schedules, wanted, mid/late arcs."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_aaa_swarm_integration_node_suite():
    node = shutil.which("node")
    assert node, "node is required"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "aaa_swarm_integration_test.mjs")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    assert "checks passed" in proc.stdout


def test_aaa_swarm_game_wiring_and_boot_gate():
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    hud = (ROOT / "web" / "touch_hud.js").read_text(encoding="utf-8")
    assert "from './game_juice.js'" in game
    assert "from './town_schedules.js'" in game
    assert "from './reputation_wanted.js'" in game
    assert "from './mid_late_arcs.js'" in game
    assert "flags.reputation" in game
    assert "flags.midLate" in game
    assert "tryHunterMelee()" in game
    assert "gun-pistol" not in game
    assert "rsw-cycle" in hud and "rsw-reload" in hud
    assert "createOscillator" not in game
