"""Build data/world/ from the allowed sources: OSM, Census, lidar, NAIP.

One generator feeds both the Blender world and the web build, so they cannot
disagree. It reads the raw source snapshots in data/raw/, projects everything
into the project UTM frame (EPSG:26916, metres from the project origin), clips
to the town corridor (Census place polygon + buffered roads in scope, replacing
the old hand-drawn FOCUS_RECT), and writes one JSON file per collection with a
source and a confidence on every record.

Run from the repo root:

    python scripts/build_world_data.py
    python scripts/build_world_data.py --osm data/raw/osm_rogersville_2026-12-12.osm

It needs no third-party packages. Lidar- and NAIP-derived fields (roof shapes,
heights, driveways, vegetation) are filled by the collector modules listed in
docs/PROVENANCE_GOOGLE.md and are written as ``null`` + ``unknown`` until then:
an empty field is honest, a guessed number is not.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rogersville_world import geo  # noqa: E402
from rogersville_world import world_data as wd  # noqa: E402

BUILT = "2026-12-12"
GENERATOR = "scripts/build_world_data.py"
HIGHWAY_SKIP = {"proposed", "construction", "abandoned", "razed", "corridor", "bus_guideway"}


# --- source parsing --------------------------------------------------------

def parse_osm(path: Path) -> tuple[dict[int, tuple[float, float]], list[dict], list[dict], dict[int, str]]:
    """(nodes by id, ways, relations, node names by id) from an OSM XML snapshot."""
    nodes: dict[int, tuple[float, float]] = {}
    node_names: dict[int, str] = {}
    ways: list[dict] = []
    relations: list[dict] = []
    for _, elem in ET.iterparse(path, events=("end",)):
        tag = elem.tag.rsplit("}", 1)[-1]
        if tag == "node":
            nid = int(elem.get("id", "0"))
            try:
                nodes[nid] = (float(elem.get("lat")), float(elem.get("lon")))
            except (TypeError, ValueError):
                pass
            for t in elem.findall("tag"):
                if t.get("k") == "name" and t.get("v"):
                    node_names[nid] = t.get("v")
            elem.clear()
        elif tag == "way":
            ways.append({
                "id": int(elem.get("id", "0")),
                "refs": [int(nd.get("ref")) for nd in elem.findall("nd")],
                "tags": {t.get("k"): t.get("v") for t in elem.findall("tag")},
            })
            elem.clear()
        elif tag == "relation":
            relations.append({
                "id": int(elem.get("id", "0")),
                "tags": {t.get("k"): t.get("v") for t in elem.findall("tag")},
                "members": [{"type": m.get("type"), "ref": int(m.get("ref", "0"))}
                            for m in elem.findall("member")],
            })
            elem.clear()
    # Node names ride along so enrich_businesses can resolve authored
    # businesses that exist in OSM only as tagged nodes (no footprint way).
    return nodes, ways, relations, node_names


def way_latlon(way: dict, nodes: dict[int, tuple[float, float]]) -> list[tuple[float, float]]:
    return [nodes[r] for r in way["refs"] if r in nodes]


def road_width_m(name: str, highway: str, tier: str, rural: bool) -> tuple[float, str]:
    """Carriageway width and its confidence.

    The four numbers audited against imagery are measured (class B); everything
    else falls back to the class rule and is estimated (class C).
    """
    lname = name.lower()
    if "turner lindsey" in lname and rural:
        return 6.2, "measured"
    if "coleman" in lname:
        return 4.8, "measured"
    if "united states highway 72" in lname:
        return (17.0 if tier == "tier1" else 12.0), "measured"
    return geo.road_width_for_highway(highway, tier), "estimated"


# --- collections -----------------------------------------------------------

def build_roads(osm_roads: list[dict], corridor: wd.TownCorridor) -> list[dict]:
    records: list[dict] = []
    for way in osm_roads:
        tags = way["tags"]
        name = tags.get("name") or ""
        highway = tags.get("highway") or ""
        if highway in HIGHWAY_SKIP:
            continue
        scene_pts = [geo.latlon_to_meters(lat, lon, geo.PROJECT_ORIGIN_LAT, geo.PROJECT_ORIGIN_LON)
                     for lat, lon in way["pts"]]
        if len(scene_pts) < 2:
            continue
        tier = geo.classify_road_tier(name, highway, scene_pts)
        rural = geo.is_rural_road(name, scene_pts, highway)
        width, width_conf = road_width_m(name, highway, tier, rural)
        utm_pts = [geo.utm_project(lat, lon) for lat, lon in way["pts"]]
        runs = corridor.clip(utm_pts)
        scope = "corridor"
        if not runs:
            # Outside the town corridor a road is still a backdrop ribbon: no
            # detail, no props, but the road exists (town.json: backdrop rule).
            runs, scope = [utm_pts], "backdrop"
        for k, run in enumerate(runs):
            # A way clipped into several corridor pieces keeps one record per
            # piece (distinct ids), so an override can name the piece it means.
            rid = f"osm/way/{way['id']}" + (f"#{k}" if len(runs) > 1 else "")
            records.append({
                "id": rid,
                "kind": "road",
                "name": name,
                "highway": highway,
                "tier": tier,
                "rural": rural,
                "scope": scope,
                "width_m": round(width, 2),
                "lanes": int(tags["lanes"]) if str(tags.get("lanes", "")).isdigit() else None,
                "surface": tags.get("surface") or None,
                "bridge": tags.get("bridge") or None,
                "geom": [[round(x, 2), round(y, 2)] for x, y in run],
                "src": ["osm"] + (["naip"] if width_conf == "measured" else []),
                "conf": "measured",
                "field_conf": {"width_m": width_conf},
                "unknown": None if width_conf == "measured" else "lanes/shoulders not yet read per street",
            })
    return records


def build_buildings(osm_ways: list[dict], nodes: dict, corridor: wd.TownCorridor) -> list[dict]:
    records: list[dict] = []
    for way in osm_ways:
        tags = way["tags"]
        kind = tags.get("building")
        if not kind:
            continue
        pts = way_latlon(way, nodes)
        if len(pts) < 3:
            continue
        utm_pts = [geo.utm_project(lat, lon) for lat, lon in pts]
        cx = sum(p[0] for p in utm_pts) / len(utm_pts)
        cy = sum(p[1] for p in utm_pts) / len(utm_pts)
        if not corridor.contains(cx, cy):
            continue
        levels = tags.get("building:levels")
        records.append({
            "id": f"osm/way/{way['id']}",
            "kind": kind,
            "name": tags.get("name") or None,
            "levels": int(levels) if str(levels or "").isdigit() else 1,
            "levels_src": "osm" if str(levels or "").isdigit() else "default",
            "roof": None,
            "roof_conf": "unknown",
            "wall": None,
            "appearance_conf": "unknown",
            "geom": [[round(x, 2), round(y, 2)] for x, y in utm_pts],
            "src": ["osm"],
            "conf": "measured",
            "unknown": "roof shape and colours need lidar + a photo",
        })
    return records


def build_water(osm_ways: list[dict], nodes: dict, corridor: wd.TownCorridor) -> list[dict]:
    records: list[dict] = []
    for way in osm_ways:
        tags = way["tags"]
        is_area = tags.get("natural") == "water" or tags.get("water") is not None
        is_line = tags.get("waterway") is not None
        if not (is_area or is_line):
            continue
        pts = way_latlon(way, nodes)
        if len(pts) < 2:
            continue
        utm_pts = [geo.utm_project(lat, lon) for lat, lon in pts]
        cx = sum(p[0] for p in utm_pts) / len(utm_pts)
        cy = sum(p[1] for p in utm_pts) / len(utm_pts)
        if not corridor.contains(cx, cy):
            continue
        records.append({
            "id": f"osm/way/{way['id']}",
            "kind": "water_area" if is_area else "water_line",
            "name": tags.get("name") or None,
            "water": tags.get("water") or tags.get("waterway") or tags.get("natural") or "water",
            "geom": [[round(x, 2), round(y, 2)] for x, y in utm_pts],
            "src": ["osm"],
            "conf": "measured",
        })
    return records


def build_limits(census_path: Path) -> dict:
    doc = wd.load_json(census_path)
    rings = wd._rings_from_geojson(doc)  # same projection as the corridor test
    return {
        "crs": "EPSG:26916",
        "built": BUILT,
        "generator": GENERATOR,
        "records": [{
            "id": "census/place/0166216" + (f"#{k}" if len(rings) > 1 else ""),
            "kind": "town_limits",
            "name": "Rogersville, AL",
            "geom": [[round(x, 2), round(y, 2)] for x, y in ring],
            "src": ["census_tigerweb"],
            "conf": "measured",
        } for k, ring in enumerate(rings)],
    }


def enrich_businesses(businesses_path: Path, ways_by_tag_name: dict[str, list[dict]],
                      element_ids: set[tuple[str, int]] | None = None,
                      all_names: set[str] | None = None) -> list[str]:
    """Validate the authored business list; report unresolved identities.

    A record resolves by position (lat/lon), by numeric OSM id present in
    the snapshot, or by name_match naming any OSM element (way, relation or
    tagged node)."""
    issues: list[str] = []
    doc = wd.load_json(businesses_path)
    known_signs = {p.name for p in (ROOT / "assets" / "textures" / "signs").glob("*.png")}
    names = all_names if all_names is not None else set(ways_by_tag_name)
    for record in doc.get("records", []):
        rid = record.get("id", "?")
        has_position = (isinstance(record.get("lat"), (int, float))
                        and isinstance(record.get("lon"), (int, float)))
        id_match = re.fullmatch(r"osm/(node|way|relation)/(\d+)", rid or "")
        resolves_by_id = bool(id_match and element_ids
                              and (id_match.group(1), int(id_match.group(2))) in element_ids)
        if not has_position and not resolves_by_id and not record.get("name_match"):
            issues.append(f"{rid}: no position, name, or OSM id to resolve it by")
        if record.get("sign_png") and record["sign_png"] not in known_signs:
            issues.append(f"{rid}: sign_png {record['sign_png']} is not in assets/textures/signs")
        if (record.get("conf") != "unknown" and record.get("kind") not in
                ("park", "townhall", "library", "school", "church", "cemetery",
                 "state_park")):
            if record.get("game_name") == record.get("name_real") and not record.get("name_policy"):
                issues.append(f"{rid}: a business needs an original game_name, not the real name")
        if (not has_position and not resolves_by_id and record.get("name_match")
                and record["name_match"].lower() not in names):
            issues.append(f"{rid}: no OSM element is named {record['name_match']!r}")
    return issues


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--osm", default=str(ROOT / "data" / "raw" / "osm_rogersville_2026-12-12.osm"))
    ap.add_argument("--census", default=str(ROOT / "data" / "raw" / "census_place_0166216.geojson"))
    ap.add_argument("--out", default=str(ROOT / "data" / "world"))
    args = ap.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    nodes, ways, relations, node_names = parse_osm(Path(args.osm))
    osm_roads = []
    ways_by_tag_name: dict[str, list[dict]] = {}
    for way in ways:
        tags = way["tags"]
        if tags.get("highway"):
            osm_roads.append({"id": way["id"], "way": way, "tags": tags,
                              "pts": way_latlon(way, nodes)})
        name = tags.get("name")
        if name:
            ways_by_tag_name.setdefault(name.lower(), []).append(way)

    corridor = wd.TownCorridor.load(ROOT, [
        {"name": r["tags"].get("name") or "", "coords": r["pts"]} for r in osm_roads
    ])

    collections = {
        "town_limits": build_limits(Path(args.census)),
        "roads": {
            "crs": geo.PROJECT_CRS,
            "built": BUILT,
            "generator": GENERATOR,
            "origin": {"utm_e": geo.PROJECT_ORIGIN_UTM[0], "utm_n": geo.PROJECT_ORIGIN_UTM[1]},
            "records": build_roads(osm_roads, corridor),
        },
        "buildings": {
            "crs": geo.PROJECT_CRS,
            "built": BUILT,
            "generator": GENERATOR,
            "records": build_buildings(ways, nodes, corridor),
        },
        "water": {
            "crs": geo.PROJECT_CRS,
            "built": BUILT,
            "generator": GENERATOR,
            "records": build_water(ways, nodes, corridor),
        },
    }

    source_ids = wd.load_sources(ROOT)
    items, override_problems = wd.load_overrides(ROOT, source_ids)
    if override_problems:
        print("override problems:\n  " + "\n  ".join(override_problems))
    applied = 0
    for name, doc in collections.items():
        doc["records"], missing = wd.apply_overrides(doc["records"], items, name)
        applied += sum(1 for r in doc["records"] if r.get("overrides"))
        if missing:
            print(f"{name}: overrides with no record: {', '.join(missing)}")
        wd.validate_collection(doc, name, source_ids)
        (out / f"{name}.json").write_text(
            json.dumps(doc, separators=(",", ":")), encoding="utf-8")

    element_ids = ({("node", i) for i in nodes}
                   | {("way", w["id"]) for w in ways}
                   | {("relation", r["id"]) for r in relations})
    all_names = (set(ways_by_tag_name)
                 | {r["tags"]["name"].lower() for r in relations if r["tags"].get("name")}
                 | {n.lower() for n in node_names.values()})
    business_issues = enrich_businesses(ROOT / "data" / "world" / "businesses.json",
                                        ways_by_tag_name, element_ids, all_names)
    report = {
        "built": BUILT,
        "generator": GENERATOR,
        "crs": geo.PROJECT_CRS,
        "origin": {"utm_e": geo.PROJECT_ORIGIN_UTM[0], "utm_n": geo.PROJECT_ORIGIN_UTM[1],
                   "lat": geo.PROJECT_ORIGIN_LAT, "lon": geo.PROJECT_ORIGIN_LON},
        "counts": {name: len(doc["records"]) for name, doc in collections.items()},
        "overrides_applied": applied,
        "osm_elements": {"nodes": len(nodes), "ways": len(ways), "relations": len(relations)},
        "business_issues": business_issues,
        "unfilled": ["driveways.json", "trees.json", "props.json", "lots.json"],
        "note": "driveways/trees/props/lots are filled by the NAIP and lidar collectors; "
                "they stay absent (not guessed) until those run.",
    }
    (out / "build_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], indent=2))
    if business_issues:
        print("business issues:\n  " + "\n  ".join(business_issues))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
