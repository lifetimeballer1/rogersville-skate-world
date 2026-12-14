#!/usr/bin/env python3
"""Map completeness audit: do the shipped GLB and collision rects cover the
world data (buildings.json + roads.json) they are supposed to represent?

Read-only. Imports the extractor's GLB/component machinery
(tools/extract_blender_buildings.py) rather than reimplementing it.

Measures:
  buildings  per footprint: centroid within 2 m of some GLB component hull
             (headline) + sampled area coverage of the footprint polygon.
  roads      per roads.json record (path/footway excluded, counted apart):
             3 centreline samples each within width/2 + 3 m of a GLB
             road-mesh triangle (meshes whose node name carries "Roads").
  rects      web/blender_buildings.json rects >10 m from every footprint
             (ghost blockers), worst = largest first.

Run from the repo root:  python scripts/audit_map_completeness.py
Optional: --out-json PATH writes machine-readable results.
"""
import argparse
import collections
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from rogersville_world import geo  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "extract_blender_buildings", ROOT / "tools" / "extract_blender_buildings.py")
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

EXCLUDE_ROAD_CLASSES = {"path", "footway"}


def pip(x, y, poly):
    inside = False
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[(i + 1) % len(poly)]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
    return inside


def pt_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    q = (ax + dx * t, ay + dy * t)
    return math.hypot(px - q[0], py - q[1]), q


def seg_seg_dist(p1, p2, p3, p4):
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    if cross(p3, p4, p1) * cross(p3, p4, p2) < 0 and cross(p1, p2, p3) * cross(p1, p2, p4) < 0:
        return 0.0
    return min(pt_seg(p1, p3, p4)[0], pt_seg(p2, p3, p4)[0],
               pt_seg(p3, p1, p2)[0], pt_seg(p4, p1, p2)[0])


def poly_edges(poly):
    edges = list(zip(poly, poly[1:]))
    if poly and poly[0] != poly[-1]:
        edges.append((poly[-1], poly[0]))
    return edges


def dist_pt_poly(p, poly):
    if pip(p[0], p[1], poly):
        return 0.0
    return min(pt_seg(p, a, b)[0] for a, b in poly_edges(poly))


def dist_poly_poly(a_poly, b_poly):
    return min(seg_seg_dist(a, b, c, d) for a, b in poly_edges(a_poly)
               for c, d in poly_edges(b_poly))


def bbox_of(poly):
    return (min(p[0] for p in poly), min(p[1] for p in poly),
            max(p[0] for p in poly), max(p[1] for p in poly))


class Grid:
    def __init__(self, cell):
        self.cell = cell
        self.buckets: dict[tuple[int, int], list] = {}

    def add(self, bbox, payload):
        x0, y0, x1, y1 = bbox
        c = self.cell
        for ix in range(int(x0 // c), int(x1 // c) + 1):
            for iy in range(int(y0 // c), int(y1 // c) + 1):
                self.buckets.setdefault((ix, iy), []).append(payload)

    def candidates(self, x0, y0, x1, y1):
        seen, out = set(), []
        c = self.cell
        for ix in range(int(x0 // c), int(x1 // c) + 1):
            for iy in range(int(y0 // c), int(y1 // c) + 1):
                for p in self.buckets.get((ix, iy), ()):
                    if id(p) not in seen:
                        seen.add(id(p))
                        out.append(p)
        return out


def scene_poly(utm_geom):
    return [geo.utm_to_scene(float(x), float(y)) for x, y in utm_geom]


def collect_components(gltf, reader, worlds):
    """All non-name-excluded GLB components with hull area >= 2 m2.

    Hulls are stored in scene coords [(x, -z)]; mirrors extractor.classify
    but keeps small/flat pieces the collision filters would drop, since for
    coverage any real building geometry counts."""
    comps = []
    for ni, node in enumerate(gltf.get("nodes", [])):
        if "mesh" not in node:
            continue
        name = node.get("name", "") or gltf["meshes"][node["mesh"]].get("name", "")
        if ex.EXCLUDE_RE.search(name):
            continue
        for pts in ex.components(reader, gltf, node["mesh"], worlds[ni]):
            hull_xz = ex.convex_hull([(float(p[0]), float(p[2])) for p in pts])
            if len(hull_xz) < 3:
                continue
            area = ex.polygon_area(hull_xz)
            if area < 2.0:
                continue
            hull = [(x, -z) for x, z in hull_xz]
            comps.append({"name": name, "area": area, "hull": hull, "bbox": bbox_of(hull)})
    return comps


def audit_buildings(buildings, comps):
    grid = Grid(50.0)
    for c in comps:
        grid.add(c["bbox"], c)
    results = []
    for rec in buildings:
        poly = scene_poly(rec["geom"])
        if len(poly) < 3:
            continue
        cx = sum(p[0] for p in poly) / len(poly)
        cy = sum(p[1] for p in poly) / len(poly)
        bb = bbox_of(poly)
        cands = grid.candidates(bb[0] - 2, bb[1] - 2, bb[2] + 2, bb[3] + 2)
        d_cent = min((dist_pt_poly((cx, cy), c["hull"]) for c in cands), default=float("inf"))
        # sampled area coverage at ~1 m (2 m for very large footprints)
        step = 1.0 if (bb[2] - bb[0]) * (bb[3] - bb[1]) <= 10000 else 2.0
        inside = covered = 0
        gy = bb[1] + step / 2
        cand_hulls = [c["hull"] for c in cands]
        while gy < bb[3]:
            gx = bb[0] + step / 2
            while gx < bb[2]:
                if pip(gx, gy, poly):
                    inside += 1
                    if any(pip(gx, gy, h) for h in cand_hulls):
                        covered += 1
                gx += step
            gy += step
        frac = covered / inside if inside else 0.0
        results.append({"id": rec["id"], "kind": rec.get("kind"),
                        "centroid": (round(cx, 1), round(cy, 1)),
                        "centroid_dist": round(min(d_cent, 999.0), 2),
                        "covered_centroid": d_cent <= 2.0,
                        "area_frac": round(frac, 3)})
    return results


def is_road_mesh_name(name):
    low = (name or "").lower()
    return "roads" in low and "broad" not in low


def collect_road_tris(gltf, reader, worlds):
    """Road-mesh triangle soup in scene XZ: (verts Nx2, tris Mx3, Grid of tri ids).

    Distance is measured to triangles, not vertices: ribbon stations sit
    ~20 m apart, so nearest-vertex would falsely miss built roads."""
    vert_chunks, tri_chunks = [], []
    offset = 0
    for ni, node in enumerate(gltf.get("nodes", [])):
        if "mesh" not in node:
            continue
        name = node.get("name", "") or gltf["meshes"][node["mesh"]].get("name", "")
        if not is_road_mesh_name(name):
            continue
        wm = worlds[ni]
        for prim in gltf["meshes"][node["mesh"]].get("primitives", []):
            pos = reader.read(prim["attributes"]["POSITION"])
            world = (wm[:3, :3] @ pos.T).T + wm[:3, 3]
            vert_chunks.append(np.column_stack([world[:, 0], -world[:, 2]]))
            n = len(world)
            if "indices" in prim:
                tris = reader.read(prim["indices"]).ravel().astype(np.int64).reshape(-1, 3)
            else:
                tris = np.arange(n, dtype=np.int64).reshape(-1, 3)
            tri_chunks.append(tris + offset)
            offset += n
    if not vert_chunks:
        return np.zeros((0, 2)), np.zeros((0, 3), dtype=np.int64), Grid(16.0), 0
    verts = np.concatenate(vert_chunks)
    tris = np.concatenate(tri_chunks) if tri_chunks else np.zeros((0, 3), dtype=np.int64)
    grid = Grid(16.0)
    for ti, tri in enumerate(tris):
        pts = verts[tri]
        grid.add((float(pts[:, 0].min()), float(pts[:, 1].min()),
                  float(pts[:, 0].max()), float(pts[:, 1].max())), ti)
    return verts, tris, grid, len(verts)


def dist_to_road_tris(grid, verts, tris, p, max_r):
    x, y = p
    best = float("inf")
    for ti in grid.candidates(x - max_r, y - max_r, x + max_r, y + max_r):
        a, b, c = (tuple(verts[i]) for i in tris[ti])
        if pip(x, y, [a, b, c]):
            return 0.0
        d = min(pt_seg(p, a, b)[0], pt_seg(p, b, c)[0], pt_seg(p, c, a)[0])
        if d < best:
            best = d
    return best


def sample_polyline(pts, ts=(0.2, 0.5, 0.8)):
    segs = [(a, b, math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(pts, pts[1:])]
    total = sum(s[2] for s in segs)
    if total == 0:
        return [pts[0]]
    out = []
    for t in ts:
        want = t * total
        acc = 0.0
        for a, b, ln in segs:
            if acc + ln >= want and ln > 0:
                f = (want - acc) / ln
                out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
                break
            acc += ln
        else:
            out.append(pts[-1])
    return out


def audit_roads(roads, road_data):
    verts, tris, grid, _n = road_data
    results, excluded = [], 0
    for rec in roads:
        if rec.get("highway") in EXCLUDE_ROAD_CLASSES:
            excluded += 1
            continue
        pts = scene_poly(rec["geom"])
        if len(pts) < 2:
            continue
        tol = float(rec.get("width_m") or 3.0) / 2 + 3.0
        dists = []
        for p in sample_polyline(pts):
            d = dist_to_road_tris(grid, verts, tris, p, tol + 25.0)
            dists.append(d)
        results.append({"id": rec["id"], "highway": rec.get("highway"),
                        "name": rec.get("name"), "tol": round(tol, 1),
                        "max_dist": round(min(max(dists), 999.0), 1) if dists else 999.0,
                        "covered": all(d <= tol for d in dists)})
    return results, excluded


def audit_rects(rects, buildings):
    polys = []
    grid = Grid(50.0)
    for rec in buildings:
        poly = scene_poly(rec["geom"])
        if len(poly) < 3:
            continue
        bb = bbox_of(poly)
        polys.append((rec["id"], poly, bb))
        grid.add(bb, (rec["id"], poly, bb))
    ghosts = []
    for rect in rects:
        poly = [tuple(p) for p in rect]
        if len(poly) < 3:
            continue
        bb = bbox_of(poly)
        cands = grid.candidates(bb[0] - 10, bb[1] - 10, bb[2] + 10, bb[3] + 10)
        best = float("inf")
        for _bid, bpoly, _bb in cands:
            # per-building bboxes of components were bucketed by bbox; exact
            # distance needs seg-seg (not just bbox), still cheap at this size
            best = min(best, dist_poly_poly(poly, bpoly))
        area = 0.0
        for i in range(len(poly)):
            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
            area += x1 * y2 - x2 * y1
        if best > 10.0:
            ghosts.append({"rect": rect, "area": round(abs(area) / 2, 1),
                           "nearest_m": round(best, 1) if best != float("inf") else None})
    ghosts.sort(key=lambda g: -g["area"])
    return ghosts


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--glb", default=str(ROOT / "rogersville_skate_world.glb"))
    ap.add_argument("--buildings", default=str(ROOT / "data/world/buildings.json"))
    ap.add_argument("--roads", default=str(ROOT / "data/world/roads.json"))
    ap.add_argument("--rects", default=str(ROOT / "web/blender_buildings.json"))
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args()

    t0 = time.time()
    glb_path = Path(args.glb)
    if not glb_path.exists():
        print(f"FAIL: plain GLB missing: {glb_path}")
        return 1
    print(f"GLB {glb_path} ({glb_path.stat().st_size/1e6:.1f}MB, "
          f"mtime {time.strftime('%Y-%m-%d %H:%M', time.localtime(glb_path.stat().st_mtime))})")
    gltf, bin_chunk = ex.load_glb(glb_path)
    reader = ex.AccessorReader(gltf, bin_chunk)
    worlds = ex.world_matrices(gltf)
    buildings = json.load(open(args.buildings))["records"]
    roads = json.load(open(args.roads))["records"]
    rects = json.load(open(args.rects))["rects"]

    print("collecting GLB components...", flush=True)
    comps = collect_components(gltf, reader, worlds)
    print(f"  {len(comps)} components (area>=2m2, name-filtered)  [{time.time()-t0:.0f}s]", flush=True)

    bres = audit_buildings(buildings, comps)
    by_kind: dict[str, list] = collections.defaultdict(list)
    for r in bres:
        by_kind[r["kind"]].append(r)
    n_cov = sum(1 for r in bres if r["covered_centroid"])
    print(f"\nBUILDINGS covered (centroid<=2m): {n_cov}/{len(bres)} = {100*n_cov/max(1,len(bres)):.1f}%")
    print(f"{'kind':14s} {'n':>5s} {'covered':>8s} {'%':>6s} {'meanAreaFrac':>12s}")
    for kind in sorted(by_kind, key=str):
        rs = by_kind[kind]
        cov = sum(1 for r in rs if r["covered_centroid"])
        maf = sum(r["area_frac"] for r in rs) / len(rs)
        print(f"{str(kind):14s} {len(rs):5d} {cov:8d} {100*cov/len(rs):5.1f}% {maf:12.3f}")
    missing = sorted((r for r in bres if not r["covered_centroid"]),
                     key=lambda r: -r["centroid_dist"])
    print("worst-20 missing buildings (id kind centroid centroid_dist area_frac):")
    for r in missing[:20]:
        print(f"  {r['id']} {r['kind']} {r['centroid']} d={r['centroid_dist']} frac={r['area_frac']}")

    print("\ncollecting GLB road triangles (Roads-named meshes)...", flush=True)
    road_data = collect_road_tris(gltf, reader, worlds)
    nverts = road_data[3]
    print(f"  {nverts} road vertices, {len(road_data[1])} tris  [{time.time()-t0:.0f}s]", flush=True)
    rres, rexcl = audit_roads(roads, road_data)
    rcov = sum(1 for r in rres if r["covered"])
    print(f"\nROADS covered (all samples <= width/2+3m): {rcov}/{len(rres)} = "
          f"{100*rcov/max(1,len(rres)):.1f}%  (excluded path/footway records: {rexcl})")
    by_hw: dict[str, list] = collections.defaultdict(list)
    for r in rres:
        by_hw[r["highway"]].append(r)
    print(f"{'highway':14s} {'n':>5s} {'covered':>8s} {'%':>6s}")
    for hw in sorted(by_hw, key=str):
        rs = by_hw[hw]
        cov = sum(1 for r in rs if r["covered"])
        print(f"{str(hw):14s} {len(rs):5d} {cov:8d} {100*cov/len(rs):5.1f}%")
    rmiss = sorted((r for r in rres if not r["covered"]), key=lambda r: -r["max_dist"])
    print("worst-20 missing roads (id highway name max_dist tol):")
    for r in rmiss[:20]:
        print(f"  {r['id']} {r['highway']} {r['name']!r} max_d={r['max_dist']} tol={r['tol']}")

    ghosts = audit_rects(rects, buildings)
    print(f"\nRECTS: {len(rects)} rects, ghost (>10m from any footprint): {len(ghosts)}")
    print("worst-20 ghosts (area, nearest_m, rect):")
    for g in ghosts[:20]:
        print(f"  area={g['area']} nearest={g['nearest_m']} rect={g['rect']}")

    print(f"\nelapsed {time.time()-t0:.0f}s")
    if args.out_json:
        out = {"buildings": bres, "roads": rres, "ghosts": ghosts,
               "components": len(comps), "road_vertices": nverts,
               "roads_excluded": rexcl}
        Path(args.out_json).write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(f"wrote {args.out_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
