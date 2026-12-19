"""Precheck for pickup layout, atlas luma, GLB contract and materials.

Run from the repo worktree root with plain Python 3 + Pillow + NumPy:
    python models/pickup/build/precheck_layout.py
Prints PRECHECK_OK when every check passes.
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

OUT_DIR = os.path.join(REPO, "models", "pickup")
PNG = os.path.join(OUT_DIR, "pickup-paint.png")
GLB = os.path.join(OUT_DIR, "pickup.glb")
BLEND = os.path.join(OUT_DIR, "pickup.blend")
NODES = ["Pickup_Root", "Pickup_Paint", "Pickup_ink"] + L.WHEEL_NODES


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


def main():
    assert L.CLASS == "vehicle"
    assert abs(L.INK_T - 0.014) < 1e-9, L.INK_T
    assert len(L.PARTS) == 84, len(L.PARTS)
    assert len(L.DETAIL_PARTS) == 6, len(L.DETAIL_PARTS)
    assert len(L.HULL_PARTS) == 78, len(L.HULL_PARTS)
    paint_tris = sum(p[5] for p in L.PARTS)
    ink_tris = sum(p[5] for p in L.PARTS if not p[7].get("detail", False))
    assert paint_tris == 4056, paint_tris
    assert ink_tris == 3984, ink_tris
    assert 3000 <= paint_tris <= 6000 and paint_tris + ink_tris <= 12000
    for p in L.PARTS:
        vs, fs = G.build_geom(p)
        assert G.tri_count(vs, fs) == p[5], p[0]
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
            assert abs(lo - (p[3][k] - p[2][k] * 0.5)) < 1e-6, (p[0], k)
            assert abs(hi - (p[3][k] + p[2][k] * 0.5)) < 1e-6, (p[0], k)
        mn, mx = min(p[2]), max(p[2])
        if p[7].get("detail", False):
            assert mx <= 0.20 + 1e-9 and mn < 0.032, ("detail rule", p[0], p[2])
        else:
            assert mn >= 0.032 - 1e-9, ("hull min dim", p[0], p[2])
    boxes = [aabb(p) for p in L.PARTS]
    bmin = [min(b[0] for b in boxes), min(b[2] for b in boxes), min(b[4] for b in boxes)]
    bmax = [max(b[1] for b in boxes), max(b[3] for b in boxes), max(b[5] for b in boxes)]
    assert abs(bmin[0] + 1.01) < 0.002 and abs(bmax[0] - 1.01) < 0.002, bmin
    assert abs(bmin[1]) < 0.002 and abs(bmax[1] - 1.90) < 0.002, (bmin, bmax)
    assert abs(bmin[2] + 2.95) < 0.002 and abs(bmax[2] - 2.95) < 0.002, (bmin, bmax)
    # connectivity + no hidden part strictly inside another AABB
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
    print("LAYOUT parts=84 hull=78 detail=6 paint_tris=%d ink_tris=%d total_tris=%d" % (
        paint_tris, ink_tris, paint_tris + ink_tris))
    print("BOUNDS x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f connected=yes hidden=0" % (
        bmin[0], bmax[0], bmin[1], bmax[1], bmin[2], bmax[2]))

    # atlas
    im = Image.open(PNG)
    assert im.size == (1024, 1024), im.size
    rgb = im.convert("RGB")
    pil_min = rgb.convert("L").getextrema()[0]
    px = np.asarray(rgb, dtype=np.float64)
    rec = 0.2126 * px[:, :, 0] + 0.7152 * px[:, :, 1] + 0.0722 * px[:, :, 2]
    rec_min = float(rec.min())
    assert pil_min >= 44, pil_min
    assert rec_min >= 40.0, rec_min
    # every tile must have all three value bands (luma spread) and no near-black
    worst = (255.0, 255.0, "", "")
    for name, (tx, ty, s) in L.TILES.items():
        t = px[ty:ty + s, tx:tx + s]
        tl = 0.2126 * t[:, :, 0] + 0.7152 * t[:, :, 1] + 0.0722 * t[:, :, 2]
        p10, p90 = float(np.percentile(tl, 10)), float(np.percentile(tl, 90))
        if p10 < worst[0]:
            worst = (p10, p90, name, "dark")
        if p10 < 40.0:
            raise AssertionError("tile near-black %s %.2f" % (name, p10))
        if p90 - p10 < 14.0:
            raise AssertionError("tile lacks 3 clean bands %s spread %.1f" % (name, p90 - p10))
    print("ATLAS %s %dx%d bytes=%d PIL_min=%d rec709_min=%.2f worst_tile=%s p10=%.1f p90=%.1f" % (
        os.path.basename(PNG), im.size[0], im.size[1], os.path.getsize(PNG), pil_min, rec_min,
        worst[2], worst[0], worst[1]))

    # GLB
    gj, binc, raw = load_glb(GLB)
    glb_bytes = len(raw)
    sha = hashlib.sha256(raw).hexdigest()
    assert glb_bytes < 1400 * 1024, glb_bytes
    mats = {m.get("name"): m for m in gj.get("materials", [])}
    assert sorted(mats) == ["ink", "mat_pickup"], sorted(mats)
    pm, imat = mats["mat_pickup"], mats["ink"]
    pspec = pm.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
    ispec = imat.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
    prough = pm.get("pbrMetallicRoughness", {}).get("roughnessFactor", 0.0)
    irough = imat.get("pbrMetallicRoughness", {}).get("roughnessFactor", 1.0)
    assert abs(pspec - 0.2) < 0.01 and abs(prough - 0.95) < 0.01, (pspec, prough)
    assert abs(ispec) < 1e-6 and abs(irough - 1.0) < 0.01, (ispec, irough)
    assert not pm.get("doubleSided", False) and not imat.get("doubleSided", False)
    inkrgb = imat.get("pbrMetallicRoughness", {}).get("baseColorFactor", [0, 0, 0, 1])
    exp_ink = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in (0x2A / 255, 0x1C / 255, 0x14 / 255)]
    assert all(abs(inkrgb[i] - exp_ink[i]) < 0.004 for i in range(3)), (inkrgb, exp_ink)
    assert len(gj.get("meshes", [])) == 2, len(gj.get("meshes", []))
    prims = [pr for m in gj["meshes"] for pr in m.get("primitives", [])]
    assert len(prims) == 2, len(prims)
    assert len(gj.get("scenes", [])) == 1, [s.get("name") for s in gj.get("scenes", [])]
    nodes = {n.get("name"): n for n in gj.get("nodes", [])}
    assert sorted(nodes) == sorted(NODES), sorted(nodes)
    root = nodes["Pickup_Root"]
    assert sorted(gj["nodes"][i]["name"] for i in root.get("children", [])) == sorted(NODES[1:])
    for nm in L.WHEEL_NODES:
        tr = nodes[nm].get("translation", [0, 0, 0])
        want = L.ORIGINS[nm]
        # glTF is Y-up: (x, y_spec, z_spec)
        assert all(abs(tr[i] - want[i]) < 1e-4 for i in range(3)), (nm, tr, want)
    # triangles + COLOR_0 + bounds + luma of texture image
    tris = {}
    for pr in prims:
        mat = gj["materials"][pr["material"]]["name"]
        idx = read_accessor(gj, binc, pr["indices"])[:, 0]
        pos = read_accessor(gj, binc, pr["attributes"]["POSITION"])
        tris[mat] = len(idx) // 3
        if mat == "mat_pickup":
            assert "COLOR_0" in pr["attributes"], pr["attributes"]
            assert "TEXCOORD_0" in pr["attributes"]
            assert abs(pos[:, 0].min() + 1.01) < 0.003 and abs(pos[:, 0].max() - 1.01) < 0.003
            assert abs(pos[:, 1].min()) < 0.003 and abs(pos[:, 1].max() - 1.90) < 0.003
            assert abs(pos[:, 2].min() + 2.95) < 0.003 and abs(pos[:, 2].max() - 2.95) < 0.003
        else:
            assert abs(pos[:, 1].min()) < 0.003, pos[:, 1].min()
    assert tris["mat_pickup"] == paint_tris, tris
    assert tris["ink"] == ink_tris, tris
    assert len(gj.get("images", [])) == 1, gj.get("images")
    assert "blendermcp" not in json.dumps(gj.get("scenes", []))
    print("GLB bytes=%d (%.1f KB) sha256=%s materials=2 draws=%d meshes=2 nodes=7" % (
        glb_bytes, glb_bytes / 1024.0, sha, len(prims)))
    print("GLBCHECK painted tris=%d spec=%.3f rough=%.3f doubleSided=False COLOR_0=yes | ink tris=%d spec=%.3f rough=%.3f ink_rgb=(%.4f,%.4f,%.4f)" % (
        tris["mat_pickup"], pspec, prough, tris["ink"], ispec, irough, inkrgb[0], inkrgb[1], inkrgb[2]))
    print("BLEND exists=%s bytes=%d" % (os.path.exists(BLEND), os.path.getsize(BLEND) if os.path.exists(BLEND) else 0))
    print("PRECHECK_OK")


if __name__ == "__main__":
    main()
