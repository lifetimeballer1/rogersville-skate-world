"""Measure a painted-ink GLB against the lane gates (system Python).

Usage:
  python measure.py model.glb --atlas atlas.png [--tiles "Side=0,0,1024,576;Top=0,576,384,960"]
      [--max-bytes 1228800] [--atlas-min 44] [--mean-lo 100] [--mean-hi 110]
      [--max-growth 0.035] [--max-total-tris N] [--max-paint-tris N] [--max-old-x 1.5 --old-tris N]
      [--no-color-on-ink]
Exit 0 = all gates pass.
"""
import argparse
import hashlib
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

fails = []


def check(name, ok, detail):
    print("%-4s %-36s %s" % ("PASS" if ok else "FAIL", name, detail))
    if not ok:
        fails.append(name)


def parse_tiles(s):
    out = {}
    for part in (s or "").split(";"):
        if "=" not in part:
            continue
        name, v = part.split("=", 1)
        out[name.strip()] = tuple(int(x) for x in v.split(","))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb")
    ap.add_argument("--atlas", required=True)
    ap.add_argument("--tiles", default="")
    ap.add_argument("--max-bytes", type=int, default=1200 * 1024)
    ap.add_argument("--atlas-min", type=float, default=44.0)
    ap.add_argument("--mean-lo", type=float, default=100.0)
    ap.add_argument("--mean-hi", type=float, default=110.0)
    ap.add_argument("--max-growth", type=float, default=0.035)
    ap.add_argument("--max-total-tris", type=int, default=16000)
    ap.add_argument("--max-paint-tris", type=int, default=5500)
    ap.add_argument("--max-old-x", type=float, default=0.0)
    ap.add_argument("--old-tris", type=int, default=0)
    ap.add_argument("--ink-mat", default="ink")
    ap.add_argument("--log", default="")
    a = ap.parse_args()

    d = open(a.glb, "rb").read()
    magic, ver, length = struct.unpack("<4sII", d[:12])
    assert magic == b"glTF" and ver == 2 and length == len(d)
    jlen, _ = struct.unpack("<II", d[12:20])
    js = json.loads(d[20:20 + jlen])
    bin0 = 20 + jlen + 8
    sha = hashlib.sha256(d).hexdigest()
    print("GLB %s bytes %d (%.1f KB) sha256 %s" % (a.glb, len(d), len(d) / 1024.0, sha))
    check("glb under byte limit", len(d) < a.max_bytes, "%d < %d" % (len(d), a.max_bytes))

    acc = js["accessors"]
    meshes = js["meshes"]
    nodes = js["nodes"]
    mats = js.get("materials", [])
    prims = [(m["name"], p) for m in meshes for p in m["primitives"]]
    draws = len(prims)
    check("2 materials", len(mats) == 2, [m["name"] for m in mats])
    check("2 draws", draws == 2, [p[0] for p in prims])
    tris = {}
    for mname, p in prims:
        tris[mname] = acc[p["indices"]]["count"] // 3
    print("     tris", tris)
    total = sum(tris.values())
    inkp = next(p for mname, p in prims if mats[p.get("material", 0)]["name"] == a.ink_mat)
    paintp = next(p for mname, p in prims if mats[p.get("material", 0)]["name"] != a.ink_mat)
    paint_tris = acc[paintp["indices"]]["count"] // 3
    ink_tris = acc[inkp["indices"]]["count"] // 3
    check("paint tris <= limit", paint_tris <= a.max_paint_tris, "%d <= %d" % (paint_tris, a.max_paint_tris))
    check("total tris <= limit", total <= a.max_total_tris, "%d <= %d" % (total, a.max_total_tris))
    if a.old_tris and a.max_old_x:
        lim = a.max_old_x * a.old_tris
        check("total <= %.2fx old prop tris" % a.max_old_x, total <= lim, "%d <= %.0f (old %d)" % (total, lim, a.old_tris))
    check("paint tris == ink tris", paint_tris == ink_tris, "%d / %d" % (paint_tris, ink_tris))
    check("nodes root + 2 meshes", len(nodes) == 3, [n["name"] for n in nodes])
    ext = [e for e in js.get("extensionsUsed", []) if e != "KHR_materials_specular"]
    check("no cameras/lights/anims/skins", not js.get("cameras") and not js.get("animations")
          and not js.get("skins") and not ext, "ext %s" % js.get("extensionsUsed", []))
    check("extras clean (no blendermcp*)", "blendermcp" not in json.dumps(js.get("scenes", [])),
          "")
    root = next((n for n in nodes if "Root" in n.get("name", "") or n.get("extras", {}).get("style")),
                nodes[0])
    print("     root", root.get("name"), json.dumps(root.get("extras", {}), sort_keys=True))

    tex = [i for i in js.get("images", []) if i.get("mimeType") == "image/png"]
    check("one embedded PNG", len(js.get("images", [])) == 1 and len(tex) == 1,
          [i.get("name") for i in js.get("images", [])])
    bv = js["bufferViews"][tex[0]["bufferView"]]
    emb = d[bin0 + bv.get("byteOffset", 0): bin0 + bv.get("byteOffset", 0) + bv["byteLength"]]
    disk = open(a.atlas, "rb").read()
    check("embedded atlas == disk file", emb == disk, "%d bytes" % len(emb))
    im = Image.open(io.BytesIO(emb)).convert("RGB")
    check("atlas is 1024x1024", im.size == (1024, 1024), str(im.size))
    g = im.convert("L")
    lo, hi = g.getextrema()
    mean = float(np.asarray(g, dtype=float).mean())
    check("atlas L min >= %.0f" % a.atlas_min, lo >= a.atlas_min, "min %d" % lo)
    check("atlas L mean %.0f..%.0f" % (a.mean_lo, a.mean_hi), a.mean_lo <= mean <= a.mean_hi, "mean %.2f" % mean)
    for name, (x0, y0, x1, y1) in parse_tiles(a.tiles).items():
        t = g.crop((x0, y0, x1, y1))
        tl, tht = t.getextrema()
        print("     tile %-12s %dx%d L min %d max %d" % (name, x1 - x0, y1 - y0, tl, tht))

    def mat(name):
        return next(m for m in mats if m["name"] == name)

    ink = mat(a.ink_mat)
    pbr = ink.get("pbrMetallicRoughness", {})
    bc = pbr.get("baseColorFactor", [1, 1, 1, 1])
    hexs = "#%02X%02X%02X" % tuple(
        int(round((c ** (1 / 2.4) * 1.055 - 0.055 if c > 0.0031308 else c * 12.92) * 255)) for c in bc[:3])
    check("ink is #2A1C14", hexs == "#2A1C14", "hex %s linear %s" % (hexs, [round(c, 5) for c in bc[:3]]))
    check("ink rough 1.0 / metal 0 / spec 0",
          pbr.get("roughnessFactor", 1.0) == 1.0 and pbr.get("metallicFactor", 1.0) == 0.0
          and abs(ink.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 0.0)) <= 1e-6,
          "rough %s metal %s" % (pbr.get("roughnessFactor"), pbr.get("metallicFactor")))
    check("ink single-sided", ink.get("doubleSided", False) is False, str(ink.get("doubleSided")))
    pm = next(m for m in mats if m["name"] != a.ink_mat)
    ppbr = pm.get("pbrMetallicRoughness", {})
    check("paint uses atlas texture", "baseColorTexture" in ppbr, str(ppbr.get("baseColorTexture", {})))
    check("ink has no COLOR_0", "COLOR_0" not in inkp["attributes"], str(sorted(inkp["attributes"].keys())))
    check("paint UV0 present", "TEXCOORD_0" in paintp["attributes"], "")
    for mname, p in prims:
        mn = mats[p.get("material", 0)]["name"]
        print("     draw %-22s mat %-22s attrs %s" % (mname, mn, sorted(p["attributes"].keys())))

    growth = root.get("extras", {}).get("ink_max_growth")
    if growth is None and a.log and os.path.exists(a.log):
        import re
        m = re.search(r"maxdisp=([0-9.]+)", open(a.log, encoding="utf-8").read())
        growth = float(m.group(1)) if m else None
    check("ink growth <= %.3f m" % a.max_growth,
          growth is not None and 0.0 < float(growth) <= a.max_growth, "growth %s m" % growth)
    print("RESULT", "PASS" if not fails else "FAIL " + ",".join(fails),
          "| tris", tris, "| draws", draws, "| bytes", len(d),
          "| atlas L min %d mean %.2f" % (lo, mean))
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
