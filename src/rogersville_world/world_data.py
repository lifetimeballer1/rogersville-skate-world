"""Load, validate and clip the Rogersville world data (data/world/).

The map is data first: every road, driveway, building, business, tree, fence,
pole and sign is a record with a source and a confidence, and both the Blender
world and the web build read the same records through this module.

Rules (data/world/README.md):

* every record has ``id``, ``kind``, ``src`` (ids from data/sources.json) and
  ``conf`` in :data:`CONF_LEVELS`;
* ``unknown`` records carry what is missing, never a guessed value;
* hand fixes live in ``overrides.json`` and are applied here, last.

Coordinates: collections are in the project UTM frame (EPSG:26916, metres
relative to the project origin, see :mod:`rogersville_world.geo`); a collection
may instead declare ``"crs": "EPSG:4326"`` and keep source lon/lat.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from . import geo

CONF_LEVELS = ("measured", "seen", "estimated", "unknown")
COLLECTIONS = (
    "town_limits", "roads", "driveways", "buildings", "businesses",
    "water", "trees", "props", "lots",
)


class WorldDataError(ValueError):
    """A world data file is missing, malformed, or cites a source we do not allow."""


def load_json(path: Path) -> dict:
    if not path.exists():
        raise WorldDataError(f"world data file missing: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise WorldDataError(f"{path.name}: not valid JSON ({exc})") from exc


def load_sources(root: Path) -> dict[str, dict]:
    """The allowed sources, by id (data/sources.json)."""
    doc = load_json(root / "data" / "sources.json")
    return {s["id"]: s for s in doc.get("sources", []) if "id" in s}


def _check_record(record: dict, name: str, source_ids: dict[str, dict]) -> list[str]:
    problems: list[str] = []
    rid = record.get("id") or "<no id>"
    conf = record.get("conf")
    if not record.get("id"):
        problems.append(f"{name}: record without an id")
    if record.get("kind") is None:
        problems.append(f"{name}:{rid}: no kind")
    if conf not in CONF_LEVELS:
        problems.append(f"{name}:{rid}: conf must be one of {CONF_LEVELS}, got {conf!r}")
    src = record.get("src") or []
    if not isinstance(src, list):
        problems.append(f"{name}:{rid}: src must be a list")
        src = []
    for s in src:
        if s not in source_ids:
            problems.append(f"{name}:{rid}: source {s!r} is not in data/sources.json")
    if conf != "unknown" and not src:
        problems.append(f"{name}:{rid}: conf={conf} needs at least one source")
    if conf == "unknown" and not record.get("unknown"):
        problems.append(f"{name}:{rid}: conf=unknown must say what is missing")
    return problems


def validate_collection(doc: dict, name: str, source_ids: dict[str, dict]) -> None:
    """Raise WorldDataError listing every problem in one collection document."""
    records = doc.get("records")
    if records is None:
        raise WorldDataError(f"{name}: no 'records' list")
    problems: list[str] = []
    for record in records:
        problems.extend(_check_record(record, name, source_ids))
    if problems:
        raise WorldDataError("\n".join(problems))


def apply_overrides(records: list[dict], items: list[dict], name: str) -> tuple[list[dict], list[str]]:
    """Apply hand fixes (overrides.json) to records; return (records, unmatched ids)."""
    by_id = {r.get("id"): r for r in records}
    unmatched: list[str] = []
    for item in items:
        target = item.get("target", "")
        collection, _, rid = target.partition("/")
        if collection != name:
            continue
        record = by_id.get(rid)
        if record is None:
            unmatched.append(target)
            continue
        field = item.get("field")
        if not field:
            continue
        if "value" in item:
            record[field] = item["value"]
        record.setdefault("overrides", []).append(item)
        if item.get("conf") in CONF_LEVELS and item["conf"] != record.get("conf"):
            record.setdefault("field_conf", {})[field] = item["conf"]
    return records, unmatched


def load_overrides(root: Path, source_ids: dict[str, dict]) -> tuple[list[dict], list[str]]:
    """Hand fixes, validated. Returns (items, problems)."""
    doc = load_json(root / "data" / "world" / "overrides.json")
    items = doc.get("items", [])
    problems: list[str] = []
    for item in items:
        if not item.get("target") or "/" not in item.get("target", ""):
            problems.append(f"override without a collection/id target: {item!r}")
            continue
        conf = item.get("conf")
        if conf not in CONF_LEVELS:
            problems.append(f"override {item['target']}: conf must be one of {CONF_LEVELS}")
        for s in item.get("src") or []:
            if s not in source_ids:
                problems.append(f"override {item['target']}: source {s!r} is not allowed")
        if conf == "seen" and not item.get("photo"):
            problems.append(f"override {item['target']}: conf=seen needs a photo path")
    return items, problems


def load_world(root: Path, names: tuple[str, ...] = COLLECTIONS) -> dict[str, dict]:
    """Load every present collection, validate it, apply overrides.

    Returns {name: {"crs": ..., "records": [...]}}. A collection that does not
    exist yet is skipped (the generator may not have run), but one that exists
    and breaks a rule raises.
    """
    root = Path(root)
    source_ids = load_sources(root)
    items, problems = load_overrides(root, source_ids)
    if problems:
        raise WorldDataError("\n".join(problems))
    world: dict[str, dict] = {}
    unmatched: list[str] = []
    for name in names:
        path = root / "data" / "world" / f"{name}.json"
        if not path.exists():
            continue
        doc = load_json(path)
        crs = doc.get("crs")
        if crs not in ("EPSG:26916", "EPSG:4326"):
            raise WorldDataError(f"{name}: crs must be EPSG:26916 or EPSG:4326, got {crs!r}")
        validate_collection(doc, name, source_ids)
        records, missing = apply_overrides(doc.get("records", []), items, name)
        unmatched.extend(missing)
        world[name] = {"crs": crs, "records": records}
    if unmatched:
        raise WorldDataError(
            "overrides name records that do not exist: " + ", ".join(sorted(unmatched))
        )
    return world


# --- points, polygons and the town corridor (replaces the hand-drawn rect) --

def record_xy(record: dict) -> tuple[float, float] | None:
    """A record's position in the UTM project frame, whatever it was stored in."""
    if record.get("xy"):
        return (float(record["xy"][0]), float(record["xy"][1]))
    if isinstance(record.get("lat"), (int, float)) and isinstance(record.get("lon"), (int, float)):
        return geo.utm_project(float(record["lat"]), float(record["lon"]))
    geom = record.get("geom") or []
    if geom:
        xs = [p[0] for p in geom]
        ys = [p[1] for p in geom]
        return (sum(xs) / len(xs), sum(ys) / len(ys))
    return None


def point_in_polygon(x: float, y: float, ring: list[tuple[float, float]]) -> bool:
    """Ray casting; ring is a closed or open list of (x, y) without the hole handling."""
    inside = False
    n = len(ring)
    for i in range(n):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % n]
        if (y0 > y) != (y1 > y):
            t = (y - y0) / (y1 - y0)
            if x0 + t * (x1 - x0) > x:
                inside = not inside
    return inside


def distance_to_polyline(x: float, y: float, pts: list[tuple[float, float]]) -> float:
    best = math.inf
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        seg = dx * dx + dy * dy
        if seg <= 1e-12:
            d = math.hypot(x - x0, y - y0)
        else:
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / seg))
            d = math.hypot(x - (x0 + t * dx), y - (y0 + t * dy))
        best = min(best, d)
    return best


def _name_matches(wanted: str, name: str) -> bool:
    """True when every word of the wanted road name appears in the OSM name.

    Tolerates the spelling differences between the scope list and OSM
    ("Lauderdale County 92" vs "Lauderdale County Road 92", "Alabama 207" vs
    "Alabama State Route 207") without matching a different road: every word,
    the route numbers included, must appear as a whole word.
    """
    tokens = [t for t in wanted.lower().replace("-", " ").split() if len(t) >= 2]
    if not tokens:
        return False
    words = set(name.lower().replace("-", " ").split())
    return all(t in words for t in tokens)


class TownCorridor:
    """The Census town polygon plus a buffered corridor along the roads in scope.

    Replaces ``FOCUS_RECT``: a point is in scope when it is inside the Census
    place polygon (GEOID 0166216) or within a listed road's buffer. Coordinates
    are the UTM project frame.
    """

    def __init__(self, rings: list[list[tuple[float, float]]],
                 roads: list[tuple[list[tuple[float, float]], float]]) -> None:
        self.rings = rings
        self.roads = roads

    @classmethod
    def load(cls, root: Path, osm_roads: list[dict] | None = None) -> "TownCorridor":
        """Build from data/world/town.json + the Census geojson + OSM road lines.

        osm_roads: [{"name": ..., "coords": [[lat, lon], ...]}] (raw OSM order).
        """
        town = load_json(Path(root) / "data" / "world" / "town.json")
        rings: list[list[tuple[float, float]]] = []
        limits_file = town.get("place", {}).get("limits_file")
        if limits_file:
            geo_doc = load_json(Path(root) / limits_file)
            rings = _rings_from_geojson(geo_doc)
        buffers = [
            (str(r["name"]).lower(), float(r.get("buffer_m", 120.0)))
            for r in town.get("corridor", {}).get("roads", [])
        ]
        roads: list[tuple[list[tuple[float, float]], float]] = []
        for road in osm_roads or []:
            name = str(road.get("name") or "").lower()
            for wanted, buf in buffers:
                if _name_matches(wanted, name):
                    pts = [geo.utm_project(c[0], c[1]) for c in road.get("coords", [])]
                    if len(pts) >= 2:
                        roads.append((pts, buf))
        return cls(rings, roads)

    def contains(self, x: float, y: float) -> bool:
        for ring in self.rings:
            if ring and point_in_polygon(x, y, ring):
                return True
        for pts, buf in self.roads:
            if distance_to_polyline(x, y, pts) <= buf:
                return True
        return False

    def clip(self, pts: list[tuple[float, float]], step_m: float = 5.0) -> list[list[tuple[float, float]]]:
        """Split a polyline into the runs that lie inside the corridor.

        Membership is sampled every step_m along each segment and the boundary
        crossing is bisected to 0.25 m, so a road enters and leaves the town at
        the right place instead of being dropped whole or overshooting.
        """
        if len(pts) < 2:
            return []
        runs: list[list[tuple[float, float]]] = []
        current: list[tuple[float, float]] = []
        prev = pts[0]
        prev_in = self.contains(*prev)
        if prev_in:
            current = [prev]
        for nxt in pts[1:]:
            seg = math.hypot(nxt[0] - prev[0], nxt[1] - prev[1])
            steps = max(1, int(math.ceil(seg / step_m)))
            last_in = prev_in
            last_pt = prev
            for i in range(1, steps + 1):
                t = i / steps
                p = (prev[0] + (nxt[0] - prev[0]) * t, prev[1] + (nxt[1] - prev[1]) * t)
                here = self.contains(*p)
                if here != last_in:
                    lo, hi = 0.0, 1.0
                    a, b = last_pt, p
                    for _ in range(12):
                        mid = (lo + hi) * 0.5
                        mp = (a[0] + (b[0] - a[0]) * mid, a[1] + (b[1] - a[1]) * mid)
                        if self.contains(*mp) == last_in:
                            lo = mid
                        else:
                            hi = mid
                    edge = (a[0] + (b[0] - a[0]) * lo, a[1] + (b[1] - a[1]) * lo)
                    if last_in:
                        current.append(edge)
                        if len(current) >= 2:
                            runs.append(current)
                        current = []
                    else:
                        current = [edge]
                if here:
                    current.append(p)
                last_in, last_pt = here, p
            prev = nxt
            prev_in = self.contains(*prev)
        if len(current) >= 2:
            runs.append(current)
        return runs


def _rings_from_geojson(doc: dict) -> list[list[tuple[float, float]]]:
    """Outer rings of a GeoJSON FeatureCollection / Feature / geometry, in UTM metres."""
    rings: list[list[tuple[float, float]]] = []

    def add_polygon(coords):
        # coords[0] is the outer ring; holes are ignored (town limits have none).
        if coords and coords[0] and len(coords[0]) >= 3:
            rings.append([geo.utm_project(p[1], p[0]) for p in coords[0]])

    def walk(node):
        if isinstance(node, dict):
            kind = node.get("type")
            if kind == "Polygon":
                add_polygon(node.get("coordinates"))
            elif kind == "MultiPolygon":
                for poly in node.get("coordinates") or []:
                    add_polygon(poly)
            elif kind == "Feature":
                walk(node.get("geometry"))
            else:
                for value in node.values():
                    walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(doc)
    return rings
