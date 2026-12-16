"""Build data/game/placement.json: the web consumer's placement data.

Consumer-facing companion to tools/placement_hooks.py (PR #21 hooks). The
hooks live in data/world project metres (EPSG:26916 offsets); the web game
lives in town.json scene metres, so every point is converted per-point with
geo.utm_to_scene (AGENTS.md "Frames": never mix frames, convert only with
the geo helpers) and headings are recomputed from converted points.

What ships, deliberately sparse and quiet (the town is a survival map, not
a traffic sim):

* street_sign -- every usable hook: two named roads meet there, names
  verbatim from the data. The consumer draws a pole + two plain blades
  (markers; no text textures, no assets).
* parked_car -- the audit's already-thinned candidates (1-in-16 hash
  thinning, >=35 m pairwise, >=5 m clear of every driveway centreline,
  >=3 m clear of building footprints as the door/walkway proxy). Nothing
  is added back here; clearances ride along so the consumer can re-check.
* driveway_apron -- connected driveways only, as a short apron strip at
  the road end (detail.road_end from the hooks). road_to_road service
  roads are already roads in town.json, so they get no apron; stubs and
  orphans (usable=false) get nothing.

Hard exclusion: nothing within BASE_LOT_CLEAR_M of the Lee Street base lot
centre (2196, -2446) -- the lot, its gate and the guided route stay clear
even where a candidate otherwise qualifies (one car candidate sits 8.3 m
from the centre). Exclusions are counted in the summary, never silent.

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
BASE_LOT = (2196.0, -2446.0)     # Lee Street base lot centre, scene metres
BASE_LOT_CLEAR_M = 30.0          # lot is 16x16 m; gate + guided route buffer
APRON_LEN_M = 6.0                # apron strip length from the road end
APRON_WIDTH_M = 3.4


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
            apron_len = round(min(APRON_LEN_M, seg_len * 0.5), 2)
            if apron_len < 1.0:
                excluded["driveway:apron_too_short"] += 1
                continue
            aprons.append({
                "id": h["id"], "anchor": start,
                "heading_deg": _heading_deg(start, toward),
                "length_m": apron_len, "width_m": APRON_WIDTH_M,
                "driveway_length_m": h["detail"]["length_m"],
                "confidence": "estimated",
            })
        else:
            excluded[f"{h['kind']}:unknown_kind"] += 1
    for rows in (signs, cars, aprons):
        rows.sort(key=lambda r: r["id"])
    return {
        "schema": 1,
        "frame": "town.json scene metres",
        "generated_by": "tools/build_placement_data.py (hooks: tools/placement_hooks.py)",
        "base_lot": {"centre": list(BASE_LOT), "clear_m": BASE_LOT_CLEAR_M},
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
            if r["id"] not in hook_ids:
                failures.append(f"{r['id']}: not a hook id")
            if r["confidence"] != "estimated":
                failures.append(f"{r['id']}: confidence must stay estimated")
            if not all(math.isfinite(v) for v in r["anchor"]):
                failures.append(f"{r['id']}: non-finite anchor")
            if math.dist(r["anchor"], BASE_LOT) < BASE_LOT_CLEAR_M:
                failures.append(f"{r['id']}: inside base-lot clearance")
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
    for a in doc["driveway_aprons"]:
        if not (1.0 <= a["length_m"] <= APRON_LEN_M):
            failures.append(f"{a['id']}: apron length out of range")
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
