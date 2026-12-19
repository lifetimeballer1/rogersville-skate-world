"""Generate models/specs/pickup.md from layout.py + current artifacts/evidence."""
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

OUT = os.path.join(REPO, "models", "specs", "pickup.md")
PNG = os.path.join(REPO, "models", "pickup", "pickup-paint.png")
GLB = os.path.join(REPO, "models", "pickup", "pickup.glb")
BLEND = os.path.join(REPO, "models", "pickup", "pickup.blend")
BUILD_LOG = os.path.join(HERE, "build.log")

SHAPE = {
    "body": "body shell, chamfered prism with painted door seam + crease",
    "bed_floor": "plain bed floor, bevelled, 5 board joints",
    "bed_side": "plain steel bed side panel, chamfered",
    "bed_lip": "plain steel top lip, cream with wood-worn strip",
    "bed_plank": "raised pale grey-brown floor plank",
    "tailgate": "tailgate, chamfered",
    "latch": "tailgate latch / hood latch, hex prism",
    "valance": "rear valance, chamfered",
    "bumper": "bumper, octagonal beam",
    "tail_light": "rear tail light prism, brick + ochre",
    "plate": "blank license plate, plate + 2 px border",
    "hood": "hood panel, chamfered",
    "cowl": "cowl panel",
    "fascia": "front fascia, chamfered",
    "grille": "grille panel, chamfered",
    "grille_bar": "horizontal grille slat",
    "headlight": "headlight bezel, rounded box",
    "turn": "amber/ochre lens",
    "roof": "cab roof, chamfered, no overhang",
    "cab_back": "rear cab window frame panel (window opening), octagonal",
    "cab_side": "lower cab door panel (window opening above) with painted door seam + crease",
    "pillar": "raked A pillar wedge",
    "glass": "raked windshield pane (Glass mesh)",
    "glass_rear": "rear cab window pane in the Cab_Back frame opening (Glass mesh)",
    "glass_side": "large side window pane 0.59 m tall (Glass mesh)",
    "handle": "door handle",
    "mirror": "rectangular mirror housing",
    "mirror_arm": "mirror arm",
    "side_trim": "bed side trim strip",
    "belt_trim": "thin cab belt trim strip",
    "side_marker": "side marker lens",
    "fender": "fender flare, arch",
    "axle": "axle carrier, octagonal",
    "tyre": "tyre, 36-segment ring, dark ink ring in tile",
    "rim": "dirty-steel wheel rim, 16-sided with spokes",
    "mudflap": "mudflap",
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
glass_names = L.GLASS_PARTS
assert paint_tris == 3900 and ink_tris == 2260, (paint_tris, ink_tris)
assert len(hull_names) == 62 and len(detail_names) == 3 and len(glass_names) == 4 and len(wheel_names) == 8
assert not any(n in hull_names for n in glass_names), glass_names


def mesh_tris(mesh):
    return sum(L.PART_BY_NAME[n][5] for n in L.MESH_GROUPS[mesh])


# --- dynamic evidence -------------------------------------------------------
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
    style = L.PART_BY_NAME[name][7].get("style", "body")
    tstats.append((float(t.mean()), float(np.percentile(t, 10)), float(np.percentile(t, 90)), name, style))
tstats.sort()
worst = tstats[0]
cream = [t for t in tstats if t[4] in ("body", "cab_side", "bed_side", "tailgate", "front_clip",
                                      "fascia", "hood", "fender", "cab_back", "roof", "pillar")]
atlas_bytes = os.path.getsize(PNG)

if os.path.exists(GLB):
    glb_bytes = os.path.getsize(GLB)
    glb_sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest()
else:
    glb_bytes, glb_sha = 0, "PENDING"
blend_bytes = os.path.getsize(BLEND) if os.path.exists(BLEND) else 0
maxdisp, clamped, grounded = 0.035, 0, 0
if os.path.exists(BUILD_LOG):
    m = re.search(r"INK src_verts=\d+ src_tris=\d+ -> verts=\d+ tris=\d+ maxdisp=([0-9.]+) clamped=(\d+) grounded=(\d+) dropped_inner=(\d+)",
                  open(BUILD_LOG, encoding="utf-8").read())
    if m:
        maxdisp, clamped, grounded = float(m.group(1)), int(m.group(2)), int(m.group(3))

text = """# pickup

- **Ref:** Drive Refs `roger-vehicles-ref-sheet.webp` section 03 Pickup Truck plus `roger-pickup-trucks-ref-sheet.webp` (variant palette and weathering guide; no variant sheet is cited for truck 03, so the build follows section 03 and the shared palette only); built model checked against both sheets. **Id:** `pickup` (`MODEL_IDS.playerVehicles.pickup = 'pickup'`, `MODEL_IDS.parkedCars.truck = 'pickup'`). **File:** `models/pickup/pickup.glb` (replaces the old 15-material build; template for the other 10 old vehicles).
- **One line:** Faded cream single-cab, long-bed work pickup to sheet 03: plain steel bed with one plain top lip, horizontal-slat grille, raked windshield, large dusty grey-green glass, rust chips on hood/door/arch/tailgate, dirty-steel wheels, amber bumper signals, blank plate, no lettering.
- **Class:** car
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 2.02 × 5.90 × 1.90 m
- **Bounds (x, y, z):** x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- **Collision box:** x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- **Waiver:** Vehicle game-hook waiver (`models/STYLE_BLENDER.md`, 2026-12-19): 4 materials (`ink`, `mat_pickup`, `mat_pickup_glass`, `mat_pickup_taillight`) and 8 draws (`Pickup_ink` 1, `Pickup_Paint` 1, `Pickup_Glass` 1, `Pickup_TailLight` 1, `wheel_FL/FR/RL/RR` 4 meshes). Non-hook vehicles stay 2 materials / 3 draws; this waiver is limited to drivable cars/taxis/cruisers/SUVs/pickups that the game animates and lights.

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-vehicles-ref-sheet.webp` section 03 Pickup Truck and `roger-pickup-trucks-ref-sheet.webp` show the pickup as:

- **Body:** faded cream square-body single-cab work truck; heavy rust chips on the hood front edge, door bottoms, arch lips and tailgate lower edge; the sheet door graphic reads `ROGERSVILLE HARDWARE & FEED` (text is omitted per the no-lettering rule).
- **Bed:** plain steel long bed with one worn top lip, no timber stake posts, no timber side rails and no steel tailgate band; pale grey-brown weathered floor planks; tailgate with latch only.
- **Front:** horizontal-slat grille (three raised steel slats), no vertical bars; plain steel bumper with amber lenses in the bumper face, no bumper guards; no hood ridge and no hood vents; rectangular-ish headlight bezels with cream lenses and one pale reflector band, no blue stripes; two small ochre turn signals; blank rear plate with `ROGERSVILLE RQ` text dropped per the no-lettering rule.
- **Cab:** raked windshield and A-pillars (0.24 m top setback), roof 1.60 × 0.08 × 1.26 m with no overhang, large 0.59 m tall side glass, dusty grey-green glass, thin belt trim, rectangular mirrors with a pale glass face, small door handles.
- **Running gear:** four dirty-steel wheels with spokes and ochre-rust dust bands, dark tyres with an ink ring, rust-stained fender flares, small ochre side markers, mudflaps behind the wheels, axle carriers tied into the lower body.
- **Sheets:** both sheets carry palette swatches, a weathering guide and a `SCALE 1:1 • GRID = 0.5m` note as sheet chrome; they are not mesh parts or textures.

Model match: cream body tiles use `#9D9278` base / `#B0A488` light / `#786D57` dark (tile mean {cream_min:.1f}-{cream_max:.1f}); bed floor and raised planks use pale grey-brown `#8A7C66` / `#A79A82` / `#6C604E`; bed lip is cream with a `#8B6E4E` wood-worn top strip; bumpers, grille slats and trim use worn steel `#7E8280`; dirty-steel rims add `#8A7A64` dust bands; rubber is lifted to `#5E5A52` / `#7A756C` / `#4A4640` (tyre mean {tyre_mean:.1f}, mudflap mean {worst[0]:.1f}); trim is `#6E665C` / `#8A8174` / `#524B43`; grille `#6B655C`; glass is dusty grey-green `#7C8A88` / `#A6B1AA` / `#5F6E6E`; signals are ochre `#B58A46`; tail lights are brick `#8E4638` upper 2/3 and ochre lower 1/3; plates are `#C8BCA2` with a 2 px border and two corner bolt dots only; rust chips `#9A5636` sit on hood front edge, door bottoms, front clip, arch lips, bed side and tailgate lower edge as separate hard-edged chips (no full-width rust band). Tile template: flat horizontal bands (no diagonal wedge), no per-tile ink frame, door seam at u 0.34 (0.04 wide) plus crease at v 0.42 on body/cab_side tiles. Raised geometry carries the form: chamfered bumpers, 3 horizontal grille slats, 2 rounded headlight bezels, 2 turn signals + 2 amber bumper signals, 2 tail light prisms, 2 mirrors on arms, 2 door handles, 2 side trim strips, 2 thin belt trims, 2 plain bed lip bars, 3 raised bed planks, 4 fender flares, 4 axle carriers, 4 dirty-steel rims with spokes, 4 tyres, 4 mudflaps and 2 side markers. `Hood_Latch` and `Bumper_Signal_L/R` are the 3 detail parts (each below the 0.032 m hull minimum, max dimension <= 0.20 m); the 3 horizontal grille slats are hulled at 0.036 m depth (vs the 0.03 sketch) and belt trims at 0.036 m thickness (vs 0.03) to meet the 2 × 0.014 m + 0.004 m core rule. Bumper front sits at z -2.87 with the amber lenses reaching z -2.95, and mirrors sit at x ±0.93, so the 5.90 × 2.02 × 1.90 m game bounds hold. No timber bed, bumper guards, hood ridge, hood vents, roof rack or cargo remain (none are on sheet 03).

## Size, grid, origin

- W × D × H: 2.02 × 5.90 × 1.90 m (header = part-table bounds = collision box = Done-when bounds).
- Height **1.90 m** to cab roof top; width **2.02 m** across mirrors; depth **5.90 m** from front amber bumper lenses z -2.95 to rear bumper z 2.95. Sheet length is about 5.08 m; the game contract 5.90 × 2.02 × 1.90 m is kept.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Pickup_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (9):** `Pickup_Root` (only empty), child meshes `Pickup_Paint`, `Pickup_ink`, `Pickup_Glass`, `Pickup_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. **4 materials / 8 draws:** `Pickup_ink` (`ink`), `Pickup_Paint` (`mat_pickup`), `Pickup_Glass` (`mat_pickup_glass`), `Pickup_TailLight` (`mat_pickup_taillight`) and 4 wheel meshes (`mat_pickup`), 1 draw each. Glass and tail lights are real separate meshes so `web/game.js` clears the glass for the seated driver and lights the tail lights for brake glow. The 4 wheels are real meshes named `wheel_FL/FR/RL/RR` attached at the hub origins: `wheel_FL` (-0.83, 0.40, -1.78), `wheel_FR` (0.83, 0.40, -1.78), `wheel_RL` (-0.83, 0.40, 1.82), `wheel_RR` (0.83, 0.40, 1.82); wheel radius 0.40 m (Ø0.80), track 1.66 m, wheelbase 3.60 m. Wheel node origins are the hub centres; tyre and rim vertices are local to the hub so `addGlbWheel` spins and steers them. Wheel parts are not in the ink hull; a dark comic ink ring is painted in the tyre tile and a dark outer lip ring in the rim tile. The old 4 wheel empties are removed.
- **Rider seat fit (hard-coded in `web/game.js`):** driver hip point (-0.38, 0.78, -1.03); seat cushion top y 0.76 m at z -1.03, driver x -0.38 (left-hand drive). No seat geometry is built because it would sit inside the closed body shell.
- Single-cab long-bed layout: lower body 1.56 m wide (`x ±0.78`); cab side panels reach x ±0.84; roof and cab back are 1.60 m wide; fender flares reach x ±1.01; bumpers are 1.94 m wide; cab roof top is 1.90 m.

## Parts (painted meshes: Pickup_Paint, Pickup_Glass, Pickup_TailLight, wheel_FL/FR/RL/RR; one atlas; hull rule in Ink)

{ROWS}

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Pickup_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles row (0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m ({clamped} clamped) and ink vertices sourced at or above ground are clamped to y >= 0 ({grounded} grounded); measured max displacement {maxdisp:.4f} m. Inner faces are deleted after Solidify; output has {ink_tris} tris (same as the {n_hull} hull rows).
- **Hull manifest:** {n_hull} hull, {n_detail} detail parts ({n_rows} rows). Hull: {HULLS}. Detail: {DETAILS}.
- The 8 wheel rows (`Tyre_FL/FR/RL/RR`, `Rim_FL/FR/RR/RL`) are separate spinning wheel meshes and the {n_glass} glass rows (`Windshield`, `Glass_Rear`, `Glass_Side_L`, `Glass_Side_R`) are `Pickup_Glass` panes; both carry **no ink hull** (`Hull` column `wheel` / `glass`), so no ink box covers any window. The cab back is four hull frame parts (`Cab_Back_Lower`, `Cab_Back_Top`, `Cab_Back_L`, `Cab_Back_R`) around a real 1.30 x 0.34 m rear window opening (x ±0.65, y 1.37..1.71); `Glass_Rear` sits in that opening at z -0.35..-0.29 (0.03 m proud of the frame rear face), so the pane reads as a window from the back. Each glass row matches exactly one welded GLB glass pane (AABB ±0.03 m, equal Tris). The wheel dark ring is painted in the tyre/rim tiles. They are excluded from the {ink_tris} ink triangles.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the {n_hull} hull parts ({ink_tris} tris).
- Painted meshes: `Pickup_Paint` {t_paint} parts / {t_paint_tris} tris (`mat_pickup`); `Pickup_Glass` {t_glass} parts / {t_glass_tris} tris (`mat_pickup_glass`); `Pickup_TailLight` {t_tail} parts / {t_tail_tris} tris (`mat_pickup_taillight`); `wheel_FL/FR/RL/RR` 2 parts / {t_wheel_tris} tris each (`mat_pickup`). Total paint triangles {paint_tris}. All share one 1024 px sRGB atlas (`models/pickup/pickup-paint.png`, {atlas_bytes} bytes, {n_tiles} square tiles, used height {used_h} px, 3 clean horizontal value bands per tile, clean seams/hardware/rust chips, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)) (3 steps on the body and wheel meshes; glass and tail light panes fall in 2 of the 3 bands).
- Atlas luma: saved PNG PIL `convert("L")` min {pil_min} (floor 44+), Rec.709 min {rec_min:.2f} (floor 40+), whole-atlas mean {atlas_mean:.2f} (target 105-115), pixels 80-160 {sh_mid:.1%} (target >= 60%), < 80 {sh_dark:.1%} (target <= 20%), > 160 {sh_bright:.1%} (target <= 12%). Darkest tile `{worst[3]}` mean {worst[0]:.1f} (target >= 85), p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; cream tiles mean {cream_min:.1f}-{cream_max:.1f} (target 124-134). No near-black pixels.
- Painted materials `mat_pickup`, `mat_pickup_glass`, `mat_pickup_taillight`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Material names include `glass` and `taillight` for the game hooks; `mat_pickup_glass` is opaque in the GLB and the game sets its opacity to 0.38 in `web/game.js` at load.

## Collision and use

- Collision box: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses `rigs.truck` box/capsule footprint (2.02 × 5.90 m, height 1.90 m) and a single ground contact. Nothing invisible beyond the bumpers.
- Player use: drivable work pickup (`pickup` type) and parked cars (`parkedCars.truck`). Game hooks work with the merged game without a web PR: `mat_pickup_glass` matches `glass` (seated driver visible through tinted glazing), `mat_pickup_taillight` matches `taillight` (brake light glow feeds `brakeLightMats`), and `wheel_FL/FR/RL/RR` are real mesh children at the hub origins (spin and steer). The model uses the vehicle hook waiver (4 materials / 8 draws); non-hook vehicles remain 2 materials / 3 draws. No game code is edited in this PR; local `web/game.js` and `web/weapons.js` edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 5.08 m contradicts game contract 5.90 × 2.02 × 1.90 m; use game numbers. Front bumper sits at z -2.87 with amber lenses reaching z -2.95; mirror centres at x ±0.93 (0.16 wide) hold width 2.02 m.
- \"ROGERSVILLE HARDWARE & FEED\" door graphic and \"ROGERSVILLE RQ\" plate text are omitted: no lettering allowed; `License_Plate` carries only a 2 px border and two corner bolt dots.
- Weathering guide, material swatches and \"SCALE 1:1 • GRID = 0.5m\" are sheet chrome, not geometry; all rust is clean hard-edged paint chips on hood/front-clip/fender/door/bed-side/tailgate tiles (no full-width rust band).
- Sheet 03 does not show timber stake posts, timber side rails, a steel tailgate band, vertical grille bars, bumper guards, a hood ridge or hood vents; all are deleted (no variant sheet is cited).
- Horizontal grille slats are 0.036 m deep (vs the 0.03 sketch) and belt trims 0.036 m thick (vs 0.03) to pass the hull rule (min 0.032 m); they are hulled, not detail rows.
- Body shell is 1.56 m wide (`x ±0.78`); wheels sit outside it at x ±0.59..1.00 and are tied in by axle carriers; fender flares reach x ±1.01 over the tyres.
- No interior seats: they would be hidden geometry inside the closed shell and fail the hidden-part check; the hip-point fit only needs the cab volume.
- Glass panes (`Windshield`, `Glass_Rear`, `Glass_Side_L/R`) are `Pickup_Glass` rows excluded from the ink hull; the rear window is a real opening between the four `Cab_Back_*` hull frame parts with `Glass_Rear` set into it (z -0.35..-0.29), so no ink box covers any window from the front, side or rear; tail light prisms are 0.04-0.06 m thick hull rows (above the 0.032 m hull minimum); hub/rim geometry protrudes past the tyres (not hidden inside the tyre AABB); only the 3 small latch/amber-signal rows are detail rows.
- Wheel geometry is not in the ink hull (it spins); the dark ring is painted in the tyre tile. The 4 wheel empties and the old fused-wheels/2-material waiver are removed.
- Rust, door seams, body crease, wood joints, plate border/bolts, tyre ink ring and rim dust are paint only; matte PBR materials with no roughness or normal maps.

## Done when

- [ ] Bounds: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- [ ] Collision box matches Bounds: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- [ ] Budget: paint tris {paint_tris} / cap 6000; ink tris {ink_tris}; total {total_tris} / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: {n_hull} hull, {n_detail} detail, {n_glass} glass parts ({n_rows} rows) (see Ink; 8 wheel rows have no hull)
- [ ] Nodes (9): `Pickup_Root`, `Pickup_Paint`, `Pickup_ink`, `Pickup_Glass`, `Pickup_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; all child nodes are meshes; wheel meshes at (-0.83, 0.40, -1.78), (0.83, 0.40, -1.78), (-0.83, 0.40, 1.82), (0.83, 0.40, 1.82), wheel radius 0.40 m; 4 materials / 8 draws (vehicle hook waiver: `mat_pickup_glass` has `glass`, `mat_pickup_taillight` has `taillight`; wheels use `mat_pickup`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class car passes 11/11 (R01-R11, R09 via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py models/specs/pickup.md` PASS; `models/pickup/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert(\"L\")` min {pil_min} >= 44, Rec.709 min {rec_min:.2f} >= 40, mean {atlas_mean:.2f}, 80-160 share {sh_mid:.1%}, <80 share {sh_dark:.1%}, >160 share {sh_bright:.1%} (darkest tile `{worst[3]}` {worst[0]:.1f} / p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; cream tiles {cream_min:.1f}-{cream_max:.1f}); clean 3 bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted materials roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; glass material name includes `glass`, tail light material name includes `taillight`.
- [ ] Renders in `renders/pickup/`: `pickup_final_{{front,back,side,three_quarter,night_front}}.png`, phone shots `pickup_final_ingame_{{day,night}}_front_{{left,right}}_390x844.png`, audit-lineup day/night checks `pickup_final_in_audit_lineup_{{day,night}}.png`, set lineup `pickup_final_in_set_lineup_day.png` beside new buildings/props/raiders, `in_game_run.log` (repo-relative paths + game-hook check), viewer `renders/pickup/in_game_viewer.html`, render scripts `render_shots.py` + `shoot_ingame.py`; built live in the open Blender window on Air12_Lite (MCP).
- [ ] GLB {glb_bytes} bytes, SHA-256 `{glb_sha}`; editable source `models/pickup/pickup.blend` ({blend_bytes} bytes, packed atlas, {n_rows} separate parts + ink + root, no wheel empties); builder scripts in `models/pickup/build/`.
- [ ] Local `web/game.js` and `web/weapons.js` edits stay uncommitted; other models untouched.
""".format(
    ROWS=rows_md,
    n_tiles=len(L.PARTS),
    paint_tris=paint_tris, ink_tris=ink_tris, total_tris=total_tris,
    n_hull=len(hull_names), n_detail=len(detail_names), n_glass=len(glass_names), n_rows=len(L.PARTS),
    HULLS=", ".join(hull_names), DETAILS=", ".join(detail_names),
    t_paint=len(L.MESH_GROUPS["Paint"]), t_paint_tris=mesh_tris("Paint"),
    t_glass=len(L.MESH_GROUPS["Glass"]), t_glass_tris=mesh_tris("Glass"),
    t_tail=len(L.MESH_GROUPS["TailLight"]), t_tail_tris=mesh_tris("TailLight"),
    t_wheel_tris=mesh_tris("wheel_FL"),
    atlas_bytes=atlas_bytes, used_h=L.ATLAS_USED_H,
    pil_min=pil_min, rec_min=rec_min, atlas_mean=atlas_mean,
    sh_mid=sh_mid, sh_dark=sh_dark, sh_bright=sh_bright,
    worst=worst, cream_min=min(t[0] for t in cream), cream_max=max(t[0] for t in cream),
    tyre_mean=tstats[[t[3] for t in tstats].index("Tyre_FL")][0],
    maxdisp=maxdisp, clamped=clamped, grounded=grounded,
    glb_bytes=glb_bytes, glb_sha=glb_sha, blend_bytes=blend_bytes)

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(text)
print("wrote", OUT, len(text), "bytes", len(text.splitlines()), "lines")
