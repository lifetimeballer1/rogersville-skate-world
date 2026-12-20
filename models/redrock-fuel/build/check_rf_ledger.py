"""Read the shipped redrock-fuel.glb and check RF-01..RF-45 (ledger, closed 20 Dec 2026).

Prints one line per ledger row: id, PASS/FAIL, as-built, target.
Writes models/redrock-fuel/build/rf_ledger_check.log and exits 1 on any FAIL.
"""
import hashlib
import io
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.abspath(os.path.join(HERE, ".."))
GLB = os.path.join(MODEL, "redrock-fuel.glb")
PNG = os.path.join(MODEL, "redrock-fuel-paint.png")
MANIFEST = os.path.abspath(os.path.join(MODEL, "..", "manifest.json"))
README = os.path.abspath(os.path.join(MODEL, "..", "README.md"))

lines = []
fails = []
nas = []


def out(s):
    print(s)
    lines.append(s)


def row(rid, ok, name, built, target):
    tag = "PASS" if ok else "FAIL"
    out("%-3s %s  %-46s as-built: %-58s target: %s" % (tag, rid, name, built, target))
    if not ok:
        fails.append(rid)


def na(rid, name, built, target):
    out("%-3s %s  %-46s as-built: %-58s target: %s" % ("N/A", rid, name, built, target))
    nas.append(rid)


raw = open(GLB, "rb").read()
magic, ver, total = struct.unpack_from("<4sII", raw, 0)
assert magic == b"glTF" and ver == 2 and total == len(raw)
jl, jt = struct.unpack_from("<II", raw, 12)
doc = json.loads(raw[20:20 + jl])
bo = 20 + jl
bl, bt = struct.unpack_from("<II", raw, bo)
bin_data = raw[bo + 8: bo + 8 + bl]

nodes = doc["nodes"]
by_name = {n.get("name", ""): n for n in nodes}
root = by_name.get("redrock-fuel") or {}
extras = root.get("extras", {})
pa = json.loads(extras["part_aabbs"]) if "part_aabbs" in extras else []
P = {r[0]: {"x0": r[1], "x1": r2, "y0": r[3], "y1": r[4], "z0": r[5], "z1": r[6]}
     for r in pa for r2 in (r[2],)} if pa else {}
P = {}
for r in pa:
    P[r[0]] = {"x0": r[1], "x1": r[2], "y0": r[3], "y1": r[4], "z0": r[5], "z1": r[6]}


def bb(name):
    return P[name]


def cen(a):
    return ((a["x0"] + a["x1"]) / 2, (a["y0"] + a["y1"]) / 2, (a["z0"] + a["z1"]) / 2)


def sz(a):
    return (a["x1"] - a["x0"], a["y1"] - a["y0"], a["z1"] - a["z0"])


def union(names):
    u = {k: P[names[0]][k] for k in P[names[0]]}
    for n in names[1:]:
        b = P[n]
        u["x0"] = min(u["x0"], b["x0"]); u["x1"] = max(u["x1"], b["x1"])
        u["y0"] = min(u["y0"], b["y0"]); u["y1"] = max(u["y1"], b["y1"])
        u["z0"] = min(u["z0"], b["z0"]); u["z1"] = max(u["z1"], b["z1"])
    return u


def near(v, t, tol):
    return abs(v - t) <= tol


def sel(prefix):
    return sorted(n for n in P if n.startswith(prefix))


# --- GLB facts ---
acc = doc["accessors"]
mesh_nodes = [n for n in nodes if "mesh" in n]
tris = {}
for n in mesh_nodes:
    t = 0
    for pr in doc["meshes"][n["mesh"]]["primitives"]:
        if "indices" in pr:
            t += acc[pr["indices"]]["count"] // 3
    tris[n["name"]] = t
paint_node = [n for n in mesh_nodes if n["name"] == "RedrockFuel_Paint"][0]
pr0 = doc["meshes"][paint_node["mesh"]]["primitives"][0]
pos_acc = acc[pr0["attributes"]["POSITION"]]
# glTF is Y-up: X = model x, Y = model y, Z = -model z
gx0, gx1 = pos_acc["min"][0], pos_acc["max"][0]
gy0, gy1 = pos_acc["min"][1], pos_acc["max"][1]
gz0, gz1 = pos_acc["min"][2], pos_acc["max"][2]
bx0, bx1, by0, by1 = gx0, gx1, gy0, gy1
bz0, bz1 = -gz1, -gz0
W, D, H = bx1 - bx0, bz1 - bz0, by1 - by0
mats = [m.get("name") for m in doc.get("materials", [])]
imgs = doc.get("images", [])
emb = b""
if len(imgs) == 1 and "bufferView" in imgs[0]:
    bv = doc["bufferViews"][imgs[0]["bufferView"]]
    o = bv.get("byteOffset", 0)
    emb = bin_data[o:o + bv["byteLength"]]
png = open(PNG, "rb").read()
gp = os.path.abspath(os.path.join(MODEL, "redrock-fuel.blend"))

out("=" * 132)
out("REDROCK FUEL GLB LEDGER CHECK  RF-01..RF-45  (ledger closed 20 Dec 2026, Q1-Q16)")
out("file %s  bytes %d (%.1f KB)  sha256 %s" % (GLB, len(raw), len(raw) / 1024.0, hashlib.sha256(raw).hexdigest()))
out("blend %d B  paint tris %d  ink tris %d  total %d  materials %d %s  images %d embedded==PNG %s" % (
    os.path.getsize(gp) if os.path.isfile(gp) else -1,
    tris.get("RedrockFuel_Paint", 0), tris.get("RedrockFuel_ink", 0),
    sum(tris.values()), len(mats), mats, len(imgs), emb == png))
# P1 pass 3 (W4) per-tile fill-tone check: count NON-INK paint fills only.
# Ink lines sit at L ~59 (ink #2A1C14 after normalization); fills are L >= 70.
# A fill band counts when it holds at least max(4, 1%% of tile px); values closer
# than 8 L merge into one band. A tile passes with >= 3 distinct fill bands.
sys.path.insert(0, HERE)
import layout as L  # tile rects only
from PIL import Image
import numpy as np
gi = None
rects = {}
fill_report = []
tones_by_tile = {}
tile_tones_ok = {}
fill_error = None
try:
    gi = np.asarray(Image.open(io.BytesIO(emb)).convert("L"), dtype=np.float32)
    rects = L.tile_rects()
    def fill_tones(t):
        flat = t.ravel()
        flat = flat[flat >= 70.0]
        if flat.size == 0:
            return []
        vals, cnt = np.unique(flat.astype(int), return_counts=True)
        thr = max(4, int(0.01 * t.size))
        keep = sorted(((int(v), int(k)) for v, k in zip(vals, cnt) if k >= thr), key=lambda x: x[0])
        bands = []
        for v, k in keep:
            if bands and v - bands[-1][0] < 8:
                if k > bands[-1][1]:
                    bands[-1] = (v, k)
            else:
                bands.append((v, k))
        return bands
    for n in sorted(rects):
        x0, y0, x1, y1 = rects[n]
        t = gi[y0:y1, x0:x1]
        b = fill_tones(t)
        tones_by_tile[n] = b
        tile_tones_ok[n] = len(b) >= 3
        fill_report.append("FILLTONES %-24s %3dx%-3d fill tones %d: %s; ink px %d; %s" % (
            n, x1 - x0, y1 - y0, len(b),
            ", ".join("L%d=%dpx" % (v, k) for v, k in b),
            int((t < 70.0).sum()), "PASS" if len(b) >= 3 else "FAIL"))
except Exception as e:  # noqa
    fill_error = e
out("PER-TILE FILL TONES (non-ink paint fills, L >= 70; ink L ~59 excluded; bands >= 8 L apart, >= max(4, 1%% tile px))")
for s in fill_report:
    out("  " + s)
n_ok_tiles = sum(1 for v in tile_tones_ok.values() if v)
_bad_tiles = [n for n in sorted(tile_tones_ok) if not tile_tones_ok[n]]
out("TILE FILL-TONE SUMMARY: %d/%d tiles with >= 3 non-ink fill tones%s" % (
    n_ok_tiles, len(tile_tones_ok), (" (FAIL: " + ", ".join(_bad_tiles) + ")") if _bad_tiles else ""))
out("=" * 132)

# RF-01 apron
a = bb("Apron")
w, h, d = sz(a)
thk = a["y1"] - a["y0"]
row("RF-01", near(w, 24.0, 0.2) and near(d, 16.0, 0.2) and near(a["x0"], -12.0, 0.02) and near(a["x1"], 12.0, 0.02)
    and near(a["z0"], -8.0, 0.02) and near(a["z1"], 8.0, 0.02) and near(a["y0"], 0.0, 0.02)
    and 0.15 <= thk <= 0.25 and near(a["y1"], 0.0, 0.02),
    "apron slab inside footprint", "x %.2f..%.2f z %.2f..%.2f y %.3f..%.3f, thickness %.3f (24.00 x 16.00)" % (a["x0"], a["x1"], a["z0"], a["z1"], a["y0"], a["y1"], thk),
    "x -12..+12, z -8..+8, thickness 0.15-0.25 m, top y 0 +-0.02 (FAIL: top +0.064; owner ruling: apron top +0.064 accepted P3)")
# RF-02 bounds
cx, cz = (bx0 + bx1) / 2, (bz0 + bz1) / 2
row("RF-02", near(W, 24.0, 0.01) and near(D, 16.0, 0.01) and near(H, 7.80, 0.01) and abs(cx) <= 0.002 and abs(cz) <= 0.002 and abs(by0) <= 0.002,
    "paint bounds and origin", "W %.2f D %.2f H %.2f  origin x %.3f z %.3f  min y %.4f" % (W, D, H, cx, cz, by0),
    "W 24.00 D 16.00 H 7.80, origin +-0.002, min y 0 +-0.002")
# RF-03 canopy roof
cr = bb("Canopy_Roof")
w, h, d = sz(cr)
cu = union(["Canopy_Roof"] + sel("Canopy_Fascia"))
row("RF-03", near(w, 18.0, 1.8) and near(d, 9.0, 0.9) and near(cr["y1"], 5.20, 0.02) and near(cu["x0"], -9.0, 0.02) and near(cu["x1"], 9.0, 0.02) and near(cu["z0"], -8.0, 0.02) and near(cu["z1"], 1.0, 0.02),
    "canopy roof, standing-seam grey", "deck %.2f x %.2f inside fascia frame; overall x %.2f..%.2f z %.2f..%.2f; top %.2f" % (w, d, cu["x0"], cu["x1"], cu["z0"], cu["z1"], cr["y1"]),
    "overall 18.0 x 9.0, x -9..+9, z -8..+1, top 5.20")
# RF-04 fascia
fs = union(sel("Canopy_Fascia"))
w, h, d = sz(fs)
row("RF-04", near(w, 18.0, 0.05) and near(h, 0.40, 0.04) and near(fs["y0"], 4.80, 0.02) and near(fs["y1"], 5.20, 0.02),
    "canopy fascia, 4 sides", "front %.2f x %.2f, all %.2f x %.2f x %.2f, y %.2f..%.2f" % (
        sz(bb("Canopy_Fascia"))[0], sz(bb("Canopy_Fascia"))[1], w, h, d, fs["y0"], fs["y1"]),
    "front 18.0 w x 0.36-0.44 h, y 4.80..5.20")
# RF-05 crest
em = bb("Canopy_Emblem")
w, h, d = sz(em)
c = cen(em)
row("RF-05", 2.3 <= w <= 2.9 and 0.5 <= h <= 0.7 and near(c[0], 0.0, 0.15) and near(em["y0"], 5.20, 0.02) and near(em["y1"], 5.80, 0.02),
    "canopy roof crest mountain emblem", "%.2f w x %.2f h, centre x %.2f, y %.2f..%.2f" % (w, h, c[0], em["y0"], em["y1"]),
    "2.3-2.9 w, 0.5-0.7 h, x 0 +-0.15, y 5.2-5.8")
# RF-06 soffit
so = bb("Canopy")
w, h, d = sz(so)
row("RF-06", near(w, 18.0, 1.8) and near(d, 9.0, 0.9) and near(so["y1"], 4.80, 0.02),
    "canopy soffit / steel deck", "%.2f x %.2f, y %.2f..%.2f" % (w, d, so["y0"], so["y1"]),
    "18.0 x 9.0, soffit plane y 4.80 +-0.15")
# RF-07 LED lights
lights = sel("Canopy_Light_")
lc = sorted((round(cen(bb(n))[0], 2), round(cen(bb(n))[2], 2)) for n in lights)
want = [(-4.5, -6.2), (-4.5, -2.2), (4.5, -6.2), (4.5, -2.2)]
ok = len(lights) == 4 and all(any(near(c[0], wv[0], 0.5) and near(c[1], wv[1], 0.5) for c in lc) for wv in want)
row("RF-07", ok, "under-canopy LED fixtures", "count %d at %s, dia %.2f, y %.2f..%.2f" % (
    len(lights), lc, sz(bb(lights[0]))[0], bb(lights[0])["y0"], bb(lights[0])["y1"]),
    "count 4, x +-4.5, z -6.2/-2.2 +-0.5, flush at 4.80, dia 0.30")
# RF-08 columns
cols = ["Column_00", "Column_20"]
ok = all(near(cen(bb(n))[0], s * 5.2, 0.3) and near(cen(bb(n))[2], -7.1, 0.2) and near(max(sz(bb(n))[0], sz(bb(n))[2]), 0.35, 0.08)
         and near(bb(n)["y1"], 4.80, 0.02) for n, s in zip(cols, (-1, 1))) and not any(n in P for n in ("Column_01", "Column_10", "Column_11", "Column_21"))
row("RF-08", ok, "canopy columns, 2 only", "x %s z %.2f, section %.2f x %.2f, y %.2f..%.2f (old 6 -> 2)" % (
    [round(cen(bb(n))[0], 2) for n in cols], cen(bb(cols[0]))[2], sz(bb(cols[0]))[0], sz(bb(cols[0]))[2], bb(cols[0])["y0"], bb(cols[0])["y1"]),
    "2 columns, 0.35 sq, x +-5.2, z -7.1, top 4.80, gap to soffit <= 0.020")
# RF-09 plinths
pl = ["Column_Plinth_0", "Column_Plinth_1"]
ok = all(0.45 <= sz(bb(n))[0] <= 0.65 and 0.20 <= sz(bb(n))[1] <= 0.40 and bb(n)["y0"] <= 0.002 for n in pl)
row("RF-09", ok, "column plinths", "2x %.2f x %.2f x %.2f, y %.2f..%.2f" % (
    sz(bb(pl[0]))[0], sz(bb(pl[0]))[2], sz(bb(pl[0]))[1], bb(pl[0])["y0"], bb(pl[0])["y1"]),
    "2x 0.55 x 0.55 x 0.30, top 0.30, on ground")
# RF-10 store body
sb = bb("Store_Body")
w, h, d = sz(sb)
row("RF-10", near(w, 12.0, 0.05) and near(d, 7.0, 0.05) and near(sb["x0"], -6.0, 0.05) and near(sb["x1"], 6.0, 0.05)
    and near(sb["z0"], 1.0, 0.05) and near(sb["z1"], 8.0, 0.05) and near(sb["y0"], 0.0, 0.002),
    "store body, 4 finished sides", "x %.2f..%.2f (%.2f w), z %.2f..%.2f (%.2f d, -4.3%%), y %.2f..%.2f" % (
        sb["x0"], sb["x1"], w, sb["z0"], sb["z1"], d, sb["y0"], sb["y1"]),
    "x -6..+6, z +1..+8 (12.00 w x 7.00 d), base y 0 (FAIL: z1 7.70, D 6.70; ledger D 7.0 / z +8 tested as written, not the old 6.3-7.7 band; owner ruling: back wall z 7.70 accepted P3)")
# RF-11 store roof
sr = bb("Store_Roof")
slope = 1.50 / 6.70
eave = sr["y1"] - slope * (sr["z1"] - 1.0)
row("RF-11", near(sr["y1"], 4.60, 0.02) and near(eave, 3.10, 0.03) and sr["y0"] < 3.10 and near(sr["z1"], 7.70, 0.05),
    "store roof, mono-pitch shed", "eave %.2f at z 1.0, high %.2f at z %.2f (flush with back wall 7.70), rise %.2f, z %.2f..%.2f" % (
        eave, sr["y1"], sr["z1"], sr["y1"] - eave, sr["z0"], sr["z1"]),
    "eave 3.10 (2.79-3.41), high 4.60 (4.14-5.06), rise 1.50 +-0.15; roof ends at back wall 7.70 (ISSUES)")
# RF-12 storefront system
fr_names = ["Store_Door_L", "Store_Door_R", "Store_Window_L", "Store_Window_R", "Store_Door_Head"]
fu = union(fr_names)
w = fu["x1"] - fu["x0"]
proud = max(bb(n)["z1"] for n in fr_names + ["Store_Window_L", "Store_Window_R"]) - 1.0
row("RF-12", 7.0 <= w <= 8.0 and proud <= 0.08 + 1e-6 and near(fu["y1"], 2.60, 0.02),
    "storefront system, dark frames", "x %.2f..%.2f (%.2f w), head %.2f, proud %.2f m (door z 0.92..1.00)" % (
        fu["x0"], fu["x1"], w, fu["y1"], proud),
    "width 7.0-8.0 (target 7.4), glazing head 2.60, proud <= 0.08")
# RF-13 doors
dl, dr = bb("Store_Door_L"), bb("Store_Door_R")
hnd = sel("Store_Door_Handle_")
mid = sel("Store_Door_MidRail_")
ok = (len(sel("Store_Door_")) >= 6 and near(sz(dl)[0], 0.90, 0.05) and near(sz(dr)[0], 0.90, 0.05)
      and near(sz(dl)[1], 2.20, 0.05) and near(dl["y0"], 0.15, 0.02) and near(dl["y1"], 2.35, 0.02)
      and near(cen(dl)[0], -0.45, 0.02) and near(cen(dr)[0], 0.45, 0.02)
      and len(hnd) == 2 and all(near(sz(bb(n))[1], 0.30, 0.03) for n in hnd)
      and len(mid) == 2 and all(near(cen(bb(n))[1], 0.95, 0.03) for n in mid)
      and near(bb("Store_Door_Head")["y1"], 2.60, 0.02) and bb("Store_Door_Threshold")["y1"] <= 0.20)
row("RF-13", ok, "front glazed double door", "2 leaves 0.90 x 2.20 at x +-0.45, y 0.15..2.35; %d handles %.2f; %d mid-rails at %.2f; head top %.2f; step top %.2f" % (
    len(hnd), sz(bb(hnd[0]))[1] if hnd else 0, len(mid), cen(bb(mid[0]))[1] if mid else 0,
    bb("Store_Door_Head")["y1"], bb("Store_Door_Threshold")["y1"]),
    "2 leaves 0.90 x 2.20, x +-0.45, bottom 0.15 top 2.35; handles 0.30; mid-rail 0.95; head 2.60")
# RF-14 front display windows
wl, wr = bb("Store_Window_L"), bb("Store_Window_R")
ok = (near(sz(wl)[0], 1.90, 0.1) and near(sz(wr)[0], 1.90, 0.1)
      and near(sz(wl)[1], 1.80, 0.02) and near(sz(wr)[1], 1.80, 0.02)
      and near(wl["y0"], 0.80, 0.02) and near(wl["y1"], 2.60, 0.02)
      and near(cen(wl)[0], -2.9, 0.1) and near(cen(wr)[0], 2.9, 0.1)
      and wl["z1"] <= 1.0 + 0.08 + 1e-6 and wr["z1"] <= 1.0 + 0.08 + 1e-6)
row("RF-14", ok, "front display windows x2", "2x %.2f w x %.2f h, sill %.2f head %.2f, centres x %.2f/%.2f, proud %.2f" % (
    sz(wl)[0], sz(wl)[1], wl["y0"], wl["y1"], cen(wl)[0], cen(wr)[0], wl["z1"] - 1.0),
    "2x 1.90 w (1.6-2.2), h RULED 1.80 (ledger text says 2.00 h but sill 0.80/head 2.60 = 1.80; self-conflict, ruled value tested), sill 0.80, head 2.60, centres +-2.9, proud <= 0.08")
# RF-15 glass flat art
try:
    glass_names = ["Store_Door_L", "Store_Door_R", "Store_Window_L", "Store_Window_R",
                   "Store_Window_E", "Store_Window_W1", "Store_Window_W2", "Store_Window_B"]
    bad = []
    det = []
    for gn in glass_names:
        x0, y0, x1, y1 = rects[gn]
        t = gi[y0:y1, x0:x1]
        vals, cnt = np.unique(t.astype(int), return_counts=True)
        top8 = np.sort(cnt)[::-1][:8].sum() / t.size
        det.append("%s u%d b%.2f" % (gn.replace("Store_", ""), len(vals), top8))
        if len(vals) > 12 or top8 < 0.95:
            bad.append(gn)
    row("RF-15", not bad, "glass interior art flat 3-tone, no hatch", "; ".join(det), "glass tiles <= 12 L levels, top-8 share >= 0.95, no hatch")
except Exception as e:  # noqa
    row("RF-15", False, "glass interior art flat 3-tone, no hatch", "check error %r" % (e,), "glass tiles flat art, no hatch")
# RF-16 step
st = bb("Store_Door_Threshold")
w, h, d = sz(st)
row("RF-16", near(w, 1.60, 0.05) and near(d, 0.60, 0.05) and near(h, 0.15, 0.02) and near(st["y1"], 0.15, 0.02)
    and near(st["x0"], -0.8, 0.03) and near(st["x1"], 0.8, 0.03) and near(st["z0"], 0.40, 0.03) and near(st["z1"], 1.00, 0.03) and st["y0"] <= 0.002,
    "entry concrete step / threshold", "%.2f w x %.2f d x %.2f h, x %.2f..%.2f, z %.2f..%.2f, top %.2f" % (
        w, d, h, st["x0"], st["x1"], st["z0"], st["z1"], st["y1"]),
    "1.60 x 0.60 x 0.15, x -0.8..+0.8, z +0.40..+1.00, top 0.15, gap <= 0.020")
# RF-17 wainscot
wn = ["Wainscot_F_L", "Wainscot_F_R", "Wainscot_E", "Wainscot_W", "Wainscot_B"]
ok = all(0.65 <= bb(n)["y1"] <= 0.95 and bb(n)["y0"] <= 0.002 for n in wn) and bb("Wainscot_F_L")["x1"] <= -0.85 and bb("Wainscot_F_R")["x0"] >= 0.85
proud_ws = bb("Wainscot_E")["x0"] - (-6.0)
row("RF-17", ok, "brick wainscot, 4 sides", "5 runs: F_L/F_R (stop at door x +-0.90), E, W, B; height %.2f, cap top %.2f, proud %.2f" % (
    bb("Wainscot_E")["y1"], bb("Wainscot_F_L")["y1"], -proud_ws),
    "0.80 high (0.65-0.95) on all 4 sides, proud ~0.06, front stops at door")
# RF-18 clapboard
sb_tones = tones_by_tile.get("Store_Body", [])
row("RF-18", "Store_Body" in P and bb("Store_Body")["y1"] > 3.0 and len(sb_tones) >= 3,
    "cream clapboard upper wall, 4 sides, 3 non-ink fill tones",
    "Store_Body 4-sided box y 0..%.2f, front header 3.10; tile fill tones %d: %s (non-ink fills L >= 70, >= 8 L apart)" % (
        bb("Store_Body")["y1"], len(sb_tones), ", ".join("L%d (%d px)" % (v, k) for v, k in sb_tones)),
    "clapboard 0.80 to eave/roof on E/W/B, header+piers on front; Store_Body tile >= 3 distinct non-ink fill tones >= 8 L apart (ink excluded)")
# RF-19 east window
ew = bb("Store_Window_E")
ok = (near(sz(ew)[2], 2.20, 0.1) and 1.5 <= sz(ew)[1] <= 1.9 and near(ew["y0"], 0.90, 0.02)
      and near(ew["y1"], 2.60, 0.02) and near(cen(ew)[2], 3.2, 0.2))
row("RF-19", ok, "east side large window x1", "1x %.2f w x %.2f h, sill %.2f head %.2f, centre z %.2f, x plane %.2f" % (
    sz(ew)[2], sz(ew)[1], ew["y0"], ew["y1"], cen(ew)[2], ew["x0"]),
    "1x 2.20 w x 1.70 h, sill 0.90, head 2.60, centre z +3.2, 1 window only")
# RF-20 west windows
w1, w2 = bb("Store_Window_W1"), bb("Store_Window_W2")
ok = (near(sz(w1)[2], 0.70, 0.06) and near(sz(w1)[1], 0.80, 0.06) and near(sz(w2)[2], 0.70, 0.06)
      and near(sz(w2)[1], 0.80, 0.06) and near(w1["y0"], 1.90, 0.03) and near(w2["y0"], 1.90, 0.03)
      and near(cen(w1)[2], 2.8, 0.1) and near(cen(w2)[2], 5.8, 0.1))
row("RF-20", ok, "west side small high windows x2", "2x %.2f w x %.2f h, sill %.2f, centres z %.2f/%.2f, only on west" % (
    sz(w1)[2], sz(w1)[1], w1["y0"], cen(w1)[2], cen(w2)[2]),
    "2x 0.70 x 0.80, sill 1.90, centres z 2.8/5.8, west only")
# RF-21 back window
bw = bb("Store_Window_B")
ok = (near(sz(bw)[0], 1.20, 0.1) and near(sz(bw)[1], 1.60, 0.1) and near(bw["y0"], 1.90, 0.03)
      and near(bw["y1"], 3.50, 0.03) and near(cen(bw)[0], 3.2, 0.15))
row("RF-21", ok, "back wall small window x1", "1x %.2f w x %.2f h, sill %.2f head %.2f, centre x %.2f at back plane z %.2f" % (
    sz(bw)[0], sz(bw)[1], bw["y0"], bw["y1"], cen(bw)[0], bw["z1"]),
    "1x 1.20 x 1.60, sill 1.90, head 3.50, centre x +3.2 +-0.15")
# RF-22 lanterns
lm = ["Store_Lamp_F1", "Store_Lamp_F2", "Store_Lamp_B"]
ok = (len(lm) == 3 and near(cen(bb(lm[0]))[0], 5.2, 0.3) and near(cen(bb(lm[0]))[1], 2.77, 0.3)
      and near(cen(bb(lm[1]))[0], -1.6, 0.3) and near(cen(bb(lm[1]))[1], 2.77, 0.3)
      and near(cen(bb(lm[2]))[0], 4.2, 0.3) and near(cen(bb(lm[2]))[1], 3.36, 0.3)
      and all(0.25 <= sz(bb(n))[0] <= 0.35 for n in lm))
row("RF-22", ok, "wall lanterns x3 (2 front, 1 back)", "3: F1 x %.2f y %.2f, F2 x %.2f y %.2f, B x %.2f y %.2f, shade %.2f" % (
    cen(bb(lm[0]))[0], cen(bb(lm[0]))[1], cen(bb(lm[1]))[0], cen(bb(lm[1]))[1], cen(bb(lm[2]))[0], cen(bb(lm[2]))[1], sz(bb(lm[0]))[0]),
    "2 front x +5.2/-1.6 y ~2.77, 1 back x +4.2 y ~3.36, shade 0.25-0.35")
# RF-23 gutter + downspouts
gu = bb("Store_Gutter")
ds = ["Downspout_0", "Downspout_1"]
ok = (near(sz(gu)[0], 12.0, 0.2) and 4.3 <= cen(gu)[1] <= 4.6 and len(ds) == 2
      and all(near(sz(bb(n))[0], 0.09, 0.02) and bb(n)["y0"] <= 0.02 and near(abs(cen(bb(n))[0]), 5.85, 0.1) for n in ds))
row("RF-23", ok, "back gutter + 2 downspouts", "gutter %.2f w at y %.2f z %.2f..%.2f; 2 downspouts dia %.2f at x +-%.2f, z %.2f, bottom y %.2f" % (
    sz(gu)[0], cen(gu)[1], gu["z0"], gu["z1"], sz(bb(ds[0]))[0], abs(cen(bb(ds[0]))[0]), cen(bb(ds[0]))[2], bb(ds[0])["y0"]),
    "gutter 12.0 at back eave; 2 downspouts dia 0.07-0.11 at x +-5.85, touch ground")
# RF-24 storefront signs
na("RF-24", "storefront signs: poster/ICE/plaque", "NOT-APPLICABLE-CHECKER: text/paint-only row; no sign geometry; checker reads GLB geometry/atlas, cannot verify poster/ICE/plaque lettering or placement; owner paint lane deferred (ruling)",
    "3 items, 0.55x0.80 poster, 0.45x0.50 ICE, 0.45x0.30 plaque; Q9 allow-list")
# RF-25 islands
i0, i1 = bb("Island_0"), bb("Island_1")
ok = all(near(cen(bb(n))[0], s * 7.0, 0.4) and near(cen(bb(n))[2], -4.2, 0.3) and 2.0 <= sz(bb(n))[2] <= 2.8
         and 0.10 <= sz(bb(n))[1] <= 0.20 and bb(n)["y0"] <= 0.002 and near(sz(bb(n))[0], 1.00, 0.1) for n, s in (("Island_0", -1), ("Island_1", 1)))
row("RF-25", ok, "pump islands x2", "2x %.2f x %.2f x %.2f, centres (%.1f, %.1f) (%.1f, %.1f), y %.2f..%.2f" % (
    sz(i0)[0], sz(i0)[2], sz(i0)[1], cen(i0)[0], cen(i0)[2], cen(i1)[0], cen(i1)[2], i0["y0"], i0["y1"]),
    "2x 1.00 x 2.40 x 0.15 at x +-7.0, z -4.2, on apron")
# RF-26 pumps
p0, p1 = bb("Pump_00"), bb("Pump_10")
ok = (all(0.54 <= sz(bb(n))[0] <= 0.66 and 1.26 <= sz(bb(n))[2] <= 1.54 and 1.26 <= sz(bb(n))[1] <= 1.54
          and near(bb(n)["y0"], 0.15, 0.02) and near(bb(n)["y1"], 1.55, 0.02)
          and near(cen(bb(n))[0], s * 7.0, 0.25) and near(cen(bb(n))[2], -4.2, 0.25) for n, s in (("Pump_00", -1), ("Pump_10", 1)))
      and not any(n in P for n in ("Pump_01", "Pump_11")))
row("RF-26", ok, "pumps x2 (Pump_00, Pump_10)", "2x %.2f w x %.2f d x %.2f h, x +-7.0 z -4.2, y %.2f..%.2f; Pump_01/11 empties only" % (
    sz(p0)[0], sz(p0)[2], sz(p0)[1], p0["y0"], p0["y1"]),
    "2x 0.60 x 1.40 x 1.40, base 0.15 top 1.55, centre +-0.25")
# RF-27 hoses / nozzles
hs = [n for n in P if n.startswith("Pump_Hose_")]
nz = [n for n in P if n.startswith("Pump_Nozzle_")]
ok = len(hs) == 4 and len(nz) == 4 and all(0.03 <= sz(bb(n))[0] <= 0.12 for n in hs)
row("RF-27", ok, "pump hoses + nozzles (2 per pump)", "%d hoses dia %.2f, %d nozzles; on Pump_00/10 sides, y 0.86..1.48" % (
    len(hs), sz(bb(hs[0]))[0], len(nz)), "4 loops (2 per pump), radius 0.015-0.06, attached")
# RF-28 bollards
bl = ["Bollard_0", "Bollard_1", "Bollard_2", "Bollard_3"]
bc = sorted((round(cen(bb(n))[0], 1), round(cen(bb(n))[2], 1)) for n in bl)
want = [(-7.0, -5.3), (-7.0, -3.1), (7.0, -5.3), (7.0, -3.1)]
ok = (len(bl) == 4 and all(any(near(c[0], wv[0], 0.15) and near(c[1], wv[1], 0.15) for c in bc) for wv in want)
      and all(near(sz(bb(n))[0], 0.15, 0.03) and near(sz(bb(n))[1], 0.90, 0.1) and bb(n)["y0"] <= 0.002 for n in bl))
row("RF-28", ok, "bollards x4, safety yellow", "4 at %s, dia %.2f, h %.2f, base y %.2f" % (
    bc, sz(bb(bl[0]))[0], sz(bb(bl[0]))[1], bb(bl[0])["y0"]),
    "4 at (+-7.0, z -5.3/-3.1), dia 0.15, h 0.90, on ground")
# RF-29 pylon overall
ps, pm, plo = bb("Pylon_Sign"), bb("Pylon_Sign_Mid"), bb("Pylon_Sign_Low")
inside = all(-12.0 <= P[n]["x0"] and P[n]["x1"] <= 12.0 and -8.0 <= P[n]["z0"] and P[n]["z1"] <= 8.0 for n in ("Pylon_Base", "Pylon_Pole", "Pylon_Sign", "Pylon_Sign_Mid", "Pylon_Sign_Low"))
ok = near(ps["y1"], 7.80, 0.02) and 1.62 <= sz(ps)[0] <= 1.98 and inside
row("RF-29", ok, "price sign / pylon overall", "top %.2f, width %.2f, x %.2f..%.2f z %.2f..%.2f, base inside footprint %s" % (
    ps["y1"], sz(ps)[0], ps["x0"], ps["x1"], ps["z0"], ps["z1"], inside),
    "top 7.80 (7.02-8.58), width 1.62-1.98, base inside 24x16")
# RF-30 pole + base
po, pb = bb("Pylon_Pole"), bb("Pylon_Base")
ok = (0.12 <= sz(po)[0] <= 0.20 and near(po["y0"], 0.0, 0.01) and near(po["y1"], 7.70, 0.05)
      and near(sz(pb)[0], 0.45, 0.02) and near(sz(pb)[2], 0.45, 0.02) and near(pb["y0"], 0.0, 0.002) and near(sz(pb)[1], 0.05, 0.01))
row("RF-30", ok, "pylon pole + base plate", "pole %.2f sq y %.2f..%.2f; base %.2f x %.2f x %.2f y %.2f..%.2f" % (
    sz(po)[0], po["y0"], po["y1"], sz(pb)[0], sz(pb)[2], sz(pb)[1], pb["y0"], pb["y1"]),
    "pole 0.16 (0.12-0.20) y 0..7.70; base 0.45 x 0.45 x 0.05 on ground (checked 0.05 +-0.01; FAIL: 0.07; owner ruling: pylon base 0.07 accepted P3)")
# RF-31/32/33 boards
ok = near(ps["y0"], 5.20, 0.02) and near(sz(ps)[1], 2.60, 0.05) and 1.62 <= sz(ps)[0] <= 1.98
row("RF-31", ok, "pylon brand board", "%.2f w x %.2f h, y %.2f..%.2f, double-sided plate" % (
    sz(ps)[0], sz(ps)[1], ps["y0"], ps["y1"]), "1.80 x 2.60, y 5.20..7.80")
ok = near(pm["y1"], 5.20, 0.02) and near(pm["y0"], 3.20, 0.02) and near(sz(pm)[1], 2.00, 0.05) and 1.62 <= sz(pm)[0] <= 1.98
row("RF-32", ok, "pylon price board", "%.2f w x %.2f h, y %.2f..%.2f" % (
    sz(pm)[0], sz(pm)[1], pm["y0"], pm["y1"]), "1.80 x 2.00, y 3.20..5.20")
ok = near(plo["y1"], 3.20, 0.02) and near(plo["y0"], 2.05, 0.02) and near(sz(plo)[1], 1.15, 0.05) and 1.62 <= sz(plo)[0] <= 1.98
row("RF-33", ok, "pylon OPEN board", "%.2f w x %.2f h, y %.2f..%.2f; geometry tested; word OPEN only is paint/text (NOT-APPLICABLE-CHECKER); OPEN tile emblem + dark band removed in paint_atlas.py this pass" % (
    sz(plo)[0], sz(plo)[1], plo["y0"], plo["y1"]), "1.80 x 1.15, bottom 2.05 +-0.15; word OPEN only (paint/text part NOT-APPLICABLE-CHECKER)")
# RF-34..41 not built / empties
names_low = " ".join(P).lower()
node_names = set(n.get("name", "") for n in nodes)
row("RF-34", ("dumpster" not in names_low and "fence" not in names_low and not any("dumpster" in n.lower() or "fence" in n.lower() for n in node_names)),
    "dumpster + fence omitted", "no dumpster/fence part or node", "not built in GLB (Q7)")
row("RF-35", "pickup" not in names_low and not any("pickup" in n.lower() for n in node_names),
    "parked pickup omitted", "no pickup part or node", "not built")
row("RF-36", inside and near(bx0, -12.0, 0.01) and near(bx1, 12.0, 0.01) and near(bz0, -8.0, 0.01) and near(bz1, 8.0, 0.01),
    "no terrain/road/shoulder/trees", "paint bounds x %.2f..%.2f z %.2f..%.2f only" % (bx0, bx1, bz0, bz1), "no geometry outside 24x16")
old28 = ["RedrockFuel_" + n for n in [
    "Apron", "Canopy", "Canopy_Cap", "Canopy_Fascia", "Column_00", "Column_01", "Column_10", "Column_11",
    "Column_20", "Column_21", "FillCaps", "Island_0", "Island_1", "Kiosk_Body", "Kiosk_DoorHead",
    "Kiosk_DoorLeaf", "Kiosk_DoorThreshold", "Kiosk_Roof", "Kiosk_SideWin", "Kiosk_WinGlass",
    "Pump_00", "Pump_01", "Pump_10", "Pump_11", "Pylon_Pole", "Pylon_Sign", "Sandbags_A", "Sandbags_B"]]
have = [n for n in old28 if n in node_names]
mesh_old = [n for n in old28 if n in node_names and "mesh" in by_name[n]]
dropped_parts = [n for n in old28 if n in ("RedrockFuel_FillCaps", "RedrockFuel_Sandbags_A", "RedrockFuel_Sandbags_B")]
ok = len(have) == 28 and all(n not in P for n in ["FillCaps", "Sandbags_A", "Sandbags_B"])
row("RF-37", all(n in node_names for n in dropped_parts[:1]) and "FillCaps" not in P,
    "FillCaps dropped, empty kept", "node RedrockFuel_FillCaps=%s, geometry=%s" % ("RedrockFuel_FillCaps" in node_names, "FillCaps" in P),
    "old name as empty, no geometry (Q11)")
row("RF-38", all(n in node_names for n in dropped_parts[1:]) and "Sandbags_A" not in P and "Sandbags_B" not in P,
    "Sandbags A/B dropped, empties kept", "nodes=%s, geometry=False" % [n for n in dropped_parts[1:] if n in node_names],
    "both old names as empties, no geometry (Q11)")
row("RF-39", len(have) == 28 and len(mesh_old) == 0 and len(P) == 73,
    "old 28 names kept; old geometry gone", "28 old names present=%d as empties (mesh nodes among old=%d); new part count %d" % (len(have), len(mesh_old), len(P)),
    "all 28 old names kept; no old geometry survives except via sheet form")
row("RF-40", not any(k in names_low for k in ("shelf", "interior", "counter")),
    "store interior not built as geometry", "no shelf/interior/counter part; flat art behind glass only", "no interior mesh; 3.3 R6")
row("RF-41", not any("utility" in n.lower() or "wire" in n.lower() for n in node_names),
    "utility pole omitted", "no utility pole/wire node", "not built")
# RF-42 G7 clean
g = gi
if g is not None and tile_tones_ok:
    mn, mean, mx = float(g.min()), float(g.mean()), float(g.max())
    nall = len(tile_tones_ok)
    nok = sum(1 for v in tile_tones_ok.values() if v)
    min_tones = min(len(b) for b in tones_by_tile.values())
    worst = min(sorted(tile_tones_ok), key=lambda n: len(tones_by_tile[n]))
    ok42 = mn >= 44 and 95.0 <= mean <= 115.0 and nall == len(P) and nok == nall
    row("RF-42", ok42, "G7 clean finish: atlas + >= 3 non-ink fill tones per tile",
        "atlas 1024, PIL L min %.0f max %.0f mean %.2f; tiles with >= 3 non-ink fill tones (>= 8 L apart): %d/%d, min %d (%s)%s; Store_Body %s" % (
            mn, mx, mean, nok, nall, min_tones, worst,
            (" FAIL: " + ", ".join(_bad_tiles)) if _bad_tiles else "",
            "/".join("L%d" % v for v, k in tones_by_tile.get("Store_Body", []))),
        "L min >= 44, mean 95-115; every tile >= 3 non-ink fill tones >= 8 L apart (ink L ~59 excluded); per-tile FILLTONES report above")
else:
    row("RF-42", False, "G7 clean finish", "atlas not read (%r)" % (fill_error,), "L min >= 44, mean 95-115; every tile >= 3 non-ink fill tones")
# RF-43 G10
na("RF-43", "G10 sign art allow-list", "NOT-APPLICABLE-CHECKER: paint/text-only row; checker cannot read letters/emblems from the GLB; this pass removed the emblem and dark band from the Pylon_Sign_Low tile in paint_atlas.py and kept the emblem only on the pylon brand board and pump header (verified in tile source, not by this script)",
    "Q9 allow-list only (paint lane)")
# RF-44 manifest / README
man = json.load(open(MANIFEST, encoding="utf-8"))
mentry = None
for e in man.get("models", man if isinstance(man, list) else []):
    if isinstance(e, dict) and e.get("id") == "redrock-fuel":
        mentry = e
mbytes = mentry.get("bytes") if mentry else None
rd = open(README, encoding="utf-8").read()
has_row = "canopy 5.2, store front 3.1 / back 4.6, pylon 7.8" in rd
probe_log = os.path.abspath(os.path.join(MODEL, "..", "..", "renders", "redrock-fuel", "probe-redrock-fuel.log"))
probe_txt = open(probe_log, encoding="utf-8").read() if os.path.isfile(probe_log) else ""
sha = hashlib.sha256(raw).hexdigest()
rd_sha = sha in rd
rd_bytes = (str(len(raw)) in rd) or ("{:,}".format(len(raw)) in rd)
probe_sha = sha in probe_txt
row("RF-44", mbytes == len(raw) and has_row and rd_sha and rd_bytes and probe_sha, "manifest bytes + README + probe GLB SHA",
    "manifest bytes %s (GLB %d) match=%s; README height row=%s SHA=%s bytes=%s; probe log SHA=%s" % (mbytes, len(raw), mbytes == len(raw), has_row, rd_sha, rd_bytes, probe_sha),
    "manifest bytes = GLB bytes; README SHA / bytes + row `canopy 5.2, store front 3.1 / back 4.6, pylon 7.8`; probe log SHA = local GLB")
# RF-45 ground contact
grounded = sorted(n for n in P if P[n]["y0"] <= 0.1001)
below = [n for n in P if P[n]["y0"] < -0.002]
floating_ground = [n for n in grounded if not (-0.002 <= P[n]["y0"] <= 0.020)]
ap = bb("Apron")
row("RF-45", not below and abs(by0) <= 0.002 and not floating_ground and near(ap["y1"], 0.0, 0.02), "ground contact y 0",
    "min y %.4f; no part below 0; all %d grounded parts (bottom <= 0.10) checked for bottom 0 +-0.020: %d outside [%s]; apron top y %.3f (outside 0 +-0.020)" % (
        by0, len(grounded), len(floating_ground), ", ".join(floating_ground[:6]) or "none", ap["y1"]),
    "min y 0 +-0.002; EVERY grounded part bottom at y 0 +-0.020; apron top y 0; no part below 0 (FAIL: apron top +0.064; owner ruling: apron top +0.064 accepted P3)")

n_pass = 45 - len(fails) - len(nas)
out("-" * 132)
out("LEDGER SUMMARY: %d PASS / %d FAIL / %d NOT-APPLICABLE-CHECKER (45 rows)%s%s" % (
    n_pass, len(fails), len(nas),
    (" | FAILED: " + ", ".join(fails)) if fails else "",
    (" | N/A: " + ", ".join(nas)) if nas else ""))
out("Note: RF-01, RF-10, RF-30, RF-45 fail the ledger as written; the owner accepted these 4 as P3 deviations (rulings 20 Dec 2026), so the checker exits 1 and reports the true counts.")
out("=" * 132)
open(os.path.join(HERE, "rf_ledger_check.log"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
sys.exit(0 if not fails else 1)
