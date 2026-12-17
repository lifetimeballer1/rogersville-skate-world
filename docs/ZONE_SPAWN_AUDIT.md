# Zone spawn audit — new GLBs only (slice 2)

Rule: spawn only modeled `models/<id>` GLBs; ref-only sheets spawn nothing, no old stand-ins.

| Zone | Modeled variants available | Ref-only blockers (Blender lane first) |
|---|---|---|
| 1 Turner Lindsey Homestead | base-house, ranch-house, mobile-home, garage-shed, metal-barn, base-* pieces, loot-* | farmhouse |
| 2 South Farm Belt | metal-barn, orchard-coop-stand, farm-pickup, garage-shed | farmhouse |
| 3 US-72 Strip/Downtown | commercial-storefront, redrock-fuel, cypress-savings-bank, public-library, fire-station, high-school, self-storage, deli-mile, sombrero-express, char-and-grill, shoals-tire-and-wheel, pinewood-outlet, sunshine-car-wash, apartment-block | town-hall, auto-parts-store, bluebird-fuel-and-mart, casa-rosita, corner-pocket-billiards, hearthstone-pizza, hometown-fuel, route-72-grill, shoals-family-dental |
| 4 East/Lake Shallows | lakeside-cabin, fishing-pier, country-church | creekbank-winery, cemetery-gate |
| 5 North Woods/County 92 | country-church, prop-quarantine-barricade, prop-bridge-out-board, prop-town-sign | broken-span-bridge, north-gate-checkpoint, sports-complex-fieldhouse |

1205 lot: 16x16m polygon [142,-693]-[158,-677] in base_sites.json; neighbouring
town buildings remain the visual context until phone check confirms base-house
GLB seating/collision at 1205 (Lee St site already uses same GLB contract).
Blueprint pickups use new `loot-toolbox` visual id; learning persists in
profile flags.blueprints, duplicates +5 chits.
