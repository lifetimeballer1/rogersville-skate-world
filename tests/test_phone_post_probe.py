"""Wave B phone post boot probe: pure JS logic test + updated VFX source guards."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run_node(script: str) -> str:
    node = shutil.which("node")
    assert node, "node is required"
    proc = subprocess.run(
        [node, str(ROOT / "tests" / "js" / script)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    return proc.stdout


def test_phone_post_probe_node_suite():
    out = _run_node("phone_post_probe_test.mjs")
    assert "phone_post_probe_test PASS" in out


def test_vfx_screen_pass_node_suite():
    out = _run_node("vfx_screen_pass_test.mjs")
    assert "vfx_screen_pass_test PASS" in out
