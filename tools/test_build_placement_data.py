"""Tests for tools/build_placement_data.py (hooks -> data/game/placement.json).

Synthetic hooks in world metres (crafted via geo.scene_to_utm so scene
positions are known); one real-data check that the shipped placement.json
matches a fresh build. Run:
    python -m pytest tools/test_build_placement_data.py -q
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import build_placement_data as bpd  # noqa: E402
from rogersville_world import geo  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def utm(scene_xy):
    return list(geo.scene_to_utm(*scene_xy))


def hook(kind, hid, anchor_scene, usable=True, heading=0.0, detail=None, ends=None):
    h = {"id": hid, "kind": kind, "anchor": utm(anchor_scene),
         "heading_deg": heading, "usable": usable, "confidence": "estimated",
         "source_ids": [], "detail": detail or {}}
    if ends:
        h["end_a"], h["end_b"] = utm(ends[0]), utm(ends[1])
    return h


def synthetic_hooks():
    hooks = [
        hook("street_sign", "hook:sign:0000", (1000, -2000), heading=None,
             detail={"names": ["Main Street", "Oak Avenue"],
                     "junction": utm((1005, -2005))}),
        # Sign inside the base-lot clearance: must be excluded.
        hook("street_sign", "hook:sign:base", (2200, -2440), heading=None,
             detail={"names": ["Lee Street", "Side Street"],
                     "junction": utm((2205, -2445))}),
        hook("parked_car", "hook:car:0000", (1100, -2100), heading=90.0,
             detail={"road_name": "Main Street", "length_m": 4.5, "width_m": 1.8,
                     "driveway_clear_m": math.inf, "building_clear_m": None}),
        # Car 8 m from the base-lot centre (the real candidate's trap).
        hook("parked_car", "hook:car:base", (2204, -2446), heading=0.0,
             detail={"road_name": "Lee Street", "length_m": 4.5, "width_m": 1.8,
                     "driveway_clear_m": 9.0, "building_clear_m": 9.0}),
        # Connected driveway, road end is b: apron anchors at b, heads to a.
        hook("driveway", "hook:driveway:derived:d1", (1200, -2200),
             ends=((1200, -2180), (1200, -2220)),
             detail={"status": "connected", "length_m": 40.0, "road_end": "b"}),
        hook("driveway", "hook:driveway:service_road:d2", (1300, -2300),
             ends=((1300, -2280), (1300, -2320)),
             detail={"status": "road_to_road", "length_m": 40.0, "road_end": "both"}),
        hook("driveway", "hook:driveway:derived:d3", (1400, -2400), usable=False,
             ends=((1400, -2380), (1400, -2420)),
             detail={"status": "orphan", "length_m": 40.0, "road_end": None}),
    ]
    return {"schema": 1, "summary": {"hooks": len(hooks)}, "hooks": hooks}


def test_build_filters_and_converts():
    doc = bpd.build_placement(synthetic_hooks())
    assert doc["frame"] == "town.json scene metres"
    # hook signs from the synthetic doc + the 3 route approach signs
    assert [s["id"] for s in doc["street_signs"]
            if s["id"].startswith("hook:")] == ["hook:sign:0000"]
    assert sum(s["id"].startswith("sign:route:")
               for s in doc["street_signs"]) == 3
    assert doc["street_signs"][0]["names"] == ["Main Street", "Oak Avenue"]
    assert math.dist(doc["street_signs"][0]["anchor"], (1000, -2000)) < 0.5
    assert [c["id"] for c in doc["parked_cars"]] == ["hook:car:0000"]
    car = doc["parked_cars"][0]
    assert math.dist(car["anchor"], (1100, -2100)) < 0.5
    assert abs(car["heading_deg"] - 90.0) < 1.0
    assert car["driveway_clear_m"] is None  # inf -> null, strict JSON
    json.dumps(doc, allow_nan=False)
    assert [a["id"] for a in doc["driveway_aprons"]] == ["hook:driveway:derived:d1"]
    apron = doc["driveway_aprons"][0]
    assert math.dist(apron["anchor"], (1200, -2220)) < 0.5  # road end b
    assert math.dist(apron["end"], (1200, -2180)) < 0.5     # building end a
    assert abs(apron["heading_deg"] - 90.0) < 1.0            # toward a (+y)
    assert abs(apron["length_m"] - 40.0) < 1.0               # full drive
    assert apron["surface"] == "gravel"                      # long = rural
    assert car["model_id"] in bpd.CAR_MODELS                 # new asset only
    ex = doc["summary"]["excluded"]
    assert ex["street_sign:base_lot"] == 1
    assert ex["parked_car:base_lot"] == 1
    assert ex["driveway:road_to_road"] == 1
    assert ex["driveway:not_usable"] == 1
    assert bpd.check_placement(doc, synthetic_hooks()) == []


def test_check_catches_base_lot_and_clearance_violations():
    doc = bpd.build_placement(synthetic_hooks())
    doc["parked_cars"][0]["anchor"] = [2196.0, -2446.0]
    doc["parked_cars"][0]["driveway_clear_m"] = 1.0
    failures = bpd.check_placement(doc, synthetic_hooks())
    assert any("base-lot" in f for f in failures)
    assert any("driveway clearance" in f for f in failures)


def test_shipped_placement_json_is_current():
    shipped = json.loads((ROOT / "data/game/placement.json").read_text())
    assert shipped["summary"]["hooks_in"] == 1589
    assert shipped["summary"]["parked_cars"] == 196
    assert shipped["summary"]["excluded"]["parked_car:base_lot"] == 1
    manifest = json.loads((ROOT / "models/manifest.json").read_text())
    manifest_ids = {m["id"] for m in manifest["models"]}
    for kind in ("street_signs", "parked_cars"):
        for r in shipped[kind]:
            assert math.dist(r["anchor"], bpd.BASE_LOT) >= bpd.BASE_LOT_CLEAR_M
            assert math.dist(r["anchor"], bpd.HOME_1205) >= bpd.HOME_CLEAR_M
    for c in shipped["parked_cars"]:
        assert math.dist(c["anchor"], bpd.SPAWN_1295) >= bpd.SPAWN_CLEAR_M
        assert c["model_id"] in bpd.CAR_MODELS
        assert c["model_id"] in manifest_ids
        assert c["model_id"] == bpd.car_model_id(c["id"], c["road_name"])
    for a in shipped["driveway_aprons"]:
        assert a["surface"] in ("concrete", "gravel")
        assert abs(math.dist(a["anchor"], a["end"]) - a["length_m"]) < 0.05
        assert a["length_m"] > 6  # full drive, not the old apron stub
