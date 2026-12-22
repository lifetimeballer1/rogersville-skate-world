"""F0 truth baseline: the fun smoke suite in tests/js/fun_smoke_test.mjs.

Two tests, both under 10 s:
  1. the checks pass on fixed fixtures (--selftest), so no check is a
     permanent red;
  2. the live run fails exactly the recorded known regressions
     (tests/js/fun_smoke_known_failures.json). A new failure, an ERROR, or a
     stale baseline entry fails pytest.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "tests" / "js" / "fun_smoke_test.mjs"
BASELINE = ROOT / "tests" / "js" / "fun_smoke_known_failures.json"


def _run(*args: str):
    node = shutil.which("node")
    assert node, "node is required for the fun smoke suite"
    proc = subprocess.run(
        [node, str(SUITE), *args],
        cwd=str(ROOT), capture_output=True, text=True, timeout=9,
    )
    return proc


def _failed_ids(stdout: str):
    ids = []
    for line in stdout.splitlines():
        m = re.match(r"^\[(FAIL |ERROR)\] (\S+)", line)
        if m:
            ids.append(m.group(2))
    return ids


def test_fun_smoke_passes_on_fixed_fixtures():
    proc = _run("--selftest")
    assert proc.returncode == 0, f"selftest failed\n{proc.stdout}\n{proc.stderr}"
    assert "selftest OK" in proc.stdout
    assert "[ERROR]" not in proc.stdout, proc.stdout


def test_fun_smoke_matches_known_regressions():
    proc = _run()
    out = proc.stdout
    assert "checks:" in out, f"suite did not run\n{out}\n{proc.stderr}"
    assert "[ERROR]" not in out, f"a check cannot see the build:\n{out}"
    baseline = set(json.loads(BASELINE.read_text())["known_failing"])
    failed = set(_failed_ids(out))
    new = sorted(failed - baseline)
    stale = sorted(baseline - failed)
    assert not new, f"new regressions not in the baseline: {new}\n{out}"
    assert not stale, (
        f"fixed now, remove from {BASELINE.name} and flip the finding: {stale}\n{out}"
    )
    assert bool(failed) == (proc.returncode != 0), out
