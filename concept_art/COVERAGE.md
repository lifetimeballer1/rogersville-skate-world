# Coverage: game source to concept sheet

Generated from `models.json` by `tools/build_coverage.py`. Every model in
the survival-mode roster has one sheet. Sheets complete: **66 of 81**.

## Characters and threats (7/7 sheets)

| Model | Sheet | Game source | State |
|---|---|---|---|
| `rider-a-slate` — Rider A — Slate | `concept_art/characters/rider-a-slate.jpg` | web/game.js RIDER_VARIANTS A; tools/build_player_variants.py; web/player_look.js | complete |
| `rider-b-flannel` — Rider B — Flannel | `concept_art/characters/rider-b-flannel.jpg` | web/game.js RIDER_VARIANTS B; tools/build_player_variants.py | complete |
| `rider-c-hoodie` — Rider C — Hoodie | `concept_art/characters/rider-c-hoodie.jpg` | web/game.js RIDER_VARIANTS C; tools/build_player_variants.py | complete |
| `rider-d-workwear` — Rider D — Workwear | `concept_art/characters/rider-d-workwear.jpg` | web/game.js RIDER_VARIANTS D; tools/build_player_variants.py | complete |
| `rider-e-summer` — Rider E — Summer | `concept_art/characters/rider-e-summer.jpg` | web/game.js RIDER_VARIANTS E; tools/build_player_variants.py | complete |
| `hollow-swarm` — Hollow (night swarm enemy) | `concept_art/characters/hollow-swarm.jpg` | web/game.js createSwarm/makeHollow; docs/SURVIVAL_DESIGN.md | complete |
| `raider-night` — Raider (night-raid scavenger) | `concept_art/characters/raider-night.jpg` | docs/SURVIVAL_DESIGN.md night raids; docs/SURVIVAL_PHASE_E_SPEC.md | complete |

## Vehicles (12/12 sheets)

| Model | Sheet | Game source | State |
|---|---|---|---|
| `skateboard` — Courier skateboard | `concept_art/vehicles/skateboard.jpg` | web/game.js VEH.skate; tools/build_player_variants.py | complete |
| `longboard` — Longboard | `concept_art/vehicles/longboard.jpg` | web/game.js VEH.longboard; tools/build_vehicles.py | complete |
| `bicycle` — Bicycle | `concept_art/vehicles/bicycle.jpg` | web/game.js VEH.bike; tools/build_vehicles.py | complete |
| `ebike` — E-Bike | `concept_art/vehicles/ebike.jpg` | web/game.js VEH.ebike; tools/build_vehicles.py | complete |
| `atv` — ATV | `concept_art/vehicles/atv.jpg` | web/game.js VEH.atv; tools/build_vehicles.py | complete |
| `sedan` — Sedan | `concept_art/vehicles/sedan.jpg` | web/game.js VEH.car; tools/build_vehicles.py | complete |
| `police-cruiser` — Police cruiser | `concept_art/vehicles/police-cruiser.jpg` | web/game.js VEH.police; tools/build_vehicles.py | complete |
| `taxi` — Taxi | `concept_art/vehicles/taxi.jpg` | web/game.js VEH.taxi; tools/build_vehicles.py | complete |
| `pickup` — Pickup | `concept_art/vehicles/pickup.jpg` | web/game.js VEH.pickup; tools/build_vehicles.py | complete |
| `farm-pickup` — Farm pickup | `concept_art/vehicles/farm-pickup.jpg` | web/game.js VEH.farm; tools/build_vehicles.py | complete |
| `suv` — SUV | `concept_art/vehicles/suv.jpg` | web/game.js VEH.suv; tools/build_vehicles.py | complete |
| `trail-suv` — Trail SUV | `concept_art/vehicles/trail-suv.jpg` | web/game.js VEH.trail; tools/build_vehicles.py | complete |

## Base pieces, loot containers, resource items and entrance props (24/24 sheets)

| Model | Sheet | Game source | State |
|---|---|---|---|
| `base-campfire` — Campfire (base piece) | `concept_art/items/base-campfire.jpg` | data/game/base_pieces.json campfire; web/base.js BUILDERS.campfire | complete |
| `base-bedroll` — Bedroll (base piece) | `concept_art/items/base-bedroll.jpg` | data/game/base_pieces.json bedroll; web/base.js BUILDERS.bedroll | complete |
| `base-stash` — Stash (base piece) | `concept_art/items/base-stash.jpg` | data/game/base_pieces.json stash; web/base.js BUILDERS.stash | complete |
| `base-fence` — Fence (base piece) | `concept_art/items/base-fence.jpg` | data/game/base_pieces.json fence; web/base.js BUILDERS.fence | complete |
| `base-gate` — Gate (base piece) | `concept_art/items/base-gate.jpg` | data/game/base_pieces.json gate; web/base.js BUILDERS.gate; web/game.js rebuildGateVisuals | complete |
| `base-workbench` — Workbench (base piece) | `concept_art/items/base-workbench.jpg` | data/game/base_pieces.json workbench; web/base.js BUILDERS.workbench | complete |
| `base-water-collector` — Water Collector (base piece) | `concept_art/items/base-water-collector.jpg` | data/game/base_pieces.json water_collector; web/base.js BUILDERS.water_collector | complete |
| `base-garden-plot` — Garden Plot (base piece) | `concept_art/items/base-garden-plot.jpg` | data/game/base_pieces.json garden_plot; web/base.js BUILDERS.garden_plot | complete |
| `loot-crate` — Loot crate (cardboard/wood supplies) | `concept_art/items/loot-crate.jpg` | web/scavenge.js LOOT_KINDS crate | complete |
| `loot-fridge` — Loot fridge | `concept_art/items/loot-fridge.jpg` | web/scavenge.js LOOT_KINDS fridge | complete |
| `loot-toolbox` — Loot toolbox | `concept_art/items/loot-toolbox.jpg` | web/scavenge.js LOOT_KINDS toolbox | complete |
| `loot-duffel` — Loot duffel | `concept_art/items/loot-duffel.jpg` | web/scavenge.js LOOT_KINDS duffel | complete |
| `loot-fuelcan` — Loot fuel can | `concept_art/items/loot-fuelcan.jpg` | web/scavenge.js LOOT_KINDS fuelcan | complete |
| `item-scrap` — Scrap (resource item) | `concept_art/items/item-scrap.jpg` | web/scavenge.js INVENTORY_KEYS scrap; web/survival_hud.js haul | complete |
| `item-wood` — Wood (resource item) | `concept_art/items/item-wood.jpg` | web/scavenge.js INVENTORY_KEYS wood; web/survival_hud.js haul | complete |
| `item-food` — Food (resource item) | `concept_art/items/item-food.jpg` | web/scavenge.js INVENTORY_KEYS food; web/survival_hud.js haul | complete |
| `item-water` — Water (resource item) | `concept_art/items/item-water.jpg` | web/scavenge.js INVENTORY_KEYS water; web/survival_hud.js haul | complete |
| `item-meds` — Meds (resource item) | `concept_art/items/item-meds.jpg` | web/scavenge.js INVENTORY_KEYS meds; web/survival_hud.js haul | complete |
| `item-fuel` — Fuel (resource item) | `concept_art/items/item-fuel.jpg` | web/scavenge.js INVENTORY_KEYS fuel; web/survival_hud.js haul | complete |
| `item-parts` — Parts (resource item) | `concept_art/items/item-parts.jpg` | web/scavenge.js INVENTORY_KEYS parts; web/survival_hud.js haul | complete |
| `prop-town-sign` — Rogersville town sign (entrance prop) | `concept_art/items/prop-town-sign.jpg` | web/entrance.js town sign; docs/SURVIVAL_DESIGN.md start slice | complete |
| `prop-quarantine-barricade` — Quarantine barricade (entrance prop) | `concept_art/items/prop-quarantine-barricade.jpg` | web/entrance.js quarantine barricade | complete |
| `prop-burned-car` — Burned car wreck (entrance prop) | `concept_art/items/prop-burned-car.jpg` | web/entrance.js burned car | complete |
| `prop-bridge-out-board` — Bridge-out road board (entrance prop) | `concept_art/items/prop-bridge-out-board.jpg` | web/entrance.js bridge out sign | complete |

## Buildings and structures (23/38 sheets)

| Model | Sheet | Game source | State |
|---|---|---|---|
| `ranch-house` — Ranch house (building archetype) | `concept_art/buildings/ranch-house.jpg` | src/rogersville_world/skate_kit.py ranch_house; data/world/buildings.json | complete |
| `farmhouse` — Farmhouse (building archetype) | `concept_art/buildings/farmhouse.jpg` | src/rogersville_world/skate_kit.py farmhouse; data/world/buildings.json | planned |
| `lakeside-cabin` — Lakeside cabin (building archetype) | `concept_art/buildings/lakeside-cabin.jpg` | src/rogersville_world/skate_kit.py lakeside_cabin; data/world/buildings.json | complete |
| `metal-barn` — Metal barn (building archetype) | `concept_art/buildings/metal-barn.jpg` | src/rogersville_world/skate_kit.py metal_barn; data/world/buildings.json | complete |
| `commercial-storefront` — Commercial storefront (building archetype) | `concept_art/buildings/commercial-storefront.jpg` | src/rogersville_world/skate_kit.py commercial_box; data/world/buildings.json | complete |
| `country-church` — Country church (First Community Church / First Light) | `concept_art/buildings/country-church.jpg` | src/rogersville_world/skate_kit.py church_hall; data/world/businesses.json First Community Church; web/entrance.js | complete |
| `mobile-home` — Mobile home (building archetype) | `concept_art/buildings/mobile-home.jpg` | data/world/buildings.json kind static_caravan; src/rogersville_world/skate_kit.py | complete |
| `garage-shed` — Garage / tool shed (building archetype) | `concept_art/buildings/garage-shed.jpg` | data/world/buildings.json kinds garages, garage, shed; src/rogersville_world/skate_kit.py | complete |
| `apartment-block` — Small-town apartments (building archetype) | `concept_art/buildings/apartment-block.jpg` | data/world/buildings.json kind apartments; src/rogersville_world/blender_scene.py | complete |
| `fire-station` — Fire station (building archetype) | `concept_art/buildings/fire-station.jpg` | data/world/buildings.json kind fire_station; src/rogersville_world/blender_scene.py | complete |
| `town-hall` — Rogersville Town Hall (The Ledger) | `concept_art/buildings/town-hall.jpg` | data/world/businesses.json townhall; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 1 | planned |
| `public-library` — Rogersville Public Library (The Archive) | `concept_art/buildings/public-library.jpg` | data/world/businesses.json library; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 3 | complete |
| `high-school` — Lauderdale County High School (The Gym) | `concept_art/buildings/high-school.jpg` | data/world/businesses.json school; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 4 | complete |
| `cypress-savings-bank` — Cypress Savings Bank (The Vault) | `concept_art/buildings/cypress-savings-bank.jpg` | data/world/businesses.json bank; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 2 | complete |
| `sports-complex-fieldhouse` — Rogersville Sports Complex fieldhouse (The Diamond) | `concept_art/buildings/sports-complex-fieldhouse.jpg` | data/world/businesses.json park; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 5 | planned |
| `self-storage` — Self-storage facility (The Lockers) | `concept_art/buildings/self-storage.jpg` | data/world/businesses.json storage (Lakeview Self Storage, Cypress Mini Storage); docs/SURVIVAL_DESIGN.md POI 9 | complete |
| `redrock-fuel` — Redrock Fuel (The fuel depot) | `concept_art/buildings/redrock-fuel.jpg` | data/world/businesses.json fuel; docs/SURVIVAL_DESIGN.md POI 8; docs/LANDMARK_CHECKLIST.md | complete |
| `hometown-fuel` — Hometown Fuel | `concept_art/buildings/hometown-fuel.jpg` | data/world/businesses.json fuel; docs/LANDMARK_CHECKLIST.md | planned |
| `bluebird-fuel-and-mart` — Bluebird Fuel / Bluebird Mart | `concept_art/buildings/bluebird-fuel-and-mart.jpg` | data/world/businesses.json fuel + convenience; docs/LANDMARK_CHECKLIST.md | planned |
| `pinewood-outlet` — Pinewood Outlet | `concept_art/buildings/pinewood-outlet.jpg` | data/world/businesses.json variety_store; docs/LANDMARK_CHECKLIST.md | complete |
| `route-72-grill` — Route 72 Grill | `concept_art/buildings/route-72-grill.jpg` | data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md | planned |
| `sombrero-express` — Sombrero Express | `concept_art/buildings/sombrero-express.jpg` | data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md | complete |
| `char-and-grill` — Char & Grill | `concept_art/buildings/char-and-grill.jpg` | data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md | complete |
| `shoals-tire-and-wheel` — Shoals Tire & Wheel | `concept_art/buildings/shoals-tire-and-wheel.jpg` | data/world/businesses.json tyres; docs/LANDMARK_CHECKLIST.md | complete |
| `hearthstone-pizza` — Hearthstone Pizza | `concept_art/buildings/hearthstone-pizza.jpg` | data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md | planned |
| `deli-mile` — Deli Mile | `concept_art/buildings/deli-mile.jpg` | data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md | complete |
| `casa-rosita` — Casa Rosita | `concept_art/buildings/casa-rosita.jpg` | data/world/businesses.json restaurant; docs/LANDMARK_CHECKLIST.md | planned |
| `corner-pocket-billiards` — Corner Pocket Billiards | `concept_art/buildings/corner-pocket-billiards.jpg` | data/world/businesses.json billiards; docs/LANDMARK_CHECKLIST.md | planned |
| `shoals-family-dental` — Shoals Family Dental | `concept_art/buildings/shoals-family-dental.jpg` | data/world/businesses.json dentist; docs/LANDMARK_CHECKLIST.md | planned |
| `creekbank-winery` — Creekbank Winery | `concept_art/buildings/creekbank-winery.jpg` | data/world/businesses.json winery; docs/LANDMARK_CHECKLIST.md | planned |
| `sunshine-car-wash` — Sunshine Car Wash | `concept_art/buildings/sunshine-car-wash.jpg` | data/world/businesses.json car_wash; docs/LANDMARK_CHECKLIST.md | complete |
| `auto-parts-store` — Ridgeline Auto Parts / Cypress Auto Supply | `concept_art/buildings/auto-parts-store.jpg` | data/world/businesses.json car_parts; docs/LANDMARK_CHECKLIST.md | planned |
| `broken-span-bridge` — The Broken Span (collapsed US-72 bridge) | `concept_art/buildings/broken-span-bridge.jpg` | docs/SURVIVAL_DESIGN.md POI 10; web/entrance.js bridge out sign | planned |
| `north-gate-checkpoint` — North Gate checkpoint (County 92 bridge) | `concept_art/buildings/north-gate-checkpoint.jpg` | docs/SURVIVAL_DESIGN.md POI 11 and quest 6 | planned |
| `cemetery-gate` — City Cemetery gate (The Stones) | `concept_art/buildings/cemetery-gate.jpg` | data/world/businesses.json cemetery; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 15 | planned |
| `park-pavilion` — Park pavilion (Heritage / Graceland Park) | `concept_art/buildings/park-pavilion.jpg` | data/world/businesses.json park (Heritage Park, Graceland Park); docs/LANDMARK_CHECKLIST.md | complete |
| `orchard-coop-stand` — The Orchard farm co-op stand | `concept_art/buildings/orchard-coop-stand.jpg` | docs/SURVIVAL_DESIGN.md POI 13 (The Orchard); docs/LANDMARK_CHECKLIST.md rural farm | complete |
| `fishing-pier` — The Shallows fishing pier | `concept_art/buildings/fishing-pier.jpg` | docs/SURVIVAL_DESIGN.md POI 14 (The Shallows); data/world/water.json | complete |

## Source file reverse index

First path token of each `source` entry, and the models that cite it.

| Source | Models |
|---|---|
| `Cypress` | 1: `self-storage` |
| `Graceland` | 1: `park-pavilion` |
| `data/game/base_pieces.json` | 8: `base-campfire`, `base-bedroll`, `base-stash`, `base-fence`, `base-gate`, `base-workbench`, `base-water-collector`, `base-garden-plot` |
| `data/world/buildings.json` | 9: `ranch-house`, `farmhouse`, `lakeside-cabin`, `metal-barn`, `commercial-storefront`, `mobile-home`, `garage-shed`, `apartment-block`, `fire-station` |
| `data/world/businesses.json` | 25: `country-church`, `town-hall`, `public-library`, `high-school`, `cypress-savings-bank`, `sports-complex-fieldhouse`, `self-storage`, `redrock-fuel`, `hometown-fuel`, `bluebird-fuel-and-mart`, `pinewood-outlet`, `route-72-grill`, `sombrero-express`, `char-and-grill`, `shoals-tire-and-wheel`, `hearthstone-pizza`, `deli-mile`, `casa-rosita`, `corner-pocket-billiards`, `shoals-family-dental`, `creekbank-winery`, `sunshine-car-wash`, `auto-parts-store`, `cemetery-gate`, `park-pavilion` |
| `data/world/water.json` | 1: `fishing-pier` |
| `docs/LANDMARK_CHECKLIST.md` | 24: `town-hall`, `public-library`, `high-school`, `cypress-savings-bank`, `sports-complex-fieldhouse`, `redrock-fuel`, `hometown-fuel`, `bluebird-fuel-and-mart`, `pinewood-outlet`, `route-72-grill`, `sombrero-express`, `char-and-grill`, `shoals-tire-and-wheel`, `hearthstone-pizza`, `deli-mile`, `casa-rosita`, `corner-pocket-billiards`, `shoals-family-dental`, `creekbank-winery`, `sunshine-car-wash`, `auto-parts-store`, `cemetery-gate`, `park-pavilion`, `orchard-coop-stand` |
| `docs/SURVIVAL_DESIGN.md` | 15: `hollow-swarm`, `raider-night`, `prop-town-sign`, `town-hall`, `public-library`, `high-school`, `cypress-savings-bank`, `sports-complex-fieldhouse`, `self-storage`, `redrock-fuel`, `broken-span-bridge`, `north-gate-checkpoint`, `cemetery-gate`, `orchard-coop-stand`, `fishing-pier` |
| `docs/SURVIVAL_PHASE_E_SPEC.md` | 1: `raider-night` |
| `garage` | 1: `garage-shed` |
| `shed` | 1: `garage-shed` |
| `src/rogersville_world/blender_scene.py` | 2: `apartment-block`, `fire-station` |
| `src/rogersville_world/skate_kit.py` | 8: `ranch-house`, `farmhouse`, `lakeside-cabin`, `metal-barn`, `commercial-storefront`, `country-church`, `mobile-home`, `garage-shed` |
| `tools/build_player_variants.py` | 6: `rider-a-slate`, `rider-b-flannel`, `rider-c-hoodie`, `rider-d-workwear`, `rider-e-summer`, `skateboard` |
| `tools/build_vehicles.py` | 11: `longboard`, `bicycle`, `ebike`, `atv`, `sedan`, `police-cruiser`, `taxi`, `pickup`, `farm-pickup`, `suv`, `trail-suv` |
| `web/base.js` | 8: `base-campfire`, `base-bedroll`, `base-stash`, `base-fence`, `base-gate`, `base-workbench`, `base-water-collector`, `base-garden-plot` |
| `web/entrance.js` | 6: `prop-town-sign`, `prop-quarantine-barricade`, `prop-burned-car`, `prop-bridge-out-board`, `country-church`, `broken-span-bridge` |
| `web/game.js` | 19: `rider-a-slate`, `rider-b-flannel`, `rider-c-hoodie`, `rider-d-workwear`, `rider-e-summer`, `hollow-swarm`, `skateboard`, `longboard`, `bicycle`, `ebike`, `atv`, `sedan`, `police-cruiser`, `taxi`, `pickup`, `farm-pickup`, `suv`, `trail-suv`, `base-gate` |
| `web/player_look.js` | 1: `rider-a-slate` |
| `web/scavenge.js` | 12: `loot-crate`, `loot-fridge`, `loot-toolbox`, `loot-duffel`, `loot-fuelcan`, `item-scrap`, `item-wood`, `item-food`, `item-water`, `item-meds`, `item-fuel`, `item-parts` |
| `web/survival_hud.js` | 7: `item-scrap`, `item-wood`, `item-food`, `item-water`, `item-meds`, `item-fuel`, `item-parts` |
