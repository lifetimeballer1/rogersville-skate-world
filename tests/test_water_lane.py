"""Water lane: creek/river geometry data + new-asset placement verification.

Placement facts measured against town.json (scene metres) and the mapped
water records, 2026-12-17:
- fishing-pier GLB is 2.70 x 18.39 m, origin centre, long axis local Z;
  yaw 90 puts that axis east-west. At the old anchor (1622, -2374) the deck
  spanned x 1612.8..1631.2 and the pond shoreline at that latitude is
  x ~= 1627, so only ~4 m of pier stood over water. Anchor moved to
  (1633, -2374): root ~5 m on land, ~14 m of deck over the pond.
- lakeside-cabin anchor (1521.1, -2376) is 103 m from the pond and swaps a
  real mapped house (osm/way/646104217); it is NOT lakeside, but moving it
  would orphan the old-building removal, so it stays and is documented.
- prop-bridge-out-board (entrance BRIDGE OUT sign) was at (1683, -2470),
  0.6 m from the Weaver Branch centreline: inside the channel. Moved to
  (1677, -2470), 4.8 m clear, west of the crossing.
- No other building-override anchor sits in or beside water (< 40 m):
  nearest after the pier is self-storage at 31.8 m from a stream.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _dseg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(
        0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _inside(p, poly):
    x, y = p
    inside = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def _water_distance(p, town):
    best = math.inf
    for rec in town["water"]:
        pts = rec["pts"]
        if rec["kind"] == "water_area" and _inside(p, pts):
            return 0.0
        best = min(best, min(_dseg(p, pts[i], pts[i + 1])
                             for i in range(len(pts) - 1)))
    return best


def test_town_water_records_keep_identity():
    town = _load("town.json")
    world = _load("data/world/water.json")["records"]
    assert len(town["water"]) == len(world) == 49
    for rec, src in zip(town["water"], world):
        assert rec["id"] == src["id"]
        assert rec["kind"] == src["kind"]
        assert rec["water"] == src["water"]
        assert (rec["name"] or None) == src["name"] or rec["name"] == (src["name"] or "")
        assert len(rec["pts"]) == len(src["geom"])
    names = {r["name"] for r in town["water"] if r["name"]}
    assert {"First Creek", "Weaver Branch", "Neeley Branch"} <= names
    # Big named water (2026-12-19): real OSM reaches, clipped inside the
    # backdrop rect so town.bounds cannot grow past the road data.
    assert {"Elk River", "Tennessee River", "Second Creek",
            "Wheeler Lake"} <= names
    for rec in town["water"]:
        for x, y in rec["pts"]:
            assert -4937 <= x <= 7501 and -7613 <= y <= 9823, rec["id"]
    # Every appended river record carries its OSM source id + scope, and
    # the Wheeler Lake surface stays inside the terrain rect it clips to.
    appended = world[43:]
    assert {r["name"] for r in appended} == {
        "Elk River", "Tennessee River", "Second Creek", "Wheeler Lake"}
    for rec in appended:
        assert rec["id"].startswith(("osm/way/", "osm/relation/")), rec["id"]
        assert rec["src"] == ["osm"] and rec["conf"] == "measured"
        assert rec["scope"] in ("backdrop", "terrain")
    wheeler = next(r for r in town["water"] if r["name"] == "Wheeler Lake")
    assert wheeler["kind"] == "water_area"
    for x, y in wheeler["pts"]:
        assert -712 <= x <= 6100 and -3512 <= y <= 4500


def test_exporter_preserves_water_identity():
    src = (ROOT / "scripts/export_web_town.py").read_text(encoding="utf-8")
    assert '"kind": record.get("kind")' in src
    assert '"water": record.get("water")' in src


def test_water_config_is_editable_and_complete():
    cfg = _load("data/game/water.json")
    for cls in ("river", "stream", "pond", "water"):
        assert cls in cfg["classes"], cls
        assert cfg["classes"][cls]["depth"] > 0
    assert cfg["classes"]["river"]["width"] > cfg["classes"]["stream"]["width"]
    assert cfg["overrides"]["First Creek"]["width"] >= cfg["classes"]["river"]["width"]
    assert cfg["overrides"]["Weaver Branch"]["width"] > cfg["classes"]["stream"]["width"]


def test_game_wires_persistent_water_layer():
    game = (ROOT / "web/game.js").read_text(encoding="utf-8")
    assert "buildWaterGeometry" in game
    assert "data/game/water.json" in game
    # The layer must survive the Blender-map hide of the procedural town.
    assert "o.name !== 'water-geometry'" in game
    # The old flat 12 m ribbon for every line is gone.
    assert "ribbon(water, line, 12" not in game


def test_fishing_pier_spans_the_shore():
    town = _load("town.json")
    rows = {b["id"]: b for b in _load("data/game/building_overrides.json")["buildings"]}
    pier = rows["fishing-pier"]
    assert pier["anchor"] == [1633.0, -2374.0]
    pond = next(r["pts"] for r in town["water"] if r["id"] == "osm/way/646465574")
    # Deck long axis east-west (yaw 90), 18.39 m GLB: root on land, tip in pond.
    root = (pier["anchor"][0] - 9.2, pier["anchor"][1])
    tip = (pier["anchor"][0] + 9.2, pier["anchor"][1])
    assert not _inside(root, pond), "pier root should stand on land"
    assert _inside(tip, pond), "pier tip should stand over the pond"
    over_water = sum(1 for x in range(int(root[0]), int(tip[0]) + 1)
                     if _inside((x, pier["anchor"][1]), pond))
    assert over_water >= 12, f"only {over_water} m of deck over water"


def test_lakeside_cabin_documented_not_moved():
    town = _load("town.json")
    rows = {b["id"]: b for b in _load("data/game/building_overrides.json")["buildings"]}
    cabin = rows["lakeside-cabin"]
    # Real house swap: anchor/old record unchanged, distance honestly > 50 m.
    assert cabin["anchor"] == [1521.1, -2376.0]
    assert cabin["old"] == "osm/way/646104217"
    assert _water_distance(tuple(cabin["anchor"]), town) > 50


def test_bridge_out_sign_clear_of_weaver_branch():
    town = _load("town.json")
    entrance = (ROOT / "web/entrance.js").read_text(encoding="utf-8")
    m = re.search(r"bridgeX:\s*([\d.]+),\s*bridgeY:\s*(-?[\d.]+)", entrance)
    assert m, "ENTRANCE bridge anchor not found"
    sign = (float(m.group(1)), float(m.group(2)))
    # 6 m Weaver Branch channel + 1.8 m bank: centreline clearance > 4.5 m.
    assert _water_distance(sign, town) > 4.5
    # Still beside US-72 at the crossing, not wandered off.
    roads = [r for r in town["roads"] if "72" in r["name"]]
    d_road = min(_dseg(sign, r["pts"][i], r["pts"][i + 1])
                 for r in roads for i in range(len(r["pts"]) - 1))
    assert 5 < d_road < 14


def test_no_other_new_asset_anchor_in_water():
    town = _load("town.json")
    for row in _load("data/game/building_overrides.json")["buildings"]:
        if row["id"] == "fishing-pier":
            continue  # spans the shore on purpose, checked above
        d = _water_distance(tuple(row["anchor"]), town)
        assert d > 10, f"{row['id']} anchor is {d:.1f} m from mapped water"
