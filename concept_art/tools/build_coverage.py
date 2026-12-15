#!/usr/bin/env python3
"""Generate concept_art/COVERAGE.md: game source -> concept sheet mapping.

Run from the repo root:
    python3 concept_art/tools/build_coverage.py
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

PACK = Path(__file__).resolve().parent.parent
REPO = PACK.parent


def main() -> int:
    data = json.loads((PACK / "models.json").read_text(encoding="utf-8"))
    models = data["models"]
    present = {m["id"] for m in models if (REPO / m["file"]).is_file()}

    lines = [
        "# Coverage: game source to concept sheet",
        "",
        "Generated from `models.json` by `tools/build_coverage.py`. Every model in",
        f"the survival-mode roster has one sheet. Sheets complete: **{len(present)} of {len(models)}**.",
        "",
    ]
    for cat, label in data["categories"].items():
        group = [m for m in models if m["category"] == cat]
        done = sum(1 for m in group if m["id"] in present)
        lines += [f"## {label} ({done}/{len(group)} sheets)", "",
                  "| Model | Sheet | Game source | State |", "|---|---|---|---|"]
        for m in group:
            state = "complete" if m["id"] in present else "planned"
            lines.append(f"| `{m['id']}` — {m['name']} | `{m['file']}` | {m['source']} | {state} |")
        lines.append("")

    # Reverse index: source file -> models
    src_map: dict[str, list[str]] = defaultdict(list)
    for m in models:
        parts = [p.strip() for p in re.split(r";|,", m["source"]) if p.strip()]
        for p in parts:
            token = p.split()[0] if p.split() else p
            src_map[token].append(m["id"])
    lines += ["## Source file reverse index", "",
              "First path token of each `source` entry, and the models that cite it.", "",
              "| Source | Models |", "|---|---|"]
    for src in sorted(src_map):
        ids = src_map[src]
        lines.append(f"| `{src}` | {len(ids)}: " + ", ".join(f"`{i}`" for i in ids) + " |")
    lines.append("")

    out = PACK / "COVERAGE.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out.relative_to(REPO)}: {len(models)} models, {len(present)} complete, {len(src_map)} sources")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
