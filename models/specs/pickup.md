# pickup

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

Model match: cream body tiles use `#9D9278` base / `#B0A488` light / `#786D57` dark (tile mean 131.4-133.4); bed floor and raised planks use pale grey-brown `#8A7C66` / `#A79A82` / `#6C604E`; bed lip is cream with a `#8B6E4E` wood-worn top strip; bumpers, grille slats and trim use worn steel `#7E8280`; dirty-steel rims add `#8A7A64` dust bands; rubber is lifted to `#5E5A52` / `#7A756C` / `#4A4640` (tyre mean 90.2, mudflap mean 87.4); trim is `#6E665C` / `#8A8174` / `#524B43`; grille `#6B655C`; glass is dusty grey-green `#7C8A88` / `#A6B1AA` / `#5F6E6E`; signals are ochre `#B58A46`; tail lights are brick `#8E4638` upper 2/3 and ochre lower 1/3; plates are `#C8BCA2` with a 2 px border and two corner bolt dots only; rust chips `#9A5636` sit on hood front edge, door bottoms, front clip, arch lips, bed side and tailgate lower edge as separate hard-edged chips (no full-width rust band). Tile template: flat horizontal bands (no diagonal wedge), no per-tile ink frame, door seam at u 0.34 (0.04 wide) plus crease at v 0.42 on body/cab_side tiles. Raised geometry carries the form: chamfered bumpers, 3 horizontal grille slats, 2 rounded headlight bezels, 2 turn signals + 2 amber bumper signals, 2 tail light prisms, 2 mirrors on arms, 2 door handles, 2 side trim strips, 2 thin belt trims, 2 plain bed lip bars, 3 raised bed planks, 4 fender flares, 4 axle carriers, 4 dirty-steel rims with spokes, 4 tyres, 4 mudflaps and 2 side markers. `Hood_Latch` and `Bumper_Signal_L/R` are the 3 detail parts (each below the 0.032 m hull minimum, max dimension <= 0.20 m); the 3 horizontal grille slats are hulled at 0.036 m depth (vs the 0.03 sketch) and belt trims at 0.036 m thickness (vs 0.03) to meet the 2 × 0.014 m + 0.004 m core rule. Bumper front sits at z -2.87 with the amber lenses reaching z -2.95, and mirrors sit at x ±0.93, so the 5.90 × 2.02 × 1.90 m game bounds hold. No timber bed, bumper guards, hood ridge, hood vents, roof rack or cargo remain (none are on sheet 03).

## Size, grid, origin

- W × D × H: 2.02 × 5.90 × 1.90 m (header = part-table bounds = collision box = Done-when bounds).
- Height **1.90 m** to cab roof top; width **2.02 m** across mirrors; depth **5.90 m** from front amber bumper lenses z -2.95 to rear bumper z 2.95. Sheet length is about 5.08 m; the game contract 5.90 × 2.02 × 1.90 m is kept.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Pickup_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (9):** `Pickup_Root` (only empty), child meshes `Pickup_Paint`, `Pickup_ink`, `Pickup_Glass`, `Pickup_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. **4 materials / 8 draws:** `Pickup_ink` (`ink`), `Pickup_Paint` (`mat_pickup`), `Pickup_Glass` (`mat_pickup_glass`), `Pickup_TailLight` (`mat_pickup_taillight`) and 4 wheel meshes (`mat_pickup`), 1 draw each. Glass and tail lights are real separate meshes so `web/game.js` clears the glass for the seated driver and lights the tail lights for brake glow. The 4 wheels are real meshes named `wheel_FL/FR/RL/RR` attached at the hub origins: `wheel_FL` (-0.83, 0.40, -1.78), `wheel_FR` (0.83, 0.40, -1.78), `wheel_RL` (-0.83, 0.40, 1.82), `wheel_RR` (0.83, 0.40, 1.82); wheel radius 0.40 m (Ø0.80), track 1.66 m, wheelbase 3.60 m. Wheel node origins are the hub centres; tyre and rim vertices are local to the hub so `addGlbWheel` spins and steers them. Wheel parts are not in the ink hull; a dark comic ink ring is painted in the tyre tile and a dark outer lip ring in the rim tile. The old 4 wheel empties are removed.
- **Rider seat fit (hard-coded in `web/game.js`):** driver hip point (-0.38, 0.78, -1.03); seat cushion top y 0.76 m at z -1.03, driver x -0.38 (left-hand drive). No seat geometry is built because it would sit inside the closed body shell.
- Single-cab long-bed layout: lower body 1.56 m wide (`x ±0.78`); cab side panels reach x ±0.84; roof and cab back are 1.60 m wide; fender flares reach x ±1.01; bumpers are 1.94 m wide; cab roof top is 1.90 m.

## Parts (painted meshes: Pickup_Paint, Pickup_Glass, Pickup_TailLight, wheel_FL/FR/RL/RR; one atlas; hull rule in Ink)

### Pickup_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Lower_Body | body shell, chamfered prism with painted door seam + crease | 1.56 × 0.5 × 5.4 | 0, 0.72, 0 | #9D9278 | 144 | hull |
| Bed_Floor | plain bed floor, bevelled, 5 board joints | 1.44 × 0.1 × 2.84 | 0, 0.94, 1.28 | #8A7C66 | 60 | hull |
| Bed_Side_L | plain steel bed side panel, chamfered | 0.08 × 0.48 × 2.84 | -0.68, 1.18, 1.28 | #9D9278 | 56 | hull |
| Bed_Side_R | plain steel bed side panel, chamfered | 0.08 × 0.48 × 2.84 | 0.68, 1.18, 1.28 | #9D9278 | 56 | hull |
| Bed_Lip_L | plain steel top lip, cream with wood-worn strip | 0.05 × 0.04 × 2.86 | -0.68, 1.44, 1.28 | #9D9278 | 48 | hull |
| Bed_Lip_R | plain steel top lip, cream with wood-worn strip | 0.05 × 0.04 × 2.86 | 0.68, 1.44, 1.28 | #9D9278 | 48 | hull |
| Bed_Plank_1 | raised pale grey-brown floor plank | 0.42 × 0.04 × 2.6 | -0.45, 0.995, 1.28 | #8A7C66 | 12 | hull |
| Bed_Plank_2 | raised pale grey-brown floor plank | 0.42 × 0.04 × 2.6 | 0, 0.995, 1.28 | #8A7C66 | 12 | hull |
| Bed_Plank_3 | raised pale grey-brown floor plank | 0.42 × 0.04 × 2.6 | 0.45, 0.995, 1.28 | #8A7C66 | 12 | hull |
| Tailgate | tailgate, chamfered | 1.36 × 0.44 × 0.08 | 0, 1.17, 2.7 | #9D9278 | 56 | hull |
| Tailgate_Latch | tailgate latch / hood latch, hex prism | 0.24 × 0.1 × 0.06 | 0, 1.34, 2.75 | #7E8280 | 24 | hull |
| Rear_Valance | rear valance, chamfered | 1.44 × 0.26 × 0.12 | 0, 0.64, 2.77 | #6E665C | 40 | hull |
| Bumper_Rear | bumper, octagonal beam | 1.94 × 0.18 × 0.12 | 0, 0.5, 2.89 | #7E8280 | 64 | hull |
| License_Plate | blank license plate, plate + 2 px border | 0.32 × 0.16 × 0.04 | 0, 0.7, 2.85 | #C8BCA2 | 12 | hull |
| Front_Clip | front_clip | 1.56 × 0.4 × 1.1 | 0, 0.72, -2.15 | #9D9278 | 72 | hull |
| Hood | hood panel, chamfered | 1.44 × 0.1 × 1.16 | 0, 0.98, -2.12 | #9D9278 | 60 | hull |
| Hood_Latch | tailgate latch / hood latch, hex prism | 0.12 × 0.03 × 0.08 | 0, 1.045, -2.67 | #7E8280 | 12 | detail |
| Cowl | cowl panel | 1.5 × 0.12 × 0.3 | 0, 1.09, -1.62 | #6E665C | 24 | hull |
| Front_Fascia | front fascia, chamfered | 1.62 × 0.44 × 0.12 | 0, 0.74, -2.74 | #9D9278 | 56 | hull |
| Grille | grille panel, chamfered | 0.9 × 0.26 × 0.06 | 0, 0.8, -2.81 | #6B655C | 40 | hull |
| Grille_Bar_1 | horizontal grille slat | 0.84 × 0.045 × 0.036 | 0, 0.72, -2.845 | #7E8280 | 12 | hull |
| Grille_Bar_2 | horizontal grille slat | 0.84 × 0.045 × 0.036 | 0, 0.8, -2.845 | #7E8280 | 12 | hull |
| Grille_Bar_3 | horizontal grille slat | 0.84 × 0.045 × 0.036 | 0, 0.88, -2.845 | #7E8280 | 12 | hull |
| Headlight_L | headlight bezel, rounded box | 0.26 × 0.18 × 0.05 | -0.61, 0.82, -2.81 | #C8BCA2 | 44 | hull |
| Headlight_R | headlight bezel, rounded box | 0.26 × 0.18 × 0.05 | 0.61, 0.82, -2.81 | #C8BCA2 | 44 | hull |
| Turn_Signal_L | amber/ochre lens | 0.16 × 0.08 × 0.05 | -0.66, 0.64, -2.81 | #B58A46 | 12 | hull |
| Turn_Signal_R | amber/ochre lens | 0.16 × 0.08 × 0.05 | 0.66, 0.64, -2.81 | #B58A46 | 12 | hull |
| Bumper_Front | bumper, octagonal beam | 1.94 × 0.2 × 0.14 | 0, 0.48, -2.87 | #7E8280 | 64 | hull |
| Bumper_Signal_L | amber/ochre lens | 0.16 × 0.07 × 0.03 | -0.55, 0.48, -2.935 | #B58A46 | 12 | detail |
| Bumper_Signal_R | amber/ochre lens | 0.16 × 0.07 × 0.03 | 0.55, 0.48, -2.935 | #B58A46 | 12 | detail |
| Cab_Roof | cab roof, chamfered, no overhang | 1.6 × 0.08 × 1.26 | 0, 1.86, -0.96 | #9D9278 | 72 | hull |
| Cab_Back_Lower | rear cab window frame panel (window opening), octagonal | 1.6 × 0.42 × 0.08 | 0, 1.16, -0.36 | #9D9278 | 48 | hull |
| Cab_Back_Top | rear cab window frame panel (window opening), octagonal | 1.6 × 0.1 × 0.08 | 0, 1.76, -0.36 | #9D9278 | 48 | hull |
| Cab_Back_L | rear cab window frame panel (window opening), octagonal | 0.15 × 0.34 × 0.08 | -0.725, 1.54, -0.36 | #9D9278 | 48 | hull |
| Cab_Back_R | rear cab window frame panel (window opening), octagonal | 0.15 × 0.34 × 0.08 | 0.725, 1.54, -0.36 | #9D9278 | 48 | hull |
| Cab_Side_L | lower cab door panel (window opening above) with painted door seam + crease | 0.08 × 0.28 × 1.4 | -0.8, 1.09, -1.06 | #9D9278 | 56 | hull |
| Cab_Side_R | lower cab door panel (window opening above) with painted door seam + crease | 0.08 × 0.28 × 1.4 | 0.8, 1.09, -1.06 | #9D9278 | 56 | hull |
| Pillar_A_L | raked A pillar wedge | 0.12 × 0.56 × 0.3 | -0.76, 1.53, -1.59 | #9D9278 | 12 | hull |
| Pillar_A_R | raked A pillar wedge | 0.12 × 0.56 × 0.3 | 0.76, 1.53, -1.59 | #9D9278 | 12 | hull |
| Door_Handle_L | door handle | 0.05 × 0.04 × 0.16 | -0.855, 1.1, -0.78 | #7E8280 | 12 | hull |
| Door_Handle_R | door handle | 0.05 × 0.04 × 0.16 | 0.855, 1.1, -0.78 | #7E8280 | 12 | hull |
| Mirror_L | rectangular mirror housing | 0.16 × 0.12 × 0.05 | -0.93, 1.44, -1.58 | #6E665C | 12 | hull |
| Mirror_R | rectangular mirror housing | 0.16 × 0.12 × 0.05 | 0.93, 1.44, -1.58 | #6E665C | 12 | hull |
| Mirror_Arm_L | mirror arm | 0.2 × 0.04 × 0.04 | -0.85, 1.42, -1.6 | #6E665C | 16 | hull |
| Mirror_Arm_R | mirror arm | 0.2 × 0.04 × 0.04 | 0.85, 1.42, -1.6 | #6E665C | 16 | hull |
| Side_Trim_L | bed side trim strip | 0.05 × 0.08 × 2.48 | -0.765, 0.56, 0.02 | #6E665C | 12 | hull |
| Side_Trim_R | bed side trim strip | 0.05 × 0.08 × 2.48 | 0.765, 0.56, 0.02 | #6E665C | 12 | hull |
| Belt_Trim_L | thin cab belt trim strip | 0.04 × 0.036 × 1.36 | -0.835, 1.2, -1.06 | #6E665C | 12 | hull |
| Belt_Trim_R | thin cab belt trim strip | 0.04 × 0.036 × 1.36 | 0.835, 1.2, -1.06 | #6E665C | 12 | hull |
| Side_Marker_L | side marker lens | 0.04 × 0.08 × 0.14 | -0.8, 0.92, -2.45 | #B58A46 | 12 | hull |
| Side_Marker_R | side marker lens | 0.04 × 0.08 × 0.14 | 0.8, 0.92, -2.45 | #B58A46 | 12 | hull |
| Fender_FL | fender flare, arch | 0.29 × 0.52 × 1.04 | -0.865, 0.66, -1.78 | #9D9278 | 88 | hull |
| Fender_FR | fender flare, arch | 0.29 × 0.52 × 1.04 | 0.865, 0.66, -1.78 | #9D9278 | 88 | hull |
| Fender_RL | fender flare, arch | 0.29 × 0.52 × 1.04 | -0.865, 0.66, 1.82 | #9D9278 | 88 | hull |
| Fender_RR | fender flare, arch | 0.29 × 0.52 × 1.04 | 0.865, 0.66, 1.82 | #9D9278 | 88 | hull |
| Axle_Mount_FL | axle carrier, octagonal | 0.12 × 0.16 × 0.16 | -0.69, 0.4, -1.78 | #6E665C | 44 | hull |
| Axle_Mount_FR | axle carrier, octagonal | 0.12 × 0.16 × 0.16 | 0.69, 0.4, -1.78 | #6E665C | 44 | hull |
| Axle_Mount_RL | axle carrier, octagonal | 0.12 × 0.16 × 0.16 | -0.69, 0.4, 1.82 | #6E665C | 44 | hull |
| Axle_Mount_RR | axle carrier, octagonal | 0.12 × 0.16 × 0.16 | 0.69, 0.4, 1.82 | #6E665C | 44 | hull |
| Mudflap_FL | mudflap | 0.26 × 0.28 × 0.06 | -0.86, 0.28, -1.3 | #5E5A52 | 12 | hull |
| Mudflap_FR | mudflap | 0.26 × 0.28 × 0.06 | 0.86, 0.28, -1.3 | #5E5A52 | 12 | hull |
| Mudflap_RL | mudflap | 0.26 × 0.28 × 0.06 | -0.86, 0.28, 2.34 | #5E5A52 | 12 | hull |
| Mudflap_RR | mudflap | 0.26 × 0.28 × 0.06 | 0.86, 0.28, 2.34 | #5E5A52 | 12 | hull |

### Pickup_Glass

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Windshield | raked windshield pane (Glass mesh) | 1.42 × 0.56 × 0.29 | 0, 1.53, -1.595 | #7C8A88 | 12 | glass |
| Glass_Rear | rear cab window pane in the Cab_Back frame opening (Glass mesh) | 1.3 × 0.34 × 0.06 | 0, 1.54, -0.32 | #7C8A88 | 24 | glass |
| Glass_Side_L | large side window pane 0.59 m tall (Glass mesh) | 0.04 × 0.59 × 1.14 | -0.835, 1.525, -0.96 | #7C8A88 | 24 | glass |
| Glass_Side_R | large side window pane 0.59 m tall (Glass mesh) | 0.04 × 0.59 × 1.14 | 0.835, 1.525, -0.96 | #7C8A88 | 24 | glass |

### Pickup_TailLight

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tail_Light_L | rear tail light prism, brick + ochre | 0.1 × 0.24 × 0.06 | -0.69, 1.16, 2.72 | #8E4638 | 12 | hull |
| Tail_Light_R | rear tail light prism, brick + ochre | 0.1 × 0.24 × 0.06 | 0.69, 1.16, 2.72 | #8E4638 | 12 | hull |

### wheel_FL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FL | tyre, 36-segment ring, dark ink ring in tile | 0.26 × 0.8 × 0.8 | -0.84, 0.4, -1.78 | #5E5A52 | 252 | wheel |
| Rim_FL | dirty-steel wheel rim, 16-sided with spokes | 0.08 × 0.42 × 0.42 | -0.96, 0.4, -1.78 | #7E8280 | 128 | wheel |

### wheel_FR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FR | tyre, 36-segment ring, dark ink ring in tile | 0.26 × 0.8 × 0.8 | 0.84, 0.4, -1.78 | #5E5A52 | 252 | wheel |
| Rim_FR | dirty-steel wheel rim, 16-sided with spokes | 0.08 × 0.42 × 0.42 | 0.96, 0.4, -1.78 | #7E8280 | 128 | wheel |

### wheel_RL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RL | tyre, 36-segment ring, dark ink ring in tile | 0.26 × 0.8 × 0.8 | -0.84, 0.4, 1.82 | #5E5A52 | 252 | wheel |
| Rim_RL | dirty-steel wheel rim, 16-sided with spokes | 0.08 × 0.42 × 0.42 | -0.96, 0.4, 1.82 | #7E8280 | 128 | wheel |

### wheel_RR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RR | tyre, 36-segment ring, dark ink ring in tile | 0.26 × 0.8 × 0.8 | 0.84, 0.4, 1.82 | #5E5A52 | 252 | wheel |
| Rim_RR | dirty-steel wheel rim, 16-sided with spokes | 0.08 × 0.42 × 0.42 | 0.96, 0.4, 1.82 | #7E8280 | 128 | wheel |

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Pickup_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles row (0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m (16 clamped) and ink vertices sourced at or above ground are clamped to y >= 0 (0 grounded); measured max displacement 0.0350 m. Inner faces are deleted after Solidify; output has 2260 tris (same as the 62 hull rows).
- **Hull manifest:** 62 hull, 3 detail parts (77 rows). Hull: Lower_Body, Bed_Floor, Bed_Side_L, Bed_Side_R, Bed_Lip_L, Bed_Lip_R, Bed_Plank_1, Bed_Plank_2, Bed_Plank_3, Tailgate, Tailgate_Latch, Rear_Valance, Bumper_Rear, Tail_Light_L, Tail_Light_R, License_Plate, Front_Clip, Hood, Cowl, Front_Fascia, Grille, Grille_Bar_1, Grille_Bar_2, Grille_Bar_3, Headlight_L, Headlight_R, Turn_Signal_L, Turn_Signal_R, Bumper_Front, Cab_Roof, Cab_Back_Lower, Cab_Back_Top, Cab_Back_L, Cab_Back_R, Cab_Side_L, Cab_Side_R, Pillar_A_L, Pillar_A_R, Door_Handle_L, Door_Handle_R, Mirror_L, Mirror_R, Mirror_Arm_L, Mirror_Arm_R, Side_Trim_L, Side_Trim_R, Belt_Trim_L, Belt_Trim_R, Side_Marker_L, Side_Marker_R, Fender_FL, Fender_FR, Fender_RL, Fender_RR, Axle_Mount_FL, Axle_Mount_FR, Axle_Mount_RL, Axle_Mount_RR, Mudflap_FL, Mudflap_FR, Mudflap_RL, Mudflap_RR. Detail: Hood_Latch, Bumper_Signal_L, Bumper_Signal_R.
- The 8 wheel rows (`Tyre_FL/FR/RL/RR`, `Rim_FL/FR/RR/RL`) are separate spinning wheel meshes and the 4 glass rows (`Windshield`, `Glass_Rear`, `Glass_Side_L`, `Glass_Side_R`) are `Pickup_Glass` panes; both carry **no ink hull** (`Hull` column `wheel` / `glass`), so no ink box covers any window. The cab back is four hull frame parts (`Cab_Back_Lower`, `Cab_Back_Top`, `Cab_Back_L`, `Cab_Back_R`) around a real 1.30 x 0.34 m rear window opening (x ±0.65, y 1.37..1.71); `Glass_Rear` sits in that opening at z -0.35..-0.29 (0.03 m proud of the frame rear face), so the pane reads as a window from the back. Each glass row matches exactly one welded GLB glass pane (AABB ±0.03 m, equal Tris). The wheel dark ring is painted in the tyre/rim tiles. They are excluded from the 2260 ink triangles.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the 62 hull parts (2260 tris).
- Painted meshes: `Pickup_Paint` 63 parts / 2272 tris (`mat_pickup`); `Pickup_Glass` 4 parts / 84 tris (`mat_pickup_glass`); `Pickup_TailLight` 2 parts / 24 tris (`mat_pickup_taillight`); `wheel_FL/FR/RL/RR` 2 parts / 380 tris each (`mat_pickup`). Total paint triangles 3900. All share one 1024 px sRGB atlas (`models/pickup/pickup-paint.png`, 8661 bytes, 77 square tiles, used height 942 px, 3 clean horizontal value bands per tile, clean seams/hardware/rust chips, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)) (3 steps on the body and wheel meshes; glass and tail light panes fall in 2 of the 3 bands).
- Atlas luma: saved PNG PIL `convert("L")` min 50 (floor 44+), Rec.709 min 49.76 (floor 40+), whole-atlas mean 111.85 (target 105-115), pixels 80-160 80.1% (target >= 60%), < 80 8.3% (target <= 20%), > 160 11.7% (target <= 12%). Darkest tile `Mudflap_FL` mean 87.4 (target >= 85), p10 70.4 / p90 117.4; cream tiles mean 131.4-133.4 (target 124-134). No near-black pixels.
- Painted materials `mat_pickup`, `mat_pickup_glass`, `mat_pickup_taillight`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Material names include `glass` and `taillight` for the game hooks; `mat_pickup_glass` is opaque in the GLB and the game sets its opacity to 0.38 in `web/game.js` at load.

## Collision and use

- Collision box: x -1.01..1.01, y 0.00..1.90, z -2.95..2.95 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses `rigs.truck` box/capsule footprint (2.02 × 5.90 m, height 1.90 m) and a single ground contact. Nothing invisible beyond the bumpers.
- Player use: drivable work pickup (`pickup` type) and parked cars (`parkedCars.truck`). Game hooks work with the merged game without a web PR: `mat_pickup_glass` matches `glass` (seated driver visible through tinted glazing), `mat_pickup_taillight` matches `taillight` (brake light glow feeds `brakeLightMats`), and `wheel_FL/FR/RL/RR` are real mesh children at the hub origins (spin and steer). The model uses the vehicle hook waiver (4 materials / 8 draws); non-hook vehicles remain 2 materials / 3 draws. No game code is edited in this PR; local `web/game.js` and `web/weapons.js` edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 5.08 m contradicts game contract 5.90 × 2.02 × 1.90 m; use game numbers. Front bumper sits at z -2.87 with amber lenses reaching z -2.95; mirror centres at x ±0.93 (0.16 wide) hold width 2.02 m.
- "ROGERSVILLE HARDWARE & FEED" door graphic and "ROGERSVILLE RQ" plate text are omitted: no lettering allowed; `License_Plate` carries only a 2 px border and two corner bolt dots.
- Weathering guide, material swatches and "SCALE 1:1 • GRID = 0.5m" are sheet chrome, not geometry; all rust is clean hard-edged paint chips on hood/front-clip/fender/door/bed-side/tailgate tiles (no full-width rust band).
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
- [ ] Budget: paint tris 3900 / cap 6000; ink tris 2260; total 6160 / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 62 hull, 3 detail, 4 glass parts (77 rows) (see Ink; 8 wheel rows have no hull)
- [ ] Nodes (9): `Pickup_Root`, `Pickup_Paint`, `Pickup_ink`, `Pickup_Glass`, `Pickup_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; all child nodes are meshes; wheel meshes at (-0.83, 0.40, -1.78), (0.83, 0.40, -1.78), (-0.83, 0.40, 1.82), (0.83, 0.40, 1.82), wheel radius 0.40 m; 4 materials / 8 draws (vehicle hook waiver: `mat_pickup_glass` has `glass`, `mat_pickup_taillight` has `taillight`; wheels use `mat_pickup`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class car passes 11/11 (R01-R11, R09 via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py models/specs/pickup.md` PASS; `models/pickup/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min 50 >= 44, Rec.709 min 49.76 >= 40, mean 111.85, 80-160 share 80.1%, <80 share 8.3%, >160 share 11.7% (darkest tile `Mudflap_FL` 87.4 / p10 70.4 / p90 117.4; cream tiles 131.4-133.4); clean 3 bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted materials roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; glass material name includes `glass`, tail light material name includes `taillight`.
- [ ] Renders in `renders/pickup/`: `pickup_final_{front,back,side,three_quarter,night_front}.png`, phone shots `pickup_final_ingame_{day,night}_front_{left,right}_390x844.png`, audit-lineup day/night checks `pickup_final_in_audit_lineup_{day,night}.png`, set lineup `pickup_final_in_set_lineup_day.png` beside new buildings/props/raiders, `in_game_run.log` (repo-relative paths + game-hook check), viewer `renders/pickup/in_game_viewer.html`, render scripts `render_shots.py` + `shoot_ingame.py`; built live in the open Blender window on Air12_Lite (MCP).
- [ ] GLB 399840 bytes, SHA-256 `e576b3890bd87cc305d1faa61e797bc78c716eaae227091e3b0a628dbfc3dec3`; editable source `models/pickup/pickup.blend` (176961 bytes, packed atlas, 77 separate parts + ink + root, no wheel empties); builder scripts in `models/pickup/build/`.
- [ ] Local `web/game.js` and `web/weapons.js` edits stay uncommitted; other models untouched.
