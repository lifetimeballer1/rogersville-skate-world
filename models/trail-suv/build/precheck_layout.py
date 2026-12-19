"""Precheck for trail-suv layout, atlas luma/value band, GLB contract and hooks.

Run from the repo worktree root with plain Python 3 + Pillow + NumPy:
    python models/trail-suv/build/precheck_layout.py
    python models/trail-suv/build/precheck_layout.py --layout-only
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

OUT_DIR = os.path.join(REPO, "models", "trail-suv")
PNG = os.path.join(OUT_DIR, "trail-suv-paint.png")
GLB = os.path.join(OUT_DIR, "trail-suv.glb")
BLEND = os.path.join(OUT_DIR, "trail-suv.blend")

EXPECT_PARTS = 120
EXPECT_HULL_PARTS = 100
EXPECT_DETAIL = 4
EXPECT_WHEEL_PARTS = 8
EXPECT_GLASS = 8
EXPECT_PAINT = 3884
EXPECT_INK = 2136
EXPECT_GLASS_TRIS = 180
OLIVE_STYLES = ("body", "tailgate", "fascia", "hood", "wing", "panel")
GLASS_NAMES = ("Windshield", "Glass_Front_L", "Glass_Front_R", "Glass_Mid_L",
               "Glass_Mid_R", "Glass_Corner_L", "Glass_Corner_R", "Glass_Rear")
MATS = ["ink", "mat_trail-suv", "mat_trail-suv_glass", "mat_trail-suv_taillight"]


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
    assert L.CLASS == "vehicle"
    assert abs(L.INK_T - 0.014) < 1e-9, L.INK_T
    assert len(L.PARTS) == EXPECT_PARTS, len(L.PARTS)
    assert len(L.HULL_PARTS) == EXPECT_HULL_PARTS, len(L.HULL_PARTS)
    assert len(L.DETAIL_PARTS) == EXPECT_DETAIL, len(L.DETAIL_PARTS)
    assert len(L.WHEEL_PARTS) == EXPECT_WHEEL_PARTS, len(L.WHEEL_PARTS)
    glass_parts = [p for p in L.PARTS if L.role_of(p) == "glass"]
    assert len(glass_parts) == EXPECT_GLASS, len(glass_parts)
    assert sum(p[5] for p in glass_parts) == EXPECT_GLASS_TRIS, sum(p[5] for p in glass_parts)
    for p in glass_parts:
        assert p[1] == "Glass" and p[0] not in L.HULL_PARTS, p[0]
    assert not any(n in L.HULL_PARTS for n in GLASS_NAMES)
    paint_tris = sum(p[5] for p in L.PARTS)
    ink_tris = sum(p[5] for p in L.PARTS if L.role_of(p) == "hull")
    assert paint_tris == EXPECT_PAINT, paint_tris
    assert ink_tris == EXPECT_INK, ink_tris
    assert 3000 <= paint_tris <= 6000 and paint_tris + ink_tris <= 12000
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
        elif role == "glass":
            assert p[1] == "Glass" and p[0] not in L.HULL_PARTS, ("glass rule", p[0], p[1])
    boxes = [aabb(p) for p in L.PARTS]
    bmin = [min(b[0] for b in boxes), min(b[2] for b in boxes), min(b[4] for b in boxes)]
    bmax = [max(b[1] for b in boxes), max(b[3] for b in boxes), max(b[5] for b in boxes)]
    assert abs(bmin[0] + 1.025) < 0.002 and abs(bmax[0] - 1.025) < 0.002, bmin
    assert abs(bmin[1]) < 0.002 and abs(bmax[1] - 2.32) < 0.002, (bmin, bmax)
    assert abs(bmin[2] + 2.60) < 0.002 and abs(bmax[2] - 2.60) < 0.002, (bmin, bmax)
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
    print("LAYOUT parts=%d hull=%d detail=%d glass=%d wheel=%d paint_tris=%d ink_tris=%d total_tris=%d" % (
        len(L.PARTS), len(L.HULL_PARTS), len(L.DETAIL_PARTS), len(glass_parts), len(L.WHEEL_PARTS),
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
    assert 105.0 <= atlas_mean <= 115.0, atlas_mean
    assert sh_mid >= 0.60, sh_mid
    assert sh_dark <= 0.20, sh_dark
    assert sh_bright <= 0.12, sh_bright
    tile_stats = []
    for name, (tx, ty, s) in L.TILES.items():
        t = rec[ty:ty + s, tx:tx + s]
        p10, p50, p90 = (float(np.percentile(t, q)) for q in (10, 50, 90))
        assert p10 >= 40.0, ("tile near-black", name, p10)
        assert p90 - p10 >= 14.0, ("tile lacks 3 clean bands", name, p90 - p10)
        style = L.PART_BY_NAME[name][7].get("style", "body")
        tile_stats.append((float(t.mean()), p10, p90, name, style))
    tile_stats.sort()
    assert tile_stats[0][0] >= 85.0, ("darkest tile mean < 85", tile_stats[0])
    olive = [st for st in tile_stats if st[4] in OLIVE_STYLES]
    cmin = min(st[0] for st in olive)
    cmax = max(st[0] for st in olive)
    assert 110.0 <= cmin and cmax <= 122.0, ("olive tile means outside 110-122", cmin, cmax)
    worst_dark = tile_stats[0]
    print("ATLAS %s %dx%d bytes=%d PIL_min=%d rec709_min=%.2f mean=%.2f share80-160=%.3f <80=%.3f >160=%.3f" % (
        os.path.basename(PNG), im.size[0], im.size[1], os.path.getsize(PNG),
        pil_min, rec_min, atlas_mean, sh_mid, sh_dark, sh_bright))
    print("TILES n=%d darkest=%s mean=%.1f p10=%.1f p90=%.1f | olive_mean=%.1f..%.1f | brightest=%s mean=%.1f" % (
        len(tile_stats), worst_dark[3], worst_dark[0], worst_dark[1], worst_dark[2],
        cmin, cmax, tile_stats[-1][3], tile_stats[-1][0]))
    return paint_tris, ink_tris, pil_min, rec_min, worst_dark, cmax


def check_glb(paint_tris, ink_tris):
    gj, binc, raw = load_glb(GLB)
    glb_bytes = len(raw)
    sha = hashlib.sha256(raw).hexdigest()
    assert glb_bytes < 1536 * 1024, glb_bytes
    mats = {m.get("name"): m for m in gj.get("materials", [])}
    assert sorted(mats) == MATS, sorted(mats)
    for nm in ("mat_trail-suv", "mat_trail-suv_glass", "mat_trail-suv_taillight"):
        m = mats[nm]
        spec = m.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
        rough = m.get("pbrMetallicRoughness", {}).get("roughnessFactor", 0.0)
        assert abs(spec - 0.2) < 0.01 and abs(rough - 0.95) < 0.01, (nm, spec, rough)
        assert not m.get("doubleSided", False), nm
        assert "baseColorTexture" in m.get("pbrMetallicRoughness", {}), nm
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
    root = nodes["TrailSuv_Root"]
    assert "mesh" not in root and "children" in root
    assert sorted(gj["nodes"][i]["name"] for i in root.get("children", [])) == sorted(L.NODES[1:])
    for nm in L.NODES[1:]:
        assert "mesh" in nodes[nm], ("child node is not a mesh", nm, nodes[nm])
    for nm in L.WHEEL_NODES:
        tr = nodes[nm].get("translation", [0, 0, 0])
        want = L.ORIGINS[nm]
        assert all(abs(tr[i] - want[i]) < 1e-4 for i in range(3)), (nm, tr, want)
        assert "rotation" not in nodes[nm] and "scale" not in nodes[nm], nm
    for nm in ("TrailSuv_Paint", "TrailSuv_ink", "TrailSuv_Glass", "TrailSuv_TailLight"):
        assert "translation" not in nodes[nm] or all(abs(v) < 1e-6 for v in nodes[nm]["translation"]), nm

    meshes = gj.get("meshes", [])
    prims = [(mi, pr) for mi, m in enumerate(meshes) for pr in m.get("primitives", [])]
    assert len(meshes) == 8, len(meshes)
    assert len(prims) == 8, len(prims)
    node_mesh = {nm: nodes[nm]["mesh"] for nm in L.NODES[1:]}
    tris_by_node = {}
    world_min = np.array([1e9, 1e9, 1e9])
    world_max = np.array([-1e9, -1e9, -1e9])
    body_min = np.array([1e9, 1e9, 1e9])
    body_max = np.array([-1e9, -1e9, -1e9])
    wheel_world = {}
    for nm, mi in node_mesh.items():
        mesh = meshes[mi]
        assert len(mesh["primitives"]) == 1, nm
        pr = mesh["primitives"][0]
        mat = mats[gj["materials"][pr["material"]]["name"]]
        mname = mat["name"]
        if nm.startswith("wheel_"):
            assert mname == "mat_trail-suv", (nm, mname)
        elif nm == "TrailSuv_Glass":
            assert mname == "mat_trail-suv_glass" and "glass" in mname.lower(), (nm, mname)
        elif nm == "TrailSuv_TailLight":
            assert mname == "mat_trail-suv_taillight" and "taillight" in mname.lower(), (nm, mname)
        elif nm == "TrailSuv_Paint":
            assert mname == "mat_trail-suv", (nm, mname)
        else:
            assert mname == "ink", (nm, mname)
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
        if nm.startswith("wheel_"):
            wheel_world[nm] = (wmin, wmax)
            assert abs(tr[1] - L.ORIGINS[nm][1]) < 1e-4 and abs(tr[2] - L.ORIGINS[nm][2]) < 1e-4, nm
            assert abs(float(pos[:, 1].min() + pos[:, 1].max())) < 0.01, (nm, "hub y not centred")
            assert abs(float(pos[:, 2].min() + pos[:, 2].max())) < 0.01, (nm, "hub z not centred")
        assert "TEXCOORD_0" in pr["attributes"], (nm, "missing UV")
        if mname != "ink":
            assert "COLOR_0" in pr["attributes"], (nm, "missing Col")
        else:
            assert "COLOR_0" not in pr["attributes"], (nm, "ink must not carry COLOR_0")
            uvs = read_accessor(gj, binc, pr["attributes"]["TEXCOORD_0"])
            assert float(np.abs(uvs).max()) < 1e-6, ("ink UVs not zeroed", uvs.min(), uvs.max())

    # Spec box belongs to the painted body + wheels (ink is a <= 0.036 m outline).
    assert abs(body_min[0] + 1.025) < 0.003 and abs(body_max[0] - 1.025) < 0.003, (body_min, body_max)
    assert abs(body_min[1]) < 0.003 and abs(body_max[1] - 2.32) < 0.003, (body_min, body_max)
    assert abs(body_min[2] + 2.60) < 0.003 and abs(body_max[2] - 2.60) < 0.003, (body_min, body_max)
    assert np.all(body_min - world_min <= 0.0361) and np.all(world_max - body_max <= 0.0361), (body_min, body_max, world_min, world_max)
    exp_node_tris = {
        "TrailSuv_Paint": sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS["Paint"]),
        "TrailSuv_Glass": sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS["Glass"]),
        "TrailSuv_TailLight": sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS["TailLight"]),
        "TrailSuv_ink": ink_tris,
    }
    for wm in L.WHEEL_NODES:
        exp_node_tris[wm] = sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS[wm])
    assert tris_by_node == exp_node_tris, (tris_by_node, exp_node_tris)
    glass_row_tris = sum(p[5] for p in L.PARTS if L.role_of(p) == "glass")
    assert tris_by_node["TrailSuv_Glass"] == glass_row_tris == EXPECT_GLASS_TRIS, (
        tris_by_node["TrailSuv_Glass"], glass_row_tris, EXPECT_GLASS_TRIS)
    assert not sum(p[5] for p in L.PARTS if p[0] in GLASS_NAMES and L.role_of(p) == "hull")
    print("GLASS rows=%d tris=%d glb_node=TrailSuv_Glass tris=%d material=mat_trail-suv_glass hull=no" % (
        EXPECT_GLASS, glass_row_tris, tris_by_node["TrailSuv_Glass"]))
    paint_derived = sum(v for k, v in tris_by_node.items() if k != "TrailSuv_ink")
    assert paint_derived == paint_tris, (paint_derived, paint_tris)
    for wm in L.WHEEL_NODES:
        wmin, wmax = wheel_world[wm]
        parts = L.MESH_GROUPS[wm]
        emin = [min(aabb(L.PART_BY_NAME[n])[k] for n in parts) for k in (0, 2, 4)]
        emax = [max(aabb(L.PART_BY_NAME[n])[k + 1] for n in parts) for k in (0, 2, 4)]
        assert np.allclose(wmin, emin, atol=0.003) and np.allclose(wmax, emax, atol=0.003), (wm, wmin, wmax, emin, emax)
    assert len(gj.get("images", [])) == 1, gj.get("images")
    img = gj["images"][0]
    assert "bufferView" in img, "embedded image expected"
    bv = gj["bufferViews"][img["bufferView"]]
    emb = binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
    assert emb == open(PNG, "rb").read(), "embedded atlas differs from repo PNG"
    assert "blendermcp" not in json.dumps(gj.get("scenes", []))
    print("GLB bytes=%d (%.1f KB) sha256=%s materials=%d draws=%d meshes=%d nodes=%d" % (
        glb_bytes, glb_bytes / 1024.0, sha, len(mats), len(prims), len(meshes), len(nodes)))
    print("GLBCHECK paint=%d ink=%d total=%d | nodes: paint=%d glass=%d tail=%d wheels=%d each | bounds body x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f ink x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (
        paint_derived, tris_by_node["TrailSuv_ink"], paint_derived + tris_by_node["TrailSuv_ink"],
        tris_by_node["TrailSuv_Paint"], tris_by_node["TrailSuv_Glass"], tris_by_node["TrailSuv_TailLight"],
        tris_by_node["wheel_FL"], body_min[0], body_max[0], body_min[1], body_max[1], body_min[2], body_max[2],
        world_min[0], world_max[0], world_min[1], world_max[1], world_min[2], world_max[2]))
    print("HOOKS wheel_FL/FR/RL/RR=mesh+mat_trail-suv glass=mat_trail-suv_glass tail=mat_trail-suv_taillight")
    print("BLEND exists=%s bytes=%d" % (os.path.exists(BLEND), os.path.getsize(BLEND) if os.path.exists(BLEND) else 0))
    return glb_bytes, sha


def main():
    layout_only = "--layout-only" in sys.argv[1:]
    paint_tris, ink_tris, pil_min, rec_min, worst_dark, cmax = check_layout_and_atlas()
    if layout_only:
        print("LAYOUT_OK")
        return
    check_glb(paint_tris, ink_tris)
    print("PRECHECK_OK")


if __name__ == "__main__":
    main()
