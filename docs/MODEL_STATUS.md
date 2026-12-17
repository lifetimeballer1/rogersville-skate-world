# Model status

Updated 2026-12-15. Clean boot has no new models listed in `models/manifest.json`: all 58 active slots use the old asset. The 23 reserved slots are not active in the game yet.

To add a model, push the exact path in the table, run `python3 scripts/update_models_manifest.py`, and let the Pages workflow build. A missing or broken file keeps the old asset. The model contract is in [models/README.md](../models/README.md).

Counts: 58 active slots (all old, 0 new), 23 reserved slots.


## Characters

Animation and rig rules are in models/README.md.

| Slot | Model id | Current source | Exact path to push | Notes |
|---|---|---|---|---|
| Rider A - Slate | `rider-a-slate` | new | `models/rider-a-slate/rider-a-slate.glb` | skinned; 17 clips at 30 fps; PR #58 branch model/player-rider-a-slate |
| Rider B - Flannel | `rider-b-flannel` | old | `models/rider-b-flannel/rider-b-flannel.glb` | skinned; 12 rider clips required |
| Rider C - Hoodie | `rider-c-hoodie` | old | `models/rider-c-hoodie/rider-c-hoodie.glb` | skinned; 12 rider clips required |
| Rider D - Workwear | `rider-d-workwear` | old | `models/rider-d-workwear/rider-d-workwear.glb` | skinned; 12 rider clips required |
| Rider E - Summer | `rider-e-summer` | old | `models/rider-e-summer/rider-e-summer.glb` | skinned; 12 rider clips required |
| Hollow swarm | `hollow-swarm` | old | `models/hollow-swarm/hollow-swarm.glb` | static mesh |

## Vehicles

Parked and traffic cars reuse `sedan`, `pickup` and `suv`; there are no extra files for those uses.

| Slot | Model id | Current source | Exact path to push | Notes |
|---|---|---|---|---|
| Skate (player) | `skateboard` | old | `models/skateboard/skateboard.glb` | wheel/crank nodes must match old kit |
| Longboard (player) | `longboard` | old | `models/longboard/longboard.glb` | wheel/crank nodes must match old kit |
| Bike (player) | `bicycle` | old | `models/bicycle/bicycle.glb` | wheel/crank nodes must match old kit |
| E-Bike (player) | `ebike` | old | `models/ebike/ebike.glb` | wheel/crank nodes must match old kit |
| ATV (player) | `atv` | old | `models/atv/atv.glb` | wheel/crank nodes must match old kit |
| Car / Sedan (player, parked, traffic) | `sedan` | old | `models/sedan/sedan.glb` | wheel/crank nodes must match old kit |
| Police (player) | `police-cruiser` | old | `models/police-cruiser/police-cruiser.glb` | wheel/crank nodes must match old kit |
| Taxi (player) | `taxi` | old | `models/taxi/taxi.glb` | wheel/crank nodes must match old kit |
| Pickup (player, parked, traffic) | `pickup` | old | `models/pickup/pickup.glb` | wheel/crank nodes must match old kit |
| Farm pickup (player) | `farm-pickup` | old | `models/farm-pickup/farm-pickup.glb` | wheel/crank nodes must match old kit |
| SUV (player, parked, traffic) | `suv` | old | `models/suv/suv.glb` | wheel/crank nodes must match old kit |
| Trail SUV (player) | `trail-suv` | old | `models/trail-suv/trail-suv.glb` | wheel/crank nodes must match old kit |

## Items and props

Static meshes; base pieces use data/game/base_pieces.json footprints.

| Slot | Model id | Current source | Exact path to push | Notes |
|---|---|---|---|---|
| Loot crate | `loot-crate` | old | `models/loot-crate/loot-crate.glb` | static mesh; origin at ground centre |
| Loot fridge | `loot-fridge` | old | `models/loot-fridge/loot-fridge.glb` | static mesh; origin at ground centre |
| Loot toolbox | `loot-toolbox` | old | `models/loot-toolbox/loot-toolbox.glb` | static mesh; origin at ground centre |
| Loot duffel | `loot-duffel` | old | `models/loot-duffel/loot-duffel.glb` | static mesh; origin at ground centre |
| Loot fuel can | `loot-fuelcan` | old | `models/loot-fuelcan/loot-fuelcan.glb` | static mesh; origin at ground centre |
| Base campfire | `base-campfire` | old | `models/base-campfire/base-campfire.glb` | static mesh; origin at ground centre |
| Base bedroll | `base-bedroll` | old | `models/base-bedroll/base-bedroll.glb` | static mesh; origin at ground centre |
| Base stash | `base-stash` | old | `models/base-stash/base-stash.glb` | static mesh; origin at ground centre |
| Base fence | `base-fence` | old | `models/base-fence/base-fence.glb` | static mesh; origin at ground centre |
| Base gate | `base-gate` | old | `models/base-gate/base-gate.glb` | static mesh; origin at ground centre |
| Base workbench | `base-workbench` | old | `models/base-workbench/base-workbench.glb` | static mesh; origin at ground centre |
| Crafting workbench | `workbench-crafting` | new | `models/workbench-crafting/workbench-crafting.glb` | static mesh; origin at ground centre; prop id only (base `web/model_pack.js` maps `workbench` to `base-workbench`); no game code places it yet |
| Base water collector | `base-water-collector` | old | `models/base-water-collector/base-water-collector.glb` | static mesh; origin at ground centre |
| Base garden plot | `base-garden-plot` | old | `models/base-garden-plot/base-garden-plot.glb` | static mesh; origin at ground centre |
| Entrance town sign | `prop-town-sign` | old | `models/prop-town-sign/prop-town-sign.glb` | static mesh; origin at ground centre |
| Entrance quarantine barricade | `prop-quarantine-barricade` | old | `models/prop-quarantine-barricade/prop-quarantine-barricade.glb` | static mesh; origin at ground centre |
| Entrance burned car | `prop-burned-car` | old | `models/prop-burned-car/prop-burned-car.glb` | static mesh; origin at ground centre |
| Entrance bridge-out board | `prop-bridge-out-board` | old | `models/prop-bridge-out-board/prop-bridge-out-board.glb` | static mesh; origin at ground centre |

## Buildings (swappable)

One building per model. Size, origin, facing and name rules are in models/README.md.

| Slot | Model id | Current source | Exact path to push | Notes |
|---|---|---|---|---|
| Small-town apartments | `apartment-block` | old | `models/apartment-block/apartment-block.glb` | placement row exists in data/game/building_overrides.json |
| Char & Grill | `char-and-grill` | old | `models/char-and-grill/char-and-grill.glb` | placement row exists in data/game/building_overrides.json |
| Commercial storefront | `commercial-storefront` | old | `models/commercial-storefront/commercial-storefront.glb` | placement row exists in data/game/building_overrides.json |
| Country church | `country-church` | old | `models/country-church/country-church.glb` | placement row exists in data/game/building_overrides.json |
| Cypress Savings Bank | `cypress-savings-bank` | old | `models/cypress-savings-bank/cypress-savings-bank.glb` | placement row exists in data/game/building_overrides.json |
| Deli Mile | `deli-mile` | old | `models/deli-mile/deli-mile.glb` | placement row exists in data/game/building_overrides.json |
| Fire station | `fire-station` | old | `models/fire-station/fire-station.glb` | placement row exists in data/game/building_overrides.json |
| The Shallows fishing pier | `fishing-pier` | old | `models/fishing-pier/fishing-pier.glb` | placement row exists in data/game/building_overrides.json |
| Garage / tool shed | `garage-shed` | old | `models/garage-shed/garage-shed.glb` | placement row exists in data/game/building_overrides.json |
| Lauderdale County High School | `high-school` | old | `models/high-school/high-school.glb` | placement row exists in data/game/building_overrides.json |
| Lakeside cabin | `lakeside-cabin` | old | `models/lakeside-cabin/lakeside-cabin.glb` | placement row exists in data/game/building_overrides.json |
| Metal barn | `metal-barn` | old | `models/metal-barn/metal-barn.glb` | placement row exists in data/game/building_overrides.json |
| Mobile home | `mobile-home` | old | `models/mobile-home/mobile-home.glb` | placement row exists in data/game/building_overrides.json |
| The Orchard farm co-op stand | `orchard-coop-stand` | old | `models/orchard-coop-stand/orchard-coop-stand.glb` | placement row exists in data/game/building_overrides.json |
| Park pavilion | `park-pavilion` | old | `models/park-pavilion/park-pavilion.glb` | placement row exists in data/game/building_overrides.json |
| Pinewood Outlet | `pinewood-outlet` | old | `models/pinewood-outlet/pinewood-outlet.glb` | placement row exists in data/game/building_overrides.json |
| Rogersville Public Library | `public-library` | old | `models/public-library/public-library.glb` | placement row exists in data/game/building_overrides.json |
| Ranch house | `ranch-house` | old | `models/ranch-house/ranch-house.glb` | placement row exists in data/game/building_overrides.json |
| Redrock Fuel | `redrock-fuel` | old | `models/redrock-fuel/redrock-fuel.glb` | placement row exists in data/game/building_overrides.json |
| Cypress Mini Storage | `self-storage` | old | `models/self-storage/self-storage.glb` | placement row exists in data/game/building_overrides.json |
| Shoals Tire & Wheel | `shoals-tire-and-wheel` | old | `models/shoals-tire-and-wheel/shoals-tire-and-wheel.glb` | placement row exists in data/game/building_overrides.json |
| Sombrero Express | `sombrero-express` | old | `models/sombrero-express/sombrero-express.glb` | placement row exists in data/game/building_overrides.json |
| Sunshine Car Wash | `sunshine-car-wash` | old | `models/sunshine-car-wash/sunshine-car-wash.glb` | placement row exists in data/game/building_overrides.json |

## Buildings (reserved)

Reserved ids from concept_art/models.json. These need a placement row before they can replace an old building.

| Slot | Model id | Current source | Exact path to push | Notes |
|---|---|---|---|---|
| Farmhouse | `farmhouse` | new | `models/farmhouse/farmhouse.glb` | building; branch model/farmhouse (PR #128) |
| Rogersville Town Hall | `town-hall` | reserved - old map, no placement yet | `models/town-hall/town-hall.glb` | needs a row in data/game/building_overrides.json first |
| Sports complex fieldhouse | `sports-complex-fieldhouse` | reserved - old map, no placement yet | `models/sports-complex-fieldhouse/sports-complex-fieldhouse.glb` | needs a row in data/game/building_overrides.json first |
| Hometown Fuel | `hometown-fuel` | reserved - old map, no placement yet | `models/hometown-fuel/hometown-fuel.glb` | needs a row in data/game/building_overrides.json first |
| Bluebird Fuel & Mart | `bluebird-fuel-and-mart` | reserved - old map, no placement yet | `models/bluebird-fuel-and-mart/bluebird-fuel-and-mart.glb` | needs a row in data/game/building_overrides.json first |
| Route 72 Grill | `route-72-grill` | reserved - old map, no placement yet | `models/route-72-grill/route-72-grill.glb` | needs a row in data/game/building_overrides.json first |
| Hearthstone Pizza | `hearthstone-pizza` | reserved - old map, no placement yet | `models/hearthstone-pizza/hearthstone-pizza.glb` | needs a row in data/game/building_overrides.json first |
| Casa Rosita | `casa-rosita` | reserved - old map, no placement yet | `models/casa-rosita/casa-rosita.glb` | needs a row in data/game/building_overrides.json first |
| Corner Pocket Billiards | `corner-pocket-billiards` | reserved - old map, no placement yet | `models/corner-pocket-billiards/corner-pocket-billiards.glb` | needs a row in data/game/building_overrides.json first |
| Shoals Family Dental | `shoals-family-dental` | reserved - old map, no placement yet | `models/shoals-family-dental/shoals-family-dental.glb` | needs a row in data/game/building_overrides.json first |
| Creekbank Winery | `creekbank-winery` | reserved - old map, no placement yet | `models/creekbank-winery/creekbank-winery.glb` | needs a row in data/game/building_overrides.json first |
| Auto parts store | `auto-parts-store` | reserved - old map, no placement yet | `models/auto-parts-store/auto-parts-store.glb` | needs a row in data/game/building_overrides.json first |
| Broken Span Bridge | `broken-span-bridge` | reserved - old map, no placement yet | `models/broken-span-bridge/broken-span-bridge.glb` | needs a row in data/game/building_overrides.json first |
| North gate checkpoint | `north-gate-checkpoint` | reserved - old map, no placement yet | `models/north-gate-checkpoint/north-gate-checkpoint.glb` | needs a row in data/game/building_overrides.json first |
| Cemetery gate | `cemetery-gate` | reserved - old map, no placement yet | `models/cemetery-gate/cemetery-gate.glb` | needs a row in data/game/building_overrides.json first |

## Items (reserved)

HUD counts only today. A dropped file is listed but not drawn.

| Slot | Model id | Current source | Exact path to push | Notes |
|---|---|---|---|---|
| Resource: scrap | `item-scrap` | reserved - not drawn | `models/item-scrap/item-scrap.glb` | HUD counter only; no world mesh yet |
| Resource: wood | `item-wood` | reserved - not drawn | `models/item-wood/item-wood.glb` | HUD counter only; no world mesh yet |
| Resource: food | `item-food` | reserved - not drawn | `models/item-food/item-food.glb` | HUD counter only; no world mesh yet |
| Resource: water | `item-water` | reserved - not drawn | `models/item-water/item-water.glb` | HUD counter only; no world mesh yet |
| Resource: meds | `item-meds` | reserved - not drawn | `models/item-meds/item-meds.glb` | HUD counter only; no world mesh yet |
| Resource: fuel | `item-fuel` | reserved - not drawn | `models/item-fuel/item-fuel.glb` | HUD counter only; no world mesh yet |
| Resource: parts | `item-parts` | reserved - not drawn | `models/item-parts/item-parts.glb` | HUD counter only; no world mesh yet |

## Characters (reserved)

Reserved id; not used by the current game.

| Slot | Model id | Current source | Exact path to push | Notes |
|---|---|---|---|---|
| Raider night | `raider-night` | reserved - not used | `models/raider-night/raider-night.glb` | not used by current game |

<!-- fixpass1-rider-a-slate-status -->
<!-- fixpass1-farmhouse-status -->
