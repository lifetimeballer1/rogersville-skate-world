"""Phone-relevant JS suites wired into pytest (and therefore CI).

These five Node tests existed as orphan files: CI's pages.yml loop ran them,
but pytest never did, so a local `pytest` run could miss a phone regression.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

PHONE_JS_TESTS = [
    ("skate_feel_test.mjs", "checks pass"),
    ("load_screen_test.mjs", "passed"),
    ("chunk_stream_test.mjs", "PASS"),
    ("vfx_screen_pass_test.mjs", "PASS"),
    ("mobile_crash_budget_test.mjs", "PASS"),
]


@pytest.mark.parametrize("script,marker", PHONE_JS_TESTS, ids=[s for s, _ in PHONE_JS_TESTS])
def test_phone_js_suite(script, marker):
    node = shutil.which("node")
    assert node, "node is required for the phone JS tests"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / script)],
        cwd=str(ROOT), capture_output=True, text=True, timeout=120,
    )
    assert proc.returncode == 0, (
        f"{script} failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert marker in proc.stdout, proc.stdout


def test_boot_diet_guards():
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    engine = (ROOT / "web" / "game_audio.js").read_text(encoding="utf-8")
    # Boot must not unlock the audio graph (initAudio used to run in the
    # build-SFX init inside initSurvival, fetching music + 36 foley clips
    # before any user gesture).
    assert "if (!buildSfx) {\n    initAudio();" not in game
    assert "if (!buildSfx) {\n    const cueMap" in game
    assert "gameAudio.bindLifecycle()" in game
    assert "if (!gestureSeen && !opts.ctx) return false;" in engine
    assert "if (muted || musicVolume <= 0) return;" in engine
    assert "if (!musicEl) startMusic();" in engine
    # One shared promise per data file: the duplicate fetches of
    # layout_corridor / placement / zone_scatter / base_sites are gone.
    assert "function fetchJsonShared(url)" in game
    for name in ("layout_corridor.json", "placement.json", "zone_scatter.json", "base_sites.json"):
        assert f"fetch('data/game/{name}')" not in game, name
        assert f'fetch("data/game/{name}")' not in game, name
        assert f"fetchJsonShared('data/game/{name}')" in game, name
    assert "sitesData: baseSitesList.length ? { sites: baseSitesList } : undefined" in game
