# Concept art model list

Generated from `models.json` (the single source of truth). 81 models: 7 characters, 12 vehicles, 24 items, 38 buildings.

View order for every sheet is listed under each model. Sheet format: 3:2 landscape JPEG, plain warm light-grey studio backdrop, no text or logos. See `STYLE_GUIDE.md` for the full art direction and `PROMPT_PACK.md` for ready prompts.

## Characters and threats (7)

| ID | Name | Status | Sheet | Size | Views (left to right) |
|---|---|---|---|---|---|
| `rider-a-slate` | Rider A — Slate | in-game | `concept_art/characters/rider-a-slate.jpg` | ~1.75 m tall (hero courier) | front, left side, back, right side, three-quarter |
| `rider-b-flannel` | Rider B — Flannel | in-game | `concept_art/characters/rider-b-flannel.jpg` | ~1.8 m tall | front, left side, back, right side, three-quarter |
| `rider-c-hoodie` | Rider C — Hoodie | in-game | `concept_art/characters/rider-c-hoodie.jpg` | ~1.72 m tall | front, left side, back, right side, three-quarter |
| `rider-d-workwear` | Rider D — Workwear | in-game | `concept_art/characters/rider-d-workwear.jpg` | ~1.78 m tall | front, left side, back, right side, three-quarter |
| `rider-e-summer` | Rider E — Summer | in-game | `concept_art/characters/rider-e-summer.jpg` | ~1.70 m tall | front, left side, back, right side, three-quarter |
| `hollow-swarm` | Hollow (night swarm enemy) | in-game | `concept_art/characters/hollow-swarm.jpg` | ~1.95 m tall, thin | front, left side, back, right side, three-quarter |
| `raider-night` | Raider (night-raid scavenger) | planned | `concept_art/characters/raider-night.jpg` | ~1.8 m tall | front, left side, back, right side, three-quarter |

### `rider-a-slate` — Rider A — Slate

- **Sheet:** `concept_art/characters/rider-a-slate.jpg`
- **Status:** in-game
- **Source:** web/game.js RIDER_VARIANTS A; tools/build_player_variants.py; web/player_look.js
- **Size:** ~1.75 m tall (hero courier)
- **Views (left to right):** front, left side, back, right side, three-quarter
- **Brief:** Rider A 'Slate', the player's courier-skater. Lean young adult, friendly tired face, short dark hair under a sun-faded teal baseball cap; faded mustard-yellow short-sleeve tee under an open scavenged olive utility vest with a small hand radio clipped to the left chest; canvas courier satchel on a strap across the chest resting on the right hip; worn denim-blue work pants with a taped knee patch; scuffed white low-top sneakers with duct-tape repairs; analog wristwatch; fingerless gloves. The teal cap, mustard shirt and white sneakers stay recognisable in every view. Relaxed A-pose, empty hands.

### `rider-b-flannel` — Rider B — Flannel

- **Sheet:** `concept_art/characters/rider-b-flannel.jpg`
- **Status:** in-game
- **Source:** web/game.js RIDER_VARIANTS B; tools/build_player_variants.py
- **Size:** ~1.8 m tall
- **Views (left to right):** front, left side, back, right side, three-quarter
- **Brief:** Rider B 'Flannel'. Broad-shouldered survivor with short brown hair and light stubble; worn red-and-black plaid flannel shirt with rolled sleeves, patched elbows and a torn hem; faded denim jeans with a rope belt; scuffed brown leather work boots; canvas backpack on the back carrying a rolled bedroll and an empty canteen; leather work gloves tucked in the back right pocket. Relaxed A-pose, empty hands.

### `rider-c-hoodie` — Rider C — Hoodie

- **Sheet:** `concept_art/characters/rider-c-hoodie.jpg`
- **Status:** in-game
- **Source:** web/game.js RIDER_VARIANTS C; tools/build_player_variants.py
- **Size:** ~1.72 m tall
- **Views (left to right):** front, left side, back, right side, three-quarter
- **Brief:** Rider C 'Hoodie'. Lean young survivor with dark skin and short hair; faded indigo hooded sweatshirt with the hood down, drawstrings, kangaroo pocket and a stitched patch on the left sleeve; worn black pants with a cloth knee wrap; faded orange sneakers with white soles and mismatched laces; large headphones resting around the neck with a taped cord and an old music player in the pocket; a small crossbody bag with scavenged parts on the right hip. Relaxed A-pose, empty hands.

### `rider-d-workwear` — Rider D — Workwear

- **Sheet:** `concept_art/characters/rider-d-workwear.jpg`
- **Status:** in-game
- **Source:** web/game.js RIDER_VARIANTS D; tools/build_player_variants.py
- **Size:** ~1.78 m tall
- **Views (left to right):** front, left side, back, right side, three-quarter
- **Brief:** Rider D 'Workwear'. Stocky, capable survivor with weathered medium-brown skin, short dark hair under a black work cap; grey short-sleeve work shirt under a faded high-visibility safety vest with scuffed reflective stripes and frayed edges; tan canvas work pants with tool pouches and a tape measure; scuffed brown leather work boots; work gloves; a heavy wrench tucked through the belt on the left side (hand tool, not a gun). Relaxed A-pose, empty hands.

### `rider-e-summer` — Rider E — Summer

- **Sheet:** `concept_art/characters/rider-e-summer.jpg`
- **Status:** in-game
- **Source:** web/game.js RIDER_VARIANTS E; tools/build_player_variants.py
- **Size:** ~1.70 m tall
- **Views (left to right):** front, left side, back, right side, three-quarter
- **Brief:** Rider E 'Summer'. Lanky sun-tanned survivor with messy sun-bleached brown hair and aviator sunglasses; faded off-white tank top with a small stitched repair; faded denim cut-off shorts; scuffed teal high-top sneakers with white soles; rolled bandana tied around the left wrist; small canteen and canvas pouch on a belt; light sunburn and road dust on the skin. Relaxed A-pose, empty hands.

### `hollow-swarm` — Hollow (night swarm enemy)

- **Sheet:** `concept_art/characters/hollow-swarm.jpg`
- **Status:** in-game
- **Source:** web/game.js createSwarm/makeHollow; docs/SURVIVAL_DESIGN.md
- **Size:** ~1.95 m tall, thin
- **Views (left to right):** front, left side, back, right side, three-quarter
- **Brief:** A Hollow, the night-swarm threat. Gaunt, slightly hunched humanoid about 1.95 m tall, ashen grey-green skin with dark cracked veins and chemical-burn blotches from the chemical fire; sunken cheeks, hollow eye sockets with dim ember-red glowing eyes and no pupils; thin lips, sparse patchy hair; ragged, dirt-stained remnants of everyday clothes — torn plaid shirt, work pants, one boot — and a broken blank ID lanyard; long thin fingers and slightly elongated forearms. Quiet and unsettling, not gory: no fresh blood, no exposed organs, no zombie cliches. Standing neutral pose, arms slightly away from the body, same creature in every view.

### `raider-night` — Raider (night-raid scavenger)

- **Sheet:** `concept_art/characters/raider-night.jpg`
- **Status:** planned
- **Source:** docs/SURVIVAL_DESIGN.md night raids; docs/SURVIVAL_PHASE_E_SPEC.md
- **Size:** ~1.8 m tall
- **Views (left to right):** front, left side, back, right side, three-quarter
- **Brief:** A raider, one of the night-raid scavengers. Stocky rural bandit in their 30s, red bandanna wrapped over the lower face, welding goggles pushed up on the forehead; heavy oil-stained canvas jacket under a vest armoured with strips of old tyre tread; a bent road-sign plate tied on the left shoulder; patched cargo pants with knee pads; heavy work boots; fingerless gloves; a short scrap-metal pipe club (hand tool, not a gun) hanging in a loop on the right hip; small flashlight taped to a strap; scavenged backpack. Neutral standing pose, arms slightly away from the body, club holstered at the belt and not raised. Keep the asymmetric details on the same side in every view.

## Vehicles (12)

| ID | Name | Status | Sheet | Size | Views (left to right) |
|---|---|---|---|---|---|
| `skateboard` | Courier skateboard | in-game | `concept_art/vehicles/skateboard.jpg` | 0.88 m long x 0.26 m wide | top, bottom, side profile, three-quarter top, front end |
| `longboard` | Longboard | in-game | `concept_art/vehicles/longboard.jpg` | 1.00 m long x 0.27 m wide | top, bottom, side profile, three-quarter top, front end |
| `bicycle` | Bicycle | in-game | `concept_art/vehicles/bicycle.jpg` | 1.72 m long x 0.70 m wide | front, left side, rear, right side, three-quarter |
| `ebike` | E-Bike | in-game | `concept_art/vehicles/ebike.jpg` | 1.72 m long x 0.70 m wide | front, left side, rear, right side, three-quarter |
| `atv` | ATV | in-game | `concept_art/vehicles/atv.jpg` | 2.10 m long x 1.15 m wide | front, left side, rear, right side, three-quarter |
| `sedan` | Sedan | in-game | `concept_art/vehicles/sedan.jpg` | 4.90 m long x 1.85 m wide x 1.44 m tall | front, left side, rear, right side, three-quarter |
| `police-cruiser` | Police cruiser | in-game | `concept_art/vehicles/police-cruiser.jpg` | 4.90 m long x 1.85 m wide | front, left side, rear, right side, three-quarter |
| `taxi` | Taxi | in-game | `concept_art/vehicles/taxi.jpg` | 4.90 m long x 1.85 m wide | front, left side, rear, right side, three-quarter |
| `pickup` | Pickup | in-game | `concept_art/vehicles/pickup.jpg` | 5.90 m long x 2.02 m wide x 1.90 m tall | front, left side, rear, right side, three-quarter |
| `farm-pickup` | Farm pickup | in-game | `concept_art/vehicles/farm-pickup.jpg` | 5.90 m long x 2.02 m wide | front, left side, rear, right side, three-quarter |
| `suv` | SUV | in-game | `concept_art/vehicles/suv.jpg` | 5.20 m long x 2.05 m wide | front, left side, rear, right side, three-quarter |
| `trail-suv` | Trail SUV | in-game | `concept_art/vehicles/trail-suv.jpg` | 5.20 m long x 2.05 m wide | front, left side, rear, right side, three-quarter |

### `skateboard` — Courier skateboard

- **Sheet:** `concept_art/vehicles/skateboard.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.skate; tools/build_player_variants.py
- **Size:** 0.88 m long x 0.26 m wide
- **Views (left to right):** top, bottom, side profile, three-quarter top, front end
- **Brief:** The courier's skateboard, the hero's main ride. 0.88 m long and 0.26 m wide; worn maple deck with a faded teal underside, scraped edges, taped nose and tail, dark grip tape with a hand-painted faded orange stripe; mismatched scavenged wheels (cream and orange), rusted trucks, visible bearings, a small tool roll and coiled cord strapped to the underside, road dust and paint chips.

### `longboard` — Longboard

- **Sheet:** `concept_art/vehicles/longboard.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.longboard; tools/build_vehicles.py
- **Size:** 1.00 m long x 0.27 m wide
- **Views (left to right):** top, bottom, side profile, three-quarter top, front end
- **Brief:** A survivor's longboard. 1.00 m long and 0.27 m wide; long reclaimed wood deck with cracked dark varnish, painted cream stripe and sanded edges; cloth-wrapped front truck; mismatched wheels with tape repairs; rope grab loop near the nose; a small cargo net holding a rolled tarp and a bottle; red clay dust, scuffs and chipped lacquer.

### `bicycle` — Bicycle

- **Sheet:** `concept_art/vehicles/bicycle.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.bike; tools/build_vehicles.py
- **Size:** 1.72 m long x 0.70 m wide
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** A survivor's bicycle. 1.72 m long and 0.70 m wide; old steel-frame mountain bike spray-painted faded teal, rust on the chain and spokes, knobby tyres caked with red clay and a taped tube patch; wire front basket holding a rolled tarp and an empty bottle; rear rack with a rope-tied duffel; cracked saddle wrapped in duct tape; dented fenders; a bottle dynamo light on the frame. No brand badges.

### `ebike` — E-Bike

- **Sheet:** `concept_art/vehicles/ebike.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.ebike; tools/build_vehicles.py
- **Size:** 1.72 m long x 0.70 m wide
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** An improvised e-bike. Utility bicycle frame, 1.72 m long; bolted-on scavenged battery pack wrapped in duct tape on the rear rack, exposed taped wiring running to a hub motor, small taped headlight; mud-caked knobby tyres, faded grey-green paint with rust, milk-crate cargo basket with tools strapped in, missing chain guard. No brand badges.

### `atv` — ATV

- **Sheet:** `concept_art/vehicles/atv.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.atv; tools/build_vehicles.py
- **Size:** 2.10 m long x 1.15 m wide
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** A survivor's ATV. 2.10 m long and 1.15 m wide; muddy red-orange utility quad with knobby tyres, steel front bull bar, tube roll bar, small winch, front rack with a strapped jerrycan and a tool box, rear rack with bundled rope, duct-taped seat, cracked headlight, rust and caked red clay. No brand badges.

### `sedan` — Sedan

- **Sheet:** `concept_art/vehicles/sedan.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.car; tools/build_vehicles.py
- **Size:** 4.90 m long x 1.85 m wide x 1.44 m tall
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** A survivor's four-door sedan. 4.90 m long, 1.85 m wide and 1.44 m tall; dusty sun-bleached cream compact sedan with generic rounded bodywork and no brand badges; rust around the wheel arches, missing hubcap on the front left; cracked windshield taped at one corner; roof rack with a strapped tarp, two water jugs and a jerrycan; a mismatched replacement door in primer grey; grime and red clay dust on the lower panels.

### `police-cruiser` — Police cruiser

- **Sheet:** `concept_art/vehicles/police-cruiser.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.police; tools/build_vehicles.py
- **Size:** 4.90 m long x 1.85 m wide
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** A repurposed former police cruiser. 4.90 m long and 1.85 m wide; dusty black-and-white sedan with faded paint, black hood and trunk, white doors with blank panels (no text, no badges, no seals); roof light bar with one broken red and blue beacon and taped wiring; heavy black push bar; spotlight on the driver's side; steel wheels; cracked side window taped over; rust at the wheel arches; scavenged roof rack with a crate. No real law-enforcement markings.

### `taxi` — Taxi

- **Sheet:** `concept_art/vehicles/taxi.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.taxi; tools/build_vehicles.py
- **Size:** 4.90 m long x 1.85 m wide
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** An ex-cab taxi. 4.90 m long and 1.85 m wide; faded mustard-yellow sedan with peeling paint, a blank checker band along the sides (no letters), a loose blank roof sign, worn black bumpers; mismatched rear door in primer grey; cracked windshield; roof rack with a duffel and a tied-down tool box; grimy hubcaps and red clay dust.

### `pickup` — Pickup

- **Sheet:** `concept_art/vehicles/pickup.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.pickup; tools/build_vehicles.py
- **Size:** 5.90 m long x 2.02 m wide x 1.90 m tall
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** A survivor's crew-cab pickup. 5.90 m long, 2.02 m wide and 1.90 m tall; faded brick-red pickup with a sun-baked hood, rusty wheel arches and a taped tail light; heavy black front brush guard; roof rack with a rolled tarp; open cargo bed loaded with a wooden crate, a blue plastic barrel, coiled rope and a spare tyre; red clay mud on the lower panels and tyres. No brand badges.

### `farm-pickup` — Farm pickup

- **Sheet:** `concept_art/vehicles/farm-pickup.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.farm; tools/build_vehicles.py
- **Size:** 5.90 m long x 2.02 m wide
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** A farm work pickup. 5.90 m long and 2.02 m wide; faded green work pickup with a rusty bed, wooden side rails and chain tie-downs; a hay bale and burlap feed sacks in the bed; shovel and hoe lashed to the left side; mud flaps, cracked rear window, trailer hitch with rope, a deep coating of red clay dust.

### `suv` — SUV

- **Sheet:** `concept_art/vehicles/suv.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.suv; tools/build_vehicles.py
- **Size:** 5.20 m long x 2.05 m wide
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** A survivor's SUV. 5.20 m long and 2.05 m wide; dusty slate-blue boxy SUV with a roof rack carrying a strapped tarp bundle and two water jugs; black brush guard; tinted rear windows with a taped crack; running boards; spare wheel on the rear door; rust spots, mud and red clay dust on the lower body. No brand badges.

### `trail-suv` — Trail SUV

- **Sheet:** `concept_art/vehicles/trail-suv.jpg`
- **Status:** in-game
- **Source:** web/game.js VEH.trail; tools/build_vehicles.py
- **Size:** 5.20 m long x 2.05 m wide
- **Views (left to right):** front, left side, rear, right side, three-quarter
- **Brief:** A lifted trail SUV. 5.20 m long and 2.05 m wide; olive-drab off-road SUV with a roof basket loaded with jerrycans and a spare tyre; round off-road lights on the front bumper, a winch, raised air intake, black steel wheels with knobby tyres; mud-splattered lower body and a bent blank number plate.

## Base pieces, loot containers, resource items and entrance props (24)

| ID | Name | Status | Sheet | Size | Views (left to right) |
|---|---|---|---|---|---|
| `base-campfire` | Campfire (base piece) | in-game | `concept_art/items/base-campfire.jpg` | 1.0 m x 1.0 m footprint, 0.5 m high | front, left side, back, three-quarter, top-down |
| `base-bedroll` | Bedroll (base piece) | in-game | `concept_art/items/base-bedroll.jpg` | 2.0 m x 1.0 m footprint, 0.25 m high | front, left side, back, three-quarter, top-down |
| `base-stash` | Stash (base piece) | in-game | `concept_art/items/base-stash.jpg` | 1.0 m x 1.0 m footprint, 0.8 m high | front, left side, back, three-quarter, top-down |
| `base-fence` | Fence (base piece) | in-game | `concept_art/items/base-fence.jpg` | 2.0 m wide x 0.3 m deep x 1.1 m high | front, left side, back, three-quarter, top-down |
| `base-gate` | Gate (base piece) | in-game | `concept_art/items/base-gate.jpg` | 2.0 m wide x 0.3 m deep x 1.2 m high | front, left side, back, three-quarter, top-down |
| `base-workbench` | Workbench (base piece) | in-game | `concept_art/items/base-workbench.jpg` | 2.0 m wide x 1.0 m deep x 0.95 m high | front, left side, back, three-quarter, top-down |
| `base-water-collector` | Water Collector (base piece) | in-game | `concept_art/items/base-water-collector.jpg` | 1.0 m x 1.0 m footprint, 1.1 m high | front, left side, back, three-quarter, top-down |
| `base-garden-plot` | Garden Plot (base piece) | in-game | `concept_art/items/base-garden-plot.jpg` | 2.0 m x 2.0 m footprint, 0.35 m high | front, left side, back, three-quarter, top-down |
| `loot-crate` | Loot crate (cardboard/wood supplies) | in-game | `concept_art/items/loot-crate.jpg` | 0.78 m x 0.62 m x 0.56 m | front, left side, back, three-quarter, top-down |
| `loot-fridge` | Loot fridge | in-game | `concept_art/items/loot-fridge.jpg` | 0.72 m x 0.66 m x 1.52 m | front, left side, back, three-quarter, top-down |
| `loot-toolbox` | Loot toolbox | in-game | `concept_art/items/loot-toolbox.jpg` | 0.56 m x 0.34 m x 0.30 m | front, left side, back, three-quarter, top-down |
| `loot-duffel` | Loot duffel | in-game | `concept_art/items/loot-duffel.jpg` | 0.72 m x 0.36 m x 0.36 m | front, left side, back, three-quarter, top-down |
| `loot-fuelcan` | Loot fuel can | in-game | `concept_art/items/loot-fuelcan.jpg` | 0.28 m diameter x 0.56 m tall | front, left side, back, three-quarter, top-down |
| `item-scrap` | Scrap (resource item) | in-game | `concept_art/items/item-scrap.jpg` | ~0.45 m across | front, left side, back, three-quarter, top-down |
| `item-wood` | Wood (resource item) | in-game | `concept_art/items/item-wood.jpg` | ~0.6 m long bundle | front, left side, back, three-quarter, top-down |
| `item-food` | Food (resource item) | in-game | `concept_art/items/item-food.jpg` | ~0.35 m across | front, left side, back, three-quarter, top-down |
| `item-water` | Water (resource item) | in-game | `concept_art/items/item-water.jpg` | ~0.4 m tall | front, left side, back, three-quarter, top-down |
| `item-meds` | Meds (resource item) | in-game | `concept_art/items/item-meds.jpg` | ~0.35 m across | front, left side, back, three-quarter, top-down |
| `item-fuel` | Fuel (resource item) | in-game | `concept_art/items/item-fuel.jpg` | ~0.3 m tall | front, left side, back, three-quarter, top-down |
| `item-parts` | Parts (resource item) | in-game | `concept_art/items/item-parts.jpg` | ~0.4 m across | front, left side, back, three-quarter, top-down |
| `prop-town-sign` | Rogersville town sign (entrance prop) | in-game | `concept_art/items/prop-town-sign.jpg` | ~4.7 m wide board, ~2.7 m tall posts | front, left side, back, three-quarter, top-down |
| `prop-quarantine-barricade` | Quarantine barricade (entrance prop) | in-game | `concept_art/items/prop-quarantine-barricade.jpg` | ~5-6 m wide, ~1.2 m high | front, left side, back, three-quarter, top-down |
| `prop-burned-car` | Burned car wreck (entrance prop) | in-game | `concept_art/items/prop-burned-car.jpg` | ~4.4 m long sedan-sized shell | front, left side, back, three-quarter, top-down |
| `prop-bridge-out-board` | Bridge-out road board (entrance prop) | in-game | `concept_art/items/prop-bridge-out-board.jpg` | ~1.6 m wide, ~1.1 m tall | front, left side, back, three-quarter, top-down |

### `base-campfire` — Campfire (base piece)

- **Sheet:** `concept_art/items/base-campfire.jpg`
- **Status:** in-game
- **Source:** data/game/base_pieces.json campfire; web/base.js BUILDERS.campfire
- **Size:** 1.0 m x 1.0 m footprint, 0.5 m high
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Campfire base piece. 1 m square and 0.5 m high; ring of scavenged stones and broken concrete chunks around charred logs and grey ash, a rusted charcoal grill grate resting on stones, a scorched tin pot on a simple tripod made of rebar; low, compact and readable. No figures around it.

### `base-bedroll` — Bedroll (base piece)

- **Sheet:** `concept_art/items/base-bedroll.jpg`
- **Status:** in-game
- **Source:** data/game/base_pieces.json bedroll; web/base.js BUILDERS.bedroll
- **Size:** 2.0 m x 1.0 m footprint, 0.25 m high
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Bedroll base piece. 2 m long, 1 m wide and 0.25 m high; rolled canvas bedroll with a faded olive blanket and a bundled tarp pillow on a cut foam pad inside a low reclaimed-wood frame; leather straps and rope ties; a small wind-up lantern at the head.

### `base-stash` — Stash (base piece)

- **Sheet:** `concept_art/items/base-stash.jpg`
- **Status:** in-game
- **Source:** data/game/base_pieces.json stash; web/base.js BUILDERS.stash
- **Size:** 1.0 m x 1.0 m footprint, 0.8 m high
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Supply stash base piece. 1 m square and 0.8 m high; sturdy rough wooden chest-crate built from pallet boards, reinforced with scavenged metal corner brackets and a chain with a padlock; a faded olive tarp half over the lid; rope handles; small blank stencil marks with no readable text.

### `base-fence` — Fence (base piece)

- **Sheet:** `concept_art/items/base-fence.jpg`
- **Status:** in-game
- **Source:** data/game/base_pieces.json fence; web/base.js BUILDERS.fence
- **Size:** 2.0 m wide x 0.3 m deep x 1.1 m high
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Scrap fence panel. 2 m wide, 0.3 m deep and 1.1 m high; improvised barricade panel with two weathered wooden posts, horizontal pallet-wood rails, a patched sheet of corrugated rusted metal, wire ties, a strip of chain-link and a small hand-painted hazard stripe. Stable, buildable and easy to repeat in a row.

### `base-gate` — Gate (base piece)

- **Sheet:** `concept_art/items/base-gate.jpg`
- **Status:** in-game
- **Source:** data/game/base_pieces.json gate; web/base.js BUILDERS.gate; web/game.js rebuildGateVisuals
- **Size:** 2.0 m wide x 0.3 m deep x 1.2 m high
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Scrap gate panel. 2 m wide, 0.3 m deep and 1.2 m high; hinged gate between two metal-and-wood posts with a plank and corrugated-tin leaf and a diagonal brace, chain latch and padlock; faded orange and white hazard paint on the latch side. Sturdy, closed.

### `base-workbench` — Workbench (base piece)

- **Sheet:** `concept_art/items/base-workbench.jpg`
- **Status:** in-game
- **Source:** data/game/base_pieces.json workbench; web/base.js BUILDERS.workbench
- **Size:** 2.0 m wide x 1.0 m deep x 0.95 m high
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Workbench base piece. 2 m wide, 1 m deep and 0.95 m high; heavy bench made from thick scavenged timber with a metal vise, hammer, hand saw, wrench and loose bolts; a small pegboard back with tools; a rusted lantern; a lower shelf with scrap wood and a toolbox.

### `base-water-collector` — Water Collector (base piece)

- **Sheet:** `concept_art/items/base-water-collector.jpg`
- **Status:** in-game
- **Source:** data/game/base_pieces.json water_collector; web/base.js BUILDERS.water_collector
- **Size:** 1.0 m x 1.0 m footprint, 1.1 m high
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Rain water collector base piece. 1 m square footprint and 1.1 m high; blue plastic food-grade barrel on a cinder-block base, a wide funnel made from a cut tarp stretched over a wire hoop, a coarse cloth filter, pipe spigot, a tin cup catching a drip, rope ties and a little moss. Clean and readable.

### `base-garden-plot` — Garden Plot (base piece)

- **Sheet:** `concept_art/items/base-garden-plot.jpg`
- **Status:** in-game
- **Source:** data/game/base_pieces.json garden_plot; web/base.js BUILDERS.garden_plot
- **Size:** 2.0 m x 2.0 m footprint, 0.35 m high
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Raised garden plot base piece. 2 m square and 0.35 m high; low box of scavenged planks filled with dark soil, neat rows of young green vegetables and beans with stakes and twine, a few marigolds, a hand trowel and a tin watering can at one corner. Small dirt patch beneath it.

### `loot-crate` — Loot crate (cardboard/wood supplies)

- **Sheet:** `concept_art/items/loot-crate.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js LOOT_KINDS crate
- **Size:** 0.78 m x 0.62 m x 0.56 m
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Scavenge loot crate. 0.78 m wide, 0.62 m deep and 0.56 m tall; rough plywood crate with rope handles, metal corner brackets, a pry-marked lid, a tarp corner strapped over one side, a length of rope, splinters, a faded paint streak and dust.

### `loot-fridge` — Loot fridge

- **Sheet:** `concept_art/items/loot-fridge.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js LOOT_KINDS fridge
- **Size:** 0.72 m x 0.66 m x 1.52 m
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Scavenge loot fridge. 0.72 m wide, 0.66 m deep and 1.52 m tall; dented 1970s cream enamel refrigerator with rounded corners, rust around the bottom and handle, one door open a crack showing empty shelves and a slumped towel; dust, scratches and a torn blank sticker; no brand badge.

### `loot-toolbox` — Loot toolbox

- **Sheet:** `concept_art/items/loot-toolbox.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js LOOT_KINDS toolbox
- **Size:** 0.56 m x 0.34 m x 0.30 m
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Scavenge loot toolbox. 0.56 m wide, 0.34 m deep and 0.30 m tall; faded red steel toolbox with a dented lid, worn chrome latch, rusted handle, a blank sticker patch, grime and scratches.

### `loot-duffel` — Loot duffel

- **Sheet:** `concept_art/items/loot-duffel.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js LOOT_KINDS duffel
- **Size:** 0.72 m x 0.36 m x 0.36 m
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Scavenge loot duffel. 0.72 m long, 0.36 m wide and 0.36 m tall; olive-green canvas duffel bag with a brass zipper, black webbing grab handles and shoulder strap, a small blank stitched patch, red clay dust and a slightly sagging shape.

### `loot-fuelcan` — Loot fuel can

- **Sheet:** `concept_art/items/loot-fuelcan.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js LOOT_KINDS fuelcan
- **Size:** 0.28 m diameter x 0.56 m tall
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Scavenge loot fuel can. 0.56 m tall and 0.28 m across; well-used red steel jerrycan with rounded shoulders, three-bar handle, screw cap, taped pouring spout and a torn blank label; rust and fuel stains along the seams.

### `item-scrap` — Scrap (resource item)

- **Sheet:** `concept_art/items/item-scrap.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js INVENTORY_KEYS scrap; web/survival_hud.js haul
- **Size:** ~0.45 m across
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Scrap resource item. Compact bundle about 0.45 m across: bent galvanized sheet metal, cut copper pipe, a coil of wire, rusted bolts, a broken hinge and a crumpled can, tied with wire; grey and rust metals with small copper and teal accents.

### `item-wood` — Wood (resource item)

- **Sheet:** `concept_art/items/item-wood.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js INVENTORY_KEYS wood; web/survival_hud.js haul
- **Size:** ~0.6 m long bundle
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Wood resource item. Bundle about 0.6 m long: split weathered planks and a few firewood logs bound with two loops of rope, pale raw ends, grey weathered grain, sawdust and a bent nail.

### `item-food` — Food (resource item)

- **Sheet:** `concept_art/items/item-food.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js INVENTORY_KEYS food; web/survival_hud.js haul
- **Size:** ~0.35 m across
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Food resource item. Small cluster about 0.35 m across: three dented unlabeled tin cans (one with a pulled-back lid), a cloth-wrapped ration pack tied with string, a strip of jerky in wax paper and a dried apple; faded label bands with no text.

### `item-water` — Water (resource item)

- **Sheet:** `concept_art/items/item-water.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js INVENTORY_KEYS water; web/survival_hud.js haul
- **Size:** ~0.4 m tall
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Water resource item. 0.4 m tall: a cloudy blue-grey plastic water jug with a tap, a metal cup clipped to the handle with a carabiner, a rope carry handle, condensation droplets and a taped crack.

### `item-meds` — Meds (resource item)

- **Sheet:** `concept_art/items/item-meds.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js INVENTORY_KEYS meds; web/survival_hud.js haul
- **Size:** ~0.35 m across
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Meds resource item. About 0.35 m across: a worn olive canvas medical pouch, a roll of gauze, a small amber pill bottle with a blank label, bandage scissors, adhesive bandages and a folded triangular cloth; a white patch with a simple green bandage-stripe mark (no red cross and no letters).

### `item-fuel` — Fuel (resource item)

- **Sheet:** `concept_art/items/item-fuel.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js INVENTORY_KEYS fuel; web/survival_hud.js haul
- **Size:** ~0.3 m tall
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Fuel resource item. 0.3 m tall: a quart-size olive-drab steel fuel can with a screw cap, short pouring spout, a stencilled blank rectangle with faded stripes (no text), dents and rust around the seams, a rag tucked in the handle.

### `item-parts` — Parts (resource item)

- **Sheet:** `concept_art/items/item-parts.jpg`
- **Status:** in-game
- **Source:** web/scavenge.js INVENTORY_KEYS parts; web/survival_hud.js haul
- **Size:** ~0.4 m across
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Parts resource item. Around 0.4 m across: small cluster of machine parts — two rusted gears, a pulley, a V-belt coil, a bearing, bolts and a small scavenged electric motor with cut wires; greasy dark steel with brass and teal accents.

### `prop-town-sign` — Rogersville town sign (entrance prop)

- **Sheet:** `concept_art/items/prop-town-sign.jpg`
- **Status:** in-game
- **Source:** web/entrance.js town sign; docs/SURVIVAL_DESIGN.md start slice
- **Size:** ~4.7 m wide board, ~2.7 m tall posts
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Weathered town welcome sign at the west entrance. About 4.7 m wide and 2.7 m tall: heavy timber posts holding a wide painted board with peeling cream and dark-green paint, faded hand-painted lettering strokes that are not readable, a small blank emblem, rusted bolts, a sagging corner, braced with scrap metal and vines climbing one post.

### `prop-quarantine-barricade` — Quarantine barricade (entrance prop)

- **Sheet:** `concept_art/items/prop-quarantine-barricade.jpg`
- **Status:** in-game
- **Source:** web/entrance.js quarantine barricade
- **Size:** ~5-6 m wide, ~1.2 m high
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Highway quarantine barricade set piece. About 5 to 6 m wide and 1.2 m high: staggered concrete jersey barriers, three orange-and-white striped sawhorse barricades with faded paint, stacked sandbags, a chain-link panel wrapped in tarp, amber reflector cones and one narrow gap left open for a skateboard; a thin strip of dusty asphalt beneath the pieces.

### `prop-burned-car` — Burned car wreck (entrance prop)

- **Sheet:** `concept_art/items/prop-burned-car.jpg`
- **Status:** in-game
- **Source:** web/entrance.js burned car
- **Size:** ~4.4 m long sedan-sized shell
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Burned-out car wreck set piece. 4.4 m long sedan-sized shell in matte charcoal and orange-brown rust, melted tyres on bare rims, shattered glass, open warped hood, scorched roof and interior, a few survivor salvage patches over broken windows (tarp and wood), soot on the small patch of ground beneath it.

### `prop-bridge-out-board` — Bridge-out road board (entrance prop)

- **Sheet:** `concept_art/items/prop-bridge-out-board.jpg`
- **Status:** in-game
- **Source:** web/entrance.js bridge out sign
- **Size:** ~1.6 m wide, ~1.1 m tall
- **Views (left to right):** front, left side, back, three-quarter, top-down
- **Brief:** Bridge-out road board set piece. About 1.6 m wide and 1.1 m tall: rough sawhorse-style barricade of two weathered posts and a wide board with dark hand-painted weathered lettering strokes that are not readable, faded white paint, reflective orange stripes, sandbags on the feet and rusted bolts.

## Buildings and structures (38)

| ID | Name | Status | Sheet | Size | Views (left to right) |
|---|---|---|---|---|---|
| `ranch-house` | Ranch house (building archetype) | in-game | `concept_art/buildings/ranch-house.jpg` | single-storey, ~15 m x 11 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `farmhouse` | Farmhouse (building archetype) | in-game | `concept_art/buildings/farmhouse.jpg` | two-storey, ~13 m x 11 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `lakeside-cabin` | Lakeside cabin (building archetype) | in-game | `concept_art/buildings/lakeside-cabin.jpg` | single-storey, ~10 m x 8 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `metal-barn` | Metal barn (building archetype) | in-game | `concept_art/buildings/metal-barn.jpg` | ~18 m x 12 m footprint, ~4.5 m eaves | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `commercial-storefront` | Commercial storefront (building archetype) | in-game | `concept_art/buildings/commercial-storefront.jpg` | single-storey, ~16 m x 12 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `country-church` | Country church (First Community Church / First Light) | in-game | `concept_art/buildings/country-church.jpg` | single-storey nave, ~15 m x 22 m footprint, steeple ~12 m | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `mobile-home` | Mobile home (building archetype) | in-game | `concept_art/buildings/mobile-home.jpg` | single-wide, ~16 m x 4 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `garage-shed` | Garage / tool shed (building archetype) | in-game | `concept_art/buildings/garage-shed.jpg` | single-storey, ~6 m x 5 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `apartment-block` | Small-town apartments (building archetype) | in-game | `concept_art/buildings/apartment-block.jpg` | two-storey, ~18 m x 12 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `fire-station` | Fire station (building archetype) | in-game | `concept_art/buildings/fire-station.jpg` | single-storey, ~16 m x 12 m footprint, hose tower ~9 m | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `town-hall` | Rogersville Town Hall (The Ledger) | planned | `concept_art/buildings/town-hall.jpg` | two-storey civic, ~20 m x 14 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `public-library` | Rogersville Public Library (The Archive) | planned | `concept_art/buildings/public-library.jpg` | single-storey civic, ~16 m x 12 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `high-school` | Lauderdale County High School (The Gym) | planned | `concept_art/buildings/high-school.jpg` | long two-storey school + gym block, ~126 m x 52 m mass | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `cypress-savings-bank` | Cypress Savings Bank (The Vault) | planned | `concept_art/buildings/cypress-savings-bank.jpg` | single-to-two-storey bank, ~18 m x 12 m plus drive-through canopy | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `sports-complex-fieldhouse` | Rogersville Sports Complex fieldhouse (The Diamond) | planned | `concept_art/buildings/sports-complex-fieldhouse.jpg` | fieldhouse ~16 m x 10 m plus covered bleacher pavilion | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `self-storage` | Self-storage facility (The Lockers) | planned | `concept_art/buildings/self-storage.jpg` | two long single-storey rows, ~40 m each | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `redrock-fuel` | Redrock Fuel (The fuel depot) | planned | `concept_art/buildings/redrock-fuel.jpg` | canopy ~18 m x 12 m, kiosk ~6 m x 5 m | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `hometown-fuel` | Hometown Fuel | planned | `concept_art/buildings/hometown-fuel.jpg` | canopy ~10 m x 6 m, kiosk ~5 m x 4 m | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `bluebird-fuel-and-mart` | Bluebird Fuel / Bluebird Mart | planned | `concept_art/buildings/bluebird-fuel-and-mart.jpg` | canopy ~14 m x 10 m, store ~14 m x 9 m | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `pinewood-outlet` | Pinewood Outlet | planned | `concept_art/buildings/pinewood-outlet.jpg` | single-storey retail box, ~28 m x 20 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `route-72-grill` | Route 72 Grill | planned | `concept_art/buildings/route-72-grill.jpg` | single-storey restaurant, ~14 m x 10 m plus pylon sign | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `sombrero-express` | Sombrero Express | planned | `concept_art/buildings/sombrero-express.jpg` | compact drive-thru restaurant, ~11 m x 9 m plus tower sign | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `char-and-grill` | Char & Grill | planned | `concept_art/buildings/char-and-grill.jpg` | single-storey diner, ~13 m x 9 m plus pylon sign | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `shoals-tire-and-wheel` | Shoals Tire & Wheel | planned | `concept_art/buildings/shoals-tire-and-wheel.jpg` | two-bay garage, ~15 m x 11 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `hearthstone-pizza` | Hearthstone Pizza | planned | `concept_art/buildings/hearthstone-pizza.jpg` | narrow storefront, ~7 m x 9 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `deli-mile` | Deli Mile | planned | `concept_art/buildings/deli-mile.jpg` | narrow storefront, ~7 m x 9 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `casa-rosita` | Casa Rosita | planned | `concept_art/buildings/casa-rosita.jpg` | single-storey restaurant, ~12 m x 9 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `corner-pocket-billiards` | Corner Pocket Billiards | planned | `concept_art/buildings/corner-pocket-billiards.jpg` | two-storey downtown building, ~12 m x 14 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `shoals-family-dental` | Shoals Family Dental | planned | `concept_art/buildings/shoals-family-dental.jpg` | single-storey clinic, ~11 m x 8 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `creekbank-winery` | Creekbank Winery | planned | `concept_art/buildings/creekbank-winery.jpg` | barn-style tasting room, ~16 m x 11 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `sunshine-car-wash` | Sunshine Car Wash | planned | `concept_art/buildings/sunshine-car-wash.jpg` | three-bay self-serve, ~16 m x 9 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `auto-parts-store` | Ridgeline Auto Parts / Cypress Auto Supply | planned | `concept_art/buildings/auto-parts-store.jpg` | single-storey store, ~16 m x 11 m footprint | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `broken-span-bridge` | The Broken Span (collapsed US-72 bridge) | planned | `concept_art/buildings/broken-span-bridge.jpg` | two-lane concrete girder bridge, ~40 m span, ~9 m wide | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `north-gate-checkpoint` | North Gate checkpoint (County 92 bridge) | planned | `concept_art/buildings/north-gate-checkpoint.jpg` | roadside checkpoint, ~8 m x 6 m plus gate across two lanes | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `cemetery-gate` | City Cemetery gate (The Stones) | planned | `concept_art/buildings/cemetery-gate.jpg` | gate arch ~4 m wide, ~3.2 m tall; low stone wall | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `park-pavilion` | Park pavilion (Heritage / Graceland Park) | planned | `concept_art/buildings/park-pavilion.jpg` | ~8 m x 5 m open pavilion | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `orchard-coop-stand` | The Orchard farm co-op stand | planned | `concept_art/buildings/orchard-coop-stand.jpg` | ~8 m x 6 m open farm stand/shed | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |
| `fishing-pier` | The Shallows fishing pier | planned | `concept_art/buildings/fishing-pier.jpg` | ~18 m long timber pier, ~2.5 m wide, ~1.2 m above water | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial |

### `ranch-house` — Ranch house (building archetype)

- **Sheet:** `concept_art/buildings/ranch-house.jpg`
- **Status:** in-game
- **Source:** src/rogersville_world/skate_kit.py ranch_house; data/world/buildings.json
- **Size:** single-storey, ~15 m x 11 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Rural Rogersville brick ranch house. Single storey with a low-pitched grey shingle roof, attached carport with a sagging corrugated cover, large picture window boarded with scavenged planks, front stoop with cinder blocks, faded red and tan brick, a tarp-covered woodpile and overgrown lawn edge; modest and lived-in.

### `farmhouse` — Farmhouse (building archetype)

- **Sheet:** `concept_art/buildings/farmhouse.jpg`
- **Status:** in-game
- **Source:** src/rogersville_world/skate_kit.py farmhouse; data/world/buildings.json
- **Size:** two-storey, ~13 m x 11 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Two-storey white clapboard farmhouse. Wraparound porch, steep corrugated tin roof with rust streaks, peeling white paint, broken porch rail, boarded lower windows, faded green shutters, stone chimney, kudzu climbing one rear corner and a dirt path edge. No people.

### `lakeside-cabin` — Lakeside cabin (building archetype)

- **Sheet:** `concept_art/buildings/lakeside-cabin.jpg`
- **Status:** in-game
- **Source:** src/rogersville_world/skate_kit.py lakeside_cabin; data/world/buildings.json
- **Size:** single-storey, ~10 m x 8 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Small lakeside fishing cabin. One room on cinder blocks with weathered brown wood siding, rusted tin roof, covered porch with a sagging screen door, stacked firewood, a canoe paddle leaning by the door, a fishing net and a rain barrel, moss at the base and reeds at the edge. No people.

### `metal-barn` — Metal barn (building archetype)

- **Sheet:** `concept_art/buildings/metal-barn.jpg`
- **Status:** in-game
- **Source:** src/rogersville_world/skate_kit.py metal_barn; data/world/buildings.json
- **Size:** ~18 m x 12 m footprint, ~4.5 m eaves
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Rural corrugated-metal barn. Tall central sliding door open a crack, rusted grey-silver sheets with rust streaks and bolted scrap patches, lean-to shed on one side, hay loft vent, a coil of hose and scattered hay bales; sturdy and weather-beaten.

### `commercial-storefront` — Commercial storefront (building archetype)

- **Sheet:** `concept_art/buildings/commercial-storefront.jpg`
- **Status:** in-game
- **Source:** src/rogersville_world/skate_kit.py commercial_box; data/world/buildings.json
- **Size:** single-storey, ~16 m x 12 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Small-town strip commercial building. Single-storey brick and concrete-block storefront with a flat parapet roof, large plate-glass display windows (one smashed and patched with plywood), recessed glass door, faded awning, blank signboard above and a side alley door; generic shell with no lettering.

### `country-church` — Country church (First Community Church / First Light)

- **Sheet:** `concept_art/buildings/country-church.jpg`
- **Status:** in-game
- **Source:** src/rogersville_world/skate_kit.py church_hall; data/world/businesses.json First Community Church; web/entrance.js
- **Size:** single-storey nave, ~15 m x 22 m footprint, steeple ~12 m
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** White clapboard country church, also First Community Church (First Light). Simple rectangular nave with a steep gable roof, white bell steeple with a plain cross on top, tall narrow windows (some boarded), peeling white paint, front steps, blank sign board on posts and kudzu on one corner. No people, no lettering.

### `mobile-home` — Mobile home (building archetype)

- **Sheet:** `concept_art/buildings/mobile-home.jpg`
- **Status:** in-game
- **Source:** data/world/buildings.json kind static_caravan; src/rogersville_world/skate_kit.py
- **Size:** single-wide, ~16 m x 4 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Single-wide mobile home on cinder-block piers. Faded beige aluminium siding, low gable roof, sagging porch awning, cinder-block steps, rust streaks, skirting torn and patched with scrap metal, an old rain barrel and overgrown grass border. No people.

### `garage-shed` — Garage / tool shed (building archetype)

- **Sheet:** `concept_art/buildings/garage-shed.jpg`
- **Status:** in-game
- **Source:** data/world/buildings.json kinds garages, garage, shed; src/rogersville_world/skate_kit.py
- **Size:** single-storey, ~6 m x 5 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Detached wooden garage and tool shed. Dented peeled roll-up door, side door, pitched rusted tin roof, weathered grey board siding, a stacked tyre and a coil of hose against one wall, scrap patch on the roof; small and single-storey.

### `apartment-block` — Small-town apartments (building archetype)

- **Sheet:** `concept_art/buildings/apartment-block.jpg`
- **Status:** in-game
- **Source:** data/world/buildings.json kind apartments; src/rogersville_world/blender_scene.py
- **Size:** two-storey, ~18 m x 12 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Two-storey small-town apartment block. Red-brick lower floor with beige siding above, exterior metal stair landing, four doors per level, window AC units, rusty railings, faded shutters and a sagging rear porch; weeds at the base. No people, no lettering.

### `fire-station` — Fire station (building archetype)

- **Sheet:** `concept_art/buildings/fire-station.jpg`
- **Status:** in-game
- **Source:** data/world/buildings.json kind fire_station; src/rogersville_world/blender_scene.py
- **Size:** single-storey, ~16 m x 12 m footprint, hose tower ~9 m
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Small town fire station. Red brick with two apparatus bay doors (one dented and stuck half open), cream paint trim, faded red door frames, a slender hose drying tower, a blank shield-shaped emblem plaque with no letters, and a paved apron with weeds.

### `town-hall` — Rogersville Town Hall (The Ledger)

- **Sheet:** `concept_art/buildings/town-hall.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json townhall; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 1
- **Size:** two-storey civic, ~20 m x 14 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Rogersville Town Hall (The Ledger). Two-storey 1930s red-brick civic building with a central columned entrance portico, tall steps, large double doors, a concrete belt course, a flat roof with cornice, flagpole stump, notice board and sandbag-and-plank survivor fortifications around the entrance; faded paint and overgrowth. No lettering.

### `public-library` — Rogersville Public Library (The Archive)

- **Sheet:** `concept_art/buildings/public-library.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json library; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 3
- **Size:** single-storey civic, ~16 m x 12 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Rogersville Public Library (The Archive). One-storey stone-and-brick civic library with a central arched entrance and two stubby columns, tall windows (some boarded), low hipped roof, overgrown steps, a book-drop box, rooftop vent and vines. No lettering.

### `high-school` — Lauderdale County High School (The Gym)

- **Sheet:** `concept_art/buildings/high-school.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json school; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 4
- **Size:** long two-storey school + gym block, ~126 m x 52 m mass
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Lauderdale County High School (The Gym). Long low red-brick school, two storeys at the central entrance, flat roofs, rows of double-hung windows, a large gymnasium block with a high gable roof and an improvised radio mast on the gym roof with guy wires; blank plaque, no mascot, no team names, no letters.

### `cypress-savings-bank` — Cypress Savings Bank (The Vault)

- **Sheet:** `concept_art/buildings/cypress-savings-bank.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json bank; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 2
- **Size:** single-to-two-storey bank, ~18 m x 12 m plus drive-through canopy
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Cypress Savings Bank (The Vault). Small-town bank in red brick with cream stone trim, a triangular pediment over the entrance, four plain columns, tall tinted windows, a drive-through lane with a flat concrete canopy on the right side, and a heavy round vault-like steel door visible inside the entrance; barricades and a camping tarp near the drive-through. No lettering.

### `sports-complex-fieldhouse` — Rogersville Sports Complex fieldhouse (The Diamond)

- **Sheet:** `concept_art/buildings/sports-complex-fieldhouse.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json park; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 5
- **Size:** fieldhouse ~16 m x 10 m plus covered bleacher pavilion
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Rogersville Sports Complex fieldhouse (The Diamond). Low concrete-block and brick fieldhouse and concession pavilion with a wide serving opening and roll-up shutters, an attached covered bleacher pavilion, a blank hand-painted signboard, a tall backstop fence and chain-link gate, weeds in the gravel. No team names or logos.

### `self-storage` — Self-storage facility (The Lockers)

- **Sheet:** `concept_art/buildings/self-storage.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json storage (Lakeview Self Storage, Cypress Mini Storage); docs/SURVIVAL_DESIGN.md POI 9
- **Size:** two long single-storey rows, ~40 m each
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Self-storage facility (The Lockers). Two long rows of single-storey storage units with repeating roll-up metal doors, flat corrugated roofs, faded blue-grey paint with rust-red trim, a chain-link perimeter fence with a sliding gate and a blank sign board on posts. No lettering.

### `redrock-fuel` — Redrock Fuel (The fuel depot)

- **Sheet:** `concept_art/buildings/redrock-fuel.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json fuel; docs/SURVIVAL_DESIGN.md POI 8; docs/LANDMARK_CHECKLIST.md
- **Size:** canopy ~18 m x 12 m, kiosk ~6 m x 5 m
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Redrock Fuel (The fuel depot). Roadside gas station: tall flat canopy with a brick-red fascia (painted blank, no logo), two pump islands with old pumps, a small fire-damaged kiosk with a charred roof edge, round underground tank fill caps in the concrete apron, a tall blank price pylon, weeds in cracks and sandbags. No lettering.

### `hometown-fuel` — Hometown Fuel

- **Sheet:** `concept_art/buildings/hometown-fuel.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json fuel; docs/LANDMARK_CHECKLIST.md
- **Size:** canopy ~10 m x 6 m, kiosk ~5 m x 4 m
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Hometown Fuel. Older rural gas station: low simple canopy on two posts, two weathered vintage pumps with round tops, a small clapboard office kiosk with a taped window, oil-stained concrete apron, a blank sign board, a flat tyre and a leaning fence. No lettering.

### `bluebird-fuel-and-mart` — Bluebird Fuel / Bluebird Mart

- **Sheet:** `concept_art/buildings/bluebird-fuel-and-mart.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json fuel + convenience; docs/LANDMARK_CHECKLIST.md
- **Size:** canopy ~14 m x 10 m, store ~14 m x 9 m
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Bluebird Fuel and Bluebird Mart. Gas station with a rectangular canopy (faded pale-blue fascia with a simple original bluebird silhouette icon, no lettering) over two pumps, attached single-storey convenience store with a big front window, ice chest, propane cage and blank sign board; overgrown edge. No lettering.

### `pinewood-outlet` — Pinewood Outlet

- **Sheet:** `concept_art/buildings/pinewood-outlet.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json variety_store; docs/LANDMARK_CHECKLIST.md
- **Size:** single-storey retail box, ~28 m x 20 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Pinewood Outlet discount store. Big flat-roofed single-storey retail box on the US-72 strip, beige stucco and brick base, a wide glass storefront with most glass gone and patched, rolled-back chain-link, abandoned flatbed carts, faded dark-green awning band and a blank sign panel. No lettering.

### `route-72-grill` — Route 72 Grill

- **Sheet:** `concept_art/buildings/route-72-grill.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md
- **Size:** single-storey restaurant, ~14 m x 10 m plus pylon sign
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Route 72 Grill fast-food restaurant. Single-storey roadside burger restaurant with a red-orange mansard roof band, big front windows, drive-thru window and lane canopy, a tall roadside pylon sign with blank panels and a simple burger silhouette emblem (no text), cracked parking lot edge and scavenged boards on the windows. No lettering.

### `sombrero-express` — Sombrero Express

- **Sheet:** `concept_art/buildings/sombrero-express.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md
- **Size:** compact drive-thru restaurant, ~11 m x 9 m plus tower sign
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Sombrero Express fast-food restaurant. Compact stucco drive-thru restaurant in cream and terra-cotta red, mission-style stepped parapet with three shallow arches, a small tower carrying a simple broad-brimmed hat silhouette emblem (original, no lettering), drive-thru lane, boarded side window and a tarp awning. No lettering.

### `char-and-grill` — Char & Grill

- **Sheet:** `concept_art/buildings/char-and-grill.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md
- **Size:** single-storey diner, ~13 m x 9 m plus pylon sign
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Char & Grill roadside burger stand. 1970s small fast-food diner with a steep mansard roof in faded red-brown, brick base, counter windows, broken patio umbrellas, a tall pylon sign with blank panels and a simple flame-and-burger silhouette emblem, rear exhaust vents and weeds through the lot. No lettering.

### `shoals-tire-and-wheel` — Shoals Tire & Wheel

- **Sheet:** `concept_art/buildings/shoals-tire-and-wheel.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json tyres; docs/LANDMARK_CHECKLIST.md
- **Size:** two-bay garage, ~15 m x 11 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Shoals Tire and Wheel. Roadside tire shop: two-bay concrete-block garage with roll-up doors (one open showing a dark service bay), stacks of used tyres beside the building, a leaning blank sign board with a simple tyre silhouette, oil stains, chain-link fence and weeds. No lettering.

### `hearthstone-pizza` — Hearthstone Pizza

- **Sheet:** `concept_art/buildings/hearthstone-pizza.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md
- **Size:** narrow storefront, ~7 m x 9 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Hearthstone Pizza takeout shop. Narrow single-storey storefront in a brick strip, red-and-cream awning, big front window half patched with plywood, blank sign panel, small wood-fired oven vent pipe on the roof, a bench and a tipped trash can out front. No lettering.

### `deli-mile` — Deli Mile

- **Sheet:** `concept_art/buildings/deli-mile.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json fast_food; docs/LANDMARK_CHECKLIST.md
- **Size:** narrow storefront, ~7 m x 9 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Deli Mile sandwich shop. Narrow storefront with a faded green-and-cream striped awning, tile base, large display window and glass door, a blank menu board with no lettering, a wooden bench and a blank sandwich-board sign outside, a small roof vent. No lettering.

### `casa-rosita` — Casa Rosita

- **Sheet:** `concept_art/buildings/casa-rosita.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json restaurant; docs/LANDMARK_CHECKLIST.md
- **Size:** single-storey restaurant, ~12 m x 9 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Casa Rosita Mexican restaurant. Small stucco restaurant with warm cream walls, terra-cotta tile roof, arched windows and door, a colourful but faded painted tile band with patterns only (no words), a small patio with sagging string lights and a blank sign board. No lettering.

### `corner-pocket-billiards` — Corner Pocket Billiards

- **Sheet:** `concept_art/buildings/corner-pocket-billiards.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json billiards; docs/LANDMARK_CHECKLIST.md
- **Size:** two-storey downtown building, ~12 m x 14 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Corner Pocket Billiards hall. Downtown two-storey brick building with a recessed central door, tall plate-glass display windows (one patched), a faded blank neon-sign frame above the door, cloth awning, upper-floor windows with flower boxes and a blank hanging sign shape with a simple eight-ball icon (no text). No lettering.

### `shoals-family-dental` — Shoals Family Dental

- **Sheet:** `concept_art/buildings/shoals-family-dental.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json dentist; docs/LANDMARK_CHECKLIST.md
- **Size:** single-storey clinic, ~11 m x 8 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Shoals Family Dental clinic. Small single-storey medical office storefront in beige brick, faded teal door and trim, accessible ramp with metal rails, blank sign panel above the door, aluminium-framed windows with blinds and a small planted strip gone to weeds. No lettering.

### `creekbank-winery` — Creekbank Winery

- **Sheet:** `concept_art/buildings/creekbank-winery.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json winery; docs/LANDMARK_CHECKLIST.md
- **Size:** barn-style tasting room, ~16 m x 11 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Creekbank Winery. Rural timber-and-stone winery tasting room converted from a barn, rusted tin roof, big sliding barn door, covered side veranda, stacked oak barrels outside, a small trellis of grapevines and a blank sign board; warm and weathered. No lettering.

### `sunshine-car-wash` — Sunshine Car Wash

- **Sheet:** `concept_art/buildings/sunshine-car-wash.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json car_wash; docs/LANDMARK_CHECKLIST.md
- **Size:** three-bay self-serve, ~16 m x 9 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Sunshine Car Wash. Small self-serve car wash, three open bays with faded yellow-and-cream paint, overhead soap arches and brush curtains, coin boxes on posts, a small equipment room with a roof vent, drain grates, puddles and a blank sign band. No lettering.

### `auto-parts-store` — Ridgeline Auto Parts / Cypress Auto Supply

- **Sheet:** `concept_art/buildings/auto-parts-store.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json car_parts; docs/LANDMARK_CHECKLIST.md
- **Size:** single-storey store, ~16 m x 11 m footprint
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Ridgeline Auto Parts and Cypress Auto Supply storefront. Single-storey grey brick strip building with large display windows showing shelves of boxes and parts (no logos), a glass door, a roll-up delivery bay on the side, a blank sign band, a couple of tyres and an oil drum outside. No lettering.

### `broken-span-bridge` — The Broken Span (collapsed US-72 bridge)

- **Sheet:** `concept_art/buildings/broken-span-bridge.jpg`
- **Status:** planned
- **Source:** docs/SURVIVAL_DESIGN.md POI 10; web/entrance.js bridge out sign
- **Size:** two-lane concrete girder bridge, ~40 m span, ~9 m wide
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** The Broken Span, a collapsed US-72 bridge over a small creek. Concrete girder bridge with a missing middle section: two broken deck ends with bent exposed rebar, cracked steel guardrail sections (one grindable rail edge), a steep damaged asphalt edge, kudzu and brush climbing the embankment, a leaning blank warning sign and the gap clearly visible. No people or vehicles.

### `north-gate-checkpoint` — North Gate checkpoint (County 92 bridge)

- **Sheet:** `concept_art/buildings/north-gate-checkpoint.jpg`
- **Status:** planned
- **Source:** docs/SURVIVAL_DESIGN.md POI 11 and quest 6
- **Size:** roadside checkpoint, ~8 m x 6 m plus gate across two lanes
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** North Gate checkpoint on the County 92 bridge. Small timber-and-sheet-metal guard shack beside a two-lane road, a boom barrier with a blank sign, stacked jersey barriers and sandbags, a chain-link gate across part of the bridge, a wooden watch platform and faded red cloth banner stripes; weeds on the shoulder. No lettering.

### `cemetery-gate` — City Cemetery gate (The Stones)

- **Sheet:** `concept_art/buildings/cemetery-gate.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json cemetery; docs/LANDMARK_CHECKLIST.md; docs/SURVIVAL_DESIGN.md POI 15
- **Size:** gate arch ~4 m wide, ~3.2 m tall; low stone wall
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** City Cemetery gate (The Stones). Weathered stone pillars carrying a simple wrought-iron arch with a blank plaque, a low mossy stone wall on both sides, a few leaning headstones and obelisks behind the wall, kudzu and weeds, an old iron gate standing half open. Quiet and overgrown, no lettering, no people.

### `park-pavilion` — Park pavilion (Heritage / Graceland Park)

- **Sheet:** `concept_art/buildings/park-pavilion.jpg`
- **Status:** planned
- **Source:** data/world/businesses.json park (Heritage Park, Graceland Park); docs/LANDMARK_CHECKLIST.md
- **Size:** ~8 m x 5 m open pavilion
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** Small-town park pavilion. Open wooden picnic shelter with a weathered gable tin roof on heavy timber posts, low concrete floor, two weathered picnic tables and a rusty charcoal grill, a blank park sign board, strings of dead outdoor lights, kudzu on one corner and leaf litter; no people.

### `orchard-coop-stand` — The Orchard farm co-op stand

- **Sheet:** `concept_art/buildings/orchard-coop-stand.jpg`
- **Status:** planned
- **Source:** docs/SURVIVAL_DESIGN.md POI 13 (The Orchard); docs/LANDMARK_CHECKLIST.md rural farm
- **Size:** ~8 m x 6 m open farm stand/shed
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** The Orchard farm co-op stand. Rustic open timber produce stand with a sagging corrugated roof, slatted wooden crates of apples, seed packets and jars (blank labels, no lettering), a hand water pump on a concrete pad, stacked burlap sacks, a hand-painted blank sign board and a wind chime of old spoons; orchard trees and kudzu at the edge. No people.

### `fishing-pier` — The Shallows fishing pier

- **Sheet:** `concept_art/buildings/fishing-pier.jpg`
- **Status:** planned
- **Source:** docs/SURVIVAL_DESIGN.md POI 14 (The Shallows); data/world/water.json
- **Size:** ~18 m long timber pier, ~2.5 m wide, ~1.2 m above water
- **Views (left to right):** front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial
- **Brief:** The Shallows fishing pier on Wheeler Lake. Weathered timber pier on crooked pilings with missing and replaced planks, a small pitched-roof fish-cleaning shelter at the end, a rope-tied boat cleat, stacked fish crates, a lantern post and a hand-painted blank sign board; reeds and mossy green water edge at the base. No people, no boats.
