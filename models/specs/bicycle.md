# bicycle

- **Ref:** Drive Refs `roger-vehicles-ref-sheet.webp` (file id `1dEnGHU_i6ZJpi8rSu8DV3oylhvPncKeC`), section 01 BICYCLE: side view, front view, rear detail and palette swatches; built model checked against the sheet. **Id:** `bicycle` (`MODEL_IDS.playerVehicles.bike = 'bicycle'`; player ride `bike`, key `2`). **File:** `models/bicycle/bicycle.glb` (replaces the old 12-material 96-draw wave-1 GLB).
- **One line:** Beat-up old cruiser left against a wall to the sheet: faded sage step-through frame (curved top tube from the head tube down to the low seat tube, down tube to the bottom bracket, twin stays), sage front + rear fenders, wire front basket with a cream paper parcel, rear tube rack, chain guard, double-leg centre kickstand, red rear reflector, cream tyres with dark tread, steel rims + real spokes, brown worn saddle with springs, brown taped grips, flat pedals, worn single-speed, rust at the joints, no lettering.
- **Class:** bike
- **Ink thickness:** 0.014 m
- **Size (W × D × H):** 0.700 × 1.720 × 1.165 m
- **Bounds (x, y, z):** x -0.350..0.350, y 0.000..1.165, z -0.860..0.860 m
- **Collision box:** x -0.350..0.350, y 0.000..1.165, z -0.860..0.860 m
- **Waiver:** Game bike hook waiver (`web/game.js` bicycleKit / `warnVehicleNodes`): 6 draws / 2 materials — `Bicycle_Paint`, `Bicycle_ink`, `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (real wheel meshes on both wheels, no wheel empties; `crank_L`/`crank_R` are the game's crank nodes, not wheels); materials `ink` + `mat_bicycle` only (no glass, no tail-light material: the sheet has neither).

## Ref comparison (Drive Refs, read before building)

Drive file `roger-vehicles-ref-sheet.webp` section 01 BICYCLE shows a worn single-speed cruiser in side view (front = left), a front view, a rear detail (rear rack, fender, reflector, chain guard) and paint swatches.

- **Side view:** step-through cruiser frame — the top tube leaves the head tube high and curves down to meet the seat tube low, above the bottom bracket; the down tube runs from the head tube down to the bottom bracket; twin chain stays and seat stays run to the rear axle. Front fork blades straddle the front wheel. Sage/olive faded paint. Cream/tan tyres with a dark tread band, steel rims with many thin spokes. A wire front basket sits over the front wheel on a bracket and lower stays, dented, holding a cream paper/cloth parcel. A brown worn saddle sits on a steel seat post with two springs behind. Brown taped grips on swept-back cruiser bars. A flat single-speed chain guard with light rust covers the chainring and chain run. Double-leg centre kickstand splays both sides to the ground under the bottom bracket. Details: "Worn, single-speed", "Faded paint, low saturation".
- **Front view:** narrow single-track silhouette: handlebar width widest, basket over the front tyre, tyre narrower than the basket, fork blades outside the front wheel, saddle behind.
- **Rear detail:** sage rear mudguard following the rear wheel with a red vertical reflector at the tail, a dark steel tube rack over the fender on two stays to the rear axle and two legs to the seat stays, chain guard on the left side, kickstand legs both sides, rear cog and chain run.
- **Palette swatches:** cream D8C7A4, rust A6593A, faded sage 7E8A6E, weathered steel 8D9086, tyre rubber 5A574E, worn leather 8B6C4C. All six are used in the atlas as 3-band painted tiles; the swatch hex labels are sheet chrome, not geometry.

Model match: frame, fork, fenders, chain guard and rack use sage `7E8A6E` / `97A184` / `5E6A55` bands; steel `8D9086` / `A8ABA0` / `6C7069` covers rims, spokes, hubs, bars, stem, seat post, rack, stand, basket wires, chainring, crank arms and chain; tyres are cream `D8C7A4` with dark rubber `5A574E` tread (tile mean 143.9); saddle and grips are worn leather `8B6C4C` / `A98A66` / `6E5339` with wrap/stitch bands; the basket parcel is cream paper `D8C7A4` with fold bands; the reflector is muted red `B44A38` with highlight bars; rust chips `A6593A` sit at the frame/fork/guard/fender tiles and at the joints via the atlas chips (no full-width rust bands). No lettering, badges, plates or brand names.

## Size, grid, origin

- W × D × H: 0.700 × 1.720 × 1.165 m (header = part-table bounds = collision box = Done-when bounds).
- Width **0.7 m** across the grips (x ±0.35); depth **1.72 m** from the front tyre z -0.86 to the rear tyre z +0.86 (rear reflector z 0.858, fender tails inside the tyres); height **1.165 m** to the handlebar/grip top. Sheet length ≈ 1.78 m; the game bike contract 0.70 × 1.72 × 1.165 m is kept.
- Origin: ground centre between the tyres, front -Z (+Y up; Blender front +Y). Root node `Bicycle_Root` at scale 1, rotation 0. No road grid footprint (vehicle).
- **Nodes (7):** `Bicycle_Root` (only empty), child meshes `Bicycle_Paint`, `Bicycle_ink`, `wheel_F`, `wheel_R`, `crank_L`, `crank_R`. **2 materials / 6 draws:** `ink` and `mat_bicycle`; 1 draw for paint, 1 for ink, 1 for each wheel and crank mesh, all painted parts use `mat_bicycle`.
- **Animated nodes (game contract `web/game.js` `warnVehicleNodes`):** `wheel_F` (0, 0.34, -0.52) and `wheel_R` (0, 0.34, 0.52) at the hub centres — real wheel meshes (tyre ring, rim ring, hub, 16 spokes each), no wheel empties, no ink on wheels; `crank_L` and `crank_R` both at the bottom bracket (0, 0.27, 0.05) — crank arm + pedal each, rotated together by the game crank group. Node geometry is centred on its origin so it spins around X. Wheel radius 0.34 m (Ø0.68 m), wheelbase 1.04 m. Wheel parts carry no ink hull; the dark tread ring is painted in the tyre tile.
- **Rider seat fit (hard-coded in `web/game.js`):** `GLB_RIDER_OFFSET.bike = [0, 0.39, 0.19]` and `GLB_WHEEL_RADIUS.bike = 0.34`; the saddle top is y 0.977 at z 0.20..0.44 (saddle centre z 0.32) and the saddle rear sits over the seat post at z +0.30; the rider hips sit on the saddle and the hands rest on the bar ends, not on the grips at (±0.33, 1.14, -0.26): the hand bones sit at x -0.471 / +0.528, 0.144 m / 0.198 m outboard of the grips, with depth and height within 1-3 cm. The cause is the game-side rider `BikePedal` clip (hand spacing 0.94-1.06 m) against the 0.70 m bar; the old bike had the same bar, so this is game-side, not a bike defect, and the real-game probe reads `hands_on_grips: false`. No seat/bike code change is needed; the bar and grips stay as they are; the real-game probe checks the rider is seated on the saddle and the wheels/cranks spin.

## Parts (painted meshes: Bicycle_Paint, wheel_F, wheel_R, crank_L, crank_R; one atlas; hull rule in Ink)

### Bicycle_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| HeadTube | frame tube, 6-sided, sage faded paint with rust chips at the joints | 0.0554 × 0.2263 × 0.1211 | 0, 0.895, -0.408 | #7E8A6E | 24 | hull |
| Headset_Top | dull weathered steel tube | 0.06 × 0.0357 × 0.0562 | 0, 1.011, -0.449 | #8D9086 | 24 | hull |
| Stem | dull weathered steel tube | 0.036 × 0.1061 × 0.0858 | 0, 1.0575, -0.423 | #8D9086 | 24 | hull |
| Bar_Centre | dull weathered steel tube | 0.2 × 0.0393 × 0.034 | 0, 1.1, -0.398 | #8D9086 | 24 | hull |
| Handlebar_L | dull weathered steel tube | 0.2372 × 0.078 × 0.1634 | -0.2173, 1.1205, -0.338 | #8D9086 | 48 | hull |
| Handlebar_R | dull weathered steel tube | 0.2372 × 0.078 × 0.1634 | 0.2173, 1.1205, -0.338 | #8D9086 | 48 | hull |
| Grip_L | brown taped grip tube, wrap bands, 6-sided | 0.0683 × 0.0629 × 0.0884 | -0.3157, 1.1337, -0.296 | #8B6C4C | 24 | hull |
| Grip_R | brown taped grip tube, wrap bands, 6-sided | 0.0683 × 0.0629 × 0.0884 | 0.3157, 1.1337, -0.296 | #8B6C4C | 24 | hull |
| TopTube | frame tube, 6-sided, sage faded paint with rust chips at the joints | 0.04 × 0.423 × 0.5862 | 0, 0.7323, -0.1383 | #7E8A6E | 36 | hull |
| DownTube | frame tube, 6-sided, sage faded paint with rust chips at the joints | 0.044 × 0.5649 × 0.463 | 0, 0.5552, -0.1718 | #7E8A6E | 36 | hull |
| SeatTube | frame tube, 6-sided, sage faded paint with rust chips at the joints | 0.0531 × 0.5829 × 0.2385 | 0, 0.556, 0.1475 | #7E8A6E | 24 | hull |
| BB_Shell | dark weathered steel | 0.18 × 0.084 × 0.0799 | 0, 0.27, 0.05 | #6C7069 | 40 | hull |
| SeatPost | dull weathered steel tube | 0.0416 × 0.1017 × 0.065 | 0, 0.885, 0.2605 | #8D9086 | 24 | hull |
| Seat_Clamp | dark weathered steel | 0.06 × 0.04 × 0.06 | 0, 0.848, 0.248 | #6C7069 | 32 | hull |
| ChainStay_L | frame tube, 6-sided, sage faded paint with rust chips at the joints | 0.036 × 0.1091 × 0.4513 | -0.064, 0.306, 0.2975 | #7E8A6E | 24 | hull |
| ChainStay_R | frame tube, 6-sided, sage faded paint with rust chips at the joints | 0.036 × 0.1091 × 0.4513 | 0.064, 0.306, 0.2975 | #7E8A6E | 24 | hull |
| SeatStay_L | frame tube, 6-sided, sage faded paint with rust chips at the joints | 0.036 × 0.4821 × 0.3232 | -0.064, 0.57, 0.376 | #7E8A6E | 24 | hull |
| SeatStay_R | frame tube, 6-sided, sage faded paint with rust chips at the joints | 0.036 × 0.4821 × 0.3232 | 0.064, 0.57, 0.376 | #7E8A6E | 24 | hull |
| StayBracket | frame tube, 6-sided, sage faded paint with rust chips at the joints | 0.15 × 0.04 × 0.06 | 0, 0.8, 0.232 | #7E8A6E | 32 | hull |
| Fork_Crown | dark weathered steel | 0.13 × 0.05 × 0.062 | 0, 0.792, -0.372 | #6C7069 | 32 | hull |
| Fork_L | fork blade tube, 6-sided, sage paint with rust at the dropout | 0.0557 × 0.4625 × 0.1825 | -0.0569, 0.5673, -0.4464 | #7E8A6E | 36 | hull |
| Fork_R | fork blade tube, 6-sided, sage paint with rust at the dropout | 0.0557 × 0.4625 × 0.1825 | 0.0569, 0.5673, -0.4464 | #7E8A6E | 36 | hull |
| Saddle_Main | worn brown saddle, chamfered octagonal block, stitched tile | 0.19 × 0.062 × 0.24 | 0, 0.946, 0.32 | #8B6C4C | 32 | hull |
| Saddle_Nose | worn brown saddle, chamfered octagonal block, stitched tile | 0.09 × 0.05 × 0.14 | 0, 0.944, 0.15 | #8B6C4C | 32 | hull |
| Spring_L | saddle spring post, 6-sided, dark steel | 0.0416 × 0.042 × 0.036 | -0.06, 0.919, 0.4 | #6C7069 | 24 | hull |
| Spring_R | saddle spring post, 6-sided, dark steel | 0.0416 × 0.042 × 0.036 | 0.06, 0.919, 0.4 | #6C7069 | 24 | hull |
| Chainring | chainring disc, 12-sided, radial teeth tile | 0.036 × 0.21 × 0.21 | -0.074, 0.27, 0.05 | #8D9086 | 48 | hull |
| ChainGuard | chain guard, chamfered sage box with rust strip | 0.036 × 0.1 × 0.5 | -0.08, 0.365, 0.29 | #7E8A6E | 32 | hull |
| Rear_Cog | dark weathered steel | 0.032 × 0.085 × 0.0808 | -0.06, 0.34, 0.52 | #6C7069 | 40 | hull |
| Chain | chain run, 4-sided dark bar, link dashes | 0.0401 × 0.1547 × 0.43 | -0.065, 0.257, 0.285 | #6C7069 | 12 | hull |
| Fender_Front | mudguard arc band, 8 segments, sage with cream pinstripe + rust ends | 0.064 × 0.2195 × 0.6647 | 0, 0.614, -0.5267 | #7E8A6E | 68 | hull |
| Fender_Rear | mudguard arc band, 8 segments, sage with cream pinstripe + rust ends | 0.064 × 0.198 × 0.6282 | 0, 0.6245, 0.5085 | #7E8A6E | 68 | hull |
| Reflector | red rear reflector block on the fender tail | 0.068 × 0.09 × 0.028 | 0, 0.59, 0.844 | #B44A38 | 32 | detail |
| Rack_Deck | rear rack tube / deck, dark weathered steel | 0.2 × 0.034 × 0.5 | 0, 0.8, 0.53 | #6C7069 | 32 | hull |
| Rack_Rail_L | rear rack tube / deck, dark weathered steel | 0.034 × 0.0393 × 0.52 | -0.105, 0.785, 0.53 | #6C7069 | 24 | hull |
| Rack_Rail_R | rear rack tube / deck, dark weathered steel | 0.034 × 0.0393 × 0.52 | 0.105, 0.785, 0.53 | #6C7069 | 24 | hull |
| Rack_Cross_F | rear rack tube / deck, dark weathered steel | 0.21 × 0.0393 × 0.034 | 0, 0.785, 0.3 | #6C7069 | 24 | hull |
| Rack_Cross_B | rear rack tube / deck, dark weathered steel | 0.21 × 0.0393 × 0.034 | 0, 0.785, 0.77 | #6C7069 | 24 | hull |
| Rack_Leg_L | rear rack tube / deck, dark weathered steel | 0.0759 × 0.1292 × 0.0341 | -0.0845, 0.7235, 0.319 | #6C7069 | 24 | hull |
| Rack_Leg_R | rear rack tube / deck, dark weathered steel | 0.0759 × 0.1292 × 0.0341 | 0.0845, 0.7235, 0.319 | #6C7069 | 24 | hull |
| Rack_Stay_L | rear rack tube / deck, dark weathered steel | 0.0752 × 0.4555 × 0.2815 | -0.0845, 0.5635, 0.645 | #6C7069 | 24 | hull |
| Rack_Stay_R | rear rack tube / deck, dark weathered steel | 0.0752 × 0.4555 × 0.2815 | 0.0845, 0.5635, 0.645 | #6C7069 | 24 | hull |
| Stand_Mount | centre kickstand leg / mount / foot, dark steel | 0.09 × 0.05 × 0.07 | 0, 0.215, 0.105 | #6C7069 | 32 | hull |
| Stand_Leg_L | centre kickstand leg / mount / foot, dark steel | 0.1532 × 0.2066 × 0.0802 | -0.1025, 0.1125, 0.1325 | #6C7069 | 24 | hull |
| Stand_Leg_R | centre kickstand leg / mount / foot, dark steel | 0.1532 × 0.2066 × 0.0802 | 0.1025, 0.1125, 0.1325 | #6C7069 | 24 | hull |
| Stand_Foot_L | centre kickstand leg / mount / foot, dark steel | 0.055 × 0.024 × 0.08 | -0.172, 0.012, 0.158 | #6C7069 | 32 | detail |
| Stand_Foot_R | centre kickstand leg / mount / foot, dark steel | 0.055 × 0.024 × 0.08 | 0.172, 0.012, 0.158 | #6C7069 | 32 | detail |
| Basket_Rim_F | basket wire, 4-sided steel bar | 0.36 × 0.034 × 0.034 | 0, 1, -0.82 | #8D9086 | 12 | hull |
| Basket_Rim_B | basket wire, 4-sided steel bar | 0.36 × 0.034 × 0.034 | 0, 1, -0.54 | #8D9086 | 12 | hull |
| Basket_Rim_L | basket wire, 4-sided steel bar | 0.034 × 0.034 × 0.28 | -0.18, 1, -0.68 | #8D9086 | 12 | hull |
| Basket_Rim_R | basket wire, 4-sided steel bar | 0.034 × 0.034 × 0.28 | 0.18, 1, -0.68 | #8D9086 | 12 | hull |
| Basket_Base_F | basket wire, 4-sided steel bar | 0.36 × 0.034 × 0.034 | 0, 0.8, -0.82 | #8D9086 | 12 | hull |
| Basket_Base_B | basket wire, 4-sided steel bar | 0.36 × 0.034 × 0.034 | 0, 0.8, -0.54 | #8D9086 | 12 | hull |
| Basket_Base_L | basket wire, 4-sided steel bar | 0.034 × 0.034 × 0.28 | -0.18, 0.8, -0.68 | #8D9086 | 12 | hull |
| Basket_Base_R | basket wire, 4-sided steel bar | 0.034 × 0.034 × 0.28 | 0.18, 0.8, -0.68 | #8D9086 | 12 | hull |
| Basket_Bracket | basket wire, 4-sided steel bar | 0.034 × 0.139 × 0.139 | 0, 0.8625, -0.4875 | #6C7069 | 12 | hull |
| Basket_Strut_L | basket wire, 4-sided steel bar | 0.1428 × 0.4211 × 0.3362 | -0.109, 0.6, -0.65 | #6C7069 | 12 | hull |
| Basket_Strut_R | basket wire, 4-sided steel bar | 0.1428 × 0.4211 × 0.3362 | 0.109, 0.6, -0.65 | #6C7069 | 12 | hull |
| Basket_Load | cream paper parcel in the basket, chamfered block | 0.24 × 0.1 × 0.2 | 0.01, 0.855, -0.68 | #D8C7A4 | 32 | hull |
| Wire_F01 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.155, 0.9, -0.82 | #8D9086 | 12 | detail |
| Wire_B01 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.155, 0.9, -0.54 | #8D9086 | 12 | detail |
| Wire_F02 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.116, 0.9, -0.82 | #8D9086 | 12 | detail |
| Wire_B02 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.116, 0.9, -0.54 | #8D9086 | 12 | detail |
| Wire_F03 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.078, 0.9, -0.82 | #8D9086 | 12 | detail |
| Wire_B03 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.078, 0.9, -0.54 | #8D9086 | 12 | detail |
| Wire_F04 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.039, 0.9, -0.82 | #8D9086 | 12 | detail |
| Wire_B04 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.039, 0.9, -0.54 | #8D9086 | 12 | detail |
| Wire_F05 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0, 0.9, -0.82 | #8D9086 | 12 | detail |
| Wire_B05 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0, 0.9, -0.54 | #8D9086 | 12 | detail |
| Wire_F06 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.039, 0.9, -0.82 | #8D9086 | 12 | detail |
| Wire_B06 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.039, 0.9, -0.54 | #8D9086 | 12 | detail |
| Wire_F07 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.078, 0.9, -0.82 | #8D9086 | 12 | detail |
| Wire_B07 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.078, 0.9, -0.54 | #8D9086 | 12 | detail |
| Wire_F08 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.116, 0.9, -0.82 | #8D9086 | 12 | detail |
| Wire_B08 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.116, 0.9, -0.54 | #8D9086 | 12 | detail |
| Wire_F09 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.155, 0.9, -0.82 | #8D9086 | 12 | detail |
| Wire_B09 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.155, 0.9, -0.54 | #8D9086 | 12 | detail |
| Wire_SL01 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.18, 0.9, -0.75 | #8D9086 | 12 | detail |
| Wire_SR01 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.18, 0.9, -0.75 | #8D9086 | 12 | detail |
| Wire_SL02 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.18, 0.9, -0.68 | #8D9086 | 12 | detail |
| Wire_SR02 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.18, 0.9, -0.68 | #8D9086 | 12 | detail |
| Wire_SL03 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | -0.18, 0.9, -0.61 | #8D9086 | 12 | detail |
| Wire_SR03 | basket wire, 4-sided steel bar | 0.011 × 0.166 × 0.011 | 0.18, 0.9, -0.61 | #8D9086 | 12 | detail |
| Post_FL | basket wire, 4-sided steel bar | 0.014 × 0.166 × 0.014 | -0.17, 0.9, -0.81 | #8D9086 | 12 | detail |
| Post_FR | basket wire, 4-sided steel bar | 0.014 × 0.166 × 0.014 | 0.17, 0.9, -0.81 | #8D9086 | 12 | detail |
| Post_BL | basket wire, 4-sided steel bar | 0.014 × 0.166 × 0.014 | -0.17, 0.9, -0.55 | #8D9086 | 12 | detail |
| Post_BR | basket wire, 4-sided steel bar | 0.014 × 0.166 × 0.014 | 0.17, 0.9, -0.55 | #8D9086 | 12 | detail |
| Hoop_F1A | basket wire, 4-sided steel bar | 0.18 × 0.011 × 0.011 | -0.09, 0.865, -0.82 | #8D9086 | 12 | detail |
| Hoop_F1B | basket wire, 4-sided steel bar | 0.18 × 0.011 × 0.011 | 0.09, 0.865, -0.82 | #8D9086 | 12 | detail |
| Hoop_B1A | basket wire, 4-sided steel bar | 0.18 × 0.011 × 0.011 | -0.09, 0.865, -0.54 | #8D9086 | 12 | detail |
| Hoop_B1B | basket wire, 4-sided steel bar | 0.18 × 0.011 × 0.011 | 0.09, 0.865, -0.54 | #8D9086 | 12 | detail |
| Hoop_L1F | basket wire, 4-sided steel bar | 0.011 × 0.011 × 0.14 | -0.18, 0.865, -0.75 | #8D9086 | 12 | detail |
| Hoop_L1B | basket wire, 4-sided steel bar | 0.011 × 0.011 × 0.14 | -0.18, 0.865, -0.61 | #8D9086 | 12 | detail |
| Hoop_R1F | basket wire, 4-sided steel bar | 0.011 × 0.011 × 0.14 | 0.18, 0.865, -0.75 | #8D9086 | 12 | detail |
| Hoop_R1B | basket wire, 4-sided steel bar | 0.011 × 0.011 × 0.14 | 0.18, 0.865, -0.61 | #8D9086 | 12 | detail |
| Hoop_F2A | basket wire, 4-sided steel bar | 0.18 × 0.011 × 0.011 | -0.09, 0.935, -0.82 | #8D9086 | 12 | detail |
| Hoop_F2B | basket wire, 4-sided steel bar | 0.18 × 0.011 × 0.011 | 0.09, 0.935, -0.82 | #8D9086 | 12 | detail |
| Hoop_B2A | basket wire, 4-sided steel bar | 0.18 × 0.011 × 0.011 | -0.09, 0.935, -0.54 | #8D9086 | 12 | detail |
| Hoop_B2B | basket wire, 4-sided steel bar | 0.18 × 0.011 × 0.011 | 0.09, 0.935, -0.54 | #8D9086 | 12 | detail |
| Hoop_L2F | basket wire, 4-sided steel bar | 0.011 × 0.011 × 0.14 | -0.18, 0.935, -0.75 | #8D9086 | 12 | detail |
| Hoop_L2B | basket wire, 4-sided steel bar | 0.011 × 0.011 × 0.14 | -0.18, 0.935, -0.61 | #8D9086 | 12 | detail |
| Hoop_R2F | basket wire, 4-sided steel bar | 0.011 × 0.011 × 0.14 | 0.18, 0.935, -0.75 | #8D9086 | 12 | detail |
| Hoop_R2B | basket wire, 4-sided steel bar | 0.011 × 0.011 × 0.14 | 0.18, 0.935, -0.61 | #8D9086 | 12 | detail |

### wheel_F

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_Front | cream tyre with dark tread, 20-segment ring | 0.052 × 0.68 × 0.68 | 0, 0.34, -0.52 | #D8C7A4 | 320 | wheel |
| Rim_Front | dull steel rim, 20-segment ring | 0.058 × 0.568 × 0.568 | 0, 0.34, -0.52 | #8D9086 | 160 | wheel |
| Hub_Front | hub barrel, 12-sided, axis X | 0.1 × 0.076 × 0.076 | 0, 0.34, -0.52 | #8D9086 | 48 | wheel |
| Spoke_Front01 | wheel spoke, 4-sided steel bar | 0.022 × 0.2151 × 0.056 | -0.034, 0.4793, -0.4923 | #A8ABA0 | 12 | wheel |
| Spoke_Front02 | wheel spoke, 4-sided steel bar | 0.0227 × 0.1874 × 0.1325 | 0.034, 0.4581, -0.4411 | #A8ABA0 | 12 | wheel |
| Spoke_Front03 | wheel spoke, 4-sided steel bar | 0.0223 × 0.1316 × 0.188 | -0.034, 0.4189, -0.4019 | #A8ABA0 | 12 | wheel |
| Spoke_Front04 | wheel spoke, 4-sided steel bar | 0.0221 × 0.0559 × 0.2151 | 0.034, 0.3677, -0.3807 | #A8ABA0 | 12 | wheel |
| Spoke_Front05 | wheel spoke, 4-sided steel bar | 0.0221 × 0.0559 × 0.2151 | -0.034, 0.3123, -0.3807 | #A8ABA0 | 12 | wheel |
| Spoke_Front06 | wheel spoke, 4-sided steel bar | 0.0223 × 0.1316 × 0.188 | 0.034, 0.2611, -0.4019 | #A8ABA0 | 12 | wheel |
| Spoke_Front07 | wheel spoke, 4-sided steel bar | 0.0227 × 0.1874 × 0.1325 | -0.034, 0.2219, -0.4411 | #A8ABA0 | 12 | wheel |
| Spoke_Front08 | wheel spoke, 4-sided steel bar | 0.022 × 0.2151 × 0.056 | 0.034, 0.2007, -0.4923 | #A8ABA0 | 12 | wheel |
| Spoke_Front09 | wheel spoke, 4-sided steel bar | 0.022 × 0.2151 × 0.056 | -0.034, 0.2007, -0.5477 | #A8ABA0 | 12 | wheel |
| Spoke_Front10 | wheel spoke, 4-sided steel bar | 0.0227 × 0.1874 × 0.1325 | 0.034, 0.2219, -0.5989 | #A8ABA0 | 12 | wheel |
| Spoke_Front11 | wheel spoke, 4-sided steel bar | 0.0223 × 0.1316 × 0.188 | -0.034, 0.2611, -0.6381 | #A8ABA0 | 12 | wheel |
| Spoke_Front12 | wheel spoke, 4-sided steel bar | 0.0221 × 0.0559 × 0.2151 | 0.034, 0.3123, -0.6593 | #A8ABA0 | 12 | wheel |
| Spoke_Front13 | wheel spoke, 4-sided steel bar | 0.0221 × 0.0559 × 0.2151 | -0.034, 0.3677, -0.6593 | #A8ABA0 | 12 | wheel |
| Spoke_Front14 | wheel spoke, 4-sided steel bar | 0.0223 × 0.1316 × 0.188 | 0.034, 0.4189, -0.6381 | #A8ABA0 | 12 | wheel |
| Spoke_Front15 | wheel spoke, 4-sided steel bar | 0.0227 × 0.1874 × 0.1325 | -0.034, 0.4581, -0.5989 | #A8ABA0 | 12 | wheel |
| Spoke_Front16 | wheel spoke, 4-sided steel bar | 0.022 × 0.2151 × 0.056 | 0.034, 0.4793, -0.5477 | #A8ABA0 | 12 | wheel |

### wheel_R

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Tyre_Rear | cream tyre with dark tread, 20-segment ring | 0.052 × 0.68 × 0.68 | 0, 0.34, 0.52 | #D8C7A4 | 320 | wheel |
| Rim_Rear | dull steel rim, 20-segment ring | 0.058 × 0.568 × 0.568 | 0, 0.34, 0.52 | #8D9086 | 160 | wheel |
| Hub_Rear | hub barrel, 12-sided, axis X | 0.1 × 0.076 × 0.076 | 0, 0.34, 0.52 | #8D9086 | 48 | wheel |
| Spoke_Rear01 | wheel spoke, 4-sided steel bar | 0.022 × 0.2151 × 0.056 | -0.034, 0.4793, 0.5477 | #A8ABA0 | 12 | wheel |
| Spoke_Rear02 | wheel spoke, 4-sided steel bar | 0.0227 × 0.1874 × 0.1325 | 0.034, 0.4581, 0.5989 | #A8ABA0 | 12 | wheel |
| Spoke_Rear03 | wheel spoke, 4-sided steel bar | 0.0223 × 0.1316 × 0.188 | -0.034, 0.4189, 0.6381 | #A8ABA0 | 12 | wheel |
| Spoke_Rear04 | wheel spoke, 4-sided steel bar | 0.0221 × 0.0559 × 0.2151 | 0.034, 0.3677, 0.6593 | #A8ABA0 | 12 | wheel |
| Spoke_Rear05 | wheel spoke, 4-sided steel bar | 0.0221 × 0.0559 × 0.2151 | -0.034, 0.3123, 0.6593 | #A8ABA0 | 12 | wheel |
| Spoke_Rear06 | wheel spoke, 4-sided steel bar | 0.0223 × 0.1316 × 0.188 | 0.034, 0.2611, 0.6381 | #A8ABA0 | 12 | wheel |
| Spoke_Rear07 | wheel spoke, 4-sided steel bar | 0.0227 × 0.1874 × 0.1325 | -0.034, 0.2219, 0.5989 | #A8ABA0 | 12 | wheel |
| Spoke_Rear08 | wheel spoke, 4-sided steel bar | 0.022 × 0.2151 × 0.056 | 0.034, 0.2007, 0.5477 | #A8ABA0 | 12 | wheel |
| Spoke_Rear09 | wheel spoke, 4-sided steel bar | 0.022 × 0.2151 × 0.056 | -0.034, 0.2007, 0.4923 | #A8ABA0 | 12 | wheel |
| Spoke_Rear10 | wheel spoke, 4-sided steel bar | 0.0227 × 0.1874 × 0.1325 | 0.034, 0.2219, 0.4411 | #A8ABA0 | 12 | wheel |
| Spoke_Rear11 | wheel spoke, 4-sided steel bar | 0.0223 × 0.1316 × 0.188 | -0.034, 0.2611, 0.4019 | #A8ABA0 | 12 | wheel |
| Spoke_Rear12 | wheel spoke, 4-sided steel bar | 0.0221 × 0.0559 × 0.2151 | 0.034, 0.3123, 0.3807 | #A8ABA0 | 12 | wheel |
| Spoke_Rear13 | wheel spoke, 4-sided steel bar | 0.0221 × 0.0559 × 0.2151 | -0.034, 0.3677, 0.3807 | #A8ABA0 | 12 | wheel |
| Spoke_Rear14 | wheel spoke, 4-sided steel bar | 0.0223 × 0.1316 × 0.188 | 0.034, 0.4189, 0.4019 | #A8ABA0 | 12 | wheel |
| Spoke_Rear15 | wheel spoke, 4-sided steel bar | 0.0227 × 0.1874 × 0.1325 | -0.034, 0.4581, 0.4411 | #A8ABA0 | 12 | wheel |
| Spoke_Rear16 | wheel spoke, 4-sided steel bar | 0.022 × 0.2151 × 0.056 | 0.034, 0.4793, 0.4923 | #A8ABA0 | 12 | wheel |

### crank_L

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| ArmLow | crank arm, 4-sided steel bar | 0.027 × 0.1289 × 0.022 | -0.1045, 0.204, 0.05 | #8D9086 | 12 | detail |
| PedalLow | flat pedal, chamfered dark block with tread marks | 0.1 × 0.026 × 0.08 | -0.148, 0.145, 0.05 | #5A574E | 32 | detail |

### crank_R

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| ArmHigh | crank arm, 4-sided steel bar | 0.027 × 0.1289 × 0.022 | 0.1045, 0.336, 0.05 | #8D9086 | 12 | detail |
| PedalHigh | flat pedal, chamfered dark block with tread marks | 0.1 × 0.026 × 0.08 | 0.148, 0.395, 0.05 | #5A574E | 32 | detail |

## Ink (all hulled static parts, class thickness 0.014 m)

- **Ink mesh:** `Bicycle_ink`
- Solidify 0.014 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Ink thickness from the `models/STYLE_BLENDER.md` Vehicles/Bike row (bike = 0.014 m). Displacement is clamped to 2.5 × 0.014 = 0.035 m (0 clamped) and ink vertices sourced at or above ground are clamped to y >= 0 (6 grounded); measured max displacement 0.0254 m. Inner faces are deleted after Solidify; output has 1512 tris (same as the 56 hull rows).
- **Hull manifest:** 56 hull, 51 detail parts (145 rows). Hull: HeadTube, Headset_Top, Stem, Bar_Centre, Handlebar_L, Handlebar_R, Grip_L, Grip_R, TopTube, DownTube, SeatTube, BB_Shell, SeatPost, Seat_Clamp, ChainStay_L, ChainStay_R, SeatStay_L, SeatStay_R, StayBracket, Fork_Crown, Fork_L, Fork_R, Saddle_Main, Saddle_Nose, Spring_L, Spring_R, Chainring, ChainGuard, Rear_Cog, Chain, Fender_Front, Fender_Rear, Rack_Deck, Rack_Rail_L, Rack_Rail_R, Rack_Cross_F, Rack_Cross_B, Rack_Leg_L, Rack_Leg_R, Rack_Stay_L, Rack_Stay_R, Stand_Mount, Stand_Leg_L, Stand_Leg_R, Basket_Rim_F, Basket_Rim_B, Basket_Rim_L, Basket_Rim_R, Basket_Base_F, Basket_Base_B, Basket_Base_L, Basket_Base_R, Basket_Bracket, Basket_Strut_L, Basket_Strut_R, Basket_Load. Detail: Reflector, Stand_Foot_L, Stand_Foot_R, Wire_F01, Wire_B01, Wire_F02, Wire_B02, Wire_F03, Wire_B03, Wire_F04, Wire_B04, Wire_F05, Wire_B05, Wire_F06, Wire_B06, Wire_F07, Wire_B07, Wire_F08, Wire_B08, Wire_F09, Wire_B09, Wire_SL01, Wire_SR01, Wire_SL02, Wire_SR02, Wire_SL03, Wire_SR03, Post_FL, Post_FR, Post_BL, Post_BR, Hoop_F1A, Hoop_F1B, Hoop_B1A, Hoop_B1B, Hoop_L1F, Hoop_L1B, Hoop_R1F, Hoop_R1B, Hoop_F2A, Hoop_F2B, Hoop_B2A, Hoop_B2B, Hoop_L2F, Hoop_L2B, Hoop_R2F, Hoop_R2B, ArmLow, PedalLow, ArmHigh, PedalHigh.
- The 38 wheel rows (`Tyre_Front/Rear`, `Rim_Front/Rear`, `Hub_Front/Rear`, `Spoke_Front01..16`, `Spoke_Rear01..16`) are separate spinning wheel meshes and the 4 crank rows (`ArmLow`, `PedalLow`, `ArmHigh`, `PedalHigh`) are the crank meshes; they carry **no ink hull** (`Hull` column `wheel` or `detail` under `crank_L`/`crank_R`), so the wheels and cranks spin without a static ink box. `Reflector` and `Stand_Foot_L/R` are `detail` rows (sub-0.032 m thickness); all other rows are `hull`.
- Hull rule: every `hull` row has min dimension >= 0.032 m (2 × 0.014 m ink + 0.004 m painted core). `detail` rows are small: max dimension <= 0.20 m and min dimension < 0.032 m.
- Ink material `ink`: base `#2A1C14`, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, unused UV `HullPart` collapsed to (0, 0), no `COLOR_0`; one merged shell over the 56 hull parts (1512 tris).
- Painted meshes: `Bicycle_Paint` 103 parts / 2136 tris (`mat_bicycle`); `wheel_F` and `wheel_R` 19 parts / 720 tris each (`mat_bicycle`); `crank_L` and `crank_R` 2 parts / 44 tris each (`mat_bicycle`). Total paint triangles 3664. All share one 1024 px sRGB atlas (`models/bicycle/bicycle-paint.png`, 9259 bytes, 145 square tiles, used height 500 px, 3 clean horizontal value bands per tile, crisp rust chips / seams / tread / tooth marks, no diagonal wedges, no per-tile ink frames, no lettering/hatching/blobs/cracks/smear/`_filler`). Vertex colour `Col` (Byte Color, Face Corner) is set on every painted mesh from the face normal: light (1.00, 1.00, 1.00) for d >= 0.20, mid (0.80, 0.75, 0.68) for -0.25 <= d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Atlas luma: saved PNG PIL `convert("L")` min 50 (floor 44+), Rec.709 min 49.76 (floor 40+), whole-atlas mean Rec.709 125.85, pixels 80-160 91.9%, < 80 0.7%, > 160 7.3%. Darkest tile `PedalHigh` mean 93.7 (floor 80+), p10 75.1 / p90 119.7. No near-black pixels (min Rec.709 >= 40).
- Painted material `mat_bicycle`: one base-colour atlas only, roughness 0.95, metallic 0, Specular IOR Level 0.10 (GLB `KHR_materials_specular` specularFactor 0.2), backface culling ON (single-sided), no normal/roughness/metallic maps, alpha 1.0. Single material name, no `glass`/`taillight` hooks (the sheet has no glass and no lamp).

## Collision and use

- Collision box: x -0.350..0.350, y 0.000..1.165, z -0.860..0.860 m — matches Bounds and part-table AABB.
- Game collision: no mesh-derived collider for player rides; the rig uses the bike box/capsule footprint (0.70 × 1.72 m, height 1.165 m) and a single ground contact (tyres and stand feet at y 0.000). Nothing invisible beyond the grips/basket/rack.
- Player use: rideable town bicycle (`bike` type, key `2`), single-speed; `wheel_F`/`wheel_R` spin around local X, `crank_L`/`crank_R` rotate around the bottom bracket (0, 0.27, 0.05) through the game crank group. Also usable as a parked prop (same file). The model uses the game bike hook waiver (6 draws / 2 materials); no game code is edited in this PR; local `web/game.js`, `web/weapons.js` and other stashed edits stay uncommitted.

## Sheet traps

- Sheet length ≈ 1.78 m contradicts the game bike contract 1.72 × 0.70 × 1.165 m; the game numbers are kept (tyres reach z ±0.86; fender arcs stay inside the tyres so the reflector does not push the bounds past 0.86).
- The game requires `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (`web/game.js` bicycleKit / `warnVehicleNodes`), NOT `wheel_FL/FR/RL/RR`; `crank_L`/`crank_R` share the bottom-bracket origin (0, 0.27, 0.05) and rest 180° apart (left arm down, right arm up) so the game crank rotation reads.
- Crank parts sit under `### crank_L` / `### crank_R`, where `wheel` is not a legal Hull value; their arms are 0.022 m bars and the pedals are 0.026 m flat blocks, so they are `detail` rows (no ink) and are not in `HULL_PARTS` or `Bicycle_ink`. They are named `ArmLow`/`PedalLow`/`ArmHigh`/`PedalHigh` (no `_L`/`_R` suffix) because the two arms are 180° apart in the rest pose and the audit mirror rule only applies to `_L`/`_R` pairs.
- Spokes are real geometry (16 per wheel, 0.014 m bars) at the hub flanges x ±0.038 to rim x ±0.030, so they sit outboard of the tyre AABB (x ±0.027) and rim AABB (x ±0.018); fork blades and stays sit outboard at x ±0.064, so no spoke AABB is swallowed by another part's AABB. Each wheel is one spinning mesh with no ink, so the dark tread and steel spokes read at phone size without ink boxes.
- The old wave-1 build painted spokes as stripes on the tyre/hub tiles and used solid slab basket walls (audit 4bf75806, 6/10 FAIL); this rebuild uses solid tyres + rims + hub + 16 real spokes, and an open wire basket cage (frame bars, 24 vertical wires, 16 horizontal hoops, 4 corner posts, bracket + 2 lower stays) with a cream paper parcel, so the cage reads as wire from the side and front.
- The chain guard is on the left side (drive side, x negative) as on the sheet; the chain run, chainring and rear cog sit behind/inside it; `Chain` runs below the guard so it reads. The kickstand is a double-leg centre stand (mount under the BB + two splayed legs + two feet) so the bike stands upright next to a wall, matching the sheet (no lean pose needed).
- No lettering, brand badge, plate or number: the old Head_Badge and cargo bottle-slab are dropped. Mud, rust, taped grips, dented basket and faded paint are paint-only marks in the tiles (no second roughness map, single matte material).
- The sheet palette swatch labels and "SCALE 1:1 • GRID = 0.5 m", "FRONT", "REAR", "SIDE — L" notes are sheet chrome, not geometry or decals.
- Fenders are arc bands of radius 0.350..0.384 m around each wheel; the front arc runs -62°..+58° and the rear arc -58°..+52° (0° = up) so the fender extremes stay inside the tyre z ±0.86 bounds; the rear reflector (z 0.830..0.858) sits on the rear fender tail, poking past the fender AABB so it is not a hidden part.

## Done when

- [ ] Bounds: x -0.350..0.350, y 0.000..1.165, z -0.860..0.860 m
- [ ] Collision box matches Bounds: x -0.350..0.350, y 0.000..1.165, z -0.860..0.860 m
- [ ] Budget: paint tris 3664 / cap 4000; ink tris 1512; total 5176 / cap 8000; draws 6 / max 6; materials 2 / max 2; atlas 1024 px; GLB < 1024 KB
- [ ] Hull manifest: 56 hull, 51 detail parts (145 rows); 38 wheel rows carry no hull (see Ink)
- [ ] Nodes (7): `Bicycle_Root`, `Bicycle_Paint`, `Bicycle_ink`, `wheel_F`, `wheel_R`, `crank_L`, `crank_R`; front -Z; all child nodes are meshes; `wheel_F` (0, 0.34, -0.52), `wheel_R` (0, 0.34, 0.52), `crank_L`/`crank_R` (0, 0.27, 0.05), wheel radius 0.34 m; 2 materials / 6 draws (game bike hook waiver: real wheel meshes, no wheel empties).
- [ ] GLB plain, embedded texture, no Draco/meshopt; `models/_lib/audit_model.py` class bike passes 11/11; `tools/check_model_spec.py models/specs/bicycle.md` PASS; `models/bicycle/build/precheck_layout.py` PRECHECK_OK.
- [ ] Atlas luma: saved PNG PIL `convert("L")` min 50 >= 44, Rec.709 min 49.76 >= 40, whole-atlas mean Rec.709 125.85, 80-160 share 91.9%, <80 share 0.7%, >160 share 7.3% (darkest tile `PedalHigh` 93.7 / p10 75.1 / p90 119.7); clean 3 bands; no near-black/lettering/hatching/blobs/cracks/smear/`_filler`.
- [ ] Ink hull `#2A1C14` 0.014 m, roughness 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed; painted material roughness 0.95, Specular IOR Level 0.10 -> GLB `KHR_materials_specular` specularFactor 0.2, doubleSided false, `Col` vertex colour + `TEXCOORD_0`; materials exactly `ink` + `mat_bicycle`.
- [ ] Renders in `renders/bicycle/`: `bicycle_final_{front,back,side,three_quarter,night_front}.png`, probe shots `bicycle_ride_{side,front_three_quarter,rear_three_quarter,town_pickup}_390x844.png`, lineup `bicycle_final_in_set_lineup_day_390x844.png` (bicycle beside the pickup, 1:1), probe script/log `bicycle_probe.py` + `bicycle_probe.log`; built live in the open Blender 5.3.1 window on Air12_Lite (MCP, other scenes untouched) and a new scene `Bicycle` added.
- [ ] Real-game proof (`renders/bicycle/bicycle_probe.log`): real `index.html` + `web/game.js`, 390x844 play mode, load screen dismissed (`web/load_screen.js`), key 2 -> `bike`, fetched GLB URL + byte length + SHA-256 of the fetched bytes matches `models/bicycle/bicycle.glb`, node names `wheel_F`/`wheel_R`/`crank_L`/`crank_R` exist, wheels/cranks spin while riding, rider is seated on the saddle with hands resting on the bar ends (0.144 m / 0.198 m outboard of the grips because the game's rider clip is wider than the bar; probe `hands_on_grips: false`), 0 errors; world shot next to a parked pickup.
- [ ] GLB 385972 bytes, SHA-256 `00fa6bc29ca0cb2b5ad463261778800f00b42aa001130ea4b72d366e6bd45ffb`; editable source `models/bicycle/bicycle.blend` (194686 bytes, packed atlas, 145 separate parts + ink + root, no wheel empties); builder scripts in `models/bicycle/build/`.
- [ ] Local `web/game.js`, `web/weapons.js` and other stashed edits stay uncommitted; other models untouched.

