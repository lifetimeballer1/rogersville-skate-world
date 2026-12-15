# Model review — round 1

Live site checked in a browser: https://lifetimeballer1.github.io/rogersville-skate-world/ (branch `feat/rogersville-skate-world`, build `07b63ee`).
**Review snapshot:** the remote branch advanced during this review from `07b63ee` to `52fdea1` (`c0f91b2` rebuilds 10 models; `ccf3791` fits building heights and adds 10 more GLBs; manifest is now 66 models). The findings below are for the 56-model build `07b63ee` that was live in the browser during this review. Re-check the changed models on current HEAD before fixing.
**Checked: 56 / 56 new GLBs.** 50 were seen placed or drawn in Free skate / Survival; 6 are not placed or drawn by the game and were loaded standalone from their GLBs.
Evidence screenshots are in `concept_art/_reports/round1/`. The game code and models were not edited.

## Defects (worst first)

### Riders — all 5 are static, unrigged meshes (no ride animation)
All five rider GLBs have **0 skinned meshes and 0 animation clips** (the game logs `no animation clips; rider stays in its rest pose`). They stand frozen in A-pose, so the bike and car offsets do not work.

- **`rider-a-slate`** — static mesh, 0 skinned meshes / 0 clips; frozen A-pose; hands off the bike bars, torso and head poke through the sedan roof. Evidence: `rider_A_skate_close.jpg`, `rider_A_bike_close.jpg`, `rider_A_car_close.jpg`.
- **`rider-b-flannel`** — static mesh, 0 skinned meshes / 0 clips; frozen A-pose on skate and bike; upper body sticks out of sedan roof. Evidence: `review_riders_skate.jpg`, `review_riders_bike.jpg`, `review_riders_car.jpg`.
- **`rider-c-hoodie`** — static mesh, 0 skinned meshes / 0 clips; frozen A-pose on skate and bike; upper body sticks out of sedan roof. Evidence: `review_riders_skate.jpg`, `review_riders_bike.jpg`, `review_riders_car.jpg`.
- **`rider-d-workwear`** — static mesh, 0 skinned meshes / 0 clips; frozen A-pose on skate and bike; upper body sticks out of sedan roof. Evidence: `review_riders_skate.jpg`, `review_riders_bike.jpg`, `review_riders_car.jpg`.
- **`rider-e-summer`** — static mesh, 0 skinned meshes / 0 clips; frozen A-pose; on the sedan almost the whole rider is buried inside the roof/roof rack, only a small sliver shows. Evidence: `review_riders_car.jpg`, `rider_E_car_close.jpg`.

### Loot containers — wrong height in Survival (buried or floating)
- **`loot-crate`** — spawn node 0 sits fully under the road: crate top is -19.25 m vs road surface -19.18 m (0.06 m below); the road looks empty. Evidence: `loot_crate0_ingame.jpg`, `loot_crate_wide.jpg`. (The mesh itself matches its sheet: `loot_crate_clean.jpg`.)
- **`loot-toolbox`** — spawn node 2 is completely buried under the road: top -20.45 m vs road -19.49 m (0.96 m below); invisible in play. Evidence: `loot_toolbox_ingame.jpg`.
- **`loot-fuelcan`** — spawn node 4 is buried 0.49 m in the road; only 0.07 m of its top shows as a tiny red speck. Evidence: `loot_fuelcan_ingame.jpg`.
- **`loot-fridge`** — floats 0.36–0.42 m above the grass at both spawns (base at -23.01 m vs ground -23.37 m; -14.73 m vs -15.16 m). Evidence: `loot_fridge_ingame.jpg`.
- **`loot-duffel`** — sinks 0.07–0.14 m into the grass at both spawns (minor). Evidence: `loot_duffel_ingame.jpg`.

### Buildings — old geometry still present, wrong place, or bad collision
- **`country-church`** — old steepled church still stands directly behind the new white church (duplicate); only 78 triangles removed and 2 meshes hidden from an old 57.5 × 35.9 m footprint. Evidence: `bld_country-church.jpg`, `map_church_library.jpg`.
- **`fire-station`** — old large blue-roof building remains behind and around the new red station (only 214 triangles removed, 0 hidden from old 39.7 × 37.6 m footprint); model depth also +29% (17.25 × 15.53 m vs 16 × 12 m). Evidence: `bld_fire-station.jpg`.
- **`shoals-tire-and-wheel`** — old long blue-roof building remains behind the new shop (176 triangles removed, 0 hidden; old footprint 20.3 × 34.7 m); model is also oversized (18.6 × 16.65 × 6.55 m vs 15 × 11 × 5.5 m; depth +51%, width +24%). Evidence: `bld_shoals-tire-and-wheel.jpg`.
- **`sombrero-express`** — sits alone in an empty grass field with no road, lot, or driveway; oversized 16.8 × 13.5 m vs 11 × 9 m footprint (+53% / +50%), and collision covers only 24% with interior points unblocked (player can walk inside). Evidence: `bld_sombrero-express.jpg`.
- **`sunshine-car-wash`** — placed on grass across active railway tracks; the tracks cross the front apron and bays and there is no road/driveway access; model is 17.6 × 12.05 m vs 16 × 9 m (depth +34%). Evidence: `bld_sunshine-car-wash.jpg`.
- **`mobile-home`** — footprint collision covers only 28% and interior points are unblocked (walk-through); model is 16.37 × 5.01 × 4.05 m vs 16 × 4 × 3.6 m (depth +25%). Evidence: `bld_mobile-home.jpg`.
- **`self-storage`** — footprint collision covers 40% with interior points unblocked; model is also too small at 42.6 × 22.0 m vs 56 × 30 m (−24% / −27%). Evidence: `bld_self-storage.jpg`.
- **`metal-barn`** — old collider is only 11.4 m wide against an 18.4 m model (sampled collision coverage 36%, outer walls uncovered); model is 9.91 m tall vs 6.5 m ridge (+52%). Evidence: `bld_metal-barn.jpg`.

### Building scale outliers (measured against `building_overrides.json`)
- **`apartment-block`** — 19.3 × 16.4 m vs 18 × 12 m footprint (depth +37%). Evidence: `bld_apartment-block.jpg`.
- **`park-pavilion`** — 9.9 × 7.0 × 5.87 m vs 8 × 5 × 4.0 m (width +24%, depth +40%, height +47%). Evidence: `bld_park-pavilion.jpg`.
- **`public-library`** — 16.0 × 15.75 × 9.03 m vs 16 × 12 × 6.0 m (depth +31%, height +50%); sits over the car park. Evidence: `bld_public-library.jpg`.
- **`pinewood-outlet`** — 29.7 × 26.3 m vs 28 × 20 m (depth +31%). Evidence: `bld_pinewood-outlet.jpg`.
- **`redrock-fuel`** — 21.7 × 21.65 m vs 24 × 16 m (depth +35%, including apron). Evidence: `bld_redrock-fuel.jpg`, `bld_redrock-fuel_rear.jpg`.
- **`garage-shed`** — 4.53 m tall vs 3.6 m (+26%). Evidence: `bld_garage-shed.jpg`.
- **`commercial-storefront`** — 17.45 × 14.14 m vs 16 × 12 m (depth +18%). Evidence: `bld_commercial-storefront.jpg`.
- **`lakeside-cabin`** — 5.16 m tall vs 4.5 m (+15%). Evidence: `bld_lakeside-cabin.jpg`.
- **`orchard-coop-stand`** — 9.16 m wide vs 8 m (+15%). Evidence: `bld_orchard-coop-stand.jpg`.
- **`char-and-grill`** — 10.18 m deep vs 9 m (+13%). Evidence: `bld_char-and-grill.jpg`.

### Base piece footprint
- **`base-garden-plot`** — 2.53 × 2.61 m on a 2 × 2 m footprint (27–30% over) and 1.03 m tall vs 0.35 m stated; trellis corners sit outside the collision footprint. Evidence: `base3_garden_plot.jpg`, `base_overview.jpg`.

## Checked, no defect found
- **All 12 vehicles** — `skateboard`, `longboard`, `bicycle`, `ebike`, `atv`, `sedan`, `police-cruiser`, `taxi`, `pickup`, `farm-pickup`, `suv`, `trail-suv`: grounded, face forward, parts/colours match the sheets. Traffic sedan/pickup/SUV on the road are grounded and aligned. Evidence: `review_veh_close_1.jpg`, `review_veh_close_2.jpg`, `review_veh_close_3.jpg`, `traffic_0_side.jpg`, `traffic_1_side.jpg`, `traffic_2_side.jpg`. (The riders on them fail as listed above.)
- **`hollow-swarm`** — 1.95 m tall, grounded, faces the player, colours/silhouette match the sheet. Evidence: `hollow_0.jpg`, `hollow_1.jpg`.
- **7 base pieces** — `base-campfire`, `base-bedroll`, `base-stash`, `base-fence`, `base-gate`, `base-workbench`, `base-water-collector` match their sheets and fit their footprints. Evidence: `review_base3_1.jpg`, `review_base3_2.jpg`.
- **Loot meshes** — all five (crate, fridge, toolbox, duffel, fuelcan) match their sheets when visible; the defects above are placement heights.
- **Buildings with no visual defect seen** — `char-and-grill`, `commercial-storefront` (apart from the depth note), `lakeside-cabin`, `orchard-coop-stand`, `ranch-house`. All 19 active building models sit on the ground (base at y=0).

## Not drawn in the live game (inspected standalone from GLBs)
These 6 are in `models/manifest.json` but the game does not place or draw them. Their standalone meshes match their sheets (`review_reserved_clear.jpg`).

- **`item-fuel`** — not placed or drawn in game; no world slot.
- **`item-meds`** — not placed or drawn in game; no world slot.
- **`item-scrap`** — not placed or drawn in game; no world slot.
- **`item-water`** — not placed or drawn in game; no world slot.
- **`item-wood`** — not placed or drawn in game; no world slot.
- **`raider-night`** — reserved; not used by the live game.
