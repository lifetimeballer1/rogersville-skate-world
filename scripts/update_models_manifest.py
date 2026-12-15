#!/usr/bin/env python3
"""Scan a models/ folder and write its manifest.json.

A model is one folder named after its canonical concept-art id, holding a GLB
of the same name:

    models/rider-a-slate/rider-a-slate.glb

Optional material-only tier variants sit beside it as <id>-t<N>.glb (for example
models/base-floor/base-floor-t2.glb) and are listed under the model's "variants".

Usage:
    python3 scripts/update_models_manifest.py [MODELS_DIR]

Default MODELS_DIR is the repo's models/ folder. The Pages workflow runs this
on _site/models so every pushed folder is listed without a hand edit.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def scan(models_dir: Path) -> list[dict]:
    found = []
    if not models_dir.is_dir():
        return found
    for folder in sorted(models_dir.iterdir(), key=lambda p: p.name):
        if not folder.is_dir() or not SAFE_ID.match(folder.name):
            continue
        glb = folder / f"{folder.name}.glb"
        if not glb.is_file():
            continue
        entry = {
            "id": folder.name,
            "file": f"{folder.name}/{glb.name}",
            "bytes": glb.stat().st_size,
        }
        variants = []
        for var in folder.glob(f"{folder.name}-t*.glb"):
            m = re.match(rf"^{re.escape(folder.name)}-t(\d+)\.glb$", var.name)
            if m and var.is_file():
                variants.append({
                    "tier": int(m.group(1)),
                    "file": f"{folder.name}/{var.name}",
                    "bytes": var.stat().st_size,
                })
        if variants:
            entry["variants"] = sorted(variants, key=lambda v: v["tier"])
        found.append(entry)
    return found


def main() -> int:
    models_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    models = scan(models_dir)
    manifest = {
        "version": 1,
        "rule": "<id>/<id>.glb, canonical id from concept_art/models.json",
        "models": models,
    }
    out = models_dir / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"{out}: {len(models)} model(s)")
    for item in models:
        print(f"  {item['id']}: {item['file']} ({item['bytes']} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
