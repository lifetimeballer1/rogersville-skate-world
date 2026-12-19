# pickup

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
| Lower_Body | body shell, chamfered prism | 1.5 × 0.5 × 5.4 | 0, 0.72, 0 | #CFC0A0 | 144 | hull |
| Bed_Floor | bed floor, bevelled | 1.44 × 0.1 × 2.84 | 0, 0.94, 1.28 | #8B6E4E | 60 | hull |
| Bed_Side_L | bed side panel, chamfered | 0.08 × 0.46 × 2.84 | -0.68, 1.17, 1.28 | #CFC0A0 | 56 | hull |
| Bed_Side_R | bed side panel, chamfered | 0.08 × 0.46 × 2.84 | 0.68, 1.17, 1.28 | #CFC0A0 | 56 | hull |
| Bed_Rail_L | timber bed rail, chamfered | 0.12 × 0.1 × 2.84 | -0.68, 1.45, 1.28 | #8B6E4E | 48 | hull |
| Bed_Rail_R | timber bed rail, chamfered | 0.12 × 0.1 × 2.84 | 0.68, 1.45, 1.28 | #8B6E4E | 48 | hull |
| Bed_Plank_1 | raised bed floor plank | 0.42 × 0.04 × 2.6 | -0.45, 0.995, 1.28 | #8B6E4E | 12 | hull |
| Bed_Plank_2 | raised bed floor plank | 0.42 × 0.04 × 2.6 | 0, 0.995, 1.28 | #8B6E4E | 12 | hull |
| Bed_Plank_3 | raised bed floor plank | 0.42 × 0.04 × 2.6 | 0.45, 0.995, 1.28 | #8B6E4E | 12 | hull |
| Bed_Post_F_L | timber bed stake post | 0.14 × 0.14 × 0.1 | -0.68, 1.5, -0.05 | #8B6E4E | 12 | hull |
| Bed_Post_F_R | timber bed stake post | 0.14 × 0.14 × 0.1 | 0.68, 1.5, -0.05 | #8B6E4E | 12 | hull |
| Bed_Post_M_L | timber bed stake post | 0.14 × 0.14 × 0.1 | -0.68, 1.5, 1.28 | #8B6E4E | 12 | hull |
| Bed_Post_M_R | timber bed stake post | 0.14 × 0.14 × 0.1 | 0.68, 1.5, 1.28 | #8B6E4E | 12 | hull |
| Bed_Post_B_L | timber bed stake post | 0.14 × 0.14 × 0.1 | -0.68, 1.5, 2.61 | #8B6E4E | 12 | hull |
| Bed_Post_B_R | timber bed stake post | 0.14 × 0.14 × 0.1 | 0.68, 1.5, 2.61 | #8B6E4E | 12 | hull |
| Tailgate | tailgate, chamfered | 1.36 × 0.44 × 0.08 | 0, 1.17, 2.7 | #CFC0A0 | 56 | hull |
| Tailgate_Latch | tailgate latch, hex prism | 0.24 × 0.1 × 0.06 | 0, 1.34, 2.75 | #7E8280 | 24 | hull |
| Tailgate_Band | steel tailgate band | 1.3 × 0.08 × 0.04 | 0, 1.1, 2.75 | #7E8280 | 12 | hull |
| Rear_Valance | rear valance, chamfered | 1.44 × 0.26 × 0.12 | 0, 0.64, 2.77 | #4E4640 | 40 | hull |
| Bumper_Rear | bumper, octagonal beam | 1.94 × 0.18 × 0.12 | 0, 0.5, 2.89 | #7E8280 | 64 | hull |
| Tail_Light_L | rear tail light lens, octagonal | 0.2 × 0.26 × 0.06 | -0.62, 1.14, 2.73 | #8E4638 | 32 | hull |
| Tail_Light_R | rear tail light lens, octagonal | 0.2 × 0.26 × 0.06 | 0.62, 1.14, 2.73 | #8E4638 | 32 | hull |
| License_Plate | blank license plate | 0.32 × 0.16 × 0.04 | 0, 0.7, 2.85 | #C8BCA2 | 12 | hull |
| Front_Clip | front_clip | 1.5 × 0.4 × 1.1 | 0, 0.72, -2.15 | #CFC0A0 | 72 | hull |
| Hood | hood panel, chamfered | 1.44 × 0.1 × 1.16 | 0, 0.98, -2.12 | #CFC0A0 | 60 | hull |
| Hood_Ridge | raised hood ridge | 0.34 × 0.04 × 1 | 0, 1.04, -2.12 | #CFC0A0 | 12 | hull |
| Hood_Vent_L | hood vent slat (detail) | 0.12 × 0.03 × 0.18 | -0.36, 1.04, -2.25 | #4E4640 | 12 | detail |
| Hood_Vent_R | hood vent slat (detail) | 0.12 × 0.03 × 0.18 | 0.36, 1.04, -2.25 | #4E4640 | 12 | detail |
| Hood_Latch | tailgate latch, hex prism | 0.12 × 0.03 × 0.08 | 0, 1.045, -2.67 | #7E8280 | 12 | detail |
| Cowl | cowl panel | 1.5 × 0.12 × 0.3 | 0, 1.09, -1.62 | #4E4640 | 24 | hull |
| Front_Fascia | front fascia, chamfered | 1.62 × 0.44 × 0.12 | 0, 0.74, -2.74 | #CFC0A0 | 56 | hull |
| Grille | grille panel, chamfered | 0.9 × 0.26 × 0.06 | 0, 0.8, -2.81 | #4E4942 | 40 | hull |
| Grille_Bar_1 | raised grille bar (detail) | 0.07 × 0.2 × 0.03 | -0.22, 0.8, -2.845 | #7E8280 | 12 | detail |
| Grille_Bar_2 | raised grille bar (detail) | 0.07 × 0.2 × 0.03 | 0, 0.8, -2.845 | #7E8280 | 12 | detail |
| Grille_Bar_3 | raised grille bar (detail) | 0.07 × 0.2 × 0.03 | 0.22, 0.8, -2.845 | #7E8280 | 12 | detail |
| Headlight_L | headlight bezel, octagonal | 0.26 × 0.18 × 0.06 | -0.61, 0.82, -2.81 | #C8BCA2 | 32 | hull |
| Headlight_R | headlight bezel, octagonal | 0.26 × 0.18 × 0.06 | 0.61, 0.82, -2.81 | #C8BCA2 | 32 | hull |
| Turn_Signal_L | front turn signal lens | 0.16 × 0.08 × 0.05 | -0.66, 0.64, -2.81 | #B58A46 | 12 | hull |
| Turn_Signal_R | front turn signal lens | 0.16 × 0.08 × 0.05 | 0.66, 0.64, -2.81 | #B58A46 | 12 | hull |
| Bumper_Front | bumper, octagonal beam | 1.94 × 0.2 × 0.14 | 0, 0.48, -2.88 | #7E8280 | 64 | hull |
| Bumper_Guard_L | bumper guard | 0.12 × 0.24 × 0.06 | -0.62, 0.56, -2.92 | #7E8280 | 20 | hull |
| Bumper_Guard_R | bumper guard | 0.12 × 0.24 × 0.06 | 0.62, 0.56, -2.92 | #7E8280 | 20 | hull |
| Cab_Roof | cab roof, chamfered | 1.66 × 0.1 × 1.46 | 0, 1.85, -1.05 | #CFC0A0 | 72 | hull |
| Cab_Back | cab back panel, octagonal | 1.66 × 0.86 × 0.08 | 0, 1.38, -0.36 | #CFC0A0 | 48 | hull |
| Cab_Side_L | cab side panel, chamfered | 0.08 × 0.86 × 1.4 | -0.79, 1.38, -1.06 | #CFC0A0 | 56 | hull |
| Cab_Side_R | cab side panel, chamfered | 0.08 × 0.86 × 1.4 | 0.79, 1.38, -1.06 | #CFC0A0 | 56 | hull |
| Pillar_A_L | A pillar, chamfered | 0.12 × 0.86 × 0.1 | -0.78, 1.38, -1.74 | #CFC0A0 | 40 | hull |
| Pillar_A_R | A pillar, chamfered | 0.12 × 0.86 × 0.1 | 0.78, 1.38, -1.74 | #CFC0A0 | 40 | hull |
| Windshield | windshield pane (opaque paint) | 1.5 × 0.56 × 0.06 | 0, 1.53, -1.72 | #6E7C84 | 32 | hull |
| Glass_Rear | rear cab window pane (opaque paint) | 1.3 × 0.34 × 0.06 | 0, 1.54, -0.4 | #6E7C84 | 24 | hull |
| Glass_Side_L | side window pane (opaque paint) | 0.04 × 0.42 × 0.86 | -0.835, 1.48, -1.06 | #6E7C84 | 24 | hull |
| Glass_Side_R | side window pane (opaque paint) | 0.04 × 0.42 × 0.86 | 0.835, 1.48, -1.06 | #6E7C84 | 24 | hull |
| Door_Handle_L | door handle | 0.05 × 0.04 × 0.16 | -0.81, 1.18, -0.75 | #7E8280 | 12 | hull |
| Door_Handle_R | door handle | 0.05 × 0.04 × 0.16 | 0.81, 1.18, -0.75 | #7E8280 | 12 | hull |
| Mirror_L | mirror housing, bevelled | 0.14 × 0.14 × 0.08 | -0.94, 1.42, -1.58 | #4E4640 | 48 | hull |
| Mirror_R | mirror housing, bevelled | 0.14 × 0.14 × 0.08 | 0.94, 1.42, -1.58 | #4E4640 | 48 | hull |
| Mirror_Arm_L | mirror arm | 0.16 × 0.05 × 0.05 | -0.84, 1.4, -1.6 | #4E4640 | 16 | hull |
| Mirror_Arm_R | mirror arm | 0.16 × 0.05 × 0.05 | 0.84, 1.4, -1.6 | #4E4640 | 16 | hull |
| Side_Trim_L | bed side trim strip | 0.05 × 0.08 × 2.48 | -0.765, 0.56, 0.02 | #4E4640 | 12 | hull |
| Side_Trim_R | bed side trim strip | 0.05 × 0.08 × 2.48 | 0.765, 0.56, 0.02 | #4E4640 | 12 | hull |
| Belt_Trim_L | cab belt trim strip | 0.04 × 0.06 × 1.36 | -0.835, 1.12, -1.06 | #4E4640 | 12 | hull |
| Belt_Trim_R | cab belt trim strip | 0.04 × 0.06 × 1.36 | 0.835, 1.12, -1.06 | #4E4640 | 12 | hull |
| Side_Marker_L | marker | 0.04 × 0.08 × 0.14 | -0.76, 0.92, -2.45 | #B58A46 | 12 | hull |
| Side_Marker_R | marker | 0.04 × 0.08 × 0.14 | 0.76, 0.92, -2.45 | #B58A46 | 12 | hull |
| Fender_FL | fender flare, arch | 0.29 × 0.52 × 1.04 | -0.865, 0.66, -1.78 | #CFC0A0 | 88 | hull |
| Fender_FR | fender flare, arch | 0.29 × 0.52 × 1.04 | 0.865, 0.66, -1.78 | #CFC0A0 | 88 | hull |
| Fender_RL | fender flare, arch | 0.29 × 0.52 × 1.04 | -0.865, 0.66, 1.82 | #CFC0A0 | 88 | hull |
| Fender_RR | fender flare, arch | 0.29 × 0.52 × 1.04 | 0.865, 0.66, 1.82 | #CFC0A0 | 88 | hull |
| Axle_Mount_FL | axle carrier, octagonal | 0.12 × 0.16 × 0.16 | -0.69, 0.4, -1.78 | #4E4640 | 44 | hull |
| Axle_Mount_FR | axle carrier, octagonal | 0.12 × 0.16 × 0.16 | 0.69, 0.4, -1.78 | #4E4640 | 44 | hull |
| Axle_Mount_RL | axle carrier, octagonal | 0.12 × 0.16 × 0.16 | -0.69, 0.4, 1.82 | #4E4640 | 44 | hull |
| Axle_Mount_RR | axle carrier, octagonal | 0.12 × 0.16 × 0.16 | 0.69, 0.4, 1.82 | #4E4640 | 44 | hull |
| Tyre_FL | tyre, 18-sided ring | 0.26 × 0.8 × 0.8 | -0.84, 0.4, -1.78 | #3F3C38 | 252 | hull |
| Tyre_FR | tyre, 18-sided ring | 0.26 × 0.8 × 0.8 | 0.84, 0.4, -1.78 | #3F3C38 | 252 | hull |
| Tyre_RL | tyre, 18-sided ring | 0.26 × 0.8 × 0.8 | -0.84, 0.4, 1.82 | #3F3C38 | 252 | hull |
| Tyre_RR | tyre, 18-sided ring | 0.26 × 0.8 × 0.8 | 0.84, 0.4, 1.82 | #3F3C38 | 252 | hull |
| Rim_FL | steel wheel rim, 10-sided | 0.08 × 0.42 × 0.42 | -0.96, 0.4, -1.78 | #7E8280 | 128 | hull |
| Rim_FR | steel wheel rim, 10-sided | 0.08 × 0.42 × 0.42 | 0.96, 0.4, -1.78 | #7E8280 | 128 | hull |
| Rim_RL | steel wheel rim, 10-sided | 0.08 × 0.42 × 0.42 | -0.96, 0.4, 1.82 | #7E8280 | 128 | hull |
| Rim_RR | steel wheel rim, 10-sided | 0.08 × 0.42 × 0.42 | 0.96, 0.4, 1.82 | #7E8280 | 128 | hull |
| Mudflap_FL | mudflap | 0.26 × 0.28 × 0.06 | -0.86, 0.28, -1.3 | #3F3C38 | 12 | hull |
| Mudflap_FR | mudflap | 0.26 × 0.28 × 0.06 | 0.86, 0.28, -1.3 | #3F3C38 | 12 | hull |
| Mudflap_RL | mudflap | 0.26 × 0.28 × 0.06 | -0.86, 0.28, 2.34 | #3F3C38 | 12 | hull |
| Mudflap_RR | mudflap | 0.26 × 0.28 × 0.06 | 0.86, 0.28, 2.34 | #3F3C38 | 12 | hull |

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Pickup_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (vehicle = 0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m (16 clamped) and ink vertices sourced at or above ground are clamped to y >= 0 (24 grounded). Inner faces are deleted after Solidify; output has 3,984 tris (same as the 78 hull rows).
- **Hull manifest:** 78 hull, 6 detail parts (84 rows). Hull: Lower_Body, Bed_Floor, Bed_Side_L, Bed_Side_R, Bed_Rail_L, Bed_Rail_R, Bed_Plank_1, Bed_Plank_2, Bed_Plank_3, Bed_Post_F_L, Bed_Post_F_R, Bed_Post_M_L, Bed_Post_M_R, Bed_Post_B_L, Bed_Post_B_R, Tailgate, Tailgate_Latch, Tailgate_Band, Rear_Valance, Bumper_Rear, Tail_Light_L, Tail_Light_R, License_Plate, Front_Clip, Hood, Hood_Ridge, Cowl, Front_Fascia, Grille, Headlight_L, Headlight_R, Turn_Signal_L, Turn_Signal_R, Bumper_Front, Bumper_Guard_L, Bumper_Guard_R, Cab_Roof, Cab_Back, Cab_Side_L, Cab_Side_R, Pillar_A_L, Pillar_A_R, Windshield, Glass_Rear, Glass_Side_L, Glass_Side_R, Door_Handle_L, Door_Handle_R, Mirror_L, Mirror_R, Mirror_Arm_L, Mirror_Arm_R, Side_Trim_L, Side_Trim_R, Belt_Trim_L, Belt_Trim_R, Side_Marker_L, Side_Marker_R, Fender_FL, Fender_FR, Fender_RL, Fender_RR, Axle_Mount_FL, Axle_Mount_FR, Axle_Mount_RL, Axle_Mount_RR, Tyre_FL, Tyre_FR, Tyre_RL, Tyre_RR, Rim_FL, Rim_FR, Rim_RL, Rim_RR, Mudflap_FL, Mudflap_FR, Mudflap_RL, Mudflap_RR. Detail: Hood_Vent_L, Hood_Vent_R, Hood_Latch, Grille_Bar_1, Grille_Bar_2, Grille_Bar_3.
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
