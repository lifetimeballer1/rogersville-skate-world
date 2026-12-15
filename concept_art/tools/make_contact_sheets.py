#!/usr/bin/env python3
"""Build labelled contact sheets for QA review of the concept art pack.

Wraps tools/build_preview_sheet.py (from the create-game-assets skill).
One page per 9 existing sheets, grouped by category, written to
concept_art/_contact/contact-<category>-<n>.jpg with an index.json.

Run from the repo root:
    PYTHONPATH=/tmp/rsw_pylibs python3 concept_art/tools/make_contact_sheets.py
"""
import json
import os
import subprocess
import sys
from pathlib import Path

PACK = Path(__file__).resolve().parent.parent
REPO = PACK.parent
OUT = PACK / "_contact"
PER_PAGE = 9


def main():
    data = json.loads((PACK / "models.json").read_text(encoding="utf-8"))
    env = dict(os.environ)
    env["PYTHONPATH"] = "/tmp/rsw_pylibs" + (":" + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    index = {}
    for cat in data["categories"]:
        existing = [m for m in data["models"] if m["category"] == cat and (REPO / m["file"]).is_file()]
        for page, start in enumerate(range(0, len(existing), PER_PAGE), 1):
            chunk = existing[start:start + PER_PAGE]
            name = f"contact-{cat}-{page}.jpg"
            out = OUT / name
            cmd = [sys.executable, str(PACK / "tools" / "build_preview_sheet.py"),
                   *[str(REPO / m["file"]) for m in chunk],
                   "--out", str(out), "--columns", "3", "--cell-size", "416", "--padding", "12"]
            subprocess.run(cmd, check=True, env=env)
            index[name] = [m["id"] for m in chunk]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    print("contact pages:", len(index))


if __name__ == "__main__":
    main()
