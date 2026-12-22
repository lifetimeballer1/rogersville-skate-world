"""Wave A phone proof harness: JS logic test + build stamp script + guards."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_phone_harness_node_suite():
    node = shutil.which("node")
    assert node, "node is required"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / "phone_harness_test.mjs")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    assert "checks passed" in proc.stdout


def _load_stamp_module():
    spec = importlib.util.spec_from_file_location(
        "write_build_stamp", ROOT / "scripts" / "write_build_stamp.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_write_build_stamp_meta_and_json(tmp_path):
    page = tmp_path / "index.html"
    page.write_text(
        '<!doctype html><html><head><meta name="rsw-build" content=""></head><body></body></html>',
        encoding="utf-8",
    )
    env = dict(os.environ)
    env["GITHUB_SHA"] = "802f59b7deadbeef000000000000000000000000"
    env["GITHUB_REF_NAME"] = "feat/rogersville-skate-world"
    env["GITHUB_RUN_ID"] = "4242"
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "write_build_stamp.py"), str(tmp_path)],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    html = page.read_text(encoding="utf-8")
    m = re.search(r'<meta name="rsw-build" content="([^"]+)">', html)
    assert m, html
    assert re.fullmatch(r"802f59b@\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", m.group(1)), m.group(1)
    assert html.count('name="rsw-build"') == 1
    doc = json.loads((tmp_path / "build.json").read_text(encoding="utf-8"))
    assert doc["sha"] == "802f59b"
    assert doc["full_sha"] == env["GITHUB_SHA"]
    assert doc["ref"] == "feat/rogersville-skate-world"
    assert doc["run"] == "4242"
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", doc["built_at"])


def test_write_build_stamp_restamps_and_inserts(tmp_path):
    mod = _load_stamp_module()
    page = tmp_path / "index.html"
    page.write_text("<html><head></head></html>", encoding="utf-8")
    mod.stamp_build(tmp_path, sha="aaaaaaa", built_at="2026-12-22T13:00:00Z")
    html = page.read_text(encoding="utf-8")
    assert '<meta name="rsw-build" content="aaaaaaa@2026-12-22T13:00:00Z">' in html
    mod.stamp_build(tmp_path, sha="bbbbbbb", built_at="2026-12-22T14:00:00Z")
    html = page.read_text(encoding="utf-8")
    assert '<meta name="rsw-build" content="bbbbbbb@2026-12-22T14:00:00Z">' in html
    assert 'aaaaaaa@' not in html
    assert html.count('name="rsw-build"') == 1
    doc = json.loads((tmp_path / "build.json").read_text(encoding="utf-8"))
    assert doc["sha"] == "bbbbbbb" and doc["built_at"] == "2026-12-22T14:00:00Z"


def test_write_build_stamp_missing_page_still_writes_json(tmp_path):
    mod = _load_stamp_module()
    doc = mod.stamp_build(tmp_path / "empty", sha="local", built_at="2026-12-22T13:00:00Z")
    assert doc["sha"] == "local"
    assert (tmp_path / "empty" / "build.json").exists()


def test_wave_a_source_guards():
    game = (ROOT / "web" / "game.js").read_text(encoding="utf-8")
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    pages = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    harness = (ROOT / "web" / "phone_harness.js").read_text(encoding="utf-8")
    assert '<meta name="rsw-build" content="">' in html
    assert "python scripts/write_build_stamp.py _site" in pages
    assert "build: buildStamp()" in game
    assert "build: 'unknown'" not in game
    assert "fps_window" in game and "frame_ms" in game and "locked30: govLocked30" in game
    assert "diagErrors" in game and "window.__rsw.diagErrors" in game
    assert "rsw:phone-ready" in game and "resolveTWorld" in game
    assert "const PERF_STRIP" in game and "id = 'rsw-perf'" in game
    assert "const QA_MODE" in game and "qaNightRaid" in game and "qaDowntown" in game
    assert "parseBuildStamp" in harness and "summarizeFrameTimes" in harness
    assert "resolveTWorld" in harness and "qaTimeProgress" in harness
    assert "rescaleCycleForDay" in harness
    assert "recordPerfFrame(rawDt * 1000)" in game
    assert "recordPerfFrame(m * 1000)" not in game
    assert "rescaleCycleForDay(oldCycle, oldLen, nextLen)" in game
    diag_fn = game[game.index("function buildDiagnosticsMenu"):game.index("buildPlaytestMenu")]
    assert "free-skate-only" not in diag_fn
    assert "afterend" in diag_fn


def test_b0_runbook_is_short_owner_runbook():
    runbook = (ROOT / "docs" / "coverage" / "SWARM3_20261214_b0phone.md").read_text(encoding="utf-8")
    assert len(runbook) < 12000, f"runbook too long: {len(runbook)}"
    low = runbook.lower()
    for word in ["warm", "cold-private", "10-minute", "copy diagnostics",
                 "screen recording", "look, feel, play", "battery", "heat",
                 "?qa=1", "?perf=1", "build.sha", "low power mode", "rolling window"]:
        assert word in low, f"runbook missing {word!r}"
    assert "covers the whole soak" not in low
