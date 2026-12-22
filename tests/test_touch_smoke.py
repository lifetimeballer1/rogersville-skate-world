"""Headless touch smoke: boots the real game at 390x844 with touch emulation.

Skips when no Chromium/Edge browser is installed (or RSW_SKIP_TOUCH_SMOKE=1).
Set RSW_BROWSER / CHROME_PATH to point at a specific browser binary.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "tests" / "js" / "touch_smoke.mjs"


def _find_browser() -> str | None:
    env = os.environ.get("RSW_BROWSER") or os.environ.get("CHROME_PATH")
    candidates = [
        env,
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/microsoft-edge",
        "/snap/bin/chromium",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for path in candidates:
        if path and Path(path).exists():
            return path
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    return None


def test_touch_smoke_headless():
    if os.environ.get("RSW_SKIP_TOUCH_SMOKE") == "1":
        pytest.skip("RSW_SKIP_TOUCH_SMOKE=1")
    node = shutil.which("node")
    if not node:
        pytest.skip("node is required for the touch smoke")
    browser = _find_browser()
    if not browser:
        pytest.skip("no Chromium/Edge browser found for the touch smoke")
    with tempfile.TemporaryDirectory(prefix="rsw-touch-smoke-") as tmp:
        out = Path(os.environ.get("RSW_TOUCH_SMOKE_JSON") or (Path(tmp) / "smoke.json"))
        env = dict(os.environ)
        env["RSW_BROWSER"] = browser
        proc = subprocess.run(
            [node, str(SUITE), "--json", str(out)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=780,
            env=env,
        )
        assert out.exists(), f"smoke wrote no report\n{proc.stdout}\n{proc.stderr}"
        report = json.loads(out.read_text(encoding="utf-8"))
        failed = [c for c in report.get("checks", []) if not c.get("pass")]
        assert proc.returncode == 0 and report.get("ok"), (
            f"touch smoke failed: {report.get('errors')}\n"
            f"failed checks: {json.dumps(failed, indent=1)}\n"
            f"http errors: {report.get('httpErrors')[:5]}\n"
            f"page errors: {report.get('pageErrors')[:5]}\n"
            f"console errors: {report.get('consoleErrors')[:5]}\n"
            f"stdout: {proc.stdout}\nstderr: {proc.stderr}"
        )
        assert report.get("checks"), "smoke ran no checks"
