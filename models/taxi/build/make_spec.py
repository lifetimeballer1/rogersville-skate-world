"""Generate models/specs/taxi.md from layout.py + current artifacts/evidence."""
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

OUT = os.path.join(REPO, "models", "specs", "taxi.md")
PNG = os.path.join(REPO, "models", "taxi", "taxi-paint.png")
GLB = os.path.join(REPO, "models", "taxi", "taxi.glb")
BLEND = os.path.join(REPO, "models", "taxi", "taxi.blend")
BUILD_LOG = os.path.join(HERE, "build.log")

SHAPE = {
    "body": "4-door lower body shell, extruded silhouette with 2 round wheel-arch cutouts (r 0.38), yellow with black-and-cream checker band on the top strip, 3 full-height door seams, rust sill blocks",
    "primer_door": "bare grey primer left rear door skin (0.04 m slab on the left side), same checker band at the top aligned with the body, seam edges, rust chips low",
    "belt": "cabin beltline shell, rrect12 prism with window-sill trim strip, 3 full-height door seams",
    "hood": "hood panel, octagonal prism with centre crease and rust on front edge",
    "cowl": "cowl panel, vent slots",
    "trunk": "trunk lid, octagonal prism with rust on rear edge",
    "deck": "rear deck panel behind the trunk lid, closes the trough; rear face at z 2.32 with a small round boot lock above the trim bar",
    "roof": "roof panel, rrect12 prism with 2 clean rust chips",
    "pillar": "A raked wedge / B vertical post / C raked wedge on the rear-glass line",
    "fascia": "front or rear fascia, hex prism with lower rust chips",
    "grille": "faded horizontal-slot grille panel with centre oval steel emblem",
    "grille_bar": "raised horizontal grille slat, worn steel",
    "headlight": "yellowed rectangular headlight lens (two per side, 0.12 m each), rounded bezel, pale reflector band",
    "headlight_div": "dark 0.02 m divider between the two headlight lenses, 0.15 x 0.05 face",
    "turn": "amber/ochre lens (headlamp corner or bumper face)",
    "latch": "hood or trunk latch, worn steel hex prism",
    "bumper": "bumper, octagonal beam with scuff lines",
    "plate": "blank license plate, plate + 2 px border + 2 bolt dots",
    "rear_trim": "neutral dark trunk-lid trim strip",
    "tail_light_l": "left tail lamp, wide red lamp with pale reverse block on the inner end + dark divider",
    "tail_light_r": "right tail lamp, wide red lamp with pale reverse block on the inner end + dark divider",
    "exhaust": "tail pipe, hex prism",
    "side_trim": "black rubber side rub strip between the arches",
    "handle": "black door handle",
    "mirror": "door-mounted side mirror housing with pale glass face, touches the body/A-pillar",
    "mirror_arm": "mirror arm",
    "fender": "wheel-arch lip flare, 0.04 m wide arch band (r 0.35-0.40) with rust chips",
    "quarter": "rear quarter panel, raises the deck side to the beltline",
    "rack": "roof basket rail / cross bar / leg, dark rusty metal with 2 band lines",
    "roof_sign": "blank yellow roof sign box, octagonal prism with crisp inset frame, no lettering",
    "bag": "olive duffel bag on the roof basket, 2 dark straps + steel buckles",
    "case": "grey-tan hard suitcase on the roof basket, seam line + 2 latches",
    "fuel_cap": "round fuel cap on the left rear quarter, octagonal prism, ringed cap tile",
    "axle": "axle carrier, octagonal",
    "tyre": "tyre, 32-segment ring, painted dark ink ring in tile",
    "rim": "dark brown-grey steel wheel rim, 16-sided with spokes + dust band",
    "glass": "raked windshield pane (Glass mesh)",
    "glass_rear": "raked rear window pane (Glass mesh)",
    "glass_side": "side window pane, 0.04 m slab (Glass mesh)",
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
        L.MESH_NODE[mesh], HDR,
        "\n".join(row(L.PART_BY_NAME[n]) for n in L.MESH_GROUPS[mesh])))
rows_md = "\n\n".join(blocks)

paint_tris = sum(p[5] for p in L.PARTS)
ink_tris = sum(p[5] for p in L.PARTS if L.role_of(p) == "hull")
total_tris = paint_tris + ink_tris
hull_names = L.HULL_PARTS
detail_names = L.DETAIL_PARTS
wheel_names = L.WHEEL_PARTS
glass_names = [p[0] for p in L.PARTS if L.role_of(p) == "glass"]
assert paint_tris == 3604 and ink_tris == 2052, (paint_tris, ink_tris)
assert len(hull_names) == 65 and len(detail_names) == 6 and len(glass_names) == 6 and len(wheel_names) == 8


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
cream = [t for t in tstats if t[4] in ("body", "belt", "hood", "trunk", "deck", "roof", "pillar", "fascia",
                                      "fender", "quarter", "primer_door", "roof_sign")]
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

text = """# taxi

- **Ref:** No `roger-taxi*` sheet exists in Drive Refs (`1pbUri2_u2Q5wxWEZjxGklvCPQb1ky965`); the Drive vehicles sheet `roger-vehicles-ref-sheet.webp` has only sections 01 BICYCLE, 02 SEDAN, 03 PICKUP TRUCK. Repo `refs/` has no vehicle sheet. Taxi look is taken from the repo concept sheet `concept_art/vehicles/taxi.jpg` (5 views: front, side-L, rear, side-R, 3/4 front-L); the body shell is the sedan shape from vehicles sheet section 02 SEDAN. **Id:** `taxi` (`MODEL_PACK.taxi` / `MODEL_IDS.playerVehicles.taxi`, `GLB_RIDER_OFFSET.taxi`). **File:** `models/taxi/taxi.glb` (replaces the old 2-material build; same vehicle template as the pickup and sedan).
- **One line:** Faded yellow late-80s Rogersville town cab on the sedan 4-door shell: 1.85 m body with real cut wheel arches and 0.04 m arch lip flares, greenhouse tumblehome to the 1.40 m roof edge, black-and-cream two-row checker band on the top strip of the lower body (full length, aligned across the doors), bare grey primer left rear door skin with the same checker band, black rubber rub strip, black handles and mirrors, round fuel cap on the left rear quarter, dark roof basket on 4 legs with an olive duffel and a grey-tan hard suitcase, blank yellow roof sign box at the front of the basket, yellowed quad headlamps (two 0.12 m lenses per side with a dark 0.02 m divider) with amber corner markers, chrome-framed dark grille with plain oval steel emblem, scuffed grey bumpers, wide red tail lamps with pale reverse blocks near the centre, blank plates, dark brown-grey steel wheels, no lettering.
- **Class:** car
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 1.85 × 4.90 × 1.81 m
- **Bounds (x, y, z):** x -0.925..0.925, y 0.00..1.81, z -2.45..2.45 m
- **Collision box:** x -0.925..0.925, y 0.00..1.81, z -2.45..2.45 m
- **Waiver:** Vehicle game-hook waiver (`models/STYLE_BLENDER.md`, 2026-12-19): 4 materials (`ink`, `mat_taxi`, `mat_taxi_glass`, `mat_taxi_taillight`) and 8 draws (`Taxi_ink` 1, `Taxi_Paint` 1, `Taxi_Glass` 1, `Taxi_TailLight` 1, `wheel_FL/FR/RL/RR` 4 meshes). Non-hook vehicles stay 2 materials / 3 draws; this waiver is limited to drivable cars/taxis/cruisers/SUVs/pickups that the game animates and lights.

## Ref comparison (checked before building)

No `roger-taxi*` sheet and no taxi section in Drive Refs `roger-vehicles-ref-sheet.webp` (bicycle / sedan / pickup only). Repo `concept_art/vehicles/taxi.jpg` shows the yellow cab from 5 views:

- **Front (front view):** quad rectangular headlights (2 per side) with amber outer corner marker, chrome-framed dark grille with a centre oval badge (no text), yellow hood with a centre crease, steel bumper with amber signals and a black-framed blank plate, black mirrors; the blank yellow roof sign box sits at the front of the roof basket.
- **Side-L (left side view):** faded yellow 4-door, black-and-cream two-row checker band under the window sill running the full length from the front wing to the rear quarter; the left rear door is bare grey primer (no yellow), the other three doors yellow; black rub strip mid-door, black handles, painted door gaps, round fuel cap on the left rear quarter, rust/dirt low on the sills and arch lips; dark steel/brown wheels with no bright hubcaps.
- **Rear (rear view):** big rear window, yellow boot with a small round lock on the boot face above the trim bar, wide horizontal red tail lamps with pale reverse blocks near the centre, blank plate between the lamps, grey steel bumper, tow point, exhaust, the cargo visible over the roof: grey-tan suitcase on the left and olive duffel on the right.
- **Side-R (right side view):** all four doors yellow with the same checker band, rub strip, handles, arches and dark wheels.
- **3/4 front-L:** overall shape and stance; roof basket with olive duffel + grey-tan hard suitcase behind the blank yellow roof sign.
- **Sheet inconsistency:** the roof basket and cargo are drawn in the front, rear and 3/4 views but omitted in both side views; the sign and cargo are built (front/rear/3/4 views win). No lettering anywhere on the sheet.

Model match: yellow body tiles use `#A88334` base / `#BD9646` light / `#8C6C2A` dark (body and primer-door tiles slightly brighter `#B08B3A` so the checker band keeps the tile mean in band; tile mean {cream_min:.1f}-{cream_max:.1f}); checker squares are cream `#C6B898` and dark brown `#4C4438` (0.10 m wide × 0.049 m tall bricks, 2 rows, 0.10 m tall band at y 0.64..0.74) aligned to world z on both the body tile and the primer-door tile; primer door `#8A877C` (`#98958A` / `#807D72` on the tile). Steel bumpers, slats and trim use `#7E8280` (`#A5A8A0` / `#5A5E5C`), trim `#6E665C`, rubber rub strip and handles `#5E5A52`, dark rack `#6E665C` with 2 band lines, olive duffel `#8C8567` with 2 dark straps and steel buckles, grey-tan case `#948C7C` with seam line and 2 latches, roof sign blank yellow with crisp inset frame (no lettering), grille `#6B655C` with 3 dark slots and a plain oval steel emblem, headlamps yellowed `#C8BCA2`, turn signals `#B58A46`, tail lamps `#8E4638` red with a pale `#C8BCA2` reverse block on the inner end and a dark divider, plates `#C8BCA2` with 2 px border + 2 bolt dots, glass dark dusty grey-green `#5F6E6E` / `#8A9794` / `#465454` with one horizontal reflection bar, tyres `#5E5A52` with a painted dark ink ring, rims dark brown-grey `#6E6658` (`#8A8272` / `#4E463C`) with dust bands. Rust `#9A5636` (`#B86E48` / `#703A26`) is clean hard-edged chips on sills, arch flares, hood/trunk edges and fascias. Tile template: flat horizontal bands, no per-tile ink frame, 3 full-height door seams on the body and belt tiles at z -0.94 / 0.03 / 0.92 (0.04 m wide), body crease at v 0.455. Raised geometry carries the form: chamfered bumpers, 2 raised grille slats, 4 yellowed headlight lenses (2 per side, 0.12 m each, x ±0.42..0.54 and ±0.56..0.68) with 2 dark 0.02 m dividers between them, 2 corner turn signals, 2 bumper amber lenses, 2 wide tail light prisms, mirrors, 4 handles, 2 rub strips, hood/trunk/cowl panels, 4 arch flares, 4 axle carriers, primer door slab, fuel cap, roof basket (2 rails, 4 cross bars, 4 legs), roof sign, duffel and suitcase.

## Infer note (what was inferred, not on a taxi sheet)

- **Body shell, dimensions, cabin, glass, arches, wheels, bumpers, plates, lamps:** sedan shape from Drive vehicles sheet section 02 SEDAN, kept as-is (game contract 1.85 × 4.90 m; height raised to 1.81 m by the roof sign).
- **From concept_art/vehicles/taxi.jpg:** yellow livery, checker band, grey primer left rear door, black rub strip and handles, blank yellow roof sign, roof basket, olive duffel, grey-tan suitcase, round fuel cap on the left rear quarter, red tail lamps with pale reverse inner blocks, dark steel-brown wheels, quad headlights with amber corner markers, chrome-framed grille with oval emblem (drawn as a flat oval steel disc), blank plates.
- **Inferred by the builder (not shown clearly or not drawn):** exact checker square pitch (0.10 m, 2 rows, one checker row continuity across body and primer door), roof basket dimensions/bar count (2 rails + 4 cross bars + 4 legs), sign box size (0.90 × 0.26 × 0.20 m at the front of the basket), duffel/case sizes and their offsets on the basket, fuel cap diameter (0.15 m) and z position on the left rear quarter, primer door slab extent (0.84 × 0.44 m, between the B and C seams, y 0.30..0.74), tail lamp reverse block size, no rear tow hook geometry (only the bumper/exhaust/plate), the roof sign has no lettering (sheet sign is blank).

## Size, grid, origin

- W × D × H: 1.85 × 4.90 × 1.81 m (header = part-table bounds = collision box = Done-when bounds).
- Height **1.81 m** to the roof sign top (roof 1.44, rack 1.50..1.55, sign 1.55..1.81); width **1.85 m** across the mirror housings and bumpers (body/beltline/fascias/hood 1.76 m = x ±0.88, trunk 1.64 m, rear deck 1.64 m, roof 1.40 m, primer door x -0.915..-0.875, fuel cap x -0.915..-0.875, bumper overhang 0.045 m per side); depth **4.90 m** from front plate z -2.45 to exhaust tip z 2.45.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Taxi_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (9):** `Taxi_Root` (only empty), child meshes `Taxi_Paint`, `Taxi_ink`, `Taxi_Glass`, `Taxi_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. **4 materials / 8 draws:** `Taxi_ink` (`ink`), `Taxi_Paint` (`mat_taxi`), `Taxi_Glass` (`mat_taxi_glass`), `Taxi_TailLight` (`mat_taxi_taillight`) and 4 wheel meshes (`mat_taxi`), 1 draw each. Glass and tail lights are real separate meshes so `web/game.js` clears the glass for the seated driver and lights the tail lights for brake glow. The 4 wheels are real meshes named `wheel_FL/FR/RL/RR` at the hub origins: `wheel_FL` (-0.80, 0.33, -1.35), `wheel_FR` (0.80, 0.33, -1.35), `wheel_RL` (-0.80, 0.33, 1.35), `wheel_RR` (0.80, 0.33, 1.35); wheel radius 0.33 m (Ø0.66), track 1.60 m, wheelbase 2.70 m. Wheel node origins are the hub centres; tyre and rim vertices are local to the hub so `addGlbWheel` spins and steers them. Wheel parts and the 6 glass panes are not in the ink hull (no ink box over any window); a dark comic ink ring is painted in the tyre tile and a dark outer lip ring in the rim tile. The old wheel empties are removed.
- **Rider seat fit:** the game uses its own hard-coded sedan seat/hip point for the rig (`GLB_RIDER_OFFSET.taxi` = car offset); no seat geometry is built because it would sit inside the closed body shell. The cabin volume spans z -0.90..0.92 and y 0.88..1.35 inside the beltline, glass and pillars; the roof rack, sign and cargo sit above the roof at y 1.44..1.81 and do not enter the cabin.
- 4-door layout: lower body 1.76 m wide (`x ±0.88`) with two round wheel-arch cutouts (opening r 0.38 m at hubs y 0.33, z ±1.35); beltline 1.76 m wide; rear quarters `Rear_Quarter_L/R` (x ±0.82..0.88, y 0.74..0.88, z 1.10..2.32); trunk lid top y 0.86; `Rear_Deck` (x ±0.82, y 0.74..0.86, z 2.12..2.32) closes the trough behind the lid; rear plate `License_Plate_Rear` (0.34 × 0.15 × 0.04) at (0, 0.66, 2.34); `Rear_Trim` (0.70 × 0.05 × 0.04) at (0, 0.775, 2.34); hood 1.76 m wide at y 0.74..0.82; roof 1.40 m wide (x ±0.70, y 1.36..1.44) z -0.52..0.72; A-pillars rake from z -0.94 at y 0.88 to z -0.48 at y 1.38; B posts at z 0.03; C-pillars on the rear-glass line from z 1.12 at y 0.88 to z 0.72 at y 1.38; all pillars lean in from x ±0.875 at y 0.88 to ±0.72 at y 1.38; rear window rakes from z 1.10 at y 0.88 to z 0.78 at y 1.38; windshield bottom ±0.78 to top ±0.70; the 4 side panes lean in from x ±0.875 at y 0.88 to ±0.70 at y 1.36 (0.04 m thick slabs, rear side pane `Glass_Side_RL/RR` rear edge raked to follow the C-pillar: z 1.13 bottom, 0.71 top against the C-pillar front face z 1.12 bottom -> 0.72 top, so the pane tucks 1 cm into the pillar at every height and no strip is open at the pillar foot). Mirrors at (±0.895, 0.93, -0.86) hold x ±0.925; headlamp corner signals at x ±0.73; headlight lenses at x ±0.42..0.54 and ±0.56..0.68, divider at x ±0.54..0.56; roof rear ring at z 0.72 is full size (no rear chamfer) so the roof edge meets the C-pillar top with no slit. Taxi parts: `Primer_Door` x -0.915..-0.875, y 0.30..0.74, z 0.06..0.90; `Fuel_Cap` x -0.915..-0.875, y 0.715..0.865, z 1.525..1.675; `Side_Trim_L/R` at y 0.50 (below the checker band); `Door_Handle_*` at y 0.59; rack rails x ±0.62 (0.05 × 0.05 × 1.30) at y 1.50..1.55, z -0.52..0.78; cross bars x ±0.645 (0.04 × 0.05) at z -0.50 / -0.17 / 0.16 / 0.49, y 1.505..1.545; legs at (±0.62, 1.47, -0.46 / 0.72) 0.05 × 0.06 × 0.06 (y 1.44..1.50 touching the roof); `Roof_Sign` x ±0.45, y 1.55..1.81, z -0.48..-0.28; `Cargo_Case` x -0.47..-0.05, y 1.55..1.74, z 0.19..0.49 (left, rear sheet view); `Cargo_Bag` x 0.00..0.50, y 1.55..1.77, z 0.17..0.51 (right, rear sheet view).

## Parts (painted meshes: Taxi_Paint, Taxi_Glass, Taxi_TailLight, wheel_FL/FR/RL/RR; one atlas; hull rule in Ink)

{ROWS}

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Taxi_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles row (0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m ({clamped} clamped) and ink vertices sourced at or above ground are clamped to y >= 0 ({grounded} grounded); measured max displacement {maxdisp:.4f} m. Inner faces are deleted after Solidify; output has {ink_tris} tris (same as the {n_hull} hull rows).
- **Hull manifest:** {n_hull} hull, {n_detail} detail parts ({n_rows} rows). Hull: {HULLS}. Detail: {DETAILS}.
- The 8 wheel rows (`Tyre_FL/FR/RL/RR`, `Rim_FL/FR/RL/RR`) are separate spinning wheel meshes and the 6 glass rows are `Glass` panes; both carry **no ink hull** (`Hull` column `wheel` / `glass`); the wheel dark ring is painted in the tyre/rim tiles. They are excluded from the {ink_tris} ink triangles.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the {n_hull} hull parts ({ink_tris} tris).
- Painted meshes: `Taxi_Paint` {t_paint} parts / {t_paint_tris} tris (`mat_taxi`); `Taxi_Glass` {t_glass} parts / {t_glass_tris} tris (`mat_taxi_glass`); `Taxi_TailLight` {t_tail} parts / {t_tail_tris} tris (`mat_taxi_taillight`); `wheel_FL/FR/RL/RR` 2 parts / {t_wheel_tris} tris each (`mat_taxi`). Total paint triangles {paint_tris}. All share one 1024 px sRGB atlas (`models/taxi/taxi-paint.png`, {atlas_bytes} bytes, {n_tiles} square tiles, used height {used_h} px, clean horizontal value bands per tile, clean seams/hardware/rust chips/checker band/stencil-free sign, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)); 3 steps on `Taxi_Paint`, `Taxi_Glass` and the 4 wheel meshes (3 distinct `COLOR_0` values), 2 on `Taxi_TailLight`. The paint is flat tile per part so the model can be repainted later without changing geometry.
- Atlas luma: saved PNG PIL `convert("L")` min {pil_min} (floor 44+), Rec.709 min {rec_min:.2f} (floor 40+), whole-atlas mean {atlas_mean:.2f} (target 105-115), pixels 80-160 {sh_mid:.1%} (target >= 60%), < 80 {sh_dark:.1%} (target <= 20%), > 160 {sh_bright:.1%} (target <= 12%). Darkest tile `{worst[3]}` mean {worst[0]:.1f} (target >= 85), p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; yellow tiles mean {cream_min:.1f}-{cream_max:.1f} (target 124-134). No near-black pixels.
- Painted materials `mat_taxi`, `mat_taxi_glass`, `mat_taxi_taillight`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Material names include `glass` and `taillight` for the game hooks; `mat_taxi_glass` is opaque in the GLB and the game tints it clear at load.

## Collision and use

- Collision box: x -0.925..0.925, y 0.00..1.81, z -2.45..2.45 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses the `car` footprint box/capsule (1.85 × 4.90 m) and a single ground contact. Nothing invisible beyond the bumpers.
- Player use: drivable taxi (`Shift+Digit2` in `web/game.js`, `extraVeh.Digit2 = 'taxi'`), parked/traffic `taxi` (`CAT_OF.taxi = 'car'`, glass opacity 0.38, `GLB_RIDER_OFFSET.taxi` = car offset). Game hooks work with the merged game without a web PR: `mat_taxi_glass` matches `glass` (seated driver visible through tinted glazing), `mat_taxi_taillight` matches `taillight` (brake light glow feeds `brakeLightMats`), and `wheel_FL/FR/RL/RR` are real mesh children at the hub origins (spin and steer). The model uses the vehicle hook waiver (4 materials / 8 draws); non-hook vehicles remain 2 materials / 3 draws. No game code is edited in this PR.

## Sheet traps

- No taxi sheet in Drive Refs (`roger-vehicles-ref-sheet.webp` = bicycle / sedan / pickup only) and nothing in repo `refs/`; the taxi concept sheet is `concept_art/vehicles/taxi.jpg`. The sedan shape/game contract 1.85 × 4.90 m wins over sheet proportions; height grows from 1.44 to 1.81 m because of the roof sign (roof 1.44, rack 1.50..1.55, sign top 1.81) — `audit_size_m` records 1.85, 4.90, 1.81.
- Sheet inconsistency: the roof basket/cargo are omitted in the side views; they are built because front, rear and 3/4 views show them.
- No lettering: sign is blank yellow with a crisp inset frame; plates carry only a 2 px border and 2 bolt dots; the grille badge is a plain oval steel disc (no badge text); nothing is written on the doors.
- The checker band sits at y 0.64..0.74 on the lower-body top strip (below the beltline/trim and door handles at y 0.59), so it runs unbroken across wings, doors and rear quarters on one tile; the rub strip moved down to y 0.50 and the handles to y 0.59 to clear it. On the `Primer_Door` tile the checker squares are aligned to the same world z grid as the body (0.10 m pitch from z -2.18); the tile edges fall mid-square so the pattern is continuous across the door seams.
- `Primer_Door` (0.04 m thick slab, x -0.915..-0.875) and `Fuel_Cap` (0.04 m thick octagonal prism) are single-sided unpaired parts like `Exhaust`; they stay below the glass panes (top y 0.74 / 0.865 + ink 0.014 < side pane bottom y 0.88).
- The roof basket parts are hull rows (min dim >= 0.04 m); legs touch the roof at y 1.44 and the rails at y 1.50, cross bars touch the rails, the sign touches the rails and the front cross bar, cargo touches the rails (0 gap to <= 0.020 m chain). The sign (44 tris), duffel and case are octagonal prisms (44 tris each, flat caps) so the roof stays inside the 12,000 tri cap.
- The 6 glass panes are `Glass`-mesh rows (0.04-0.06 m thick) excluded from the ink hull so no ink box covers any window; tail light prisms are 0.04-0.06 m thick hull rows; the rear plate and `Rear_Trim` are 0.04 m thick; axle carriers sit behind the wheels; the 6 detail rows are the 2 latches, the 2 bumper amber lenses (0.03 m thick) and the 2 headlight lens dividers (0.02 m wide, 0.15 x 0.05 m face, under the 0.032 m hull minimum).
- The arch lip caps are annuli only (no fan across the wheel opening); the lower body silhouette is triangulated with ear clipping and extruded along x so the arches are real openings through the body side.
- No interior seats or dashboard: they would be hidden geometry inside the closed shell and fail the hidden-part check; the hip-point fit only needs the cabin volume (rack/sign/cargo are outside the cabin, above the roof).
- C-pillar foot: the rear side pane rear edge was extended from z 1.08 / 0.74 to 1.13 at the belt / 0.71 at the top so it sits 1 cm inside the C-pillar front face (z 1.12 / 0.72); the old 0.040 m open strip at the beltline is closed on both sides.
- Quad lamps: the sheet front shows two rectangular lamps per side plus an amber corner marker. Built as `Headlight_In_L/Out_L/In_R/Out_R` (0.12 x 0.15 x 0.05 m each at x ±0.42..0.54 and ±0.56..0.68, y 0.64, z -2.36..-2.31) with a dark 0.02 m `Headlight_Div_L/R` divider at x ±0.54..0.56 between them, and the amber `Turn_Signal_L/R` marker at x ±0.695..0.765.
- Cargo order: the side views of `concept_art/vehicles/taxi.jpg` line the cargo up front/rear, but the rear view shows the grey-tan suitcase on the left and the olive duffel on the right; the model follows the rear view (`Cargo_Case` x -0.47..-0.05, `Cargo_Bag` x 0.00..0.50).
- Boot lock: painted as a small round steel disc on the `Rear_Deck` tile at the rear face (z 2.32) at y ~0.83, above the `Rear_Trim` bar, where it is visible from the back; the trunk tile no longer carries a hidden lock.
- Seat offset vs windshield: `GLB_RIDER_OFFSET.taxi` is the game's car offset; the probe cap check is informational for the car class (shared game-side seat offset for sedan, taxi and police, queued as a separate web change). True numbers measured on the live meshes with a 1 mm filter tolerance (windshield pane y 0.88..1.38, zf -0.94 bottom / -0.48 top, back face -0.88 / -0.42, thick 0.06, 42.6° rake): cap centre (-0.374, 1.341, -0.469) is 0.046 m behind the outer glass face (0.034 m perpendicular), 0.014 m short of the back face (inside the 0.06 m glass thickness); the cap front vertex (z -0.645 at y 1.31) is 0.10 m ahead of the outer face and 0.16 m ahead of the back face (through the glass).
- Wheel geometry is not in the ink hull (it spins); the dark ink ring is painted in the tyre tile; rims are dark brown-grey steel. The 4 wheel empties and the old 2-material build are removed.
- Rust, door seams, crease, checker band, primer, bumper scuffs, plate border/bolts, tyre ink ring and rim dust are paint only; matte PBR materials with no roughness or normal maps.

## Done when

- [ ] Bounds: x -0.925..0.925, y 0.00..1.81, z -2.45..2.45 m
- [ ] Collision box matches Bounds: x -0.925..0.925, y 0.00..1.81, z -2.45..2.45 m
- [ ] Budget: paint tris {paint_tris} / cap 6000; ink tris {ink_tris}; total {total_tris} / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: {n_hull} hull, {n_detail} detail, {n_glass} glass parts ({n_rows} rows) (see Ink; 8 wheel rows have no hull)
- [ ] Nodes (9): `Taxi_Root`, `Taxi_Paint`, `Taxi_ink`, `Taxi_Glass`, `Taxi_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; all child nodes are meshes; wheel meshes at (-0.80, 0.33, -1.35), (0.80, 0.33, -1.35), (-0.80, 0.33, 1.35), (0.80, 0.33, 1.35), wheel radius 0.33 m; 4 materials / 8 draws (vehicle hook waiver: `mat_taxi_glass` has `glass`, `mat_taxi_taillight` has `taillight`; wheels use `mat_taxi`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class car passes 11/11 (R01-R11, R09 via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py models/specs/taxi.md` PASS; `models/taxi/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min {pil_min} >= 44, Rec.709 min {rec_min:.2f} >= 40, mean {atlas_mean:.2f}, 80-160 share {sh_mid:.1%}, <80 share {sh_dark:.1%}, >160 share {sh_bright:.1%} (darkest tile `{worst[3]}` {worst[0]:.1f} / p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; yellow tiles {cream_min:.1f}-{cream_max:.1f}); clean bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted materials roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; glass material name includes `glass`, tail light material name includes `taillight`.
- [ ] Renders in `renders/taxi/`: `taxi_final_{{front,back,side,side_left,three_quarter,night_front}}.png` (`side` = right side +x, `side_left` = lit left side with the primer rear door and fuel cap), phone probe shots `taxi_glass_{{front,side,side_sun,side_left,rear}}_390x844.png`, before-fix copies in `renders/taxi/before_fix/` + `taxi_glass_probe.log` at 390x844, day lineup `taxi_final_in_set_lineup_day_390x844.png` next to pickup, sedan, suv and trail-suv (`shoot_lineup.py`, `shoot_lineup.log`); built live in the open Blender window on Air12_Lite (MCP); `audit_live.py` writes `models/taxi/build/audit.log`.
- [ ] GLB {glb_bytes} bytes, SHA-256 `{glb_sha}`; editable source `models/taxi/taxi.blend` ({blend_bytes} bytes, packed atlas, {n_rows} separate parts + ink + root, no wheel empties); builder scripts in `models/taxi/build/`.
- [ ] Local `web/game.js` and `web/weapons.js` edits stay uncommitted; other models untouched.

## Skills used

- **create-game-assets** — style guide and palette discipline, per-part tri/atlas budgets, hull/detail rules, GLB/atlas traps (no lettering, no near-black, clean tiles, real glass meshes).
- **gamedev-craft-visual-readability** — checker band and value separation under the window line, muted yellow read next to the pickup/sedan/suv/trail-suv palette, black handles/rub strip/secondary marks for silhouette read, blank sign as a clean shape.
- **pstack-agent-direction** — plan before code, spec first, proof by running (precheck, live audit, game probe, lineup render), plain report.
""".format(
    ROWS=rows_md,
    paint_tris=paint_tris, ink_tris=ink_tris, total_tris=total_tris,
    n_hull=len(hull_names), n_detail=len(detail_names), n_glass=len(glass_names), n_rows=len(L.PARTS),
    HULLS=", ".join(hull_names), DETAILS=", ".join(detail_names),
    t_paint=len(L.MESH_GROUPS["Paint"]), t_paint_tris=mesh_tris("Paint"),
    t_glass=len(L.MESH_GROUPS["Glass"]), t_glass_tris=mesh_tris("Glass"),
    t_tail=len(L.MESH_GROUPS["TailLight"]), t_tail_tris=mesh_tris("TailLight"),
    t_wheel_tris=mesh_tris("wheel_FL"),
    atlas_bytes=atlas_bytes, used_h=L.ATLAS_USED_H, n_tiles=len(L.PARTS),
    pil_min=pil_min, rec_min=rec_min, atlas_mean=atlas_mean,
    sh_mid=sh_mid, sh_dark=sh_dark, sh_bright=sh_bright,
    worst=worst, cream_min=min(t[0] for t in cream), cream_max=max(t[0] for t in cream),
    maxdisp=maxdisp, clamped=clamped, grounded=grounded,
    glb_bytes=glb_bytes, glb_sha=glb_sha, blend_bytes=blend_bytes)

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(text)
print("wrote", OUT, len(text), "bytes", len(text.splitlines()), "lines")
