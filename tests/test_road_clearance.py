"""Road-clearance guards (2026-12-18): no building in the road, no scatter
on asphalt. Born from Tension finding the First Light church sitting in
Turner Lane past the curve on the drive to town.

Rules:
- Layout/override footprints (effective dims capped at 40 m, because giant
  snapped OSM bboxes overstate L-shaped buildings) must not overlap a
  named-road ribbon (widths mirror web/loot_places.js ROAD_W, US-72 17 m).
  Unnamed/service roads are exempt (driveways legitimately cross them).
- LEGACY_OVERLAPS below are pre-existing real-building placements whose
  rotated bbox grazes a ribbon; they are documented exemptions, and the
  list may only shrink. The church is NOT exempt: it was moved.
- Every zone-scatter centre clears every road ribbon by > 1.25 m.
"""
import json
import math
import pathlib
from collections import defaultdict

R = pathlib.Path(__file__).resolve().parents[1]
TOWN = json.loads((R / "town.json").read_text())
CORRIDOR = json.loads((R / "data/game/layout_corridor.json").read_text())
OVERRIDES = json.loads((R / "data/game/building_overrides.json").read_text())
SCATTER = json.loads((R / "data/game/zone_scatter.json").read_text())

ROAD_W = {"motorway": 14, "trunk": 12, "primary": 11, "secondary": 9,
          "tertiary": 7.5, "residential": 6.5, "living_street": 5,
          "service": 4, "unclassified": 6, "track": 3.5, "path": 2.5,
          "footway": 2}
FOOTPRINT_CAP_M = 40

# Pre-existing grazes (2026-12-18 census, cap 40). Shrink-only.
LEGACY_OVERLAPS = {
    "glb/authored/swwest-ne-house",  # garage-shed vs US-72
    "osm/way/1545420888", "osm/way/642668745", "osm/way/642668795",
    "osm/way/642668949", "osm/way/642668977", "osm/way/642668988",
    "osm/way/642669344", "osm/way/642669448", "osm/way/642669449",
    "osm/way/642670849", "osm/way/645812800", "osm/way/645812814",
    "osm/way/645812819", "osm/way/646079215", "osm/way/647454713",
    "osm/way/647458939", "osm/way/647459451", "osm/way/647459458",
    "osm/way/647459460", "osm/way/647459504", "osm/way/647459556",
    "osm/way/649229517", "osm/way/650373258", "osm/way/652391112",
}


def _half(road):
    toks = "".join(c if c.isalnum() else " "
                   for c in (road.get("name") or "").lower()).split()
    if "72" in toks and ("us" in toks or "united" in toks):
        return 8.5
    return ROAD_W.get(road.get("highway"), 6) / 2


def _grid(named_only):
    grid = defaultdict(list)
    roads = [r for r in TOWN["roads"] if r.get("pts")
             and (not named_only or (r.get("name")
                                     and r.get("highway") != "service"))]
    for ri, road in enumerate(roads):
        half = _half(road)
        for si, (a, b) in enumerate(zip(road["pts"], road["pts"][1:])):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) // 30))
            for i in range(n + 1):
                x = a[0] + (b[0] - a[0]) * i / n
                y = a[1] + (b[1] - a[1]) * i / n
                grid[(int(x // 40), int(y // 40))].append(
                    (ri, si, a, b, half, road.get("name") or "unnamed"))
    return grid


def _near(grid, x, y, radius):
    seen = set()
    for i in range(int((x - radius) // 40), int((x + radius) // 40) + 1):
        for j in range(int((y - radius) // 40), int((y + radius) // 40) + 1):
            for item in grid.get((i, j), []):
                if (item[0], item[1]) in seen:
                    continue
                seen.add((item[0], item[1]))
                yield item


def _seg_dist(px, py, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    l2 = vx * vx + vy * vy
    u = 0 if not l2 else max(0.0, min(1.0, ((px - a[0]) * vx
                                            + (py - a[1]) * vy) / l2))
    return math.hypot(px - a[0] - u * vx, py - a[1] - u * vy)


def _corners(cx, cy, w, d, yaw_deg):
    th = math.radians(yaw_deg)
    c, s = math.cos(th), math.sin(th)
    return [(cx + lx * c + lz * s, cy - (-lx * s + lz * c))
            for lx, lz in ((-w / 2, -d / 2), (w / 2, -d / 2),
                           (w / 2, d / 2), (-w / 2, d / 2))]


def _seg_seg(p1, p2, p3, p4):
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if orient(p1, p2, p3) * orient(p1, p2, p4) < 0 and \
            orient(p3, p4, p1) * orient(p3, p4, p2) < 0:
        return 0.0
    return min(_seg_dist(p1[0], p1[1], p3, p4),
               _seg_dist(p2[0], p2[1], p3, p4),
               _seg_dist(p3[0], p3[1], p1, p2),
               _seg_dist(p4[0], p4[1], p1, p2))


def _rect_seg_dist(corners, a, b):
    def inside(p):
        signs = [(corners[(i + 1) % 4][0] - corners[i][0]) * (p[1] - corners[i][1])
                 - (corners[(i + 1) % 4][1] - corners[i][1]) * (p[0] - corners[i][0])
                 for i in range(4)]
        return all(v >= 0 for v in signs) or all(v <= 0 for v in signs)
    if inside(a) or inside(b):
        return 0.0
    return min(_seg_seg(corners[i], corners[(i + 1) % 4], a, b)
               for i in range(4))


def _overlaps(items):
    grid = _grid(named_only=True)
    bad = {}
    for p in items:
        w = min(p["footprint"][0], FOOTPRINT_CAP_M)
        d = min(p["footprint"][1], FOOTPRINT_CAP_M)
        corners = _corners(p["anchor"][0], p["anchor"][1], w, d,
                           p.get("yaw", 0))
        radius = math.hypot(w, d) / 2 + 12
        for _, _, a, b, half, name in _near(grid, p["anchor"][0],
                                            p["anchor"][1], radius):
            if _rect_seg_dist(corners, a, b) < half:
                bad[p["id"]] = name
                break
    return bad


def test_layout_footprints_clear_named_roads():
    bad = _overlaps(CORRIDOR["placements"])
    new = {k: v for k, v in bad.items() if k not in LEGACY_OVERLAPS}
    assert not new, f"placements overlapping named roads: {new}"
    stale = LEGACY_OVERLAPS - set(bad)
    assert not stale, f"legacy exemptions no longer overlapping, remove: {stale}"


def test_override_footprints_clear_named_roads():
    assert not _overlaps(OVERRIDES["buildings"])


def test_church_is_out_of_turner_lane():
    church = next(p for p in CORRIDOR["placements"]
                  if p["id"] == "glb/authored/umc-51-turner-lindsey")
    assert church["anchor"] == [1065, -1091]
    assert church["id"] not in _overlaps([church])
    boxes = CORRIDOR.get("mapClearBoxes") or []
    assert any(b["id"] == "umc-51-old-mass" for b in boxes), \
        "old Blender mass in the road needs its clear-only box"


def test_scatter_centres_clear_every_ribbon():
    grid = _grid(named_only=False)
    bad = []
    for p in SCATTER["placements"]:
        x, y = p["anchor"]
        for _, _, a, b, half, name in _near(grid, x, y, 30):
            if _seg_dist(x, y, a, b) <= half + 1.25:
                bad.append((p["id"], p["modelId"], p["anchor"], name))
                break
    assert not bad, f"scatter on/near asphalt: {bad[:10]} ({len(bad)})"
    assert len(SCATTER["placements"]) == 900
