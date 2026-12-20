# fire-station

- **Ref:** Drive `roger-fire-station-ref-sheet.webp` (id `1D54sNciS1NDKbHiwgL3c37lF2VNlxebd`, sheet `001 ROGER - FIRE STATION`); repo `concept_art/buildings/fire-station.jpg` (older 5-view art). The Drive sheet wins where they disagree. **Id:** `fire-station` (placed in the frozen layout at anchor (2347.6, -2595), yaw 33.9 deg, footprint [16, 12], `collide: true`, `yOffset: 0.37` in `data/game/building_overrides.json`). **File:** `models/fire-station/fire-station.glb`.
- **One line:** Old town fire station No. 2 from the Drive sheet: weathered red brick two-bay station on a low concrete plinth, full 17.2 m front facade with bay 1 closed cream sectional door and bay 2 raised roll-up door with the dusty red truck inside, cream "FIRE STATION No. 2" sign board and red Maltese cross with round brass medallion on a cream plaque, stepped brick parapet with stone copings (SW pier 2.96 m, centre block 6.2 m, right step 0.9 m, SE pier 1.41 m), double grey-green pedestrian door with two concrete steps, upper window 1.5 x 1.85 m with proud stone lintel and sill, proud stone lintels and sills on all 8 windows and 5 person doors, brass wall lamp, red alarm box, black mailbox 0.55 x 0.45 m, conduit and junction box, rear-west hose tower with brick shaft, open gallery pipe railing, hooped drum, pyramidal slate roof on 4 posts and finial ball, east side service doors (door 1 green glazed, door 2 plain grey) with lamps and two 0.15 m treads each, high louver, grey diesel generator and horizontal fuel tank with surface rust, back door and two back windows with concrete step, west rear door next to the tower with concrete step, stone cornice, stained brick corners, two east downspouts with hoppers and shoes.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 17.2 × 11.2 × 11.6 m
- **Bounds (x, y, z):** x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- **Collision box:** x -8.6..8.6, y 0..11.6, z -5.6..5.6 m

## Reference sheet (read view by view)

Sheet `001 ROGER - FIRE STATION` (1792 × 1344 webp). Sizes taken from the sheet and used here:

| Sheet panel | Sheet fact / size | Use in the model |
|---|---|---|
| 01 Front elevation (south) | width ≈ 18.4 m; parapet 6.48-7.92 m; tower 10.44-12.76 m | parapet 7.05 main, SW pier 2.96 m at 7.20, centre block 6.2 m at 7.90, right step 0.9 m at 7.60, SE pier 1.41 m at 7.35, tower top 11.60; width scaled to the footprint rule (below) |
| 01 Bays | two rectangular apparatus bays; fractions 0-33 % bay 1 (0.5 m corner pier), 33-41 % middle pier, 41-74 % bay 2, 74-100 % right section; sills at the apron, tops 4.25 m | on the 17.2 m front: bay 1 x 2.924..8.10 (0.5 m corner pier 8.10..8.60), pier x 1.548..2.924 (1.376 m), bay 2 x -4.128..1.548 (5.676 m), right section x -8.60..-4.128 (4.472 m); both bay openings y 0..4.25; roll door lower edge 2.90; bay lintels are proud stone bands y 4.25..4.47 |
| 01 Sign and emblem | cream sign about 10.1 × 0.65 m centred 6.3 m from the left corner at y 5.0-5.7; cream plaque 4.2 × 1.6 m above with a red Maltese cross (4 broad flared arms) and round brass medallion | Sign_Board 10.10 × 0.65 m at x 2.30 (6.3 m from left corner), y 5.025..5.675; Emblem_Board 4.10 × 1.61 m at x 2.00 (sheet 4.5-8.7, x -0.05..4.05), y 5.88..7.49 on the centre parapet block |
| 01 Right bay pier | pedestrian double door 1.85 m (two 0.9 m leaves) with 2 concrete steps, wall lamp, red alarm box 0.9 × 0.7 m at y 0.9-1.6 left of door, black mailbox right of door, junction box and conduit, upper window 1.5 × 1.85 m incl. proud stone lintel and sill at y 4.45-6.30 (glass 1.2 × 1.25), x 15.0-16.5 | Ped_Door_A/B 0.90 × 2.20 m each, Step_Ped_1/2, Lintel_Ped, Sill_Ped, Lamp_Front, Alarm_Box, Mailbox_Black 0.55 × 0.45 m at x -7.92, Junction_Box, Conduit_F, Win_Front_Up (glass 1.2 × 1.25 at 4.75-6.00) + Win_Front_Up_Board + proud stone Win_Front_Up_Lintel/Sill; grey Electric_Box on the east wall low near the rear door |
| 02 Three-quarter (SW corner) | red brick with stained corner bricks (no cream quoins), hose tower at the rear corner: brick shaft, open gallery with 1.0 m pipe railing, hooped drum about 1.7 m dia × 1.6 m, pyramidal slate roof on 4 posts with finial rod and ball | tower centre x 7.03, z 4.10: shaft 0..8.60 (2.86 wide × 2.60 deep), stone band 8.60..8.90, deck 8.90..9.06, railing top 10.06 (8 posts, top + mid rail), drum 9.06..10.66 with 3 hoops, roof posts 9.06..10.76, pyramid 10.76..11.48, finial rod + ball to 11.60; high louvers 0.9 × 0.9 m with 6 slats at y 7.75-8.65 on west and front faces, west hatch 0.6 × 0.8 m at y 2.6-3.4, low west vent 0.4 × 0.5 m at 4.2 m |
| 03 Side elevation (east) + training yard | length ≈ 16.1 m; service door + lamp near front, high louver 0.5 × 0.6 m at 4.6-5.2 m, two tall ground windows, grey diesel generator box, horizontal diesel tank on two saddles, second door (plain grey) + lamp near rear, downspouts with hopper heads and shoes | east wall depth 9.8 m: Side_Door_E1 (z -3.75) + Lamp_E, Louver_E at z -2.60 y 4.60..5.20, Win_E1/E2 (z 0.45, 2.05) with proud stone lintels/sills, Generator 1.05 × 1.36 × 1.70 m, Tank 1.10 × 1.05 × 2.60 m on Saddle_1/2 + Tank_Cap, Side_Door_E2 (z 3.75, grey) + Lamp_E2 with two 0.15 m treads (Step_E1/E1b_Low, Step_E2/E2b_Low), Downspout_E1 (SE corner, edge 0.06 m from the wing corner) / E2 + Hopper_E1/E2 + shoes; training yard is not part of the building (see Sheet traps) |
| 01/02 other wall openings | back wall door FS-44 1.0 × 2.1 m at x -4.10..-3.10 and two windows 0.74 × 0.84 m at x 2.93..3.67 and x -0.97..-0.23; west wall rear door FS-43 1.0 × 2.1 m next to the tower | Back_Door, Back_Win_1, Back_Win_2 on the back wall (z 4.97) with proud stone lintels/sills and Step_Back; Rear_Door_W at z 1.95, x 7.57 with lintel/sill and Step_Rear_W; Win_W3 small high window 0.55 × 0.65 m at y 4.20-4.85 near the tower (z 1.85) with lintel/sill |
| 06 Palette | brick red, bay-door cream, truck red faded, concrete grey, brass | darkened flat band ramps so the atlas mean sits in the 100-110 gate: brick #B8604C / #9C4838 / #7A362A, cream #ACA086 / #8E826A / #6C6250, concrete #94928A / #78766E / #5C5B55, slate #9AA1A7 / #80878D / #666D73, steel #949791 / #747772 / #565954, brass #C29E52 / #A27E38 / #745A28, truck #BC6652 / #A04A3C / #7A342A, glass #6A7882 / #4E5C66 / #38434B, door #96A28E / #7A8674 / #5C6858, red #CA6654 / #AA4436 / #843228 |

Drive sheet vs repo concept art (`concept_art/buildings/fire-station.jpg`): the repo art shows a gabled/sloped roof, chimney, arched bay openings and a tall left tower. The Drive sheet shows a flat roof behind a stepped parapet, rectangular sectional and roll-up bay doors, the cream "FIRE STATION No. 2" board with a Maltese-cross plaque, a rear-west hose tower with open gallery, drum and slate pyramid roof, and the east-side generator and fuel tank. The Drive sheet wins on all of these and the model follows it.

Footprint conflict: the sheet plan is 18.4 × 16.1 m, but the building must not move in the frozen layout and must stay within 10% of the old model (17.186 × 11.14 m) and the README ground footprint (16 × 12 m). The footprint rule wins: the model is 17.2 × 11.2 m (old 17.186 × 11.14: +0.08% / +0.54%; README 16 × 12: +7.5% / -6.7%). The front facade spans the full 17.2 m footprint width so the sheet fractions (0-33 / 33-41 / 41-74 / 74-100 %) apply directly; the body side walls stay 9.8 m deep with the sheet's side-wall sequence (door, generator, tank, windows, door). Heights follow the sheet height window: parapet blocks 7.20-7.90 m, tower top 11.60 m.

## Size, grid, origin

- W × D × H: 17.2 × 11.2 × 11.6 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 17.2 × 11.2 m (bounds x ±8.6, z ±5.6): front facade x ±8.6 at z -4.9..-4.55 (corner wings 1.1 m beyond the body side walls at x ±7.5); body walls 15.0 × 9.8 m at x ±7.5, z ±4.9; footprint is reached by the front facade/cornice/copings (x ±8.6), the front pedestrian steps (z -5.6), the rear-west tower (z +5.6), and the east generator/tank/pad (x -8.6). Roof deck y 6.55..6.75, cornice 6.55..6.80, main parapet to 7.05, stepped blocks to 7.20 / 7.90 / 7.60 / 7.40, tower apex 11.48, finial ball top 11.60.
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `fire-station`. Front facade faces -Z; tower at +X +Z.
- **Mesh nodes (2 draws):** `FireStation_Paint`, `FireStation_ink`. Node contract: root `fire-station`, paint mesh `FireStation_Paint`, ink mesh `FireStation_ink`; preserved source names `FireStation_<Part>` for all 155 parts. The game loads `models/fire-station/fire-station.glb` through `data/game/building_overrides.json` (no per-part node names read).
- Placement unchanged: anchor (2347.6, -2595), yaw 33.9 deg, footprint [16, 12], collide true, yOffset 0.37. Model origin at ground centre (y 0) as before (old model bounds x -8.581..8.605, y 0..8.96, z -5.57..5.57).

## Parts (painted mesh `FireStation_Paint`, one atlas `mat_fire-station`, 1024 px; hull rule in Ink)
### FireStation_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| FireStation_Roof_Flat | flat roof deck, painted standing seams, dusty slate grey | 14.8 × 0.2 × 9.2 | 0, 6.65, 0 | #6C7379 | 16 | hull |
| FireStation_Roof_Wing_A | flat roof filler over front-left corner wing | 1.2 × 0.2 × 0.65 | 8, 6.65, -4.575 | #6C7379 | 16 | hull |
| FireStation_Roof_Wing_B | flat roof filler over front-right corner wing | 1.2 × 0.2 × 0.65 | -8, 6.65, -4.575 | #6C7379 | 16 | hull |
| FireStation_Cornice_F | cream stone cornice band, front (full 17.2 m facade) | 17.2 × 0.25 × 0.2 | 0, 6.675, -5 | #C9BFA4 | 40 | hull |
| FireStation_Cornice_B | cream stone cornice band, back | 15.4 × 0.25 × 0.2 | 0, 6.675, 5 | #C9BFA4 | 40 | hull |
| FireStation_Cornice_W | cream stone cornice band, west | 0.2 × 0.25 × 9.8 | 7.6, 6.675, 0 | #C9BFA4 | 56 | hull |
| FireStation_Cornice_E | cream stone cornice band, east | 0.2 × 0.25 × 9.8 | -7.6, 6.675, 0 | #C9BFA4 | 56 | hull |
| FireStation_Parapet_F | low brick parapet rim, front (brick below stone coping) | 17.2 × 0.15 × 0.16 | 0, 6.875, -5.02 | #9E4A3A | 24 | hull |
| FireStation_Parapet_B | low brick parapet rim, back | 15.4 × 0.15 × 0.16 | 0, 6.875, 5.02 | #9E4A3A | 24 | hull |
| FireStation_Parapet_W | low brick parapet rim, west | 0.16 × 0.15 × 10.04 | 7.62, 6.875, 0 | #9E4A3A | 40 | hull |
| FireStation_Parapet_E | low brick parapet rim, east | 0.16 × 0.15 × 10.04 | -7.62, 6.875, 0 | #9E4A3A | 40 | hull |
| FireStation_Coping_F | proud stone coping on front parapet rim, top 7.05 m | 17.2 × 0.1 × 0.26 | 0, 7, -5.03 | #C9BFA4 | 40 | hull |
| FireStation_Coping_B | proud stone coping on back parapet rim | 15.4 × 0.1 × 0.26 | 0, 7, 5.03 | #C9BFA4 | 40 | hull |
| FireStation_Coping_W | proud stone coping on west parapet rim | 0.26 × 0.1 × 10.3 | 7.62, 7, 0 | #C9BFA4 | 40 | hull |
| FireStation_Coping_E | proud stone coping on east parapet rim | 0.26 × 0.1 × 10.3 | -7.62, 7, 0 | #C9BFA4 | 40 | hull |
| FireStation_Pier_SW_Brick | stepped parapet SW pier brick, 2.96 m wide (sheet 0-2.96 m), brick top 7.10 | 2.96 × 0.3 × 0.24 | 7.12, 6.95, -5 | #9E4A3A | 24 | hull |
| FireStation_Pier_SW_Coping | stone coping on SW pier, top 7.20 m | 2.96 × 0.1 × 0.3 | 7.12, 7.15, -5 | #C9BFA4 | 24 | hull |
| FireStation_Centre_Parapet_Brick | raised centre parapet block, 6.2 m wide (sheet 3.0-9.2 m -> x -0.6..5.6), brick top 7.80 | 6.2 × 1 × 0.24 | 2.5, 7.3, -5 | #9E4A3A | 40 | hull |
| FireStation_Centre_Parapet_Coping | stone coping on centre parapet block, top 7.90 m | 6.2 × 0.1 × 0.3 | 2.5, 7.85, -5 | #C9BFA4 | 40 | hull |
| FireStation_Right_Step_Brick | stepped parapet right step brick, 0.9 m wide centred -4.44, brick top 7.50 | 0.9 × 0.7 × 0.24 | -4.44, 7.15, -5 | #9E4A3A | 24 | hull |
| FireStation_Right_Step_Coping | stone coping on right step, top 7.60 m | 0.9 × 0.1 × 0.3 | -4.44, 7.55, -5 | #C9BFA4 | 24 | hull |
| FireStation_Pier_SE_Brick | stepped parapet SE pier brick, 1.41 m wide, brick top 7.25 | 1.41 × 0.45 × 0.24 | -7.895, 7.025, -5 | #9E4A3A | 24 | hull |
| FireStation_Pier_SE_Coping | stone coping on SE pier, top 7.35 m | 1.41 × 0.1 × 0.3 | -7.895, 7.3, -5 | #C9BFA4 | 24 | hull |
| FireStation_Tower_Shaft | rear-west hose tower brick shaft 2.86 x 2.60 x 8.60 m, stained brick corners | 2.86 × 8.6 × 2.6 | 7.03, 4.3, 4.1 | #9E4A3A | 136 | hull |
| FireStation_Tower_Band | cream stone tower string course under the gallery | 3 × 0.3 × 3 | 7.03, 8.75, 4.1 | #C9BFA4 | 24 | hull |
| FireStation_Tower_Deck | open gallery deck plate, top 9.06 m | 3 × 0.16 × 3 | 7.03, 8.98, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_Rail_F | gallery pipe railing top rail, front (1.0 m high) | 2.8 × 0.08 × 0.09 | 7.03, 10.02, 2.7 | #8A8D89 | 12 | hull |
| FireStation_Tower_Rail_B | gallery pipe railing top rail, back | 2.8 × 0.08 × 0.09 | 7.03, 10.02, 5.5 | #8A8D89 | 12 | hull |
| FireStation_Tower_Rail_W | gallery pipe railing top rail, west | 0.09 × 0.08 × 2.8 | 5.63, 10.02, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_Rail_E | gallery pipe railing top rail, east | 0.09 × 0.08 × 2.8 | 8.43, 10.02, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_MidRail_F | gallery pipe railing mid rail, front | 2.8 × 0.08 × 0.08 | 7.03, 9.51, 2.7 | #8A8D89 | 12 | hull |
| FireStation_Tower_MidRail_B | gallery pipe railing mid rail, back | 2.8 × 0.08 × 0.08 | 7.03, 9.51, 5.5 | #8A8D89 | 12 | hull |
| FireStation_Tower_MidRail_W | gallery pipe railing mid rail, west | 0.08 × 0.08 × 2.8 | 5.63, 9.51, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_MidRail_E | gallery pipe railing mid rail, east | 0.08 × 0.08 × 2.8 | 8.43, 9.51, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_1 | gallery railing post, front-west | 0.09 × 1 × 0.09 | 5.63, 9.56, 2.7 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_2 | gallery railing post, front-east | 0.09 × 1 × 0.09 | 8.43, 9.56, 2.7 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_3 | gallery railing post, back-west | 0.09 × 1 × 0.09 | 5.63, 9.56, 5.5 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_4 | gallery railing post, back-east | 0.09 × 1 × 0.09 | 8.43, 9.56, 5.5 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_5 | gallery railing mid post, front | 0.09 × 1 × 0.09 | 7.03, 9.56, 2.7 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_6 | gallery railing mid post, back | 0.09 × 1 × 0.09 | 7.03, 9.56, 5.5 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_7 | gallery railing mid post, west | 0.09 × 1 × 0.09 | 5.63, 9.56, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_Post_8 | gallery railing mid post, east | 0.09 × 1 × 0.09 | 8.43, 9.56, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_Drum | hooped octagonal drum on gallery, 1.7 m dia x 1.6 m tall | 1.7 × 1.6 × 1.7 | 7.03, 9.86, 4.1 | #8E8B82 | 28 | hull |
| FireStation_Tower_Hoop_1 | iron hoop band on drum, low | 1.78 × 0.1 × 1.78 | 7.03, 9.3, 4.1 | #8A8D89 | 28 | hull |
| FireStation_Tower_Hoop_2 | iron hoop band on drum, mid | 1.78 × 0.1 × 1.78 | 7.03, 9.86, 4.1 | #8A8D89 | 28 | hull |
| FireStation_Tower_Hoop_3 | iron hoop band on drum, high | 1.78 × 0.1 × 1.78 | 7.03, 10.42, 4.1 | #8A8D89 | 28 | hull |
| FireStation_Tower_RoofPost_1 | roof post on gallery, front-west | 0.12 × 1.7 × 0.12 | 5.83, 9.91, 2.9 | #8A8D89 | 12 | hull |
| FireStation_Tower_RoofPost_2 | roof post on gallery, front-east | 0.12 × 1.7 × 0.12 | 8.23, 9.91, 2.9 | #8A8D89 | 12 | hull |
| FireStation_Tower_RoofPost_3 | roof post on gallery, back-west | 0.12 × 1.7 × 0.12 | 5.83, 9.91, 5.3 | #8A8D89 | 12 | hull |
| FireStation_Tower_RoofPost_4 | roof post on gallery, back-east | 0.12 × 1.7 × 0.12 | 8.23, 9.91, 5.3 | #8A8D89 | 12 | hull |
| FireStation_Tower_Roof | slate pyramid tower roof on 4 posts, base 10.76, apex 11.48 m | 2.6 × 0.72 × 2.6 | 7.03, 11.12, 4.1 | #5F666C | 16 | hull |
| FireStation_Tower_Finial_Rod | finial rod above tower roof apex | 0.07 × 0.1 × 0.07 | 7.03, 11.49, 4.1 | #8A8D89 | 12 | hull |
| FireStation_Tower_Finial_Ball | finial ball at 11.60 m | 0.16 × 0.12 × 0.16 | 7.03, 11.54, 4.1 | #C29A46 | 28 | hull |
| FireStation_Tower_Vent | louvred vent on tower west face, high, 0.9 x 0.9 m 6 slats at y 7.75-8.65 | 0.14 × 0.9 × 0.9 | 8.52, 8.2, 4.1 | #6E5E50 | 12 | hull |
| FireStation_Tower_Vent_F | louvred vent on tower front face, high, 0.9 x 0.9 m 6 slats at y 7.75-8.65 | 0.9 × 0.9 × 0.14 | 7.03, 8.2, 2.73 | #6E5E50 | 12 | hull |
| FireStation_Tower_Hatch | access hatch on tower west face, 0.6 x 0.8 m at y 2.6-3.4 | 0.14 × 0.8 × 0.6 | 8.52, 3, 4.1 | #87927F | 12 | hull |
| FireStation_Low_Vent_W | low louvred vent on tower west face, 0.4 x 0.5 m at 4.2 m | 0.14 × 0.5 × 0.4 | 8.52, 4.2, 4.1 | #6E5E50 | 12 | hull |
| FireStation_Bay1_Door | closed cream sectional bay door 1, 5x5 panels, broken glazing row 3, painted 1s, sill at apron | 5.176 × 4.25 × 0.14 | 5.512, 2.125, -4.86 | #E2D6B8 | 72 | hull |
| FireStation_Bay2_RollDoor | raised cream roll-up bay door 2, 2 rows of 5 cream panels with 2 in the lower row and a curved bottom edge, lower edge 2.90 m | 5.676 × 1.35 × 0.14 | -1.29, 3.575, -4.86 | #E2D6B8 | 40 | hull |
| FireStation_Bay2_Wall_A | bay 2 interior side wall, west: dark recess with painted hose rack and red coil | 0.35 × 4.25 × 6.7 | 1.723, 2.125, -1.55 | #3E3630 | 40 | hull |
| FireStation_Bay2_Wall_B | bay 2 interior side wall, east, dark recess | 0.35 × 4.25 × 6.7 | -4.303, 2.125, -1.55 | #3E3630 | 40 | hull |
| FireStation_Bay2_Back | bay 2 interior back wall, dark dusty brick recess tile L <= 70 | 5.726 × 4.25 × 0.4 | -1.29, 2.125, 2 | #3E3630 | 40 | hull |
| FireStation_Bay2_Ceiling | bay 2 interior ceiling under header, dark recess tile L <= 70 | 5.676 × 0.3 × 7.1 | -1.29, 4.1, -1.35 | #332C27 | 24 | hull |
| FireStation_Truck_Body | dusty faded-red fire truck silhouette inside bay 2 | 2.2 × 1.8 × 2.6 | -1.29, 1, -2.1 | #A64B3E | 40 | hull |
| FireStation_Ped_Door_A | pedestrian double door left leaf, 0.9 m, half window, brass handle | 0.9 × 2.2 × 0.14 | -6.925, 1.65, -4.86 | #87927F | 40 | hull |
| FireStation_Ped_Door_B | pedestrian double door right leaf, 0.9 m, half window, brass handle | 0.9 × 2.2 × 0.14 | -5.975, 1.65, -4.86 | #87927F | 40 | hull |
| FireStation_Step_Ped_1 | lower concrete step at pedestrian door, mid + dark band | 1.95 × 0.28 × 0.35 | -6.45, 0.14, -5.425 | #98968E | 12 | hull |
| FireStation_Step_Ped_2 | upper concrete step at pedestrian door, top 0.55 m, mid + dark band | 1.95 × 0.27 × 0.35 | -6.45, 0.415, -5.075 | #98968E | 12 | hull |
| FireStation_Win_Front_Up | upper front window glass 1.2 x 1.25 m at y 4.75-6.00, x -7.75..-6.55 (sheet 15.0-16.5) | 1.2 × 1.25 × 0.14 | -7.15, 5.375, -4.95 | #46545E | 24 | hull |
| FireStation_Win_Front_Up_Board | upper front window frame board 1.5 x 1.85 m at y 4.45-6.30, x -7.90..-6.40 | 1.5 × 1.85 × 0.12 | -7.15, 5.375, -4.9 | #E2D6B8 | 24 | hull |
| FireStation_Win_Front_Up_Lintel | proud stone lintel on upper front window, y 6.20-6.30 | 1.5 × 0.1 × 0.2 | -7.15, 6.25, -4.96 | #C9BFA4 | 12 | hull |
| FireStation_Win_Front_Up_Sill | proud stone sill on upper front window, y 4.45-4.55 | 1.5 × 0.1 × 0.2 | -7.15, 4.5, -4.96 | #C9BFA4 | 12 | hull |
| FireStation_Lamp_Front | brass wall lamp over pedestrian door (unlit) | 0.34 × 0.22 × 0.24 | -6.225, 3.36, -4.97 | #C29A46 | 12 | hull |
| FireStation_Lamp_Front_Arm | wall lamp gooseneck arm | 0.09 × 0.3 × 0.1 | -6.225, 3.6, -4.95 | #8A8D89 | 12 | hull |
| FireStation_Alarm_Box | faded red fire alarm call box left of door, 0.9 x 0.7 m at 0.9-1.6 | 0.9 × 0.7 × 0.14 | -4.85, 1.25, -4.86 | #B1483B | 12 | hull |
| FireStation_Mailbox_Black | black wall mailbox right of pedestrian door, 0.55 x 0.45 m at x -7.92 | 0.55 × 0.45 × 0.14 | -7.92, 1.26, -4.86 | #3A3C3E | 12 | hull |
| FireStation_Junction_Box | small junction box above alarm box, left of door | 0.26 × 0.22 × 0.12 | -4.85, 3.6, -4.94 | #8A8D89 | 12 | hull |
| FireStation_Conduit_F | conduit pipe from alarm box up to junction box | 0.08 × 2.35 × 0.08 | -4.85, 2.775, -4.94 | #8A8D89 | 12 | hull |
| FireStation_Front_Lamp_1 | bay 1 head lamp on the lintel band, y 4.25-4.55 | 0.24 × 0.3 × 0.12 | 5.512, 4.4, -4.95 | #8A8D89 | 12 | hull |
| FireStation_Front_Lamp_2 | bay 2 head lamp on the lintel band, y 4.25-4.55 | 0.24 × 0.3 × 0.12 | -1.29, 4.4, -4.95 | #8A8D89 | 12 | hull |
| FireStation_Sign_Board | cream sign board 10.1 x 0.65 m centred 6.3 m from left corner, y 5.03-5.68, original art FIRE STATION No. 2 | 10.1 × 0.65 × 0.14 | 2.3, 5.35, -4.97 | #E2D6B8 | 12 | hull |
| FireStation_Emblem_Board | cream emblem plaque 4.1 x 1.61 m at y 5.88-7.49, x -0.05..4.05 (sheet 4.5-8.7) on the centre parapet block, red Maltese cross with round brass medallion | 4.1 × 1.61 × 0.16 | 2, 6.685, -5.06 | #E2D6B8 | 12 | hull |
| FireStation_Side_Door_E1 | east side service door 1 near front, green-grey with window | 0.14 × 2.2 × 1.1 | -7.57, 1.3, -3.75 | #87927F | 40 | hull |
| FireStation_Side_Door_E2 | east side door 2 to bunk gear hall near rear, plain grey leaf (no glazing) | 0.14 × 2.2 × 1 | -7.57, 1.3, 3.75 | #8A8D89 | 40 | hull |
| FireStation_Lamp_E | brass wall lamp over east service door 1 | 0.16 × 0.22 × 0.34 | -7.69, 2.96, -3.75 | #C29A46 | 12 | hull |
| FireStation_Lamp_E_Arm | east wall lamp arm, door 1 | 0.3 × 0.2 × 0.09 | -7.66, 3.17, -3.75 | #8A8D89 | 12 | hull |
| FireStation_Lamp_E2 | brass wall lamp over east service door 2 | 0.16 × 0.22 × 0.34 | -7.69, 2.96, 3.75 | #C29A46 | 12 | hull |
| FireStation_Lamp_E2_Arm | east wall lamp arm, door 2 | 0.3 × 0.2 × 0.09 | -7.66, 3.17, 3.75 | #8A8D89 | 12 | hull |
| FireStation_Win_E1 | east side tall dusty window above tank, first | 0.14 × 1.6 × 0.9 | -7.5, 3.05, 0.45 | #46545E | 24 | hull |
| FireStation_Win_E2 | east side tall dusty window above tank, second | 0.14 × 1.6 × 0.9 | -7.5, 3.05, 2.05 | #46545E | 24 | hull |
| FireStation_Louver_E | FS-33 high wall louver on east wall, 0.5 x 0.6 m at 4.6-5.2 | 0.14 × 0.6 × 0.5 | -7.57, 4.9, -2.6 | #6E5E50 | 12 | hull |
| FireStation_Electric_Box | grey electrical box on east wall near rear door, low | 0.14 × 0.5 × 0.36 | -7.57, 2.15, 2.95 | #8A8D89 | 12 | hull |
| FireStation_Win_W1 | west side tall window, first | 0.14 × 1.7 × 0.9 | 7.5, 2.65, -1.45 | #46545E | 24 | hull |
| FireStation_Win_W2 | west side tall window, second | 0.14 × 1.7 × 0.9 | 7.5, 2.65, 0.35 | #46545E | 24 | hull |
| FireStation_Win_W3 | west side small high window near the tower, 0.55 x 0.65 m at y 4.20-4.85 | 0.14 × 0.65 × 0.55 | 7.5, 4.525, 1.85 | #46545E | 24 | hull |
| FireStation_Rear_Door_W | FS-43 rear door on west wall next to tower, 1.0 x 2.1 m at y 0.20-2.30 | 0.14 × 2.1 × 1 | 7.57, 1.25, 1.95 | #87927F | 40 | hull |
| FireStation_Downspout_E1 | east downspout near the SE corner, pipe edge 0.06 m from the front wing corner (z -4.55) | 0.12 × 5.9 × 0.12 | -7.56, 3.5, -4.43 | #8A8D89 | 12 | hull |
| FireStation_Downspout_E2 | east downspout near rear corner | 0.12 × 5.9 × 0.12 | -7.56, 3.5, 4.8 | #8A8D89 | 12 | hull |
| FireStation_Hopper_E1 | downspout hopper head, east front downspout | 0.3 × 0.3 × 0.3 | -7.65, 6.1, -4.43 | #8A8D89 | 12 | hull |
| FireStation_Hopper_E2 | downspout hopper head, east rear downspout | 0.3 × 0.3 × 0.3 | -7.65, 6.1, 4.8 | #8A8D89 | 12 | hull |
| FireStation_Downspout_E1_Shoe | downspout shoe at the foot of east front downspout | 0.14 × 0.4 × 0.3 | -7.56, 0.4, -4.32 | #8A8D89 | 12 | hull |
| FireStation_Downspout_E2_Shoe | downspout shoe at the foot of east rear downspout | 0.14 × 0.4 × 0.3 | -7.56, 0.4, 4.93 | #8A8D89 | 12 | hull |
| FireStation_Back_Door | FS-44 rear door on back wall 1.0 x 2.1 m at x -4.10..-3.10 | 1 × 2.1 × 0.14 | -3.6, 1.25, 4.97 | #87927F | 40 | hull |
| FireStation_Back_Win_1 | back wall window 0.74 x 0.84 m at x 2.93..3.67 | 0.74 × 0.84 × 0.14 | 3.3, 4.32, 4.97 | #46545E | 24 | hull |
| FireStation_Back_Win_2 | back wall window 0.74 x 0.84 m at x -0.97..-0.23 | 0.74 × 0.84 × 0.14 | -0.6, 4.32, 4.97 | #46545E | 24 | hull |
| FireStation_Front_Corner_Pier | front wall left corner pier 0.5 m, stained brick | 0.5 × 6.55 × 0.35 | 8.35, 3.275, -4.725 | #9E4A3A | 40 | hull |
| FireStation_Front_Bay1_Header | front brick spandrel over bay 1, y 4.25..6.55 | 5.176 × 2.3 × 0.35 | 5.512, 5.4, -4.725 | #9E4A3A | 40 | hull |
| FireStation_Front_Pier_M | front brick pier between bays, 1.376 m wide, stained brick corners | 1.376 × 6.55 × 0.35 | 2.236, 3.275, -4.725 | #9E4A3A | 104 | hull |
| FireStation_Front_Bay2_Header | front brick spandrel over bay 2, y 4.25..6.55 | 5.676 × 2.3 × 0.35 | -1.29, 5.4, -4.725 | #9E4A3A | 40 | hull |
| FireStation_Front_Pier_E1 | front brick pier between bay 2 and pedestrian door | 1.172 × 6.55 × 0.35 | -4.714, 3.275, -4.725 | #9E4A3A | 104 | hull |
| FireStation_Front_Pier_E_Lower | front brick threshold wall below pedestrian door, y 0..0.55 | 1.85 × 0.55 × 0.35 | -6.225, 0.275, -4.725 | #9E4A3A | 24 | hull |
| FireStation_Front_Pier_E_Upper | front brick spandrel above pedestrian door, y 2.75..6.55 | 1.85 × 3.8 × 0.35 | -6.225, 4.65, -4.725 | #9E4A3A | 40 | hull |
| FireStation_Front_Pier_E2 | front wall right corner pier 1.45 m, stained brick | 1.45 × 6.55 × 0.35 | -7.875, 3.275, -4.725 | #9E4A3A | 72 | hull |
| FireStation_Lintel_Bay1 | proud stone lintel band over bay 1, y 4.25..4.47 | 5.376 × 0.22 × 0.14 | 5.512, 4.36, -4.96 | #C9BFA4 | 24 | hull |
| FireStation_Lintel_Bay2 | proud stone lintel band over bay 2, y 4.25..4.47 | 5.876 × 0.22 × 0.14 | -1.29, 4.36, -4.96 | #C9BFA4 | 24 | hull |
| FireStation_Wall_E | east side brick wall, 9.8 m deep, stained base | 0.35 × 6.55 × 9.8 | -7.325, 3.275, 0 | #9E4A3A | 120 | hull |
| FireStation_Wall_W | west side brick wall, 9.8 m deep, stained base | 0.35 × 6.55 × 9.8 | 7.325, 3.275, 0 | #9E4A3A | 120 | hull |
| FireStation_Wall_Back | rear brick wall with door and two windows | 14.3 × 6.55 × 0.35 | 0, 3.275, 4.725 | #9E4A3A | 104 | hull |
| FireStation_Foundation | low concrete plinth, top 0.20 m, flush with front wall (no apron) | 15.5 × 0.2 × 10.05 | 0, 0.1, 0.125 | #98968E | 24 | hull |
| FireStation_Step_E1 | upper concrete step tread at east service door 1, top 0.30 m | 0.46 × 0.15 × 1.3 | -7.87, 0.225, -3.75 | #98968E | 12 | hull |
| FireStation_Step_E1b_Low | lower 0.15 m concrete step tread at east service door 1 | 0.3 × 0.15 × 1.3 | -8.2, 0.075, -3.75 | #98968E | 12 | hull |
| FireStation_Step_E2 | upper concrete step tread at east side door 2, top 0.30 m | 0.46 × 0.15 × 1.2 | -7.87, 0.225, 3.75 | #98968E | 12 | hull |
| FireStation_Step_E2b_Low | lower 0.15 m concrete step tread at east side door 2 | 0.3 × 0.15 × 1.2 | -8.2, 0.075, 3.75 | #98968E | 12 | hull |
| FireStation_Step_Rear_W | concrete step at west rear door threshold, top 0.20 m | 0.4 × 0.2 × 1.2 | 7.65, 0.1, 1.95 | #98968E | 12 | hull |
| FireStation_Step_Back | concrete step at back door threshold, top 0.20 m | 1.2 × 0.2 × 0.4 | -3.6, 0.1, 5.05 | #98968E | 12 | hull |
| FireStation_Pad_Gen | concrete pad under generator, mid + dark band | 1.1 × 0.14 × 1.9 | -8.05, 0.07, -1.9 | #98968E | 12 | hull |
| FireStation_Generator | grey diesel generator box on pad, vents, gauge and panel lines painted | 1.05 × 1.36 × 1.7 | -8.075, 0.82, -1.9 | #8A8D89 | 40 | hull |
| FireStation_Saddle_1 | fuel tank saddle, front | 0.85 × 0.6 × 0.3 | -8, 0.3, -0.3 | #8A8D89 | 12 | hull |
| FireStation_Saddle_2 | fuel tank saddle, rear | 0.85 × 0.6 × 0.3 | -8, 0.3, 1.6 | #8A8D89 | 12 | hull |
| FireStation_Tank | horizontal diesel fuel tank on saddles, capped, surface rust | 1.1 × 1.05 × 2.6 | -8.05, 1.125, 0.65 | #8E8B82 | 32 | hull |
| FireStation_Tank_Cap | fuel tank filler cap on top | 0.32 × 0.18 × 0.32 | -8.05, 1.72, 0.25 | #8A8D89 | 12 | hull |
| FireStation_Lintel_Ped | proud stone lintel over the pedestrian double door, y 2.75-2.85 | 1.95 × 0.1 × 0.2 | -6.45, 2.8, -4.96 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Ped | proud stone threshold sill under the pedestrian double door, y 0.47-0.55 | 1.95 × 0.08 × 0.24 | -6.45, 0.51, -4.97 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Win_E1 | proud stone lintel on east window 1 | 0.2 × 0.1 × 1.1 | -7.52, 3.9, 0.45 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Win_E1 | proud stone sill on east window 1 | 0.2 × 0.1 × 1.1 | -7.52, 2.2, 0.45 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Win_E2 | proud stone lintel on east window 2 | 0.2 × 0.1 × 1.1 | -7.52, 3.9, 2.05 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Win_E2 | proud stone sill on east window 2 | 0.2 × 0.1 × 1.1 | -7.52, 2.2, 2.05 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Win_W1 | proud stone lintel on west window 1 | 0.2 × 0.1 × 1.1 | 7.52, 3.55, -1.45 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Win_W1 | proud stone sill on west window 1 | 0.2 × 0.1 × 1.1 | 7.52, 1.75, -1.45 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Win_W2 | proud stone lintel on west window 2 | 0.2 × 0.1 × 1.1 | 7.52, 3.55, 0.35 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Win_W2 | proud stone sill on west window 2 | 0.2 × 0.1 × 1.1 | 7.52, 1.75, 0.35 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Win_W3 | proud stone lintel on west small high window W3 | 0.2 × 0.1 × 0.75 | 7.52, 4.9, 1.85 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Win_W3 | proud stone sill on west small high window W3 | 0.2 × 0.1 × 0.75 | 7.52, 4.15, 1.85 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Back_Win_1 | proud stone lintel on back window 1 | 0.94 × 0.1 × 0.2 | 3.3, 4.79, 4.92 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Back_Win_1 | proud stone sill on back window 1 | 0.94 × 0.1 × 0.2 | 3.3, 3.85, 4.92 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Back_Win_2 | proud stone lintel on back window 2 | 0.94 × 0.1 × 0.2 | -0.6, 4.79, 4.92 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Back_Win_2 | proud stone sill on back window 2 | 0.94 × 0.1 × 0.2 | -0.6, 3.85, 4.92 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Side_Door_E1 | proud stone lintel on east service door 1 | 0.2 × 0.1 × 1.3 | -7.52, 2.45, -3.75 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Side_Door_E1 | proud stone sill on east service door 1 | 0.22 × 0.1 × 1.3 | -7.53, 0.15, -3.75 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Side_Door_E2 | proud stone lintel on east side door 2 | 0.2 × 0.1 × 1.2 | -7.52, 2.45, 3.75 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Side_Door_E2 | proud stone sill on east side door 2 | 0.22 × 0.1 × 1.2 | -7.53, 0.15, 3.75 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Rear_Door_W | proud stone lintel on west rear door FS-43 | 0.2 × 0.1 × 1.2 | 7.52, 2.35, 1.95 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Rear_Door_W | proud stone sill on west rear door FS-43 | 0.22 × 0.1 × 1.2 | 7.53, 0.15, 1.95 | #C9BFA4 | 12 | hull |
| FireStation_Lintel_Back_Door | proud stone lintel on back door FS-44 | 1.2 × 0.1 × 0.2 | -3.6, 2.35, 4.92 | #C9BFA4 | 12 | hull |
| FireStation_Sill_Back_Door | proud stone sill on back door FS-44 | 1.2 × 0.1 × 0.22 | -3.6, 0.15, 4.92 | #C9BFA4 | 12 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `FireStation_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 155 hull, 0 detail parts (155 rows). Hull: FireStation_Roof_Flat, FireStation_Roof_Wing_A, FireStation_Roof_Wing_B, FireStation_Cornice_F, FireStation_Cornice_B, FireStation_Cornice_W, FireStation_Cornice_E, FireStation_Parapet_F, FireStation_Parapet_B, FireStation_Parapet_W, FireStation_Parapet_E, FireStation_Coping_F, FireStation_Coping_B, FireStation_Coping_W, FireStation_Coping_E, FireStation_Pier_SW_Brick, FireStation_Pier_SW_Coping, FireStation_Centre_Parapet_Brick, FireStation_Centre_Parapet_Coping, FireStation_Right_Step_Brick, FireStation_Right_Step_Coping, FireStation_Pier_SE_Brick, FireStation_Pier_SE_Coping, FireStation_Tower_Shaft, FireStation_Tower_Band, FireStation_Tower_Deck, FireStation_Tower_Rail_F, FireStation_Tower_Rail_B, FireStation_Tower_Rail_W, FireStation_Tower_Rail_E, FireStation_Tower_MidRail_F, FireStation_Tower_MidRail_B, FireStation_Tower_MidRail_W, FireStation_Tower_MidRail_E, FireStation_Tower_Post_1, FireStation_Tower_Post_2, FireStation_Tower_Post_3, FireStation_Tower_Post_4, FireStation_Tower_Post_5, FireStation_Tower_Post_6, FireStation_Tower_Post_7, FireStation_Tower_Post_8, FireStation_Tower_Drum, FireStation_Tower_Hoop_1, FireStation_Tower_Hoop_2, FireStation_Tower_Hoop_3, FireStation_Tower_RoofPost_1, FireStation_Tower_RoofPost_2, FireStation_Tower_RoofPost_3, FireStation_Tower_RoofPost_4, FireStation_Tower_Roof, FireStation_Tower_Finial_Rod, FireStation_Tower_Finial_Ball, FireStation_Tower_Vent, FireStation_Tower_Vent_F, FireStation_Tower_Hatch, FireStation_Low_Vent_W, FireStation_Bay1_Door, FireStation_Bay2_RollDoor, FireStation_Bay2_Wall_A, FireStation_Bay2_Wall_B, FireStation_Bay2_Back, FireStation_Bay2_Ceiling, FireStation_Truck_Body, FireStation_Ped_Door_A, FireStation_Ped_Door_B, FireStation_Step_Ped_1, FireStation_Step_Ped_2, FireStation_Win_Front_Up, FireStation_Win_Front_Up_Board, FireStation_Win_Front_Up_Lintel, FireStation_Win_Front_Up_Sill, FireStation_Lamp_Front, FireStation_Lamp_Front_Arm, FireStation_Alarm_Box, FireStation_Mailbox_Black, FireStation_Junction_Box, FireStation_Conduit_F, FireStation_Front_Lamp_1, FireStation_Front_Lamp_2, FireStation_Sign_Board, FireStation_Emblem_Board, FireStation_Side_Door_E1, FireStation_Side_Door_E2, FireStation_Lamp_E, FireStation_Lamp_E_Arm, FireStation_Lamp_E2, FireStation_Lamp_E2_Arm, FireStation_Win_E1, FireStation_Win_E2, FireStation_Louver_E, FireStation_Electric_Box, FireStation_Win_W1, FireStation_Win_W2, FireStation_Win_W3, FireStation_Rear_Door_W, FireStation_Downspout_E1, FireStation_Downspout_E2, FireStation_Hopper_E1, FireStation_Hopper_E2, FireStation_Downspout_E1_Shoe, FireStation_Downspout_E2_Shoe, FireStation_Back_Door, FireStation_Back_Win_1, FireStation_Back_Win_2, FireStation_Front_Corner_Pier, FireStation_Front_Bay1_Header, FireStation_Front_Pier_M, FireStation_Front_Bay2_Header, FireStation_Front_Pier_E1, FireStation_Front_Pier_E_Lower, FireStation_Front_Pier_E_Upper, FireStation_Front_Pier_E2, FireStation_Lintel_Bay1, FireStation_Lintel_Bay2, FireStation_Wall_E, FireStation_Wall_W, FireStation_Wall_Back, FireStation_Foundation, FireStation_Step_E1, FireStation_Step_E1b_Low, FireStation_Step_E2, FireStation_Step_E2b_Low, FireStation_Step_Rear_W, FireStation_Step_Back, FireStation_Pad_Gen, FireStation_Generator, FireStation_Saddle_1, FireStation_Saddle_2, FireStation_Tank, FireStation_Tank_Cap, FireStation_Lintel_Ped, FireStation_Sill_Ped, FireStation_Lintel_Win_E1, FireStation_Sill_Win_E1, FireStation_Lintel_Win_E2, FireStation_Sill_Win_E2, FireStation_Lintel_Win_W1, FireStation_Sill_Win_W1, FireStation_Lintel_Win_W2, FireStation_Sill_Win_W2, FireStation_Lintel_Win_W3, FireStation_Sill_Win_W3, FireStation_Lintel_Back_Win_1, FireStation_Sill_Back_Win_1, FireStation_Lintel_Back_Win_2, FireStation_Sill_Back_Win_2, FireStation_Lintel_Side_Door_E1, FireStation_Sill_Side_Door_E1, FireStation_Lintel_Side_Door_E2, FireStation_Sill_Side_Door_E2, FireStation_Lintel_Rear_Door_W, FireStation_Sill_Rear_Door_W, FireStation_Lintel_Back_Door, FireStation_Sill_Back_Door. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core); thin parts at the limit: finial rod 0.07 m, conduit 0.08 m, rails 0.08-0.09 m, downspouts 0.12 m, boxes/doors/sign/emblem 0.12-0.16 m, steps 0.27 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_fire-station`: one 1024 px sRGB hand-painted atlas `models/fire-station/fire-station-paint.png`, 155 tiles sized to the main face aspect (one per part; wall 240 × 160, roof 256 × 160, strip tiles 512/480/320 × 16 px for copings, parapets, cornices and lintels, Sign_Board 512 × 48, Emblem_Board 176 × 72, Bay2_RollDoor 224 × 48); every face is mapped with one uniform texel scale in u and v (constant texel density, measured on the GLB: UV anisotropy median 1.00, max 1.41); every tile is built from 3 flat value steps plus clean ordered parallel hatch on the dark step only, with flat accent colours for functional details (glass, lettering, brass, bay digits); no dots, leaf blobs, scratches or streaks; palette from sheet 06; lettering only from the sheet's own sign art ("FIRE STATION No. 2", bay digits "1" and "2"); roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas gate: PIL L min ≥ 44 (hard; measured 50), atlas mean 100.0-110.0 (hard 95-115; measured 107.2), roof tiles Roof_Flat / Tower_Roof min 93, mean 135.1 / 132.4 (G9, hatch ink L 92), bay 2 recess tiles Bay2_Wall_A/B, Bay2_Back, Bay2_Ceiling mean L 65.8-67.2 (≤ 70; painted hose rack and red coil on Bay2_Wall_A), other tiles ≥ 98; max distinct RGB values per tile 9, lowest top-6 share 87 % (Truck_Body). Ink growth cap 0.045 m (measured 0.0450, 1204 clamped, 102 grounded), ink top clamped at 11.630 m.

## Collision and use

- Collision box: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m — matches Bounds and part-table AABB.
- Game collision: existing override footprint [16, 12], clear [76, 40], pad 1.0, collide true, `yOffset` 0.37; mesh stays inside the 17.2 × 11.2 m envelope and does not move from its placed spot.
- Player use: old town fire station landmark, T1 building, visible from the street with the hose tower reading as a route marker; front bays face the street on -Z, east side (generator, fuel tank, service doors) is the public side, training yard is not modelled.

## Sheet traps

- Drive sheet beats repo concept art: flat roof behind a stepped parapet with stone copings (not gable/chimney), rectangular bay openings with sills at the apron and tops at 4.25 m (not arched), hose tower at rear-west corner with open gallery railing, hooped drum and slate pyramid roof on 4 posts + finial (not a chunky left front tower), stained brick corners (no cream quoin strips), training yard and fence excluded.
- Footprint rule beats sheet plan: 18.4 × 16.1 m sheet plan would break the 10% footprint rule; model stays 17.2 × 11.2 m, unchanged placement. Height window from the sheet: parapet 6.48-7.92 m (model 7.05 main, blocks 7.20 / 7.90 / 7.60 / 7.40), tower 10.44-12.76 m (model apex 11.48, finial ball 11.60).
- No baked apron or training yard: the sheet's front concrete apron with yellow lines and the chain-link training yard with low walls/props are ground dressing, not building geometry. Ground parts are the low concrete plinth (`Foundation`, top 0.20 m, no front protrusion), the two pedestrian door steps (`Step_Ped_1/2`, z to -5.60), the two east door steps, the generator pad, the tank saddles and the tank cap. No yellow line paint, no fence, no flag.
- Lettering only from the sheet's own sign art: "FIRE STATION" + red "No. 2" on the sign board and "1" / "2" on the bay doors; the emblem is a red Maltese cross with a round brass medallion (no text).
- Ink at 0.030 m: every hull part is at least 0.064 m thick; thin trim is hulled at 0.07-0.16 m, not detail.
- Tower is not floating: shaft runs from ground y 0 to 8.60 through the roof; band, deck, railing posts/rails, drum/hoops, roof posts, pyramid roof and finial stack in 0.02 m contact; no hidden parts (interior bay 2 room is built from separate wall/ceiling boxes, not one enclosing box).
- Interior bay 2 is a real opening with its own floor (plinth top), walls, back wall, ceiling and a dusty truck silhouette; bay 1 is closed; bay 2 roll door is raised to 2.90 m with the truck visible below.
- Near-black is banned: slate roofs stay in slate grey #666D73..#9AA1A7, interior bay tile #56483E..#907E6C, mailbox #484A4C..#7E8082, ink is only the hull shell #2A1C14.
- Front facade is 17.2 m wide to carry the sheet fractions; the side walls stay 15.0 m at x ±7.5, so the front corners form 1.1 m corner wings with roof fillers `Roof_Wing_A/B` — this keeps the footprint, the bay positions and the east generator/tank all unchanged.

## Old node name mapping (G14)

Old model `models/fire-station/fire-station.glb` (pre-rebuild, 155 `FireStation_*` nodes plus root `fire-station`). Every old node maps to the new node that carries its role; old gable/roof/chimney nodes are removed and their role is merged into the flat-roof paint mesh.

| Old node | New node / mesh | Note |
|---|---|---|
| `FireStation_Base_Back` | `FireStation_Foundation` |
| `FireStation_Base_Front_C` | `FireStation_Foundation` |
| `FireStation_Base_Front_L` | `FireStation_Step_Ped_1` |
| `FireStation_Base_Front_R` | `FireStation_Step_Ped_2` |
| `FireStation_Base_Side_L` | `FireStation_Foundation` |
| `FireStation_Base_Side_R` | `FireStation_Foundation` |
| `FireStation_Bay_L_Curtain` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Guide_A` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Guide_B` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Handle` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Interior` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Lock` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_SlatLine_1` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_SlatLine_2` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_SlatLine_3` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_SlatLine_4` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_SlatLine_5` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_SlatLine_6` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_SlatLine_7` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_SlatLine_8` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Stain_A` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Stain_B` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Stain_C` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Window_1_1` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Window_1_2` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Window_1_3` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Window_2_1` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Window_2_2` | `FireStation_Bay1_Door` |
| `FireStation_Bay_L_Window_2_3` | `FireStation_Bay1_Door` |
| `FireStation_Bay_R_Curtain_Top` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_Dent_Stain` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_Door_Dent` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_Door_Torn` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_Drum` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_Guide_A` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_Guide_B` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_Interior` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_SlatLine_1` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_SlatLine_2` | `FireStation_Bay2_RollDoor` |
| `FireStation_Bay_R_SlatLine_3` | `FireStation_Bay2_RollDoor` |
| `FireStation_BayFrame_L_Head` | `FireStation_Lintel_Bay1` |
| `FireStation_BayFrame_L_Jamb_A` | `FireStation_Front_Corner_Pier` |
| `FireStation_BayFrame_L_Jamb_B` | `FireStation_Front_Pier_M` |
| `FireStation_BayFrame_R_Head` | `FireStation_Lintel_Bay2` |
| `FireStation_BayFrame_R_Jamb_A` | `FireStation_Front_Pier_M` |
| `FireStation_BayFrame_R_Jamb_B` | `FireStation_Front_Pier_E1` |
| `FireStation_Belt_Back` | `FireStation_Cornice_B` |
| `FireStation_Belt_Front` | `FireStation_Cornice_F` |
| `FireStation_Belt_Side_L` | `FireStation_Cornice_W` |
| `FireStation_Belt_Side_R` | `FireStation_Cornice_E` |
| `FireStation_BrickPatch_A` | `FireStation_Wall_Back` |
| `FireStation_BrickPatch_B` | `FireStation_Wall_Back` |
| `FireStation_BrickPatch_C` | `FireStation_Wall_Back` |
| `FireStation_BrickPatch_D` | `FireStation_Wall_Back` |
| `FireStation_BrickPatch_E` | `FireStation_Wall_Back` |
| `FireStation_Chimney_Body` | `FireStation_Paint` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Chimney_Cap` | `FireStation_Paint` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Chimney_Flue` | `FireStation_Paint` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Corner_B_L` | `FireStation_Front_Pier_E2` |
| `FireStation_Corner_B_R` | `FireStation_Parapet_W` |
| `FireStation_Corner_F_L` | `FireStation_Front_Corner_Pier` |
| `FireStation_Corner_F_R` | `FireStation_Front_Pier_E2` |
| `FireStation_Cornice_Back_L` | `FireStation_Cornice_B` |
| `FireStation_Cornice_Back_R` | `FireStation_Cornice_B` |
| `FireStation_Cornice_Front_L` | `FireStation_Cornice_F` |
| `FireStation_Cornice_Front_R` | `FireStation_Cornice_F` |
| `FireStation_Door_Back_Frame` | `FireStation_Back_Door` |
| `FireStation_Door_Back_Handle` | `FireStation_Back_Door` |
| `FireStation_Door_Back_Panel` | `FireStation_Back_Door` |
| `FireStation_Door_Side_Frame` | `FireStation_Side_Door_E1` |
| `FireStation_Door_Side_Handle` | `FireStation_Side_Door_E1` |
| `FireStation_Door_Side_Panel` | `FireStation_Side_Door_E1` |
| `FireStation_Door_Side_Stain` | `FireStation_Side_Door_E1` |
| `FireStation_Downspout_Back` | `FireStation_Downspout_E2` |
| `FireStation_Downspout_Back_Shoe` | `FireStation_Downspout_E2` |
| `FireStation_Downspout_Front` | `FireStation_Downspout_E1` |
| `FireStation_Downspout_Front_Shoe` | `FireStation_Downspout_E1` |
| `FireStation_Eave_Board_L` | `FireStation_Coping_F` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Eave_Board_R` | `FireStation_Coping_F` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Gable_Back` | `FireStation_Parapet_B` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Gable_Front` | `FireStation_Parapet_F` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Plaque_Backing` | `FireStation_Emblem_Board` |
| `FireStation_Plaque_Ridge` | `FireStation_Emblem_Board` |
| `FireStation_Plaque_Shield` | `FireStation_Emblem_Board` |
| `FireStation_Roof_L` | `FireStation_Roof_Flat` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Roof_R` | `FireStation_Roof_Flat` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Roof_Rib_L_1` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rib_L_2` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rib_L_3` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rib_L_4` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rib_L_5` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rib_R_1` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rib_R_2` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rib_R_3` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rib_R_4` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rib_R_5` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Ridge` | `FireStation_Roof_Flat` | old gable/roof node removed; merged into the flat-roof paint mesh
| `FireStation_Roof_Rust_L1` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rust_L2` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rust_R1` | `FireStation_Roof_Flat` |
| `FireStation_Roof_Rust_R2` | `FireStation_Roof_Flat` |
| `FireStation_Tower_Band_Low` | `FireStation_Tower_Band` |
| `FireStation_Tower_Band_Top` | `FireStation_Tower_Band` |
| `FireStation_Tower_Cap` | `FireStation_Tower_Roof` |
| `FireStation_Tower_Hatch` | `FireStation_Tower_Hatch` |
| `FireStation_Tower_Hatch_Frame` | `FireStation_Tower_Hatch` |
| `FireStation_Tower_Louver_F_Dark` | `FireStation_Tower_Vent_F` |
| `FireStation_Tower_Louver_F_Slat_1` | `FireStation_Tower_Vent_F` |
| `FireStation_Tower_Louver_F_Slat_2` | `FireStation_Tower_Vent_F` |
| `FireStation_Tower_Louver_F_Slat_3` | `FireStation_Tower_Vent_F` |
| `FireStation_Tower_Louver_F_Slat_4` | `FireStation_Tower_Vent_F` |
| `FireStation_Tower_Louver_L_Dark` | `FireStation_Tower_Vent` |
| `FireStation_Tower_Louver_L_Slat_1` | `FireStation_Tower_Vent` |
| `FireStation_Tower_Louver_L_Slat_2` | `FireStation_Tower_Vent` |
| `FireStation_Tower_Louver_L_Slat_3` | `FireStation_Tower_Vent` |
| `FireStation_Tower_Louver_L_Slat_4` | `FireStation_Tower_Vent` |
| `FireStation_Tower_Roof` | `FireStation_Tower_Roof` |
| `FireStation_Tower_Shaft` | `FireStation_Tower_Shaft` |
| `FireStation_Vent_Dark` | `FireStation_Louver_E` |
| `FireStation_Vent_Frame` | `FireStation_Louver_E` |
| `FireStation_Vent_Sill` | `FireStation_Louver_E` |
| `FireStation_Vent_Slat_1` | `FireStation_Louver_E` |
| `FireStation_Vent_Slat_2` | `FireStation_Louver_E` |
| `FireStation_Vent_Slat_3` | `FireStation_Louver_E` |
| `FireStation_Vent_Slat_4` | `FireStation_Louver_E` |
| `FireStation_Wall_Back` | `FireStation_Wall_Back` |
| `FireStation_Wall_Front_Lintel_L` | `FireStation_Lintel_Bay1` |
| `FireStation_Wall_Front_Lintel_R` | `FireStation_Lintel_Bay2` |
| `FireStation_Wall_Front_Pier_C` | `FireStation_Front_Pier_M` |
| `FireStation_Wall_Front_Pier_L` | `FireStation_Front_Corner_Pier` |
| `FireStation_Wall_Front_Pier_R` | `FireStation_Front_Pier_E2` |
| `FireStation_Wall_Side_L` | `FireStation_Wall_W` |
| `FireStation_Wall_Side_R` | `FireStation_Wall_E` |
| `FireStation_Win_Back_A_Board` | `FireStation_Back_Win_1` |
| `FireStation_Win_Back_A_Frame` | `FireStation_Back_Win_1` |
| `FireStation_Win_Back_A_Glass` | `FireStation_Back_Win_1` |
| `FireStation_Win_Back_B_Board` | `FireStation_Back_Win_2` |
| `FireStation_Win_Back_B_Frame` | `FireStation_Back_Win_2` |
| `FireStation_Win_Back_B_Glass` | `FireStation_Back_Win_2` |
| `FireStation_Win_SideL_A_Frame` | `FireStation_Win_W1` |
| `FireStation_Win_SideL_A_Glass` | `FireStation_Win_W1` |
| `FireStation_Win_SideL_A_Muntin_H` | `FireStation_Win_W1` |
| `FireStation_Win_SideL_A_Muntin_V` | `FireStation_Win_W1` |
| `FireStation_Win_SideL_A_Sill` | `FireStation_Win_W1` |
| `FireStation_Win_SideL_B_Frame` | `FireStation_Win_W2` |
| `FireStation_Win_SideL_B_Glass` | `FireStation_Win_W2` |
| `FireStation_Win_SideL_B_Muntin_H` | `FireStation_Win_W2` |
| `FireStation_Win_SideL_B_Muntin_V` | `FireStation_Win_W2` |
| `FireStation_Win_SideL_B_Sill` | `FireStation_Win_W2` |
| `FireStation_Win_SideR_A_Frame` | `FireStation_Win_E1` |
| `FireStation_Win_SideR_A_Glass` | `FireStation_Win_E1` |
| `FireStation_Win_SideR_A_Muntin_H` | `FireStation_Win_E1` |
| `FireStation_Win_SideR_A_Muntin_V` | `FireStation_Win_E1` |
| `FireStation_Win_SideR_A_Sill` | `FireStation_Win_E1` |
| `FireStation_Win_SideR_Board` | `FireStation_Win_E2` |

## Done when

- [ ] Bounds: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- [ ] Collision box matches Bounds: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- [ ] Budget: paint tris 3804 / cap 6000; ink tris 3804; total 7608 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 155 hull, 0 detail parts (155 rows)

## Region order (roof → doors → walls → ground)

1. Roof first: flat roof deck + corner fillers, cornice ring, brick parapet rim with stone copings, stepped parapet blocks (SW pier 2.96 m at 7.20, centre 6.2 m at 7.90, right step 0.9 m centred -4.44 at 7.60, SE pier 1.41 m at 7.35) with stone copings, hose tower (shaft 2.86 × 2.60 × 8.60, band, gallery deck, 8 pipe railing posts, top + mid rails, hooped drum, 4 roof posts, slate pyramid roof, finial rod + ball, high vents 0.9 × 0.9 at 7.75-8.65 on west and front faces, west hatch 0.6 × 0.8 at 2.6-3.4, low west vent 0.4 × 0.5 at 4.2) — 57 parts, 1380 tris. Checked against sheet 01/02.
2. Doors next: bay 1 sectional door, bay 2 roll-up door (lower edge 2.90, 2 rows of 5 panels, 2 in the lower row, curved bottom edge) with dark bay 2 interior (tiles L ≤ 70, hose rack and red coil on the west wall) and truck, double pedestrian door with two concrete steps and lintel/sill, upper window 1.5 × 1.85 m incl. proud stone lintel and sill (glass 1.2 × 1.25), lamp, alarm box 0.9 × 0.7 m, black mailbox 0.55 × 0.45 m, junction box + conduit, bay head lamps on the lintel band y 4.25-4.55, sign board 10.1 × 0.65 m, emblem plaque 4.1 × 1.61 m with Maltese cross, east side doors 1 (green glazed) and 2 (plain grey) + two lamps, east high louver, east electric box, west tall windows and small high window 0.55 × 0.65 at 4.20-4.85, west rear door FS-43 next to tower, east downspouts with hoppers and shoes, back door FS-44 and two back windows, proud stone lintels and sills on all 8 windows and 5 person doors, concrete steps at the east, west and back doors — 72 parts, 1352 tris. Checked against sheet 01/02/03.
3. Walls: front piers and headers on the 17.2 m facade, proud stone bay lintels, east/west/back walls (stained brick corners, no quoins) — 13 parts, 856 tris. Checked against sheet 01/02/03.
4. Ground last: low concrete plinth (no apron), two pedestrian steps, two-tread east door steps (0.15 + 0.15 m), west rear and back door steps, generator pad and generator, tank saddles, fuel tank and cap; steps/pad are mid + dark band with hatch on the dark band only — 13 parts, 216 tris. Checked against sheet 01/03.
