# redrock-fuel

- **Ref:** Drive master sheet `roger-fuel-station-redrock-ref-sheet.webp` (id `1EwgqRch0mRpKuC1lzgG75i2TrfsGqJsJ`, 1408 × 1760, 808,128 B, md5 `f0324e0a5c2ed9bc1f787a5e31a18426`, sha256 `6f27ba15fac47400b9d2f031c289068ccbd51ac197cc85db1229dad12c6ed0c4`) in Drive Refs folder `1pbUri2_u2Q5wxWEZjxGklvCPQb1ky965`. Read first; **master** for this building. Two other sheets in the same folder were read and are prop sheets, not building sheets: `roger-gas-pumps-ref-sheet.webp` (id `1b25P7DF3wFjaMj-Y01o8cF3Nk00Fu5We`, 942,716 B — pumps, nuzzle, price totem, air/water, kiosk curbs, bollard, ice chest, propane, drums, bucket, slab props) and `roger-fuel-cans-generator-ref-sheet.webp` (id `1BVtkHGAA5joMp0EmHH4E7tqDksjy02C1`, 471,200 B — fuel cans / generator props); neither is built here. **Id:** `redrock-fuel` (placement row unchanged: anchor (2476.8, -2668.4), yaw 258.4, footprint [24, 16], clear [43, 24], pad 1.0, `collide: true`, `yOffset: -0.03` in `data/game/building_overrides.json`). **File:** `models/redrock-fuel/redrock-fuel.glb`.
- **One line:** Redrock fuel station from the Drive master sheet: 24.0 × 16.0 m concrete apron (y 0-0.20, expansion joints), 18.0 × 9.0 m ribbed charcoal canopy on 6 steel columns (top 5.20 m, 0.40 m cream fascia with rust stripes, 6 soffit LED underlights, rust-red red-rock mountain emblem 3.20 × 0.50 on the front roof edge, y 5.20-5.70), cream stucco store 12.0 × 7.0 m on a red rock stone plinth 0.90 m with a charcoal mono-pitch metal roof (3.10 m back, 4.60 m front, 12.80 × 7.30 slab), glazed double door 1.80 × 2.20 m with rust head bar and concrete threshold, 2 shop display windows 2.40 × 1.90 m with sills and dim warm interior rows, blank charcoal sign board 4.80 × 0.42 m, front lantern, 1 sash window + lantern + vent on each side wall, plain back; 2 concrete pump islands (0.90 × 0.22 × 3.20 m) with 4 cream pumps (0.64 × 2.00 × 0.52 m, blank dial, no digits), 4 faded red bollards, blank price sign 1.80 m wide × 7.80 m tall on a pole at the front-left (3 blank panels, emblem, no lettering), green dumpster 1.25 × 1.12 × 2.20 m on the east side. No lettering or digits anywhere.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 24.0 × 16.0 × 7.8 m
- **Bounds (x, y, z):** x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m
- **Collision box:** x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m

## Reference sheet (read view by view)

Master sheet `roger-fuel-station-redrock-ref-sheet.webp` (1408 × 1760), 11 panels + notes, read view by view. Every must-have feature with count, size and sheet position:

| Ledger | Must-have | Count | Size | Sheet panel position | Model part(s) |
|---|---|---|---|---|---|
| RF-01 | Canopy roof: 1 charcoal ribbed steel deck 18.0 × 9.0 m plan, top 5.20 m, y 5.12-5.20, 10 pressed ribs; fascia band 0.40 m (y 4.80-5.16); soffit deck 17.6 × 8.6 at 4.72-4.80 | 1 roof + 1 fascia + 1 soffit | Canopy 18.0 × 9.0, top 5.2 | Panel 05 plan (18 × 9 canopy), 01 front, 02 side, 06 detail | Canopy_Roof, Canopy_Fascia, Canopy |
| RF-02 | Canopy underlights: 6 soffit LED panels 0.50 × 0.08 × 0.30, 2 rows of 3 at x -5.5 / 0 / +5.5, z -5.5 and -1.5, y 4.64-4.72 | 6 | 0.50 × 0.08 × 0.30 | Panel 06 canopy/pump detail (warm LED strip under soffit) | Canopy_Light_0..5 |
| RF-03 | Red rock mountain emblem on the canopy front roof edge: 1 rust-red 3-peak slab 3.20 × 0.50 × 0.30, x -1.60..+1.60, y 5.20-5.70, z -7.90..-7.60, no lettering | 1 | 3.20 × 0.50 × 0.30 | Panel 01 front elevation, 04 3/4 hero (mountain logo on fascia/roof edge) | Canopy_Emblem |
| RF-04 | Canopy columns: 6 steel columns 0.30 dia × 4.60, 4 across the front at x ±8.2 / ±2.7 z -7.40, 2 rear at x ±8.2 z +0.50, y 0.20-4.80 | 6 | 0.30 dia × 4.60 | Panel 05 plan (6 column dots), 01 front, 02 side | Column_00, Column_01, Column_10, Column_11, Column_20, Column_21 |
| RF-05 | Store shell: 12.0 × 7.0 m plan (x -6..+6, z +1..+8), cream stucco, back wall top 3.10, front wall top 4.60 (mono-pitch), body y 1.10-4.48 | 1 body + 1 plinth | 12.0 × 7.0, H 3.1 back / 4.6 front | Panel 02 side elevation (12.0 m, 4.6 m labels), 05 plan (12 × 7), 03 back, 01 front | Store_Body, Store_Plinth |
| RF-06 | Red rock stone plinth 0.90 m high around the store base, proud 0.12 m on front and sides, flush at back, red rock blocks with concrete cap band | 1 | 12.24 × 0.90 × 7.12 | Panel 01 front, 08 store front detail, 02 side | Store_Plinth |
| RF-07 | Store mono-pitch charcoal metal roof: 12.80 × 7.30 slab, top 4.62 at the front eave (z 0.70, 0.30 m overhang strip Store_Roof_Eave) down to 3.12 at the back (z 8.00), 0.40 m side overhang; 1 vent pipe 0.22 × 0.45 × 0.22 at (3.30, z 2.30, top 4.70) | 1 roof + 1 eave + 1 vent | 12.80 × 1.64 × 7.30; eave 12.80 × 0.14 × 0.30; vent 0.22 × 0.45 × 0.22 | Panel 04 3/4 hero, 02 side elevation (4.6 m front / 3.1 m back) | Store_Roof, Store_Roof_Eave, Store_Roof_Vent |
| RF-08 | Glazed double store door on the front: 1.80 × 2.20 × 0.14, x -0.90..+0.90, y 1.10-3.30, z 0.88-1.02, 2 leaves with kick panels, dim warm glass, push bars; rust head bar 2.10 × 0.16 × 0.16; concrete threshold step 2.00 × 0.20 × 0.45 | 1 door + 1 head + 1 step | 1.80 × 2.20; head 2.10 × 0.16 × 0.16; step 2.00 × 0.20 × 0.45 | Panel 08 store front detail, 01 front elevation | Store_Door, Store_Door_Head, Store_Door_Threshold |
| RF-09 | Shop display windows: 2 front windows 2.40 × 1.90 × 0.12 at x ±2.70, y 1.30-3.20, z 0.88-1.00, 4 panes each with dim warm interior shelf rows (no lettering), concrete sills 2.56 × 0.12 × 0.20 | 2 windows + 2 sills | 2.40 × 1.90; sill 2.56 × 0.12 × 0.20 | Panel 08 store front detail, 01 front elevation | Store_Window_L, Store_Window_R, Store_Sill_L, Store_Sill_R |
| RF-10 | Blank storefront sign board: charcoal board 4.80 × 0.42 × 0.10 above the door, x -2.40..+2.40, y 3.46-3.88, z 0.90-1.00, cream border, rust stripes, NO lettering | 1 | 4.80 × 0.42 × 0.10 | Panel 08 store front detail (sign band above door, faded signage note) | Store_Sign_Band |
| RF-11 | Front wall lantern on the viewer-left / west side of the door: 0.24 × 0.34 × 0.20 warm amber lamp at x 1.28, y 3.07-3.41, z 0.70-0.90, dark cage, bracket arm 0.08 × 0.08 × 0.24 to the wall | 1 lamp + 1 arm | 0.24 × 0.34 × 0.20; arm 0.08 × 0.08 × 0.24 | Panel 08 store front detail, 01 front | Store_Lamp_F, Store_Lamp_F_Arm |
| RF-12 | East (x -6.0) and west (x +6.0) side sash windows: 0.12 × 1.40 × 1.20 at z 2.40-3.60, y 1.70-3.10, 2 × 2 panes, concrete sills 0.20 × 0.12 × 1.36 | 2 windows + 2 sills | 0.12 × 1.40 × 1.20; sill 0.20 × 0.12 × 1.36 | Panel 02 side elevation (east sash window + sill), 04 3/4 hero (west side) | Store_Window_E, Store_Sill_E, Store_Window_W, Store_Sill_W |
| RF-13 | East (x -6.32) and west (x +6.32) side wall lanterns 0.20 × 0.34 × 0.24 at z 2.80, y 2.63-2.97, arms 0.24 × 0.08 × 0.08 to the wall | 2 lamps + 2 arms | 0.20 × 0.34 × 0.24; arm 0.24 × 0.08 × 0.08 | Panel 02 side elevation (lantern beside the sash window) | Store_Lamp_E, Store_Lamp_E_Arm, Store_Lamp_W, Store_Lamp_W_Arm |
| RF-14 | Side wall vents / AC boxes: 0.14 × 0.42 × 0.56 at z 5.20, y 2.09-2.51, east x -6.07, west x +6.07 (east on panel 02, west mirrored) | 2 | 0.14 × 0.42 × 0.56 | Panel 02 side elevation (wall vent box) | Store_Vent_E, Store_Vent_W |
| RF-15 | Plain back wall: cream stucco with stone plinth, no openings, covered by the mono-pitch roof (top 2.98 at z 8.00) | 0 extra parts | 12.0 × 1.88 wall face | Panel 03 back elevation (plain) | Store_Body (back face) |
| RF-16 | Pump islands: 2 concrete islands 0.90 × 0.22 × 3.20 at x ±4.20, y 0.20-0.42, z -2.60..+0.60, faded hazard bands at both ends | 2 | 0.90 × 0.22 × 3.20 | Panel 05 plan, 06 canopy/pump detail | Island_0, Island_1 |
| RF-17 | Fuel pumps: 4 pumps 0.64 × 2.00 × 0.52 on the islands at x ±4.20, z -1.85 and -0.15, y 0.42-2.42: cream body, charcoal base, rust band, blank dark dial (NO digits), charcoal head with small red rock emblem | 4 | 0.64 × 2.00 × 0.52 | Panel 06 pump detail (0.6 × 1.4 m pump, aged functional), 01 front | Pump_00, Pump_01, Pump_10, Pump_11 |
| RF-18 | Bollards: 4 faded red steel bollards 0.16 dia × 0.90 at x ±4.20, z -2.95 and +0.78, y 0.20-1.10, cream reflective band near the top | 4 | 0.16 dia × 0.90 | Panel 05 plan, 06 detail, 01 front | Bollard_0, Bollard_1, Bollard_2, Bollard_3 |
| RF-19 | Price sign: 1.80 m wide × 7.80 m tall (model top 7.80) at x 9.94..11.74, z -6.70..-6.48, front-left / west of the lot (sheet panel 01/05): pole 0.16 × 7.60 × 0.16 at x 11.82; top panel 1.80 × 2.20 × 0.22 y 5.60-7.80 cream with red rock emblem + rust border (no lettering); middle board 1.80 × 1.50 × 0.18 y 3.90-5.40 charcoal with two blank cream price rows (NO digits); low plate 1.80 × 1.30 × 0.16 y 2.40-3.70 blank cream with rust border | 1 pole + 3 panels | 1.80 × 7.80 overall; top panel 1.80 × 2.20 × 0.22 | Panel 07 price sign detail (1.8 m × 7.8 m), 01 front, 04 3/4 | Pylon_Pole, Pylon_Sign, Pylon_Sign_Mid, Pylon_Sign_Low |
| RF-20 | Green steel dumpster: 1.25 × 1.12 × 2.20 on the apron beside the east wall (-X), x -8.15..-6.90, y 0.20-1.32, z 5.40-7.60, ribbed sides, lid lip, no lettering; collision item per sheet note | 1 (prop, not collision mesh) | 1.25 × 1.12 × 2.20 | Panel 05 plan (east side), 04 3/4 hero | Dumpster |
| RF-21 | Concrete apron slab: 24.0 × 0.20 × 16.0, y 0-0.20, x -12..+12, z -8..+8 with straight expansion joints in a 6 m grid, no cracks / weeds / oil stains | 1 | 24.00 × 0.20 × 16.00 | Panel 05 top-down plan (site 24.0 × 18.0 incl. 2 m shoulder), 04 3/4 | Apron |
| RF-22 | Palette: cream stucco #E8DCC3, red rock stone #A65A3E, charcoal metal roof #4A4E4A, canopy paint #F0E6D0, rust trim #B85C38, pump concrete #C9C2B4, weathered metal #8A6A52, sage #7A8B6F, charcoal #3E4240, faded red #A6533A | atlas | 1024 px | Panel 09 material swatches, 10 palette | atlas ramps CREAM/STONE/ROOF/RUST/CONC/STEEL/SAGE/CHAR |
| RF-23 | No lettering or digits on any tile (G10): fascia blank, storefront sign blank, price rows blank, dial blank, dumpster blank, emblem only | all tiles | - | Sheet notes: faded signage; bar G10 | paint_atlas.py: no text drawn |
| RF-24 | Sheet-only notes not built: overgrowth (tunable), parked pickup prop (panel 11, 5.2 × 2.0 m, prop not a building part), interior separate sheet (only dim warm interior seen through glass) | 0 parts | - | Sheet notes + panel 11, separate interior sheet | none (documented in Sheet traps) |

## Old node name mapping (28 old names -> new)

All 28 old mesh names stay in the GLB as `RedrockFuel_<old>` empty nodes (68 preserved-name empties = 57 parts + 11 mapped old-only names) so nothing that looks up an old node name breaks. The 14 old-only names map to the new part centre or the old location:

| Old node | New node / empty | Note |
|---|---|---|
| `RedrockFuel_Apron` | Apron | same part, rebuilt 24.0 × 0.20 × 16.0 concrete slab with expansion joints |
| `RedrockFuel_Canopy` | Canopy | soffit deck 17.60 × 0.08 × 8.60 y 4.72-4.80 |
| `RedrockFuel_Canopy_Cap` | empty `RedrockFuel_Canopy_Cap` at (0, 5.16, -3.50) | old cap folded into Canopy_Roof (top y 5.20); name kept as empty at the roof centre |
| `RedrockFuel_Canopy_Fascia` | Canopy_Fascia | 18.0 × 0.36 × 9.0 blank cream fascia with rust stripes y 4.80-5.16 |
| `RedrockFuel_Column_00` | Column_00 | front-left column x -8.20, z -7.40 (new 3 × 2 grid) |
| `RedrockFuel_Column_01` | Column_01 | rear-left column x -8.20, z +0.50 |
| `RedrockFuel_Column_10` | Column_10 | front column x -2.70, z -7.40 |
| `RedrockFuel_Column_11` | Column_11 | front column x +2.70, z -7.40 |
| `RedrockFuel_Column_20` | Column_20 | front-right column x +8.20, z -7.40 |
| `RedrockFuel_Column_21` | Column_21 | rear-right column x +8.20, z +0.50 |
| `RedrockFuel_FillCaps` | empty `RedrockFuel_FillCaps` at (0, 0.29, 6.80) | old-only detail not on the sheet; dropped from geometry, name kept as empty at the old location |
| `RedrockFuel_Island_0` | Island_0 | concrete island x -4.20, y 0.20-0.42, z -2.60..+0.60 |
| `RedrockFuel_Island_1` | Island_1 | concrete island x +4.20 |
| `RedrockFuel_Kiosk_Body` | empty `RedrockFuel_Kiosk_Body` at (0, 2.79, 4.50) | old kiosk renamed store; name kept as empty at the Store_Body centre |
| `RedrockFuel_Kiosk_DoorHead` | empty `RedrockFuel_Kiosk_DoorHead` at (0, 3.38, 0.94) | mapped to Store_Door_Head centre |
| `RedrockFuel_Kiosk_DoorLeaf` | empty `RedrockFuel_Kiosk_DoorLeaf` at (0, 2.20, 0.95) | mapped to Store_Door centre |
| `RedrockFuel_Kiosk_DoorThreshold` | empty `RedrockFuel_Kiosk_DoorThreshold` at (0, 0.30, 0.66) | mapped to Store_Door_Threshold centre |
| `RedrockFuel_Kiosk_Roof` | empty `RedrockFuel_Kiosk_Roof` at (0, 3.80, 4.35) | mapped to Store_Roof centre |
| `RedrockFuel_Kiosk_SideWin` | empty `RedrockFuel_Kiosk_SideWin` at (-6.06, 2.40, 3.00) | mapped to Store_Window_E centre |
| `RedrockFuel_Kiosk_WinGlass` | empty `RedrockFuel_Kiosk_WinGlass` at (-2.70, 2.25, 0.94) | mapped to Store_Window_L centre |
| `RedrockFuel_Pump_00` | Pump_00 | pump x -4.20, z -1.85, y 0.42-2.42 |
| `RedrockFuel_Pump_01` | Pump_01 | pump x -4.20, z -0.15 |
| `RedrockFuel_Pump_10` | Pump_10 | pump x +4.20, z -1.85 |
| `RedrockFuel_Pump_11` | Pump_11 | pump x +4.20, z -0.15 |
| `RedrockFuel_Pylon_Pole` | Pylon_Pole | price sign pole x +11.82, z -6.60, y 0.20-7.80 |
| `RedrockFuel_Pylon_Sign` | Pylon_Sign | top panel 1.80 × 2.20 × 0.22 y 5.60-7.80; Mid and Low panels added as Pylon_Sign_Mid / Pylon_Sign_Low |
| `RedrockFuel_Sandbags_A` | empty `RedrockFuel_Sandbags_A` at (-8.00, 0.47, -6.50) | old-only sandbags not on the sheet; dropped from geometry, name kept as empty at the old location |
| `RedrockFuel_Sandbags_B` | empty `RedrockFuel_Sandbags_B` at (2.00, 0.47, -7.40) | old-only sandbags not on the sheet; dropped, name kept as empty at the old location |

New parts with no old name:

| New part(s) | Sheet role |
|---|---|
| `Canopy_Roof` | charcoal ribbed roof deck 17.80 × 0.08 × 8.80, top 5.20 (NEW, sheet panel 05/01/06) |
| `Canopy_Light_0..5` | 6 soffit LED underlights 0.50 × 0.08 × 0.30 (NEW, sheet panel 06) |
| `Canopy_Emblem` | red rock mountain emblem 3.20 × 0.50 × 0.30 on the canopy front roof edge (NEW, sheet panel 01/04) |
| `Store_Body` | cream stucco store body 12.0 × 3.38 × 7.0 (replaces old Kiosk_Body) |
| `Store_Plinth` | red rock stone plinth 12.24 × 0.90 × 7.12 (NEW, sheet panel 01/08) |
| `Store_Roof` | charcoal mono-pitch store roof main slab 12.80 × 1.64 × 7.00 (replaces old Kiosk_Roof) |
| `Store_Roof_Eave` | roof front eave strip 12.80 × 0.14 × 0.30 (30 cm overhang, NEW) |
| `Store_Roof_Vent` | roof vent pipe 0.22 × 0.45 × 0.22, top 4.70 (NEW) |
| `Store_Door` | glazed double door 1.80 × 2.20 × 0.14 (replaces old Kiosk_DoorLeaf) |
| `Store_Door_Head` | rust door head bar 2.10 × 0.16 × 0.16 (replaces old Kiosk_DoorHead) |
| `Store_Door_Threshold` | concrete threshold step 2.00 × 0.20 × 0.45 (replaces old Kiosk_DoorThreshold) |
| `Store_Window_L / _R` | 2 shop display windows 2.40 × 1.90 × 0.12 (L replaces old Kiosk_WinGlass, R NEW) |
| `Store_Sill_L / _R` | concrete sills 2.56 × 0.12 × 0.20 (NEW) |
| `Store_Sign_Band` | blank storefront sign board 4.80 × 0.42 × 0.10 (NEW, no lettering) |
| `Store_Lamp_F / _Arm` | front lantern 0.24 × 0.34 × 0.20 + arm 0.08 × 0.08 × 0.24 (NEW) |
| `Store_Window_E / _Sill_E, Store_Window_W / _Sill_W` | side sash windows 0.12 × 1.40 × 1.20 + sills (E at x -6.0 replaces old Kiosk_SideWin, W at x +6.0 NEW) |
| `Store_Lamp_E / _Arm, Store_Lamp_W / _Arm` | side lanterns 0.20 × 0.34 × 0.24 + arms 0.24 × 0.08 × 0.08 at x -6.32 / +6.32 (NEW) |
| `Store_Vent_E / _W` | side vents 0.14 × 0.42 × 0.56 at x -6.07 / +6.07 (NEW) |
| `Pylon_Sign_Mid / _Low` | price sign middle board 1.80 × 1.50 × 0.18 and lower plate 1.80 × 1.30 × 0.16 (NEW) |
| `Bollard_0..3` | 4 faded red bollards 0.16 dia × 0.90 (NEW, sheet panel 05/06) |
| `Dumpster` | green steel dumpster 1.25 × 1.12 × 2.20 beside the east wall x -8.15..-6.90 (NEW, sheet panel 05/04) |

## Size, grid, origin

- W × D × H: 24.00 × 16.00 × 7.80 m (header = part-table bounds = collision box = Done-when bounds; footprint 24 × 16 m equals the placement footprint [24, 16], inside the bar's ±10 % window 21.6..26.4 × 14.4..17.6 m; the placement row is untouched). The sheet site is 24.0 × 18.0 m but that 18.0 m includes the 2 m highway shoulder outside the pad (panel 05); the footprint window wins, so the apron is 24.0 × 16.0 m (canopy z -8..+1 = 9.0 m deep, store z +1..+8 = 7.0 m deep, 9 + 7 = 16).
- Bounds x -12.00..12.00 (apron), y 0.00..7.80 (Pylon_Sign top = sheet price sign 7.8 m), z -8.00..8.00 (apron; canopy front edge -8.0, store back +8.0). Bbox centre (0, 3.90, 0): origin is the ground centre, tol 0.002 m.
- **G11 height window derivation (sheet height lines ±10 %):** canopy top line "5.2 m" (panel 02/06) -> 4.68..5.72 m, model Canopy_Roof top 5.20 (Canopy_Fascia + emblem sit on it, emblem top 5.70 = 5.20 + 0.50 emblem, inside the canopy band); store front roof line "4.6 m" (panel 02) -> 4.14..5.06 m, model Store_Roof front top 4.62 (underside 4.48); store back wall line "3.1 m" (panel 02/03) -> 2.79..3.41 m, model Store_Body back top 2.98 / Store_Roof back top 3.12; price sign "7.8 m" (panel 07) -> 7.02..8.58 m, model Pylon_Sign top 7.80 (overall model height, equal to the sheet's tallest line). Every height line sits inside its ±10 % window.
- Plan grid (spec +X = sheet-left = west, east = -X, front = -Z): canopy x ±9.0, z -8.0..+1.0; store x ±6.0, z +1.0..+8.0; columns x ±8.2 / ±2.7 front z -7.40, x ±8.2 rear z +0.50; islands x ±4.20, z -2.60..+0.60; pumps x ±4.20, z -1.85 / -0.15; bollards x ±4.20, z -2.95 / +0.78; pylon (front-left, west) x 9.94..11.74, z -6.70..-6.48; dumpster (east side) x -8.15..-6.90, z 5.40..7.60.
- Person-scale items at real metres: door 2.20 m, canopy soffit 4.72 m, pump 2.00 m, bollard 0.90 m, plinth 0.90 m, counter-height sill 1.18 m, dumpster 1.12 m tall body. Front facade faces -Z (+Y up; Blender front +Y). Root node `redrock-fuel`.
- **Mesh nodes (2 draws):** `RedrockFuel_Paint`, `RedrockFuel_ink`. Node contract: root `redrock-fuel`, paint mesh `RedrockFuel_Paint`, ink mesh `RedrockFuel_ink`; preserved source names `RedrockFuel_<Part>` for all 57 parts + 11 mapped old-only empties. The game loads `models/redrock-fuel/redrock-fuel.glb` through `data/game/building_overrides.json` (no per-part node names read).

## Parts (painted mesh `RedrockFuel_Paint`, one atlas `mat_redrock-fuel`, 1024 px; hull rule in Ink)
### RedrockFuel_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| `Canopy_Roof` | prism | 17.800 × 0.080 × 8.800 | 0.000, 5.160, -3.500 | #4A4E4A | 164 | hull |
| `Canopy_Fascia` | prism | 18.000 × 0.360 × 9.000 | 0.000, 4.980, -3.500 | #E8DCC3 | 244 | hull |
| `Canopy` | prism | 17.600 × 0.080 × 8.600 | 0.000, 4.760, -3.500 | #8C9399 | 68 | hull |
| `Canopy_Light_0` | prism | 0.500 × 0.080 × 0.300 | -5.500, 4.680, -5.500 | #E8DCC3 | 12 | hull |
| `Canopy_Light_1` | prism | 0.500 × 0.080 × 0.300 | 0.000, 4.680, -5.500 | #E8DCC3 | 12 | hull |
| `Canopy_Light_2` | prism | 0.500 × 0.080 × 0.300 | 5.500, 4.680, -5.500 | #E8DCC3 | 12 | hull |
| `Canopy_Light_3` | prism | 0.500 × 0.080 × 0.300 | -5.500, 4.680, -1.500 | #E8DCC3 | 12 | hull |
| `Canopy_Light_4` | prism | 0.500 × 0.080 × 0.300 | 0.000, 4.680, -1.500 | #E8DCC3 | 12 | hull |
| `Canopy_Light_5` | prism | 0.500 × 0.080 × 0.300 | 5.500, 4.680, -1.500 | #E8DCC3 | 12 | hull |
| `Canopy_Emblem` | extrude | 3.200 × 0.500 × 0.300 | 0.000, 5.450, -7.750 | #B85C38 | 66 | hull |
| `Store_Roof` | extrude | 12.800 × 1.578 × 7.000 | 0.000, 3.769, 4.500 | #4A4E4A | 228 | hull |
| `Store_Roof_Eave` | extrude | 12.800 × 0.202 × 0.300 | 0.000, 4.519, 0.850 | #4A4E4A | 36 | hull |
| `Store_Roof_Vent` | prism | 0.220 × 0.450 × 0.220 | 3.300, 4.475, 2.300 | #8C9399 | 40 | hull |
| `Store_Door_Threshold` | prism | 2.000 × 0.200 × 0.450 | 0.000, 0.300, 0.660 | #C9C2B4 | 36 | hull |
| `Store_Door` | prism | 1.800 × 2.200 × 0.140 | 0.000, 2.200, 0.950 | #3E4240 | 104 | hull |
| `Store_Door_Head` | prism | 2.100 × 0.160 × 0.160 | 0.000, 3.380, 0.940 | #B85C38 | 52 | hull |
| `Store_Window_L` | prism | 2.400 × 1.900 × 0.120 | -2.700, 2.250, 0.940 | #3E4A50 | 88 | hull |
| `Store_Window_R` | prism | 2.400 × 1.900 × 0.120 | 2.700, 2.250, 0.940 | #3E4A50 | 88 | hull |
| `Store_Sill_L` | prism | 2.560 × 0.120 × 0.200 | -2.700, 1.240, 0.960 | #C9C2B4 | 68 | hull |
| `Store_Sill_R` | prism | 2.560 × 0.120 × 0.200 | 2.700, 1.240, 0.960 | #C9C2B4 | 68 | hull |
| `Store_Sign_Band` | prism | 4.800 × 0.420 × 0.100 | 0.000, 3.670, 0.950 | #3E4240 | 100 | hull |
| `Store_Lamp_F` | prism | 0.240 × 0.340 × 0.200 | 1.280, 3.240, 0.800 | #E8DCC3 | 40 | hull |
| `Store_Lamp_F_Arm` | prism | 0.080 × 0.080 × 0.240 | 1.280, 3.420, 0.900 | #3E4240 | 12 | hull |
| `Store_Window_E` | prism | 0.120 × 1.400 × 1.200 | -6.060, 2.400, 3.000 | #3E4A50 | 72 | hull |
| `Store_Sill_E` | prism | 0.200 × 0.120 × 1.360 | -6.040, 1.640, 3.000 | #C9C2B4 | 68 | hull |
| `Store_Window_W` | prism | 0.120 × 1.400 × 1.200 | 6.060, 2.400, 3.000 | #3E4A50 | 72 | hull |
| `Store_Sill_W` | prism | 0.200 × 0.120 × 1.360 | 6.040, 1.640, 3.000 | #C9C2B4 | 68 | hull |
| `Store_Lamp_E` | prism | 0.200 × 0.340 × 0.240 | -6.320, 2.800, 2.800 | #E8DCC3 | 40 | hull |
| `Store_Lamp_E_Arm` | prism | 0.240 × 0.080 × 0.080 | -6.120, 2.900, 2.800 | #3E4240 | 20 | hull |
| `Store_Lamp_W` | prism | 0.200 × 0.340 × 0.240 | 6.320, 2.800, 2.800 | #E8DCC3 | 40 | hull |
| `Store_Lamp_W_Arm` | prism | 0.240 × 0.080 × 0.080 | 6.120, 2.900, 2.800 | #3E4240 | 20 | hull |
| `Store_Vent_E` | prism | 0.140 × 0.420 × 0.560 | -6.070, 2.300, 5.200 | #8C9399 | 56 | hull |
| `Store_Vent_W` | prism | 0.140 × 0.420 × 0.560 | 6.070, 2.300, 5.200 | #8C9399 | 56 | hull |
| `Store_Body` | extrude | 12.000 × 3.380 × 7.000 | 0.000, 2.790, 4.500 | #E8DCC3 | 228 | hull |
| `Store_Plinth` | prism | 12.240 × 0.900 × 7.120 | 0.000, 0.650, 4.440 | #A65A3E | 228 | hull |
| `Column_00` | prism | 0.300 × 4.600 × 0.300 | -8.200, 2.500, -7.400 | #8C9399 | 48 | hull |
| `Column_01` | prism | 0.300 × 4.600 × 0.300 | -8.200, 2.500, 0.500 | #8C9399 | 48 | hull |
| `Column_10` | prism | 0.300 × 4.600 × 0.300 | -2.700, 2.500, -7.400 | #8C9399 | 48 | hull |
| `Column_11` | prism | 0.300 × 4.600 × 0.300 | 2.700, 2.500, -7.400 | #8C9399 | 48 | hull |
| `Column_20` | prism | 0.300 × 4.600 × 0.300 | 8.200, 2.500, -7.400 | #8C9399 | 48 | hull |
| `Column_21` | prism | 0.300 × 4.600 × 0.300 | 8.200, 2.500, 0.500 | #8C9399 | 48 | hull |
| `Island_0` | prism | 0.900 × 0.220 × 3.200 | -4.200, 0.310, -1.000 | #C9C2B4 | 36 | hull |
| `Island_1` | prism | 0.900 × 0.220 × 3.200 | 4.200, 0.310, -1.000 | #C9C2B4 | 36 | hull |
| `Pump_00` | prism | 0.640 × 2.000 × 0.520 | -4.200, 1.420, -1.850 | #E8DCC3 | 64 | hull |
| `Pump_01` | prism | 0.640 × 2.000 × 0.520 | -4.200, 1.420, -0.150 | #E8DCC3 | 64 | hull |
| `Pump_10` | prism | 0.640 × 2.000 × 0.520 | 4.200, 1.420, -1.850 | #E8DCC3 | 64 | hull |
| `Pump_11` | prism | 0.640 × 2.000 × 0.520 | 4.200, 1.420, -0.150 | #E8DCC3 | 64 | hull |
| `Bollard_0` | prism | 0.160 × 0.900 × 0.160 | -4.200, 0.650, -2.950 | #A6533A | 48 | hull |
| `Bollard_1` | prism | 0.160 × 0.900 × 0.160 | 4.200, 0.650, -2.950 | #A6533A | 48 | hull |
| `Bollard_2` | prism | 0.160 × 0.900 × 0.160 | -4.200, 0.650, 0.780 | #A6533A | 48 | hull |
| `Bollard_3` | prism | 0.160 × 0.900 × 0.160 | 4.200, 0.650, 0.780 | #A6533A | 48 | hull |
| `Pylon_Pole` | prism | 0.160 × 7.600 × 0.160 | 11.820, 4.000, -6.600 | #8C9399 | 72 | hull |
| `Pylon_Sign` | prism | 1.800 × 2.200 × 0.220 | 10.840, 6.700, -6.590 | #E8DCC3 | 68 | hull |
| `Pylon_Sign_Mid` | prism | 1.800 × 1.500 × 0.180 | 10.840, 4.650, -6.600 | #3E4240 | 68 | hull |
| `Pylon_Sign_Low` | prism | 1.800 × 1.300 × 0.160 | 10.840, 3.050, -6.600 | #E8DCC3 | 68 | hull |
| `Dumpster` | prism | 1.250 × 1.120 × 2.200 | -7.525, 0.760, 6.500 | #7A8B6F | 44 | hull |
| `Apron` | prism | 24.000 × 0.200 × 16.000 | 0.000, 0.100, 0.000 | #C9C2B4 | 68 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `RedrockFuel_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m). Ink growth cap 0.045 m (bar: growth <= 0.035 m): build: INK src_verts=1983 src_tris=3738 -> verts=1983 tris=3738 maxdisp=0.0350 clamped=1836 grounded=4 dropped_inner=2012, ink top clamped at 7.830 m.
- **Hull manifest:** 57 hull, 0 detail parts (57 rows). Hull: Canopy_Roof, Canopy_Fascia, Canopy, Canopy_Light_0, Canopy_Light_1, Canopy_Light_2, Canopy_Light_3, Canopy_Light_4, Canopy_Light_5, Canopy_Emblem, Store_Roof, Store_Roof_Eave, Store_Roof_Vent, Store_Door_Threshold, Store_Door, Store_Door_Head, Store_Window_L, Store_Window_R, Store_Sill_L, Store_Sill_R, Store_Sign_Band, Store_Lamp_F, Store_Lamp_F_Arm, Store_Window_E, Store_Sill_E, Store_Window_W, Store_Sill_W, Store_Lamp_E, Store_Lamp_E_Arm, Store_Lamp_W, Store_Lamp_W_Arm, Store_Vent_E, Store_Vent_W, Store_Body, Store_Plinth, Column_00, Column_01, Column_10, Column_11, Column_20, Column_21, Island_0, Island_1, Pump_00, Pump_01, Pump_10, Pump_11, Bollard_0, Bollard_1, Bollard_2, Bollard_3, Pylon_Pole, Pylon_Sign, Pylon_Sign_Mid, Pylon_Sign_Low, Dumpster, Apron. Detail: none.
- Hull rule: every `hull` row has min dimension >= 0.064 m; thinnest parts are the lamp bracket arms 0.08 m, windows/doors/sills/sign panels 0.10-0.14 m, canopy roof deck 0.08 m, store roof slab 0.14 m, pylon pole 0.16 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps, d = dot(face normal, normalize(0.4, 0.5, 0.75)): all parts use the warm steps light (1.00, 1.00, 1.00) / mid (0.80, 0.75, 0.68) / dark (0.56, 0.46, 0.38); the colour comes from the painted atlas tiles.
- Painted material `mat_redrock-fuel`: one 1024 px sRGB hand-painted atlas `models/redrock-fuel/redrock-fuel-paint.png` (19494 B, sha256 `7e7ecd22df2e0fec88f40412d038b1171bb72790009775945847878427b3b94d`, PIL L min 49 / max 200 / mean 104.53), 57 tiles sized to the main face aspect (one per part; Canopy_Roof 160x79; Store_Roof 159x89; Canopy_Fascia 160x80; Store_Body 159x95; Store_Plinth 160x93; Store_Door 131x160; Store_Window_L 160x127; Store_Sign_Band 183x16; Pump_00 51x159; Pylon_Sign 131x160; Apron 160x107; Column_00 16x245 px); every face is mapped with one uniform texel scale in u and v over its projection side (measured on the layout: UV anisotropy median 1.000, min 1.000, max 1.414, max on faces >= 0.5 m² 1.001); every tile is built from 3 flat value bands plus clean ordered parallel hatch on the dark band only, with flat accent colours for functional details (glass panes, lamps, sign emblems, hazard bands, stone blocks); no blobs, no rust streaks, no wear, no grain, no cracks; palette from the sheet swatches; no lettering or digits on any tile (blank sign boards, blank dial, blank price rows); roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas gate: PIL L min >= 44 (measured 49, 0 px under 44), atlas mean 104.53 (gate 100-110), all 57 tiles >= 3 colours; roof tiles min >= 60 and mean >= 95 (G9): Canopy_Roof min 76 mean 120.3 (160x79 px), Store_Roof min 76 mean 120.3 (159x89 px), roof hatch ink (90, 82, 68) L = 85; darkest tile mean 96 (Canopy_Emblem), brightest tile mean 165 (Store_Body). The atlas script rewrites the PNG, then the build embeds exactly that PNG and precheck proves the GLB embedded image bytes equal the committed PNG (precheck PRECHECK_OK: `GLB_IMAGE_EMBEDDED IDENTICAL=True`, 19,494 B both, same sha256 `7e7ecd22df2e0fec88f40412d038b1171bb72790009775945847878427b3b94d`). GLB 579008 B = 565.4 KB, sha256 `8e0ded23d434466ec48d9a666c7166f0090f28072e088fe36f7eec5310c0e33e`.

## Collision and use

- Collision box: x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m (one axis-aligned box; the placement row `redrock-fuel` stays unchanged, `collide: true`, `yOffset: -0.03`).
- Use: roadside gas station landmark on the highway pad. Canopy covers the pump islands; store, pylon and dumpster stand on the apron. Sheet collision note: canopy columns, bollards and dumpster are the thin obstacles; they sit inside the box (the game uses the single box).
- Stage order (build): 1 roof (canopy roof, fascia, soffit, lights, emblem, store roof, vent) 918 tris; 2 doors/windows/storefront 1168 tris; 3 walls/store/columns/islands/pumps/bollards/pylon/dumpster 1584 tris; 4 ground apron 68 tris.

## Sheet traps

- Sheet front elevation (panel 01) and plan (panel 05) are the plan master: pylon front-left (west, spec +X), dumpster beside the east wall (spec -X); panel 04 hero is captioned "(SE)" but draws the short wall with the dumpster on the image left (a SW view) - panel 05 plan wins. Similarly panel 02 side elevation labels "12.0 m" at the wrong places and its pixel scale disagrees with panel 05 plan; panel 05 plan + the explicit dimension callouts are the layout master (canopy 18.0 × 9.0, store 12.0 × 7.0, pump 0.6 × 1.4, sign 1.8 × 7.8, site 24.0 × 18.0).
- Site depth on the sheet is 18.0 m but the 2 m highway shoulder is outside the pad; the placement footprint [24, 16] and old model 24 × 16 win -> apron 24.0 × 16.0 m (canopy 9 + store 7).
- Canopy top is labelled 5.2 m and canopy height 5.20 in the notes; the fascia band is 0.40 m and the LED strip sits under the soffit (y 4.64-4.72). Modelled as deck top 5.20, fascia 4.80-5.16, soffit 4.72-4.80, lights 4.64-4.72.
- Store front height is labelled 4.6 m while the back wall is 3.1 m; the mono-pitch roof slab is 0.14 m thick and is modelled 4.48-4.62 at the front (overhang 0.30 m past the wall face) to 2.98-3.12 at the back bound. The "4.6 m" is the roof top at the front, not the wall top.
- Overgrowth and the parked pickup (panel 11) are sheet notes/props, not parts of this building; not built. The interior sheet is separate; only dim warm interior rows are painted behind the glass.
- Sign panels and fascia are faded/blank on the sheet (notes: faded signage) and the bar forbids lettering/digits on tiles (G10): all sign faces, the price board, the pump dial and the dumpster are blank plates with emblems/borders only.
- 28 old model names vs 54 sheet parts: old-only FillCaps, Sandbags_A/B, Canopy_Cap and Kiosk_* are kept as empties with mapped positions (see mapping table) so no old lookup breaks.

## Done when

- [ ] Bounds: x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m
- [ ] Collision box matches Bounds: x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m
- [ ] Budget: paint tris 3738 / cap 6000; ink tris 3738; total 7476 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 57 hull, 0 detail parts (57 rows)
- [ ] `python3 tools/check_model_spec.py models/specs/redrock-fuel.md` PASS; `python3 models/redrock-fuel/build/precheck_layout.py` PRECHECK_OK; `models/redrock-fuel/build/audit.log` 11/11 PASS.
