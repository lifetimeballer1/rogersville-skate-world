#!/usr/bin/env python3
"""Extract building collision footprints from rogersville_skate_world.glb.

Blender buildings with no OSM footprint (e.g. Turner Lindsey frontage houses)
get no town.json collision, so the web player would run through them. This
script derives an oriented XZ footprint per building and writes scene-frame
polygons [x, -z] to web/blender_buildings.json.

Deviation from the naive accessor-min/max approach (measured on this GLB):
houses are NOT one mesh node each. They are merged into batch meshes
(Tier1_Rogersville_Buildings_Mesh, Tier2_ranch_house/kenney_*/... and the
*_Details meshes) whose POSITION accessor spans kilometres, so a per-node
AABB yields only 9 rects. Instead, vertices are read from the BIN chunk,
transformed to world space, split into connected components (one building =
one island), and each component is classified by footprint area/height.
Single-object meshes (templates, steeple, ...) go through the same path.

Usage: python tools/extract_blender_buildings.py [--glb PATH] [--town PATH] [--out PATH]
"""
import argparse
import json
import math
import re
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from rogersville_world import geo  # noqa: E402

# Slice-6 pulled frontage masses (mirrors blender_scene.PULL_TO_SIDEWALK_IDS).
# Their GLB geometry arrives as per-material islands (walls/roof/overlay
# fragments), so the generic area/height filters either drop pieces or emit
# partial rects at split lines. For these ids only, the extractor unions
# every non-excluded component near the PULLED footprint (builder box at the
# pulled centre, see frontage_footprints) into one collision hull (see the
# frontage union step in main).
FRONTAGE_IDS = ["642668949", "642669183", "642669181", "642669189", "642669182"]
FRONTAGE_ZONE_PAD_M = 65.0
CO91_WAY = "7783603"
PULL_TARGET_M = 6.55  # mirrors blender_scene._sidewalk_pull (face 6.55 m from Co91 centreline)
# `terr`/`template` added after the first run: terrain tiles are named
# JimmyTerr_*, LeeTerr_* etc. (evading `terrain`) and passed the size filter
# 1,483 times; Arch_*_Template archetypes sit at the origin.
# `dressing` (DRESSING_PASS_SPEC): set-dressing ribbons/fences are visual-only
# and must never become collision rects; today they also fail HEIGHT_MIN, but
# a future taller dressing element would leak without the name exclusion.
EXCLUDE_RE = re.compile(
    r"tree|bush|oak|cypress|pine|birch|common|dead_|shrub|water|terrain|terr|template|road|"
    r"bridge|guard|sign|pole|fence|skirt|trunk|canopy|leaf|grass|flower|dressing",
    re.IGNORECASE,
)
AREA_MIN, AREA_MAX = 12.0, 3000.0    # m2, XZ hull area
HEIGHT_MIN, HEIGHT_MAX = 2.2, 25.0   # m, world Y span
DEDUP_EPS = 0.05                     # m, near-duplicate XZ point drop
COMP_TYPE = {5120: np.int8, 5121: np.uint8, 5122: np.int16,
             5123: np.uint16, 5125: np.uint32, 5126: np.float32}
TYPE_N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


def load_glb(path):
    """Return (gltf json, BIN chunk bytes)."""
    data = Path(path).read_bytes()
    magic, _version, _length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67:  # 'glTF'
        raise ValueError(f"{path}: not a GLB (bad magic)")
    off = 12
    gltf, bin_chunk = None, b""
    while off + 8 <= len(data):
        clen, ctype = struct.unpack_from("<II", data, off)
        payload = data[off + 8:off + 8 + clen]
        if ctype == 0x4E4F534A:  # 'JSON'
            gltf = json.loads(payload)
        elif ctype == 0x004E4942:  # 'BIN\0'
            bin_chunk = payload
            break
        off += 8 + clen
    if gltf is None:
        raise ValueError(f"{path}: no JSON chunk")
    return gltf, bin_chunk


class AccessorReader:
    def __init__(self, gltf, bin_chunk):
        self.gltf, self.bin = gltf, bin_chunk

    def read(self, idx):
        acc = self.gltf["accessors"][idx]
        view = self.gltf["bufferViews"][acc["bufferView"]]
        dtype = COMP_TYPE[acc["componentType"]]
        ncomp = TYPE_N[acc["type"]]
        count = acc["count"]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = view.get("byteStride")
        if stride is None or stride == np.dtype(dtype).itemsize * ncomp:
            arr = np.frombuffer(self.bin, dtype=dtype, count=count * ncomp, offset=start)
            arr = arr.reshape(count, ncomp).astype(np.float64)
        else:
            raw = np.frombuffer(self.bin, dtype=np.uint8, count=count * stride, offset=start)
            arr = raw.reshape(count, stride)[:, :np.dtype(dtype).itemsize * ncomp]
            arr = arr.copy().view(dtype).reshape(count, ncomp).astype(np.float64)
        if acc.get("normalized"):
            info = np.iinfo(dtype) if np.issubdtype(dtype, np.integer) else None
            if info:
                arr = arr / max(abs(info.min), info.max)
        return arr


def quat_to_mat(x, y, z, w):
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ], dtype=np.float64)


def local_matrix(node):
    if "matrix" in node:  # column-major
        return np.array(node["matrix"], dtype=np.float64).reshape(4, 4).T.copy()
    m = np.eye(4)
    m[:3, 3] = node.get("translation", [0, 0, 0])
    if "rotation" in node:
        m[:3, :3] = quat_to_mat(*node["rotation"])
    if "scale" in node:
        m[:3, :3] = m[:3, :3] @ np.diag(node["scale"])
    return m


def world_matrices(gltf):
    """World matrix per node: compose up the parent chain."""
    nodes = gltf.get("nodes", [])
    parent = {}
    for i, node in enumerate(nodes):
        for child in node.get("children", []):
            parent[child] = i
    cache = {}

    def world(i, seen=frozenset()):
        if i in cache:
            return cache[i]
        if i in seen:  # cyclic glTF guard
            return np.eye(4)
        m = local_matrix(nodes[i])
        if i in parent:
            m = world(parent[i], seen | {i}) @ m
        cache[i] = m
        return m

    return [world(i) for i in range(len(nodes))]


def convex_hull(points):
    """Monotonic-chain hull; drops near-duplicate points (DEDUP_EPS)."""
    pts = []
    for p in points:
        if not any(abs(p[0] - q[0]) < DEDUP_EPS and abs(p[1] - q[1]) < DEDUP_EPS for q in pts):
            pts.append(p)
    pts.sort()
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def polygon_area(poly):
    s = 0.0
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def components(reader, gltf, mesh_idx, world_m):
    """Yield world-space vertex arrays, one per connected component."""
    mesh = gltf["meshes"][mesh_idx]
    for prim in mesh.get("primitives", []):
        pos_local = reader.read(prim["attributes"]["POSITION"])
        pos = (world_m[:3, :3] @ pos_local.T).T + world_m[:3, 3]
        n = len(pos)
        if "indices" in prim:
            idx = reader.read(prim["indices"]).ravel().astype(np.int64)
            tris = idx.reshape(-1, 3) if len(idx) >= 3 else np.empty((0, 3), dtype=np.int64)
        else:
            tris = np.arange(n).reshape(-1, 3) if n >= 3 else np.empty((0, 3), dtype=np.int64)
        parent = list(range(n))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        for a, b, c in tris:
            for u, v in ((a, b), (b, c), (c, a)):
                ru, rv = find(int(u)), find(int(v))
                if ru != rv:
                    parent[ru] = rv
        groups = {}
        for v in range(n):
            groups.setdefault(find(v), []).append(v)
        for verts in groups.values():
            if len(verts) >= 4:
                yield pos[verts]


def classify(gltf, reader, worlds, zone_boxes=None):
    """zone_boxes: [(fid, (gx0, gz0, gx1, gz1))] in gltf XZ coords. Every
    non-name-excluded component whose hull bbox centre lands in a zone is
    also returned in zone_components[fid] (including area/height rejects),
    for the frontage union step in main."""
    included, excluded_by_name, rejected_size, examined = [], 0, 0, 0
    zone_components: dict[str, list] = {fid: [] for fid, _ in (zone_boxes or [])}
    for i, node in enumerate(gltf.get("nodes", [])):
        if "mesh" not in node:
            continue
        name = node.get("name", "") or gltf["meshes"][node["mesh"]].get("name", "")
        if EXCLUDE_RE.search(name):
            excluded_by_name += 1
            continue
        for pts in components(reader, gltf, node["mesh"], worlds[i]):
            examined += 1
            hull = convex_hull([(float(p[0]), float(p[2])) for p in pts])
            if len(hull) < 3:
                rejected_size += 1
                continue
            area = polygon_area(hull)
            height = float(pts[:, 1].max() - pts[:, 1].min())
            if zone_boxes:
                xs = [p[0] for p in hull]; zs = [p[1] for p in hull]
                cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
                for fid, (gx0, gz0, gx1, gz1) in zone_boxes:
                    if gx0 <= cx <= gx1 and gz0 <= cz <= gz1:
                        zone_components[fid].append(
                            {"name": name, "area": area, "height": height, "hull_xz": hull})
            if AREA_MIN <= area <= AREA_MAX and HEIGHT_MIN <= height <= HEIGHT_MAX:
                included.append({"name": name, "area": area, "height": height, "hull_xz": hull})
            else:
                rejected_size += 1
    return included, excluded_by_name, rejected_size, examined, zone_components


def _hull_bbox(hull_xz):
    xs = [p[0] for p in hull_xz]; zs = [p[1] for p in hull_xz]
    return min(xs), min(zs), max(xs), max(zs)


def _bboxes_touch(a, b, pad):
    return a[0] - pad <= b[2] and b[0] - pad <= a[2] and a[1] - pad <= b[3] and b[1] - pad <= a[3]


def _clip_hull_to_box(hull_xz, pulled_box, pad=0.0):
    """Clip a gltf-XZ hull polygon to the rotated pulled box (scene coords).

    Point-filtering hull vertices to the box drops the Tier2 ranch slabs:
    their corners sit ON the box boundary (float32 export nudges them just
    outside), leaving only stray overlay points. Clipping the polygon keeps
    boundary-crossing geometry and still bounds hull points to the box."""
    pcx, pcy, bsx, bsy, bang = pulled_box
    bca, bsa = math.cos(bang), math.sin(bang)

    def to_local(p):
        dx, dy = p[0] - pcx, -p[1] - pcy
        return (dx * bca + dy * bsa, -dx * bsa + dy * bca)

    def to_gltf(l):
        lx, ly = l
        return (pcx + lx * bca - ly * bsa, -(pcy + lx * bsa + ly * bca))

    pts = [to_local(p) for p in hull_xz]
    for axis, lim, keep_le in ((0, bsx / 2 + pad, True), (0, -(bsx / 2 + pad), False),
                               (1, bsy / 2 + pad, True), (1, -(bsy / 2 + pad), False)):
        if not pts:
            break
        out = []

        def inside(q):
            return q[axis] <= lim if keep_le else q[axis] >= lim

        def intersect(a, b):
            va, vb = a[axis], b[axis]
            t = 0.0 if vb == va else (lim - va) / (vb - va)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

        prev, prev_in = pts[-1], inside(pts[-1])
        for cur in pts:
            cur_in = inside(cur)
            if cur_in != prev_in:
                out.append(intersect(prev, cur))
            if cur_in:
                out.append(cur)
            prev, prev_in = cur, cur_in
        pts = out
    return [to_gltf(p) for p in pts]


def _point_in_poly(x, y, poly):
    inside = False
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[(i + 1) % len(poly)]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
    return inside


# Pull math replicated from blender_scene._footprint_box_params /
# _sidewalk_pull (same replica as tools/verify_rebuild.py:_sidewalk_pull):
# the builder places these masses at the pulled box centre, so the collision
# seed must be the pulled footprint, not the OSM footprint — deep pulls
# (189: 24.1 m, 182: 49.8 m) move the mass clear of the old bbox.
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


def _co91_scene_points(roads_path):
    """Co91 (OSM way 7783603) centreline points in scene coords, or []."""
    path = Path(roads_path)
    if not path.exists():
        return []
    pts = []
    for rec in json.loads(path.read_text()).get("records", []):
        if str(rec.get("id", "")).rsplit("/", 1)[-1].split("#")[0] == CO91_WAY:
            pts += [tuple(geo.utm_to_scene(float(x), float(y))) for x, y in rec["geom"]]
    return pts


def frontage_footprints(buildings_path, roads_path=None):
    """{fid: (scene_ring, gltf_zone_bbox, gltf_footprint_bbox,
    gltf_pulled_footprint_bbox, pull_off, pulled_box)} for FRONTAGE_IDS,
    pulled_box=(pcx, pcy, sx, sy, ang) in scene coords.

    The pulled bbox is the builder's rotated box (sx x sy at the pulled
    centre) in gltf coords; without Co91 points it falls back to the
    unpulled footprint bbox."""
    out = {}
    path = Path(buildings_path)
    if not path.exists():
        return out
    co91 = _co91_scene_points(roads_path) if roads_path else []
    for rec in json.loads(path.read_text()).get("records", []):
        fid = str(rec.get("id", "")).rsplit("/", 1)[-1]
        if fid not in FRONTAGE_IDS:
            continue
        ring = [geo.utm_to_scene(float(x), float(y)) for x, y in rec["geom"]]
        xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
        zone_gltf = (min(xs) - FRONTAGE_ZONE_PAD_M, -(max(ys) + FRONTAGE_ZONE_PAD_M),
                     max(xs) + FRONTAGE_ZONE_PAD_M, -(min(ys) - FRONTAGE_ZONE_PAD_M))
        fp_gltf = (min(xs), -max(ys), max(xs), -min(ys))
        bcx, bcy, bsx, bsy, bang = _footprint_box_params(ring)
        pdx, pdy, poff = _sidewalk_pull(bcx, bcy, bsx, bsy, bang, co91) if co91 else (0.0, 0.0, 0.0)
        pcx, pcy = bcx + pdx, bcy + pdy
        ca, sa = math.cos(bang), math.sin(bang)
        corners = [(pcx + lx * ca - ly * sa, pcy + lx * sa + ly * ca)
                   for lx, ly in ((bsx / 2, bsy / 2), (bsx / 2, -bsy / 2),
                                  (-bsx / 2, bsy / 2), (-bsx / 2, -bsy / 2))]
        cxs = [p[0] for p in corners]; cys = [p[1] for p in corners]
        pulled_gltf = (min(cxs), -max(cys), max(cxs), -min(cys))
        out[fid] = (ring, zone_gltf, fp_gltf, pulled_gltf, poff,
                    (pcx, pcy, bsx, bsy, bang))
    return out


def to_scene_rect(hull_xz):
    """gltf XZ -> scene [x, -z], rounded 0.1 m, consecutive dups dropped."""
    rect = [[round(x, 1), round(-z, 1)] for x, z in hull_xz]
    out = []
    for p in rect:
        if not out or p != out[-1]:
            out.append(p)
    if len(out) > 1 and out[0] == out[-1]:
        out.pop()
    return out


def town_bboxes(town_path):
    data = json.loads(Path(town_path).read_text())
    records = data.get("buildings", []) if isinstance(data, dict) else []
    boxes = []
    for rec in records:
        pts = rec.get("pts") if isinstance(rec, dict) else rec
        if not pts:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        boxes.append((min(xs), min(ys), max(xs), max(ys)))
    return boxes


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--glb", default=str(ROOT / "rogersville_skate_world.glb"))
    ap.add_argument("--town", default=str(ROOT / "town.json"))
    ap.add_argument("--out", default=str(ROOT / "web" / "blender_buildings.json"))
    ap.add_argument("--buildings", default=str(ROOT / "data/world/buildings.json"))
    ap.add_argument("--roads", default=str(ROOT / "data/world/roads.json"))
    args = ap.parse_args()

    gltf, bin_chunk = load_glb(args.glb)
    reader = AccessorReader(gltf, bin_chunk)
    worlds = world_matrices(gltf)
    mesh_nodes = sum(1 for n in gltf.get("nodes", []) if "mesh" in n)
    footprints = frontage_footprints(args.buildings, args.roads)
    zone_boxes = [(fid, zone) for fid, (_ring, zone, _fp, _pfp, _off, _box) in footprints.items()]
    included, excluded_by_name, rejected_size, examined, zone_components = \
        classify(gltf, reader, worlds, zone_boxes or None)
    if not footprints:
        print(f"WARNING: no frontage footprints from {args.buildings}; union step skipped")

    rects, seen, dupes = [], set(), 0
    for item in included:
        rect = to_scene_rect(item["hull_xz"])
        if not (3 <= len(rect) <= 6):
            continue
        key = tuple(map(tuple, rect))
        if key in seen:
            dupes += 1
            continue
        seen.add(key)
        rects.append(rect)

    # Frontage union hulls: cluster zone components by bbox overlap, take the
    # largest cluster intersecting the footprint, emit one hull for it and
    # drop fragment rects whose centroid falls inside that hull.
    for fid in FRONTAGE_IDS:
        if fid not in footprints:
            continue
        _ring, _zone, fp_gltf, pulled_gltf, poff, pulled_box = footprints[fid]
        # Seed from the PULLED footprint (builder box at the pulled centre),
        # not the OSM footprint: deep pulls (189/182) move the mass clear of
        # the old bbox, so old-seeded unions only ever saw overlay fragments
        # near the old face. Only components actually intersecting the pulled
        # footprint box (plus 2 m) take part: bbox-overlap chaining across the
        # whole downtown zone would swallow neighbours into one giant hull.
        # Components touching only the old footprint (stale unpulled
        # remnants / old-face overlay pieces) are thereby excluded; their
        # count is reported below.
        old_pad = (fp_gltf[0] - 2.0, fp_gltf[1] - 2.0, fp_gltf[2] + 2.0, fp_gltf[3] + 2.0)
        zone_comps = zone_components.get(fid, [])
        # Seed by intersection with the ROTATED pulled box (+2 m), not the
        # AABB: AABB corners seed components up to ~half-diagonal away from
        # the actual mass.
        comps = [c for c in zone_comps
                 if _clip_hull_to_box(c["hull_xz"], pulled_box, 2.0)]
        seeded = {id(c) for c in comps}
        stale = sum(1 for c in zone_comps
                    if _bboxes_touch(_hull_bbox(c["hull_xz"]), old_pad, 0.0)
                    and id(c) not in seeded)
        if stale:
            print(f"FRONTAGE {fid}: {stale} old-footprint-touching components "
                  f"outside pulled seed (pull off={poff:.1f}m), excluded")
        boxes = [_hull_bbox(c["hull_xz"]) for c in comps]
        parent = list(range(len(comps)))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        for i in range(len(comps)):
            for j in range(i + 1, len(comps)):
                if _bboxes_touch(boxes[i], boxes[j], 0.6):
                    ri, rj = find(i), find(j)
                    if ri != rj:
                        parent[rj] = ri
        clusters: dict[int, list] = {}
        for i in range(len(comps)):
            clusters.setdefault(find(i), []).append(i)
        best = None
        for members in clusters.values():
            cbox = (min(boxes[i][0] for i in members), min(boxes[i][1] for i in members),
                    max(boxes[i][2] for i in members), max(boxes[i][3] for i in members))
            if not _bboxes_touch(cbox, pulled_gltf, 0.0):
                continue
            area = sum(comps[i]["area"] for i in members)
            if best is None or area > best[0]:
                best = (area, members)
        if best is None:
            print(f"FRONTAGE {fid}: no component cluster intersects pulled footprint "
                  f"(pull off={poff:.1f}m; {len(comps)} seeded components, {len(clusters)} clusters)")
            continue
        _area, members = best
        # Neighbour-swallow guard: seeded neighbours (pulled boxes of
        # adjacent frontage masses overlap at corners) and flat face strips
        # may chain into the cluster, but their hull points outside the
        # pulled footprint box are not this building's mass — clip every
        # member hull POLYGON to that rotated box (builder geometry, not
        # fitted to rects; the AABB alone would keep strip points west/east
        # of the slanted face). Polygon clip, not point filter: the ranch
        # slab corners sit on the box boundary and were all dropped by the
        # point filter (183 kept 4/272 pts -> 2-pt hull, skipped).
        pts_all = [p for i in members for p in comps[i]["hull_xz"]]
        pts = [p for i in members
               for p in _clip_hull_to_box(comps[i]["hull_xz"], pulled_box)]
        if len(pts) < 3:
            pts = pts_all
        hull = convex_hull(pts)
        rect = to_scene_rect(hull)
        if not (3 <= len(rect) <= 24):
            print(f"FRONTAGE {fid}: union hull has {len(rect)} pts, skipped")
            continue
        hull_scene = [tuple(p) for p in rect]
        kept_rects, dropped = [], 0
        for r in rects:
            rcx = sum(p[0] for p in r) / len(r)
            rcy = sum(p[1] for p in r) / len(r)
            if _point_in_poly(rcx, rcy, hull_scene):
                dropped += 1
            else:
                kept_rects.append(r)
        rects = kept_rects
        key = tuple(map(tuple, rect))
        if key not in seen:
            seen.add(key)
            rects.append(rect)
        names = sorted({comps[i]["name"] for i in members})
        print(f"FRONTAGE {fid}: cluster of {len(members)} components {names[:4]} "
              f"-> union rect {rect} (dropped {dropped} fragment rects)")

    if not (100 <= len(rects) <= 4000):
        print(f"WARNING: included rects={len(rects)} outside expected 100..4000 "
              f"(area {AREA_MIN}..{AREA_MAX} m2, height {HEIGHT_MIN}..{HEIGHT_MAX} m); "
              "inspect the sample/names below before trusting the filter.")

    print(f"mesh nodes: {mesh_nodes}")
    print(f"components examined (name-filtered nodes only): {examined}")
    print(f"included: {len(included)} (rects kept after 3-6pt + exact-dup filter: {len(rects)}, dupes dropped: {dupes})")
    print(f"excluded by name (mesh nodes skipped wholesale): {excluded_by_name}")
    print(f"rejected by size/height: {rejected_size}")
    print("sample included (name, area m2, height m):")
    for item in included[:15]:
        print(f"  {item['name']!r}: area={item['area']:.1f} height={item['height']:.1f}")

    out = Path(args.out)
    out.write_text(json.dumps({"rects": rects}))
    print(f"wrote {out} ({out.stat().st_size} bytes)")

    boxes = town_bboxes(args.town)
    matched = 0
    for rect in rects:
        cx = sum(p[0] for p in rect) / len(rect)
        cy = sum(p[1] for p in rect) / len(rect)
        if any(x0 <= cx <= x1 and y0 <= cy <= y1 for x0, y0, x1, y1 in boxes):
            matched += 1
    print(f"cross-check vs town.json ({len(boxes)} building bboxes): "
          f"matched={matched} unmatched={len(rects) - matched}")
    for rect in rects[:5]:
        print(f"  sample rect: {rect}")


if __name__ == "__main__":
    main()
