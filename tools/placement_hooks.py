"""Placement hooks: driveway / street-sign / parked-car candidates as one JSON.

Pure stdlib, deterministic, read-only. This is the consumer-facing companion
to tools/layout_audit.py: the audit reports and gates, this tool emits a
single flat ``hooks`` list a placement pass (Blender, web dressing, a future
prop pass) can iterate without re-deriving candidates or re-implementing the
clearance rules. All geometry/clearance logic is reused from layout_audit;
nothing here invents names, positions, or clearances of its own.

Two input frames, never mixed in one document (see AGENTS.md "Frames"):

* default ``--world-dir data/world`` -- records in project metres
  (EPSG:26916 offsets), including derived dressing driveways.
* ``--town town.json`` -- the exported web town in scene metres. Roads there
  carry no ids or widths and there is no dressing file, so road ids are
  synthesised (``town-road:0000``) and widths default per highway class;
  driveway hooks then cover service roads only. The output ``frame`` field
  says which frame the coordinates are in.

Each hook: ``id``, ``kind`` (driveway|street_sign|parked_car), ``anchor``
[x, y], ``heading_deg`` (null for signs), ``usable``, ``confidence``
(AGENTS.md vocabulary; candidates are ``estimated``, never ``verified``),
``source_ids`` and a ``detail`` dict with the audit evidence (status,
clearances, verbatim road names). Driveway hooks include stubs/orphans with
``usable: false`` and the reason, rather than silently dropping them; sign
and car hooks are the audit's already-filtered candidates.

Run from the project root:
    python tools/placement_hooks.py                    # summary to stdout
    python tools/placement_hooks.py --out hooks.json   # + hooks JSON file
    python tools/placement_hooks.py --town town.json --out hooks.json
    python tools/placement_hooks.py --check            # invariants, exit code
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_audit as la  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WORLD_FRAME = "data/world project metres (EPSG:26916 offsets)"
TOWN_FRAME = "town.json scene metres"

# town.json carries no width_m; defaults only affect connectivity reach and
# car offset in --town mode, and are labelled as such in the output.
TOWN_WIDTH_M = {"service": 4.5, "residential": 6.2, "living_street": 5.0,
                "unclassified": 6.2}
TOWN_DEFAULT_WIDTH_M = 7.0


def town_to_world(town: dict) -> dict:
    """Adapt exported town.json (pts, no road ids/widths) to layout_audit's
    world shape. Building ids/kinds and road names pass through verbatim."""
    roads = [{
        "id": f"town-road:{i:04d}",
        "name": r.get("name"),
        "highway": r.get("highway") or "unclassified",
        "width_m": TOWN_WIDTH_M.get(r.get("highway"), TOWN_DEFAULT_WIDTH_M),
        "geom": r["pts"],
    } for i, r in enumerate(town.get("roads", []))]
    buildings = [{"id": b["id"], "geom": b["pts"]}
                 for b in town.get("buildings", []) if b.get("pts")]
    return {"roads": roads, "buildings": buildings, "driveways_derived": []}


def _heading(a: dict, b: dict) -> float:
    return round(math.degrees(math.atan2(b["y"] - a["y"], b["x"] - a["x"])) % 360.0, 2)


def build_hooks(world: dict, frame: str = WORLD_FRAME) -> dict:
    report = la.build_report(world)
    hooks: list[dict] = []

    for r in report["driveways"]["records"]:
        usable = r["status"] in ("connected", "road_to_road")
        hooks.append({
            # source included: a derived driveway id can equal a service
            # road id in the real data, so id alone is not unique.
            "id": f"hook:driveway:{r['source']}:{r['id']}",
            "kind": "driveway",
            "anchor": [round((r["end_a"]["x"] + r["end_b"]["x"]) / 2, 2),
                       round((r["end_a"]["y"] + r["end_b"]["y"]) / 2, 2)],
            "end_a": [r["end_a"]["x"], r["end_a"]["y"]],
            "end_b": [r["end_b"]["x"], r["end_b"]["y"]],
            "heading_deg": _heading(r["end_a"], r["end_b"]),
            "usable": usable,
            "confidence": "estimated",
            "source_ids": [r["id"]],
            "detail": {
                "source": r["source"], "status": r["status"],
                "length_m": r["length_m"], "stub": r["stub"],
                # Which end meets a through road ("a"|"b"|"both"|None):
                # apron consumers anchor at the road end, not the building.
                "road_end": ("both" if r["end_a"]["road_connected"]
                             and r["end_b"]["road_connected"] else
                             "a" if r["end_a"]["road_connected"] else
                             "b" if r["end_b"]["road_connected"] else None),
                "reason": None if usable else f"status={r['status']}",
                "declared_building": r.get("declared_building"),
                "declared_road": r.get("declared_road"),
            },
        })

    for s in report["signs"]["records"]:
        hooks.append({
            "id": f"hook:{s['id']}",
            "kind": "street_sign",
            "anchor": [s["x"], s["y"]],
            "heading_deg": None,
            "usable": True,
            "confidence": "estimated",
            "source_ids": [],
            "detail": {
                "names": s["names"],  # original road names, verbatim
                "junction": [s["junction_x"], s["junction_y"]],
                "road_clear_m": s["road_clear_m"],
                "building_clear_m": s["building_clear_m"],
            },
        })

    for c in report["cars"]["records"]:
        hooks.append({
            "id": f"hook:{c['id']}",
            "kind": "parked_car",
            "anchor": [c["x"], c["y"]],
            "heading_deg": c["heading_deg"],
            "usable": True,
            "confidence": "estimated",
            "source_ids": [c["road_id"]],
            "detail": {
                "road_name": c["road_name"], "side": c["side"],
                "length_m": c["length_m"], "width_m": c["width_m"],
                "driveway_clear_m": c["driveway_clear_m"],
                "building_clear_m": c["building_clear_m"],
            },
        })

    hooks.sort(key=lambda h: h["id"])
    by_kind = Counter(h["kind"] for h in hooks)
    usable_by_kind = Counter(h["kind"] for h in hooks if h["usable"])
    return {
        "schema": 1,
        "frame": frame,
        "generated_by": "tools/placement_hooks.py (geometry: tools/layout_audit.py)",
        "counts": report["counts"],
        "summary": {
            "hooks": len(hooks),
            "by_kind": dict(sorted(by_kind.items())),
            "usable_by_kind": dict(sorted(usable_by_kind.items())),
            "driveways": report["driveways"]["summary"],
            "signs": report["signs"]["summary"],
            "cars": report["cars"]["summary"],
        },
        "hooks": hooks,
    }


def check_hooks(doc: dict, world: dict) -> list[str]:
    """Placement invariants, independent of the audit's count baselines
    (those belong to layout_audit --check; --town mode has no dressing)."""
    failures = []
    ids = [h["id"] for h in doc["hooks"]]
    if len(ids) != len(set(ids)):
        failures.append("duplicate hook ids")
    original_names = {r["name"] for r in world["roads"] if r.get("name")}
    cars = []
    for h in doc["hooks"]:
        if h["confidence"] not in ("measured", "seen", "estimated", "unknown"):
            failures.append(f"{h['id']}: bad confidence {h['confidence']!r}")
        if h["kind"] == "street_sign":
            names = h["detail"]["names"]
            if len(names) < 2:
                failures.append(f"{h['id']}: fewer than 2 names")
            for n in names:
                if n not in original_names:
                    failures.append(f"{h['id']}: name {n!r} is not an original road name")
        elif h["kind"] == "parked_car":
            cars.append(h)
            if h["detail"]["driveway_clear_m"] < la.CAR_DRIVEWAY_CLEAR_M:
                failures.append(f"{h['id']}: driveway clearance too small")
            bc = h["detail"]["building_clear_m"]
            if bc is not None and bc < la.CAR_BUILDING_CLEAR_M:
                failures.append(f"{h['id']}: building clearance too small")
        elif h["kind"] == "driveway":
            if h["usable"] != (h["detail"]["status"] in ("connected", "road_to_road")):
                failures.append(f"{h['id']}: usable disagrees with status")
            if h["detail"].get("road_end") not in ("a", "b", "both", None):
                failures.append(f"{h['id']}: bad road_end {h['detail'].get('road_end')!r}")
            if h["detail"]["status"] == "connected" and h["detail"].get("road_end") not in ("a", "b"):
                failures.append(f"{h['id']}: connected driveway without single road end")
        else:
            failures.append(f"{h['id']}: unknown kind {h['kind']!r}")
    for i, a in enumerate(cars):
        for b in cars[i + 1:]:
            if la.dist(tuple(a["anchor"]), tuple(b["anchor"])) < la.CAR_SPACING_M - 0.01:
                failures.append(f"{a['id']}/{b['id']}: spacing under {la.CAR_SPACING_M} m")
    return failures


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--world-dir", type=Path, default=ROOT / "data" / "world")
    ap.add_argument("--town", type=Path, default=None,
                    help="read exported town.json instead of --world-dir")
    ap.add_argument("--out", type=Path, default=None, help="write hooks JSON here")
    ap.add_argument("--check", action="store_true",
                    help="run placement invariants; exit 1 on failure")
    args = ap.parse_args(argv)

    if args.town:
        world = town_to_world(json.loads(args.town.read_text()))
        doc = build_hooks(world, frame=TOWN_FRAME)
    else:
        world = la.load_world(args.world_dir)
        doc = build_hooks(world)
    print(json.dumps({"frame": doc["frame"], "counts": doc["counts"],
                      "summary": doc["summary"]}, indent=1, sort_keys=True))
    if args.out:
        args.out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
        print(f"wrote {args.out}")
    if args.check:
        failures = check_hooks(doc, world)
        if failures:
            print("HOOK CHECK FAILURES:", file=sys.stderr)
            for f in failures:
                print(f"  {f}", file=sys.stderr)
            return 1
        print("hooks check: all pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
