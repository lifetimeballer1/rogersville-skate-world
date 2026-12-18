"""Build data/game/placement.json: the web consumer's placement data.

Consumer-facing companion to tools/placement_hooks.py (PR #21 hooks). The
hooks live in data/world project metres (EPSG:26916 offsets); the web game
lives in town.json scene metres, so every point is converted per-point with
geo.utm_to_scene (AGENTS.md "Frames": never mix frames, convert only with
the geo helpers) and headings are recomputed from converted points.

What ships, deliberately sparse and quiet (the town is a survival map, not
a traffic sim):

* street_sign -- every usable hook: two named roads meet there, names
  verbatim from the data. The consumer draws a pole + two named blades
  (runtime text atlas; road names are inventory facts).
* parked_car -- the audit's already-thinned candidates (1-in-16 hash
  thinning, >=35 m pairwise, >=5 m clear of every driveway centreline,
  >=3 m clear of building footprints as the door/walkway proxy). Nothing
  is added back here; clearances ride along so the consumer can re-check.
  Each car carries a deterministic new-asset ``model_id`` (modeled GLB in
  models/manifest.json; no old stand-ins -- a missing GLB spawns nothing).
* driveway_apron -- connected driveways only, as the full strip from the
  actual road end (detail.road_end) to the building end, so the drive
  meets the real road and the house it serves. road_to_road service
  roads are already roads in town.json, so they get no strip; stubs and
  orphans (usable=false) get nothing. ``surface`` is concrete for short
  town drives, gravel for long rural ones (estimated, by length).

Layout A exclusions (actual roads untouched; placement is close):
no sign/car within BASE_LOT_CLEAR_M of the Lee Street lot (2196, -2446,
forward stash), HOME_CLEAR_M of the 1205 white-house claim lot
(150, -685), or -- cars only -- SPAWN_CLEAR_M of the 1295 spawn
(26, -630). Driveways are exempt at 1295/1205: the shared drive and the
1205 drive are the actual look of the Day-1 route. Exclusions are
counted in the summary, never silent.

Deterministic: sorted records, fixed rounding, no timestamps. Confidence
is "estimated" throughout (candidates, never verified).

Run from the project root:
    python tools/build_placement_data.py            # write data/game/placement.json
    python tools/build_placement_data.py --check    # invariants vs hooks, exit code
    python tools/build_placement_data.py --out /tmp/placement.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "src"))
import layout_audit as la  # noqa: E402
import placement_hooks as ph  # noqa: E402
from rogersville_world import geo  # noqa: E402

OUT_DEFAULT = ROOT / "data" / "game" / "placement.json"
BASE_LOT = (2196.0, -2446.0)     # Lee Street lot centre, scene metres
BASE_LOT_CLEAR_M = 30.0          # lot is 16x16 m; gate + guided route buffer
HOME_1205 = (150.0, -685.0)      # Layout A claimable white house
HOME_CLEAR_M = 20.0              # 16x16 m claim lot + gate buffer
SPAWN_1295 = (26.0, -630.0)      # Layout A Day-1 spawn (cars only)
SPAWN_CLEAR_M = 12.0
# Near-side approach signs for the two turns on the 1295 -> Strip drive
# (2026-12-18 travel beats). The hook system places one far-side sign per
# junction (hook:sign:0059 Turner Lane/Lee, hook:sign:0068 Lee/Hickory);
# these add the approach poles a driver actually reads before the turn.
# Scene metres, junction coords from the existing hook sign records,
# anchors verified clear of every road ribbon and building in town.json.
EXTRA_ROUTE_SIGNS = (
    {"id": "sign:route:turner-lane-lee-approach",
     "anchor": [1106.5, -1838.3], "junction": [1117.49, -1853.26],
     "names": ["Lee Street", "Turner Lane"], "confidence": "estimated"},
    {"id": "sign:route:lee-hickory-approach",
     "anchor": [1946.4, -2256.8], "junction": [1960.79, -2257.37],
     "names": ["Hickory Drive", "Lee Street"], "confidence": "estimated"},
    {"id": "sign:route:lee-turner-lane-return",
     "anchor": [1110.5, -1860.3], "junction": [1117.49, -1853.26],
     "names": ["Lee Street", "Turner Lane"], "confidence": "estimated"},
)
APRON_WIDTH_M = 3.4
GRAVEL_OVER_M = 28.0             # longer drive = rural gravel (estimated)

# New modeled car GLBs only (docs/NEW_ASSETS.md). Deterministic pick by
# hook id + road class: county roads skew farm/trail, the highway strip
# gets the rare taxi/police, everywhere else sedan/suv/pickup. A rare
# burned car is survival dressing, never on the Day-1 corridor roads.
CAR_MODELS = ("sedan", "suv", "pickup", "farm-pickup", "trail-suv",
              "taxi", "police-cruiser", "prop-burned-car")


def car_model_id(hook_id: str, road_name: str) -> str:
    h = 2166136261
    for ch in hook_id:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    roll = h % 1000
    road = road_name or ""
    if roll < 18 and "Turner Lindsey" not in road:
        return "prop-burned-car"
    if "Highway 72" in road or "Highway 207" in road:
        pool = (("sedan", 420), ("suv", 260), ("pickup", 200),
                ("taxi", 60), ("police-cruiser", 60))
    elif "County" in road:
        pool = (("farm-pickup", 340), ("pickup", 300), ("sedan", 180),
                ("trail-suv", 120), ("suv", 60))
    else:
        pool = (("sedan", 420), ("suv", 280), ("pickup", 200),
                ("farm-pickup", 60), ("trail-suv", 40))
    acc = 0
    for model, weight in pool:
        acc += weight
        if roll < acc:
            return model
    return pool[-1][0]


def _scene(p) -> list[float]:
    x, y = geo.utm_to_scene(float(p[0]), float(p[1]))
    return [round(x, 2), round(y, 2)]


def _finite_or_none(v):
    return v if isinstance(v, (int, float)) and math.isfinite(v) else None


def _heading_deg(a, b) -> float:
    return round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360.0, 2)


def _seg_point_dist(p, a, b) -> float:
    ex, ey = b[0] - a[0], b[1] - a[1]
    l2 = ex * ex + ey * ey or 1e-9
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ex + (p[1] - a[1]) * ey) / l2))
    return math.hypot(p[0] - (a[0] + ex * t), p[1] - (a[1] + ey * t))


def build_placement(hooks_doc: dict) -> dict:
    signs, cars, aprons = [], [], []
    excluded = Counter()
    for h in hooks_doc["hooks"]:
        if not h["usable"]:
            excluded[f"{h['kind']}:not_usable"] += 1
            continue
        if h["kind"] == "street_sign":
            anchor = _scene(h["anchor"])
            if math.dist(anchor, BASE_LOT) < BASE_LOT_CLEAR_M:
                excluded["street_sign:base_lot"] += 1
                continue
            if math.dist(anchor, HOME_1205) < HOME_CLEAR_M:
                excluded["street_sign:home_1205"] += 1
                continue
            signs.append({
                "id": h["id"], "anchor": anchor,
                "junction": _scene(h["detail"]["junction"]),
                "names": h["detail"]["names"],  # original road names, verbatim
                "confidence": "estimated",
            })
        elif h["kind"] == "parked_car":
            anchor = _scene(h["anchor"])
            if math.dist(anchor, BASE_LOT) < BASE_LOT_CLEAR_M:
                excluded["parked_car:base_lot"] += 1
                continue
            if math.dist(anchor, HOME_1205) < HOME_CLEAR_M:
                excluded["parked_car:home_1205"] += 1
                continue
            if math.dist(anchor, SPAWN_1295) < SPAWN_CLEAR_M:
                excluded["parked_car:spawn_1295"] += 1
                continue
            # Recompute heading in scene frame from a converted probe point.
            rad = math.radians(h["heading_deg"])
            probe = _scene([h["anchor"][0] + 10 * math.cos(rad),
                            h["anchor"][1] + 10 * math.sin(rad)])
            cars.append({
                "id": h["id"], "anchor": anchor,
                "heading_deg": _heading_deg(anchor, probe),
                "length_m": h["detail"]["length_m"],
                "width_m": h["detail"]["width_m"],
                "road_name": h["detail"]["road_name"],
                "model_id": car_model_id(h["id"], h["detail"]["road_name"]),
                # Audit clearances can be inf (nothing nearby); JSON has no
                # Infinity in JS, so non-finite becomes null = unbounded.
                "driveway_clear_m": _finite_or_none(h["detail"]["driveway_clear_m"]),
                "building_clear_m": _finite_or_none(h["detail"]["building_clear_m"]),
                "confidence": "estimated",
            })
        elif h["kind"] == "driveway":
            if h["detail"]["status"] != "connected":
                excluded[f"driveway:{h['detail']['status']}"] += 1
                continue
            road_end = h["detail"].get("road_end")
            if road_end not in ("a", "b"):
                excluded["driveway:no_single_road_end"] += 1
                continue
            a, b = _scene(h["end_a"]), _scene(h["end_b"])
            if _seg_point_dist(BASE_LOT, a, b) < BASE_LOT_CLEAR_M:
                excluded["driveway:base_lot"] += 1
                continue
            start, toward = (a, b) if road_end == "a" else (b, a)
            seg_len = math.dist(start, toward)
            if seg_len < 1.0:
                excluded["driveway:apron_too_short"] += 1
                continue
            # Full drive: actual road end -> building end, both verbatim
            # hook ends in scene metres. No road geometry is moved.
            aprons.append({
                "id": h["id"], "anchor": start, "end": toward,
                "heading_deg": _heading_deg(start, toward),
                "length_m": round(seg_len, 2), "width_m": APRON_WIDTH_M,
                "driveway_length_m": h["detail"]["length_m"],
                "surface": "gravel" if seg_len > GRAVEL_OVER_M else "concrete",
                "confidence": "estimated",
            })
        else:
            excluded[f"{h['kind']}:unknown_kind"] += 1
    signs.extend(dict(s) for s in EXTRA_ROUTE_SIGNS)
    for rows in (signs, cars, aprons):
        rows.sort(key=lambda r: r["id"])
    return {
        "schema": 1,
        "frame": "town.json scene metres",
        "generated_by": "tools/build_placement_data.py (hooks: tools/placement_hooks.py)",
        "base_lot": {"centre": list(BASE_LOT), "clear_m": BASE_LOT_CLEAR_M},
        "layout_a_clear": [
            {"id": "home-1205", "centre": list(HOME_1205),
             "clear_m": HOME_CLEAR_M, "kinds": ["street_sign", "parked_car"]},
            {"id": "spawn-1295", "centre": list(SPAWN_1295),
             "clear_m": SPAWN_CLEAR_M, "kinds": ["parked_car"]},
        ],
        "summary": {
            "street_signs": len(signs), "parked_cars": len(cars),
            "driveway_aprons": len(aprons),
            "excluded": dict(sorted(excluded.items())),
            "hooks_in": hooks_doc["summary"]["hooks"],
        },
        "street_signs": signs, "parked_cars": cars, "driveway_aprons": aprons,
    }


def check_placement(doc: dict, hooks_doc: dict) -> list[str]:
    failures = []
    hook_ids = {h["id"] for h in hooks_doc["hooks"]}
    seen = set()
    for kind in ("street_signs", "parked_cars", "driveway_aprons"):
        for r in doc[kind]:
            if r["id"] in seen:
                failures.append(f"{r['id']}: duplicate record")
            seen.add(r["id"])
            if r["id"] not in hook_ids and not r["id"].startswith("sign:route:"):
                failures.append(f"{r['id']}: not a hook id")
            if r["confidence"] != "estimated":
                failures.append(f"{r['id']}: confidence must stay estimated")
            if not all(math.isfinite(v) for v in r["anchor"]):
                failures.append(f"{r['id']}: non-finite anchor")
            if kind != "driveway_aprons" and \
                    math.dist(r["anchor"], BASE_LOT) < BASE_LOT_CLEAR_M:
                failures.append(f"{r['id']}: inside base-lot clearance")
            if kind in ("street_signs", "parked_cars") and \
                    math.dist(r["anchor"], HOME_1205) < HOME_CLEAR_M:
                failures.append(f"{r['id']}: inside 1205 claim-lot clearance")
            if kind == "parked_cars" and \
                    math.dist(r["anchor"], SPAWN_1295) < SPAWN_CLEAR_M:
                failures.append(f"{r['id']}: inside 1295 spawn clearance")
    for s in doc["street_signs"]:
        if len(s["names"]) < 2:
            failures.append(f"{s['id']}: fewer than 2 names")
    cars = doc["parked_cars"]
    for c in cars:
        dc = c["driveway_clear_m"]
        if dc is not None and dc < la.CAR_DRIVEWAY_CLEAR_M:
            failures.append(f"{c['id']}: driveway clearance too small")
        bc = c["building_clear_m"]
        if bc is not None and bc < la.CAR_BUILDING_CLEAR_M:
            failures.append(f"{c['id']}: building/door clearance too small")
    for i, a in enumerate(cars):
        for b in cars[i + 1:]:
            if math.dist(a["anchor"], b["anchor"]) < la.CAR_SPACING_M - 0.5:
                failures.append(f"{a['id']}/{b['id']}: spacing under {la.CAR_SPACING_M} m")
    for c in cars:
        if c.get("model_id") not in CAR_MODELS:
            failures.append(f"{c['id']}: model_id not a new modeled car")
    for a in doc["driveway_aprons"]:
        if not (1.0 <= a["length_m"] <= 500.0):
            failures.append(f"{a['id']}: driveway length out of range")
        if a.get("surface") not in ("concrete", "gravel"):
            failures.append(f"{a['id']}: surface must be concrete|gravel")
        end = a.get("end")
        if not (isinstance(end, list) and len(end) == 2
                and all(math.isfinite(v) for v in end)):
            failures.append(f"{a['id']}: driveway end missing/non-finite")
        elif abs(math.dist(a["anchor"], end) - a["length_m"]) > 0.05:
            failures.append(f"{a['id']}: length_m != anchor->end distance")
        elif _seg_point_dist(BASE_LOT, a["anchor"], end) < BASE_LOT_CLEAR_M:
            failures.append(f"{a['id']}: driveway crosses base-lot clearance")
    return failures


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT_DEFAULT)
    ap.add_argument("--check", action="store_true",
                    help="run placement invariants; exit 1 on failure (no write)")
    args = ap.parse_args(argv)
    hooks_doc = ph.build_hooks(la.load_world())
    doc = build_placement(hooks_doc)
    print(json.dumps({"frame": doc["frame"], "summary": doc["summary"]},
                     indent=1, sort_keys=True))
    if args.check:
        failures = check_placement(doc, hooks_doc)
        if failures:
            print("PLACEMENT CHECK FAILURES:", file=sys.stderr)
            for f in failures:
                print(f"  {f}", file=sys.stderr)
            return 1
        print("placement check: all pass")
        return 0
    args.out.write_text(json.dumps(doc, indent=1, sort_keys=True,
                                   allow_nan=False) + "\n")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
