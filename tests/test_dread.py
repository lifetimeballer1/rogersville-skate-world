"""VFX slice 5: dead infrastructure + dread (web/dread.js, lamp emissive).

Runs the Node checks against the real web modules. Run pytest from repo root.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dread_and_dead_lamps():
    node = shutil.which("node")
    assert node, "node is required for the dread tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "dread_test.mjs")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=180,
    )
    assert proc.returncode == 0, (
        f"dread_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout


def test_dread_slice_scope():
    # Slice 5 owns dread.js + lamp emissive only: no new lights, and the
    # dressing must not grow gameplay/collision behaviour.
    dread = (ROOT / "web" / "dread.js").read_text(encoding="utf-8")
    assert "Math.random(" not in dread
    assert "PointLight" not in dread and "SpotLight" not in dread
    dressing = (ROOT / "web" / "visual_dressing.js").read_text(encoding="utf-8")
    # PR #275 removed the duplicate lamps from visual_dressing (lamps live in
    # visual_lighting now); dread is wired in game.js and dressing keeps a
    # setDread hook. Guard that wiring instead of the old lamp import.
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    assert "from './dread.js'" in game
    assert "createDreadController" in game
    assert "function setDread" in dressing
    assert "PointLight" not in dressing and "SpotLight" not in dressing
