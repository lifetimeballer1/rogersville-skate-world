"""Generate models/specs/pickup.md from layout.py + fixed evidence values."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(REPO, "models", "specs", "pickup.md")

SHAPE = {
    "body": "body shell, chamfered prism",
    "bed_floor": "bed floor, bevelled",
    "bed_side": "bed side panel, chamfered",
    "bed_rail": "timber bed rail, chamfered",
    "bed_plank": "raised bed floor plank",
    "bed_post": "timber bed stake post",
    "tailgate": "tailgate, chamfered",
    "latch": "tailgate latch, hex prism",
    "steel_band": "steel tailgate band",
    "valance": "rear valance, chamfered",
    "bumper": "bumper, octagonal beam",
    "tail_light": "rear tail light lens, octagonal",
    "plate": "blank license plate",
    "hood": "hood panel, chamfered",
    "hood_ridge": "raised hood ridge",
    "vent": "hood vent slat (detail)",
    "latch_detail": "hood latch (detail)",
    "cowl": "cowl panel",
    "fascia": "front fascia, chamfered",
    "grille": "grille panel, chamfered",
    "grille_bar": "raised grille bar (detail)",
    "headlight": "headlight bezel, octagonal",
    "turn": "front turn signal lens",
    "bumper_guard": "bumper guard",
    "roof": "cab roof, chamfered",
    "cab_back": "cab back panel, octagonal",
    "cab_side": "cab side panel, chamfered",
    "pillar": "A pillar, chamfered",
    "glass": "windshield pane (opaque paint)",
    "glass_rear": "rear cab window pane (opaque paint)",
    "glass_side": "side window pane (opaque paint)",
    "handle": "door handle",
    "mirror": "mirror housing, bevelled",
    "mirror_arm": "mirror arm",
    "side_trim": "bed side trim strip",
    "belt_trim": "cab belt trim strip",
    "side_marker": "side marker lens",
    "fender": "fender flare, arch",
    "axle": "axle carrier, octagonal",
    "tyre": "tyre, 18-sided ring",
    "rim": "steel wheel rim, 10-sided",
    "mudflap": "mudflap",
}


def fmt(v):
    s = ("%.4f" % float(v)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def row(p):
    name, size, pos, color, tris = p[0], p[2], p[3], p[4], p[5]
    style = p[7].get("style", "")
    shape = SHAPE.get(style, style or p[6])
    if p[7].get("detail", False):
        hull = "detail"
    else:
        hull = "hull"
    return "| %s | %s | %s × %s × %s | %s, %s, %s | #%s | %d | %s |" % (
        name, shape, fmt(size[0]), fmt(size[1]), fmt(size[2]),
        fmt(pos[0]), fmt(pos[1]), fmt(pos[2]), color, tris, hull)


rows = [row(p) for p in L.PARTS]
paint_tris = sum(p[5] for p in L.PARTS)
ink_tris = sum(p[5] for p in L.PARTS if not p[7].get("detail", False))
hull_names = [p[0] for p in L.PARTS if not p[7].get("detail", False)]
detail_names = [p[0] for p in L.PARTS if p[7].get("detail", False)]
assert paint_tris == 4056 and ink_tris == 3984
assert len(hull_names) == 78 and len(detail_names) == 6

text = """# pickup

- **Ref:** Drive Refs `roger-vehicles-ref-sheet.webp` section 03 Pickup Truck plus `roger-pickup-trucks-ref-sheet.webp` (single-cab / long-bed pickup variants, palette and weathering guide); built model checked against both sheets. **Id:** `pickup` (`MODEL_IDS.playerVehicles.pickup = 'pickup'`, `MODEL_IDS.parkedCars.truck = 'pickup'`). **File:** `models/pickup/pickup.glb` (replaces the old 15-material build; template for the other 10 old vehicles).
- **One line:** Faded cream single-cab, long-bed work pickup: rust chip on the hood and fender lips, wood bed floor, rails and stake posts, worn steel bumpers and rims, blank plate, no lettering.
- **Class:** vehicle
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 2.02 × 5.90 × 1.90 m
- **Bounds (x, y, z):** x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- **Collision box:** x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-vehicles-ref-sheet.webp` section 03 Pickup Truck and `roger-pickup-trucks-ref-sheet.webp` show the pickup as:

- **Body:** single-cab, long-bed work truck in faded cream / warm off-white with a rust chip on the hood and rust at the fender lips; body sides carry a faded door panel mark, not readable lettering.
- **Bed:** wood plank floor, timber side rails and stake posts, tailgate with steel band and latch; worn steel rear bumper and valance.
- **Front:** chrome/steel front bumper with two guards, dark grille with raised vertical steel bars, rectangular headlights with pale lenses, small ochre turn signals, blank license plate.
- **Cab:** flat windshield, side windows, square door mirrors on arms, roof with two crisp ribs; glass is blue-grey.
- **Running gear:** four worn steel wheels with pale rims and dark tyres, rust-stained fender lips, small ochre side markers, mudflaps behind the wheels.
- **Sheets:** both sheets carry palette swatches, a weathering guide and a `SCALE 1:1 • GRID = 0.5m` note as sheet chrome; they are not mesh parts or textures.

Model match: `Lower_Body`, `Bed_Side_L/R`, `Tailgate`, `Front_Clip`, `Hood`, `Cab_Roof`, `Cab_Side_L/R` and `Pillar_A_L/R` carry the 3-band cream `#CFC0A0` / light `#E6D8BC` / dark `#A59576` paint; bed floor, planks, rails and posts use 3-band wood `#8B6E4E`; bumpers, guards, grille bars, rims and trim use worn steel `#7E8280`; tyres use lifted rubber `#3F3C38`; glass is opaque blue-grey `#6E7C84`; signals and side markers are ochre `#B58A46`; tail lights are brick `#8E4638`; rust chips `#9A5636` sit on hood, front clip, fenders and bed side. Raised geometry carries the form: bumpers, 2 bumper guards, 2 mirrors on arms, 3 bed rails, 6 bed stake posts, 3 raised bed planks, 3 grille bars, 2 headlights, 2 turn signals, 2 tail lights, 2 door handles, 2 side trim strips, 2 belt trim strips, 4 wheel rims with raised lug spokes and 4 mudflaps. `License_Plate` has crisp blank dark bars only; the sheet door lettering and plate text are not painted. `Hood_Vent_L/R`, `Hood_Latch` and `Grille_Bar_1/2/3` are the 6 detail parts (each below the 0.032 m hull minimum, max dimension <= 0.20 m). No lifted suspension, roof rack or cargo was added (the sheets show a work truck, not a crew cab).

## Size, grid, origin

- W × D × H: 2.02 × 5.90 × 1.90 m (header = part-table bounds = collision box = Done-when bounds).
- Height **1.90 m** to cab roof top; width **2.02 m** across mirrors; depth **5.90 m** from front bumper guard z -2.95 to rear bumper z 2.95. Sheet length is about 5.08 m; the game contract 5.90 × 2.02 × 1.90 m is kept.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Pickup_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (7):** `Pickup_Root`, `Pickup_Paint`, `Pickup_ink`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. Two materials / 2 draws total: painted `Pickup_Paint` (`mat_pickup`) and merged ink `Pickup_ink` (`ink`). Glass, tail lights, trim and wheels are fused into `Pickup_Paint`; wheels do not spin because their geometry is baked, but the four empty nodes keep their game names and hub origins: `wheel_FL` (-0.83, 0.40, -1.78), `wheel_FR` (0.83, 0.40, -1.78), `wheel_RL` (-0.83, 0.40, 1.82), `wheel_RR` (0.83, 0.40, 1.82). Wheel radius 0.40 m (Ø0.80), track 1.66 m, wheelbase 3.60 m.
- **Rider seat fit (hard-coded in `web/game.js`):** driver hip point (-0.38, 0.78, -1.03); seat cushion top y 0.76 m at z -1.03, driver x -0.38 (left-hand drive). No seat geometry is built because it would sit inside the closed body shell.
- Single-cab long-bed layout: lower body 1.50 m wide (`x ±0.75`) so all four wheels sit outside it under fender flares; mirrors reach x ±1.01; bumpers are 1.94 m wide and set the 5.90 m length; cab roof top is 1.90 m.

## Parts (painted mesh `Pickup_Paint`, one atlas `mat_pickup`, 1024 px; hull rule in Ink)

### Pickup_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
{ROWS}

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Pickup_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (vehicle = 0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m (16 clamped) and ink vertices sourced at or above ground are clamped to y >= 0 (24 grounded). Inner faces are deleted after Solidify; output has 3,984 tris (same as the 78 hull rows).
- **Hull manifest:** 78 hull, 6 detail parts (84 rows). Hull: {HULLS}. Detail: {DETAILS}.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` part-ID, no `COLOR_0`; one merged shell over the 78 hull parts (3,984 tris).
- Painted mesh `Pickup_Paint`: 84 parts joined for export, 4,056 tris, one 1024 px sRGB atlas (`models/pickup/pickup-paint.png`, 20,311 bytes, 84 square tiles, used height 878 px, 3 hard value bands per tile, clean seams/hardware marks, no lettering/hatching/blobs/cracks/smear/`_filler`), Vertex colour `Col` (Byte Color, Face Corner) on painted mesh only: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)). Saved PNG luma: PIL `convert("L")` min 48 (floor 44+), Rec.709 min 48.00 (floor 40+), worst tile `Axle_Mount_FL` p10 49.8 / p90 97.1.
- Painted material `mat_pickup`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps.

## Collision and use

- Collision box: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses `rigs.truck` box/capsule footprint (2.02 × 5.90 m, height 1.90 m) and a single ground contact. Nothing invisible beyond the bumpers.
- Player use: drivable work pickup (`pickup` type) and parked cars (`parkedCars.truck`); the four wheel node names exist at hub origins, but wheel geometry is fused into `Pickup_Paint` so wheels stay fixed. Glass is opaque paint (`mat_pickup` has no `glass` in its name, so the game does not tint it transparent) and tail lights are matte paint (`mat_pickup` has no `taillight` in its name, so brake glow is off). No game code is edited in this PR.

## Sheet traps

- Sheet length ≈ 5.08 m contradicts game contract 5.90 × 2.02 × 1.90 m; use game numbers.
- "ROGERSVILLE HARDWARE & FEED" door graphic and "ROGERSVILLE RQ" plate text are omitted: no lettering allowed; `License_Plate` carries only blank dark bars.
- Weathering guide, material swatches and "SCALE 1:1 • GRID = 0.5m" are sheet chrome, not geometry; all rust is clean hard-edged paint chips on hood/front-clip/fender/bed-side tiles.
- Body shell is 1.50 m wide; wheels sit outside it at x ±0.59..0.97 and are tied in by axle carriers; fender flares reach x ±1.01 over the tyres, so no wheel is buried in the body.
- No interior seats: they would be hidden geometry inside the closed shell and fail the hidden-part check; the hip-point fit only needs the cab volume.
- Glass panes and lenses are 0.04-0.06 m thick (above the 0.032 m hull minimum); hub/rim geometry protrudes past the tyres (not hidden inside the tyre AABB); only the 6 small vents/latch/grille bars are detail rows.
- Rust, door seams, wood plank joints and plate bars are paint only; single matte PBR material, no roughness or normal maps.
- Old 4-material / 8-draw waiver is removed: game-named `glass`/`taillight` materials and spinning wheel meshes are intentionally dropped for the 2-material / 2-draw vehicle template, with the four `wheel_*` node names kept as empties.

## Done when

- [ ] Bounds: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- [ ] Collision box matches Bounds: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m
- [ ] Budget: paint tris 4056 / cap 6000; ink tris 3984; total 8040 / cap 12000; draws 2 / max 8; materials 2 / max 4; atlas 1024 px; GLB < 1400 KB
- [ ] Hull manifest: 78 hull, 6 detail parts (84 rows) (see Ink)
- [ ] Nodes: `Pickup_Root`, `Pickup_Paint`, `Pickup_ink`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; wheel empties at (-0.83, 0.40, -1.78), (0.83, 0.40, -1.78), (-0.83, 0.40, 1.82), (0.83, 0.40, 1.82), wheel radius 0.40 m; geometry fused into 2 draws.
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class vehicle passes 11/11 (R01-R11); `tools/check_model_spec.py models/specs/pickup.md` PASS; `models/pickup/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min 48 >= 44, Rec.709 min 48.00 >= 40 (worst tile `Axle_Mount_FL` 49.8 / 97.1); clean 3 bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`; painted `mat_pickup` roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` 3-step vertex colour + `TEXCOORD_0`.
- [ ] Renders in `renders/pickup/`: `pickup_final_{{front,back,side,three_quarter,night_front}}.png`, phone shots `pickup_final_ingame_{{day,night}}_front_{{left,right}}_390x844.png`, audit-lineup day/night checks `pickup_final_in_audit_lineup_{{day,night}}.png`, `in_game_run.log` (repo-relative paths), viewer `renders/pickup/in_game_viewer.html`, render scripts `render_shots.py` + `shoot_ingame.py`; built live in the open Blender window on Air12_Lite (MCP).
- [ ] GLB 475,020 bytes, SHA-256 `b1f7edc2a9d3c4aef35024d7a35321f48f7e1425f174a668aaf02023924a2651`; editable source `models/pickup/pickup.blend` (packed atlas, 84 separate parts + ink + root + wheel empties); builder scripts in `models/pickup/build/`.
- [ ] Local `web/game.js` and `web/weapons.js` edits stay uncommitted; other models untouched.
""".replace("{ROWS}", "\n".join(rows)).replace(
    "{HULLS}", ", ".join(hull_names)).replace("{DETAILS}", ", ".join(detail_names))

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(text)
print("wrote", OUT, len(text), "bytes", len(text.splitlines()), "lines")
