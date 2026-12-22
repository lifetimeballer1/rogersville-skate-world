"""Every model entry in models/manifest.json points at a real, non-empty GLB."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"


def test_manifest_glbs_exist_and_are_non_empty():
    manifest = json.loads((MODELS / "manifest.json").read_text(encoding="utf-8"))
    entries = manifest["models"]
    assert entries, "models/manifest.json lists no models"
    missing = []
    empty = []
    for entry in entries:
        files = [entry["file"]] + [v["file"] for v in entry.get("variants", [])]
        for rel in files:
            path = MODELS / rel
            if not path.is_file():
                missing.append(rel)
            elif path.stat().st_size == 0:
                empty.append(rel)
    assert not missing, f"manifest GLBs missing: {missing}"
    assert not empty, f"manifest GLBs empty: {empty}"
