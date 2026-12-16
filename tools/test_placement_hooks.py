"""Tests for tools/placement_hooks.py + tools/apply_classification_overrides.py.

Synthetic fixtures first; real town.json / data/world checks skip cleanly
when the data is not present. Run:
    python -m pytest tools/test_placement_hooks.py -q
"""
import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_classification_overrides as aco  # noqa: E402
import placement_hooks as ph  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def synthetic_town():
    return {
        "roads": [
            {"name": "Main Street", "highway": "residential",
             "pts": [[-200, 0], [200, 0]]},
            {"name": "Oak Avenue", "highway": "residential",
             "pts": [[0, -200], [0, 200]]},
            {"name": None, "highway": "residential",
             "pts": [[100, -200], [100, 200]]},
            {"name": None, "highway": "service", "pts": [[50, 0], [50, 25]]},
            {"name": None, "highway": "service", "pts": [[500, 500], [500, 508]]},
        ],
        "buildings": [
            {"id": "b/house", "name": None, "kind": "yes", "levels": 1,
             "pts": [[44, 30], [54, 30], [54, 40], [44, 40]]},
        ],
    }


def test_hooks_from_town_synthetic():
    world = ph.town_to_world(synthetic_town())
    doc = ph.build_hooks(world, frame=ph.TOWN_FRAME)
    assert doc["frame"] == ph.TOWN_FRAME
    by_kind = {}
    for h in doc["hooks"]:
        by_kind.setdefault(h["kind"], []).append(h)
    driveways = {h["source_ids"][0]: h for h in by_kind["driveway"]}
    assert len(driveways) == 2
    usable = [h for h in driveways.values() if h["usable"]]
    assert len(usable) == 1 and usable[0]["detail"]["status"] == "connected"
    orphan = [h for h in driveways.values() if not h["usable"]]
    assert orphan[0]["detail"]["status"] == "orphan_stub"
    assert orphan[0]["detail"]["reason"]
    signs = by_kind["street_sign"]
    assert len(signs) == 1
    assert signs[0]["detail"]["names"] == ["Main Street", "Oak Avenue"]
    assert by_kind["parked_car"], "expected sparse car candidates"
    assert all(h["confidence"] == "estimated" for h in doc["hooks"])
    assert ph.check_hooks(doc, world) == []
    json.dumps(doc)  # strict-JSON serialisable, no inf/nan


def test_hooks_deterministic():
    world = ph.town_to_world(synthetic_town())
    a = json.dumps(ph.build_hooks(world), sort_keys=True)
    b = json.dumps(ph.build_hooks(world), sort_keys=True)
    assert a == b


def test_real_town_hooks():
    town_path = ROOT / "town.json"
    if not town_path.exists():
        pytest.skip("town.json not present")
    world = ph.town_to_world(json.loads(town_path.read_text()))
    doc = ph.build_hooks(world, frame=ph.TOWN_FRAME)
    s = doc["summary"]
    assert s["by_kind"]["driveway"] == doc["counts"]["service_roads"] > 0
    assert s["by_kind"]["street_sign"] > 100
    assert 50 < s["by_kind"]["parked_car"] < 400
    assert ph.check_hooks(doc, world) == []


def test_real_world_hooks():
    if not (ROOT / "data" / "world" / "roads.json").exists():
        pytest.skip("data/world not present")
    import layout_audit as la
    world = la.load_world()
    doc = ph.build_hooks(world)
    # service + derived driveways, as in layout_audit's own real-data test
    assert doc["summary"]["by_kind"]["driveway"] == 1208
    assert doc["summary"]["usable_by_kind"]["driveway"] > 0
    assert ph.check_hooks(doc, world) == []


# --- apply_classification_overrides -----------------------------------------

def classification_doc():
    return {"summary": {}, "total": 6, "buildings": [
        {"id": "osm/way/1", "class": "house", "confidence": 0.65,
         "why": "house-size near residential road", "facing_deg": 90.0},
        {"id": "osm/way/2", "class": "shop", "confidence": 0.6, "why": "name:x"},
        {"id": "osm/way/3", "class": "shop", "confidence": 0.55, "why": "large"},
        {"id": "osm/way/4", "class": "unknown", "confidence": 0.3, "why": "?"},
        {"id": "osm/way/5", "class": "church", "confidence": 0.95, "why": "kind"},
        {"id": "osm/way/5", "class": "house", "confidence": 0.7, "why": "dup"},
    ], "overrides": {}}


def hand_overrides():
    return {"schema": 1, "rule": "hand only", "items": [
        {"target": "buildings/osm/way/5", "field": "building_class",
         "value": "civic", "src": ["user_photos"], "conf": "seen",
         "photo": "reference/photos/x.jpg", "why": "hand-checked"},
        {"target": "buildings/osm/way/1", "field": "wall_tile",
         "value": "brick", "src": ["naip"], "conf": "measured", "why": "hand"},
    ], "examples": [{"target": "buildings/osm/way/9", "field": "x"}]}


def test_merge_threshold_hand_wins_and_shape():
    hand = hand_overrides()
    before = copy.deepcopy(hand)
    rows = aco.classification_rows(classification_doc())
    merged, report = aco.merge_overrides(hand, rows)  # default >= 0.6
    assert hand == before, "input doc must not be mutated"
    assert report["added"] == 2            # way/1 (0.65), way/2 (exactly 0.6)
    assert report["blocked_by_hand_entry"] == 1   # way/5 hand entry wins
    assert report["skipped"]["below_min_confidence"] == 1   # way/3 at 0.55
    assert report["skipped"]["unknown_or_bad_class"] == 1   # way/4
    assert report["skipped"]["duplicate_id"] == 1
    # hand items verbatim, first, in order; other keys untouched
    assert merged["items"][:2] == before["items"]
    assert merged["rule"] == "hand only" and merged["examples"] == before["examples"]
    added = {i["target"]: i for i in merged["items"][2:]}
    item = added["buildings/osm/way/1"]
    assert item["field"] == "building_class" and item["value"] == "house"
    assert item["conf"] == "estimated" and item["src"] == ["osm"]
    assert item["classification_confidence"] == 0.65
    assert item["facing_deg"] == 90.0
    # a hand entry on a *different* field does not block classification
    assert "buildings/osm/way/1" in added


def test_merge_accepts_overrides_dict_and_list_forms():
    rows = aco.classification_rows(
        {"osm/way/7": {"class": "shed", "confidence": 0.7}})
    merged, report = aco.merge_overrides({"schema": 1, "items": []}, rows)
    assert report["added"] == 1
    assert merged["items"][0]["value"] == "shed"
    rows = aco.classification_rows(
        [{"id": "osm/way/8", "class": "house", "confidence": 0.9}])
    _, report = aco.merge_overrides({"items": []}, rows)
    assert report["added"] == 1


def test_cli_dry_run_default_writes_nothing(tmp_path, capsys):
    cls = tmp_path / "classification.json"
    cls.write_text(json.dumps(classification_doc()))
    ovr = tmp_path / "overrides.json"
    ovr.write_text(json.dumps(hand_overrides()))
    original = ovr.read_text()
    assert aco.main([str(cls), "--overrides", str(ovr)]) == 0
    assert ovr.read_text() == original, "dry run must not write"
    report = json.loads(capsys.readouterr().out)
    assert report["dry_run"] is True and report["added"] == 2
    out = tmp_path / "merged.json"
    assert aco.main([str(cls), "--overrides", str(ovr),
                     "--out", str(out), "--write"]) == 0
    assert ovr.read_text() == original, "--out leaves the source untouched"
    merged = json.loads(out.read_text())
    assert len(merged["items"]) == 4


def test_real_classification_shape_if_present(tmp_path):
    """If classify_buildings output exists locally, it must merge cleanly
    against the real hand overrides without touching hand entries."""
    candidates = [ROOT / "building_classification.json",
                  ROOT / "data" / "world" / "building_classification.json"]
    cls_path = next((p for p in candidates if p.exists()), None)
    ovr_path = ROOT / "data" / "world" / "overrides.json"
    if cls_path is None or not ovr_path.exists():
        pytest.skip("no local classification output")
    rows = aco.classification_rows(json.loads(cls_path.read_text()))
    hand = json.loads(ovr_path.read_text())
    merged, report = aco.merge_overrides(hand, rows)
    assert merged["items"][:len(hand["items"])] == hand["items"]
    assert report["added"] + report["blocked_by_hand_entry"] == report["selected"]
