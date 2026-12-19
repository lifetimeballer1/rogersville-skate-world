"""Precheck for bicycle layout, atlas luma/value bands, GLB contract and hooks.

Run from the repo worktree root with plain Python 3 + Pillow + NumPy:
    python models/bicycle/build/precheck_layout.py
    python models/bicycle/build/precheck_layout.py --layout-only
Prints PRECHECK_OK when every check passes (LAYOUT_OK for --layout-only).
"""
import hashlib
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402
import geometry as G  # noqa: E402

OUT_DIR = os.path.join(REPO, "models", "bicycle")
PNG = os.path.join(OUT_DIR, "bicycle-paint.png")
GLB = os.path.join(OUT_DIR, "bicycle.glb")
BLEND = os.path.join(OUT_DIR, "bicycle.blend")

EXPECT_PARTS = 145
EXPECT_HULL_PARTS = 56
EXPECT_DETAIL = 51
EXPECT_WHEEL_PARTS = 38
EXPECT_PAINT = 3664
EXPECT_INK = 1512
MATS = ["ink", "mat_bicycle"]


def aabb(p):
    pos, size = p[3], p[2]
    return (pos[0] - size[0] * 0.5, pos[0] + size[0] * 0.5,
            pos[1] - size[1] * 0.5, pos[1] + size[1] * 0.5,
            pos[2] - size[2] * 0.5, pos[2] + size[2] * 0.5)


def gap(a, b):
    d = [max(b[0] - a[1], a[0] - b[1], 0.0),
         max(b[2] - a[3], a[2] - b[3], 0.0),
         max(b[4] - a[5], a[4] - b[5], 0.0)]
    return (d[0] ** 2 + d[1] ** 2 + d[2] ** 2) ** 0.5


def load_glb(path):
    with open(path, "rb") as fh:
        data = fh.read()
    magic, ver, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and ver == 2 and total == len(data), (magic, ver, total, len(data))
    clen, ctype = struct.unpack_from("<I4s", data, 12)
    assert ctype == b"JSON", ctype
    gj = json.loads(data[20:20 + clen].decode("utf-8").rstrip("\x00 "))
    boff = 20 + clen
    blen, btype = struct.unpack_from("<I4s", data, boff)
    assert btype == b"BIN\x00", btype
    binc = data[boff + 8:boff + 8 + blen]
    return gj, binc, data


NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
DT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def read_accessor(gj, binc, idx):
    a = gj["accessors"][idx]
    bv = gj["bufferViews"][a["bufferView"]]
    dt = np.dtype(DT[a["componentType"]]).newbyteorder("<")
    n = NC[a["type"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", dt.itemsize * n)
    count = a["count"]
    if stride == dt.itemsize * n:
        arr = np.frombuffer(binc, dtype=dt, count=count * n, offset=off).reshape(count, n)
    else:
        arr = np.zeros((count, n), dtype=dt)
        for i in range(count):
            arr[i] = np.frombuffer(binc, dtype=dt, count=n, offset=off + i * stride)
    arr = arr.astype(np.float64, copy=False)
    if a.get("normalized") and a["componentType"] != 5126:
        if a["componentType"] == 5121:
            arr = arr / 255.0
        elif a["componentType"] == 5123:
            arr = arr / 65535.0
    return arr


def check_layout_and_atlas():
    assert L.CLASS == "bike"
    assert abs(L.INK_T - 0.014) < 1e-9, L.INK_T
    assert len(L.PARTS) == EXPECT_PARTS, len(L.PARTS)
    assert len(L.HULL_PARTS) == EXPECT_HULL_PARTS, len(L.HULL_PARTS)
    assert len(L.DETAIL_PARTS) == EXPECT_DETAIL, len(L.DETAIL_PARTS)
    assert len(L.WHEEL_PARTS) == EXPECT_WHEEL_PARTS, len(L.WHEEL_PARTS)
    assert not L.GLASS_PARTS
    assert sorted(L.NODES) == sorted(["Bicycle_Root", "Bicycle_Paint", "Bicycle_ink", "wheel_F", "wheel_R", "crank_L", "crank_R"])
    paint_tris = sum(p[5] for p in L.PARTS)
    ink_tris = sum(p[5] for p in L.PARTS if L.role_of(p) == "hull")
    assert paint_tris == EXPECT_PAINT, paint_tris
    assert ink_tris == EXPECT_INK, ink_tris
    assert 2500 <= paint_tris <= 4000 and paint_tris + ink_tris <= 8000
    for p in L.PARTS:
        vs, fs = G.build_geom(p)
        assert G.tri_count(vs, fs) == p[5], (p[0], G.tri_count(vs, fs), p[5])
        for f in fs:
            for k in range(1, len(f) - 1):
                a, b, c = vs[f[0]], vs[f[k]], vs[f[k + 1]]
                u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
                v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
                cr = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
                assert 0.5 * (cr[0] ** 2 + cr[1] ** 2 + cr[2] ** 2) ** 0.5 > 1e-8, ("zero area", p[0])
        for k in range(3):
            lo = min(v[k] for v in vs)
            hi = max(v[k] for v in vs)
            assert abs(lo - (p[3][k] - p[2][k] * 0.5)) < 1e-6, (p[0], k, lo)
            assert abs(hi - (p[3][k] + p[2][k] * 0.5)) < 1e-6, (p[0], k, hi)
        mn, mx = min(p[2]), max(p[2])
        role = L.role_of(p)
        if role == "detail":
            assert mx <= 0.20 + 1e-9 and mn < 0.032, ("detail rule", p[0], p[2])
        elif role == "hull":
            assert mn >= 0.032 - 1e-9, ("hull min dim", p[0], p[2])
        elif role == "wheel":
            assert p[1].startswith("wheel_"), ("wheel row outside wheel mesh", p[0], p[1])
    boxes = [aabb(p) for p in L.PARTS]
    bmin = [min(b[0] for b in boxes), min(b[2] for b in boxes), min(b[4] for b in boxes)]
    bmax = [max(b[1] for b in boxes), max(b[3] for b in boxes), max(b[5] for b in boxes)]
    assert abs(bmin[0] + 0.350) < 0.002 and abs(bmax[0] - 0.350) < 0.002, (bmin, bmax)
    assert abs(bmin[1]) < 0.002 and abs(bmax[1] - 1.165) < 0.002, (bmin, bmax)
    assert abs(bmin[2] + 0.860) < 0.002 and abs(bmax[2] - 0.860) < 0.002, (bmin, bmax)
    adj = [[] for _ in L.PARTS]
    for i in range(len(L.PARTS)):
        for j in range(i + 1, len(L.PARTS)):
            if gap(boxes[i], boxes[j]) <= 0.0205:
                adj[i].append(j)
                adj[j].append(i)
    seen = {0}
    st = [0]
    while st:
        k = st.pop()
        for nb in adj[k]:
            if nb not in seen:
                seen.add(nb)
                st.append(nb)
    assert len(seen) == len(L.PARTS), [L.PARTS[i][0] for i in range(len(L.PARTS)) if i not in seen]
    for i, a in enumerate(boxes):
        for j, b in enumerate(boxes):
            if i == j:
                continue
            if (a[0] > b[0] + 1e-3 and a[1] < b[1] - 1e-3 and a[2] > b[2] + 1e-3 and
                    a[3] < b[3] - 1e-3 and a[4] > b[4] + 1e-3 and a[5] < b[5] - 1e-3):
                raise AssertionError("hidden %s in %s" % (L.PARTS[i][0], L.PARTS[j][0]))
    print("LAYOUT parts=%d hull=%d detail=%d wheel=%d paint_tris=%d ink_tris=%d total_tris=%d" % (
        len(L.PARTS), len(L.HULL_PARTS), len(L.DETAIL_PARTS), len(L.WHEEL_PARTS),
        paint_tris, ink_tris, paint_tris + ink_tris))
    print("BOUNDS x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f connected=yes hidden=0" % (
        bmin[0], bmax[0], bmin[1], bmax[1], bmin[2], bmax[2]))

    im = Image.open(PNG)
    assert im.size == (1024, 1024), im.size
    rgb = im.convert("RGB")
    pil_min = rgb.convert("L").getextrema()[0]
    px = np.asarray(rgb, dtype=np.float64)
    rec = 0.2126 * px[:, :, 0] + 0.7152 * px[:, :, 1] + 0.0722 * px[:, :, 2]
    rec_min = float(rec.min())
    assert pil_min >= 44, pil_min
    assert rec_min >= 40.0, rec_min
    atlas_mean = float(rec.mean())
    sh_mid = float(((rec >= 80) & (rec <= 160)).mean())
    sh_dark = float((rec < 80).mean())
    sh_bright = float((rec > 160).mean())
    assert 95.0 <= atlas_mean <= 135.0, atlas_mean
    assert sh_mid >= 0.55, sh_mid
    assert sh_dark <= 0.20, sh_dark
    assert sh_bright <= 0.20, sh_bright
    tile_stats = []
    for name, (tx, ty, s) in L.TILES.items():
        t = rec[ty:ty + s, tx:tx + s]
        p10, p50, p90 = (float(np.percentile(t, q)) for q in (10, 50, 90))
        assert p10 >= 40.0, ("tile near-black", name, p10)
        assert p90 - p10 >= 14.0, ("tile lacks 3 clean bands", name, p90 - p10)
        style = L.PART_BY_NAME[name][7].get("style", "frame")
        tile_stats.append((float(t.mean()), p10, p90, name, style))
    tile_stats.sort()
    assert tile_stats[0][0] >= 80.0, ("darkest tile mean < 80", tile_stats[0])
    worst_dark = tile_stats[0]
    print("ATLAS %s %dx%d bytes=%d PIL_min=%d rec709_min=%.2f mean=%.2f share80-160=%.3f <80=%.3f >160=%.3f" % (
        os.path.basename(PNG), im.size[0], im.size[1], os.path.getsize(PNG),
        pil_min, rec_min, atlas_mean, sh_mid, sh_dark, sh_bright))
    print("TILES n=%d darkest=%s mean=%.1f p10=%.1f p90=%.1f | brightest=%s mean=%.1f" % (
        len(tile_stats), worst_dark[3], worst_dark[0], worst_dark[1], worst_dark[2],
        tile_stats[-1][3], tile_stats[-1][0]))
    return paint_tris, ink_tris


def check_glb(paint_tris, ink_tris):
    gj, binc, raw = load_glb(GLB)
    glb_bytes = len(raw)
    sha = hashlib.sha256(raw).hexdigest()
    assert glb_bytes < 1024 * 1024, glb_bytes
    mats = {m.get("name"): m for m in gj.get("materials", [])}
    assert sorted(mats) == MATS, sorted(mats)
    pm = mats["mat_bicycle"]
    spec = pm.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
    rough = pm.get("pbrMetallicRoughness", {}).get("roughnessFactor", 0.0)
    assert abs(spec - 0.2) < 0.01 and abs(rough - 0.95) < 0.01, (spec, rough)
    assert not pm.get("doubleSided", False)
    assert "baseColorTexture" in pm.get("pbrMetallicRoughness", {})
    imat = mats["ink"]
    ispec = imat.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
    irough = imat.get("pbrMetallicRoughness", {}).get("roughnessFactor", 1.0)
    assert abs(ispec) < 1e-6 and abs(irough - 1.0) < 0.01, (ispec, irough)
    assert not imat.get("doubleSided", False)
    inkrgb = imat.get("pbrMetallicRoughness", {}).get("baseColorFactor", [0, 0, 0, 1])
    exp_ink = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in (0x2A / 255, 0x1C / 255, 0x14 / 255)]
    assert all(abs(inkrgb[i] - exp_ink[i]) < 0.004 for i in range(3)), (inkrgb, exp_ink)

    assert len(gj.get("scenes", [])) == 1, [s.get("name") for s in gj.get("scenes", [])]
    nodes = {n.get("name"): n for n in gj.get("nodes", [])}
    assert sorted(nodes) == sorted(L.NODES), sorted(nodes)
    root = nodes["Bicycle_Root"]
    assert "mesh" not in root and "children" in root
    assert sorted(gj["nodes"][i]["name"] for i in root.get("children", [])) == sorted(L.NODES[1:])
    for nm in L.NODES[1:]:
        assert "mesh" in nodes[nm], ("child node is not a mesh", nm, nodes[nm])
    for nm in L.WHEEL_NODES:
        tr = nodes[nm].get("translation", [0, 0, 0])
        want = L.ORIGINS[nm]
        assert all(abs(tr[i] - want[i]) < 1e-4 for i in range(3)), (nm, tr, want)
        assert "rotation" not in nodes[nm] and "scale" not in nodes[nm], nm
    for nm in ("Bicycle_Paint", "Bicycle_ink"):
        assert "translation" not in nodes[nm] or all(abs(v) < 1e-6 for v in nodes[nm]["translation"]), nm

    meshes = gj.get("meshes", [])
    prims = [(mi, pr) for mi, m in enumerate(meshes) for pr in m.get("primitives", [])]
    assert len(meshes) == 6, len(meshes)
    assert len(prims) == 6, len(prims)
    node_mesh = {nm: nodes[nm]["mesh"] for nm in L.NODES[1:]}
    tris_by_node = {}
    world_min = np.array([1e9, 1e9, 1e9])
    world_max = np.array([-1e9, -1e9, -1e9])
    body_min = np.array([1e9, 1e9, 1e9])
    body_max = np.array([-1e9, -1e9, -1e9])
    for nm, mi in node_mesh.items():
        mesh = meshes[mi]
        assert len(mesh["primitives"]) == 1, nm
        pr = mesh["primitives"][0]
        mname = mats[gj["materials"][pr["material"]]["name"]]["name"]
        if nm == "Bicycle_ink":
            assert mname == "ink", (nm, mname)
        else:
            assert mname == "mat_bicycle", (nm, mname)
        idx = read_accessor(gj, binc, pr["indices"])[:, 0]
        pos = read_accessor(gj, binc, pr["attributes"]["POSITION"])
        tris = len(idx) // 3
        tris_by_node[nm] = tris
        tr = np.array(nodes[nm].get("translation", [0.0, 0.0, 0.0]))
        wmin, wmax = pos.min(axis=0) + tr, pos.max(axis=0) + tr
        world_min = np.minimum(world_min, wmin)
        world_max = np.maximum(world_max, wmax)
        if mname != "ink":
            body_min = np.minimum(body_min, wmin)
            body_max = np.maximum(body_max, wmax)
        if nm in ("wheel_F", "wheel_R"):
            assert abs(tr[1] - L.ORIGINS[nm][1]) < 1e-4 and abs(tr[2] - L.ORIGINS[nm][2]) < 1e-4, nm
            assert abs(float(pos[:, 0].min() + pos[:, 0].max())) < 0.01, (nm, "hub x not centred")
            assert abs(float(pos[:, 1].min() + pos[:, 1].max())) < 0.01, (nm, "hub y not centred")
            assert abs(float(pos[:, 2].min() + pos[:, 2].max())) < 0.01, (nm, "hub z not centred")
            assert abs(float(pos[:, 0].max()) - 0.049) < 0.01 and abs(float(pos[:, 0].min()) + 0.049) < 0.01, (nm, "spoke/fork width")
        assert "TEXCOORD_0" in pr["attributes"], (nm, "missing UV")
        if mname != "ink":
            assert "COLOR_0" in pr["attributes"], (nm, "missing Col")
        else:
            assert "COLOR_0" not in pr["attributes"], (nm, "ink must not carry COLOR_0")
            uvs = read_accessor(gj, binc, pr["attributes"]["TEXCOORD_0"])
            assert float(np.abs(uvs).max()) < 1e-6, ("ink UVs not zeroed", uvs.min(), uvs.max())

    assert abs(body_min[0] + 0.350) < 0.003 and abs(body_max[0] - 0.350) < 0.003, (body_min, body_max)
    assert abs(body_min[1]) < 0.003 and abs(body_max[1] - 1.165) < 0.003, (body_min, body_max)
    assert abs(body_min[2] + 0.860) < 0.003 and abs(body_max[2] - 0.860) < 0.003, (body_min, body_max)
    assert np.all(body_min - world_min <= 0.0361) and np.all(world_max - body_max <= 0.0361), (body_min, body_max, world_min, world_max)
    exp_node_tris = {"Bicycle_ink": ink_tris}
    for m in L.MESH_ORDER:
        exp_node_tris[L.MESH_NODE[m]] = sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS[m])
    assert tris_by_node == exp_node_tris, (tris_by_node, exp_node_tris)
    paint_derived = sum(v for k, v in tris_by_node.items() if k != "Bicycle_ink")
    assert paint_derived == paint_tris, (paint_derived, paint_tris)
    assert len(gj.get("images", [])) == 1, gj.get("images")
    img = gj["images"][0]
    assert "bufferView" in img, "embedded image expected"
    bv = gj["bufferViews"][img["bufferView"]]
    emb = binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
    assert emb == open(PNG, "rb").read(), "embedded atlas differs from repo PNG"
    assert "blendermcp" not in json.dumps(gj.get("scenes", []))
    print("GLB bytes=%d (%.1f KB) sha256=%s materials=%d draws=%d meshes=%d nodes=%d" % (
        glb_bytes, glb_bytes / 1024.0, sha, len(mats), len(prims), len(meshes), len(nodes)))
    print("GLBCHECK paint=%d ink=%d total=%d | nodes: paint=%d wheel_F=%d wheel_R=%d crank_L=%d crank_R=%d ink=%d | bounds body x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f ink x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (
        paint_derived, tris_by_node["Bicycle_ink"], paint_derived + tris_by_node["Bicycle_ink"],
        tris_by_node["Bicycle_Paint"], tris_by_node["wheel_F"], tris_by_node["wheel_R"],
        tris_by_node["crank_L"], tris_by_node["crank_R"], tris_by_node["Bicycle_ink"],
        body_min[0], body_max[0], body_min[1], body_max[1], body_min[2], body_max[2],
        world_min[0], world_max[0], world_min[1], world_max[1], world_min[2], world_max[2]))
    print("HOOKS wheel_F/wheel_R=mesh+mat_bicycle crank_L/crank_R=mesh+mat_bicycle no wheel empties")
    print("BLEND exists=%s bytes=%d" % (os.path.exists(BLEND), os.path.getsize(BLEND) if os.path.exists(BLEND) else 0))
    return glb_bytes, sha


def main():
    layout_only = "--layout-only" in sys.argv[1:]
    paint_tris, ink_tris = check_layout_and_atlas()
    if layout_only:
        print("LAYOUT_OK")
        return
    check_glb(paint_tris, ink_tris)
    print("PRECHECK_OK")


if __name__ == "__main__":
    main()
