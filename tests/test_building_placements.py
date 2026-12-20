"""Placement rows for the wave-2 buildings (town-hall, survivor-camp, farmhouse)."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OVERRIDES = ROOT / "data" / "game" / "building_overrides.json"
TOWN = ROOT / "town.json"
MODEL_PACK = ROOT / "web" / "model_pack.js"
SPECS = ROOT / "models" / "specs"

EXPECTED = {
    "town-hall": {"footprint": [20.1, 14.4], "old": "osm/way/454893077"},
    "survivor-camp": {"footprint": [14, 12], "old": None},
    "farmhouse": {"footprint": [13, 11], "old": "osm/way/648215737"},
}


def _rows():
    data = json.loads(OVERRIDES.read_text(encoding="utf-8"))
    return {b["id"]: b for b in data["buildings"]}


def _spec_size(name):
    text = (SPECS / f"{name}.md").read_text(encoding="utf-8")
    m = re.search(r"Size \(W × D × H\):\*\*\s*([\d.]+)\s*×\s*([\d.]+)\s*×\s*([\d.]+)\s*m", text)
    assert m, f"{name}.md has no Size header"
    return [float(m.group(1)), float(m.group(2))]


def _local(row, x, y):
    yaw = math.radians(row["yaw"])
    ax, ay = row["anchor"]
    dx, dy = x - ax, y - ay
    return dx * math.cos(yaw) + dy * math.sin(yaw), dx * math.sin(yaw) - dy * math.cos(yaw)


def _clear_hits(row, buildings):
    hw = row["clear"][0] / 2 + row.get("pad", 0)
    hd = row["clear"][1] / 2 + row.get("pad", 0)
    if hw <= 0 or hd <= 0:
        return []
    hits = []
    for b in buildings:
        pts = b["pts"]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        for px, py in list(pts) + [(cx, cy)]:
            lx, lz = _local(row, px, py)
            if abs(lx) <= hw and abs(lz) <= hd:
                hits.append(b["id"])
                break
    return hits


def test_wave2_placement_rows_match_specs():
    rows = _rows()
    for name, want in EXPECTED.items():
        assert name in rows, f"missing placement row {name}"
        row = rows[name]
        assert row["footprint"] == want["footprint"]
        assert row["footprint"] == _spec_size(name)
        assert row["old"] == want["old"]
        assert row["collide"] is True
        assert len(row["anchor"]) == 2 and all(math.isfinite(v) for v in row["anchor"])


def test_wave2_buildings_stay_out_of_model_ids():
    src = MODEL_PACK.read_text(encoding="utf-8")
    block = src[src.index("export const MODEL_IDS"):src.index("const SAFE_ID")]
    for name in EXPECTED:
        assert f"'{name}'" not in block, f"{name} must load through building_overrides, not MODEL_IDS"


def test_clear_boxes_cover_only_their_old_building():
    town = json.loads(TOWN.read_text(encoding="utf-8"))
    buildings = town["buildings"]
    by_id = {b["id"]: b for b in buildings}
    rows = _rows()
    for name in ("town-hall", "farmhouse"):
        row = rows[name]
        old = row["old"]
        assert old in by_id
        hits = _clear_hits(row, buildings)
        assert hits == [old], f"{name} clear box hits {hits}, expected only {old}"
        hw = row["clear"][0] / 2 + row.get("pad", 0)
        hd = row["clear"][1] / 2 + row.get("pad", 0)
        for px, py in by_id[old]["pts"]:
            lx, lz = _local(row, px, py)
            assert abs(lx) <= hw and abs(lz) <= hd, f"{name} clear box misses old vertex ({px}, {py})"


def test_survivor_camp_new_slot_is_clear_and_faces_road():
    town = json.loads(TOWN.read_text(encoding="utf-8"))
    row = _rows()["survivor-camp"]
    assert row["clear"] == [0, 0]
    assert row.get("pad", 0) == 0
    assert row["name"]
    hw, hd = row["footprint"][0] / 2, row["footprint"][1] / 2
    nearest = math.inf
    for b in town["buildings"]:
        for px, py in b["pts"]:
            lx, lz = _local(row, px, py)
            ox = max(abs(lx) - hw, 0)
            oz = max(abs(lz) - hd, 0)
            nearest = min(nearest, math.hypot(ox, oz))
    assert nearest > 10, f"survivor-camp footprint is {nearest:.1f} m from a building"
    ax, ay = row["anchor"]
    yaw = math.radians(row["yaw"])
    front = (-math.sin(yaw), math.cos(yaw))
    best = None
    for road in town["roads"]:
        pts = road["pts"]
        for i in range(len(pts) - 1):
            ax0, ay0 = pts[i]
            bx, by = pts[i + 1]
            dx, dy = bx - ax0, by - ay0
            denom = dx * dx + dy * dy
            t = 0 if denom == 0 else max(0, min(1, ((ax - ax0) * dx + (ay - ay0) * dy) / denom))
            qx, qy = ax0 + t * dx, ay0 + t * dy
            d = math.hypot(ax - qx, ay - qy)
            if best is None or d < best[0]:
                best = (d, road.get("name"), qx, qy)
    dist, road_name, qx, qy = best
    assert 10 <= dist <= 35, f"survivor-camp is {dist:.1f} m from {road_name}"
    dot = (front[0] * (qx - ax) + front[1] * (qy - ay)) / dist
    assert dot > 0.9, f"survivor-camp gate faces {dot:.2f} away from {road_name}"
