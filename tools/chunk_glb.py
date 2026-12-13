#!/usr/bin/env python3
"""Spatially chunk map-spanning meshes of a GLB into a 3x3 tile grid.

Reads a GLB, finds every (node, mesh) occurrence whose world-space AABB
span exceeds 800 m in X or Z (gltf coords), and replaces that node with up
to 9 tile nodes. Each tile mesh holds the triangles whose centroid falls in
that tile (triangles are never split), baked to world space with an identity
node transform, so every tile frustum-culls on its own in the web game.

Original meshes/accessors are kept verbatim in the output (chunked source
meshes end up unreferenced by any scene node); new vertex/index data is
appended to buffer 0. Only POSITION/NORMAL/TEXCOORD_*/COLOR_*/TANGENT
attributes are carried over; skinned, animated, joint, morph-target,
non-triangle, sparse-accessor or non-buffer-0 occurrences are left in place
and reported as unchunkable.

World-matrix composition and GLB/accessor reading follow the pattern in
tools/extract_blender_buildings.py.

Usage:
    python tools/chunk_glb.py [--input PATH] [--output PATH]
"""
import argparse
import json
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SPAN_THRESHOLD = 800.0
X_EDGES = [-712.0, 1558.67, 3829.33, 6100.0]  # even thirds of [-712, 6100]
Z_EDGES = [-4500.0, -1829.33, 841.33, 3512.0]  # even thirds of [-4500, 3512] (gltf z = -scene y)
COMP_TYPE = {5120: np.int8, 5121: np.uint8, 5122: np.int16,
             5123: np.uint16, 5125: np.uint32, 5126: np.float32}
TYPE_N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


class ChunkError(Exception):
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
            raise ChunkError(f"sparse accessor {idx}")
        view = self.gltf["bufferViews"][acc["bufferView"]]
        if view.get("buffer", 0) != 0:
            raise ChunkError(f"accessor {idx} is not in buffer 0")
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


def reachable_tris(gltf):
    """Triangles drawn by scene-reachable mesh nodes (each occurrence counts)."""
    seen, total, stack = set(), 0, []
    for scene in gltf.get("scenes", []):
        stack.extend(scene.get("nodes", []))
    while stack:
        i = stack.pop()
        if i in seen or not (0 <= i < len(gltf.get("nodes", []))):
            continue
        seen.add(i)
        node = gltf["nodes"][i]
        if "mesh" in node:
            total += mesh_tris(gltf, node["mesh"])
        stack.extend(node.get("children", []))
    return total


def current_parents(gltf):
    parent = {}
    for i, node in enumerate(gltf.get("nodes", [])):
        for c in node.get("children", []):
            parent[c] = i
    return parent


def scene_index_of(gltf, node_idx):
    """Scene whose root list contains this node's topmost ancestor, else None."""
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
    """World AABB from the 8 corners of the unioned local POSITION bbox."""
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


def chunkability(gltf, reader, node_idx, animated, joints, acc_cache):
    """Return (ok, reason) for chunking this occurrence."""
    node = gltf["nodes"][node_idx]
    if "skin" in node:
        return False, "skinned node"
    if "camera" in node:
        return False, "camera node"
    if node_idx in animated:
        return False, "animated node"
    if node_idx in joints:
        return False, "node is a skin joint"
    mesh = gltf["meshes"][node["mesh"]]
    for prim in mesh.get("primitives", []):
        if prim.get("mode", 4) != 4:
            return False, f"non-triangle primitive mode {prim.get('mode')}"
        if prim.get("targets"):
            return False, "morph targets"
        attrs = prim.get("attributes", {})
        if "POSITION" not in attrs:
            return False, "missing POSITION"
        for name, aidx in attrs.items():
            if name in ("JOINTS_0", "WEIGHTS_0"):
                return False, "skinned primitive"
            if not (name in ("POSITION", "NORMAL", "TANGENT")
                    or name.startswith(("TEXCOORD_", "COLOR_"))):
                return False, f"unsupported attribute {name}"
            try:
                acc, _view = reader._check(aidx)
            except ChunkError as e:
                return False, str(e)
            acc_cache[aidx] = acc
        if "indices" in prim:
            try:
                reader._check(prim["indices"])
            except ChunkError as e:
                return False, str(e)
            if "indices" not in acc_cache:
                acc_cache[prim["indices"]] = gltf["accessors"][prim["indices"]]
            if gltf["accessors"][prim["indices"]]["count"] % 3:
                return False, "index count not a multiple of 3"
        else:
            if gltf["accessors"][attrs["POSITION"]]["count"] % 3:
                return False, "vertex count not a multiple of 3"
    return True, ""


# --- main ---------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", "--glb", default=str(ROOT / "rogersville_skate_world.glb"))
    ap.add_argument("--output", "--out", default=str(ROOT / "rogersville_skate_world_chunked.glb"))
    ap.add_argument("--span", type=float, default=SPAN_THRESHOLD,
                    help="chunk occurrences whose world X or Z span exceeds this (m)")
    args = ap.parse_args()

    gltf, bin_chunk = load_glb(args.input)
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
        for sampler in anim.get("channels", []):
            t = sampler.get("target", {})
            if "node" in t:
                animated.add(t["node"])
    for skin in gltf.get("skins", []):
        joints.update(skin.get("joints", []))

    total_in = reachable_tris(gltf)

    # Survey: candidates from transformed POSITION bbox corners.
    candidates, unchunkable = [], []
    acc_cache = {}
    for ni, node in enumerate(gltf["nodes"]):
        if "mesh" not in node:
            continue
        mesh = gltf["meshes"][node["mesh"]]
        # _check during aabb may raise on sparse/non-buffer0: treat as skip.
        try:
            box = world_aabb(reader, gltf, mesh, worlds[ni])
        except ChunkError as e:
            unchunkable.append((ni, node.get("name", ""), str(e)))
            continue
        if box is None:
            continue
        lo, hi = box
        span = hi - lo
        if span[0] > args.span or span[2] > args.span:
            ok, reason = chunkability(gltf, reader, ni, animated, joints, acc_cache)
            if ok:
                candidates.append({
                    "node": ni, "mesh": node["mesh"],
                    "name": node.get("name") or mesh.get("name") or f"node{ni}",
                    "mesh_name": mesh.get("name") or f"mesh{node['mesh']}",
                    "world": worlds[ni].copy(), "span": span,
                    "tris_in": mesh_tris(gltf, node["mesh"]),
                })
            else:
                unchunkable.append((ni, node.get("name", ""), reason))

    extra = bytearray()

    def add_accessor(data, comp_type, type_, count, target, minmax=False, arr=None):
        while len(extra) % 4:
            extra.append(0)
        offset = orig_bin_len + len(extra)
        extra.extend(data)
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": offset,
                                     "byteLength": len(data), "target": target})
        acc = {"bufferView": len(gltf["bufferViews"]) - 1, "byteOffset": 0,
               "componentType": comp_type, "count": int(count), "type": type_}
        if minmax and arr is not None and len(arr):
            acc["min"] = arr.min(axis=0).astype(np.float64).tolist()
            acc["max"] = arr.max(axis=0).astype(np.float64).tolist()
        gltf["accessors"].append(acc)
        return len(gltf["accessors"]) - 1

    x_inner, z_inner = np.array(X_EDGES[1:-1]), np.array(Z_EDGES[1:-1])
    rows, chunked_meshes, tile_mesh_count, max_overshoot = [], set(), 0, 0.0

    for cand in candidates:
        ni, mi, world_m = cand["node"], cand["mesh"], cand["world"]
        mesh = gltf["meshes"][mi]
        rot = world_m[:3, :3]
        det = float(np.linalg.det(rot))
        if det == 0.0:
            unchunkable.append((ni, cand["name"], "singular world matrix"))
            continue
        try:
            normal_mat = np.linalg.inv(rot).T
        except np.linalg.LinAlgError:
            unchunkable.append((ni, cand["name"], "singular world matrix"))
            continue
        flip = det < 0

        # Per-primitive world-space data + tile id per triangle.
        prim_data = []
        tris_in = 0
        for prim in mesh.get("primitives", []):
            attrs = prim["attributes"]
            pos_w = reader.floats(attrs["POSITION"]) @ rot.T + world_m[:3, 3]
            n = len(pos_w)
            nrm_w = normalize_rows(reader.floats(attrs["NORMAL"]) @ normal_mat.T) \
                if "NORMAL" in attrs else None
            tan_w = None
            if "TANGENT" in attrs:
                t = reader.floats(attrs["TANGENT"]).copy()
                t[:, :3] = normalize_rows(t[:, :3] @ normal_mat.T)
                if flip:
                    t[:, 3] = -t[:, 3]
                tan_w = t
            passthrough = []  # (attr name, world-independent verts, gltf type)
            for name, aidx in attrs.items():
                if name in ("POSITION", "NORMAL", "TANGENT"):
                    continue
                passthrough.append((name, reader.floats(aidx),
                                    gltf["accessors"][aidx]["type"]))
            if "indices" in prim:
                tris = reader.raw(prim["indices"]).astype(np.int64).ravel().reshape(-1, 3)
            else:
                tris = np.arange(n, dtype=np.int64).reshape(-1, 3)
            if flip:
                tris = tris[:, [0, 2, 1]]
            tris_in += len(tris)
            cx = pos_w[tris].mean(axis=1)[:, 0]
            cz = pos_w[tris].mean(axis=1)[:, 2]
            ti = np.clip(np.searchsorted(x_inner, cx, side="right"), 0, 2)
            tj = np.clip(np.searchsorted(z_inner, cz, side="right"), 0, 2)
            prim_data.append({
                "pos": pos_w, "nrm": nrm_w, "tan": tan_w, "pass": passthrough,
                "tris": tris, "tile": (ti * 3 + tj).astype(np.int64),
                "material": prim.get("material"), "has_material": "material" in prim,
                "extras": prim.get("extras"),
            })

        tile_nodes, tris_out, cand_overshoot = [], 0, 0.0
        for tile in range(9):
            ti, tj = divmod(tile, 3)
            prims_out, t_lo, t_hi = [], None, None
            for pd in prim_data:
                tt = pd["tris"][pd["tile"] == tile]
                if len(tt) == 0:
                    continue
                uniq, inverse = np.unique(tt, return_inverse=True)
                inverse = np.asarray(inverse).reshape(tt.shape).astype("<u4")
                out_attrs = {}
                pos32 = pd["pos"][uniq].astype("<f4")
                out_attrs["POSITION"] = add_accessor(
                    pos32.tobytes(), 5126, "VEC3", len(pos32), 34962,
                    minmax=True, arr=pos32)
                lo_u, hi_u = pos32.min(axis=0), pos32.max(axis=0)
                t_lo = lo_u if t_lo is None else np.minimum(t_lo, lo_u)
                t_hi = hi_u if t_hi is None else np.maximum(t_hi, hi_u)
                if pd["nrm"] is not None:
                    n32 = pd["nrm"][uniq].astype("<f4")
                    out_attrs["NORMAL"] = add_accessor(n32.tobytes(), 5126, "VEC3", len(n32), 34962)
                if pd["tan"] is not None:
                    a32 = pd["tan"][uniq].astype("<f4")
                    out_attrs["TANGENT"] = add_accessor(a32.tobytes(), 5126, "VEC4", len(a32), 34962)
                for name, verts, type_ in pd["pass"]:
                    a32 = verts[uniq].astype("<f4")
                    out_attrs[name] = add_accessor(a32.tobytes(), 5126, type_, len(a32), 34962)
                idx_acc = add_accessor(inverse.tobytes(), 5125, "SCALAR",
                                       inverse.size, 34963)
                pout = {"attributes": out_attrs, "indices": idx_acc, "mode": 4}
                if pd["has_material"]:
                    pout["material"] = pd["material"]
                if pd["extras"] is not None:
                    pout["extras"] = pd["extras"]
                prims_out.append(pout)
                tris_out += len(tt)
            if not prims_out:
                continue
            tile_name = f"{cand['name']}_t{ti}{tj}"
            gltf["meshes"].append({"name": tile_name, "primitives": prims_out})
            gltf["nodes"].append({"name": tile_name, "mesh": len(gltf["meshes"]) - 1})
            tile_nodes.append(len(gltf["nodes"]) - 1)
            tile_mesh_count += 1
            over = max(float(X_EDGES[ti] - t_lo[0]), float(t_hi[0] - X_EDGES[ti + 1]),
                       float(Z_EDGES[tj] - t_lo[2]), float(t_hi[2] - Z_EDGES[tj + 1]), 0.0)
            cand_overshoot = max(cand_overshoot, over)

        if tris_out != tris_in or tris_in != cand["tris_in"]:
            raise SystemExit(
                f"triangle count mismatch for {cand['name']!r}: in={tris_in} "
                f"survey={cand['tris_in']} out={tris_out}; refusing to write output")

        # Splice replacements in: tiles are world-baked, so they (and any
        # children anchor) become scene roots; the original node is orphaned.
        orig_node = gltf["nodes"][ni]
        replacements = []
        if orig_node.get("children"):
            anchor = {"name": f"{cand['name']}_anchor",
                      "matrix": world_m.flatten(order="F").tolist(),
                      "children": list(orig_node["children"])}
            for k in ("camera", "extras", "extensions"):
                if k in orig_node:
                    anchor[k] = orig_node[k]
            del orig_node["children"]
            gltf["nodes"].append(anchor)
            replacements.append(len(gltf["nodes"]) - 1)
        replacements.extend(tile_nodes)

        parent = current_parents(gltf).get(ni)
        if parent is not None:
            si = scene_index_of(gltf, ni)  # before detaching from the parent
            kids = gltf["nodes"][parent]["children"]
            kids.remove(ni)
            if not kids:
                del gltf["nodes"][parent]["children"]
            if si is not None:
                gltf["scenes"][si].setdefault("nodes", []).extend(replacements)
        else:
            for scene in gltf.get("scenes", []):
                if ni in scene.get("nodes", []):
                    scene["nodes"].remove(ni)
                    scene["nodes"].extend(replacements)
                    break
            # Unplaced (orphan in input) replacements stay orphaned too.

        chunked_meshes.add(mi)
        max_overshoot = max(max_overshoot, cand_overshoot)
        rows.append((cand["name"], ni, tris_in, tris_out, len(tile_nodes), cand_overshoot))

    # Validate bufferView bounds against the new buffer length before writing.
    new_bin_len = orig_bin_len + len(extra)
    for bv in gltf["bufferViews"]:
        if bv.get("buffer", 0) == 0 and bv.get("byteOffset", 0) + bv["byteLength"] > new_bin_len:
            raise SystemExit("internal error: bufferView beyond new buffer length")

    total_out = reachable_tris(gltf)
    if total_out != total_in:
        raise SystemExit(f"total triangle mismatch: in={total_in} out={total_out}")

    gltf["buffers"][0]["byteLength"] = new_bin_len
    json_bytes = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    json_bytes += b" " * (-len(json_bytes) % 4)
    bin_payload = bytes(bin_chunk[:orig_bin_len]) + bytes(extra)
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

    # Post-write header validation: re-read chunk headers only.
    with open(out_path, "rb") as f:
        magic, _v, length = struct.unpack("<III", f.read(12))
        if magic != 0x46546C67 or length != out_path.stat().st_size:
            raise SystemExit("post-write validation failed: header length")
        jlen, jtype = struct.unpack("<II", f.read(8))
        if jtype != 0x4E4F534A or jlen % 4:
            raise SystemExit("post-write validation failed: JSON chunk")
        out_gltf = json.loads(f.read(jlen))
        blen, btype = struct.unpack("<II", f.read(8))
        if btype != 0x004E4942 or blen % 4 or blen < out_gltf["buffers"][0]["byteLength"]:
            raise SystemExit("post-write validation failed: BIN chunk")
        blen_declared = out_gltf["buffers"][0]["byteLength"]

    print(f"input:  {args.input}")
    print(f"output: {out_path} ({out_path.stat().st_size} bytes, "
          f"buffer 0: {orig_bin_len} -> {blen_declared} bytes)")
    print(f"{'mesh/node':38s} {'node':>6s} {'tris_in':>9s} {'tris_out':>9s} "
          f"{'tiles':>5s} {'max_over':>9s}")
    for name, ni, t_in, t_out, n_tiles, over in rows:
        print(f"{name:38s} {ni:6d} {t_in:9d} {t_out:9d} {n_tiles:5d} {over:9.1f}")
    print(f"chunked occurrences: {len(rows)} (unique meshes: {len(chunked_meshes)})")
    print(f"tile meshes: {tile_mesh_count}")
    print(f"max tile-bbox overshoot beyond tile rect: {max_overshoot:.2f} m "
          f"(whole triangles crossing tile borders are expected)")
    print(f"total tris (scene-reachable occurrences): in={total_in} out={total_out} "
          f"preserved={total_in == total_out}")
    print(f"unchunkable occurrences: {len(unchunkable)}")
    for ni, name, reason in unchunkable:
        print(f"  node {ni} {name!r}: {reason}")


if __name__ == "__main__":
    main()
