#!/usr/bin/env python3
"""Validate the concept art pack against models.json and the sheet spec.

Checks every sheet in models.json: exists, not empty, is a real baseline JPEG
(SOI + SOF + EOI markers), 3:2 landscape, at least 1200 px wide, at least
40 KB. Standard library only, so it runs without Pillow or uv.

Usage:
    python3 concept_art/validate.py            # fails on missing sheets (exit 1)
    python3 concept_art/validate.py --allow-missing   # exit 0 if only sheets are missing
    python3 concept_art/validate.py --json

Also checks: models.json ids/files are unique and inside concept_art/<category>/;
contact index and asset manifest are in sync with models.json; QA reports are
valid JSON. For a full decode + colour-count check with Pillow, run
tools/asset_report.py on the JPEGs (see README.md).
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

PACK = Path(__file__).resolve().parent
REPO = PACK.parent

SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_info(data: bytes) -> tuple[int, int, str | None]:
    """Return (width, height, error) parsed from JPEG markers."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        return 0, 0, "missing JPEG start marker"
    if b"\xff\xd9" not in data[-64:]:
        return 0, 0, "missing JPEG end marker"
    i = 2
    n = len(data)
    while i + 4 <= n:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker == 0xFF:
            i += 1
            continue
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in SOF_MARKERS and i + 9 <= n:
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height, None
        if seg_len < 2:
            return 0, 0, "bad segment length"
        i += 2 + seg_len
    return 0, 0, "no SOF frame header"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args()

    errors: list[str] = []
    missing: list[str] = []
    notes: list[str] = []

    try:
        data = json.loads((PACK / "models.json").read_text(encoding="utf-8"))
        models = data["models"]
        spec = data["spec"]
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL cannot read models.json: {exc}")
        return 1

    ids = [m["id"] for m in models]
    files = [m["file"] for m in models]
    if len(ids) != len(set(ids)):
        errors.append("duplicate model ids in models.json")
    if len(files) != len(set(files)):
        errors.append("duplicate file paths in models.json")
    for m in models:
        want = f"concept_art/{m['category']}/{m['id']}.jpg"
        if m["file"] != want:
            errors.append(f"{m['id']}: file path {m['file']} does not match {want}")
        if m["category"] not in data["categories"]:
            errors.append(f"{m['id']}: unknown category {m['category']}")

    checked = 0
    present = set()
    for m in models:
        path = REPO / m["file"]
        if not path.is_file():
            missing.append(m["id"])
            continue
        present.add(m["id"])
        checked += 1
        size = path.stat().st_size
        if size < spec.get("min_bytes", 40000):
            errors.append(f"{m['id']}: file too small ({size} bytes)")
            continue
        blob = path.read_bytes()
        w, h, err = jpeg_info(blob)
        if err:
            errors.append(f"{m['id']}: {err}")
            continue
        if (w, h) != (spec["width"], spec["height"]):
            errors.append(f"{m['id']}: size {w}x{h}, expected {spec['width']}x{spec['height']}")
        if w < 1200:
            errors.append(f"{m['id']}: width {w} below 1200 px")
        if abs(w / h - 1.5) > 0.01:
            errors.append(f"{m['id']}: aspect {w}:{h} is not 3:2")

    # Extra files in category folders that are not in models.json
    for cat in data["categories"]:
        folder = PACK / cat
        if not folder.is_dir():
            continue
        for f in sorted(folder.iterdir()):
            if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                rel = f.relative_to(REPO).as_posix()
                if rel not in files:
                    notes.append(f"extra image not in models.json: {rel}")

    # Contact index sync
    idx_path = PACK / "_contact" / "index.json"
    if idx_path.is_file():
        try:
            index = json.loads(idx_path.read_text(encoding="utf-8"))
            listed = {mid for ids_ in index.values() for mid in ids_}
            for name in index:
                if not (PACK / "_contact" / name).is_file():
                    errors.append(f"contact index lists missing page {name}")
            if listed - present:
                errors.append("contact index lists sheets that are missing: " + ", ".join(sorted(listed - present)))
            stale = present - listed
            if stale:
                notes.append("contact sheets are stale; rerun tools/make_contact_sheets.py for: " + ", ".join(sorted(stale)))
        except json.JSONDecodeError as exc:
            errors.append(f"_contact/index.json is not valid JSON: {exc}")

    # QA reports JSON
    rep_dir = PACK / "_reports"
    if rep_dir.is_dir():
        for rp in sorted(rep_dir.glob("*.json")):
            try:
                json.loads(rp.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"report {rp.name} is not valid JSON: {exc}")

    # Manifest sync
    man_path = PACK / "asset_manifest.json"
    if man_path.is_file():
        try:
            manifest = json.loads(man_path.read_text(encoding="utf-8"))
            assets = {a["id"]: a for a in manifest.get("assets", [])}
            if set(assets) != set(ids):
                errors.append("asset_manifest.json asset ids do not match models.json")
            for mid, a in assets.items():
                if a.get("path") is not None and (a.get("status") == "complete") != (REPO / a["path"]).is_file() and a.get("status") == "complete":
                    errors.append(f"manifest marks {mid} complete but file is missing")
            for mid in present:
                if mid in assets and assets[mid].get("status") != "complete":
                    notes.append(f"manifest not updated for finished sheet {mid}; rerun tools/build_manifest.py")
        except json.JSONDecodeError as exc:
            errors.append(f"asset_manifest.json is not valid JSON: {exc}")

    ok = not errors and (args.allow_missing or not missing)
    result = {
        "ok": ok,
        "total_models": len(models),
        "sheets_present": checked,
        "missing": missing,
        "errors": errors,
        "notes": notes,
    }
    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        for e in errors:
            print("FAIL", e)
        for n in notes:
            print("note", n)
        print(f"sheets: {checked}/{len(models)} present, {len(missing)} missing, {len(errors)} errors")
        if missing:
            print("missing:", ", ".join(missing))
        print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
