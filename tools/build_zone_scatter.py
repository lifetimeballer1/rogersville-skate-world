"""Lane 2 — Layout A zone density + scatter generator.

Deterministic scatter placements along the actual town.json roads
(read-only, never edited), offset to the verge, one spacing band and
hard cap per Layout A zone. New assets only: every modelId must be a
modeled GLB in models/manifest.json; ref-only ids spawn nothing.

Guards (AGENTS.md + Layout A plan):
  >8 m from road centreline (offset 9-14 m) AND centre clears EVERY road
  ribbon by >=1.25 m (widths mirror web/loot_places.js ROAD_W, US-72 17 m;
  offsetting from one road used to land props on crossing/parallel roads),
  >11 m from building
  footprints, outside water polygons, 30 m clear of 1295 spawn and
  1205 home, 15 m clear of the guided 1295->1205 route, pairwise
  spacing >= 6 m. Confidence: estimated (seeded dressing, not surveyed).

Regenerate: python3 tools/build_zone_scatter.py
Output: data/game/zone_scatter.json
"""
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = "layout-a-lane2-v1"
SPAWN_1295 = (26, -630)
HOME_1205 = (150, -685)
MIN_PAIRWISE_M = 6.0

# Mirrors web/zone_scatter.js ZONES (test_zone_scatter.py pins the match).
ZONES = {
    "homestead": {"spacing": (25, 60), "cap": 180, "pool": [
        ("base-fence", 3), ("base-gate", 1), ("base-garden-plot", 2),
        ("loot-crate", 3), ("loot-toolbox", 2), ("bicycle", 1)]},
    "farm-belt": {"spacing": (20, 50), "cap": 160, "pool": [
        ("base-garden-plot", 2), ("base-fence", 2), ("loot-crate", 3),
        ("loot-fuelcan", 2), ("item-wood", 2), ("bicycle", 1)]},
    "strip-downtown": {"spacing": (8, 15), "cap": 260, "pool": [
        ("loot-crate", 4), ("loot-duffel", 3), ("loot-fridge", 1),
        ("prop-quarantine-barricade", 2), ("prop-burned-car", 1),
        ("bicycle", 2), ("prop-town-sign", 1)]},
    "lake-shallows": {"spacing": (20, 50), "cap": 120, "pool": [
        ("loot-crate", 3), ("loot-duffel", 2), ("loot-fuelcan", 2),
        ("bicycle", 1), ("base-campfire", 1)]},
    "north-woods": {"spacing": (25, 60), "cap": 180, "pool": [
        ("loot-crate", 3), ("loot-toolbox", 2), ("item-wood", 3),
        ("prop-quarantine-barricade", 1), ("base-barricade", 1)]},
}
REF_ONLY = {
    "auto-parts-store", "bluebird-fuel-and-mart", "broken-span-bridge",
    "casa-rosita", "cemetery-gate", "corner-pocket-billiards",
    "creekbank-winery", "farmhouse", "hearthstone-pizza", "hometown-fuel",
    "north-gate-checkpoint", "route-72-grill", "shoals-family-dental",
    "sports-complex-fieldhouse", "town-hall",
}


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


def rand01(*parts):
    h = hashlib.sha256(":".join([SEED, *map(str, parts)]).encode()).hexdigest()
    return int(h[:12], 16) / float(1 << 48)


def pick(pool, r):
    total = sum(w for _, w in pool)
    acc = 0.0
    for model_id, w in pool:
        acc += w / total
        if r <= acc:
            return model_id
    return pool[-1][0]


def dist_seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    len2 = dx * dx + dy * dy
    t = 0.0 if not len2 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / len2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


ROAD_W = {"motorway": 14, "trunk": 12, "primary": 11, "secondary": 9,
          "tertiary": 7.5, "residential": 6.5, "living_street": 5,
          "service": 4, "unclassified": 6, "track": 3.5, "path": 2.5,
          "footway": 2}


def road_half_width(road):
    toks = [t for t in ''.join(
        c if c.isalnum() else ' ' for c in (road.get("name") or "").lower()
    ).split() if t]
    if "72" in toks and ("us" in toks or "united" in toks):
        return 17 / 2
    return ROAD_W.get(road.get("highway"), 6) / 2


def point_in_poly(px, py, pts):
    inside = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > py) != (by > py):
            if px < (bx - ax) * (py - ay) / (by - ay) + ax:
                inside = not inside
    return inside


class Grid:
    """Uniform grid index for clearance queries."""

    def __init__(self, cell):
        self.cell = cell
        self.cells = {}

    def add(self, x, y, item):
        self.cells.setdefault((int(x // self.cell), int(y // self.cell)), []).append(item)

    def near(self, x, y, radius):
        c = int(radius // self.cell) + 1
        cx, cy = int(x // self.cell), int(y // self.cell)
        for i in range(cx - c, cx + c + 1):
            for j in range(cy - c, cy + c + 1):
                yield from self.cells.get((i, j), [])


def main():
    town = json.loads((ROOT / "town.json").read_text())
    manifest = json.loads((ROOT / "models/manifest.json").read_text())
    modeled = {m["id"] for m in manifest["models"]}
    for zone, cfg in ZONES.items():
        for model_id, _ in cfg["pool"]:
            assert model_id in modeled, f"{zone}: {model_id} not modeled"
            assert model_id not in REF_ONLY, f"{zone}: {model_id} ref-only"

    building_grid = Grid(40)
    for b in town["buildings"]:
        pts = b.get("pts") or []
        if not pts:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        building_grid.add(sum(xs) / len(xs), sum(ys) / len(ys), pts)
    water = []
    for w in town.get("water", []):
        pts = w.get("pts") if isinstance(w, dict) else w
        if pts and len(pts) >= 3:
            water.append(pts)
    water_grid = Grid(200)
    for pts in water:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        water_grid.add(sum(xs) / len(xs), sum(ys) / len(ys), pts)

    road_grid = Grid(40)
    for r in town["roads"]:
        pts = r.get("pts") or []
        half = road_half_width(r)
        for a, b in zip(pts, pts[1:]):
            # index along the segment so long rural segments are found
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) // 30))
            for i in range(n + 1):
                road_grid.add(a[0] + (b[0] - a[0]) * i / n,
                              a[1] + (b[1] - a[1]) * i / n, (a, b, half))

    def clear(x, y):
        for a, b, half in road_grid.near(x, y, 60):
            if dist_seg(x, y, *a, *b) <= half + 1.25:
                return False
        if math.hypot(x - SPAWN_1295[0], y - SPAWN_1295[1]) < 30:
            return False
        if math.hypot(x - HOME_1205[0], y - HOME_1205[1]) < 30:
            return False
        if dist_seg(x, y, *SPAWN_1295, *HOME_1205) < 15:
            return False
        for pts in building_grid.near(x, y, 60):
            if point_in_poly(x, y, pts):
                return False
            if min(dist_seg(x, y, *a, *b) for a, b in zip(pts, pts[1:] + pts[:1])) <= 11:
                return False
        for pts in water_grid.near(x, y, 400):
            if point_in_poly(x, y, pts):
                return False
        return True

    # Candidate slots along every road, spaced by the zone band. Roads are
    # visited in a seeded order so caps fill evenly across a zone instead
    # of saturating whichever road comes first in town.json.
    roads = [r for r in town["roads"] if len(r.get("pts") or []) >= 2]
    roads.sort(key=lambda r: rand01("road", r.get("name", ""), r["pts"][0]))
    candidates = []
    for ri, road in enumerate(roads):
        pts = road["pts"]
        carry = 0.0
        step_i = 0
        for a, b in zip(pts, pts[1:]):
            seg_len = math.hypot(b[0] - a[0], b[1] - a[1])
            if seg_len < 1:
                continue
            ux, uy = (b[0] - a[0]) / seg_len, (b[1] - a[1]) / seg_len
            d = carry
            while d < seg_len:
                x, y = a[0] + ux * d, a[1] + uy * d
                zone = zone_for(x, y)
                lo, hi = ZONES[zone]["spacing"]
                spacing = lo + rand01("spacing", ri, step_i) * (hi - lo)
                side = 1 if rand01("side", ri, step_i) < 0.5 else -1
                offset = 9 + rand01("offset", ri, step_i) * 5  # 9-14 m verge
                px, py = x - uy * side * offset, y + ux * side * offset
                candidates.append({
                    "zone": zone, "anchor": [round(px, 1), round(py, 1)],
                    "yaw_deg": round(math.degrees(math.atan2(uy, ux)), 1),
                    "road": road.get("name") or "unnamed",
                    "seed_key": (ri, step_i),
                })
                step_i += 1
                d += spacing
            carry = d - seg_len

    # Layout A corridor bias: caps fill near the playable corridor
    # (1295 -> 1205 -> church -> strip/downtown landmarks) first, with
    # seeded spread beyond it, instead of saturating far-flung roads.
    corridor = [SPAWN_1295, HOME_1205, (1110, -1750), (2196, -2446),
                (2352, -2518), (2521, -2623), (2005, -2435)]
    def priority(cand):
        x, y = cand["anchor"]
        d = min(dist_seg(x, y, *a, *b) for a, b in zip(corridor, corridor[1:]))
        return rand01("priority", *cand["seed_key"]) + min(d, 4000) / 2000
    candidates.sort(key=priority)

    counts = Counter()
    placed_grid = Grid(10)
    placements = []
    for cand in candidates:
        zone = cand["zone"]
        if counts[zone] >= ZONES[zone]["cap"]:
            continue
        x, y = cand["anchor"]
        if zone_for(x, y) != zone:  # offset crossed a zone boundary
            continue
        if any(math.hypot(x - qx, y - qy) < MIN_PAIRWISE_M
               for qx, qy in placed_grid.near(x, y, MIN_PAIRWISE_M)):
            continue
        if not clear(x, y):
            continue
        model_id = pick(ZONES[zone]["pool"], rand01("model", *cand["seed_key"]))
        placements.append({
            "id": f"scatter-{zone}-{counts[zone]:03d}",
            "zone": zone, "modelId": model_id,
            "anchor": cand["anchor"], "yaw_deg": cand["yaw_deg"],
            "road": cand["road"], "confidence": "estimated",
            "source": "seeded road-frontage scatter (town.json roads, read-only)",
        })
        placed_grid.add(x, y, (x, y))
        counts[zone] += 1

    placements.sort(key=lambda p: (p["zone"], p["id"]))
    doc = {
        "version": 1, "layout": "A", "lane": 2, "seed": SEED,
        "frame": "town.json scene metres",
        "roads": "actual Rogersville roads, read-only exact from town.json",
        "rule": "new assets only; ref-only ids spawn nothing",
        "guards": {"roadClearM": 8, "roadRibbonClearM": 1.25, "buildingClearM": 11,
                   "spawnHomeClearM": 30, "guidedRouteClearM": 15,
                   "minPairwiseM": MIN_PAIRWISE_M},
        "zones": [{"id": z, "propSpacingM": list(cfg["spacing"]),
                   "cap": cfg["cap"],
                   "pool": [m for m, _ in cfg["pool"]]}
                  for z, cfg in ZONES.items()],
        "summary": dict(counts),
        "placements": placements,
    }
    out = ROOT / "data/game/zone_scatter.json"
    out.write_text(json.dumps(doc, indent=1) + "\n")
    print(len(placements), dict(counts))


if __name__ == "__main__":
    main()
