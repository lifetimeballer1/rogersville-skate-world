# fire-station

- **Ref:** Drive `roger-fire-station-ref-sheet.webp` (id `1D54sNciS1NDKbHiwgL3c37lF2VNlxebd`, sheet `001 ROGER - FIRE STATION`); repo `concept_art/buildings/fire-station.jpg` (older 5-view art). The Drive sheet wins where they disagree. **Id:** `fire-station` (placed in the frozen layout at anchor (2347.6, -2595), yaw 33.9 deg, footprint [16, 12], `collide: true`, `yOffset: 0.37` in `data/game/building_overrides.json`). **File:** `models/fire-station/fire-station.glb`.
- **One line:** Old town fire station No. 2 from the Drive sheet: weathered red brick two-bay station on a concrete plinth, flat roof behind a stepped parapet, cream sectional bay door 1 and raised roll-up bay door 2 with the dusty red truck inside, cream "FIRE STATION No. 2" sign board and round red/brass fire seal, grey-green pedestrian door with brass wall lamp, alarm box and electric box, rear-west hose tower with louvred belfry, gallery railing and slate pyramid roof, east side service doors, grey diesel generator and horizontal fuel tank with surface rust, stone quoins and cornice.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 17.2 × 11.2 × 11.6 m
- **Bounds (x, y, z):** x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- **Collision box:** x -8.6..8.6, y 0..11.6, z -5.6..5.6 m

## Reference sheet (read view by view)

Sheet `001 ROGER - FIRE STATION` (1792 × 1344 webp). Sizes taken from the sheet and used here:

| Sheet panel | Sheet fact / size | Use in the model |
|---|---|---|
| 01 Front elevation (south) | width ≈ 18.4 m; ≈ 7.2 m to parapet; ≈ 11.6 m to tower top | parapet top y 7.05 (raised centre 7.20), tower apex y 11.60; width scaled to the footprint rule (below) |
| 01 Bays | two rectangular apparatus bays, bay 1 closed cream sectional door (5 columns × 5 rows, broken dark glazing row 3, painted "1" twice), bay 2 open with raised cream roll-up door and dusty red truck inside; each bay ≈ 5.0 × 4.2 m on the sheet | bay openings 5.5 × 4.3 m at x -6.30..-0.80 and 0.20..5.70, y 0.55..4.85; roll door raised to y 3.30; truck silhouette inside |
| 01 Sign and emblem | cream sign board ≈ 8.5 × 0.85 m reading "FIRE STATION" + red "No. 2"; square cream plaque above with round red/brass seal | Sign_Board 8.80 × 0.92 m at y 4.98..5.90; Emblem_Board 3.50 × 1.18 m at y 5.92..7.10 |
| 01 Right bay pier | pedestrian door (grey-green, half window, brass handle), wall lamp above, red alarm box left of door, grey electric box right of door, upper window above | Pedestrian_Door 1.10 × 2.20 m, Lamp_Front at y 3.42..3.64, Alarm_Box, Electric_Box, Win_Front_Up 0.90 × 1.20 m |
| 02 Three-quarter (SW corner) | red brick, cream stone quoins at corners, louvred hose tower at the rear corner with gallery railing and slate pyramid roof; tower reads from the street | tower at rear-west corner x -8.6..-5.6, z 2.6..5.6, shaft to y 8.60, belfry 8.90..10.20, gallery deck 10.20..10.38, rails/posts to 10.75, pyramid roof 10.75..11.60; 4 quoin strips on the front corners |
| 03 Side elevation (east) + training yard | length ≈ 16.1 m; service door + lamp near front, small vent high, two tall ground windows, grey diesel generator box, horizontal diesel tank on two saddles with surface rust, side door to bunk gear hall near rear; chain-link training yard beyond | east wall depth 9.8 m; Side_Door_E1, Lamp_E, Generator 1.05 × 1.36 × 1.70 m, Tank 1.10 × 1.05 × 2.60 m on Saddle_1/2 + Tank_Cap, Win_E1/E2 above the tank, Side_Door_E2; training yard is not part of the building (see Sheet traps) |
| 06 Palette | brick red, bay-door cream, truck red faded, concrete grey, brass | atlas hexes: #9E4A3A brick, #E2D6B8 / #D9CCAE cream, #A64B3E truck, #98968E concrete, #C29A46 brass; slate #6C7379, door #87927F, steel #8A8D89 |

Drive sheet vs repo concept art (`concept_art/buildings/fire-station.jpg`): the repo art shows a gabled/sloped roof, chimney, arched bay openings and a tall left tower. The Drive sheet shows a flat roof behind a stepped parapet, rectangular sectional and roll-up bay doors, the cream "FIRE STATION No. 2" board with round seal, a rear-west louvred hose tower with gallery and slate pyramid roof, and the east-side generator and fuel tank. The Drive sheet wins on all of these and the model follows it.

Footprint conflict: the sheet plan is 18.4 × 16.1 m, but the building must not move in the frozen layout and must stay within 10% of the old model (17.186 × 11.14 m) and the README ground footprint (16 × 12 m). The footprint rule wins: the model is 17.2 × 11.2 m (old 17.186 × 11.14: +0.08% / +0.54%; README 16 × 12: +7.5% / -6.7%). The sheet's 0.935 width scale is applied to the front layout; the 9.8 m body depth keeps the sheet's side-wall sequence (door, generator, tank, windows, door) in order with tighter spacing. Heights 7.2 m parapet and 11.6 m tower top are taken from the sheet unscaled.

## Size, grid, origin

- W × D × H: 17.2 × 11.2 × 11.6 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 17.2 × 11.2 m (bounds x ±8.6, z ±5.6): body walls 15.0 × 9.8 m at x ±7.5, z ±4.9; footprint is reached by the cornice/parapet rim and rear-west tower (x -8.6, z +5.6), the east generator/tank/steps (x +8.6) and the concrete plinth front edge (z -5.6). Roof deck y 6.55..6.75, parapet 6.80..7.05, raised centre parapet to 7.20, tower apex 11.60.
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `fire-station`. Front facade faces -Z; east side +X; rear-west hose tower at -X +Z.
- **Mesh nodes (2 draws):** `FireStation_Paint`, `FireStation_ink`. Node contract: root `fire-station`, paint mesh `FireStation_Paint`, ink mesh `FireStation_ink`; preserved source names `FireStation_<Part>` for all 76 parts. The game loads `models/fire-station/fire-station.glb` through `data/game/building_overrides.json` (no per-part node names read).
- Placement unchanged: anchor (2347.6, -2595), yaw 33.9 deg, footprint [16, 12], collide true, yOffset 0.37. Model origin at ground centre (y 0) as before (old model bounds x -8.581..8.605, y 0..8.96, z -5.57..5.57).

## Parts (painted mesh `FireStation_Paint`, one atlas `mat_fire-station`, 1024 px; hull rule in Ink)
### FireStation_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| FireStation_Roof_Flat | flat roof deck, painted standing seams, dusty slate grey | 14.8 × 0.2 × 9.2 | 0, 6.65, 0 | #6C7379 | 16 | hull |
| FireStation_Cornice_F | cream stone cornice band, front | 15.4 × 0.25 × 0.2 | 0, 6.675, -5 | #C9BFA4 | 40 | hull |
| FireStation_Cornice_B | cream stone cornice band, back | 15.4 × 0.25 × 0.2 | 0, 6.675, 5 | #C9BFA4 | 40 | hull |
| FireStation_Cornice_W | cream stone cornice band, west | 0.2 × 0.25 × 9.8 | 7.6, 6.675, 0 | #C9BFA4 | 56 | hull |
| FireStation_Cornice_E | cream stone cornice band, east | 0.2 × 0.25 × 9.8 | -7.6, 6.675, 0 | #C9BFA4 | 56 | hull |
| FireStation_Parapet_F | low brick parapet rim, front | 15.4 × 0.25 × 0.16 | 0, 6.925, -5.02 | #9E4A3A | 24 | hull |
| FireStation_Parapet_B | low brick parapet rim, back | 15.4 × 0.25 × 0.16 | 0, 6.925, 5.02 | #9E4A3A | 24 | hull |
| FireStation_Parapet_W | low brick parapet rim, west | 0.16 × 0.25 × 10.04 | 7.62, 6.925, 0 | #9E4A3A | 40 | hull |
| FireStation_Parapet_E | low brick parapet rim, east | 0.16 × 0.25 × 10.04 | -7.62, 6.925, 0 | #9E4A3A | 40 | hull |
| FireStation_Raised_Parapet | raised stepped front parapet over sign and emblem | 6.8 × 0.4 × 0.2 | 0, 7, -5 | #9E4A3A | 24 | hull |
| FireStation_Parapet_Cap_C | cream stone cap on raised parapet, top at 7.20 m | 7 × 0.1 × 0.28 | 0, 7.15, -5 | #C9BFA4 | 24 | hull |
| FireStation_Tower_Shaft | rear-west hose tower brick shaft with painted corner quoins and louvred vents | 3 × 8.6 × 3 | 7.1, 4.3, 4.1 | #9E4A3A | 136 | hull |
| FireStation_Tower_Band | cream stone tower string course | 3 × 0.3 × 3 | 7.1, 8.75, 4.1 | #C9BFA4 | 24 | hull |
| FireStation_Tower_Belfry | louvred belfry vent stage | 2.6 × 1.3 × 2.6 | 7.1, 9.55, 4.1 | #6E5E50 | 56 | hull |
| FireStation_Tower_Deck | gallery deck plate | 3 × 0.18 × 3 | 7.1, 10.29, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_Rail_F | gallery rail front | 2.8 × 0.3 × 0.1 | 7.1, 10.53, 2.7 | #8A8D89 | 12 | hull |
| FireStation_Tower_Rail_B | gallery rail back | 2.8 × 0.3 × 0.1 | 7.1, 10.53, 5.5 | #8A8D89 | 12 | hull |
| FireStation_Tower_Rail_W | gallery rail west | 0.1 × 0.3 × 2.8 | 8.5, 10.53, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_Rail_E | gallery rail east | 0.1 × 0.3 × 2.8 | 5.7, 10.53, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_1 | roof post on gallery, front-west | 0.14 × 0.37 × 0.14 | 8.3, 10.565, 2.9 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_2 | roof post on gallery, front-east | 0.14 × 0.37 × 0.14 | 5.9, 10.565, 2.9 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_3 | roof post on gallery, back-west | 0.14 × 0.37 × 0.14 | 8.3, 10.565, 5.3 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_4 | roof post on gallery, back-east | 0.14 × 0.37 × 0.14 | 5.9, 10.565, 5.3 | #8A8D89 | 12 | hull |
| FireStation_Tower_Roof | slate pyramid tower roof, apex 11.60 m | 2.5 × 0.85 × 2.5 | 7.1, 11.175, 4.1 | #5F666C | 16 | hull |
| FireStation_Bay1_Door | closed cream sectional bay door 1, 4x4 panels, broken glazing row, painted 1s | 5.5 × 4.3 × 0.14 | 3.55, 2.7, -4.83 | #E2D6B8 | 72 | hull |
| FireStation_Bay2_RollDoor | raised cream roll-up bay door 2 slats, painted 2 | 5.5 × 1.55 × 0.14 | -2.95, 4.075, -4.83 | #E2D6B8 | 40 | hull |
| FireStation_Bay2_Wall_A | bay 2 interior side wall, west | 0.35 × 4.35 × 6.7 | -0.375, 2.725, -1.55 | #7A6A5C | 40 | hull |
| FireStation_Bay2_Wall_B | bay 2 interior side wall, east | 0.35 × 4.35 × 6.7 | -5.525, 2.725, -1.55 | #7A6A5C | 40 | hull |
| FireStation_Bay2_Back | bay 2 interior back wall, dark dusty brick | 5.5 × 4.35 × 0.4 | -2.95, 2.725, 2 | #7A6A5C | 40 | hull |
| FireStation_Bay2_Ceiling | bay 2 interior ceiling | 5.5 × 0.35 × 7.1 | -2.95, 5.075, -1.35 | #66584C | 24 | hull |
| FireStation_Truck_Body | dusty faded-red fire truck silhouette inside bay 2 | 2.2 × 1.8 × 2.6 | -2.05, 1.45, -2.1 | #A64B3E | 40 | hull |
| FireStation_Pedestrian_Door | pale grey-green pedestrian door, half window, brass handle | 1.1 × 2.2 × 0.14 | -6.6, 1.65, -4.89 | #87927F | 40 | hull |
| FireStation_Win_Front_Up | upper front window above pedestrian door, dusty glass, stone sill | 0.9 × 1.2 × 0.14 | -6.65, 5.65, -4.91 | #46545E | 24 | hull |
| FireStation_Lamp_Front | brass wall lamp over pedestrian door (unlit) | 0.34 × 0.22 × 0.24 | -6.6, 3.53, -4.97 | #C29A46 | 12 | hull |
| FireStation_Lamp_Front_Arm | wall lamp gooseneck arm | 0.09 × 0.3 × 0.1 | -6.6, 3.77, -4.95 | #8A8D89 | 12 | hull |
| FireStation_Alarm_Box | faded red fire alarm call box beside pedestrian door | 0.34 × 0.58 × 0.14 | -5.87, 2.62, -4.95 | #B1483B | 12 | hull |
| FireStation_Electric_Box | grey electrical box right of pedestrian door | 0.32 × 0.55 × 0.12 | -7.33, 2.55, -4.95 | #8A8D89 | 12 | hull |
| FireStation_Front_Lamp_1 | bay 1 header wall fixture | 0.24 × 0.2 × 0.12 | 3.55, 5.05, -4.95 | #8A8D89 | 12 | hull |
| FireStation_Front_Lamp_2 | bay 2 header wall fixture | 0.24 × 0.2 × 0.12 | -2.95, 5.05, -4.95 | #8A8D89 | 12 | hull |
| FireStation_Sign_Board | cream sign board, original art FIRE STATION No. 2 | 8.8 × 0.92 × 0.14 | 0.3, 5.44, -4.97 | #E2D6B8 | 12 | hull |
| FireStation_Emblem_Board | cream emblem plaque with round red and brass fire seal | 3.5 × 1.18 × 0.16 | 0.3, 6.51, -4.98 | #E2D6B8 | 12 | hull |
| FireStation_Side_Door_E1 | east side service door near front, grey-green with window | 0.14 × 2.2 × 1.1 | -7.57, 1.65, -3.75 | #87927F | 40 | hull |
| FireStation_Side_Door_E2 | east side door to bunk gear hall near rear | 0.14 × 2.2 × 1 | -7.57, 1.65, 3.75 | #87927F | 40 | hull |
| FireStation_Lamp_E | brass wall lamp over east service door | 0.16 × 0.22 × 0.34 | -7.69, 3.53, -3.75 | #C29A46 | 12 | hull |
| FireStation_Lamp_E_Arm | east wall lamp arm | 0.3 × 0.2 × 0.09 | -7.66, 3.72, -3.75 | #8A8D89 | 12 | hull |
| FireStation_Win_E1 | east side tall dusty window above tank, first | 0.14 × 1.6 × 0.9 | -7.5, 3.05, 0.45 | #46545E | 24 | hull |
| FireStation_Win_E2 | east side tall dusty window above tank, second | 0.14 × 1.6 × 0.9 | -7.5, 3.05, 2.05 | #46545E | 24 | hull |
| FireStation_Win_W1 | west side tall window, first | 0.14 × 1.7 × 0.9 | 7.5, 2.65, -1.45 | #46545E | 24 | hull |
| FireStation_Win_W2 | west side tall window, second | 0.14 × 1.7 × 0.9 | 7.5, 2.65, 0.35 | #46545E | 24 | hull |
| FireStation_Win_W3 | west side small high window near front | 0.14 × 0.7 × 0.7 | 7.5, 5.05, -2.9 | #46545E | 24 | hull |
| FireStation_Downspout_E1 | east downspout near front corner | 0.12 × 5.9 × 0.12 | -7.56, 3.5, -4.8 | #8A8D89 | 12 | hull |
| FireStation_Downspout_E2 | east downspout near rear corner | 0.12 × 5.9 × 0.12 | -7.56, 3.5, 4.8 | #8A8D89 | 12 | hull |
| FireStation_Downspout_W1 | west downspout near front corner | 0.12 × 5.9 × 0.12 | 7.56, 3.5, -4.8 | #8A8D89 | 12 | hull |
| FireStation_Front_Pier_W | front wall west corner pier, weathered red brick | 1.2 × 6 × 0.35 | 6.9, 3.55, -4.725 | #9E4A3A | 104 | hull |
| FireStation_Front_Bay1_Header | front brick spandrel over bay 1 | 5.5 × 1.7 × 0.35 | 3.55, 5.7, -4.725 | #9E4A3A | 40 | hull |
| FireStation_Front_Pier_M | front brick pier between bays 1 and 2 | 1 × 6 × 0.35 | 0.3, 3.55, -4.725 | #9E4A3A | 104 | hull |
| FireStation_Front_Bay2_Header | front brick spandrel over bay 2 | 5.5 × 1.7 × 0.35 | -2.95, 5.7, -4.725 | #9E4A3A | 40 | hull |
| FireStation_Front_Pier_E1 | front brick pier left of pedestrian door | 0.35 × 6 × 0.35 | -5.875, 3.55, -4.725 | #9E4A3A | 104 | hull |
| FireStation_Front_Pier_E_Upper | front brick spandrel above pedestrian door | 1.1 × 3.8 × 0.35 | -6.6, 4.65, -4.725 | #9E4A3A | 40 | hull |
| FireStation_Front_Pier_E2 | front brick pier right of pedestrian door | 0.35 × 6 × 0.35 | -7.325, 3.55, -4.725 | #9E4A3A | 104 | hull |
| FireStation_Wall_E | east side brick wall, 9.8 m deep, weathered base and weeds painted | 0.35 × 6 × 9.8 | -7.325, 3.55, 0 | #9E4A3A | 120 | hull |
| FireStation_Wall_W | west side brick wall, 9.8 m deep, weathered base and weeds painted | 0.35 × 6 × 9.8 | 7.325, 3.55, 0 | #9E4A3A | 120 | hull |
| FireStation_Wall_Back | rear brick wall, plain weathered brick (no rear elevation on sheet) | 14.3 × 6 × 0.35 | 0, 3.55, 4.725 | #9E4A3A | 104 | hull |
| FireStation_Quoin_FW | cream stone corner quoin strip, front-west | 0.44 × 6 × 0.16 | 7.28, 3.55, -4.98 | #D9C9A6 | 40 | hull |
| FireStation_Quoin_FE | cream stone corner quoin strip, front-east | 0.44 × 6 × 0.16 | -7.28, 3.55, -4.98 | #D9C9A6 | 40 | hull |
| FireStation_Quoin_WF | cream stone corner quoin strip wrapping west side | 0.16 × 6 × 0.44 | 7.58, 3.55, -4.68 | #D9C9A6 | 40 | hull |
| FireStation_Quoin_EF | cream stone corner quoin strip wrapping east side | 0.16 × 6 × 0.44 | -7.58, 3.55, -4.68 | #D9C9A6 | 40 | hull |
| FireStation_Foundation | concrete plinth and front threshold slab, stained with weeds in cracks | 15.5 × 0.55 × 10.75 | 0, 0.275, -0.225 | #98968E | 120 | hull |
| FireStation_Step_E1 | concrete step at east service door 1 | 0.46 × 0.3 × 1.3 | -7.87, 0.15, -3.75 | #98968E | 12 | hull |
| FireStation_Step_E2 | concrete step at east side door 2 | 0.46 × 0.3 × 1.2 | -7.87, 0.15, 3.75 | #98968E | 12 | hull |
| FireStation_Pad_Gen | concrete pad under generator | 1.1 × 0.14 × 1.9 | -8.05, 0.07, -1.9 | #98968E | 12 | hull |
| FireStation_Generator | grey diesel generator box on pad, vents, gauge and panel lines painted | 1.05 × 1.36 × 1.7 | -8.075, 0.82, -1.9 | #8A8D89 | 40 | hull |
| FireStation_Saddle_1 | fuel tank saddle, front | 0.85 × 0.6 × 0.3 | -8, 0.3, -0.3 | #8A8D89 | 12 | hull |
| FireStation_Saddle_2 | fuel tank saddle, rear | 0.85 × 0.6 × 0.3 | -8, 0.3, 1.6 | #8A8D89 | 12 | hull |
| FireStation_Tank | horizontal diesel fuel tank on saddles, capped, surface rust | 1.1 × 1.05 × 2.6 | -8.05, 1.125, 0.65 | #8E8B82 | 32 | hull |
| FireStation_Tank_Cap | fuel tank filler cap on top | 0.32 × 0.18 × 0.32 | -8.05, 1.72, 0.25 | #8A8D89 | 12 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `FireStation_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 76 hull, 0 detail parts (76 rows). Hull: FireStation_Roof_Flat, FireStation_Cornice_F, FireStation_Cornice_B, FireStation_Cornice_W, FireStation_Cornice_E, FireStation_Parapet_F, FireStation_Parapet_B, FireStation_Parapet_W, FireStation_Parapet_E, FireStation_Raised_Parapet, FireStation_Parapet_Cap_C, FireStation_Tower_Shaft, FireStation_Tower_Band, FireStation_Tower_Belfry, FireStation_Tower_Deck, FireStation_Tower_Rail_F, FireStation_Tower_Rail_B, FireStation_Tower_Rail_W, FireStation_Tower_Rail_E, FireStation_Tower_Post_1, FireStation_Tower_Post_2, FireStation_Tower_Post_3, FireStation_Tower_Post_4, FireStation_Tower_Roof, FireStation_Bay1_Door, FireStation_Bay2_RollDoor, FireStation_Bay2_Wall_A, FireStation_Bay2_Wall_B, FireStation_Bay2_Back, FireStation_Bay2_Ceiling, FireStation_Truck_Body, FireStation_Pedestrian_Door, FireStation_Win_Front_Up, FireStation_Lamp_Front, FireStation_Lamp_Front_Arm, FireStation_Alarm_Box, FireStation_Electric_Box, FireStation_Front_Lamp_1, FireStation_Front_Lamp_2, FireStation_Sign_Board, FireStation_Emblem_Board, FireStation_Side_Door_E1, FireStation_Side_Door_E2, FireStation_Lamp_E, FireStation_Lamp_E_Arm, FireStation_Win_E1, FireStation_Win_E2, FireStation_Win_W1, FireStation_Win_W2, FireStation_Win_W3, FireStation_Downspout_E1, FireStation_Downspout_E2, FireStation_Downspout_W1, FireStation_Front_Pier_W, FireStation_Front_Bay1_Header, FireStation_Front_Pier_M, FireStation_Front_Bay2_Header, FireStation_Front_Pier_E1, FireStation_Front_Pier_E_Upper, FireStation_Front_Pier_E2, FireStation_Wall_E, FireStation_Wall_W, FireStation_Wall_Back, FireStation_Quoin_FW, FireStation_Quoin_FE, FireStation_Quoin_WF, FireStation_Quoin_EF, FireStation_Foundation, FireStation_Step_E1, FireStation_Step_E2, FireStation_Pad_Gen, FireStation_Generator, FireStation_Saddle_1, FireStation_Saddle_2, FireStation_Tank, FireStation_Tank_Cap. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core); thin parts at the limit: lamp arms 0.09 m, rails 0.10 m, downspouts 0.12 m, boxes/doors/sign/emblem 0.12-0.16 m, steps 0.30 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_fire-station`: one 1024 px sRGB hand-painted atlas `models/fire-station/fire-station-paint.png`, 76 tiles (one per part, rectangular where the part is long: Sign_Board 512 × 96, Bay2_RollDoor 160 × 56, piers 48 × 112, doors 80 × 112); every tile has 3 hard value bands, hatching on the dark step, edge wear, chips and rust; palette from sheet 06; lettering only from the sheet's own sign art ("FIRE STATION No. 2", bay digits "1" and "2"); roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas PIL L min ≥ 44, mean 86-130, no near-black roofs (roof tile mean ≥ 80). Ink growth cap 0.045 m, ink top clamped at 11.630 m.

## Collision and use

- Collision box: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m — matches Bounds and part-table AABB.
- Game collision: existing override footprint [16, 12], clear [76, 40], pad 1.0, collide true, `yOffset` 0.37; mesh stays inside the 17.2 × 11.2 m envelope and does not move from its placed spot.
- Player use: old town fire station landmark, T1 building, visible from the street with the hose tower reading as a route marker; front bays face the street on -Z, east side (generator, fuel tank, service doors) is the public side, training yard is not modelled.

## Sheet traps

- Drive sheet beats repo concept art: flat roof with stepped parapet (not gable/chimney), rectangular bay openings (not arched), hose tower at rear-west corner with gallery + slate pyramid roof (not a chunky left front tower), training yard and fence excluded.
- Footprint rule beats sheet plan: 18.4 × 16.1 m sheet plan would break the 10% footprint rule; model stays 17.2 × 11.2 m, unchanged placement.
- No baked apron or training yard: the sheet's front concrete apron with yellow lines and the chain-link training yard with low walls/props are ground dressing, not building geometry. The only ground parts are the concrete plinth/threshold slab within the footprint, the two east door steps, the generator pad and the tank saddles (same allowance as other rebuilt buildings' stoops/steps). No yellow line paint, no fence, no flag (sheet note: "no flag, rope frayed").
- Lettering only from the sheet's own sign art: "FIRE STATION" + red "No. 2" on the sign board and "1" / "2" on the bay doors; the emblem is a red/brass seal with no text.
- Ink at 0.030 m: every hull part is at least 0.064 m thick; thin trim is hulled at 0.09-0.16 m, not detail.
- Tower is not floating: shaft runs from ground y 0 to 8.60 through the roof; band, belfry, deck, rails/posts and pyramid roof stack in 0.02 m contact; no hidden parts (interior bay 2 room is built from separate wall/ceiling boxes, not one enclosing box).
- Interior bay 2 is a real opening with its own floor (plinth top), walls, back wall, ceiling and a dusty truck silhouette; bay 1 is closed; bay 2 roll door is raised to y 3.30 with the truck visible below.
- Near-black is banned: slate roofs stay at slate grey #545B61..#878E94, interior bay tile around #5C4E44..#93806E, ink is only the hull shell #2A1C14.

## Done when

- [ ] Bounds: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- [ ] Collision box matches Bounds: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- [ ] Budget: paint tris 2744 / cap 6000; ink tris 2744; total 5488 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 76 hull, 0 detail parts (76 rows)

## Region order (roof → doors → walls → ground)

1. Roof first: roof deck, cornices, parapets, raised centre parapet and cap, hose tower (shaft, band, belfry, gallery deck/rails/posts, slate pyramid roof) — 24 parts, 724 tris. Checked against sheet 01/02.
2. Doors next: bay 1 sectional door, bay 2 roll-up door, bay 2 interior and truck, pedestrian door, upper window, lamp, alarm box, electric box, header fixtures, sign board, emblem board, east side doors, lamps, windows, downspouts — 29 parts, 716 tris. Checked against sheet 01/03.
3. Walls: front piers and headers, east/west/rear walls, corner quoin strips — 14 parts, 1040 tris. Checked against sheet 01/02/03.
4. Ground last: concrete plinth and threshold slab, east door steps, generator pad and generator, tank saddles, fuel tank and cap — 9 parts, 264 tris. Checked against sheet 01/03.
