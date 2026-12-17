# New assets only — inventory (1295→1205 slice)

Rule for this slice: visuals come from the new `models/<id>/<id>.glb` pack
(Drive Refs sheets are the reference, not shipped art). Old procedural/Kenney
fallbacks remain elsewhere in town until replaced; the Day-1 route uses new
pack ids for rider, skateboard, loot containers and base pieces.

- Concept ids: 81 · modeled in manifest: 74 · ref-only: 15
- Modeled: apartment-block, atv, base-barricade, base-beacon, base-bedroll, base-board-rack, base-campfire, base-door, base-fence, base-floor, base-garden-plot, base-gate, base-house, base-roof, base-stash, base-wall, base-water-collector, base-workbench, bicycle, char-and-grill, commercial-storefront, country-church, cypress-savings-bank, deli-mile, ebike, farm-pickup, fire-station, fishing-pier, garage-shed, high-school, hollow-swarm, item-food, item-fuel, item-meds, item-parts, item-scrap, item-water, item-wood, lakeside-cabin, longboard, loot-crate, loot-duffel, loot-fridge, loot-fuelcan, loot-toolbox, metal-barn, mobile-home, orchard-coop-stand, park-pavilion, pickup, pinewood-outlet, police-cruiser, prop-bridge-out-board, prop-burned-car, prop-quarantine-barricade, prop-town-sign, public-library, raider-night, ranch-house, redrock-fuel, rider-a-slate, rider-b-flannel, rider-c-hoodie, rider-d-workwear, rider-e-summer, sedan, self-storage, shoals-tire-and-wheel, skateboard, sombrero-express, sunshine-car-wash, suv, taxi, trail-suv
- Ref-only (sheet exists, no GLB yet — do not spawn old stand-ins for these):
  auto-parts-store, bluebird-fuel-and-mart, broken-span-bridge, casa-rosita, cemetery-gate, corner-pocket-billiards, creekbank-winery, farmhouse, hearthstone-pizza, hometown-fuel, north-gate-checkpoint, route-72-grill, shoals-family-dental, sports-complex-fieldhouse, town-hall
- Also ref-only from the 304 Drive sheets: most zone variants (house/trailer/
  barn/shop variants, interiors, decals, animals, sky phases) have sheets but
  no GLB; they enter the game only when modeled. The 1205 white house itself
  is the existing town building + claim lot in this slice; swapping in the
  new `base-house`/`ranch-house` model at 1205 is the next visual slice.
