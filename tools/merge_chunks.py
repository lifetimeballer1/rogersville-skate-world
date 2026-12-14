#!/usr/bin/env python3
"""Merge static mesh primitives by material within spatial cells.

Pipeline step between chunking and packing:
    chunk_glb.py -> prune_glb.py -> merge_chunks.py -> gltfpack (-c -vpf -vtf -kn -km)

Reads a PLAIN (unpacked) chunked GLB, and for every mergeable static mesh
node occurrence bakes its world transform into the vertex streams and
concatenates primitives sharing (cell, material, attribute signature) into
one primitive per group: one draw call per material per cell. Triangles are
assigned to cells by centroid (never split), mirroring chunk_glb.py; with
--cell 0 the cells are the 3x3 chunk tiles themselves.

The output BIN is rebuilt from scratch: only bufferViews still referenced
after the splice (surviving/excluded prims, images, skins, animations) are
copied verbatim, followed by the merged group data. The source BIN prefix is
NOT retained, so source orphans and the now-superseded originals of merged
prims do not bloat the output (the old append-after-prefix scheme produced
~2.3x the source buffer, and prune_glb.py cannot shrink it afterwards
because it keeps the BIN verbatim). No follow-up prune is needed for size;
prune_glb after merge only trims unused JSON entries.

Input MUST be plain: meshopt-packed or quantized GLBs are refused (their
accessors cannot be read/baked here; run this on chunk_glb output before
gltfpack). Triangle conservation is asserted in-tool and the tool refuses
to write output on any mismatch.

Exclusions (nodes left untouched, logged with reasons): skinned, animated
or skin-joint nodes; instanced nodes; morph targets; non-triangle modes;
sparse / non-buffer-0 / unsupported attributes; transparent materials
(alphaMode BLEND/MASK — merging would break per-object sort order);
*Template* archetype nodes; singular world matrices; meshes used by more
than --reuse-max reachable nodes (hybrid reuse: baking every occurrence of
a shared mesh would multiply its vertex data per use, so heavily reused
meshes keep their shared accessors and node transforms). A node with any
excluded primitive is excluded whole.

Runtime visibility toggles in web/game.js act only on objects built or
cloned in JS at runtime (extrasMesh rails, procedural townMeshes, parked
cars, vehicle/rider rigs; photo mode is CSS). The loaded Blender map is
traversed uniformly (matrixAutoUpdate/castShadow/receiveShadow) with no
per-node show/hide, so no world-GLB node group needs toggle exclusion.

Usage:
    python tools/merge_chunks.py [--input PATH] [--output PATH]
        [--cell METRES] [--tile t12] [--reuse-max N]
"""
import argparse
import collections
import json
import math
import re
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
# Chunk tile edges, identical to tools/chunk_glb.py (gltf coords).
X_EDGES = [-712.0, 1558.67, 3829.33, 6100.0]
Z_EDGES = [-4500.0, -1829.33, 841.33, 3512.0]
COMP_TYPE = {5120: np.int8, 5121: np.uint8, 5122: np.int16,
             5123: np.uint16, 5125: np.uint32, 5126: np.float32}
TYPE_N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
TILE_RE = re.compile(r"_t([0-2])([0-2])$")


class MergeError(Exception):
    pass


def load_glb(path):
    data = Path(path).read_bytes()
    magic, _version, _length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67:
        raise ValueError(f"{path}: not a GLB (bad magic)")
    off, gltf, bin_chunk = 12, None, b""
    while off + 8 <= len(data):
        clen, ctype = struct.unpack_from("<II", data, off)
        payload = data[off + 8:off + 8 + clen]
        if ctype == 0x4E4F534A:
            gltf = json.loads(payload)
        elif ctype == 0x004E4942:
            bin_chunk = payload
            break
        off += 8 + clen
    if gltf is None:
        raise ValueError(f"{path}: no JSON chunk")
    return gltf, bin_chunk


class Reader:
    """Accessor reads preserving component dtype (stride-aware)."""

    def __init__(self, gltf, bin_chunk):
        self.gltf, self.bin = gltf, bin_chunk

    def _check(self, idx):
        acc = self.gltf["accessors"][idx]
        if "sparse" in acc:
            raise MergeError(f"sparse accessor {idx}")
        view = self.gltf["bufferViews"][acc["bufferView"]]
        if view.get("buffer", 0) != 0:
            raise MergeError(f"accessor {idx} is not in buffer 0")
        return acc, view

    def raw(self, idx):
        acc, view = self._check(idx)
        dtype, ncomp = COMP_TYPE[acc["componentType"]], TYPE_N[acc["type"]]
        count = acc["count"]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = view.get("byteStride")
        item = np.dtype(dtype).itemsize * ncomp
        if stride is None or stride == item:
            return np.frombuffer(self.bin, dtype=dtype, count=count * ncomp,
                                 offset=start).reshape(count, ncomp)
        raw = np.frombuffer(self.bin, dtype=np.uint8, count=count * stride, offset=start)
        return raw.reshape(count, stride)[:, :item].copy().view(dtype).reshape(count, ncomp)

    def floats(self, idx):
        acc, _ = self._check(idx)
        arr = self.raw(idx).astype(np.float64)
        if acc.get("normalized"):
            dtype = COMP_TYPE[acc["componentType"]]
            if np.issubdtype(dtype, np.integer):
                info = np.iinfo(dtype)
                arr = arr / max(abs(info.min), info.max)
        return arr


def quat_to_mat(x, y, z, w):
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ], dtype=np.float64)


def local_matrix(node):
    if "matrix" in node:
        return np.array(node["matrix"], dtype=np.float64).reshape(4, 4).T.copy()
    m = np.eye(4)
    m[:3, 3] = node.get("translation", [0, 0, 0])
    if "rotation" in node:
        m[:3, :3] = quat_to_mat(*node["rotation"])
    if "scale" in node:
        m[:3, :3] = m[:3, :3] @ np.diag(node["scale"])
    return m


def world_matrices(gltf):
    nodes = gltf.get("nodes", [])
    parent = {}
    for i, node in enumerate(nodes):
        for child in node.get("children", []):
            parent[child] = i
    cache = {}

    def world(i, seen=frozenset()):
        if i in cache:
            return cache[i]
        if i in seen:
            return np.eye(4)
        m = local_matrix(nodes[i])
        if i in parent:
            m = world(parent[i], seen | {i}) @ m
        cache[i] = m
        return m

    return [world(i) for i in range(len(nodes))]


def prim_tris(gltf, prim):
    if "indices" in prim:
        return gltf["accessors"][prim["indices"]]["count"] // 3
    return gltf["accessors"][prim["attributes"]["POSITION"]]["count"] // 3


def mesh_tris(gltf, mesh_idx):
    return sum(prim_tris(gltf, p) for p in gltf["meshes"][mesh_idx].get("primitives", []))


def reachable(gltf):
    seen, stack = set(), []
    for scene in gltf.get("scenes", []):
        stack.extend(scene.get("nodes", []))
    while stack:
        i = stack.pop()
        if i in seen or not (0 <= i < len(gltf.get("nodes", []))):
            continue
        seen.add(i)
        stack.extend(gltf["nodes"][i].get("children", []))
    return seen


def reachable_tris(gltf):
    return sum(mesh_tris(gltf, gltf["nodes"][i]["mesh"])
               for i in reachable(gltf) if "mesh" in gltf["nodes"][i])


def current_parents(gltf):
    parent = {}
    for i, node in enumerate(gltf.get("nodes", [])):
        for c in node.get("children", []):
            parent[c] = i
    return parent


def scene_index_of(gltf, node_idx):
    parent = current_parents(gltf)
    root, seen = node_idx, {node_idx}
    while root in parent and parent[root] not in seen:
        root = parent[root]
        seen.add(root)
    for si, scene in enumerate(gltf.get("scenes", [])):
        if root in scene.get("nodes", []):
            return si
    return None


def world_aabb(reader, gltf, mesh, world_m):
    lo = hi = None
    for prim in mesh.get("primitives", []):
        acc = gltf["accessors"][prim["attributes"]["POSITION"]]
        if "min" in acc and "max" in acc:
            p_lo, p_hi = np.array(acc["min"], float), np.array(acc["max"], float)
        else:
            pts = reader.floats(prim["attributes"]["POSITION"])
            p_lo, p_hi = pts.min(axis=0), pts.max(axis=0)
        lo = p_lo if lo is None else np.minimum(lo, p_lo)
        hi = p_hi if hi is None else np.maximum(hi, p_hi)
    if lo is None:
        return None
    corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1])
                        for z in (lo[2], hi[2])], dtype=np.float64)
    wc = corners @ world_m[:3, :3].T + world_m[:3, 3]
    return wc.min(axis=0), wc.max(axis=0)


def normalize_rows(a):
    n = np.linalg.norm(a, axis=1, keepdims=True)
    return np.divide(a, n, out=np.zeros_like(a), where=n > 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", "--glb", default=str(ROOT / "rogersville_skate_world_chunked.glb"))
    ap.add_argument("--output", "--out", default=str(ROOT / "rogersville_skate_world_merged.glb"))
    ap.add_argument("--cell", type=float, default=750.0,
                    help="merge cell size in metres over gltf XZ (0 = chunk tiles)")
    ap.add_argument("--tile", default=None,
                    help="only merge nodes whose AABB centre is in this tile, e.g. t12")
    ap.add_argument("--reuse-max", type=int, default=4,
                    help="meshes used by more than this many reachable nodes are kept "
                         "shared (not merge-baked); 0 merges nothing, large = merge all")
    args = ap.parse_args()

    gltf, bin_chunk = load_glb(args.input)
    used = set(gltf.get("extensionsUsed", []))
    if "EXT_meshopt_compression" in used or "KHR_mesh_quantization" in used:
        raise SystemExit("input is packed/quantized GLB; merge_chunks needs the PLAIN "
                         "chunk_glb output (run before gltfpack)")
    if not gltf.get("buffers") or "byteLength" not in gltf["buffers"][0] \
            or "uri" in gltf["buffers"][0]:
        raise SystemExit("input must be a single embedded buffer 0")
    orig_bin_len = int(gltf["buffers"][0]["byteLength"])
    if len(bin_chunk) < orig_bin_len:
        raise SystemExit("BIN chunk shorter than buffers[0].byteLength")
    reader = Reader(gltf, bin_chunk)
    worlds = world_matrices(gltf)
    for key in ("meshes", "nodes", "accessors", "bufferViews"):
        gltf.setdefault(key, [])

    animated, joints = set(), set()
    for anim in gltf.get("animations", []):
        for ch in anim.get("channels", []):
            t = ch.get("target", {})
            if "node" in t:
                animated.add(t["node"])
    for skin in gltf.get("skins", []):
        joints.update(skin.get("joints", []))
    if gltf.get("nodes") and any("extensions" in n and
                                  "EXT_mesh_gpu_instancing" in n.get("extensions", {})
                                  for n in gltf["nodes"]):
        print("WARNING: EXT_mesh_gpu_instancing nodes present; they are excluded", file=sys.stderr)

    transparent_mats = {i for i, m in enumerate(gltf.get("materials", []))
                        if m.get("alphaMode", "OPAQUE") != "OPAQUE"}

    tile_rect = None
    if args.tile:
        m = re.fullmatch(r"t([0-2])([0-2])", args.tile)
        if not m:
            raise SystemExit(f"--tile must look like t12, got {args.tile!r}")
        ti, tj = int(m.group(1)), int(m.group(2))
        tile_rect = (X_EDGES[ti], X_EDGES[ti + 1], Z_EDGES[tj], Z_EDGES[tj + 1])

    def cell_of(cx, cz):
        if args.cell and args.cell > 0:
            return (int(math.floor((cx - X_EDGES[0]) / args.cell)),
                    int(math.floor((cz - Z_EDGES[0]) / args.cell)))
        ti = int(np.clip(np.searchsorted(X_EDGES[1:-1], cx, side="right"), 0, 2))
        tj = int(np.clip(np.searchsorted(Z_EDGES[1:-1], cz, side="right"), 0, 2))
        return (ti, tj)

    total_in = reachable_tris(gltf)
    reach = reachable(gltf)
    # Hybrid reuse: mesh multiplicity across all reachable nodes. Meshes used
    # by many nodes store their verts once in the source; baking every
    # occurrence into world-space groups would multiply that data per use,
    # so heavily reused meshes stay as shared-accessor nodes instead.
    mesh_uses = collections.Counter(gltf["nodes"][i]["mesh"] for i in reach
                                    if "mesh" in gltf["nodes"][i])

    def exclusion_reason(ni):
        node = gltf["nodes"][ni]
        if "skin" in node:
            return "skinned node"
        if "camera" in node:
            return "camera node"
        if "extensions" in node and "EXT_mesh_gpu_instancing" in node.get("extensions", {}):
            return "instanced node"
        if ni in animated:
            return "animated node"
        if ni in joints:
            return "skin joint"
        mesh_name = gltf["meshes"][node["mesh"]].get("name") or ""
        if "Template" in (node.get("name") or "") or "Template" in mesh_name:
            return "template archetype node"
        for prim in gltf["meshes"][node["mesh"]].get("primitives", []):
            if prim.get("mode", 4) != 4:
                return f"non-triangle primitive mode {prim.get('mode')}"
            if prim.get("targets"):
                return "morph targets"
            if prim.get("material") in transparent_mats:
                return "transparent material"
            attrs = prim.get("attributes", {})
            if "POSITION" not in attrs:
                return "missing POSITION"
            for aname, aidx in attrs.items():
                if aname in ("JOINTS_0", "WEIGHTS_0"):
                    return "skinned primitive"
                if aname not in ("POSITION", "NORMAL", "TANGENT") \
                        and not aname.startswith(("TEXCOORD_", "COLOR_")):
                    return f"unsupported attribute {aname}"
                try:
                    reader._check(aidx)
                except MergeError as e:
                    return str(e)
            if "indices" in prim:
                try:
                    reader._check(prim["indices"])
                except MergeError as e:
                    return str(e)
        return None

    # Survey reachable mesh nodes.
    selected, excluded = [], collections.Counter()
    excluded_tris = 0
    reuse_meshes, reuse_pos_accs = set(), set()
    reuse_tris = reuse_verts_occ = 0
    for ni in sorted(reach):
        node = gltf["nodes"][ni]
        if "mesh" not in node:
            continue
        if tile_rect is not None:
            try:
                bb = world_aabb(reader, gltf, gltf["meshes"][node["mesh"]], worlds[ni])
            except MergeError:
                bb = None
            if bb is None:
                excluded["no-bbox"] += 1
                excluded_tris += mesh_tris(gltf, node["mesh"])
                continue
            c = (bb[0] + bb[1]) / 2
            if not (tile_rect[0] <= c[0] <= tile_rect[1] and tile_rect[2] <= c[2] <= tile_rect[3]):
                excluded["outside-tile-scope"] += 1
                excluded_tris += mesh_tris(gltf, node["mesh"])
                continue
        reason = exclusion_reason(ni)
        if reason is None and mesh_uses[node["mesh"]] > args.reuse_max:
            reason = "reused mesh (kept shared)"
        if reason:
            excluded[reason] += 1
            excluded_tris += mesh_tris(gltf, node["mesh"])
            if reason == "reused mesh (kept shared)":
                reuse_meshes.add(node["mesh"])
                reuse_tris += mesh_tris(gltf, node["mesh"])
                for prim in gltf["meshes"][node["mesh"]].get("primitives", []):
                    pai = prim.get("attributes", {}).get("POSITION")
                    if pai is not None:
                        reuse_pos_accs.add(pai)
                        reuse_verts_occ += gltf["accessors"][pai]["count"]
        else:
            selected.append(ni)
    reuse_verts_stored = sum(gltf["accessors"][a]["count"] for a in reuse_pos_accs)
    sel_set = set(selected)

    # Bake + group by (cell, material, attribute signature), triangles by centroid.
    groups = {}
    src_tris = src_verts = 0
    extras_dropped = 0
    for ni in selected:
        wm = worlds[ni]
        rot = wm[:3, :3]
        det = float(np.linalg.det(rot))
        if det == 0.0:
            raise SystemExit(f"singular world matrix on mergeable node {ni} "
                             f"{gltf['nodes'][ni].get('name')!r}; refusing to guess")
        nmat = np.linalg.inv(rot).T
        flip = det < 0
        for prim in gltf["meshes"][gltf["nodes"][ni]["mesh"]].get("primitives", []):
            if prim.get("extras") is not None:
                extras_dropped += 1
            attrs = prim["attributes"]
            pos_w = reader.floats(attrs["POSITION"]) @ rot.T + wm[:3, 3]
            nv = len(pos_w)
            nrm_w = normalize_rows(reader.floats(attrs["NORMAL"]) @ nmat.T) \
                if "NORMAL" in attrs else None
            tan_w = None
            if "TANGENT" in attrs:
                t = reader.floats(attrs["TANGENT"]).copy()
                t[:, :3] = normalize_rows(t[:, :3] @ nmat.T)
                if flip:
                    t[:, 3] = -t[:, 3]
                tan_w = t
            passthrough = []
            sig = [("POSITION", 5126, "VEC3", False, False)]
            if nrm_w is not None:
                sig.append(("NORMAL", 5126, "VEC3", False, False))
            if tan_w is not None:
                sig.append(("TANGENT", 5126, "VEC4", False, False))
            for aname, aidx in attrs.items():
                if aname in ("POSITION", "NORMAL", "TANGENT"):
                    continue
                # Keep the source encoding verbatim (componentType/normalized);
                # only POSITION/NORMAL/TANGENT are rebaked as float32.
                sacc = gltf["accessors"][aidx]
                meta = (sacc["componentType"], sacc["type"],
                        bool(sacc.get("normalized")),
                        "min" in sacc and "max" in sacc)
                passthrough.append((aname, reader.raw(aidx), meta))
                sig.append((aname,) + meta)
            if "indices" in prim:
                tris = reader.raw(prim["indices"]).astype(np.int64).ravel().reshape(-1, 3)
            else:
                tris = np.arange(nv, dtype=np.int64).reshape(-1, 3)
            if flip:
                tris = tris[:, [0, 2, 1]]
            cents = pos_w[tris].mean(axis=1)
            cells = np.array([cell_of(cx, cz) for cx, cz in zip(cents[:, 0], cents[:, 2])])
            mat = prim.get("material")
            src_tris += len(tris)
            src_verts += nv
            for cell in {tuple(c) for c in cells.tolist()}:
                sel = np.where((cells == np.array(cell)).all(axis=1))[0]
                tt = tris[sel]
                uniq, inverse = np.unique(tt, return_inverse=True)
                inverse = np.asarray(inverse).reshape(tt.shape).astype("<u4")
                key = (cell, mat, tuple(sorted(sig)))
                G = groups.setdefault(key, {"pos": [], "nrm": [], "tan": [],
                                             "pass": {}, "passmeta": {},
                                             "idx": [], "verts": 0, "tris": 0})
                base = G["verts"]
                G["pos"].append(pos_w[uniq].astype("<f4"))
                if nrm_w is not None:
                    G["nrm"].append(nrm_w[uniq].astype("<f4"))
                if tan_w is not None:
                    G["tan"].append(tan_w[uniq].astype("<f4"))
                for aname, raw_arr, meta in passthrough:
                    G["pass"].setdefault(aname, []).append(raw_arr[uniq])
                    G["passmeta"][aname] = meta
                G["idx"].append((inverse.reshape(-1).astype(np.int64) + base).astype("<u4"))
                G["verts"] += len(uniq)
                G["tris"] += len(tt)

    merged_tris = sum(G["tris"] for G in groups.values())
    merged_verts = sum(G["verts"] for G in groups.values())
    src_prims = sum(len(gltf["meshes"][gltf["nodes"][ni]["mesh"]].get("primitives", []))
                    for ni in selected)
    if merged_tris != src_tris:
        raise SystemExit(f"triangle conservation FAILED in merge: source {src_tris} "
                         f"!= merged {merged_tris}; refusing to write output")
    untouched_tris = total_in - src_tris
    if src_tris + untouched_tris != total_in:
        raise SystemExit("internal accounting error: tris do not add up")

    # Merged payloads are staged in merged_bin; bin_base is set to the
    # compacted-survivor length by the compaction pass (which runs before
    # the merged meshes are built), so offsets land at their final place.
    # The source BIN is not retained.
    merged_bin = bytearray()
    bin_base = [0]

    def add_accessor(data, comp_type, type_, count, target, arr=None, normalized=False):
        while (bin_base[0] + len(merged_bin)) % 4:
            merged_bin.append(0)
        offset = bin_base[0] + len(merged_bin)
        merged_bin.extend(data)
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": offset,
                                     "byteLength": len(data), "target": target})
        acc = {"bufferView": len(gltf["bufferViews"]) - 1, "byteOffset": 0,
               "componentType": comp_type, "count": int(count), "type": type_}
        if normalized:
            acc["normalized"] = True
        if arr is not None and len(arr):
            acc["min"] = arr.min(axis=0).astype(np.float64).tolist()
            acc["max"] = arr.max(axis=0).astype(np.float64).tolist()
        gltf["accessors"].append(acc)
        return len(gltf["accessors"]) - 1

    merged_nodes, merged_meshes = [], []

    # Splice: merged nodes become scene roots in place of each selected node
    # (children, if any, keep their place under a world-matrix anchor).
    # Merged groups are global per cell, so attach them to the scene of the
    # first selected node per scene instead of duplicating per node.
    scenes_touched = {}
    for ni in selected:
        orig_node = gltf["nodes"][ni]
        replacements = []
        if orig_node.get("children"):
            anchor = {"name": f"{orig_node.get('name', ni)}_anchor",
                      "matrix": worlds[ni].flatten(order="F").tolist(),
                      "children": list(orig_node["children"])}
            for k in ("camera", "extras", "extensions"):
                if k in orig_node:
                    anchor[k] = orig_node[k]
            del orig_node["children"]
            gltf["nodes"].append(anchor)
            replacements.append(len(gltf["nodes"]) - 1)
        si = scene_index_of(gltf, ni)
        parent = current_parents(gltf).get(ni)
        if parent is not None:
            kids = gltf["nodes"][parent]["children"]
            kids.remove(ni)
            if not kids:
                del gltf["nodes"][parent]["children"]
        elif si is not None:
            gltf["scenes"][si]["nodes"].remove(ni)
        if si is not None:
            gltf["scenes"][si]["nodes"].extend(replacements)
            scenes_touched.setdefault(si, True)

    # Buffer compaction with full remap: keep only scene-reachable (post-
    # splice, i.e. surviving/excluded) nodes and the meshes/accessors/views
    # they transitively reference — plus images, skins and animations.
    # Referenced source views are copied verbatim into a fresh BIN prefix;
    # everything else (superseded originals of merged prims, pre-existing
    # orphans, unreachable nodes/meshes) is dropped. Dropping, not dummy-
    # repointing, is required: gltfpack validates every accessor in the file.
    ref_accs = set()
    for i in reachable(gltf):
        node = gltf["nodes"][i]
        if "mesh" not in node:
            continue
        for prim in gltf["meshes"][node["mesh"]].get("primitives", []):
            ref_accs.update(prim.get("attributes", {}).values())
            if "indices" in prim:
                ref_accs.add(prim["indices"])
            for tgt in prim.get("targets", []):
                ref_accs.update(tgt.values())
    for skin in gltf.get("skins", []):
        if "inverseBindMatrices" in skin:
            ref_accs.add(skin["inverseBindMatrices"])
    for anim in gltf.get("animations", []):
        for samp in anim.get("samplers", []):
            ref_accs.update(x for x in (samp.get("input"), samp.get("output"))
                            if x is not None)
    kept_nodes = sorted(reachable(gltf))
    ref_views = set()
    for ai in ref_accs:
        sacc = gltf["accessors"][ai]
        if "bufferView" in sacc:
            ref_views.add(sacc["bufferView"])
        sp = sacc.get("sparse")
        if sp:
            ref_views.add(sp["indices"]["bufferView"])
            ref_views.add(sp["values"]["bufferView"])
    for im in gltf.get("images", []):
        if "bufferView" in im:
            ref_views.add(im["bufferView"])
    compact_bin = bytearray()
    survivor_views = []
    vmap = {}
    old_views = gltf["bufferViews"]

    def copy_view(vi):
        if vi in vmap:
            return vmap[vi]
        while len(compact_bin) % 4:
            compact_bin.append(0)
        src = old_views[vi]
        off = src.get("byteOffset", 0)
        ln = src["byteLength"]
        payload = bytes(bin_chunk[off:off + ln])
        if len(payload) < ln:
            payload += b"\0" * (ln - len(payload))
        nv = dict(src)
        nv["buffer"] = 0
        nv["byteOffset"] = len(compact_bin)
        nv["byteLength"] = ln
        compact_bin.extend(payload)
        vmap[vi] = len(survivor_views)
        survivor_views.append(nv)
        return vmap[vi]

    for vi in sorted(ref_views):
        copy_view(vi)
    for im in gltf.get("images", []):
        if "bufferView" in im:
            im["bufferView"] = vmap[im["bufferView"]]

    dropped_view_bytes = sum(old_views[v]["byteLength"]
                             for v in range(len(old_views)) if v not in vmap)
    kept_accs = sorted(ref_accs)
    acc_remap = {o: n for n, o in enumerate(kept_accs)}
    unref_accs = len(gltf["accessors"]) - len(kept_accs)
    old_accs = gltf["accessors"]
    new_accs = []
    for ai in kept_accs:
        a = dict(old_accs[ai])
        if "bufferView" in a:
            a["bufferView"] = vmap[a["bufferView"]]
        sp = a.get("sparse")
        if sp:
            a["sparse"] = dict(sp)
            a["sparse"]["indices"] = {**sp["indices"],
                                      "bufferView": vmap[sp["indices"]["bufferView"]]}
            a["sparse"]["values"] = {**sp["values"],
                                     "bufferView": vmap[sp["values"]["bufferView"]]}
        new_accs.append(a)
    gltf["accessors"] = new_accs
    kept_meshes = sorted({gltf["nodes"][i]["mesh"] for i in kept_nodes
                          if "mesh" in gltf["nodes"][i]})
    mesh_remap = {o: n for n, o in enumerate(kept_meshes)}
    old_meshes = gltf["meshes"]
    new_meshes = []
    for mi in kept_meshes:
        m = dict(old_meshes[mi])
        prims = []
        for prim in m.get("primitives", []):
            p = dict(prim)
            if "attributes" in p:
                p["attributes"] = {k: acc_remap[v] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = acc_remap[p["indices"]]
            if "targets" in p:
                p["targets"] = [{k: acc_remap[v] for k, v in t.items()}
                                for t in p["targets"]]
            prims.append(p)
        m["primitives"] = prims
        new_meshes.append(m)
    gltf["meshes"] = new_meshes
    node_remap = {o: n for n, o in enumerate(kept_nodes)}
    old_nodes = gltf["nodes"]
    new_nodes = []
    for ni in kept_nodes:
        nd = dict(old_nodes[ni])
        if "mesh" in nd:
            nd["mesh"] = mesh_remap[nd["mesh"]]
        if "children" in nd:
            nd["children"] = [node_remap[c] for c in nd["children"]]
        new_nodes.append(nd)
    gltf["nodes"] = new_nodes
    for sc in gltf.get("scenes", []):
        if "nodes" in sc:
            sc["nodes"] = [node_remap[n] for n in sc["nodes"]]
    for skin in gltf.get("skins", []):
        if "inverseBindMatrices" in skin:
            skin["inverseBindMatrices"] = acc_remap[skin["inverseBindMatrices"]]
        if "skeleton" in skin:
            skin["skeleton"] = node_remap[skin["skeleton"]]
        if "joints" in skin:
            skin["joints"] = [node_remap[j] for j in skin["joints"]]
    for anim in gltf.get("animations", []):
        for samp in anim.get("samplers", []):
            for kk in ("input", "output"):
                if kk in samp:
                    samp[kk] = acc_remap[samp[kk]]
        for ch in anim.get("channels", []):
            tgt = ch.get("target", {})
            if "node" in tgt:
                tgt["node"] = node_remap[tgt["node"]]
    gltf["bufferViews"] = survivor_views
    bin_base[0] = len(compact_bin)
    prims_before = sum(len(old_meshes[old_nodes[i]["mesh"]].get("primitives", []))
                       for i in reach if "mesh" in old_nodes[i])
    survived_names = [old_nodes[i].get("name", "") for i in sorted(reach - sel_set)
                      if "mesh" in old_nodes[i]]
    gone_names = [old_nodes[i].get("name", "") for i in sorted(sel_set)]

    for (cell, mat, sig), G in sorted(groups.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        out_attrs = {}
        pos = np.concatenate(G["pos"]) if G["pos"] else np.zeros((0, 3), "<f4")
        out_attrs["POSITION"] = add_accessor(pos.tobytes(), 5126, "VEC3", len(pos), 34962, arr=pos)
        if G["nrm"]:
            na = np.concatenate(G["nrm"])
            out_attrs["NORMAL"] = add_accessor(na.tobytes(), 5126, "VEC3", len(na), 34962)
        if G["tan"]:
            ta = np.concatenate(G["tan"])
            out_attrs["TANGENT"] = add_accessor(ta.tobytes(), 5126, "VEC4", len(ta), 34962)
        for aname, chunks in G["pass"].items():
            aa = np.concatenate(chunks)
            comp, typ, norm, has_mm = G["passmeta"][aname]
            arr = None
            if has_mm and len(aa):
                arr = aa.astype(np.float64)
                if norm:
                    info = np.iinfo(COMP_TYPE[comp])
                    arr = arr / max(abs(info.min), info.max)
            out_attrs[aname] = add_accessor(aa.tobytes(), comp, typ, len(aa), 34962,
                                            arr=arr, normalized=norm)
        idx = np.concatenate(G["idx"]) if G["idx"] else np.zeros(0, np.uint32)
        if len(pos) <= 65535:
            ia = add_accessor(idx.astype("<u2").tobytes(), 5123, "SCALAR", len(idx), 34963)
        else:
            ia = add_accessor(idx.astype("<u4").tobytes(), 5125, "SCALAR", len(idx), 34963)
        prim = {"attributes": out_attrs, "indices": ia, "mode": 4}
        if mat is not None:
            prim["material"] = mat
        mname = f"merged_c{cell[0]}_{cell[1]}_m{mat}"
        gltf["meshes"].append({"name": mname, "primitives": [prim]})
        gltf["nodes"].append({"name": mname, "mesh": len(gltf["meshes"]) - 1})
        merged_nodes.append(len(gltf["nodes"]) - 1)
        merged_meshes.append(mname)

    for si in scenes_touched:
        gltf["scenes"][si]["nodes"].extend(merged_nodes)

    total_out = reachable_tris(gltf)
    if total_out != total_in:
        raise SystemExit(f"total triangle mismatch after splice: in={total_in} "
                         f"out={total_out}; refusing to write output")

    bin_payload = bytes(compact_bin) + bytes(merged_bin)
    new_bin_len = len(bin_payload)
    for bv in gltf["bufferViews"]:
        if bv.get("buffer", 0) == 0 and bv.get("byteOffset", 0) + bv["byteLength"] > new_bin_len:
            raise SystemExit("internal error: bufferView beyond new buffer length")
    gltf["buffers"][0]["byteLength"] = new_bin_len
    json_bytes = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    json_bytes += b" " * (-len(json_bytes) % 4)
    bin_padded = bin_payload + b"\0" * (-len(bin_payload) % 4)
    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_padded)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total_len))
        f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
        f.write(json_bytes)
        f.write(struct.pack("<II", len(bin_padded), 0x004E4942))
        f.write(bin_padded)
    with open(out_path, "rb") as f:
        magic, _v, length = struct.unpack("<III", f.read(12))
        if magic != 0x46546C67 or length != out_path.stat().st_size:
            raise SystemExit("post-write validation failed: header length")

    survived = survived_names
    gone = gone_names
    print(f"input:  {args.input}")
    print(f"output: {out_path} ({out_path.stat().st_size} bytes, "
          f"buffer 0: {orig_bin_len} -> {new_bin_len} bytes)")
    print(f"cell: {args.cell if args.cell and args.cell > 0 else 'chunk tiles (3x3)'}"
          f"{' tile-scope ' + args.tile if args.tile else ''}")
    print(f"reachable mesh nodes: {sum(1 for i in reach if 'mesh' in old_nodes[i])} "
          f"(before splice numbering)")
    print(f"merged nodes: {len(selected)} ({len(gone)} names orphaned from scene graph, "
          f"e.g. {gone[:6]}) src prims: {src_prims} -> merged prims: {len(merged_nodes)}")
    print(f"unmerged mesh nodes surviving by name: {len(survived)} (e.g. {survived[:6]})")
    print(f"excluded nodes: {sum(excluded.values())} tris {excluded_tris} reasons: {dict(excluded)}")
    print(f"hybrid reuse (--reuse-max {args.reuse_max}): {len(reuse_meshes)} meshes kept shared "
          f"({reuse_verts_stored} distinct stored POSITION verts; {reuse_verts_occ} "
          f"per-occurrence verts not baked; {reuse_tris} tris; "
          f"{excluded.get('reused mesh (kept shared)', 0)} nodes)")
    print(f"materials touched by merge: {len({k[1] for k in groups})} "
          f"of {len(gltf.get('materials', []))}; primitive extras dropped: {extras_dropped}")
    print(f"merged verts: {merged_verts} (source {src_verts}; per-cell dedup may drop "
          f"unreferenced/cross-cell-duplicated verts, index count is conserved)")
    print(f"buffer compaction: kept {len(compact_bin)} survivor bytes "
          f"({len(vmap)} views), dropped {dropped_view_bytes} unreferenced view bytes, "
          f"{unref_accs} source accessors dropped; "
          f"merged payload {len(merged_bin)} bytes")
    print(f"total tris (scene-reachable): in={total_in} out={total_out} preserved={total_in == total_out}")
    print(f"estimated draw calls (reachable prims): before={prims_before} "
          f"after={sum(len(gltf['meshes'][gltf['nodes'][i]['mesh']].get('primitives', [])) for i in reachable(gltf) if 'mesh' in gltf['nodes'][i])}")


if __name__ == "__main__":
    main()
