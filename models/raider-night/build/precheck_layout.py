"""Precheck for raider-night layout, atlas luma, GLB contract and clip ground contact.

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/raider-night/build/precheck_layout.py
Prints PRECHECK_OK when every check passes.
"""
import json
import os
import struct
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import layout as L

OUT_DIR = os.path.join(REPO, "models", "raider-night")
PNG = os.path.join(OUT_DIR, "raider-night-paint.png")
GLB = os.path.join(OUT_DIR, "raider-night.glb")
CLIP_JSON = os.path.join(HERE, "clip_check.json")
STALE_PNG = os.path.join(HERE, "raider-night-paint.png")

DARK_PARTS = {
    "Head", "Neck", "Torso", "Trousers_Waist", "Thigh_L", "Thigh_R", "Shin_L", "Shin_R",
    "Boot_L", "Boot_R", "Coat_Body", "Coat_Skirt_L", "Coat_Skirt_R",
    "Coat_Sleeve_Upper_L", "Coat_Sleeve_Upper_R", "Coat_Sleeve_Fore_L", "Coat_Sleeve_Fore_R",
    "Coat_Shoulder_L", "Coat_Shoulder_R", "Coat_Lapel_L", "Coat_Lapel_R",
    "Hood_Crown", "Hood_Brim", "Hood_Collar",
}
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
    "RaiderNight_Root", "RaiderNight_Armature", "RaiderNight_Body",
    "RaiderNight_Gear_Coat", "RaiderNight_Gear_Head", "RaiderNight_Gear_Bat",
    "RaiderNight_ink",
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


def glb_json(path):
    with open(path, "rb") as fh:
        data = fh.read()
    magic, ver, total = struct.unpack("<4sII", data[:12])
    assert magic == b"glTF" and ver == 2 and total == len(data), (magic, ver, total, len(data))
    clen, ctype = struct.unpack("<I4s", data[12:20])
    assert ctype == b"JSON", ctype
    return json.loads(data[20:20 + clen].decode("utf-8").rstrip("\x00 "))


def main():
    assert len(L.PARTS) == 46, len(L.PARTS)
    assert len(L.HULL_PARTS) == 46, len(L.HULL_PARTS)
    assert len(L.DETAIL_PARTS) == 0, len(L.DETAIL_PARTS)
    tris = sum(L.TRIS[p[0]] for p in L.PARTS)
    assert tris == 4232, tris
    boxes = {p[0]: aabb(p) for p in L.PARTS}
    xmin = min(b[0] for b in boxes.values()); xmax = max(b[1] for b in boxes.values())
    ymin = min(b[2] for b in boxes.values()); ymax = max(b[3] for b in boxes.values())
    zmin = min(b[4] for b in boxes.values()); zmax = max(b[5] for b in boxes.values())
    assert abs(xmin + 0.395) < 1e-6 and abs(xmax - 0.395) < 1e-6, (xmin, xmax)
    assert abs(ymin - 0.0) < 1e-6 and abs(ymax - 1.86) < 1e-6, (ymin, ymax)
    assert abs(zmin + 0.18) < 1e-6 and abs(zmax - 0.32) < 1e-6, (zmin, zmax)
    assert not os.path.exists(STALE_PNG), "stale build PNG still present: %s" % STALE_PNG

    # tiles: 46 unique squares in the 1024 atlas
    assert len(L.TILES) == 46, len(L.TILES)
    assert set(L.TILES) == set(p[0] for p in L.PARTS)
    assert L.ATLAS_USED_H == 912, L.ATLAS_USED_H
    for name, (tx, ty, s) in L.TILES.items():
        assert s == L.PART_BY_NAME[name][6], (name, s, L.PART_BY_NAME[name][6])
        assert 0 <= tx and tx + s <= L.ATLAS and 0 <= ty and ty + s <= L.ATLAS, (name, tx, ty, s)

    # saved-PNG luma: global and per tile; dark parts >= 48 PIL
    assert os.path.exists(PNG), PNG
    im = Image.open(PNG).convert("RGB")
    assert im.size == (L.ATLAS, L.ATLAS), im.size
    pil_min, rec_min = luma_stats(im)
    assert pil_min >= 44.5, ("PIL luma min", pil_min)
    assert rec_min >= 44.0, ("Rec.709 luma min", rec_min)
    worst = (255.0, 255.0, "")
    dark_min = 255.0
    for p in L.PARTS:
        name = p[0]
        tx, ty, s = L.TILES[name]
        tp, tr = luma_stats(im.crop((tx, ty, tx + s, ty + s)))
        assert tp >= 44.5, ("tile PIL luma min", name, tp)
        assert tr >= 44.0, ("tile Rec.709 luma min", name, tr)
        if name in DARK_PARTS:
            assert tp >= 48.0, ("dark tile PIL luma min", name, tp)
            dark_min = min(dark_min, tp)
        if tp < worst[0]:
            worst = (tp, tr, name)

    # GLB contract: nodes, 19 bones, 17 clips, 2 materials, 1024 atlas, plain glTF
    assert os.path.exists(GLB), GLB
    gj = glb_json(GLB)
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
    mats = [m.get("name") for m in gj.get("materials", [])]
    assert set(mats) == {"mat_raider-night", "ink"}, mats
    exts = set(gj.get("extensionsUsed", []) + gj.get("extensionsRequired", []))
    assert "KHR_draco_mesh_compression" not in exts and "EXT_meshopt_compression" not in exts, exts
    assert len(gj.get("images", [])) == 1, len(gj.get("images", []))
    assert gj["images"][0].get("mimeType") == "image/png", gj["images"][0]
    assert (gj.get("textures") or [{}])[0].get("source") == 0, gj.get("textures")
    glb_bytes = os.path.getsize(GLB)
    assert glb_bytes < 1400 * 1024, glb_bytes

    # clip ground contact from the live build audit
    assert os.path.exists(CLIP_JSON), CLIP_JSON
    cj = json.load(open(CLIP_JSON, encoding="utf-8"))
    clips = cj["clips"]
    assert set(clips) == set(CLIPS), sorted(set(CLIPS) ^ set(clips))
    assert cj["parts"] == 46 and cj["paint_tris"] == 4232, cj
    for nm in CLIPS:
        c = clips[nm]
        assert c["min_z"] >= -0.001, ("clip below ground", nm, c["min_z"])
        assert c["paint_min_z"] >= -0.001 and c["ink_min_z"] >= -0.001, ("mesh below ground", nm, c)
    walk = clips["Walk"]
    assert all(abs(v) <= 0.002 for v in walk["walk_half_cycle_min_z"]), walk
    assert -0.001 <= walk["min_z"] <= 0.001, walk
    point = clips["Point"]
    assert point["min_z"] >= -0.001 and point["paint_min_z"] >= -0.001 and point["ink_min_z"] >= -0.001, point

    print("PARTS 46 tris %d bounds x %.3f..%.3f y %.2f..%.2f z %.2f..%.2f glb %d B" % (
        tris, xmin, xmax, ymin, ymax, zmin, zmax, glb_bytes))
    print("TILES 46 used_h %d GLB nodes %d bones %d clips %d mats %d" % (
        L.ATLAS_USED_H, len(node_names), len(joints), len(anims), len(mats)))
    print("LUMA saved PNG PIL min %d Rec.709 min %.2f worst tile %s %.2f/%.2f dark PIL min %d" % (
        pil_min, rec_min, worst[2], worst[0], worst[1], dark_min))
    print("CLIPS Walk half %s minZ %.5f | Point minZ %.5f paint %.5f ink %.5f | all 17 minZ >= 0" % (
        walk["walk_half_cycle_min_z"], walk["min_z"], point["min_z"],
        point["paint_min_z"], point["ink_min_z"]))
    print("PRECHECK_OK")


if __name__ == "__main__":
    main()
