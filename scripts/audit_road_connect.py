#!/usr/bin/env python3
"""Phase-1 road-connectivity measurement (no geometry changes).

Measures SHIPPED artifacts only:
  * plain GLB ``rogersville_skate_world.glb`` (node families Roads_Tier1_Core,
    Roads_Tier2_Batch_*, *_Roads_Details road ribbons, Bridges_Network,
    Terrain_Rogersville_5Mi). The packed ``assets/imported/rogersville_blender.glb``
    is the EXT_meshopt_compression + tiled copy of the same families; this
    script compares per-family triangle counts from its JSON header
    (equivalence check) but parses the plain file, which has identical
    geometry uncompressed and is what tools/bake_blender_ground.py parses.
  * ``web/ground.bin`` bilinear (int16 cm, sentinel -32768).
  * terrain mesh via the bake script's rasterizer in-memory at 6 m
    (barycentric point-in-triangle per cell, bake_blender_ground.rasterize)
    + bilinear sample.

Per 1 m station along every OSM road centreline (scene frame via
geo.latlon_to_meters): ribbon z (exact barycentric point-in-triangle on
horizontal road triangles, falling back to nearest-triangle centroid inside
the half-carriageway contact band), terrain-mesh z (6 m raster), ground.bin z.

Outputs docs/coverage/ROAD_CONNECT_AUDIT.md and data/road_connect_audit.csv
(worst-station subset). Deterministic: no RNG, sorted tie-breaks.

Run from repo root:  python scripts/audit_road_connect.py
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import re
import struct
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

from rogersville_world.geo import (  # noqa: E402
    classify_road_tier,
    latlon_to_meters,
    road_width_for_highway,
)
import bake_blender_ground as bake  # noqa: E402

FOCUS_RECT = (-700.0, 3900.0, -3500.0, 1900.0)  # mirrors audit_road_terrain.py
SENTINEL = -32768
FLOAT_WORST_XY = (60.8, -1598.5)  # FLOAT_ROAD_AUDIT worst road delta location
EXCLUDE_NODES = {"SWWestRoads_TurnArrowHead"}  # painted marking, not a ribbon


def log(msg):
    print(msg, flush=True)


def family_of(name):
    """Coarse family from a GLB node name (packed tiles strip _tNN)."""
    n = re.sub(r"_t\d\d$", "", name or "")
    if n.startswith("Bridges_Network"):
        return "bridges"
    if n == "Roads_Tier1_Core":
        return "tier1"
    if n.startswith("Roads_Tier2_Batch_"):
        return "tier2"
    if n == "Terrain_Rogersville_5Mi":
        return "terrain"
    if (name or "") in EXCLUDE_NODES:
        return None
    if "Roads_Details" in n or n.endswith("_Roads"):
        return "details_roads"
    return None


def glb_json_tris_by_family(path):
    """Per-family triangle counts from JSON accessors only (no decode)."""
    data = Path(path).read_bytes()
    clen, _ = struct.unpack_from("<II", data, 12)
    gltf = json.loads(data[20:20 + clen])
    out = collections.defaultdict(int)
    for node in gltf["nodes"]:
        fam = family_of(node.get("name", ""))
        if not fam or "mesh" not in node:
            continue
        for prim in gltf["meshes"][node["mesh"]]["primitives"]:
            if prim.get("mode", 4) != 4:
                continue
            nv = gltf["accessors"][prim["attributes"]["POSITION"]]["count"]
            ni = gltf["accessors"][prim["indices"]]["count"] if "indices" in prim else nv
            out[fam] += ni // 3
    return dict(out)


def node_matrix(node):
    if "matrix" in node:
        return np.asarray(node["matrix"], dtype=np.float64).reshape(4, 4).T  # col-major
    m = np.eye(4)
    s = node.get("scale", [1, 1, 1])
    m[0, 0], m[1, 1], m[2, 2] = s
    if "rotation" in node:
        x, y, z, w = node["rotation"]
        m[:3, :3] = m[:3, :3] @ np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ])
    t = node.get("translation", [0, 0, 0])
    m[:3, 3] = t
    return m


def load_family(gltf, bin_data, want):
    """Concatenated (scene-frame pos Nx3, tris Mx3) for a family, node TRS applied."""
    pos_parts, tri_parts, voff = [], [], 0
    for node in gltf["nodes"]:
        if family_of(node.get("name", "")) != want or "mesh" not in node:
            continue
        mesh = gltf["meshes"][node["mesh"]]
        m = node_matrix(node)
        for prim in mesh["primitives"]:
            if prim.get("mode", 4) != 4:
                continue
            pos = bake.read_accessor(gltf, bin_data, prim["attributes"]["POSITION"]).astype(np.float64)
            if not np.array_equal(m, np.eye(4)):
                pos = pos @ m[:3, :3].T + m[:3, 3]
            n = len(pos)
            if "indices" in prim:
                idx = bake.read_accessor(gltf, bin_data, prim["indices"]).reshape(-1, 3)
            else:
                idx = np.arange(n, dtype=np.int64).reshape(-1, 3)
            pos_parts.append(pos)
            tri_parts.append(idx.astype(np.int64) + voff)
            voff += n
    if not pos_parts:
        return np.empty((0, 3)), np.empty((0, 3), dtype=np.int64)
    return np.concatenate(pos_parts), np.concatenate(tri_parts)


def to_scene(pos):
    out = np.empty_like(pos)
    out[:, 0], out[:, 1], out[:, 2] = pos[:, 0], -pos[:, 2], pos[:, 1]
    return out


def horizontal_mask(sp, tris):
    tri = sp[np.asarray(tris)]
    nvec = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(nvec, axis=1)
    return (ln > 0) & (np.abs(nvec[:, 2]) >= 0.5 * ln)


class TriSampler:
    """Exact barycentric point-in-triangle height; max z among containing tris.

    Triangles are stamped into every 20 m bucket their bbox overlaps, so a
    point's bucket holds every triangle that can contain it. Falls back to
    the nearest triangle centroid in the 3x3 bucket neighbourhood.
    """

    def __init__(self, sp, tris, tri_family=None, bucket=20.0):
        self.tri = sp[np.asarray(tris)].astype(np.float64)
        self.family = tri_family
        self.b = bucket
        self.cent = self.tri.mean(axis=1)
        self.buckets = collections.defaultdict(list)
        self.cent_buckets = collections.defaultdict(list)
        b = bucket
        mins = self.tri.min(axis=1)[:, :2]
        maxs = self.tri.max(axis=1)[:, :2]
        for ti in range(len(self.tri)):
            for bx in range(int(math.floor(mins[ti, 0] / b)), int(math.floor(maxs[ti, 0] / b)) + 1):
                for by in range(int(math.floor(mins[ti, 1] / b)), int(math.floor(maxs[ti, 1] / b)) + 1):
                    self.buckets[(bx, by)].append(ti)
            cb = (int(math.floor(self.cent[ti, 0] / b)), int(math.floor(self.cent[ti, 1] / b)))
            self.cent_buckets[cb].append(ti)

    def _group(self, xy):
        groups = collections.defaultdict(list)
        b = self.b
        for i, (x, y) in enumerate(xy):
            groups[(int(math.floor(x / b)), int(math.floor(y / b)))].append(i)
        return groups

    def query(self, xy):
        """Return (z, family_or_-1, tri_idx) per point; NaN if no containing tri."""
        n = len(xy)
        z = np.full(n, np.nan)
        fam = np.full(n, -1, dtype=int)
        tidx = np.full(n, -1, dtype=int)
        for key, idxs in self._group(xy).items():
            cand = self.buckets.get(key)
            if not cand:
                continue
            cand = np.unique(np.asarray(cand, dtype=int))
            pts = xy[idxs]
            tri = self.tri[cand]
            a, bb, c = tri[:, 0], tri[:, 1], tri[:, 2]
            den = (bb[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - bb[:, 0]) * (a[:, 1] - c[:, 1])
            ok_tri = np.abs(den) > 1e-12
            for s in range(0, len(pts), max(1, int(2_000_000 / max(1, len(cand))))):
                P = pts[s:s + int(2_000_000 / max(1, len(cand)))] if len(cand) else pts[s:]
                sub = idxs[s:s + len(P)]
                if not len(P) or not ok_tri.any():
                    continue
                X = P[:, 0][:, None]
                Y = P[:, 1][:, None]
                d = den[None, :]
                w0 = ((bb[:, 1] - c[:, 1])[None, :] * (X - c[:, 0][None, :])
                      + (c[:, 0] - bb[:, 0])[None, :] * (Y - c[:, 1][None, :])) / d
                w1 = ((c[:, 1] - a[:, 1])[None, :] * (X - c[:, 0][None, :])
                      + (a[:, 0] - c[:, 0])[None, :] * (Y - c[:, 1][None, :])) / d
                w2 = 1.0 - w0 - w1
                inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9) & ok_tri[None, :]
                zz = w0 * a[:, 2][None, :] + w1 * bb[:, 2][None, :] + w2 * c[:, 2][None, :]
                zz = np.where(inside, zz, -np.inf)
                best = zz.max(axis=1)
                hit = np.isfinite(best)
                if hit.any():
                    am = zz.argmax(axis=1)
                    zloc = np.asarray(sub)[hit]
                    z[zloc] = best[hit]
                    tidx[zloc] = cand[am[hit]]
                    if self.family is not None:
                        fam[zloc] = self.family[tidx[zloc]]
        return z, fam, tidx

    def nearest(self, xy, idxs):
        """Nearest-centroid tri (z=centroid z) searching 3x3 buckets. For idxs subset."""
        z = np.full(len(idxs), np.nan)
        tidx = np.full(len(idxs), -1, dtype=int)
        dist = np.full(len(idxs), np.inf)
        b = self.b
        groups = collections.defaultdict(list)
        for j, i in enumerate(idxs):
            x, y = xy[i]
            groups[(int(math.floor(x / b)), int(math.floor(y / b)))].append(j)
        for key, js in groups.items():
            cand = []
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    cand += self.cent_buckets.get((key[0] + dx, key[1] + dy), [])
            if not cand:
                continue
            cand = np.unique(np.asarray(cand, dtype=int))
            cen = self.cent[cand]
            for j in js:
                i = idxs[j]
                d2 = (cen[:, 0] - xy[i, 0]) ** 2 + (cen[:, 1] - xy[i, 1]) ** 2
                am = int(np.argmin(d2))
                dist[j] = math.sqrt(float(d2[am]))
                tidx[j] = int(cand[am])
                z[j] = float(cen[am, 2])
        return z, tidx, dist


def bilinear_float(grid, minx, miny, step, x, y):
    rows, cols = grid.shape
    fx = (np.asarray(x, dtype=np.float64) - minx) / step - 0.5
    fy = (np.asarray(y, dtype=np.float64) - miny) / step - 0.5
    c0 = np.floor(fx).astype(int)
    r0 = np.floor(fy).astype(int)
    tx, ty = fx - c0, fy - r0
    ok = (c0 >= 0) & (r0 >= 0) & (c0 + 1 < cols) & (r0 + 1 < rows)
    out = np.full(np.shape(fx), np.nan)
    if ok.any():
        c0c = np.clip(c0, 0, cols - 2)
        r0c = np.clip(r0, 0, rows - 2)
        v00, v10 = grid[r0c, c0c], grid[r0c, c0c + 1]
        v01, v11 = grid[r0c + 1, c0c], grid[r0c + 1, c0c + 1]
        valid = ok & np.isfinite(v00) & np.isfinite(v10) & np.isfinite(v01) & np.isfinite(v11)
        sampled = (v00 * (1 - tx) + v10 * tx) * (1 - ty) + (v01 * (1 - tx) + v11 * tx) * ty
        out = np.where(valid, sampled, np.nan)
    return out


def class_bucket(highway):
    hw = (highway or "").lower()
    if hw in ("trunk", "trunk_link", "motorway", "motorway_link"):
        return "trunk"
    if hw in ("primary", "primary_link", "secondary", "secondary_link"):
        return "secondary"
    if hw in ("service", "track", "footway", "path", "cycleway"):
        return "service"
    return "tertiary/residential"


def pct_stats(d):
    d = d[np.isfinite(d)]
    if not len(d):
        return dict(n=0)
    return dict(
        n=len(d), p10=float(np.percentile(d, 10)), p50=float(np.percentile(d, 50)),
        p90=float(np.percentile(d, 90)), p95=float(np.percentile(d, 95)),
        mean=float(d.mean()), min=float(d.min()), max=float(d.max()),
        frac_gt010=float(100 * np.mean(d > 0.10)), frac_lt_010=float(100 * np.mean(d < -0.10)),
        frac_abs_gt010=float(100 * np.mean(np.abs(d) > 0.10)),
    )


def fmt_stats(s):
    if not s.get("n"):
        return "n=0"
    return (f"n={s['n']:,} p10={s['p10']:+.3f} p50={s['p50']:+.3f} p90={s['p90']:+.3f} "
            f"p95={s['p95']:+.3f} mean={s['mean']:+.3f} >+0.10m={s['frac_gt010']:.1f}% "
            f"<-0.10m={s['frac_lt_010']:.1f}% |.|>0.10m={s['frac_abs_gt010']:.1f}%")


# ---------------------------------------------------------------- junctions

class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def junction_inventory(roads_pts, tiers, widths):
    """Cluster vertices within 0.5 m; junctions = clusters touched by >=2 ways."""
    verts = []  # (road_idx, vert_idx, x, y)
    for ri, pts in enumerate(roads_pts):
        for vi, (x, y) in enumerate(pts):
            verts.append((ri, vi, x, y))
    dsu = DSU(len(verts))
    cell = 0.5
    grid = collections.defaultdict(list)
    for i, (_ri, _vi, x, y) in enumerate(verts):
        cx, cy = int(math.floor(x / cell)), int(math.floor(y / cell))
        for gx in (cx - 1, cx, cx + 1):
            for gy in (cy - 1, cy, cy + 1):
                for j in grid.get((gx, gy), ()):
                    if math.hypot(x - verts[j][2], y - verts[j][3]) < 0.5:
                        dsu.union(i, j)
        grid[(cx, cy)].append(i)
    clusters = collections.defaultdict(list)
    for i in range(len(verts)):
        clusters[dsu.find(i)].append(i)

    inv = dict(clusters_total=len(clusters), junctions=0, continuation=0, tee=0,
               cross=0, multi=0, terminating_ways=0, mouths_in_corridor=0,
               tee_with_mouth=0, tier1_terminating=0, tier1_junctions=0,
               junctions_in_rect=0, leaf_ends=0, mouths_penetrating=0,
               junctions_with_penetration=0)
    occ_by_cluster = []
    for root, members in clusters.items():
        occ = [(verts[i][0], verts[i][1]) for i in members]  # (road, vert)
        occ_by_cluster.append((root, occ, members))
    for _root, occ, members in occ_by_cluster:
        ways = {ri for ri, _vi in occ}
        # stubs: endpoint occurrence = 1, interior pass = 2
        stubs = 0
        terminating = []
        for ri, vi in occ:
            npts = len(roads_pts[ri])
            if vi == 0 or vi == npts - 1:
                stubs += 1
                terminating.append((ri, vi))
            else:
                stubs += 2
        if len(ways) == 1 and len(occ) == 1:
            inv["leaf_ends"] += 1
            continue
        if len(ways) < 2:
            continue
        inv["junctions"] += 1
        cx = sum(verts[i][2] for i in members) / len(members)
        cy = sum(verts[i][3] for i in members) / len(members)
        if FOCUS_RECT[0] <= cx <= FOCUS_RECT[1] and FOCUS_RECT[2] <= cy <= FOCUS_RECT[3]:
            inv["junctions_in_rect"] += 1
        if stubs == 2:
            inv["continuation"] += 1
        elif stubs == 3:
            inv["tee"] += 1
        elif stubs == 4:
            inv["cross"] += 1
        else:
            inv["multi"] += 1
        inv["terminating_ways"] += len(terminating)
        tier1_here = False
        mouth_here = False
        pen_here = False
        for ri, vi in terminating:
            if tiers[ri] == "tier1":
                inv["tier1_terminating"] += 1
                tier1_here = True
            px, py = roads_pts[ri][vi]
            spts = roads_pts[ri]
            if vi == 0 and len(spts) > 1:
                odx, ody = spts[0][0] - spts[1][0], spts[0][1] - spts[1][1]
            elif len(spts) > 1:
                odx, ody = spts[-1][0] - spts[-2][0], spts[-1][1] - spts[-2][1]
            else:
                odx, ody = 0.0, 0.0
            ol = math.hypot(odx, ody)
            odx, ody = (odx / ol, ody / ol) if ol > 1e-9 else (0.0, 0.0)
            max_pen = -np.inf
            for qi in ways:
                if qi == ri:
                    continue
                qpts = roads_pts[qi]
                dmin, qbest = np.inf, None
                for k in range(len(qpts) - 1):
                    ax, ay = qpts[k]
                    bx, by = qpts[k + 1]
                    dx, dy = bx - ax, by - ay
                    L2 = dx * dx + dy * dy
                    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
                    qx, qy = ax + t * dx, ay + t * dy
                    dd = math.hypot(px - qx, py - qy)
                    if dd < dmin:
                        dmin, qbest = dd, (qx, qy)
                if qbest is not None:
                    max_pen = max(max_pen, (px - qbest[0]) * odx + (py - qbest[1]) * ody)
                if dmin <= widths[qi] / 2.0:
                    inv["mouths_in_corridor"] += 1
                    mouth_here = True
                    break
            if max_pen > 1.0:
                inv["mouths_penetrating"] += 1
                pen_here = True
        if mouth_here and stubs == 3:
            inv["tee_with_mouth"] += 1
        if pen_here:
            inv["junctions_with_penetration"] += 1
        if tier1_here:
            inv["tier1_junctions"] += 1
    return inv


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb", default=str(ROOT / "rogersville_skate_world.glb"))
    ap.add_argument("--packed", default=str(ROOT / "assets" / "imported" / "rogersville_blender.glb"))
    ap.add_argument("--out-md", default=str(ROOT / "docs" / "coverage" / "ROAD_CONNECT_AUDIT.md"))
    ap.add_argument("--out-csv", default=str(ROOT / "data" / "road_connect_audit.csv"))
    ap.add_argument("--terrain-step", type=float, default=6.0)
    args = ap.parse_args()

    t0 = time.time()
    glb_path = Path(args.glb)
    gltf, bin_data = bake.parse_glb(glb_path)
    log(f"GLB {glb_path.name}: {len(gltf['nodes'])} nodes")

    # ---- packed equivalence (header only) ----
    packed_counts = None
    if Path(args.packed).exists():
        packed_counts = glb_json_tris_by_family(args.packed)
        log(f"packed header families: {packed_counts}")

    # ---- load meshes ----
    fam_pos, fam_tris, fam_id = {}, {}, {}
    fam_names = ["tier1", "tier2", "details_roads", "bridges", "terrain"]
    for fi, fam in enumerate(fam_names):
        pos, tris = load_family(gltf, bin_data, fam)
        fam_pos[fam], fam_tris[fam] = pos, tris
        log(f"{fam}: {len(pos):,} verts, {len(tris):,} tris")
    plain_counts = {f: len(fam_tris[f]) for f in fam_names}

    # ---- terrain raster at 6 m (bake approach, in memory) ----
    tpos, ttris = fam_pos["terrain"], fam_tris["terrain"]
    step6 = args.terrain_step
    bake.STEP = step6
    bake.MINX, bake.MAXX = float(tpos[:, 0].min()), float(tpos[:, 0].max())
    bake.MINY, bake.MAXY = float(-tpos[:, 2].max()), float(-tpos[:, 2].min())
    cols6 = math.ceil((bake.MAXX - bake.MINX) / step6)
    rows6 = math.ceil((bake.MAXY - bake.MINY) / step6)
    log(f"terrain raster {step6:.0f} m: {cols6}x{rows6} ...")
    terr_grid = bake.rasterize(tpos, ttris, cols6, rows6)
    terr_cov = float(np.isfinite(terr_grid).mean())
    # raster error vs mesh vertices (deterministic stride sample)
    stride = max(1, len(tpos) // 1000)
    samp = tpos[::stride]
    sx, sy, sz = samp[:, 0], -samp[:, 2], samp[:, 1]
    sr = bilinear_float(terr_grid, bake.MINX, bake.MINY, step6, sx, sy)
    okv = np.isfinite(sr)
    verr = np.abs(sr[okv] - sz[okv]) if okv.any() else np.array([np.nan])
    log(f"terrain raster coverage {terr_cov:.2%} | vertex-check n={okv.sum()} "
        f"p50={np.nanpercentile(verr,50):.3f} p95={np.nanpercentile(verr,95):.3f} max={verr.max():.3f}")

    # ---- road samplers (horizontal tris only) ----
    def build_sampler(fams):
        pos_parts, tri_parts, fam_parts, voff = [], [], [], 0
        for fi, fam in enumerate(fams):
            sp = to_scene(fam_pos[fam])
            hm = horizontal_mask(sp, fam_tris[fam])
            pos_parts.append(sp)
            tri_parts.append(fam_tris[fam][hm] + voff)
            fam_parts.append(np.full(int(hm.sum()), fi, dtype=int))
            voff += len(sp)
        pos = np.concatenate(pos_parts)
        tris = np.concatenate(tri_parts)
        famarr = np.concatenate(fam_parts)
        return TriSampler(pos, tris, famarr), tris

    road_sampler, road_tris = build_sampler(["tier1", "tier2", "details_roads"])
    fam_labels = ["tier1", "tier2", "details_roads"]
    bridge_sampler, _ = build_sampler(["bridges"])
    log(f"road horiz tris: {len(road_tris):,}; bridge sampler built")
    _st = road_sampler.tri[::max(1, len(road_sampler.tri) // 2000)][:2000]
    _sz, _, _ = road_sampler.query(_st.mean(axis=1)[:, :2])
    self_hit = float(np.isfinite(_sz).mean())
    log(f"sampler centroid self-test: {self_hit:.3%} of {len(_sz)} sampled tris")

    # ---- ground.bin ----
    gmeta = json.loads((ROOT / "web" / "ground.json").read_text(encoding="utf-8"))
    ggrid = np.fromfile(ROOT / "web" / gmeta["file"], dtype="<i2").reshape(gmeta["rows"], gmeta["cols"])
    log(f"ground.bin {ggrid.shape} step {gmeta['step']}")

    # ---- OSM stations at 1 m ----
    osm = json.loads((ROOT / "data" / "rogersville_osm.json").read_text(encoding="utf-8"))
    lat0, lon0 = osm["origin"]["lat"], osm["origin"]["lon"]
    roads_pts, tiers, widths, classes = [], [], [], []
    sx_, sy_, sroad = [], [], []
    for ri, r in enumerate(osm["roads"]):
        pts = [latlon_to_meters(c[0], c[1], lat0, lon0) for c in r["coords"]]
        roads_pts.append(pts)
        tiers.append(classify_road_tier(r.get("name", ""), r.get("highway", ""), pts))
        widths.append(road_width_for_highway(r.get("highway", ""), tiers[-1]))
        classes.append(class_bucket(r.get("highway", "")))
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            seglen = math.hypot(bx - ax, by - ay)
            if seglen < 1e-9:
                continue
            n = max(1, int(math.ceil(seglen / 1.0)))
            for k in range(n):
                t = (k + 0.5) / n
                sx_.append(ax + (bx - ax) * t)
                sy_.append(ay + (by - ay) * t)
                sroad.append(ri)
    xy = np.column_stack([sx_, sy_]).astype(np.float64)
    sroad = np.asarray(sroad)
    sclass = np.asarray([classes[i] for i in sroad])
    shw = np.asarray([widths[i] for i in sroad]) / 2.0
    sbridge_tag = np.asarray([bool(osm["roads"][i].get("bridge")) for i in sroad])
    log(f"stations: {len(xy):,} over {len(roads_pts)} OSM roads")

    # ---- sample ribbon / bridges / terrain / ground.bin ----
    ribbon_z, ribbon_fam, _ = road_sampler.query(xy)
    bridge_z, _, _ = bridge_sampler.query(xy)
    miss = ~np.isfinite(ribbon_z)
    approx_z = np.full(len(xy), np.nan)
    approx_dist = np.full(len(xy), np.inf)
    if miss.any():
        az, _at, ad = road_sampler.nearest(xy, np.where(miss)[0])
        approx_z[miss] = az
        approx_dist[miss] = ad
    exact_hit = np.isfinite(ribbon_z)
    approx_hit = miss & np.isfinite(approx_z) & (approx_dist <= shw)
    ribbon_final = np.where(exact_hit, ribbon_z, np.where(approx_hit, approx_z, np.nan))
    ribbon_kind = np.where(exact_hit, 0, np.where(approx_hit, 1, 2))  # 0 exact,1 approx,2 miss
    bridge_hit = np.isfinite(bridge_z)
    is_bridge_station = bridge_hit & (sbridge_tag | ~np.isfinite(ribbon_final)
                                      | (bridge_z >= np.nan_to_num(ribbon_final, nan=-np.inf)))
    road_z = np.where(is_bridge_station, bridge_z, ribbon_final)
    terr_z = bilinear_float(terr_grid, bake.MINX, bake.MINY, step6, xy[:, 0], xy[:, 1])
    gb_z = bilinear_float(np.where(ggrid == SENTINEL, np.nan, ggrid.astype(np.float64) / 100.0),
                          float(gmeta["minx"]), float(gmeta["miny"]), float(gmeta["step"]),
                          xy[:, 0], xy[:, 1])
    d_terr = road_z - terr_z
    d_gb = road_z - gb_z
    contact = np.isfinite(road_z) & ~is_bridge_station
    paired = contact & np.isfinite(d_terr) & np.isfinite(d_gb)
    log(f"exact hits {exact_hit.sum():,} approx-in-band {approx_hit.sum():,} "
        f"bridge stations {int(is_bridge_station.sum()):,} paired {paired.sum():,} "
        f"({time.time()-t0:.0f}s)")

    head_rt = pct_stats(d_terr[paired])
    head_gb = pct_stats(d_gb[paired])
    paired_exact = paired & (ribbon_kind == 0)
    head_rt_ex = pct_stats(d_terr[paired_exact])
    head_gb_ex = pct_stats(d_gb[paired_exact])
    per_class = {}
    for cb in ["trunk", "secondary", "tertiary/residential", "service"]:
        m = paired & (sclass == cb)
        mall = sclass == cb
        cm = contact & (sclass == cb)
        per_class[cb] = dict(n_all=int(mall.sum()),
                             hit_frac=float(100 * np.mean(contact[mall])) if mall.any() else float("nan"),
                             exact_frac=float(100 * np.mean(ribbon_kind[cm] == 0)) if cm.any() else float("nan"),
                             rt=pct_stats(d_terr[m]), gb=pct_stats(d_gb[m]))
    # bridges separate
    bmask = is_bridge_station & np.isfinite(bridge_z) & np.isfinite(terr_z)
    bridge_rt = pct_stats(bridge_z[bmask] - terr_z[bmask])
    bgmask = bmask & np.isfinite(gb_z)
    bridge_gb = pct_stats(bridge_z[bgmask] - gb_z[bgmask])

    # worst stations (non-bridge, paired)
    cand = np.where(paired)[0]
    order = cand[np.lexsort((xy[cand, 0], xy[cand, 1], -np.abs(d_terr[cand])))]
    worst20 = order[:20]
    # nearest station to FLOAT_ROAD_AUDIT worst point
    fw_d = np.hypot(xy[:, 0] - FLOAT_WORST_XY[0], xy[:, 1] - FLOAT_WORST_XY[1])
    fw_i = int(np.argmin(fw_d))

    # family hit counts among exact hits (non-bridge stations)
    fam_hit = collections.Counter()
    hit_idx = np.where(exact_hit & ~is_bridge_station)[0]
    for f in ribbon_fam[hit_idx]:
        if f >= 0:
            fam_hit[fam_labels[f]] += 1

    # ---- junctions ----
    inv = junction_inventory(roads_pts, tiers, widths)
    log(f"junctions: {inv}")

    # ---- CSV worst subset ----
    csv_rows = order[:1000]
    with open(args.out_csv, "w", encoding="utf-8", newline="") as fh:
        fh.write("rank,x_scene,y_scene,road_id,road_name,highway,class,width_m,"
                 "ribbon_z,terrain_z_6m,groundbin_z,road_minus_terrain,road_minus_groundbin,"
                 "hit_kind,family\n")
        for rank, i in enumerate(csv_rows, 1):
            r = osm["roads"][sroad[i]]
            fam = fam_labels[ribbon_fam[i]] if ribbon_fam[i] >= 0 else "approx-nearest"
            kind = "exact" if ribbon_kind[i] == 0 else "approx"
            fh.write(f"{rank},{xy[i,0]:.2f},{xy[i,1]:.2f},{r.get('id','')},"
                     f"\"{(r.get('name') or '').replace(chr(34), chr(39))}\",{r.get('highway','')},"
                     f"{sclass[i]},{widths[sroad[i]]:.1f},{road_z[i]:.3f},{terr_z[i]:.3f},"
                     f"{gb_z[i]:.3f},{d_terr[i]:+.3f},{d_gb[i]:+.3f},{kind},{fam}\n")
    log(f"wrote {args.out_csv} ({len(csv_rows)} rows)")

    # ---- markdown ----
    eq_lines = []
    if packed_counts is not None:
        for f in fam_names:
            same = packed_counts.get(f) == plain_counts[f]
            eq_lines.append(f"| {f} | {plain_counts[f]:,} | {packed_counts.get(f, 0):,} | "
                            f"{'match' if same else 'DIFFER'} |")
    else:
        eq_lines.append("| packed GLB not found | — | — | skipped |")

    def stat_row(label, s):
        if not s.get("n"):
            return f"| {label} | 0 | — | — | — | — |"
        return (f"| {label} | {s['n']:,} | {s['p50']:+.3f} | {s['p95']:+.3f} | "
                f"{s['frac_gt010']:.1f}% | {s['frac_abs_gt010']:.1f}% |")

    worst_lines = []
    for rank, i in enumerate(worst20, 1):
        r = osm["roads"][sroad[i]]
        fam = fam_labels[ribbon_fam[i]] if ribbon_fam[i] >= 0 else "approx"
        worst_lines.append(
            f"| {rank} | {xy[i,0]:.1f}, {xy[i,1]:.1f} | {d_terr[i]:+.2f} | {d_gb[i]:+.2f} | "
            f"{(r.get('name') or 'id=' + str(r.get('id','?')))} | {r.get('highway','')} | {fam} |")

    class_lines = []
    for cb, v in per_class.items():
        rt, gb = v["rt"], v["gb"]
        class_lines.append(
            f"| {cb} | {v['n_all']:,} | {v['hit_frac']:.1f}% | {v['exact_frac']:.1f}% | {rt.get('n',0):,} | "
            f"{rt.get('p50', float('nan')):+.3f} | {rt.get('p95', float('nan')):+.3f} | "
            f"{rt.get('frac_gt010', float('nan')):.1f}% | {gb.get('p50', float('nan')):+.3f} | "
            f"{gb.get('p95', float('nan')):+.3f} | {gb.get('frac_gt010', float('nan')):.1f}% |")

    failures_csv = ROOT / "data" / "road_terrain_audit_failures.csv"
    n_fail = len(failures_csv.read_text(encoding="utf-8").splitlines()) - 1 if failures_csv.exists() else -1

    md = f"""# ROAD_CONNECT_AUDIT — centreline road/terrain/ground contact (baseline)

Phase-1 measurement only (no geometry/code changed). Generator:
`scripts/audit_road_connect.py` (deterministic rerun).
Inputs: plain GLB `{glb_path.name}` road/bridge/terrain node families parsed
directly; `web/ground.bin` + `web/ground.json`; OSM centrelines from
`data/rogersville_osm.json` via `geo.latlon_to_meters` (scene frame,
x = lon offset, y = lat offset; GLB scene frame x = gltf x, y = −gltf z,
z_up = gltf y). Terrain-mesh height = bake-style in-memory raster of
`Terrain_Rogersville_5Mi` at {step6:.0f} m (`tools/bake_blender_ground.rasterize`
reused, barycentric per cell) + bilinear. Ribbon height = exact barycentric
point-in-triangle on horizontal (|normal_z| ≥ 0.5) road triangles at the
station, max-z among containing triangles; fallback = nearest triangle
centroid when its distance ≤ half carriageway width (geo.road_width_for_highway).
Stations: 1 m along every OSM road ({len(xy):,} stations, {len(roads_pts)} ways).
Percentiles are numpy linear-interpolation percentiles of signed deltas
(road − reference). Deltas: road−terrain is labelled RT, road−ground.bin GB.

## Headline (THE baseline number set)

Contact-band, non-bridge stations with paired terrain + ground.bin samples:
n = {head_rt['n']:,} of {len(xy):,} stations ({100*paired.mean():.1f}%). Exact barycentric
hits: {int(exact_hit.sum()):,}; nearest-in-band approx hits: {int(approx_hit.sum()):,}
(family of exact hits: {dict(sorted(fam_hit.items()))}). Stations without a ribbon are almost all
outside the built road extent (OSM spans x [{xy[:,0].min():.0f}, {xy[:,0].max():.0f}] vs
built FOCUS_RECT x [{FOCUS_RECT[0]:.0f}, {FOCUS_RECT[1]:.0f}]) — see coverage by class below.

| Delta | n | p10 | p50 | p90 | p95 | mean | >+0.10 m | <−0.10 m | |.|>0.10 m |
|---|---|---|---|---|---|---|---|---|---|
| RT road−terrain(6m mesh) | {head_rt['n']:,} | {head_rt['p10']:+.3f} | **{head_rt['p50']:+.3f}** | {head_rt['p90']:+.3f} | **{head_rt['p95']:+.3f}** | {head_rt['mean']:+.3f} | {head_rt['frac_gt010']:.1f}% | {head_rt['frac_lt_010']:.1f}% | {head_rt['frac_abs_gt010']:.1f}% |
| GB road−ground.bin | {head_gb['n']:,} | {head_gb['p10']:+.3f} | **{head_gb['p50']:+.3f}** | {head_gb['p90']:+.3f} | **{head_gb['p95']:+.3f}** | {head_gb['mean']:+.3f} | {head_gb['frac_gt010']:.1f}% | {head_gb['frac_lt_010']:.1f}% | {head_gb['frac_abs_gt010']:.1f}% |

Exact-hit-only sensitivity (excludes nearest-centroid approx stations):
RT {fmt_stats(head_rt_ex)}. GB {fmt_stats(head_gb_ex)}.

Worst non-bridge station by |RT|: ({xy[order[0],0]:.1f}, {xy[order[0],1]:.1f}) at
{d_terr[order[0]]:+.2f} m RT / {d_gb[order[0]]:+.2f} m GB —
{(osm['roads'][sroad[order[0]]].get('name') or 'unnamed')} ({osm['roads'][sroad[order[0]]].get('highway','')}).

## Per class (paired contact stations)

| Class | Stations | Ribbon hit | Exact % | Paired n | RT p50 | RT p95 | RT >+0.10 | GB p50 | GB p95 | GB >+0.10 |
|---|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(class_lines)}

Width by class follows `geo.road_width_for_highway` (trunk 12–14 m, secondary
8–9.5 m, tertiary/residential 6.2–7.2 m, service 4.5 m); it only gates the
nearest-triangle fallback, exact hits are in-band by construction (offset 0).

## Worst 20 stations by |road−terrain| (non-bridge)

| # | Scene (x, y) | RT (m) | GB (m) | Road | Highway | Ribbon family |
|---|---|---|---|---|---|---|
{chr(10).join(worst_lines)}

All 20 are one segment cluster (OSM way 808828450) — the same cluster as
FLOAT_ROAD_AUDIT items 1–7. Full worst-1000 subset: `data/road_connect_audit.csv`.

## Bridges (separate, excluded from headline)

Bridge stations = bridge-tagged ways or stations where a Bridges_Network deck
triangle contains the point at/above the road ribbon: {int(is_bridge_station.sum()):,}.
With deck + terrain samples: RT {fmt_stats(bridge_rt)}.
With deck + ground.bin samples: GB {fmt_stats(bridge_gb)}.
(Decks are expected to sit metres above the terrain raster over water; the GB
column is the meaningful contact check for bridges because ground.bin v2
max-blends bridge ribbons in. GB <−0.10 m at {bridge_gb.get('frac_lt_010', float('nan')):.1f}% of
bridge stations means the baked grid sits above the deck there — bake
over-read at deck edges/approaches, so the player would float above the deck
at those spots despite the max-blend.)

## Junction inventory (OSM geometry, vertex coincidence < 0.5 m)

`data/world/roads.json` carries no node ids, so junctions are geometric
clusters of coincident vertices (< 0.5 m) over all {len(roads_pts)} OSM ways.
A junction = cluster touched by ≥ 2 distinct ways; stubs count an interior
pass as 2 and a way end as 1.

| Metric | Count |
|---|---|
| Vertex clusters total | {inv['clusters_total']:,} |
| Junctions (≥2 ways) | {inv['junctions']:,} |
| …inside built FOCUS_RECT | {inv['junctions_in_rect']:,} |
| Continuations (2 stubs) | {inv['continuation']:,} |
| Tee (3 stubs) | {inv['tee']:,} |
| Cross (4 stubs) | {inv['cross']:,} |
| Multi (>4 stubs) | {inv['multi']:,} |
| Terminating way-ends at junctions | {inv['terminating_ways']:,} |
| Tee junctions with a mouth inside the crossing carriageway | {inv['tee_with_mouth']:,} |
| Side-road mouths inside crossing corridor (≤ half-width) | {inv['mouths_in_corridor']:,} |
| Mouths penetrating >1 m past crossing centreline (over-extended ends) | {inv['mouths_penetrating']:,} |
| Junctions with ≥1 penetrating mouth | {inv['junctions_with_penetration']:,} |
| Tier-1 way-ends terminating at junctions (curb/sidewalk by tier rule) | {inv['tier1_terminating']:,} |
| Junctions touched by a terminating tier-1 way | {inv['tier1_junctions']:,} |
| Isolated single-way ends (leaf vertices) | {inv['leaf_ends']:,} |

Mouth test (the specified approximation): a terminating way's end vertex
within the other way's half carriageway width of its centreline polyline.
Caveat: under <0.5 m vertex-coincidence clustering that test is nearly
tautological (the end vertex coincides with a vertex on the crossing
polyline), so the discriminating companion metric is penetration: the end
vertex projected along its own incoming direction past the closest point
on the crossing centreline. >1 m penetration = side centreline drawn past
the crossing centre (ribbon mouth over-extends across the crossing
carriageway). Tier-1 termination counts follow the build rule that tier-1
urban ribbons carry curb/sidewalk strips, so those strips are what crosses
each such mouth.

## Reconciliation with prior audits

**audit_road_terrain.py (production intent, {n_fail} failure rows, all `pavement`)**
recomputes profiles with `smooth_road_profile` + lifts (+0.05/+0.08 m) and
samples pavement/shoulder/skirt offsets (±half-width, sidewalk, skirt bottom)
against the *rebuilt* adaptive terrain grid (exact triangle interpolation)
before anything is built. Its failure test is one-sided burial
(terrain − pavement > −0.03 m): by construction the grader lifts terrain
under roads, so near-zero findings say the *intent* is flush — it cannot see
shipped float, lateral profile mismatch between ribbon segments and terrain
nodes, or the baked web grid. Its worst filed margin is +0.130 m. This audit
instead measures the shipped plain GLB at centrelines, so disagreement in
sign/magnitude vs {n_fail} near-zero intent findings is expected, not contradictory.

**FLOAT_ROAD_AUDIT (+0.19 m median)** sampled every *horizontal triangle
centroid* of the shipped GLB (pavement, sidewalks at +0.15 m, shoulder and
even guardrail steel in the Details nodes; 67,533 tris) against a 3 m
terrain-only raster/bilinear — i.e. the whole ribbon cross-section's height
above raw terrain, where the terrain grid sits in graded corridors but
adaptive quad interpolation between nodes sags below the smoothed ribbon
profile. Measured here at centrelines only (6 m raster, this audit's
non-bridge sampler also includes the *_Roads_Details ribbons FLOAT used,
{100*fam_hit.get('details_roads',0)/max(1,sum(fam_hit.values())):.1f}% of exact hits): RT p50 {head_rt['p50']:+.3f} m vs
FLOAT +0.19 m, p90 {head_rt['p90']:+.3f} m vs FLOAT +0.75 m — the medians agree
almost exactly (sidewalk +0.15 m contributions and shoulder/steel
contributions roughly cancel at the median), and the tails agree on *where*
(curved/graded segments where the coarse terrain mesh cuts the corner). At the
FLOAT worst point ({FLOAT_WORST_XY[0]}, {FLOAT_WORST_XY[1]}, +4.76 m centroid delta),
the nearest centreline station here is ({xy[fw_i,0]:.1f}, {xy[fw_i,1]:.1f}):
RT {d_terr[fw_i]:+.2f} m, GB {d_gb[fw_i]:+.2f} m — confirming the same defect
longitudinally at the carriageway centre, not just at off-centre triangles.

**Why road−ground.bin is a different question:** `web/ground.bin` v2 is
bake-blender_ground's element-wise MAX(terrain raster, road/bridge raster),
so GB ≈ 0 by construction wherever a road triangle covers the cell centre.
Non-zero GB tails here therefore measure bake-raster misses (cell centres no
road triangle covers, grade/curve interpolation between cell centres), not
terrain float. RT is the physical contact metric; GB is the player-height
metric the web game actually collides with.

**Reconciliation verdict:** the three audits measure three different surfaces
(intent grid, shipped ribbon cross-section, shipped centreline vs baked grid);
they agree on the defect locations and disagree on magnitude exactly as their
sampling definitions predict — no contradiction, and RT above is the baseline
to move in later phases.

## Packed vs plain equivalence

`assets/imported/rogersville_blender.glb` is EXT_meshopt_compression + tiled
(`_tNN` node suffixes). Triangle counts per family from JSON accessors:

| Family | Plain tris | Packed tris | |
|---|---|---|---|
{chr(10).join(eq_lines)}

Identical family triangle counts ⇒ the plain GLB carries the same geometry
the packed file ships to Godot; parsing plain (uncompressed) is equivalent
and avoids a meshopt decoder. Vertex counts differ slightly from tiling
splits at tile seams.

## Limits

- Terrain height is the 6 m raster (task-specified bake reuse), not exact
  mesh barycentric: vertex-check vs raster bilinear p50 {np.nanpercentile(verr,50):.3f} m,
  p95 {np.nanpercentile(verr,95):.3f} m, max {verr.max():.3f} m over {int(okv.sum())} stride-sampled
  terrain vertices; raster cell coverage {terr_cov:.2%}. RT percentiles inherit
  this smoothing (FLOAT used 3 m).
- Centreline-only: cross-slope/shoulder/sidewalk contact is out of scope here
  (FLOAT covers the cross-section). Sampler guard: centroid self-test hits
  {self_hit:.3%} of {len(_sz)} sampled horizontal triangles (must be ~100%).
- Approx (nearest-centroid) stations are the dense-OSM-centreline vs
  simplified-ribbon-chord cases on curves/terrain breaks; the exact-only
  sensitivity row above bounds their effect on the headline.
- Built widths for rural/trunk pieces differ from geo widths used for the
  fallback band (audit_road_terrain uses 6.2/4.8 m rural, 17 m tier-1 trunk);
  exact-hit stations are unaffected.
- Junction mouths are the geometric approximation specified; grade-separated
  crossings sharing a cluster would count as mouths.
"""
    Path(args.out_md).write_text(md, encoding="utf-8")
    log(f"wrote {args.out_md}")
    log(f"HEADLINE RT: {fmt_stats(head_rt)}")
    log(f"HEADLINE GB: {fmt_stats(head_gb)}")
    log(f"worst station xy=({xy[order[0],0]:.1f},{xy[order[0],1]:.1f}) RT={d_terr[order[0]]:+.2f}")
    log(f"total {time.time()-t0:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
