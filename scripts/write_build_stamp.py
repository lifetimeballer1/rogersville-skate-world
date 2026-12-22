"""Stamp a staged web build with the commit SHA and UTC deploy time.

Used by .github/workflows/pages.yml after staging _site. Writes the stamp into
index.html's <meta name="rsw-build" content="<sha>@<time>"> tag (what the game
reads for diagnostics) and into build.json for humans/CI. Local runs can call
it on a staged folder too; with no GITHUB_SHA it falls back to the checkout's
short HEAD sha, then to "local".
"""
from __future__ import annotations

import datetime
import json
import os
import pathlib
import re
import subprocess
import sys


def short_sha(root: pathlib.Path) -> str:
    env = (os.environ.get("GITHUB_SHA") or "").strip()
    if env:
        return env[:7]
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short=7", "HEAD"],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=10,
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()[:7]
    except Exception:
        pass
    return "local"


def stamp_build(
    site_dir: pathlib.Path,
    sha: str | None = None,
    built_at: str | None = None,
    root: pathlib.Path | None = None,
) -> dict:
    site_dir = pathlib.Path(site_dir)
    site_dir.mkdir(parents=True, exist_ok=True)
    root = pathlib.Path(root) if root else pathlib.Path(__file__).resolve().parents[1]
    sha = (sha or short_sha(root))[:7]
    built_at = built_at or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    stamp = f"{sha}@{built_at}"
    page = site_dir / "index.html"
    if page.exists():
        html = page.read_text(encoding="utf-8")
        marker = '<meta name="rsw-build" content="">'
        tag = f'<meta name="rsw-build" content="{stamp}">'
        if marker in html:
            html = html.replace(marker, tag, 1)
        elif 'name="rsw-build"' in html:
            html = re.sub(
                r'<meta name="rsw-build" content="[^"]*">', tag, html, count=1
            )
        else:
            html = html.replace("</head>", f"  {tag}\n</head>", 1)
        page.write_text(html, encoding="utf-8")
    doc = {
        "sha": sha,
        "full_sha": (os.environ.get("GITHUB_SHA") or "").strip(),
        "built_at": built_at,
        "ref": (os.environ.get("GITHUB_REF_NAME") or "").strip(),
        "run": (os.environ.get("GITHUB_RUN_ID") or "").strip(),
    }
    (site_dir / "build.json").write_text(
        json.dumps(doc, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    return doc


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: write_build_stamp.py <site_dir>", file=sys.stderr)
        return 2
    site_dir = pathlib.Path(argv[1])
    site_dir.mkdir(parents=True, exist_ok=True)
    doc = stamp_build(site_dir)
    print(f"build stamp: {doc['sha']}@{doc['built_at']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
