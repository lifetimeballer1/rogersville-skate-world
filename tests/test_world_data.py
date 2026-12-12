import json
from pathlib import Path

import pytest

from rogersville_world import geo

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
WORLD = DATA / "world"


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_sources_are_allowed_and_complete():
    doc = _json(DATA / "sources.json")
    ids = [s["id"] for s in doc["sources"]]
    assert len(ids) == len(set(ids)), "source ids must be unique"
    banned = ("google", "bing", "apple maps", "esri")
    for source in doc["sources"]:
        for field in ("id", "title", "license", "url", "terms"):
            assert source.get(field), f"source {source.get('id')} has no {field}"
        blob = f"{source['title']} {source['url']}".lower()
        for word in banned:
            assert word not in blob, f"banned source listed: {source['title']}"


def test_google_imagery_scripts_and_notes_are_gone():
    for path in ("fetch_streetview_us72.py", "fetch_satellite_audit.py",
                 "fetch_satellite_us72.py", "make_audit_pairs.py",
                 "make_us72_pairs.py"):
        assert not (ROOT / "scripts" / path).exists(), f"{path} requests Google imagery"
    assert not (DATA / "google_maps_notes.md").exists(), "the old notes carried panoids"


def test_no_brand_sign_pngs_remain():
    signs = ROOT / "assets" / "textures" / "signs"
    banned = {
        "foodland.png", "dgmarket.png", "cocacola.png", "advance.png",
        "nailspa.png", "shell.png", "shellfascia.png", "shell_price.png",
        "mcd_sign.png", "brickdriven_sign.png", "brickdriven_mural.png",
        "brickdriven_tiger.png", "firstnational.png",
    }
    present = {p.name for p in signs.glob("*.png")}
    assert not (present & banned), f"real-brand/mural art still present: {present & banned}"


def test_businesses_have_source_confidence_and_original_names():
    doc = _json(WORLD / "businesses.json")
    sources = {s["id"] for s in _json(DATA / "sources.json")["sources"]}
    signs = {p.name for p in (ROOT / "assets" / "textures" / "signs").glob("*.png")}
    public = {"park", "townhall", "library", "school", "church", "cemetery", "state_park"}
    assert len(doc["records"]) >= 25
    for record in doc["records"]:
        assert record.get("id") and record.get("kind")
        assert record.get("conf") in ("measured", "seen", "estimated", "unknown")
        assert record.get("src"), f"{record['id']}: no source"
        assert set(record["src"]) <= sources, f"{record['id']}: source not allowed"
        if record["conf"] == "unknown":
            assert record.get("unknown"), f"{record['id']}: unknown without a reason"
        if record["kind"] not in public:
            assert record.get("game_name") != record.get("name_real"), (
                f"{record['id']}: a business must not keep its real name"
            )
        if record.get("sign_png"):
            assert record["sign_png"] in signs, f"{record['id']}: missing {record['sign_png']}"


def test_town_uses_census_limits_and_corridor_not_focus_rect():
    town = _json(WORLD / "town.json")
    assert town["place"]["geoid"] == "0166216"
    limits = ROOT / town["place"]["limits_file"]
    assert limits.exists() and limits.stat().st_size > 1000
    names = {r["name"] for r in town["corridor"]["roads"]}
    assert any("Turner Lindsey" in n for n in names)
    assert town["corridor"]["replaces"].startswith("blender_scene.FOCUS_RECT")
    assert all(r.get("buffer_m") for r in town["corridor"]["roads"])


def test_overrides_file_is_hand_fix_schema():
    doc = _json(WORLD / "overrides.json")
    assert doc.get("schema") == 1
    assert isinstance(doc.get("items"), list)
    for item in doc.get("examples", []):
        assert "/" in item["target"], "an override names a collection/record"
        assert item["conf"] in ("measured", "seen", "estimated", "unknown")


def test_photo_spots_are_numbered_and_near_the_town():
    doc = _json(DATA / "photo_spots.json")
    stations = doc["stations"]
    assert len(stations) >= 10
    assert len({s["n"] for s in stations}) == len(stations)
    for s in stations:
        assert 0 <= s["yaw"] <= 359
        assert 34.79 <= s["lat"] <= 34.90 and -87.36 <= s["lon"] <= -87.26
        assert s["face"] and s["shoot"]
    assert 1.0 <= doc.get("eye_height_m", 1.65) <= 2.0
    assert len(doc["drive_videos"]) >= 3


def test_scene_frame_and_utm_frame_are_convertible_both_ways():
    # The origin is the same point in both frames.
    assert geo.scene_to_utm(0.0, 0.0) == pytest.approx((0.0, 0.0), abs=0.05)
    # Turner Lindsey south end (scene metres from the geodesy audit).
    x, y = 1109.9, -899.2
    ux, uy = geo.scene_to_utm(x, y)
    back = geo.utm_to_scene(ux, uy)
    assert back == pytest.approx((x, y), abs=0.02)
    # The scene frame is the legacy equirect: its divergence from UTM on TL is
    # metres, never tens of metres (docs/RECONSTRUCTION_CONFIDENCE.md section 2).
    shift = ((ux - x) ** 2 + (uy - y) ** 2) ** 0.5
    assert 1.0 < shift < 9.0


def test_world_data_loader_validates_every_collection():
    from rogersville_world import world_data as wd

    sources = wd.load_sources(ROOT)
    assert "osm" in sources and "census_tigerweb" in sources
    world = wd.load_world(ROOT)
    # Only the collections the generator has written so far are present; each
    # one that is present must validate and carry the corpus fields.
    for name, doc in world.items():
        assert doc["crs"] in ("EPSG:26916", "EPSG:4326")
        for record in doc["records"]:
            assert record["conf"] in wd.CONF_LEVELS
    assert "businesses" in world
