"""Generate models/specs/bicycle.md from layout.py + current artifacts/evidence."""
import hashlib
import os
import re
import sys

from PIL import Image
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(REPO, "models", "specs", "bicycle.md")
PNG = os.path.join(REPO, "models", "bicycle", "bicycle-paint.png")
GLB = os.path.join(REPO, "models", "bicycle", "bicycle.glb")
BLEND = os.path.join(REPO, "models", "bicycle", "bicycle.blend")
BUILD_LOG = os.path.join(HERE, "build.log")

SHAPE = {
    "frame": "frame tube, 6-sided, sage faded paint with rust chips at the joints",
    "fork": "fork blade tube, 6-sided, sage paint with rust at the dropout",
    "steel": "dull weathered steel tube",
    "steel_dark": "dark weathered steel",
    "grip": "brown taped grip tube, wrap bands, 6-sided",
    "saddle": "worn brown saddle, chamfered octagonal block, stitched tile",
    "spring": "saddle spring post, 6-sided, dark steel",
    "chainguard": "chain guard, chamfered sage box with rust strip",
    "chainring": "chainring disc, 12-sided, radial teeth tile",
    "chain": "chain run, 4-sided dark bar, link dashes",
    "fender": "mudguard arc band, 8 segments, sage with cream pinstripe + rust ends",
    "rack": "rear rack tube / deck, dark weathered steel",
    "stand": "centre kickstand leg / mount / foot, dark steel",
    "basketwire": "basket wire, 4-sided steel bar",
    "load": "cream paper parcel in the basket, chamfered block",
    "reflector": "red rear reflector block on the fender tail",
    "tyre": "cream tyre with dark tread, 20-segment ring",
    "rim": "dull steel rim, 20-segment ring",
    "hub": "hub barrel, 12-sided, axis X",
    "spoke": "wheel spoke, 4-sided steel bar",
    "crank": "crank arm, 4-sided steel bar",
    "pedal": "flat pedal, chamfered dark block with tread marks",
}


def fmt(v):
    s = ("%.4f" % float(v)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def row(p):
    name, mesh, size, pos, color, tris = p[0], p[1], p[2], p[3], p[4], p[5]
    style = p[7].get("style", "")
    shape = SHAPE.get(style, style or p[6])
    return "| %s | %s | %s × %s × %s | %s, %s, %s | #%s | %d | %s |" % (
        name, shape, fmt(size[0]), fmt(size[1]), fmt(size[2]),
        fmt(pos[0]), fmt(pos[1]), fmt(pos[2]), color, tris, L.role_of(p))


HDR = "| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |\n|---|---|---|---|---|---|---|"
blocks = []
for mesh in L.MESH_ORDER:
    blocks.append("### %s\n\n%s\n%s" % (
        L.MESH_NODE[mesh], HDR, "\n".join(row(L.PART_BY_NAME[n]) for n in L.MESH_GROUPS[mesh])))
rows_md = "\n\n".join(blocks)

paint_tris = sum(p[5] for p in L.PARTS)
ink_tris = sum(p[5] for p in L.PARTS if L.role_of(p) == "hull")
total_tris = paint_tris + ink_tris
hull_names = L.HULL_PARTS
detail_names = L.DETAIL_PARTS
wheel_names = L.WHEEL_PARTS

B = L.BOUNDS
bmin = [round(B[0], 3), round(B[2], 3), round(B[4], 3)]
bmax = [round(B[1], 3), round(B[3], 3), round(B[5], 3)]
size = (round(B[1] - B[0], 3), round(B[5] - B[4], 3), round(B[3] - B[2], 3))
bounds_s = "x %.3f..%.3f, y %.3f..%.3f, z %.3f..%.3f m" % (bmin[0], bmax[0], bmin[1], bmax[1], bmin[2], bmax[2])


def mesh_tris(mesh):
    return sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS[mesh])


# --- evidence ---------------------------------------------------------------
atlas_mean = rec_min = pil_min = sh_mid = sh_dark = sh_bright = 0.0
worst = (0.0, 0.0, 0.0, "Tyre_F")
tyre_mean = 0.0
atlas_bytes = 0
if os.path.exists(PNG):
    im = Image.open(PNG).convert("RGB")
    px = np.asarray(im, dtype=np.float64)
    rec = 0.2126 * px[:, :, 0] + 0.7152 * px[:, :, 1] + 0.0722 * px[:, :, 2]
    pil_min = im.convert("L").getextrema()[0]
    rec_min = float(rec.min())
    atlas_mean = float(rec.mean())
    sh_mid = float(((rec >= 80) & (rec <= 160)).mean())
    sh_dark = float((rec < 80).mean())
    sh_bright = float((rec > 160).mean())
    tstats = []
    for name, (tx, ty, s) in L.TILES.items():
        t = rec[ty:ty + s, tx:tx + s]
        tstats.append((float(t.mean()), float(np.percentile(t, 10)), float(np.percentile(t, 90)), name))
    tstats.sort()
    worst = tstats[0]
    tyre_mean = next(t[0] for t in tstats if t[3] == "Tyre_Front")
    atlas_bytes = os.path.getsize(PNG)

if os.path.exists(GLB):
    glb_bytes = os.path.getsize(GLB)
    glb_sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest()
else:
    glb_bytes, glb_sha = 0, "PENDING"
blend_bytes = os.path.getsize(BLEND) if os.path.exists(BLEND) else 0
maxdisp, clamped, grounded = 0.0, 0, 0
if os.path.exists(BUILD_LOG):
    m = re.search(r"INK src_verts=\d+ src_tris=\d+ -> verts=\d+ tris=\d+ maxdisp=([0-9.]+) clamped=(\d+) grounded=(\d+) dropped_inner=(\d+)",
                  open(BUILD_LOG, encoding="utf-8").read())
    if m:
        maxdisp, clamped, grounded = float(m.group(1)), int(m.group(2)), int(m.group(3))
drawn_tiles = len(L.TILES)

text = """# bicycle

- **Ref:** Drive Refs `roger-vehicles-ref-sheet.webp` (file id `1dEnGHU_i6ZJpi8rSu8DV3oylhvPncKeC`), section 01 BICYCLE: side view, front view, rear detail and palette swatches; built model checked against the sheet. **Id:** `bicycle` (`MODEL_IDS.playerVehicles.bike = 'bicycle'`; player ride `bike`, key `2`). **File:** `models/bicycle/bicycle.glb` (replaces the old 12-material 96-draw wave-1 GLB).
- **One line:** Beat-up old cruiser left against a wall to the sheet: faded sage step-through frame (curved top tube from the head tube down to the low seat tube, down tube to the bottom bracket, twin stays), sage front + rear fenders, wire front basket with a cream paper parcel, rear tube rack, chain guard, double-leg centre kickstand, red rear reflector, cream tyres with dark tread, steel rims + real spokes, brown worn saddle with springs, brown taped grips, flat pedals, worn single-speed, rust at the joints, no lettering.
- **Class:** bike
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** {SIZE_W} × {SIZE_D} × {SIZE_H} m
- **Bounds (x, y, z):** {BOUNDS}
- **Collision box:** {BOUNDS}
- **Waiver:** Game bike hook waiver (`web/game.js` bicycleKit / `warnVehicleNodes`): 6 draws / 2 materials — `Bicycle_Paint`, `Bicycle_ink`, `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (real wheel meshes on both wheels, no wheel empties; `crank_L`/`crank_R` are the game's crank nodes, not wheels); materials `ink` + `mat_bicycle` only (no glass, no tail-light material: the sheet has neither).

## Ref comparison (Drive Refs, read before building)

Drive file `roger-vehicles-ref-sheet.webp` section 01 BICYCLE shows a worn single-speed cruiser in side view (front = left), a front view, a rear detail (rear rack, fender, reflector, chain guard) and paint swatches.

- **Side view:** step-through cruiser frame — the top tube leaves the head tube high and curves down to meet the seat tube low, above the bottom bracket; the down tube runs from the head tube down to the bottom bracket; twin chain stays and seat stays run to the rear axle. Front fork blades straddle the front wheel. Sage/olive faded paint. Cream/tan tyres with a dark tread band, steel rims with many thin spokes. A wire front basket sits over the front wheel on a bracket and lower stays, dented, holding a cream paper/cloth parcel. A brown worn saddle sits on a steel seat post with two springs behind. Brown taped grips on swept-back cruiser bars. A flat single-speed chain guard with light rust covers the chainring and chain run. Double-leg centre kickstand splays both sides to the ground under the bottom bracket. Details: "Worn, single-speed", "Faded paint, low saturation".
- **Front view:** narrow single-track silhouette: handlebar width widest, basket over the front tyre, tyre narrower than the basket, fork blades outside the front wheel, saddle behind.
- **Rear detail:** sage rear mudguard following the rear wheel with a red vertical reflector at the tail, a dark steel tube rack over the fender on two stays to the rear axle and two legs to the seat stays, chain guard on the left side, kickstand legs both sides, rear cog and chain run.
- **Palette swatches:** cream {CREAM}, rust {RUST}, faded sage {SAGE}, weathered steel {STEEL}, tyre rubber {RUBBER}, worn leather {LEATHER}. All six are used in the atlas as 3-band painted tiles; the swatch hex labels are sheet chrome, not geometry.

Model match: frame, fork, fenders, chain guard and rack use sage `{SAGE}` / `{SAGE_LT}` / `{SAGE_DK}` bands; steel `{STEEL}` / `{STEEL_LT}` / `{STEEL_DK}` covers rims, spokes, hubs, bars, stem, seat post, rack, stand, basket wires, chainring, crank arms and chain; tyres are cream `{CREAM}` with dark rubber `{RUBBER}` tread (tile mean {tyre_mean:.1f}); saddle and grips are worn leather `{LEATHER}` / `{LEATHER_LT}` / `{LEATHER_DK}` with wrap/stitch bands; the basket parcel is cream paper `{PAPER}` with fold bands; the reflector is muted red `{REFLECTOR}` with highlight bars; rust chips `{RUST}` sit at the frame/fork/guard/fender tiles and at the joints via the atlas chips (no full-width rust bands). No lettering, badges, plates or brand names.

## Size, grid, origin

- W × D × H: {SIZE_W} × {SIZE_D} × {SIZE_H} m (header = part-table bounds = collision box = Done-when bounds).
- Width **{SIZE_W} m** across the grips (x ±0.35); depth **{SIZE_D} m** from the front tyre z -0.86 to the rear tyre z +0.86 (rear reflector z 0.858, fender tails inside the tyres); height **{SIZE_H} m** to the handlebar/grip top. Sheet length ≈ 1.78 m; the game bike contract 0.70 × 1.72 × 1.165 m is kept.
- Origin: ground centre between the tyres, front -Z (+Y up; Blender front +Y). Root node `Bicycle_Root` at scale 1, rotation 0. No road grid footprint (vehicle).
- **Nodes (7):** `Bicycle_Root` (only empty), child meshes `Bicycle_Paint`, `Bicycle_ink`, `wheel_F`, `wheel_R`, `crank_L`, `crank_R`. **2 materials / 6 draws:** `ink` and `mat_bicycle`; 1 draw for paint, 1 for ink, 1 for each wheel and crank mesh, all painted parts use `mat_bicycle`.
- **Animated nodes (game contract `web/game.js` `warnVehicleNodes`):** `wheel_F` (0, 0.34, -0.52) and `wheel_R` (0, 0.34, 0.52) at the hub centres — real wheel meshes (tyre ring, rim ring, hub, 16 spokes each), no wheel empties, no ink on wheels; `crank_L` and `crank_R` both at the bottom bracket (0, 0.27, 0.05) — crank arm + pedal each, rotated together by the game crank group. Node geometry is centred on its origin so it spins around X. Wheel radius 0.34 m (Ø0.68 m), wheelbase 1.04 m. Wheel parts carry no ink hull; the dark tread ring is painted in the tyre tile.
- **Rider seat fit (hard-coded in `web/game.js`):** `GLB_RIDER_OFFSET.bike = [0, 0.39, 0.19]` and `GLB_WHEEL_RADIUS.bike = 0.34`; the saddle top is y 0.977 at z 0.20..0.44 (saddle centre z 0.32) and the saddle rear sits over the seat post at z +0.30; the rider hips sit on the saddle and the hands rest on the bar ends, not on the grips at (±0.33, 1.14, -0.26): the hand bones sit at x -0.471 / +0.528, 0.144 m / 0.198 m outboard of the grips, with depth and height within 1-3 cm. The cause is the game-side rider `BikePedal` clip (hand spacing 0.94-1.06 m) against the 0.70 m bar; the old bike had the same bar, so this is game-side, not a bike defect, and the real-game probe reads `hands_on_grips: false`. No seat/bike code change is needed; the bar and grips stay as they are; the real-game probe checks the rider is seated on the saddle and the wheels/cranks spin.

## Parts (painted meshes: Bicycle_Paint, wheel_F, wheel_R, crank_L, crank_R; one atlas; hull rule in Ink)

{ROWS}

## Ink (all hulled static parts, class thickness 0.014 m)

- **Ink mesh:** `Bicycle_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles/Bike row (bike = 0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m ({clamped} clamped) and ink vertices sourced at or above ground are clamped to y >= 0 ({grounded} grounded); measured max displacement {maxdisp:.4f} m. Inner faces are deleted after Solidify; output has {ink_tris} tris (same as the {n_hull} hull rows).
- **Hull manifest:** {HULL_MANIFEST}
- The {n_wheel} wheel rows (`Tyre_Front/Rear`, `Rim_Front/Rear`, `Hub_Front/Rear`, `Spoke_Front01..16`, `Spoke_Rear01..16`) are separate spinning wheel meshes and the 4 crank rows (`ArmLow`, `PedalLow`, `ArmHigh`, `PedalHigh`) are the crank meshes; they carry **no ink hull** (`Hull` column `wheel` or `detail` under `crank_L`/`crank_R`), so the wheels and cranks spin without a static ink box. `Reflector` and `Stand_Foot_L/R` are `detail` rows (sub-0.032 m thickness); all other rows are `hull`.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are small: max dimension <= 0.20 m and min dimension < 0.032 m.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the {n_hull} hull parts ({ink_tris} tris).
- Painted meshes: `Bicycle_Paint` {t_paint} parts / {t_paint_tris} tris (`mat_bicycle`); `wheel_F` and `wheel_R` 19 parts / {t_wheel_tris} tris each (`mat_bicycle`); `crank_L` and `crank_R` 2 parts / {t_crank_tris} tris each (`mat_bicycle`). Total paint triangles {paint_tris}. All share one 1024 px sRGB atlas (`models/bicycle/bicycle-paint.png`, {atlas_bytes} bytes, {n_tiles} square tiles, used height {used_h} px, 3 clean horizontal value bands per tile, crisp rust chips / seams / tread / tooth marks, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Atlas luma: saved PNG PIL `convert("L")` min {pil_min} (floor 44+), Rec.709 min {rec_min:.2f} (floor 40+), whole-atlas mean Rec.709 {atlas_mean:.2f}, pixels 80-160 {sh_mid:.1%}, < 80 {sh_dark:.1%}, > 160 {sh_bright:.1%}. Darkest tile `{worst_name}` mean {worst_mean:.1f} (floor 80+), p10 {worst_p10:.1f} / p90 {worst_p90:.1f}. No near-black pixels (min Rec.709 >= 40).
- Painted material `mat_bicycle`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Single material name, no `glass`/`taillight` hooks (the sheet has no glass and no lamp).

## Collision and use

- Collision box: {BOUNDS} — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses the bike box/capsule footprint (0.70 × 1.72 m, height 1.165 m) and a single ground contact (tyres and stand feet at y 0.000). Nothing invisible beyond the grips/basket/rack.
- Player use: rideable town bicycle (`bike` type, key `2`), single-speed; `wheel_F`/`wheel_R` spin around local X, `crank_L`/`crank_R` rotate around the bottom bracket (0, 0.27, 0.05) through the game crank group. Also usable as a parked prop (same file). The model uses the game bike hook waiver (6 draws / 2 materials); no game code is edited in this PR; local `web/game.js`, `web/weapons.js` and other stashed edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 1.78 m contradicts the game bike contract 1.72 × 0.70 × 1.165 m; the game numbers are kept (tyres reach z ±0.86; fender arcs stay inside the tyres so the reflector does not push the bounds past 0.86).
- The game requires `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (`web/game.js` bicycleKit / `warnVehicleNodes`), NOT `wheel_FL/FR/RL/RR`; `crank_L`/`crank_R` share the bottom-bracket origin (0, 0.27, 0.05) and rest 180° apart (left arm down, right arm up) so the game crank rotation reads.
- Crank parts sit under `### crank_L` / `### crank_R`, where `wheel` is not a legal Hull value; their arms are 0.022 m bars and the pedals are 0.026 m flat blocks, so they are `detail` rows (no ink) and are not in `HULL_PARTS` or `Bicycle_ink`. They are named `ArmLow`/`PedalLow`/`ArmHigh`/`PedalHigh` (no `_L`/`_R` suffix) because the two arms are 180° apart in the rest pose and the audit mirror rule only applies to `_L`/`_R` pairs.
- Spokes are real geometry (16 per wheel, 0.014 m bars) at the hub flanges x ±0.038 to rim x ±0.030, so they sit outboard of the tyre AABB (x ±0.027) and rim AABB (x ±0.018); fork blades and stays sit outboard at x ±0.064, so no spoke AABB is swallowed by another part's AABB. Each wheel is one spinning mesh with no ink, so the dark tread and steel spokes read at phone size without ink boxes.
- The old wave-1 build painted spokes as stripes on the tyre/hub tiles and used solid slab basket walls (audit 4bf75806, 6/10 FAIL); this rebuild uses solid tyres + rims + hub + 16 real spokes, and an open wire basket cage (frame bars, 24 vertical wires, 16 horizontal hoops, 4 corner posts, bracket + 2 lower stays) with a cream paper parcel, so the cage reads as wire from the side and front.
- The chain guard is on the left side (drive side, x negative) as on the sheet; the chain run, chainring and rear cog sit behind/inside it; `Chain` runs below the guard so it reads. The kickstand is a double-leg centre stand (mount under the BB + two splayed legs + two feet) so the bike stands upright next to a wall, matching the sheet (no lean pose needed).
- No lettering, brand badge, plate or number: the old Head_Badge and cargo bottle-slab are dropped. Mud, rust, taped grips, dented basket and faded paint are paint-only marks in the tiles (no second roughness map, single matte material).
- The sheet palette swatch labels and "SCALE 1:1 • GRID = 0.5 m", "FRONT", "REAR", "SIDE — L" notes are sheet chrome, not geometry or decals.
- Fenders are arc bands of radius 0.350..0.384 m around each wheel; the front arc runs -62°..+58° and the rear arc -58°..+52° (0° = up) so the fender extremes stay inside the tyre z ±0.86 bounds; the rear reflector (z 0.830..0.858) sits on the rear fender tail, poking past the fender AABB so it is not a hidden part.

## Done when

- [ ] Bounds: {BOUNDS}
- [ ] Collision box matches Bounds: {BOUNDS}
- [ ] Budget: paint tris {paint_tris} / cap 4000; ink tris {ink_tris}; total {total_tris} / cap 8000; draws 6 / max 6; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: {n_hull} hull, {n_detail} detail parts ({n_rows} rows); {n_wheel} wheel rows carry no hull (see Ink)
- [ ] Nodes (7): `Bicycle_Root`, `Bicycle_Paint`, `Bicycle_ink`, `wheel_F`, `wheel_R`, `crank_L`, `crank_R`; front -Z; all child nodes are meshes; `wheel_F` (0, 0.34, -0.52), `wheel_R` (0, 0.34, 0.52), `crank_L`/`crank_R` (0, 0.27, 0.05), wheel radius 0.34 m; 2 materials / 6 draws (game bike hook waiver: real wheel meshes, no wheel empties).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class bike passes 11/11; `tools/check_model_spec.py models/specs/bicycle.md` PASS; `models/bicycle/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min {pil_min} >= 44, Rec.709 min {rec_min:.2f} >= 40, whole-atlas mean Rec.709 {atlas_mean:.2f}, 80-160 share {sh_mid:.1%}, <80 share {sh_dark:.1%}, >160 share {sh_bright:.1%} (darkest tile `{worst_name}` {worst_mean:.1f} / p10 {worst_p10:.1f} / p90 {worst_p90:.1f}); clean 3 bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted material roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; materials exactly `ink` + `mat_bicycle`.
- [ ] Renders in `renders/bicycle/`: `bicycle_final_{{front,back,side,three_quarter,night_front}}.png`, probe shots `bicycle_ride_{{side,front_three_quarter,rear_three_quarter,town_pickup}}_390x844.png`, lineup `bicycle_final_in_set_lineup_day_390x844.png` (bicycle beside the pickup, 1:1), probe script/log `bicycle_probe.py` + `bicycle_probe.log`; built live in the open Blender 5.3.1 window on Air12_Lite (MCP, other scenes untouched) and a new scene `Bicycle` added.
- [ ] Real-game proof (`renders/bicycle/bicycle_probe.log`): real `index.html` + `web/game.js`, 390x844 play mode, load screen dismissed (`web/load_screen.js`), key 2 -> `bike`, fetched GLB URL + byte length + SHA-256 of the fetched bytes matches `models/bicycle/bicycle.glb`, node names `wheel_F`/`wheel_R`/`crank_L`/`crank_R` exist, wheels/cranks spin while riding, rider is seated on the saddle with hands resting on the bar ends (0.144 m / 0.198 m outboard of the grips because the game's rider clip is wider than the bar; probe `hands_on_grips: false`), 0 errors; world shot next to a parked pickup.
- [ ] GLB {glb_bytes} bytes, SHA-256 `{glb_sha}`; editable source `models/bicycle/bicycle.blend` ({blend_bytes} bytes, packed atlas, {n_rows} separate parts + ink + root, no wheel empties); builder scripts in `models/bicycle/build/`.
- [ ] Local `web/game.js`, `web/weapons.js` and other stashed edits stay uncommitted; other models untouched.

""".format(
    ROWS=rows_md,
    SIZE_W=fmt(size[0]), SIZE_D=fmt(size[1]), SIZE_H=fmt(size[2]),
    SIZE_W3="%.3f" % size[0], SIZE_D3="%.3f" % size[1], SIZE_H3="%.3f" % size[2],
    BOUNDS=bounds_s,
    n_tiles=drawn_tiles, paint_tris=paint_tris, ink_tris=ink_tris, total_tris=total_tris,
    n_hull=len(hull_names), n_detail=len(detail_names), n_rows=len(L.PARTS), n_wheel=len(wheel_names),
    HULL_MANIFEST=("%d hull, %d detail parts (%d rows). Hull: %s. Detail: %s." % (
        len(hull_names), len(detail_names), len(L.PARTS),
        ", ".join(hull_names), ", ".join(detail_names))),
    t_paint=len(L.MESH_GROUPS["Paint"]), t_paint_tris=mesh_tris("Paint"),
    t_wheel_tris=mesh_tris("wheel_F"), t_crank_tris=mesh_tris("crank_L"),
    SAGE=L.SAGE, SAGE_LT=L.SAGE_LT, SAGE_DK=L.SAGE_DK, STEEL=L.STEEL, STEEL_LT=L.STEEL_LT,
    STEEL_DK=L.STEEL_DK, LEATHER=L.LEATHER, LEATHER_LT=L.LEATHER_LT, LEATHER_DK=L.LEATHER_DK,
    RUBBER=L.RUBBER, CREAM=L.CREAM, PAPER=L.PAPER, REFLECTOR=L.REFLECTOR, RUST=L.RUST,
    atlas_bytes=atlas_bytes, used_h=L.ATLAS_USED_H,
    pil_min=pil_min, rec_min=rec_min, atlas_mean=atlas_mean,
    sh_mid=sh_mid, sh_dark=sh_dark, sh_bright=sh_bright,
    worst_name=worst[3], worst_mean=worst[0], worst_p10=worst[1], worst_p90=worst[2],
    tyre_mean=tyre_mean,
    maxdisp=maxdisp, clamped=clamped, grounded=grounded,
    glb_bytes=glb_bytes, glb_sha=glb_sha, blend_bytes=blend_bytes)

# header size uses 3 decimals like the bounds
text = text.replace("**Size (W × D × H):** %s × %s × %s m" % (fmt(size[0]), fmt(size[1]), fmt(size[2])),
                    "**Size (W × D × H):** %.3f × %.3f × %.3f m" % size)
text = text.replace("W × D × H: %s × %s × %s m (header" % (fmt(size[0]), fmt(size[1]), fmt(size[2])),
                    "W × D × H: %.3f × %.3f × %.3f m (header" % size)

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(text)
print("wrote", OUT, len(text), "bytes", len(text.splitlines()), "lines")
