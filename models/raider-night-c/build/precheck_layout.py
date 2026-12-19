"""Precheck for raider-night-c layout, atlas luma, GLB contract, materials,
clip ground contact and glTF-slerp minY.

Run from the repo worktree root with plain Python 3 + Pillow + NumPy:
    python models/raider-night-c/build/precheck_layout.py
Prints PRECHECK_OK when every check passes.
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import layout as L

OUT_DIR = os.path.join(REPO, "models", "raider-night-c")
PNG = os.path.join(OUT_DIR, "raider-night-c-paint.png")
GLB = os.path.join(OUT_DIR, "raider-night-c.glb")
CLIP_JSON = os.path.join(HERE, "clip_check.json")
CLIP_SLERP_JSON = os.path.join(HERE, "clip_check_slerp.json")
STALE_PNG = os.path.join(HERE, "raider-night-c-paint.png")

BONES = [
    "hips", "spine", "chest", "neck", "head",
    "shoulder.L", "upper_arm.L", "lower_arm.L", "hand.L",
    "shoulder.R", "upper_arm.R", "lower_arm.R", "hand.R",
    "upper_leg.L", "lower_leg.L", "foot.L",
    "upper_leg.R", "lower_leg.R", "foot.R",
]
CLIPS = [
    "Idle", "Walk", "SkatePush", "SkateCruise", "Ollie", "Brake", "Fall", "BikePedal",
    "Sit", "CarDrive", "SkateGlide", "SkateOllie", "Bail", "IdleLook", "EmoteWave",
    "Point", "Victory",
]
NODES = [
    "RaiderNightC_Root", "RaiderNightC_Armature", "RaiderNightC_Body",
    "RaiderNightC_Gear_Hood", "RaiderNightC_Gear_Pack", "RaiderNightC_Gear_Rifle",
    "RaiderNightC_ink",
]


def aabb(p):
    name, size, pos = p[0], p[2], p[3]
    return (pos[0] - size[0] * 0.5, pos[0] + size[0] * 0.5,
            pos[1] - size[1] * 0.5, pos[1] + size[1] * 0.5,
            pos[2] - size[2] * 0.5, pos[2] + size[2] * 0.5)


def luma_stats(img):
    rgb = img.convert("RGB")
    pil_min = rgb.convert("L").getextrema()[0]
    px = rgb.load()
    w, h = rgb.size
    rec_min = 255.0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            v = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if v < rec_min:
                rec_min = v
    return pil_min, rec_min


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
    return gj, binc, len(data)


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


def slerp(q0, q1, t):
    d = float(np.dot(q0, q1))
    if d < 0.0:
        q1 = -q1
        d = -d
    if d > 0.9995:
        q = q0 + t * (q1 - q0)
        return q / np.linalg.norm(q)
    th0 = np.arccos(max(-1.0, min(1.0, d)))
    th = np.sin(th0)
    s0 = np.sin((1.0 - t) * th0) / th
    s1 = np.sin(t * th0) / th
    return s0 * q0 + s1 * q1


def quat_matrix(q):
    x, y, z, w = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ], dtype=np.float64)


def trs_matrix(tr, rot, sc):
    m = np.eye(4, dtype=np.float64)
    r = quat_matrix(rot / max(1e-12, np.linalg.norm(rot)))
    m[:3, :3] = r * sc[None, :]
    m[:3, 3] = tr
    return m


def sample_channel(times, vals, path, t):
    n = len(times)
    if t <= times[0]:
        return vals[0]
    if t >= times[-1]:
        return vals[-1]
    i = int(np.searchsorted(times, t, side="right") - 1)
    i = max(0, min(i, n - 2))
    t0, t1 = times[i], times[i + 1]
    u = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
    if path == "rotation":
        return slerp(vals[i], vals[i + 1], u)
    return vals[i] * (1.0 - u) + vals[i + 1] * u


def glb_slerp_min_y(gj, binc, clip_report):
    """Sample each exported animation with glTF LINEAR (quaternion slerp) and
    return per-clip min Y for painted meshes and for the ink mesh."""
    nodes = gj["nodes"]
    ncnt = len(nodes)
    parent = [-1] * ncnt
    for i, nd in enumerate(nodes):
        for ch in nd.get("children", []):
            parent[ch] = i

    base_tr = [np.array(nodes[i].get("translation", [0, 0, 0]), dtype=np.float64) for i in range(ncnt)]
    base_rot = [np.array(nodes[i].get("rotation", [0, 0, 0, 1]), dtype=np.float64) for i in range(ncnt)]
    base_sc = [np.array(nodes[i].get("scale", [1, 1, 1]), dtype=np.float64) for i in range(ncnt)]
    base_mat = [None] * ncnt
    for i, nd in enumerate(nodes):
        if "matrix" in nd:
            base_mat[i] = np.array(nd["matrix"], dtype=np.float64).reshape(4, 4).T
        else:
            base_mat[i] = trs_matrix(base_tr[i], base_rot[i], base_sc[i])

    skin = gj["skins"][0]
    joints = skin["joints"]
    ibm = read_accessor(gj, binc, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)

    meshes = []
    for nd in nodes:
        if "mesh" not in nd or "skin" not in nd:
            continue
        is_ink = "ink" in nd.get("name", "").lower()
        mesh = gj["meshes"][nd["mesh"]]
        for prim in mesh.get("primitives", []):
            at = prim["attributes"]
            pos = read_accessor(gj, binc, at["POSITION"])
            jids = read_accessor(gj, binc, at["JOINTS_0"]).astype(np.int64)
            wts = read_accessor(gj, binc, at["WEIGHTS_0"]).astype(np.float64)
            s = wts.sum(axis=1, keepdims=True)
            wts = np.where(s > 0, wts / np.maximum(s, 1e-12), 0.0)
            pos_h = np.concatenate([pos, np.ones((len(pos), 1), dtype=np.float64)], axis=1)
            meshes.append((nd.get("name", ""), is_ink, pos_h, jids, wts))

    results = {}
    for anim in gj.get("animations", []):
        aname = anim.get("name", "")
        if aname not in clip_report:
            continue
        chans = []
        for ch in anim.get("channels", []):
            tgt = ch.get("target", {})
            node = tgt.get("node")
            path = tgt.get("path")
            if node is None or path not in ("translation", "rotation", "scale"):
                continue
            sp = anim["samplers"][ch["sampler"]]
            times = read_accessor(gj, binc, sp["input"]).reshape(-1)
            vals = read_accessor(gj, binc, sp["output"]).reshape(len(times), -1)
            if path == "rotation":
                vals = vals.reshape(len(times), 4)
            elif path in ("translation", "scale"):
                vals = vals.reshape(len(times), 3)
            chans.append((node, path, times, vals))
        frames = clip_report[aname]["frames"]
        start, end = int(frames[0]), int(frames[1])
        min_paint = 1e9
        min_ink = 1e9
        step = 0.125 if aname == "Walk" else 0.5
        f = float(start)
        while f <= end + 1e-9:
            t = f / float(L.FPS)
            local = list(base_mat)
            trs = {}
            for node, path, times, vals in chans:
                v = sample_channel(times, vals, path, t)
                if node not in trs:
                    trs[node] = [base_tr[node].copy(), base_rot[node].copy(), base_sc[node].copy()]
                if path == "translation":
                    trs[node][0] = v
                elif path == "rotation":
                    trs[node][1] = v
                else:
                    trs[node][2] = v
            for node, (tr, rot, sc) in trs.items():
                local[node] = trs_matrix(tr, rot, sc)
            glob = [None] * ncnt

            def get_global(i):
                if glob[i] is not None:
                    return glob[i]
                if parent[i] < 0:
                    glob[i] = local[i]
                else:
                    glob[i] = get_global(parent[i]) @ local[i]
                return glob[i]

            jm = np.zeros((len(joints), 4, 4), dtype=np.float64)
            for ji, jn in enumerate(joints):
                jm[ji] = get_global(jn) @ ibm[ji]
            for name, is_ink, pos_h, jids, wts in meshes:
                m = np.zeros((len(pos_h), 4, 4), dtype=np.float64)
                for k in range(4):
                    m += wts[:, k, None, None] * jm[jids[:, k]]
                p = np.einsum("nij,nj->ni", m, pos_h)
                my = float(p[:, 1].min())
                if is_ink:
                    min_ink = min(min_ink, my)
                else:
                    min_paint = min(min_paint, my)
            f += step
        results[aname] = {
            "frames": [start, end], "step": step, "interpolation": "glTF LINEAR quaternion slerp",
            "min_z": round(min(min_paint, min_ink), 6),
            "paint_min_z": round(min_paint, 6),
            "ink_min_z": round(min_ink, 6),
        }
    return results


def main():
    assert len(L.PARTS) == 33, len(L.PARTS)
    assert len(L.HULL_PARTS) == 32, len(L.HULL_PARTS)
    assert len(L.DETAIL_PARTS) == 1, len(L.DETAIL_PARTS)
    assert L.DETAIL_PARTS == ["R_Scope_Lens"], L.DETAIL_PARTS
    tris = sum(L.TRIS[p[0]] for p in L.PARTS)
    assert tris == 3536, tris
    boxes = {p[0]: aabb(p) for p in L.PARTS}
    xmin = min(b[0] for b in boxes.values()); xmax = max(b[1] for b in boxes.values())
    ymin = min(b[2] for b in boxes.values()); ymax = max(b[3] for b in boxes.values())
    zmin = min(b[4] for b in boxes.values()); zmax = max(b[5] for b in boxes.values())
    assert abs(xmin + 0.37) < 1e-6 and abs(xmax - 0.37) < 1e-6, (xmin, xmax)
    assert abs(ymin - 0.0) < 1e-6 and abs(ymax - 1.86) < 1e-6, (ymin, ymax)
    assert abs(zmin + 0.19) < 1e-6 and abs(zmax - 0.42) < 1e-6, (zmin, zmax)
    assert not os.path.exists(STALE_PNG), "stale build PNG still present: %s" % STALE_PNG

    assert len(L.TILES) == 33, len(L.TILES)
    assert set(L.TILES) == set(p[0] for p in L.PARTS)
    assert L.ATLAS_USED_H == 736, L.ATLAS_USED_H
    for name, (tx, ty, s) in L.TILES.items():
        assert s == L.PART_BY_NAME[name][6], (name, s, L.PART_BY_NAME[name][6])
        assert 0 <= tx and tx + s <= L.ATLAS and 0 <= ty and ty + s <= L.ATLAS, (name, tx, ty, s)

    assert os.path.exists(PNG), PNG
    im = Image.open(PNG).convert("RGB")
    assert im.size == (L.ATLAS, L.ATLAS), im.size
    pil_min, rec_min = luma_stats(im)
    assert pil_min >= 49.0, ("PIL luma min", pil_min)
    assert rec_min >= 48.56, ("Rec.709 luma min", rec_min)
    worst = (255.0, 255.0, "")
    dark_min = 255.0
    for p in L.PARTS:
        name = p[0]
        tx, ty, s = L.TILES[name]
        tp, tr = luma_stats(im.crop((tx, ty, tx + s, ty + s)))
        assert tp >= 49.0, ("tile PIL luma min", name, tp)
        assert tr >= 48.56, ("tile Rec.709 luma min", name, tr)
        assert tp >= 48.0, ("dark tile PIL luma min", name, tp)
        dark_min = min(dark_min, tp)
        if tp < worst[0]:
            worst = (tp, tr, name)

    assert os.path.exists(GLB), GLB
    gj, binc, glb_bytes = load_glb(GLB)
    assert glb_bytes < 1400 * 1024, glb_bytes
    node_names = [n.get("name", "") for n in gj.get("nodes", [])]
    for nm in NODES:
        assert nm in node_names, ("missing GLB node", nm)
    skins = gj.get("skins", [])
    assert len(skins) == 1, len(skins)
    joints = [node_names[j] for j in skins[0].get("joints", [])]
    assert len(joints) == 19, len(joints)
    assert set(joints) == set(BONES), ("bones", sorted(set(BONES) ^ set(joints)))
    anims = [a.get("name") for a in gj.get("animations", [])]
    assert len(anims) == 17, anims
    assert set(anims) == set(CLIPS), ("clips", sorted(set(CLIPS) ^ set(anims)))
    mats = {m.get("name"): m for m in gj.get("materials", [])}
    assert set(mats) == {"mat_raider-night-c", "ink"}, sorted(mats)
    pm = mats["mat_raider-night-c"]
    imat = mats["ink"]
    pspec = pm.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
    ispec = imat.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)
    prough = pm.get("pbrMetallicRoughness", {}).get("roughnessFactor", 0.0)
    pmetal = pm.get("pbrMetallicRoughness", {}).get("metallicFactor", 0.0)
    irough = imat.get("pbrMetallicRoughness", {}).get("roughnessFactor", 1.0)
    assert abs(pspec - 0.2) < 0.01, ("painted specularFactor", pspec)
    assert abs(prough - 0.95) < 0.01, ("painted roughness", prough)
    assert abs(pmetal) < 1e-6, ("painted metallic", pmetal)
    assert abs(ispec) < 1e-6, ("ink specularFactor", ispec)
    assert abs(irough - 1.0) < 0.01, ("ink roughness", irough)
    exts = set(gj.get("extensionsUsed", []) + gj.get("extensionsRequired", []))
    assert "KHR_draco_mesh_compression" not in exts and "EXT_meshopt_compression" not in exts, exts
    assert len(gj.get("images", [])) == 1, len(gj.get("images", []))
    assert gj["images"][0].get("mimeType") == "image/png", gj["images"][0]
    assert gj["textures"][0].get("source") == 0
    prims = [p for m in gj.get("meshes", []) for p in m.get("primitives", [])]
    painted_prims = [p for p in prims if p.get("material") != list(mats).index("ink")]
    ink_prims = [p for p in prims if p.get("material") == list(mats).index("ink")]
    assert painted_prims and ink_prims, ("primitives", len(painted_prims), len(ink_prims))
    for p in painted_prims:
        assert "COLOR_0" in p["attributes"], "painted primitive missing COLOR_0"
    for p in ink_prims:
        assert "COLOR_0" not in p["attributes"], "ink primitive must not carry COLOR_0"
    assert len(gj.get("meshes", [])) == 5, len(gj.get("meshes", []))

    assert os.path.exists(CLIP_JSON), CLIP_JSON
    cj = json.load(open(CLIP_JSON, encoding="utf-8"))
    clips = cj["clips"]
    assert set(clips) == set(CLIPS), sorted(set(CLIPS) ^ set(clips))
    assert cj["parts"] == 33 and cj["paint_tris"] == 3536, cj
    for nm in CLIPS:
        c = clips[nm]
        assert c["min_z"] >= -0.001, ("clip below ground", nm, c["min_z"])
        assert c["paint_min_z"] >= -0.001 and c["ink_min_z"] >= -0.001, ("mesh below ground", nm, c)
    walk = clips["Walk"]
    assert all(abs(v) <= 0.002 for v in walk["walk_half_cycle_min_z"]), walk
    assert -0.001 <= walk["min_z"] <= 0.001, walk
    assert walk["ink_min_z"] >= 0.0001 and walk["ink_min_z"] <= 0.001, walk
    assert walk["paint_min_z"] > 0.0005, walk
    point = clips["Point"]
    assert point["min_z"] >= 0.0005 and point["paint_min_z"] >= 0.0005 and point["ink_min_z"] >= 0.0005, point

    slerp_res = glb_slerp_min_y(gj, binc, clips)
    assert set(slerp_res) == set(CLIPS), sorted(set(CLIPS) ^ set(slerp_res))
    for nm in CLIPS:
        sr = slerp_res[nm]
        assert sr["min_z"] >= -1e-5, ("glTF slerp clip below ground", nm, sr)
        assert sr["paint_min_z"] >= -1e-5 and sr["ink_min_z"] >= -1e-5, ("glTF slerp mesh below ground", nm, sr)
    sw = slerp_res["Walk"]
    assert -0.001 <= sw["ink_min_z"] <= 0.0015, sw
    assert sw["paint_min_z"] > 0.0005, sw
    sp = slerp_res["Point"]
    assert sp["min_z"] >= 0.0005 and sp["paint_min_z"] >= 0.0005 and sp["ink_min_z"] >= 0.0005, sp
    with open(CLIP_SLERP_JSON, "w", encoding="utf-8") as fh:
        json.dump({"fps": L.FPS, "clips": slerp_res}, fh, indent=1, sort_keys=True)

    print("PARTS 33 tris %d bounds x %.3f..%.3f y %.2f..%.2f z %.2f..%.2f glb %d B" % (
        tris, xmin, xmax, ymin, ymax, zmin, zmax, glb_bytes))
    print("TILES 33 used_h %d GLB nodes %d bones %d clips %d mats %d" % (
        L.ATLAS_USED_H, len(node_names), len(joints), len(anims), len(mats)))
    print("MATS mat_raider-night-c specularFactor %.3f roughness %.3f | ink specular %.3f roughness %.3f" % (
        pspec, prough, ispec, irough))
    print("LUMA saved PNG PIL min %d Rec.709 min %.2f worst tile %s %.2f/%.2f dark PIL min %d" % (
        pil_min, rec_min, worst[2], worst[0], worst[1], dark_min))
    print("CLIPS Walk half %s minZ %.5f paint %.5f ink %.5f | Point minZ %.5f paint %.5f ink %.5f | all 17 minZ >= 0" % (
        walk["walk_half_cycle_min_z"], walk["min_z"], walk["paint_min_z"], walk["ink_min_z"],
        point["min_z"], point["paint_min_z"], point["ink_min_z"]))
    print("SLERP Walk minZ %.6f ink %.6f paint %.6f | Point minZ %.6f ink %.6f paint %.6f | all 17 >= 0" % (
        sw["min_z"], sw["ink_min_z"], sw["paint_min_z"], sp["min_z"], sp["ink_min_z"], sp["paint_min_z"]))
    print("PRECHECK_OK")


if __name__ == "__main__":
    main()
