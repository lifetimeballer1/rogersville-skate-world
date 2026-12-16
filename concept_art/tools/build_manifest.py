#!/usr/bin/env python3
"""Build concept_art/asset_manifest.json from models.json, files and QA reports.

Follows the asset manifest used by the create-game-assets skill: one record per
asset with path, status, technical facts, visual locks, source/provenance and
verification. Standard library only.

Run from the repo root:
    python3 concept_art/tools/build_manifest.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PACK = TOOLS.parent
REPO = PACK.parent
sys.path.insert(0, str(PACK))
from validate import jpeg_info  # noqa: E402

ROLE = {
    "characters": "playable rider or threat character sheet for 3D character modelling",
    "vehicles": "vehicle sheet for 3D vehicle modelling",
    "items": "item or prop sheet for 3D prop modelling (base piece, loot, resource or entrance prop)",
    "buildings": "building or structure sheet for 3D environment modelling",
}

VISUAL_LOCKS_COMMON = [
    "palette (teal #1F6F73, rust #B7410E, cream #D6C3A3, ochre #C9AA56, weathered wood #6A5040, moss #5A7830, denim #3B4A5A, brick #984436)",
    "silhouette and proportions",
    "same asymmetric details on the same side in every view",
    "plain warm light-grey studio backdrop, soft light from upper left",
    "no readable text, logos, real brands, watermarks or borders",
]


def load_qa() -> dict[str, dict]:
    qa: dict[str, dict] = {}
    rep_dir = PACK / "_reports"
    if not rep_dir.is_dir():
        return qa
    for rp in sorted(rep_dir.glob("*.json")):
        try:
            entries = json.loads(rp.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        if not isinstance(entries, list):
            continue
        for e in entries:
            if isinstance(e, dict) and e.get("id"):
                qa[e["id"]] = {
                    "qa_status": e.get("status", ""),
                    "qa_note": e.get("note", ""),
                    "views_seen": e.get("views_seen", ""),
                    "qa_report": f"concept_art/_reports/{rp.name}",
                    "qa_action": e.get("action", ""),
                    "qa_attempts": e.get("attempts"),
                }
    return qa


def main() -> int:
    data = json.loads((PACK / "models.json").read_text(encoding="utf-8"))
    spec = data["spec"]
    qa = load_qa()
    assets = []
    counts = {"complete": 0, "planned": 0}
    qa_counts: dict[str, int] = {}

    for m in data["models"]:
        path = REPO / m["file"]
        exists = path.is_file()
        tech = {
            "dimensions": f"{spec['width']}x{spec['height']}",
            "aspect": spec["aspect_ratio"],
            "format": spec["format"],
            "color_space": "sRGB RGB JPEG, no alpha channel (opaque sheet)",
            "alpha": False,
            "min_bytes": spec.get("min_bytes", 40000),
            "views": m["views"],
            "view_layout": "left-to-right horizontal row, or a tidy 2-row grid when 5-6 distinct views are shown",
            "background": spec["background"],
        }
        ok_file = False
        if exists:
            blob = path.read_bytes()
            w, h, err = jpeg_info(blob)
            ok_file = err is None and (w, h) == (spec["width"], spec["height"]) and len(blob) >= spec.get("min_bytes", 40000)
            tech.update({
                "bytes": len(blob),
                "sha256": hashlib.sha256(blob).hexdigest(),
                "width": w,
                "height": h,
                "jpeg_markers_ok": err is None,
                "file_modified_utc": dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            })
        status = "complete" if (exists and ok_file) else "planned"
        counts[status] = counts.get(status, 0) + 1
        q = qa.get(m["id"], {})
        if q.get("qa_status"):
            qa_counts[q["qa_status"]] = qa_counts.get(q["qa_status"], 0) + 1
        assets.append({
            "id": m["id"],
            "name": m["name"],
            "category": m["category"],
            "role": ROLE.get(m["category"], "concept sheet for 3D modelling"),
            "path": m["file"] if exists else None,
            "planned_path": m["file"],
            "status": status,
            "game_status": m.get("status", ""),
            "size": m.get("size", ""),
            "brief": m.get("brief", ""),
            "technical": tech,
            "visual_locks": VISUAL_LOCKS_COMMON + ["design matches the brief: " + m.get("size", "")],
            "source": {
                "kind": "ai-generated",
                "tool": "Freebuff generate_image (AI image model); saved and re-encoded with concept_art/save_sheet.py",
                "creator": "Rogersville Skate World project (AI-generated original)",
                "created_at": "2026-12-15",
                "license": "Original AI-generated project asset, made for this repository (see concept_art/PROVENANCE.md)",
                "attribution": "Rogersville Skate World project",
                "prompt_or_source_record": f"concept_art/PROMPT_PACK.md#{m['id']}",
                "game_source": m.get("source", ""),
                "research_reference": "concept_art/REFERENCE_NOTES.md",
            },
            "verification": {
                "technical_checks_passed": bool(exists and ok_file),
                "native_scale_reviewed": bool(q.get("qa_status")),
                "in_engine_reviewed": False,
                "approved_by": "",
                "qa_status": q.get("qa_status", "unreviewed"),
                "qa_action": q.get("qa_action", ""),
                "qa_note": q.get("qa_note", ""),
                "views_seen": q.get("views_seen", ""),
                "qa_report": q.get("qa_report", ""),
            },
        })

    manifest = {
        "schema_version": 1,
        "project": "Rogersville: After the Quiet (Rogersville Skate World survival mode)",
        "art_direction_brief": "concept_art/STYLE_GUIDE.md",
        "provenance_record": "concept_art/PROVENANCE.md",
        "prompt_pack": "concept_art/PROMPT_PACK.md",
        "prompt_generator": "concept_art/build_prompt_pack.py",
        "qa_reports": "concept_art/_reports/",
        "contact_sheets": "concept_art/_contact/",
        "validator": "concept_art/validate.py",
        "notes": "Concept sheets are references for modelling, not production-ready meshes. Geometry, UVs, collision and LODs are checked in the DCC and engine step (see concept_art/README.md).",
        "summary": {
            "total": len(assets),
            "by_status": counts,
            "qa": qa_counts,
        },
        "assets": assets,
    }
    out = PACK / "asset_manifest.json"
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(REPO)}: {len(assets)} assets, {counts}, qa={qa_counts}")

    # Flat sheet index: one record per model, with current file facts when present.
    sheets = []
    for a in assets:
        tech = a["technical"]
        sheets.append({
            "id": a["id"],
            "name": a["name"],
            "category": a["category"],
            "file": a["planned_path"],
            "status": a["status"],
            "bytes": tech.get("bytes"),
            "sha256": tech.get("sha256"),
        })
    index = {
        "schema_version": 1,
        "source": "concept_art/models.json + concept_art/asset_manifest.json",
        "summary": {"total": len(sheets), "complete": counts["complete"], "planned": counts["planned"]},
        "sheets": sheets,
    }
    idx_out = PACK / "index.json"
    idx_out.write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {idx_out.relative_to(REPO)}: {len(sheets)} sheets, {counts['complete']} complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
