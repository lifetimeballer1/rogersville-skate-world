# Loot and base design

Status: design only, written 2026-12-15. This reads the current survival build
(`web/game.js`, `web/scavenge.js`, `web/base.js`, `data/game/base_sites.json`,
`data/game/base_pieces.json`). It replaces the route-only loot and the 8-piece
camp plan in `docs/SURVIVAL_DESIGN.md` §4 for version 1. Older docs are
background.

The rules for this version:

- **Phone first.** One thumb moves, the other taps. One tap for each action. No
  hold, no long press, no drag-to-delete, no deep menus. Buttons are at least
  44 px.
- **One base, built from an empty lot.** No moving into an existing building.
- **Loot is found by going to places.** Fixed places, three rarity levels, one
  tap to collect.
- **No walk-in building interiors in version 1.** A house search is a cache at
  the door. A real interior is on the later list.

## 1. The core loop

One day has a fixed length: 4:00 on Day 1, 3:30 on Days 2-4, and 2:00 from Day
5. Dawn is 0, Golden is 50%, Dusk is 75%, and night starts at 80%. At night the
Hollow swarm comes out. A night raid happens on nights 4, 7, 10 and so on.

**First 10 minutes (Day 1 and early Day 2).** Spawn at the west town limit.
Search the first place within about 50 m: walk up, tap Use once, and the loot
goes into the stock. Ride east and search 4-6 places on the way. At the US-72
strip, go to the empty marked lot and tap Build. Place one floor, three walls,
one door, one roof, and a campfire. That first sealed cell costs 13 wood and
1 metal; the starting kit plus one 3-wood common find covers it. Close the door
at dusk. Dawn starts Day 2, refills the cheap loot places, and uses 1 food and
1 water.

**First hour (roughly Days 2-6).** Search house doors, open sheds and stores for
cloth and rare parts. Build a workbench. Upgrade the campfire to Safehouse.
Add a water collector and a garden inside or beside the walls. On night 4 the
first raid hits: repair the door and walls before dusk. Expand to a 2-cell
roofed house with the Storage inside. By the end of the first hour the player
has a sealed base, Tier 1 or 2, and one raid survived.

**After that.** The same loop opens outward. Go farther for stores, sheds and
wrecks. Make the house bigger and stronger. Upgrade to Compound. Raids get
stronger up to the current cap. The long-term goals (beacon, factions, endings)
stay for later work; this version does not need them.

## 2. Loot

All loot goes into one stock: **Wood, Metal, Cloth, Parts, Food, Water**. Metal
is the old scrap. Cloth is the old meds/cloth path. Fuel is not in version 1
loot. There are no per-box inventories, weight or bag limits.

### Where loot spawns

| Place | What the player sees | Placement | Search noise |
|---|---|---|---|
| Yard container | Crate, toolbox or duffel | 4-8 m from a building wall, in the yard or at the side | 15 m |
| House door | A marked cache at the street-facing door or porch | One per house. The player does not walk inside | 20 m |
| Store or open shed | A shop-front cache or a box in an open garage bay | Stores, sheds and garages only | 25 m |
| Wreck | A trunk box or fuel can at a parked or wrecked car | Static cars only, more than 8 m from a road centre | 30 m |

Placement rules:

- One place per building or car. Skip a place if it overlaps a building, road,
  water, another place (closer than 35 m), or ground that is too steep. Reuse
  the existing `planRouteNodes` placement checks and the base footprint checks.
- Build a fixed list once from the map: at most 60 places, with at least 6
  places within 200 m of every base lot so no lot starts empty. A place keeps
  the same ID and position, so a player learns the good houses.
- No full map markers. An amber stake or glow is visible from about 60 m. The
  prompt names the place when the player is within 2.5 m. A searched place goes
  dark.
- No place inside a building footprint. In version 1 the "house door" cache is
  the abstraction for searching the house. Walk-in interiors come later.

### Find and pick up

- Walk or stop within 2.5 m. The Use button shows **Search** and the place name,
  for example "Search the house".
- Tap **Use** once. A ring fills for 0.4 s, then the loot goes straight into
  the stock. A toast says what was found: "Found 3 wood, 1 cloth". No second
  screen and no Take button.
- The piece flips to its dark, empty look. The empty state saves at once.
- The old 1.2 s hold and the tap-to-latch search go away.

### Risk and reward

- Each search makes a noise ring equal to the radius in the table above.
  Hollows inside that ring turn toward the place. Idle daytime Hollows stand
  near groups of places and wake only on noise; they do not chase until woken.
  They lose interest after 8 s without a new noise.
- At night the normal Hollow swarm is already active and out in numbers.
  Search noise reaches 50% farther. There is **no extra loot at night**. Night
  is only a risk.
- The better places are farther from the road, louder and more likely to hold a
  rare item. A yard crate is quiet and poor. A store or open shed is loud and
  has the best rare chance. That is the trade: quiet common loot near the road,
  or loud rare loot in the open.
- The Use button shows a small warning when a Hollow is within the place's
  noise radius, so the player can see the risk before tapping.

### Respawn rules

- **Yard containers and wrecks** refill at every dawn.
- **House doors, stores and open sheds** refill 3 dawns after they were
  searched. A house searched on Day 4 is ready again on Day 7.
- Quitting, reloading, or dying and re-entering on the same day does not refill
  anything. Only a new dawn moves the day forward.
- Save state is the place ID and the day it becomes ready again. The old
  `emptied` index list is replaced; old saves may drop it once because the old
  route nodes no longer exist.

### Loot table by rarity

Each search rolls one rarity from the place's row, then picks one bundle from
that rarity.

| Place | Common | Uncommon | Rare |
|---|---|---|---|
| Yard container | 70% | 25% | 5% |
| House door | 55% | 35% | 10% |
| Store or open shed | 45% | 40% | 15% |
| Wreck | 55% | 35% | 10% |

| Rarity | Bundle (pick one) |
|---|---|
| Common | 3 wood · 3 metal · 2 cloth · 1 food + 1 water |
| Uncommon | 5 wood + 1 cloth · 5 metal + 1 cloth · 3 cloth + 1 wood · 2 food + 2 water |
| Rare | 2 parts + 3 metal · 2 parts + 2 cloth · 1 part + 4 wood + 2 food |

Parts come only from Rare bundles. A normal run of 6-8 searches should yield
about one Rare bundle. No rarity is shown before the search; the place type is
the only clue.

## 3. Base building

### Where the base goes

- The world has eight surveyed empty lots, each 12 x 16 m, in
  `data/game/base_sites.json`. The starter lot is on the US-72 strip (the
  current strip placeholder, once it passes a visual check). The other lots are
  claimable.
- The lot starts as bare ground with a survey stake and a small flag. There is
  no floor, wall or roof until the player places one.
- One base is active at a time. Walk into any surveyed empty lot and tap the
  Build button. That claims the lot and archives the old layout. Buildings,
  roads and building footprints cannot be claimed.
- A lot needs no building in it. Do not use an existing house as the starting
  point for a base.

### Pieces

New pieces are **Floor, Wall, Door and Roof**. The other eight already exist.
The current Stash becomes **Storage**; the current Fence, Gate and Bedroll stay
as extra camp pieces.

| Piece | Size | Cost | HP | Tier | Job |
|---|---|---|---|---|---|
| Floor | 2 x 2 | 2 wood | 40* | 0 | Foundation. Walls, doors, roofs and props snap to it. |
| Wall | 2 x 0.3 | 2 wood | 100 | 0 | Full-height wall. Blocks the player, cars, Hollows and raiders. |
| Door | 2 x 0.3 | 3 wood + 1 metal | 120 | 0 | Fills one wall side. Tap to open or close. |
| Roof | 2 x 2 | 2 wood | 60* | 0 | Covers one floor cell. Needs 2 wall or door sides. |
| Campfire | 1 x 1 | 5 wood | 60 | 0 | Light and the place to upgrade the base. |
| Storage | 1 x 1 | 6 wood | 80 | 0 | Holds the shared stock. The raid steals from here. |
| Workbench | 2 x 1 | 8 wood + 4 metal | 100 | 0 | Needed to reach Safehouse. |
| Bedroll | 2 x 1 | 4 cloth | 40 | 0 | Respawn point. Optional. |
| Fence | 2 x 0.3 | 4 wood | 80 | 0 | Cheap outer barrier. |
| Gate | 2 x 0.3 | 6 wood + 2 metal | 120 | 0 | Outer gate. Tap to open or close. |
| Water Collector | 1 x 1 | 3 cloth + 2 metal | 70 | 1 | Adds 1 water each dawn while intact. |
| Garden | 2 x 2 | 4 wood | 50 | 1 | Adds 1 food each dawn while intact. |

\* Floor and roof are not raid targets. HP is Tier 0; tiers raise it.

### Snapping rules

- The lot uses the current 2 m grid. Rotation is in 90 degree steps. One storey
  only; no stairs or upper floors.
- Floor first. A floor cell must be inside the lot, nearly flat (0.6 m or less
  across the footprint), clear of other pieces and clear of the player.
- Wall and Door snap to one edge of a floor cell. A door fills the full 2 m
  edge but leaves a 1 m opening when open.
- Roof snaps to a floor cell that has at least 2 wall or door sides. Removing a
  wall or door that would leave the roof with fewer than 2 sides is refused:
  "Roof needs 2 walls".
- Campfire, Storage, Workbench, Bedroll, Water Collector and Garden snap to a
  floor cell centre or to the ground in the lot, using the current 0.5 m snap.
- A cell is **enclosed** when it has a roof, a floor, and a wall or a closed
  door on all four sides. Only enclosed cells protect the pieces inside from a
  raid.
- Keep the current refusal reasons: outside lot, overlap, steep ground, no
  ground, player in footprint, piece cap. Show the red ghost and the short
  reason on screen.

### Placing and removing on a phone

- The Build button (hammer) shows when the player stands in a surveyed lot. Tap
  it to enter build mode. The day clock keeps running, and build mode closes at
  night; this is already true and stays.
- The palette has two tabs: **House** (Floor, Wall, Door, Roof) and **Camp**
  (the other eight). Piece buttons show icon, name and cost in two columns.
  Tap a piece to arm it.
- Drag one finger on the ground to move the ghost. Green means place, red means
  blocked. Tap the ground once to place. The ghost stays armed after placing,
  so the player can tap another edge for the next wall. Tap another piece or
  **Done** to stop.
- **Rotate** turns the ghost 90 degrees. **Remove**, **Repair**, **Open/Close**
  and **Done** sit in one row. Tap a placed piece to select it, then tap one
  action. A selected campfire also gets **Upgrade base**.
- No double-tap and no long press. The current gate double-tap is replaced by
  the Open/Close button.
- Remove refunds cost x current HP / max HP, the present rule, and only after
  the save works. No confirm window; the refund toast is the feedback.
- The palette header shows Wood, Metal, Cloth, Parts, Food and Water.

### Tiers

Upgrade at the campfire with one tap. The button shows the cost and refuses
with a short reason when something is missing. The cost is paid once.

| Tier | Name | Needs on the lot | Cost | Unlocks | HP | Piece cap |
|---|---|---|---|---|---|---|
| 0 | Camp | Nothing | Free | All Tier 0 pieces | x1.0 | 32 |
| 1 | Safehouse | Campfire + Workbench | 12 wood + 4 metal | Water Collector, Garden | x1.5 | 48 |
| 2 | Compound | Campfire + Workbench + Storage + Water Collector + Garden | 28 wood + 14 metal + 6 cloth + 3 parts | No new piece; reinforced look | x2.0 | 64 |

- The HP multiplier applies to every piece at the upgrade. Current HP keeps the
  same damage fraction; a destroyed piece stays at 0 HP.
- Requirements are checked only when upgrading. A lost piece never lowers the
  tier.
- Tier 2 adds no new pieces in version 1. It is the long-term goal and the top
  of the upgrade path.

### Dawn supplies

At each dawn, before the new day starts:

1. Each intact Water Collector adds 1 water. Each intact Garden adds 1 food.
2. The camp uses 1 food and 1 water.
3. If either is missing, the player loses 10 health (not below 1) and sees
   "No food" or "No water".

Start with 2 food and 2 water. There are no hunger or thirst meters in version
1; this dawn payment is the whole upkeep rule.

### Night raid

Keep the current simple raid: a calculation at nightfall, not walking raider
figures. Raids are on nights 4, 7, 10, 13 and so on. Strength is
`min(7, 3 + floor((day - 4) / 2))`; night 4 is 3 raiders, strength 90. The
Golden warning and the Dusk warning stay, and the dawn report stays.

At nightfall, resolve the raid in this order:

1. A closed **Gate** or **Door** at the entry absorbs the main hit. If a gate
   and a door are both closed, the gate is hit first. A wall or fence takes a
   small chip hit.
2. With no closed gate or door, the first intact **Wall** or Fence takes the
   breach hit. When that piece reaches 0 HP it becomes rubble and stops
   blocking.
3. Once inside an enclosed cell, damage to inside pieces is reduced by 15% for
   each intact wall, door, gate or fence, down to a 25% floor. Pieces outside
   an enclosed cell have no protection.
4. **Storage** is the only piece raiders steal from. Use the current steal cap:
   at most 2 units from the largest stock, never taking the last unit or more
   than a tenth of the total. If the base has no Storage, raiders smash the
   next piece instead and steal nothing. After Storage, hit Workbench, Water
   Collector, Garden, Campfire and Bedroll in that order.

Raid base damage stays the same and scales by `S / 3`: closed gate or door 45,
wall or fence 30, chip 10, Storage 25, Workbench 20, Water Collector 15,
Garden 10, Campfire 10, Bedroll 5. Floor and roof never take raid damage.

Why defences matter:

- A closed door (120 HP, or 180 at Tier 1) stops the night-4 hit of 45. An open
  door lets raiders walk in.
- Walls and a roof make a cell enclosed, so Storage is safe until a barrier
  breaks. A bare Storage on open ground is robbed straight away.
- Tier upgrades raise building HP and the cap. Repair costs stay half the build
  cost, scaled by damage.
- Hollows already stop at building colliders. A closed door or gate keeps them
  out at night; an open one lets them in. Hollows do not damage buildings in
  version 1.

## 4. Code changes, smallest useful version first

Slices are ordered so the game stays playable after each one. **EXISTS** means
the code is already there; **CHANGE** means edit it; **NEW** means add it.

### Slice 1 — build a base from scratch (do this first)

| # | Change | Where | Status |
|---|---|---|---|
| 1 | **Claim any lot.** Show the Build button inside any surveyed empty lot. Tapping it claims that lot and archives the old layout. The current code shows Build only at the active site, and "Switch site" refuses unless the player is already standing at the target, so a far lot cannot be claimed. Make the US-72 strip site the starter lot and remove its "dev placeholder" label after a visual check. | `web/game.js` `enterBuildMode`, `refreshBuildBtn`, `switchSite`, `cycleSite`; `data/game/base_sites.json` | CHANGE + EXISTS (sites, archives, `selectSite`) |
| 2 | **One-tap loot and one stock.** Make Use complete the search on one tap (0.4 s ring, no hold or latch). Put the bundle straight into six stock keys: wood, metal, cloth, parts, food, water. Replace the old haul-to-wallet map. Start with 10 wood, 6 cloth, 2 metal, 2 food, 2 water. Show the six counts in the HUD and palette. Keep the current loot models. | `web/scavenge.js` `update`, `complete`, `lootFor`; `web/game.js` Use handlers, `syncHaulToInventory`, `inventory`; `web/survival_hud.js` | CHANGE + EXISTS (nodes, search ring, HUD) |
| 3 | **House kit pieces.** Add Floor, Wall, Door and Roof records and flat-colour builders. Add edge snapping for walls and doors, cell snapping for floors and roofs, the 2-side roof rule, and the support-removal refusal. A closed door is solid in the collider list and an open door is passable; reuse the current gate open/closed map and leaf drawing for doors. Add House/Camp tabs and the Open/Close button. | `data/game/base_pieces.json`; `web/base.js` `BUILDERS`, `validate`, `footprint`; `web/game.js` palette, gate state, `rebuildBaseColliders` | NEW pieces + CHANGE palette; grid, place/remove/rotate, repair, refund, colliders and save already EXIST |

### Slice 2 — explore for loot

| # | Change | Where | Status |
|---|---|---|---|
| 4 | **Loot places.** Replace the single fixed route with the fixed list of at most 60 places: yard containers, house doors, store/open-shed caches and wrecks. Use the rules and spacing in §2. Give each a stable ID and kind. Keep a marker at each place and turn it dark when searched. | `web/scavenge.js` (replace the `planRouteNodes` call in `web/game.js` `initSurvival`); reuse `town.buildings` and static car data | NEW; placement helpers and marker models exist |
| 5 | **Rarity and respawn.** Roll the rarity from the place table and pick from the bundle table. Save each searched place as `{id: refillDay}` in `rsw.survival.v1`; keep `day`, `lastReport` and `objIndex`. Refill containers and wrecks at dawn; refill house, store and shed places after 3 dawns. Ignore the old `emptied` list. | `web/scavenge.js` `lootFor`; `web/game.js` `loadSurvivalStore`, `saveSurvivalStore`, dawn block in the survival update | NEW; day-locked saves and dawn refill already EXIST |
| 6 | **Noise and nearby Hollows.** Emit the noise radius on each search. Put one idle Hollow near each group of 2-3 places. A noise wakes Hollows inside its ring; they go to the place and chase for 8 s, then stop. At night, multiply the ring by 1.5. Show the small warning near Use. | `web/scavenge.js`; `web/game.js` `createSwarm` (add an idle/alert state, or a small day actor list that shares the Hollow model and `pushOut`) | NEW; Hollow model, chase, damage and collision already EXIST |

### Slice 3 — tiers and nights

| # | Change | Where | Status |
|---|---|---|---|
| 7 | **Tiers.** Add a base tier (0-2) with the costs, requirements, unlocks, caps and HP multiplier in §3. Store tier in `rsw.base.v1` (additive, version stays 1). Add the campfire Upgrade button and filter the palette by tier. | `web/base.js` (tier state, effective max HP); `data/game/base_pieces.json` (tier data); `web/game.js` palette, `refreshPalette`, save/load | NEW tier logic; tier-0 pieces, upgrade point concept and save already EXIST |
| 8 | **Dawn supplies.** At dawn, add yields from intact Water Collectors and Gardens, then take 1 food and 1 water. Apply the 10 health loss when either is missing. | `web/game.js` survival dawn block; `web/survival_hud.js` stock display | NEW; dawn boundary and HUD already EXIST |
| 9 | **Raid update.** Resolve closed gates and doors first, then walls and fences. Treat roofed cells with four closed sides as enclosed; add the 15% per-barrier inside reduction and use it for Storage and the other inside pieces. Storage is the only steal target. Floor and roof take no raid damage. Scale HP by tier. Keep the existing cadence, strength, telegraphs, dawn report and repair. | `web/game.js` `resolveRaidNight`, `RAID_DMG`, `raidStrength`, `stealFromWallet`, `repairCostOf`; `web/base.js` piece HP | CHANGE + EXISTS (the whole abstract raid flow) |

Do not start with Slice 3. Slice 1 alone gives the player a base they build
from scratch with the loot that already exists.

## 5. What NOT to build yet

- **Walk-in building interiors.** The door cache is enough for version 1.
- **Raider figures, paths or combat.** Keep the night raid as a calculation.
- **Two-storey bases, stairs, freeform building or terrain edits.**
- **Crafting recipes, blueprints, item slots, container sorting or bag weight.**
- **Hunger and thirst meters, cooking, spoilage, weather or crop growth timers.**
  Only the simple dawn food/water payment.
- **Traps, turrets, locks, windows, alarms, piece decay or cosmetic skins.**
- **More than one active base, outposts, moving a base, or co-op.**
- **Fuel systems, vehicle storage, traders, factions, NPC survivors, quests,
  the beacon and endings.** Those wait for later design.
- **New loot rarities, rarity colours or named legendary items.** Three rarity
  levels and the six stock items are enough.
