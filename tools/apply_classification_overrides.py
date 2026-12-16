"""Apply building classification to overrides.json -- dry-run by default.

Converts tools/classify_buildings.py output (PR #14: per-building ``class``
+ numeric ``confidence``) into overrides-ready items in the
``data/world/overrides.json`` shape that
``src/rogersville_world/world_data.py:apply_overrides`` consumes:

    {"target": "buildings/<id>", "field": "building_class", "value": <class>,
     "src": ["osm"], "conf": "estimated",
     "classification_confidence": 0.65, "why": "...", "facing_deg": ...}

``field`` is ``building_class``, not ``kind``: classification classes
(house/shop/civic/...) are an inference layered over the source record, and
must not silently rewrite the OSM ``kind`` other passes key off. ``conf``
uses the AGENTS.md vocabulary (``estimated`` -- a classifier guess is never
``seen``/``measured``); the numeric score rides along separately.

Safety rules:

* Dry-run is the default: prints what would be added/skipped and writes
  nothing. ``--write`` is required to touch any file.
* Hand entries win: an existing item with the same target+field is never
  overwritten, replaced, or reordered, whatever its value. All other
  top-level keys (``rule``, ``examples``, ...) pass through untouched.
* Only rows at/above ``--min-confidence`` (default 0.6) with a known class
  become items; low-confidence, ``unknown``, malformed, and duplicate rows
  are counted and reported, never guessed at.
* Output is deterministic: new items sorted by target, JSON sorted keys.

Accepted classification inputs: the classify_buildings document
(``{"buildings": [...], "overrides": {...}}``), a bare list of rows, or a
bare ``{id: {"class": ..., "confidence": ...}}`` overrides dict.

Run from the project root:
    python tools/apply_classification_overrides.py classification.json
    python tools/apply_classification_overrides.py classification.json --write
    python tools/apply_classification_overrides.py classification.json \
        --overrides data/world/overrides.json --out /tmp/merged.json --write
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELD = "building_class"
KNOWN_CLASSES = {"house", "church", "school", "shop", "civic",
                 "industrial", "shed"}


def classification_rows(doc) -> list[dict]:
    """Normalise any accepted classification document to a row list."""
    if isinstance(doc, list):
        return [r for r in doc if isinstance(r, dict)]
    if isinstance(doc, dict):
        rows = doc.get("buildings")
        if isinstance(rows, list) and rows:
            return [r for r in rows if isinstance(r, dict)]
        overrides = doc.get("overrides", doc)
        if isinstance(overrides, dict):
            return [{"id": bid, **(v if isinstance(v, dict) else {"class": v})}
                    for bid, v in sorted(overrides.items())]
    return []


def select_rows(rows: list[dict], min_confidence: float) -> tuple[list[dict], Counter]:
    """Rows that may become overrides; everything else is counted, not used.
    Duplicate ids keep the highest confidence (first wins ties)."""
    skipped: Counter = Counter()
    best: dict[str, dict] = {}
    for r in rows:
        bid, cls, conf = r.get("id"), r.get("class"), r.get("confidence")
        if not bid or not isinstance(bid, str):
            skipped["missing_id"] += 1
            continue
        if cls not in KNOWN_CLASSES:
            skipped["unknown_or_bad_class"] += 1
            continue
        if not isinstance(conf, (int, float)) or isinstance(conf, bool):
            skipped["missing_confidence"] += 1
            continue
        if conf < min_confidence:
            skipped["below_min_confidence"] += 1
            continue
        if bid in best:
            skipped["duplicate_id"] += 1
            if conf <= best[bid]["confidence"]:
                continue
        best[bid] = r
    return [best[k] for k in sorted(best)], skipped


def to_item(row: dict) -> dict:
    item = {
        "target": f"buildings/{row['id']}",
        "field": FIELD,
        "value": row["class"],
        "src": ["osm"],
        "conf": "estimated",
        "classification_confidence": row["confidence"],
        "why": row.get("why") or "tools/classify_buildings.py",
    }
    if row.get("facing_deg") is not None:
        item["facing_deg"] = row["facing_deg"]
    return item


def merge_overrides(overrides_doc: dict, rows: list[dict],
                    min_confidence: float = 0.6) -> tuple[dict, dict]:
    """Return (merged_doc, report). Existing items are preserved verbatim
    and in order; a hand entry for the same target+field blocks the
    classification item for that building."""
    selected, skipped = select_rows(rows, min_confidence)
    merged = copy.deepcopy(overrides_doc)
    items = merged.setdefault("items", [])
    hand_keys = {(i.get("target"), i.get("field")) for i in items
                 if isinstance(i, dict)}
    added, blocked = [], []
    for row in selected:
        item = to_item(row)
        if (item["target"], item["field"]) in hand_keys:
            blocked.append(item["target"])
            continue
        items.append(item)
        hand_keys.add((item["target"], item["field"]))
        added.append(item["target"])
    report = {
        "classification_rows": len(rows),
        "min_confidence": min_confidence,
        "selected": len(selected),
        "added": len(added),
        "blocked_by_hand_entry": len(blocked),
        "skipped": dict(sorted(skipped.items())),
        "items_before": len(items) - len(added),
        "items_after": len(items),
        "added_targets": added,
        "blocked_targets": blocked,
    }
    return merged, report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("classification", type=Path,
                    help="classify_buildings.py output JSON")
    ap.add_argument("--overrides", type=Path,
                    default=ROOT / "data" / "world" / "overrides.json")
    ap.add_argument("--out", type=Path, default=None,
                    help="write merged doc here instead of --overrides (needs --write)")
    ap.add_argument("--min-confidence", type=float, default=0.6)
    ap.add_argument("--write", action="store_true",
                    help="actually write; without it this is a dry run")
    ap.add_argument("--print-json", action="store_true",
                    help="also print the merged overrides document")
    args = ap.parse_args(argv)

    rows = classification_rows(json.loads(args.classification.read_text()))
    overrides_doc = (json.loads(args.overrides.read_text())
                     if args.overrides.exists() else {"schema": 1, "items": []})
    merged, report = merge_overrides(overrides_doc, rows, args.min_confidence)
    report["dry_run"] = not args.write
    print(json.dumps(report, indent=1, sort_keys=True))
    if args.print_json:
        print(json.dumps(merged, indent=1, sort_keys=True))
    if not args.write:
        print("dry run: nothing written (pass --write to apply)", file=sys.stderr)
        return 0
    out = args.out or args.overrides
    out.write_text(json.dumps(merged, indent=1, sort_keys=True) + "\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
