"""Lane 2 Layout A zone density + scatter data guards.

New assets only, zone caps/spacing bands honoured, keep-clear around
1295/1205 and the guided route, pairwise spacing, and the JS/Python
zone tables must not drift apart.
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = json.loads((ROOT / "data/game/zone_scatter.json").read_text())
MANIFEST = json.loads((ROOT / "models/manifest.json").read_text())
MODELED = {m["id"] for m in MANIFEST["models"]}
REF_ONLY = {
    "auto-parts-store", "bluebird-fuel-and-mart", "broken-span-bridge",
    "casa-rosita", "cemetery-gate", "corner-pocket-billiards",
    "creekbank-winery", "farmhouse", "hearthstone-pizza", "hometown-fuel",
    "north-gate-checkpoint", "route-72-grill", "shoals-family-dental",
    "sports-complex-fieldhouse", "town-hall",
}
ZONES = {z["id"]: z for z in DOC["zones"]}


def zone_for(x, y):
    if x > 3800:
        return "lake-shallows"
    if -1200 < y <= 0 and x < 1800:
        return "homestead"
    if y > 0:
        return "north-woods"
    if y > -2100:
        return "farm-belt"
    return "strip-downtown"


def test_five_layout_a_zones_with_density_bands_and_caps():
    assert list(ZONES) == ["homestead", "farm-belt", "strip-downtown",
                           "lake-shallows", "north-woods"]
    assert ZONES["strip-downtown"]["propSpacingM"] == [8, 15]  # densest
    assert ZONES["homestead"]["propSpacingM"] == [25, 60]
    for z in ZONES.values():
        assert 0 < z["cap"] <= 300
        assert DOC["summary"][z["id"]] <= z["cap"]
        assert DOC["summary"][z["id"]] > 50  # present, not token


def test_new_assets_only_no_ref_only():
    for p in DOC["placements"]:
        assert p["modelId"] in MODELED, p
        assert p["modelId"] not in REF_ONLY, p
        assert p["modelId"] in ZONES[p["zone"]]["pool"], p
    for z in ZONES.values():
        assert set(z["pool"]) <= MODELED
        assert not set(z["pool"]) & REF_ONLY


def test_zone_assignment_and_unique_ids():
    ids = [p["id"] for p in DOC["placements"]]
    assert len(ids) == len(set(ids))
    for p in DOC["placements"]:
        assert zone_for(*p["anchor"]) == p["zone"], p
        assert p["confidence"] == "estimated"


def test_keep_clear_spawn_home_and_guided_route():
    def dist_seg(px, py, ax, ay, bx, by):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

    for p in DOC["placements"]:
        x, y = p["anchor"]
        assert math.hypot(x - 26, y + 630) >= 30, p      # 1295 spawn
        assert math.hypot(x - 150, y + 685) >= 30, p     # 1205 home
        assert dist_seg(x, y, 26, -630, 150, -685) >= 15, p


def test_pairwise_spacing():
    pts = [p["anchor"] for p in DOC["placements"]]
    grid = {}
    for x, y in pts:
        cell = (int(x // 6), int(y // 6))
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):
                for qx, qy in grid.get((i, j), []):
                    assert math.hypot(x - qx, y - qy) >= 6.0
        grid.setdefault(cell, []).append((x, y))


def test_js_and_python_zone_tables_match():
    js = (ROOT / "web/zone_scatter.js").read_text()
    py = (ROOT / "tools/build_zone_scatter.py").read_text()
    for zone_id, z in ZONES.items():
        assert f"id: '{zone_id}'" in js
        assert f'"{zone_id}"' in py
        lo, hi = z["propSpacingM"]
        assert f"propSpacingM: [{lo}, {hi}]" in js
        assert f"cap: {z['cap']}" in js
        for model_id in z["pool"]:
            assert f"'{model_id}'" in js
            assert f'"{model_id}"' in py
    for ref in REF_ONLY:
        assert ref in js and ref in py
    assert not re.search(r"old|kenney|procedural", json.dumps(DOC["zones"]).lower())
