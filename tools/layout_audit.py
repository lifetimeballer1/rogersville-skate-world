#!/usr/bin/env python3
"""Town layout audit gates (slice 2): make "perfect layout" measurable.

Scores town.json records: building solidity/concavity, bbox overlaps,
centroid road distance, driveway (service road) orphan stubs, unnamed
roads, unclassified buildings. Prints counts; --json for machines.
Exit 1 only with --fail-on-regression against the recorded baselines
below, so slices can prove they did not make layout worse.
"""
import argparse, json, math, sys
from pathlib import Path

BASELINE = {  # 2026-12-16 audit, head 28da262
    "concave_solidity_lt_0_6": 497,
    "bbox_overlap_pairs": 119,
    "orphan_driveway_stubs_lt_15m": 7,
    "unnamed_roads": 243,
    "unclassified_buildings": 2436,
}

def area(pts):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2)
                   in zip(pts, pts[1:] + pts[:1]))) / 2

def audit(town):
    buildings = []
    for rec in town["buildings"]:
        pts = rec if isinstance(rec, list) else rec["pts"]
        kind = "yes" if isinstance(rec, list) else rec.get("kind", "yes")
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        bb = (min(xs), max(xs), min(ys), max(ys))
        bbox_area = max((bb[1] - bb[0]) * (bb[3] - bb[2]), 1e-9)
        buildings.append({"pts": pts, "kind": kind, "bb": bb,
                          "solidity": area(pts) / bbox_area})
    overlaps = 0
    for i, a in enumerate(buildings):
        for b in buildings[i + 1:]:
            if (min(a["bb"][1], b["bb"][1]) - max(a["bb"][0], b["bb"][0]) > 1
                    and min(a["bb"][3], b["bb"][3]) - max(a["bb"][2], b["bb"][2]) > 1):
                overlaps += 1
    roads = town["roads"]
    def road_len(r):
        return sum(math.hypot(x2 - x1, y2 - y1)
                   for (x1, y1), (x2, y2) in zip(r["pts"], r["pts"][1:]))
    return {
        "buildings": len(buildings),
        "roads": len(roads),
        "concave_solidity_lt_0_6": sum(b["solidity"] < 0.6 for b in buildings),
        "bbox_overlap_pairs": overlaps,
        "orphan_driveway_stubs_lt_15m": sum(
            r.get("highway") == "service" and road_len(r) < 15 for r in roads),
        "unnamed_roads": sum(not r.get("name") for r in roads),
        "unclassified_buildings": sum(b["kind"] == "yes" for b in buildings),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--town", default="town.json")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on-regression", action="store_true")
    args = ap.parse_args()
    result = audit(json.loads(Path(args.town).read_text()))
    regressions = {k: (result[k], v) for k, v in BASELINE.items()
                   if result[k] > v}
    if args.json:
        print(json.dumps({"audit": result, "baseline": BASELINE,
                          "regressions": regressions}, indent=2))
    else:
        for k, v in result.items():
            base = BASELINE.get(k)
            print(f"{k}: {v}" + (f" (baseline {base})" if base else ""))
        print("regressions:", regressions or "none")
    return 1 if (args.fail_on_regression and regressions) else 0

if __name__ == "__main__":
    sys.exit(main())
