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
import re
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
# `terr`/`template` added after the first run: terrain tiles are named
# JimmyTerr_*, LeeTerr_* etc. (evading `terrain`) and passed the size filter
# 1,483 times; Arch_*_Template archetypes sit at the origin.
EXCLUDE_RE = re.compile(
    r"tree|bush|oak|cypress|pine|birch|common|dead_|shrub|water|terrain|terr|template|road|"
    r"bridge|guard|sign|pole|fence|skirt|trunk|canopy|leaf|grass|flower",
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


def classify(gltf, reader, worlds):
    included, excluded_by_name, rejected_size, examined = [], 0, 0, 0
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
            if AREA_MIN <= area <= AREA_MAX and HEIGHT_MIN <= height <= HEIGHT_MAX:
                included.append({"name": name, "area": area, "height": height, "hull_xz": hull})
            else:
                rejected_size += 1
    return included, excluded_by_name, rejected_size, examined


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
    args = ap.parse_args()

    gltf, bin_chunk = load_glb(args.glb)
    reader = AccessorReader(gltf, bin_chunk)
    worlds = world_matrices(gltf)
    mesh_nodes = sum(1 for n in gltf.get("nodes", []) if "mesh" in n)
    included, excluded_by_name, rejected_size, examined = classify(gltf, reader, worlds)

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
