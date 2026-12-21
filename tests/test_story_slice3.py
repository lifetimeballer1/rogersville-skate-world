"""Game Bible Slice 3 — Town, Hallows, power and 1205 (E6, E7, E8).

Runs the Node checks against web/story_state.js, web/survival_hud.js,
web/survival_save.js, web/mid_late_arcs.js, the combined-failure walker and
the 390x844 evidence harness. Run pytest from repo root.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(script: str) -> subprocess.CompletedProcess:
    node = shutil.which("node")
    assert node, "node is required for the story slice 3 tests"
    return subprocess.run(
        [node, str(ROOT / "tests" / "js" / script)],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )


def test_story_slice3():
    proc = _run("story_slice3_test.mjs")
    assert proc.returncode == 0, (
        f"story_slice3_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout


def test_story_slice3_walker():
    proc = _run("story_slice3_walker.mjs")
    assert proc.returncode == 0, (
        f"story_slice3_walker.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "combined-failure cases passed" in proc.stdout


def test_story_slice3_evidence_files():
    ev = ROOT / "docs" / "evidence" / "story_slice3"
    names = [
        "harness.html",
        "hallow_sighting_390x844.png",
        "council_talk_390x844.png",
        "generator_power_390x844.png",
        "home_1205_390x844.png",
    ]
    for name in names:
        path = ev / name
        assert path.exists(), f"missing evidence file: {name}"
        assert path.stat().st_size > 0, f"empty evidence file: {name}"
    png = (ev / "hallow_sighting_390x844.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n", "evidence shot is not a PNG"
    width = int.from_bytes(png[16:20], "big")
    height = int.from_bytes(png[20:24], "big")
    assert (width, height) == (390, 844), f"evidence shot is {width}x{height}, expected 390x844"
