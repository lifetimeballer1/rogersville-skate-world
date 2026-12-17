"""QA route audit: 1295 spawn -> 1205 white house -> church -> strip.

Data-only invariants for the early-game route (see
docs/QA_ROUTE_1295_1205_CHURCH_STRIP.md). Passing tests pin what already
works; strict xfails pin known route bugs so a fix trips the xfail and
forces this file (and the report) to be updated. Road-graph distances are
covered by tests/js/qa_route_1295_1205_church_strip_test.mjs.
"""
import json
import math
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _json(rel):
    return json.loads((ROOT / rel).read_text())


TOWN = _json("town.json")
CORRIDOR = _json("data/game/layout_corridor.json")
POIS = {p["id"]: p for p in _json("data/game/pois.json")["pois"]}
SITES = {s["id"]: s for s in _json("data/game/base_sites.json")["sites"]}
BUILDINGS = {b["id"]: b for b in TOWN["buildings"]}


def _start_route_const(name):
    src = (ROOT / "web/start_route.js").read_text()
    m = re.search(name + r"\s*=\s*Object\.freeze\(\{\s*x:\s*([\d.-]+),\s*y:\s*([\d.-]+)", src)
    assert m, f"{name} not found in web/start_route.js"
    return float(m.group(1)), float(m.group(2))


SPAWN = _start_route_const("START_1295")
HOME = _start_route_const("HOME_1205")
CACHE = _start_route_const("FIRST_CACHE")
CHURCH_ID = "glb/authored/umc-51-turner-lindsey"


def _centroid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _seg_dist(p, a, b):
    ex, ey = b[0] - a[0], b[1] - a[1]
    l2 = ex * ex + ey * ey or 1e-9
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ex + (p[1] - a[1]) * ey) / l2))
    return math.hypot(p[0] - (a[0] + ex * t), p[1] - (a[1] + ey * t))


def _nearest_road_m(p):
    return min(
        _seg_dist(p, a, b)
        for road in TOWN["roads"]
        for a, b in zip(road["pts"], road["pts"][1:])
    )


def _landmark(landmark_id):
    return next(lm for lm in CORRIDOR["landmarks"] if lm["id"] == landmark_id)


# ------------------------------------------------------------- passing ----

def test_day1_spawn_cache_and_home_geometry():
    assert _nearest_road_m(SPAWN) < 3, "1295 spawn should sit on Turner Lindsey"
    assert _dist(SPAWN, CACHE) <= 30, "first cache within 30 m of spawn"
    assert 100 < _dist(SPAWN, HOME) < 180, "Day-1 ride home is the short leg"
    site = SITES["turner-1205-white-house"]
    assert tuple(site["centre_m"]) == HOME, "1205 lot centre matches start_route HOME_1205"


def test_real_church_building_is_the_turner_lindsey_one():
    church = BUILDINGS[CHURCH_ID]
    assert church["kind"] == "church"
    centre = _centroid(church["pts"])
    # ~1.1-1.2 km straight from spawn: the Day-3 destination in the plan.
    assert 1000 < _dist(SPAWN, centre) < 1300
    assert _nearest_road_m(centre) < 5, "church fronts a road segment"


def test_strip_endpoint_is_a_telegraphed_hazard_poi():
    strip = POIS["strip"]
    assert strip["risk"] >= 2 and strip["hazards"], "strip stays dangerous on arrival"
    # Endpoint is 27 m off US-72 centreline: a frontage approach, not on-road.
    assert 15 < _nearest_road_m((strip["x"], strip["y"])) < 45


def test_long_mile_hazard_cannot_touch_day1_leg():
    poi = POIS["long_mile"]
    # Distance from POI centre to the straight spawn->home line; the road
    # path is longer but stays on Turner Lindsey, so this bounds the risk.
    d = _seg_dist((poi["x"], poi["y"]), SPAWN, HOME)
    worst = max(h["radius"] for h in poi["hazards"]) + 8  # + warn buffer
    assert d > worst, f"long_mile hazard/warn ring reaches Day-1 leg ({d:.0f} m)"


# ------------------------------------------------- known bugs (xfail) ----

@pytest.mark.xfail(strict=True, reason="QA 2026-12-17: corridor church landmark anchor is 659 m from the real 51 Turner Lindsey church building")
def test_church_landmark_anchor_matches_real_church():
    centre = _centroid(BUILDINGS[CHURCH_ID]["pts"])
    assert _dist(tuple(_landmark("church")["anchor"]), centre) < 30


@pytest.mark.xfail(strict=True, reason="QA 2026-12-17: 51 Turner Lindsey church placement spawns garage-shed, suppressing/cutting the old church")
def test_church_placement_spawns_a_church_model():
    placement = next(p for p in CORRIDOR["placements"] if p["id"] == CHURCH_ID)
    assert placement["modelId"] == "country-church"


@pytest.mark.xfail(strict=True, reason="QA 2026-12-17: first_light POI is 1505 m from the real church and 59 m from the nearest road segment")
def test_first_light_poi_is_at_the_church_on_a_road():
    poi = POIS["first_light"]
    centre = _centroid(BUILDINGS[CHURCH_ID]["pts"])
    assert _dist((poi["x"], poi["y"]), centre) < 100
    assert _nearest_road_m((poi["x"], poi["y"])) < 30


@pytest.mark.xfail(strict=True, reason="QA 2026-12-17: 1205 lot overlaps osm/way/648214474 by ~10.3 m2 (metal-barn placement)")
def test_1205_lot_overlaps_no_building():
    site = SITES["turner-1205-white-house"]
    (x0, y0), (x1, y1) = site["polygon_m"][0], site["polygon_m"][2]

    def clip(poly, inside, intersect):
        out = []
        for i, cur in enumerate(poly):
            prv = poly[i - 1]
            if inside(cur):
                if not inside(prv):
                    out.append(intersect(prv, cur))
                out.append(cur)
            elif inside(prv):
                out.append(intersect(prv, cur))
        return out

    overlaps = {}
    for b in TOWN["buildings"]:
        centre = _centroid(b["pts"])
        if _dist(centre, HOME) > 80:
            continue
        poly = [tuple(p) for p in b["pts"]]
        for inside, intersect in [
            (lambda p: p[0] >= x0, lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]))),
            (lambda p: p[0] <= x1, lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / (b[0] - a[0]))),
            (lambda p: p[1] >= y0, lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / (b[1] - a[1]), y0)),
            (lambda p: p[1] <= y1, lambda a, b: (a[0] + (b[0] - a[0]) * (y1 - a[1]) / (b[1] - a[1]), y1)),
        ]:
            poly = clip(poly, inside, intersect)
            if not poly:
                break
        if len(poly) >= 3:
            area = abs(sum(poly[i][0] * poly[i - 1][1] - poly[i - 1][0] * poly[i][1]
                           for i in range(len(poly)))) / 2
            if area > 0.5:
                overlaps[b["id"]] = round(area, 1)
    assert not overlaps, f"1205 lot overlaps buildings: {overlaps}"


@pytest.mark.xfail(strict=True, reason="QA 2026-12-17: redrock landmark anchor is the Lee St lot centre, 241 m from the redrock POI")
def test_redrock_landmark_anchor_matches_redrock_poi():
    poi = POIS["redrock"]
    assert _dist(tuple(_landmark("redrock")["anchor"]), (poi["x"], poi["y"])) < 50


@pytest.mark.xfail(strict=True, reason="QA 2026-12-17: guide ends at 'morning' after claiming 1205; no church/strip Day-2/3 steps")
def test_guide_covers_church_and_strip_legs():
    src = (ROOT / "web/guided_start.js").read_text()
    step_ids = re.findall(r"\{\s*id:\s*'(\w+)'", src.split("GUIDE_HINTS")[0])
    assert "church" in step_ids and "strip" in step_ids


def _vehicle(name):
    src = (ROOT / "web/game.js").read_text()
    m = re.search(name + r":\s*\{[^}]*maxV:\s*([\d.]+),\s*accel:\s*([\d.]+),[^}]*drag:\s*([\d.]+)", src)
    assert m, f"vehicle {name} not parsed from web/game.js"
    max_v, accel, drag = (float(g) for g in m.groups())
    return min(accel / drag, 1.25 * max_v)  # flat cruise, pacing-audit formula


@pytest.mark.xfail(strict=True, reason="QA 2026-12-17: bike cruise 7.43 m/s is slower than skate cruise 10 m/s, so the Day-2 vehicle tier is a downgrade")
def test_bike_tier_is_faster_than_skate():
    assert _vehicle("bike") > _vehicle("skate")


@pytest.mark.xfail(strict=True, reason="QA 2026-12-17: even crow-flies 1205->church round trip at bike cruise exceeds the 210 s Day-2-4 cycle; road route is 1218 m each way")
def test_church_round_trip_fits_bike_day():
    centre = _centroid(BUILDINGS[CHURCH_ID]["pts"])
    round_trip_s = 2 * _dist(HOME, centre) / _vehicle("bike")
    assert round_trip_s < 210
