"""Pure-python GLB facts for rider-a-slate (counts, clips, aliases, hash)."""
import hashlib
import json
import os
import struct
import sys

WS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = os.path.join(WS, "skate-refs", "models", "rider-a-slate", "rider-a-slate.glb")

d = open(GLB, "rb").read()
magic, ver, total = struct.unpack("<4sII", d[:12])
off = 12
js = bins = None
while off < len(d):
    ln, ty = struct.unpack("<I4s", d[off:off + 8])
    ch = d[off + 8:off + 8 + ln]
    if ty == b"JSON":
        js = json.loads(ch.decode("utf-8"))
    elif ty == b"BIN\x00":
        bins = ch
    off += 8 + ln + ((4 - ln % 4) % 4 if ln % 4 else 0)

acc = js["accessors"]
bvs = js["bufferViews"]
names = [n.get("name", "") for n in js["nodes"]]
print("GLB %s bytes=%d (%.1f KB) sha256=%s" % (os.path.basename(GLB), len(d), len(d) / 1024.0, hashlib.sha256(d).hexdigest()))
print("nodes=%d roots=%s" % (len(js["nodes"]), [names[i] for i in range(len(js["nodes"])) if i not in {c for n in js["nodes"] for c in n.get("children", [])}]))
tris = 0
for i, n in enumerate(js["nodes"]):
    if "mesh" not in n:
        continue
    m = js["meshes"][n["mesh"]]
    for pr in m["primitives"]:
        nt = acc[pr["indices"]]["count"] // 3 if "indices" in pr else acc[pr["attributes"]["POSITION"]]["count"] // 3
        tris += nt
        at = pr["attributes"]
        print("  mesh %-28s tris=%5d verts=%5d mat=%s attrs=%s" % (
            names[i], nt, acc[at["POSITION"]]["count"], js["materials"][pr["material"]]["name"],
            ",".join(sorted(at.keys()))))
print("total tris=%d materials=%s skins=%d joints=%d" % (
    tris, [m["name"] for m in js["materials"]], len(js.get("skins", [])), len(js["skins"][0]["joints"])))
for im in js.get("images", []):
    bv = bvs[im["bufferView"]]
    raw = bins[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
    w, h = struct.unpack(">II", raw[16:24])
    print("image %s view=%s bytes=%d %dx%d" % (im.get("name"), im.get("mimeType"), bv["byteLength"], w, h))


def anim_sig(an):
    h = hashlib.sha256()
    for ch in an["channels"]:
        smp = an["samplers"][ch["sampler"]]
        for key in ("input", "output"):
            a = acc[smp[key]]
            bv = bvs[a["bufferView"]]
            base = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
            h.update(struct.pack("<I", a["count"]))
            h.update(bins[base:base + a["count"] * 4 * (4 if a["type"] == "VEC4" else 3 if a["type"] == "VEC3" else 1 if a["type"] == "SCALAR" else 2)])
        h.update(str(ch["target"]["path"]).encode())
    return h.hexdigest()[:16]


anims = js.get("animations", [])
sig = {}
print("clips=%d" % len(anims))
for an in anims:
    tmin = 1e9
    tmax = -1e9
    keys = 0
    for smp in an["samplers"]:
        ia = acc[smp["input"]]
        tmin = min(tmin, ia["min"][0])
        tmax = max(tmax, ia["max"][0])
        keys = max(keys, ia["count"])
    s = anim_sig(an)
    sig[an["name"]] = s
    print("  %-12s %.3fs..%.3fs dur=%.3f channels=%d samplers=%d maxkeys=%d sig=%s" % (
        an["name"], tmin, tmax, tmax - tmin, len(an["channels"]), len(an["samplers"]), keys, s))
for a, b in (("SkateCruise", "SkateGlide"), ("Ollie", "SkateOllie"), ("Fall", "Bail")):
    print("alias %s == %s : %s" % (a, b, sig.get(a) == sig.get(b)))
ink = [n for n in js["nodes"] if n.get("name", "").endswith("_ink")][0]
print("ink extras hull_parts entries=%d" % len(json.loads(ink["extras"]["hull_parts"])))
print("extensionsUsed=%s" % js.get("extensionsUsed"))
