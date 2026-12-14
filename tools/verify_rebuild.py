#!/usr/bin/env python3
"""Verify a rebuilt world tree before publishing (read-only).

Checks, against the files as built on disk:
  (a) packed/chunked GLBs exist; node/mesh/material counts, estimated
      triangles, packed size;
  (b) downtown frontage collision rects (slice-6 pull ids) sit at the
      pulled mass face: front edge 6.55 m from the Co91 centreline
      (OSM way 7783603), per blender_scene.PULL_TO_SIDEWALK_IDS;
  (c) web/ground.json bounds cover the 3x3 chunk-tile union and
      ground.bin size matches cols*rows*2;
  (d) every sign_png referenced by data/world/businesses.json resolves
      in assets/textures/signs/;
  (e) data/world/dressing.json schema sanity + counts by type/src.

Usage: python tools/verify_rebuild.py [--packed PATH] [--plain PATH] ...
Exits nonzero iff any check FAILs (WARNs do not fail).
"""
import argparse
import collections
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from rogersville_world import geo  # noqa: E402

FRONTAGE_IDS = ["642668949", "642669183", "642669181", "642669189", "642669182"]
CO91_WAY = "7783603"
PULL_TARGET_M = 6.55
# Chunk tile union (tools/chunk_glb.py X_EDGES/Z_EDGES, gltf z -> scene y=-z).
CHUNK_UNION = (-712.0, 6100.0, -3512.0, 4500.0)
ALLOWED_TYPES = {"driveway", "fence", "mailbox", "hydrant", "bin"}
CONF_VOCAB = {"measured", "seen", "estimated", "unknown"}

rows: list[tuple[str, str, str]] = []


def report(ok: bool, check: str, detail: str, warn: bool = False):
    rows.append(("WARN" if warn else ("PASS" if ok else "FAIL"), check, detail))


def glb_json(path: Path):
    data = path.read_bytes()
    if data[:4] != b"glTF":
        raise ValueError("not a GLB")
    ln = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + ln]), len(data)


def glb_stats(path: Path):
    j, size = glb_json(path)
    tris = 0
    for node in j.get("nodes", []):
        if "mesh" not in node:
            continue
        for prim in j["meshes"][node["mesh"]].get("primitives", []):
            if "indices" in prim:
                tris += j["accessors"][prim["indices"]]["count"] // 3
            else:
                tris += j["accessors"][prim["attributes"]["POSITION"]]["count"] // 3
    return {"size": size, "nodes": len(j.get("nodes", [])), "meshes": len(j.get("meshes", [])),
            "materials": len(j.get("materials", [])), "tris_est": tris,
            "ext": j.get("extensionsUsed", [])}


def pt_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    q = (ax + dx * t, ay + dy * t)
    return math.hypot(px - q[0], py - q[1]), q


def seg_seg(p1, p2, p3, p4):
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    if cross(p3, p4, p1) * cross(p3, p4, p2) < 0 and cross(p1, p2, p3) * cross(p1, p2, p4) < 0:
        return 0.0, p1, p3
    cands = []
    d, q = pt_seg(p1, p3, p4); cands.append((d, p1, q))
    d, q = pt_seg(p2, p3, p4); cands.append((d, p2, q))
    d, q = pt_seg(p3, p1, p2); cands.append((d, q, p3))
    d, q = pt_seg(p4, p1, p2); cands.append((d, q, p4))
    return min(cands, key=lambda c: c[0])


def poly_edges(poly):
    edges = list(zip(poly, poly[1:]))
    if poly and poly[0] != poly[-1]:
        edges.append((poly[-1], poly[0]))
    return edges


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def point_in_poly(x, y, poly):
    inside = False
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[(i + 1) % len(poly)]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
    return inside


def check_glbs(args):
    packed = Path(args.packed)
    if not packed.exists():
        report(False, "glb.packed exists", f"{packed} missing")
    else:
        try:
            s = glb_stats(packed)
            ok = s["nodes"] > 0 and s["meshes"] > 0 and "EXT_meshopt_compression" in s["ext"]
            report(ok, "glb.packed",
                   f"{packed.name}: {s['size']/1e6:.1f}MB nodes={s['nodes']} meshes={s['meshes']} "
                   f"mats={s['materials']} tris_est={s['tris_est']} ext={','.join(s['ext'])}")
        except Exception as e:  # noqa: BLE001
            report(False, "glb.packed", f"{packed}: {e}")
    for label, p in (("glb.plain", args.plain), ("glb.chunked", args.chunked),
                     ("glb.merged", args.merged), ("glb.collision", args.collision_glb)):
        path = Path(p)
        if not path.exists():
            report(True, label, f"{path.name} absent (intermediate, optional)", warn=True)
            continue
        try:
            s = glb_stats(path)
            report(s["nodes"] > 0, label,
                   f"{path.name}: {s['size']/1e6:.1f}MB nodes={s['nodes']} meshes={s['meshes']} "
                   f"mats={s['materials']} tris_est={s['tris_est']}")
        except Exception as e:  # noqa: BLE001
            report(False, label, f"{path}: {e}")


def _footprint_box_params(pts_m):
    """Replica of blender_scene._footprint_box_params (vertex-average centre,
    longest-edge angle, rotated-bbox dims, midpoint recentre)."""
    uniq = pts_m[:-1] if len(pts_m) > 2 and pts_m[0] == pts_m[-1] else pts_m
    cx = sum(p[0] for p in uniq) / len(uniq)
    cy = sum(p[1] for p in uniq) / len(uniq)
    best_len, best_ang = -1.0, 0.0
    for a, b in zip(uniq, uniq[1:] + uniq[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dy * dy
        if l2 > best_len:
            best_len, best_ang = l2, math.atan2(dy, dx)
    ca, sa = math.cos(-best_ang), math.sin(-best_ang)
    lxs = [(p[0] - cx) * ca - (p[1] - cy) * sa for p in uniq]
    lys = [(p[0] - cx) * sa + (p[1] - cy) * ca for p in uniq]
    sx = max(4.0, max(lxs) - min(lxs))
    sy = max(4.0, max(lys) - min(lys))
    midx, midy = (min(lxs) + max(lxs)) / 2, (min(lys) + max(lys)) / 2
    ca2, sa2 = math.cos(best_ang), math.sin(best_ang)
    cx, cy = cx + midx * ca2 - midy * sa2, cy + midx * sa2 + midy * ca2
    return cx, cy, sx, sy, best_ang


def _sidewalk_pull(cx, cy, sx, sy, ang, co91_pts):
    """Replica of blender_scene._sidewalk_pull: face-normal shift so the
    road face sits PULL_TARGET_M from the Co91 centreline."""
    def _near(x_, y_):
        bd, bq = 1e18, None
        for a_, b_ in zip(co91_pts, co91_pts[1:]):
            dx_, dy_ = b_[0] - a_[0], b_[1] - a_[1]
            l2 = dx_ * dx_ + dy_ * dy_
            t = 0.0 if l2 <= 1e-12 else max(0.0, min(1.0, ((x_ - a_[0]) * dx_ + (y_ - a_[1]) * dy_) / l2))
            q = (a_[0] + dx_ * t, a_[1] + dy_ * t)
            d = math.hypot(x_ - q[0], y_ - q[1])
            if d < bd:
                bd, bq = d, q
        return bd, bq

    _bd, _bq = _near(cx, cy)
    if _bq is None:
        return 0.0, 0.0, 0.0
    ca, sa = math.cos(ang), math.sin(ang)
    rvx, rvy = _bq[0] - cx, _bq[1] - cy
    rlx, rly = rvx * ca + rvy * sa, -rvx * sa + rvy * ca
    if abs(rlx) * sy >= abs(rly) * sx:
        fs = 1 if rlx >= 0 else -1
        fx, fy = cx + fs * (sx / 2) * ca, cy + fs * (sx / 2) * sa
        nx, ny = fs * ca, fs * sa
    else:
        fs = 1 if rly >= 0 else -1
        fx, fy = cx - fs * (sy / 2) * sa, cy + fs * (sy / 2) * ca
        nx, ny = -fs * sa, fs * ca
    fd, _fq = _near(fx, fy)
    off = max(0.0, fd - PULL_TARGET_M)
    return nx * off, ny * off, off


def check_frontage(args):
    buildings = {r["id"]: r for r in json.load(open(args.buildings))["records"]}
    roads = json.load(open(args.roads))["records"]
    rects = json.load(open(args.collision))["rects"]
    co91 = []
    for rec in roads:
        if rec["id"].split("/")[-1].split("#")[0] == CO91_WAY:
            co91 += [tuple(geo.utm_to_scene(float(x), float(y))) for x, y in rec["geom"]]
    if len(co91) < 2:
        report(False, "frontage.co91", f"Co91 way {CO91_WAY} not found in {args.roads}")
        return
    road_segs = list(zip(co91, co91[1:]))

    def dist_to_road(segs):
        best = None
        for a, b in segs:
            for c, d in road_segs:
                dist, _, q = seg_seg(a, b, c, d)
                if best is None or dist < best[0]:
                    best = (dist, q)
        return best

    for fid in FRONTAGE_IDS:
        rec = buildings.get(f"osm/way/{fid}")
        if rec is None:
            report(False, f"frontage.{fid}", "no footprint in buildings.json")
            continue
        fp = [geo.utm_to_scene(float(x), float(y)) for x, y in rec["geom"]]
        fp_edges = poly_edges(fp)
        fc = centroid(fp)
        d_fp, road_pt = dist_to_road(fp_edges)
        # predicted pulled centre via the builder's own face-normal pull
        # (blender_scene._sidewalk_pull), not a centroid-direction estimate.
        bcx, bcy, bsx, bsy, bang = _footprint_box_params(fp)
        pdx, pdy, poff = _sidewalk_pull(bcx, bcy, bsx, bsy, bang, co91)
        pred = (bcx + pdx, bcy + pdy)
        # candidate rect: centroid nearest the predicted pulled centre
        best = None
        for rect in rects:
            rc = centroid([tuple(p) for p in rect])
            dc = math.hypot(rc[0] - pred[0], rc[1] - pred[1])
            if dc <= 15.0 and (best is None or dc < best[0]):
                best = (dc, rect, rc)
        if best is None:
            report(False, f"frontage.{fid}",
                   f"footprint front {d_fp:.1f}m from Co91 (builder pull off={poff:.1f}m); "
                   f"no rect within 15m of pulled centre {pred}")
            continue
        _, rect, rc = best
        rect_poly = [tuple(p) for p in rect]
        d_rect, _ = dist_to_road(poly_edges(rect_poly))
        pred_in = point_in_poly(pred[0], pred[1], rect_poly)
        old_in = point_in_poly(fc[0], fc[1], rect_poly)
        def _poly_area(poly):
            s = 0.0
            for i in range(len(poly)):
                x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
                s += x1 * y2 - x2 * y1
            return abs(s) / 2.0
        ratio = _poly_area(rect_poly) / max(1.0, _poly_area(fp))
        # PASS needs the pulled mass itself: front at target, pulled centre
        # inside the rect, and mass-sized area (not a road/overlay strip).
        ok = abs(d_rect - PULL_TARGET_M) <= 1.0 and pred_in and ratio >= 0.25
        report(ok, f"frontage.{fid}",
               f"footprint front {d_fp:.1f}m from Co91 (builder pull off={poff:.1f}m); "
               f"rect front {d_rect:.1f}m (target {PULL_TARGET_M}m, offset "
               f"{d_rect - PULL_TARGET_M:+.1f}m); pred_in={pred_in} old_in={old_in} "
               f"rect_area_ratio={ratio:.2f}")


def check_ground(args):
    meta_path = Path(args.ground)
    if not meta_path.exists():
        report(False, "ground.exists", f"{meta_path} missing")
        return
    meta = json.load(open(meta_path))
    x0 = float(meta["minx"]); y0 = float(meta["miny"])
    x1 = x0 + meta["cols"] * meta["step"]; y1 = y0 + meta["rows"] * meta["step"]
    ux0, ux1, uy0, uy1 = CHUNK_UNION
    ok = x0 <= ux0 and y0 <= uy0 and x1 >= ux1 and y1 >= uy1
    report(ok, "ground.bounds",
           f"x[{x0:.0f},{x1:.0f}) y[{y0:.0f},{y1:.0f}) vs chunk union "
           f"x[{ux0:.0f},{ux1:.0f}] y[{uy0:.0f},{uy1:.0f}]")
    bin_path = meta_path.parent / meta.get("file", "ground.bin")
    if bin_path.exists():
        expect = int(meta["cols"]) * int(meta["rows"]) * 2
        actual = bin_path.stat().st_size
        report(actual == expect, "ground.bin size", f"{actual} bytes, expect {expect}")
    else:
        report(False, "ground.bin size", f"{bin_path} missing")


def check_signs(args):
    signs = {p.name for p in Path(args.signs_dir).glob("*.png")}
    biz = json.load(open(args.businesses))["records"]
    missing = [(r["id"], r["sign_png"]) for r in biz
               if r.get("sign_png") and r["sign_png"] not in signs]
    report(not missing, "signs.resolve",
           f"{len(signs)} PNGs in dir; missing refs: {missing if missing else 'none'}")


def check_dressing(args):
    path = Path(args.dressing)
    if not path.exists():
        report(False, "dressing.exists", f"{path} missing")
        return
    doc = json.load(open(path))
    recs = doc.get("records", [])
    bad = []
    for r in recs:
        geom = r.get("geom") or []
        ok = (r.get("type") in ALLOWED_TYPES and r.get("conf") in CONF_VOCAB
              and isinstance(r.get("src"), list) and len(geom) >= 1
              and all(isinstance(p, (list, tuple)) and len(p) == 2
                      and all(isinstance(v, (int, float)) for v in p) for p in geom))
        if not ok:
            bad.append(r.get("id", "?"))
    by_type = collections.Counter(r["type"] for r in recs)
    by_src = collections.Counter("+".join(r.get("src") or []) for r in recs)
    report(not bad, "dressing.schema",
           f"{len(recs)} records by_type={dict(by_type)} by_src={dict(by_src)} "
           f"bad={bad[:5] if bad else 'none'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--packed", default=str(ROOT / "assets/imported/rogersville_blender.glb"))
    ap.add_argument("--plain", default=str(ROOT / "rogersville_skate_world.glb"))
    ap.add_argument("--chunked", default=str(ROOT / "rogersville_skate_world_chunked.glb"))
    ap.add_argument("--merged", default=str(ROOT / "rogersville_skate_world_merged.glb"))
    ap.add_argument("--collision-glb", default=str(ROOT / "rogersville_collision.glb"))
    ap.add_argument("--collision", default=str(ROOT / "web/blender_buildings.json"))
    ap.add_argument("--ground", default=str(ROOT / "web/ground.json"))
    ap.add_argument("--buildings", default=str(ROOT / "data/world/buildings.json"))
    ap.add_argument("--roads", default=str(ROOT / "data/world/roads.json"))
    ap.add_argument("--businesses", default=str(ROOT / "data/world/businesses.json"))
    ap.add_argument("--dressing", default=str(ROOT / "data/world/dressing.json"))
    ap.add_argument("--signs-dir", default=str(ROOT / "assets/textures/signs"))
    args = ap.parse_args()

    check_glbs(args)
    check_frontage(args)
    check_ground(args)
    check_signs(args)
    check_dressing(args)

    width = max((len(c) for _, c, _ in rows), default=0)
    for status, check, detail in rows:
        print(f"{status:4s}  {check:<22s} {detail}")
    fails = sum(1 for s, _, _ in rows if s == "FAIL")
    warns = sum(1 for s, _, _ in rows if s == "WARN")
    print(f"\n{len(rows)} checks: {sum(1 for s,_,_ in rows if s=='PASS')} PASS, "
          f"{fails} FAIL, {warns} WARN")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
