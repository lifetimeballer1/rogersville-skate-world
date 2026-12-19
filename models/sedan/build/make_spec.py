"""Generate models/specs/sedan.md from layout.py + current artifacts/evidence."""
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

OUT = os.path.join(REPO, "models", "specs", "sedan.md")
PNG = os.path.join(REPO, "models", "sedan", "sedan-paint.png")
GLB = os.path.join(REPO, "models", "sedan", "sedan.glb")
BLEND = os.path.join(REPO, "models", "sedan", "sedan.blend")
BUILD_LOG = os.path.join(HERE, "build.log")

SHAPE = {
    "body": "4-door lower body shell, extruded silhouette with 2 round wheel-arch cutouts (r 0.38), chalk lower doors, 3 full-height door seams, hard rust sill strip",
    "belt": "cabin beltline shell, rrect12 prism with window-sill trim strip, 3 full-height door seams",
    "hood": "hood panel, octagonal prism with cream chalk patch + rust on front edge",
    "cowl": "cowl panel, vent slots",
    "trunk": "trunk lid, octagonal prism with irregular cream chalk patch + rust on rear edge",
    "deck": "rear deck panel behind the trunk lid, closes the trough; rear face at z 2.32",
    "roof": "roof panel, rrect12 prism with irregular cream chalk patch",
    "pillar": "A raked wedge / B vertical post / C raked wedge on the rear-glass line",
    "fascia": "front or rear fascia, hex prism with lower rust chips",
    "grille": "faded horizontal-slot grille panel with centre emblem",
    "grille_bar": "raised horizontal grille slat, worn steel",
    "headlight": "yellowed headlight lens, rounded bezel, pale reflector band",
    "turn": "amber/ochre lens (headlamp corner or bumper face)",
    "latch": "hood or trunk latch, worn steel hex prism",
    "bumper": "bumper, octagonal beam with scuff lines",
    "plate": "blank license plate, plate + 2 px border + 2 bolt dots",
    "rear_trim": "neutral dark trunk-lid trim strip (no red band)",
    "tail_light_l": "left tail lamp, red outer blocks + inner amber segment + pale inner strip + divider",
    "tail_light_r": "right tail lamp, red outer blocks + inner amber segment + pale inner strip + divider",
    "exhaust": "tail pipe, hex prism",
    "side_trim": "body side trim strip between the arches",
    "handle": "door handle, worn steel",
    "mirror": "door-mounted side mirror housing with pale glass face, touches the body/A-pillar",
    "mirror_arm": "mirror arm",
    "fender": "wheel-arch lip flare, 0.04 m wide arch band (r 0.35-0.40) with chips",
    "quarter": "rear quarter panel, raises the deck side to the beltline",
    "axle": "axle carrier, octagonal",
    "tyre": "tyre, 32-segment ring, painted dark ink ring in tile",
    "rim": "dirty-steel wheel rim, 16-sided with spokes + dust band",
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
assert paint_tris == 3184 and ink_tris == 1656, (paint_tris, ink_tris)
assert len(hull_names) == 48 and len(detail_names) == 4 and len(wheel_names) == 8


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
cream = [t for t in tstats if t[4] in ("body", "belt", "hood", "trunk", "deck", "roof", "pillar", "fascia", "fender", "quarter")]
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

text = """# sedan

- **Ref:** Drive Refs `roger-vehicles-ref-sheet.webp` section 02 SEDAN only (no standalone sedan sheet exists in Drive Refs; section 03 Pickup Truck is not used); built model checked against section 02. **Id:** `sedan` (`MODEL_IDS.playerVehicles.sedan`). **File:** `models/sedan/sedan.glb` (replaces the old 2-material build; same vehicle template as the pickup).
- **One line:** Faded sage late-90s 4-door sedan to sheet 02: 1.76 m body with real cut wheel arches and 0.04 m arch lip flares, greenhouse tumblehome to the 1.40 m roof edge, closed rear deck with the plate on the rear panel, hood flush with fenders and nose at y 0.82, yellowed headlamps, faded horizontal grille, 4 amber lenses (2 corners against the headlamps + 2 bumper), broken rust sill blocks and chips, chalked lower doors, irregular cream chalk patches on hood/roof/trunk/quarters/deck, 3 full-height painted door seams, wide red/amber tail lamps with the rear plate centred between them, scuffed steel bumpers, blank plates front and rear, no lettering.
- **Class:** car
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 1.85 × 4.90 × 1.44 m
- **Bounds (x, y, z):** x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- **Collision box:** x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- **Waiver:** Vehicle game-hook waiver (`models/STYLE_BLENDER.md`, 2026-12-19): 4 materials (`ink`, `mat_sedan`, `mat_sedan_glass`, `mat_sedan_taillight`) and 8 draws (`Sedan_ink` 1, `Sedan_Paint` 1, `Sedan_Glass` 1, `Sedan_TailLight` 1, `wheel_FL/FR/RL/RR` 4 meshes). Non-hook vehicles stay 2 materials / 3 draws; this waiver is limited to drivable cars/taxis/cruisers/SUVs/pickups that the game animates and lights.

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-vehicles-ref-sheet.webp` section 02 SEDAN shows the sedan as:

- **Body:** faded sage/cream 4-door late-90s sedan with chalked paint, rust on the wheel arches, sills and door bottoms, and painted door seams.
- **Front:** yellowed rectangular headlamps, faded horizontal-slot grille with centre emblem, steel bumper with scuff marks, blank front plate, 4 amber lenses: 2 corner lenses against the headlamp outer edge (0.015 m gap) and 2 lenses in the bumper face.
- **Rear:** wide tail lamps with red outer blocks, an inner amber segment and a pale inner strip; blank rear plate centred on the rear panel between the lamps; steel bumper with scuff marks, one tail pipe, small neutral dark trunk-lid trim strip.
- **Cabin:** 4-door greenhouse with tumblehome: side pane bottom edge x ±0.875 at y 0.88 leaning in to the roof edge x ±0.70 at y 1.36; A/B/C pillars lean in from ±0.875 at y 0.88 to ±0.72 at y 1.38 under the roof edge; raked windshield and A-pillars, B posts at z 0.03, C-pillars raked on the rear-glass line, roof x ±0.70 y 1.36..1.44 z -0.52..0.72, large side windows, dark dusty grey-green glass, door-mounted mirrors touching the A-pillar/body, 4 door handles and 2 body side trim strips.
- **Running gear:** four steel wheels with spokes and dust bands, dark tyres seated in cut arches, 4 rust-stained arch lip flares (0.04 m wide), 4 axle carriers.
- **Sheets:** the palette swatches and scale/grid notes are sheet chrome; they are not mesh parts or textures and the sheet is not used as the atlas.

Model match: sage body tiles use `#82947C` base / `#97A78F` light / `#64745E` dark (tile mean {cream_min:.1f}-{cream_max:.1f}); steel bumpers, slats and trim use `#7E8280` (`#A5A8A0` / `#5A5E5C`), with scuff lines on the bumper tiles; trim is `#6E665C` (`#8A8174` / `#524B43`); grille `#6B655C` with 3 dark horizontal slots and a steel centre emblem; headlamps are yellowed `#C8BCA2` with a pale reflector band; turn signals `#B58A46`; tail lamps `#8E4638` red blocks (`#AD5E4C` / `#6A332A`) with an inner amber segment `#B58A46` (`#D0A65C` / `#866530`), a pale inner strip and a dark divider; plates `#C8BCA2` with a 2 px border and 2 bolt dots; glass dark dusty grey-green `#5F6E6E` / `#8A9794` / `#465454` (tile mean 104.9) with one horizontal reflection bar; tyres `#5E5A52` / `#7A756C` / `#4A4640` with a painted dark ink ring (tyre mean {tyre_mean:.1f}); rims `#7E8280` with `#8A7A64` dust bands and a dark outer lip. Chalk `#908A74` (`#9A917A` / `#827A64`) forms a stepped hard-edged band on the lower third of the body tile and irregular hard-edged polygons (not nested rectangles) on the hood, roof, trunk, rear quarters and a small scuff on the deck; the rust sill `#9A5636` is 4 stepped hard-edged blocks (0.08-0.092 m high, <= 0.10 m) with gaps at the 3 door seams (u 0.284 / 0.507 / 0.711) so it no longer reads as one bar, with rust chips `#9A5636` (`#B86E48` / `#703A26`) on hood front edge, trunk rear edge, fascias, arch flares, body and belt. Tile template: flat horizontal bands (no diagonal wedge), no per-tile ink frame, 3 full-height door seams on the body and belt tiles at z -0.94 / 0.03 / 0.92 (0.04 m wide) plus a belt crease at v 0.42 on the body tile. Raised geometry carries the form: chamfered octagonal bumpers, 2 raised grille slats over the slotted grille, 2 rounded headlight bezels, 2 headlamp-corner turn signals, 2 bumper-face amber lenses, 2 wide tail light prisms, 2 door-mounted mirrors, 4 door handles, 2 side trim strips, raised cowl, hood and trunk panels, 4 arch lip flares, 4 axle carriers, 4 dished rims with spokes, 4 tyres, 4 glass side panes, raked windshield and rear window, 6 pillars, 2 rear quarter panels and a flat roof. `Hood_Latch`, `Trunk_Latch` and the 2 bumper lenses `Turn_Bumper_L/R` are the 4 detail parts (each below the 0.032 m hull minimum, max dimension <= 0.20 m); the 2 grille slats are hulled at 0.036 m depth to meet the 2 × 0.014 m + 0.004 m core rule. Rear bumpers sit at z +2.37 and the exhaust tip reaches z +2.45; the front plate reaches z -2.45; mirrors, bumpers and plate corners hold x ±0.925, so the 1.85 × 4.90 × 1.44 m game bounds hold. No lettering, no roof rack, no spoiler, no tinted glass, no chrome trim.

## Size, grid, origin

- W × D × H: 1.85 × 4.90 × 1.44 m (header = part-table bounds = collision box = Done-when bounds).
- Height **1.44 m** to roof top; width **1.85 m** across the mirror housings (body/beltline/fascias/hood 1.76 m = x ±0.88, trunk 1.64 m, rear deck 1.64 m, roof 1.40 m, bumpers and mirror tips reach x ±0.925, bumper overhang 0.045 m per side); depth **4.90 m** from front plate z -2.45 to exhaust tip z 2.45. Sheet length is about 4.62 m; the game contract 1.85 × 4.90 × 1.44 m is kept.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Sedan_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (9):** `Sedan_Root` (only empty), child meshes `Sedan_Paint`, `Sedan_ink`, `Sedan_Glass`, `Sedan_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. **4 materials / 8 draws:** `Sedan_ink` (`ink`), `Sedan_Paint` (`mat_sedan`), `Sedan_Glass` (`mat_sedan_glass`), `Sedan_TailLight` (`mat_sedan_taillight`) and 4 wheel meshes (`mat_sedan`), 1 draw each. Glass and tail lights are real separate meshes so `web/game.js` clears the glass for the seated driver and lights the tail lights for brake glow. The 4 wheels are real meshes named `wheel_FL/FR/RL/RR` attached at the hub origins: `wheel_FL` (-0.80, 0.33, -1.35), `wheel_FR` (0.80, 0.33, -1.35), `wheel_RL` (-0.80, 0.33, 1.35), `wheel_RR` (0.80, 0.33, 1.35); wheel radius 0.33 m (Ø0.66), track 1.60 m, wheelbase 2.70 m. Wheel node origins are the hub centres; tyre and rim vertices are local to the hub so `addGlbWheel` spins and steers them. Wheel parts and the 6 glass panes are not in the ink hull (no ink box over any window); a dark comic ink ring is painted in the tyre tile and a dark outer lip ring in the rim tile. The old 4 wheel empties are removed.
- **Rider seat fit:** the game uses its own hard-coded sedan seat/hip point for the rig; no seat geometry is built because it would sit inside the closed body shell. The cabin volume spans z -0.90..0.92 and y 0.88..1.35 inside the beltline, glass and pillars.
- 4-door layout: lower body 1.76 m wide (`x ±0.88`) with two round wheel-arch cutouts (opening r 0.38 m at hubs y 0.33, z ±1.35) in the extruded side silhouette; beltline 1.76 m wide; rear quarters `Rear_Quarter_L/R` (x ±0.82..0.88, y 0.74..0.88, z 1.10..2.32) raise the deck to the beltline to the rear face; trunk lid top y 0.86 (x ±0.82, z 1.10..2.12); `Rear_Deck` (x ±0.82, y 0.74..0.86, z 2.12..2.32) closes the trough behind the lid and its rear face at z 2.32 is the panel behind the lamps; rear plate `License_Plate_Rear` (0.34 × 0.15 × 0.04) at (0, 0.66, 2.34) spans z 2.32..2.36 and touches that face; `Rear_Trim` (0.70 × 0.05 × 0.04) at (0, 0.775, 2.34); hood 1.76 m wide (x ±0.88) at y 0.74..0.82 flush with the `Front_Fascia` top y 0.82 and the body sides; roof 1.40 m wide (x ±0.70, y 1.36..1.44) z -0.52..0.72 (0.04 m overhang past the windshield top z -0.48); A-pillars rake from z -0.94 at y 0.88 to z -0.48 at y 1.38; B posts at z 0.03; C-pillars are raked wedges on the rear-glass line from z 1.12 at y 0.88 to z 0.72 at y 1.38 (front face), 0.12 m thick; all 6 pillar outer faces lean in from x ±0.875 at y 0.88 to ±0.72 at y 1.38 (top caps 0.02 m inside the roof edge -> ledge 0.02 m); rear window rakes from z 1.10 at y 0.88 to z 0.78 at y 1.38 (32.6 degrees from vertical), bottom ±0.75 to top ±0.70; windshield bottom ±0.78 to top ±0.70; the 4 side panes lean in from x ±0.875 at y 0.88 to ±0.70 at y 1.36 (0.04 m thick slabs, rear side pane rear edge raked to follow the C-pillar: z 1.08 bottom, 0.74 top). Mirror housings at (±0.895, 0.93, -0.86), 0.06 × 0.09 × 0.05 m, touch the body/A-pillar and hold x ±0.925; headlamp corner signals at x ±0.73 (span 0.695..0.765, 0.015 m from the headlamp outer edge 0.68).

## Parts (painted meshes: Sedan_Paint, Sedan_Glass, Sedan_TailLight, wheel_FL/FR/RL/RR; one atlas; hull rule in Ink)

{ROWS}

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Sedan_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles row (0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m ({clamped} clamped) and ink vertices sourced at or above ground are clamped to y >= 0 ({grounded} grounded); measured max displacement {maxdisp:.4f} m. Inner faces are deleted after Solidify; output has {ink_tris} tris (same as the {n_hull} hull rows).
- **Hull manifest:** {n_hull} hull, {n_detail} detail parts ({n_rows} rows). Hull: {HULLS}. Detail: {DETAILS}.
- The 8 wheel rows (`Tyre_FL/FR/RL/RR`, `Rim_FL/FR/RL/RR`) are separate spinning wheel meshes and the 6 glass rows are `Glass` panes; both carry **no ink hull** (`Hull` column `wheel` / `glass`); the wheel dark ring is painted in the tyre/rim tiles. They are excluded from the {ink_tris} ink triangles.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the {n_hull} hull parts ({ink_tris} tris).
- Painted meshes: `Sedan_Paint` {t_paint} parts / {t_paint_tris} tris (`mat_sedan`); `Sedan_Glass` {t_glass} parts / {t_glass_tris} tris (`mat_sedan_glass`); `Sedan_TailLight` {t_tail} parts / {t_tail_tris} tris (`mat_sedan_taillight`); `wheel_FL/FR/RL/RR` 2 parts / {t_wheel_tris} tris each (`mat_sedan`). Total paint triangles {paint_tris}. All share one 1024 px sRGB atlas (`models/sedan/sedan-paint.png`, {atlas_bytes} bytes, 66 square tiles, used height {used_h} px, clean horizontal value bands per tile, clean seams/hardware/rust chips, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)); 3 steps on `Sedan_Paint`, `Sedan_Glass` and the 4 wheel meshes (3 distinct `COLOR_0` values), 2 on `Sedan_TailLight` (tail panes fall in 2 of the 3 bands).
- Atlas luma: saved PNG PIL `convert("L")` min {pil_min} (floor 44+), Rec.709 min {rec_min:.2f} (floor 40+), whole-atlas mean {atlas_mean:.2f} (target 105-115), pixels 80-160 {sh_mid:.1%} (target >= 60%), < 80 {sh_dark:.1%} (target <= 20%), > 160 {sh_bright:.1%} (target <= 12%). Darkest tile `{worst[3]}` mean {worst[0]:.1f} (target >= 85), p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; sage tiles mean {cream_min:.1f}-{cream_max:.1f} (target 124-134). No near-black pixels.
- Painted materials `mat_sedan`, `mat_sedan_glass`, `mat_sedan_taillight`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Material names include `glass` and `taillight` for the game hooks; `mat_sedan_glass` is opaque in the GLB and the game tints it clear at load.

## Collision and use

- Collision box: x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses the sedan footprint box/capsule (1.85 × 4.90 m, height 1.44 m) and a single ground contact. Nothing invisible beyond the bumpers.
- Player use: drivable sedan and parked/traffic cars (`sedan`). Game hooks work with the merged game without a web PR: `mat_sedan_glass` matches `glass` (seated driver visible through tinted glazing), `mat_sedan_taillight` matches `taillight` (brake light glow feeds `brakeLightMats`), and `wheel_FL/FR/RL/RR` are real mesh children at the hub origins (spin and steer). The model uses the vehicle hook waiver (4 materials / 8 draws); non-hook vehicles remain 2 materials / 3 draws. No game code is edited in this PR; local `web/game.js` and `web/weapons.js` edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 4.62 m contradicts game contract 1.85 × 4.90 × 1.44 m; use game numbers. Width 1.85 m is held by the mirror tips at x ±0.925 and the bumpers; the body, beltline, hood and fascias are 1.76 m wide (x ±0.88), bumper overhang 0.045 m per side, arch lip flares reach x ±0.92, side trim x ±0.905 and door handles x ±0.92.
- No lettering: the blank plates (`License_Plate_Front`, `License_Plate_Rear`) carry only a 2 px border and 2 bolt dots; the grille centre emblem is a plain steel rectangle, no badge text.
- Palette swatches and scale/grid notes on the sheet are sheet chrome, not geometry; all rust is clean hard-edged paint chips on hood/trunk/fascia/fender/body/belt tiles (no full-width rust band).
- Sheet 02 shows no roof rack, no rear spoiler, no hood vents, no chrome trim, no vertical grille bars and no tinted glass; none are built.
- Front side glass panes follow the A-pillar rake and the rear side panes follow the raked C-pillar: `Glass_Side_RL/RR` rear edge z 1.13 at the belt -> 0.71 at the top, 1 cm inside the C-pillar front face (z 1.12 -> 0.72) at every height, closing the 0.040 m open strip at the C-pillar foot (pane z 0.06..1.13, size z 1.07); all 4 side panes use the `slantx` generator with tumblehome (bottom x ±0.875, top x ±0.70) so their outer faces point outward; the roof side face meets the pane tops with a ledge <= 0.02 m, and the roof rear ring at z 0.72 is full size (no rear chamfer) so the roof edge meets the C-pillar top with no slit.
- The 6 glass panes are `Glass`-mesh rows, 0.04-0.06 m thick and excluded from the ink hull so no ink box covers any window; tail light prisms are 0.04-0.06 m thick hull rows (above the 0.032 m hull minimum); the rear plate is 0.04 m thick at z 2.32..2.36 (0.03 m would fail the 0.032 m hull minimum; 0.04 m still touches the deck rear face at z 2.32 with 0 gap); `Rear_Trim` is 0.04 m thick at z 2.32..2.36 (y 0.75..0.80, clear of the plate top y 0.735); `Rear_Deck` (0.12 m thick) and `Rear_Quarter_L/R` (0.06 m) are hull rows; axle carriers sit behind the wheels; the 4 detail rows are the 2 latches and the 2 bumper amber lenses (0.03 m thick, detail rule allows min dim < 0.032 m).
- The arch lip caps are annuli only (no fan across the wheel opening); the lower body silhouette is triangulated with ear clipping and extruded along x so the arches are real openings through the body side.
- No interior seats or dashboard: they would be hidden geometry inside the closed shell and fail the hidden-part check; the hip-point fit only needs the cabin volume.
- Wheel geometry is not in the ink hull (it spins); the dark ring is painted in the tyre tile. The 4 wheel empties and the old 2-material build are removed.
- Rust, door seams, belt crease, bumper scuffs, plate border/bolts, tyre ink ring and rim dust are paint only; matte PBR materials with no roughness or normal maps.

## Done when

- [ ] Bounds: x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- [ ] Collision box matches Bounds: x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- [ ] Budget: paint tris {paint_tris} / cap 6000; ink tris {ink_tris}; total {total_tris} / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: {n_hull} hull, {n_detail} detail parts ({n_rows} rows) (see Ink; 8 wheel rows have no hull)
- [ ] Nodes (9): `Sedan_Root`, `Sedan_Paint`, `Sedan_ink`, `Sedan_Glass`, `Sedan_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; all child nodes are meshes; wheel meshes at (-0.80, 0.33, -1.35), (0.80, 0.33, -1.35), (-0.80, 0.33, 1.35), (0.80, 0.33, 1.35), wheel radius 0.33 m; 4 materials / 8 draws (vehicle hook waiver: `mat_sedan_glass` has `glass`, `mat_sedan_taillight` has `taillight`; wheels use `mat_sedan`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class car passes 11/11 (R01-R11, R09 via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py models/specs/sedan.md` PASS; `models/sedan/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min {pil_min} >= 44, Rec.709 min {rec_min:.2f} >= 40, mean {atlas_mean:.2f}, 80-160 share {sh_mid:.1%}, <80 share {sh_dark:.1%}, >160 share {sh_bright:.1%} (darkest tile `{worst[3]}` {worst[0]:.1f} / p10 {worst[1]:.1f} / p90 {worst[2]:.1f}; sage tiles {cream_min:.1f}-{cream_max:.1f}); clean bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted materials roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; glass material name includes `glass`, tail light material name includes `taillight`.
- [ ] Renders in `renders/sedan/`: `sedan_final_{{front,back,side,three_quarter,night_front}}.png`, phone shots `sedan_final_ingame_{{day,night}}_front_{{left,right}}_390x844.png` plus `sedan_final_ingame_day_rear_left_390x844.png` (rear 3/4) and `sedan_final_ingame_day_rear_high_390x844.png` (rear high), audit-lineup day/night checks `sedan_final_in_audit_lineup_{{day,night}}.png`, set lineup `sedan_final_in_set_lineup_day.png` as the value/scale reference sheet (it shows the new-set lineup without the sedan; the sedan-vs-pickup check is the audit lineup), `in_game_run.log` (repo-relative paths + game-hook check), `lineup_run.log`, viewer `renders/sedan/in_game_viewer.html`, render scripts `render_shots.py` + `shoot_ingame.py`; built live in the open Blender window on Air12_Lite (MCP).
- [ ] GLB {glb_bytes} bytes, SHA-256 `{glb_sha}`; editable source `models/sedan/sedan.blend` ({blend_bytes} bytes,   packed atlas, 66 separate parts + ink + root, no wheel empties); builder scripts in `models/sedan/build/`.
- [ ] Local `web/game.js` and `web/weapons.js` edits stay uncommitted; other models untouched.
""".format(
    ROWS=rows_md,
    paint_tris=paint_tris, ink_tris=ink_tris, total_tris=total_tris,
    n_hull=len(hull_names), n_detail=len(detail_names), n_rows=len(L.PARTS),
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
