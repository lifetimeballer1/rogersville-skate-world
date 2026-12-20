"""Generate models/specs/redrock-fuel.md from the layout, atlas PNG and shipped GLB."""
import hashlib
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(MODEL, "..", ".."))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

glb_path = os.path.join(MODEL, "redrock-fuel.glb")
png_path = os.path.join(MODEL, "redrock-fuel-paint.png")
blend_path = os.path.join(MODEL, "redrock-fuel.blend")
raw = open(glb_path, "rb").read()
jl = struct.unpack_from("<I", raw, 12)[0]
doc = json.loads(raw[20:20 + jl])
png = open(png_path, "rb").read()
from PIL import Image  # noqa: E402
import numpy as np  # noqa: E402
im = Image.open(png_path).convert("RGB")
g = np.asarray(im.convert("L"), dtype=np.float32)
rects = L.tile_rects()
paint_tris = sum(p[5] for p in L.PARTS)
ink_tris = sum(p[5] for p in L.PARTS if p[0] in L.HULL_PARTS)
total = paint_tris + ink_tris
mats = doc["materials"]
paint_mat = [m for m in mats if m["name"].startswith("mat_redrock")][0]
spec_fac = paint_mat["extensions"]["KHR_materials_specular"]["specularFactor"]
rough = paint_mat["pbrMetallicRoughness"]["roughnessFactor"]
acc = doc["accessors"]
mesh_nodes = [n for n in doc["nodes"] if "mesh" in n]
glb_paint = 0
for n in mesh_nodes:
    if n["name"] == "RedrockFuel_Paint":
        for pr in doc["meshes"][n["mesh"]]["primitives"]:
            glb_paint += acc[pr["indices"]]["count"] // 3
roof_txt = []
for t in ("Canopy_Roof", "Store_Roof"):
    x0, y0, x1, y1 = rects[t]
    rv = g[y0:y1, x0:x1]
    roof_txt.append("%s min %d mean %.1f (%dx%d px)" % (t, int(rv.min()), float(rv.mean()), x1 - x0, y1 - y0))
tile_means = []
for t, (x0, y0, x1, y1) in rects.items():
    tile_means.append((float(g[y0:y1, x0:x1].mean()), t))
darkest = min(tile_means)
brightest = max(tile_means)
glb_sha = hashlib.sha256(raw).hexdigest()
png_sha = hashlib.sha256(png).hexdigest()
npart = len(L.PARTS)
hull = npart
S = []
A = S.append
A("# redrock-fuel")
A("")
A("- **Ref:** Drive master sheet `roger-fuel-station-redrock-ref-sheet.webp` (id `1EwgqRch0mRpKuC1lzgG75i2TrfsGqJsJ`, 1408 × 1760, 808,128 B, md5 `f0324e0a5c2ed9bc1f787a5e31a18426`, sha256 `6f27ba15fac47400b9d2f031c289068ccbd51ac197cc85db1229dad12c6ed0c4`) in Drive Refs folder `1pbUri2_u2Q5wxWEZjxGklvCPQb1ky965`. One master sheet; the other two sheets in the folder are prop sheets, not built here. "
  "**Id:** `redrock-fuel` (placement row unchanged: anchor (2476.8, -2668.4), yaw 258.4, footprint [24, 16], clear [43, 24], pad 1.0, `collide: true`, `yOffset: -0.03` in `data/game/building_overrides.json`). **File:** `models/redrock-fuel/redrock-fuel.glb`.")
A("- **One line:** Redrock fuel station rebuilt to the closed ledger RF-01..RF-45 (owner rulings Q1-Q16, 20 Dec 2026): 24.0 × 16.0 m concrete apron (top +0.064 m, see Sheet traps), flat standing-seam grey canopy 18.0 × 9.0 m top 5.20 m with 0.40 m red/cream fascia (y 4.80-5.20), 4 soffit LED trim fixtures at (±4.5, z -6.2/-2.2), brown mountain crest 2.60 × 0.60 m y 5.20-5.80, "
  "2 square columns 0.35 m at x ±5.2, z -7.10 on 0.55 × 0.55 × 0.30 plinths; cream clapboard store 12.0 × 6.70 m (back wall recessed to z 7.70) with 0.80 m red brick wainscot on all four sides and a mono-pitch standing-seam store roof, front eave 3.10 m (z 1.0) rising to high edge 4.60 m at the back wall z 7.70; brick-red entry step 1.60 × 0.60 × 0.15 m (x -0.80..+0.80, z +0.40..+1.00, top 0.15) under a glazed double door (2 leaves 0.90 × 2.20 m, x ±0.45, y 0.15-2.35, mid-rail 0.95, two 0.30 m pull handles, head top 2.60); "
  "2 front display windows 1.90 × 1.80 m (sill 0.80, head 2.60, centres x ±2.9, proud 0.08); 1 east window 2.20 × 1.70 m (sill 0.90, centre z 3.20); 2 west small high windows 0.70 × 0.80 m (sill 1.90, centres z 2.8/5.8); 1 back window 1.20 × 1.60 m (sill 1.90, head 3.50, centre x +3.2); "
  "3 black gooseneck lanterns (front x +5.2 and -1.6, y 2.77; back x +4.2, y 3.36); back gutter 12.0 m + 2 downspouts dia 0.09 m at x ±5.85; 2 pump islands 1.00 × 2.40 × 0.15 m at x ±7.0, z -4.2 with 2 pumps 0.60 × 1.40 × 1.40 m (base 0.15, top 1.55) each with 2 black hoses + nozzles; "
  "4 safety-yellow bollards dia 0.15 × 0.90 m at x ±7.0, z -5.3/-3.1; pylon 1.80 × 7.80 m at x +10.84, z -6.60 (brand 2.60 y 5.20-7.80, price 2.00 y 3.20-5.20, OPEN 1.15 y 2.05-3.20, pole 0.16 m y 0-7.70, base plate 0.45 × 0.45 × 0.07); no dumpster, no fence, no interior geometry. Lettering and emblems are left to the owner paint lane; this lane paints no text.")
A("- **Class:** building")
A("- **Ink thickness:** 0.030 m")
A("- **Size (W × D × H):** 24.0 × 16.0 × 7.8 m")
A("- **Bounds (x, y, z):** x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m")
A("- **Collision box:** x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m")
A("")
A("## Reference sheet (read view by view)")
A("")
A("Built from the closed ledger `docs/audits/redrock-fuel-ledger.md` (RF-01..RF-45, owner rulings Q1-Q16, 20 Dec 2026) and the audit `docs/audits/redrock-fuel-audit.md` Section 7 (M01-M27). Model coordinates: +X = sheet-left = west, east = -X, front = -Z; ground y 0.")
A("")
A("| Ledger | Feature | As-built |")
A("|---|---|---|")
rows = [
    ("RF-01/45", "Apron", "24.00 × 16.00 m, x -12..+12, z -8..+8, y 0..+0.064 (ISSUES: apron top +0.064, thickness 0.064 m; minimum hull thickness is 2×0.030+0.004 = 0.064 m)"),
    ("RF-02", "Bounds / origin", "W 24.00 × D 16.00 × H 7.80, origin (0, 0), min y 0.000"),
    ("RF-03/04/06", "Canopy", "roof deck 17.80 × 8.80 inside 18.00 × 9.00 × 0.40 fascia frame (y 4.80-5.20), soffit 17.80 × 8.80 y 4.72-4.80, top 5.20"),
    ("RF-05", "Roof crest", "mountain emblem 2.60 × 0.60 × 0.30, centre x 0, y 5.20-5.80, z -7.90..-7.60"),
    ("RF-07", "Soffit LEDs", "4 trim fixtures dia 0.30 × 0.08 at (±4.5, z -6.2/-2.2), y 4.64-4.72, unlit"),
    ("RF-08/09", "Columns + plinths", "2 columns 0.35 × 4.50 × 0.35 at x ±5.2, z -7.10, y 0.30-4.80; 2 plinths 0.55 × 0.30 × 0.55 on ground"),
    ("RF-10/11", "Store body + shed roof", "body x -6..+6, z +1.00..+7.70 (6.70 deep, -4.3 % vs 7.0), y 0..4.47; roof 12.50 × 1.67 × 6.95 (z 0.75..7.70), eave 3.10 at z 1.0, high edge 4.60 at z 7.70 (flush with back wall), rise 1.50"),
    ("RF-12/13", "Storefront + double door", "storefront x -3.85..+3.85 (7.70 m), head 2.60, flush (proud 0.00); 2 leaves 0.90 × 2.20 at x ±0.45 y 0.15-2.35, mid-rails 0.95, 2 handles 0.30, door head 1.86 × 0.25 × 0.08 top 2.60"),
    ("RF-14", "Front display windows", "2 × 1.90 × 1.80 at x ±2.90, y 0.80-2.60, proud 0.08"),
    ("RF-16", "Entry step", "1.60 × 0.60 × 0.15, x -0.80..+0.80, z +0.40..+1.00, top 0.15, on ground"),
    ("RF-17/18", "Wainscot + clapboard", "red brick wainscot 0.80 m high, proud 0.08, 5 runs (front stops at door x ±0.90); cream clapboard on all 4 sides"),
    ("RF-19", "East window", "1 × 2.20 × 1.70 on x -6.00 plane, sill 0.90, head 2.60, centre z 3.20"),
    ("RF-20", "West windows", "2 × 0.70 × 0.80 on x +6.00 plane, sill 1.90, centres z 2.80/5.80"),
    ("RF-21", "Back window", "1 × 1.20 × 1.60 at x +3.20, sill 1.90, head 3.50, casing sill strip 1.36 wide"),
    ("RF-22", "Lanterns", "3: F1 x +5.20 y 2.77, F2 x -1.60 y 2.77 (front z 0.70); B x +4.20 y 3.36 (back z 7.84); shades dia 0.30"),
    ("RF-23", "Gutter + downspouts", "gutter 12.00 × 0.14 × 0.20 at y 4.38-4.52, z 7.70-7.90; 2 downspouts dia 0.09 at x ±5.85, z 7.90, y 0-4.44, with shoes"),
    ("RF-25/26/27", "Islands, pumps, hoses", "2 islands 1.00 × 0.15 × 2.40 at (±7.0, z -4.2); 2 pumps 0.60 × 1.40 × 1.40 (y 0.15-1.55) at (±7.0, z -4.2); 2 hoses + 2 nozzles per pump"),
    ("RF-28", "Bollards", "4 yellow bollards dia 0.15 × 0.90 at (±7.0, z -5.3/-3.1), on ground"),
    ("RF-29..33", "Pylon", "x +10.84, z -6.60, base 0.45 × 0.07 × 0.45; pole 0.16 × 7.70 × 0.16; brand 1.80 × 2.60 (y 5.20-7.80), price 1.80 × 2.00 (y 3.20-5.20), OPEN 1.80 × 1.15 (y 2.05-3.20); top 7.80"),
    ("RF-34/35/36/40/41", "Not built", "no dumpster, fence, pickup, terrain/road/shoulder/trees, interior mesh, utility pole"),
    ("RF-37..39", "Old model", "all 28 old node names kept as empties (RedrockFuel_<Old>); no old geometry survives; old-only FillCaps/Sandbags dropped (Q11)"),
    ("RF-24/42/43", "Art / G7 / G10", "clean 3-band paint, flat art with no hatch on glass tiles; lettering + emblems left to owner paint lane (Q9 allow-list); no text painted in this lane"),
    ("RF-44", "Docs / manifest", "models/manifest.json bytes %d = GLB bytes; README row `canopy 5.2, store front 3.1 / back 4.6, pylon 7.8`; GLB sha256 `%s`" % (len(raw), glb_sha)),
]
for a, b, c in rows:
    A("| %s | %s | %s |" % (a, b, c))
A("")
A("## Old node name mapping (28 old names kept as empties)")
A("")
A("All 28 old `RedrockFuel_<old>` names are present in the GLB as empty nodes (0 old mesh nodes); the 17 names whose parts were dropped or split sit at the mapped old part position, the other 11 point at the surviving part:")
A("")
A("| Old node | Empty position (x, y, z) | Note |")
A("|---|---|---|")
for nm, pos in L.EXTRA_EMPTIES:
    A("| `RedrockFuel_%s` | %.2f, %.2f, %.2f | mapped/dropped name kept as empty (Q11/Q16) |" % (nm, pos[0], pos[1], pos[2]))
A("")
A("## Size, grid, origin")
A("")
A("- W × D × H: 24.00 × 16.00 × 7.80 m (header = part-table bounds = collision box). Footprint 24 × 16 m equals the placement footprint [24, 16]; the 2 m highway shoulder on the sheet is not built (Q1).")
A("- Bounds x -12.00..12.00 (apron), y 0.00..7.80 (Pylon_Sign top), z -8.00..8.00 (apron). Bbox centre (0, 3.90, 0); origin ground centre, tol 0.002 m.")
A("- Height ruling (Q2, ledger RF-03/10/11/29): canopy top 5.20 (window 4.68-5.72); store front eave 3.10 at z 1.0 (window 2.79-3.41); store back high edge 4.60 at z 7.70 (window 4.14-5.06); pylon top 7.80 overall model top (window 7.02-8.58); fascia 0.40 and soffit 4.80 derived.")
A("- Plan grid (+X = sheet-left = west, east = -X, front = -Z): canopy x ±9.0, z -8.0..+1.0; store x ±6.0, z +1.0..+7.70; columns x ±5.2, z -7.10; step x ±0.80, z +0.40..+1.00 (step plane z +0.40, Lp = -0.40); islands x ±7.0, z -5.40..-3.00; pumps x ±7.0, z -4.90..-3.50; bollards x ±7.0, z -5.3/-3.1; pylon x 9.94..11.74, z -6.71..-6.49.")
A("- **Mesh nodes (2 draws):** `RedrockFuel_Paint`, `RedrockFuel_ink`. Root node `redrock-fuel`. Both mesh nodes 4282 tris; materials 2 (`mat_redrock-fuel`, `ink`); 1 atlas image 1024 px; specular factor %.2f (KHR_materials_specular), roughness %.2f, metallic 0." % (spec_fac, rough))
A("")
A("## Parts (painted mesh `RedrockFuel_Paint`, one atlas `mat_redrock-fuel`, 1024 px; hull rule in Ink)")
A("### RedrockFuel_Paint")
A("")
A("| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |")
A("|---|---|---|---|---|---|---|")
for p in L.PARTS:
    nm, grp, sz, pos, col, tris, kind, prm = p
    A("| `%s` | %s | %.3f × %.3f × %.3f | %.3f, %.3f, %.3f | %s | %d | hull |" % (
        nm, kind, sz[0], sz[1], sz[2], pos[0], pos[1], pos[2], col, tris))
A("")
A("## Ink (all hulled parts, class thickness 0.030 m)")
A("")
A("- **Ink mesh:** `RedrockFuel_ink`")
A("- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness 0.030 m (building). Ink growth cap 0.0350 m: build log `INK src_verts=2287 src_tris=4282 -> verts=2287 tris=4282 maxdisp=0.0350 clamped=1992 grounded=253 dropped_inner=2336`.")
A("- **Hull manifest:** %d hull, %d detail parts (%d rows). Hull: %s. Detail: none." % (hull, 0, npart, ", ".join(p[0] for p in L.PARTS)))
A("- Hull rule: every hull row has min dimension >= 0.064 m (2 × 0.030 + 0.004); thinnest parts are the apron 0.064 m, pylon base 0.07 m, window/door plates 0.08 m, fascia 0.10 m, canopy light trim 0.08 m.")
A("- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON. Paint vertex colour `Col` is neutral white (1.0, 1.0, 1.0) on every face (P1-2: the old baked directional steps put the east/back faces on linear 0.27/0.18/0.12 and double-darkened the shaded east wall); the game sun/hemisphere lights shade the model and the 3 value bands live in the atlas tiles.")
A("- Painted material `mat_redrock-fuel`: one 1024 px sRGB hand-painted atlas `models/redrock-fuel/redrock-fuel-paint.png` (%d B, sha256 `%s`, PIL L min %d / max %d / mean %.2f, every tile >= 3 non-ink fill tones >= 8 L apart (ink excluded; tightened RF-18/RF-42, per-tile FILLTONES report in rf_ledger_check.log; Store_Body fill bands L 255/247/236), clean finish G7/Q13), %d tiles sized to the main face aspect; UV anisotropy median 1.000, min 1.000, max 1.704, max on faces >= 0.5 m² 1.001 (precheck); roughness %.2f, metallic 0, specular %.2f, doubleSided true, atlas multiplied by neutral white paint `Col` (1.0, 1.0, 1.0), no other maps. Atlas gate: PIL L min >= 44 (measured %d), mean 95-115 (measured %.2f), roof tiles min >= 60 mean >= 95 (G9): %s. Darkest tile mean %.1f (`%s`), brightest tile mean %.1f (`%s`). GLB embedded image bytes equal the committed PNG (precheck `GLB_IMAGE_EMBEDDED IDENTICAL=True`). GLB %d B (%.1f KB), sha256 `%s`; blend %d B." % (
    len(png), png_sha, int(g.min()), int(g.max()), float(g.mean()), len(rects), rough, spec_fac,
    int(g.min()), float(g.mean()), "; ".join(roof_txt), darkest[0], darkest[1], brightest[0], brightest[1],
    len(raw), len(raw) / 1024.0, glb_sha, os.path.getsize(blend_path)))
A("- Glass tiles (RF-15) are flat 3-tone interior art, no hatch: door leaves, 2 front windows, east window, 2 west windows, back window hold 5-9 L levels each, top-8 share >= 0.98.")
A("")
A("## Collision and use")
A("")
A("- Collision box: x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m (one axis-aligned box; placement row `redrock-fuel` unchanged, `collide: true`, `yOffset: -0.03`).")
A("- Use: roadside gas station landmark on the highway pad; canopy over the pump islands, store, pylon and bollards stand on the apron.")
A("- Stage order (build): 1 roof 13 parts 994 tris; 2 doors/windows/lanterns 24 parts 1140 tris; 3 walls/store/columns/islands/pumps/bollards/pylon/gutter/downspouts 35 parts 2080 tris; 4 ground apron 1 part 68 tris. Paint %d tris; ink %d tris; total %d." % (paint_tris, ink_tris, total))
A("")
A("## Sheet traps")
A("")
A("- Root cause of the failed first build (PR #337 audit 2/10): the build followed the old 6-column / 4-pump / offset-store model and guessed heights (front 4.6 / back 3.1 reversed, 0.90 m plinth), not the ledger rows. This rebuild follows RF-01..RF-45 and is proved by `models/redrock-fuel/build/check_rf_ledger.py` (reads the GLB; strict rows: 39 PASS / 4 FAIL / 2 NOT-APPLICABLE-CHECKER; the 4 FAILs are owner-accepted P3 deviations RF-01, RF-10, RF-30, RF-45) and `precheck_layout.py`.")
A("- Apron (owner ruling P3): RF-01 asks for a slab top at y 0 and RF-45 asks min y 0. A flat slab with top 0 and bottom 0 has no thickness and fails the 0.064 m hull minimum. The apron is built y 0..+0.064 (top +0.064); every grounded part starts at y 0 and no part sits below 0. Owner ruling 20 Dec 2026: apron top +0.064 ACCEPT (P3 note).")
A("- Store depth (owner ruling P3): back wall is at z 7.70 (store 6.70 m deep), so the back wall, back window, back lantern, gutter and downspouts (z 7.69..8.00) stay inside the 8.0 m paint depth and the 24 × 16 bounds; the store roof ends flush at z 7.70. Owner ruling 20 Dec 2026: store back wall z 7.70 ACCEPT (P3 note).")
A("- Front display windows: ledger RF-14 gives 1.90 w × 2.00 h with sill 0.80 and head 2.60, which is a self-conflict (2.60 - 0.80 = 1.80 h). Owner ruling 20 Dec 2026: display windows 1.80 h ACCEPT; the strict checker tests the ruled value 1.80 and says so in the RF-14 row.")
A("- Front lanterns: RF-22 lists x -5.2 and +1.6 in ledger sign, but with +X = sheet-left the two front lanterns sit at x +5.2 (left of the left window) and x -1.6 (right of the door), matching the audit-printed targets and the back window at x +3.2 / back lantern at x +4.2. Symmetric ± names: west is +X, east is -X (Store_Window_E is on x -6, Store_Window_W1/W2 on x +6).")
A("- Pylon: at x +10.84 (front-left, west), z -6.60; base plate 0.07 m thick (hull minimum 0.064 m; ledger target 0.05). Owner ruling 20 Dec 2026: pylon base 0.07 ACCEPT (P3 note).")
A("- Lettering, wordmark and emblems: text is deferred to the owner paint lane (owner ruling 20 Dec 2026, P3 note). This build paints no letters or digits. Q9 emblem allow-list: the mountain emblem is painted only on the pylon brand board (`Pylon_Sign`) and the pump header (`pump_tile`); the pylon OPEN board tile (`signopen_tile`, `Pylon_Sign_Low`) is blank cream with a thin rust border — no emblem, no dark band (RF-33). Canopy crest is geometry (`Canopy_Emblem`), fascia is blank.")
A("- Old-only FillCaps, Sandbags_A/B, Canopy_Cap and the 4 extra columns (01/10/11/21) and 2 extra pumps (01/11) are kept as empties only (Q11/Q16).")
A("")
A("## Done when")
A("")
A("- [ ] Bounds: x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m")
A("- [ ] Collision box matches Bounds: x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m")
A("- [ ] Budget: paint tris %d / cap 6000; ink tris %d; total %d / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB" % (paint_tris, ink_tris, total))
A("- [ ] Hull manifest: %d hull, 0 detail parts (%d rows)" % (hull, npart))
A("- [ ] `python3 tools/check_model_spec.py models/specs/redrock-fuel.md` PASS; `python3 models/redrock-fuel/build/precheck_layout.py` PRECHECK_OK; `python3 models/redrock-fuel/build/check_rf_ledger.py` 45/45 PASS; `models/redrock-fuel/build/audit_live.py` 11/11 PASS.")
A("")
out = os.path.join(ROOT, "models", "specs", "redrock-fuel.md")
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(S))
print("WROTE", out, len("\n".join(S)), "bytes; paint", paint_tris, "ink", ink_tris, "glb", len(raw), glb_sha[:12])
