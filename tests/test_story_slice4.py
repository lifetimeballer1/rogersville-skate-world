"""Game Bible Slice 4 — Sam and the Shepherds (M1–M6).

Runs the Node checks against web/mid_late_arcs.js, web/game.js,
web/story_actors.js and the combined-failure walker. Run pytest from repo root.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(script: str) -> subprocess.CompletedProcess:
    node = shutil.which("node")
    assert node, "node is required for the story slice 4 tests"
    return subprocess.run(
        [node, str(ROOT / "tests" / "js" / script)],
        cwd=str(ROOT), capture_output=True, text=True, timeout=60,
    )


def test_story_slice4():
    proc = _run("story_slice4_test.mjs")
    assert proc.returncode == 0, (
        f"story_slice4_test.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "checks passed" in proc.stdout


def test_story_slice4_walker():
    proc = _run("story_slice4_walker.mjs")
    assert proc.returncode == 0, (
        f"story_slice4_walker.mjs failed (exit {proc.returncode})\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    assert "combined-failure cases passed" in proc.stdout


def test_story_slice4_evidence_files():
    ev = ROOT / "docs" / "evidence" / "story_slice4"
    names = [
        "harness.html",
        "sam_ridge_390x844.png",
        "sam_door_hide_390x844.png",
        "shepherd_search_gate_390x844.png",
        "sam_settled_390x844.png",
    ]
    for name in names:
        path = ev / name
        assert path.exists(), f"missing evidence file: {name}"
        assert path.stat().st_size > 0, f"empty evidence file: {name}"
    for name in names[1:]:
        png = (ev / name).read_bytes()
        assert png[:8] == b"\x89PNG\r\n\x1a\n", f"{name} is not a PNG"
        width = int.from_bytes(png[16:20], "big")
        height = int.from_bytes(png[20:24], "big")
        assert (width, height) == (390, 844), f"{name} is {width}x{height}, expected 390x844"
