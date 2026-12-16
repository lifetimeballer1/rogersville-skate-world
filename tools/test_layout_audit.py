"""Tests for tools/layout_audit.py: synthetic cases + real-data counts.

Run: python -m pytest tools/test_layout_audit.py -q
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_audit as la  # noqa: E402


def road(rid, name, highway, geom, width=6.2):
    return {"id": rid, "name": name, "highway": highway, "width_m": width, "geom": geom}


def building(bid, x, y, s=10.0):
    return {"id": bid, "geom": [[x, y], [x + s, y], [x + s, y + s], [x, y + s]]}


def synthetic_world():
    roads = [
        road("r/main", "Main Street", "residential", [[-200, 0], [200, 0]]),
        road("r/oak", "Oak Avenue", "residential", [[0, -200], [0, 200]]),
        road("r/unnamed", None, "residential", [[100, -200], [100, 200]]),
        # connected driveway: road edge to building apron
        road("r/drive-ok", None, "service", [[50, 0], [50, 25]], width=4.5),
        # orphan stub far from everything
        road("r/drive-orphan", None, "service", [[500, 500], [500, 508]], width=4.5),
    ]
    buildings = [building("b/house", 44, 30), building("b/far", 150, 300)]
    derived = [{
        "id": "derived:b/far@r/main", "type": "driveway",
        "geom": [[155, 300], [155, 4]], "building": "b/far", "road": "r/main",
    }]
    return {"roads": roads, "buildings": buildings, "driveways_derived": derived}


def test_driveway_connectivity_and_stub():
    rows, summary = la.audit_driveways(synthetic_world())
    by_id = {r["id"]: r for r in rows}
    assert by_id["r/drive-ok"]["status"] == "connected"
    assert by_id["r/drive-orphan"]["status"] == "orphan_stub"
    assert by_id["r/drive-orphan"]["stub"] is True
    assert summary["total"] == 3 and summary["derived"] == 1
    d = by_id["derived:b/far@r/main"]
    assert d["declared_road_exists"] and d["declared_building_exists"]
    assert d["declared_road_gap_m"] <= 4.0
    assert d["declared_building_gap_m"] == 0.0


def test_signs_named_intersections_original_names_only():
    signs, summary = la.sign_candidates(synthetic_world())
    assert summary["unnamed_roads_no_blade"] == 3
    # Main x Oak is the only named/named junction; Main x unnamed gets none.
    assert len(signs) == 1
    assert signs[0]["names"] == ["Main Street", "Oak Avenue"]
    assert signs[0]["road_clear_m"] >= 3.1 + la.SIGN_CLEAR_M - 0.01


def test_cars_parallel_sparse_and_clear():
    world = synthetic_world()
    signs, _ = la.sign_candidates(world)
    cars, summary = la.car_candidates(world, signs)
    assert cars, "expected some candidates on 400 m residential roads"
    for c in cars:
        assert c["driveway_clear_m"] >= la.CAR_DRIVEWAY_CLEAR_M
        assert c["building_clear_m"] is None or c["building_clear_m"] >= la.CAR_BUILDING_CLEAR_M
        # parallel to an axis-aligned road
        assert min(c["heading_deg"], abs(c["heading_deg"] - 90.0)) < 0.01
    for i, a in enumerate(cars):
        for b in cars[i + 1:]:
            assert la.dist((a["x"], a["y"]), (b["x"], b["y"])) >= la.CAR_SPACING_M - 0.01


def test_real_data_counts_and_gates():
    world = la.load_world()
    report = la.build_report(world)
    assert report["counts"] == {
        "roads": 510, "service_roads": 230, "unnamed_roads": 243,
        "roads_under_20m": 26, "service_under_15m": 7, "buildings": 2557,
    }
    drv = report["driveways"]["summary"]
    assert drv["total"] == 1208 and drv["derived"] == 978
    assert drv["derived_declared_road_missing"] == 0
    assert drv["derived_declared_building_missing"] == 0
    assert report["signs"]["summary"]["junctions"] > 100
    cars = report["cars"]["summary"]["candidates"]
    assert 50 < cars < 400, f"quiet-town sparse expected, got {cars}"
    assert la.check_gates(report, world) == []


def test_deterministic_output(tmp_path):
    world = la.load_world()
    a, b = tmp_path / "a", tmp_path / "b"
    la.write_outputs(la.build_report(world), a)
    la.write_outputs(la.build_report(world), b)
    for name in ("layout_audit.json", "driveways.csv", "signs.csv", "cars.csv"):
        assert (a / name).read_bytes() == (b / name).read_bytes(), name
    json.loads((a / "layout_audit.json").read_text())  # strict JSON, no inf/nan
