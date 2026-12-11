"""Geodesy audit: equirectangular project XY vs NAD83 / UTM Zone 16N (EPSG:26916).

Master-prompt section 3 requires a projected CRS with verified datum.
The build currently uses ``geo.latlon_to_meters`` (equirectangular about the
project origin). This audit quantifies, per point, the positional divergence
between that approximation and true UTM 16N (GRS80 ellipsoid, Snyder series,
sub-mm within the zone), so the migration decision is evidence-based.

Writes ``data/geodesy_audit.json``. Run: ``python scripts/audit_geodesy.py``.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rogersville_world.geo import latlon_to_meters, utm16n  # noqa: E402


def _stats(vals: list[float]) -> dict:
    return {"min": round(min(vals), 3), "max": round(max(vals), 3),
            "mean_abs": round(sum(abs(v) for v in vals) / len(vals), 3)}


def main() -> None:
    osm = json.loads((ROOT / "data" / "rogersville_osm.json").read_text(encoding="utf-8"))
    olat, olon = osm["origin"]["lat"], osm["origin"]["lon"]
    oe, on = utm16n(olat, olon)

    def compare(coords: list[list[float]]) -> tuple[list[float], list[float], list[float]]:
        dxs, dys, mags = [], [], []
        for lat, lon in coords:
            ex, ey = latlon_to_meters(lat, lon, olat, olon)
            ue, un = utm16n(lat, lon)
            dxs.append((ue - oe) - ex)
            dys.append((un - on) - ey)
            mags.append(math.hypot(dxs[-1], dys[-1]))
        return dxs, dys, mags

    def endpoints(name_sub: str) -> list[dict]:
        out = []
        for r in osm["roads"]:
            if name_sub in (r.get("name") or "").lower():
                for lbl, (lat, lon) in (("start", r["coords"][0]), ("end", r["coords"][-1])):
                    ue, un = utm16n(lat, lon)
                    ex, ey = latlon_to_meters(lat, lon, olat, olon)
                    out.append({
                        "road": r["name"], "osm_id": r["id"], "which": lbl,
                        "lat": lat, "lon": lon,
                        "utm16n_E": round(ue, 2), "utm16n_N": round(un, 2),
                        "blender_current_xy": [round(ex, 1), round(ey, 1)],
                        "blender_utm_xy": [round(ue - oe, 1), round(un - on, 1)],
                    })
        return out

    tl = next(r for r in osm["roads"] if "turner lindsey" in (r.get("name") or "").lower())
    tl_pts = [latlon_to_meters(a, b, olat, olon) for a, b in tl["coords"]]
    tl_len = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tl_pts, tl_pts[1:]))

    dxs, dys, mags = compare(tl["coords"])
    all_coords = [c for r in osm["roads"] for c in r.get("coords", [])]
    adx, ady, amag = compare(all_coords)

    # Endpoint connectivity in UTM space (other roads sharing a node < 5 m)
    def near_roads(target_latlon: list[float]) -> list[str]:
        te, tn = utm16n(*target_latlon)
        hits = []
        for r in osm["roads"]:
            if r is tl:
                continue
            for lat, lon in r.get("coords", []):
                ue, un = utm16n(lat, lon)
                if math.hypot(ue - te, un - tn) < 5.0:
                    hits.append(r.get("name") or r.get("highway") or "?")
                    break
        return sorted(set(hits))

    report = {
        "origin_latlon": {"lat": olat, "lon": olon},
        "origin_utm16n_EN": [round(oe, 2), round(on, 2)],
        "crs": "EPSG:26916 NAD83 / UTM zone 16N (GRS80 forward series)",
        "turner_lindsey": {
            "osm_way_id": tl["id"], "points": len(tl["coords"]),
            "length_m_current_projection": round(tl_len, 1),
            "endpoints": endpoints("turner lindsey"),
            "south_end_connects_to": near_roads(tl["coords"][0]),
            "north_end_connects_to": near_roads(tl["coords"][-1]),
        },
        "divergence_utm_minus_current_m": {
            "turner_lindsey": {"dx": _stats(dxs), "dy": _stats(dys), "mag_max": round(max(mags), 3)},
            "all_osm_roads": {"points": len(all_coords), "dx": _stats(adx), "dy": _stats(ady),
                              "mag_max": round(max(amag), 3),
                              "mag_mean": round(sum(amag) / len(amag), 3)},
        },
        "counts": {"roads": len(osm["roads"]), "buildings_osm": len(osm["buildings"]),
                   "water": len(osm["water"])},
    }
    out = ROOT / "data" / "geodesy_audit.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
