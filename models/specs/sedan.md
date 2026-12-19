# sedan

- **Ref:** Drive Refs `roger-vehicles-ref-sheet.webp` section 02 SEDAN only (no standalone sedan sheet exists in Drive Refs; section 03 Pickup Truck is not used); built model checked against section 02. **Id:** `sedan` (`MODEL_IDS.playerVehicles.sedan`). **File:** `models/sedan/sedan.glb` (replaces the old 2-material build; same vehicle template as the pickup).
- **One line:** Faded sage late-90s 4-door sedan to sheet 02: yellowed headlamps, faded horizontal grille, rust chips on arches/sills/door bottoms, painted door seams, muted-red tail lamps, scuffed steel bumpers, blank plates front and rear, no lettering.
- **Class:** car
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 1.85 × 4.90 × 1.44 m
- **Bounds (x, y, z):** x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- **Collision box:** x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- **Waiver:** Vehicle game-hook waiver (`models/STYLE_BLENDER.md`, 2026-12-19): 4 materials (`ink`, `mat_sedan`, `mat_sedan_glass`, `mat_sedan_taillight`) and 8 draws (`Sedan_ink` 1, `Sedan_Paint` 1, `Sedan_Glass` 1, `Sedan_TailLight` 1, `wheel_FL/FR/RL/RR` 4 meshes). Non-hook vehicles stay 2 materials / 3 draws; this waiver is limited to drivable cars/taxis/cruisers/SUVs/pickups that the game animates and lights.

## Ref comparison (Drive Refs, checked before building)

Drive file `roger-vehicles-ref-sheet.webp` section 02 SEDAN shows the sedan as:

- **Body:** faded sage/cream 4-door late-90s sedan with chalked paint, rust on the wheel arches, sills and door bottoms, and painted door seams.
- **Front:** yellowed rectangular headlamps, faded horizontal-slot grille with centre emblem, steel bumper with scuff marks, blank front plate, amber turn signals at the lamp corners.
- **Rear:** muted red tail lamps with ochre lower section, steel bumper with scuff marks, blank rear plate, one tail pipe, small center rear trim strip.
- **Cabin:** 4-door greenhouse with raked windshield and A-pillars, near-vertical B and C pillars, flat roof with no overhang, large side windows, dusty grey-green glass, side mirrors on arms, 4 door handles and 2 body side trim strips.
- **Running gear:** four steel wheels with spokes and dust bands, dark tyres, 4 rust-stained fender arch flares, 4 axle carriers tied into the body, 2 amber turn signals.
- **Sheets:** the palette swatches and scale/grid notes are sheet chrome; they are not mesh parts or textures and the sheet is not used as the atlas.

Model match: sage body tiles use `#82947C` base / `#97A78F` light / `#64745E` dark (tile mean 129.9-132.3); steel bumpers, slats and trim use `#7E8280` (`#A5A8A0` / `#5A5E5C`), with scuff lines on the bumper tiles; trim is `#6E665C` (`#8A8174` / `#524B43`); grille `#6B655C` with 3 dark horizontal slots and a steel centre emblem; headlamps are yellowed `#C8BCA2` with a pale reflector band; turn signals `#B58A46`; tail lamps `#8E4638` muted-red brick upper 2/3 and `#B58A46` ochre lower 1/3 with a dark divider; plates `#C8BCA2` with a 2 px border and 2 bolt dots; glass `#7C8A88` / `#A6B1AA` / `#5F6E6E` with one horizontal reflection bar; tyres `#5E5A52` / `#7A756C` / `#4A4640` with a painted dark ink ring (tyre mean 90.4); rims `#7E8280` with `#8A7A64` dust bands and a dark outer lip. Rust chips `#9A5636` (`#B86E48` / `#703A26`) sit on hood front edge, trunk rear edge, fascias, fenders, body rocker/sill and trunk/belt edges as clean hard-edged chips (no full-width rust band). Tile template: flat horizontal bands (no diagonal wedge), no per-tile ink frame, two door seams at u 0.26 and u 0.58 (0.04 wide) plus belt crease at v 0.42 on the body tile. Raised geometry carries the form: chamfered octagonal bumpers, 2 raised grille slats over the slotted grille, 2 rounded headlight bezels, 2 turn signals, 2 tail light prisms, 2 side mirrors on arms, 4 door handles, 2 side trim strips, raised cowl, hood and trunk panels, 4 fender arch flares, 4 axle carriers, 4 dished rims with spokes, 4 tyres, 4 glass side panes, raked windshield and rear window, 6 pillars and a flat roof. `Hood_Latch` and `Trunk_Latch` are the 2 detail parts (each below the 0.032 m hull minimum, max dimension 0.12 m); the 2 grille slats are hulled at 0.036 m depth to meet the 2 × 0.014 m + 0.004 m core rule. Front and rear bumpers sit at z ±2.37 with plates reaching z ±2.45, and mirrors reach x ±0.925, so the 1.85 × 4.90 × 1.44 m game bounds hold. No lettering, no roof rack, no spoiler, no tinted glass, no chrome trim.

## Size, grid, origin

- W × D × H: 1.85 × 4.90 × 1.44 m (header = part-table bounds = collision box = Done-when bounds).
- Height **1.44 m** to roof top; width **1.85 m** across the mirror housings (body 1.40 m wide, bumpers 1.85 m, fender flares reach x ±0.91); depth **4.90 m** from front plate z -2.45 to rear plate z 2.45. Sheet length is about 4.62 m; the game contract 1.85 × 4.90 × 1.44 m is kept.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `Sedan_Root` at scale 1, rotation 0. No road grid footprint (vehicle). Table positions are model-space rest metres.
- **Nodes (9):** `Sedan_Root` (only empty), child meshes `Sedan_Paint`, `Sedan_ink`, `Sedan_Glass`, `Sedan_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`. **4 materials / 8 draws:** `Sedan_ink` (`ink`), `Sedan_Paint` (`mat_sedan`), `Sedan_Glass` (`mat_sedan_glass`), `Sedan_TailLight` (`mat_sedan_taillight`) and 4 wheel meshes (`mat_sedan`), 1 draw each. Glass and tail lights are real separate meshes so `web/game.js` clears the glass for the seated driver and lights the tail lights for brake glow. The 4 wheels are real meshes named `wheel_FL/FR/RL/RR` attached at the hub origins: `wheel_FL` (-0.80, 0.33, -1.35), `wheel_FR` (0.80, 0.33, -1.35), `wheel_RL` (-0.80, 0.33, 1.35), `wheel_RR` (0.80, 0.33, 1.35); wheel radius 0.33 m (Ø0.66), track 1.60 m, wheelbase 2.70 m. Wheel node origins are the hub centres; tyre and rim vertices are local to the hub so `addGlbWheel` spins and steers them. Wheel parts are not in the ink hull; a dark comic ink ring is painted in the tyre tile and a dark outer lip ring in the rim tile. The old 4 wheel empties are removed.
- **Rider seat fit:** the game uses its own hard-coded sedan seat/hip point for the rig; no seat geometry is built because it would sit inside the closed body shell. The cabin volume spans z -0.90..0.92 and y 0.88..1.35 inside the beltline, glass and pillars.
- 4-door layout: lower body 1.40 m wide (`x ±0.70`), beltline 1.40 m wide; roof 1.38 m wide with no overhang; A-pillars rake from z -0.94 at y 0.88 to z -0.48 at y 1.38; windshield, rear window and front side panes follow that rake; C-pillars sit at z 0.92..1.08.

## Parts (painted meshes: Sedan_Paint, Sedan_Glass, Sedan_TailLight, wheel_FL/FR/RL/RR; one atlas; hull rule in Ink)

### Sedan_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Lower_Body | 4-door lower body shell, rrect12 prism with painted door seams + crease + sill rust | 1.4 × 0.46 × 4.36 | 0, 0.51, 0 | #82947C | 144 | hull |
| Beltline | cabin beltline shell, rrect12 prism with window-sill trim strip + chips | 1.4 × 0.16 × 2.06 | 0, 0.8, 0.09 | #82947C | 144 | hull |
| Hood | hood panel, octagonal prism with rust on front edge | 1.34 × 0.08 × 1.22 | 0, 0.78, -1.55 | #82947C | 60 | hull |
| Cowl | cowl panel, vent slots | 1.36 × 0.08 × 0.14 | 0, 0.86, -0.93 | #6E665C | 24 | hull |
| Trunk | trunk lid, octagonal prism with rust on rear edge | 1.34 × 0.08 × 1.02 | 0, 0.78, 1.61 | #82947C | 60 | hull |
| Roof | roof panel, rrect12 prism, no overhang | 1.38 × 0.08 × 1.16 | 0, 1.4, 0.1 | #82947C | 72 | hull |
| Pillar_A_L | A pillar raked wedge / B and C pillar post | 0.1 × 0.5 × 0.56 | -0.67, 1.13, -0.66 | #82947C | 12 | hull |
| Pillar_A_R | A pillar raked wedge / B and C pillar post | 0.1 × 0.5 × 0.56 | 0.67, 1.13, -0.66 | #82947C | 12 | hull |
| Pillar_B_L | A pillar raked wedge / B and C pillar post | 0.08 × 0.46 × 0.1 | -0.67, 1.12, 0.03 | #82947C | 12 | hull |
| Pillar_B_R | A pillar raked wedge / B and C pillar post | 0.08 × 0.46 × 0.1 | 0.67, 1.12, 0.03 | #82947C | 12 | hull |
| Pillar_C_L | A pillar raked wedge / B and C pillar post | 0.1 × 0.5 × 0.16 | -0.67, 1.12, 1 | #82947C | 12 | hull |
| Pillar_C_R | A pillar raked wedge / B and C pillar post | 0.1 × 0.5 × 0.16 | 0.67, 1.12, 1 | #82947C | 12 | hull |
| Front_Fascia | front or rear fascia, hex prism with lower rust chips | 1.54 × 0.36 × 0.14 | 0, 0.56, -2.25 | #82947C | 56 | hull |
| Grille | faded horizontal-slot grille panel with centre emblem | 0.78 × 0.16 × 0.06 | 0, 0.62, -2.35 | #6B655C | 40 | hull |
| Grille_Bar_1 | raised horizontal grille slat, worn steel | 0.72 × 0.035 × 0.036 | 0, 0.585, -2.38 | #7E8280 | 12 | hull |
| Grille_Bar_2 | raised horizontal grille slat, worn steel | 0.72 × 0.035 × 0.036 | 0, 0.655, -2.38 | #7E8280 | 12 | hull |
| Headlight_L | yellowed headlight lens, rounded bezel, pale reflector band | 0.26 × 0.15 × 0.05 | -0.55, 0.64, -2.335 | #C8BCA2 | 44 | hull |
| Headlight_R | yellowed headlight lens, rounded bezel, pale reflector band | 0.26 × 0.15 × 0.05 | 0.55, 0.64, -2.335 | #C8BCA2 | 44 | hull |
| Turn_Signal_L | amber/ochre turn signal lens | 0.1 × 0.09 × 0.05 | -0.715, 0.56, -2.335 | #B58A46 | 12 | hull |
| Turn_Signal_R | amber/ochre turn signal lens | 0.1 × 0.09 × 0.05 | 0.715, 0.56, -2.335 | #B58A46 | 12 | hull |
| Hood_Latch | hood or trunk latch, worn steel hex prism | 0.12 × 0.03 × 0.06 | 0, 0.835, -2.06 | #7E8280 | 12 | detail |
| Bumper_Front | bumper, octagonal beam with scuff lines | 1.85 × 0.18 × 0.12 | 0, 0.4, -2.37 | #7E8280 | 64 | hull |
| License_Plate_Front | blank license plate, plate + 2 px border + 2 bolt dots | 0.3 × 0.15 × 0.04 | 0, 0.42, -2.43 | #C8BCA2 | 12 | hull |
| Rear_Fascia | front or rear fascia, hex prism with lower rust chips | 1.54 × 0.34 × 0.14 | 0, 0.57, 2.25 | #82947C | 56 | hull |
| Rear_Trim | rear trim strip with muted-red band | 0.7 × 0.1 × 0.04 | 0, 0.67, 2.34 | #6E665C | 12 | hull |
| Bumper_Rear | bumper, octagonal beam with scuff lines | 1.85 × 0.18 × 0.12 | 0, 0.4, 2.37 | #7E8280 | 64 | hull |
| License_Plate_Rear | blank license plate, plate + 2 px border + 2 bolt dots | 0.3 × 0.15 × 0.04 | 0, 0.42, 2.43 | #C8BCA2 | 12 | hull |
| Trunk_Latch | hood or trunk latch, worn steel hex prism | 0.12 × 0.03 × 0.06 | 0, 0.835, 2.06 | #7E8280 | 12 | detail |
| Exhaust | tail pipe, hex prism | 0.06 × 0.06 × 0.2 | -0.45, 0.24, 2.18 | #7E8280 | 20 | hull |
| Side_Trim_L | body side trim strip | 0.04 × 0.07 × 3.6 | -0.715, 0.62, 0 | #6E665C | 12 | hull |
| Side_Trim_R | body side trim strip | 0.04 × 0.07 × 3.6 | 0.715, 0.62, 0 | #6E665C | 12 | hull |
| Door_Handle_FL | door handle, worn steel | 0.05 × 0.04 × 0.14 | -0.725, 0.8, -0.16 | #7E8280 | 12 | hull |
| Door_Handle_FR | door handle, worn steel | 0.05 × 0.04 × 0.14 | 0.725, 0.8, -0.16 | #7E8280 | 12 | hull |
| Door_Handle_RL | door handle, worn steel | 0.05 × 0.04 × 0.14 | -0.725, 0.8, 0.62 | #7E8280 | 12 | hull |
| Door_Handle_RR | door handle, worn steel | 0.05 × 0.04 × 0.14 | 0.725, 0.8, 0.62 | #7E8280 | 12 | hull |
| Mirror_L | side mirror housing with pale glass face | 0.14 × 0.1 × 0.06 | -0.855, 0.94, -0.8 | #6E665C | 12 | hull |
| Mirror_R | side mirror housing with pale glass face | 0.14 × 0.1 × 0.06 | 0.855, 0.94, -0.8 | #6E665C | 12 | hull |
| Mirror_Arm_L | mirror arm | 0.12 × 0.04 × 0.04 | -0.745, 0.9, -0.8 | #6E665C | 16 | hull |
| Mirror_Arm_R | mirror arm | 0.12 × 0.04 × 0.04 | 0.745, 0.9, -0.8 | #6E665C | 16 | hull |
| Fender_FL | fender arch flare, 11-segment arch with chips | 0.23 × 0.43 × 0.86 | -0.795, 0.545, -1.35 | #82947C | 88 | hull |
| Fender_FR | fender arch flare, 11-segment arch with chips | 0.23 × 0.43 × 0.86 | 0.795, 0.545, -1.35 | #82947C | 88 | hull |
| Fender_RL | fender arch flare, 11-segment arch with chips | 0.23 × 0.43 × 0.86 | -0.795, 0.545, 1.35 | #82947C | 88 | hull |
| Fender_RR | fender arch flare, 11-segment arch with chips | 0.23 × 0.43 × 0.86 | 0.795, 0.545, 1.35 | #82947C | 88 | hull |
| Axle_Mount_FL | axle carrier, octagonal | 0.1 × 0.14 × 0.14 | -0.65, 0.33, -1.35 | #6E665C | 44 | hull |
| Axle_Mount_FR | axle carrier, octagonal | 0.1 × 0.14 × 0.14 | 0.65, 0.33, -1.35 | #6E665C | 44 | hull |
| Axle_Mount_RL | axle carrier, octagonal | 0.1 × 0.14 × 0.14 | -0.65, 0.33, 1.35 | #6E665C | 44 | hull |
| Axle_Mount_RR | axle carrier, octagonal | 0.1 × 0.14 × 0.14 | 0.65, 0.33, 1.35 | #6E665C | 44 | hull |

### Sedan_Glass

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Windshield | raked windshield pane (Glass mesh) | 1.3 × 0.5 × 0.52 | 0, 1.13, -0.68 | #7C8A88 | 12 | hull |
| Glass_Rear | raked rear window pane (Glass mesh) | 1.22 × 0.5 × 0.5 | 0, 1.13, 0.93 | #7C8A88 | 12 | hull |
| Glass_Side_FL | side window pane, 0.04 m slab (Glass mesh) | 0.04 × 0.46 × 0.9 | -0.705, 1.12, -0.45 | #7C8A88 | 12 | hull |
| Glass_Side_FR | side window pane, 0.04 m slab (Glass mesh) | 0.04 × 0.46 × 0.9 | 0.705, 1.12, -0.45 | #7C8A88 | 12 | hull |
| Glass_Side_RL | side window pane, 0.04 m slab (Glass mesh) | 0.04 × 0.46 × 0.86 | -0.705, 1.12, 0.49 | #7C8A88 | 12 | hull |
| Glass_Side_RR | side window pane, 0.04 m slab (Glass mesh) | 0.04 × 0.46 × 0.86 | 0.705, 1.12, 0.49 | #7C8A88 | 12 | hull |

### Sedan_TailLight

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tail_Light_L | muted-red brick upper 2/3 + ochre lower 1/3 lens | 0.3 × 0.14 × 0.06 | -0.57, 0.67, 2.35 | #8E4638 | 12 | hull |
| Tail_Light_R | muted-red brick upper 2/3 + ochre lower 1/3 lens | 0.3 × 0.14 × 0.06 | 0.57, 0.67, 2.35 | #8E4638 | 12 | hull |

### wheel_FL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FL | tyre, 32-segment ring, painted dark ink ring in tile | 0.2 × 0.66 × 0.66 | -0.8, 0.33, -1.35 | #5E5A52 | 224 | wheel |
| Rim_FL | dirty-steel wheel rim, 16-sided with spokes + dust band | 0.07 × 0.37 × 0.37 | -0.875, 0.33, -1.35 | #7E8280 | 128 | wheel |

### wheel_FR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_FR | tyre, 32-segment ring, painted dark ink ring in tile | 0.2 × 0.66 × 0.66 | 0.8, 0.33, -1.35 | #5E5A52 | 224 | wheel |
| Rim_FR | dirty-steel wheel rim, 16-sided with spokes + dust band | 0.07 × 0.37 × 0.37 | 0.875, 0.33, -1.35 | #7E8280 | 128 | wheel |

### wheel_RL

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RL | tyre, 32-segment ring, painted dark ink ring in tile | 0.2 × 0.66 × 0.66 | -0.8, 0.33, 1.35 | #5E5A52 | 224 | wheel |
| Rim_RL | dirty-steel wheel rim, 16-sided with spokes + dust band | 0.07 × 0.37 × 0.37 | -0.875, 0.33, 1.35 | #7E8280 | 128 | wheel |

### wheel_RR

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_RR | tyre, 32-segment ring, painted dark ink ring in tile | 0.2 × 0.66 × 0.66 | 0.8, 0.33, 1.35 | #5E5A52 | 224 | wheel |
| Rim_RR | dirty-steel wheel rim, 16-sided with spokes + dust band | 0.07 × 0.37 × 0.37 | 0.875, 0.33, 1.35 | #7E8280 | 128 | wheel |

## Ink (all hulled parts, class thickness 0.014 m)

- **Ink mesh:** `Sedan_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles row (0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m (20 clamped) and ink vertices sourced at or above ground are clamped to y >= 0 (0 grounded); measured max displacement 0.0350 m. Inner faces are deleted after Solidify; output has 1800 tris (same as the 53 hull rows).
- **Hull manifest:** 53 hull, 2 detail parts (63 rows). Hull: Lower_Body, Beltline, Hood, Cowl, Trunk, Roof, Pillar_A_L, Pillar_A_R, Pillar_B_L, Pillar_B_R, Pillar_C_L, Pillar_C_R, Front_Fascia, Grille, Grille_Bar_1, Grille_Bar_2, Headlight_L, Headlight_R, Turn_Signal_L, Turn_Signal_R, Bumper_Front, License_Plate_Front, Rear_Fascia, Rear_Trim, Tail_Light_L, Tail_Light_R, Bumper_Rear, License_Plate_Rear, Exhaust, Side_Trim_L, Side_Trim_R, Door_Handle_FL, Door_Handle_FR, Door_Handle_RL, Door_Handle_RR, Mirror_L, Mirror_R, Mirror_Arm_L, Mirror_Arm_R, Fender_FL, Fender_FR, Fender_RL, Fender_RR, Axle_Mount_FL, Axle_Mount_FR, Axle_Mount_RL, Axle_Mount_RR, Windshield, Glass_Rear, Glass_Side_FL, Glass_Side_FR, Glass_Side_RL, Glass_Side_RR. Detail: Hood_Latch, Trunk_Latch.
- The 8 wheel rows (`Tyre_FL/FR/RL/RR`, `Rim_FL/FR/RL/RR`) are separate spinning wheel meshes and carry **no ink hull** (`Hull` column `wheel`); their dark ring is painted in the tyre/rim tiles. They are excluded from the 1800 ink triangles.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension <= 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the 53 hull parts (1800 tris).
- Painted meshes: `Sedan_Paint` 47 parts / 1728 tris (`mat_sedan`); `Sedan_Glass` 6 parts / 72 tris (`mat_sedan_glass`); `Sedan_TailLight` 2 parts / 24 tris (`mat_sedan_taillight`); `wheel_FL/FR/RL/RR` 2 parts / 352 tris each (`mat_sedan`). Total paint triangles 3232. All share one 1024 px sRGB atlas (`models/sedan/sedan-paint.png`, 8150 bytes, 63 square tiles, used height 794 px, clean horizontal value bands per tile, clean seams/hardware/rust chips, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Atlas luma: saved PNG PIL `convert("L")` min 50 (floor 44+), Rec.709 min 49.76 (floor 40+), whole-atlas mean 107.68 (target 105-115), pixels 80-160 82.4% (target >= 60%), < 80 6.8% (target <= 20%), > 160 10.9% (target <= 12%). Darkest tile `Tyre_FL` mean 90.4 (target >= 85), p10 70.4 / p90 117.4; sage tiles mean 129.9-132.3 (target 124-134). No near-black pixels.
- Painted materials `mat_sedan`, `mat_sedan_glass`, `mat_sedan_taillight`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Material names include `glass` and `taillight` for the game hooks; `mat_sedan_glass` is opaque in the GLB and the game tints it clear at load.

## Collision and use

- Collision box: x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses the sedan footprint box/capsule (1.85 × 4.90 m, height 1.44 m) and a single ground contact. Nothing invisible beyond the bumpers.
- Player use: drivable sedan and parked/traffic cars (`sedan`). Game hooks work with the merged game without a web PR: `mat_sedan_glass` matches `glass` (seated driver visible through tinted glazing), `mat_sedan_taillight` matches `taillight` (brake light glow feeds `brakeLightMats`), and `wheel_FL/FR/RL/RR` are real mesh children at the hub origins (spin and steer). The model uses the vehicle hook waiver (4 materials / 8 draws); non-hook vehicles remain 2 materials / 3 draws. No game code is edited in this PR; local `web/game.js` and `web/weapons.js` edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 4.62 m contradicts game contract 1.85 × 4.90 × 1.44 m; use game numbers. Width 1.85 m is held by the mirror housings at x ±0.925; fender flares reach x ±0.91 and bumpers are 1.85 m wide.
- No lettering: the blank plates (`License_Plate_Front`, `License_Plate_Rear`) carry only a 2 px border and 2 bolt dots; the grille centre emblem is a plain steel rectangle, no badge text.
- Palette swatches and scale/grid notes on the sheet are sheet chrome, not geometry; all rust is clean hard-edged paint chips on hood/trunk/fascia/fender/body/belt tiles (no full-width rust band).
- Sheet 02 shows no roof rack, no rear spoiler, no hood vents, no chrome trim, no vertical grille bars and no tinted glass; none are built.
- Front side glass panes must follow the A-pillar rake (trapezoid in the x plane) and the rear side panes are full-height slabs; all 4 side panes use the `slantx` generator so their outer faces point outward (inverted panes were culled and showed the dark cabin; fixed at the generator).
- Glass panes and tail light prisms are 0.04-0.06 m thick (above the 0.032 m hull minimum); axle carriers protrude past the body sides; only the 2 small latch rows are detail rows.
- No interior seats or dashboard: they would be hidden geometry inside the closed shell and fail the hidden-part check; the hip-point fit only needs the cabin volume.
- Wheel geometry is not in the ink hull (it spins); the dark ring is painted in the tyre tile. The 4 wheel empties and the old 2-material build are removed.
- Rust, door seams, belt crease, bumper scuffs, plate border/bolts, tyre ink ring and rim dust are paint only; matte PBR materials with no roughness or normal maps.

## Done when

- [ ] Bounds: x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- [ ] Collision box matches Bounds: x -0.925..0.925, y 0.00..1.44, z -2.45..2.45 m
- [ ] Budget: paint tris 3232 / cap 6000; ink tris 1800; total 5032 / cap 12000; draws 8 / max 8; materials 4 / max 4; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 53 hull, 2 detail parts (63 rows) (see Ink; 8 wheel rows have no hull)
- [ ] Nodes (9): `Sedan_Root`, `Sedan_Paint`, `Sedan_ink`, `Sedan_Glass`, `Sedan_TailLight`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`; front -Z; all child nodes are meshes; wheel meshes at (-0.80, 0.33, -1.35), (0.80, 0.33, -1.35), (-0.80, 0.33, 1.35), (0.80, 0.33, 1.35), wheel radius 0.33 m; 4 materials / 8 draws (vehicle hook waiver: `mat_sedan_glass` has `glass`, `mat_sedan_taillight` has `taillight`; wheels use `mat_sedan`).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class car passes 11/11 (R01-R11, R09 via scene `audit_vehicle_hook_waiver=vehicle-hooks-v1`); `tools/check_model_spec.py models/specs/sedan.md` PASS; `models/sedan/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min 50 >= 44, Rec.709 min 49.76 >= 40, mean 107.68, 80-160 share 82.4%, <80 share 6.8%, >160 share 10.9% (darkest tile `Tyre_FL` 90.4 / p10 70.4 / p90 117.4; sage tiles 129.9-132.3); clean bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted materials roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; glass material name includes `glass`, tail light material name includes `taillight`.
- [ ] Renders in `renders/sedan/`: `sedan_final_{front,back,side,three_quarter,night_front}.png`, phone shots `sedan_final_ingame_{day,night}_front_{left,right}_390x844.png`, audit-lineup day/night checks `sedan_final_in_audit_lineup_{day,night}.png`, set lineup `sedan_final_in_set_lineup_day.png` beside new buildings/props/raiders, `in_game_run.log` (repo-relative paths + game-hook check), `lineup_run.log`, viewer `renders/sedan/in_game_viewer.html`, render scripts `render_shots.py` + `shoot_ingame.py`; built live in the open Blender window on Air12_Lite (MCP).
- [ ] GLB 319616 bytes, SHA-256 `ec428e9a1ddde457504f89dcb8e6efd6860f632d5dd25066885c450b1210b973`; editable source `models/sedan/sedan.blend` (157630 bytes, packed atlas, 63 separate parts + ink + root, no wheel empties); builder scripts in `models/sedan/build/`.
- [ ] Local `web/game.js` and `web/weapons.js` edits stay uncommitted; other models untouched.
