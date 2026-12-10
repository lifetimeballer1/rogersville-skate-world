import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def test_osm_data_contains_turner_lindsey_us72_and_water():
    osm = json.loads((DATA_DIR / "rogersville_osm.json").read_text(encoding="utf-8"))
    assert 34.80 <= osm["origin"]["lat"] <= 34.85
    assert -87.32 <= osm["origin"]["lon"] <= -87.25
    names = {(r.get("name") or "").lower() for r in osm["roads"]}
    assert any("turner lindsey" in n for n in names)
    assert any("72" in n or "lee" in n for n in names)
    assert len(osm["roads"]) >= 40
    assert len(osm["water"]) >= 1
    assert len(osm["buildings"]) >= 20


def test_elevation_grid_covers_5_mile_radius():
    elev = json.loads((DATA_DIR / "rogersville_elevation.json").read_text(encoding="utf-8"))
    assert elev["grid_min_m"] <= -8050.0
    assert elev["grid_max_m"] >= 8050.0
    assert len(elev["heights_m"]) == elev["rows"]
    assert len(elev["heights_m"][0]) == elev["cols"]
